"""A minibus with a front door and a sliding door on each side, and windows all the way to the back. The panel van uses its columns and helpers."""

import numpy as np

from car_cages import Rows

COLUMNS = "f0 f1 f2 f3 f4 s5 s6 a0 a1 a2 c a3 a4 d0 m1 m2 p1 d1 p2 m3 m4 p3 d2 p4 r0 r1 r2 r3 r4 r5 w1 e t5 g4 g3 g2 g1 g0".split()
FRONT, BACK = ("a0", "a1", "a2", "c", "a3", "a4"), ("r0", "r1", "r2", "r3", "r4")
# from the front: the bonnet (to a1), the windscreen (a2 to m1), the front door (a4, down into the wheel arch, to d1), the sliding door (d1 to d2), the tailgate (w1 on). p1 to p4, w1: where windows end.
# rows: 3.3 goes round the wheel arches, a little further out, 5.5 is the top of the windows, 6 the gutter over the doors, 7 the edge of the screens and the bend of the roof


def parts(columns, door, glass):
    """What each face belongs to. door: the column at the front edge of the front door, glass: where windows begin and end."""
    i = columns.index

    def part(r, c):                               # c: the column at its front edge
        n = i(c)
        if r < 0:
            return "under"
        if r >= 6:
            if n < i("a1"):
                return "hood"
            if n >= i("w1"):
                return "screen edge back" if n >= i("e") and r > 6 else "lid"
            if r == 6 or n >= i("m1"):
                return "body"
            return "cowl" if c == "a1" else "screen edge"
        if r < 3 and n < i("a0"):
            return "bumper front"
        if r < 3 and n >= i("r4"):
            return "bumper back"
        if n >= i("g4"):
            return "lid"
        if 5 <= r < 5.5 and any(i(a) <= n < i(b) for a, b in glass):
            return "window edge"
        if r >= 1 and i(door) <= n < i("d2"):
            return "door 0" if n < i("d1") else "slide"
        return "body"
    return part


def over(x, z, r, ring, low):
    """Row 3.3: along the wheel arch, 6 cm further out than its edge."""
    begin = np.arcsin((low - z) / r)
    turn = np.linspace(np.pi - begin, begin, len(ring) + 6)[3:-3]
    return {c: (x + (r + 0.06) * np.cos(a), None, z + (r + 0.06) * np.sin(a)) for c, a in zip(ring, turn)}


def soft(line, half=False):
    """The outline of a lamp or grille with rounder corners. half: it begins and ends in the middle of the car."""
    out = []
    for n, (a, b, c) in enumerate(zip([line[-1], *line], line, [*line[1:], line[0]])):
        a, b, c = np.array((a, b, c))
        near = [0.04 / max(np.linalg.norm(q - b), 0.1) for q in (a, c)]
        out += [tuple(b)] if half and n in (0, len(line) - 1) else [tuple(b + (a - b) * near[0]), tuple(b + ((a - b) * near[0] + (c - b) * near[1]) * 0.27), tuple(b + (c - b) * near[1])]
    return tuple((float(y), float(z)) for y, z in out)


def rim(k, y=0.965):
    """How far out the ends of a wheel arch stand in rows 0 to 3, growing evenly towards its top."""
    return {c: (None, y + (-0.03, -0.014, -0.005, 0)[k], None) for c in (FRONT[0], FRONT[-1], BACK[0], BACK[-1])}


def slot(a, b, z, high=0.024):
    """The rail of the sliding door: a groove from a to b."""
    return "corner", lambda p: np.maximum(np.hypot(np.maximum(np.abs(p[:, 0] - (a + b) / 2) - (b - a) / 2, 0), p[:, 2] - z) - high / 2, 0.6 - np.abs(p[:, 1]))


def cap(x, z, r=0.075):
    """The fuel flap, on the left."""
    return "flap", lambda p: np.maximum(np.hypot(*(np.maximum(np.abs(q) - r + 0.025, 0) for q in (p[:, 0] - x, p[:, 2] - z))) - 0.025, p[:, 1] + 0.6)


rows = Rows(COLUMNS, (0, 0, 0, 0, 0, 0.335, 0.5, 0.65, 0.82, 0.98, 1.08, 1.2, 1.3, 1.55, 1.74, 2.0, 2.215, 2.33, 2.445, 2.8, 3.17, 3.515, 3.63, 3.745, 3.9, 4.04, 4.2, 4.38, 4.57, 4.77, 4.93, 5.035, 5.105, 0, 0, 0, 0, 0), 5.2)
NOSE, TAIL = ((0, 0), (0.24, 0.006), (0.46, 0.028), (0.65, 0.08), (0.8, 0.165)), ((0, 0), (0.25, 0.002), (0.48, 0.009), (0.67, 0.022), (0.8, 0.044))


def ends(front, z, back, zb, wide=0.0):
    return rows.ends(front, z, back, zb, wide, NOSE, TAIL)


low = dict(s5=(0.35, 0.89, None), s6=(0.51, 0.934, None), p4=(3.695, None, None), r5=(4.72, None, None), w1=(4.86, None, None), e=(4.99, 0.938, None), t5=(5.1, 0.893, None))


def lower(low=low, **more):
    """The places near the corners in the rows of the lower body, with those that differ."""
    return {c: tuple(b if a is None else a for a, b in zip(more.get(c, (None,) * 3), low.get(c, (None,) * 3))) for c in {*low, *more}}


DESIGN = dict(
    columns=COLUMNS, part=parts(COLUMNS, "a4", (("d0", "p1"), ("p2", "p3"), ("p4", "w1"))), lip=0.045, windows=("d0", "m1", "m2", "p1", "d1", "p2", "m3", "m4", "p3", "d2", "p4", "r0", "r1", "r2", "r3", "r4", "r5", "w1"),
    glass={"windscreen": ("a2", "m1"), "back window": ("e", "g4")},
    arches=((1.06, 0.362, 0.396, FRONT), (4.2, 0.362, 0.396, BACK)),
    rows={
        -2: rows.line(0.225, 0.5, **ends(0.26, 0.235, 0.24, 0.25, -0.3), s5=(0.46, 0.5, 0.23), s6=(0.55, None, None), p4=(3.69, None, None), r5=(4.66, None, None), w1=(4.74, None, None), e=(4.83, None, 0.23), t5=(4.9, 0.505, 0.24)),
        -1: rows.line(0.22, 0.87, **ends(0.1, 0.215, 0.1, 0.235, -0.04), s5=(0.39, 0.83, 0.217), s6=(0.52, 0.858, 0.218), p4=(3.69, None, None), r5=(4.72, None, None), w1=(4.85, 0.868, None), e=(4.95, 0.86, 0.225), t5=(5.04, 0.82, 0.23)),
        0: rows.line(0.245, 0.932, **ends(0.035, 0.235, 0.04, 0.26), **rim(0), **lower(s5=(0.365, 0.875, 0.24), s6=(None, 0.916, 0.242), e=(None, 0.925, 0.25), t5=(5.08, 0.875, 0.255))),
        1: rows.line(0.345, 0.953, **ends(0.01, 0.335, 0.01, 0.36), **rim(1), **lower(d0=(None, None, 0.391), m1=(None, None, 0.372), p4=(3.695, None, 0.365), s5=(None, 0.888, 0.33), s6=(None, None, 0.325), t5=(None, None, 0.35))),
        2: rows.line(0.465, 0.949, **ends(0.0, 0.5, 0.0, 0.48), **rim(2), **lower(d0=(None, 0.951, 0.505), p4=(3.695, 0.951, 0.505), s5=(None, 0.892, 0.49), s6=(None, 0.938, 0.475), t5=(None, None, 0.475))),
        3: rows.line(0.58, 0.96, **ends(0.006, 0.715, 0.002, 0.615), **rim(3), **{c: (None, 0.9675, None) for c in (*FRONT[1:-1], *BACK[1:-1])}, **lower(s5=(None, None, 0.719), s6=(None, 0.938, 0.7), m1=(1.73, None, None), r5=(None, 0.959, 0.62), w1=(None, 0.952, 0.614), e=(None, None, 0.615), t5=(None, None, 0.615))),
        3.3: rows.line(0.78, 0.9635, **ends(0.02, 0.8, 0.012, 0.77), **lower(s5=(0.36, 0.888, 0.83), s6=(0.51, 0.934, 0.815), d0=(1.545, None, 0.7), m1=(1.72, None, 0.72), p4=(3.69, None, 0.72), **{**over(1.06, 0.362, 0.441, FRONT, 0.245), "a4": (1.412, None, 0.735)}, **over(4.2, 0.362, 0.441, BACK, 0.245))),
        4: rows.line(1.068, 0.955, **ends(0.042, 0.875, 0.014, 0.97), s5=(0.365, 0.872, 0.945), s6=(0.51, 0.911, 0.98), a0=(0.66, 0.931, 1.005), a1=(0.82, 0.943, 1.027), a2=(0.97, 0.949, 1.042), c=(1.09, 0.953, 1.052), a3=(1.2, None, 1.058), a4=(1.365, None, 1.063), d0=(1.47, None, 1.066), w1=(4.88, 0.948, 1.066), e=(5.0, 0.927, 1.058), t5=(5.095, 0.88, 1.03)),
        5: rows.line(1.155, 0.925, **ends(0.066, 0.93, 0.022, 1.065), s5=(0.38, 0.852, 1.018), s6=(0.515, 0.884, 1.051), a0=(0.66, 0.903, 1.073), a1=(0.82, 0.915, 1.098), a2=(0.98, 0.921, 1.118), c=(1.1, 0.924, 1.131), a3=(1.21, None, 1.139), a4=(1.325, None, 1.144), d0=(1.41, None, 1.147), m1=(1.74, None, 1.152), w1=(None, 0.918, 1.158), e=(5.025, 0.9, 1.15), t5=(5.103, 0.86, 1.12)),
        5.5: rows.line(1.745, 0.828, **ends(0.08, 0.956, 0.028, 1.105), s5=(0.39, 0.838, 1.052), s6=(0.52, 0.867, 1.082), a0=(0.66, 0.884, 1.104), a1=(0.825, 0.9, 1.127), a2=(1.025, 0.907, 1.15), c=(1.109, 0.905, 1.194), a3=(1.188, 0.9, 1.248), a4=(1.28, 0.892, 1.312), d0=(1.425, 0.871, 1.447), m1=(1.755, 0.834, 1.708),
                  m2=(2.0, 0.828, 1.738), w1=(4.905, 0.823, 1.738), e=(4.985, 0.815, 1.7), t5=(5.072, 0.818, 1.45)),
        6: rows.line(1.803, 0.808, f0=(0.1, 0, 0.978), f1=(0.106, 0.24, 0.98), f2=(0.128, 0.45, 0.987), f3=(0.178, 0.63, 1.0), f4=(0.262, 0.765, 1.028), s5=(0.405, 0.82, 1.077), s6=(0.53, 0.843, 1.107), a0=(0.67, 0.858, 1.134), a1=(0.83, 0.873, 1.157), a2=(1.005, 0.882, 1.185), c=(1.079, 0.88, 1.239), a3=(1.155, 0.875, 1.3),
                a4=(1.248, 0.865, 1.381), d0=(1.385, 0.847, 1.502), m1=(1.74, 0.814, 1.763), m2=(2.0, 0.808, 1.796), w1=(4.945, 0.801, 1.795), e=(5.04, 0.782, 1.765), t5=(5.1, 0.775, 1.49), g4=(5.133, 0.78, 1.15), g3=(5.15, 0.66, 1.146), g2=(5.162, 0.475, 1.145), g1=(5.169, 0.25, 1.145), g0=(5.171, 0, 1.145)),
        7: dict(s5=(0.34, 0.655, 1.088), s6=(0.47, 0.702, 1.121), a0=(0.615, 0.742, 1.15), a1=(0.78, 0.775, 1.173), a2=(0.945, 0.8, 1.198), c=(1.025, 0.795, 1.266), a3=(1.108, 0.789, 1.337), a4=(1.195, 0.782, 1.412), d0=(1.33, 0.771, 1.53), m1=(1.66, 0.743, 1.808), m2=(1.97, 0.739, 1.887), p1=(2.2, 0.738, 1.898), d1=(2.33, 0.738, 1.901),
                p2=(2.46, 0.738, 1.903), m3=(2.8, 0.738, 1.905), m4=(3.17, 0.738, 1.905), p3=(3.515, 0.738, 1.904), d2=(3.63, 0.738, 1.903), p4=(3.745, 0.738, 1.902), r0=(3.9, 0.738, 1.901), r1=(4.04, 0.737, 1.899), r2=(4.2, 0.737, 1.896), r3=(4.36, 0.736, 1.892), r4=(4.57, 0.735, 1.886), r5=(4.79, 0.734, 1.879), w1=(4.95, 0.731, 1.87), e=(5.045, 0.722, 1.825), t5=(5.112, 0.717, 1.497)),
        8: dict(s5=(0.268, 0.45, 1.083), s6=(0.4, 0.475, 1.123), a0=(0.55, 0.495, 1.16), a1=(0.7, 0.512, 1.19), a2=(0.86, 0.532, 1.215), c=(0.957, 0.529, 1.297), a3=(1.054, 0.525, 1.378), a4=(1.153, 0.52, 1.462), d0=(1.303, 0.512, 1.587), m1=(1.628, 0.498, 1.849), m2=(1.94, 0.495, 1.93), p1=(2.18, 0.494, 1.947), d1=(2.33, 0.494, 1.954),
                p2=(2.46, 0.494, 1.957), m3=(2.8, 0.494, 1.961), m4=(3.17, 0.494, 1.961), p3=(3.515, 0.494, 1.959), d2=(3.63, 0.494, 1.957), p4=(3.745, 0.494, 1.956), r0=(3.9, 0.494, 1.954), r1=(4.04, 0.494, 1.951), r2=(4.2, 0.493, 1.947), r3=(4.36, 0.493, 1.942), r4=(4.57, 0.492, 1.935), r5=(4.79, 0.491, 1.926), w1=(4.962, 0.49, 1.914), e=(5.058, 0.487, 1.862), t5=(5.126, 0.487, 1.502)),
        9: dict(s5=(0.234, 0.235, 1.077), s6=(0.365, 0.243, 1.121), a0=(0.515, 0.252, 1.162), a1=(0.665, 0.26, 1.196), a2=(0.815, 0.268, 1.222), c=(0.921, 0.266, 1.309), a3=(1.025, 0.264, 1.395), a4=(1.132, 0.262, 1.482), d0=(1.29, 0.258, 1.608), m1=(1.619, 0.251, 1.866), m2=(1.93, 0.249, 1.948), p1=(2.18, 0.248, 1.967), d1=(2.33, 0.248, 1.974),
                p2=(2.46, 0.248, 1.978), m3=(2.8, 0.248, 1.983), m4=(3.17, 0.248, 1.983), p3=(3.515, 0.248, 1.98), d2=(3.63, 0.248, 1.978), p4=(3.745, 0.248, 1.977), r0=(3.9, 0.248, 1.975), r1=(4.04, 0.248, 1.972), r2=(4.2, 0.248, 1.968), r3=(4.36, 0.247, 1.962), r4=(4.57, 0.247, 1.954), r5=(4.79, 0.247, 1.945), w1=(4.967, 0.246, 1.932), e=(5.065, 0.245, 1.876), t5=(5.136, 0.245, 1.505)),
        10: dict(s5=(0.226, 0, 1.075), s6=(0.355, 0, 1.12), a0=(0.505, 0, 1.163), a1=(0.655, 0, 1.198), a2=(0.802, 0, 1.224), c=(0.91, 0, 1.312), a3=(1.016, 0, 1.4), a4=(1.125, 0, 1.488), d0=(1.286, 0, 1.615), m1=(1.617, 0, 1.871), m2=(1.927, 0, 1.953), p1=(2.18, 0, 1.973), d1=(2.33, 0, 1.981),
                 p2=(2.46, 0, 1.985), m3=(2.8, 0, 1.99), m4=(3.17, 0, 1.99), p3=(3.515, 0, 1.987), d2=(3.63, 0, 1.985), p4=(3.745, 0, 1.984), r0=(3.9, 0, 1.982), r1=(4.04, 0, 1.979), r2=(4.2, 0, 1.975), r3=(4.36, 0, 1.969), r4=(4.57, 0, 1.96), r5=(4.79, 0, 1.951), w1=(4.969, 0, 1.938), e=(5.068, 0, 1.881), t5=(5.139, 0, 1.506)),
    },
    #      row, from, to, how sharp
    along=((4, "f0", "g0", 2.2), (5, "f0", "g0", 2.0), (5.5, "f0", "t5", 2.0), (2, "d0", "m1", 0.8), (2, "m1", "p3", 1.8), (2, "p3", "p4", 0.8), (0, "f0", "a0", 0.6), (0, "a4", "r0", 1.0), (6, "f0", "f4", 0.8), (6, "f4", "a2", 0.5), (6, "a2", "p4", 0.8), (6, "p4", "r3", 0.4), (6, "t5", "g0", 1.5), (7, "a2", "m1", 1.2), (7, "e", "t5", 1.2), (7, "s5", "a1", 0.8), (7, "m2", "w1", 0.5)),
    #       column, from row, to row, how sharp
    across=(("a2", 7, 10, 1.0), ("m1", 7, 10, 1.0), ("e", 7, 10, 1.0)),
    cuts=(slot(3.76, 4.84, 1.112), cap(4.72, 0.9)),
)
DESIGN.update({"window top": 5.5, "window round": 0.06, "window fine": True, "tail fine": True})
DESIGN["car"] = dict(letters=0.7, tails=(((0.83, 0.8), (0.83, 1.32), (1.06, 1.32), (1.06, 0.8)),), pillars=((2.33, 0.095), (3.63, 0.095)), bumper=(0.72, 0.62), plate=(0.65, 0.8),
                     lamp=soft(((0.6, 0.79), (0.6, 0.915), (0.88, 0.945), (1.24, 1.015), (1.15, 0.86), (0.95, 0.785))),
                     grilles=(((0, 0.9), (0.58, 0.9), (0.585, 0.79), (0, 0.78)), soft(((0, 0.52), (0.62, 0.52), (0.58, 0.36), (0, 0.35)), True), soft(((0.74, 0.64), (0.87, 0.65), (0.87, 0.42), (0.77, 0.4)))))
