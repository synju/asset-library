"""An old hatchback from around 1980 with three doors: flat panels with tight edges, thin pillars, a broad one at the back, and bumper beams of their own."""

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from car_cages import Rows

COLUMNS = "f0 f1 f2 f3 f4 s5 s6 a0 a1 a2 c a3 a4 d0 m1 m2 p0 d1 p1 m3 r0 r1 r2 r3 r4 r5 s7 t5 g4 g3 g2 g1 g0".split()
# where each column usually is; the round ends come from Rows.ends
rows = Rows(COLUMNS, (0, 0, 0, 0, 0, 0.13, 0.25, 0.405, 0.6, 0.71, 0.85, 0.97, 1.155, 1.25, 1.6, 1.95, 2.33, 2.39, 2.45, 2.62, 2.805, 3.0, 3.11, 3.25, 3.36, 3.555, 3.64, 3.715, 0, 0, 0, 0, 0), 3.82)
NOSE = (0, 0), (0.2, 0.001), (0.39, 0.004), (0.56, 0.011), (0.7, 0.03)
TAIL = (0, 0), (0.18, 0.001), (0.34, 0.004), (0.49, 0.01), (0.66, 0.026)


def ends(*where, wide=0.0):
    return rows.ends(*where, wide, NOSE, TAIL)


def part(r, c):
    """What each face belongs to. c: the column at its front edge."""
    i = COLUMNS.index
    n = i(c)
    if r < 0:                                     # add() makes the bottom
        return None
    if r >= 6:
        if n < i("c"):
            return "hood"
        if c == "c":
            return "cowl" if r > 6 else "body"
        if r > 6 and i("a3") <= n < i("m1"):
            return "screen edge"
        if n >= i("r4"):
            return "screen edge back" if n >= i("r5") and r > 6 else "lid"
        return "body"
    if r == 0 and n < i("a0"):                    # a black chin
        return "valance"
    if r >= 3 and n >= i("g3") or r >= 4 and n >= i("g4"):       # narrower between the lamps
        return "lid"
    if r == 5 and i("a4") <= n < i("r2") and c not in ("p0", "d1"):
        return "window edge"
    if r >= 1 and i("d0") <= n < i("d1"):
        return "door 0"
    return "body"


def add(net):
    """The bumper beams: bars round the front and the back, their ends turned into the body."""
    # in the plan: (from the end of the car, y, which way is inwards), from the side to the middle; then across the bar: (how far in, z)
    plan = ((0.335, 0.785, 0, -1), (0.335, 0.822, 0, -1), (0.325, 0.834, 0, -1), (0.22, 0.834, 0, -1), (0.11, 0.824, 0.3, -0.95), (0.055, 0.795, 0.7, -0.7), (0.022, 0.73, 0.95, -0.3), (0.01, 0.6, 1, 0), (0.004, 0.4, 1, 0), (0.001, 0.2, 1, 0))
    plan += ((0.0, 0.0, 1, 0), *[(x, -y, a, -b) for x, y, a, b in plan[::-1]])
    bar = (0.07, 0.405), (0.006, 0.405), (0.0, 0.412), (0.0, 0.44), (-0.007, 0.446), (-0.007, 0.466), (0.0, 0.472), (0.0, 0.5), (0.006, 0.507), (0.07, 0.507)
    for back in (False, True):
        grid = []
        for deep, z in bar:
            line = [(x + deep * a, y + deep * b) for x, y, a, b in plan]
            grid.append([net.place(3.82 - x if back else x, -y if back else y, z + 0.03 * back) for x, y in line])
        net.patch(grid, "beam")
        for k, much in ((1, 1.0), (2, 1.0), (3, 1.5), (4, 1.0), (5, 1.0), (6, 1.5), (7, 1.0), (8, 1.0)):
            for a, b in zip(grid[k], grid[k][1:]):
                net.sharp[min(a, b), max(a, b)] = much
    # a rain gutter down the front pillar and along the edge of the roof
    line = [net.at[6, c] for c in COLUMNS[COLUMNS.index("a3"):COLUMNS.index("r5")]]
    line = [(x, y - 0.012 * (n in (0, len(line) - 1)), z - 0.006 * (n in (0, len(line) - 1))) for n, (x, y, z) in enumerate(line)]      # its ends go into the body
    for s in (-1, 1):
        way = line[::-1] if s > 0 else line       # from left to right, seen from outside
        net.patch([[net.place(x, s * (y + out), z + up) for x, y, z in way] for out, up in ((-0.004, -0.007), (0.006, -0.005), (0.007, 0.003), (-0.006, 0.004))], "valance", 1.5)
    flap(net)
    bottom(net)


def flap(net):
    """The fuel flap in the broad back pillar: a lid just proud of the skin, on a black one that shows as an even gap round it."""
    kept = net.points, net.faces, net.tags
    net.points, net.faces, net.tags = np.array(net.points, float), np.array(net.faces), np.zeros(len(net.tags), int)
    p, quads, _ = net.round(3)                    # where the skin will be
    net.points, net.faces, net.tags = kept
    tree = BVHTree.FromPolygons(p.tolist(), quads.tolist())
    for off, tag in ((0.0006, "valance"), (0.0022, "body")):
        grid = []
        for v in (-1, -0.5, 0, 0.5, 1):
            line = []
            for u in (1, 0.5, 0, -0.5, -1):       # from left to right, seen from outside
                k = 0.92 if abs(u * v) == 1 else 1
                at, way, *_ = tree.ray_cast(Vector((3.315 + 0.07 * u * k, 2, 1.015 + 0.062 * v * k)), Vector((0, -1, 0)))
                line.append(net.place(*(at + way * (off if way.y > 0 else -off))))
            grid.append(line)
        net.patch(grid, tag)


def bottom(net):
    """The black underside, a piece of its own just inside the lower edge of the skin, so that this edge folds in cleanly up to the wheel arches."""
    i, made = COLUMNS.index, {}

    def point(r, c, s):
        x, y, z = net.at[r, c]
        s = 0 if y == 0 else s
        if (r, c, s) not in made:
            if r == 0:
                x, y, z = x + 0.008 * (1 if x < 0.2 else -1 if x > 3.65 else 0), max(y - 0.007, 0), z + 0.005
            made[r, c, s] = net.place(x, s * y, z)
        return made[r, c, s]
    for a, b in (("f0", "a0"), ("a4", "r0"), ("r5", "g0")):
        for c, d in zip(COLUMNS[i(a):i(b)], COLUMNS[i(a) + 1:]):
            for low, up in ((-2, -1), (-1, 0)):
                for s in (-1, 1):
                    four = [point(low, c, s), point(low, d, s), point(up, d, s), point(up, c, s)]
                    net.faces.append(four if s < 0 else four[::-1])
                    net.tags.append("valance")


DESIGN = dict(
    columns=COLUMNS, part=part, lip=0.045, windows=("a4", "d0", "m1", "m2", "p0", "d1", "p1", "m3", "r0", "r1", "r2"), add=add,
    glass={"windscreen": ("a3", "m1"), "back window": ("r5", "g4")},
    arches=((0.78, 0.296, 0.33, ("a0", "a1", "a2", "c", "a3", "a4")), (3.18, 0.296, 0.33, ("r0", "r1", "r2", "r3", "r4", "r5"))),
    car=dict(screens=((1.05, 0.93), (1.64, 1.35), (3.24, 1.33), (3.69, 0.945)), belt=((1.0, 0.89), (1.3, 0.91), (3.6, 0.925)), cabin=(0.755, 0.32), doors=(1.25, 2.39), pillars=((2.39, 0.08),), top=((0, 0.8), (0.07, 0.835), (0.3, 0.865), (0.6, 0.888), (1.05, 0.93), (1.4, 0.94), (3.5, 0.95), (3.82, 0.93)),
             round_=((0.6, 0.698, 0.086),), grilles=(((0, 0.794), (0.772, 0.794), (0.772, 0.596), (0, 0.596)),), tails=(((0.56, 0.625), (0.56, 0.765), (0.92, 0.765), (0.92, 0.625)),), beam=(0.405, 0.507, 0.055), plate=(0.33, 0.69), strip=0.73, letters=0.465, flap_at=(9, 0)),
    rows={
        -2: rows.line(0.21, 0.45, **ends(0.22, 0.215, 0.22, 0.24, wide=-0.35), s5=(0.24, 0.45, 0.21), s6=(0.34, 0.45, 0.205), s7=(3.55, 0.45, 0.225), t5=(3.6, 0.45, 0.235)),
        -1: rows.line(0.203, 0.72, **ends(0.12, 0.212, 0.12, 0.238, wide=-0.05), s5=(0.2, 0.71, 0.211), s6=(0.28, 0.72, 0.208), s7=(3.61, 0.72, 0.212), t5=(3.66, 0.71, 0.225)),
        0: rows.line(0.205, 0.762, **ends(0.08, 0.215, 0.09, 0.24, wide=-0.01), s5=(0.15, 0.745, 0.213), s6=(0.26, 0.76, 0.21), s7=(None, 0.76, 0.213), t5=(3.695, 0.745, 0.226)),
        1: rows.line(0.288, 0.784, **ends(0.066, 0.3, 0.068, 0.33), s5=(0.138, 0.762, 0.304), s6=(None, 0.782, 0.311), s7=(None, 0.782, 0.32), t5=(3.708, 0.762, 0.328)),
        2: rows.line(0.43, 0.797, **ends(0.057, 0.44, 0.055, 0.46), s5=(None, 0.772, 0.438), s6=(None, 0.794, 0.434), s7=(None, 0.794, 0.45), t5=(3.718, 0.772, 0.458)),
        3: rows.line(0.57, 0.805, **ends(0.055, 0.572, 0.05, 0.578), s5=(None, 0.776, None), s6=(None, 0.8, None), a1=(None, 0.809, None), a2=(None, 0.811, None), c=(None, 0.811, None), a3=(None, 0.809, None),
                r1=(None, 0.809, None), r2=(None, 0.811, None), r3=(None, 0.811, None), r4=(None, 0.809, None), s7=(None, 0.8, None), t5=(3.722, 0.774, 0.576)),
        4: rows.line(0.8, 0.803, **ends(0.058, 0.7, 0.055, 0.8), s5=(None, 0.776, 0.712), s6=(None, 0.798, 0.73), a0=(None, 0.802, 0.748), a1=(None, None, 0.765), a2=(None, None, 0.774), c=(0.86, None, 0.784), a3=(0.99, None, 0.791), a4=(1.15, None, 0.797),
                s7=(3.635, 0.797, 0.802), t5=(3.71, 0.77, 0.802)),
        5: rows.line(0.915, 0.777, **dict(ends(0.064, 0.803, 0.088, 0.888), g3=(3.722, 0.525, 0.888)), s5=(0.142, 0.765, 0.815), s6=(0.255, 0.785, 0.829), a0=(0.41, 0.787, 0.843), a1=(0.59, 0.789, 0.857), a2=(0.735, 0.789, 0.868), c=(0.9, 0.788, 0.882), a3=(1.03, 0.786, 0.894), a4=(1.165, 0.7805, 0.9075), d0=(None, 0.779, 0.9105), m1=(None, None, 0.9135), m2=(None, None, 0.9155), p0=(None, None, 0.917), d1=(None, None, 0.9173), p1=(None, None, 0.9176),
                m3=(None, None, 0.9185), r0=(2.82, 0.776, 0.92), r1=(3.0, 0.774, 0.922), r2=(3.17, 0.771, 0.924), r3=(3.31, 0.768, 0.924), r4=(3.43, 0.764, 0.922), r5=(3.54, 0.757, 0.917), s7=(3.615, 0.747, 0.909), t5=(3.675, 0.73, 0.9)),
        6: rows.line(1.36, 0.602, f0=(0.082, 0, 0.836), f1=(0.083, 0.2, 0.8355), f2=(0.086, 0.39, 0.834), f3=(0.094, 0.56, 0.832), f4=(0.115, 0.685, 0.829), s5=(0.175, 0.718, 0.834), s6=(0.275, 0.73, 0.843), a0=(0.42, 0.736, 0.856), a1=(0.59, 0.739, 0.87), a2=(0.75, 0.739, 0.884), c=(0.945, 0.737, 0.905),
                a3=(1.08, 0.73, 0.932), a4=(1.21, 0.705, 1.022), d0=(1.36, 0.678, 1.128), m1=(1.655, 0.626, 1.333), m2=(1.95, 0.609, 1.353), p0=(2.3, 0.605, 1.36), d1=(2.36, 0.605, 1.36), p1=(2.42, 0.605, 1.36), m3=(2.56, 0.604, 1.359), r0=(2.72, 0.603, 1.357), r1=(2.86, 0.602, 1.353), r2=(2.98, 0.601, 1.348),
                r3=(3.075, 0.6, 1.342), r4=(3.16, 0.6, 1.334), r5=(3.23, 0.601, 1.315), s7=(3.4475, 0.636, 1.138), t5=(3.582, 0.653, 1.023), g4=(3.665, 0.661, 0.947), g3=(3.681, 0.57, 0.945), g2=(3.691, 0.37, 0.943), g1=(3.696, 0.18, 0.942), g0=(3.697, 0, 0.942)),
        7: dict(s5=(0.16, 0.572, 0.843), s6=(0.265, 0.582, 0.855), a0=(0.41, 0.592, 0.87), a1=(0.58, 0.602, 0.885), a2=(0.74, 0.612, 0.898), c=(0.93, 0.622, 0.915), a3=(1.06, 0.68, 0.941), a4=(1.187, 0.656, 1.032), d0=(1.336, 0.63, 1.139), m1=(1.638, 0.577, 1.354), m2=(1.95, 0.555, 1.385), p0=(2.3, 0.551, 1.393),
                d1=(2.36, 0.551, 1.393), p1=(2.42, 0.551, 1.393), m3=(2.56, 0.55, 1.391), r0=(2.72, 0.55, 1.388), r1=(2.86, 0.549, 1.383), r2=(2.98, 0.548, 1.377), r3=(3.08, 0.548, 1.369), r4=(3.172, 0.548, 1.358), r5=(3.243, 0.551, 1.334), s7=(3.463, 0.576, 1.145), t5=(3.598, 0.585, 1.025)),
        8: dict(s5=(0.152, 0.395, 0.847), s6=(0.257, 0.4, 0.86), a0=(0.4, 0.405, 0.876), a1=(0.57, 0.41, 0.892), a2=(0.73, 0.415, 0.905), c=(0.91, 0.42, 0.921), a3=(1.035, 0.47, 0.943), a4=(1.165, 0.455, 1.037), d0=(1.316, 0.437, 1.146), m1=(1.617, 0.4, 1.366), m2=(1.94, 0.385, 1.4), p0=(2.3, 0.382, 1.408),
                d1=(2.36, 0.382, 1.408), p1=(2.42, 0.382, 1.408), m3=(2.56, 0.381, 1.406), r0=(2.72, 0.381, 1.403), r1=(2.86, 0.38, 1.397), r2=(2.98, 0.38, 1.39), r3=(3.085, 0.38, 1.381), r4=(3.18, 0.38, 1.368), r5=(3.252, 0.382, 1.341), s7=(3.472, 0.386, 1.15), t5=(3.609, 0.384, 1.026)),
        9: dict(s5=(0.149, 0.2, 0.849), s6=(0.254, 0.202, 0.862), a0=(0.396, 0.205, 0.879), a1=(0.566, 0.207, 0.895), a2=(0.726, 0.21, 0.908), c=(0.9, 0.212, 0.923), a3=(1.022, 0.238, 0.944), a4=(1.153, 0.23, 1.04), d0=(1.305, 0.22, 1.15), m1=(1.607, 0.202, 1.372), m2=(1.935, 0.194, 1.407), p0=(2.3, 0.192, 1.416),
                d1=(2.36, 0.192, 1.416), p1=(2.42, 0.192, 1.416), m3=(2.56, 0.192, 1.414), r0=(2.72, 0.192, 1.411), r1=(2.86, 0.191, 1.405), r2=(2.98, 0.191, 1.397), r3=(3.087, 0.191, 1.388), r4=(3.184, 0.191, 1.374), r5=(3.257, 0.192, 1.345), s7=(3.477, 0.195, 1.152), t5=(3.614, 0.193, 1.027)),
        10: dict(s5=(0.148, 0, 0.8495), s6=(0.253, 0, 0.863), a0=(0.395, 0, 0.88), a1=(0.565, 0, 0.896), a2=(0.725, 0, 0.909), c=(0.897, 0, 0.924), a3=(1.018, 0, 0.944), a4=(1.149, 0, 1.041), d0=(1.301, 0, 1.151), m1=(1.603, 0, 1.374), m2=(1.933, 0, 1.41), p0=(2.3, 0, 1.419),
                 d1=(2.36, 0, 1.419), p1=(2.42, 0, 1.419), m3=(2.56, 0, 1.417), r0=(2.72, 0, 1.414), r1=(2.86, 0, 1.408), r2=(2.98, 0, 1.4), r3=(3.088, 0, 1.39), r4=(3.185, 0, 1.376), r5=(3.259, 0, 1.346), s7=(3.479, 0, 1.153), t5=(3.616, 0, 1.028)),
    },
    #      row, from, to, how sharp
    along=((4, "f0", "s6", 0.5), (4, "s6", "a1", 1.1), (4, "a1", "r5", 1.8), (4, "r5", "g4", 0.7), (4, "g4", "g0", 0.9), (1, "a4", "r0", 1.4), (0, "f0", "a0", 0.8), (0, "a4", "r0", 3.0), (0, "r5", "g0", 2.0), (5, "f4", "a4", 2.2), (5, "f0", "f4", 0.6), (5, "a4", "r2", 1.6), (5, "r2", "r5", 0.8), (5, "r5", "t5", 0.3), (6, "a3", "g4", 1.6), (7, "a3", "m1", 1.5), (7, "r5", "t5", 1.5), (7, "s5", "c", 1.2),
           (6, "f0", "f4", 0.4), (6, "f4", "a3", 0.8)),
    #       column, from row, to row, how sharp
    across=(("g4", 5, 6, 1.6), ("a3", 6, 10, 1.4), ("m1", 7, 10, 1.2), ("r5", 7, 10, 1.4), ("r4", 7, 10, 0.5), ("p0", 5, 6, 1.0), ("p1", 5, 6, 1.0)),
)
