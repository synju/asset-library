"""Things on walls and ceilings: checklist items 31 to 38."""

import math

from mathutils import Matrix

from bench_items import hammer, pliers, saw, screwdriver, spanner, svg, tape_measure, words
from kit import (art, black_plastic, dark_steel, glass, model, oak, paint, pine, plain, scan, steel)


def circle(radius, y, n=48):
    return [(radius * math.cos(2 * math.pi * k / n), y, radius * math.sin(2 * math.pi * k / n)) for k in range(n + 1)]


def dial(back, ink, numbers, size=30):
    marks = "".join(f'<rect x="{98.6 if k % 5 else 97.6}" y="8" width="{2.8 if k % 5 else 4.8}" height="{6 if k % 5 else 12}" fill="{ink}" transform="rotate({k * 6} 100 100)"/>' for k in range(60))
    figures = "".join(words(100 + 68 * math.sin(math.radians(n * 30)), 100 - 68 * math.cos(math.radians(n * 30)) + size * 0.36, size, n, ink)
                      for n in range(1, 13)) if numbers else ""
    return svg(200, 200, f'<rect width="200" height="200" fill="{back}"/>{marks}{figures}')


@model("Clock", 3, "wall")
def clock(m, v):
    if v == 2:                                   # red digital
        m.box((0.36, 0.05, 0.13), (0, -0.025, -0.065), black_plastic(), 0.008)
        lit = {"1": "bc", "0": "abcdef", "4": "bcfg", "7": "abc"}
        where = {"a": "M6 0H34", "b": "M40 6V44", "c": "M40 56V94", "d": "M6 100H34", "e": "M0 56V94", "f": "M0 6V44", "g": "M6 50H34"}
        digits = ""
        for x, n in ((34, "1"), (104, "0"), (196, "4"), (266, "7")):
            for part, path in where.items():
                digits += f'<path d="{path}" transform="translate({x} 22)" stroke="{"#ff2412" if part in lit[n] else "#1c0504"}" stroke-width="10" stroke-linecap="round"/>'
        digits += '<circle cx="170" cy="50" r="6" fill="#ff2412"/><circle cx="170" cy="94" r="6" fill="#ff2412"/>'
        m.card(0.33, 0.1375 * 0.76, (0, -0.0505, 0), art("digital", svg(340, 144, f'<rect width="340" height="144" fill="#0a0303"/>{digits}'), rough=0.2, glow=2.5))
        return
    r = (0.15, 0.2)[v]
    rim = (black_plastic(), paint("clock green", (0.05, 0.11, 0.085), 0.4, 0.9))[v]
    face = (art("dial white", dial("#e6e4dc", "#17181a", True), rough=0.6), art("dial cream", dial("#d8caa2", "#2a1d12", True, 26), rough=0.7))[v]
    m.lathe([(r - 0.006, 0), (r + 0.002, 0), (r + 0.008, 0.012), (r + 0.008, 0.03), (r + 0.002, 0.042), (r - 0.006, 0.044), (r - 0.01, 0.036), (r - 0.01, 0.012)],
            (0, 0, 0), rim, 72, (90, 0, 0))
    m.shape([(r * 0.965 * math.cos(k * math.pi / 32), r * 0.965 * math.sin(k * math.pi / 32)) for k in range(64)], 0.001, (0, -0.0125, 0), black_plastic(), (90, 0, 0), 0)
    m.disc(r * 0.965, (0, -0.0135, 0), face)
    dark = black_plastic() if v == 0 else plain("clock hand", (0.05, 0.02, 0.01), 0.4)
    for angle, long, wide, y in ((305 + 23, r * 0.5, 0.009, -0.017), (276, r * 0.76, 0.006, -0.02)):
        a = math.radians(angle)
        m.box((wide, 0.0012, long * 1.15), (math.sin(a) * long * 0.43, y, math.cos(a) * long * 0.43 - long * 1.15 / 2), dark, 0.0004, turn=(0, angle, 0))
    m.box((0.0022, 0.001, r * 1.0), (math.sin(2.2) * r * 0.32, -0.023, math.cos(2.2) * r * 0.32 - r * 0.5), plain("second hand", (0.6, 0.02, 0.01), 0.4), 0, turn=(0, math.degrees(2.2), 0))
    m.rod(0.006, 0.01, (0, -0.02, 0), dark, "y")
    m.rod(r * 0.965, 0.0015, (0, -0.034, 0), glass("clock glass"), "y", sides=64, bevel=0)


@model("Wall shelf", 3, "wall")
def wall_shelf(m, v):
    """Its top is level with its origin; the double one has a second board above."""
    if v == 0:                                   # thick board on forged brackets
        m.box((1.1, 0.24, 0.032), (0, -0.12, -0.032), oak(), 0.003)
        iron = dark_steel()
        for x in (-0.4, 0.4):
            m.box((0.028, 0.004, 0.19), (x, -0.002, -0.222), iron, 0.001)
            m.box((0.028, 0.2, 0.004), (x, -0.1, -0.036), iron, 0.001)
            m.tube([(x, -0.006, -0.2), (x, -0.06, -0.165), (x, -0.13, -0.1), (x, -0.185, -0.038)], 0.007, iron, 10)
            for z in (-0.08, -0.19):
                m.rod(0.005, 0.003, (x, -0.0055, z), steel(), "y", sides=12)
    elif v == 1:                                 # cubbyholes
        w, h, d, wood = 0.9, 0.34, 0.22, scan("plywood", 0.7, value=1.7)
        for z in (-0.018, -h):
            m.box((w, d, 0.018), (0, -d / 2, z), wood, 0.001)
        for x in (-w / 2 + 0.009, -0.15, 0.15, w / 2 - 0.009):
            m.box((0.018, d, h - 0.018), (x, -d / 2, -h + 0.018 - 0.0001), wood, 0.001)
        m.box((w - 0.01, 0.006, h - 0.01), (0, -0.003, -h + 0.005), wood, 0)
        m.box((0.28, d - 0.01, 0.012), (0.3, -d / 2, -h / 2), wood, 0.001)
    else:                                        # two boards on slotted steel rails
        rail = paint("rail white", (0.6, 0.6, 0.57), 0.4, 0.5)
        for x in (-0.38, 0.38):
            m.box((0.025, 0.012, 0.75), (x, -0.006, -0.25), rail, 0.002)
            for k in range(23):
                for s in (-1, 1):
                    m.box((0.003, 0.001, 0.014), (x + s * 0.005, -0.0122, -0.235 + k * 0.032), plain("dark hole", (0.008, 0.008, 0.008), 0.9), 0)
            for z in (0, 0.36):
                m.shape([(0, 0), (0.2, 0), (0.2, -0.012), (0, -0.055)], 0.004, (x, -0.012, z - 0.022), rail, turn=(90, 0, -90))
        for z in (0, 0.36):
            m.box((1.1, 0.22, 0.02), (0, -0.13, z - 0.021), pine(), 0.002)


@model("Tool board", 3, "wall")
def tool_board(m, v):
    w, h = ((1.1, 0.7), (0.9, 0.6), (1.0, 0.09))[v]

    def hang(tool, x, z, turn=0.0, out=0.02, *more):
        m.place = Matrix.Translation((x, -out, z)) @ Matrix.Rotation(math.radians(turn), 4, "Y")
        tool(m, *more)
        m.place = Matrix.Identity(4)
        if v < 2:
            m.tube([(x, -0.015, z + 0.012), (x, -out - 0.012, z + 0.008), (x, -out - 0.028, z + 0.018)], 0.0022, steel(), 8, 4)

    if v == 0:                                   # steel pegboard
        holes = "".join(f'<circle cx="{12.5 + 25 * i}" cy="{12.5 + 25 * j}" r="3.4" fill="#0c0d0f"/>' for i in range(int(w * 40)) for j in range(int(h * 40)))
        board = art("pegboard", svg(int(w * 1000), int(h * 1000), f'<rect width="1200" height="800" fill="#8d969c"/>{holes}'), width=2200, rough=0.4)
        m.box((w, 0.012, h), (0, -0.007, -h), paint("board grey", (0.27, 0.3, 0.32), 0.4, 0.6), 0.002)
        m.card(w - 0.006, h - 0.006, (0, -0.0134, -h / 2), board)
        hang(saw, -0.42, -0.06)
        hang(hammer, -0.22, -0.09)
        hang(hammer, -0.09, -0.09)
        for k, size in enumerate((1.25, 1.1, 0.95, 0.82, 0.7)):
            hang(spanner, 0.02 + k * 0.05, -0.09, 0, 0.018, size)
        hang(pliers, 0.33, -0.09)
        hang(pliers, 0.44, -0.09)
        for k, colour in enumerate(((0.62, 0.05, 0.02), (0.72, 0.4, 0.01), (0.03, 0.12, 0.4), (0.62, 0.05, 0.021), (0.03, 0.2, 0.06))):
            hang(screwdriver, 0.05 + k * 0.055, -0.4, 0, 0.02, colour)
        hang(tape_measure, 0.42, -0.42)
    elif v == 1:                                 # plywood, a few nails
        m.box((w, 0.018, h), (0, -0.009, -h), scan("plywood", 0.7, value=1.6), 0.002)
        for x in (-1, 1):
            for z in (-0.03, -h + 0.03):
                m.rod(0.005, 0.003, (x * (w / 2 - 0.03), -0.0185, z), steel(), "y", sides=12)
        hang(hammer, -0.33, -0.08, 3)
        hang(saw, -0.17, -0.06, -2)
        hang(pliers, 0.03, -0.1, 4)
        for k, size in enumerate((1.2, 1.0, 0.8)):
            hang(spanner, 0.15 + k * 0.06, -0.1, m.rng.uniform(-3, 3), 0.022, size)
        m.tube([(0.36 + (0.06 + 0.004 * math.sin(k)) * math.cos(k * 0.5), -0.026 - 0.0004 * k, -0.17 + (0.075 + 0.004 * math.sin(k * 1.3)) * math.sin(k * 0.5)) for k in range(52)],
               0.0035, plain("cable blue", (0.02, 0.08, 0.32), 0.5), 8, 3)
        m.rod(0.0022, 0.06, (0.36, -0.045, -0.093), steel(), "y")
    else:                                        # magnetic strip
        m.box((w, 0.018, 0.045), (0, -0.009, -0.045), black_plastic(), 0.003)
        m.box((w - 0.02, 0.003, 0.022), (0, -0.0185, -0.034), steel(), 0.0005)
        for k, size in enumerate((1.2, 1.05, 0.9, 0.75)):
            hang(spanner, -0.43 + k * 0.055, -0.005, m.rng.uniform(-3, 3), 0.0205, size)
        for k, colour in enumerate(((0.62, 0.05, 0.02), (0.72, 0.4, 0.01), (0.03, 0.12, 0.4))):
            m.place = Matrix.Translation((-0.17 + k * 0.06, -0.0205 + 0.0121, -0.25)) @ Matrix.Rotation(math.radians(180), 4, "Y")
            screwdriver(m, colour)
            m.place = Matrix.Identity(4)
        hang(pliers, 0.06, -0.01, 0, 0.0205)
        hang(pliers, 0.16, -0.01, 3, 0.0205)
        hang(hammer, 0.32, -0.01, 0, 0.0205)


def plate(m, w, h, material, thick=0.009):
    m.box((w, thick, h), (0, -thick / 2, -h / 2), material, 0.003)


@model("Light switch", 3, "wall")
def light_switch(m, v):
    white = plain("switch white", (0.7, 0.69, 0.64), 0.3)
    if v < 2:
        plate(m, 0.076, 0.12, white)
        count = (1, 3)[v]
        for k in range(count):
            x = (k - (count - 1) / 2) * 0.0205
            m.box((0.03 if count == 1 else 0.017, 0.007, 0.05), (x, -0.0105, -0.025), white, 0.002, turn=(6 if k % 2 == 0 else -6, 0, 0))
        for z in (-0.049, 0.049):
            m.rod(0.0032, 0.0015, (0, -0.0095, z), steel(), "y", sides=12, bevel=0.0003)
    else:                                        # metal box with a toggle and conduit
        box = paint("switch metal", (0.3, 0.31, 0.32), 0.4, 0.9)
        m.box((0.08, 0.045, 0.1), (0, -0.0225, -0.05), box, 0.005)
        plate_ = steel()
        m.box((0.082, 0.003, 0.102), (0, -0.0465, -0.051), plate_, 0.001)
        m.rod(0.011, 0.008, (0, -0.051, 0), dark_steel(), "y")
        m.rod(0.0042, 0.022, (0, -0.061, 0.006), steel(), turn=(60, 0, 0), top=0.0055)
        for z in (-0.04, 0.04):
            m.rod(0.0035, 0.002, (0, -0.0485, z), steel(), "y", sides=12, bevel=0.0003)
        m.rod(0.013, 0.014, (0, -0.0225, 0.05), dark_steel(), sides=6)
        m.rod(0.01, 0.5, (0, -0.0225, 0.055), steel())
        m.box((0.045, 0.004, 0.018), (0, -0.034, 0.36), steel(), 0.001)


@model("Wall socket", 3, "wall")
def wall_socket(m, v):
    """South African three-pin sockets."""
    white = plain("switch white", (0.7, 0.69, 0.64), 0.3)
    hole = plain("dark hole", (0.008, 0.008, 0.008), 0.9)

    def outlet(x, y, z):
        m.rod(0.0225, 0.0012, (x, y - 0.0004, z), plain("socket well", (0.4, 0.39, 0.36), 0.5), "y", sides=40, bevel=0.0004)
        for dx, dz, r in ((0, 0.0128, 0.0047), (-0.0118, -0.0095, 0.004), (0.0118, -0.0095, 0.004)):
            m.rod(r, 0.0012, (x + dx, y - 0.0012, z + dz), hole, "y", sides=20, bevel=0)

    def rocker(x, y, z, on):
        m.box((0.013, 0.006, 0.02), (x, y - 0.002, z - 0.01), white, 0.0015, turn=(9 if on else -9, 0, 0))
        m.rod(0.0015, 0.0006, (x, y - 0.0055, z + (0.006 if on else -0.006)), plain("switch dot", (0.6, 0.02, 0.01), 0.4), "y", sides=10, bevel=0)

    if v == 0:
        plate(m, 0.12, 0.12, white)
        for s in (-1, 1):
            outlet(s * 0.029, -0.009, -0.014)
            rocker(s * 0.029, -0.009, 0.034, s > 0)
        for x in (-0.053, 0.053):
            m.rod(0.0032, 0.0015, (x, -0.0095, 0), steel(), "y", sides=12, bevel=0.0003)
    elif v == 1:                                 # metal, on the surface, pipe fed
        m.box((0.16, 0.05, 0.1), (0, -0.025, -0.05), paint("switch metal", (0.3, 0.31, 0.32), 0.4, 0.9), 0.005)
        m.box((0.162, 0.003, 0.102), (0, -0.0515, -0.051), steel(), 0.001)
        for s in (-1, 1):
            outlet(s * 0.042, -0.053, -0.012)
            rocker(s * 0.042, -0.053, 0.032, s < 0)
        m.rod(0.013, 0.014, (0, -0.025, 0.05), dark_steel(), sides=6)
        m.rod(0.01, 0.4, (0, -0.025, 0.055), steel())
        m.box((0.045, 0.004, 0.018), (0, -0.036, 0.3), steel(), 0.001)
    else:                                        # one in use
        plate(m, 0.076, 0.12, white)
        outlet(0, -0.009, -0.014)
        rocker(0, -0.009, 0.036, True)
        m.rod(0.021, 0.026, (0, -0.0235, -0.014), black_plastic(), "y", bevel=0.005, top=0.018)
        m.tube([(0, -0.03, -0.03), (0, -0.034, -0.06), (0.004, -0.026, -0.16), (0.02, -0.02, -0.28), (0.012, -0.03, -0.4)], 0.0038, black_plastic(), 10)


@model("Pipe", 3, "ceiling")
def pipe(m, v, length=2.4):
    if v == 0:                                   # copper pair, one turning down
        copper = plain("copper", (0.62, 0.27, 0.13), 0.3, 1.0)
        m.rod(0.011, length, (0, -0.03, -0.045), copper, "x")
        end = length / 2 - 0.35
        m.rod(0.011, end + length / 2, ((end - length / 2) / 2, 0.03, -0.045), copper, "x")
        m.tube([(end, 0.03, -0.045), (end + 0.02, 0.03, -0.047), (end + 0.033, 0.03, -0.06), (end + 0.035, 0.03, -0.08)], 0.0125, copper, 16)
        m.rod(0.011, 0.45, (end + 0.035, 0.03, -0.52), copper)
        for x in (-0.9, -0.1, 0.55):
            for y in (-0.03, 0.03):
                m.box((0.016, 0.03, 0.006), (x, y, -0.006), steel(), 0.001)
                m.rod(0.003, 0.03, (x, y, -0.034), steel(), sides=8)
                m.rod(0.0132, 0.014, (x, y, -0.045), steel(), "x")
        for x in (-0.5, 0.3):
            m.rod(0.0135, 0.05, (x, -0.03, -0.045), copper, "x", bevel=0.003)
    elif v == 1:                                 # grey waste pipe
        grey = plain("pvc grey", (0.32, 0.33, 0.335), 0.42)
        m.rod(0.05, length, (0, 0, -0.1), grey, "x", sides=40)
        for x in (-length / 2 + 0.05, 0.25):
            m.rod(0.057, 0.09, (x, 0, -0.1), grey, "x", sides=40, bevel=0.004)
            m.rod(0.059, 0.012, (x + 0.04, 0, -0.1), black_plastic(), "x", sides=40)
        m.rod(0.057, 0.11, (0.25, 0, -0.235), grey, sides=40, bevel=0.004)
        m.rod(0.05, 0.3, (0.25, 0, -0.5), grey, sides=40)
        for x in (-0.7, 0.75):
            m.tube([(x, 0.0525 * math.cos(k * math.pi / 16), -0.1 + 0.0525 * math.sin(k * math.pi / 16)) for k in range(33)], 0.003, steel(), 6, smooth=False)
            m.rod(0.004, 0.05, (x, 0, -0.05), steel(), sides=10)
    else:                                        # red sprinkler main with a valve
        red = paint("pipe red", (0.36, 0.02, 0.014), 0.4, 0.8)
        m.rod(0.03, length, (0, 0, -0.12), red, "x", sides=36)
        for x in (-0.55, 0.0):
            m.rod(0.054, 0.014, (x - 0.0085, 0, -0.12), red, "x", sides=36)
            m.rod(0.054, 0.014, (x + 0.0085, 0, -0.12), red, "x", sides=36)
            for k in range(6):
                a = k * math.pi / 3
                m.rod(0.0055, 0.046, (x, 0.043 * math.cos(a), -0.12 + 0.043 * math.sin(a)), steel(), "x", sides=6)
        m.rod(0.045, 0.1, (0.55, 0, -0.12), red, "x", bevel=0.012)
        m.rod(0.01, 0.12, (0.55, -0.09, -0.12), steel(), "y")
        m.tube([(0.55 + x, -0.145, -0.12 + z) for x, _, z in circle(0.065, 0, 40)], 0.007, paint("wheel blue", (0.02, 0.07, 0.2), 0.4, 0.8), 10, smooth=False)
        for k in range(4):
            a = k * math.pi / 2 + 0.4
            m.tube([(0.55, -0.145, -0.12), (0.55 + 0.065 * math.cos(a), -0.145, -0.12 + 0.065 * math.sin(a))], 0.005, paint("wheel blue", (0.02, 0.07, 0.2), 0.4, 0.8), 8, smooth=False)
        for x in (-0.95, 0.9):
            m.tube([(x, 0, 0), (x, 0, -0.06), (x, 0.028, -0.1), (x, 0.031, -0.125), (x, 0, -0.153), (x, -0.031, -0.125), (x, -0.028, -0.1), (x, 0, -0.06)], 0.004, steel(), 8)


@model("Duct", 3, "ceiling")
def duct(m, v, length=2.2):
    zinc = scan("rusty_metal_02", 2.5, saturation=0.08, value=0.62, metal=0.9, rough=0.36, bump=0.3)
    if v == 0:                                   # round, spiral seamed, with a grille
        r, z = 0.125, -0.2
        rings = []
        for k in range(int(length / 0.055) + 1):
            x = k * 0.055
            rings += [(r, x + 0.004), (r + 0.003, x + 0.007), (r + 0.003, x + 0.011), (r, x + 0.014)]
        m.lathe([p for p in rings if p[1] <= length], (-length / 2, 0, z), zinc, 56, (0, 90, 0))
        for x in (-length / 2 + 0.03, length / 2 - 0.03, 0.2):
            m.rod(r + 0.008, 0.035, (x, 0, z), zinc, "x", sides=56)
        for x in (-0.6, 0.65):
            m.tube([(x, y, z + dz) for y, _, dz in circle(r + 0.005, 0, 40)], 0.0035, dark_steel(), 6, smooth=False)
            m.rod(0.004, 0.075, (x, 0, -0.075), steel(), sides=10)
        m.box((0.34, 0.02, 0.12), (-0.25, -r - 0.004, z - 0.06), zinc, 0.003)
        for k in range(8):
            m.box((0.3, 0.014, 0.0015), (-0.25, -r - 0.016, z - 0.044 + k * 0.0125), dark_steel(), 0, turn=(35, 0, 0))
    elif v == 1:                                 # square, bolted sections
        w, h = 0.36, 0.24
        m.box((length, w, h), (0, 0, -h - 0.06), zinc, 0.003)
        for x in (-length / 2 + 0.012, 0.0, length / 2 - 0.012):
            m.box((0.024, w + 0.05, h + 0.05), (x, 0, -h - 0.085), zinc, 0.002)
        for x in (-length / 4, length / 4):      # stiffening creases
            for s in (-1, 1):
                m.box((length / 2.3, 0.004, 0.008), (x, -w / 2 - 0.0005, -h / 2 - 0.064), zinc, 0.0015, turn=(0, s * 11, 0))
        for x in (-0.7, 0.5):
            m.box((0.03, w + 0.09, 0.025), (x, 0, -h - 0.086), steel(), 0.001)
            for s in (-1, 1):
                m.rod(0.004, h + 0.09, (x, s * (w / 2 + 0.032), -h - 0.09), steel(), sides=10)
        m.box((0.28, 0.28, 0.025), (0.55, 0, -h - 0.085), paint("vent white", (0.6, 0.6, 0.57), 0.4, 0.5), 0.004)
        for k in range(4):
            s = 0.23 - k * 0.055
            m.box((s, s, 0.008), (0.55, 0, -h - 0.092 - k * 0.004), paint("vent white", (0.6, 0.6, 0.57), 0.4, 0.5) if k % 2 else plain("dark hole", (0.008, 0.008, 0.008), 0.9), 0.001)
    else:                                        # floppy foil hose
        foil = plain("foil hose", (0.62, 0.63, 0.65), 0.28, 1.0, bump=0.8, grain=130)
        r, points, count = 0.075, [], 150
        for k in range(count + 1):
            f = k / count
            sag = 0.09 * math.sin(f * math.pi * 2.0) ** 2
            points.append((f * length - length / 2, 0.05 * math.sin(f * 5), -0.1 - sag))
        m.bellows(points, r, 0.007, foil)
        for f in (0, 0.5, 1):
            k = int(f * count)
            x, y, z = points[k]
            m.tube([(x, y + dy, z + dz) for dy, _, dz in circle(r + 0.009, 0, 40)], 0.004, dark_steel(), 6, smooth=False)
            m.rod(0.0025, -z - r, (x, y, z + r), steel(), sides=8)


@model("Hanging cable", 3, "ceiling")
def hanging_cable(m, v):
    if v == 0:                                   # drapes between hooks
        for n, (colour, thick, dip) in enumerate(((black_plastic(), 0.006, 0.22), (plain("cable orange", (0.72, 0.13, 0.008), 0.45), 0.0045, 0.32), (plain("cable grey", (0.3, 0.3, 0.3), 0.5), 0.005, 0.16))):
            points = []
            for span in range(2):
                for k in range(12):
                    f = k / 12
                    points.append(((span + f - 1) * 1.1, 0.006 * (n - 1) + 0.03 * (n - 1) * math.sin(math.pi * f), -0.028 - n * 0.004 - dip * (1.0, 0.7)[span] * 4 * f * (1 - f)))
            points.append((1.1, 0.006 * (n - 1), -0.03))
            m.tube(points, thick, colour, 10, 4)
        for x in (-1.1, 0, 1.1):
            m.rod(0.0035, 0.012, (x, 0, -0.012), steel(), sides=10)
            m.tube([(x, 0, -0.01), (x, 0.018, -0.022), (x, 0.012, -0.045), (x, -0.012, -0.046), (x, -0.019, -0.026)], 0.0032, steel(), 8)
    elif v == 1:                                 # a coil on a hook, one end trailing
        m.tube([(0, 0, 0), (0, 0, -0.03), (0, 0.022, -0.05), (0, 0.0, -0.075), (0, -0.022, -0.055)], 0.004, steel(), 10)
        points = []
        for k in range(180):
            a = k * 2 * math.pi / 22
            rx, rz = 0.1 + 0.012 * math.sin(k * 0.23), 0.17 + 0.016 * math.sin(k * 0.17)
            points.append((rx * math.sin(a), 0.014 * math.sin(k * 0.41), -0.068 - rz + rz * math.cos(a)))
        x, _, z = points[-1]
        points += [(x + 0.02, 0.03, z - 0.12), (x - 0.015, 0.035, z - 0.42), (x + 0.02, 0.03, z - 0.7)]
        m.tube(points, 0.0045, plain("cable grey", (0.3, 0.3, 0.3), 0.5), 8, 3)
    else:                                        # power drop on a curly lead
        m.lathe([(0, -0.03), (0.03, -0.03), (0.036, -0.02), (0.036, 0), (0, 0)], (0, 0, 0), black_plastic(), 32)
        yellow = plain("tape yellow", (0.72, 0.42, 0.01), 0.35)
        points = [(0, 0, -0.02), (0, 0, -0.2)]
        points += [(0.017 * math.cos(k * math.pi / 5), 0.017 * math.sin(k * math.pi / 5), -0.22 - k * 0.0022) for k in range(200)]
        points += [(0, 0, -0.69), (0, 0, -0.78)]
        m.tube(points, 0.0038, yellow, 8, 2)
        m.box((0.06, 0.05, 0.11), (0, 0, -0.89), yellow, 0.01)
        m.rod(0.02, 0.004, (0, -0.025, -0.835), black_plastic(), "y")
        m.rod(0.012, 0.02, (0, 0, -0.785), black_plastic(), bevel=0.003)
