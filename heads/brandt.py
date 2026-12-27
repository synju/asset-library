"""Brandt: our own cyborg, an old soldier with a shaved head whose left side is machine.

    blender -b --factory-startup -P brandt.py -- face OUT       the reshaped face in clay
    blender -b --factory-startup -P brandt.py -- torn OUT       with his machine side, unpainted
    blender -b --factory-startup -P brandt.py -- draft OUT      painted, a little coarser
    blender -b --factory-startup -P brandt.py -- save OUT       makes brandt.blend and brandt.glb, 25 mm high

Starts from the realistic head in base/ (Blender Studio's Human Base Meshes, CC0).
Centimetres, 0 between the eyes: x to his left, y backwards, z up.
"""

import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sculpt import add, both, cut, mesh, noise, rod  # noqa: E402
from sculpt import ball as egg  # noqa: E402

BASE = HERE / "base" / "human_base_meshes_bundle.blend"
MIDDLE = np.array((1.786, -0.125, 0.766))

# Where the face is pushed: middle, how wide, which way (cm). x > 0 counts for both sides.
PUSH = (((0.0, -1.9, 1.7), (2.2, 1.6, 0.8), (0, -0.42, -0.10)),       # brow
        ((3.0, -1.5, 1.6), (1.7, 1.6, 0.8), (0, -0.38, -0.32)),
        ((5.4, 1.5, -7.0), (1.9, 2.8, 2.1), (0.75, 0, -0.15)),        # corner of the jaw
        ((2.0, -1.5, -10.6), (1.9, 1.7, 1.5), (0.40, -0.50, -0.30)),  # chin
        ((4.9, -0.6, -5.4), (1.4, 1.9, 1.7), (-0.50, 0.30, 0)),       # hollow cheek
        ((5.3, -0.2, -2.2), (1.4, 1.8, 0.9), (0.42, -0.30, 0.05)),    # cheekbone
        ((0.0, -3.0, -1.1), (0.7, 1.2, 0.9), (0.20, -0.45, 0)),       # bridge, broken once
        ((1.2, -3.0, -3.7), (0.8, 1.2, 0.8), (0.24, 0, 0)),           # nostrils
        ((0.0, -3.6, -3.4), (0.9, 1.2, 0.9), (0, -0.10, -0.28)),      # tip
        ((0.0, -2.9, -6.7), (2.4, 1.0, 0.7), (0, 0.22, 0)),           # thinner lips
        ((2.7, -1.5, -6.9), (0.8, 1.2, 0.7), (0, 0.05, -0.28)),       # corners down
        ((3.1, -1.4, 1.0), (1.4, 1.0, 0.45), (0, -0.05, -0.20)),      # heavy lids
        ((4.8, 4.0, -13.0), (3.2, 5.0, 3.5), (0.7, 0, 0)))            # neck

# Wrinkles: depth, width, points. The third number of a line says on which side: 0 both.
LINES = [(0.15, 0.13, 0, ((1.5, -3.0, -3.3), (2.4, -2.4, -4.7), (3.1, -1.9, -6.6), (3.2, -1.5, -7.9))),
         (0.10, 0.10, 0, ((1.2, -1.9, -0.9), (2.2, -1.5, -1.75), (3.6, -1.2, -1.95), (4.6, -0.4, -1.5))),
         (0.07, 0.08, 0, ((1.6, -2.0, -1.5), (2.8, -1.6, -2.45), (4.2, -1.1, -2.6))),
         (0.13, 0.12, 0, ((0.42, -2.6, 0.7), (0.50, -2.6, 1.7), (0.75, -2.4, 2.6))),
         (0.08, 0.10, 0, ((0.0, -2.9, -0.15), (0.8, -2.4, 0.0))),
         (0.08, 0.10, 0, ((0.0, -2.5, -8.5), (1.2, -2.2, -8.7), (1.9, -1.8, -9.1)))]
LINES += [(0.075 - 0.009 * k, 0.17, 0, ((0.0, -2.2, z), (1.8, -2.1, z + 0.28), (3.6, -1.3, z + 0.10), (5.0, 0.0, z - 0.4)))
          for k, z in enumerate((3.2, 4.15, 5.1, 6.0))]
LINES += [(0.075, 0.07, 0, ((4.75, -0.3, 0.05 + 0.1 * k), (5.6, 0.5, 0.25 + 0.55 * k), (6.2, 1.5, 0.35 + 0.95 * k))) for k in (-1, 0, 1)]
# A scar down over his right eyebrow and cheek.
SCAR = ((-2.2, -2.0, 4.6), (-2.7, -2.0, 2.9), (-3.0, -1.9, 1.5))
SCAR_2 = ((-3.7, -1.3, -1.8), (-4.2, -1.1, -3.2), (-4.1, -1.0, -4.9))


def ramp(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def line(p, points):
    """How far p is from a line through these points."""
    best = np.full(len(p), 1e9, np.float32)
    for a, b in zip(points[:-1], points[1:]):
        a, b = np.array(a, np.float32), np.array(b, np.float32)
        t = np.clip((p - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
        best = np.minimum(best, np.linalg.norm(p - a - t[:, None] * (b - a), axis=1))
    return best


def get(mesh, what="co"):
    out = np.empty(len(mesh.vertices) * 3, np.float32)
    (mesh.vertices if what == "co" else mesh.vertex_normals).foreach_get("co" if what == "co" else "vector", out)
    return out.reshape(-1, 3)


def put(mesh, points):
    mesh.vertices.foreach_set("co", points.astype(np.float32).ravel())
    mesh.update()


def finer(thing, times):
    if times:
        more = thing.modifiers.new("Finer", "SUBSURF")
        more.levels = more.render_levels = times
    made = bpy.data.meshes.new_from_object(thing.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    thing.modifiers.clear()
    thing.data = made


def face(times):
    """His whole head as if nothing had happened to it."""
    name = "GEO-head_sculpting_realistic"
    with bpy.data.libraries.load(str(BASE)) as (_, wanted):
        wanted.objects = [name]
    thing = wanted.objects[0]
    bpy.context.scene.collection.objects.link(thing)
    for m in thing.modifiers:
        m.levels = m.render_levels = m.total_levels
    bpy.context.view_layer.update()
    place = np.array(thing.matrix_world)
    finer(thing, 0)
    thing.parent = None
    thing.matrix_world.identity()
    thing.name = "Skin"
    p = ((get(thing.data) @ place[:3, :3].T + place[:3, 3]) - MIDDLE) * 100
    start = p.copy()
    for at, wide, way in PUSH:
        for side in ((1, -1) if at[0] else (1,)):
            q = (start - np.array(at) * (side, 1, 1)) / wide
            p += np.exp(-(q * q).sum(1))[:, None] * np.array(way) * (side, 1, 1)
    # The shoulders come in, so that it is a neck all the way down.
    from_ = p[:, :2] - np.array((0.0, 5.4))
    away = np.linalg.norm(from_, axis=1)
    less = np.where(away > 6.3, (6.3 + (away - 6.3) * 0.10) / np.maximum(away, 1e-6), 1.0)
    much = ramp((-8.5 - p[:, 2]) / 3.0)
    p[:, :2] = np.array((0.0, 5.4)) + from_ * (1 + (less - 1) * much)[:, None]
    put(thing.data, p)
    bpy.context.view_layer.update()
    finer(thing, times)
    p, n = get(thing.data).astype(np.float32), get(thing.data, "normal")
    q = np.stack((np.abs(p[:, 0]), p[:, 1], p[:, 2]), 1)
    bend = np.stack([noise(p, 1.3, 30 + k) for k in range(3)], 1) * 0.13      # nobody is the same on both sides
    up = np.zeros(len(p), np.float32)
    for deep, wide, _, points in LINES:
        d = line(q + bend, points) / wide
        up -= deep * (np.exp(-d * d) - 0.35 * np.exp(-((d - 2.0) / 1.0) ** 2))
    d = np.minimum(line(p + bend, SCAR), line(p + bend, SCAR_2)) / 0.13
    up -= 0.12 * np.exp(-d * d) - 0.07 * np.exp(-((d - 1.8) / 0.7) ** 2)
    bags = (q - np.array((3.1, -1.5, -1.35), np.float32)) / np.array((1.3, 1.0, 0.45), np.float32)
    up += 0.13 * np.exp(-(bags ** 2).sum(1))
    up += 0.035 * noise(p, 0.9, 41) + 0.014 * noise(p, 0.28, 42)
    put(thing.data, p + n * up[:, None])
    thing.data.polygons.foreach_set("use_smooth", np.ones(len(thing.data.polygons), bool))
    return thing


def torn(p):
    """Below 0 where the skin is gone, about in cm: his left side, from the temple to the jaw."""
    d = egg(p, (5.6, -0.6, 0.4), (3.9, 4.6, 3.3))
    d = add(d, egg(p, (6.4, 1.6, -5.2), (3.1, 4.6, 4.3)), 1.2)
    for a, b, r in (((4.0, -1.6, 2.6), (2.2, -1.2, 7.6), 0.42), ((5.4, -0.4, 2.8), (4.3, 1.0, 9.4), 0.46), ((6.4, 1.6, 2.6), (6.3, 4.2, 8.4), 0.36)):
        d = add(d, rod(p, a, b, r, 0.10), 0.5)            # three claws went up over his head
    return d + 0.30 * noise(p, 1.1, 3) + 0.14 * noise(p, 0.42, 4) + 0.05 * noise(p, 0.16, 5)


def tear(thing):
    """Takes the skin away, with a thick ragged edge that goes down to the metal."""
    p, n = get(thing.data), get(thing.data, "normal")
    t = torn(p)
    fibre = 0.10 * noise(p * (1, 1, 0.5), 0.22, 7) + 0.05 * noise(p, 0.10, 8)
    down = 0.62 * ramp(-t / 0.42) + fibre * ramp(-t / 0.25)
    lip = 0.13 * np.exp(-((t - 0.10) / 0.16) ** 2)                       # swollen and curling up
    put(thing.data, p + n * (lip - down)[:, None])
    keep = thing.data.attributes.new("torn", "FLOAT", "POINT")
    keep.data.foreach_set("value", t)
    drop(thing, t < -0.85)
    import bmesh
    b = bmesh.new()
    b.from_mesh(thing.data)
    bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=NECK, plane_no=(0, 0, 1), clear_inner=True)
    b.to_mesh(thing.data)
    b.free()


NECK = (0, 3.0, -14.9)


def drop(thing, gone):
    import bmesh
    b = bmesh.new()
    b.from_mesh(thing.data)
    b.verts.ensure_lookup_table()
    bmesh.ops.delete(b, geom=[b.verts[k] for k in np.flatnonzero(gone)], context="VERTS")
    b.to_mesh(thing.data)
    b.free()


class Shell:
    """How far a point is from his face, with the features smoothed away: what the machine follows."""

    LOW, STEP, MANY = np.array((-2.0, -6.0, -14.0), np.float32), 0.25, (52, 72, 108)

    def __init__(self, thing):
        import bmesh
        from mathutils.bvhtree import BVHTree
        b = bmesh.new()
        b.from_mesh(thing.data)
        for _ in range(60):
            bmesh.ops.smooth_vert(b, verts=b.verts, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
        b.normal_update()
        tree = BVHTree.FromBMesh(b)
        b.free()
        self.value = np.empty(self.MANY, np.float32)
        for k in np.ndindex(self.MANY):
            at = Vector((self.LOW + np.array(k) * self.STEP).tolist())
            near, normal, _, far = tree.find_nearest(at)
            self.value[k] = math.copysign(far, (at - near).dot(normal))
        grid = self.LOW + np.stack(np.meshgrid(*(np.arange(m) for m in self.MANY), indexing="ij"), -1).astype(np.float32) * self.STEP
        self.value = add(self.value, egg(grid, (3.2, 1.3, 0.0), (1.9, 2.45, 1.6)), 0.5)      # the eye socket, filled

    def __call__(self, p):
        q = (p - self.LOW) / self.STEP
        inside = np.clip(q, 0, np.array(self.MANY) - 1.001)
        k = inside.astype(np.int64)
        f = (inside - k).astype(np.float32)
        out = np.zeros(p.shape[:-1], np.float32)
        for c in np.ndindex(2, 2, 2):
            w = np.prod([f[..., m] if c[m] else 1 - f[..., m] for m in range(3)], axis=0)
            out += w * self.value[k[..., 0] + c[0], k[..., 1] + c[1], k[..., 2] + c[2]]
        return out + np.linalg.norm(q - inside, axis=-1) * self.STEP

    def slope(self, p):
        e = np.eye(3, dtype=np.float32) * 0.2
        g = np.stack([self(p + e[k]) - self(p - e[k]) for k in range(3)], -1)
        return g / (np.linalg.norm(g, axis=-1, keepdims=True) + 1e-6)

    def on(self, at, high):
        """The nearest place this high above his face, and which way is out there."""
        at = np.array(at, np.float32)[None]
        for _ in range(8):
            at = at - self.slope(at) * (self(at) - high)[:, None]
        return at[0], self.slope(at)[0]


# Pipes: how thick, how high, points. Everything stays UNDER, below where his skin would be.
PIPES = ((0.27, -0.63, ((4.9, -0.9, 1.9), (5.3, 0.6, 5.0), (5.5, 3.0, 7.8), (5.2, 6.0, 9.4), (4.2, 9.5, 9.6), (3.6, 12.0, 7.0))),
         (0.22, -0.58, ((6.3, 1.2, 2.0), (6.8, 3.2, 4.8), (7.0, 6.0, 6.0), (6.6, 9.5, 6.0), (5.8, 12.0, 3.5))),
         (0.20, -0.56, ((3.4, -1.7, 2.0), (2.9, -1.7, 4.2), (2.1, -1.4, 6.4), (1.3, 0.0, 8.8), (1.0, 2.5, 10.6))),
         (0.32, -0.68, ((5.2, 0.2, -6.6), (5.4, 1.6, -9.6), (5.3, 3.0, -11.6), (5.8, 4.2, -14.5))),
         (0.26, -0.62, ((6.8, 3.4, -6.0), (6.6, 4.8, -9.0), (6.2, 6.4, -11.5), (6.4, 7.4, -14.5))),
         (0.17, -0.53, ((4.2, -1.2, -3.4), (3.2, -2.1, -4.7), (2.6, -2.6, -6.2))),
         (0.15, -0.51, ((4.4, -1.0, -3.9), (3.6, -1.7, -5.6), (3.5, -1.6, -8.2))))
PISTONS = (((4.9, -0.5, -2.1), (6.0, 1.7, -7.4), 0.29), ((7.3, 3.0, 1.2), (6.9, 3.0, -3.0), 0.24), ((6.5, 3.6, -6.9), (3.4, -1.7, -10.3), 0.30))

LENS = np.array((3.25, -0.95, 0.05), np.float32)
AHEAD = np.array((0.16, -1.0, 0.0), np.float32) / np.hypot(0.16, 1.0)
SECOND = np.array((5.2, 0.25, 1.25), np.float32)
HINGE = np.array((6.6, 4.1, -4.3), np.float32)


def round_(p, at, way):
    """(how far along, how far from) a line."""
    q = p - at
    along = q @ np.asarray(way, np.float32)
    return along, np.sqrt(np.maximum((q * q).sum(-1) - along * along, 0) + 1e-9)


def disc(along, away, a, b, r, inner=None):
    d = np.maximum(np.maximum(a - along, along - b), away - r)
    return d if inner is None else np.maximum(d, inner - away)


def machine(shell):
    """[(name, shape, box, colour, roughness)] of everything under the skin."""
    def bone(p):
        """The dark steel plates, each at its own height."""
        h = shell(p)
        x, y, z = p[..., 0], p[..., 1], p[..., 2]
        plate = lambda high, thick, where: both(np.maximum(h - high, high - thick - h), where, 0.09)
        brow = plate(-0.36, 0.75, np.maximum(1.55 + 0.12 * x - z, y - 2.0))
        dome = plate(-0.52, 0.6, 3.35 - z + 0.15 * x)
        temple = plate(-0.46, 0.7, np.maximum(np.maximum(-1.4 - z + 0.1 * y, z - 3.75 - 0.15 * x), 2.25 - y))
        cheek = plate(-0.38, 0.7, np.maximum(np.maximum(-3.75 + 0.22 * y - z, z + 1.62 + 0.12 * y), y - 4.4))
        nose = plate(-0.55, 0.6, np.maximum(x - 2.05, -1.8 - z))
        jaw = plate(-0.40, 0.8, np.maximum(z + 6.35 - 0.22 * y, y - 5.5))
        socket = plate(-0.95, 0.7, np.maximum(np.maximum(np.abs(z) - 1.9, y - 2.6), 2.5 - x))
        d = np.minimum.reduce([brow, dome, temple, cheek, nose, jaw, socket])
        lines = np.minimum(np.abs(y - 0.55 - 0.3 * z) + np.where(z > 1.6, 0, 9), np.abs(z + 8.0 - 0.25 * y))
        lines = np.minimum(lines, np.abs(y - 3.9 + 0.2 * z) + np.where((z > -1.3) & (z < 3.8), 0, 9))
        d = cut(d, np.maximum(lines - 0.05, -h - 0.62), 0.05)
        for k in range(4):                                  # vents in the temple
            d = cut(d, rod(p, (7.6, 3.1 + 0.42 * k, 0.1), (7.9, 3.35 + 0.42 * k, 2.2), 0.10), 0.04)
        cell = np.stack((x * 0.0 + np.floor(y / 1.05), np.floor((z + 0.3 * np.floor(y / 1.05)) / 0.72)), -1)
        some = (np.sin(cell[..., 0] * 127.1 + cell[..., 1] * 311.7) * 43758.5) % 1
        inner = np.maximum(np.abs(y / 1.05 - cell[..., 0] - 0.5) * 1.05 - 0.16 - 0.24 * some, np.abs((z + 0.3 * cell[..., 0]) / 0.72 - cell[..., 1] - 0.5) * 0.72 - 0.27 + 0.16 * some)
        d = add(d, np.maximum(np.maximum(d - 0.09, inner), 0.62 - some), 0.02)
        slot = np.abs(((z + 0.12 * y) / 0.27) % 1 - 0.5) * 0.27 - 0.075                 # cooling fins
        fins = np.maximum(np.maximum(np.abs(y - 4.5) - 0.9, np.abs(z - 0.7) - 1.5), np.maximum(h + 0.27, -h - 0.9))
        d = np.minimum(d, np.maximum(fins, slot))
        for a, b, r in rods:
            out_a, out_b = shell.slope(a[None])[0], shell.slope(b[None])[0]
            for lift in (0.0, 0.35, 0.7):
                d = cut(d, rod(p, a + lift * out_a, b + lift * out_b, r + 0.16), 0.05)
        for points, r in pipe_lines[:3] + pipe_lines[5:]:
            d = cut(d, follow(p, points)[0] - r - 0.20, 0.05)
        for (at, way), size, _ in COGS:
            along, away = round_(p, at, way)
            d = cut(d, np.maximum(away - size - 0.18, -0.5 - along), 0.05)
        away = round_(p, LENS, AHEAD)[1]
        d = cut(d, away - 1.62, 0.08)
        return d + 0.012 * noise(p, 0.35, 51)

    def core(p):
        """Behind the plates: black, full of ribs and little blocks."""
        h = shell(p)
        q = np.floor(p / 0.55)
        blocks = (np.sin(q[..., 0] * 12.9 + q[..., 1] * 78.2 + q[..., 2] * 37.7) * 43758.5) % 1
        return h + 1.40 - 0.14 * blocks - 0.06 * np.sin(p[..., 2] * 14)

    def eye(p):
        along, away = round_(p, LENS, AHEAD)
        d = disc(along, away, -2.0, 0.10, 1.50, 1.18)
        d = np.minimum(d, disc(along, away, -2.0, 0.42, 1.24, 0.98))
        d = np.minimum(d, disc(along, away, -2.0, 0.10, 1.05, 0.72))
        turn = np.arctan2((p - LENS)[..., 2], (p - LENS)[..., 0])
        d = cut(d, np.maximum(np.maximum(np.abs(away - 1.40) - 0.10, 0.02 - along), np.cos(turn * 24) * 0.05), 0.02)
        a2, r2 = round_(p, SECOND, AHEAD)
        return np.minimum(d, disc(a2, r2, -1.4, 0.32, 0.52, 0.34)) - 0.025

    def glass(p):
        a2, r2 = round_(p, SECOND, AHEAD)
        return np.minimum(egg(p, LENS - AHEAD * 0.55, 0.80), both(egg(p, SECOND - AHEAD * 0.18, 0.42), r2 - 0.36))

    out = shell.on(HINGE, -0.52)

    def brass(p):
        """The wheel his jaw turns on, bolts, and the rod that moves it."""
        along, away = round_(p, *out)
        side = np.cross(out[1], (0, 0, 1)); side = side / np.linalg.norm(side)
        q = p - out[0]
        turn = np.arctan2(q[..., 2], q @ side.astype(np.float32))
        d = disc(along, away, -0.9, 0.12, 1.28 + 0.09 * np.clip(np.cos(turn * 22) * 2, -1, 1), 0.88)
        d = np.minimum(d, disc(along, away, -0.9, -0.05, 0.95))
        d = np.minimum(d, disc(along, away, -0.9, 0.24, 0.42))
        hole = np.stack([np.hypot(away * np.cos(turn - a) - 0.65, away * np.sin(turn - a)) for a in np.arange(6) * math.pi / 3], -1).min(-1)
        d = cut(d, np.maximum(hole - 0.12, -0.25 - along), 0.02)
        for at in BOLTS:
            d = np.minimum(d, egg(p, at, 0.17))
        for (at, way), size, teeth in COGS:
            along, away = round_(p, at, way)
            q = p - at
            side = np.cross(way, (0, 0, 1)); side = (side / np.linalg.norm(side)).astype(np.float32)
            turn = np.arctan2(q[..., 2], q @ side)
            d = np.minimum(d, disc(along, away, -0.5, 0.06, size + 0.07 * np.clip(np.cos(turn * teeth) * 2, -1, 1), size * 0.62))
            spoke = np.abs(np.sin(turn * 1.5)) * away - 0.07
            d = np.minimum(d, np.maximum(disc(along, away, -0.4, 0.0, size * 0.7), spoke))
            d = np.minimum(d, disc(along, away, -0.5, 0.16, 0.17))
        return d - 0.02

    BOLTS = [shell.on(at, -0.40)[0] for at in ((2.7, -2, 2.3), (4.7, -1.2, 2.45), (5.9, 0.7, 2.6), (4.2, -1.4, -2.5), (6.6, 2.6, -2.2), (5.0, -0.6, -7.6), (6.2, 2.6, -7.6), (7.4, 5.0, 2.9), (7.4, 2.7, -0.7))]
    COGS = [(shell.on(at, high), size, teeth) for at, high, size, teeth in (((5.5, 1.6, -3.9), -0.45, 0.66, 13), ((7.0, 5.3, -6.2), -0.45, 0.62, 12), ((5.9, 1.0, -0.6), -0.60, 0.60, 12), ((6.3, 1.9, -0.9), -0.80, 0.42, 9))]
    pipe_lines = [(curve([shell.on(at, high)[0] for at in points]), r) for r, high, points in PIPES]
    rng = np.random.default_rng(12)
    wires = []
    for k in range(26):
        y, z = rng.uniform(-1.6, 5.0), rng.uniform(-9.0, 2.2)
        points = []
        for _ in range(4):
            points.append(shell.on((5.5, y, z), rng.uniform(-0.80, -0.34))[0])
            y, z = y + rng.uniform(-1.3, 1.5), z + rng.uniform(-1.6, 1.3)
        wires.append((curve(points), rng.uniform(0.045, 0.085)))
    rods = [(shell.on(a, -0.36 - r)[0], shell.on(b, -0.36 - r)[0], r) for a, b, r in PISTONS]

    def pipes(p):
        """Smooth pipes with a collar every so often."""
        d = np.full(p.shape[:-1], 9.0, np.float32)
        for points, r in pipe_lines:
            far, where = follow(p, points)
            collar = np.abs((where / 1.15) % 1 - 0.5) * 1.15 - 0.13
            d = np.minimum(d, np.minimum(far - r, np.maximum(far - r - 0.075, collar)))
        return d

    def wiring(p):
        d = np.full(p.shape[:-1], 9.0, np.float32)
        for points, r in wires:
            d = np.minimum(d, follow(p, points)[0] - r)
        return d

    def pistons(p):
        d = np.full(p.shape[:-1], 9.0, np.float32)
        for a, b, r in rods:
            long = np.linalg.norm(b - a)
            along, away = round_(p, a, (b - a) / long)
            one = disc(along, away, 0.25, long * 0.56, r)
            for at in (0.30, 0.45, long * 0.28, long * 0.52, long * 0.56):
                one = np.minimum(one, disc(along, away, at - 0.06, at + 0.06, r + 0.07))
            one = np.minimum(one, disc(along, away, 0.0, long, r * 0.52))
            one = np.minimum(one, disc(along, away, long - 0.42, long - 0.05, r * 0.85))
            d = np.minimum(d, np.minimum(one, np.minimum(egg(p, a, r * 0.95), egg(p, b, r * 0.9))))
        return d - 0.015

    path = lambda points, high: [shell.on(at, high)[0] for at in points]
    HOSES = [(path(((3.7, -1.6, -4.2), (4.6, -0.6, -5.0), (5.6, 1.0, -5.3), (6.3, 2.6, -5.0)), -0.62), 0.27),
             (path(((3.6, -1.6, -4.9), (4.6, -0.6, -5.8), (5.6, 1.0, -6.1), (6.4, 3.0, -6.1)), -0.70), 0.23),
             (path(((6.6, 2.5, -4.0), (7.0, 2.6, -3.2), (7.2, 3.2, -2.0), (7.4, 4.6, -1.7)), -0.62), 0.20)]
    HOSES = [(curve(points), r) for points, r in HOSES]

    def hoses(p):
        d = np.full(p.shape[:-1], 9.0, np.float32)
        for points, r in HOSES:
            along = 0.0
            best = np.full(p.shape[:-1], 9.0, np.float32)
            where = np.zeros(p.shape[:-1], np.float32)
            for a, b in zip(points[:-1], points[1:]):
                t = np.clip(((p - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)
                far = np.linalg.norm(p - a - t[..., None] * (b - a), axis=-1)
                size = np.linalg.norm(b - a)
                where = np.where(far < best, along + t * size, where)
                best = np.minimum(best, far)
                along += size
            d = np.minimum(d, best - r - 0.045 * np.cos(where * 2 * math.pi / 0.21))
        return d

    low, high = (0.6, -4.5, -12.0), (9.5, 8.5, 11.5)
    return [("Steel", bone, (low, high), (0.13, 0.135, 0.145), 0.34, 0.045),
            ("Core", core, (low, high), (0.022, 0.022, 0.024), 0.6, 0.07),
            ("Eyepiece", eye, ((1.2, -3.0, -2.2), (6.6, 2.0, 2.6)), (0.09, 0.09, 0.10), 0.28, 0.03),
            ("Glass", glass, ((1.8, -2.5, -1.4), (6.2, 1.0, 2.2)), (0.9, 0.30, 0.02), 0.08, 0.03),
            ("Brass", brass, ((2.0, -3.5, -9.0), (9.5, 7.0, 4.0)), (0.40, 0.23, 0.075), 0.30, 0.03),
            ("Hoses", hoses, ((2.6, -3.0, -7.5), (9.0, 6.0, -1.0)), (0.035, 0.033, 0.032), 0.5, 0.03),
            ("Pipes", pipes, (low, high), (0.10, 0.10, 0.11), 0.35, 0.04),
            ("Wires", wiring, ((2.0, -3.5, -10.5), (9.0, 8.0, 4.0)), (0.3, 0.03, 0.02), 0.45, 0.032),
            ("Pistons", pistons, ((2.6, -3.0, -11.0), (9.0, 6.0, 2.4)), (0.5, 0.5, 0.52), 0.22, 0.035)]


def follow(p, points):
    """(how far from a line through these points, how far along it)."""
    best = np.full(p.shape[:-1], 9.0, np.float32)
    where = np.zeros(p.shape[:-1], np.float32)
    along = 0.0
    for a, b in zip(points[:-1], points[1:]):
        size = float(np.linalg.norm(b - a))
        t = np.clip(((p - a) @ (b - a)) / (size * size), 0, 1)
        far = np.linalg.norm(p - a - t[..., None] * (b - a), axis=-1)
        where = np.where(far < best, along + t * size, where)
        best = np.minimum(best, far)
        along += size
    return best, where


def curve(points):
    """Smooth through these points."""
    p = np.array(points)
    p = np.concatenate((p[:1] * 2 - p[1:2], p, p[-1:] * 2 - p[-2:-1]))
    out = []
    for k in range(1, len(p) - 2):
        for t in np.arange(6) / 6:
            out.append(0.5 * (2 * p[k] + (p[k + 1] - p[k - 1]) * t + (2 * p[k - 1] - 5 * p[k] + 4 * p[k + 1] - p[k + 2]) * t * t + (3 * p[k] - p[k - 1] - 3 * p[k + 1] + p[k + 2]) * t ** 3))
    return [a.astype(np.float32) for a in out + [p[-2]]]


def under(shell, coarse=1.0):
    """Makes the machine, only where the skin is gone."""
    made = {}
    parts = machine(shell)

    def work(part):
        # Nothing may stand higher than the skin did, or it would show through where he is whole.
        top = 0.45 if part[0] in ("Eyepiece", "Glass") else -0.22
        return mesh(lambda p: np.maximum(np.maximum(part[1](p), torn(p) - 0.35), shell(p) - top), *part[2], part[5] * coarse)

    meshes = [work(part) for part in parts]
    for (name, shape, _, colour, rough, step), (points, faces) in zip(parts, meshes):
        data = bpy.data.meshes.new(name)
        data.from_pydata(points.tolist(), [], faces.tolist())
        data.polygons.foreach_set("use_smooth", np.ones(len(faces), bool))
        look = matter(name, colour, rough, 0.0 if name in ("Core", "Hoses", "Glass", "Wires") else 1.0)
        if name == "Glass":
            shader = look.node_tree.nodes["Principled BSDF"]
            shader.inputs["Emission Color"].default_value = (1.0, 0.30, 0.02, 1)
            shader.inputs["Emission Strength"].default_value = 1.6
        data.materials.append(look)
        thing = bpy.data.objects.new(name, data)
        bpy.context.scene.collection.objects.link(thing)
        made[name] = thing
        print("#", name, len(points), flush=True)
    return made


def cavity(thing, rounds=2):
    """For every point how much it sticks out (above 0) or lies in a crease (below 0)."""
    data = thing.data
    p, n = get(data), get(data, "normal")
    edges = np.empty(len(data.edges) * 2, np.int64)
    data.edges.foreach_get("vertices", edges)
    a, b = edges.reshape(-1, 2).T
    many = np.bincount(np.concatenate((a, b)), minlength=len(p)).astype(np.float32) + 1e-6

    def around(v):
        return np.stack([np.bincount(a, v[:, k][b], len(p)) + np.bincount(b, v[:, k][a], len(p)) for k in range(v.shape[1])], 1) / many[:, None]

    smooth = p.astype(np.float64)
    for _ in range(rounds * 4):
        smooth = around(smooth)
    out = ((p - smooth) * n).sum(1)[:, None]
    for _ in range(rounds):
        out = 0.5 * out + 0.5 * around(out)
    return out[:, 0].astype(np.float32)


def paint(thing, colour, rough):
    data = thing.data
    out = data.color_attributes.new("Paint", "FLOAT_COLOR", "POINT")
    out.data.foreach_set("color", np.concatenate((np.clip(colour, 0, 1), np.ones((len(colour), 1))), 1).astype(np.float32).ravel())
    data.color_attributes.active_color = out
    keep = data.attributes.new("Rough", "FLOAT", "POINT")
    keep.data.foreach_set("value", np.broadcast_to(np.asarray(rough, np.float32), len(colour)).copy())


def painted(look, pores=False):
    """A material that takes its colour and gloss from the points."""
    nodes, links = look.node_tree.nodes, look.node_tree.links
    shader = nodes["Principled BSDF"]
    for name, to in (("Paint", "Base Color"), ("Rough", "Roughness")):
        read = nodes.new("ShaderNodeAttribute")
        read.attribute_name = name
        links.new(read.outputs["Color" if to == "Base Color" else "Fac"], shader.inputs[to])
    if pores:
        where = nodes.new("ShaderNodeTexCoord")
        cells = nodes.new("ShaderNodeTexVoronoi")
        cells.inputs["Scale"].default_value = 11
        fine = nodes.new("ShaderNodeTexNoise")
        fine.inputs["Scale"].default_value = 6
        fine.inputs["Detail"].default_value = 8
        mix = nodes.new("ShaderNodeMath")
        mix.operation = "ADD"
        bump = nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.35
        bump.inputs["Distance"].default_value = 0.035
        for node in (cells, fine):
            links.new(where.outputs["Object"], node.inputs["Vector"])
        links.new(cells.outputs["Distance"], mix.inputs[0])
        links.new(fine.outputs["Fac"], mix.inputs[1])
        links.new(mix.outputs[0], bump.inputs["Height"])
        links.new(bump.outputs["Normal"], shader.inputs["Normal"])
    return look


BROW = ((0.9, -2.6, 1.25), (2.5, -2.6, 1.75), (4.7, -1.2, 1.35))
DRIPS = (((2.0, -2.4, -1.6), (2.3, -2.4, -4.0), (2.7, -2.2, -5.6)), ((3.3, -1.7, -5.5), (3.6, -1.5, -8.0), (3.7, -1.3, -10.2)),
         ((4.6, 0.0, -9.0), (4.6, 0.6, -11.0), (4.4, 1.0, -13.0)), ((6.0, 3.0, -9.0), (5.7, 3.4, -11.0), (5.6, 3.6, -12.4)),
         ((3.4, -1.9, 3.4), (3.0, -2.2, 2.7)))


def beard(p):
    """0 to 1: where his beard grows."""
    x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
    edge = 0.35 * noise(p, 0.7, 61)
    cheek = ramp((-6.3 + (y + 1.5) * 0.60 + edge - z) / 0.9)
    lip = ramp((-5.55 - z) / 0.4) * ramp((3.4 - x) / 0.6)
    on = np.maximum(cheek * ramp((x - 1.6 + (z < -8.6) * 9) / 0.6), lip * (z > -8.5))
    on *= ramp((np.hypot(x / 2.95, (z + 8.0 - 0.07 * x) / 1.02) - 0.95) / 0.18) + (y > -0.5)
    on = np.minimum(on, 1) * ramp((5.0 + 0.2 * edge - y + np.maximum(-z - 9, 0) * 0.2) / 0.7)
    return on * ramp((z + 13.3 + 0.25 * (y + 1)) / 1.6) * (y < 6.5)


def dress_skin(thing):
    data = thing.data
    p, n = get(data), get(data, "normal")
    t = np.empty(len(p), np.float32)
    data.attributes["torn"].data.foreach_get("value", t)
    hollow = cavity(thing, 3)
    q = np.stack((np.abs(p[:, 0]), p[:, 1], p[:, 2]), 1)

    def spot(at, wide):
        return np.exp(-(((q - np.array(at, np.float32)) / np.array(wide, np.float32)) ** 2).sum(1))

    def over(colour, other, much):
        return colour + (np.array(other, np.float32) - colour) * np.clip(much, 0, 1)[:, None]

    c = np.tile(np.array((0.47, 0.245, 0.155), np.float32), (len(p), 1))
    c = over(c, (0.50, 0.30, 0.17), 0.7 * ramp((p[:, 2] - 2) / 4))                                  # paler on top
    red = 0.7 * spot((0.5, -3.6, -3.8), (1.5, 1.4, 1.2)) + 0.45 * spot((4.6, -0.9, -3.0), (1.9, 2.2, 1.5)) + 0.6 * spot((8.2, 8.0, -2), (1.2, 2.6, 3.4))
    c = over(c, (0.44, 0.115, 0.075), red)
    c = over(c, (0.27, 0.11, 0.095), 0.75 * spot((3.2, -1.2, 0), (1.8, 1.0, 1.15)))                  # round the eyes
    c = c * (1 + 0.13 * noise(p, 0.8, 71) + 0.09 * noise(p, 0.25, 72) + 0.05 * noise(p, 0.09, 73))[:, None]
    c = over(c, (0.24, 0.10, 0.05), 0.55 * ramp((noise(p, 0.38, 74) - 0.62) / 0.2) * ramp((p[:, 2] - 1) / 3))    # age spots
    scalp = ramp((p[:, 2] - 5.6 + 0.5 * noise(p, 1.0, 75) + np.maximum(-p[:, 1] - 0.5, 0) * 0.5 + np.maximum(p[:, 1] - 3, 0) * 1.6) / 1.6) * ramp((p[:, 1] + 2) / 2.5) * ramp((p[:, 2] + 6) / 3)
    scalp *= 1 - spot((7.8, 7.6, -2), (1.5, 2.6, 3.6))
    c = over(c, (0.17, 0.125, 0.11), 0.50 * scalp * (0.75 + 0.45 * noise(p, 0.075, 76)))              # shaved hair
    hairy = beard(p)
    c = over(c, (0.12, 0.085, 0.075), 0.72 * hairy)
    c = over(c, (0.10, 0.07, 0.06), 0.6 * np.exp(-(line(q, BROW) / 0.40) ** 2))
    lips = ramp((1.02 - np.hypot(p[:, 0] / 2.85, (p[:, 2] + 8.0 - 0.07 * np.abs(p[:, 0])) / 0.85)) / 0.18) * (p[:, 1] < -1.2)
    c = over(c, (0.30, 0.105, 0.085), 0.75 * lips)
    scar = np.minimum(line(p, SCAR), line(p, SCAR_2))
    c = over(c, (0.56, 0.27, 0.21), 0.8 * np.exp(-(scar / 0.20) ** 2))
    # The brown wash that stays behind in every crease, and light brushed over what sticks out.
    c = over(c, (0.10, 0.032, 0.018), 0.85 * ramp(-hollow / 0.045) * (t > 0))
    c = over(c, (0.66, 0.42, 0.30), 0.30 * ramp(hollow / 0.05))
    rough = 0.52 - 0.10 * red + 0.05 * noise(p, 0.4, 77) - 0.12 * lips
    # The wound.
    c = over(c, (0.20, 0.045, 0.055), 0.55 * ramp((1.5 - t) / 1.4) * (0.7 + 0.3 * noise(p, 0.6, 78)))
    c = over(c, (0.26, 0.012, 0.008), ramp((0.17 + 0.17 * noise(p, 0.3, 79) - t) / 0.18))
    c = over(c, (0.085, 0.004, 0.003), ramp(-t / 0.45))
    c = over(c, (0.42, 0.05, 0.03), 0.7 * ramp(hollow / 0.05) * ramp((0.1 - t) / 0.2))
    c = over(c, (0.50, 0.33, 0.16), 0.55 * ramp((noise(p, 0.2, 80) - 0.45) / 0.3) * ramp((0.05 - t) / 0.1) * ramp((t + 0.35) / 0.1))   # fat
    blood = ramp((0.16 + 0.16 * noise(p, 0.35, 81) - t) / 0.10)
    for points in DRIPS:
        far = line(p, points)
        blood = np.maximum(blood, ramp((0.17 + 0.09 * noise(p, 0.6, 82) - far) / 0.08) * (t > 0))
    spots = ramp((noise(p, 0.16, 83) - 0.80) / 0.06) * ramp((3.0 - t) / 2.0)
    c = over(c, (0.16, 0.006, 0.005), np.maximum(blood * (t > 0.05), spots))
    rough = rough + (0.16 - rough) * np.maximum(np.maximum(blood, spots), ramp((0.2 - t) / 0.2))
    paint(thing, c, rough)
    look = painted(matter("Skin paint", (0.5, 0.3, 0.2)), True)
    shader = look.node_tree.nodes["Principled BSDF"]
    shader.inputs["Subsurface Weight"].default_value = 0.12
    shader.inputs["Subsurface Radius"].default_value = (1.0, 0.35, 0.2)
    shader.inputs["Subsurface Scale"].default_value = 0.25
    data.materials.clear()
    data.materials.append(look)
    return p, n, t


def strands(name, roots, normals, ways, long, thick, colours):
    """Many thin hairs as one mesh, each three sided and ending in a point."""
    many, parts = len(roots), 4
    side = np.cross(ways, normals)
    side /= np.linalg.norm(side, axis=1, keepdims=True) + 1e-6
    points = np.empty((many, parts * 3 + 1, 3), np.float32)
    at, way = roots - normals * 0.03, normals * 0.75 + ways * 0.65
    for k in range(parts + 1):
        way = way / np.linalg.norm(way, axis=1, keepdims=True)
        if k == parts:
            points[:, -1] = at
            break
        other = np.cross(way, side)
        r = (thick * (1 - 0.75 * k / parts))[:, None]
        for m in range(3):
            a = m * 2 * math.pi / 3
            points[:, k * 3 + m] = at + r * (math.cos(a) * side + math.sin(a) * other)
        at = at + way * (long / parts)[:, None]
        way = way + ways * 0.42 - normals * 0.10
    faces = []
    for k in range(parts - 1):
        for m in range(3):
            a, b = k * 3 + m, k * 3 + (m + 1) % 3
            faces += [(a, b, b + 3), (a, b + 3, a + 3)]
    faces += [((parts - 1) * 3 + m, (parts - 1) * 3 + (m + 1) % 3, parts * 3) for m in range(3)]
    each = parts * 3 + 1
    faces = (np.array(faces)[None] + np.arange(many)[:, None, None] * each).reshape(-1, 3)
    data = bpy.data.meshes.new(name)
    data.vertices.add(many * each)
    data.vertices.foreach_set("co", points.ravel())
    data.loops.add(len(faces) * 3)
    data.loops.foreach_set("vertex_index", faces.ravel())
    data.polygons.add(len(faces))
    data.polygons.foreach_set("loop_start", np.arange(len(faces)) * 3)
    data.polygons.foreach_set("use_smooth", np.ones(len(faces), bool))
    data.update()
    thing = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(thing)
    paint(thing, np.repeat(colours, each, 0), 0.42)
    data.materials.append(painted(matter(name, (0.1, 0.08, 0.07))))
    return thing


def hair(p, n, t, amount=1.0, thicker=1.0):
    rng = np.random.default_rng(5)
    q = np.stack((np.abs(p[:, 0]), p[:, 1], p[:, 2]), 1)
    whole = (t > 0.42).astype(np.float32)
    made = []

    def grow(name, where, many, long, thick, way, dark):
        chance = where * whole
        k = rng.choice(len(p), int(many * amount), p=chance / chance.sum())
        root = p[k] + rng.normal(0, 0.03, (len(k), 3))
        w = way(root) + 0.35 * np.stack([noise(root, 0.7, 90 + m) for m in range(3)], 1) + rng.normal(0, 0.16, (len(k), 3))
        w -= n[k] * (w * n[k]).sum(1)[:, None]
        w /= np.linalg.norm(w, axis=1, keepdims=True) + 1e-6
        grey = np.clip(rng.normal(dark(root), 0.25, len(k)), 0, 1)[:, None]
        colour = np.array((0.035, 0.024, 0.019)) * (1 - grey) + np.array((0.42, 0.39, 0.36)) * grey
        made.append(strands(name, root, n[k], w, long(root) * rng.uniform(0.7, 1.2, len(k)), np.full(len(k), thick * thicker) * rng.uniform(0.8, 1.2, len(k)), colour))

    grow("Beard", beard(p) ** 1.5, 26000, lambda r: 0.42 + 0.40 * ramp((-r[:, 2] - 8) / 3), 0.021,
         lambda r: np.stack((np.sign(r[:, 0]) * 0.35 * (np.abs(r[:, 0]) < 3), np.full(len(r), -0.15), np.full(len(r), -1.0)), 1),
         lambda r: 0.18 + 0.55 * np.exp(-(r[:, 0] / 1.8) ** 2) * (r[:, 2] < -8.8))
    d = line(q, BROW)
    grow("Eyebrow", np.exp(-(d / 0.27) ** 4), 1500, lambda r: np.full(len(r), 0.62), 0.023,
         lambda r: np.stack((np.sign(r[:, 0]) * 1.0, np.full(len(r), 0.3), 0.55 - 0.22 * np.abs(r[:, 0])), 1), lambda r: 0.16)
    return made


def human_eye():
    look = matter("Eye", (0.8, 0.8, 0.8), 0.08)
    thing = ball("Eye", (-3.2, 0.0, 0), 1.2, look)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    finer(thing, 1)
    p = get(thing.data)
    way = (p - np.array((-3.2, 0, 0))) / 1.2
    aim = np.array((0.03, -1.0, -0.02)); aim /= np.linalg.norm(aim)
    angle = np.arccos(np.clip(way @ aim, -1, 1))
    turn = np.arctan2(way[:, 2], way[:, 0])
    c = np.tile(np.array((0.62, 0.55, 0.49)), (len(p), 1))
    veins = ramp((noise(way * 1.2, 0.10, 95) - 0.45) / 0.3) * ramp((angle - 0.6) / 0.5)
    c += (np.array((0.45, 0.10, 0.07)) - c) * (0.5 * veins + 0.35 * ramp((angle - 0.7) / 0.6))[:, None]
    rays = 0.75 + 0.35 * noise(np.stack((np.cos(turn) * 3, np.sin(turn) * 3, angle * 0.6), 1), 0.16, 96)
    iris = np.array((0.16, 0.25, 0.27)) * rays[:, None] + np.array((0.20, 0.10, 0.02)) * ramp((0.33 - angle) / 0.12)[:, None]
    iris *= (1 - 0.85 * ramp((angle - 0.42) / 0.08))[:, None]
    c += (iris - c) * ramp((0.51 - angle) / 0.03)[:, None]
    c *= (1 - ramp((0.21 - angle) / 0.02))[:, None]
    put(thing.data, p + way * (0.07 * ramp((0.55 - angle) / 0.4))[:, None])
    paint(thing, c, 0.06)
    painted(look)
    return thing


WEAR = {"Steel": ((0.17, 0.175, 0.185), (0.62, 0.62, 0.60), 0.36, 0.030), "Core": ((0.03, 0.03, 0.032), (0.14, 0.14, 0.14), 0.55, 0.05),
        "Eyepiece": ((0.075, 0.075, 0.08), (0.50, 0.50, 0.48), 0.32, 0.012), "Brass": ((0.42, 0.235, 0.070), (0.80, 0.56, 0.24), 0.30, 0.018),
        "Pipes": ((0.15, 0.145, 0.14), (0.60, 0.58, 0.54), 0.33, 0.02), "Wires": ((0.20, 0.022, 0.014), (0.42, 0.16, 0.08), 0.42, 0.02),
        "Pistons": ((0.48, 0.48, 0.50), (0.85, 0.85, 0.84), 0.20, 0.02),
        "Hoses": ((0.028, 0.027, 0.026), (0.16, 0.15, 0.14), 0.5, 0.035)}


def dress_machine(made):
    for name, (colour, bright, rough, much) in WEAR.items():
        thing = made[name]
        p = get(thing.data)
        t, hollow = torn(p), cavity(thing)
        grime = 0.5 + 0.5 * noise(p, 0.8, 101)
        c = np.array(colour) * (1 + 0.22 * noise(p, 0.5, 102) + 0.12 * noise(p, 0.09, 103))[:, None]
        scratch = ramp((noise(p * (1, 0.35, 1.6), 0.10, 104) - 0.72) / 0.1) * 0.5
        if name == "Wires":                         # red, yellow, black and blue ones
            which = np.floor((noise(p, 2.2, 108) + 1) * 4).astype(int) % 4
            c = c * 0.2 + np.array(((0.24, 0.02, 0.012), (0.36, 0.20, 0.02), (0.02, 0.02, 0.02), (0.03, 0.07, 0.16)))[which] * 0.8
        c += (np.array(bright) - c) * np.maximum(0.8 * ramp(hollow / much) * (0.55 + 0.45 * grime), scratch * (name == "Steel"))[:, None]
        c += (np.array((0.012, 0.009, 0.007)) - c) * (0.9 * ramp(-hollow / much))[:, None]
        rust = ramp((noise(p, 0.45, 105) + 0.4 * noise(p, 0.12, 106) - 0.62) / 0.3) * (0.75 if name == "Steel" else 0.25)
        c += (np.array((0.17, 0.052, 0.014)) - c) * rust[:, None]
        blood = ramp((t + 0.42 + 0.22 * noise(p, 0.3, 107)) / 0.25)
        c += (np.array((0.11, 0.005, 0.004)) - c) * (0.92 * blood)[:, None]
        paint(thing, c, rough + 0.25 * rust + 0.12 * grime - 0.18 * blood)
        painted(thing.data.materials[0])


def stand(skin):
    p = get(skin.data)
    low = p[p[:, 2] < NECK[2] + 0.25]
    a, b = low.min(0), low.max(0)
    bpy.ops.mesh.primitive_cylinder_add(vertices=160, radius=1, depth=1.5, location=(*((a + b) / 2)[:2], NECK[2] - 0.45))
    thing = bpy.context.object
    thing.name = "Stand"
    thing.scale = ((b[0] - a[0]) / 2 + 0.35, (b[1] - a[1]) / 2 + 0.35, 1)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bevel = thing.modifiers.new("Bevel", "BEVEL")
    bevel.width, bevel.segments = 0.25, 5
    thing.data.materials.append(matter("Stand", (0.015, 0.015, 0.016), 0.38))
    return thing


def matter(name, colour, rough=0.6, metal=0.0):
    look = bpy.data.materials.new(name)
    look.use_nodes = True
    shader = look.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = (*colour, 1)
    shader.inputs["Roughness"].default_value = rough
    shader.inputs["Metallic"].default_value = metal
    return look


def ball(name, at, r, look):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=64, radius=r, location=at, rotation=(math.pi / 2, 0, 0))
    thing = bpy.context.object
    thing.name = name
    bpy.ops.object.shade_smooth()
    thing.data.materials.append(look)
    return thing


def pictures(out, views, wide=520, samples=48, middle=(0, 3.0, -2.2), far=95.0):
    """turn: 0 from the front, 90 from his left."""
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    chosen = bpy.context.preferences.addons["cycles"].preferences
    chosen.compute_device_type = "OPTIX"
    chosen.get_devices()
    for device in chosen.devices:
        device.use = device.type == "OPTIX"
    scene.cycles.device = "GPU"
    scene.cycles.samples, scene.cycles.use_denoising = samples, True
    scene.view_settings.view_transform = "AgX"
    world = bpy.data.worlds.new("Room")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.10, 0.11, 0.13, 1)
    scene.world = world
    middle = Vector(middle)
    for at, power, size, colour in (((45, -50, 45), 62000, 25, (1, 0.93, 0.84)), ((-60, -35, 5), 22000, 40, (0.75, 0.87, 1)), ((-30, 55, 40), 65000, 25, (0.9, 0.95, 1)), ((50, 45, 10), 30000, 25, (1, 0.85, 0.7))):
        lamp = bpy.data.lights.new("Lamp", "AREA")
        lamp.energy, lamp.size, lamp.color = power, size, colour
        thing = bpy.data.objects.new("Lamp", lamp)
        thing.location = at
        thing.rotation_euler = (middle - Vector(at)).to_track_quat("-Z", "Y").to_euler()
        scene.collection.objects.link(thing)
    lens = bpy.data.cameras.new("Camera")
    lens.lens, lens.clip_end = 95, 1000
    camera = bpy.data.objects.new("Camera", lens)
    scene.collection.objects.link(camera)
    scene.camera = camera
    scene.render.resolution_x, scene.render.resolution_y = wide, int(wide * 1.25)
    for n, (turn, tip) in enumerate(views):
        a, b = math.radians(turn - 90), math.radians(tip)
        at = middle + Vector((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b))) * far
        camera.location = at
        camera.rotation_euler = (middle - at).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = f"{out}-{n}.png"
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    asked = sys.argv[sys.argv.index("--") + 1:]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if asked[0] == "face":
        skin = face(2)
        skin.data.materials.clear()
        skin.data.materials.append(matter("Clay", (0.42, 0.36, 0.32)))
        for side in (-1, 1):
            ball("Eye", (3.2 * side, 0, 0), 1.2, matter("Eye", (0.7, 0.7, 0.68), 0.2))
        pictures(asked[1], ((0, 0), (-40, 3), (90, 0)))
    if asked[0] == "torn":
        skin = face(0)
        shell = Shell(skin)
        bpy.data.objects.remove(skin)
        skin = face(2)
        tear(skin)
        skin.data.materials.clear()
        skin.data.materials.append(matter("Clay", (0.42, 0.36, 0.32)))
        ball("Eye", (-3.2, 0, 0), 1.2, matter("Eye", (0.7, 0.7, 0.68), 0.2))
        under(shell, 1.3)
        pictures(asked[1], ((0, 0), (40, 3), (85, 0)))
    if asked[0] in ("draft", "save"):
        skin = face(0)
        shell = Shell(skin)
        bpy.data.objects.remove(skin)
        skin = face(3)
        tear(skin)
        p, n, t = dress_skin(skin)
        hairs = hair(p, n, t)
        human_eye()
        dress_machine(under(shell, 1.3 if asked[0] == "draft" else 1.0))
        stand(skin)
        things = list(bpy.context.scene.collection.all_objects)
        if asked[0] == "save":
            bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "brandt.blend"), compress=True)
        else:
            pictures(asked[1], ((0, 0), (40, 3), (85, 0), (-40, 3)), 640, 64)
    if asked[0] == "save":
        from mathutils import Matrix
        for thing in hairs:                     # thinner than a pixel at that size: fewer, thicker ones over dark paint
            bpy.data.objects.remove(thing)
        hair(p, n, t, 0.06, 4.0)
        layer = skin.data.color_attributes["Paint"].data
        c = np.empty(len(p) * 4, np.float32)
        layer.foreach_get("color", c)
        c = c.reshape(-1, 4)
        q = np.stack((np.abs(p[:, 0]), p[:, 1], p[:, 2]), 1)
        dark = np.maximum(beard(p), np.exp(-(line(q, BROW) / 0.36) ** 4)) * ramp((t - 0.2) / 0.2)
        c[:, :3] += (np.array((0.045, 0.034, 0.029), np.float32) - c[:, :3]) * (0.92 * dark)[:, None]
        layer.foreach_set("color", c.ravel())
        things = list(bpy.context.scene.collection.all_objects)
        low = min((thing.matrix_world @ Vector(c)).z for thing in things for c in thing.bound_box)
        high = max((thing.matrix_world @ Vector(c)).z for thing in things for c in thing.bound_box)
        most = {"Skin": 14000, "Steel": 6000, "Brass": 5000, "Eyepiece": 2500, "Hoses": 2500, "Pistons": 2000, "Pipes": 1500, "Wires": 2500, "Core": 1200, "Eye": 900, "Beard": 99999, "Eyebrow": 99999}
        # metres, his face to +x as the drone's nose, standing on 0, 0, 0
        place = Matrix.Rotation(math.pi / 2, 4, "Z") @ Matrix.Scale(0.025 / (high - low), 4) @ Matrix.Translation((0, -5.4, -low))
        for thing in things:
            thing.data.transform(place @ thing.matrix_world)
            thing.matrix_world = Matrix()
            less = thing.modifiers.new("Less", "DECIMATE")
            less.ratio = min(1.0, most.get(thing.name, 800) / (2 * len(thing.data.polygons)))
            nodes = thing.data.materials[0].node_tree
            for link in [l for l in nodes.links if l.to_socket.name in ("Roughness", "Normal")]:
                nodes.links.remove(link)
            thing.select_set(True)
        bpy.ops.export_scene.gltf(filepath=str(HERE / "brandt.glb"), use_selection=True, export_apply=True)
