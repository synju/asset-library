"""What stands in a shed or a garage. Their back is at +y."""

import math

import bmesh
import numpy as np
from mathutils import Matrix, Vector

from bench_items import svg, words
import wheels
from kit import art, black_plastic, cardboard, dark_steel, model, old_wood, paint, pine, plain, scan, steel


def terracotta(): return plain("terracotta pot", (0.45, 0.17, 0.08), 0.85, bump=0.4, grain=120)
def soil(): return scan("yard_potting", 0.35, family="potting")


def earth(m, at, r, square=False, up=0.05):
    """Soil in a pot: uneven, a little higher in the middle, with loose crumbs on it. at: the middle of its surface.
    r: how wide, up to the pot's inside. up: how much higher the middle is, as a share of r."""
    rng = np.random.default_rng(int(1e4 * (r + abs(at[0]) + abs(at[1]))))
    rings, sides = (max(8, round(r / 0.008)), 72) if m.detail else (2, 16)
    waves = [(rng.uniform(-1, 1, 2) * 6.283 / size, rng.uniform(0, 6.283), much) for size, much in ((0.11, 0.0026), (0.08, 0.0026), (0.045, 0.002), (0.034, 0.002), (0.02, 0.0013), (0.016, 0.0013)) for _ in range(2)]
    def height(x, y):                             # noqa: E306
        far = min(1.0, (max(abs(x), abs(y)) if square else math.hypot(x, y)) / r)
        return up * r * (1 - far * far) - 0.006 * far ** 6 + (sum(much * math.sin(way[0] * x + way[1] * y + start) for way, start, much in waves) if m.detail else 0)
    part = bmesh.new()
    spots = [[part.verts.new((0, 0, height(0, 0)))] * sides]
    for k in range(1, rings + 1):
        spots.append([])
        for n in range(sides):
            a = 2 * math.pi * (n + 0.5 * (k % 2 if k < rings and not square else 0)) / sides
            far = r * k / rings / (max(abs(math.cos(a)), abs(math.sin(a))) if square else 1)
            x, y = far * math.cos(a), far * math.sin(a)
            spots[-1].append(part.verts.new((x, y, height(x, y))))
    for low, high in zip(spots, spots[1:]):
        for n in range(sides):
            o = (n + 1) % sides
            for three in ((low[n], high[n], high[o]), (low[n], high[o], low[o])):
                if len(set(three)) == 3:
                    part.faces.new(three)
    m._add(part, soil(), Matrix.Translation(at))
    m.soft.append(soil())
    if not m.detail:
        return
    part = bmesh.new()
    for _ in range(int(5200 * r * r) + 14):       # crumbs, half sunk in
        a, far, size = rng.uniform(0, 6.283), r * 0.94 * math.sqrt(rng.random()), 0.0022 + 0.0065 * rng.random() ** 3
        x, y = far * math.cos(a), far * math.sin(a)
        one = bmesh.ops.create_icosphere(part, subdivisions=2 if size > 0.0045 else 1, radius=1)["verts"]
        push, how = rng.normal(0, 1, (4, 3)), size * rng.uniform(0.7, 1.25, 3)
        for v in one:
            bump = 1 + 0.13 * sum(math.sin(2.2 * v.co.dot(Vector(p)) + p[0] * 9) for p in push)
            v.co = Vector((x + v.co.x * how[0] * bump, y + v.co.y * how[1] * bump, height(x, y) + size * 0.25 + v.co.z * how[2] * bump * 0.8))
    m._add(part, soil(), Matrix.Translation(at))


@model("Mower", 2, "floor")
def mower(m, v):
    """0 with an engine, 1 an old one to push. Its handle is at the back."""
    outer, black = m.place, black_plastic()
    if v == 0:
        shell = paint("mower", (0.5, 0.025, 0.02), 0.4, 0.5)
        m.lathe([(0.27, 0.07), (0.285, 0.09), (0.28, 0.17), (0.24, 0.215), (0.12, 0.225), (0, 0.225)], (0, -0.12, 0), shell, sides=40)
        m.box((0.5, 0.36, 0.1), (0, -0.05, 0.085), shell, 0.03)
        for x in (-0.28, 0.28):
            for y, r in ((-0.36, 0.095), (0.16, 0.11)):
                m.rod(r, 0.045, (x, y, r), black, "x", sides=30)
                m.rod(r * 0.6, 0.05, (x, y, r), plain("mower hub", (0.5, 0.5, 0.47), 0.45), "x", sides=20)
        m.rod(0.105, 0.09, (0, -0.12, 0.22), dark_steel(), sides=32)
        for k in range(6):                        # cooling ribs
            m.box((0.17, 0.2, 0.006), (0, -0.12, 0.235 + k * 0.013), steel(), 0.001)
        m.rod(0.11, 0.07, (0, -0.12, 0.31), black, sides=32, top=0.095)
        m.rod(0.028, 0.02, (0.07, -0.02, 0.375), plain("tap red", (0.5, 0.02, 0.015), 0.4), sides=16)
        m.box((0.1, 0.07, 0.07), (-0.13, -0.12, 0.24), steel(), 0.01)
        bag = plain("grass bag", (0.03, 0.032, 0.03), 0.95, bump=1.2, grain=180)
        m.box((0.42, 0.42, 0.26), (0, 0.42, 0.12), bag, 0.07)
        for x in (-0.22, 0.22):
            m.tube([(x, 0.14, 0.18), (x, 0.55, 0.62), (x * 0.95, 0.83, 0.98)], 0.012, steel(), 10)
        m.rod(0.013, 0.44, (0, 0.83, 0.98), black, "x", sides=14)
        m.tube([(0.2, 0.8, 0.94), (0.12, 0.5, 0.6), (0.05, 0.05, 0.3)], 0.004, black, 6)
    else:
        green, iron = paint("old mower", (0.05, 0.11, 0.085), 0.45, 1.0), scan("rusty_metal_02", 1.0, saturation=0.4, value=0.6, metal=0.7)
        for x in (-0.24, 0.24):
            m.rod(0.12, 0.03, (x, -0.12, 0.12), green, "x", sides=36)
            m.rod(0.124, 0.02, (x + math.copysign(0.004, x), -0.12, 0.124), black, "x", sides=36)
            m.box((0.012, 0.3, 0.05), (x * 0.9, 0.0, 0.08), green, 0.004)
        for k in range(5):
            a = 2 * math.pi * k / 5
            m.tube([(x, -0.12 + 0.075 * math.cos(a + x * 3), 0.125 + 0.075 * math.sin(a + x * 3)) for x in (-0.21, -0.1, 0.0, 0.1, 0.21)], 0.006, iron, 6)
        m.rod(0.01, 0.46, (0, -0.12, 0.125), iron, "x", sides=12)
        m.rod(0.03, 0.42, (0, 0.13, 0.032), old_wood(), "x", sides=20)
        for x in (-0.2, 0.2):
            m.tube([(x, -0.02, 0.1), (x * 0.3, 0.38, 0.5), (0, 0.45, 0.57)], 0.009, iron, 8)
        m.tube([(0, 0.4, 0.52), (0, 0.8, 0.95)], 0.016, old_wood(), 12, smooth=False)
        m.rod(0.016, 0.36, (0, 0.8, 0.95), old_wood(), "x", sides=14)
    m.place = outer


@model("Bicycle", 3, "floor")
def bicycle(m, v):
    """Leaning against what is behind it, a little."""
    outer, small = m.place, (1.0, 1.0, 0.72)[v]
    m.place = outer @ Matrix.Rotation(math.radians(-7), 4, "X") @ Matrix.Diagonal((small, small, small, 1)) @ Matrix.Translation((0, 0, 0.004))
    colour = paint("bicycle", ((0.03, 0.09, 0.24), (0.05, 0.052, 0.056), (0.5, 0.025, 0.02))[v], 0.3, 0.5)
    black, chrome, r = black_plastic(), steel(), 0.335
    back, front, crank, seat, head = (0.5, r), (-0.55, r), (0.07, 0.29), (0.2, 0.78), (-0.36, 0.86)
    fat = (0.017, 0.026, 0.024)[v]
    for x, z in (back, front):
        ring = [(x + (r - fat) * math.cos(a), 0, z + (r - fat) * math.sin(a)) for a in (2 * math.pi * k / 40 for k in range(41))]
        m.tube(ring, fat, wheels.rubber(), 10, smooth=False)
        m.tube([(x + (p - x) * 0.9, 0, z + (q - z) * 0.9) for p, _, q in ring], 0.011, chrome, 8, smooth=False)
        m.rod(0.02, 0.09, (x, 0, z), chrome, "y", sides=14)
        for k in range(16 if m.detail else 6):
            a = 2 * math.pi * k / (16 if m.detail else 6)
            m.tube([(x + 0.015 * math.cos(a + 1.3), 0.02 * (-1) ** k, z + 0.015 * math.sin(a + 1.3)), (x + 0.29 * math.cos(a), 0, z + 0.29 * math.sin(a))], 0.0014, chrome, 4, smooth=False)
        if v == 0:                                # mudguards
            arc = [math.radians(d) for d in (range(-10, 150, 10) if x > 0 else range(20, 170, 10))]
            m.tube([(x + (r + 0.02) * math.cos(a), 0, z + (r + 0.02) * math.sin(a)) for a in arc], 0.016, colour, 8, smooth=False)
    low = (-0.38, 0.76)
    for a, b, t in ((crank, seat, 0.016), (low, crank, 0.019), (head, (seat[0] - 0.02, seat[1] - 0.02), 0.016)) if v != 0 else ((crank, seat, 0.016), (low, crank, 0.021), (low, (0.14, 0.5), 0.016)):
        m.tube([(a[0], 0, a[1]), (b[0], 0, b[1])], t, colour, 12, smooth=False)
    m.tube([(head[0] - 0.01, 0, head[1] + 0.05), (low[0] - 0.01, 0, low[1] - 0.05)], 0.02, colour, 12, smooth=False)
    for s in (-1, 1):
        m.tube([(crank[0], s * 0.02, crank[1]), (back[0], s * 0.045, back[1])], 0.009, colour, 8, smooth=False)
        m.tube([(seat[0] - 0.01, s * 0.02, seat[1] - 0.04), (back[0], s * 0.045, back[1])], 0.008, colour, 8, smooth=False)
        m.tube([(low[0] - 0.01, s * 0.03, low[1] - 0.06), (-0.47, s * 0.045, 0.45), (front[0], s * 0.045, front[1])], 0.011, colour if v != 1 else chrome, 8)
        m.box((0.095, 0.09, 0.022), (crank[0] + s * 0.12, s * 0.13, crank[1] - s * 0.12 - 0.011), black, 0.005)
        m.tube([(crank[0], s * 0.07, crank[1]), (crank[0] + s * 0.12, s * 0.075, crank[1] - s * 0.12)], 0.009, chrome, 8, smooth=False)
    m.tube([(seat[0], 0, seat[1] - 0.02), (seat[0] + 0.03, 0, seat[1] + 0.14)], 0.013, chrome, 10, smooth=False)
    m.box((0.25, 0.13, 0.045), (seat[0] + 0.05, 0, seat[1] + 0.13), black, 0.02)
    m.rod(0.095, 0.006, (crank[0], -0.045, crank[1]), chrome, "y", sides=30)
    m.rod(0.035, 0.012, (back[0], -0.045, back[1]), chrome, "y", sides=18)
    for z in (0.093, -0.093):                     # the chain
        m.tube([(crank[0], -0.045, crank[1] + z), (back[0], -0.045, back[1] + z * 0.4)], 0.004, dark_steel(), 5, smooth=False)
    top = head[1] + 0.12
    m.rod(0.013, 0.12, (head[0] - 0.012, 0, head[1]), chrome, sides=12)
    bars = {0: [(-0.12, 0.29, top + 0.05), (-0.2, 0.24, top + 0.05), (-0.42, 0.1, top + 0.03), (-0.39, 0, top)], 1: [(-0.36, 0.31, top + 0.02), (-0.4, 0.1, top + 0.01), (-0.41, 0, top)], 2: [(-0.3, 0.26, top + 0.12), (-0.38, 0.18, top + 0.1), (-0.39, 0.05, top), (-0.39, 0, top)]}[v]
    m.tube([*bars, *((x, -y, z) for x, y, z in bars[-2::-1])], 0.011, chrome, 10)
    for s in (-1, 1):
        (a, b), (p, q) = (bars[0], bars[1])[0][:2], (bars[1][0], bars[1][1])
        m.tube([(a, s * b, bars[0][2]), (a + (p - a) * 0.8, s * (b + (q - b) * 0.8), bars[0][2] + (bars[1][2] - bars[0][2]) * 0.8)], 0.017, black, 10, smooth=False)
    if v == 0:                                    # a carrier, and a lamp
        for s in (-1, 1):
            m.tube([(0.25, s * 0.05, 0.72), (0.68, s * 0.06, 0.73), (0.7, 0, 0.73)], 0.006, chrome, 6, smooth=False)
            m.tube([(0.6, s * 0.06, 0.73), (back[0], s * 0.055, back[1])], 0.005, chrome, 6, smooth=False)
        m.rod(0.035, 0.06, (-0.46, 0, 0.86), chrome, "x", sides=20)
    m.place = outer


@model("Plant pots", 3, "floor")
def pots(m, v):
    def pot(x, y, r, z=0.0, tilt=0.0, full=False):
        h, stuff = r * 1.75, terracotta()
        m.lathe([(r * 0.62, 0), (r * 0.66, 0.004), (r * 0.9, h * 0.78), (r, h * 0.79), (r, h), (r * 0.9, h), (r * 0.86, h * 0.8), (r * 0.6, 0.012), (0, 0.012)], (x, y, z), stuff, sides=30, turn=(tilt, 0, 0))
        if full:
            earth(m, (x, y, z + h * 0.8), r * 0.868)
    if v == 0:                                    # stacks of them
        for x, y, r, many in ((-0.2, 0.0, 0.11, 6), (0.05, 0.04, 0.085, 4), (0.24, -0.02, 0.12, 3)):
            for k in range(many):
                pot(x + 0.003 * (k % 3), y, r, k * r * 0.42)
        pot(0.02, -0.2, 0.075)
    elif v == 1:                                  # large ones, with soil in them
        pot(-0.2, 0.0, 0.19, full=True)
        pot(0.2, 0.03, 0.15, full=True)
        pot(0.05, -0.23, 0.1)
        for k in range(5):
            m.lathe([(0.17, 0), (0.2, 0.03), (0.195, 0.03), (0.166, 0.004), (0, 0.004)], (0.5, 0.0, k * 0.012), terracotta(), sides=30)
    else:                                         # trays of small plastic ones
        black = black_plastic()
        for x in (-0.24, 0.24):
            m.box((0.4, 0.28, 0.012), (x, 0, 0), black, 0.003)
            for s in (-1, 1):
                m.box((0.4, 0.008, 0.05), (x, s * 0.14, 0), black, 0.002)
                m.box((0.008, 0.28, 0.05), (x + s * 0.2, 0, 0), black, 0.002)
            for i in range(4):
                for j in range(3):
                    if (i * 3 + j + (x > 0)) % 7:
                        m.lathe([(0.03, 0.012), (0.043, 0.085), (0.04, 0.085), (0.036, 0.07), (0, 0.07)], (x - 0.147 + i * 0.098, -0.092 + j * 0.092, 0), black if (i + j) % 3 else terracotta(), sides=16)


@model("Soil bags", 2, "floor")
def soil_bags(m, v):
    colours = (("POTTING SOIL", "40 L", "#1f5a34", (0.02, 0.11, 0.045)), ("COMPOST", "50 L", "#4a2c18", (0.09, 0.045, 0.02)), ("BARK", "60 L", "#8a5a1e", (0.3, 0.17, 0.04)))

    def bag(x, y, z, turn, kind):
        text, much, shade, colour = colours[kind]
        m.box((0.62, 0.4, 0.13), (x, y, z), plain(f"soil bag {kind}", colour, 0.4, bump=0.7, grain=40), 0.055, turn=(0, 0, turn))
        picture = art(f"soil bag {kind}", svg(500, 300, f'<rect width="500" height="300" fill="{shade}"/><rect x="20" y="70" width="460" height="110" fill="#efe9d6"/>' + words(250, 146, 58, text, shade) + words(250, 250, 50, much, "#efe9d6")), rough=0.4)
        m.card(0.42, 0.25, (x, y, z + 0.1312), picture, (0, 0, turn))
    if v == 0:
        for k in range(4):
            bag(0.02 * (-1) ** k, 0.012 * (k % 3), k * 0.122, (3, -4, 5, -2)[k], (0, 0, 1, 0)[k])
    else:
        for k, (x, y, z, turn) in enumerate(((-0.33, 0, 0, 2), (0.33, 0.02, 0, -3), (0.02, 0.0, 0.122, 5), (0.3, 0.03, 0.244, -14))[:3]):
            bag(x, y, z, turn, (1, 2, 0)[k])


@model("Watering can", 2, "floor")
def watering_can(m, v):
    stuff = (plain("zinc", (0.4, 0.42, 0.43), 0.5, 1.0), plain("can green", (0.02, 0.16, 0.06), 0.4))[v]
    m.lathe([(0.1, 0), (0.102, 0.006), (0.098, 0.24), (0.1, 0.25), (0.094, 0.25), (0.092, 0.02), (0, 0.02)], (0, 0, 0), stuff, sides=36)
    m.lathe([(0.098, 0.2), (0.1, 0.206), (0.098, 0.212)], (0, 0, 0), stuff, sides=36, caps=False)
    m.tube([(0.085, 0, 0.05), (0.2, 0, 0.17), (0.31, 0, 0.31)], 0.014, stuff, 14, smooth=False)
    m.rod(0.02, 0.04, (0.322, 0, 0.325), stuff, sides=24, top=0.045, turn=(0, 42, 0))
    m.tube([(-0.095, 0, 0.06), (-0.19, 0, 0.13), (-0.18, 0, 0.27), (-0.04, 0, 0.36), (0.07, 0, 0.25)], 0.009, stuff, 10)
    m.tube([(0.09, 0, 0.23), (0.2, 0, 0.2)], 0.006, stuff, 8, smooth=False)


OLD = 185, 65, 14                                 # their size


@model("Tyres", 3, "floor")
def tyres(m, v):
    """0 a stack, 1 some on their rims against the wall, 2 one lying with one leaning on it."""
    outer = m.place

    def lying(x, y, z, rim=False):
        m.place = outer @ Matrix.Translation((x, y, z + 0.095)) @ Matrix.Rotation(math.radians(90), 4, "Y")
        if rim:
            wheels.wheel(m, (0, 0, 0), OLD, "steel", 1, 4)
        else:
            m.place = outer @ Matrix.Translation((x, y, z + 0.0925))
            wheels.tyre(m, OLD, bare=True)
        m.place = outer
    if v == 0:
        for k in range(4):
            lying(0.012 * (-1) ** k, 0.01 * (k % 3), k * 0.19)
    elif v == 1:
        for x in (-0.36, 0.33):
            m.place = outer @ Matrix.Translation((x, 0.02, 0)) @ Matrix.Rotation(math.radians(-14), 4, "X") @ Matrix.Rotation(math.radians(90), 4, "Z") @ Matrix.Translation((0, 0, 0.0))
            wheels.wheel(m, (0, 0, wheels.tall(OLD)), OLD, "steel" if x < 0 else "van", -1, 4, 0.4 + x)
            m.place = outer
    else:
        lying(0.0, -0.05, 0.0)
        lying(0.03, -0.03, 0.19)
        lying(0.7, 0.0, 0.0)


@model("Storage shelf", 3, "floor")
def storage(m, v):
    """Shelves with what gathers in a garage or a shed."""
    wide, deep, high = (1.1, 0.95, 0.8)[v], (0.42, 0.36, 0.32)[v], (1.75, 1.6, 1.45)[v]
    post = (steel(), old_wood(), paint("shelf", (0.12, 0.2, 0.3), 0.42, 0.8))[v]
    board = (scan("plywood", 0.9), old_wood(), post)[v]
    for x in (-1, 1):
        for y in (-1, 1):
            m.box((0.036, 0.036, high), (x * (wide / 2 - 0.018), y * (deep / 2 - 0.018), 0), post, 0.002)
    levels = [0.1 + k * (high - 0.14) / 3 for k in range(4)]
    for z in levels:
        m.box((wide - 0.004, deep - 0.004, 0.02), (0, 0, z), board, 0.002)

    def tin(x, y, z, r, h, colour):
        m.rod(r, h, (x, y, z), paint(f"tin {colour[0]}", colour, 0.35, 0.6), sides=24)
        m.rod(r * 0.92, 0.004, (x, y, z + h), steel(), sides=24)

    def carton(x, y, z, w, d, h, turn=0):
        m.box((w, d, h), (x, y, z), cardboard(), 0.003, turn=(0, 0, turn))
        m.box((0.05, d + 0.001, 0.0008), (x, y, z + h), plain("parcel tape", (0.45, 0.32, 0.17), 0.3), 0, turn=(0, 0, turn))

    def jerrycan(x, y, z, colour):
        m.box((0.24, 0.14, 0.25), (x, y, z), plain(f"can {colour[0]}", colour, 0.45), 0.025)
        m.box((0.12, 0.03, 0.03), (x + 0.02, y, z + 0.27), plain(f"can {colour[0]}", colour, 0.45), 0.01)
        for s in (-1, 1):
            m.box((0.022, 0.03, 0.04), (x + 0.02 + s * 0.05, y, z + 0.24), plain(f"can {colour[0]}", colour, 0.45), 0.004)
        m.rod(0.02, 0.03, (x - 0.085, y, z + 0.245), black_plastic(), sides=14)
    red, blue, white, green = (0.5, 0.025, 0.02), (0.03, 0.09, 0.24), (0.62, 0.61, 0.57), (0.05, 0.11, 0.085)
    z = [n + 0.0205 for n in levels]
    w = wide / 2
    if v == 0:
        carton(-w + 0.25, 0, z[0], 0.38, 0.32, 0.3, 3)
        jerrycan(0.12, 0.02, z[0], red)
        jerrycan(0.4, -0.02, z[0], blue)
        for k, c in enumerate((white, green, white, red)):
            tin(-w + 0.13 + k * 0.2, 0.05 - 0.07 * (k % 2), z[1], 0.075, 0.17, c)
        m.box((0.2, 0.3, 0.16), (w - 0.16, 0, z[1]), black_plastic(), 0.01, turn=(0, 0, 4))
        carton(-w + 0.24, 0.02, z[2], 0.36, 0.3, 0.24, -4)
        carton(0.12, 0.0, z[2], 0.3, 0.28, 0.18, 2)
        m.lathe([(0.1, 0), (0.135, 0.24), (0.14, 0.24), (0.13, 0.235), (0.096, 0.01), (0, 0.01)], (w - 0.2, 0, z[2]), plain("bucket blue", (0.02, 0.1, 0.3), 0.4), sides=28)
        carton(-0.2, 0, z[3], 0.5, 0.34, 0.26, 6)
        m.tube([(w - 0.22 + 0.13 * math.cos(a), 0.13 * math.sin(a), z[3] + 0.012 + 0.0022 * k) for k, a in enumerate(k * math.pi / 8 for k in range(56))], 0.009, plain("extension lead", (0.62, 0.2, 0.01), 0.45), 6, smooth=False)
    elif v == 1:
        for k in range(3):
            m.lathe([(0.06, 0), (0.09, 0.16), (0.1, 0.16), (0.1, 0.19), (0.09, 0.19), (0.057, 0.01), (0, 0.01)], (-w + 0.16 + k * 0.23, 0, z[0]), terracotta(), sides=24)
        m.box((0.2, 0.28, 0.2), (w - 0.14, 0, z[0]), old_wood(), 0.003)
        jerrycan(-w + 0.18, 0, z[1], green)
        for k, c in enumerate((white, blue, white)):
            tin(-0.05 + k * 0.17, 0.04 - 0.06 * (k % 2), z[1], 0.06, 0.13, c)
        for k in range(5):                        # jars and bottles
            tin(-w + 0.1 + k * 0.105, -0.04 + 0.07 * (k % 2), z[2], 0.036, 0.15 + 0.05 * (k % 3), (white, red, green, blue, white)[k])
        carton(w - 0.2, 0, z[2], 0.27, 0.26, 0.2, -5)
        m.box((0.42, 0.26, 0.09), (-0.18, 0, z[3]), black_plastic(), 0.01)
        tin(w - 0.15, 0, z[3], 0.09, 0.19, white)
    else:
        for k in range(3):                        # a row of oil
            m.box((0.09, 0.17, 0.25), (-w + 0.1 + k * 0.105, 0, z[0]), plain(f"can {(red, blue, white)[k][0]}", (red, blue, white)[k], 0.4), 0.015)
            m.rod(0.018, 0.025, (-w + 0.1 + k * 0.105, 0.04, z[0] + 0.249), black_plastic(), sides=12)
        carton(w - 0.18, 0, z[0], 0.26, 0.26, 0.28, 3)
        for k in range(4):                        # boxes with screws in them
            m.box((0.15, 0.24, 0.11), (-w + 0.13 + k * 0.175, 0, z[1]), plain(f"bin {k % 2}", (blue, red)[k % 2], 0.45), 0.012)
        for k, c in enumerate((red, white, green)):
            tin(-w + 0.14 + k * 0.2, 0, z[2], 0.07, 0.16, c)
        carton(-0.05, 0, z[3], 0.4, 0.27, 0.22, -3)


@model("Spare wood", 1, "floor")
def spare_wood(m, v):
    """Lengths of wood standing in a corner."""
    for k in range(7):
        m.box((0.095, 0.022, 1.7 + 0.09 * (k * 5 % 6)), (-0.18 + 0.055 * k, 0.05 - 0.03 * (k % 2), 0.012), pine() if k % 3 else old_wood(), 0.002, turn=(-5 - k % 3, (k * 5 % 4) - 1.5, 0))
