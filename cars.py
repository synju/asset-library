"""Cars: small ones, sedans, a wagon, SUVs, 4x4s, bakkies, vans and sports cars, and some wrecks, on bodies from bodies.py and wheels from wheels.py. Their middle is at the origin, on the ground, their nose at -y.

The glass of the doors is a model of its own, "Car windows", as it can be up or down: number GLASS * car + how. It is put exactly where the car is.
"""

import math

import numpy as np
from mathutils import Matrix, Vector
from mathutils.kdtree import KDTree

import bpy
import car_inside
import shapes
import wheels
from bench_items import svg, words
from bodies import CARS, Body
from cage import Shaped
from car_cages import CAGES
from kit import art, black_plastic, dark_steel, glass, model, paint, plain, steel

KINDS = [kind for kind in CARS if kind in CAGES]     # the ones modelled by hand (cages); the older drawn ones do not stand next to them
# What happened to them. dents: (middle, how far it reaches, which way it went). gone: parts that are missing. odd: parts of another colour.
WRECKS = (
    dict(kind="saloon", colour=(0.3, 0.05, 0.035), rust=1.15, flat={0: 0.07, 2: 0.05}, gone=("round 1", "hood"), bare=(3,), odd={"door 0": (0.5, 0.48, 0.42)}, smashed=("window 1",), open_=1.0,
         dents=(((0.05, 0.7, 0.62), 0.5, (0.3, -0.12, -0.03)), ((0.9, 0.8, 0.75), 0.4, (0.08, -0.1, 0.03)), ((2.9, -0.85, 0.65), 0.35, (0, 0.12, 0)))),
    dict(kind="city", colour=(0.55, 0.55, 0.53), rust=0.75, flat={1: 0.05}, gone=("bumper front", "grille 0", "grille 1"), bare=(), odd={"door 1": (0.12, 0.16, 0.3), "hood": (0.05, 0.05, 0.055)}, smashed=("windscreen",), open_=0.4,
         dents=(((0.0, -0.45, 0.6), 0.55, (0.34, 0.1, -0.05)), ((0.6, -0.3, 0.95), 0.32, (0.02, 0, 0.07)), ((2.3, 0.85, 0.6), 0.45, (0, -0.16, 0)))),
    dict(kind="single cab", colour=(0.33, 0.36, 0.3), rust=1.1, flat={0: 0.1, 1: 0.1, 2: 0.09, 3: 0.1}, gone=("lid", "lamp"), bare=(), odd={"hood": (0.28, 0.15, 0.07)}, smashed=("window 0", "back window"), open_=0.0,
         dents=(((4.4, 0.7, 0.75), 0.45, (-0.22, -0.12, -0.05)), ((2.9, -0.85, 0.65), 0.55, (0, 0.16, 0)), ((2.0, 0.2, 1.5), 0.5, (0, 0, -0.12)))),
    dict(kind="sedan", colour=(0.62, 0.62, 0.6), rust=0.5, flat={2: 0.05}, gone=("lid",), bare=(), odd={"bumper front": (0.05, 0.05, 0.055)}, smashed=("back window",), open_=0.0,
         dents=(((4.65, -0.3, 0.75), 0.6, (-0.4, 0.08, 0.04)), ((4.2, -0.9, 0.7), 0.4, (-0.05, 0.13, 0.03)), ((1.0, 0.9, 0.6), 0.3, (0, -0.08, 0)))),
    dict(kind="double cab", colour=(0.4, 0.38, 0.32), rust=0.9, flat={0: 0.06, 1: 0.12, 3: 0.08}, gone=("hood", "grille 0", "grille 1"), bare=(2,), odd={"door 1": (0.55, 0.55, 0.53), "bumper front": (0.3, 0.05, 0.03)}, smashed=("windscreen",), open_=0.0,
         dents=(((0.1, 0.6, 0.8), 0.55, (0.32, -0.12, -0.04)), ((2.2, 0.95, 0.9), 0.5, (0, -0.14, 0)), ((4.6, -0.95, 0.75), 0.4, (0, 0.045, 0)))),
)
# How far the windows are down: front left, front right, back left, back right.
OPEN = ((0, 0, 0, 0), (0.33, 0, 0, 0), (0, 0.5, 0, 0), (0.75, 0, 0, 0.33), (1, 0, 0, 0), (1, 0.75, 0, 0), (0.5, 0.33, 1, 0))
GLASS = len(OPEN)
PLATES = ("KVB 418", "TRD 056", "HLM 773", "CFM 290", "NBW 641", "JPS 157", "DRT 905", "GXL 382", "LHN 726", "BZK 534", "FTC 169", "WQD 847", "SMR 213", "CTB 608", "MVR 951", "ZNH 372", "PKL 480", "DWF 129", "HSG 764", "BRC 035", "NXT 598", "JLD 246", "TPM 813", "GKW 667",
          "FHV 309", "LCS 175", "VRB 542", "XDN 096", "RZG 431", "KMT 888")


def chrome(): return plain("chrome", (0.75, 0.76, 0.77), 0.1, 1.0)
def dark(): return plain("dark hole", (0.008, 0.008, 0.008), 0.9)
def trim(): return plain("car trim", (0.02, 0.02, 0.021), 0.55, bump=0.12)
def gloss(): return plain("car trim gloss", (0.012, 0.012, 0.013), 0.12, coat=0.6)


bodies_ = {}


def body_of(kind, detail, wreck=None):
    key = kind, detail, wreck
    if key not in bodies_:
        bodies_[key] = Shaped(CARS[kind], CAGES[kind], detail) if kind in CAGES else Body(CARS[kind], detail)
        if wreck is not None:
            bodies_[key].dent = dented(WRECKS[wreck]["dents"])
    return bodies_[key]


def dented(dents):
    """The metal gives way, with folds in it."""
    def move(p):
        q = p.copy()
        for middle, reach, way in dents:
            off = p - np.array(middle)
            far = np.linalg.norm(off, axis=1) / reach
            much = np.exp(-(far ** 2) * 1.4)
            deep = min(1.0, 0.13 / np.linalg.norm(way))       # a big blow does not make the folds in it bigger
            fold = 1 + deep * (0.22 * np.sin(off @ np.array((17.0, 9.0, 13.0))) * np.clip(far * 2, 0, 1) + 0.12 * np.sin(off @ np.array((-11.0, 31.0, 23.0))))
            q = q + np.array(way) * (much * fold)[:, None]
        return q
    return move


def bent(body, points):
    """Where these points went with the metal round them."""
    points = np.array(points, float)
    return points if body.dent is None else body.dent(points)


def put(m, body, points, tri, material, normal=None):
    if body.dent is not None and len(points):
        points, normal = body.dent(points), None
    m.skin(points, tri, material, normal=normal)


def fold(p, normal, edges, way, gap, lip):
    """For a folded edge that is the same all along: which way each point goes in, and how round the edge is there (points at the edge) or how far it moves (the rest)."""
    way, room, tight = way.copy(), np.full(len(p), lip), np.ones(len(p))
    after = dict(edges.tolist())
    while after:                                  # the way in, from the line of the edge a little further on and back, not from single triangles
        first, now = after.popitem()
        ring = [first]
        while now != first and now in after:
            ring.append(now)
            now = after.pop(now)
        if now != first or len(ring) < 6:
            continue
        q = p[ring + [first]]
        t = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))))
        near = min(0.005, t[-1] / 12)
        one, two = (np.column_stack([np.interp((t[:-1] + d) % t[-1], t, q[:, n]) for n in range(3)]) for d in (-near, near))
        way[ring] = shapes.unit(np.cross(normal[ring], two - one))
        near = min(0.012, t[-1] / 12)             # hardly any fold where the skin itself turns a corner, as into a wheel arch
        one, two = (shapes.unit(np.column_stack([np.interp((t[:-1] + d) % t[-1], t, normal[ring + [first], n]) for n in range(3)])) for d in (-near, near))
        tight[ring] = np.clip(((one * two).sum(1) - 0.5) / 0.4, 0.05, 1)
    rim = np.unique(edges)
    tree = KDTree(len(rim))
    for n, k in enumerate(rim):
        tree.insert(p[k], n)
    tree.balance()
    off = gap + lip
    free = np.array([tree.find(p[k] + way[k] * 2 * off)[2] for k in rim]) / (2 * off)            # less where the piece is narrow
    room[rim] = lip * np.clip(free * 1.15 - 0.1, 0.06, 1) * tight[rim]
    for _ in range(6):
        total, many = np.zeros(len(p)), np.full(len(p), 1e-9)
        for one, two in ((0, 1), (1, 0)):
            np.add.at(total, edges[:, one], room[edges[:, two]])
            np.add.at(many, edges[:, one], 1)
        room[rim] = np.minimum(room[rim], 0.5 * room[rim] + 0.5 * total[rim] / many[rim])
    inner = np.setdiff1d(np.arange(len(p)), rim)
    for k in inner:
        _, n, far = tree.find(p[k])
        if far < 2.4 * off:
            way[k] = way[rim[n]]
            room[k] = (gap + room[rim[n]]) * (1 - far / (2.4 * off))
    return way, room[:, None]


def panel(m, body, piece, material, gap=0.0, deep=0.014, sink=0.0, wall=None, lip=0.0):
    """A piece of the body (points, triangles, normals), with an edge that goes inwards. gap: how much smaller it is, sink: how far in it lies.
    wall: what its edge is made of. lip: how round its edge is."""
    p, tri, normal = piece
    if not len(tri):
        return
    edges, way = shapes.border(p, tri)
    if lip and m.detail:                          # folded over: a round edge that catches the light
        way, room = fold(p, normal, edges, way, gap, lip)
        p = p + way * room * (way.any(1)[:, None] & ~np.isin(np.arange(len(p)), edges)[:, None])         # what is near the edge makes room for it
        way = way * np.isin(np.arange(len(p)), edges)[:, None]
        rows = [(p + way * (gap + room * (1 - math.sin(t))) - normal * (sink + room * (1 - math.cos(t))), shapes.unit(normal * math.cos(t) - way * math.sin(t) + normal * 1e-6)) for t in (0.0, 0.6, 1.15, math.pi / 2)]
        put(m, body, rows[0][0], tri, material, normal)
        ends, k = edges.ravel(), np.arange(len(edges)) * 2
        for (p1, n1), (p2, n2) in zip(rows, rows[1:]):
            q = 2 * len(edges)
            put(m, body, np.concatenate((p1[ends], p2[ends])), np.concatenate((np.column_stack((k + 1, k, k + q)), np.column_stack((k + 1, k + q, k + q + 1)))), material, np.concatenate((n1[ends], n2[ends])))
        p = p + way * gap - normal * (sink + room)
        put(m, body, *walls(p, normal, edges, 0.0, deep), wall or material)
        return
    p = p + way * gap - normal * sink
    put(m, body, p, tri, material, normal)
    if m.detail and deep:
        put(m, body, *walls(p, normal, edges, 0.0, deep), wall or material)


def walls(p, normal, edges, near, deep):
    n = len(edges)
    ends = edges.ravel()
    a = np.arange(n) * 2
    return (np.concatenate((p[ends] - normal[ends] * near, p[ends] - normal[ends] * deep)),
            np.concatenate((np.column_stack((a + 1, a, a + 2 * n)), np.column_stack((a + 1, a + 2 * n, a + 2 * n + 1)))))


def moulding(m, body, line, out, shape, material, closed=False):
    """A strip along a line. out: which way it stands off at each point. shape: its outline, (across, how far off) from one side to the other."""
    line, out, shape = np.asarray(line, float), shapes.unit(np.asarray(out, float)), np.asarray(shape, float)
    along = np.roll(line, -1, 0) - np.roll(line, 1, 0) if closed else np.gradient(line, axis=0)
    out = shapes.unit(out - along * (out * along).sum(1, keepdims=True) / np.maximum((along ** 2).sum(1, keepdims=True), 1e-12))
    across = shapes.unit(np.cross(shapes.unit(along), out))
    n, k = len(line), len(shape)
    turn = np.gradient(shape, axis=0)
    way = np.column_stack((-turn[:, 1], turn[:, 0]))
    grid = line[:, None] + across[:, None] * shape[None, :, :1] + out[:, None] * shape[None, :, 1:]
    normal = shapes.unit((across[:, None] * way[None, :, :1] + out[:, None] * way[None, :, 1:]).reshape(-1, 3))
    i, j = (v.ravel() for v in np.meshgrid(np.arange(n if closed else n - 1), np.arange(k - 1), indexing="ij"))
    a, b = i * k + j, (i + 1) % n * k + j
    tri = np.concatenate((np.column_stack((a, b, b + 1)), np.column_stack((a, b + 1, a + 1))))
    p = grid.reshape(-1, 3)
    if (np.cross(p[tri[:, 1]] - p[tri[:, 0]], p[tri[:, 2]] - p[tri[:, 0]]) * normal[tri[:, 0]]).sum() < 0:
        tri = tri[:, ::-1]
    put(m, body, p, tri, material, normal)
    if not closed:                                # its ends
        for one, turn_ in ((np.arange(k), 1), (np.arange(k) + (n - 1) * k, -1)):
            fan = np.column_stack((np.full(k - 2, one[0]), one[1:-1], one[2:]))
            put(m, body, p, np.concatenate((fan, fan[:, ::-1])), material)


def loops(piece, step=0.01):
    """The outlines of a piece as even, slightly smoothed lines: (points, normals) of each."""
    p, tri, normal = piece
    edges = shapes.border(p, tri)[0]
    after, out = dict(edges.tolist()), []
    while after:
        first, now = after.popitem()
        ring = [first]
        while now != first and now in after:
            ring.append(now)
            now = after.pop(now)
        q = p[ring + [first]]
        t = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))))
        if t[-1] < 0.2 or now != first:
            continue
        at = np.linspace(0, t[-1], max(12, int(t[-1] / step)), endpoint=False)
        line, way = (np.column_stack([np.interp(at, t, v[ring + [first], n]) for n in range(3)]) for v in (p, normal))
        for _ in range(2):
            line, way = ((np.roll(v, 1, 0) + 2 * v + np.roll(v, -1, 0)) / 4 for v in (line, way))
        out.append((line, way))
    return out


def grip(m, body, q, s, skin, stuff, lock):
    """A door handle at q on side s."""
    z = q[2]

    def out(x, z, s): return body.reach((x, 0, z), 1, s)                                      # noqa: E704
    # a hollow for the fingers in the skin: flat, but it catches the light as a bowl does
    u, v = (w.ravel() for w in np.meshgrid(np.linspace(0, 1, 6), np.arange(28) * 2 * math.pi / 28, indexing="ij"))
    p = np.array([out(q[0] + 0.052 * a * math.cos(b), z + 0.027 * a * math.sin(b), s) for a, b in zip(u, v)])
    way = shapes.ways(body, p)
    bowl_ = shapes.unit(way - np.column_stack((np.cos(v), 0 * v, np.sin(v))) * (1.5 * np.sin(u * math.pi) * (u > 0.05))[:, None])
    a = np.arange(5 * 28)
    b = a // 28 * 28 + (a + 1) % 28
    tri = np.concatenate((np.column_stack((a, b, b + 28)), np.column_stack((a, b + 28, a + 28))))
    put(m, body, p + way * 0.0007, tri if (np.cross(p[tri[60, 1]] - p[tri[60, 0]], p[tri[60, 2]] - p[tri[60, 0]]) @ way[0]) > 0 else tri[:, ::-1], skin, bowl_)
    # the grip: both ends run into the skin
    t = np.linspace(-1, 1, 25)
    line = np.array([out(q[0] + 0.098 * a, z + 0.003 + 0.004 * a, s) for a in t])
    off = 0.029 * (1 - np.abs(t) ** 4) - 0.006
    wide, thick = 0.0125 * np.sqrt(1 - 0.92 * np.abs(t) ** 8), 0.006
    around = np.linspace(0, 2 * math.pi, 15)
    way = np.broadcast_to((0.0, s, 0.0), (25, 3))
    grid = (line + way * off[:, None])[:, None] + np.stack((0 * around, thick * s * np.sign(np.cos(around)) * np.abs(np.cos(around)) ** 0.8, np.sign(np.sin(around)) * np.abs(np.sin(around)) ** 0.8), -1)[None] * np.stack((np.ones(25), np.ones(25), wide), -1)[:, None]
    i, j = (w.ravel() for w in np.meshgrid(np.arange(24), np.arange(14), indexing="ij"))
    k = i * 15 + j
    tri = np.concatenate((np.column_stack((k, k + 15, k + 16)), np.column_stack((k, k + 16, k + 1))))
    put(m, body, grid.reshape(-1, 3), tri if s < 0 else tri[:, ::-1], stuff)
    if lock and s < 0:     # the lock
        at = out(q[0] + 0.118, z + 0.003, s)
        m.rod(0.0085, 0.004, tuple(at), stuff, "y", sides=18)


HALF_ROUND = tuple((math.cos(a), math.sin(a)) for a in np.linspace(math.pi, 0, 9))


def cut_by(piece, value, near=0.0006):
    """Only where value(points) is below 0."""
    p, tri, normal = piece
    whole = np.column_stack((p, normal))
    whole, tri = shapes.split(whole, tri, value(p), near=near)
    tri = tri[value(whole[tri, :3].mean(1)) < 0]
    whole, tri, _ = shapes.alone(whole, tri)
    return whole[:, :3], tri, shapes.unit(whole[:, 3:])


def bars_of(piece, style):
    """The bars of a grille, cut out of its surface."""
    p, tri, normal = piece
    whole = np.column_stack((p, normal))
    if style == "hexes":                          # a honeycomb
        for _ in range(2):
            whole, tri = shapes.finer(whole, tri, np.ones(len(tri), bool))
        middle, pitch = (p.min(0) + p.max(0)) / 2, np.array((0.072, 0.0624))

        def bar(q):
            a = (q[:, 1:3] - middle[1:]) / 1.0
            one, two = (a - np.round((a - h) / pitch / (1, 2)) * pitch * (1, 2) - h for h in (np.zeros(2), pitch * (0.5, 1)))
            near = np.where((np.abs(one) ** 2).sum(1)[:, None] < (np.abs(two) ** 2).sum(1)[:, None], one, two)
            near = np.abs(near)
            return 0.036 - 0.0036 - np.maximum(near[:, 0], near[:, 0] * 0.5 + near[:, 1] * 0.866)
        return cut_by((whole[:, :3], tri, shapes.unit(whole[:, 3:])), bar, 0.0003)
    if style in ("chrome", "bold"):               # these follow the edges of the grille
        for _ in range(1):
            whole, tri = shapes.finer(whole, tri, np.ones(len(tri), bool))
        q = whole[:, :3]
        at = np.linspace(q[:, 1].min(), q[:, 1].max(), 60)
        rim = np.concatenate([line for line, _ in loops(piece)] or [q])
        cell = np.clip(np.searchsorted(at, rim[:, 1]) - 1, 0, 58)
        low, high = (np.array([way(rim[cell == n, 2]) if (cell == n).any() else np.nan for n in range(59)]) for way in (np.min, np.max))
        middle, good = (at[1:] + at[:-1]) / 2, high - low > 0.02
        pitch = 0.043 if style == "chrome" else 0.062
        many = max(2, round(np.nanmax(high - low) / pitch))
        return cut_by((q, tri, shapes.unit(whole[:, 3:])), lambda p: np.abs((((p[:, 2] - np.interp(p[:, 1], middle[good], low[good])) / np.interp(p[:, 1], middle[good], (high - low)[good])) * many) % 1 - 0.5) - 0.23, 0.0005)
    families = {"lines": [((0, 0, 1), 0.026, 0.0075)], "slats": [((0, 1, 0), 0.05, 0.018)], "chrome": [((0, 0, 1), 0.043, 0.02)], "bold": [((0, 0, 1), 0.062, 0.03)], "mesh": [((0, 0.62, 0.78), 0.03, 0.006), ((0, -0.62, 0.78), 0.03, 0.006)]}[style]
    low, high = p.min(0), p.max(0)
    for way, pitch, wide in families:
        ends = [np.dot(way, (0, y, z)) for y in (low[1], high[1]) for z in (low[2], high[2])]
        middle = np.dot(way, (low + high) / 2)
        for k in range(math.floor((min(ends) - middle) / pitch), math.ceil((max(ends) - middle) / pitch) + 1):
            for s in (-1, 1):
                whole, tri = shapes.split(whole, tri, whole[:, :3] @ np.array(way, float) - middle - k * pitch - s * wide / 2, near=0.0003)
    at = whole[tri, :3].mean(1)
    keep = np.zeros(len(tri), bool)
    for way, pitch, wide in families:
        off = (at @ np.array(way, float) - np.dot(way, (low + high) / 2)) / pitch
        keep |= np.abs(off - np.round(off)) * pitch < wide / 2
    whole, tri, _ = shapes.alone(whole, tri[keep])
    return whole[:, :3], tri, shapes.unit(whole[:, 3:])


def blob(m, body, at, size, material, power=2.6, turn=0.0):
    """Something round and smooth, between a ball and a box."""
    n, k = ((22, 12) if max(size) < 0.2 and min(size) > 0.02 else (16, 8)) if m.detail else (8, 5)
    a, b = np.meshgrid(np.arange(n) * 2 * math.pi / n, np.linspace(-math.pi / 2, math.pi / 2, k))
    rounder = lambda v: np.sign(v) * np.abs(v) ** (2 / power)                                 # noqa: E731
    p = np.stack((rounder(np.cos(b)) * rounder(np.cos(a)), rounder(np.cos(b)) * rounder(np.sin(a)), rounder(np.sin(b))), -1).reshape(-1, 3) * size
    c, s = math.cos(turn), math.sin(turn)
    p = np.column_stack((p[:, 0] * c - p[:, 1] * s, p[:, 0] * s + p[:, 1] * c, p[:, 2])) + at
    i, j = (v.ravel() for v in np.meshgrid(np.arange(k - 1), np.arange(n), indexing="ij"))
    one, two = i * n + j, i * n + (j + 1) % n
    put(m, body, p, np.concatenate((np.column_stack((one, two, two + n)), np.column_stack((one, two + n, one + n)))), material)


class body_free:                                  # for blob(): something that has no dents
    dent = None


def mirror(m, body, at, size, s, shell, light):
    """An outside mirror: a housing that is higher near the car and swept back, and the glass a little way inside its black rim. size: half its depth, width and height."""
    n, many = (56, 12) if m.detail else (12, 4)
    a = np.arange(n) * 2 * math.pi / n
    y, z = (np.sign(v) * np.abs(v) ** (2 / 3.3) for v in (np.cos(a), np.sin(a)))
    z = z * (1 - 0.13 * (y + 1)) + 0.05 * (y + 1) * (z < 0)
    c, t = math.cos(s * 0.14), math.sin(s * 0.14)

    def place(back, much):                        # one outline of it
        x = back + 0.16 * size[0] * y * much
        return np.column_stack((x * c + s * y * size[1] * much * t, s * y * size[1] * much * c - x * t, z * size[2] * much)) + at

    def skin(rings, material):
        p = np.concatenate([place(*one) for one in rings])
        i, j = (v.ravel() for v in np.meshgrid(np.arange(len(rings) - 1), np.arange(n), indexing="ij"))
        one, two = i * n + j, i * n + (j + 1) % n
        tri = np.concatenate((np.column_stack((one, two, two + n)), np.column_stack((one, two + n, one + n))))
        put(m, body, p, tri if s < 0 else tri[:, ::-1], material)
    deep = np.linspace(0, 1, many) ** 1.8
    skin([(size[0] * (1.7 * k - 0.9), (1 - (1 - k) ** 2.4) ** (1 / 2.4)) for k in deep], shell)
    end = size[0] * 0.8
    skin([(end - 0.001, 1.004), (end + 0.004, 1.0), (end + 0.0055, 0.975), (end + 0.003, 0.95), (end - 0.008, 0.935)], trim())
    p = np.concatenate((place(end - 0.006, 0.94), place(end - 0.006, 0.0)[:1]))
    k = np.arange(n)
    tri = np.column_stack((k, (k + 1) % n, np.full(n, n)))
    put(m, body, p, tri if s < 0 else tri[:, ::-1], plain("mirror", (0.85, 0.86, 0.87), 0.03, 1.0))
    if light and m.detail:                        # its indicator, let into the front
        k = 1 - (1 - 0.72 ** 2.4) ** (1 / 2.4)
        line = [(size[0] * (1.7 * q - 0.9), (1 - (1 - q) ** 2.4) ** (1 / 2.4)) for q in np.linspace(k * 0.5, 0.5, 6)]
        p = [place(back, much)[0] - (0, s * 0.001, 0.004) for back, much in line]
        m.tube([tuple(q) for q in bent(body, p)], 0.0052, plain("indicator pale", (0.5, 0.3, 0.12), 0.25, 0.3), 8)


def lamp_unit(m, x, y, z, r, clear=True):
    """A round reflector with its bulb, looking to the front."""
    m.lathe([(r * 0.2, 0.0), (r * 0.55, r * 0.22), (r * 0.85, r * 0.55), (r, r * 0.9)], (y, x + r * 0.9, z), chrome(), sides=30 if m.detail else 10, turn=(90, 0, 0), caps=False)
    m.rod(r * 0.2, r * 0.5, (y, x + r * 0.65, z), plain("lamp glass", (0.8, 0.8, 0.76), 0.2), "y", sides=14)


def bowl(m, body, at, way, r):
    """A round reflector with a bulb, open towards way."""
    outer, at = m.place, np.asarray(at, float)
    if body.dent is not None:
        at = body.dent(at[None])[0]
    m.place = outer @ Matrix.Translation(at) @ Vector(way).to_track_quat("Z", "Y").to_matrix().to_4x4()
    m.lathe([(r * 0.2, -r * 0.45), (r * 0.6, -r * 0.3), (r * 0.88, 0.0), (r, 0.006), (r * 1.06, 0.0)], (0, 0, 0), chrome(), sides=22, caps=False)
    m.rod(r * 0.22, r * 0.5, (0, 0, -r * 0.2), plain("lamp glass", (0.8, 0.8, 0.76), 0.2), sides=12)
    m.place = outer


def ribbed(m, body, piece, deep, material, pitch=0.017, rise=0.007, end=1):
    """The bright back of a lamp, pressed into upright ribs. end: 1 for the back of the car, 0 for its front."""
    q, tri, normal = piece
    if not len(tri):
        return
    q = np.column_stack((q, normal))
    for _ in range(2):
        long = np.max([np.linalg.norm(q[tri[:, n], :3] - q[tri[:, n - 1], :3], axis=1) for n in range(3)], 0)
        q, tri = shapes.finer(q, tri, long > (0.008 if getattr(body, "design", {}).get("tail fine") else 0))
    q, normal = q[:, :3], shapes.unit(q[:, 3:])
    along = np.abs(q[:, 1]) + 0.9 * (body.long - q[:, 0] if end else q[:, 0])
    put(m, body, q - normal * (deep + rise * np.abs((along / pitch) % 2 - 1))[:, None], tri, material)


def plate(m, body, name, text, x, z, back=False):
    """x: how far from the nose."""
    y = x + (0.004 if back else -0.004)
    m.box((0.47, 0.01, 0.125), (0, y, z), black_plastic(), 0.003)
    picture = art(f"plate {name}", svg(440, 110, '<rect width="440" height="110" rx="8" fill="#ece9da"/><rect x="5" y="5" width="430" height="100" rx="6" fill="none" stroke="#222" stroke-width="4"/>' + words(220, 80, 74, text, "#1b1b1b")), rough=0.4)
    m.card(0.45, 0.108, (0, y + (0.0055 if back else -0.0055), z + 0.0625), picture, (90, 0, 180) if back else (90, 0, 0))


def pane_glass(car, back=False):
    return glass("car glass dark", (0.1, 0.105, 0.11), dirt=0.02) if back and car.get("dark") else glass("car glass", (0.62, 0.7, 0.67), dirt=0.02)


def movable(car):
    """How many side windows, from the front, are in doors that let them down."""
    return min(2, len(car["doors"]) - 1)


def lowered(body, n, much):
    """The glass of side window n, that much down. None when it is gone altogether."""
    piece = body.part((f"window {n}",))
    if much <= 0:
        return piece
    z = piece[0][:, 2]
    drop = (z.max() - z.min()) * min(much, 0.985)
    return cut_by(piece, lambda p: body.window(p + (0, 0, drop), 0.0))


def side_of(piece, s):
    """Its left (-1) or right (1) half: they are not joined."""
    p, tri, normal = piece
    keep = p[tri].mean(1)[:, 1] * s > 0
    if not keep.any():
        return p[:0], tri[:0], normal[:0]
    p, tri, used = shapes.alone(p, tri[keep])
    return p, tri, normal[used]


def turned(m, long):
    """bodies.py has x along the car and y across: here y runs back from the nose. Mirrors, so that left stays left when seen from the driver's seat."""
    return m.place @ Matrix.Translation((0, -long / 2, 0)) @ Matrix(((0, -1, 0, 0), (1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))


# Makes of our own: (emblem, name on the back). No name: a car without badges.
MARKS = {"city": ("sun", "PIPPO"), "retro": ("wave", "Bellina"), "hatch": ("sun", "JUNO 1.5"), "classic": ("ring", "RONDO GL"), "sedan": ("sun", "MERIDIAN"), "executive": ("star", "S 220"), "saloon": ("ring", "CORDA 320"),
         "wagon": ("ring", "TOURER 2.3"), "crossover": ("block", "KALA"), "suv": ("block", "TIMBAVA"), "large": ("wave", "SAVANNA"), "explorer": (None, "OUTLANDS"), "cruiser": ("wave", "KAROO 4.2"), "field": (None, "BOKKIE 4x4"),
         "double cab": ("wave", "BUSHVELD 2.4"), "canopy": ("wave", "BUSHVELD 2.2"), "sport cab": ("wave", "BUSHVELD R"), "single cab": ("wave", "HALFTON"), "minibus": ("sun", "KOMBO"), "panel van": ("block", "CARGA"),
         "coupe": ("star", "GTC"), "muscle": ("star", "V8"), "rear engine": ("ring", "Avanta S"), "roadster": ("wave", "Zephyra")}


def emblem(m, kind, r, stuff):
    """In a plane of its own, about r large each way."""
    def bar(points, thick=0.09): m.tube([(x * r, y * r, 0.003) for x, y in points], thick * r, stuff, 8, smooth=False)      # noqa: E704
    if kind != "block":
        m.tube([(r * math.cos(a) * (1.25 if kind == "wave" else 1), r * math.sin(a) * (0.8 if kind == "wave" else 1), 0.003) for a in np.linspace(0, 2 * math.pi, 33)], 0.09 * r, stuff, 8, smooth=False)
    if kind == "sun":                             # coming up behind a hill
        bar([(-0.92, -0.24), (0.92, -0.24)])
        bar([(0.5 * math.cos(a), 0.5 * math.sin(a) - 0.22) for a in np.linspace(0, math.pi, 17)])
        bar([(-0.68, -0.52), (0.68, -0.52)], 0.07)
    elif kind == "wave":
        for y in (-0.22, 0.18):
            bar([(x, y + 0.16 * math.sin(x * 3.6)) for x in np.linspace(-0.95, 0.95, 14)])
    elif kind == "ring":
        bar([(-0.7, 0.35), (0.7, 0.35)])
        bar([(-0.42, 0.35), (-0.42, -0.6)])
        bar([(0.42, 0.35), (0.42, -0.6)])
    elif kind == "star":
        for k in range(4):
            a = math.pi / 2 * k + math.pi / 4
            bar([(0, 0), (0.85 * math.cos(a), 0.85 * math.sin(a))], 0.08)
        m.rod(0.26 * r, 0.006, (0, 0, 0.002), stuff, sides=16)
    else:
        corner = [(math.sin(k * math.pi / 3), math.cos(k * math.pi / 3)) for k in range(7)]
        bar(corner, 0.12)
        for k in (1, 3, 5):
            bar([(0, 0), (0.95 * corner[k][0], 0.95 * corner[k][1])], 0.09)


def letters(m, text, high, stuff):
    """Metal letters in a plane of its own, starting at its middle."""
    curve = bpy.data.curves.new("letters", "FONT")
    curve.body, curve.size, curve.extrude, curve.resolution_u, curve.space_character = text, high * 1.4, 0.0022, 2, 1.12
    thing = bpy.data.objects.new("letters", curve)
    mesh = thing.to_mesh()
    mesh.calc_loop_triangles()
    p = np.array([v.co for v in mesh.vertices]).reshape(-1, 3) + (0, 0, 0.002)
    tri = np.array([t.vertices for t in mesh.loop_triangles]).reshape(-1, 3)
    thing.to_mesh_clear()
    bpy.data.objects.remove(thing)
    bpy.data.curves.remove(curve)
    m.skin(p[tri].reshape(-1, 3), np.arange(len(tri) * 3).reshape(-1, 3), stuff)
    return np.ptp(p[:, 0])


def badges(m, body, car, name, gone):
    kind, text = MARKS.get(name, (None, None))
    base, stuff = m.place, chrome() if name not in ("sport cab", "muscle", "field") else gloss()

    def on(y, z, way):                            # a plane lying on the skin there, front (-1) or back (1)
        q = body.reach((0, y, z), 0, way)
        n = Vector(shapes.unit(shapes.ways(body, q[None]))[0])
        side = Vector((0, way, 0))
        side = (side - n * side.dot(n)).normalized()
        up = n.cross(side)
        return Matrix((((side[0], up[0], n[0], q[0])), (side[1], up[1], n[1], q[1]), (side[2], up[2], n[2], q[2]), (0, 0, 0, 1)))
    r = 0.05 if car["size"][2] < 1.6 else 0.062
    if kind and "grille 0" not in gone and "hood" not in gone:
        z = [p[1] for p in car["grilles"][0]]
        z = (min(z) + max(z)) / 2 if max(z) > car["plate"][0] + 0.09 and max(z) - min(z) > 0.05 and abs(sum(z) / len(z) - car["plate"][0]) > 0.1 else car["plate"][0] + 0.17
        m.place = base @ on(0, z, -1)
        if name in CAGES:                         # on a black plate, so that nothing shows through it
            m.rod(r * 1.02, 0.007, (0, 0, -0.0045), dark(), sides=40)
        emblem(m, kind, r, stuff)
    if "lid" not in gone:
        tails = [p[1] for one in car["tails"] for p in one]
        z = min(max(sum(tails) / len(tails), car["plate"][1] + 0.12), lines_top(body) - 0.05) if not car.get("canopy") and not car.get("bed") else car["plate"][1] + 0.36
        if kind and not car.get("spare"):
            m.place = base @ on(0, z + (0.03 if abs(z - car["plate"][1]) < 0.16 else 0), 1)
            emblem(m, kind, r * 0.85, stuff)
        inner = min(abs(p[0]) for one in car["tails"] for p in one)
        if text:                                  # on the left, inside the lamp
            y = -car.get("letters", min(inner - 0.03, body.half - 0.16))
            low = car["plate"][1] + 0.075 if abs(y) > 0.36 else car["plate"][1] + 0.1
            if inner > 0.7:
                low = z - 0.05
            m.place = base @ on(y, max(low, car["lid"] + 0.03 if "lid" in car else low), 1)
            letters(m, text, 0.028, stuff)
    m.place = base


def lines_top(body):
    return float(body.lines["top"](body.long - 0.05))


def extras(m, body, car, colour, gone):
    """What only some cars have: spoilers, exhausts, a tow bar, an air pipe up the windscreen."""
    lines, long, half = body.lines, body.long, body.half
    (x0, z0), (x1, z1), (x2, z2), _ = car["screens"]
    if car.get("spoiler") and "lid" not in gone:  # over the back window
        wide, n = car["cabin"][0] - car["cabin"][1] * (z2 - lines["belt"](2.0)) - 0.05, 13
        y = np.linspace(-wide, wide, n)
        begin = np.array([body.reach((x2 - 0.13, k, 0), 2, 1) for k in y]) - (0, 0, 0.004)
        end = np.column_stack((x2 + car["spoiler"] - 0.05 * (y / wide) ** 4, y, begin[:, 2] - 0.012 - 0.1 * car["spoiler"]))
        under, root = end - (0.012, 0, 0.022), np.array([body.reach((x2 + 0.01, k, 0), 2, 1) for k in y]) - (0, 0, 0.02)
        rows = np.concatenate((begin, (begin + end) / 2 + (0, 0, 0.006), end, under, root))
        i, j = (q.ravel() for q in np.meshgrid(np.arange(4), np.arange(n - 1), indexing="ij"))
        k = i * n + j
        put(m, body, rows, np.concatenate((np.column_stack((k, k + n, k + n + 1)), np.column_stack((k, k + n + 1, k + 1)))), gloss() if car.get("roof_dark") else colour)
        for s in (0, n - 1):
            put(m, body, rows[s::n], np.array(((0, 1, 2), (0, 2, 3), (0, 3, 4)) if s else ((0, 2, 1), (0, 3, 2), (0, 4, 3))), gloss() if car.get("roof_dark") else colour)
    if car.get("wing") and "lid" not in gone:
        z = lines["top"](long - 0.16)
        blob(m, body, (long - 0.13, 0, z + 0.085), (0.075, half * 0.72, 0.011), colour, 3)
        for s in (-1, 1):
            blob(m, body, (long - 0.15, s * half * 0.55, z + 0.04), (0.045, 0.012, 0.05), colour, 3)
    if car.get("pipes"):
        for s in (-1, 1):
            for k in ((-0.045, 0.045) if car["pipes"] > 2 else (0,)):
                y, z = s * half * 0.62 + k, car["bottom"] + 0.055
                x = body.reach((0, y, z), 0, 1)[0]
                m.rod(0.036, 0.16, (x - 0.05, y, z), chrome(), "x", sides=24)
                m.rod(0.031, 0.004, (x + 0.0305, y, z), dark(), "x", sides=24)
    if car.get("hitch"):
        z, x = car["bottom"] + 0.03, long - 0.02
        m.box((0.08, half * 1.2, 0.07), (x - 0.1, 0, z - 0.035), trim(), 0.006)
        m.box((0.2, 0.05, 0.03), (x + 0.02, 0, z - 0.02), black_plastic(), 0.004)
        m.rod(0.012, 0.05, (x + 0.09, 0, z + 0.03), steel(), sides=12)
        blob(m, body, (x + 0.09, 0, z + 0.07), (0.025, 0.025, 0.025), steel(), 2)
    if car.get("snorkel"):
        low = body.reach((x0 - 0.35, 0, lines["top"](x0) - 0.13), 1, 1)
        up = [(a + 0.1, body.reach((a + 0.17, 0, b), 1, 1)[1] + 0.03, b) for a, b in ((x0 + 0.02, z0 + 0.06), ((x0 + x1) / 2, (z0 + z1) / 2), (x1 - 0.02, z1 + 0.02))]
        m.tube([tuple(low), (x0 - 0.15, low[1] + 0.03, low[2] + 0.05), *up, (x1 + 0.1, up[-1][1], z1 + 0.16)], 0.032, trim(), 14)
        m.box((0.09, 0.09, 0.09), (x1 + 0.085, up[-1][1], z1 + 0.13), trim(), 0.015)
    if car.get("rollbar"):
        a, z = car["bed"][0] + 0.12, lines["top"](car["bed"][0])
        w = half - 0.17
        for k in (0, 0.11):
            m.tube([(a + k, -w, z - 0.02), (a + k - 0.03, -w + 0.06, z + 0.36), (a + k - 0.03, -w + 0.2, z + 0.44), (a + k - 0.03, w - 0.2, z + 0.44), (a + k - 0.03, w - 0.06, z + 0.36), (a + k, w, z - 0.02)], 0.032, gloss(), 14)
        for s in (-1, 1):
            m.tube([(a + 0.1, s * (w - 0.04), z + 0.3), (a + 0.75, s * w, z + 0.03)], 0.03, gloss(), 14)
    if car.get("whiskers"):
        for z in car["whiskers"]:
            p = [body.reach((0, y, z - 0.03 * abs(y)), 0, -1) + (0.001, 0, 0) for y in np.linspace(-0.4, 0.4, 15)]
            m.tube([tuple(q) for q in p], 0.0075, chrome(), 8)


@model("Car windows", GLASS * (len(KINDS) + len(WRECKS)), "floor")
def car_windows(m, v):
    """The glass in a car's doors. Wrecks have what is left of theirs."""
    kind, how = v // GLASS, v % GLASS
    wreck = kind - len(KINDS) if kind >= len(KINDS) else None
    name = WRECKS[wreck]["kind"] if wreck is not None else KINDS[kind]
    body, outer = body_of(name, m.detail, wreck), m.place
    m.place = turned(m, body.long)
    car, smashed = body.car, WRECKS[wreck]["smashed"] if wreck is not None else ()
    for n in range(movable(car)):
        for s, much in zip((-1, 1), OPEN[how][2 * n:2 * n + 2]):
            if f"window {n}" in smashed:
                if s > 0:
                    continue
                much = 0.8
            panel(m, body, side_of(lowered(body, n, much), s), pane_glass(car, n > 0), 0.002, 0.0035, 0.007)
    m.place = outer


@model("Car", len(KINDS) + len(WRECKS), "floor")
def car(m, v):
    wreck = WRECKS[v - len(KINDS)] if v >= len(KINDS) else None
    name = wreck["kind"] if wreck else KINDS[v]
    body, outer = body_of(name, m.detail, v - len(KINDS) if wreck else None), m.place
    car, long, half, lines = body.car, body.long, body.half, body.lines
    gone, odd, smashed = (wreck["gone"], wreck["odd"], wreck["smashed"]) if wreck else ((), {}, ())
    if wreck:
        def coat(c): return paint("car paint worn", c, 0.45, wreck["rust"], (0.17, 0.065, 0.025), 0.05)          # noqa: E704
    else:
        def coat(c): return plain("car paint", c, 0.18, 0.25, coat=1.0)                       # noqa: E704
    colour = coat(wreck["colour"] if wreck else car["colour"])
    level = m.place @ Matrix.Translation((0, 0, -min(wreck["flat"].values()) if wreck else 0))
    m.place = level
    m.place = turned(m, long)
    turned_ = m.place
    names = body.surface()[3]
    boxy = "beam" in car
    bare_plastic = boxy or bool(car.get("plastic"))
    (x0, z0), (x1, z1), (x2, z2), (x3, z3) = car["screens"]
    bed = car.get("bed")

    # ---------------------------------------------------------------- the skin, each part with a gap round it
    painted = [one for one in names if one.startswith(("body", "door", "slide", "lid", "hood", "flap", "bumper")) or one in ("canopy", "canopy door")]
    for one in painted:
        if one not in gone:
            stuff = coat(odd[one]) if one in odd else trim() if one.startswith("bumper") and (car.get("plastic") or "rear_beam" in car and one == "bumper back") else colour
            panel(m, body, body.part((one,)), stuff, 0.0028, 0.022 if one.startswith(("door", "slide")) else 0.016, -0.004 if one.startswith("bumper") else -0.0015 if one == "hood" else 0.0, None, 0.009 if one.startswith("bumper") else 0.007)
    for one, stuff in (("clad", trim()), ("valance", trim()), ("beam", chrome() if car.get("beam_chrome") else trim()), ("cowl", trim()), ("corner", trim()), ("lip", trim() if car.get("clad") else colour), ("roof", plain("car hood cloth", (0.02, 0.02, 0.022), 0.9, bump=0.5, grain=400) if car.get("soft") else gloss()), ("screen edge", gloss()), ("screen edge back", gloss()),
                       ("canopy frame", trim()), ("canopy glass 0", gloss()), ("canopy glass 1", gloss()), ("canopy glass back", gloss())):
        panel(m, body, body.part((one,)), stuff, 0.0, 0.012, 0.012 if one == "corner" else 0.005 if one.startswith("canopy glass") else 0.0)
    p, tri, normal = body_of(name, False, v - len(KINDS) if wreck else None).part(("under",))
    if len(p):                                    # a little smaller all round and higher, so that it never hangs out below the paint
        middle = np.array((long / 2, 0, 0))
        put(m, body, (p - middle) * (1 - 0.07 / long, 1 - 0.035 / half, 1) + middle + (0, 0, 0.012), tri, trim(), normal)
    edge = body.part(("window edge",))            # black, with a bright line under the glass on some
    if name in CAGES:
        if m.detail:                              # one strip under all the side windows
            for s in (-1, 1):
                for piece in body.waist():
                    line = np.array([body.reach((x, 0, z + 0.004), 1, s) for x, z in piece])
                    moulding(m, body, line, shapes.ways(body, line), [(0.0075 * a, 0.0055 * b - 0.001) for a, b in HALF_ROUND], chrome() if car.get("chrome") else trim())
    elif car.get("chrome") and m.detail:
        def low(p): return np.maximum(0.005 - body.window(p), p[:, 2] - lines["belt"](p[:, 0]) - 0.05)             # noqa: E704
        panel(m, body, cut_by(edge, low), chrome(), 0.0, 0.004)
        edge = cut_by(edge, lambda p: -low(p))
    panel(m, body, edge, gloss() if not boxy else trim(), 0.0, 0.03)
    for one in ("windscreen", "back window"):
        if one not in smashed:
            panel(m, body, body.part((one,)), pane_glass(car, one == "back window"), 0.001, 0, 0.003)
        elif one == "windscreen":                 # only the edges are left in it
            jag = lambda p: 0.035 + 0.05 * np.abs(np.sin(p[:, 1] * 9 + p[:, 2] * 5)) + 0.03 * np.sin(p[:, 1] * 31) - np.minimum(np.abs(p[:, 2] - z0 - 0.045), 9)     # noqa: E731
            panel(m, body, cut_by(body.part((one,)), lambda p: -jag(p)), pane_glass(car), 0.001, 0, 0.003)
    for n in range(movable(car), len(car["pillars"]) + 1):               # those that do not open
        if f"window {n}" not in smashed:
            panel(m, body, body.part((f"window {n}",)), pane_glass(car, True), 0.001, 0, 0.004)
    if car.get("rails") and m.detail:
        for s in (-1, 1):
            p = body.reach([(x, s * (car["cabin"][0] - car["cabin"][1] * (car["size"][2] - lines["belt"](2)) - 0.03), 0) for x in np.linspace(x1 + 0.2, x2 - 0.1, 9)], 2, 1)
            p[1:-1, 2] += 0.045
            m.tube([tuple(q) for q in p], 0.012, trim() if not boxy else chrome(), 10)

    # ---------------------------------------------------------------- lamps and grilles
    def recess(piece, deep, material):
        p, tri, normal = piece
        if not len(tri):
            return
        put(m, body, p - normal * deep, tri, material, normal)
        if m.detail:
            put(m, body, *walls(p, normal, shapes.border(p, tri)[0], 0.0, deep), material)
    for n, one in enumerate(car["grilles"]):
        piece = body.part((f"grille {n}",))
        recess(piece, 0.035, dark())
        if m.detail and f"grille {n}" not in gone and car["bars"][n] == "lens":       # lamps low in the corners
            for s in (-1, 1):
                q = side_of(piece, s)[0]
                y, z = (q[:, 1].min() + q[:, 1].max()) / 2, (q[:, 2].min() + q[:, 2].max()) / 2
                size = min(np.ptp(q[:, 2]), np.ptp(q[:, 1])) * 0.36
                for k in ((-0.5, 0.5) if np.ptp(q[:, 2]) > np.ptp(q[:, 1]) * 1.2 else (0,)):
                    x = body.reach((0, y, z + k * size * 2.2), 0, -1)[0]
                    m.place = level @ Matrix.Translation((0, -long / 2, 0))
                    lamp_unit(m, x + 0.006, -y, z + k * size * 2.2, size)
                    m.place = turned_
            panel(m, body, piece, glass("lamp cover", (0.93, 0.95, 0.96), dirt=0.0), 0.0015, 0.0)
        elif m.detail and f"grille {n}" not in gone:
            style = car["bars"][n]
            panel(m, body, bars_of(piece, style), chrome() if style == "chrome" else gloss() if style in ("slats", "bold", "hexes") else trim(), 0, 0.014 if style != "hexes" else 0, 0.006)
            if n == 0 and (style not in ("mesh", "slats") or car.get("frame")) or name in CAGES:        # a frame round it
                for line, way in loops(piece):
                    moulding(m, body, line, way, [(0.0075 * a, 0.0065 * b - 0.002) for a, b in HALF_ROUND], trim() if n else chrome() if boxy or style == "chrome" or car.get("chrome") else gloss(), True)
    if name in CAGES and m.detail:                # and round the panels the fog lamps sit in
        for line, way in loops(body.part(("corner", "fog"))):
            moulding(m, body, line, way, [(0.0065 * a, 0.005 * b - 0.002) for a, b in HALF_ROUND], trim(), True)
    dict_ = dict(body.outlines())
    cover = glass("lamp cover", (0.93, 0.95, 0.96), dirt=0.25 if wreck else 0.0)
    base = m.place

    def facing(at=None):                               # as cars used to be drawn here: across, back from the nose, up. at: where on the car
        off = (0, 0, 0) if at is None else bent(body, [at])[0] - at
        m.place = level @ Matrix.Translation((-off[1], off[0] - long / 2, off[2]))
    if car.get("lamp"):
        for s in (-1, 1):
            piece = side_of(body.part(("lamp",)), s)
            recess(piece, 0.06, plain("lamp bowl", (0.05, 0.05, 0.053), 0.25, 0.6) if car.get("light") != "old" and name not in CAGES else plain("lamp bowl grey", (0.17, 0.17, 0.18), 0.22, 0.85) if car.get("light") != "old" else plain("lamp bowl bright", (0.5, 0.5, 0.51), 0.2, 0.95))
            if "lamp" in gone and s > 0:
                continue
            p, light = piece[0], car.get("light", "twin")
            if m.detail:
                first, last = np.abs(p[:, 1]).min(), np.abs(p[:, 1]).max()

                def inside(share, up):            # a place in the lamp: how far out, how high
                    y = first + share * (last - first)
                    near = p[np.argsort(np.abs(np.abs(p[:, 1]) - y))[:50]]
                    low, high = near[:, 2].min(), near[:, 2].max()
                    z = low + up * (high - low)
                    return body.reach((0, s * y, z), 0, -1), high - low
                bright = plain("lamp bowl bright", (0.5, 0.5, 0.51), 0.2, 0.95)
                shape_ = dict_["lamp"]
                if light == "old":                # bright all over
                    ribbed(m, body, cut_by(piece, lambda q: shape_(q) + 0.004), 0.05, bright, 0.02, 0.006, 0)
                else:                             # a bright field at its outer end and along its lower edge, dark round the lenses
                    part_ = cut_by(piece, lambda q: np.maximum(shape_(q) + 0.008, first + 0.62 * (last - first) - np.abs(q[:, 1])))
                    ribbed(m, body, part_, 0.032, bright, 0.012, 0.005, 0)
                    if len(part_[1]):
                        put(m, body, *walls(part_[0], part_[2], shapes.border(part_[0], part_[1])[0], 0.02, 0.055), gloss())
                for share, much in {"guide": ((0.4, 0.36),), "ring": ((0.42, 0.42),), "old": ((0.33, 0.45),)}.get(light, ((0.24, 0.4), (0.55, 0.42))):
                    q, high = inside(share, 0.46 if name in CAGES else 0.52)
                    size = min(0.066, much * high)
                    if name in CAGES:             # so far back that its upper edge is under the cover too
                        size = min(0.056, 0.4 * high)
                        top = body.reach((0, q[1], q[2] + size * 1.25), 0, -1)
                        q = np.array((max(q[0], top[0] - 0.012), q[1], q[2]))
                    facing(np.array(q))
                    # y goes the other way round there: across is -y here
                    lamp_unit(m, q[0] + 0.014, -q[1], q[2], size)
                    if light in ("guide", "twin") and share < 0.45:                          # a lens, in a black ring
                        m.lathe([(size * 1.04, 0), (size * 1.1, 0.01), (size * 0.72, 0.014), (size * 0.7, 0)], (-q[1], q[0] + 0.02, q[2]), gloss(), sides=30, turn=(90, 0, 0), caps=False)
                        m.lathe([(size * 0.72, 0), (size * 0.6, -0.013), (size * 0.33, -0.022), (0, -0.026)], (-q[1], q[0] + 0.024, q[2]), glass("lamp glass clear", (0.9, 0.92, 0.95)), sides=30, turn=(90, 0, 180), caps=False)
                        m.lathe([(size * 1.12, -0.004), (size * 1.18, 0.006), (size * 1.3, 0.012)], (-q[1], q[0] + 0.02, q[2]), bright, sides=30, turn=(90, 0, 0), caps=False)
                    if light == "ring":
                        m.tube([(-q[1] + size * 1.08 * math.cos(k), q[0] + 0.012, q[2] + size * 1.08 * math.sin(k)) for k in np.linspace(0.6, 2 * math.pi - 0.6, 24)], 0.006, plain("lamp strip", (0.86, 0.87, 0.88), 0.25), 8)
                    m.place = base
                if light == "guide":              # the bright line of its day lamp
                    line = [(0.05, 0.75), (0.07, 0.3), (0.13, 0.17), (0.35, 0.13), (0.6, 0.15), (0.78, 0.2)]
                    m.tube([tuple(one) for one in bent(body, [inside(*one)[0] + (0.016, 0, 0) for one in line])], 0.0062, plain("lamp strip", (0.86, 0.87, 0.88), 0.25), 8)
                if light in ("guide", "twin"):    # a dark step across its upper edge, and the indicator at its end
                    m.tube([tuple(one) for one in bent(body, [inside(k, 0.88)[0] + (0.02, 0, 0) for k in np.linspace(0.08, 0.8, 7)])], 0.007, gloss(), 8)
                    m.tube([tuple(one) for one in bent(body, [inside(k, 0.5)[0] + (0.028, -s * 0.012, 0) for k in (0.76, 0.84, 0.92)])], 0.015, plain("indicator pale", (0.5, 0.3, 0.12), 0.25, 0.3), 8)
            if light == "old" and m.detail:       # an amber end
                turn_ = first + 0.8 * (last - first)
                panel(m, body, cut_by(piece, lambda q: turn_ - np.abs(q[:, 1])), plain("indicator", (0.62, 0.2, 0.01), 0.2, coat=0.6), 0.002, 0.012)
                piece = cut_by(piece, lambda q: np.abs(q[:, 1]) - turn_)
            panel(m, body, piece, cover, 0.0015, 0.0)
    for n, (y, z, r) in enumerate(car.get("round_", ())):
        for s in (-1, 1):
            recess(side_of(body.part((f"round {n}",)), s), 0.05, dark())
            if f"round {n}" in gone and s < 0:
                continue
            q, way = body.round_lamps()[n]
            q, way = q * (1, s, 1), way * (1, s, 1)
            m.place = base @ Matrix.Translation(bent(body, [q])[0]) @ Vector(way).to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Translation((0, 0, -0.004))
            new = name in ("retro", "rear engine")
            m.lathe([(0.012, -0.045), (r * 0.6, -0.03), (r * 0.93, 0.0)], (0, 0, 0), chrome() if not new else plain("lamp bowl", (0.05, 0.05, 0.053), 0.25, 0.6), sides=36, caps=False)
            if new:                               # a lens in a dark housing with a bright ring
                w = r * 0.5
                m.lathe([(w * 1.25, -0.034), (w * 1.3, -0.006), (w * 1.12, -0.002), (w, -0.012)], (0, 0, 0), chrome(), sides=30, caps=False)
                m.lathe([(w, -0.012), (w * 0.75, -0.002), (w * 0.4, 0.004), (0, 0.006)], (0, 0, 0), glass("lamp glass clear", (0.9, 0.92, 0.95)), sides=30, caps=False)
                m.tube([(r * 0.82 * math.cos(k), r * 0.82 * math.sin(k), -0.006) for k in np.linspace(0, 2 * math.pi, 37)], 0.0045, plain("lamp strip", (0.86, 0.87, 0.88), 0.25), 8, smooth=False)
            m.lathe([(r * 0.9, 0.0), (r * 0.93, 0.01), (r * 0.99, 0.008), (r * 1.02, -0.006)], (0, 0, 0), chrome() if name != "saloon" else trim(), sides=36, caps=False)
            m.lathe([(r * 0.93, 0.002), (r * 0.7, 0.012), (r * 0.35, 0.017), (0, 0.019)], (0, 0, 0), cover, sides=36, caps=False)
            for k in np.linspace(-0.75, 0.75, 9) if not new else ():         # flutes in its glass
                w = r * 0.9 * math.sqrt(1 - k * k)
                m.tube([(r * 0.9 * k, -w, 0.004), (r * 0.9 * k, 0, 0.004 + 0.012 * (1 - k * k)), (r * 0.9 * k, w, 0.004)], 0.0016, cover, 6)
            m.rod(0.011, 0.02, (0, 0, -0.035), plain("lamp glass", (0.8, 0.8, 0.76), 0.2), sides=12)
            if car.get("oval"):                   # four lights in it
                for k in range(4):
                    m.rod(r * 0.17, 0.006, (r * 0.5 * math.cos(math.pi * (k / 2 + 0.25)), r * 0.5 * math.sin(math.pi * (k / 2 + 0.25)), -0.008), plain("lamp strip", (0.86, 0.87, 0.88), 0.25), sides=16)
            m.place = base
    if "fog" in car:
        (x_, y, z), r = body.fog_lamp(), car["fog"][2]
        for s in (-1, 1):
            recess(side_of(body.part(("fog",)), s), 0.03, dark())
            facing(np.array((x_, s * y, z)))
            lamp_unit(m, x_ + 0.012, -s * y, z, r * 0.86)
            blob(m, body_free, np.array((-s * y, x_ + 0.024, z)), (r * 0.84, 0.014, r * 0.84), cover, 2)
            m.place = base
    if boxy and name != "wagon":                  # indicators in the bumper
        a, b, _ = car["beam"]
        for s in (-1, 1):
            y = half * 0.7
            x = body.reach((0, s * y, (a + b) / 2), 0, -1)[0]
            m.box((0.012, 0.15, 0.045), tuple(bent(body, [(x - 0.002, s * y, (a + b) / 2 - 0.022)])[0]), plain("indicator", (0.62, 0.2, 0.01), 0.2, coat=0.6), 0.004)
    for n in range(len(car["tails"])):
        piece = body.part((f"tail {n}",))
        low, high = piece[0][:, 2].min(), piece[0][:, 2].max()
        tall, (a, b) = bool(car.get("tall")), (0.3, 0.55)
        axis = (lambda p: (p[:, 2] - low) / (high - low)) if tall or not boxy else (lambda p: (np.abs(p[:, 1]) - np.abs(piece[0][:, 1]).min()) / np.ptp(np.abs(piece[0][:, 1])))
        if not m.detail:
            panel(m, body, piece, plain("tail lamp", (0.3, 0.008, 0.007), 0.1, coat=1.0))
            continue
        red, amber, white = glass("tail cover red", (0.85, 0.025, 0.02)), glass("tail cover amber", (0.95, 0.36, 0.03)), glass("tail cover clear", (0.86, 0.87, 0.88))
        recess(piece, 0.046, plain("lamp bowl", (0.05, 0.05, 0.053), 0.25, 0.6))
        # the bright back of it, pressed into upright ribs
        ribbed(m, body, cut_by(piece, lambda p: dict_[f"tail {n}"](p) + 0.004), 0.03, plain("lamp bowl bright", (0.5, 0.5, 0.51), 0.2, 0.95))
        if boxy or tall:
            split = (lambda p: axis(p) - a, amber), (lambda p: np.maximum(a - axis(p), axis(p) - b), white), (lambda p: b - axis(p), red)
            spots = ((0.14, 0.4), (0.42, 0.4), (0.78, 0.46))
        else:                                     # red, with a clear strip low in its inner half
            edge = dict_[f"tail {n}"]
            size, most = min(0.018, 0.14 * (high - low)), np.quantile(np.abs(piece[0][:, 1]), 0.45)
            def clear(p): return np.maximum(np.maximum(edge(p) + size, p[:, 2] - low - 0.42 * (high - low)), np.abs(p[:, 1]) - most)               # noqa: E306, E704
            split = ((clear, white), (lambda p: -clear(p), red)) if len(car["tails"]) < 3 else ((lambda p: p[:, 2] * 0 - 1, red),)
            spots = ()
        for one, cover_ in split:                 # each with walls of its own, that reach back to the ribs
            part_ = cut_by(piece, one)
            panel(m, body, part_, cover_, 0.0012, 0.0, -0.0015)
            if len(part_[1]):
                put(m, body, *walls(part_[0], part_[2], shapes.border(part_[0], part_[1])[0], 0.0, 0.03), plain("tail lamp wall", (0.16, 0.012, 0.011), 0.3))
        for s in (-1, 1):
            half_ = side_of(piece, s)
            t = axis(half_[0])
            for share, much in spots:             # a bulb in a bowl behind each colour
                near = half_[0][np.argsort(np.abs(t - share))[:40]]
                y, z = (near[:, 1].min() + near[:, 1].max()) / 2, (near[:, 2].min() + near[:, 2].max()) / 2
                size = min(0.045, much * (np.ptp(near[:, 1]) if tall else high - low))
                bowl(m, body, body.reach((0, y, z), 0, 1) - (0.032, 0, 0), (1, 0, 0), size)
            if not spots:                         # a tube of light that follows its upper edge, and small round ones under it
                q = half_[0]
                y = np.abs(q[:, 1])
                line = []
                for share in np.linspace(0.07, 0.9, 12):
                    near = q[np.argsort(np.abs(y - y.min() - share * np.ptp(y)))[:40], 2]
                    line.append((s * (y.min() + share * np.ptp(y)), near.max() - 0.3 * np.ptp(near)))
                p = [body.reach((0, y_, z_), 0, 1) - (0.014, 0, 0) for y_, z_ in line]
                m.tube([tuple(one) for one in bent(body, p)], 0.0075, plain("tail lamp strip", (0.8, 0.05, 0.035), 0.3), 8)
                for k in (3, 5):
                    bowl(m, body, body.reach((0, line[k][0], low + 0.3 * (high - low)), 0, 1) - (0.03, 0, 0), (1, 0, 0), 0.17 * (high - low))

    # ---------------------------------------------------------------- inside the wheel arches, and below
    liner = plain("wheel arch", (0.014, 0.014, 0.015), 0.85)
    for x in car["wheels"]:
        for s in (-1, 1):
            r, n = body.arch, 26 if m.detail else 8
            a = np.linspace(math.radians(-30), math.radians(210), n)
            ring = np.column_stack((x + r * np.cos(a), np.zeros(n), np.maximum(body.r + 0.008 + r * np.sin(a), car["bottom"] - 0.02)))
            if name in CAGES:
                ring = body.liner(x, n)
                edge, ring = ring[:, 1], ring * (1, 0, 1)
            else:
                edge = np.array([body.side(q[:1], q[2:3])[0] for q in ring]) - 0.012
            p = np.concatenate((ring + np.column_stack((np.zeros(n), s * edge, np.zeros(n))), ring + (0, s * (half - 0.4), 0), [(x, s * (half - 0.4), body.r)]))
            k = np.arange(n - 1)
            tri = np.concatenate((np.column_stack((k, k + 1, k + n + 1)), np.column_stack((k, k + n + 1, k + n)), np.column_stack((k + n, k + n + 1, np.full(n - 1, 2 * n)))))
            put(m, body, p, tri, liner)
    for x in car["wheels"]:
        m.rod(0.03, car["size"][1] - 0.4, (x, 0, body.r), dark_steel(), "y", sides=12)
        for s in (-1, 1):
            m.rod(0.045, 0.3, (x + 0.02, s * (half - 0.42), body.r), dark_steel(), sides=12)
    if not car.get("pipes"):
        m.rod(0.024, 0.2, (long - car["tail"][0][1] - 0.02, half * 0.55, car["bottom"] + 0.02), steel(), "x", sides=16)
    m.tube([(1.2, 0.1, car["bottom"] - 0.01), (long * 0.55, 0.1, car["bottom"] - 0.02), (long - 1.0, half * 0.55, car["bottom"]), (long - 0.15, half * 0.55, car["bottom"] + 0.02)], 0.025, dark_steel(), 10)

    # ---------------------------------------------------------------- the cabin inside
    lining = plain("car lining", (0.03, 0.031, 0.034), 0.85, bump=0.6, grain=300)
    floor, back_ = car["bottom"] + 0.06, bed or car.get("canopy")
    end = back_[0] - 0.1 if back_ else car.get("cabin end", long - 0.14)
    front = x0 + 0.06
    keep = lambda p: (p[:, 0] > front - 0.1) & (p[:, 0] < end) & (p[:, 2] > floor) & ~((p[:, 2] < lines["top"](p[:, 0]) + 0.02) & (np.abs(p[:, 1]) < half * 0.7))      # noqa: E731
    plain_ = body_of(name, False, v - len(KINDS) if wreck else None)                          # nobody sees it from close by
    clear = keep if name not in CAGES else lambda p: keep(p) & (np.min([np.hypot(p[:, 0] - x, p[:, 2] - body.r) for x in car["wheels"]], 0) > body.arch + 0.075)       # noqa: E731
    p, tri, normal = plain_.part([one for one in plain_.surface()[3] if one.startswith(("body", "clad", "roof"))], clear)
    if len(tri):
        above = p[tri].mean(1)[:, 2] > lines["belt"](2.0) + 0.3
        for part_, stuff in ((above, plain("car lining light", (0.42, 0.41, 0.38), 0.9)), (~above, lining)):
            put(m, body, p - normal * 0.032, tri[part_], stuff, -normal)
    belt, wide, doors_ = lines["belt"](x1), car["cabin"][0] * 2, car["doors"]
    m.box((0.03, wide * 0.97, belt - floor), (front, 0, floor), lining, 0)
    if back_:
        m.box((0.03, wide * 0.97, belt - floor), (end, 0, floor), lining, 0)
    if "panels" in car:                           # a wall behind the seats of a van
        m.box((0.03, 2 * float(body.shell(doors_[-1] + 0.12, z1 - 0.1)) - 0.12, z1 - 0.1 - floor), (doors_[-1] + 0.12, 0, floor), lining, 0)
    hip = floor + 0.17 + 0.1 * (car["size"][2] > 1.6) - 0.06 * (car["size"][2] < 1.36)
    pane = x3 - (hip + 0.75 - z3) / (z2 - z3) * (x3 - x2)       # where the back window is, as high as heads
    first = max(front + 0.36 + (0.1 if name in car_inside.OLD else 0.16) * (x1 - front) + 0.74, x1 + 0.05)
    behind, rows, heads = min(first + 0.86, pane - 0.45), [], True
    if behind - first < 0.62:                     # a low bench under the glass
        behind, heads = min(first + 0.8, x3 - (hip + 0.52 - z3) / (z2 - z3) * (x3 - x2) - 0.3), False
    if not (back_ and len(doors_) < 3) and "panels" not in car and not car.get("soft") and 0.4 < behind - first and behind < end - 0.12:
        rows.append((behind, (-wide * 0.29, 0.0, wide * 0.29), wide * 0.29))
    if name == "minibus":
        for k in (0.85, 1.7):
            rows.append((behind + k, (-wide * 0.29, 0.0, wide * 0.29), wide * 0.29))
    car_inside.cabin(m, body, lambda p, t, stuff: put(m, body, p, t, stuff), name, front, end, floor, float(belt), wide, x0, x1, z1, x2, x3, z2, z3, rows, heads)
    if x3 - x2 > 0.5 and long - x3 > 0.3 and not back_:                 # a shelf behind the back seats
        m.box((x3 - x2 - 0.05, wide * 0.86, 0.02), ((x2 + x3) / 2 + 0.05, 0, lines["belt"](x3) - 0.02), lining, 0.004)

    # ---------------------------------------------------------------- the loading bed
    if bed:
        a, b, low = bed
        w, top = half - 0.09, lines["top"]((a + b) / 2)
        inner = coat(wreck["colour"]) if wreck else trim()
        m.box((b - a, 2 * w, 0.012), ((a + b) / 2, 0, low), inner, 0)

        def sheet(corner, along, over):           # it gives way with the outside
            i, j = (q.ravel() for q in np.meshgrid(np.arange(17), np.arange(5), indexing="ij"))
            p = np.array(corner) + np.outer(i / 16, along) + np.outer(j / 4, over)
            i, j = (q.ravel() for q in np.meshgrid(np.arange(16), np.arange(4), indexing="ij"))
            k = i * 5 + j
            put(m, body, p, np.concatenate((np.column_stack((k, k + 5, k + 6)), np.column_stack((k, k + 6, k + 1)))), inner)
        up = (0, 0, top - low - 0.012)
        sheet((b, w, low), (a - b, 0, 0), up)
        sheet((a, -w, low), (b - a, 0, 0), up)
        sheet((a, w, low), (0, -2 * w, 0), up)
        if "lid" not in gone:
            sheet((b, -w, low), (0, 2 * w, 0), up)
        for s in (-1, 1):
            over = body.r + body.arch + 0.05
            m.box((2 * body.arch + 0.08, 0.26, over - low), (car["wheels"][1], s * (w - 0.13), low), inner, 0.03)
        for k in range(-7, 8):
            m.box((b - a - 0.02, 0.04, 0.012), ((a + b) / 2, k * 0.09, low + 0.012), inner, 0.003)

    # ---------------------------------------------------------------- small things on the outside
    doors, belts = car["doors"], lines["belt"]
    if m.detail:
        def out(x, z, s): return body.reach((x, 0, z), 1, s)                                  # noqa: E704
        handles = [(b - 0.17, one) for b, one in zip(doors[1:], ("door 0", "door 1"))] + ([(car["slide"][0] + 0.14, "slide")] if "slide" in car else [])
        for x, one in handles:
            for s in (-1, 1):
                z = belts(x) - (0.085 if boxy else 0.125)
                q = out(x, z, s)
                stuff = chrome() if car.get("chrome") and not boxy else trim() if bare_plastic or car.get("rear_beam") else colour
                grip(m, body, q, s, coat(odd[one]) if one in odd else colour, stuff, one == "door 0")
        corner = car["window"][0]
        for s in (-1, 1):                         # mirrors
            if wreck and s > 0:
                continue
            x, z = corner[0] + 0.1, corner[1] + 0.035
            q = out(x, z, s)
            shell = trim() if bare_plastic else gloss() if car.get("roof_dark") else colour
            size = (0.05, 0.1, 0.066) if car["size"][2] < 1.6 else (0.055, 0.105, 0.1)
            at = q + (0.02, s * (size[1] + 0.055), size[2] * 0.75)
            blob(m, body, q + (0.0, s * 0.035, 0.015), (0.03, 0.05, 0.016), trim())
            mirror(m, body, at, size, s, shell, not boxy)
        slope = (z1 - z0) / (x1 - x0)
        for y, w in ((-0.05, 0.58), (0.55, 0.52)):        # wipers
            p = [body.reach((0, y - k * w, z0 + 0.055 + 0.05 * k), 0, -1) + (-0.012, 0, 0.008) for k in np.linspace(0, 1, 6)]
            m.tube([tuple(q) for q in p], 0.0055, trim(), 6)
            m.tube([(p[0][0] - 0.03, y + 0.02, z0 + 0.02), tuple(p[2] + (-0.012, 0, 0.012))], 0.006, trim(), 6, smooth=False)
        if x3 - x2 < 0.7 and long - x3 < 0.4 and not back_ and not car.get("soft"):
            p = [body.reach((0, y, z3 + 0.075 + 0.02 * abs(y)), 0, 1) + (0.012, 0, 0) for y in np.linspace(0.0, 0.36, 5)]
            m.tube([tuple(q) for q in p], 0.006, trim(), 6)
        x = x2 - 0.15 if not boxy else x1 + 0.1
        q = body.reach((x, 0 if not boxy else 0.45, 0), 2, 1)
        if boxy or back_ or name in ("hatch", "retro", "city", "minibus", "panel van"):
            m.tube([tuple(q - (0, 0, 0.005)), tuple(q + (0.2, 0, 0.28))], 0.0026, trim(), 6, smooth=False)
        elif not car.get("soft"):                 # a fin
            blob(m, body, q + (0, 0, 0.006), (0.09, 0.015, 0.024), colour, 1.8)
        if "strip" in car:
            for s in (-1, 1):
                for a, b in ((car["wheels"][0] + body.arch + 0.02, car["wheels"][1] - body.arch - 0.02), (0.3, car["wheels"][0] - body.arch - 0.02), (car["wheels"][1] + body.arch + 0.02, long - 0.3)):
                    if car["strip"] > body.r + body.arch and a < 0.5:
                        a, b = 0.35, long - 0.35
                    elif b - a < 1 or car["strip"] > body.r + body.arch:
                        continue
                    cuts = [a, *[d for d in doors if a < d < b], b]
                    for c, d in zip(cuts, cuts[1:]):
                        p = np.array([out(x, car["strip"], s) for x in np.linspace(c + 0.006, d - 0.006, 7)])
                        n = len(p)
                        across = np.array(((0.0, -0.02), (0.008, -0.017), (0.01, 0.0), (0.008, 0.017), (0.0, 0.02)))
                        grid = p[:, None] + np.stack((np.zeros((n, 5)), np.broadcast_to(across[:, 0] * s, (n, 5)), np.broadcast_to(across[:, 1], (n, 5))), -1)
                        i, j = (q.ravel() for q in np.meshgrid(np.arange(n - 1), np.arange(4), indexing="ij"))
                        k = i * 5 + j
                        put(m, body, grid.reshape(-1, 3), np.concatenate((np.column_stack((k, k + 5, k + 6)), np.column_stack((k, k + 6, k + 1)))), trim())
        if car.get("step"):
            for s in (-1, 1):
                a, b = car["wheels"][0] + body.arch + 0.12, car["wheels"][1] - body.arch - 0.12
                m.tube([(a, s * (half - 0.2), car["bottom"] + 0.02), (a + 0.08, s * (half + 0.01), car["bottom"] - 0.03), (b - 0.08, s * (half + 0.01), car["bottom"] - 0.03), (b, s * (half - 0.2), car["bottom"] + 0.02)], 0.03, trim(), 14)
                m.box((b - a - 0.2, 0.12, 0.012), ((a + b) / 2, s * (half - 0.04), car["bottom"] - 0.008), trim(), 0.004)
        if car.get("spare"):
            high = max(0.9, lines["top"](long) - 0.2)
            back = max(body.reach((0, y, high + k), 0, 1)[0] for y in (0, 0.25) for k in (-body.r * 0.8, 0, body.r * 0.8))
            inner = m.place
            m.place = inner @ Matrix.Translation((back + car["tyre"][0] / 2000 + 0.02, 0, high))
            wheels.wheel(m, (0, 0, 0), car["tyre"], car["rim"], 1, car["bolts"])
            m.place = inner
        if back_ or car.get("clad") and boxy or car.get("step"):    # mud flaps
            for x in (car["wheels"][1],):
                for s in (-1, 1):
                    m.box((0.008, 0.24, 0.26), (x + body.arch + 0.01, s * (half - 0.16), car["bottom"] - 0.17), trim(), 0.002)
        extras(m, body, car, colour, gone)
        if "latch" in car and "lid" not in gone:  # the handle of a tailgate, in a black dish
            q = body.reach((0, 0, car["latch"]), 0, 1)
            blob(m, body, q, (0.004, 0.088, 0.03), gloss(), 5)
            blob(m, body, q + (0.012, 0, 0.006), (0.006, 0.076, 0.013), trim(), 4)
        badges(m, body, car, name, gone)
        if not boxy and not back_:                # red reflectors low at the back
            for s in (-1, 1):
                q = body.reach((0, s * half * 0.72, car["bottom"] + 0.19), 0, 1)
                blob(m, body, q, (0.012, 0.075, 0.016), plain("tail lamp strip", (0.5, 0.02, 0.014), 0.25), 5, turn=s * 0.16)
    if "bumper front" not in gone:
        z = car["plate"][0] - 0.06
        x = min(body.reach((0, y, z + h), 0, -1)[0] for y in (0, 0.2) for h in (0.01, 0.06, 0.115))
        inner = m.place
        facing()
        plate(m, body, f"front {v}", PLATES[v], x, z)
        m.place = inner
    if "lid" not in gone:
        z = car["plate"][1] - 0.06
        x = max(body.reach((0, y, z + h), 0, 1)[0] for y in (0, 0.2) for h in (0.01, 0.06, 0.115))
        y = 0.0
        if car.get("spare"):
            y, z = half - 0.33, car["bottom"] + 0.12
            x = max(body.reach((0, s, z + h), 0, 1)[0] for s in (y - 0.2, y + 0.2) for h in (0.01, 0.115))
        inner = m.place
        facing()
        m.place = m.place @ Matrix.Translation((y, 0, 0))
        plate(m, body, f"back {v}", PLATES[v], x, z, back=True)
        m.place = inner
    if "hood" in gone:                            # what is under it
        engine, a = plain("engine", (0.13, 0.13, 0.135), 0.5, 0.6), car["wheels"][0]
        m.box((0.9, half * 1.5, 0.02), (a, 0, 0.4), dark(), 0)
        m.box((0.42, 0.5, 0.26), (a, 0.02, 0.42), engine, 0.03)
        m.box((0.5, 0.2, 0.09), (a, 0.02, 0.68), plain("engine cover", (0.25, 0.25, 0.26), 0.35, 0.8), 0.02)
        for k in range(4):
            m.tube([(a - 0.18 + k * 0.12, 0.12, 0.72), (a - 0.17 + k * 0.12, 0.3, 0.7), (a - 0.1 + k * 0.05, 0.42, 0.55)], 0.009, black_plastic(), 6)
        m.box((0.2, 0.26, 0.2), (a + 0.12, -half * 0.62, 0.5), black_plastic(), 0.01)
        m.rod(0.12, 0.09, (a - 0.05, half * 0.5, 0.68), black_plastic(), sides=28)
        pushed = bent(body, [(0.1, y, 0.6) for y in np.linspace(-half * 0.65, half * 0.65, 7)])[:, 0].max()
        m.box((0.05, half * 1.3, 0.34), (max(0.32, pushed + 0.05), 0, 0.36), dark_steel(), 0.005)
        m.tube([(0.36, 0.3, 0.66), (0.5, 0.25, 0.72), (a - 0.1, 0.1, 0.7)], 0.02, black_plastic(), 10)

    # ---------------------------------------------------------------- wheels
    m.place = outer
    kinds, size = car["rim"], car["tyre"]
    for n, (x, s) in enumerate((x, s) for x in car["wheels"] for s in (-1, 1)):
        flat = wreck["flat"].get(n, 0.0) if wreck else 0.0
        bare = bool(wreck) and n in wreck["bare"]
        level_ = min(wreck["flat"].values()) if wreck else 0.0
        z = body.r - (flat if flat else level_)
        wheels.wheel(m, (s * (half - size[0] / 2000 - 0.012), x - long / 2, z), size, "steel" if wreck and kinds not in ("steel", "van") and n % 2 else kinds, s, car["bolts"], 0.7 * n + 0.3, flat or (level_ if wreck and not bare else 0), bare, drum=x > 2 and name in ("city", "classic", "field", "single cab"), black=bool(car.get("black_wheels")))
        if bare:                                  # it stands on blocks
            for k in range(2):
                m.box((0.24, 0.2, 0.1), (s * (half - 0.35), x - long / 2, 0.1 * k), plain("block", (0.32, 0.31, 0.29), 0.95, bump=1.0, grain=80), 0.004, turn=(0, 0, 9 * k))
