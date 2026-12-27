"""The parts droids are built from: panels on a body, lenses, vents, fans, screws, cables, pistons.

Centimetres, 0 in the middle of the head: x to its left, y backwards, z up. A part's `way` is where
it points; `pair=True` puts a second one on the other side.
"""

import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import droid_looks as looks  # noqa: E402
from brandt import curve  # noqa: E402
from sculpt import ball, both, cut, everywhere, mesh, noise, rod  # noqa: E402,F401

FRONT, BACK, LEFT, RIGHT, UP, DOWN = (0, -1, 0), (0, 1, 0), (1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1)


# ---------------------------------------------------------------- shapes for bodies

def block(at, half, r=0.6, tip=0.0, yaw=0.0):
    """A box with round edges; tip: leaning forward, yaw: turned about z, degrees."""
    def shape(p):
        q = p - np.array(at, np.float32)
        x, y, z = q[..., 0], q[..., 1], q[..., 2]
        if yaw:
            c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
            x, y = c * x + s * y, -s * x + c * y
        if tip:
            c, s = math.cos(math.radians(tip)), math.sin(math.radians(tip))
            y, z = c * y + s * z, -s * y + c * z
        d = np.abs(np.stack((x, y, z), -1)) - (np.array(half, np.float32) - r)
        return np.linalg.norm(np.maximum(d, 0), axis=-1) + np.minimum(d.max(-1), 0) - r
    return shape


def drum(at, way, a, b, r, edge=0.5, flat=1.0):
    """Round, from a to b along a line. flat: squashed upwards."""
    way = np.array(way, np.float32) / np.linalg.norm(way)

    def shape(p):
        q = p - np.array(at, np.float32)
        along = q @ way
        side = q - along[..., None] * way
        side = side / np.array((1, 1, flat), np.float32)
        d = np.stack((np.linalg.norm(side, axis=-1) - r, np.abs(along - (a + b) / 2) - (b - a) / 2), -1) + edge
        return (np.linalg.norm(np.maximum(d, 0), axis=-1) + np.minimum(d.max(-1), 0) - edge) * min(1, flat)
    return shape


def egg(at, size):
    return lambda p: ball(p, at, size)


def capsule(a, b, ra, rb=None):
    return lambda p: rod(p, a, b, ra, rb)


def side_of(way, far, r=0.0):
    """Everything on this side of a plane."""
    way = np.array(way, np.float32) / np.linalg.norm(way)
    return lambda p: p @ way - far


def wedge(way, far):
    """The same on its left and right."""
    way = np.array(way, np.float32) / np.linalg.norm(way)
    return lambda p: np.stack((np.abs(p[..., 0]), p[..., 1], p[..., 2]), -1) @ way - far


def sides(shape):
    """The shape, on both sides."""
    return lambda p: shape(np.stack((np.abs(p[..., 0]), p[..., 1], p[..., 2]), -1))


def join(*shapes, k=0.0):
    def shape(p):
        d = shapes[0](p)
        for one in shapes[1:]:
            e = one(p)
            if k:
                h = np.maximum(k - np.abs(d - e), 0) / k
                d = np.minimum(d, e) - h * h * k / 4
            else:
                d = np.minimum(d, e)
        return d
    return shape


def trim(shape, *planes, k=0.35):
    """Only what is inside all of these."""
    def out(p):
        d = shape(p)
        for one in planes:
            d = both(d, one(p), k)
        return d
    return out


def hollow(shape, *holes, k=0.12):
    def out(p):
        d = shape(p)
        for one in holes:
            d = cut(d, one(p), k)
        return d
    return out


def inside(*shapes):
    """Where all of these are: for saying what a panel covers."""
    return lambda p: np.maximum.reduce([one(p) for one in shapes])


def outside(shape):
    return lambda p: -shape(p)


# ---------------------------------------------------------------- small helpers

def unit(v):
    v = np.array(v, float)
    return v / np.linalg.norm(v)


def frame(way, up=UP):
    """(sideways, up, way): right-handed."""
    w = unit(way)
    up = np.array(up, float)
    if abs(unit(up) @ w) > 0.97:
        up = np.array((0.0, 1.0, 0.0)) if abs(w[1]) < 0.9 else np.array((1.0, 0.0, 0.0))
    u = unit(np.cross(up, w))
    return np.stack((u, np.cross(w, u), w))


def ring(n, r, start=0.0):
    return [(r * math.cos(a), r * math.sin(a)) for a in start + np.arange(n) * 2 * math.pi / n]


def soften(profile, bev):
    """Rounds the corners of a line."""
    out = [profile[0]]
    for a, b, c in zip(profile[:-2], profile[1:-1], profile[2:]):
        a, b, c = np.array(a, float), np.array(b, float), np.array(c, float)
        la, lc = np.linalg.norm(a - b), np.linalg.norm(c - b)
        if min(la, lc) < 1e-6:
            continue
        cos = (a - b) @ (c - b) / (la * lc)
        e = min(bev, 0.4 * la, 0.4 * lc)
        if cos < -0.94 or e < 1e-3:
            out.append(tuple(b))
            continue
        p, q = b + (a - b) / la * e, b + (c - b) / lc * e
        out += [tuple(p), tuple(0.25 * p + 0.5 * b + 0.25 * q), tuple(q)]
    return out + [profile[-1]]


class Droid:
    def __init__(self, name, colours, wear=0.5, step=0.08, words=("UNIT", "SERVICE", "CAUTION"), code="07", spot=(2.4, -0.2), glow=(1.0, 0.5, 0.15), low=-5.8, ink=None):
        self.name, self.colours, self.wear, self.step, self.low = name, colours, wear, step, low
        self.words, self.code, self.spot, self.glow = words, code, spot, glow
        self.at = sum(map(ord, name)) % 97 + 1
        self.random = np.random.default_rng(self.at)
        self.ink = ink or ((0.02, 0.02, 0.02) if sum(colours["main"]) > 0.35 else (0.6, 0.58, 0.52))
        self.looks, self.made = {}, {}
        self.shape = None

    # ---- what it is made of
    def look(self, name):
        if name in self.looks:
            return self.looks[name]
        at, wear = self.at + 0.37 * len(self.looks), self.wear
        if name in self.colours:
            decal = None
            if name == "main":
                decal = looks.stencil(Path(bpy.app.tempdir) / f"{self.name}.png", self.code, self.words)
            made = looks.paint(name, self.colours[name], wear, decal, self.ink, at, self.spot)
        elif name == "steel":
            made = looks.metal(name, (0.52, 0.51, 0.49), 0.28, wear, True, at)
        elif name == "cast":
            made = looks.metal(name, (0.30, 0.295, 0.29), 0.46, wear, False, at)
        elif name == "brass":
            made = looks.metal(name, (0.62, 0.40, 0.15), 0.27, 0.3 * wear, True, at)
        elif name == "copper":
            made = looks.metal(name, (0.60, 0.27, 0.14), 0.30, 0.3 * wear, True, at)
        elif name == "chrome":
            made = looks.metal(name, (0.66, 0.66, 0.66), 0.13, 0.4 * wear, True, at)
        elif name == "gun":
            made = looks.dark(name, wear, at)
        elif name == "rubber":
            made = looks.rubber(name, at=at)
        elif name.startswith("wire"):
            made = looks.rubber(name, ((0.30, 0.018, 0.012), (0.34, 0.22, 0.02), (0.02, 0.05, 0.16), (0.02, 0.02, 0.02), (0.30, 0.29, 0.27), (0.02, 0.11, 0.045), (0.32, 0.09, 0.01))[int(name[4:])], at)
        elif name == "glass":
            made = looks.glass(name)
        elif name == "screen":
            made = looks.screen(name)
        elif name == "red":
            made = looks.light(name, (1.0, 0.03, 0.015), 5)
        elif name == "lamp":
            made = looks.light(name, (1.0, 0.86, 0.66), 5)
        else:
            made = looks.light(name, self.glow, 6)
        self.looks[name] = made
        return made

    def put(self, points, faces, look, pair=False, normals=None):
        points = np.asarray(points, float)
        self.made.setdefault(look, []).append((points, faces, normals))
        if pair:
            self.made[look].append((points * (-1, 1, 1), [f[::-1] for f in faces], None if normals is None else normals * (-1, 1, 1)))

    # ---- its body
    def body(self, shape, panels, gap=0.10, dents=0.05, thick=0.32, inner="gun", box=((-10.5, -11, -10), (10.5, 13, 11))):
        """A body closed with panels: [(look, where)], dark in the gaps between them."""
        seed = self.at
        self.shape = shape

        def bent(p):
            return shape(p) + dents * self.wear * (noise(p, 2.6, seed) + 0.4 * noise(p, 0.9, seed + 1))
        for look, where in panels:
            self.solid((lambda p, w=where: both(bent(p), w(p) + gap / 2, 0.09)) if where else bent, look, box)
        if len(panels) > 1:
            self.solid(lambda p: shape(p) + thick, inner, box, 1.5)

    def solid(self, shape, look, box=((-10.5, -11, -10), (10.5, 13, 11)), coarse=1.0, pair=False):
        """Anything given by a formula."""
        points, faces = mesh(shape, box[0], box[1], self.step * coarse)
        if not len(points):
            print("! nothing there:", look, flush=True)
            return
        e = 0.012
        move = np.eye(3, dtype=np.float32) * e
        far = everywhere(shape, np.concatenate([points + s * move[k] for k in range(3) for s in (1, -1)]).astype(np.float32)).reshape(6, -1)
        n = np.stack([far[2 * k] - far[2 * k + 1] for k in range(3)], -1)
        self.put(points, faces.tolist(), look, pair, n / np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None])

    def hit(self, at, way):
        """(where it touches the body, which way that faces), looking at a point from outside."""
        w = unit(way)
        p = np.array(at, float) + 11 * w
        for _ in range(140):
            d = float(self.shape(p[None].astype(np.float32))[0])
            if d < 0.004:
                break
            p = p - w * d * 0.8
        else:
            print("! missed the body:", at, way, flush=True)
            return np.array(at, float), w
        e = np.eye(3) * 0.02
        n = np.array([float(self.shape((p + e[k])[None].astype(np.float32))[0] - self.shape((p - e[k])[None].astype(np.float32))[0]) for k in range(3)])
        return p, unit(n)

    # ---- solid parts
    def lathe(self, profile, at, way, look, seg=48, bev=0.05, pair=False, poly=None):
        """Turned on a lathe: [(radius, forward)], from its back round to its front. poly: {row: corners} or a function of the angle."""
        f = frame(way)
        line = soften(profile, bev)
        points, rows = [], []
        angle = np.arange(seg) * 2 * math.pi / seg
        for r, w in line:
            if r < 1e-5:
                rows.append([len(points)] * seg)
                points.append(w * f[2])
                continue
            many = r * (poly(angle, r) if poly else np.ones(seg))
            rows.append(list(range(len(points), len(points) + seg)))
            points += list(np.outer(many * np.cos(angle), f[0]) + np.outer(many * np.sin(angle), f[1]) + w * f[2])
        faces = []
        for a, b in zip(rows[:-1], rows[1:]):
            for j in range(seg):
                k = (j + 1) % seg
                one = list(dict.fromkeys((a[j], a[k], b[k], b[j])))
                if len(one) > 2:
                    faces.append(one)
        self.put(np.array(points) + np.array(at, float), faces, look, pair)

    def prism(self, outline, at, way, thick, look, up=UP, bev=0.07, pair=False, holes=()):
        """An outline [(sideways, up)] as a plate this thick, its front at `at`."""
        f = frame(way, up)
        bm = bmesh.new()
        bottom = [bm.verts.new((u, v, -thick)) for u, v in outline]
        top = [bm.verts.new((u, v, 0)) for u, v in outline]
        n = len(outline)
        bm.faces.new(top)
        bm.faces.new(bottom[::-1])
        for k in range(n):
            bm.faces.new((bottom[k], bottom[(k + 1) % n], top[(k + 1) % n], top[k]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        if bev:
            bm.normal_update()
            sharp = [e for e in bm.edges if e.calc_face_angle(0) > 0.5]
            bmesh.ops.bevel(bm, geom=sharp, offset=bev, segments=2, profile=0.5, affect="EDGES", clamp_overlap=True)
        bmesh.ops.triangulate(bm, faces=[x for x in bm.faces if len(x.verts) > 4])
        bm.verts.index_update()
        points = np.array([v.co for v in bm.verts]) @ f + np.array(at, float)
        faces = [[v.index for v in x.verts] for x in bm.faces]
        bm.free()
        self.put(points, faces, look, pair)

    def beam(self, at, half, look, way=FRONT, up=UP, bev=0.08, pair=False):
        """A block: half its width, height and depth, `at` its middle."""
        a, b, c = half
        self.prism([(-a, -b), (a, -b), (a, b), (-a, b)], np.array(at, float) + c * unit(way), way, 2 * c, look, up, min(bev, 0.45 * min(half)), pair)

    def sweep(self, points, r, look, seg=14, rib=0.0, pitch=0.35, pair=False, smooth=True):
        """A cable, hose or bar along these points. rib: how deep its ribs are."""
        line = np.array(curve([np.array(p, float) for p in points]) if smooth else points, float)
        size = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))))
        many = max(4, int(size[-1] / (pitch / 6 if rib else 0.22)))
        t = np.linspace(0, size[-1], many)
        line = np.stack([np.interp(t, size, line[:, k]) for k in range(3)], 1)
        ways = np.gradient(line, axis=0)
        ways /= np.linalg.norm(ways, axis=1)[:, None]
        u = frame(ways[0])[0]
        out, angle = [line[0]], np.arange(seg) * 2 * math.pi / seg
        for k in range(many):
            u = unit(u - (u @ ways[k]) * ways[k])
            v = np.cross(ways[k], u)
            now = r * (1 + rib * math.sin(t[k] / pitch * 2 * math.pi))
            out += list(line[k] + now * (np.outer(np.cos(angle), u) + np.outer(np.sin(angle), v)))
        out.append(line[-1])
        faces = [[0, 1 + (j + 1) % seg, 1 + j] for j in range(seg)]
        for k in range(many - 1):
            a, b = 1 + k * seg, 1 + (k + 1) * seg
            faces += [[a + j, a + (j + 1) % seg, b + (j + 1) % seg, b + j] for j in range(seg)]
        faces += [[len(out) - 1, 1 + (many - 1) * seg + j, 1 + (many - 1) * seg + (j + 1) % seg] for j in range(seg)]
        self.put(np.array(out), faces, look, pair)

    # ---- things made of them
    def screw(self, at, way=FRONT, r=0.2, look="steel", pair=False, stick=True):
        """With a hexagon hole, on a washer."""
        if stick:
            at, way = self.hit(at, way)

        def hexagon(angle, now):
            return np.ones(len(angle)) if now > r * 0.62 else np.cos(math.pi / 6) / np.cos((angle + math.pi / 6) % (math.pi / 3) - math.pi / 6)
        self.lathe([(r * 1.45, -0.15), (r * 1.45, 0.045), (r * 1.02, 0.045)], at, way, "cast", 24, 0.02, pair)
        self.lathe([(r, 0), (r, r * 0.75), (r * 0.6, r * 0.75), (r * 0.55, r * 0.2), (0, r * 0.2)], at, way, look, 24, 0.03, pair, hexagon)

    def screws(self, places, way=FRONT, r=0.2, look="steel", pair=False):
        for at in places:
            self.screw(at, way, r, look, pair)

    def around(self, at, way, many, off, r=0.17, look="steel", pair=False, start=0.3):
        """Screws in a circle, on a flat part."""
        f = frame(way)
        for u, v in ring(many, off, start):
            self.screw(np.array(at) + u * f[0] + v * f[1], way, r, look, pair, False)

    def lens(self, at, way=FRONT, r=1.5, out=0.9, trim="gun", glow="glow", kind="deep", teeth=True, pair=False, deep=1.2):
        """A camera. kind: deep, ring (lit round its rim), eye (a lit pupil) or dark."""
        self.lathe([(r * 1.2, -deep), (r * 1.2, 0.30 * out), (r * 1.08, 0.36 * out), (r * 1.08, 0.5 * out)], at, way, trim, 56, 0.06, pair)
        if teeth:
            self.lathe([(r * 1.06, 0.40 * out), (r * 1.13, 0.44 * out), (r * 1.13, 0.74 * out), (r * 1.06, 0.78 * out)], at, way, "gun" if trim != "gun" else "steel", 120, 0.02, pair,
                       lambda a, now: 1 - 0.035 * ((a * 40 / (2 * math.pi)) % 1 < 0.45))
        self.lathe([(r * 1.04, 0.45 * out), (r * 1.04, out), (r * 0.90, out), (r * 0.84, 0.72 * out), (r * 0.84, 0.50 * out), (r * 0.66, 0.42 * out), (r * 0.64, 0.24 * out),
                    (r * 0.50, 0.18 * out), (r * 0.47, -0.05), (r * 0.36, -0.10), (r * 0.34, -0.30), (0, -0.30)], at, way, trim, 56, 0.045, pair)
        f = frame(way)
        if kind == "ring":
            self.lathe([(r * 0.80, 0.50 * out), (r * 0.80, 0.56 * out), (r * 0.70, 0.56 * out), (r * 0.70, 0.45 * out)], at, way, glow, 48, 0.02, pair)
        if kind == "eye":
            self.lathe([(r * 0.33, -0.28), (r * 0.30, 0.0), (r * 0.18, 0.10), (0, 0.13)], at, way, glow, 32, 0.03, pair)
        if kind in ("deep", "ring"):
            self.lathe([(r * 0.20, -0.3), (r * 0.18, -0.2), (0, -0.15)], at, way, glow, 24, 0.02, pair)
        # its inner lens, purple of its coating, and the one in front
        self.lathe([(0, 0.02), (r * 0.46, 0.02), (r * 0.46, 0.08), (r * 0.25, 0.08 + 0.09 * r), (0, 0.08 + 0.13 * r)], np.array(at) + 0.12 * f[2], way, "glass", 40, 0.02, pair)
        top = 0.17 * r
        dome = [(r * 0.85 * math.cos(t), 0.66 * out + top * math.sin(t)) for t in np.linspace(0, math.pi / 2, 9)]
        self.lathe([(0, 0.58 * out), (r * 0.85, 0.58 * out), *dome[:-1], (0, dome[-1][1])], at, way, "glass", 48, 0.0, pair)

    def hood(self, at, way, r, long, look="gun", pair=False):
        """A shade over a lens."""
        f = frame(way)
        a = np.linspace(math.radians(-8), math.radians(188), 15)
        outline = [(r * 1.36 * math.cos(t), r * 1.36 * math.sin(t)) for t in a] + [(r * 1.20 * math.cos(t), r * 1.20 * math.sin(t)) for t in a[::-1]]
        self.prism(outline, np.array(at) + long * f[2], way, long + 0.8, look, bev=0.04, pair=pair)

    def visor(self, at, half, way=FRONT, look="gun", glow=None, many=0, corner=0.35, deep=0.6, pair=False, up=UP):
        """Dark glass in a frame, with lights behind it if wanted."""
        a, b = half
        c = min(corner, 0.8 * min(half))
        f = frame(way, up)
        at = np.array(at, float)

        def outline(x, y, c):
            return [(-x + c, -y), (x - c, -y), (x, -y + c), (x, y - c), (x - c, y), (-x + c, y), (-x, y - c), (-x, -y + c)]
        self.prism(outline(a + 0.28, b + 0.28, c), at, way, deep, look, up, 0.09, pair)
        self.prism(outline(a, b, c * 0.8), at + 0.05 * f[2], way, 0.3, "screen", up, 0.05, pair)
        for k in range(many):
            u = (k + 0.5) / many * 2 * (a - 0.3) - (a - 0.3)
            self.lathe([(0.55 * min(b, 0.4), 0.0), (0.5 * min(b, 0.4), 0.09), (0, 0.10)], at + u * f[0] + 0.03 * f[2], way, glow or "glow", 24, 0.02, pair)

    def vent(self, at, half, way=FRONT, look="gun", slats=5, lean=0.5, deep=0.7, pair=False, up=UP, upright=False, screws=True):
        """Slats in a frame."""
        a, b = half
        f = frame(way, up)
        at = np.array(at, float)
        e = 0.22
        for u, v, x, y in ((0, b, a + e, e), (0, -b, a + e, e), (a, 0, e, b + e), (-a, 0, e, b + e)):
            self.beam(at + u * f[0] + v * f[1] - 0.15 * f[2], (x, y, 0.32), look, way, up, 0.06, pair)
        self.beam(at - (deep + 0.05) * f[2], (a, b, 0.1), "gun", way, up, 0, pair)
        for k in range(slats):
            t = (k + 0.5) / slats * 2 - 1
            if upright:
                self.beam(at + t * a * f[0] - 0.25 * f[2], (0.05, b, 0.35), look, f[2] + lean * f[0], up, 0.02, pair)
            else:
                self.beam(at + t * b * f[1] - 0.25 * f[2], (a, 0.05, 0.35), look, f[2] - lean * f[1], f[1], 0.02, pair)
        if screws:
            for u, v in ((a, b), (-a, b), (a, -b), (-a, -b)):
                self.screw(at + u * f[0] + v * f[1] + 0.17 * f[2], way, 0.10, "steel", pair, False)

    def fan(self, at, way, r, look="gun", pair=False, blades=7):
        f = frame(way)
        at = np.array(at, float)
        self.lathe([(r * 1.18, -0.9), (r * 1.18, 0.25), (r, 0.25), (r * 0.96, -0.55), (0, -0.55)], at, way, look, 56, 0.07, pair)
        for k in range(blades):
            a = 2 * math.pi * k / blades
            u = math.cos(a) * f[0] + math.sin(a) * f[1]
            self.beam(at + 0.58 * r * u - 0.2 * f[2], (0.36 * r, 0.24 * r, 0.03), "steel", f[2] + 0.75 * np.cross(f[2], u), np.cross(f[2], u), 0.01, pair)
        self.lathe([(r * 0.30, -0.5), (r * 0.30, 0.05), (r * 0.2, 0.12), (0, 0.12)], at, way, "steel", 32, 0.05, pair)
        for now in (0.45, 0.72, 0.97):                       # its guard
            self.sweep([at + now * r * (math.cos(t) * f[0] + math.sin(t) * f[1]) + 0.27 * f[2] for t in np.linspace(0, 2 * math.pi, 40)], 0.05, "steel", 8, pair=pair, smooth=False)
        for k in range(4):
            u = math.cos(k * math.pi / 2 + 0.785) * f[0] + math.sin(k * math.pi / 2 + 0.785) * f[1]
            self.sweep([at + 0.2 * r * u + 0.27 * f[2], at + 1.05 * r * u + 0.27 * f[2]], 0.05, "steel", 8, pair=pair, smooth=False)

    def hub(self, at, way, r, look="cast", pair=False, many=6, inner="steel", out=0.8):
        """A round joint with screws, where an ear or arm turns."""
        f = frame(way)
        self.lathe([(r, -1.0), (r, 0.45 * out), (r * 0.9, 0.55 * out), (r * 0.66, 0.55 * out), (r * 0.62, 0.30 * out), (r * 0.48, 0.30 * out)], at, way, look, 56, 0.06, pair)
        self.lathe([(r * 0.5, 0), (r * 0.46, 0.7 * out), (r * 0.36, out), (r * 0.16, out), (r * 0.14, 0.75 * out), (0, 0.75 * out)], at, way, inner, 48, 0.06, pair)
        if many:
            self.around(np.array(at) + 0.55 * out * f[2], way, many, r * 0.78, 0.07 * r + 0.04, pair=pair)

    def cable(self, points, r=0.16, look="wire3", pair=False, plugs=True, rib=0.0):
        """With a plug on both ends, so it goes in somewhere."""
        self.sweep(points, r, look, 12, rib, 2.2 * r, pair)
        if plugs:
            for a, b in ((points[0], points[1]), (points[-1], points[-2])):
                way = unit(np.array(b, float) - np.array(a, float))
                self.lathe([(r * 1.9, -0.25), (r * 1.9, 0.30), (r * 1.4, 0.45), (r * 1.4, 0.62), (r * 0.9, 0.66)], a, way, "steel", 6 if r > 0.2 else 16, 0.03, pair)

    def piston(self, a, b, r=0.3, pair=False, look="gun"):
        a, b = np.array(a, float), np.array(b, float)
        way, long = unit(b - a), np.linalg.norm(b - a)
        self.lathe([(0, 0), (r, 0), (r, long * 0.55), (r * 1.15, long * 0.55), (r * 1.15, long * 0.62), (r * 0.6, long * 0.64)], a, way, look, 28, 0.04, pair)
        self.lathe([(r * 0.52, long * 0.5), (r * 0.52, long)], a, way, "chrome", 24, 0, pair)
        for p in (a, b):
            side = frame(way)[0]
            self.lathe([(0, -r * 1.2), (r * 1.1, -r * 1.2), (r * 1.1, r * 1.2), (0, r * 1.2)], p, side, "cast", 24, 0.05, pair)

    def aerial(self, at, to, r=0.07, look="gun", spring=True, pair=False, tip="rubber"):
        at, to = np.array(at, float), np.array(to, float)
        way = unit(to - at)
        self.lathe([(0.42, -0.4), (0.42, 0.22), (0.3, 0.3), (0.26, 0.6), (0, 0.6)], at, way, "steel", 24, 0.05, pair)
        if spring:
            self.sweep([at, at + 1.7 * way], 0.19, "steel", 14, 0.22, 0.13, pair, False)
        self.sweep([at + 0.4 * way, to], r, look, 10, pair=pair, smooth=False)
        self.lathe([(0, -0.35), (r * 2.1, -0.35), (r * 2.1, 0.1), (r * 1.2, 0.25), (0, 0.25)], to, way, tip, 16, 0.04, pair)

    def handle(self, a, b, high, up=UP, r=0.28, look="steel", pair=False):
        a, b, up = np.array(a, float), np.array(b, float), unit(up)
        c = (b - a) * 0.12
        self.sweep([a - 0.3 * up, a + 0.55 * high * up, a + c + high * up, b - c + high * up, b + 0.55 * high * up, b - 0.3 * up], r, look, 16, pair=pair)
        for p in (a, b):
            self.lathe([(r * 2.1, -0.3), (r * 2.1, 0.16), (r * 1.4, 0.28), (r * 1.1, 0.28)], p, up, "cast", 28, 0.04, pair)

    def beacon(self, at, way=UP, r=0.6, look="red", high=1.0, pair=False):
        """A lamp under a glass, in a cage of two bars."""
        f = frame(way)
        at = np.array(at, float)
        self.lathe([(r * 1.35, -0.5), (r * 1.35, 0.2), (r * 1.1, 0.32), (r, 0.32)], at, way, "gun", 36, 0.05, pair)
        self.lathe([(r * 0.45, 0.2), (r * 0.45, high * 0.7), (0, high * 0.85)], at, way, look, 24, 0.1, pair)
        dome = [(r * math.cos(t), high - r * 0.8 + r * 0.8 * math.sin(t)) for t in np.linspace(0, math.pi / 2, 8)]
        self.lathe([(0, 0.25), (r, 0.25), *dome[:-1], (0, dome[-1][1])], at, way, "glass", 36, 0, pair)
        for u in (f[0], f[1]):
            e = r * 1.2
            self.sweep([at + e * u + 0.2 * f[2], at + e * u + (high - 0.4 * r) * f[2], at + 0.55 * e * u + (high + 0.16) * f[2], at - 0.55 * e * u + (high + 0.16) * f[2], at - e * u + (high - 0.4 * r) * f[2], at - e * u + 0.2 * f[2]], 0.05, "steel", 8, pair=pair)

    def lamp(self, at, way=FRONT, r=0.8, pair=False, look="lamp"):
        """A headlight: a shiny bowl, a bulb and ribbed glass."""
        self.lathe([(r * 0.7, -0.8), (r * 1.14, -0.3), (r * 1.14, 0.42), (r, 0.42), (r * 0.95, 0.3), (r * 0.55, -0.25), (0, -0.35)], at, way, "chrome", 48, 0.05, pair)
        self.lathe([(r * 0.2, -0.3), (r * 0.2, 0), (0, 0.08)], at, way, look, 20, 0.05, pair)
        self.lathe([(0, 0.26), (r * 0.97, 0.26), (r * 0.97, 0.34), (r * 0.6, 0.46), (0, 0.50)], at, way, "glass", 48, 0.02, pair)

    def leds(self, places, way=FRONT, r=0.13, look="glow", stick=True):
        for at in places:
            at, now = self.hit(at, way) if stick else (at, way)
            self.lathe([(r * 1.7, -0.1), (r * 1.7, 0.08), (r * 1.1, 0.08), (r * 1.1, 0.02)], at, now, "gun", 20, 0.02)
            self.lathe([(r, 0), (r, 0.06), (r * 0.7, 0.13), (0, 0.15)], at, now, look, 20, 0.03)

    def plate(self, at, half, way, look="steel", up=UP, screws=True, pair=False, high=0.08):
        """A cover screwed on; at: on the body."""
        f = frame(way, up)
        a, b = half
        self.beam(np.array(at, float) + (high - 0.25) * f[2], (a, b, 0.25), look, way, up, 0.05, pair)
        if screws:
            for u, v in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                self.screw(np.array(at) + u * (a - 0.27) * f[0] + v * (b - 0.27) * f[1] + high * f[2], way, 0.10, "steel", pair, False)

    def fins(self, at, half, way, many=7, look="cast", up=UP, pair=False, high=0.7):
        """A heat sink."""
        f = frame(way, up)
        a, b = half
        self.beam(np.array(at, float), (a, b, 0.15), look, way, up, 0.05, pair)
        for k in range(many):
            u = ((k + 0.5) / many * 2 - 1) * a
            self.beam(np.array(at) + u * f[0] + (high / 2 + 0.1) * f[2], (0.07, b * 0.96, high / 2), look, way, up, 0.03, pair)

    def socket(self, at, way, r=0.6, pair=False, pins=5):
        """Where something can be plugged in."""
        f = frame(way)
        self.lathe([(r * 1.5, -0.4), (r * 1.5, 0.1), (r * 1.15, 0.1), (r * 1.15, 0.5), (r, 0.5), (r * 0.95, 0.0), (0, 0.0)], at, way, "steel", 40, 0.04, pair)
        for u, v in ring(pins, r * 0.5):
            self.lathe([(0.07, 0), (0.07, 0.3), (0, 0.33)], np.array(at) + u * f[0] + v * f[1], way, "brass", 10, 0.02, pair)
        self.around(np.array(at) + 0.1 * f[2], way, 4, r * 1.33, 0.06, pair=pair, start=0.785)

    def neck(self, r=3.4, kind="bellows", at=(0, 0.6), low=None, foot="gun"):
        """What it stands on, ending in the foot that goes on a drone."""
        z = (self.low if low is None else low)
        x, y = at
        base = np.array((x, y, z - 3.0))
        self.lathe([(0, -0.1), (r * 1.32, -0.1), (r * 1.32, 0.35), (r * 1.22, 0.55), (r * 1.22, 0.85), (r * 1.05, 0.85), (r * 1.05, 0.6), (0, 0.6)], base, UP, foot, 72, 0.07)
        self.around(base + (0, 0, 0.85), UP, 10, r * 1.135, 0.10)
        if kind == "bellows":
            self.lathe([(r * (0.98 if k % 2 else 0.84), 0.5 + k * 0.27) for k in range(17)], base, UP, "rubber", 64, 0.09)
        elif kind == "pistons":
            self.lathe([(r * 0.42, 0.5), (r * 0.42, 2.0), (r * 0.55, 2.1), (r * 0.55, 4.6)], base, UP, "steel", 48, 0.06)
            for u, v in ring(4, r * 0.80, 0.785):
                self.piston(base + (u, v, 0.75), base + (u * 0.92, v * 0.92, 4.2), 0.32)
            for k, a in enumerate((0.1, 1.6, 2.2, 3.4, 4.8)):
                u, v = r * 0.62 * math.cos(a), r * 0.62 * math.sin(a)
                self.sweep([base + (u, v, 0.5), base + (u * 1.25, v * 1.25, 1.8), base + (u, v, 4.4)], 0.13, f"wire{k}")
        elif kind == "joint":
            self.lathe([(r * 0.9, 0.5), (r * 0.72, 1.3), (r * 0.5, 1.6), (r * 0.4, 1.9)], base, UP, "cast", 64, 0.08)
            dome = [(r * 0.62 * math.cos(t), 2.7 + r * 0.62 * math.sin(t)) for t in np.linspace(-1.1, 1.5, 14)]
            self.lathe(dome, base, UP, "chrome", 64, 0)
            for u, v in ring(3, r * 0.72, 0.5):
                self.sweep([base + (u, v, 0.8), base + (u * 1.25, v * 1.25, 2.3), base + (u * 0.9, v * 0.9, 4.4)], 0.20, "rubber", 12, 0.12, 0.3)
        elif kind == "stack":
            for k in range(5):
                self.lathe([(r * 0.6, 0.55 + 0.72 * k), (r * 0.92, 0.55 + 0.72 * k), (r * 0.92, 0.95 + 0.72 * k), (r * 0.6, 0.95 + 0.72 * k), (r * 0.6, 1.3 + 0.72 * k)], base, UP, "cast" if k % 2 else "steel", 64, 0.07)
            self.sweep([base + (0, r * 0.9, 0.6), base + (0, r * 1.3, 2.3), base + (0, r * 0.8, 4.4)], 0.3, "rubber", 14, 0.12, 0.35)

    # ---- and turn it into things
    def finish(self):
        for name, parts in self.made.items():
            data = bpy.data.meshes.new(name)
            points = np.concatenate([p for p, _, _ in parts])
            faces, start = [], 0
            for p, f, _ in parts:
                faces += [[i + start for i in one] for one in f]
                start += len(p)
            data.from_pydata(points.tolist(), [], faces)
            data.update()
            data.polygons.foreach_set("use_smooth", np.ones(len(faces), bool))
            data.set_sharp_from_angle(angle=math.radians(38))
            if any(n is not None for _, _, n in parts):
                normals = np.concatenate([n if n is not None else np.zeros_like(p) for p, _, n in parts])     # none: Blender works it out
                loops = np.empty(len(data.loops), np.int32)
                data.loops.foreach_get("vertex_index", loops)
                data.normals_split_custom_set(normals[loops].tolist())
            data.materials.append(self.look(name))
            thing = bpy.data.objects.new(name, data)
            bpy.context.scene.collection.objects.link(thing)
            thing["glass"] = name == "glass"
        print("#", self.name, {n: sum(len(p) for p, _, _ in parts) for n, parts in self.made.items()}, flush=True)
