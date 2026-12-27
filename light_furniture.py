"""Lights and big furniture: checklist items 11 to 16."""

import math

from kit import (black_plastic, cardboard, dark_steel, glass, model, oak, old_wood, paint, pine, plain,
                 rubber, scan, steel, white_plastic)


@model("Strip light", 3, "ceiling")
def strip_light(m, v, length=1.25):
    tube = plain("tube light", (1.0, 0.95, 0.86), 0.4, glow=9.0)
    white = paint("batten white", (0.66, 0.66, 0.63), 0.35, 0.45)
    if v == 0:                                   # bare twin batten
        m.box((length, 0.09, 0.055), (0, 0, -0.055), white, 0.004)
        for y in (-0.032, 0.032):
            m.rod(0.013, length - 0.09, (0, y, -0.088), tube, "x", sides=20)
            for x in (-1, 1):
                m.rod(0.0135, 0.02, (x * (length / 2 - 0.036), y, -0.088), steel(), "x", sides=20)
                m.box((0.022, 0.03, 0.05), (x * (length / 2 - 0.016), y, -0.105), white_plastic(), 0.004)
    elif v == 1:                                 # hung on chains with a bent reflector
        drop = 0.42
        for x in (-length * 0.38, length * 0.38):
            links = int(drop / 0.022)
            for k in range(links):
                r, z = 0.0065, -0.004 - k * drop / links
                loop = [(math.cos(a * math.pi / 4) * r, math.sin(a * math.pi / 4) * 0.015) for a in range(9)]
                m.tube([(x + (p if k % 2 else 0), 0 if k % 2 else p, z - 0.011 + q) for p, q in loop],
                       0.0016, steel(), 6, 2)
        shade = paint("reflector", (0.09, 0.16, 0.12), 0.4, 0.6)
        inner = plain("reflector inside", (0.78, 0.78, 0.74), 0.35)
        m.box((length, 0.07, 0.04), (0, 0, -drop - 0.045), shade, 0.004)
        for s in (-1, 1):
            m.box((length, 0.15, 0.0015), (0, s * 0.1, -drop - 0.075), shade, 0, turn=(s * -28, 0, 0))
            m.box((length - 0.004, 0.147, 0.001), (0, s * 0.0992, -drop - 0.0768), inner, 0, turn=(s * -28, 0, 0))
        for y in (-0.03, 0.03):
            m.rod(0.013, length - 0.06, (0, y, -drop - 0.07), tube, "x", sides=20)
        for x in (-1, 1):
            m.box((0.02, 0.1, 0.045), (x * (length / 2 - 0.018), 0, -drop - 0.092), white_plastic(), 0.004)
        m.tube([(length * 0.3, 0, -drop), (length * 0.31, 0.02, -drop * 0.6), (length * 0.33, 0, 0)], 0.003,
               black_plastic(), 8)
    else:                                        # sealed, damp-proof
        grey = plain("sealed light", (0.42, 0.43, 0.43), 0.45)
        m.box((length, 0.12, 0.05), (0, 0, -0.05), grey, 0.012)
        m.box((length - 0.02, 0.105, 0.055), (0, 0, -0.1), plain("light cover", (1.0, 0.96, 0.9), 0.4, glow=3.0), 0.022)
        for k in range(6):
            for s in (-1, 1):
                m.box((0.025, 0.008, 0.045), ((k - 2.5) * length / 6.4, s * 0.06, -0.072), steel(), 0.002)
        m.rod(0.01, 0.03, (length / 2 + 0.012, 0, -0.025), black_plastic(), "x")


@model("Desk lamp", 3, "bench")
def desk_lamp(m, v):
    bulb = plain("lamp bulb", (1.0, 0.75, 0.42), 0.4, glow=14.0)
    paints = (paint("lamp red", (0.38, 0.03, 0.02), 0.3, 0.4), paint("lamp black", (0.02, 0.021, 0.022), 0.35, 0.5),
              paint("lamp cream", (0.55, 0.5, 0.36), 0.35, 0.5))
    colour = paints[v]
    lift = [(0, 0), (0.075, 0), (0.082, 0.004), (0.082, 0.014), (0.074, 0.02), (0.02, 0.026), (0, 0.026)]
    m.lathe([(r * (1.15 if v == 0 else 1), z) for r, z in lift], (0, 0, 0), colour, 48)

    def head(x, z, lean):
        """The shade, its mouth facing down and forward."""
        a = math.radians(lean)
        outside = [(0.014, 0.05), (0.028, 0.045), (0.034, 0.03), (0.036, -0.005), (0.058, -0.04), (0.078, -0.085),
                   (0.0795, -0.087), (0.077, -0.086), (0.057, -0.041), (0.034, -0.004), (0.03, 0.028), (0.0, 0.03)]
        m.lathe(list(reversed(outside)), (x, 0, z), colour, 48, (0, -lean, 0), caps=False)
        m.lathe([(0, -0.062), (0.018, -0.057), (0.029, -0.04), (0.028, -0.02), (0.014, 0.0), (0.013, 0.02), (0, 0.02)],
                (x, 0, z), bulb, 24, (0, -lean, 0))
        return x - 0.05 * math.sin(a), z + 0.05 * math.cos(a)

    if v == 0:                                   # balanced arm with springs
        a, b, c = (0, 0.03), (0.13, 0.27), (-0.15, 0.43)
        m.rod(0.011, 0.03, (0, 0, 0.02), steel())
        for (x0, z0), (x1, z1) in ((a, b), (b, c)):
            for y in (-0.011, 0.011):
                m.tube([(x0, y, z0), (x1, y, z1)], 0.0042, colour, smooth=False)
            dx, dz = (x1 - x0), (z1 - z0)
            turns = [(x0 + dx * (0.08 + 0.3 * t / 80) + 0.0055 * math.cos(t * 1.25),
                      0.0055 * math.sin(t * 1.25), z0 + dz * (0.08 + 0.3 * t / 80)) for t in range(81)]
            m.tube(turns, 0.0011, steel(), 6, smooth=False)
        for x, z in (a, b, c):
            m.rod(0.014, 0.032, (x, 0, z), steel(), "y", bevel=0.003)
        head(c[0] - 0.02, c[1] - 0.045, -20)
        m.tube([(0.02, 0, 0.012), (0.09, 0.03, 0.004), (0.16, 0.1, 0.004), (0.2, 0.2, 0.004)], 0.003, black_plastic())
    elif v == 1:                                 # goose neck
        neck = [(0.02, 0, 0.02), (0.045, 0, 0.13), (0.045, 0, 0.26), (0.0, 0, 0.36), (-0.09, 0, 0.375), (-0.13, 0, 0.33)]
        m.tube(neck, 0.0075, steel(), 14, 12)
        head(-0.145, 0.285, -14)
        m.tube([(0.06, 0, 0.008), (0.13, -0.02, 0.004), (0.19, 0.06, 0.004)], 0.003, black_plastic())
    else:                                        # upright stem
        m.rod(0.006, 0.36, (0.02, 0, 0.02), steel())
        m.rod(0.013, 0.03, (0.02, 0, 0.32), colour, bevel=0.004)
        m.rod(0.005, 0.12, (-0.035, 0, 0.335), steel(), "x")
        head(-0.095, 0.3, -24)
        m.rod(0.006, 0.012, (0.05, -0.03, 0.018), black_plastic())


@model("Bare bulb", 3, "ceiling")
def bare_bulb(m, v):
    drop = (0.7, 0.45, 0.95)[v]
    cord = black_plastic() if v != 2 else plain("red cloth cord", (0.25, 0.03, 0.02), 0.85, bump=0.5, grain=2000)
    m.lathe([(0, -0.028), (0.012, -0.028), (0.038, -0.012), (0.042, 0), (0, 0)], (0, 0, 0),
            (white_plastic(), black_plastic(), steel())[v], 32)
    sway = 0.012
    m.tube([(0, 0, -0.02), (sway, 0, -drop * 0.35), (-sway / 2, 0.004, -drop * 0.7), (0, 0, -drop)], 0.0032, cord)
    m.lathe([(0, 0.0), (0.017, 0.0), (0.019, 0.006), (0.019, 0.042), (0.013, 0.05), (0.005, 0.062), (0, 0.062)][::1],
            (0, 0, -drop - 0.05), (black_plastic(), plain("brass", (0.62, 0.42, 0.16), 0.3, 1.0), black_plastic())[v], 32)
    base = -drop - 0.05
    m.lathe([(0.0125, -0.014), (0.0135, 0.0)], (0, 0, base), steel(), 24)
    long = (1.0, 1.0, 1.35)[v]
    outline = [(0, -0.1), (0.014, -0.0975), (0.0245, -0.088), (0.03, -0.072), (0.028, -0.055), (0.019, -0.034),
               (0.0135, -0.018), (0.0128, -0.012)]
    if v == 0:
        m.lathe([(r, z * long) for r, z in outline], (0, 0, base), plain("frosted bulb", (1.0, 0.8, 0.5), 0.3, glow=22.0),
                32, caps=False)
    else:                                        # clear, with a glowing filament
        m.lathe([(r, z * long) for r, z in outline], (0, 0, base), glass("bulb glass", (1, 0.86, 0.62)), 40, caps=False)
        hot = plain("filament", (1.0, 0.48, 0.12), 0.4, glow=220.0)
        points = []
        for k in range(13):
            a = k * math.pi / 6
            points.append((0.0125 * math.cos(a), 0.0125 * math.sin(a), base + (-0.045 if k % 2 else -0.08) * long))
        m.tube(points, 0.0007, hot, 6, smooth=False)
        m.rod(0.003, 0.03, (0, 0, base - 0.045), glass("bulb glass", (1, 0.86, 0.62)))
    if v == 1:                                   # wire cage
        for k in range(8):
            a = k * math.pi / 4
            c, s = math.cos(a), math.sin(a)
            m.tube([(0.019 * c, 0.019 * s, base + 0.01), (0.034 * c, 0.034 * s, base - 0.025),
                    (0.043 * c, 0.043 * s, base - 0.07), (0.028 * c, 0.028 * s, base - 0.115), (0, 0, base - 0.128)],
                   0.0014, dark_steel(), 6)
        for r, z in ((0.036, -0.03), (0.0435, -0.072)):
            m.tube([(r * math.cos(k * math.pi / 16), r * math.sin(k * math.pi / 16), base + z) for k in range(33)],
                   0.0014, dark_steel(), 6, smooth=False)


@model("Workbench", 3, "floor")
def workbench(m, v):
    if v == 0:                                   # heavy timber with a vice
        w, d, h = 1.7, 0.68, 0.88
        top, leg = oak(), pine()
        for k in range(5):
            m.box((w, d / 5 - 0.002, 0.055), (m.rng.uniform(-0.003, 0.003), (k - 2) * d / 5, h - 0.055), top, 0.004)
        for x in (-1, 1):
            for y in (-1, 1):
                m.box((0.09, 0.09, h - 0.055), (x * (w / 2 - 0.12), y * (d / 2 - 0.08), 0), leg, 0.004)
            m.box((0.045, d - 0.16, 0.11), (x * (w / 2 - 0.12), 0, h - 0.17), leg, 0.003)
            m.box((0.045, d - 0.16, 0.09), (x * (w / 2 - 0.12), 0, 0.13), leg, 0.003)
        for y in (-1, 1):
            m.box((w - 0.2, 0.035, 0.13), (0, y * (d / 2 - 0.05), h - 0.188), leg, 0.003)
        for k in range(4):
            m.box((w - 0.2, 0.12, 0.022), (0, (k - 1.5) * 0.127, 0.22), pine(), 0.003)
        iron = paint("vice blue", (0.03, 0.09, 0.17), 0.45, 0.8)
        x, y, z = -w / 2 + 0.33, -d / 2 + 0.05, h
        m.box((0.13, 0.15, 0.02), (x, y, z), iron, 0.004)
        m.box((0.09, 0.11, 0.075), (x, y + 0.01, z + 0.015), iron, 0.012)
        m.box((0.13, 0.035, 0.05), (x, y - 0.02, z + 0.085), iron, 0.006)
        m.box((0.13, 0.035, 0.05), (x, y - 0.1, z + 0.085), iron, 0.006)
        m.box((0.075, 0.03, 0.07), (x, y - 0.103, z + 0.03), iron, 0.008)
        m.box((0.045, 0.17, 0.035), (x, y - 0.05, z + 0.05), iron, 0.004)
        for s in (-0.037, -0.083):
            m.box((0.125, 0.004, 0.022), (x, y + s - 0.0005, z + 0.108), steel(), 0.0005)
        m.rod(0.012, 0.07, (x, y - 0.155, z + 0.065), steel(), "y")
        m.rod(0.0055, 0.17, (x + 0.02, y - 0.178, z + 0.065), steel(), turn=(0, 62, 0))
        for s in (-1, 1):
            m.rod(0.009, 0.014, (x + 0.02 + s * 0.075, y - 0.178, z + 0.065 + s * 0.04), steel(), turn=(0, 62, 0), bevel=0.004)
    elif v == 1:                                 # steel frame, drawers one side
        w, d, h = 1.5, 0.62, 0.86
        frame = paint("bench grey", (0.12, 0.135, 0.15), 0.42, 0.7)
        red = paint("drawer red", (0.33, 0.025, 0.018), 0.35, 0.65)
        m.box((w, d, 0.036), (0, 0, h - 0.036), scan("plywood", 0.7, value=1.7), 0.002)
        for x in (-1, 1):
            for y in (-1, 1):
                m.box((0.045, 0.045, h - 0.036), (x * (w / 2 - 0.04), y * (d / 2 - 0.04), 0), frame, 0.003)
                m.rod(0.024, 0.012, (x * (w / 2 - 0.04), y * (d / 2 - 0.04), 0), black_plastic())
            m.box((0.03, d - 0.12, 0.045), (x * (w / 2 - 0.04), 0, h - 0.09), frame)
        for y in (-1, 1):
            m.box((w - 0.12, 0.03, 0.045), (0, y * (d / 2 - 0.04), h - 0.09), frame)
        m.box((w - 0.1, d - 0.1, 0.012), (0, 0, 0.16), frame, 0.002)
        x = w / 2 - 0.29
        m.box((0.4, d - 0.09, 0.5), (x, 0.0, h - 0.55), frame, 0.004)
        z = h - 0.085
        for tall in (0.08, 0.1, 0.13, 0.15):
            z -= tall
            m.box((0.385, 0.018, tall - 0.008), (x, -d / 2 + 0.036, z), red, 0.003)
            m.box((0.33, 0.012, 0.012), (x, -d / 2 + 0.024, z + tall - 0.028), steel(), 0.003)
        m.box((w, 0.02, 0.09), (0, d / 2 - 0.01, h), frame, 0.002)
    else:                                        # trestles and a door-sized board
        w, d, h = 1.9, 0.7, 0.8
        m.box((w, d, 0.04), (0, 0, h - 0.04), old_wood(), 0.004)
        for x in (-0.58, 0.58):
            m.box((0.075, d - 0.04, 0.05), (x, 0, h - 0.09), pine(), 0.003)
            for s in (-1, 1):
                for y in (-1, 1):
                    m.box((0.04, 0.06, 0.755), (x + s * 0.09, y * (d / 2 - 0.09), -0.008), pine(), 0.003, turn=(0, -s * 13, 0))
                m.box((0.02, d - 0.14, 0.05), (x + s * 0.137, 0, 0.18), pine(), 0.002, turn=(0, -s * 13, 0))


@model("Metal rack", 3, "floor")
def metal_rack(m, v):
    if v == 0:                                   # grey angle-iron shelving
        w, d, h, levels = 0.95, 0.42, 1.85, 5
        iron = paint("rack grey", (0.27, 0.285, 0.29), 0.4, 0.7)
        for x in (-1, 1):
            for y in (-1, 1):
                px, py = x * w / 2, y * d / 2
                m.box((0.038, 0.002, h), (px - x * 0.019, py, 0), iron, 0)
                m.box((0.002, 0.038, h), (px, py - y * 0.019, 0), iron, 0)
                for k in range(int(h / 0.05)):
                    m.rod(0.004, 0.0006, (px - x * 0.02, py + y * 0.0013, 0.03 + k * 0.05), plain("dark hole", (0.008, 0.008, 0.008), 0.9), "y", sides=8, bevel=0)
        for k in range(levels):
            z = 0.08 + k * (h - 0.12) / (levels - 1)
            m.box((w - 0.006, d - 0.006, 0.0015), (0, 0, z), iron, 0)
            for y in (-1, 1):
                m.box((w - 0.008, 0.0015, 0.035), (0, y * (d / 2 - 0.004), z - 0.034), iron, 0)
            for x in (-1, 1):
                m.box((0.0015, d - 0.01, 0.035), (x * (w / 2 - 0.004), 0, z - 0.034), iron, 0)
                for y in (-1, 1):
                    m.rod(0.006, 0.005, (x * (w / 2 - 0.02), y * (d / 2 + 0.002), z - 0.016), steel(), "y", sides=6)
    elif v == 1:                                 # blue and orange, boards on beams
        w, d, h, levels = 1.3, 0.5, 1.8, 4
        blue = paint("rack blue", (0.025, 0.075, 0.2), 0.4, 0.7)
        orange = paint("rack orange", (0.6, 0.15, 0.015), 0.4, 0.65)
        for x in (-1, 1):
            for y in (-1, 1):
                m.box((0.05, 0.04, h), (x * (w / 2 - 0.025), y * (d / 2 - 0.02), 0), blue, 0.003)
                m.box((0.075, 0.065, 0.005), (x * (w / 2 - 0.025), y * (d / 2 - 0.02), 0), steel(), 0.001)
            for k in range(3):
                angle = 40 if k % 2 else -40
                m.box((0.018, d * 1.15, 0.022), (x * (w / 2 - 0.025), 0, 0.3 + k * 0.52), blue, 0.002, turn=(angle, 0, 0))
        for k in range(levels):
            z = 0.12 + k * (h - 0.25) / (levels - 1)
            for y in (-1, 1):
                m.box((w - 0.1, 0.028, 0.065), (0, y * (d / 2 - 0.02), z), orange, 0.003)
            m.box((w - 0.1, d - 0.05, 0.018), (0, 0, z + 0.058), scan("plywood", 0.7, value=1.5), 0.001)
    else:                                        # chrome wire shelving on castors
        w, d, h, levels = 0.9, 0.38, 1.55, 4
        for x in (-1, 1):
            for y in (-1, 1):
                px, py = x * (w / 2 - 0.015), y * (d / 2 - 0.015)
                m.rod(0.0125, h, (px, py, 0.11), steel())
                m.lathe([(0, 0), (0.011, 0), (0.013, 0.004), (0.01, 0.012), (0, 0.014)], (px, py, h + 0.11), black_plastic(), 20)
                m.rod(0.034, 0.024, (px, py + 0.012, 0.034), rubber(), "y", bevel=0.005)
                m.box((0.042, 0.04, 0.005), (px, py, 0.095), steel(), 0.001)
                for s in (-1, 1):
                    m.box((0.028, 0.003, 0.072), (px, py + 0.012 + s * 0.016, 0.026), steel(), 0.001)
        for k in range(levels):
            z = 0.22 + k * (h - 0.16) / (levels - 1)
            for y in (-1, 1):
                for dz in (0, 0.028):
                    m.rod(0.0032, w - 0.04, (0, y * (d / 2 - 0.015), z - dz), steel(), "x", sides=8)
                zig = [((-0.5 + n / 22) * (w - 0.07), y * (d / 2 - 0.015), z - (0.026 if n % 2 else 0.002)) for n in range(23)]
                m.tube(zig, 0.0018, steel(), 6, smooth=False)
            for x in (-1, 1):
                m.rod(0.0032, d - 0.04, (x * (w / 2 - 0.015), 0, z), steel(), "y", sides=8)
            for n in range(27):
                m.rod(0.0018, d - 0.03, ((n / 26 - 0.5) * (w - 0.06), 0, z + 0.004), steel(), "y", sides=6)
            m.grate((0.03 - w / 2, 0.015 - d / 2), (w / 2 - 0.03, d / 2 - 0.015), z + 0.0058, (w - 0.06) / 26)


@model("Filing cabinet", 3, "floor")
def filing_cabinet(m, v):
    w, d = 0.46, 0.6
    drawers = (4, 2, 3)[v]
    colour = (paint("cabinet green", (0.13, 0.17, 0.13), 0.42, 0.65), paint("cabinet cream", (0.5, 0.46, 0.35), 0.4, 0.5),
              paint("cabinet grey", (0.2, 0.21, 0.225), 0.4, 0.75))[v]
    each = 0.31
    h = drawers * each + 0.06
    m.box((w, d, h - 0.03), (0, 0, 0.03), colour, 0.004)
    m.box((w - 0.03, d - 0.04, 0.03), (0, 0.01, 0), black_plastic(), 0)
    m.box((w - 0.02, 0.002, h - 0.055), (0, -d / 2 - 0.0005, 0.04), plain("dark hole", (0.008, 0.008, 0.008), 0.9), 0)
    card = plain("paper", (0.72, 0.68, 0.56), 0.85)
    for k in range(drawers):
        z = 0.043 + k * each
        out = 0.14 if (v == 0 and k == 2) else 0.0   # one left open
        m.box((w - 0.03, 0.02, each - 0.012), (0, -d / 2 - 0.011 - out, z), colour, 0.003)
        if out:
            for x in (-1, 1):
                m.box((0.002, out, each - 0.09), (x * (w / 2 - 0.03), -d / 2 - out / 2, z + 0.02), colour, 0)
            for n in range(8):
                m.box((w - 0.09, 0.0025, each - 0.07 - m.rng.uniform(0, 0.012)), (0, -d / 2 - out + 0.02 + n * 0.014, z + 0.025),
                      plain("folder", (0.5, 0.36, 0.17), 0.85), 0, turn=(m.rng.uniform(-4, 4), 0, 0))
        front = -d / 2 - 0.021 - out
        m.box((0.105, 0.003, 0.046), (0, front - 0.001, z + 0.2), steel(), 0.001)
        m.box((0.088, 0.001, 0.031), (0, front - 0.003, z + 0.2075), card, 0)
        m.tube([(-0.055, front, z + 0.145), (-0.052, front - 0.026, z + 0.147), (0.052, front - 0.026, z + 0.147),
                (0.055, front, z + 0.145)], 0.0055, steel(), 10, 5)
        m.box((0.016, 0.006, 0.026), (w / 2 - 0.06, front - 0.002, z + 0.21), steel(), 0.002)
    m.rod(0.009, 0.006, (w / 2 - 0.05, -d / 2 - 0.022, h - 0.02), steel(), "y")
    if v == 1:
        for n in range(3):
            m.box((0.32, 0.23, 0.025), (m.rng.uniform(-0.02, 0.02), m.rng.uniform(-0.03, 0.03), h + n * 0.026), cardboard(),
                  0.002, turn=(0, 0, m.rng.uniform(-9, 9)))
