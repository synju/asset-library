"""More shapes for the things that stand on the floor."""

import math

from mathutils import Matrix

from bench_items import svg, words
from floor_items import ring
from kit import (art, black_plastic, cardboard, dark_steel, glass, model, oak, old_wood, paint, pine, plain, rubber, scan, steel)

DARK = ("dark hole", (0.008, 0.008, 0.008), 0.9)


@model("Stool", 4)
def more_stools(m, v):
    if v == 0:                                   # tractor seat on a post
        green = paint("tractor green", (0.05, 0.16, 0.05), 0.4, 1.0)
        m.lathe([(0, 0), (0.09, 0.002), (0.15, 0.018), (0.185, 0.05), (0.19, 0.052), (0.183, 0.057), (0.146, 0.024), (0.088, 0.008), (0, 0.006)], (0, 0, 0.55), green, 48)
        m.box((0.09, 0.012, 0.1), (0, 0.176, 0.59), green, 0.004, turn=(-12, 0, 0))
        m.rod(0.02, 0.5, (0, 0, 0.055), dark_steel())
        for k in range(4):
            a = k * math.pi / 2 + 0.78
            m.tube([(0.015 * math.cos(a), 0.015 * math.sin(a), 0.2), (0.14 * math.cos(a), 0.14 * math.sin(a), 0.09), (0.25 * math.cos(a), 0.25 * math.sin(a), 0.012)], 0.012, dark_steel(), 12)
        m.tube(ring(0.215, 0.034, 40), 0.008, dark_steel(), 10, smooth=False)
    elif v == 1:                                 # two-step wooden stool
        wood = paint("step paint", (0.62, 0.36, 0.02), 0.5, 1.2, under=(0.32, 0.21, 0.12), under_metal=0)
        side = [(-0.2, 0), (-0.13, 0), (-0.09, 0.09), (0.06, 0.09), (0.12, 0), (0.18, 0), (0.18, 0.43), (-0.02, 0.43), (-0.02, 0.22), (-0.2, 0.22)]
        for x in (-1, 1):
            m.shape(side, 0.02, (x * 0.17, 0, 0), wood, turn=(90, 0, 90), bevel=0.002)
        m.box((0.4, 0.2, 0.022), (0, -0.115, 0.22), wood, 0.004)
        m.box((0.4, 0.225, 0.022), (0, 0.08, 0.43), wood, 0.004)
        m.box((0.32, 0.018, 0.08), (0, 0.165, 0.3), wood, 0.002)
    elif v == 2:                                 # folding, canvas seat
        for s in (-1, 1):
            m.tube([(-0.17, s * 0.15, 0.0), (0.17, s * 0.13, 0.42)], 0.013, pine(), 12, smooth=False)
            m.tube([(0.17, s * 0.125, 0.0), (-0.17, s * 0.155, 0.42)], 0.013, pine(), 12, smooth=False)
            m.rod(0.006, 0.05, (0, s * 0.14, 0.21), steel(), "y")
        for x in (-0.17, 0.17):
            m.rod(0.014, 0.36, (x, 0, 0.42), pine(), "y")
        cloth = scan("denim_fabric", 0.4, tint=(0.4, 0.7, 0.35), saturation=0.2, family="cloth")
        sag = [(0.182 * (k / 8 - 1), 0.434 - 0.045 * (1 - (k / 8 - 1) ** 2)) for k in range(17)]
        m.shape(sag + [(x, z + 0.003) for x, z in reversed(sag)], 0.31, (0, 0, 0), cloth, turn=(90, 0, 0), bevel=0)
    else:                                        # with a backrest
        frame, wood = paint("chair frame", (0.03, 0.032, 0.036), 0.4, 0.8), oak()
        for x in (-1, 1):
            m.tube([(x * 0.19, -0.19, 0), (x * 0.17, -0.165, 0.46)], 0.0115, frame, 12, smooth=False)
            m.tube([(x * 0.19, 0.22, 0), (x * 0.17, 0.165, 0.46), (x * 0.165, 0.19, 0.65), (x * 0.155, 0.235, 0.86)], 0.0115, frame, 12)
            m.tube([(x * 0.183, -0.18, 0.18), (x * 0.183, 0.2, 0.18)], 0.008, frame, 10, smooth=False)
        m.box((0.39, 0.38, 0.018), (0, -0.01, 0.462), wood, 0.007)
        for z in (0.66, 0.78):
            m.box((0.35, 0.014, 0.08), (0, 0.178 + (z - 0.62) * 0.2, z), wood, 0.005, turn=(-12, 0, 0))


@model("Bin", 9)
def more_bins(m, v):
    if v == 0:                                   # wheelie bin
        body = plain("wheelie", (0.03, 0.11, 0.05), 0.5, bump=0.25, grain=200)
        w, d, h = 0.5, 0.52, 0.92
        side = [(-d / 2 + 0.05, 0.03), (d / 2 - 0.09, 0.0), (d / 2 - 0.02, h), (-d / 2, h)]
        m.shape(side, w - 0.03, (0, 0, 0.04), body, turn=(90, 0, 90), bevel=0.014)
        m.box((w + 0.02, d + 0.03, 0.03), (0, 0, h + 0.03), body, 0.01)
        m.box((w + 0.03, d + 0.06, 0.03), (0, -0.01, h + 0.062), body, 0.013, turn=(-3, 0, 0))
        m.rod(0.013, w - 0.05, (0, d / 2 + 0.045, h + 0.045), body, "x")
        for x in (-1, 1):
            m.box((0.03, 0.07, 0.035), (x * (w / 2 - 0.05), d / 2 + 0.02, h + 0.028), body, 0.006)
            m.rod(0.1, 0.045, (x * (w / 2 + 0.01), d / 2 - 0.06, 0.1), rubber(), "x", bevel=0.012, sides=40)
            m.rod(0.045, 0.049, (x * (w / 2 + 0.01), d / 2 - 0.06, 0.1), plain("wheel hub", (0.34, 0.35, 0.36), 0.5), "x")
        for k in range(3):
            m.box((0.012, 0.012, h * 0.62), ((k - 1) * 0.13, -d / 2 + 0.024, 0.16), body, 0.004, turn=(3, 0, 0))
    elif v == 1:                                 # oil drum
        skin = scan("blue_metal_plate", 2.5, metal=0.2, value=1.2)
        r, h = 0.29, 0.88
        profile = [(0, 0.015), (r - 0.012, 0.015), (r - 0.004, 0), (r + 0.004, 0.006), (r, 0.018)]
        for z in (0.3, 0.58):
            profile += [(r, z - 0.02), (r + 0.011, z), (r, z + 0.02)]
        m.lathe([*profile, (r, h - 0.018), (r + 0.004, h - 0.006), (r - 0.004, h), (r - 0.012, h - 0.015), (0, h - 0.015)], (0, 0, 0), skin, 72)
        m.rod(0.03, 0.013, (0.17, 0, h - 0.016), steel(), sides=8)
        m.rod(0.015, 0.011, (-0.2, 0.04, h - 0.016), steel(), sides=8)
        m.label(r + 0.001, 0.26, 0.17, (0, 0, 0.44), art("drum label", svg(260, 170, '<rect width="260" height="170" fill="#e2ddcd"/><rect width="260" height="42" fill="#c98a12"/>'
                + words(130, 31, 25, "HYDRAULIC OIL", "#1a1a1a") + words(130, 98, 44, "ISO 46", "#1a1a1a") + words(130, 140, 20, "205 LITRES", "#1a1a1a", 400)), rough=0.5))
    elif v == 2:                                 # round tub full of offcuts
        body = plain("tub", (0.1, 0.105, 0.11), 0.5, bump=0.2)
        m.lathe([(0, 0.008), (0.112, 0.008), (0.119, 0), (0.123, 0.006), (0.156, 0.3), (0.166, 0.304), (0.166, 0.312), (0.152, 0.312), (0.1165, 0.0125), (0, 0.0125)], (0, 0, 0), body, 56)
        m.pile("offcuts", lambda kind, n: m.box((0.036, 0.022, 0.068), (0, 0, -0.034), (pine(), oak(), old_wood())[n % 3], 0.001))
    elif v == 3:                                 # tall swing top
        skin = plain("swing bin", (0.5, 0.44, 0.33), 0.45, bump=0.15)
        m.box((0.36, 0.3, 0.6), (0, 0, 0), skin, 0.022)
        m.box((0.375, 0.315, 0.03), (0, 0, 0.58), black_plastic(), 0.01)
        top = [(-0.155, 0), (0.155, 0), (0.09, 0.14), (-0.09, 0.14)]
        m.shape(top, 0.36, (0, 0, 0.605), black_plastic(), turn=(90, 0, 90), bevel=0.012)
        m.box((0.3, 0.012, 0.13), (0, -0.127, 0.612), skin, 0.004, turn=(-25, 0, 0))
    else:                                        # rubbish bags, tied: see bags.py
        name, colour, rough = (("full", (0.012, 0.012, 0.014), 0.24), ("sagging", (0.012, 0.012, 0.014), 0.22), ("leaning", (0.012, 0.045, 0.02), 0.26),
                               ("ears", (0.62, 0.62, 0.6), 0.3), ("small", (0.014, 0.014, 0.016), 0.2))[v - 4]
        m.draped(name, plain("bin bag", colour, rough, bump=0.5, grain=60))


@model("Cardboard box", 5)
def more_boxes(m, v):
    tape = plain("tape", (0.42, 0.27, 0.12), 0.22, coat=0.5)

    def closed(w, d, h, x, y, z, turn, shade):
        a = math.radians(turn)
        board = cardboard(shade)
        m.box((w, d, h), (x, y, z), board, 0.004, turn=(0, 0, turn))
        for s in (-1, 1):
            m.box((w - 0.002, d / 2 - 0.0015, 0.003), (x - s * d / 4 * math.sin(a), y + s * d / 4 * math.cos(a), z + h - 0.0005), board, 0.001, turn=(0, 0, turn))
        m.box((w + 0.001, 0.05, 0.0006), (x, y, z + h + 0.0024), tape, 0, turn=(0, 0, turn))

    if v == 0:                                   # long and flat
        closed(1.05, 0.3, 0.12, 0, 0, 0, 0, 1.0)
    elif v == 1:                                 # tall
        closed(0.34, 0.34, 0.78, 0, 0, 0, 0, 0.92)
        for z in (0.2, 0.56):
            m.box((0.343, 0.343, 0.012), (0, 0, z), plain("strap", (0.02, 0.12, 0.42), 0.4), 0)
    elif v == 2:                                 # a leaning stack
        closed(0.48, 0.38, 0.28, 0, 0, 0, 0, 1.0)
        closed(0.42, 0.34, 0.24, 0.02, -0.01, 0.2835, 9, 1.1)
        closed(0.3, 0.26, 0.2, -0.04, 0.02, 0.527, -14, 0.9)
    elif v == 3:                                 # archive box with a lid
        white = plain("archive board", (0.62, 0.6, 0.53), 0.85, bump=0.3)
        m.box((0.38, 0.3, 0.25), (0, 0, 0), white, 0.003)
        m.box((0.394, 0.314, 0.055), (0, 0, 0.2), white, 0.003)
        m.rod(0.012, 0.0008, (-0.03, -0.1505, 0.145), plain(*DARK), "y")
        m.box((0.06, 0.0008, 0.024), (0, -0.1505, 0.133), plain(*DARK), 0)
        m.rod(0.012, 0.0008, (0.03, -0.1505, 0.145), plain(*DARK), "y")
        m.card(0.13, 0.065, (0, -0.1509, 0.07), art("archive label", svg(130, 65, '<rect width="130" height="65" fill="#efece2"/>' + words(65, 27, 17, "INVOICES", "#23304a")
               + words(65, 50, 15, "2024 - 2025", "#23304a", 400) + '<rect x="3" y="3" width="124" height="59" fill="none" stroke="#23304a" stroke-width="2"/>'), rough=0.7))
    else:                                        # flattened ones in a pile
        for k in range(6):
            m.box((0.85 - 0.03 * (k % 3), 0.58, 0.007), (m.rng.uniform(-0.02, 0.02), m.rng.uniform(-0.02, 0.02), k * 0.0072), cardboard((0.92, 1.05, 1.0)[k % 3]), 0.0015, turn=(0, 0, m.rng.uniform(-5, 5)))


@model("Crate", 5)
def more_crates(m, v):
    if v == 0:                                   # pallet
        wood = pine()
        for y in (-0.45, 0, 0.45):
            for x in (-0.53, 0, 0.53):
                m.box((0.14, 0.1, 0.09), (x, y, 0.02), wood, 0.002)
            m.box((1.2, 0.1, 0.02), (0, y, 0), wood, 0.002)
        for x in (-0.53, 0, 0.53):
            m.box((0.14, 1.0, 0.02), (x, 0, 0.11), wood, 0.002)
        for k in range(7):
            m.box((1.2, 0.1, 0.02), (0, (k - 3) * 0.15, 0.13), wood, 0.002, turn=(0, 0, m.rng.uniform(-0.4, 0.4)))
    elif v == 1:                                 # wine crate, branded
        w, d, h, wood = 0.5, 0.33, 0.18, scan("plywood", 0.8, value=1.7)
        for s in (-1, 1):
            m.box((w, 0.01, h), (0, s * (d / 2 - 0.005), 0), wood, 0.001)
            m.box((0.016, d - 0.02, h), (s * (w / 2 - 0.008), 0, 0), wood, 0.001)
        m.box((w, d, 0.008), (0, 0, 0), wood, 0)
        m.card(0.3, 0.1, (0, -d / 2 - 0.0006, h / 2), art("wine brand", svg(300, 100, '<rect width="300" height="100" fill="#c9a878"/>'
               '<g fill="#3a2212">' + words(150, 48, 32, "ROOIBERG", "#3a2212") + words(150, 80, 18, "ESTATE 2019", "#3a2212") + '</g><rect x="6" y="6" width="288" height="88" fill="none" stroke="#3a2212" stroke-width="3"/>'), rough=0.8))
    elif v == 2:                                 # milk crate
        s, h, red = 0.33, 0.28, plain("milk crate", (0.6, 0.02, 0.012), 0.45, bump=0.1)
        for side in range(4):
            a = side * 90
            c, n = math.cos(math.radians(a)), math.sin(math.radians(a))
            for z, tall in ((0, 0.03), (0.09, 0.012), (0.15, 0.012), (h - 0.05, 0.05)):
                m.box((s, 0.008, tall), (n * (s / 2 - 0.004), -c * (s / 2 - 0.004), z), red, 0.002, turn=(0, 0, a))
            for k in range(6):
                t = (k - 2.5) * (s - 0.02) / 5
                m.box((0.016, 0.008, h), (c * t + n * (s / 2 - 0.004), n * t - c * (s / 2 - 0.004), 0), red, 0.002, turn=(0, 0, a))
        for k in range(7):
            m.box((0.012, s - 0.01, 0.006), ((k - 3) * 0.05, 0, 0.002), red, 0.001)
            m.box((s - 0.01, 0.012, 0.006), (0, (k - 3) * 0.05, 0.002), red, 0.001)
    elif v == 3:                                 # olive ammunition box
        olive = paint("olive", (0.1, 0.12, 0.05), 0.5, 1.2)
        m.box((0.3, 0.16, 0.17), (0, 0, 0), olive, 0.005)
        m.box((0.31, 0.17, 0.026), (0, 0, 0.165), olive, 0.005)
        m.box((0.014, 0.07, 0.09), (0.158, 0, 0.09), olive, 0.003)
        for y in (-0.03, 0.03):
            m.rod(0.004, 0.02, (0.164, y, 0.16), steel(), "x")
        m.tube([(-0.06, 0, 0.19), (-0.055, 0, 0.212), (0.055, 0, 0.212), (0.06, 0, 0.19)], 0.005, dark_steel(), 10, 4)
        m.card(0.16, 0.05, (0, -0.0806, 0.1), art("stencil", svg(160, 50, '<rect width="160" height="50" fill="#5d6440"/>' + words(80, 22, 17, "TOOLS - 04", "#d8c25a") + words(80, 43, 14, "WORKSHOP B", "#d8c25a")), rough=0.55))
    else:                                        # grey tote with a hinged lid
        grey = plain("tote", (0.2, 0.205, 0.21), 0.5, bump=0.15)
        side = [(-0.17, 0), (0.17, 0), (0.195, 0.3), (-0.195, 0.3)]
        m.shape(side, 0.54, (0, 0, 0), grey, turn=(90, 0, 90), bevel=0.008)
        for s in (-1, 1):
            m.box((0.6, 0.2, 0.01), (0, s * 0.1, 0.305), plain("tote lid", (0.02, 0.12, 0.42), 0.45), 0.003, turn=(s * 2.5, 0, 0))
        m.box((0.605, 0.41, 0.022), (0, 0, 0.283), grey, 0.005)
        for k in range(5):
            m.box((0.012, 0.012, 0.25), ((k - 2) * 0.11, -0.188, 0.022), grey, 0.003, turn=(4.8, 0, 0))


@model("Toolbox", 4)
def more_toolboxes(m, v):
    if v == 0:                                   # trays folding out on both sides
        blue = paint("fold blue", (0.025, 0.075, 0.2), 0.35, 1.0)
        w = 0.46

        def tray(y, z, d, tall):
            m.box((w, d, 0.003), (0, y, z), blue, 0)
            for s in (-1, 1):
                m.box((w, 0.003, tall), (0, y + s * d / 2, z), blue, 0.0008)
                m.box((0.003, d, tall), (s * w / 2, y, z), blue, 0.0008)
        tray(0, 0.0, 0.2, 0.08)
        for s in (-1, 1):
            tray(s * 0.125, 0.105, 0.1, 0.05)
            tray(s * 0.23, 0.18, 0.1, 0.045)
            for x in (-1, 1):
                m.box((0.003, 0.018, 0.17), (x * (w / 2 + 0.003), s * 0.11, 0.04), steel(), 0.001, turn=(-s * 52, 0, 0))
                m.box((0.003, 0.018, 0.13), (x * (w / 2 + 0.006), s * 0.17, 0.1), steel(), 0.001, turn=(-s * 50, 0, 0))
        for k in range(5):
            m.rod(0.007, 0.13, (-0.14 + k * 0.05, 0.0, 0.0115), (steel(), dark_steel())[k % 2], "y", sides=6)
        for s in (-1, 1):
            m.tube([(-0.16, s * 0.23, 0.19), (0.12, s * 0.225, 0.19)], 0.006, plain("grip 0.72", (0.72, 0.16, 0.01), 0.42), 10, smooth=False)
    elif v == 1:                                 # open canvas tool bag
        cloth = scan("denim_fabric", 0.5, tint=(0.95, 0.7, 0.5), saturation=0.2, value=0.8, family="cloth")
        m.box((0.42, 0.22, 0.02), (0, 0, 0), black_plastic(), 0.006)
        for s in (-1, 1):
            m.box((0.42, 0.008, 0.22), (0, s * 0.108, 0.012), cloth, 0.003, turn=(-s * 4, 0, 0))
            m.box((0.008, 0.215, 0.2), (s * 0.206, 0, 0.012), cloth, 0.003)
            m.tube([(-0.1, s * 0.115, 0.19), (-0.085, s * 0.06, 0.32), (0.085, s * 0.06, 0.32), (0.1, s * 0.115, 0.19)], 0.008, black_plastic(), 10, 6)
            for k in range(3):
                m.box((0.11, 0.012, 0.12), ((k - 1) * 0.13, s * 0.116, 0.03), cloth, 0.004, turn=(-s * 4, 0, 0))
        for k in range(4):
            m.rod(0.011, 0.24, (-0.12 + 0.075 * k, 0.03 * (-1) ** k, 0.02), (oak(), plain("grip 0.60", (0.6, 0.02, 0.012), 0.42), steel(), plain("grip 0.03", (0.03, 0.2, 0.09), 0.42))[k], bevel=0.003)
    elif v == 2:                                 # clear-lidded organiser
        orange = plain("tool shell", (0.72, 0.16, 0.01), 0.4)
        m.box((0.38, 0.28, 0.012), (0, 0, 0), black_plastic(), 0.004)
        for s in (-1, 1):
            m.box((0.38, 0.008, 0.05), (0, s * 0.136, 0), black_plastic(), 0.003)
            m.box((0.008, 0.28, 0.05), (s * 0.186, 0, 0), black_plastic(), 0.003)
            m.box((0.05, 0.012, 0.045), (s * 0.12, -0.146, 0.012), orange, 0.004)
        for k in range(1, 6):
            m.box((0.0025, 0.27, 0.042), (-0.186 + k * 0.062, 0, 0.008), black_plastic(), 0)
        for k in range(1, 4):
            m.box((0.37, 0.0025, 0.042), (0, -0.136 + k * 0.068, 0.008), black_plastic(), 0)
        fill = (steel(), plain("brass", (0.62, 0.42, 0.16), 0.3, 1.0), dark_steel(), plain("plug 0", (0.6, 0.03, 0.015), 0.45), plain("plug 2", (0.62, 0.4, 0.02), 0.45))
        for i in range(6):
            for j in range(4):
                for n in range(9):
                    m.rod(0.0035, 0.02, (-0.155 + i * 0.062 + (n % 3 - 1) * 0.015, -0.102 + j * 0.068 + (n // 3 - 1) * 0.018, 0.0155), fill[(i * 3 + j) % 5], "x" if (n + i) % 2 else "y", sides=6, bevel=0)
        m.box((0.386, 0.286, 0.01), (0, 0, 0.0504), glass("clear plastic", (0.62, 0.8, 0.9), rough=0.05), 0.003)
        m.tube([(-0.07, -0.142, 0.025), (-0.065, -0.185, 0.025), (0.065, -0.185, 0.025), (0.07, -0.142, 0.025)], 0.008, black_plastic(), 12, 5)
    else:                                        # rolling tower of three boxes
        yellow = plain("tool shell", (0.72, 0.42, 0.01), 0.4, bump=0.12)
        z = 0.05
        for w, d, h in ((0.5, 0.34, 0.27), (0.48, 0.32, 0.17), (0.48, 0.32, 0.12)):
            m.box((w, d, h - 0.03), (0, 0, z), black_plastic(), 0.014)
            m.box((w + 0.006, d + 0.006, 0.035), (0, 0, z + h - 0.036), yellow, 0.01)
            for x in (-0.15, 0.15):
                m.box((0.045, 0.014, 0.06), (x, -d / 2 - 0.006, z + h - 0.075), yellow, 0.004)
            z += h
        for x in (-1, 1):
            m.rod(0.075, 0.04, (x * 0.235, 0.15, 0.075), rubber(), "x", bevel=0.01, sides=40)
            m.box((0.04, 0.04, 0.05), (x * 0.2, -0.13, 0), rubber(), 0.004)
            m.rod(0.009, 0.75, (x * 0.12, 0.178, 0.15), steel())
        m.rod(0.013, 0.27, (0, 0.178, 0.9), black_plastic(), "x")


@model("Bucket", 4)
def more_buckets(m, v):
    if v == 0:                                   # mop bucket with a wringer
        blue = plain("mop bucket", (0.02, 0.12, 0.42), 0.4, bump=0.1)
        for s in (-1, 1):
            m.box((0.38, 0.006, 0.24), (0, s * 0.128, 0.05), blue, 0.002, turn=(-s * 4, 0, 0))
            m.box((0.006, 0.27, 0.24), (s * 0.19, 0, 0.05), blue, 0.002, turn=(0, s * 4, 0))
            m.box((0.41, 0.014, 0.012), (0, s * 0.14, 0.285), blue, 0.003)
        m.box((0.38, 0.25, 0.008), (0, 0, 0.05), blue, 0.002)
        for x in (-1, 1):
            for y in (-1, 1):
                m.rod(0.024, 0.02, (x * 0.15, y * 0.09, 0.024), rubber(), "y", bevel=0.004)
        for y in (-0.05, 0.05):
            m.rod(0.028, 0.2, (0.08, y * 0.62, 0.27), plain("mop roller", (0.34, 0.35, 0.36), 0.5), "x")
        m.tube([(0.19, -0.13, 0.29), (0.2, -0.05, 0.4), (0.2, 0.05, 0.4), (0.19, 0.13, 0.29)], 0.008, steel(), 12, 6)
        m.box((0.36, 0.24, 0.002), (0, 0, 0.13), plain("coffee water", (0.1, 0.09, 0.06), 0.05), 0)
    elif v == 1:                                 # three nested
        for k in range(3):
            body = plain(f"nest {k}", ((0.6, 0.02, 0.012), (0.02, 0.2, 0.18), (0.72, 0.42, 0.01))[k], 0.45, bump=0.15)
            z = k * 0.045
            m.lathe([(0, 0.008), (0.099, 0.008), (0.104, 0), (0.108, 0.006), (0.14, 0.25), (0.148, 0.25), (0.148, 0.262), (0.135, 0.262), (0.1035, 0.012), (0, 0.012)], (0, 0, z), body, 56)
        m.tube([(0.15 * math.cos(math.pi * k / 16), -0.13 * math.sin(math.pi * k / 16), 0.335 - 0.05 * math.sin(math.pi * k / 16)) for k in range(17)], 0.0028, steel(), 8, smooth=False)
    elif v == 2:                                 # wooden pail with iron hoops
        wood, n = pine(), 14
        for k in range(n):
            a = 2 * math.pi * (k + 0.5) / n
            m.box((2 * math.pi * 0.142 / n - 0.001, 0.014, 0.27), (0.135 * math.cos(a), 0.135 * math.sin(a), 0), wood, 0.002, turn=(0, 0, math.degrees(a) + 90))
        m.rod(0.13, 0.015, (0, 0, 0.012), wood)
        for z in (0.04, 0.2):
            m.lathe([(0.1435, 0), (0.1465, 0), (0.1465, 0.024), (0.1435, 0.024), (0.1435, 0)], (0, 0, z), scan("rusty_metal_04", 1.5, metal=0.4), 56, caps=False)
        for s in (-1, 1):
            m.box((0.014, 0.05, 0.08), (s * 0.135, 0, 0.255), wood, 0.004)
        m.tube([(-0.143, 0, 0.31), (-0.1, 0, 0.4), (0, 0, 0.435), (0.1, 0, 0.4), (0.143, 0, 0.31)], 0.0065, plain("rope", (0.4, 0.31, 0.18), 0.9, bump=0.8, grain=900), 10)
    else:                                        # floppy tub with two handles
        tub = plain("flex tub", (0.1, 0.32, 0.05), 0.5, bump=0.1)
        m.lathe([(0, 0.004), (0.15, 0.004), (0.158, 0), (0.165, 0.01), (0.215, 0.3), (0.224, 0.306), (0.222, 0.313), (0.21, 0.31), (0.159, 0.012), (0, 0.01)], (0, 0, 0), tub, 64)
        for s in (-1, 1):
            m.tube([(s * 0.207, -0.075, 0.305), (s * 0.228, -0.055, 0.36), (s * 0.23, 0.055, 0.36), (s * 0.207, 0.075, 0.305)], 0.011, tub, 14, 6)


@model("Ladder", 3)
def more_ladders(m, v):
    alu = plain("aluminium", (0.55, 0.56, 0.57), 0.38, 1.0)
    if v == 0:                                   # extension ladder, two sections, leaning
        for n, (wide, low, high, y0, y1) in enumerate(((0.44, 0.0, 2.0, -0.62, -0.13), (0.38, 0.5, 2.5, -0.53, -0.025))):
            for s in (-1, 1):
                m.tube([(s * wide / 2, y0, low), (s * wide / 2, y1, high)], 0.02, alu, 4, smooth=False)
            for k in range(8):
                f = (k + 0.4) / 7.8
                m.rod(0.013, wide, (0, y0 + (y1 - y0) * f, low + (high - low) * f), alu, "x", sides=14)
        for s in (-1, 1):
            m.box((0.05, 0.06, 0.035), (s * 0.22, -0.62, 0), black_plastic(), 0.008)
            m.box((0.045, 0.04, 0.035), (s * 0.19, -0.028, 2.48), black_plastic(), 0.008)
    elif v == 1:                                 # old wooden one, leaning
        wood = old_wood()
        for s in (-1, 1):
            m.tube([(s * 0.21, -0.5, 0.0), (s * 0.17, -0.03, 1.95)], 0.024, wood, 8, smooth=False)
        for k in range(7):
            f = (k + 0.8) / 7.6
            if k == 4:                           # a snapped rung
                m.tube([(-0.19, -0.5 + 0.47 * f, 1.95 * f), (-0.04, -0.5 + 0.47 * f, 1.95 * f - 0.03)], 0.014, wood, 10, smooth=False)
                continue
            m.rod(0.0145, 0.42 - 0.08 * f, (0, -0.5 + 0.47 * f, 1.95 * f), wood, "x", sides=14)
    else:                                        # platform steps with a rail
        yellow = plain("ladder yellow", (0.72, 0.42, 0.01), 0.45)
        for s in (-1, 1):
            m.tube([(s * 0.25, -0.42, 0), (s * 0.21, -0.02, 0.92)], 0.017, yellow, 4, smooth=False)
            m.tube([(s * 0.25, 0.42, 0), (s * 0.21, 0.1, 0.9)], 0.015, yellow, 4, smooth=False)
            m.tube([(s * 0.21, 0.12, 0.9), (s * 0.2, 0.15, 1.45)], 0.013, alu, 10, smooth=False)
            for y in (-0.42, 0.42):
                m.box((0.045, 0.05, 0.03), (s * 0.25, y, 0), black_plastic(), 0.006)
        m.tube([(-0.2, 0.15, 1.44), (-0.18, 0.155, 1.5), (0.18, 0.155, 1.5), (0.2, 0.15, 1.44)], 0.013, alu, 10, 5)
        for k in range(3):
            f = (k + 1) / 4
            m.box((0.48 - 0.06 * f, 0.1, 0.022), (0, -0.42 + 0.4 * f + 0.02, 0.92 * f - 0.02), alu, 0.003)
        m.box((0.44, 0.3, 0.03), (0, 0.04, 0.9), alu, 0.004)
        m.box((0.4, 0.27, 0.003), (0, 0.04, 0.93), black_plastic(), 0.001)


@model("Mat", 4)
def more_mats(m, v):
    if v == 0:                                   # woven rug with fringes
        cloth = scan("fabric_pattern_05", 0.5, family="cloth")
        m.box((1.3, 0.8, 0.007), (0, 0, 0), cloth, 0.002)
        fringe = plain("fringe", (0.55, 0.5, 0.38), 0.95)
        for s in (-1, 1):
            for k in range(64):
                y = (k / 63 - 0.5) * 0.78
                m.tube([(s * 0.65, y, 0.004), (s * 0.675, y + m.rng.uniform(-0.004, 0.004), 0.003), (s * 0.705, y + m.rng.uniform(-0.01, 0.01), 0.002)], 0.0018, fringe, 5, 2)
    elif v == 1:                                 # foam tiles that lock together
        for i in range(3):
            for j in range(2):
                foam = plain(f"foam {(i + j) % 2}", ((0.05, 0.052, 0.056), (0.34, 0.35, 0.36))[(i + j) % 2], 0.85, bump=0.6, grain=400)
                x, y = (i - 1) * 0.5, (j - 0.5) * 0.5
                m.box((0.499, 0.499, 0.012), (x, y, 0), foam, 0.0015)
                if i < 2:
                    for k in range(6):
                        m.box((0.04, 0.04, 0.013), (x + 0.265, y + (k - 2.5) * 0.08, 0), foam, 0.001)
                if j < 1:
                    for k in range(6):
                        m.box((0.04, 0.04, 0.013), (x + (k - 2.5) * 0.08, y + 0.265, 0), foam, 0.001)
    elif v == 2:                                 # ribbed doorway mat
        m.box((0.9, 0.6, 0.005), (0, 0, 0), rubber(), 0.002)
        carpet = plain("ribbed carpet", (0.05, 0.052, 0.056), 0.98, bump=1.8, grain=600)
        for k in range(26):
            m.rod(0.0085, 0.84, (0, (k - 12.5) * 0.0208, 0.0055), carpet, "x", sides=8, bevel=0.001)
    else:                                        # round braided rug
        points = []
        turns, r = 13, 0.45
        for k in range(turns * 36):
            a = k * math.pi / 18
            points.append((r * k / (turns * 36) * math.cos(a), r * k / (turns * 36) * math.sin(a), 0.009))
        wool = scan("denim_fabric", 0.3, tint=(1.0, 0.3, 0.2), saturation=0.2, value=1.2, family="cloth")
        m.tube(points, 0.0175, wool, 8, smooth=False)
        m.whole.transform(Matrix.Diagonal((1, 1, 0.55, 1)))


@model("Floor cable", 4)
def more_cables(m, v):
    if v == 0:                                   # cable drum
        orange = plain("cable orange", (0.72, 0.13, 0.008), 0.45)
        for x in (-0.07, 0.07):
            m.rod(0.135, 0.006, (x, 0, 0.17), black_plastic(), "x", sides=56)
        coil = [((-0.058 + 0.116 * abs(((k / 90) % 2) - 1)), (0.075 + 0.0035 * (k // 90)) * math.cos(k * 0.42), 0.17 + (0.075 + 0.0035 * (k // 90)) * math.sin(k * 0.42)) for k in range(720)]
        x, y, z = coil[-1]
        m.tube(coil, 0.0045, orange, 6, smooth=False)
        m.tube([coil[-1], (x, y - 0.06, 0.05), (0.03, -0.2, 0.005), (0.12, -0.3, 0.005), (0.25, -0.27, 0.005)], 0.0045, orange, 8)
        m.box((0.05, 0.03, 0.028), (0.275, -0.265, 0), black_plastic(), 0.006, turn=(0, 0, 8))
        for s in (-1, 1):
            m.tube([(s * 0.1, -0.12, 0.009), (s * 0.1, 0, 0.17), (s * 0.1, 0.12, 0.009), (s * 0.1, -0.12, 0.009)], 0.008, dark_steel(), 10, smooth=False)
            m.tube([(s * 0.1, 0, 0.17), (s * 0.1, 0, 0.35)], 0.008, dark_steel(), 10, smooth=False)
        m.rod(0.008, 0.2, (0, 0, 0.17), dark_steel(), "x")
        m.rod(0.014, 0.2, (0, 0, 0.35), black_plastic(), "x")
    elif v == 1:                                 # red air hose
        red = plain("air hose", (0.6, 0.02, 0.012), 0.35)
        points = []
        for k in range(150):
            a = k * 2 * math.pi / 30
            r = 0.2 + 0.022 * math.sin(k * 0.31) + 0.015 * math.sin(k * 0.077)
            points.append((r * math.cos(a), r * 0.86 * math.sin(a), 0.0085 + 0.0125 * (k // 30) * (0.6 + 0.4 * math.sin(k * 0.7) ** 2)))
        x, y, _ = points[-1]
        points += [(x + 0.1, y + 0.12, 0.012), (x + 0.22, y + 0.14, 0.0085)]
        m.tube(points, 0.008, red, 10, 3)
        end = points[-1]
        m.rod(0.0105, 0.05, (end[0] + 0.024, end[1] + 0.003, 0.0105), plain("brass", (0.62, 0.42, 0.16), 0.3, 1.0), "x", sides=6)
    elif v == 2:                                 # a tangle of leads
        colours = (black_plastic(), plain("cable grey", (0.3, 0.3, 0.3), 0.5), plain("cable blue", (0.02, 0.08, 0.32), 0.5), plain("strip white", (0.62, 0.61, 0.56), 0.4))
        for n, colour in enumerate(colours):
            p, q = m.rng.uniform(0, 6), m.rng.uniform(0, 6)
            points = [(0.2 * math.sin(k * 0.55 + p) + 0.09 * math.sin(k * 1.27 + q), 0.16 * math.cos(k * 0.47 + q) + 0.08 * math.sin(k * 1.1 + p),
                       0.004 + 0.0085 * n * (0.5 + 0.5 * math.sin(k * 0.9 + n)) ** 2) for k in range(26)]
            m.tube(points, 0.0036, colour, 8, 5)
            x, y, _ = points[-1]
            m.box((0.034, 0.026, 0.022), (x, y, 0), colour, 0.005, turn=(0, 0, m.rng.uniform(0, 180)))
    else:                                        # rubber ramp over two leads
        ramp = [(-0.14, 0), (0.14, 0), (0.05, 0.042), (-0.05, 0.042)]
        m.shape(ramp, 0.9, (0, 0, 0), rubber(), turn=(90, 0, 90), bevel=0.002)
        m.box((0.88, 0.06, 0.004), (0, 0, 0.0415), plain("mat yellow", (0.7, 0.42, 0.015), 0.6, bump=0.2), 0.001)
        for k in range(12):
            for s in (-1, 1):
                m.box((0.012, 0.07, 0.003), ((k - 5.5) * 0.075, s * 0.092, 0.0205), rubber(), 0.001, turn=(-s * 25, 0, 0))
        for y, colour in ((-0.012, black_plastic()), (0.014, plain("cable blue", (0.02, 0.08, 0.32), 0.5))):
            for s in (-1, 1):
                m.tube([(s * 0.44, y, 0.015), (s * 0.52, y * 1.5, 0.006), (s * 0.66, y * 3 + s * 0.03, 0.005), (s * 0.8, y * 2 - 0.02, 0.005)], 0.005, colour, 8)
