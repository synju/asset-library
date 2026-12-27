"""A big old boxy 4x4 wagon with five doors: flat sides, an upright windscreen, wings beside a bonnet that lies on top, flares and bumpers bolted on, and its spare wheel on the back door."""

import math

from car_cages import Rows

COLUMNS = "f0 f1 f2 f3 f4 s5 s6 a0 a1 a2 c a3 a4 d0 m1 n1 m2 d1 k k2 m3 d2 r0 r1 r2 r3 r4 q2 t3 u t4 t5 g4 g3 g2 g1 g0".split()
LONG = 4.62
WHEELS, MIDDLE, ARCH = (0.78, 3.51), 0.425, 0.472
# where each column usually is; the round ends come from Rows.ends
rows = Rows(COLUMNS, (0, 0, 0, 0, 0, 0.035, 0.13, 0.3, 0.52, 0.74, 0.95, 1.13, 1.3, 1.42, 1.62, 1.8, 2.2, 2.5, 2.61, 2.74, 2.86, 2.97, 3.1, 3.55, 3.72, 3.9, 4.05, 4.24, 4.38, 4.45, 4.515, 4.592, 0, 0, 0, 0, 0), LONG)
NOSE = (0, 0), (0.21, 0.0015), (0.42, 0.005), (0.66, 0.011), (0.745, 0.016)
TAIL = (0, 0), (0.22, 0.0015), (0.45, 0.005), (0.69, 0.011), (0.745, 0.014)


def ends(front, z, back, zb, wide=0.0):
    return rows.ends(front, z, back, zb, wide, NOSE, TAIL)


def part(r, c):
    """What each face belongs to. c: the column at its front edge."""
    i = COLUMNS.index
    n = i(c)
    if r < 0:
        return "under"
    if r >= 6:
        if n < i("c"):
            return "hood"
        if c == "c":
            return "cowl" if r > 6 else "body"
        if r > 6 and i("a3") <= n < i("m1"):
            return "screen edge"
        if n >= i("t4"):
            return "screen edge back" if r > 6 else "lid"
        return "body"
    if r >= 2 and n >= i("g4"):
        return "lid"
    if r >= 5:                                    # the pillar behind the back door is painted
        return "window edge" if i("a4") <= n < i("q2") and c != "d2" else "body"
    if r >= 1 and i("d0") <= n < i("d2"):
        return "door 0" if n < i("d1") else "door 1"
    return "body"


def sweep(net, places, tag, sharp, turn=False):
    """A closed bar: places has the points of its outline at each step along it, from left to right as seen from outside and upwards on the outside. sharp: {number of the point: how sharp the line through it is}."""
    middle = [[sum(p[k] for p in one) / len(one) for k in range(3)] for one in (places[0], places[-1])]
    flat = [[tuple(m[k] + 0.03 * (p[k] - m[k]) for k in range(3)) for p in one] for m, one in zip(middle, (places[0], places[-1]))]
    ids = [[net.place(*p) for p in one] for one in (flat[0], *places, flat[1])]
    many = len(ids[0])
    net.patch([[one[k % many] for one in ids] for k in range(many + 1)], tag)
    for one in (ids[1], ids[-2]):                 # its ends
        for a, b in zip(one, one[1:] + one[:1]):
            net.sharp[min(a, b), max(a, b)] = 1.6
    for k, much in sharp.items():
        for a, b in zip(ids[1:-1], ids[2:-1]):
            net.sharp[min(a[k], b[k]), max(a[k], b[k])] = much


def bar(net, line, low, high, deep, way):
    """A bumper. line: (x, y, which way out) of its face, from the middle to its end."""
    face = (deep, low + 0.012), (0.012, low), (0.0, low + 0.014), (-0.006, (low + high) / 2), (0.0, high - 0.014), (0.012, high), (deep, high - 0.006)
    half = [[(x + d * math.cos(a), y - d * math.sin(a), z) for d, z in face] for x, y, a in line]
    other = [[(x, -y, z) for x, y, z in one] for one in half]
    whole = half[::-1] + other[1:] if way < 0 else other[::-1] + half[1:]
    sweep(net, whole, "beam", {1: 0.7, 2: 0.7, 4: 0.7, 5: 0.7})


def flare(net, x, s):
    """Round a wheel, bolted on over the edge of the body. The outline goes from under it over its outside to where it meets the body."""
    out = (0.466, 0.835), (0.467, 0.924), (0.477, 0.936), (0.515, 0.934), (0.545, 0.912), (0.552, 0.85)
    turns = [math.radians(a) for a in (-2, 28, 59, 90, 121, 152, 182)]
    places = [[(x + r * math.cos(a), s * y, MIDDLE + r * math.sin(a)) for r, y in out] for a in turns]
    sweep(net, places if s > 0 else places[::-1], "clad", {1: 0.6, 2: 0.5, 3: 0.7, 4: 0.7})


def rail(net, s):
    """The gutter along the edge of the roof. It is called hood so that it is painted but no part of the lining inside."""
    edge, line = [net.at[6, c] for c in COLUMNS[COLUMNS.index("m1"):COLUMNS.index("t4")]], []
    for x in (1.62, 1.7, 1.95, 2.3, 2.7, 3.1, 3.5, 3.9, 4.2, 4.4, 4.47):
        a, b = next((a, b) for a, b in zip(edge, edge[1:]) if a[0] <= x <= b[0])
        line.append((x, *(a[k] + (b[k] - a[k]) * (x - a[0]) / (b[0] - a[0]) for k in (1, 2))))
    out = (-0.014, -0.004), (0.013, -0.004), (0.016, 0.007), (0.01, 0.007), (-0.014, 0.004)
    places = [[(x, s * (y + b - 0.024 * (n in (0, len(line) - 1))), z + d) for b, d in out] for n, (x, y, z) in enumerate(line)]      # its ends sink into the roof
    sweep(net, places if s < 0 else places[::-1], "hood", {1: 1.5, 2: 1.0, 3: 1.0})


def add(net):
    bar(net, ((-0.1, 0, 0), (-0.092, 0.58, 0.03), (-0.083, 0.74, 0.1), (-0.055, 0.85, 0.7), (0.02, 0.898, 1.5), (0.17, 0.902, 1.57)), 0.5, 0.66, 0.085, -1)
    turned = ((0.1, 0, 0), (0.093, 0.58, 0.03), (0.085, 0.74, 0.1), (0.06, 0.85, 0.7), (-0.01, 0.898, 1.5), (-0.12, 0.902, 1.57), (-0.42, 0.902, 1.57))
    bar(net, [(LONG + x, y, math.pi - a) for x, y, a in turned], 0.5, 0.66, 0.085, 1)
    for x in WHEELS:
        for s in (-1, 1):
            flare(net, x, s)
    sweep(net, [[(x, 0.86 + y, z) for y, z in ((0, 0.965), (0.024, 0.968), (0.03, 0.985), (0.026, 1.035), (-0.02, 1.052))] for x in (1.0, 0.97, 0.88, 0.85)], "clad", {})        # where the air pipe goes in
    for s in (-1, 1):                             # what holds the spare wheel, beside its middle
        sweep(net, [[(LONG - 0.02 + a, s * 0.13 + y, z) for a, z in ((0, 0.95), (0.055, 0.95), (0.055, 1.23), (0, 1.23))] for y in (-0.04, 0.04)], "clad", {1: 1.0, 2: 1.0})
    rail(net, -1)
    rail(net, 1)


top = "s5 s6 a0 a1 a2 c a3 a4 d0 m1 n1 m2 d1 k k2 m3 d2 r0 r1 r2 r3 r4 q2 t3 u t4 t5".split()


def over(y, x, z):
    """A row over the bonnet and the roof: y, x and z are (values) for the columns in top."""
    return {c: (a, b, d) for c, a, b, d in zip(top, x, y, z)}


BACK = (2.36, 2.5, 2.63, 2.92, 3.22, 3.37, 3.465, 3.58, 3.8, 4.02, 4.19, 4.3)      # the columns m2 to q2 at the belt line and above

DESIGN = dict(
    columns=COLUMNS, part=part, add=add, lip=0.04, windows=("a4", "d0", "m1", "n1", "m2", "d1", "k", "k2", "m3", "d2", "r0", "r1", "r2", "r3", "r4", "q2"), **{"window round": 0.03},
    glass={"windscreen": ("a3", "m1"), "back window": ("t4", "g4")},
    arches=((WHEELS[0], MIDDLE, ARCH, ("a0", "a1", "a2", "c", "a3", "a4")), (WHEELS[1], MIDDLE, ARCH, ("r0", "r1", "r2", "r3", "r4"))),
    car=dict(size=(LONG, 1.87, 1.92), bottom=0.39, sides=((0, 0.9), (0.12, 0.918), (0.45, 0.93), (0.85, 0.93), (1.0, 0.908)), screens=((1.31, 1.15), (1.6, 1.8), (4.54, 1.765), (4.61, 1.2)), belt=((1.2, 1.13), (4.6, 1.135)),
             top=((0, 1.02), (0.03, 1.05), (0.15, 1.08), (0.7, 1.11), (1.25, 1.14), (1.5, 1.15), (4.3, 1.15), (4.62, 1.31)), cabin=(0.848, 0.17), pillars=((2.5, 0.045), (3.418, 0.07)), doors=(1.42, 2.5, 3.33), rear=(4.28, 4.3, 0.0),
             round_=((0.585, 0.885, 0.092),), grilles=(((0, 0.995), (0.71, 0.995), (0.71, 0.775), (0, 0.775)), ((0, 0.725), (0.3, 0.725), (0.3, 0.698), (0, 0.698))), bars=("chrome", "lines"), tails=(((0.775, 0.73), (0.775, 1.03), (0.9, 1.03), (0.9, 0.73)),), beam=(0.5, 0.66, 0.1), plate=(0.58, 0.58), spare=True),
    rows={
        -2: rows.line(0.44, 0.5, **ends(0.24, 0.45, 0.2, 0.47, -0.3), s5=(0.27, 0.56, 0.45), s6=(0.29, 0.56, 0.45), t5=(4.4, 0.56, 0.47), t4=(4.36, 0.56, 0.47), u=(4.33, 0.56, 0.47), t3=(4.3, 0.55, 0.46)),
        -1: rows.line(0.43, 0.8, **ends(0.08, 0.45, 0.08, 0.47, -0.04), s5=(0.11, 0.79, 0.45), s6=(0.17, 0.81, 0.445), t5=(4.52, 0.79, 0.47), t4=(4.47, 0.81, 0.47)),
        0: rows.line(0.445, 0.843, **ends(0.02, 0.47, 0.02, 0.485), s5=(0.055, 0.822, 0.465), s6=(0.14, 0.843, 0.455), r4=(None, 0.843, 0.46), q2=(None, 0.845, 0.475), t3=(None, 0.845, 0.48), u=(None, 0.845, 0.482), t4=(4.505, 0.838, 0.484), t5=(4.572, 0.822, 0.485)),
        1: rows.line(0.525, 0.862, **ends(0.006, 0.56, 0.006, 0.57), s5=(0.04, 0.842, 0.56), s6=(None, 0.862, 0.555), t5=(4.587, 0.842, 0.57), t4=(None, 0.861, 0.57), u=(None, None, 0.568), t3=(None, None, 0.565), q2=(None, None, 0.56)),
        2: rows.line(0.7, 0.869, **ends(0.002, 0.675, 0.002, 0.68), s5=(0.036, 0.847, 0.675), s6=(None, 0.868, 0.675), d2=(3.02, None, None), t5=(4.591, 0.847, 0.68), t4=(None, 0.868, 0.68), u=(None, None, 0.68), t3=(None, None, 0.68), q2=(None, None, 0.68)),
        3: rows.line(0.88, 0.871, **ends(0.0, 0.76, 0.0, 0.82), s5=(None, 0.849, 0.76), s6=(None, 0.87, 0.77), a4=(1.32, None, None), d2=(3.15, None, None), t5=(None, 0.849, 0.86), t4=(None, 0.87, None)),
        4: rows.line(1.03, 0.87, m2=(2.3, None, None), k=(2.63, None, None), k2=(2.88, None, None), m3=(3.15, None, None), **ends(0.002, 1.005, 0.0, 0.92), s5=(0.038, 0.846, 1.005), s6=(None, 0.866, 1.01), a0=(None, 0.868, 1.012), a1=(None, None, 1.016), a2=(None, None, 1.02), c=(None, None, 1.024), a3=(None, None, 1.027), d2=(3.335, None, None), r0=(3.42, None, None), r1=(3.55, None, None), t5=(None, 0.848, 1.0), t4=(None, 0.869, None)),
        5: rows.line(1.135, 0.85, **ends(0.012, 1.043, 0.003, 1.0), s5=(0.05, 0.828, 1.045), s6=(0.15, 0.846, 1.055), a0=(0.32, 0.849, 1.066), a1=(0.53, None, 1.079), a2=(0.75, None, 1.092), c=(1.1, None, 1.117), a3=(1.21, None, 1.125), a4=(1.306, None, 1.13),
                m1=(1.6, None, None), n1=(1.78, None, None), **{c: (x, None, None) for c, x in zip(("m2", "d1", "k", "k2", "m3", "d2", "r0", "r1", "r2", "r3", "r4", "q2"), BACK)}, t3=(4.38, 0.849, None), u=(4.45, 0.848, None), t4=(4.515, 0.845, None), t5=(4.589, 0.829, 1.133)),
        6: rows.line(1.8, 0.708, f0=(0.03, 0, 1.066), f1=(0.0315, 0.21, 1.066), f2=(0.035, 0.42, 1.065), f3=(0.041, 0.66, 1.062), f4=(0.05, 0.725, 1.058), s5=(0.09, 0.735, 1.062), s6=(0.18, 0.739, 1.068), a0=(0.33, 0.743, 1.077), a1=(0.53, 0.749, 1.089), a2=(0.75, 0.755, 1.102),
                c=(1.165, 0.772, 1.13), a3=(1.275, 0.802, 1.142), a4=(1.385, 0.807, 1.3), d0=(1.495, 0.762, 1.53), m1=(1.605, 0.709, 1.775), n1=(1.72, 0.706, 1.8), **{c: (x, None, None) for c, x in zip(("m2", "d1", "k", "k2", "m3", "d2", "r0", "r1", "r2", "r3", "r4", "q2"), BACK)},
                t3=(4.4, 0.706, 1.798), u=(4.49, 0.705, 1.788), t4=(4.527, 0.709, 1.758), t5=(4.578, 0.738, 1.4), g4=(4.598, 0.745, 1.2), g3=(4.603, 0.69, 1.2), g2=(4.608, 0.45, 1.2), g1=(4.611, 0.22, 1.2), g0=(4.612, 0, 1.2)),
        7: over((0.69, 0.696, 0.702, 0.709, 0.716, 0.738, 0.762, 0.756, 0.72, 0.677, 0.662, 0.658, 0.656, 0.656, 0.656, 0.656, 0.656, 0.656, 0.656, 0.656, 0.656, 0.656, 0.656, 0.656, 0.655, 0.66, 0.682),
                (0.08, 0.18, 0.33, 0.53, 0.75, 1.155, 1.26, 1.348, 1.462, 1.592, 1.7, *BACK, 4.405, 4.5, 4.536, 4.586), (1.078, 1.088, 1.098, 1.111, 1.124, 1.146, 1.152, 1.308, 1.54, 1.796, 1.85, 1.862, 1.867, 1.868, 1.868, 1.868, 1.868, 1.868, 1.867, 1.866, 1.865, 1.863, 1.86, 1.854, 1.826, 1.76, 1.4)),
        8: over((0.42, 0.424, 0.43, 0.437, 0.445, 0.46, 0.466, 0.457, 0.441, 0.425, 0.42, 0.42, 0.42, 0.42, 0.42, 0.42, 0.42, 0.42, 0.42, 0.42, 0.42, 0.42, 0.42, 0.42, 0.42, 0.424, 0.436),
                (0.075, 0.175, 0.325, 0.525, 0.745, 1.14, 1.243, 1.331, 1.445, 1.575, 1.685, *BACK, 4.408, 4.506, 4.541, 4.591), (1.082, 1.096, 1.109, 1.123, 1.136, 1.157, 1.16, 1.316, 1.548, 1.806, 1.872, 1.893, 1.9, 1.901, 1.901, 1.902, 1.902, 1.902, 1.901, 1.9, 1.898, 1.896, 1.892, 1.884, 1.847, 1.76, 1.4)),
        9: over((0.21, 0.212, 0.215, 0.218, 0.222, 0.23, 0.233, 0.229, 0.221, 0.213, 0.21, 0.21, 0.21, 0.21, 0.21, 0.21, 0.21, 0.21, 0.21, 0.21, 0.21, 0.21, 0.21, 0.21, 0.21, 0.212, 0.218),
                (0.072, 0.172, 0.322, 0.522, 0.742, 1.132, 1.235, 1.323, 1.437, 1.567, 1.678, *BACK, 4.409, 4.508, 4.543, 4.594), (1.083, 1.098, 1.111, 1.125, 1.138, 1.16, 1.163, 1.319, 1.551, 1.81, 1.879, 1.903, 1.911, 1.912, 1.912, 1.913, 1.913, 1.913, 1.912, 1.911, 1.909, 1.906, 1.902, 1.892, 1.853, 1.76, 1.4)),
        10: over((0,) * 27, (0.071, 0.171, 0.321, 0.521, 0.741, 1.13, 1.233, 1.321, 1.435, 1.565, 1.676, *BACK, 4.41, 4.509, 4.544, 4.595),
                 (1.083, 1.098, 1.111, 1.125, 1.138, 1.161, 1.164, 1.32, 1.552, 1.811, 1.881, 1.906, 1.914, 1.915, 1.915, 1.916, 1.916, 1.916, 1.915, 1.914, 1.912, 1.909, 1.905, 1.894, 1.855, 1.76, 1.4)),
    },
    #      row, from, to, how sharp
    along=((4, "s6", "t4", 2.2), (0, "f0", "g0", 0.8), (5, "f0", "a4", 1.0), (5, "a4", "q2", 1.6), (5, "q2", "t5", 0.8), (6, "f0", "a3", 1.0), (6, "a3", "g4", 1.2), (6, "g4", "g0", 0.3), (7, "a3", "m1", 1.5), (7, "s5", "c", 0.8), (8, "s6", "c", 0.8)),
    #       column, from row, to row, how sharp
    across=(("g4", 5, 6, 1.0), ("a3", 6, 10, 1.4), ("m1", 7, 10, 1.0), ("t4", 6, 10, 2.2)),
)

# just above and below the edges of the side windows, a little rounder than straight, and the corner behind them
low, high = DESIGN["rows"][5], DESIGN["rows"][6]
for row, t in ((5.2, 0.2), (5.8, 0.8)):
    DESIGN["rows"][row] = [tuple(a + (b - a) * t + 0.003 * (n == 1 and c[0] in "dmnkqrtu" and c != "t5") for n, (a, b) in enumerate(zip(p, q))) for c, p, q in zip(COLUMNS, low, high)]
for c in ("g0", "g1", "g2", "g3", "g4"):         # evenly there, as there is little room
    n = COLUMNS.index(c)
    for row, t in ((5.2, 1 / 3), (5.8, 2 / 3)):
        DESIGN["rows"][row][n] = tuple(a + (b - a) * t for a, b in zip(low[n], high[n]))
for row, c, place in ((5.2, "t4", (4.519, 0.8205, 1.26)), (5.8, "t4", (4.525, 0.737, 1.63)), (5.2, "t5", (4.583, 0.816, 1.19)), (5.8, "t5", (4.572, 0.778, 1.34))):
    DESIGN["rows"][row][COLUMNS.index(c)] = place
# under the shoulder: straight, except over the wheels, and the back of the back door runs smoothly round the flare
low, high = DESIGN["rows"][3], DESIGN["rows"][4]
DESIGN["rows"][3.5] = [tuple((a + b) / 2 for a, b in zip(p, q)) for p, q in zip(low, high)]
for c, x, z in zip("a0 a1 a2 c a3 a4 d2 r0 r1 r2 r3 r4".split(), (0.37, 0.57, 0.74, 0.92, 1.06, 1.2, 3.268, 3.335, 3.48, 3.62, 3.78, 3.95), (0.93, 0.975, 0.98, 0.98, 0.97, 0.93, 0.955, 0.945, 0.98, 0.985, 0.975, 0.925)):
    DESIGN["rows"][3.5][COLUMNS.index(c)] = x, 0.872, z
