"""More shapes for lights and big furniture."""

import math

from kit import (black_plastic, dark_steel, glass, model, oak, paint, pine, plain, rubber, scan, steel, white_plastic)

BRASS = ("brass", (0.62, 0.42, 0.16), 0.3, 1.0)


def loop(radius, z, n=40, x=0.0, y=0.0):
    return [(x + radius * math.cos(2 * math.pi * k / n), y + radius * math.sin(2 * math.pi * k / n), z) for k in range(n + 1)]


@model("Strip light", 5, "ceiling")
def more_strips(m, v):
    glow = plain("tube light", (1.0, 0.95, 0.86), 0.4, glow=9.0)
    if v == 0:                                   # one tube in a wire guard
        m.box((1.55, 0.05, 0.05), (0, 0, -0.05), paint("batten white", (0.66, 0.66, 0.63), 0.35, 0.45), 0.004)
        m.rod(0.013, 1.46, (0, 0, -0.082), glow, "x", sides=20)
        for x in (-1, 1):
            m.box((0.022, 0.032, 0.05), (x * 0.745, 0, -0.1), white_plastic(), 0.004)
        for k in range(17):
            x = -0.72 + k * 0.09
            m.tube([(x, -0.03, -0.045), (x, -0.045, -0.085), (x, -0.025, -0.118), (x, 0.025, -0.118), (x, 0.045, -0.085), (x, 0.03, -0.045)], 0.0014, steel(), 6)
        for y in (-0.035, 0, 0.035):
            m.rod(0.0014, 1.46, (0, y, -0.1185), steel(), "x", sides=6)
    elif v == 1:                                 # square office panel
        m.box((0.6, 0.6, 0.02), (0, 0, -0.02), white_plastic(), 0.002)
        m.box((0.565, 0.565, 0.003), (0, 0, -0.0215), plain("light panel", (1.0, 0.97, 0.92), 0.4, glow=4.0), 0)
    elif v == 2:                                 # round sealed ship's light
        cast = paint("bulkhead", (0.27, 0.285, 0.29), 0.45, 0.8)
        m.lathe([(0, -0.045), (0.1, -0.045), (0.115, -0.035), (0.12, -0.01), (0.12, 0), (0, 0)], (0, 0, 0), cast, 48)
        m.lathe([(0, -0.1), (0.045, -0.095), (0.08, -0.075), (0.092, -0.045), (0, -0.045)], (0, 0, 0), plain("light cover", (1.0, 0.96, 0.9), 0.4, glow=6.0), 48)
        for k in range(4):
            a = k * math.pi / 4
            c, s = math.cos(a), math.sin(a)
            m.tube([(t * c, t * s, z) for t, z in ((-0.104, -0.045), (-0.092, -0.078), (-0.05, -0.105), (0, -0.112), (0.05, -0.105), (0.092, -0.078), (0.104, -0.045))], 0.0032, cast, 8)
        m.tube(loop(0.077, -0.092), 0.0032, cast, 8, smooth=False)
    elif v == 3:                                 # track with three spots
        m.box((1.2, 0.034, 0.02), (0, 0, -0.02), black_plastic(), 0.002)
        for x, tip, spin in ((-0.42, 38, 20), (0.0, 25, -65), (0.42, 42, 150)):
            m.rod(0.009, 0.05, (x, 0, -0.068), black_plastic())
            a, b = math.radians(tip), math.radians(spin)
            m.lathe([(0, 0.055), (0.03, 0.05), (0.034, 0.04), (0.036, -0.055), (0.03, -0.055), (0.028, -0.045), (0, -0.045)][::-1], (x, 0, -0.1), black_plastic(), 32, (0, tip, spin))
            down = (-math.sin(a) * math.cos(b), -math.sin(a) * math.sin(b), -math.cos(a))
            m.rod(0.027, 0.002, [p + d * 0.0465 for p, d in zip((x, 0, -0.1), down)], plain("spot light", (1.0, 0.86, 0.66), 0.4, glow=25.0), turn=(0, tip, spin), bevel=0)
    else:                                        # factory bell shade
        shade = paint("bell green", (0.05, 0.11, 0.085), 0.3, 0.9)
        m.tube([(0, 0, 0), (0, 0, -0.45)], 0.009, dark_steel(), 12, smooth=False)
        m.lathe([(0, 0), (0.05, 0), (0.05, -0.012), (0, -0.012)][::-1], (0, 0, 0), dark_steel(), 32)
        out = [(0.03, 0.02), (0.045, 0.0), (0.05, -0.04), (0.09, -0.075), (0.16, -0.11), (0.205, -0.17), (0.208, -0.175), (0.203, -0.174), (0.157, -0.114), (0.087, -0.08), (0.046, -0.044), (0, -0.04)]
        m.lathe(out[::-1], (0, 0, -0.45), shade, 56, caps=False)
        m.lathe([(0, -0.165), (0.025, -0.158), (0.038, -0.135), (0.036, -0.105), (0.016, -0.07), (0, -0.07)], (0, 0, -0.45), plain("bell bulb", (1.0, 0.85, 0.62), 0.4, glow=20.0), 28)


@model("Desk lamp", 4, "bench")
def more_desk_lamps(m, v):
    bulb = plain("lamp bulb", (1.0, 0.75, 0.42), 0.4, glow=14.0)
    if v == 0:                                   # banker's lamp
        brass = plain(*BRASS)
        m.lathe([(0, 0), (0.085, 0), (0.09, 0.008), (0.08, 0.02), (0.03, 0.03), (0.012, 0.045), (0.009, 0.1), (0.014, 0.12), (0.008, 0.14), (0.007, 0.3), (0, 0.3)], (0, 0, 0), brass, 40)
        shade = plain("bank green", (0.0, 0.1, 0.035), 0.15, coat=0.7)
        half = [(0.06 * math.cos(math.pi * k / 14), 0.06 * math.sin(math.pi * k / 14)) for k in range(15)]
        inner = [(x * 0.94, y * 0.94) for x, y in reversed(half)]
        m.shape(half + inner, 0.24, (0, 0, 0.29), shade, turn=(90, 0, 90), bevel=0.001)
        m.rod(0.012, 0.13, (0, 0, 0.315), bulb, "x")
        for x in (-1, 1):
            m.rod(0.006, 0.02, (x * 0.125, 0, 0.318), brass, "x")
        m.tube([(0.0, 0, 0.318), (0.0, 0, 0.352)], 0.005, brass, 10, smooth=False)
        m.tube([(0.03, -0.02, 0.29), (0.031, -0.021, 0.2)], 0.0012, brass, 6, smooth=False)
    elif v == 1:                                 # flat LED bar
        body = plain("lamp shell", (0.42, 0.42, 0.41), 0.35)
        m.rod(0.08, 0.014, (0, 0, 0), body, sides=56)
        m.box((0.02, 0.012, 0.36), (0.035, 0, 0.008), body, 0.004, turn=(0, -8, 0))
        m.rod(0.013, 0.03, (0.009, 0, 0.37), body, "y")
        m.box((0.34, 0.036, 0.012), (-0.15, 0, 0.37), body, 0.004, turn=(0, 5, 0))
        m.box((0.28, 0.024, 0.002), (-0.165, 0, 0.3695), plain("led bar", (1.0, 0.97, 0.92), 0.4, glow=14.0), 0, turn=(0, 5, 0))
    elif v == 2:                                 # mushroom
        cream = plain("mushroom", (0.72, 0.42, 0.18), 0.25, coat=0.6)
        m.lathe([(0, 0), (0.06, 0), (0.063, 0.006), (0.045, 0.03), (0.022, 0.09), (0.02, 0.15), (0.035, 0.17), (0, 0.17)], (0, 0, 0), cream, 40)
        m.lathe([(0.1, 0.0), (0.118, 0.005), (0.11, 0.04), (0.08, 0.075), (0.04, 0.095), (0, 0.1)], (0, 0, 0.165), cream, 48, caps=False)
        m.lathe([(0, 0), (0.03, 0.0), (0.036, 0.025), (0.025, 0.05), (0, 0.055)], (0, 0, 0.172), bulb, 28)
    else:                                        # clip-on with a bare neck
        clip, neck = black_plastic(), steel()
        for s in (-1, 1):
            m.box((0.085, 0.03, 0.008), (0.03, 0, 0.026 + s * 0.017), clip, 0.003, turn=(0, s * 9, 0))
        m.rod(0.011, 0.04, (0.02, 0, 0.026), steel(), "y")
        m.tube([(-0.0, 0, 0.045), (-0.02, 0, 0.12), (0.02, 0, 0.2), (-0.02, 0, 0.27), (-0.09, 0, 0.29)], 0.006, neck, 12, 10)
        shade = paint("clip shade", (0.62, 0.36, 0.02), 0.35, 0.7)
        m.lathe([(0, 0.05), (0.022, 0.048), (0.026, 0.02), (0.058, -0.045), (0.056, -0.045), (0.024, 0.018), (0, 0.018)][::-1], (-0.12, 0, 0.27), shade, 40, (0, 40, 0), caps=False)
        m.lathe([(0, -0.032), (0.018, -0.026), (0.024, -0.008), (0.012, 0.018), (0, 0.018)], (-0.12, 0, 0.27), bulb, 24, (0, 40, 0))


@model("Bare bulb", 4, "ceiling")
def more_bulbs(m, v):
    if v == 3:                                   # a string of small ones
        cord = black_plastic()
        points = [((k / 24 - 0.5) * 2.4, 0, -0.03 - 0.26 * (1 - (2 * ((k / 8) % 1) - 1) ** 2) * (0.8 + 0.2 * (k // 8))) for k in range(25)]
        points[-1] = (1.2, 0, -0.03)
        m.tube(points, 0.0035, cord, 8, 4)
        warm = plain("string bulb", (1.0, 0.68, 0.32), 0.3, glow=26.0)
        for k in range(2, 24, 2):
            x, y, z = points[k]
            m.rod(0.011, 0.034, (x, y, z - 0.036), cord)
            m.lathe([(0, -0.055), (0.014, -0.05), (0.022, -0.034), (0.019, -0.015), (0.01, 0)], (x, y, z - 0.034), warm, 20)
        for x in (-1.2, -0.4, 0.4, 1.2):
            m.rod(0.003, 0.03, (x, 0, -0.03), steel(), sides=8)
        return
    drop = (0.6, 0.8, 0.5)[v]
    m.lathe([(0, -0.025), (0.04, -0.022), (0.044, 0), (0, 0)], (0, 0, 0), (plain(*BRASS), white_plastic(), black_plastic())[v], 32)
    m.tube([(0, 0, -0.02), (0.008, 0, -drop * 0.5), (0, 0, -drop)], 0.0032, (black_plastic(), white_plastic(), plain("twisted flex", (0.3, 0.2, 0.08), 0.8, bump=1.0, grain=1500))[v], 10)
    if v == 0:                                   # large globe
        m.rod(0.021, 0.055, (0, 0, -drop - 0.05), plain(*BRASS), bevel=0.004)
        m.lathe([(0, -0.13), (0.036, -0.122), (0.06, -0.095), (0.0655, -0.065), (0.055, -0.03), (0.03, -0.008), (0.016, 0)], (0, 0, -drop - 0.05), plain("globe bulb", (1.0, 0.82, 0.55), 0.3, glow=9.0), 48)
    elif v == 1:                                 # low-energy spiral
        m.lathe([(0.012, 0.055), (0.022, 0.045), (0.024, 0.0), (0.019, -0.022), (0, -0.022)][::-1], (0, 0, -drop - 0.05), white_plastic(), 32)
        tube = plain("spiral bulb", (1.0, 0.93, 0.82), 0.3, glow=14.0)
        m.tube([((0.026 - 0.00004 * k) * math.cos(k * 0.42), (0.026 - 0.00004 * k) * math.sin(k * 0.42), -drop - 0.078 - 0.0011 * k) for k in range(62)], 0.0055, tube, 10, 2)
    else:                                        # enamel shade
        enamel = paint("enamel shade", (0.06, 0.12, 0.2), 0.25, 0.8)
        m.lathe([(0, 0.0), (0.024, 0.0), (0.03, -0.01), (0.033, -0.04), (0.08, -0.06), (0.17, -0.1), (0.172, -0.104), (0.167, -0.104), (0.078, -0.065), (0.03, -0.045), (0, -0.04)][::-1], (0, 0, -drop + 0.01), enamel, 56, caps=False)
        m.lathe([(0, -0.115), (0.02, -0.11), (0.031, -0.088), (0.027, -0.066), (0.013, -0.04), (0, -0.04)], (0, 0, -drop + 0.01), plain("shade bulb", (1.0, 0.8, 0.5), 0.3, glow=22.0), 28)


@model("Workbench", 4, "floor")
def more_benches(m, v):
    if v == 0:                                   # cupboards below, board and shelf behind
        w, d, h = 1.6, 0.6, 0.9
        colour = paint("cupboard blue", (0.055, 0.12, 0.17), 0.42, 0.6, under=(0.32, 0.21, 0.12), under_metal=0)
        m.box((w - 0.04, d - 0.06, h - 0.14), (0, 0.02, 0.09), colour, 0.003)
        m.box((w - 0.1, d - 0.14, 0.09), (0, 0.03, 0), black_plastic(), 0)
        m.box((w, d, 0.045), (0, 0, h - 0.045), oak(), 0.003)
        for k in range(4):
            x = (k - 1.5) * (w - 0.06) / 4
            m.box(((w - 0.06) / 4 - 0.008, 0.018, h - 0.34), (x, -d / 2 + 0.042, 0.1), colour, 0.003)
            m.box(((w - 0.06) / 4 - 0.008, 0.018, 0.14), (x, -d / 2 + 0.042, h - 0.225), colour, 0.003)
            for z in (h - 0.36, h - 0.15):
                m.rod(0.011, 0.024, (x + (0.09 if z < h - 0.3 else 0) * (1 if k % 2 == 0 else -1), -d / 2 + 0.022, z), plain(*BRASS), "y", bevel=0.004)
        m.box((w, 0.018, 0.55), (0, d / 2 - 0.009, h), scan("plywood", 0.7, value=1.7), 0.002)
        m.box((w, 0.16, 0.022), (0, d / 2 - 0.09, h + 0.55), oak(), 0.002)
        for x in (-w / 2 + 0.012, w / 2 - 0.012):
            m.box((0.022, 0.15, 0.55), (x, d / 2 - 0.09, h), oak(), 0.002)
    elif v == 1:                                 # folding clamp bench
        frame = plain("fold frame", (0.02, 0.02, 0.022), 0.45, 0.3)
        w, h = 0.68, 0.76
        for y in (-0.085, 0.085):
            m.box((w, 0.15, 0.028), (0, y, h - 0.028), scan("plywood", 0.7, value=1.4), 0.003)
            for k in range(8):
                m.rod(0.009, 0.0008, ((k - 3.5) * 0.085, y, h - 0.0003), plain("dark hole", (0.008, 0.008, 0.008), 0.9), sides=16, bevel=0)
        for x in (-1, 1):
            m.box((0.04, 0.33, 0.05), (x * 0.27, 0, h - 0.078), frame, 0.003)
            m.tube([(x * 0.3, -0.24, 0.012), (x * 0.27, 0.12, h - 0.07)], 0.015, frame, 4, smooth=False)
            m.tube([(x * 0.3, 0.24, 0.012), (x * 0.27, -0.12, h - 0.07)], 0.015, frame, 4, smooth=False)
            for y in (-0.24, 0.24):
                m.box((0.05, 0.05, 0.02), (x * 0.3, y, 0), rubber(), 0.005)
            m.rod(0.009, 0.1, (x * 0.27, -0.2, h - 0.055), steel(), "y")
            m.rod(0.007, 0.07, (x * 0.27, -0.25, h - 0.055), plain("tool shell", (0.72, 0.16, 0.01), 0.4), "x", bevel=0.003)
        for y in (-0.24, 0.24):
            m.box((0.6, 0.02, 0.05), (0, y * 0.72, 0.2), frame, 0.002)
        m.box((0.6, 0.1, 0.02), (0, -0.2, 0.18), plain("tool shell", (0.72, 0.16, 0.01), 0.4), 0.003)
    elif v == 2:                                 # welding table, thick steel
        plate = scan("rusty_metal_02", 2.0, saturation=0.3, value=0.45, metal=0.8, rough=0.45)
        w, d, h = 1.3, 0.75, 0.85
        m.box((w, d, 0.018), (0, 0, h - 0.018), plate, 0.002)
        iron = paint("weld frame", (0.03, 0.032, 0.036), 0.5, 1.2)
        for x in (-1, 1):
            for y in (-1, 1):
                m.box((0.06, 0.06, h - 0.05), (x * (w / 2 - 0.07), y * (d / 2 - 0.07), 0.03), iron, 0.003)
                m.rod(0.035, 0.012, (x * (w / 2 - 0.07), y * (d / 2 - 0.07), 0), steel())
                m.rod(0.012, 0.03, (x * (w / 2 - 0.07), y * (d / 2 - 0.07), 0.01), steel())
            m.box((0.05, d - 0.2, 0.05), (x * (w / 2 - 0.07), 0, 0.22), iron, 0.003)
            m.box((0.05, d - 0.2, 0.05), (x * (w / 2 - 0.07), 0, h - 0.075), iron, 0.003)
        for y in (-1, 1):
            m.box((w - 0.2, 0.05, 0.05), (0, y * (d / 2 - 0.07), h - 0.075), iron, 0.003)
        m.box((w - 0.2, 0.05, 0.05), (0, 0, 0.22), iron, 0.003)
        for k in range(7):
            m.rod(0.008, w - 0.2, (0, (k - 3) * 0.07, 0.28), steel(), "x", sides=10)
    else:                                        # rolling cart with an edge
        w, d, h = 0.95, 0.5, 0.88
        body = paint("cart red", (0.36, 0.028, 0.02), 0.35, 0.8)
        for z in (0.16, 0.5, h - 0.05):
            m.box((w, d, 0.004), (0, 0, z), body, 0)
            for s in (-1, 1):
                m.box((w, 0.004, 0.05), (0, s * d / 2, z), body, 0.001)
                m.box((0.004, d, 0.05), (s * w / 2, 0, z), body, 0.001)
        m.box((w - 0.012, d - 0.012, 0.005), (0, 0, h - 0.046), rubber(), 0)
        for x in (-1, 1):
            for y in (-1, 1):
                m.box((0.035, 0.035, h - 0.12), (x * (w / 2 - 0.019), y * (d / 2 - 0.019), 0.11), body, 0.002)
                m.rod(0.05, 0.028, (x * (w / 2 - 0.03), y * (d / 2 - 0.04), 0.05), rubber(), "y", bevel=0.006)
                m.box((0.05, 0.045, 0.01), (x * (w / 2 - 0.03), y * (d / 2 - 0.04), 0.102), steel(), 0.001)
        m.tube([(-w / 2, -d / 2 + 0.05, h - 0.03), (-w / 2 - 0.09, -d / 2 + 0.05, h + 0.02), (-w / 2 - 0.09, d / 2 - 0.05, h + 0.02), (-w / 2, d / 2 - 0.05, h - 0.03)], 0.011, steel(), 12, 5)


@model("Metal rack", 4, "floor")
def more_racks(m, v):
    if v == 0:                                   # small parts bins
        w, h = 0.95, 1.5
        frame = paint("rack grey", (0.27, 0.285, 0.29), 0.4, 0.7)
        for x in (-1, 1):
            m.box((0.04, 0.04, h), (x * (w / 2 - 0.02), 0.09, 0), frame, 0.002)
            m.box((0.045, 0.42, 0.04), (x * (w / 2 - 0.02), 0, 0), frame, 0.003)
        colours = [plain(f"parts bin {k}", c, 0.4, bump=0.1) for k, c in enumerate(((0.02, 0.12, 0.42), (0.6, 0.02, 0.012), (0.72, 0.42, 0.01)))]
        z, row = 0.2, 0
        while z < h - 0.05:
            size = (0.17, 0.13, 0.11)[min(row // 2, 2)]
            m.box((w - 0.04, 0.012, 0.05), (0, 0.065, z + size * 0.55), frame, 0.001)
            many = int((w - 0.08) / (size * 0.95))
            for k in range(many):
                x, wide, long, tall = (k - (many - 1) / 2) * (w - 0.08) / many, (w - 0.08) / many - 0.008, size * 1.3, size * 0.75
                skin = colours[row // 2 % 3]
                side = [(0, 0), (long, 0), (long + 0.02, tall * 0.5), (long * 0.72, tall * 0.55), (long * 0.6, tall), (0, tall)]
                for s in (-1, 1):
                    m.shape([(-p, q) for p, q in side][::-1], 0.003, (x + s * (wide / 2 - 0.0015), 0.055, z), skin, turn=(90, 0, 90), bevel=0)
                m.box((wide, long, 0.003), (x, 0.055 - long / 2, z), skin, 0)
                m.box((wide, 0.003, tall), (x, 0.0535, z), skin, 0)
                m.box((wide, 0.003, tall * 0.52), (x, 0.055 - long - 0.01, z), skin, 0, turn=(math.degrees(math.atan2(0.02, tall * 0.5)), 0, 0))
            z += size + 0.03
            row += 1
    elif v == 1:                                 # heavy wooden shelving
        w, d, h = 1.4, 0.45, 1.75
        for x in (-1, 0, 1):
            for y in (-1, 1):
                m.box((0.045, 0.07, h), (x * (w / 2 - 0.0225), y * (d / 2 - 0.035), 0), pine(), 0.003)
        for k in range(4):
            z = 0.12 + k * 0.51
            for y in (-1, 1):
                m.box((w, 0.035, 0.07), (0, y * (d / 2 - 0.0525) * 0.72, z), pine(), 0.002)
            for n in range(3):
                m.box((w - 0.1, d / 3 - 0.004, 0.02), (0, (n - 1) * d / 3, z + 0.07), scan("plywood", 0.7, value=1.1), 0.002)
    elif v == 2:                                 # low stainless unit
        w, d, h = 1.2, 0.5, 0.95
        shine = plain("brushed steel", (0.5, 0.5, 0.51), 0.33, 1.0)
        for x in (-1, 1):
            for y in (-1, 1):
                m.rod(0.019, h, (x * (w / 2 - 0.03), y * (d / 2 - 0.03), 0), shine)
        for z in (0.18, 0.55, h - 0.02):
            m.box((w, d, 0.022), (0, 0, z), shine, 0.005)
    else:                                        # rack for lengths of pipe and timber
        w, h = 1.6, 1.6
        frame = paint("arm yellow", (0.62, 0.36, 0.02), 0.42, 0.9)
        for x in (-0.55, 0.55):
            m.box((0.06, 0.06, h), (x, 0.15, 0), frame, 0.003)
            m.box((0.06, 0.55, 0.05), (x, -0.05, 0), frame, 0.003)
            for z in (0.35, 0.75, 1.15):
                m.box((0.04, 0.34, 0.04), (x, -0.04, z), frame, 0.002, turn=(-3, 0, 0))
                m.box((0.04, 0.012, 0.045), (x, -0.205, z + 0.012), frame, 0.001)
        m.box((1.1, 0.04, 0.05), (0, 0.15, h - 0.2), frame, 0.002)
        for k in range(5):
            m.rod(0.021 - 0.002 * k, 1.75 - 0.08 * k, (0.02 * k, 0.09 - 0.05 * k, 0.41 + 0.0), steel(), "x")
        for k in range(4):
            m.box((1.8, 0.075, 0.032), (0.03 * (k % 2), 0.07 - 0.078 * (k % 3), 0.792 + (0.033 if k == 3 else 0)), pine(), 0.002)
        for k in range(4):
            m.rod(0.0165, 1.6, (0, 0.09 - 0.046 * k, 1.208), plain("copper", (0.62, 0.27, 0.13), 0.3, 1.0), "x")


@model("Filing cabinet", 5, "floor")
def more_cabinets(m, v):
    dark = plain("dark hole", (0.008, 0.008, 0.008), 0.9)
    if v == 0:                                   # tall two-door steel cupboard
        w, d, h = 0.9, 0.42, 1.8
        colour = paint("cupboard grey", (0.2, 0.21, 0.225), 0.4, 0.8)
        m.box((w, d, h - 0.06), (0, 0, 0.06), colour, 0.004)
        m.box((w - 0.05, d - 0.05, 0.06), (0, 0, 0), black_plastic(), 0)
        m.box((w - 0.03, 0.002, h - 0.1), (0, -d / 2 - 0.0005, 0.08), dark, 0)
        for s in (-1, 1):
            m.box((w / 2 - 0.02, 0.016, h - 0.11), (s * (w / 4 - 0.004), -d / 2 - 0.009, 0.085), colour, 0.003)
            for k in range(5):
                m.box((0.18, 0.002, 0.006), (s * w / 4, -d / 2 - 0.0175, h - 0.2 - k * 0.022), dark, 0)
        m.box((0.02, 0.012, 0.13), (0.03, -d / 2 - 0.022, h * 0.5), steel(), 0.004)
    elif v == 1:                                 # roller tool chest
        w, d = 0.7, 0.46
        colour = paint("chest red", (0.36, 0.028, 0.02), 0.32, 0.7)
        m.box((w, d, 0.72), (0, 0, 0.13), colour, 0.005)
        m.box((w - 0.03, 0.002, 0.69), (0, -d / 2 - 0.0005, 0.145), dark, 0)
        z = 0.84
        for tall in (0.07, 0.07, 0.07, 0.1, 0.1, 0.13, 0.13):
            z -= tall + 0.002
            m.box((w - 0.05, 0.016, tall - 0.006), (0, -d / 2 - 0.009, z), colour, 0.003)
            m.box((w - 0.06, 0.012, 0.014), (0, -d / 2 - 0.02, z + tall - 0.024), steel(), 0.004)
        m.box((w, d, 0.02), (0, 0, 0.85), rubber(), 0.004)
        m.tube([(w / 2, -0.16, 0.76), (w / 2 + 0.06, -0.16, 0.78), (w / 2 + 0.06, 0.16, 0.78), (w / 2, 0.16, 0.76)], 0.011, steel(), 12, 5)
        for x in (-1, 1):
            for y in (-1, 1):
                m.rod(0.052, 0.032, (x * (w / 2 - 0.08), y * (d / 2 - 0.07), 0.052), rubber(), "y", bevel=0.006)
                m.box((0.06, 0.05, 0.026), (x * (w / 2 - 0.08), y * (d / 2 - 0.07), 0.105), steel(), 0.002)
    elif v == 2:                                 # three lockers
        w, d, h = 0.9, 0.45, 1.75
        for k in range(3):
            colour = paint(f"locker {k}", ((0.09, 0.24, 0.22), (0.5, 0.46, 0.35), (0.12, 0.2, 0.3))[k], 0.42, 0.9)
            x = (k - 1) * 0.3
            m.box((0.299, d, h), (x, 0, 0), paint("locker shell", (0.27, 0.285, 0.29), 0.42, 0.6), 0.002)
            m.box((0.277, 0.014, h - 0.11), (x, -d / 2 - 0.008, 0.08), colour, 0.003)
            for z in (0.16, h - 0.24):
                for n in range(5):
                    m.box((0.12, 0.0015, 0.006), (x, -d / 2 - 0.0155, z + n * 0.02), dark, 0)
            m.box((0.016, 0.014, 0.08), (x + 0.11, -d / 2 - 0.02, h * 0.52), steel(), 0.004)
            m.box((0.07, 0.002, 0.03), (x, -d / 2 - 0.0155, h - 0.32), plain("paper", (0.72, 0.68, 0.56), 0.85), 0)
    elif v == 3:                                 # wide wooden drawers
        w, d, h, wood = 0.95, 0.5, 0.78, oak()
        m.box((w, d, 0.025), (0, 0, h - 0.025), wood, 0.004)
        for s in (-1, 1):
            m.box((0.022, d - 0.02, h - 0.025), (s * (w / 2 - 0.02), 0.005, 0), wood, 0.002)
        m.box((w - 0.05, 0.012, h - 0.06), (0, d / 2 - 0.02, 0.03), wood, 0)
        m.box((w - 0.06, d - 0.05, h - 0.12), (0, 0.01, 0.07), pine(), 0)
        for k in range(4):
            for s in (-1, 1):
                z = 0.075 + k * 0.168
                m.box((w / 2 - 0.034, 0.02, 0.16), (s * (w / 4 - 0.012), -d / 2 + 0.018, z), wood, 0.004)
                m.tube([(s * (w / 4 - 0.012) + x, y, z + zz) for x, y, zz in ((-0.035, -d / 2 + 0.008, 0.09), (-0.033, -d / 2 - 0.012, 0.075), (0.033, -d / 2 - 0.012, 0.075), (0.035, -d / 2 + 0.008, 0.09))], 0.0035, plain(*BRASS), 8, 4)
    else:                                        # open boxes of little drawers
        w, d, h = 0.6, 0.18, 0.7
        shell = paint("drawer shell", (0.055, 0.12, 0.17), 0.4, 0.6)
        m.box((w, 0.006, h), (0, d / 2 - 0.003, 0), shell, 0)
        for s in (-1, 1):
            m.box((0.008, d, h), (s * (w / 2 - 0.004), 0, 0), shell, 0.001)
        for k in range(11):
            m.box((w - 0.01, d, 0.005), (0, 0, k * (h - 0.005) / 10), shell, 0)
        clear = glass("clear plastic", (0.62, 0.8, 0.9), rough=0.05)
        for row in range(10):
            many = 6 if row > 3 else 4
            for k in range(many):
                x, z = (k - (many - 1) / 2) * (w - 0.02) / many, row * (h - 0.005) / 10 + 0.006
                m.box(((w - 0.02) / many - 0.006, 0.004, 0.056), (x, -d / 2 + 0.004, z), clear, 0.001)
                m.box((0.03, 0.012, 0.007), (x, -d / 2 - 0.004, z + 0.024), clear, 0.002)
                if (row + k) % 3:
                    m.box(((w - 0.02) / many - 0.014, d - 0.05, m.rng.uniform(0.01, 0.034)), (x, 0.01, z), (steel(), plain(*BRASS), dark_steel())[(row * 5 + k) % 3], 0.003)
