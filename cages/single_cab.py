"""A small single cab bakkie: two doors, and a load bed that is one piece with the body."""

import numpy as np

from car_cages import Rows

COLUMNS = "f0 f1 f2 f3 f4 s5 a0 a1 a2 c a3 a4 d0 m1 m2 d1 k1 k2 k3 k4 k5 b0 b1 r0 r1 r2 r3 r4 t4 t5 g4 g3 g2 g1 g0".split()
LONG = 4.5
# more of them, so that the edges of the bumpers run into the wheel arches without a bend: the four round each, and how far it is from the second to the third
MORE = dict(s6=("f4", "s5", "a0", "a1", 0.8), a01=("s5", "a0", "a1", "a2", 0.5), a12=("a0", "a1", "a2", "c", 0.5), a23=("a1", "a2", "c", "a3", 0.5), a34=("c", "a3", "a4", "d0", 0.5),
            r01=("b1", "r0", "r1", "r2", 0.5), r12=("r0", "r1", "r2", "r3", 0.5), r23=("r1", "r2", "r3", "r4", 0.5), r34=("r2", "r3", "r4", "t4", 0.5), t1=("r3", "r4", "t4", "t5", 0.14), t3=("r3", "r4", "t4", "t5", 0.5))
# where each column usually is; the round ends come from Rows.ends. k1 to k5: down the back of the cab, k5 is the front edge of the load bed
rows = Rows(COLUMNS, (0, 0, 0, 0, 0, 0.27, 0.43, 0.6, 0.78, 0.98, 1.09, 1.2, 1.28, 1.62, 1.98, 2.35, 2.44, 2.5, 2.56, 2.615, 2.69, 2.83, 3.05, 3.31, 3.5, 3.7, 3.9, 4.07, 4.3, 4.425, 0, 0, 0, 0, 0), LONG)
NOSE = (0, 0), (0.2, 0.005), (0.38, 0.021), (0.53, 0.052), (0.655, 0.108)
TAIL = (0, 0), (0.2, 0.002), (0.4, 0.007), (0.55, 0.016), (0.672, 0.032)
RIM, INNER = 1.02, 0.738                          # the top of the bed's sides, and how far apart they are inside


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
        if n >= i("k5"):                          # the bed is open
            return None
        return "screen edge back" if r > 6 and c == "k2" else "body"
    if r < 3 and n < i("a0"):
        return "bumper front"
    if r < 3 and n >= i("r4"):
        return "bumper back"
    if r >= 3 and n >= i("g4"):
        return "lid"
    if r == 5:
        return "window edge" if i("a4") <= n < i("d1") else "body"
    if r >= 1 and i("d0") <= n < i("d1"):
        return "door 0"
    return "body"


def add(net):
    """The edge of the bed, folded down on the inside."""
    after = COLUMNS[COLUMNS.index("k5"):]
    rim = [(r, "k5") for r in (10, 9, 8, 7)] + [(6, c) for c in after]
    low = {}
    for s in (1, -1):
        for a, b in zip(rim, rim[1:]):
            four = []
            for k in (a, b):
                x, y, z = net.at[k]
                name = k, 0 if y == 0 else s
                if name not in low:
                    low[name] = net.place(x, s * y, z - 0.045)
                four.append((low[name], net.key(*k, s)))
            (p, up), (q, over) = four
            net.patch([[p, q], [up, over]] if s > 0 else [[q, p], [over, up]], "lid" if a[1][0] == "g" else "body")
            net.sharp[min(up, over), max(up, over)] = 1.6
    for c, x in (("a0", 0.8), ("r4", 3.7)):       # the edge of the bumper goes on straight over the edge of the arch
        for s in (-1, 1):
            line = [net.key(3, c, s)] + [net.ids[(3, c), n, s, "ring", x] for n in range(3)]
            for a, b in zip(line, line[1:]):
                net.sharp[min(a, b), max(a, b)] = 3.0
    for cs, back in ((COLUMNS[:COLUMNS.index("a0")], 0.03), (COLUMNS[COLUMNS.index("t1"):], -0.03)):      # dark behind the gap over the bumpers
        ps = [net.at[3, c] for c in cs]
        ps = [(x + back, s * y * 0.955, z) for s, line in (((1, ps[::-1]), (-1, ps[1:])) if back > 0 else ((-1, ps), (1, ps[-2::-1]))) for x, y, z in line]
        net.patch([[net.place(x, y, z + k) for x, y, z in ps] for k in (-0.05, 0.05)], "clad")


DESIGN = dict(
    columns=COLUMNS, part=part, add=add, lip=0.026, windows=("a4", "d0", "m1", "m2", "d1"),
    glass={"windscreen": ("a3", "m1"), "back window": ("k2", "k3")},
    arches=((0.8, 0.308, 0.345, ("a0", "a01", "a1", "a12", "a2", "a23", "c", "a3", "a34", "a4")), (3.7, 0.308, 0.345, ("r0", "r01", "r1", "r12", "r2", "r23", "r3", "r34", "r4"))),
    car=dict(
        latch=0.94, size=(LONG, 1.67, 1.53), top=((0, 0.78), (0.04, 0.83), (0.16, 0.875), (0.45, 0.95), (1.05, 1.03), (1.35, 1.03), (2.5, 1.03), (2.62, RIM), (LONG, RIM)), belt=((1.1, 0.975), (2.6, 1.012)),
        screens=((1.04, 1.03), (1.68, 1.45), (2.47, 1.43), (2.585, 1.06)), roof=((1.6, 1.43), (1.8, 1.495), (2.05, 1.525), (2.3, 1.525), (2.44, 1.5)), doors=(1.28, 2.35), bed=(2.65, 4.42, 0.665), strip=0.555,
        lamp=((0.47, 0.675), (0.485, 0.785), (0.75, 0.812), (1.07, 0.856), (1.05, 0.77), (0.9, 0.688)), tails=(((0.705, 0.64), (0.705, 0.93), (0.905, 0.93), (0.91, 0.64)),),
        grilles=(((0, 0.777), (0.425, 0.777), (0.41, 0.69), (0, 0.685)), ((0, 0.45), (0.52, 0.45), (0.47, 0.32), (0, 0.315))), bumper=(0.6, 0.56), plate=(0.53, 0.46)),
    rows={
        -2: rows.line(0.24, 0.44, **ends(0.24, 0.25, 0.24, 0.29, -0.3), s5=(0.42, 0.44, 0.245), t4=(4.1, 0.44, 0.28), t5=(4.2, 0.44, 0.29)),
        -1: rows.line(0.235, 0.735, **ends(0.1, 0.235, 0.09, 0.28, -0.04), s5=(0.33, 0.71, 0.235), t4=(4.27, 0.73, 0.275), t5=(4.36, 0.71, 0.28)),
        0: rows.line(0.255, 0.785, **ends(0.035, 0.25, 0.035, 0.3), s5=(0.275, 0.766, 0.25), a0=(None, 0.8, 0.255), a4=(None, 0.8, None), r0=(None, 0.8, None), r4=(None, 0.8, 0.285), t4=(4.29, 0.8, 0.295), t5=(4.405, 0.766, 0.3)),
        1: rows.line(0.32, 0.812, **ends(0.004, 0.36, 0.0, 0.37), s5=(0.25, 0.779, 0.355), a0=(None, 0.818, None), a4=(None, 0.816, None), r0=(None, 0.816, None), r4=(None, 0.82, None), t4=(4.305, 0.82, 0.36), t5=(4.435, 0.79, 0.368)),
        2: rows.line(0.45, 0.813, **ends(-0.004, 0.54, -0.008, 0.5), s5=(0.247, 0.786, 0.525), a0=(None, 0.824, None), a4=(None, 0.819, None), r0=(None, 0.819, None), r4=(None, 0.824, None), t4=(4.32, 0.826, 0.5), t5=(4.442, 0.794, 0.5)),
        3: rows.line(0.64, 0.829, **ends(0.024, 0.602, 0.02, 0.56), s5=(0.274, 0.78, 0.592), a0=(None, 0.824, None), a1=(None, 0.832, None), r1=(None, 0.833, None), r3=(None, 0.833, None), r4=(None, 0.826, None), t4=(4.305, 0.823, 0.572), t5=(4.43, 0.786, 0.562)),
        4: rows.line(0.875, 0.835, **ends(0.024, 0.71, 0.016, 0.735), s5=(0.28, 0.768, 0.742), a0=(0.45, 0.813, 0.785), a1=(0.62, 0.829, 0.812), a2=(0.79, 0.834, 0.831), c=(0.98, None, 0.844), a3=(1.08, None, 0.849), a4=(1.2, None, 0.854),
                d0=(None, None, 0.856), m1=(None, None, 0.866), m2=(None, None, 0.873), d1=(None, None, 0.879), k1=(None, None, 0.88), k2=(None, None, 0.881), k3=(None, None, 0.882), k4=(None, None, 0.883), k5=(None, None, 0.884), b1=(None, None, 0.887),
                r0=(None, None, 0.889), r1=(None, None, 0.89), r2=(None, None, 0.89), r3=(None, 0.834, 0.889), r4=(None, 0.832, 0.888), t4=(4.31, 0.8225, 0.84), t5=(4.438, 0.79, 0.745)),
        4.5: rows.line(0.955, 0.826, **ends(0.032, 0.738, 0.016, 0.865), s5=(0.292, 0.755, 0.773), a0=(0.458, 0.796, 0.828), a1=(0.63, 0.811, 0.86), a2=(0.8, 0.817, 0.884), c=(0.985, 0.82, 0.901), a3=(1.09, 0.821, 0.909), a4=(1.21, 0.822, 0.916),
                d0=(1.282, 0.822, 0.92), m1=(None, 0.823, 0.93), m2=(None, 0.823, 0.938), d1=(None, 0.824, 0.945), k1=(None, 0.824, 0.946), k2=(None, 0.824, 0.947), k3=(None, 0.825, 0.948), k4=(None, 0.825, 0.949), k5=(None, 0.825, 0.95), b0=(None, 0.826, 0.952),
                t4=(4.307, 0.82, 0.93), t5=(4.438, 0.788, 0.87)),
        5: rows.line(RIM, 0.812, **ends(0.043, 0.77, 0.03, RIM), s5=(0.306, 0.734, 0.806), a0=(0.47, 0.772, 0.864), a1=(0.64, 0.783, 0.908), a2=(0.81, 0.79, 0.935), c=(0.99, 0.793, 0.956), a3=(1.1, 0.794, 0.966), a4=(1.225, 0.794, 0.975),
                d0=(1.284, 0.794, 0.979), m1=(None, 0.795, 0.988), m2=(None, 0.796, 0.997), d1=(None, 0.798, 1.004), k1=(None, 0.8, 1.007), k2=(None, 0.8015, 1.009), k3=(None, 0.803, 1.011), k4=(None, 0.805, 1.013), k5=(None, 0.8075, 1.015), b0=(None, 0.811, 1.018),
                t4=(4.3, 0.806, RIM), t5=(4.426, 0.774, 1.02)),
        6: rows.line(RIM, INNER, f0=(0.072, 0, 0.826), f1=(0.077, 0.2, 0.828), f2=(0.095, 0.38, 0.834), f3=(0.134, 0.53, 0.845), f4=(0.207, 0.642, 0.86), s5=(0.34, 0.686, 0.89), a0=(0.5, 0.707, 0.928), a1=(0.665, 0.72, 0.96), a2=(0.83, 0.729, 0.985),
                c=(1.005, 0.735, 1.007), a3=(1.115, 0.736, 1.02), a4=(1.285, 0.716, 1.118), d0=(1.455, 0.688, 1.223), m1=(1.755, 0.632, 1.4), m2=(2.02, 0.612, 1.455), d1=(2.29, 0.606, 1.465), k1=(2.41, 0.605, 1.462), k2=(2.462, 0.614, 1.405), k3=(2.548, 0.694, 1.115),
                k4=(2.596, 0.727, 1.047), k5=(2.664, INNER, RIM), t4=(4.3, INNER, RIM), t5=(4.392, 0.732, 1.02), g4=(4.411, 0.672, 1.02), g3=(4.412, 0.55, 1.02), g2=(4.412, 0.4, 1.02), g1=(4.412, 0.2, 1.02), g0=(4.412, 0, 1.02)),
        7: dict(s5=(0.275, 0.552, 0.892), a0=(0.44, 0.602, 0.939), a1=(0.605, 0.63, 0.975), a2=(0.775, 0.65, 1.001), c=(0.96, 0.664, 1.02), a3=(1.075, 0.669, 1.032), a4=(1.245, 0.653, 1.131), d0=(1.415, 0.629, 1.237), m1=(1.72, 0.58, 1.42), m2=(2.01, 0.556, 1.487),
                d1=(2.295, 0.55, 1.497), k1=(2.432, 0.548, 1.488), k2=(2.492, 0.556, 1.415), k3=(2.583, 0.64, 1.105), k4=(2.618, 0.67, 1.036), k5=(2.664, 0.676, RIM)),
        8: dict(s5=(0.235, 0.395, 0.892), a0=(0.395, 0.42, 0.948), a1=(0.56, 0.44, 0.989), a2=(0.73, 0.455, 1.015), c=(0.915, 0.466, 1.029), a3=(1.03, 0.471, 1.037), a4=(1.205, 0.46, 1.137), d0=(1.38, 0.443, 1.244), m1=(1.685, 0.41, 1.432), m2=(2.0, 0.394, 1.507),
                d1=(2.3, 0.39, 1.516), k1=(2.444, 0.388, 1.504), k2=(2.503, 0.394, 1.42), k3=(2.594, 0.45, 1.1), k4=(2.624, 0.46, 1.034), k5=(2.664, 0.463, RIM)),
        9: dict(s5=(0.215, 0.205, 0.891), a0=(0.373, 0.22, 0.95), a1=(0.538, 0.23, 0.992), a2=(0.708, 0.238, 1.019), c=(0.89, 0.244, 1.034), a3=(1.007, 0.247, 1.04), a4=(1.185, 0.241, 1.14), d0=(1.363, 0.233, 1.248), m1=(1.667, 0.216, 1.438), m2=(1.995, 0.207, 1.515),
                d1=(2.302, 0.205, 1.524), k1=(2.45, 0.204, 1.511), k2=(2.508, 0.207, 1.423), k3=(2.599, 0.235, 1.1), k4=(2.628, 0.24, 1.034), k5=(2.664, 0.241, RIM)),
        10: dict(s5=(0.209, 0, 0.89), a0=(0.366, 0, 0.95), a1=(0.53, 0, 0.993), a2=(0.7, 0, 1.02), c=(0.882, 0, 1.035), a3=(1, 0, 1.041), a4=(1.179, 0, 1.141), d0=(1.358, 0, 1.249), m1=(1.661, 0, 1.44), m2=(1.993, 0, 1.517),
                 d1=(2.303, 0, 1.526), k1=(2.452, 0, 1.513), k2=(2.51, 0, 1.424), k3=(2.601, 0, 1.1), k4=(2.629, 0, 1.034), k5=(2.664, 0, RIM)),
    },
    #      row, from, to, how sharp
    along=((4, "s5", "t4", 2.0), (4, "t4", "t5", 1.0), (2, "a4", "r0", 1.5), (0, "f0", "a0", 0.6), (0, "a4", "r0", 1.0), (0, "r4", "g0", 0.6), (5, "a4", "d1", 1.5), (5, "d1", "k5", 0.5), (5, "k5", "b0", 0.8), (5, "b0", "g0", 1.2),
           (6, "f0", "c", 3.0), (6, "c", "a3", 0.8), (6, "a3", "k1", 1.0), (6, "k1", "k4", 0.6), (7, "a3", "m1", 1.5), (7, "k2", "k3", 1.5), (7, "s5", "c", 0.7), (8, "s5", "a2", 0.8), (2, "f0", "a0", 1.4), (3, "f0", "a0", 3.0), (2, "r4", "g0", 1.4), (3, "r4", "g0", 3.0)),
    #       column, from row, to row, how sharp
    across=(("a3", 6, 10, 1.2), ("m1", 7, 10, 1.0), ("k1", 7, 10, 0.5), ("k2", 6, 10, 1.5), ("k3", 6, 10, 1.5), ("k4", 7, 10, 1.0)),
)


def fill():
    """Puts the columns of MORE in: each on a smooth line through the four round it."""
    old = list(COLUMNS)
    for name, (_, before, after, _, _) in MORE.items():
        COLUMNS.insert(COLUMNS.index(after), name)
    for r, line in DESIGN["rows"].items():
        at = line if isinstance(line, dict) else dict(zip(old, line))
        for name, (*four, t) in MORE.items():
            if four[1] not in at or four[2] not in at:
                continue
            p, q, u, v = (np.array(at.get(c, at[one]), float) for c, one in zip(four, (four[1], four[1], four[2], four[2])))
            a, b = (u - p) / 2, (v - q) / 2
            at[name] = tuple(q + a * t + (3 * (u - q) - 2 * a - b) * t ** 2 + (2 * (q - u) + a + b) * t ** 3)
        if not isinstance(line, dict):
            if r == 3:                            # the edge of the bumpers
                at.update(s6=(0.447, 0.818, 0.515), t1=(4.043, 0.8265, 0.5265), t3=(4.16, 0.8265, 0.556))
            DESIGN["rows"][r] = [at[c] for c in COLUMNS]


fill()
