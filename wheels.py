"""Car wheels: a tyre with tread and sidewalls, and rims of several kinds.

A size reads as on a real tyre: 195, 65, 15 is 195 mm wide, its sides 65% of that high, on a 15 inch rim.
"""

import math

import numpy as np
from mathutils import Matrix

import shapes
from kit import black_plastic, dark_steel, plain, scan

TREAD = 0.4                                       # metres the tyre's picture covers: its left half is tread, its right half the side


def tall(size):
    """How far from its middle to the road."""
    return size[2] * 0.0254 / 2 + size[0] / 1000 * size[1] / 100


def rubber(): return scan("yard_tyre", TREAD)
def alloy(): return plain("wheel alloy", (0.52, 0.53, 0.55), 0.24, 0.85)
def pressed(shade=(0.4, 0.41, 0.42)): return plain("wheel steel", shade, 0.42, 0.5)
def dull(): return plain("wheel inside", (0.12, 0.12, 0.125), 0.6, 0.5)


def ring(m, profile, material, sides, uv=None, shape=None):
    """Turned round z. uv: across the picture for each point of the profile, it goes round along the picture. shape: moves the points."""
    a = np.arange(sides + 1) * 2 * math.pi / sides
    r, z = np.array(profile, float).T
    points = np.stack((r[:, None] * np.cos(a), r[:, None] * np.sin(a), np.repeat(z[:, None], sides + 1, 1)), -1)
    round_ = max(1, round(2 * math.pi * r.max() / TREAD)) * TREAD
    across = np.concatenate(((0,), np.cumsum(np.hypot(np.diff(r), np.diff(z))))) if uv is None else np.array(uv)
    skin = np.stack(np.broadcast_arrays(across[:, None], a[None] / (2 * math.pi) * round_), -1)
    k, j = (v.ravel() for v in np.meshgrid(np.arange(len(r) - 1), np.arange(sides), indexing="ij"))
    n = k * (sides + 1) + j
    tri = np.concatenate((np.column_stack((n, n + sides + 1, n + sides + 2)), np.column_stack((n, n + sides + 2, n + 1))))
    points = points.reshape(-1, 3)
    m.skin(points if shape is None else shape(points), tri, material, skin.reshape(-1, 2))


def tyre(m, size, flat=0.0, bare=False):
    """Its middle at the origin, its axle along z. bare: without a rim, so one sees the inside of it. flat: how much lower its middle is than it should be, metres. Down is -x then."""
    wide, rim, top = size[0] / 2000, size[2] * 0.0254 / 2, tall(size)
    high = top - rim
    side = [(rim - 0.004, 0.66), (rim + 0.006, 0.8), (rim + 0.02, 0.86), (rim + high * 0.3, 0.965), (rim + high * 0.52, 1.0), (rim + high * 0.72, 0.985), (rim + high * 0.88, 0.925), (rim + high * 0.96, 0.85)]
    crown = [(top - 0.0035, 0.76), (top - 0.001, 0.6), (top, 0.3)]
    if not m.detail:
        side, crown = [side[0], side[4], side[7]], [crown[1]]
    half = [*side, *crown]
    uv = [TREAD * (0.5 + 0.5 * min(1, max(0, (r - rim) / high)) * 0.98) for r, _ in side]
    sides = 72 if m.detail else 18

    def squash(p):
        low = -(top - flat)
        push = np.clip(low - p[:, 0], 0, None)
        near = np.clip(1 - (p[:, 0] - low) / (high * 1.3), 0, 1) * (np.hypot(p[:, 0], p[:, 1]) > rim + 0.01)
        q = p.copy()
        q[:, 0] += push
        q[:, 2] *= 1 + 0.32 * near ** 2 * min(1, flat / 0.05)
        return q
    shape = squash if flat else None
    for s in (-1, 1):
        ring(m, [(r, s * z * wide) for r, z in side][::s], rubber(), sides, uv[::s], shape)
    # The edge of the tread is on the other half of the picture, so the surfaces meet there.
    line = [(side[-1][0], side[-1][1]), *crown]
    line = [(r, -z) for r, z in line] + [(r, z) for r, z in line[::-1]]
    across = [TREAD * (0.25 + 0.27 * z) for _, z in line]
    ring(m, [(r, z * wide) for r, z in line], rubber(), sides, across, shape)
    if bare:
        within = [(rim - 0.004, 0.66), (rim, 0.56), (rim + 0.012, 0.64), (rim + high * 0.35, 0.86), (rim + high * 0.7, 0.84), (top - 0.018, 0.6), (top - 0.013, 0.0)]
        within = within if m.detail else within[::3]
        ring(m, [(r, z * wide) for r, z in within + [(r, -z) for r, z in within[-2::-1]]], plain("tyre inside", (0.021, 0.021, 0.022), 0.7, bump=0.15), sides, shape=shape)


def pierced(m, r, height, holes, material, edge=0.012, cell=0.011, inner=None, bevel=0.0):
    """A round plate, its height at every distance from the middle, with holes: holes(x, y) is below 0 in them. inner: what their walls are made of. bevel: how far its edges round off."""
    many = max(3, round(r / cell)) if m.detail else 4
    rings, points = [], []
    sides = 72 if m.detail else 16
    far = np.linspace(0.02, r, many + 1)
    a = np.arange(sides) * 2 * math.pi / sides
    points = np.concatenate([np.column_stack((f * np.cos(a), f * np.sin(a), np.zeros(sides))) for f in far])
    k, j = (v.ravel() for v in np.meshgrid(np.arange(many), np.arange(sides), indexing="ij"))
    n, o = k * sides + j, k * sides + (j + 1) % sides
    tri = np.concatenate((np.column_stack((n, n + sides, o + sides)), np.column_stack((n, o + sides, o))))
    if m.detail:
        if bevel:                                 # small triangles along the edges
            middle = points[tri].mean(1)
            points, tri = shapes.finer(points, tri, np.abs(holes(middle[:, 0], middle[:, 1])) < cell * 0.7)[:2]
        for off in (0.0, bevel * 0.5, bevel * 1.0, bevel * 1.6) if bevel else (0.0,):            # lines along the edges, so that they round off evenly
            points, tri = shapes.split(points, tri, holes(points[:, 0], points[:, 1]) - off, near=0.0004, where=lambda p, off=off: holes(p[:, 0], p[:, 1]) - off)
        middle = points[tri].mean(1)
        tri = tri[holes(middle[:, 0], middle[:, 1]) > 0]
        points, tri, _ = shapes.alone(points, tri)
    points[:, 2] = height(np.hypot(points[:, 0], points[:, 1]))
    if bevel and m.detail:
        points[:, 2] -= bevel * np.clip(1 - holes(points[:, 0], points[:, 1]) / (bevel * 1.6), 0, 1) ** 2
    m.skin(points, tri, material)
    if m.detail:                                  # the walls of the holes
        edges, _ = shapes.border(points, tri)
        within = np.hypot(*points[edges[:, 0], :2].T) < r - 0.002
        edges = edges[within & (np.hypot(*points[edges[:, 0], :2].T) > 0.021)]
        n = len(edges)
        top = points[edges.ravel()]
        low = top - (0, 0, edge)
        a_ = np.arange(n) * 2
        m.skin(np.concatenate((top, low)), np.concatenate((np.column_stack((a_ + 1, a_, a_ + 2 * n)), np.column_stack((a_ + 1, a_ + 2 * n, a_ + 2 * n + 1)))), inner or material)


# Alloy rims, as strokes of a pen: how many times round, how large the middle is, how deep it sits, then strokes from (how far out, which way) to
# (how far out, which way), half as wide at each end. Ways are in steps of one turn round, all lengths in parts of the rim. Two: polished in front, dark behind.
RIMS = {
    "five": (5, 0.27, 0.16, [((0.2, 0), (0.96, 0), 0.13, 0.2)], [((0.52, 0), (0.98, 0), 0.02, 0.06)], False),
    "blade": (8, 0.24, 0.1, [((0.18, 0), (0.4, 0.035), 0.085, 0.095), ((0.4, 0.035), (0.6, 0.105), 0.095, 0.11), ((0.6, 0.105), (0.8, 0.21), 0.11, 0.135), ((0.8, 0.21), (0.98, 0.34), 0.135, 0.165)], [], True),
    "ten": (10, 0.25, 0.2, [((0.2, 0), (0.97, 0), 0.042, 0.05)], [], False),
    "turbine": (7, 0.26, 0.14, [((0.2, 0), (0.97, 0.12), 0.075, 0.07), ((0.45, 0.04), (0.97, -0.2), 0.05, 0.06)], [], True),
    "tree": (11, 0.36, 0.06, [((0.3, 0), (0.62, 0), 0.05, 0.04), ((0.6, 0), (0.98, 0.25), 0.036, 0.045), ((0.6, 0), (0.98, -0.25), 0.036, 0.045)], [], True),
    "six": (6, 0.5, 0.1, [((0.3, 0), (0.98, 0), 0.2, 0.25)], [], False),
    "six twin": (6, 0.34, 0.12, [((0.2, 0), (0.98, 0), 0.13, 0.2)], [((0.6, 0), (0.92, 0), 0.028, 0.05)], False),
    "mesh": (14, 0.27, 0.22, [((0.25, 0), (0.97, 0.75), 0.026, 0.028), ((0.25, 0), (0.97, -0.75), 0.026, 0.028)], [], False),
}


def drawn(kind, r):
    """A function that is above 0 where that rim is metal."""
    many, hub, _, strokes, slots, _ = RIMS[kind]
    step = 2 * math.pi / many

    def swept(x, y, lines):                       # strokes that follow each other, as one smooth curve
        knots = [lines[0][0], *(line[1] for line in lines)]
        out = np.array([one[0] for one in knots]) * r
        bend = np.polyfit(out, [one[1] * step for one in knots], 3)
        wide = np.polyfit(out, [lines[0][2] * r, *(line[3] * r for line in lines)], 2)
        far = np.hypot(x, y)
        a = np.arctan2(y, x) - np.polyval(bend, far)
        a = (a / step + 0.5) % 1 - 0.5
        lean = np.polyval(np.polyder(bend), far) * far
        return np.abs(a) * step * far / np.sqrt(1 + lean * lean) - np.polyval(wide, far)

    def pen(x, y, lines, k):
        a, far, best = np.arctan2(y, x), np.hypot(x, y), None
        a = (a / step + 0.5) % 1 - 0.5
        for (r1, a1), (r2, a2), w1, w2 in lines:
            p, q = (np.array((s * math.cos(t * step), s * math.sin(t * step))) for s, t in ((r1 * r, a1), (r2 * r, a2)))
            for turn in (-1, 0, 1):               # strokes of the next ones reach in here
                u, v = far * np.cos((a + turn) * step), far * np.sin((a + turn) * step)
                way = q - p
                t = np.clip(((u - p[0]) * way[0] + (v - p[1]) * way[1]) / (way @ way), 0, 1)
                d = np.hypot(u - p[0] - t * way[0], v - p[1] - t * way[1]) - (w1 + (w2 - w1) * t) * r
                best = d if best is None else shapes.either(best, d, k)
        return best

    def metal(x, y):
        far = np.hypot(x, y)
        d = shapes.either(shapes.either(swept(x, y, strokes) if kind == "blade" else pen(x, y, strokes, 0.006), far - hub * r, 0.012), 0.95 * r - far, 0.01)
        if slots:
            d = np.maximum(d, -pen(x, y, slots, 0.0))
        return -d
    return metal


def spokes(m, kind, r, face, black=False):
    """The middle of an alloy rim. r: where its spokes end, face: how far out they stand there."""
    _, hub, deep, _, _, two = RIMS[kind]
    dark = plain("wheel alloy dark", (0.028, 0.029, 0.031), 0.3, 0.5)
    front = dark if black else plain("wheel alloy cut", (0.62, 0.63, 0.65), 0.2, 0.95) if two else alloy()
    dish = shapes.Line([(0, face - deep * r * 0.9), (hub * r, face - deep * r), (0.6 * r, face - deep * r * 0.42), (0.9 * r, face - 0.003), (r, face - 0.004)])
    pierced(m, r, dish, drawn(kind, r), front, 0.034, 0.0095 if kind in ("five", "six twin") else 0.013, dark if two or black else alloy(), 0.0018 if kind == "mesh" else 0.004)
    middle = face - deep * r * 0.9
    m.lathe([(0.03, middle - 0.004), (0.03, middle + 0.004), (0.026, middle + 0.007), (0, middle + 0.008)], (0, 0, 0), dark if two else front, sides=30, caps=False)
    return middle


def wheel(m, at, size, kind, side, bolts=5, turn=0.0, flat=0.0, bare=False, drum=False, black=False):
    """at: the middle of its axle's end, over the middle of the tyre. side: -1 or 1, the way it faces along x. kind: of rim. bare: only the rim is left."""
    outer = m.place
    m.place = outer @ Matrix.Translation(at) @ Matrix.Rotation(math.radians(90 * side), 4, "Y")
    if not bare:
        if side > 0 and flat:                     # down is the other way then
            m.place = m.place @ Matrix.Rotation(math.pi, 4, "Z")
        tyre(m, size, flat)
    m.place = m.place @ Matrix.Rotation(turn, 4, "Z")
    r, h = size[2] * 0.0254 / 2, size[0] / 2000
    steel_one = kind in ("steel", "cap", "field", "van")
    metal = pressed((0.62, 0.61, 0.57)) if kind == "field" else pressed((0.05, 0.05, 0.052)) if kind == "cap" else pressed() if steel_one else plain("wheel alloy dark", (0.028, 0.029, 0.031), 0.3, 0.5) if black or RIMS[kind][5] else alloy()
    lip = h * 0.74
    sides = 60 if m.detail else 16
    barrel = [(r + 0.008, -lip), (r + 0.009, -lip + 0.004), (r - 0.004, -lip + 0.012), (r - 0.012, -lip + 0.04), (r - 0.032, -0.01), (r - 0.03, 0.02), (r - 0.012, lip - 0.035), (r - 0.006, lip - 0.014), (r + 0.007, lip - 0.005), (r + 0.01, lip), (r + 0.007, lip + 0.003)]
    ring(m, barrel if m.detail else [barrel[0], barrel[4], barrel[-1]], metal, sides)
    if kind in ("steel", "van", "field"):
        n, big, at_ = {"steel": (12, 0.0155, 0.7), "van": (8, 0.021, 0.68), "field": (8, 0.024, 0.68)}[kind]

        def holes(x, y):
            a = (np.arctan2(y, x) * n / (2 * math.pi) + 0.5) % 1 - 0.5
            far = np.hypot(x, y)
            return np.hypot((far - r * at_) * (0.85 if kind == "steel" else 1.0), a * 2 * math.pi / n * far * (1.0 if kind == "steel" else 0.72)) - big
        dish = shapes.Line([(0, lip - 0.03), (r * 0.22, lip - 0.03), (r * 0.3, lip - 0.042), (r * 0.44, lip - 0.05), (r * 0.56, lip - 0.022), (r * 0.66, lip - 0.02), (r * 0.8, lip - 0.032), (r - 0.012, lip - 0.052)])
        pierced(m, r - 0.012, dish, holes, metal)
        m.lathe([(0.031, lip - 0.03), (0.031, lip - 0.012), (0.026, lip - 0.007), (0, lip - 0.006)], (0, 0, 0), black_plastic() if kind == "steel" else metal, sides=28, caps=False)
        face = lip - 0.035
    elif kind == "cap":                           # a steel one behind a silver hubcap
        def holes(x, y):                          # noqa: E306
            n = 9
            a = np.arctan2(y, x) + 0.35 * np.hypot(x, y) / r
            a = ((a * n / (2 * math.pi) + 0.5) % 1 - 0.5) * 2 * math.pi / n
            far = np.hypot(x, y)
            u, v, c = np.abs(far - r * 0.7) - r * 0.17 + 0.005, np.abs(a) * far - 0.007 - 0.1 * (far - r * 0.5), 0.005         # with round corners
            return np.minimum(np.maximum(u, v), 0) + np.hypot(np.maximum(u, 0), np.maximum(v, 0)) - c
        dish = shapes.Line([(0, lip + 0.006), (r * 0.3, lip + 0.004), (r * 0.6, lip - 0.002), (r * 0.9, lip + 0.002), (r - 0.002, lip - 0.004)])
        pierced(m, r - 0.001, dish, holes, plain("wheel cap", (0.46, 0.47, 0.48), 0.35, 0.35), 0.016, bevel=0.0015)
        m.rod(r * 0.8, 0.004, (0, 0, lip - 0.035), pressed((0.05, 0.05, 0.052)), sides=36)
        m.lathe([(0.032, lip + 0.004), (0.031, lip + 0.009), (0, lip + 0.01)], (0, 0, 0), plain("wheel cap", (0.46, 0.47, 0.48), 0.35, 0.35), sides=28, caps=False)
        face = None
    else:
        face = spokes(m, kind, r - 0.004, lip + 0.001, black)
    if m.detail and face is not None:             # nuts, and the valve
        for k in range(bolts):
            a = 2 * math.pi * (k + 0.5) / bolts
            m.rod(0.0095, 0.012, (0.053 * math.cos(a), 0.053 * math.sin(a), face - 0.002), dark_steel(), sides=6)
    if m.detail:
        m.rod(0.0045, 0.03, ((r - 0.02) * math.cos(0.3), (r - 0.02) * math.sin(0.3), lip - 0.045), black_plastic(), sides=8)
    if drum:                                      # what is behind it: a drum, or a disc with its caliper
        m.lathe([(0.115, -0.05), (0.12, -0.045), (0.12, 0.0), (0.112, 0.008), (0, 0.008)], (0, 0, 0), dull(), sides=36)
    else:
        disc = min(r - 0.035, 0.145)
        m.lathe([(disc, -0.012), (disc, 0.01), (disc * 0.62, 0.01), (disc * 0.6, 0.03), (0, 0.03)], (0, 0, 0), plain("wheel disc", (0.42, 0.41, 0.4), 0.34, 0.9), sides=44)
        m.box((0.05, 0.14, 0.07), (-disc * 0.86, 0, -0.035), dull(), 0.012)
    m.place = outer
