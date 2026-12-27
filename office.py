"""What stands, hangs and lies in an office, and the doors between rooms."""

import math

from mathutils import Matrix

from bench_items import svg, words
from kit import (art, black_plastic, dark_steel, glass, model, oak, paint, pine, plain, rubber, scan, steel, white_plastic)
from kitchen import WOOD, drawers

LEAF = (0.866, 2.058, 0.04)                       # of a door between rooms: it hangs in an "Opening"


# ------------------------------------------------------------ doors
@model("Door leaf", 7, "wall")
def leaf(m, v, hand=1):
    """A door without its frame. Its origin is the hinge, at the bottom, level with the wall
    it opens from; it reaches to the right (hand 1) or the left (-1) and is 4 cm thick to the
    back. Turning it about its origin opens it."""
    w, h, t = LEAF
    y, low, mid = t / 2, 0.012, hand * w / 2
    shine = steel()

    def handles(z=1.02, metal=None):
        for s, face in ((-1, 0.0), (1, t)):
            x, metal = hand * (w - 0.06), metal or shine
            m.box((0.042, 0.005, 0.19), (x, face + s * 0.0027, z - 0.11), metal, 0.002)
            m.rod(0.009, 0.045, (x, face + s * 0.0275, z), metal, "y")
            m.tube([(x, face + s * 0.048, z), (x - hand * 0.03, face + s * 0.051, z), (x - hand * 0.115, face + s * 0.048, z)], 0.0085, metal, 12)

    def hinges():
        for z in (0.2, 1.0, 1.8):
            m.rod(0.0065, 0.09, (hand * 0.002, -0.0072, low + z), shine)
    if v == 0:                                    # white, four sunk panels
        skin = paint("door white", (0.64, 0.63, 0.59), 0.4, 0.4, **WOOD)
        m.box((w - 0.002, t - 0.018, h - 0.002), (mid, y, low + 0.001), skin, 0)
        for x in (0.055, w / 2, w - 0.055):
            m.box((0.11, t, h), (hand * x, y, low), skin, 0.003)
        for a, b in ((0.0, 0.2), (0.88, 0.17), (h - 0.12, 0.12)):
            for x in (0.11 + (w / 2 - 0.165) / 2, w - 0.11 - (w / 2 - 0.165) / 2):
                m.box((w / 2 - 0.1655, t - 0.0008, b), (hand * x, y, low + a), skin, 0.002)
        handles()
    elif v == 1:                                  # flat veneer
        m.box((w, t, h), (mid, y, low), scan("kitchen_wood", 0.7, value=1.3, turn=True), 0.002)
        handles()
    elif v == 2:                                  # frosted glass in the top half
        skin = paint("door green", (0.05, 0.11, 0.085), 0.4, 0.5, **WOOD)
        m.panel(w, h, t, skin, [(-w / 2 + 0.12, 1.0, w - 0.24, 0.9)], at=(mid, y, low))
        m.box((w - 0.236, 0.006, 0.904), (mid, y, low + 0.998), glass("frosted glass", (0.95, 0.98, 0.97), rough=0.35), 0)
        for face in (-0.0035, t + 0.0035):
            m.box((w - 0.24, 0.0072, 0.66), (mid, face, low + 0.17), skin, 0.003)
        handles(metal=plain("brass", (0.62, 0.42, 0.16), 0.3, 1.0))
    elif v == 3:                                  # grey steel with a kick plate
        skin = paint("door grey", (0.21, 0.225, 0.22), 0.4, 0.55)
        m.box((w, t, h), (mid, y, low), skin, 0.002)
        for face in (-0.0008, t + 0.0008):
            m.box((w - 0.06, 0.0016, 0.24), (mid, face, low + 0.03), shine, 0)
        handles()
    elif v == 4:                                  # planks with ledges
        wood = scan("rough_wood", 0.8, turn=True)
        for k in range(6):
            m.box((w / 6 - 0.003, 0.026, h), (hand * (k + 0.5) * w / 6, 0.0265, low), wood, 0.003)
        for z in (0.22, 1.0, 1.72):
            m.box((w - 0.03, 0.013, 0.12), (mid, 0.0072, low + z), wood, 0.003)
        handles(metal=dark_steel())
    elif v == 5:                                  # flat white with a sign and slots at the bottom
        skin = paint("door cream", (0.55, 0.5, 0.36), 0.4, 0.4, **WOOD)
        m.panel(w, h, t, skin, [(-0.24, 0.12, 0.48, 0.2)], at=(mid, y, low))
        for k in range(7):
            m.box((0.484, 0.006, 0.034), (mid, y, low + 0.117 + k * 0.029), skin, 0, turn=(38, 0, 0))
        m.card(0.13, 0.13, (mid, -0.0012, low + 1.55), art("wc sign", svg(130, 130, '<rect width="130" height="130" rx="12" fill="#1b3f66"/>' + words(65, 84, 54, "WC", "#f2f0e8")), rough=0.35))
        handles()
    else:                                         # hollow door someone put a boot through
        skin = plain("door veneer", (0.36, 0.24, 0.13), 0.45)
        m.box((w, t, h), (mid, y, low), skin, 0.002)
        x, z = mid + hand * 0.12, low + 0.42
        hole = [(0.07 * (1 + 0.35 * math.sin(5 * a) + 0.2 * math.sin(9 * a + 1)) * math.cos(a), 0.085 * (1 + 0.3 * math.sin(4 * a + 2)) * math.sin(a)) for a in (k * math.pi / 16 for k in range(32))]
        m.shape([(1.12 * a, 1.12 * b) for a, b in hole], 0.0012, (x, -0.0004, z), plain("splinter", (0.5, 0.38, 0.22), 0.9), (90, 0, 0), 0)
        m.shape(hole, 0.0012, (x, -0.0012, z), plain("dark hole", (0.008, 0.008, 0.008), 0.9), (90, 0, 0), 0)
        handles()
    hinges()


# ------------------------------------------------------------ furniture
@model("Desk", 5)
def desk(m, v):
    if v == 0:                                    # white top, drawers on one side
        w, d, h = 1.4, 0.7, 0.74
        skin, grey = plain("desk white", (0.66, 0.65, 0.61), 0.35), plain("desk grey", (0.2, 0.205, 0.21), 0.4)
        m.box((w, d, 0.026), (0, 0, h - 0.026), skin, 0.003)
        m.box((0.026, d - 0.04, h - 0.027), (-w / 2 + 0.03, 0, 0), skin, 0.002)
        drawers(m, w / 2 - 0.23, 0.42, d - 0.08, 0.03, h - 0.0575, 3, skin, grey, knob=False)
        m.box((0.38, d - 0.14, 0.03), (w / 2 - 0.23, 0, 0), grey, 0)
        m.box((w - 0.5, 0.018, 0.34), (-0.2, d / 2 - 0.09, h - 0.367), skin, 0.001)
        m.rod(0.03, 0.003, (-0.35, d / 2 - 0.08, h), black_plastic(), bevel=0.001)
    elif v == 1:                                  # steel frame, computer under it
        w, d, h = 1.6, 0.75, 0.74
        frame = paint("desk frame", (0.03, 0.032, 0.036), 0.4, 0.5)
        m.box((w, d, 0.03), (0, 0, h - 0.03), oak(), 0.004)
        for s in (-1, 1):
            for t in (-1, 1):
                m.box((0.05, 0.05, h - 0.031), (s * (w / 2 - 0.06), t * (d / 2 - 0.06), 0), frame, 0.003)
            m.box((0.0495, d - 0.17, 0.05), (s * (w / 2 - 0.06), 0, h - 0.0815), frame, 0.002)
        m.box((w - 0.17, 0.05, 0.0495), (0, d / 2 - 0.06, h - 0.0815), frame, 0.002)
        x = w / 2 - 0.27                          # the computer
        m.box((0.2, 0.44, 0.42), (x, 0.07, 0.012), black_plastic(), 0.006)
        for s in (-1, 1):
            m.box((0.03, 0.4, 0.013), (x + s * 0.07, 0.07, 0), rubber(), 0.001)
        m.rod(0.009, 0.004, (x, -0.152, 0.39), plain("led blue", (0.1, 0.4, 1.0), 0.3, glow=2.0), "y")
        for k in range(9):
            m.box((0.15, 0.003, 0.006), (x, -0.1512, 0.08 + k * 0.016), dark_steel(), 0)
        m.tube([(x, 0.29, 0.3), (x - 0.03, 0.34, 0.35), (x - 0.03, 0.352, 0.6), (x - 0.06, 0.355, h - 0.01)], 0.0045, black_plastic(), 8)
    elif v == 2:                                  # old wooden one with drawers on both sides
        w, d, h = 1.5, 0.75, 0.76
        wood = scan("dark_wood", 1.3, value=1.2)
        m.box((w, d, 0.034), (0, 0, h - 0.034), wood, 0.007)
        m.box((w - 0.24, d - 0.22, 0.003), (0, 0, h - 0.001), plain("desk leather", (0.05, 0.11, 0.085), 0.45, bump=0.3, grain=400), 0.001)
        for s in (-1, 1):
            drawers(m, s * (w / 2 - 0.24), 0.4, d - 0.08, 0.07, h - 0.1045, 3, wood, wood, pulled=1 if s > 0 else None)
            m.box((0.37, d - 0.12, 0.0695), (s * (w / 2 - 0.24), 0, 0), wood, 0.002)
        m.box((w - 0.9, 0.018, 0.4), (0, d / 2 - 0.06, h - 0.435), wood, 0.001)
        m.box((w - 0.89, 0.018, 0.08), (0, -d / 2 + 0.05, h - 0.1145), wood, 0.002)
    elif v == 3:                                  # board on trestles
        w, d, h = 1.2, 0.62, 0.73
        m.box((w, d, 0.024), (0, 0, h - 0.024), scan("plywood", 0.7, value=1.7), 0.002)
        for s in (-1, 1):
            x = s * (w / 2 - 0.18)
            m.box((0.045, d - 0.06, 0.05), (x, 0, h - 0.0745), pine(), 0.003)
            for t in (-1, 1):
                for u in (-1, 1):
                    m.tube([(x + u * 0.018, t * 0.24, h - 0.05), (x + u * 0.11, t * 0.27, 0.0)], 0.0165, pine(), 8, smooth=False)
                m.tube([(x - 0.08, t * 0.262, 0.2), (x + 0.08, t * 0.262, 0.2)], 0.011, pine(), 8, smooth=False)
    else:                                         # small, a shelf above it
        w, d, h = 1.1, 0.6, 0.74
        skin, frame = scan("kitchen_wood", 0.7, value=1.4, turn=True), plain("desk white", (0.66, 0.65, 0.61), 0.35)
        m.box((w, d, 0.025), (0, 0, h - 0.025), skin, 0.003)
        for s in (-1, 1):
            m.box((0.022, d - 0.02, h - 0.026), (s * (w / 2 - 0.03), 0, 0), frame, 0.002)
            m.box((0.022, 0.24, 0.36), (s * (w / 2 - 0.03), d / 2 - 0.13, h + 0.0005), frame, 0.002)
        m.box((w - 0.04, 0.24, 0.022), (0, d / 2 - 0.13, h + 0.361), skin, 0.003)
        m.box((w - 0.083, 0.016, 0.3), (0, d / 2 - 0.05, h - 0.33), frame, 0.001)


def star(m, wheels=5, r=0.29):
    """The foot of an office chair."""
    for k in range(wheels):
        a = k * 2 * math.pi / wheels + 0.3
        c, s = math.cos(a), math.sin(a)
        m.tube([(0.02 * c, 0.02 * s, 0.1), (0.15 * c, 0.15 * s, 0.09), (r * c, r * s, 0.068)], 0.0165, black_plastic(), 12)
        for side in (-1, 1):
            m.rod(0.027, 0.017, (r * c - side * 0.013 * s, r * s + side * 0.013 * c, 0.027), black_plastic(), turn=(90, 0, math.degrees(a)), bevel=0.004)
    m.rod(0.032, 0.2, (0, 0, 0.085), black_plastic(), bevel=0.004)
    m.rod(0.016, 0.16, (0, 0, 0.26), chrome_())


def chrome_(): return plain("chrome", (0.72, 0.73, 0.75), 0.12, 1.0)


@model("Office chair", 5)
def office_chair(m, v):
    """You sit in it looking to -y."""
    cloth = (scan("denim_fabric", 0.4, saturation=0.1, value=0.3, family="cloth"), black_plastic(), plain("chair leather", (0.03, 0.024, 0.02), 0.32, bump=0.3, grain=350),
             scan("denim_fabric", 0.4, tint=(0.4, 0.7, 0.35), saturation=0.2, family="cloth"), plain("chair vinyl", (0.36, 0.03, 0.02), 0.32, bump=0.25, grain=500))[v]
    if v < 4:
        star(m)
        m.box((0.22, 0.24, 0.022), (0, 0.0, 0.405), black_plastic(), 0.004)
        m.box((0.48, 0.46, 0.075 if v != 2 else 0.1), (0, -0.01, 0.427), cloth, 0.03)
        m.tube([(0, 0.1, 0.415), (0, 0.26, 0.42), (0, 0.292, 0.5), (0, 0.285, 0.72)], 0.0145, black_plastic(), 12)
    if v == 0:
        m.box((0.42, 0.06, 0.38), (0, 0.247, 0.6), cloth, 0.026, turn=(-6, 0, 0))
    elif v == 1:                                  # net in a frame, with arms
        m.box((0.45, 0.006, 0.52), (0, 0.262, 0.58), plain("chair net", (0.05, 0.052, 0.056), 0.8, bump=1.0, grain=900), 0, turn=(-9, 0, 0))
        m.tube([(0.23 * a, 0.262 + 0.042 * b, 0.84 + 0.267 * b) for a, b in ((-1, -0.9), (-1, 0.8), (-0.85, 1), (0.85, 1), (1, 0.8), (1, -0.9), (0.85, -1), (-0.85, -1), (-1, -0.9))], 0.0115, black_plastic(), 12, 5)
    elif v == 2:                                  # big leather one
        m.box((0.5, 0.11, 0.66), (0, 0.255, 0.55), cloth, 0.045, turn=(-8, 0, 0))
        m.box((0.3, 0.05, 0.14), (0, 0.235, 1.04), cloth, 0.024, turn=(-8, 0, 0))
        for k in range(3):
            m.box((0.44, 0.02, 0.15), (0, 0.176 + k * 0.024, 0.58 + k * 0.17), cloth, 0.0095, turn=(-8, 0, 0))
    elif v == 3:
        m.box((0.36, 0.05, 0.24), (0, 0.255, 0.66), cloth, 0.023, turn=(-5, 0, 0))
    else:                                         # for visitors: a bent tube, padded
        for s in (-1, 1):
            m.tube([(s * 0.24, 0.24, 0.012), (s * 0.24, -0.2, 0.012), (s * 0.24, -0.25, 0.06), (s * 0.24, -0.23, 0.42), (s * 0.24, -0.17, 0.455), (s * 0.24, 0.16, 0.45), (s * 0.24, 0.21, 0.5), (s * 0.23, 0.27, 0.86)], 0.0115, chrome_(), 14)
        m.tube([(-0.24, 0.24, 0.012), (0.24, 0.24, 0.012)], 0.0115, chrome_(), 14, smooth=False)
        m.box((0.46, 0.42, 0.06), (0, -0.01, 0.455), cloth, 0.024)
        m.box((0.45, 0.045, 0.3), (0, 0.222, 0.6), cloth, 0.02, turn=(-9, 0, 0))
    if v in (1, 2):
        for s in (-1, 1):
            m.tube([(s * 0.2, 0.02, 0.418), (s * 0.29, 0.02, 0.43), (s * 0.3, 0.02, 0.5), (s * 0.3, 0.02, 0.66)], 0.0125, black_plastic(), 12)
            m.box((0.07, 0.28, 0.032), (s * 0.3, 0.0, 0.656), black_plastic(), 0.012)


@model("Bookcase", 4)
def bookcase(m, v):
    """Two of them have folders in them already; there is room left on all."""
    w, d, h = ((0.8, 0.3, 1.85), (0.9, 0.34, 1.2), (0.6, 0.28, 1.5), (1.0, 0.32, 0.78))[v]
    skin = (plain("shelf white", (0.66, 0.65, 0.61), 0.4), oak(), scan("dark_wood", 1.3, value=1.2), pine())[v]
    boards = (5, 3, 4, 2)[v]
    for s in (-1, 1):
        m.box((0.02, d, h), (s * (w / 2 - 0.01), 0, 0), skin, 0.002)
    m.box((w - 0.041, 0.006, h - 0.06), (0, d / 2 - 0.0045, 0.05), skin, 0)
    levels = [0.05 + k * (h - 0.075) / boards for k in range(boards + 1)]
    for z in levels:
        m.box((w - 0.0405, d - 0.008, 0.02), (0, -0.004, z), skin, 0.002)
    m.box((w - 0.041, 0.014, 0.0495), (0, -d / 2 + 0.03, 0), skin, 0)
    space = levels[1] - levels[0] - 0.02
    colours = ((0.36, 0.028, 0.02), (0.025, 0.075, 0.2), (0.03, 0.032, 0.036), (0.05, 0.16, 0.08), (0.62, 0.61, 0.56), (0.62, 0.36, 0.02))
    for n, z in enumerate(levels[:-1]):
        if n not in ((1, 3), (1,), (0, 2), (0,))[v]:
            continue
        x, end = -w / 2 + 0.024, (w / 2 - 0.05) * m.rng.uniform(0.1, 0.9)
        while x < end:
            folder = m.rng.random() < 0.6
            wide, tall = (0.075, min(0.315, space - 0.01)) if folder else (m.rng.uniform(0.018, 0.045), m.rng.uniform(0.18, min(0.27, space - 0.01)))
            deep = min(0.27, d - 0.03) if folder else m.rng.uniform(0.14, 0.2)
            tone = m.rng.randrange(6)
            if x + wide > w / 2 - 0.024:
                break
            y = d / 2 - 0.012 - deep / 2
            m.box((wide - 0.002, deep, tall), (x + wide / 2, y, z + 0.0205), plain(f"folder {tone}", colours[tone], 0.45), 0.002)
            if folder:
                m.box((wide - 0.022, 0.0008, 0.12), (x + wide / 2, y - deep / 2 - 0.0005, z + 0.0205 + tall * 0.45), plain("paper", (0.74, 0.73, 0.7), 0.85), 0)
                m.rod(0.011, 0.001, (x + wide / 2, y - deep / 2 - 0.0007, z + 0.075), plain("dark hole", (0.008, 0.008, 0.008), 0.9), "y", bevel=0)
            x += wide + 0.001


# ------------------------------------------------------------ on a desk
def screen_of(kind):
    """What is on a computer screen."""
    if kind == "table":
        rows = "".join(f'<rect x="34" y="{46 + 22 * k}" width="{60 + (k * 53) % 70}" height="9" fill="#7a8794"/><rect x="170" y="{46 + 22 * k}" width="{40 + (k * 31) % 50}" height="9" fill="#9aa7b4"/>'
                       f'<rect x="270" y="{46 + 22 * k}" width="{30 + (k * 47) % 60}" height="9" fill="{("#3f9a5b", "#c25a3a")[k % 3 == 0]}"/>' for k in range(9))
        return art("screen table", svg(400, 250, f'<rect width="400" height="250" fill="#eef1f4"/><rect width="400" height="26" fill="#2c5f8f"/>{rows}'), rough=0.2, glow=0.9)
    if kind == "plan":
        return art("screen plan", svg(400, 250, '<rect width="400" height="250" fill="#101820"/><g stroke="#3fc6d8" stroke-width="2.5" fill="none"><rect x="60" y="50" width="280" height="150"/><path d="M180 50V130H340M60 130H120M150 130H180"/><circle cx="250" cy="165" r="20"/></g>'
                   '<g stroke="#e0a63a" stroke-width="1.4"><path d="M60 218H340M60 211V225M340 211V225M360 50V200"/></g>'), rough=0.2, glow=1.0)
    return art("screen code", svg(400, 250, '<rect width="400" height="250" fill="#071008"/>' + "".join(f'<rect x="{20 + 14 * (k * 5 % 4)}" y="{16 + 17 * k}" width="{90 + (k * 71) % 190}" height="7" fill="#46d866"/>' for k in range(13))), rough=0.2, glow=1.1)


def monitor(m, x, y, turn, picture, w=0.54, h=0.32, stand=True):
    m.place = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(turn), 4, "Z")
    m.box((w, 0.028, h), (0, 0, 0.13), black_plastic(), 0.005)
    m.card(w - 0.018, h - 0.024, (0, -0.0146, 0.13 + h / 2 + 0.003), picture)
    if stand:
        m.box((0.05, 0.022, 0.2), (0, 0.026, 0.006), black_plastic(), 0.004)
        m.box((0.22, 0.17, 0.01), (0, 0.02, 0), black_plastic(), 0.004)
    m.place = Matrix.Identity(4)


def keyboard(m, x, y, turn, tone, keys):
    m.place = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(turn), 4, "Z")
    m.box((0.43, 0.135, 0.014), (0, 0, 0), tone, 0.004)
    for row in range(5):
        for k in range(15):
            if row == 0 and 4 <= k <= 8:
                continue
            m.box((0.0235, 0.0205, 0.006), (-0.189 + k * 0.027, -0.05 + row * 0.025, 0.0135), keys, 0.0015)
    m.box((0.13, 0.0205, 0.006), (-0.027, -0.05, 0.0135), keys, 0.0015)
    m.place = Matrix.Identity(4)


def mouse(m, x, y, turn, tone):
    m.place = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Diagonal((1, 1.7, 1, 1))
    m.lathe([(0, 0), (0.03, 0), (0.0325, 0.008), (0.028, 0.024), (0.014, 0.034), (0, 0.036)], (0, 0, 0), tone, 32)
    m.place = Matrix.Identity(4)


@model("Computer", 5, "bench")
def computer(m, v):
    if v == 0:
        monitor(m, 0, 0.12, 0, screen_of("table"))
        keyboard(m, -0.03, -0.13, 2, black_plastic(), plain("key dark", (0.03, 0.031, 0.034), 0.55))
        mouse(m, 0.25, -0.13, -8, black_plastic())
        m.tube([(0.25, -0.08, 0.008), (0.27, 0.0, 0.004), (0.2, 0.09, 0.004), (0.12, 0.17, 0.004)], 0.002, black_plastic(), 6)
    elif v == 1:                                  # laptop
        shell = plain("laptop grey", (0.3, 0.31, 0.32), 0.35, 0.6)
        m.box((0.34, 0.235, 0.015), (0, 0, 0), shell, 0.005)
        m.box((0.29, 0.1, 0.0008), (0, 0.04, 0.0147), black_plastic(), 0)
        for row in range(5):
            for k in range(14):
                m.box((0.0172, 0.0162, 0.0016), (-0.1315 + k * 0.0202, 0.002 + row * 0.019, 0.0152), plain("key dark", (0.03, 0.031, 0.034), 0.55), 0.0004)
        m.box((0.1, 0.06, 0.0006), (0, -0.062, 0.0148), plain("laptop pad", (0.24, 0.25, 0.26), 0.3), 0)
        m.place = Matrix.Translation((0, 0.116, 0.014)) @ Matrix.Rotation(math.radians(90 - 108), 4, "X")
        m.box((0.34, 0.007, 0.228), (0, 0.004, 0), shell, 0.003)
        m.card(0.322, 0.2, (0, 0.0003, 0.116), screen_of("plan"))
        m.place = Matrix.Identity(4)
    elif v == 2:                                  # deep old one
        beige = plain("computer beige", (0.52, 0.47, 0.36), 0.45)
        m.box((0.4, 0.4, 0.11), (0, 0.06, 0), beige, 0.006)
        m.box((0.14, 0.003, 0.03), (0.1, -0.1412, 0.06), black_plastic(), 0.001)
        m.rod(0.007, 0.004, (-0.15, -0.142, 0.03), plain("led green", (0.1, 0.9, 0.2), 0.3, glow=1.5), "y")
        m.rod(0.11, 0.02, (0, 0.06, 0.11), beige)
        m.box((0.37, 0.09, 0.31), (0, -0.075, 0.13), beige, 0.014)
        m.box((0.31, 0.24, 0.26), (0, 0.085, 0.145), beige, 0.03)
        m.card(0.29, 0.22, (0, -0.1206, 0.295), screen_of("code"))
        for s in (-1, 1):
            m.box((0.02, 0.006, 0.25), (s * 0.158, -0.122, 0.17), plain("computer dark", (0.05, 0.05, 0.045), 0.5), 0.002)
            m.box((0.335, 0.006, 0.018), (0, -0.122, 0.166 if s < 0 else 0.404), plain("computer dark", (0.05, 0.05, 0.045), 0.5), 0.002)
        keyboard(m, 0, -0.235, -1, beige, plain("key beige", (0.6, 0.56, 0.46), 0.55))
    elif v == 3:                                  # two screens
        for s, picture in ((-1, "plan"), (1, "code")):
            monitor(m, s * 0.25, 0.13, -s * 13, screen_of(picture), 0.48, 0.29)
        keyboard(m, 0, -0.12, 0, plain("fridge white", (0.7, 0.7, 0.68), 0.35), plain("key white", (0.62, 0.62, 0.6), 0.5))
        mouse(m, 0.28, -0.12, 10, plain("fridge white", (0.7, 0.7, 0.68), 0.35))
    else:                                         # printer
        skin = plain("printer", (0.62, 0.62, 0.6), 0.4)
        m.box((0.44, 0.36, 0.17), (0, 0.02, 0), skin, 0.012)
        m.box((0.4, 0.3, 0.035), (0, 0.04, 0.1705), plain("printer dark", (0.05, 0.052, 0.056), 0.4), 0.008)
        m.box((0.3, 0.003, 0.06), (0, -0.161, 0.04), plain("dark hole", (0.008, 0.008, 0.008), 0.9), 0)
        m.box((0.26, 0.1, 0.006), (0, -0.21, 0.036), plain("printer dark", (0.05, 0.052, 0.056), 0.4), 0.002)
        for k in range(3):
            m.box((0.21, 0.15, 0.0005), (0.002 * k, -0.2 + 0.004 * k, 0.0425 + k * 0.0012), sheet(), 0, turn=(0, 0, k * 1.5 - 1))
        m.card(0.07, 0.03, (-0.14, -0.1606, 0.14), art("printer panel", svg(70, 30, '<rect width="70" height="30" fill="#0c1a24"/>' + words(35, 21, 15, "READY", "#8fd0ff")), rough=0.2, glow=0.8))


def sheet(): return plain("paper", (0.74, 0.73, 0.70), 0.85)


def page(n=0):
    """A printed page, as seen from above."""
    lines = "".join(f'<rect x="22" y="{52 + 12 * k}" width="{166 if (k + n) % 5 else 90}" height="4" fill="#5b6066"/>' for k in range(18))
    if n == 1:
        lines = '<g stroke="#26364a" fill="none" stroke-width="2"><rect x="28" y="60" width="154" height="110"/><path d="M90 60V120H182M28 130H60"/><circle cx="140" cy="146" r="15"/><path d="M28 190H182"/></g>' + "".join(f'<rect x="28" y="{210 + 12 * k}" width="{140 - 30 * k}" height="4" fill="#5b6066"/>' for k in range(4))
    return art(f"paper page {n}", svg(210, 297, f'<rect width="210" height="297" fill="#ecebe5"/><rect x="22" y="24" width="90" height="10" fill="#2b3037"/>{lines}'), rough=0.85)


@model("Papers", 8, "bench")
def papers(m, v):
    if v == 0:                                    # a few, spread out
        for k, (x, y, turn) in enumerate(((-0.07, 0.01, 12), (0.06, -0.02, -9), (0.0, 0.03, 31))):
            m.box((0.21, 0.297, 0.0008), (x, y, k * 0.0012), sheet(), 0, turn=(0, 0, turn))
            m.card(0.21, 0.297, (x, y, k * 0.0012 + 0.0011), page(k % 2), (0, 0, turn))
        m.rod(0.004, 0.14, (0.05, -0.02, 0.0078), plain("pen blue", (0.02, 0.12, 0.42), 0.35), turn=(0, 90, 40))
    elif v == 1:                                  # a pile
        for k in range(9):
            m.box((0.21, 0.297, 0.0058), (m.rng.uniform(-0.007, 0.007), m.rng.uniform(-0.007, 0.007), k * 0.006), sheet(), 0, turn=(0, 0, m.rng.uniform(-4, 4)))
        m.card(0.208, 0.295, (0, 0, 0.0545), page(0), (0, 0, 2))
    elif v == 2:                                  # trays
        tone = plain("tray", (0.05, 0.052, 0.056), 0.45)
        for z in (0.004, 0.078, 0.152):
            m.box((0.255, 0.33, 0.004), (0, 0, z), tone, 0.001)
            for s in (-1, 1):
                m.box((0.004, 0.33, 0.04), (s * 0.1275, 0, z + 0.0005), tone, 0.001)
            m.box((0.25, 0.004, 0.04), (0, 0.163, z + 0.0005), tone, 0.001)
        for x in (-1, 1):
            for y in (-0.13, 0.15):
                m.rod(0.005, 0.156, (x * 0.133, y, 0), steel())
        for z, many in ((0.0085, 5), (0.0825, 2), (0.1565, 3)):
            for k in range(many):
                m.box((0.21, 0.297, 0.0034), (m.rng.uniform(-0.008, 0.008), -0.006, z + k * 0.0036), sheet(), 0, turn=(0, 0, m.rng.uniform(-1.5, 1.5)))
    elif v == 3:                                  # clipboard
        m.box((0.23, 0.32, 0.004), (0, 0, 0), scan("plywood", 0.7, value=0.7), 0.001)
        m.box((0.21, 0.29, 0.0025), (0, -0.008, 0.0042), sheet(), 0)
        m.card(0.21, 0.29, (0, -0.008, 0.007), page(1), (0, 0, 0))
        m.box((0.1, 0.03, 0.009), (0, 0.142, 0.0042), steel(), 0.003)
        m.rod(0.0042, 0.14, (0.085, -0.02, 0.0114), black_plastic(), turn=(90, 0, 6))
    elif v == 4:                                  # open notebook
        m.box((0.3, 0.215, 0.004), (0, 0, 0), plain("notebook cover", (0.36, 0.028, 0.02), 0.5), 0.0015)
        for s in (-1, 1):
            m.box((0.142, 0.205, 0.006), (s * 0.0735, 0, 0.0042), sheet(), 0.002)
        lined = art("paper lined", svg(140, 200, '<rect width="140" height="200" fill="#efeee6"/>' + "".join(f'<rect x="8" y="{18 + 12 * k}" width="124" height="0.8" fill="#9fb4c8"/>' + (f'<path d="M12 {16 + 12 * k}q8 -8 14 0t14 0t{10 + k * 5} 0" stroke="#20304f" stroke-width="1.6" fill="none"/>' if k < 9 else "") for k in range(15))), rough=0.85)
        for s in (-1, 1):
            m.card(0.136, 0.198, (s * 0.0735, 0, 0.0106), lined, (0, 0, 0))
        m.rod(0.0042, 0.14, (0.07, -0.02, 0.0152), plain("pen blue", (0.02, 0.12, 0.42), 0.35), turn=(0, 90, 62))
    elif v == 5:                                  # folders lying on each other
        for k, colour in enumerate(((0.62, 0.42, 0.18), (0.025, 0.075, 0.2), (0.05, 0.16, 0.08))):
            m.box((0.24, 0.31, 0.011), (m.rng.uniform(-0.012, 0.012), 0, k * 0.0115), plain(f"folder card {k}", colour, 0.7), 0.002, turn=(0, 0, m.rng.uniform(-9, 9)))
    elif v == 6:                                  # telephone
        dark = plain("phone", (0.05, 0.052, 0.056), 0.4)
        m.shape([(-0.1, 0), (0.1, 0), (0.1, 0.05), (-0.1, 0.018)], 0.2, (0, 0, 0), dark, turn=(90, 0, 90), bevel=0.004)
        for i in range(3):
            for j in range(4):
                m.box((0.017, 0.013, 0.006), (0.02 + i * 0.024, -0.062 + j * 0.022, 0.0215 + j * 0.0035), plain("key white", (0.62, 0.62, 0.6), 0.5), 0.002, turn=(9, 0, 0))
        m.box((0.045, 0.2, 0.024), (-0.062, 0.0, 0.041), dark, 0.01, turn=(9, 0, 0))
        for y in (-0.078, 0.078):
            m.box((0.05, 0.05, 0.024), (-0.062, y, 0.027 + y * 0.16), dark, 0.01, turn=(9, 0, 0))
        m.tube([(-0.062, -0.095, 0.02), (-0.11, -0.13, 0.005), (-0.14, -0.05, 0.005), (-0.1, 0.06, 0.005)], 0.0035, dark, 8)
    else:                                         # pens in a pot
        m.lathe([(0, 0), (0.038, 0), (0.04, 0.003), (0.04, 0.1), (0.037, 0.1), (0.037, 0.006), (0, 0.005)], (0, 0, 0), dark_steel(), 36)
        for k, colour in enumerate(((0.02, 0.12, 0.42), (0.6, 0.02, 0.012), (0.62, 0.36, 0.02), (0.02, 0.02, 0.022), (0.62, 0.36, 0.02), (0.1, 0.32, 0.05))):
            a = k * 1.05
            c, s = math.cos(a), math.sin(a)
            m.tube([(-0.02 * c, -0.02 * s, 0.009), (0.041 * c, 0.041 * s, 0.13 + 0.008 * (k % 3))], 0.0038, plain(f"pencil {k % 6}", colour, 0.4), 8, smooth=False)


# ------------------------------------------------------------ on the wall
def writing(x, y, text, size=11, colour="#1f3f8c"):
    return f'<text x="{x}" y="{y}" font-family="sans" font-style="italic" font-size="{size}" fill="{colour}">{text}</text>'


@model("Whiteboard", 5, "wall")
def whiteboard(m, v):
    """Its origin is in its middle."""
    if v in (0, 1):
        w, h = ((1.2, 0.8), (0.9, 0.6))[v]
        drawn = (svg(300, 200, '<rect width="300" height="200" fill="#eceeed"/><g stroke="#1f3f8c" stroke-width="2" fill="none"><path d="M30 60h90v60h-90zM60 60v-18h60v18"/><path d="M122 90h46M160 84l9 6l-9 6"/><circle cx="205" cy="90" r="30"/><path d="M205 60v60M175 90h60"/></g>'
                     '<g stroke="#b3261c" stroke-width="2" fill="none"><path d="M36 136h80M36 131v10M116 131v10"/><path d="M190 140q20 14 44 0"/></g>' + writing(62, 154, "2400") + writing(182, 166, "motor?", 13, "#b3261c") + writing(30, 28, "PUMP - rev 3", 14)),
                 svg(300, 200, '<rect width="300" height="200" fill="#e9ecea"/>' + "".join(writing(48, 48 + 26 * k, t, 15, "#1d6b3a" if k == 1 else "#1f3f8c") + f'<rect x="24" y="{36 + 26 * k}" width="13" height="13" fill="none" stroke="#26282c" stroke-width="2"/>' + (f'<path d="M25 {42 + 26 * k}l5 6l9 -15" stroke="#b3261c" stroke-width="3" fill="none"/>' if k in (0, 1, 3) else "")
                     for k, t in enumerate(("order bolts M8", "fix the light", "bins on Tuesday", "call supplier", "sweep!!", "new fan belt")))))[v]
        m.box((w - 0.02, 0.01, h - 0.02), (0, -0.0055, -h / 2 + 0.01), white_plastic(), 0)
        m.card(w - 0.02, h - 0.02, (0, -0.0112, 0), art(f"whiteboard {v}", drawn, width=1024, rough=0.18, coat=0.4))
        edge = plain("board frame", (0.42, 0.43, 0.44), 0.35, 0.9)
        for s in (-1, 1):
            m.box((0.018, 0.02, h), (s * (w / 2 - 0.009), -0.0105, -h / 2), edge, 0.002)
            m.box((w - 0.0365, 0.0195, 0.018), (0, -0.0105, s * (h / 2 - 0.009) - 0.009), edge, 0.002)
        m.box((w * 0.5, 0.06, 0.006), (0, -0.0505, -h / 2 - 0.0005), edge, 0.001)
        for k, colour in enumerate(((0.02, 0.12, 0.42), (0.6, 0.02, 0.012), (0.1, 0.32, 0.05))):
            m.rod(0.008, 0.12, (-0.13 + k * 0.14, -0.052 - 0.006 * (k % 2), -h / 2 + 0.0138), plain(f"marker {k}", colour, 0.4), "x")
        m.box((0.05, 0.03, 0.025), (0.225 if w < 1 else 0.26, -0.05, -h / 2 + 0.0057), black_plastic(), 0.004) if w > 1 else None
    elif v == 2:                                  # cork with notes
        w, h = 0.9, 0.6
        m.box((w - 0.02, 0.012, h - 0.02), (0, -0.0065, -h / 2 + 0.01), plain("cork", (0.42, 0.26, 0.13), 0.95, bump=1.6, grain=260), 0)
        for s in (-1, 1):
            m.box((0.024, 0.022, h), (s * (w / 2 - 0.012), -0.0115, -h / 2), pine(), 0.002)
            m.box((w - 0.0485, 0.0215, 0.024), (0, -0.0115, s * (h / 2 - 0.012) - 0.012), pine(), 0.002)
        for k, (x, z, wide, tall, turn, what) in enumerate(((-0.28, 0.05, 0.21, 0.297, 2, 0), (-0.02, 0.09, 0.21, 0.297, -3, 1), (0.21, 0.14, 0.1, 0.1, 6, 2), (0.33, 0.06, 0.1, 0.1, -7, 3), (0.24, -0.12, 0.15, 0.1, 3, 4), (-0.05, -0.19, 0.1, 0.1, -4, 2))):
            note = page(what) if what < 2 else plain(f"paper note {what}", ((0.72, 0.6, 0.12), (0.62, 0.3, 0.36), (0.36, 0.52, 0.62))[what - 2], 0.85)
            m.card(wide, tall, (x, -0.0132 - 0.0004 * k, z), note, (90, turn, 0))
            m.rod(0.006, 0.01, (x, -0.0175 - 0.0004 * k, z + tall / 2 - 0.02), plain(f"pin {k % 3}", ((0.6, 0.02, 0.012), (0.02, 0.12, 0.42), (0.1, 0.32, 0.05))[k % 3], 0.35), "y", bevel=0.002)
    elif v == 3:                                  # year planner
        w, h = 1.0, 0.6
        marks = "".join(f'<rect x="{34 + 21 * i}" y="{38 + 12.6 * j}" width="19.5" height="11" fill="{("#f6f5ef", "#d9e4ee")[i % 7 > 4]}"/>' for i in range(22) for j in range(12))
        marks += "".join(f'<rect x="{34 + 21 * ((k * 7) % 20)}" y="{38 + 12.6 * ((k * 5) % 12)}" width="{40 if k % 3 else 61}" height="11" fill="{("#e07b39", "#4b9b62", "#d8b72c")[k % 3]}"/>' for k in range(11))
        m.box((w, 0.0012, h), (0, -0.0012, -h / 2), sheet(), 0)
        m.card(w, h, (0, -0.0022, 0), art("paper planner", svg(500, 200, '<rect width="500" height="200" fill="#c9d3dc"/>' + words(250, 25, 19, "YEAR PLANNER", "#1c3448") + marks), width=1024, rough=0.7))
        for s in (-1, 1):
            for t in (-1, 1):
                m.box((0.05, 0.0006, 0.018), (s * (w / 2 - 0.012), -0.0028, t * (h / 2 - 0.016) - 0.009), plain("tape", (0.6, 0.55, 0.36), 0.4), 0, turn=(0, s * t * 40, 0))
    else:                                         # framed picture of a drone, drawn like an old patent
        w, h = 0.5, 0.65
        body = '<g stroke="#3a2d1c" stroke-width="2" fill="none"><rect x="88" y="118" width="24" height="34" rx="5"/>' + "".join(f'<path d="M100 135L{100 + sx * 52} {135 + sy * 50}"/><circle cx="{100 + sx * 52}" cy="{135 + sy * 50}" r="27"/><path d="M{100 + sx * 52 - 25} {135 + sy * 50 - 7}L{100 + sx * 52 + 25} {135 + sy * 50 + 7}"/>' for sx in (-1, 1) for sy in (-1, 1)) + "</g>"
        m.box((w - 0.02, 0.012, h - 0.02), (0, -0.0065, -h / 2 + 0.01), sheet(), 0)
        m.card(w - 0.04, h - 0.04, (0, -0.0132, 0), art("paper patent", svg(200, 265, '<rect width="200" height="265" fill="#dccfae"/>' + body + words(100, 34, 17, "FLYING MACHINE", "#3a2d1c") + words(100, 244, 11, "FIG. 1", "#3a2d1c", 400)), rough=0.7))
        for s in (-1, 1):
            m.box((0.025, 0.026, h), (s * (w / 2 - 0.0125), -0.0135, -h / 2), black_plastic(), 0.003)
            m.box((w - 0.0505, 0.0255, 0.025), (0, -0.0135, s * (h / 2 - 0.0125) - 0.0125), black_plastic(), 0.003)
        m.box((w - 0.05, 0.002, h - 0.05), (0, -0.0205, -h / 2 + 0.025), glass("clock glass"), 0)
