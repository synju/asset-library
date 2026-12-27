"""More shapes for things on walls and ceilings."""

import math

from mathutils import Matrix

import tools
from bench_items import hammer, pliers, saw, screwdriver, spanner, svg, words
from kit import (art, black_plastic, dark_steel, glass, model, oak, old_wood, paint, pine, plain, scan, steel)
from wall_ceiling import circle, dial, plate

DARK = ("dark hole", (0.008, 0.008, 0.008), 0.9)
BRASS = ("brass", (0.62, 0.42, 0.16), 0.3, 1.0)


def hands(m, r, y, colour, hour=305, minute=48):
    for angle, long, wide, out in ((hour, r * 0.5, r * 0.05, 0), (minute, r * 0.76, r * 0.034, 0.003)):
        a = math.radians(angle)
        m.box((wide, 0.0012, long * 1.15), (math.sin(a) * long * 0.43, y - out, math.cos(a) * long * 0.43 - long * 1.15 / 2), colour, 0.0004, turn=(0, angle, 0))
    m.rod(r * 0.05, 0.008, (0, y - 0.002, 0), colour, "y")


@model("Clock", 4, "wall")
def more_clocks(m, v):
    if v == 0:                                   # square, wooden frame
        m.box((0.3, 0.035, 0.3), (0, -0.0175, -0.15), oak(), 0.006)
        m.card(0.25, 0.25, (0, -0.0356, 0), art("dial white", dial("#e6e4dc", "#17181a", True), rough=0.6))
        hands(m, 0.12, -0.038, black_plastic(), 60, 180)
    elif v == 1:                                 # a saw blade made into a clock
        r, teeth = 0.17, 40
        edge = [((r + (0.012 if k % 2 else 0)) * math.cos((k + (0.7 if k % 2 else 0)) * math.pi / teeth), (r + (0.012 if k % 2 else 0)) * math.sin((k + (0.7 if k % 2 else 0)) * math.pi / teeth)) for k in range(2 * teeth)]
        m.shape(edge, 0.003, (0, -0.012, 0), scan("rusty_metal_02", 1.6, saturation=0.35, value=0.75, metal=0.75), turn=(90, 0, 0), bevel=0)
        m.rod(0.03, 0.012, (0, -0.006, 0), black_plastic(), "y")
        for k in range(12):
            a = k * math.pi / 6
            m.rod(0.009 if k % 3 else 0.014, 0.004, (0.135 * math.sin(a), -0.0145, 0.135 * math.cos(a)), plain(*BRASS), "y", sides=6)
        hands(m, 0.15, -0.018, black_plastic(), 215, 60)
    elif v == 2:                                 # big thin rim, no numbers
        r = 0.25
        m.lathe([(r - 0.004, 0), (r + 0.004, 0), (r + 0.004, 0.03), (r - 0.004, 0.03), (r - 0.004, 0)], (0, 0, 0), plain(*BRASS), 80, (90, 0, 0), caps=False)
        m.disc(r - 0.003, (0, -0.012, 0), art("dial plain", dial("#ebe9e3", "#17181a", False), rough=0.6))
        hands(m, r, -0.016, black_plastic(), 100, 240)
    else:                                        # twin bells alarm clock face on a bracket
        red = plain("alarm red", (0.6, 0.02, 0.012), 0.25, coat=0.5)
        m.box((0.12, 0.09, 0.012), (0, -0.045, -0.092), oak(), 0.002)
        m.box((0.1, 0.012, 0.05), (0, -0.006, -0.142), oak(), 0.002)
        m.rod(0.06, 0.045, (0, -0.045, -0.012), red, "y", bevel=0.006, sides=56)
        m.disc(0.052, (0, -0.0682, -0.012), art("dial cream", dial("#d8caa2", "#2a1d12", True, 26), rough=0.7))
        m.place = Matrix.Translation((0, 0, -0.012))
        hands(m, 0.05, -0.07, black_plastic(), 210, 0)
        m.place = Matrix.Identity(4)
        for s in (-1, 1):
            m.lathe([(0.024, 0), (0.022, 0.01), (0.012, 0.018), (0, 0.02)], (s * 0.032, -0.045, 0.047), steel(), 32, (0, s * 28, 0))
            m.rod(0.004, 0.018, (s * 0.04, -0.045, -0.08), steel())
        m.tube([(-0.03, -0.045, 0.062), (0, -0.045, 0.086), (0.03, -0.045, 0.062)], 0.0025, steel(), 8)


@model("Wall shelf", 4, "wall")
def more_shelves(m, v):
    if v == 0:                                   # scaffold board on pipe
        m.box((1.2, 0.225, 0.038), (0, -0.125, -0.038), old_wood(), 0.003)
        pipe = dark_steel()
        for x in (-0.45, 0.45):
            m.rod(0.04, 0.006, (x, -0.003, -0.055), pipe, "y")
            m.rod(0.0135, 0.21, (x, -0.108, -0.055), pipe, "y")
            m.rod(0.017, 0.022, (x, -0.02, -0.055), pipe, "y", sides=8)
            m.rod(0.018, 0.02, (x, -0.214, -0.055), pipe, "y")
    elif v == 1:                                 # corner stack of three small ones
        wood = scan("plywood", 0.7, value=1.7)
        for z in (0, 0.3, 0.6):
            m.box((0.6, 0.18, 0.018), (0, -0.09, z - 0.018), wood, 0.002)
        for x in (-0.28, 0.28):
            m.box((0.018, 0.16, 0.72), (x, -0.08, -0.05), wood, 0.002)
    elif v == 2:                                 # wire shelf
        wire = plain("shelf wire", (0.7, 0.69, 0.64), 0.35)
        for y in (-0.004, -0.15, -0.3):
            m.rod(0.0035, 1.1, (0, y, -0.004), wire, "x", sides=10)
        m.rod(0.0035, 1.1, (0, -0.3, -0.03), wire, "x", sides=10)
        for k in range(45):
            x = (k - 22) * 0.0249
            m.tube([(x, -0.002, -0.0005), (x, -0.302, -0.0005), (x, -0.302, -0.032)], 0.0017, wire, 6, 2, smooth=False)
        m.grate((-0.547, -0.302), (0.547, -0.002), 0.0012, 0.0249)
        for x in (-0.4, 0.4):
            m.tube([(x, -0.004, -0.27), (x, -0.27, -0.01)], 0.005, wire, 8, smooth=False)
            m.box((0.02, 0.006, 0.05), (x, -0.003, -0.29), wire, 0.001)
    else:                                        # closed cabinet with a glass door
        w, h, d = 0.7, 0.55, 0.25
        body = paint("wall cabinet", (0.5, 0.46, 0.35), 0.4, 0.8, under=(0.32, 0.21, 0.12), under_metal=0)
        for z in (-0.02, -h, -h / 2):
            m.box((w, d, 0.02), (0, -d / 2, z), body, 0.002)
        for x in (-w / 2 + 0.01, 0, w / 2 - 0.01):
            m.box((0.02, d, h), (x, -d / 2, -h), body, 0.002)
        m.box((w - 0.01, 0.006, h - 0.01), (0, -0.003, -h + 0.005), body, 0)
        m.panel(w / 2 - 0.004, h - 0.004, 0.018, body, [(-w / 4 + 0.045, 0.045, w / 2 - 0.09, h - 0.094)], at=(-w / 4, -d - 0.0095, -h + 0.002))
        m.box((w / 2 - 0.08, 0.004, h - 0.08), (-w / 4, -d - 0.0095, -h + 0.04), glass("window glass", dirt=0.35), 0)
        m.box((w / 2 - 0.004, 0.018, h - 0.004), (w / 4, -d - 0.0095, -h + 0.002), body, 0.002)
        for s in (-1, 1):
            m.rod(0.01, 0.022, (s * 0.03, -d - 0.028, -h / 2), plain(*BRASS), "y", bevel=0.004)


@model("Tool board", 4, "wall")
def more_boards(m, v):
    w, h = ((1.3, 0.8), (0.7, 0.9), (1.2, 0.14), (1.1, 0.7))[v]

    def hang(tool, x, z, turn=0.0, out=0.02, *more):
        m.place = Matrix.Translation((x, -out, z)) @ Matrix.Rotation(math.radians(turn), 4, "Y")
        tool(m, *more)
        m.place = Matrix.Identity(4)
        if v != 2:
            m.tube([(x, -0.013, z + 0.012), (x, -out - 0.012, z + 0.008), (x, -out - 0.028, z + 0.018)], 0.0022, steel(), 8, 4)

    if v == 0:                                   # slatted steel, the heavier tools
        sheet = paint("slat board", (0.27, 0.285, 0.29), 0.4, 0.6)
        for k in range(8):
            m.box((w, 0.014, h / 8 - 0.008), (0, -0.007, -h + k * h / 8), sheet, 0.002)
        m.box((w - 0.006, 0.004, h - 0.012), (0, -0.003, -h + 0.002), plain(*DARK), 0)   # inside the edges of the slats, never level with them
        for tool, x, z in ((tools.mallet, -0.56, -0.09), (tools.crowbar, -0.42, -0.07), (tools.hacksaw, -0.24, -0.09), (tools.clamp, -0.03, -0.09), (tools.adjustable, 0.13, -0.09),
                           (tools.snips, 0.26, -0.09), (tools.wire_brush, 0.39, -0.09), (tools.ratchet, 0.52, -0.09),
                           (tools.chisel, 0.12, -0.46), (tools.file_, 0.22, -0.46), (tools.scraper, 0.34, -0.46), (tools.knife, 0.46, -0.46)):
            hang(tool, x, z, m.rng.uniform(-2, 2))
    elif v == 1:                                 # old door panel, tall
        for k in range(5):
            m.box((w / 5 - 0.002, 0.02, h), ((k - 2) * w / 5, -0.01, -h), old_wood(), 0.002)
        for z in (-0.12, -h + 0.06):
            m.box((w - 0.02, 0.006, 0.05), (0, -0.0225, z), old_wood(), 0.001)
        for tool, x, z in ((saw, -0.2, -0.17), (tools.square, 0.05, -0.17), (hammer, 0.22, -0.17), (pliers, 0.02, -0.55), (tools.roller, 0.2, -0.55)):
            hang(tool, x, z, m.rng.uniform(-4, 4), 0.03)
    elif v == 2:                                 # rail with drilled holes for the handles
        m.box((w, 0.075, 0.022), (0, -0.0375, -0.05), oak(), 0.003)
        m.box((w, 0.016, 0.12), (0, -0.008, -0.12), oak(), 0.003)
        colours = ((0.62, 0.05, 0.02), (0.72, 0.4, 0.01), (0.03, 0.12, 0.4), (0.03, 0.2, 0.06))
        for k in range(12):
            x = (k - 5.5) * 0.095
            m.rod(0.0165, 0.002, (x, -0.045, -0.0285), steel(), sides=24)
            hang(screwdriver if k % 3 else tools.chisel, x, 0.047, 0, 0.0295, colours[k % 4])
    else:                                        # pegboard with bins along the bottom
        holes = "".join(f'<circle cx="{12.5 + 25 * i}" cy="{12.5 + 25 * j}" r="3.4" fill="#0c0d0f"/>' for i in range(int(w * 40)) for j in range(int(h * 40)))
        m.box((w, 0.012, h), (0, -0.007, -h), pine(), 0.002)
        m.card(w - 0.006, h - 0.006, (0, -0.0134, -h / 2), art("pegboard brown", svg(1100, 700, f'<rect width="1100" height="700" fill="#b98d5c"/>{holes}'), width=2200, rough=0.6))
        for tool, x, z in ((hammer, -0.44, -0.09), (tools.adjustable, -0.28, -0.09), (pliers, -0.14, -0.09), (tools.snips, 0.02, -0.09), (tools.hacksaw, 0.2, -0.09), (tools.square, 0.4, -0.09)):
            hang(tool, x, z)
        for k, size in enumerate((1.1, 0.9, 0.75)):
            hang(spanner, -0.32 + k * 0.05, -0.36, 0, 0.018, size)
        for k in range(8):
            x, skin = (k - 3.5) * 0.132, plain(f"parts bin {k % 3}", ((0.02, 0.12, 0.42), (0.6, 0.02, 0.012), (0.72, 0.42, 0.01))[k % 3], 0.4, bump=0.1)
            for s in (-1, 1):
                m.shape([(-0.1, 0), (0, 0), (0, 0.07), (-0.055, 0.07), (-0.1, 0.035)], 0.003, (x + s * 0.0585, -0.014, -h + 0.02), skin, turn=(90, 0, 90), bevel=0)
            m.box((0.12, 0.1, 0.003), (x, -0.064, -h + 0.02), skin, 0)
            m.box((0.12, 0.003, 0.035), (x, -0.1125, -h + 0.02), skin, 0)


@model("Light switch", 4, "wall")
def more_switches(m, v):
    white = plain("switch white", (0.7, 0.69, 0.64), 0.3)
    if v == 0:                                   # round dimmer
        plate(m, 0.076, 0.12, white)
        m.rod(0.0195, 0.014, (0, -0.016, 0), white, "y", bevel=0.003)
        m.box((0.0025, 0.0006, 0.009), (0, -0.0232, 0.006), plain(*DARK), 0)
    elif v == 1:                                 # old brass dome with a lever
        brass = plain(*BRASS)
        m.rod(0.045, 0.012, (0, -0.006, 0), oak(), "y", bevel=0.003, sides=48)
        m.lathe([(0.034, 0), (0.033, 0.006), (0.024, 0.017), (0.01, 0.021), (0, 0.021)], (0, -0.012, 0), brass, 40, (90, 0, 0))
        m.rod(0.003, 0.022, (0, -0.034, 0.002), brass, turn=(55, 0, 0), top=0.0045)
    elif v == 2:                                 # red emergency stop
        m.box((0.08, 0.055, 0.08), (0, -0.0275, -0.04), plain("stop box", (0.72, 0.42, 0.01), 0.4), 0.006)
        m.rod(0.013, 0.02, (0, -0.063, 0), dark_steel(), "y")
        m.rod(0.022, 0.014, (0, -0.079, 0), plain("switch red", (0.6, 0.02, 0.012), 0.35), "y", bevel=0.004)
    else:                                        # wide two-lever isolator
        grey = paint("isolator", (0.27, 0.285, 0.29), 0.4, 0.8)
        m.box((0.18, 0.09, 0.26), (0, -0.045, -0.13), grey, 0.005)
        m.box((0.016, 0.03, 0.15), (0.1, -0.05, -0.03), plain("switch red", (0.6, 0.02, 0.012), 0.35), 0.004, turn=(18, 0, 0))
        m.rod(0.012, 0.02, (0.095, -0.045, -0.01), dark_steel(), "x")
        m.card(0.09, 0.06, (-0.02, -0.0906, 0.05), art("danger", svg(90, 60, '<rect width="90" height="60" fill="#e9b52a"/><path d="M45 6L68 46H22Z" fill="none" stroke="#1a1a1a" stroke-width="4"/>'
               '<path d="M47 16L39 32H46L42 43L53 27H46Z" fill="#1a1a1a"/>' + words(45, 56, 8, "400 V", "#1a1a1a")), rough=0.4))
        m.rod(0.014, 0.5, (0, -0.045, 0.13), steel())


@model("Wall socket", 4, "wall")
def more_sockets(m, v):
    white, hole = plain("switch white", (0.7, 0.69, 0.64), 0.3), plain(*DARK)

    def three_pin(x, y, z):
        m.rod(0.0225, 0.0012, (x, y - 0.0004, z), plain("socket well", (0.4, 0.39, 0.36), 0.5), "y", sides=40, bevel=0.0004)
        for dx, dz, r in ((0, 0.0128, 0.0047), (-0.0118, -0.0095, 0.004), (0.0118, -0.0095, 0.004)):
            m.rod(r, 0.0012, (x + dx, y - 0.0012, z + dz), hole, "y", sides=20, bevel=0)

    if v == 0:                                   # new kind: one three pin and two small
        plate(m, 0.12, 0.12, white)
        three_pin(-0.027, -0.009, 0)
        for z in (-0.026, 0.026):
            m.shape([(-0.018, 0), (-0.011, 0.009), (0.011, 0.009), (0.018, 0), (0.011, -0.009), (-0.011, -0.009)], 0.0012, (0.03, -0.0094, z), plain("socket well", (0.4, 0.39, 0.36), 0.5), turn=(90, 0, 0), bevel=0)
            for x in (-0.0095, 0, 0.0095):
                m.rod(0.0024, 0.0012, (0.03 + x, -0.0105, z + (0.002 if x == 0 else 0)), hole, "y", sides=14, bevel=0)
    elif v == 1:                                 # red three-phase inlet
        red = plain("phase red", (0.6, 0.02, 0.012), 0.4)
        m.box((0.1, 0.07, 0.13), (0, -0.035, -0.075), plain("phase grey", (0.42, 0.42, 0.41), 0.45), 0.008)
        m.rod(0.036, 0.05, (0, -0.088, -0.02), red, "y", bevel=0.003)
        m.rod(0.029, 0.002, (0, -0.1135, -0.02), hole, "y", bevel=0)
        for k in range(5):
            a = k * 2 * math.pi / 5
            m.rod(0.0035, 0.004, (0.018 * math.sin(a), -0.115, -0.02 + 0.018 * math.cos(a)), plain(*BRASS), "y", sides=12)
        m.box((0.075, 0.008, 0.08), (0, -0.095, 0.02), red, 0.003, turn=(-60, 0, 0))
        m.rod(0.012, 0.45, (0, -0.03, 0.055), steel())
    elif v == 2:                                 # weatherproof, flap up
        grey = plain("phase grey", (0.42, 0.42, 0.41), 0.45)
        m.box((0.09, 0.05, 0.11), (0, -0.025, -0.055), grey, 0.008)
        three_pin(0, -0.051, -0.008)
        m.box((0.084, 0.006, 0.075), (0, -0.068, 0.036), glass("clear plastic", (0.62, 0.8, 0.9), rough=0.05), 0.002, turn=(-55, 0, 0))
        m.rod(0.004, 0.084, (0, -0.053, 0.04), grey, "x")
        m.rod(0.012, 0.02, (0, -0.025, -0.073), black_plastic(), sides=8)
        m.tube([(0, -0.025, -0.07), (0, -0.02, -0.12), (0.01, -0.012, -0.3), (0.006, -0.012, -0.5)], 0.0055, black_plastic(), 10)
    else:                                        # long bench trunking with four
        body = plain("trunking", (0.7, 0.69, 0.64), 0.35)
        m.box((1.0, 0.045, 0.09), (0, -0.0225, -0.045), body, 0.004)
        for x in (-0.38, -0.13, 0.13, 0.38):
            m.box((0.086, 0.004, 0.08), (x, -0.0465, -0.04), white, 0.001)
            three_pin(x - 0.014, -0.049, 0)
            m.box((0.013, 0.006, 0.02), (x + 0.03, -0.0495, -0.01), white, 0.0015, turn=(9, 0, 0))
        for x in (-0.255, 0.255):
            m.box((0.004, 0.0465, 0.091), (x, -0.023, -0.0455), plain("socket well", (0.4, 0.39, 0.36), 0.5), 0)


@model("Pipe", 4, "ceiling")
def more_pipes(m, v, length=2.4):
    if v == 0:                                   # lagged, silver tape
        wrap = plain("pipe foil", (0.62, 0.63, 0.65), 0.35, 1.0, bump=0.9, grain=60)
        m.rod(0.055, length - 0.3, (0, 0, -0.12), wrap, "x", sides=40, bevel=0.012)
        m.rod(0.02, length, (0, 0, -0.12), plain("copper", (0.62, 0.27, 0.13), 0.3, 1.0), "x")
        for k in range(6):
            m.rod(0.0562, 0.045, (-0.9 + k * 0.36, 0, -0.12), plain("lag tape", (0.42, 0.42, 0.41), 0.5), "x", sides=40, bevel=0)
        for x in (-0.7, 0.75):
            m.tube([(x, 0.058 * math.cos(k * math.pi / 16), -0.12 + 0.058 * math.sin(k * math.pi / 16)) for k in range(33)], 0.003, steel(), 6, smooth=False)
            m.rod(0.004, 0.065, (x, 0, -0.065), steel(), sides=10)
    elif v == 1:                                 # a rack of five conduits
        for k in range(5):
            y = (k - 2) * 0.05
            m.rod(0.0125 if k != 3 else 0.018, length, (0, y, -0.09), (steel(), black_plastic(), steel(), plain("conduit orange", (0.72, 0.16, 0.01), 0.45), steel())[k], "x", sides=24)
        for x in (-0.85, 0.0, 0.85):
            m.box((0.04, 0.3, 0.022), (x, 0, -0.132), steel(), 0.002)
            for s in (-1, 1):
                m.rod(0.005, 0.14, (x, s * 0.135, -0.14), steel(), sides=10)
    elif v == 2:                                 # rusty main with an elbow and tee
        rust = scan("rusty_metal_04", 1.5, metal=0.4)
        end = length / 2 - 0.4
        m.rod(0.04, end + length / 2, ((end - length / 2) / 2, 0, -0.11), rust, "x", sides=36)
        m.tube([(end, 0, -0.11), (end + 0.05, 0, -0.115), (end + 0.08, 0, -0.15), (end + 0.085, 0, -0.2)], 0.045, rust, 28)
        m.rod(0.04, 0.55, (end + 0.085, 0, -0.75), rust, sides=36)
        for at, axis in (((end - 0.02, 0, -0.11), "x"), ((end + 0.085, 0, -0.22), "z"), ((-0.4, 0, -0.11), "x")):
            m.rod(0.052, 0.04, at, rust, axis, sides=8)
        m.rod(0.03, 0.16, (-0.4, -0.08, -0.11), rust, "y")
        m.rod(0.038, 0.02, (-0.4, -0.165, -0.11), dark_steel(), "y", sides=6)
        for x in (-0.95, 0.35):
            m.tube([(x, 0, 0), (x, 0, -0.06), (x, 0.038, -0.09), (x, 0.043, -0.12), (x, 0, -0.154), (x, -0.043, -0.12), (x, -0.038, -0.09), (x, 0, -0.06)], 0.004, steel(), 8)
    else:                                        # yellow gas line with a lever tap
        yellow = paint("gas yellow", (0.62, 0.36, 0.02), 0.4, 0.8)
        m.rod(0.017, length, (0, 0, -0.06), yellow, "x")
        m.rod(0.026, 0.07, (0.3, 0, -0.06), plain(*BRASS), "x", sides=8)
        m.rod(0.008, 0.03, (0.3, 0, -0.105), steel())
        m.box((0.12, 0.018, 0.004), (0.35, 0, -0.108), plain("switch red", (0.6, 0.02, 0.012), 0.35), 0.001)
        for x in (-1.0, -0.4, 0.05, 0.9):
            m.box((0.022, 0.05, 0.006), (x, 0, -0.006), steel(), 0.001)
            m.rod(0.0205, 0.018, (x, 0, -0.06), steel(), "x")
            m.rod(0.004, 0.04, (x, 0, -0.044), steel(), sides=8)


@model("Duct", 3, "ceiling")
def more_ducts(m, v, length=2.2):
    if v == 0:                                   # painted black, with a branch and a cone
        black, r, z = paint("duct black", (0.03, 0.032, 0.036), 0.4, 0.5), 0.15, -0.24
        m.rod(r, length, (0, 0, z), black, "x", sides=56)
        for x in (-length / 2 + 0.03, -0.35, 0.35, length / 2 - 0.03):
            m.rod(r + 0.006, 0.03, (x, 0, z), black, "x", sides=56)
        m.lathe([(0.09, -0.32), (0.09, -0.1), (0.1, 0)], (0, 0, z), black, 48, caps=False)
        m.lathe([(0.17, -0.42), (0.172, -0.415), (0.092, -0.32), (0.09, -0.32), (0.168, -0.415)], (0, 0, z), black, 48, caps=False)
        for x in (-0.7, 0.7):
            m.rod(0.004, 0.09, (x, 0, z + r), steel(), sides=10)
    elif v == 1:                                 # cloth tube, puffed up
        cloth = scan("denim_fabric", 0.4, tint=(1.0, 0.3, 0.2), saturation=0.2, value=1.2, family="cloth")
        r, z = 0.16, -0.26
        rings = [(r * (1 + 0.012 * math.sin(k * math.pi / 5) ** 2), k * length / 40) for k in range(41)]
        m.lathe(rings, (-length / 2, 0, z), cloth, 48, (0, 90, 0))
        m.rod(0.004, length, (0, 0, -0.05), steel(), "x", sides=8)
        for k in range(9):
            m.rod(0.0025, 0.05, ((k - 4) * 0.25, 0, -0.1), black_plastic(), sides=6)
        for k in range(26):
            for s in (-1, 1):
                m.rod(0.008, 0.001, ((k - 12.5) * 0.08, s * r * 0.71, z - r * 0.715), plain(*DARK), turn=(s * 45, 0, 0), sides=12, bevel=0)
    else:                                        # box fan unit between two round ends
        zinc = scan("rusty_metal_02", 2.5, saturation=0.08, value=0.62, metal=0.9, rough=0.36, bump=0.3)
        z = -0.27
        m.box((0.6, 0.42, 0.38), (0, 0, z - 0.19), zinc, 0.004)
        m.box((0.4, 0.004, 0.26), (0, -0.212, z - 0.13), zinc, 0.002)
        for x in (-0.18, 0.18):
            for dz in (-0.11, 0.11):
                m.rod(0.006, 0.005, (x, -0.2155, z + dz), steel(), "y", sides=6)
        m.card(0.13, 0.06, (0.0, -0.2146, z + 0.04), art("fan plate", svg(130, 60, '<rect width="130" height="60" fill="#c9ccce"/>' + words(65, 25, 15, "FAN UNIT 2", "#1a1a1a") + words(65, 45, 11, "230 V  180 W", "#1a1a1a", 400)), rough=0.35))
        for s in (-1, 1):
            m.rod(0.125, length / 2 - 0.3, (s * (length / 4 + 0.15), 0, z), zinc, "x", sides=56)
            m.rod(0.135, 0.05, (s * 0.325, 0, z), black_plastic(), "x", sides=56)
            for y in (-0.23, 0.23):
                m.box((0.04, 0.05, 0.004), (s * 0.24, y, z + 0.17), steel(), 0.001)
                m.rod(0.004, -z - 0.17, (s * 0.24, y, z + 0.17), steel(), sides=10)


@model("Hanging cable", 4, "ceiling")
def more_hanging(m, v):
    if v == 0:                                   # wire basket tray full of cables
        wire = steel()
        for y, z in ((-0.1, -0.14), (-0.1, -0.2), (-0.05, -0.2), (0, -0.2), (0.05, -0.2), (0.1, -0.2), (0.1, -0.14)):
            m.rod(0.0022, 2.2, (0, y, z), wire, "x", sides=6)
        for k in range(23):
            x = (k - 11) * 0.1
            m.tube([(x, -0.1, -0.14), (x, -0.1, -0.2), (x, 0.1, -0.2), (x, 0.1, -0.14)], 0.0022, wire, 6, 2, smooth=False)
        for n in range(9):
            colour = (black_plastic(), plain("cable grey", (0.3, 0.3, 0.3), 0.5), plain("cable blue", (0.02, 0.08, 0.32), 0.5), plain("cable orange", (0.72, 0.13, 0.008), 0.45))[n % 4]
            p, r = m.rng.uniform(0, 6), 0.0045
            m.tube([((k / 14 - 0.5) * 2.25, (n % 5 - 2) * 0.034 + 0.01 * math.sin(k * 0.8 + p), -0.193 + (n // 5) * 0.0095) for k in range(15)], r, colour, 8, 3)
        for x in (-0.8, 0.8):
            for y in (-0.1, 0.1):
                m.rod(0.003, 0.14, (x, y, -0.14), steel(), sides=8)
    elif v == 1:                                 # bare ends hanging from a box
        m.box((0.1, 0.1, 0.045), (0, 0, -0.045), plain("junction", (0.42, 0.42, 0.41), 0.5), 0.006)
        for n, colour in enumerate((plain("cable brown", (0.12, 0.045, 0.015), 0.45), plain("cable blue", (0.02, 0.08, 0.32), 0.5), plain("cable earth", (0.25, 0.4, 0.03), 0.5))):
            a = n * 2.1
            tip = (0.05 * math.cos(a), 0.05 * math.sin(a), -0.3 - 0.05 * n)
            m.tube([(0.01 * math.cos(a), 0.01 * math.sin(a), -0.04), (0.025 * math.cos(a), 0.025 * math.sin(a), -0.13), (0.02 * math.cos(a + 1), 0.02 * math.sin(a + 1), -0.22), tip], 0.0018, colour, 8)
            m.rod(0.0009, 0.014, (tip[0], tip[1], tip[2] - 0.013), plain("copper", (0.62, 0.27, 0.13), 0.3, 1.0), sides=6, bevel=0)
    elif v == 2:                                 # air hose reel
        red = paint("reel red", (0.36, 0.028, 0.02), 0.35, 0.7)
        m.box((0.12, 0.14, 0.008), (0, 0, -0.008), dark_steel(), 0.001)
        for y in (-0.065, 0.065):
            m.box((0.05, 0.006, 0.2), (0, y, -0.2), dark_steel(), 0.001)
        for y in (-0.05, 0.05):
            m.rod(0.15, 0.005, (0, y, -0.2), red, "y", sides=56)
        m.rod(0.012, 0.15, (0, 0, -0.2), steel(), "y")
        hose = plain("air hose", (0.02, 0.12, 0.42), 0.35)
        coil = [((0.09 + 0.012 * (k // 100)) * math.cos(k * 0.36), 0.04 * (1 - 2 * abs(((k / 100) % 2) - 1)), -0.2 + (0.09 + 0.012 * (k // 100)) * math.sin(k * 0.36)) for k in range(300)]
        m.tube(coil, 0.006, hose, 8, smooth=False)
        m.tube([(0.115, 0, -0.2), (0.122, 0, -0.3), (0.12, 0, -0.6), (0.125, 0, -0.95)], 0.006, hose, 10)
        m.rod(0.009, 0.05, (0.125, 0, -1.0), plain(*BRASS), sides=6)
    else:                                        # one long lazy loop with a plug
        cord = plain("cable orange", (0.72, 0.13, 0.008), 0.45)
        points = [(-0.8, 0, -0.02), (-0.75, 0, -0.18), (-0.45, 0.02, -0.5), (-0.1, 0.01, -0.55), (0.2, -0.01, -0.35), (0.35, 0, -0.08), (0.4, 0, -0.03), (0.44, 0.01, -0.12), (0.45, 0.02, -0.5), (0.44, 0.01, -0.85)]
        m.tube(points, 0.0045, cord, 10, 10)
        m.box((0.045, 0.03, 0.05), (0.44, 0.01, -0.9), black_plastic(), 0.008)
        for dx in (-0.011, 0.011):
            m.rod(0.0038, 0.02, (0.44 + dx, 0.01, -0.92), plain(*BRASS), sides=12)
        for x in (-0.8, 0.4):
            m.rod(0.0035, 0.016, (x, 0, -0.016), steel(), sides=10)
            m.tube([(x, 0, -0.01), (x, 0.014, -0.02), (x, 0.01, -0.036), (x, -0.01, -0.036), (x, -0.015, -0.022)], 0.003, steel(), 8)
