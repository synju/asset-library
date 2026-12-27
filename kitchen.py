"""What stands, hangs and lies in a kitchen."""

import math

from mathutils import Matrix

from bench_items import svg, words
from kit import (art, black_plastic, dark_steel, glass, model, oak, paint, pine, plain, rubber, scan, steel, white_plastic)

WOOD = dict(under=(0.32, 0.21, 0.12), under_metal=0)
DARK = ("dark hole", (0.008, 0.008, 0.008), 0.9)


def china(): return plain("porcelain", (0.74, 0.73, 0.70), 0.14, coat=0.6)
def chrome(): return plain("chrome", (0.72, 0.73, 0.75), 0.12, 1.0)
def cloth(colour=(0.62, 0.42, 0.24)): return plain("towel", colour, 0.95, bump=1.1, grain=750)


# ------------------------------------------------------------ parts of things
def swing(m, hinge, way, wide, tall, thick, angle, material, z, bevel=0.003):
    """A door on its hinge (x, y), standing open. way: 1 if it reaches to the right when shut.
    Returns a function that says where a spot on it is: how far from the hinge, how far in front."""
    a = math.radians(angle)
    along, out = (way * math.cos(a), -math.sin(a)), (-way * math.sin(a), -math.cos(a))

    def at(far, front=0.0):
        return hinge[0] + along[0] * far + out[0] * (front + thick / 2), hinge[1] + along[1] * far + out[1] * (front + thick / 2)
    m.box((wide, thick, tall), (*at(wide / 2), z), material, bevel, turn=(0, 0, -way * angle))
    return at, -way * angle


def cupboard(m, x, wide, deep, low, tall, front, inside, way=1, angle=0.0, knob=True, y=0.0, pane=None):
    """A cupboard with one door. y: its middle. Shut it is solid, open it has a shelf inside."""
    face = y - deep / 2
    if angle or pane:
        t = 0.016
        for s in (-1, 1):
            m.box((t, deep, tall), (x + s * (wide - t) / 2, y, low), inside, 0.0005)
        for z in (low + 0.0005, low + tall / 2, low + tall - t - 0.0005):
            m.box((wide - 2 * t - 0.0005, deep - 0.004, t), (x, y + 0.001, z), inside, 0.0005)
        m.box((wide - 2 * t - 0.001, 0.006, tall - 2 * t - 0.002), (x, y + deep / 2 - 0.005, low + t + 0.001), inside, 0)
    else:
        m.box((wide - 0.0005, deep, tall), (x, y, low), inside, 0.001)
    hinge = x - way * (wide / 2 - 0.002), face - 0.0015
    if pane:                                      # a frame with glass in it
        for low_, tall_ in ((low + 0.002, 0.05), (low + tall - 0.052, 0.05)):
            swing(m, hinge, way, wide - 0.004, tall_, 0.018, angle, front, low_, 0.002)
        at, turn = swing(m, hinge, way, 0.05, tall - 0.106, 0.0178, angle, front, low + 0.053, 0.002)
        m.box((0.05, 0.0178, tall - 0.106), (*at(wide - 0.029), low + 0.053), front, 0.002, turn=(0, 0, turn))
        m.box((wide - 0.1, 0.004, tall - 0.104), (*at(wide / 2 - 0.002), low + 0.052), pane, 0, turn=(0, 0, turn))
    else:
        at, turn = swing(m, hinge, way, wide - 0.004, tall - 0.004, 0.018, angle, front, low + 0.002)
    high = low + tall - 0.16 if low < 0.6 else low + 0.05
    if knob:
        m.rod(0.013, 0.024, (*at(wide - 0.045, 0.02), high + 0.05), steel(), turn=(90, 0, turn), sides=24, bevel=0.004)
    else:
        m.box((0.011, 0.009, 0.13), (*at(wide - 0.04, 0.0285), high), steel(), 0.003, turn=(0, 0, turn))
        for z in (0.012, 0.108):
            m.box((0.009, 0.026, 0.01), (*at(wide - 0.04, 0.0215), high + z), steel(), 0.001, turn=(0, 0, turn))


def drawers(m, x, wide, deep, low, tall, many, front, inside, knob=True, y=0.0, pulled=None):
    """pulled: the number of one that stands open a little."""
    m.box((wide - 0.0005, deep, tall), (x, y, low), inside, 0.001)
    each = tall / many
    for n in range(many):
        out = 0.09 if n == pulled else 0.0
        face, z = y - deep / 2 - 0.0015 - 0.009 - out, low + n * each + 0.002
        m.box((wide - 0.004, 0.018, each - 0.004), (x, face, z), front, 0.003)
        if out:
            for s in (-1, 1):
                m.box((0.012, out + 0.01, each - 0.05), (x + s * (wide / 2 - 0.03), face + 0.009 + out / 2, z + 0.02), inside, 0.0005)
            m.box((wide - 0.06, out + 0.008, 0.006), (x, face + 0.009 + out / 2, z + 0.024), inside, 0)
        if knob:
            m.rod(0.013, 0.024, (x, face - 0.02, z + each / 2), steel(), "y", sides=24, bevel=0.004)
        else:
            m.box((0.13, 0.009, 0.011), (x, face - 0.033, z + each - 0.05), steel(), 0.003)
            for s in (-1, 1):
                m.box((0.01, 0.024, 0.009), (x + s * 0.05, face - 0.02, z + each - 0.049), steel(), 0.001)


def holed(m, wide, deep, top, thick, material, hole, edge=None, y=0.0):
    """A worktop with a hole in it: hole is x0, y0, x1, y1. Its front has a rounded edge."""
    x0, y0, x1, y1 = hole
    front, back = y - deep / 2 + 0.02, y + deep / 2
    for a, b, c, d in ((-wide / 2, x0, front, back), (x1, wide / 2, front, back), (x0, x1, front, y0), (x0, x1, y1, back)):
        m.box((b - a, d - c, thick), ((a + b) / 2, (c + d) / 2, top - thick), material, 0, flow=True)
    m.box((wide, 0.0205, thick), (0, front - 0.01, top - thick), edge or material, 0.005)


def bowl(m, hole, top, deep, material, rim=0.012):
    """A sink hanging in that hole."""
    x0, y0, x1, y1 = hole
    x, y, w, d, t = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, 0.004
    for s in (-1, 1):
        m.box((t, d - 0.001, deep), (x + s * (w / 2 - t / 2 - 0.0005), y, top - deep), material, 0)
        m.box((w - 2 * t - 0.001, t, deep), (x, y + s * (d / 2 - t / 2 - 0.0005), top - deep), material, 0)
        m.box((rim + t, d + 2 * rim, 0.003), (x + s * (w / 2 + rim / 2 - t / 2), y, top), material, 0.001)
        m.box((w - 2 * t, rim + t, 0.003), (x, y + s * (d / 2 + rim / 2 - t / 2), top), material, 0.001)
    m.box((w - 2 * t - 0.002, d - 2 * t - 0.002, t), (x, y, top - deep + 0.0005), material, 0)
    m.lathe([(0.012, 0.002), (0.034, 0.002), (0.038, 0), (0.012, 0.0)], (x, y, top - deep + t + 0.001), chrome(), 32, caps=False)
    m.rod(0.014, 0.0015, (x, y, top - deep + t + 0.0006), plain(*DARK), bevel=0)


def tap(m, x, y, z, kind=0, reach=0.17):
    """A tap whose spout points to -y."""
    shine = chrome()
    if kind == 0:                                 # tall bow with a lever
        m.rod(0.022, 0.05, (x, y, z), shine, bevel=0.004)
        m.tube([(x, y, z + 0.04), (x, y, z + 0.2), (x, y - reach * 0.4, z + 0.27), (x, y - reach * 0.9, z + 0.22), (x, y - reach, z + 0.15)], 0.0105, shine, 16)
        m.tube([(x + 0.02, y, z + 0.03), (x + 0.05, y, z + 0.045), (x + 0.085, y - 0.01, z + 0.075)], 0.006, shine, 10)
    elif kind == 1:                               # low mixer
        m.rod(0.021, 0.075, (x, y, z), shine, bevel=0.006)
        m.tube([(x, y, z + 0.05), (x, y - reach * 0.6, z + 0.07), (x, y - reach * 0.95, z + 0.062), (x, y - reach, z + 0.045)], 0.011, shine, 14)
        m.box((0.024, 0.085, 0.01), (x, y - 0.012, z + 0.078), shine, 0.004, turn=(-14, 0, 0))
    else:                                         # two old pillar taps
        brass = plain("brass", (0.62, 0.42, 0.16), 0.3, 1.0)
        for s in (-1, 1):
            c = x + s * 0.085
            m.rod(0.017, 0.055, (c, y, z), brass, bevel=0.003)
            m.tube([(c, y, z + 0.045), (c, y - reach * 0.45, z + 0.066), (c, y - reach * 0.62, z + 0.03)], 0.0095, brass, 12)
            m.rod(0.007, 0.03, (c, y, z + 0.052), brass)
            for turn in (0, 90):
                m.rod(0.0055, 0.05, (c, y, z + 0.084), brass, turn=(90, 0, turn + 45))
            m.rod(0.007, 0.004, (c, y, z + 0.0895), plain("switch red" if s > 0 else "paint tap blue", (0.6, 0.02, 0.012) if s > 0 else (0.02, 0.12, 0.42), 0.35))


def upstand(m, wide, y, top, material, tall=0.1):
    m.box((wide, 0.016, tall), (0, y - 0.008, top), material, 0.002)


def rings(m, x, y, z, two=False):
    """A black glass hob with its rings drawn on."""
    w, d = (0.3, 0.5) if two else (0.56, 0.5)
    m.box((w, d, 0.006), (x, y, z), plain("screen glass", (0.01, 0.01, 0.012), 0.08, coat=0.5), 0.002)
    spots = ((0, 0.11, 0.085), (0, -0.12, 0.07)) if two else ((-0.14, 0.11, 0.085), (0.14, 0.11, 0.07), (-0.14, -0.12, 0.07), (0.14, -0.12, 0.095))
    line = plain("hob ring", (0.3, 0.3, 0.31), 0.4)
    for dx, dy, r in spots:
        m.lathe([(r - 0.003, 0), (r, 0.0), (r, 0.0006), (r - 0.003, 0.0006), (r - 0.003, 0)], (x + dx, y + dy, z + 0.006), line, 48, caps=False)


# ------------------------------------------------------------ furniture
@model("Kitchen counter", 6)
def counter(m, v):
    """0.6 deep and 0.9 high, with a sink. Number 3 is the small one, for a corner."""
    white, d, h = plain("carcass", (0.62, 0.61, 0.57), 0.5), 0.58, 0.9
    kick = plain("plinth", (0.05, 0.052, 0.056), 0.6)
    low, tall = 0.1, h - 0.14
    if v == 0:                                    # white with an oak top
        w, front = 1.8, paint("cupboard white", (0.64, 0.63, 0.59), 0.4, 0.3, **WOOD)
        m.box((w - 0.02, d - 0.08, low - 0.001), (0, 0.03, 0), kick, 0)
        for n, (way, angle) in enumerate(((1, 0), (-1, 0))):
            cupboard(m, -0.675 + 0.45 * n, 0.45, d, low, tall, front, white, way, angle, knob=False)
        drawers(m, 0.225, 0.45, d, low, tall, 4, front, white, knob=False)
        cupboard(m, 0.675, 0.45, d, low, tall, front, white, 1, 24, knob=False)
        hole = (-0.72, -0.2, -0.22, 0.17)
        holed(m, w + 0.02, 0.62, h, 0.039, oak(), hole, y=-0.01)
        bowl(m, hole, h, 0.17, steel())
        tap(m, -0.47, 0.235, h, 0)
        upstand(m, w + 0.02, 0.3, h, oak(), 0.06)
    elif v == 1:                                  # green panelled doors, two brass taps
        w, front = 2.2, paint("cupboard green", (0.09, 0.17, 0.12), 0.45, 0.5, **WOOD)
        m.box((w - 0.02, d - 0.08, low - 0.001), (0, 0.03, 0), kick, 0)
        for n in range(4):
            x = -0.825 + 0.55 * n
            if n == 2:
                drawers(m, x, 0.55, d, low, tall, 3, front, white, pulled=2)
                continue
            cupboard(m, x, 0.55, d, low, tall, front, white, 1 if n % 2 == 0 else -1)
            for s in (-1, 1):                     # raised frame
                m.box((0.05, 0.006, tall - 0.012), (x + s * 0.247, -d / 2 - 0.0225, low + 0.006), front, 0.002)
                m.box((0.444, 0.0058, 0.05), (x, -d / 2 - 0.0225, low + (0.006 if s < 0 else tall - 0.056)), front, 0.002)
        hole = (-0.62, -0.2, -0.04, 0.16)
        top = scan("fine_grained_wood", 0.6, value=1.2)
        holed(m, w + 0.02, 0.62, h, 0.039, top, hole, y=-0.01)
        bowl(m, hole, h, 0.2, china(), 0.02)
        tap(m, -0.33, 0.24, h, 2, 0.16)
        upstand(m, w + 0.02, 0.3, h, scan("long_white_tiles", 1.3, family="tiles"), 0.32)
    elif v == 2:                                  # the small one: sink and two rings in a steel top
        w, front = 1.2, paint("cupboard cream", (0.55, 0.5, 0.36), 0.4, 0.6, **WOOD)
        m.box((w - 0.02, d - 0.08, low - 0.001), (0, 0.03, 0), kick, 0)
        cupboard(m, -0.3, 0.6, d, low, tall, front, white, 1, 0)
        cupboard(m, 0.3, 0.6, d, low, tall, front, white, -1, 0)
        hole = (0.1, -0.2, 0.46, 0.14)
        holed(m, w, 0.6, h, 0.039, steel(), hole)
        bowl(m, hole, h, 0.15, steel(), 0.01)
        tap(m, 0.28, 0.22, h, 1, 0.15)
        rings(m, -0.32, 0, h, two=True)
        upstand(m, w, 0.3, h, steel(), 0.08)
    elif v == 3:                                  # steel sink unit on legs with a drainer
        w = 1.5
        shine = plain("brushed steel", (0.5, 0.51, 0.52), 0.34, 1.0)
        hole = (-0.62, -0.21, -0.1, 0.17)
        holed(m, w, 0.62, h, 0.035, shine, hole, y=-0.01)
        bowl(m, hole, h, 0.25, shine, 0.004)
        for k in range(9):
            m.box((0.008, 0.36, 0.004), (0.06 + k * 0.065, -0.02, h - 0.0005), shine, 0.0015)
        for x in (-1, 1):
            for y in (-1, 1):
                m.box((0.035, 0.035, h - 0.036), (x * (w / 2 - 0.04), y * 0.26 - 0.01, 0.001), shine, 0.002)
        m.box((w - 0.05, 0.54, 0.018), (0, -0.01, 0.22), shine, 0.002)
        tap(m, -0.36, 0.23, h, 0, 0.19)
        upstand(m, w, 0.3, h, shine, 0.12)
        m.tube([(-0.36, -0.02, h - 0.25), (-0.36, -0.02, h - 0.36), (-0.36, 0.04, h - 0.42), (-0.36, 0.1, h - 0.36), (-0.36, 0.2, h - 0.34), (-0.36, 0.28, h - 0.34)], 0.021, white_plastic(), 14)
    elif v == 4:                                  # old laminate, one door hanging open
        w, front = 1.6, plain("old laminate", (0.5, 0.44, 0.33), 0.4)
        m.box((w - 0.02, d - 0.08, low - 0.001), (0, 0.03, 0), kick, 0)
        cupboard(m, -0.6, 0.4, d, low, tall, front, white, 1, 0)
        cupboard(m, -0.2, 0.4, d, low, tall, front, white, -1, 0)
        cupboard(m, 0.2, 0.4, d, low, tall, front, white, 1, 78)
        drawers(m, 0.6, 0.4, d, low, tall, 3, front, white)
        m.lathe([(0, 0), (0.05, 0), (0.09, 0.16), (0.092, 0.16), (0, 0.16)], (0.2, 0.05, low + 0.018), plain("mug blue", (0.02, 0.07, 0.16), 0.3), 32)
        top = plain("speckled top", (0.33, 0.34, 0.33), 0.35, bump=0.1)
        hole = (-0.42, -0.2, 0.02, 0.15)
        holed(m, w + 0.02, 0.62, h, 0.039, top, hole, steel(), y=-0.01)
        bowl(m, hole, h, 0.16, steel())
        tap(m, -0.2, 0.225, h, 2, 0.15)
        upstand(m, w + 0.02, 0.3, h, top, 0.09)
    else:                                         # long, with an oven and hob built in
        w, front = 2.4, plain("smooth grey", (0.2, 0.205, 0.21), 0.35)
        m.box((w - 0.02, d - 0.08, low - 0.001), (0, 0.03, 0), kick, 0)
        cupboard(m, -0.9, 0.6, d, low, tall, front, white, 1, 0, knob=False)
        cupboard(m, -0.3, 0.6, d, low, tall, front, white, -1, 0, knob=False)
        cupboard(m, 0.9, 0.6, d, low, tall, front, white, -1, 0, knob=False)
        x = 0.3                                   # the oven
        m.box((0.599, d, tall), (x, 0, low), dark_steel(), 0.001)
        m.box((0.594, 0.02, 0.11), (x, -d / 2 - 0.0105, h - 0.152), steel(), 0.002)
        for k in range(5):
            m.rod(0.017, 0.022, (x - 0.2 + k * 0.1, -d / 2 - 0.0325, h - 0.097), black_plastic(), "y", bevel=0.003)
        m.box((0.594, 0.026, 0.52), (x, -d / 2 - 0.0135, low + 0.08), plain("screen glass", (0.01, 0.01, 0.012), 0.08, coat=0.5), 0.004)
        m.box((0.594, 0.018, 0.072), (x, -d / 2 - 0.0095, low + 0.003), steel(), 0.002)
        m.rod(0.009, 0.5, (x, -d / 2 - 0.062, low + 0.555), steel(), "x")
        for s in (-1, 1):
            m.box((0.014, 0.036, 0.014), (x + s * 0.22, -d / 2 - 0.0445, low + 0.548), steel(), 0.002)
        hole = (-0.95, -0.2, -0.42, 0.17)
        top = scan("granite_tile", 2.3, family="stone", value=0.7)
        holed(m, w + 0.02, 0.62, h, 0.039, top, hole, y=-0.01)
        bowl(m, hole, h, 0.18, steel())
        tap(m, -0.68, 0.235, h, 0, 0.18)
        rings(m, x, -0.01, h)
        upstand(m, w + 0.02, 0.3, h, top, 0.08)


@model("Wall cupboard", 5, "wall")
def wall_cupboard(m, v):
    """Its origin is at the bottom of its back."""
    inside, d = plain("carcass", (0.62, 0.61, 0.57), 0.5), 0.32
    if v == 0:
        front = paint("cupboard white", (0.64, 0.63, 0.59), 0.4, 0.3, **WOOD)
        for s in (-1, 1):
            cupboard(m, s * 0.225, 0.45, d, 0, 0.68, front, inside, -s, 0, knob=False, y=-d / 2 - 0.001)
    elif v == 1:                                  # glass doors, one ajar, plates behind them
        front = paint("cupboard green", (0.09, 0.17, 0.12), 0.45, 0.5, **WOOD)
        for s in (-1, 1):
            cupboard(m, s * 0.25, 0.5, d, 0, 0.7, front, inside, -s, 31 if s > 0 else 0, y=-d / 2 - 0.001, pane=glass("cupboard glass"))
        for x, z, r, many in ((-0.28, 0.0166, 0.12, 9), (0.23, 0.0166, 0.09, 6), (-0.25, 0.3662, 0.08, 5)):
            plates(m, (x, -d / 2, z), r, many)
        for k in range(3):
            cup(m, (0.14 + k * 0.1, -d / 2, 0.3662))
    elif v == 2:                                  # open shelves
        wood = pine()
        for s in (-1, 1):
            m.box((0.02, 0.26, 0.66), (s * 0.44, -0.1305, 0), wood, 0.002)
        for z in (0.0005, 0.31, 0.62):
            m.box((0.859, 0.258, 0.02), (0, -0.1302, z), wood, 0.002)
        plates(m, (-0.27, -0.14, 0.0206), 0.115, 8)
        plates(m, (0.02, -0.14, 0.0206), 0.085, 5, plain("mug blue", (0.02, 0.07, 0.16), 0.2, coat=0.6))
        for k in range(4):
            cup(m, (-0.34 + k * 0.11, -0.13, 0.3301))
        for k, tall in enumerate((0.16, 0.13, 0.1)):
            canister(m, (0.14 + k * 0.115, -0.13, 0.3301), 0.046, tall)
    elif v == 3:                                  # a narrow one standing open, half empty
        front = plain("old laminate", (0.5, 0.44, 0.33), 0.4)
        cupboard(m, 0, 0.5, d, 0, 0.62, front, inside, 1, 104, y=-d / 2 - 0.001)
        canister(m, (-0.13, -0.17, 0.0166), 0.05, 0.15)
        canister(m, (0.0, -0.2, 0.0166), 0.045, 0.1)
        cup(m, (0.13, -0.16, 0.3266))
    else:                                         # flat grey with a cooker hood under it
        front = plain("smooth grey", (0.2, 0.205, 0.21), 0.35)
        cupboard(m, 0, 0.6, d, 0.075, 0.6, front, inside, 1, 0, knob=False, y=-d / 2 - 0.001)
        m.box((0.6, 0.45, 0.074), (0, -0.226, 0), steel(), 0.003)
        m.box((0.5, 0.3, 0.002), (0, -0.24, -0.0015), dark_steel(), 0)
        for k in range(3):
            m.box((0.02, 0.004, 0.012), (0.17 + k * 0.035, -0.4525, 0.03), black_plastic(), 0.001)


@model("Fridge", 5)
def fridge(m, v):
    seal, feet = rubber(), black_plastic()

    def body(w, d, h, doors, skin, bevel=0.012, grip=0):
        """doors: (from, to) heights."""
        m.box((w, d - 0.05, h - 0.02), (0, 0.025, 0.02), skin, bevel)
        for x in (-1, 1):
            for y in (-1, 1):
                m.rod(0.018, 0.021, (x * (w / 2 - 0.05), y * (d / 2 - 0.09) + 0.02, 0), feet)
        for low, high in doors:
            m.box((w - 0.02, 0.0085, high - low - 0.02), (0, -d / 2 + 0.0462, low + 0.01), seal, 0)
            m.box((w, 0.045, high - low - 0.004), (0, -d / 2 + 0.0195, low + 0.002), skin, bevel)
            tall = min(0.34, (high - low) * 0.5)
            z = low + 0.05 if low > 0.4 else high - tall - 0.05
            if grip == 0:
                m.box((0.018, 0.016, tall), (-w / 2 + 0.045, -d / 2 - 0.034, z), steel(), 0.005)
                for e in (0.02, tall - 0.035):
                    m.box((0.015, 0.027, 0.015), (-w / 2 + 0.045, -d / 2 - 0.0145, z + e), steel(), 0.001)
            else:
                m.tube([(-w / 2 + 0.05, -d / 2 - 0.002, z + tall), (-w / 2 + 0.05, -d / 2 - 0.045, z + tall - 0.03), (-w / 2 + 0.05, -d / 2 - 0.045, z + tall * 0.6),
                        (-w / 2 + 0.05, -d / 2 - 0.002, z + tall * 0.55)], 0.008, chrome(), 12)
        return -d / 2 - 0.0035
    if v == 0:                                    # tall, freezer below, notes on it
        face = body(0.6, 0.64, 1.78, ((0.03, 0.68), (0.68, 1.775)), plain("fridge white", (0.7, 0.7, 0.68), 0.25, coat=0.4))
        for n, (x, z, turn, text, back) in enumerate(((0.02, 1.42, 4, "MILK", "#f3e27a"), (0.14, 1.31, -6, "CALL SAM", "#f0efe9"))):
            m.card(0.085, 0.085, (x, face - 0.0008, z), art(f"fridge note {n}", svg(100, 100, f'<rect width="100" height="100" fill="{back}"/>' + words(50, 58, 18, text, "#26303a", 400)), rough=0.9), (90, turn, 0))
            m.rod(0.009, 0.005, (x, face - 0.003, z + 0.034), plain(f"magnet {n}", ((0.6, 0.02, 0.012), (0.02, 0.12, 0.42))[n], 0.4), "y", bevel=0.001)
    elif v == 1:                                  # under the counter
        body(0.54, 0.56, 0.84, ((0.03, 0.835),), plain("fridge white", (0.7, 0.7, 0.68), 0.25, coat=0.4))
        m.box((0.56, 0.52, 0.022), (0, 0.02, 0.8405), plain("fridge top", (0.62, 0.61, 0.57), 0.4), 0.004)
    elif v == 2:                                  # round old one
        body(0.6, 0.64, 1.5, ((0.03, 1.1), (1.1, 1.49)), plain("fridge cream", (0.6, 0.53, 0.36), 0.18, coat=0.7), 0.055, 1)
        m.box((0.14, 0.004, 0.022), (0.17, -0.3245, 1.29), chrome(), 0.001)
    elif v == 3:                                  # steel, freezer on top
        body(0.66, 0.66, 1.7, ((0.03, 1.18), (1.18, 1.695)), plain("brushed steel", (0.5, 0.51, 0.52), 0.34, 1.0), 0.006)
    else:                                         # little cube
        body(0.45, 0.47, 0.51, ((0.025, 0.505),), plain("fridge black", (0.02, 0.02, 0.022), 0.3, coat=0.3), 0.01)


@model("Table", 5)
def table(m, v):
    if v == 0:                                    # square, wood on turned legs
        m.box((0.8, 0.8, 0.028), (0, 0, 0.722), oak(), 0.006)
        for s in (-1, 1):
            m.box((0.66, 0.02, 0.09), (0, s * 0.33, 0.632), oak(), 0.002)
            m.box((0.02, 0.64, 0.0895), (s * 0.33, 0, 0.632), oak(), 0.002)
            for t in (-1, 1):
                m.rod(0.021, 0.7215, (s * 0.335, t * 0.335, 0), oak(), top=0.029, bevel=0.003)
    elif v == 1:                                  # round top on one steel foot
        m.lathe([(0, 0), (0.39, 0), (0.4, 0.008), (0.4, 0.018), (0.39, 0.026), (0, 0.026)], (0, 0, 0.71), plain("table white", (0.68, 0.67, 0.63), 0.3), 64)
        m.rod(0.035, 0.68, (0, 0, 0.026), dark_steel())
        m.lathe([(0.22, 0), (0.225, 0.004), (0.215, 0.012), (0.05, 0.028), (0, 0.03)], (0, 0, 0), dark_steel(), 48)
        m.rod(0.11, 0.008, (0, 0, 0.7015), dark_steel())
    elif v == 2:                                  # folding camp table
        frame = plain("table tube", (0.42, 0.42, 0.41), 0.35, 0.9)
        m.box((1.0, 0.6, 0.022), (0, 0, 0.7), plain("table blue", (0.12, 0.2, 0.3), 0.4), 0.004)
        for s in (-1, 1):
            m.box((1.004, 0.008, 0.03), (0, s * 0.3, 0.697), frame, 0.001)
            m.box((0.008, 0.604, 0.0298), (s * 0.5, 0, 0.697), frame, 0.001)
            for t in (-1, 1):
                m.tube([(s * 0.42 - s * t * 0.0, t * 0.26, 0.7), (s * 0.45, t * 0.27, 0.0)], 0.011, frame, 12, smooth=False)
            m.tube([(s * 0.443, -0.267, 0.17), (s * 0.443, 0.267, 0.17)], 0.008, frame, 10, smooth=False)
    elif v == 3:                                  # long, planks on a steel frame
        for k in range(4):
            m.box((1.25, 0.172, 0.032), (0, (k - 1.5) * 0.175, 0.72), scan("rough_wood", 0.8, turn=True, tint=(1.0, 0.72, 0.48), value=1.2), 0.003)
        iron = paint("table iron", (0.03, 0.032, 0.036), 0.45, 0.7)
        for s in (-1, 1):
            for t in (-1, 1):
                m.box((0.04, 0.04, 0.7195), (s * 0.55, t * 0.29, 0), iron, 0.002)
            m.box((0.0395, 0.54, 0.04), (s * 0.55, 0, 0.679), iron, 0.002)
        m.box((1.06, 0.04, 0.0395), (0, 0, 0.679), iron, 0.002)
    else:                                         # half round, against a wall
        rim = [(-0.45, 0.0), *((0.45 * -math.cos(k * math.pi / 32), -0.42 * math.sin(k * math.pi / 32)) for k in range(1, 32)), (0.45, 0.0)]
        m.shape(rim, 0.026, (0, 0.2, 0.735), pine(), bevel=0.004)
        for x, y in ((-0.38, 0.16), (0.38, 0.16), (0, -0.15)):
            m.rod(0.016, 0.7225, (x, y, 0), pine(), top=0.022)
        m.box((0.78, 0.02, 0.07), (0, 0.175, 0.65), pine(), 0.002)


@model("Chair", 5)
def chair(m, v):
    if v == 0:                                    # wood with slats
        wood = oak()
        for s in (-1, 1):
            m.box((0.034, 0.034, 0.44), (s * 0.18, -0.18, 0), wood, 0.004)
            m.tube([(s * 0.18, 0.2, 0), (s * 0.18, 0.18, 0.45), (s * 0.175, 0.23, 0.88)], 0.0165, wood, 12)
            m.box((0.018, 0.34, 0.03), (s * 0.18, 0, 0.18), wood, 0.003)
            m.box((0.02, 0.34, 0.045), (s * 0.18, 0, 0.394), wood, 0.002)
            m.box((0.34, 0.02, 0.0445), (0, s * 0.18, 0.394), wood, 0.002)
        m.box((0.42, 0.41, 0.018), (0, -0.005, 0.44), wood, 0.006)
        for z in (0.56, 0.68, 0.8):
            m.box((0.33, 0.013, 0.055), (0, 0.18 + (z - 0.45) * 0.125, z), wood, 0.004, turn=(-7, 0, 0))
    elif v == 1:                                  # plastic shell on steel legs
        shell = plain("chair shell", (0.6, 0.15, 0.015), 0.35, bump=0.1)
        side = [(-0.21, 0.455), (-0.19, 0.44), (0.12, 0.425), (0.18, 0.45), (0.215, 0.6), (0.235, 0.8), (0.226, 0.806), (0.204, 0.605), (0.168, 0.462), (0.115, 0.436), (-0.185, 0.451), (-0.205, 0.464)]
        m.shape(side, 0.42, (0, 0, 0), shell, turn=(90, 0, 90), bevel=0.003)
        legs = steel()
        for s in (-1, 1):
            m.tube([(s * 0.21, -0.22, 0), (s * 0.17, -0.16, 0.4), (s * 0.17, -0.12, 0.432), (s * 0.17, 0.08, 0.418), (s * 0.17, 0.13, 0.39), (s * 0.21, 0.22, 0)], 0.0095, legs, 12)
            for y in (-0.22, 0.22):
                m.rod(0.0125, 0.02, (s * 0.21, y, 0), rubber())
        for y in (-0.14, 0.1):
            m.tube([(-0.17, y, 0.412), (0.17, y, 0.412)], 0.007, legs, 10, smooth=False)
    elif v == 2:                                  # folding metal
        colour = paint("chair grey", (0.27, 0.285, 0.29), 0.4, 0.8)
        for s in (-1, 1):
            m.tube([(s * 0.2, -0.22, 0.0), (s * 0.195, 0.05, 0.45), (s * 0.185, 0.2, 0.8)], 0.011, colour, 12, smooth=False)
            m.tube([(s * 0.175, 0.24, 0.0), (s * 0.175, -0.13, 0.43)], 0.0105, colour, 12, smooth=False)
            m.rod(0.006, 0.05, (s * 0.187, 0.0, 0.3), steel(), "x")
        m.box((0.34, 0.36, 0.014), (0, -0.03, 0.44), colour, 0.005)
        m.box((0.36, 0.012, 0.15), (0, 0.182, 0.65), colour, 0.005, turn=(-23, 0, 0))
        m.tube([(-0.175, 0.22, 0.03), (0.175, 0.22, 0.03)], 0.008, colour, 10, smooth=False)
    elif v == 3:                                  # padded, chrome
        vinyl = plain("chair vinyl", (0.36, 0.03, 0.02), 0.32, bump=0.25, grain=500)
        for s in (-1, 1):
            m.tube([(s * 0.2, -0.2, 0.0), (s * 0.19, -0.19, 0.42), (s * 0.19, -0.1, 0.44), (s * 0.19, 0.17, 0.44), (s * 0.19, 0.2, 0.5), (s * 0.18, 0.25, 0.84)], 0.011, chrome(), 14)
            m.tube([(s * 0.19, 0.12, 0.44), (s * 0.2, 0.22, 0.0)], 0.011, chrome(), 14, smooth=False)
        m.box((0.4, 0.4, 0.055), (0, -0.02, 0.445), vinyl, 0.022)
        m.box((0.35, 0.035, 0.24), (0, 0.205, 0.6), vinyl, 0.015, turn=(-8, 0, 0))
    else:                                         # painted, a little crooked
        colour = paint("chair blue", (0.12, 0.2, 0.3), 0.5, 1.1, **WOOD)
        m.lathe([(0, 0), (0.17, 0), (0.198, 0.008), (0.2, 0.02), (0.19, 0.03), (0, 0.024)], (0, 0, 0.43), colour, 48)
        for k in range(4):
            a = math.pi / 4 + k * math.pi / 2
            m.tube([(0.235 * math.cos(a), 0.235 * math.sin(a), 0), (0.14 * math.cos(a), 0.14 * math.sin(a), 0.436)], 0.0135, colour, 14, smooth=False)
        for k in range(5):
            a = math.radians(50 + 20 * k)
            m.tube([(0.17 * math.cos(a), 0.17 * math.sin(a), 0.45), (0.19 * math.cos(a), 0.17 * math.sin(a) + 0.055, 0.84)], 0.0075, colour, 10, smooth=False)
        m.tube([(0.19 * math.cos(math.radians(a)), 0.17 * math.sin(math.radians(a)) + 0.055, 0.845) for a in range(40, 141, 10)], 0.0145, colour, 12)


# ------------------------------------------------------------ small things
def plates(m, at, r, many, glaze=None):
    x, y, z = at
    for k in range(many):
        dx, dy = (m.rng.uniform(-0.002, 0.002) for _ in range(2))
        m.lathe([(0, 0), (r * 0.6, 0), (r * 0.66, 0.002), (r, 0.016), (r, 0.0185), (r * 0.65, 0.0055), (0, 0.004)], (x + dx, y + dy, z + 0.0005 + k * 0.0058), glaze or china(), 48)


def cup(m, at, r=0.038, tall=0.07, glaze=None):
    x, y, z = at
    glaze = glaze or china()
    m.lathe([(0, 0), (r * 0.7, 0), (r * 0.95, tall * 0.4), (r, tall), (r - 0.003, tall), (r * 0.9, tall * 0.4), (r * 0.62, 0.006), (0, 0.005)], (x, y, z), glaze, 36)
    m.tube([(x + r * 0.95, y, z + tall * 0.84), (x + r + 0.018, y, z + tall * 0.76), (x + r + 0.015, y, z + tall * 0.4), (x + r * 0.9, y, z + tall * 0.3)], 0.0035, glaze, 10)


def canister(m, at, r, tall, colour=None):
    x, y, z = at
    m.rod(r, tall, (x, y, z), colour or plain("canister", (0.13, 0.2, 0.12), 0.35), sides=40)
    m.rod(r + 0.0015, 0.018, (x, y, z + tall), steel(), sides=40)
    m.rod(0.009, 0.014, (x, y, z + tall + 0.0175), steel(), bevel=0.003)


@model("Kettle", 5, "bench")
def kettle(m, v):
    def base(r=0.082):
        m.lathe([(0, 0), (r, 0), (r + 0.002, 0.006), (r, 0.018), (r - 0.01, 0.022), (0, 0.022)], (0, 0, 0), black_plastic(), 48)
        m.tube([(0.0, r - 0.004, 0.01), (0.02, r + 0.04, 0.0045), (0.07, r + 0.07, 0.0045)], 0.0035, black_plastic(), 8)

    def grip(low, high, out, r, material, foot=None):
        m.tube([(r - 0.006, 0, high), (r + out * 0.6, 0, high + 0.012), (r + out, 0, high - 0.03), (r + out, 0, low + 0.045), (r + out * 0.6, 0, low + 0.01), (foot or r - 0.004, 0, low)], 0.0105, material, 14)

    def lip(z, r, material):
        m.shape([(-r - 0.03, 0.012), (-r + 0.02, -0.026), (-r + 0.02, 0.026)], 0.03, (0, 0, z), material, bevel=0.004)
    if v in (0, 1, 4):
        skin = (plain("brushed steel", (0.5, 0.51, 0.52), 0.3, 1.0), plain("kettle white", (0.7, 0.69, 0.65), 0.3), plain("kettle red", (0.4, 0.025, 0.018), 0.25, coat=0.5))[(0, 1, 9, 9, 2)[v]]
        base()
        r0, r1, tall = ((0.078, 0.058, 0.2), (0.076, 0.066, 0.21), (0.08, 0.05, 0.17))[(0, 1, 9, 9, 2)[v]]
        m.lathe([(r0 - 0.003, 0), (r0, 0.006), (r0 - (r0 - r1) * 0.4, tall * 0.5), (r1, tall), (r1 - 0.006, tall + 0.008), (0.02, tall + 0.017), (0, tall + 0.017)], (0, 0, 0.0225), skin, 48)
        m.rod(0.011, 0.014, (0, 0, tall + 0.038), black_plastic(), bevel=0.004)
        lip(tall + 0.005, r1, skin)
        grip(0.07, tall, 0.052, r1 + 0.008, black_plastic(), r0 - 0.008)
        m.box((0.01, 0.022, 0.014), (r0 + 0.002, 0, 0.034), plain("switch red", (0.6, 0.02, 0.012), 0.35), 0.003)
    elif v == 2:                                  # enamel, for the stove
        skin = plain("kettle enamel", (0.03, 0.09, 0.17), 0.16, coat=0.7)
        m.lathe([(0, 0), (0.09, 0), (0.1, 0.008), (0.102, 0.05), (0.088, 0.1), (0.05, 0.128), (0.046, 0.13), (0, 0.13)], (0, 0, 0), skin, 56)
        m.lathe([(0.046, 0), (0.048, 0.004), (0.02, 0.016), (0, 0.017)], (0, 0, 0.1302), skin, 40)
        m.rod(0.011, 0.018, (0, 0, 0.146), black_plastic(), bevel=0.004)
        m.tube([(-0.085, 0, 0.055), (-0.13, 0, 0.09), (-0.15, 0, 0.128)], 0.013, skin, 14)
        m.tube([(-0.075, 0, 0.11), (-0.07, 0, 0.18), (0.0, 0, 0.215), (0.07, 0, 0.18), (0.075, 0, 0.11)], 0.0045, steel(), 10)
        m.tube([(-0.035, 0, 0.21), (0, 0, 0.215), (0.035, 0, 0.21)], 0.0095, black_plastic(), 12)
    else:                                         # glass
        base(0.08)
        m.lathe([(0.072, 0), (0.074, 0.004), (0.074, 0.02), (0.072, 0.024)], (0, 0, 0.0225), steel(), 48)
        m.lathe([(0.072, 0.024), (0.076, 0.08), (0.062, 0.18), (0.0595, 0.18), (0.0735, 0.08), (0.0695, 0.0245)], (0, 0, 0.0225), glass("clear kettle"), 48, caps=False)
        m.lathe([(0, 0.0246), (0.069, 0.0246), (0.0725, 0.075), (0.07, 0.09), (0, 0.09)], (0, 0, 0.0225), glass("water", (0.9, 0.96, 1.0)), 48)
        m.lathe([(0.063, 0.1805), (0.063, 0.196), (0.03, 0.205), (0, 0.205)], (0, 0, 0.0225), black_plastic(), 48)
        grip(0.045, 0.2, 0.05, 0.066, black_plastic(), 0.074)


@model("Microwave", 3, "bench")
def microwave(m, v):
    w, d, h = ((0.48, 0.36, 0.28), (0.46, 0.33, 0.27), (0.52, 0.4, 0.3))[v]
    skin = (plain("fridge white", (0.7, 0.7, 0.68), 0.3), plain("fridge black", (0.02, 0.02, 0.022), 0.3), plain("brushed steel", (0.5, 0.51, 0.52), 0.34, 1.0))[v]
    for x in (-1, 1):
        for y in (-1, 1):
            m.rod(0.013, 0.0125, (x * (w / 2 - 0.04), y * (d / 2 - 0.05), 0), rubber())
    m.box((w, d - 0.03, h - 0.012), (0, 0.015, 0.012), skin, 0.006)
    m.box((w * 0.74, 0.03, h - 0.018), (-w * 0.128, -d / 2 + 0.0145, 0.015), skin, 0.005)
    m.box((w * 0.54, 0.003, h * 0.6), (-w * 0.15, -d / 2 - 0.001, h * 0.2), plain("screen glass", (0.01, 0.01, 0.012), 0.08, coat=0.5), 0.001)
    m.box((w * 0.25, 0.029, h - 0.018), (w * 0.372, -d / 2 + 0.0145, 0.015), black_plastic(), 0.004)
    x, face = w * 0.372, -d / 2 - 0.0002
    if v == 0:                                    # two knobs
        for z in (h * 0.36, h * 0.7):
            m.rod(0.022, 0.018, (x, face - 0.0085, z), white_plastic(), "y", bevel=0.003)
            m.box((0.004, 0.002, 0.02), (x, face - 0.0183, z), black_plastic(), 0)
        m.box((0.014, 0.024, h * 0.62), (w * 0.205, face - 0.0115, h * 0.2), white_plastic(), 0.005)
    else:                                         # buttons and a lit clock
        m.card(w * 0.2, 0.028, (x, face - 0.0006, h * 0.83), art("oven clock", svg(100, 28, '<rect width="100" height="28" fill="#04100c"/>' + words(50, 23, 24, "12:48", "#3dffb0")), rough=0.2, glow=1.6))
        for i in range(3):
            for j in range(4):
                m.box((0.02, 0.003, 0.014), (x + (i - 1) * 0.029, face - 0.001, h * 0.24 + j * 0.028), plain("button grey", (0.3, 0.3, 0.31), 0.45), 0.001)
        m.box((0.075, 0.003, 0.022), (x, face - 0.001, h * 0.09), plain("button grey", (0.3, 0.3, 0.31), 0.45), 0.001)


@model("Dishes", 8, "bench")
def dishes(m, v):
    if v == 0:
        plates(m, (0, 0, 0), 0.125, 7)
    elif v == 1:                                  # an eaten meal
        plates(m, (0, 0, 0), 0.13, 1)
        crumb = plain("crumb", (0.42, 0.24, 0.09), 0.9)
        for _ in range(14):
            a, r = m.rng.uniform(0, 6.28), m.rng.uniform(0.005, 0.07)
            m.box((0.004, 0.003, 0.0025), (r * math.cos(a), r * math.sin(a), 0.0046), crumb, 0.0008, turn=(0, 0, math.degrees(a)))
        for x, turn, kind in ((-0.02, 38, 0), (0.02, 52, 1)):
            m.place = Matrix.Translation((x, 0, 0.0195)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Rotation(math.radians(0.5), 4, "X")
            cutlery(m, kind)
        m.place = Matrix.Identity(4)
    elif v == 2:                                  # bowls in one another
        blue = plain("mug blue", (0.02, 0.07, 0.16), 0.2, coat=0.6)
        for k in range(4):
            m.lathe([(0, 0), (0.035, 0), (0.037, 0.006), (0.062, 0.035), (0.075, 0.062), (0.072, 0.062), (0.058, 0.036), (0.032, 0.01), (0, 0.009)], (0, 0, k * 0.0125), blue if k % 2 else china(), 48)
    elif v == 3:                                  # drying rack with plates in it
        wire, w, d = chrome(), 0.4, 0.3
        for z, r in ((0.012, 0.003), (0.1, 0.0035)):
            m.tube([(-w / 2, -d / 2, z), (w / 2, -d / 2, z), (w / 2, d / 2, z), (-w / 2, d / 2, z), (-w / 2, -d / 2, z)], r, wire, 8, smooth=False)
        for k in range(12):
            x = -w / 2 + 0.018 + k * (w - 0.036) / 11
            m.tube([(x, -d / 2, 0.1), (x, -d / 2, 0.0145), (x, d / 2, 0.0145), (x, d / 2, 0.1)], 0.0019, wire, 6, smooth=False)
            if k < 9:
                m.tube([(x, 0.02, 0.0145), (x, 0.02, 0.09), (x, 0.09, 0.09), (x, 0.09, 0.0145)], 0.0019, wire, 6, smooth=False)
        for x in (-1, 1):
            for y in (-1, 1):
                m.rod(0.006, 0.0095, (x * w / 2, y * d / 2, 0), rubber())
        for k in (0, 1, 2, 4, 5):
            x = -w / 2 + 0.036 + k * 0.0331
            m.lathe([(0, 0), (0.066, 0), (0.108, 0.014), (0.108, 0.0165), (0.066, 0.004), (0, 0.003)], (x - 0.004, 0.02, 0.125), china(), 48, turn=(0, 82, 0))
        cup(m, (0.14, -0.08, 0.0166))
    elif v == 4:                                  # tumblers
        for x, y, tall in ((-0.045, 0.0, 0.11), (0.04, 0.03, 0.11), (0.01, -0.055, 0.09)):
            m.lathe([(0, 0), (0.028, 0), (0.0335, tall), (0.0315, tall), (0.0265, 0.008), (0, 0.007)], (x, y, 0), glass("tumbler"), 40)
    elif v == 5:                                  # a pot with its lid
        m.lathe([(0, 0), (0.098, 0), (0.105, 0.006), (0.105, 0.12), (0.108, 0.124), (0.1025, 0.124), (0.1025, 0.008), (0, 0.006)], (0, 0, 0), plain("brushed steel", (0.5, 0.51, 0.52), 0.3, 1.0), 56)
        m.lathe([(0.1065, 0), (0.107, 0.003), (0.06, 0.018), (0, 0.022)], (0, 0, 0.1242), steel(), 56)
        m.rod(0.015, 0.022, (0, 0, 0.1445), black_plastic(), bevel=0.005)
        for s in (-1, 1):
            m.tube([(s * 0.1, -0.032, 0.098), (s * 0.142, -0.026, 0.103), (s * 0.142, 0.026, 0.103), (s * 0.1, 0.032, 0.098)], 0.006, black_plastic(), 10)
    elif v == 6:                                  # frying pan
        iron = plain("pan iron", (0.025, 0.025, 0.027), 0.4, 0.3)
        m.lathe([(0, 0), (0.105, 0), (0.112, 0.004), (0.135, 0.042), (0.132, 0.043), (0.108, 0.007), (0, 0.004)], (0, 0, 0), iron, 56)
        m.tube([(0.126, 0, 0.032), (0.17, 0, 0.045), (0.3, 0, 0.06)], 0.0095, black_plastic(), 12)
    else:                                         # a mess of cups and a plate
        plates(m, (0, 0, 0), 0.11, 2)
        cup(m, (0.0, 0.01, 0.0104), glaze=plain("mug green", (0.09, 0.17, 0.09), 0.25, coat=0.5))
        cup(m, (0.165, 0.03, 0))
        cup(m, (0.14, -0.075, 0), glaze=plain("mug blue", (0.02, 0.07, 0.16), 0.2, coat=0.6))


def cutlery(m, kind):
    """Lying along y from its middle. 0 fork, 1 knife, 2 spoon."""
    shine = steel()
    m.box((0.009, 0.11, 0.0025), (0, -0.04, 0), shine, 0.001)
    if kind == 0:
        m.box((0.02, 0.025, 0.0022), (0, 0.026, 0.0002), shine, 0.0008)
        for k in range(4):
            m.box((0.003, 0.045, 0.002), (-0.0085 + k * 0.00567, 0.058, 0.0003), shine, 0.0005)
    elif kind == 1:
        m.shape([(-0.007, 0.01), (0.009, 0.01), (0.009, 0.095), (0.002, 0.115), (-0.007, 0.11)], 0.0016, (0, 0, 0.00125), shine, bevel=0.0003)
    else:
        m.lathe([(0, 0), (0.012, 0.001), (0.018, 0.004), (0.017, 0.0045), (0, 0.0018)], (0, 0.03, 0), shine, 24)


@model("Kitchen item", 10, "bench")
def item(m, v):
    if v == 0:                                    # washing-up liquid
        m.lathe([(0, 0), (0.03, 0), (0.033, 0.004), (0.034, 0.12), (0.026, 0.155), (0.012, 0.17), (0.012, 0.176), (0, 0.176)], (0, 0, 0), glass("green soap", (0.12, 0.55, 0.16)), 40)
        m.rod(0.0135, 0.022, (0, 0, 0.1765), white_plastic(), top=0.01)
        m.label(0.0343, 0.06, 0.07, (0, 0, 0.065), art("soap label", svg(100, 116, '<rect width="100" height="116" fill="#f1efe6"/><circle cx="50" cy="42" r="27" fill="#2e9b45"/>' + words(50, 48, 17, "LIMA", "#fff") + words(50, 92, 12, "WASHING UP", "#1d4f2a")), rough=0.35))
    elif v == 1:                                  # chopping board and knife
        m.box((0.34, 0.23, 0.018), (0, 0, 0), scan("kitchen_wood", 0.7, value=1.4, turn=True), 0.006)
        m.shape([(-0.09, -0.018), (0.07, -0.018), (0.105, 0.0), (0.09, 0.012), (-0.09, 0.014)], 0.002, (0.02, 0.0, 0.0195), steel(), turn=(0, 0, 24), bevel=0.0004)
        m.box((0.11, 0.022, 0.014), (-0.118, -0.062, 0.0185), black_plastic(), 0.005, turn=(0, 0, 24))
    elif v == 2:                                  # toaster
        skin = plain("toaster", (0.5, 0.51, 0.52), 0.25, 1.0)
        m.box((0.28, 0.17, 0.18), (0, 0, 0.012), skin, 0.028)
        m.box((0.285, 0.175, 0.02), (0, 0, 0), black_plastic(), 0.006)
        for y in (-0.034, 0.034):
            m.box((0.2, 0.03, 0.0015), (0, y, 0.191), plain(*DARK), 0)
        m.box((0.012, 0.035, 0.014), (0.146, 0, 0.12), black_plastic(), 0.004)
        m.rod(0.013, 0.012, (0.143, 0, 0.055), black_plastic(), "x", bevel=0.002)
    elif v == 3:                                  # kitchen roll on its stand
        m.rod(0.07, 0.012, (0, 0, 0), oak(), sides=48)
        m.rod(0.007, 0.3, (0, 0, 0.0115), oak())
        m.rod(0.012, 0.012, (0, 0, 0.308), oak(), bevel=0.005)
        m.lathe([(0.02, 0), (0.056, 0), (0.0575, 0.002), (0.0575, 0.238), (0.056, 0.24), (0.02, 0.24), (0.02, 0)], (0, 0, 0.0125), plain("paper towel", (0.76, 0.75, 0.72), 0.95, bump=0.8, grain=500), 48, caps=False)
    elif v == 4:                                  # bread bin
        skin = paint("bread bin", (0.55, 0.5, 0.36), 0.35, 0.6)
        side = [(-0.12, 0), (0.12, 0), (0.12, 0.19), (0.02, 0.19), (-0.05, 0.172), (-0.1, 0.125), (-0.12, 0.06)]
        m.shape(side, 0.38, (0, 0, 0), skin, turn=(90, 0, 90), bevel=0.004)
        m.box((0.09, 0.016, 0.014), (0, -0.122, 0.07), oak(), 0.004)
        m.card(0.16, 0.045, (0, -0.1118, 0.0936), art("bread print", svg(160, 45, '<rect width="160" height="45" fill="#d8caa2"/>' + words(80, 34, 32, "BREAD", "#4a3420")), rough=0.5), (73, 0, 0))
    elif v == 5:                                  # box of flakes
        m.box((0.19, 0.06, 0.28), (0, 0, 0), plain("flakes box", (0.62, 0.36, 0.02), 0.5), 0.001)
        m.card(0.186, 0.276, (0, -0.0306, 0.14), art("flakes print", svg(190, 282, '<rect width="190" height="282" fill="#e2a52c"/><ellipse cx="95" cy="190" rx="72" ry="42" fill="#f6f1e2"/>'
               + "".join(f'<circle cx="{50 + (k * 61) % 97}" cy="{172 + (k * 17) % 37}" r="9" fill="#b8641c"/>' for k in range(16)) + words(95, 62, 40, "MORNING", "#7c2417") + words(95, 100, 34, "FLAKES", "#7c2417") + words(95, 262, 15, "500 g", "#4a2a14", 400)), rough=0.4))
    elif v == 6:                                  # three canisters
        for k, (r, tall) in enumerate(((0.05, 0.16), (0.045, 0.13), (0.04, 0.1))):
            canister(m, (-0.11 + k * 0.105, 0, 0), r, tall)
    elif v == 7:                                  # wooden spoons in a jar
        m.lathe([(0, 0), (0.048, 0), (0.054, 0.01), (0.054, 0.13), (0.05, 0.134), (0.049, 0.13), (0.049, 0.01), (0, 0.008)], (0, 0, 0), china(), 44)
        for k, (a, long, material) in enumerate(((0.3, 0.27, pine()), (1.9, 0.29, oak()), (3.3, 0.25, black_plastic()), (4.8, 0.28, pine()), (5.7, 0.24, steel()))):
            c, s = math.cos(a), math.sin(a)
            foot, top = (-0.026 * c, -0.026 * s, 0.012), (0.07 * c, 0.07 * s, long)
            m.tube([foot, top], 0.005, material, 10, smooth=False)
            m.place = Matrix.Translation(top) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(math.radians(20), 4, "Y") @ Matrix.Diagonal((0.35, 1, 1.5, 1))
            m.lathe([(0, -0.022), (0.012, -0.018), (0.021, 0), (0.014, 0.017), (0, 0.022)], (0, 0, 0.012), material, 24)
            m.place = Matrix.Identity(4)
    elif v == 8:                                  # dishcloth, folded
        fold = cloth((0.12, 0.26, 0.44))
        for k in range(4):
            m.box((0.2 - 0.004 * k, 0.14 - 0.003 * k, 0.0052), (m.rng.uniform(-0.002, 0.002), 0, k * 0.0048), fold, 0.0022, turn=(0, 0, m.rng.uniform(-1.5, 1.5)))
    else:                                         # fruit bowl
        m.lathe([(0, 0), (0.05, 0), (0.055, 0.006), (0.11, 0.04), (0.135, 0.075), (0.131, 0.076), (0.105, 0.044), (0.05, 0.012), (0, 0.01)], (0, 0, 0), oak(), 56)
        for k, (x, y, z, r, colour) in enumerate(((-0.045, 0.02, 0.053, 0.037, (0.42, 0.03, 0.015)), (0.04, 0.035, 0.054, 0.037, (0.3, 0.36, 0.04)), (0.01, -0.045, 0.052, 0.036, (0.72, 0.24, 0.01)), (0.0, 0.01, 0.106, 0.036, (0.42, 0.03, 0.015)))):
            m.lathe([(0, -r * 0.84), (r * 0.5, -r * 0.88), (r * 0.9, -r * 0.4), (r, 0.05 * r), (r * 0.8, r * 0.66), (r * 0.35, r * 0.88), (0, r * 0.72)], (x, y, z), plain(f"fruit {k}", colour, 0.35), 32, turn=(k * 23, k * 31, 0))
            m.rod(0.0018, 0.018, (x, y, z + r * 0.72), plain("stalk", (0.09, 0.05, 0.02), 0.8), sides=8)


def drape(m, x, wide, top, tall, y, material, folds=4, deep=0.012, thick=0.005):
    """Cloth hanging down, in upright folds. y: its middle."""
    many = folds * 8
    line = [(wide * (k / many - 0.5), deep * math.sin(k * 2 * math.pi / 8) * (0.6 + 0.4 * math.sin(k * 0.7))) for k in range(many + 1)]
    m.shape([(a, b - thick / 2) for a, b in line] + [(a, b + thick / 2) for a, b in reversed(line)], tall, (x, y, top - tall / 2), material, bevel=0.0015)


@model("Towel", 5, "wall")
def towel(m, v):
    """Its origin is at the height of what it hangs on."""
    if v == 0:                                    # on a hook
        m.rod(0.018, 0.006, (0, -0.0035, 0), steel(), "y")
        m.tube([(0, -0.004, 0), (0, -0.04, -0.012), (0, -0.05, 0.012)], 0.0045, steel(), 10)
        blue, low = cloth((0.06, 0.16, 0.34)), 0.0
        for wide, tall, deep in ((0.05, 0.05, 0.007), (0.085, 0.07, 0.01), (0.115, 0.14, 0.014), (0.14, 0.24, 0.018)):      # gathered at the top
            drape(m, 0, wide, 0.004 - low, tall + 0.004, -0.052, blue, 4, deep)
            low += tall
    elif v == 1:                                  # over a rail
        for s in (-1, 1):
            m.rod(0.02, 0.008, (s * 0.27, -0.0045, 0), chrome(), "y")
            m.rod(0.007, 0.07, (s * 0.27, -0.0385, 0), chrome(), "y")
        m.rod(0.008, 0.58, (0, -0.07, 0), chrome(), "x")
        stuff = cloth()
        m.box((0.36, 0.006, 0.52), (0.02, -0.084, -0.518), stuff, 0.0025)
        m.box((0.36, 0.006, 0.4), (0.02, -0.056, -0.398), stuff, 0.0025)
        m.tube([(-0.16, -0.07, 0.0), (0.2, -0.07, 0.0)], 0.0168, stuff, 20, smooth=False)
    elif v == 2:                                  # through a ring
        m.rod(0.024, 0.01, (0, -0.0055, 0), chrome(), "y")
        m.rod(0.007, 0.035, (0, -0.0225, 0), chrome(), "y")
        m.tube([(0.075 * math.sin(k * math.pi / 16), -0.034, -0.075 + 0.075 * math.cos(k * math.pi / 16)) for k in range(33)], 0.0045, chrome(), 10, smooth=False)
        drape(m, 0, 0.17, -0.135, 0.42, -0.034, cloth((0.2, 0.36, 0.16)), 3, 0.014)
    elif v == 3:                                  # tea towel, checked, on a nail
        m.rod(0.003, 0.04, (0, -0.018, 0), dark_steel(), "y")
        drape(m, 0, 0.2, 0.006, 0.48, -0.026, scan("fabric_pattern_05", 0.5, family="cloth"), 3, 0.013)
    else:                                         # a board with pegs and two of them
        m.box((0.5, 0.018, 0.08), (0, -0.0095, -0.03), oak(), 0.004)
        for k in range(4):
            m.rod(0.0085, 0.055, (-0.18 + k * 0.12, -0.044, 0.01), oak(), "y", bevel=0.003)
        drape(m, -0.18, 0.16, 0.012, 0.55, -0.046, cloth((0.42, 0.05, 0.03)), 3, 0.014)
        drape(m, 0.06, 0.13, 0.012, 0.4, -0.046, cloth((0.68, 0.66, 0.6)), 2, 0.013)
