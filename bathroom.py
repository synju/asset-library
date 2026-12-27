"""What stands, hangs and lies in a bathroom."""

import math

from mathutils import Matrix

from bench_items import svg, words
from kit import (art, black_plastic, dark_steel, glass, model, oak, paint, pine, plain, rubber, scan, steel, white_plastic)
from kitchen import WOOD, bowl, china, chrome, cloth, cupboard, drape, holed, tap, upstand

UPRIGHT = Matrix.Identity(4)


def mirror_glass(): return plain("mirror", (0.86, 0.87, 0.87), -0.1, 1.0)
def tiled(): return scan("long_white_tiles", 1.3, family="tiles")


def oval(m, x, y, z, long):
    """Round things drawn after this are that much longer from front to back."""
    m.place = Matrix.Translation((x, y, z)) @ Matrix.Diagonal((1, long, 1, 1))


def pan(m, y, foot=True, lid=0.0, seat=None, rim=0.4):
    """The bowl of a toilet with its seat. lid: how far it is up, in degrees; None: it has none."""
    seat = seat or plain("porcelain seat", (0.7, 0.69, 0.66), 0.25, coat=0.3)
    oval(m, 0, y, 0, 1.3)
    outside = ([(0.112, 0), (0.116, 0.012), (0.098, 0.1), (0.118, 0.25)] if foot else [(0.05, 0.12), (0.1, 0.16), (0.15, 0.27)]) + [(0.172, rim - 0.04), (0.18, rim - 0.012), (0.174, rim)]
    m.lathe(outside + [(0.132, rim), (0.124, rim - 0.02), (0.1, 0.27), (0.05, 0.2), (0, 0.19)], (0, 0, 0), china(), 56)
    m.lathe([(0, 0), (0.078, 0)], (0, 0, 0.236), plain("water", (0.42, 0.47, 0.48), 0.04), 40)
    m.lathe([(0.124, 0), (0.18, 0), (0.186, 0.008), (0.181, 0.017), (0.128, 0.017), (0.121, 0.008), (0.124, 0)], (0, 0, rim + 0.0015), seat, 56, caps=False)
    m.place = UPRIGHT
    if lid is None:
        return
    hinge = y + 0.225
    m.place = Matrix.Translation((0, hinge, rim + 0.0205)) @ Matrix.Rotation(math.radians(-lid), 4, "X") @ Matrix.Translation((0, y - hinge, 0)) @ Matrix.Diagonal((1, 1.3, 1, 1))
    m.lathe([(0, 0), (0.18, 0), (0.186, 0.007), (0.178, 0.015), (0, 0.019)], (0, 0, 0), seat, 56)
    m.place = UPRIGHT
    for s in (-1, 1):
        m.rod(0.009, 0.05, (s * 0.075, hinge + 0.006, rim + 0.0185), chrome(), "x")


@model("Toilet", 5)
def toilet(m, v):
    if v in (0, 3):                               # cistern on the bowl; the other has its lid up
        pan(m, -0.08, lid=0 if v == 0 else 87)
        m.box((0.2, 0.3, 0.36), (0, 0.17, 0.0005), china(), 0.03)
        m.box((0.36, 0.15, 0.022), (0, 0.255, 0.378), china(), 0.008)
        m.box((0.37 if v == 0 else 0.4, 0.158, 0.36), (0, 0.259, 0.4005), china(), 0.03 if v == 0 else 0.008)
        m.box((0.39 if v == 0 else 0.415, 0.176, 0.034), (0, 0.256, 0.761), china(), 0.012 if v == 0 else 0.006)
        m.rod(0.022, 0.007, (0, 0.255, 0.7945), chrome(), bevel=0.002)
        m.tube([(-0.17, 0.3, 0.43), (-0.225, 0.3, 0.4), (-0.225, 0.3, 0.2), (-0.225, 0.338, 0.17)], 0.0065, chrome(), 10)
    elif v == 1:                                  # old one with the cistern high on the wall
        wood = oak()
        pan(m, -0.09, lid=86, seat=wood)
        m.box((0.18, 0.24, 0.32), (0, 0.13, 0.0005), china(), 0.03)
        m.tube([(0, 0.2, 0.3), (0, 0.292, 0.36), (0, 0.302, 0.5), (0, 0.302, 1.56)], 0.018, plain("pipe white", (0.62, 0.61, 0.57), 0.35), 16)
        m.box((0.44, 0.2, 0.28), (0, 0.228, 1.55), china(), 0.018)
        m.box((0.46, 0.215, 0.025), (0, 0.2235, 1.8305), china(), 0.006)
        for s in (-1, 1):
            m.box((0.022, 0.19, 0.16), (s * 0.16, 0.232, 1.3895), dark_steel(), 0.003)
        m.tube([(0.225, 0.2, 1.78), (0.27, 0.16, 1.78)], 0.006, dark_steel(), 10, smooth=False)
        m.tube([(0.268, 0.162, 1.78), (0.268, 0.162, 1.12)], 0.0022, steel(), 6, smooth=False)
        m.lathe([(0, 0), (0.011, 0.004), (0.014, 0.03), (0.007, 0.07), (0, 0.075)], (0.268, 0.162, 1.05), wood, 24)
    elif v == 2:                                  # hangs on a boxed-in frame
        m.box((0.62, 0.15, 1.12), (0, 0.265, 0), tiled(), 0.002, flow=True)
        m.box((0.64, 0.175, 0.022), (0, 0.2555, 1.1205), china(), 0.003)
        m.box((0.22, 0.1, 0.22), (0, 0.142, 0.14), china(), 0.03)
        pan(m, -0.09, foot=False, lid=0)
        m.box((0.24, 0.01, 0.16), (0, 0.1855, 0.86), chrome(), 0.003)
        for s, w in ((-1, 0.13), (1, 0.075)):
            m.box((w, 0.004, 0.13), (-0.045 if s < 0 else 0.07, 0.179, 0.875), china(), 0.002)
    else:                                         # steel, without a lid
        shine = plain("brushed steel", (0.5, 0.51, 0.52), 0.34, 1.0)
        pan(m, -0.08, lid=None, seat=black_plastic())
        m.box((0.3, 0.2, 0.42), (0, 0.24, 0.0005), shine, 0.006)
        m.box((0.36, 0.12, 0.42), (0, 0.28, 0.421), shine, 0.006)
        m.rod(0.024, 0.02, (0.09, 0.212, 0.72), chrome(), "y", bevel=0.003)


def basin(m, x, y, top, wide, long):
    """A round bowl; long stretches it from front to back. y: its middle."""
    oval(m, x, y, 0, long)
    r = wide / 2
    m.lathe([(0.06, top - 0.18), (r * 0.62, top - 0.14), (r * 0.93, top - 0.05), (r, top - 0.012), (r - 0.007, top), (r - 0.05, top), (r - 0.06, top - 0.012), (r * 0.5, top - 0.11), (0.03, top - 0.13), (0, top - 0.13)],
            (0, 0, 0), china(), 56)
    m.lathe([(0, 0), (0.019, 0), (0.021, -0.002)], (0, 0, top - 0.1265), chrome(), 28, caps=False)
    m.place = UPRIGHT


def trap(m, x, y, high, back):
    """The pipes under a basin."""
    shine = chrome()
    m.rod(0.016, 0.1, (x, y, high - 0.1), shine)
    m.rod(0.032, 0.11, (x, y, high - 0.2), shine, bevel=0.006)
    m.tube([(x, y + 0.02, high - 0.12), (x, back - 0.0005, high - 0.12)], 0.016, shine, 14, smooth=False)
    m.rod(0.03, 0.006, (x, back - 0.0035, high - 0.12), shine, "y")


@model("Basin", 5)
def basins(m, v):
    if v == 0:                                    # on a pedestal
        m.lathe([(0.1, 0), (0.102, 0.012), (0.075, 0.08), (0.065, 0.4), (0.09, 0.68)], (0, 0.06, 0), china(), 44)
        basin(m, 0, -0.01, 0.84, 0.52, 0.78)
        m.box((0.42, 0.09, 0.075), (0, 0.175, 0.7645), china(), 0.018)
        tap(m, 0, 0.17, 0.839, 2, 0.12)
    elif v == 1:                                  # small and square, on the wall
        t, w, d, top = 0.045, 0.42, 0.32, 0.86
        m.box((w - 0.001, d - 0.001, 0.05), (0, 0, top - 0.14), china(), 0.012)
        for s in (-1, 1):
            m.box((t, d, 0.115), (s * (w - t) / 2, 0, top - 0.115), china(), 0.008)
        for y, deep in ((-d / 2 + t / 2, t), (d / 2 - 0.045, 0.09)):
            m.box((w - 0.002, deep, 0.1145), (0, y, top - 0.115), china(), 0.008)
        m.lathe([(0, 0), (0.019, 0), (0.021, -0.002)], (0, -0.02, top - 0.088), chrome(), 28, caps=False)
        trap(m, 0, -0.02, top - 0.14, d / 2)
        tap(m, 0, 0.115, top - 0.001, 1, 0.12)
    elif v == 2:                                  # set in a cupboard
        front, w, d, h = paint("vanity", (0.12, 0.2, 0.3), 0.4, 0.4, **WOOD), 0.7, 0.42, 0.82
        inside = plain("carcass", (0.62, 0.61, 0.57), 0.5)
        m.box((w - 0.04, d - 0.06, 0.08), (0, 0.02, 0), plain("plinth", (0.05, 0.052, 0.056), 0.6), 0)
        for s in (-1, 1):
            cupboard(m, s * w / 4, w / 2, d, 0.0805, h - 0.12, front, inside, -s, 0)
        hole = (-0.21, -0.15, 0.21, 0.09)
        holed(m, w + 0.02, d + 0.04, h, 0.038, china(), hole, y=-0.01)
        bowl(m, hole, h, 0.12, china(), 0.01)
        tap(m, 0, 0.15, h, 1, 0.13)
        upstand(m, w + 0.02, d / 2 + 0.01, h, china(), 0.06)
    elif v == 3:                                  # deep stone sink on brackets, for buckets and brushes
        t, w, d, top = 0.05, 0.6, 0.44, 0.8
        m.box((w - 0.001, d - 0.001, 0.05), (0, 0, top - 0.26), china(), 0.012)
        for s in (-1, 1):
            m.box((t, d, 0.235), (s * (w - t) / 2, 0, top - 0.235), china(), 0.01)
            m.box((w - 0.002, t, 0.2345), (0, s * (d - t) / 2, top - 0.235), china(), 0.01)
            m.box((0.04, d - 0.02, 0.05), (s * 0.2, 0.01, top - 0.3105), dark_steel(), 0.003)
            m.box((0.04, 0.012, 0.3), (s * 0.2, d / 2 - 0.0065, top - 0.61), dark_steel(), 0.002)
            m.tube([(s * 0.2, d / 2 - 0.01, top - 0.58), (s * 0.2, -d / 2 + 0.06, top - 0.3)], 0.012, dark_steel(), 10, smooth=False)
        m.rod(0.022, 0.003, (0, 0, top - 0.2105), chrome())
        trap(m, 0, 0, top - 0.26, d / 2)
        brass = plain("brass", (0.62, 0.42, 0.16), 0.3, 1.0)
        m.tube([(0.0, d / 2 - 0.001, top + 0.18), (0, 0.1, top + 0.18), (0, 0.07, top + 0.165), (0, 0.065, top + 0.12)], 0.011, brass, 14)
        m.rod(0.026, 0.008, (0, d / 2 - 0.0045, top + 0.18), brass, "y")
        for turn in (0, 90):
            m.rod(0.0055, 0.055, (0, 0.13, top + 0.212), brass, turn=(90, 0, turn))
        m.rod(0.007, 0.03, (0, 0.13, top + 0.182), brass)
    else:                                         # a bowl on a wooden shelf
        m.box((0.75, 0.42, 0.045), (0, 0, 0.72), oak(), 0.005)
        for s in (-1, 1):
            m.box((0.04, 0.04, 0.7195), (s * 0.33, -0.17, 0), oak(), 0.003)
            m.box((0.04, 0.04, 0.7195), (s * 0.33, 0.17, 0), oak(), 0.003)
            m.box((0.0395, 0.3, 0.03), (s * 0.33, 0, 0.2), oak(), 0.002)
        for k in range(5):
            m.box((0.62, 0.05, 0.016), (0, (k - 2) * 0.066, 0.2305), oak(), 0.002)
        basin(m, -0.08, -0.02, 0.905, 0.36, 1.0)
        m.rod(0.07, 0.04, (-0.08, -0.02, 0.7645), china())
        m.place = Matrix.Translation((-0.08, 0.175, 0.765))
        shine = chrome()
        m.rod(0.018, 0.2, (0, 0, 0), shine, bevel=0.003)
        m.tube([(0, 0, 0.17), (0, -0.09, 0.185), (0, -0.125, 0.178), (0, -0.13, 0.16)], 0.0105, shine, 14)
        m.box((0.02, 0.07, 0.01), (0, -0.01, 0.202), shine, 0.004, turn=(-12, 0, 0))
        m.place = UPRIGHT


@model("Mirror", 5, "wall")
def mirror(m, v):
    """Its origin is at the bottom."""
    if v == 0:                                    # plain, held by clips
        m.box((0.5, 0.005, 0.7), (0, -0.0045, 0), mirror_glass(), 0.001)
        for x in (-0.15, 0.15):
            for z in (-0.004, 0.686):
                m.box((0.022, 0.0095, 0.018), (x, -0.0048, z), chrome(), 0.002)
    elif v == 1:                                  # round, thin black rim
        r = 0.29
        m.rod(r, 0.008, (0, -0.006, r), mirror_glass(), "y", sides=72, bevel=0)
        m.lathe([(r - 0.002, 0), (r + 0.01, 0), (r + 0.01, 0.022), (r - 0.002, 0.022), (r - 0.002, 0)], (0, -0.0005, r), black_plastic(), 72, (90, 0, 0), caps=False)
    elif v == 2:                                  # cabinet, one door ajar
        inside = plain("carcass", (0.62, 0.61, 0.57), 0.5)
        for s in (-1, 1):
            cupboard(m, s * 0.15, 0.3, 0.12, 0, 0.6, mirror_glass(), inside, -s, 0 if s < 0 else 38, y=-0.0605)
    elif v == 3:                                  # wooden frame and a shelf
        wood = pine()
        m.box((0.4, 0.006, 0.52), (0, -0.0115, 0.05), mirror_glass(), 0)
        m.box((0.44, 0.0085, 0.56), (0, -0.0045, 0.03), wood, 0)
        for s in (-1, 1):
            m.box((0.045, 0.024, 0.61), (s * 0.2175, -0.0125, 0.005), wood, 0.004)
            m.box((0.391, 0.0235, 0.045), (0, -0.0125, 0.0055 if s < 0 else 0.569), wood, 0.004)
        m.box((0.5, 0.11, 0.018), (0, -0.0555, -0.0135), wood, 0.003)
    else:                                         # old and cracked
        m.box((0.36, 0.005, 0.46), (0, -0.0095, 0.02), mirror_glass(), 0)
        frame = paint("mirror frame", (0.62, 0.61, 0.56), 0.5, 1.2, **WOOD)
        for s in (-1, 1):
            m.box((0.03, 0.02, 0.5), (s * 0.185, -0.0105, 0), frame, 0.003)
            m.box((0.3399, 0.0195, 0.03), (0, -0.0105, 0.0002 if s < 0 else 0.4698), frame, 0.003)
        line = plain("mirror crack", (0.05, 0.05, 0.055), 0.6)
        start = (0.05, 0.2)
        for a, long in ((20, 0.12), (75, 0.24), (140, 0.19), (200, 0.2), (262, 0.17), (318, 0.13)):
            x, z = start
            for k in range(3):
                b = math.radians(a + m.rng.uniform(-16, 16))
                x1, z1 = x + long / 3 * math.cos(b), z + long / 3 * math.sin(b)
                m.tube([(x, -0.0122, z), (x1, -0.0122, z1)], 0.0006, line, 6, smooth=False)
                x, z = x1, z1


def paper(): return plain("paper roll", (0.76, 0.75, 0.72), 0.95, bump=0.8, grain=500)


def roll(m, at, turn=(0, 0, 0)):
    m.lathe([(0.02, 0), (0.053, 0), (0.0545, 0.002), (0.0545, 0.098), (0.053, 0.1), (0.02, 0.1), (0.02, 0)], at, paper(), 40, turn, caps=False)


@model("Toilet roll", 4, "wall")
def toilet_roll(m, v):
    if v == 0:                                    # on a chrome arm
        m.rod(0.023, 0.008, (-0.07, -0.0045, 0), chrome(), "y")
        m.tube([(-0.07, -0.005, 0), (-0.07, -0.06, 0), (-0.06, -0.074, 0), (0.07, -0.074, 0), (0.078, -0.074, 0.012)], 0.006, chrome(), 12)
        roll(m, (-0.045, -0.074, -0.0135), (0, 90, 0))
        m.box((0.098, 0.0009, 0.09), (0.005, -0.1285, -0.1), paper(), 0)
    elif v == 1:                                  # steel box
        m.box((0.15, 0.13, 0.14), (0, -0.0655, -0.07), plain("brushed steel", (0.5, 0.51, 0.52), 0.34, 1.0), 0.008)
        m.box((0.1, 0.03, 0.01), (0, -0.09, -0.0695), plain("dark hole", (0.008, 0.008, 0.008), 0.9), 0)
        m.box((0.095, 0.0009, 0.08), (0, -0.09, -0.148), paper(), 0)
    elif v == 2:                                  # wooden, with a spare one on top
        m.box((0.17, 0.12, 0.016), (0, -0.0605, 0.066), oak(), 0.003)
        for s in (-1, 1):
            m.box((0.016, 0.1, 0.12), (s * 0.077, -0.0505, -0.0545), oak(), 0.003)
        m.rod(0.01, 0.137, (0, -0.066, -0.01), oak(), "x")
        roll(m, (-0.05, -0.066, -0.02), (0, 90, 0))
        roll(m, (0, -0.06, 0.0825))
    else:                                         # empty, only the cardboard is left
        m.rod(0.023, 0.008, (-0.07, -0.0045, 0), chrome(), "y")
        m.tube([(-0.07, -0.005, 0), (-0.07, -0.06, 0), (-0.06, -0.074, 0), (0.07, -0.074, 0)], 0.006, chrome(), 12)
        m.lathe([(0.0195, 0), (0.0205, 0), (0.0205, 0.1), (0.0195, 0.1), (0.0195, 0)], (-0.045, -0.074, -0.013), plain("paper tube", (0.4, 0.29, 0.17), 0.9), 32, (0, 90, 0), caps=False)


@model("Shower", 4)
def shower(m, v):
    """Its back is the wall side. The water comes from there."""
    shine, d = chrome(), 0.8

    def fittings(back, high=1.95):
        m.tube([(0, back, high - 0.02), (0, back - 0.13, high + 0.02), (0, back - 0.24, high - 0.01), (0, back - 0.255, high - 0.03)], 0.0095, shine, 14)
        m.lathe([(0.05, 0), (0.052, 0.006), (0.014, 0.026), (0.012, 0.045), (0, 0.045)], (0, back - 0.265, high - 0.075), shine, 40, (-14, 0, 0))
        m.rod(0.022, 0.14, (0, back - 0.028, 1.08), shine, "x", bevel=0.004)
        for s in (-1, 1):
            m.rod(0.025, 0.028, (s * 0.087, back - 0.028, 1.08), shine, "x", bevel=0.004)
        m.tube([(0, back - 0.008, 1.1), (0, back - 0.008, high - 0.02)], 0.0085, shine, 12, smooth=False)

    def tray(w):
        m.box((w, d, 0.045), (0, 0, 0), china(), 0.008)
        for s in (-1, 1):
            m.box((0.05, d, 0.05), (s * (w / 2 - 0.025), 0, 0.0452), china(), 0.012)
            m.box((w - 0.09, 0.05, 0.0498), (0, s * (d / 2 - 0.025), 0.0452), china(), 0.012)
        m.rod(0.045, 0.003, (0, 0.1, 0.045), shine)
    if v == 0:                                    # glass cabin, its door open a little
        tray(d)
        pane, bar = glass("shower glass", (0.94, 0.99, 0.97), dirt=0.25), shine
        m.box((d - 0.01, 0.02, 1.9), (0, d / 2 - 0.0105, 0.0955), tiled(), 0, flow=True)
        for s in (-1, 1):
            for y in (-1, 1):
                m.box((0.024, 0.024, 1.9), (s * (d / 2 - 0.014), y * (d / 2 - 0.036), 0.096), bar, 0.002)
            m.box((0.006, d - 0.1, 1.86), (s * (d / 2 - 0.014), 0, 0.115), pane, 0)
            for z in (0.0962, 1.972):
                m.box((0.022, d - 0.097, 0.022), (s * (d / 2 - 0.014), 0, z), bar, 0.002)
        m.box((d - 0.054, 0.0235, 0.0235), (0, -d / 2 + 0.036, 1.971), bar, 0.002)
        a, wide = math.radians(28), d - 0.062
        x, y = -d / 2 + 0.03, -d / 2 + 0.024
        m.box((wide, 0.006, 1.85), (x + wide / 2 * math.cos(a), y - wide / 2 * math.sin(a), 0.115), pane, 0, turn=(0, 0, -28))
        for far in (0.008, wide - 0.008):
            m.box((0.016, 0.014, 1.86), (x + far * math.cos(a), y - far * math.sin(a), 0.11), bar, 0.002, turn=(0, 0, -28))
        far = wide - 0.07
        m.rod(0.009, 0.24, (x + far * math.cos(a) - 0.03 * math.sin(a), y - far * math.sin(a) - 0.03 * math.cos(a), 0.95), bar)
        for z in (0.97, 1.17):
            m.rod(0.005, 0.03, (x + far * math.cos(a) - 0.016 * math.sin(a), y - far * math.sin(a) - 0.016 * math.cos(a), z), bar, turn=(90, 0, -28))
        fittings(d / 2 - 0.02)
    elif v in (1, 3):                             # a curtain on a rail
        tray(0.8)
        m.box((0.8, 0.018, 1.95), (0, d / 2 - 0.0095, 0.0955), tiled(), 0, flow=True)
        rail = [(-0.38, d / 2 - 0.02, 2.05), (-0.38, -0.3, 2.05), (-0.33, -0.37, 2.05), (0.33, -0.37, 2.05), (0.38, -0.3, 2.05), (0.38, d / 2 - 0.02, 2.05)]
        m.tube(rail, 0.0095, shine, 14)
        m.box((0.8, 0.02, 0.05), (0, d / 2 - 0.0105, 2.0255), shine, 0.002)
        stuff = scan("fabric_pattern_05", 0.5, family="cloth") if v == 1 else plain("curtain", (0.62, 0.66, 0.66), 0.4)
        wide, x = (0.42, -0.13) if v == 1 else (0.68, 0.0)
        drape(m, x, wide, 2.02, 1.86, -0.368, stuff, 6 if v == 1 else 8, 0.021, 0.0025)
        for k in range(7):
            c = x + (k / 6 - 0.5) * (wide - 0.03)
            m.tube([(c, -0.37 + 0.016 * math.sin(a), 2.046 + 0.022 * math.cos(a)) for a in (n * math.pi / 6 for n in range(13))], 0.0018, shine, 6, smooth=False)
        fittings(d / 2 - 0.018)
    else:                                         # open, one glass wall beside it
        m.box((0.9, d, 0.03), (0, 0, 0), scan("square_tiles_03", 2.0, family="tiles"), 0.002)
        m.box((0.9, 0.018, 2.05), (0, d / 2 - 0.0095, 0.0305), tiled(), 0, flow=True)
        m.box((0.6, 0.012, 0.004), (0, 0.24, 0.0295), dark_steel(), 0.001)
        m.box((0.008, d - 0.03, 1.95), (0.435, -0.007, 0.031), glass("shower glass", (0.94, 0.99, 0.97), dirt=0.25), 0)
        for z in (0.0302, 1.975):
            m.box((0.02, d - 0.03, 0.018), (0.435, -0.0065, z), black_plastic(), 0.002)
        fittings(d / 2 - 0.018, 2.0)


@model("Mop", 4)
def mop(m, v):
    if v == 0:                                    # in its bucket, leaning on the wall
        blue = plain("bucket blue", (0.02, 0.12, 0.42), 0.4)
        m.lathe([(0, 0), (0.105, 0), (0.108, 0.004), (0.142, 0.27), (0.149, 0.272), (0.149, 0.28), (0.139, 0.28), (0.105, 0.01), (0, 0.008)], (0, 0, 0), blue, 48)
        m.lathe([(0, 0), (0.118, 0)], (0, 0, 0.13), plain("murky water", (0.12, 0.12, 0.1), 0.06), 40)
        m.tube([(-0.143, 0, 0.268), (-0.16, -0.06, 0.2), (0, -0.165, 0.17), (0.16, -0.06, 0.2), (0.143, 0, 0.268)], 0.003, steel(), 8)
        strands(m, (0.0, -0.03, 0.13), 0.05, 0.11)
        m.tube([(0, -0.03, 0.1), (0.05, 0.158, 1.32)], 0.0115, pine(), 14, smooth=False)
    elif v == 1:                                  # broom
        m.box((0.3, 0.05, 0.03), (0, -0.09, 0.075), oak(), 0.008)
        hair = plain("bristle", (0.36, 0.24, 0.1), 0.9)
        for i in range(26):
            for j in range(3):
                x, y = -0.14 + i * 0.0112, -0.107 + j * 0.017
                m.rod(0.0032, 0.078, (x + m.rng.uniform(-0.002, 0.002), y, 0), hair, sides=6, top=0.0025)
        m.tube([(0, -0.09, 0.09), (0.02, 0.128, 1.42)], 0.0115, pine(), 14, smooth=False)
        m.rod(0.016, 0.04, (0, -0.088, 0.1), black_plastic())
    elif v == 2:                                  # yellow bucket on wheels with a wringer
        gold = plain("bucket yellow", (0.62, 0.36, 0.02), 0.4)
        w, d, h = 0.4, 0.28, 0.3
        m.box((w - 0.02, d - 0.02, 0.012), (0, 0, 0.06), gold, 0.002)
        for s in (-1, 1):
            m.box((0.01, d, h), (s * (w / 2 - 0.005), 0, 0.0605), gold, 0.003)
            m.box((w - 0.021, 0.01, h - 0.001), (0, s * (d / 2 - 0.005), 0.061), gold, 0.003)
            for t in (-1, 1):
                m.rod(0.028, 0.02, (s * 0.15, t * 0.1, 0.028), rubber(), "x", bevel=0.004)
                m.box((0.03, 0.03, 0.02), (s * 0.15, t * 0.1, 0.0405), steel(), 0.001)
        m.lathe([(0, 0), (0.12, 0)], (0, 0, 0.2), plain("murky water", (0.12, 0.12, 0.1), 0.06), 40)
        m.box((0.15, d + 0.02, 0.16), (0.11, 0, 0.3), black_plastic(), 0.01)
        m.tube([(0.19, 0, 0.42), (0.22, -0.05, 0.6), (0.22, -0.16, 0.66)], 0.011, steel(), 12)
        strands(m, (-0.1, 0, 0.21), 0.05, 0.12)
        m.tube([(-0.1, 0, 0.2), (-0.13, 0.17, 1.36)], 0.0115, plain("mop handle", (0.42, 0.42, 0.41), 0.35, 0.9), 14, smooth=False)
    else:                                         # toilet brush in its pot
        m.lathe([(0, 0), (0.05, 0), (0.055, 0.004), (0.048, 0.12), (0.044, 0.122), (0.05, 0.01), (0, 0.008)], (0, 0, 0), china(), 40)
        m.rod(0.006, 0.36, (0, 0, 0.03), white_plastic())
        m.rod(0.0105, 0.1, (0, 0, 0.3), white_plastic(), bevel=0.004)
        m.rod(0.034, 0.075, (0, 0, 0.02), plain("bristle white", (0.6, 0.6, 0.57), 0.95, bump=2.0, grain=900), bevel=0.01)


def strands(m, at, r, long):
    """The wet end of a mop."""
    x, y, z = at
    yarn = plain("mop yarn", (0.52, 0.5, 0.44), 0.95, bump=0.8, grain=900)
    for k in range(22):
        a, far = k * 2.4, r * math.sqrt((k + 0.5) / 22)
        c, s = math.cos(a), math.sin(a)
        m.tube([(x + 0.3 * far * c, y + 0.3 * far * s, z + 0.02), (x + far * c, y + far * s, z - long * 0.4), (x + far * 1.15 * c, y + far * 1.15 * s, z - long)], 0.0062, yarn, 8, 5)
    m.rod(0.022, 0.05, (x, y, z), steel(), bevel=0.004)


@model("Bathroom item", 7, "bench")
def item(m, v):
    if v == 0:                                    # soap pump
        m.lathe([(0, 0), (0.031, 0), (0.034, 0.004), (0.034, 0.11), (0.024, 0.13), (0.013, 0.136), (0, 0.136)], (0, 0, 0), glass("clear soap", (0.95, 0.72, 0.55)), 40)
        m.rod(0.014, 0.016, (0, 0, 0.1365), white_plastic())
        m.rod(0.0045, 0.03, (0, 0, 0.152), white_plastic())
        m.box((0.045, 0.014, 0.009), (-0.013, 0, 0.18), white_plastic(), 0.003)
        m.label(0.0343, 0.05, 0.05, (0, 0, 0.06), art("hand soap", svg(100, 100, '<rect width="100" height="100" fill="#f4efe4"/>' + words(50, 46, 20, "HANDS", "#385a4c") + words(50, 70, 13, "ALMOND", "#385a4c", 400)), rough=0.35))
    elif v == 1:                                  # a used bar on its dish
        m.lathe([(0, 0), (0.045, 0), (0.06, 0.012), (0.058, 0.0135), (0.042, 0.004), (0, 0.004)], (0, 0, 0), china(), 40)
        m.box((0.075, 0.048, 0.02), (0, 0, 0.0042), plain("soap bar", (0.62, 0.52, 0.36), 0.35), 0.0095)
    elif v == 2:                                  # toothbrushes in a cup
        m.lathe([(0, 0), (0.033, 0), (0.036, 0.004), (0.038, 0.095), (0.0355, 0.095), (0.033, 0.006), (0, 0.005)], (0, 0, 0), china(), 40)
        for k, (a, colour) in enumerate(((0.4, (0.02, 0.12, 0.42)), (2.5, (0.5, 0.06, 0.16)))):
            c, s = math.cos(a), math.sin(a)
            foot, top = Matrix.Translation((-0.022 * c, -0.022 * s, 0.008)), (0.05 * c, 0.05 * s, 0.185)
            m.tube([foot.translation[:], (0.02 * c, 0.02 * s, 0.1), top], 0.0038, plain(f"toothbrush {k}", colour, 0.35), 10)
            m.box((0.01, 0.011, 0.026), (top[0] * 1.02 + 0.004 * c, top[1] * 1.02 + 0.004 * s, 0.158), plain("bristle white", (0.6, 0.6, 0.57), 0.95), 0.002, turn=(0, 20, math.degrees(a)))
        m.tube([(0.0, 0.018, 0.008), (0.012, 0.038, 0.12)], 0.0085, plain("toothpaste", (0.7, 0.69, 0.65), 0.35), 12, smooth=False)
    elif v == 3:                                  # spare rolls in a pile
        for x, y, z in ((-0.056, 0, 0), (0.056, 0.004, 0), (0.0, 0.0, 0.1005)):
            roll(m, (x, y, z))
    elif v == 4:                                  # spray cleaner
        m.box((0.085, 0.05, 0.16), (0, 0, 0), plain("cleaner blue", (0.02, 0.2, 0.42), 0.35), 0.018)
        m.rod(0.014, 0.05, (0, 0, 0.158), plain("cleaner blue", (0.02, 0.2, 0.42), 0.35), top=0.012)
        m.box((0.095, 0.024, 0.03), (-0.014, 0, 0.205), white_plastic(), 0.007)
        m.box((0.009, 0.014, 0.05), (-0.034, 0, 0.162), white_plastic(), 0.004, turn=(0, 24, 0))
        m.card(0.06, 0.08, (0, -0.0256, 0.08), art("cleaner label", svg(90, 120, '<rect width="90" height="120" fill="#f3f3ee"/><path d="M0 80L90 50V120H0Z" fill="#e8b51d"/>' + words(45, 38, 21, "SHINE", "#123c6e") + words(45, 100, 11, "BATHROOM", "#123c6e")), rough=0.35))
    elif v == 5:                                  # shampoo and a friend
        for x, r, tall, colour in ((-0.04, 0.028, 0.18, (0.02, 0.2, 0.18)), (0.032, 0.024, 0.15, (0.42, 0.28, 0.2))):
            tone = plain(f"shampoo {tall}", colour, 0.3)
            m.lathe([(0, 0), (r - 0.003, 0), (r, 0.004), (r, tall * 0.75), (r * 0.5, tall * 0.86), (0, tall * 0.86)], (x, 0, 0), tone, 36)
            m.rod(r * 0.5, tall * 0.14, (x, 0, tall * 0.8605), white_plastic())
    else:                                         # folded towels
        for k, tint in enumerate(((0.62, 0.42, 0.24), (0.06, 0.16, 0.34), (0.68, 0.66, 0.6))):
            fold = cloth(tint)
            for n in range(2):
                m.box((0.3 - 0.006 * k, 0.2, 0.024), (m.rng.uniform(-0.004, 0.004), 0, 0.0475 * k + 0.0235 * n), fold, 0.01, turn=(0, 0, m.rng.uniform(-2, 2)))
