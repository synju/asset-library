"""What hangs on the outside of a building and stands against it, on its roof and at its doors.

Wall things have the wall behind them at y = 0; things that stand have it just behind their back.
"""

import math

import wheels
from bench_items import svg, words
from kit import (art, black_plastic, dark_steel, glass, model, old_wood, paint, pine, plain, rubber, scan, steel, white_plastic)

ZINC = ("zinc", (0.4, 0.42, 0.43), 0.5, 1.0)
DARK = ("dark hole", (0.008, 0.008, 0.008), 0.9)


def screws(m, spots, y):
    for x, z in spots:
        m.rod(0.006, 0.004, (x, y, z), steel(), "y", sides=10)


@model("Outside lamp", 5, "wall")
def outside_lamp(m, v):
    milk = plain("lamp glass", (0.7, 0.69, 0.64), 0.25, glow=(50.0, 140.0, 0.0, 100.0, 340.0)[v])          # about 800 lm; see conditions.py for when
    if v == 0:                                    # bulkhead lamp in a cage
        body = paint("lamp body", (0.12, 0.135, 0.15), 0.4, 0.7)
        m.rod(0.11, 0.035, (0, -0.0175, 0), body, "y")
        m.lathe([(0, 0.085), (0.05, 0.078), (0.08, 0.055), (0.09, 0.0)][::-1], (0, -0.034, 0), milk, turn=(90, 0, 0))
        for a in (0, 60, 120):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            m.tube([(-0.1 * c, -0.034, -0.1 * s), (-0.075 * c, -0.105, -0.075 * s), (0, -0.128, 0), (0.075 * c, -0.105, 0.075 * s), (0.1 * c, -0.034, 0.1 * s)], 0.004, body, 8)
    elif v == 1:                                  # barn lamp on a bent arm
        shade = paint("barn lamp", (0.05, 0.11, 0.085), 0.35, 0.5)
        m.rod(0.05, 0.015, (0, -0.0075, 0), shade, "y")
        m.tube([(0, -0.01, 0), (0, -0.13, 0.08), (0, -0.3, 0.12), (0, -0.4, 0.03), (0, -0.4, -0.03)], 0.011, shade, 12, 10)
        m.lathe([(0.17, -0.17), (0.165, -0.165), (0.1, -0.11), (0.045, -0.09), (0.04, -0.03), (0.02, -0.02)], (0, -0.4, 0), shade)
        m.lathe([(0.0, -0.155), (0.03, -0.145), (0.032, -0.12), (0.015, -0.09)], (0, -0.4, 0), milk)
    elif v == 2:                                  # floodlight with a sensor
        body = black_plastic()
        m.box((0.09, 0.05, 0.07), (0, -0.025, -0.035), body, 0.006)
        m.box((0.2, 0.045, 0.14), (0, -0.115, -0.02), body, 0.008, turn=(24, 0, 0))
        m.box((0.175, 0.004, 0.115), (0, -0.138, -0.018), glass("window glass"), 0, turn=(24, 0, 0))
        m.box((0.16, 0.003, 0.1), (0, -0.1345, -0.01), plain("led field", (0.75, 0.7, 0.45), 0.5, glow=105.0), 0, turn=(24, 0, 0))
        m.box((0.03, 0.06, 0.02), (0, -0.07, 0.0), body, 0.003)
        m.rod(0.024, 0.045, (0, -0.045, -0.075), body, "y")
        m.lathe([(0, 0.02), (0.014, 0.015), (0.02, 0.0)][::-1], (0, -0.067, -0.075), milk, turn=(90, 0, 0))
    elif v == 3:                                  # up and down
        body = paint("wall tube", (0.27, 0.285, 0.29), 0.35, 0.3)
        m.box((0.07, 0.04, 0.1), (0, -0.02, -0.05), body, 0.004)
        m.rod(0.045, 0.2, (0, -0.075, -0.1), body)
        for z in (-0.1005, 0.0985):
            m.rod(0.038, 0.002, (0, -0.075, z), milk)
    else:                                         # lantern
        body = paint("lantern", (0.03, 0.032, 0.036), 0.4, 0.5)
        m.box((0.09, 0.015, 0.16), (0, -0.0075, -0.1), body, 0.004)
        m.tube([(0, -0.01, -0.04), (0, -0.06, 0.05), (0, -0.13, 0.08), (0, -0.14, 0.03)], 0.007, body, 10)
        for x in (-1, 1):
            for y in (-1, 1):
                m.box((0.009, 0.009, 0.17), (x * 0.05, -0.14 + y * 0.05, -0.17), body, 0.002)
        for z, w in ((-0.18, 0.125), (0.0, 0.13)):
            m.box((w, w, 0.012), (0, -0.14, z), body, 0.003)
        m.lathe([(0.088, 0.012), (0.03, 0.05), (0.012, 0.055), (0.01, 0.07)], (0, -0.14, 0), body, sides=4, turn=(0, 0, 45))
        m.box((0.092, 0.092, 0.165), (0, -0.14, -0.168), glass("window glass", dirt=0.3), 0)
        m.rod(0.012, 0.07, (0, -0.14, -0.168), milk)


@model("Meter box", 4, "wall")
def meter_box(m, v):
    grey = paint("meter box", (0.27, 0.285, 0.29), 0.45, 0.7)
    if v == 0:                                    # electricity, with its pipes up and down
        m.box((0.4, 0.2, 0.55), (0, -0.1, -0.27), grey, 0.006)
        m.box((0.36, 0.008, 0.5), (0, -0.204, -0.245), grey, 0.003)
        m.box((0.16, 0.004, 0.11), (0, -0.2085, 0.07), glass("window glass", dirt=0.3), 0)
        m.card(0.14, 0.09, (0, -0.2084, 0.125), art("meter face", svg(140, 90, '<rect width="140" height="90" fill="#dcdad0"/><rect x="25" y="20" width="90" height="22" fill="#16181b"/>'
               + words(70, 38, 17, "048213", "#f1ede2") + words(70, 68, 12, "kWh", "#16181b", 400))))
        m.card(0.09, 0.08, (-0.08, -0.2084, -0.1), art("volt sign", svg(90, 80, '<rect width="90" height="80" fill="#e8b51d"/><path d="M45 6L84 74H6Z" fill="none" stroke="#111" stroke-width="5"/><path d="M50 24L36 48H46L40 66L56 42H46Z" fill="#111"/>')))
        m.rod(0.012, 0.012, (0.15, -0.211, 0), black_plastic(), "y")
        for x, a, b in ((-0.1, 0.28, 1.0), (0.1, 0.28, 1.0), (0, -1.05, -0.27)):
            m.rod(0.016, b - a, (x, -0.025, a), plain("conduit", (0.42, 0.42, 0.41), 0.5))
            for z in (a + 0.15, b - 0.12):
                m.box((0.06, 0.045, 0.014), (x, -0.022, z), steel(), 0.001)
    elif v == 1:                                  # gas: pipe, tap and meter without a box
        yellow = paint("gas pipe", (0.62, 0.36, 0.02), 0.4, 0.8)
        m.box((0.26, 0.17, 0.3), (0, -0.115, -0.15), plain("gas meter", (0.5, 0.5, 0.47), 0.45), 0.02)
        m.box((0.13, 0.006, 0.07), (0, -0.202, 0.02), black_plastic(), 0.003)
        m.card(0.11, 0.03, (0, -0.2056, 0.055), art("gas count", svg(110, 30, '<rect width="110" height="30" fill="#101214"/>' + words(55, 23, 21, "02917.4", "#f1ede2"))))
        m.tube([(-0.09, -0.1, 0.14), (-0.09, -0.1, 0.24), (-0.2, -0.1, 0.27), (-0.24, -0.06, 0.2), (-0.24, -0.05, -0.2), (-0.24, -0.05, -0.75)], 0.014, yellow, 14, 10)
        m.tube([(0.09, -0.1, 0.14), (0.09, -0.1, 0.26), (0.09, -0.06, 0.34), (0.09, -0.04, 0.42), (0.09, 0.03, 0.46)], 0.014, yellow, 14, 10)
        m.box((0.02, 0.04, 0.1), (-0.24, -0.075, -0.1), plain("tap red", (0.5, 0.02, 0.015), 0.4), 0.004)
        for z in (-0.6, 0.05):
            m.box((0.06, 0.05, 0.02), (-0.24, -0.025, z), steel(), 0.002)
    elif v == 2:                                  # two small ones with pipe between
        for x, z, w, h in ((-0.14, 0.0, 0.22, 0.3), (0.15, 0.05, 0.16, 0.2)):
            m.box((w, 0.12, h), (x, -0.06, z - 0.1), grey, 0.008)
            m.box((w - 0.03, 0.006, h - 0.03), (x, -0.123, z - 0.085), grey, 0.002)
            screws(m, [(x + s * (w / 2 - 0.022), z - 0.1 + t) for s in (-1, 1) for t in (0.025, h - 0.025)], -0.128)
        m.rod(0.011, 0.1, (0.02, -0.03, 0.06), plain("conduit", (0.42, 0.42, 0.41), 0.5), "x")
        m.tube([(-0.14, -0.03, -0.1), (-0.14, -0.03, -0.5), (-0.14, -0.02, -0.9)], 0.011, plain("conduit", (0.42, 0.42, 0.41), 0.5), 10)
        m.tube([(0.15, -0.02, 0.15), (0.15, -0.02, 0.6), (0.17, -0.02, 0.95)], 0.007, black_plastic(), 8)
        m.box((0.05, 0.012, 0.07), (-0.14, -0.13, 0.03), plain("switch red", (0.45, 0.02, 0.015), 0.4), 0.004)
    else:                                         # wide low cupboard with two doors
        m.box((0.75, 0.22, 0.6), (0, -0.11, -0.3), grey, 0.006)
        for s in (-1, 1):
            m.box((0.355, 0.01, 0.55), (s * 0.182, -0.225, -0.275), grey, 0.003)
            for k in range(5):
                m.box((0.2, 0.006, 0.012), (s * 0.182, -0.231, 0.16 + k * 0.022), grey, 0.001, turn=(30, 0, 0))
        m.box((0.02, 0.02, 0.09), (0.03, -0.238, -0.05), dark_steel(), 0.003)
        m.box((0.79, 0.26, 0.02), (0, -0.13, 0.3), grey, 0.003, turn=(4, 0, 0))


@model("Air conditioner", 3, "wall")
def air_conditioner(m, v):
    """The part that hangs outside, on its brackets."""
    shell = plain("ac shell", ((0.62, 0.61, 0.56), (0.42, 0.42, 0.41), (0.72, 0.71, 0.67))[v], 0.45)
    w, h, d = ((0.8, 0.56, 0.29), (0.72, 0.5, 0.26), (0.86, 0.68, 0.32))[v]
    m.box((w, d, h), (0, -0.1 - d / 2, -h / 2), shell, 0.012)
    x, r, face = -w * 0.13, h * 0.42, -0.1 - d
    m.rod(r, 0.004, (x, face - 0.001, 0), plain(*DARK), "y")
    for k in range(3):                            # the fan
        a = 2 * math.pi * k / 3 + 0.4
        m.box((r * 0.9, 0.003, r * 0.5), (x + math.cos(a) * r * 0.48, face - 0.004, math.sin(a) * r * 0.48 - r * 0.25), plain("fan grey", (0.2, 0.205, 0.21), 0.5), 0, turn=(0, -math.degrees(a), 0))
    for k in range(1, 7):
        ring = r * k / 6
        m.tube([(x + ring * math.cos(2 * math.pi * n / 20), face - 0.013, ring * math.sin(2 * math.pi * n / 20)) for n in range(21)], 0.0022, black_plastic(), 6, 1, smooth=False)
    for a in range(0, 180, 30):
        m.box((2 * r, 0.004, 0.004), (x, face - 0.013, -0.002), black_plastic(), 0, turn=(0, a, 0))
    for k in range(9):                            # slots beside it
        m.box((w * 0.18, 0.004, 0.012), (w * 0.38, face - 0.002, -h * 0.36 + k * h * 0.08), plain(*DARK), 0)
    for s in (-1, 1):
        m.box((0.035, 0.1 + d, 0.035), (s * w * 0.34, -(0.1 + d) / 2, -h / 2 - 0.037), steel(), 0.002)
        m.box((0.035, 0.006, 0.38), (s * w * 0.34, -0.003, -h / 2 - 0.34), steel(), 0.001)
        m.tube([(s * w * 0.34, -0.01, -h / 2 - 0.3), (s * w * 0.34, -d, -h / 2 - 0.03)], 0.008, steel(), 8, smooth=False)
    m.tube([(w / 2, -0.2, -h * 0.25), (w / 2 + 0.07, -0.19, -h * 0.25), (w / 2 + 0.1, -0.08, -h * 0.1), (w / 2 + 0.1, -0.04, h * 0.3), (w / 2 + 0.1, 0.03, h * 0.42)], 0.024, plain("pipe wrap", (0.5, 0.5, 0.48), 0.9), 14, 8)
    m.tube([(w / 2 - 0.1, -0.15, -h / 2), (w / 2 - 0.05, -0.08, -h / 2 - 0.12), (w / 2 - 0.04, -0.02, -h / 2 - 0.3), (w / 2 - 0.03, -0.02, -h / 2 - 0.75)], 0.009, plain("gutter plastic", (0.62, 0.61, 0.57), 0.4), 10)


@model("Outside vent", 5, "wall")
def outside_vent(m, v):
    if v == 0:                                    # slatted grille
        frame = paint("grille", (0.27, 0.285, 0.29), 0.45, 0.6)
        m.box((0.3, 0.004, 0.3), (0, -0.003, -0.15), plain(*DARK), 0)
        for s in (-1, 1):
            m.box((0.025, 0.03, 0.34), (s * 0.158, -0.015, -0.17), frame, 0.002)
            m.box((0.3, 0.029, 0.025), (0, -0.015, s * 0.158 - 0.0125), frame, 0.002)
        for k in range(8):
            m.box((0.292, 0.004, 0.045), (0, -0.018, -0.148 + k * 0.036), frame, 0, turn=(-42, 0, 0))
    elif v == 1:                                  # hood
        m.rod(0.085, 0.012, (0, -0.006, 0), steel(), "y")
        m.rod(0.07, 0.07, (0, -0.045, 0), steel(), "y")
        m.lathe([(0.082, 0), (0.08, 0.03), (0.055, 0.07), (0.0, 0.085)], (0, -0.07, 0), steel(), turn=(62, 0, 0))
        m.rod(0.066, 0.003, (0, -0.0815, 0), plain(*DARK), "y")
    elif v == 2:                                  # big fan behind bars
        frame = paint("fan frame", (0.055, 0.12, 0.17), 0.45, 0.9)
        for s in (-1, 1):
            m.box((0.05, 0.09, 0.56), (s * 0.255, -0.045, -0.28), frame, 0.003)
            m.box((0.46, 0.088, 0.05), (0, -0.045, s * 0.255 - 0.025), frame, 0.003)
        m.box((0.47, 0.006, 0.47), (0, -0.004, -0.235), plain(*DARK), 0)
        for k in range(5):
            a = 2 * math.pi * k / 5
            m.box((0.17, 0.004, 0.1), (math.cos(a) * 0.115, -0.045, math.sin(a) * 0.115 - 0.05), steel(), 0.001, turn=(28 * math.cos(a), -math.degrees(a), 0))
        m.rod(0.04, 0.06, (0, -0.045, 0), dark_steel(), "y")
        for k in range(-5, 6):
            m.rod(0.0035, 0.47, (k * 0.042, -0.087, -0.235), dark_steel(), sides=8)
        m.rod(0.005, 0.47, (0, -0.082, 0), dark_steel(), "x", sides=8)
    elif v == 3:                                  # air bricks
        clay = scan("red_plaster_weathered", 1.0)
        m.box((0.23, 0.012, 0.15), (0, -0.006, -0.075), clay, 0.002)
        for j in range(3):
            for k in range(8):
                m.box((0.015, 0.003, 0.03), (-0.091 + k * 0.026, -0.0125, -0.06 + j * 0.044), plain(*DARK), 0)
    else:                                         # flue of a stove, up along the wall
        pipe = steel()
        m.rod(0.085, 0.012, (0, -0.006, 0), pipe, "y")
        m.tube([(0, 0, 0), (0, -0.1, 0), (0, -0.14, 0.06), (0, -0.14, 0.16)], 0.058, pipe, 20, 8)
        m.rod(0.058, 0.62, (0, -0.14, 0.14), pipe)
        for z in (0.2, 0.52):
            m.rod(0.063, 0.03, (0, -0.14, z), pipe)
            m.box((0.02, 0.1, 0.02), (0, -0.05, z + 0.005), dark_steel(), 0.001)
        for k in range(4):
            a = math.pi * (k / 2 + 0.25)
            m.box((0.01, 0.01, 0.07), (math.cos(a) * 0.05, -0.14 + math.sin(a) * 0.05, 0.75), pipe, 0)
        m.lathe([(0.095, 0), (0.09, 0.012), (0.01, 0.05)], (0, -0.14, 0.81), pipe)


@model("Hose", 3, "wall")
def hose(m, v):
    """A tap and its garden hose."""
    colour = plain("garden hose", ((0.03, 0.2, 0.06), (0.62, 0.36, 0.02), (0.02, 0.12, 0.42))[v], 0.45)
    brass = plain("brass", (0.62, 0.42, 0.16), 0.3, 1.0)

    def tap(x, z):
        m.rod(0.02, 0.006, (x, -0.003, z), brass, "y")
        m.rod(0.011, 0.07, (x, -0.035, z), brass, "y")
        m.tube([(x, -0.06, z), (x, -0.09, z), (x, -0.1, z - 0.02), (x, -0.1, z - 0.05)], 0.01, brass, 12)
        m.rod(0.005, 0.04, (x, -0.065, z), brass)
        m.box((0.05, 0.012, 0.008), (x, -0.065, z + 0.04), plain("tap red", (0.5, 0.02, 0.015), 0.4), 0.003)
        m.rod(0.012, 0.6, (x, -0.022, z - 0.62), plain("copper", (0.62, 0.27, 0.13), 0.3, 1.0))
    tap(-0.33, 0.0)
    if v < 2:                                     # hung over a bracket, in loops
        m.box((0.12, 0.012, 0.16), (0.05, -0.006, 0.0), dark_steel(), 0.003)
        m.tube([(-0.03, -0.01, 0.12), (-0.03, -0.17, 0.12), (-0.03, -0.18, 0.17)], 0.007, dark_steel(), 10)
        m.tube([(0.13, -0.01, 0.12), (0.13, -0.17, 0.12), (0.13, -0.18, 0.17)], 0.007, dark_steel(), 10)
        for k in range(6):
            y, r, deep = -0.03 - k * 0.022, 0.17 + 0.012 * (k * 7 % 4), 0.42 + 0.03 * (k * 5 % 4)
            m.tube([(0.05 + r * math.sin(2 * math.pi * n / 14), y - 0.004 * math.sin(n), 0.145 - deep * (1 - math.cos(2 * math.pi * n / 14)) / 2) for n in range(15)], 0.0095, colour, 10, 3)
        m.tube([(-0.33, -0.1, -0.05), (-0.33, -0.1, -0.2), (-0.24, -0.09, -0.32), (-0.12, -0.06, -0.24), (-0.09, -0.04, -0.1)], 0.0095, colour, 10)
    else:                                         # on a reel
        box = plain("reel plastic", (0.05, 0.052, 0.056), 0.45)
        for y in (-0.05, -0.23):
            m.rod(0.21, 0.014, (0.08, y, -0.1), box, "y", sides=48)
        m.rod(0.07, 0.18, (0.08, -0.14, -0.1), box, "y")
        for k in range(8):
            m.tube([(0.08 + 0.155 * math.cos(2 * math.pi * n / 20), -0.068 - k * 0.0205, -0.1 + 0.155 * math.sin(2 * math.pi * n / 20)) for n in range(21)], 0.0098, colour, 10, 2)
        m.box((0.06, 0.05, 0.3), (0.08, -0.024, -0.25), box, 0.004)
        m.tube([(0.08, -0.237, -0.1), (0.08, -0.26, -0.1), (0.2, -0.265, -0.04), (0.2, -0.32, -0.04)], 0.008, steel(), 8)
        m.tube([(-0.33, -0.1, -0.05), (-0.33, -0.1, -0.22), (-0.2, -0.1, -0.36), (-0.07, -0.13, -0.24)], 0.0098, colour, 10)


SIGNS = (("sign workshop", 0.9, 0.34, '<rect width="900" height="340" fill="#1f3b33"/><rect x="16" y="16" width="868" height="308" fill="none" stroke="#e6cf8a" stroke-width="7"/>'
          + words(450, 160, 84, "WERNER &amp; ZOON", "#e6cf8a") + words(450, 256, 60, "REPAIRS  -  WELDING", "#f1ede2", 400)),
         ("sign private", 0.4, 0.28, '<rect width="400" height="280" fill="#f1ede2"/><rect width="400" height="86" fill="#a8231a"/>' + words(200, 62, 54, "PRIVATE", "#fff")
          + words(200, 160, 42, "NO ENTRY", "#1b1b1d") + words(200, 225, 30, "report to office", "#1b1b1d", 400)),
         ("sign parking", 0.3, 0.42, '<rect width="300" height="420" fill="#f1ede2"/><circle cx="150" cy="140" r="96" fill="#1f4f9c" stroke="#a8231a" stroke-width="26"/><path d="M84 74L216 206" stroke="#a8231a" stroke-width="26"/>'
          + words(150, 310, 44, "KEEP", "#1b1b1d") + words(150, 368, 44, "CLEAR", "#1b1b1d")),
         ("sign camera", 0.26, 0.3, '<rect width="260" height="300" fill="#e8b51d"/><rect x="60" y="66" width="110" height="60" rx="8" fill="#16181b"/><path d="M170 82L212 64V128L170 110Z" fill="#16181b"/>'
          + words(130, 200, 40, "CAMERA", "#16181b") + words(130, 246, 34, "IN USE", "#16181b")),
         ("sign tyres", 0.8, 0.5, '<rect width="800" height="500" fill="#d9d4c4"/><circle cx="190" cy="250" r="150" fill="#1b1b1d"/><circle cx="190" cy="250" r="72" fill="#d9d4c4"/><circle cx="190" cy="250" r="30" fill="#a8231a"/>'
          + words(570, 220, 92, "TYRES", "#a8231a") + words(570, 310, 52, "NEW + USED", "#1b1b1d") + words(570, 385, 40, "since 1974", "#1b1b1d", 400)))


@model("Wall sign", 6, "wall")
def wall_sign(m, v):
    if v < 5:
        name, w, h, drawing = SIGNS[v]
        m.box((w, 0.008, h), (0, -0.012, -h / 2), plain("sign back", (0.4, 0.42, 0.43), 0.5, 0.8), 0.001)
        m.card(w - 0.004, h - 0.004, (0, -0.0166, 0), art(name, svg(round(w * 1000), round(h * 1000), drawing), width=768, rough=0.4))
        for x in (-1, 1):
            m.box((0.03, 0.01, h * 0.8), (x * w * 0.32, -0.004, -h * 0.4), steel(), 0)
        screws(m, [(x * (w / 2 - 0.025), z * (h / 2 - 0.025)) for x in (-1, 1) for z in (-1, 1)], -0.018)
    else:                                         # hanging out from the wall
        iron = paint("sign arm", (0.03, 0.032, 0.036), 0.45, 0.6)
        m.box((0.05, 0.012, 0.3), (0, -0.006, -0.05), iron, 0.003)
        m.tube([(0, -0.01, 0.2), (0, -0.66, 0.2)], 0.012, iron, 12, smooth=False)
        m.tube([(0, -0.01, 0.0), (0, -0.2, 0.05), (0, -0.4, 0.19)], 0.007, iron, 10)
        m.box((0.02, 0.5, 0.36), (0, -0.38, -0.22), scan("weathered_planks", 1.2, value=1.2), 0.004)
        picture = art("sign hanging", svg(500, 360, '<rect width="500" height="360" fill="#8e1a12"/><rect x="14" y="14" width="472" height="332" fill="none" stroke="#f1ede2" stroke-width="6"/>'
                      + words(250, 150, 74, "JOINERY", "#f1ede2") + words(250, 240, 50, "&amp; REPAIR", "#f1ede2", 400)), width=640, rough=0.5)
        for s in (-1, 1):
            m.card(0.48, 0.34, (s * 0.0106, -0.38, -0.04), picture, (90, 0, 90 * s))
        for y in (-0.2, -0.56):
            m.tube([(0, y, 0.2), (0, y, 0.135)], 0.004, iron, 8, smooth=False)


@model("House number", 4, "wall")
def house_number(m, v):
    text, back, ink = (("14", "#17324d", "#f2ead6"), ("7", "#f1ede2", "#16181b"), ("128", "#26282c", "#e6cf8a"), ("23", "#1f5a3c", "#f1ede2"))[v]
    w = 0.13 if len(text) < 3 else 0.2
    m.box((w, 0.008, 0.13), (0, -0.004, -0.065), white_plastic(), 0.003)
    m.card(w - 0.004, 0.126, (0, -0.0086, 0), art(f"number {text}", svg(round(w * 1000), 130, f'<rect width="{round(w * 1000)}" height="130" fill="{back}"/><rect x="6" y="6" width="{round(w * 1000) - 12}" height="118" fill="none" stroke="{ink}" stroke-width="3"/>'
           + words(w * 500, 96, 84, text, ink)), rough=0.25, coat=0.5))


@model("Letter box", 3, "wall")
def letter_box(m, v):
    body = paint("letter box", ((0.36, 0.028, 0.02), (0.05, 0.11, 0.085), (0.03, 0.032, 0.036))[v], 0.35, 0.6)
    w, h, d = ((0.26, 0.34, 0.12), (0.36, 0.26, 0.1), (0.24, 0.38, 0.1))[v]
    m.box((w, d, h), (0, -d / 2, -h / 2), body, 0.008)
    m.box((w + 0.02, d + 0.03, 0.012), (0, -d / 2 - 0.008, h / 2 + 0.002), body, 0.003, turn=(6, 0, 0))
    m.box((w * 0.78, 0.004, 0.03), (0, -d - 0.001, h * 0.28), plain(*DARK), 0)
    m.box((w * 0.82, 0.006, 0.034), (0, -d - 0.006, h * 0.28 + 0.008), body, 0.002, turn=(-20, 0, 0))
    m.box((w * 0.82, 0.005, h * 0.55), (0, -d - 0.002, -h * 0.42), body, 0.002)
    m.rod(0.009, 0.006, (w * 0.3, -d - 0.006, -h * 0.05), steel(), "y")
    if v == 1:
        m.box((0.2, 0.11, 0.0014), (-0.012, -d - 0.035, h * 0.28 - 0.0005), plain("paper", (0.7, 0.68, 0.62), 0.9), 0, turn=(8, 0, 0))      # post that lies in the slot, below the flap, and sticks out
        for x in (-0.12, 0.12):                   # the paper holder below
            m.tube([(x, -0.01, -h / 2), (x, -0.02, -h / 2 - 0.09), (x, -0.09, -h / 2 - 0.09), (x, -0.1, -h / 2 - 0.04)], 0.004, steel(), 8)


@model("Wall cable", 4, "wall")
def wall_cable(m, v):
    """Cables and pipes along a wall. z = 0 is about the middle."""
    grey = plain("conduit", (0.42, 0.42, 0.41), 0.5)
    if v == 0:                                    # pipe with a junction box, one end into the wall
        m.box((0.12, 0.06, 0.12), (0, -0.03, -0.06), grey, 0.005)
        screws(m, [(x * 0.045, z * 0.045) for x in (-1, 1) for z in (-1, 1)], -0.062)
        m.rod(0.013, 1.1, (0, -0.022, 0.06), grey)
        m.rod(0.013, 0.8, (0.46, -0.022, 0), grey, "x")
        m.tube([(-0.06, -0.022, 0), (-0.3, -0.022, 0), (-0.36, -0.022, -0.06), (-0.36, -0.022, -0.9)], 0.013, grey, 12, 8)
        for x, z in ((0, 0.4), (0, 0.95), (-0.36, -0.4), (-0.36, -0.8)):
            m.box((0.05, 0.038, 0.014), (x, -0.019, z), steel(), 0.001)
        for x in (0.25, 0.7):
            m.box((0.014, 0.038, 0.05), (x, -0.019, -0.025), steel(), 0.001)
    elif v == 1:                                  # loose black cable, hanging between its clips
        spots = [(-0.9 + k * 0.36, -0.012, 0.25 + 0.02 * (k * 3 % 4)) for k in range(6)]
        line = []
        for a, b in zip(spots, spots[1:]):
            line += [a, ((a[0] + b[0]) / 2, -0.02, min(a[2], b[2]) - 0.05)]
        m.tube([*line, spots[-1], (0.95, -0.014, 0.1), (0.96, -0.014, -0.5), (0.95, -0.014, -1.0)], 0.007, black_plastic(), 8, 5)
        for x, y, z in spots:
            m.box((0.02, 0.022, 0.012), (x, -0.011, z), white_plastic(), 0.002)
        m.tube([(-0.9, -0.012, 0.25), (-1.0, -0.02, 0.28), (-1.02, 0.02, 0.3)], 0.007, black_plastic(), 8)
    elif v == 2:                                  # three pipes side by side, wrapped and bare
        for x, r, stuff in ((-0.08, 0.02, plain("copper", (0.62, 0.27, 0.13), 0.3, 1.0)), (0.0, 0.03, plain("pipe wrap", (0.5, 0.5, 0.48), 0.9)), (0.09, 0.02, grey)):
            m.tube([(x, 0.02, -0.85), (x, -0.03, -0.84), (x, -0.045, -0.78), (x, -0.045, 0.78), (x, -0.03, 0.84), (x, 0.02, 0.85)], r, stuff, 14, 6)
        for z in (-0.6, 0, 0.6):
            m.box((0.28, 0.02, 0.03), (0, -0.01, z), steel(), 0.002)
            m.box((0.28, 0.008, 0.026), (0, -0.074, z + 0.002), steel(), 0.001)
    else:                                         # socket with a lid, fed from below
        m.box((0.09, 0.055, 0.15), (0, -0.0275, -0.075), grey, 0.008)
        m.box((0.078, 0.02, 0.066), (0, -0.064, -0.066), grey, 0.005, turn=(-14, 0, 0))
        m.box((0.07, 0.01, 0.06), (0, -0.058, 0.008), white_plastic(), 0.004)
        m.rod(0.011, 0.62, (0, -0.02, -0.69), grey)
        for z in (-0.25, -0.55):
            m.box((0.045, 0.034, 0.014), (0, -0.017, z), steel(), 0.001)


@model("Alarm", 4, "wall")
def alarm(m, v):
    if v == 0:                                    # siren box
        m.box((0.26, 0.08, 0.26), (0, -0.04, -0.13), plain("siren", (0.72, 0.16, 0.01), 0.4), 0.012)
        m.card(0.2, 0.1, (0, -0.0806, 0.01), art("siren print", svg(200, 100, '<rect width="200" height="100" fill="#f1ede2"/>' + words(100, 58, 44, "SENTRY", "#1f3f7a") + words(100, 86, 18, "0800 314 159", "#16181b", 400))))
        m.box((0.12, 0.03, 0.035), (0, -0.06, -0.115), plain("strobe", (0.02, 0.12, 0.42), 0.15), 0.008)
    elif v == 1:                                  # camera on an arm
        shell = white_plastic()
        m.rod(0.04, 0.012, (0, -0.006, 0), shell, "y")
        m.tube([(0, -0.01, 0), (0, -0.09, 0), (0, -0.12, -0.03)], 0.012, shell, 12)
        m.box((0.075, 0.2, 0.07), (0, -0.18, -0.1), shell, 0.01, turn=(16, 0, 14))
        m.box((0.09, 0.22, 0.008), (0, -0.19, -0.028), shell, 0.003, turn=(16, 0, 14))
        m.rod(0.026, 0.006, (0.0245, -0.275, -0.094), plain("lens", (0.01, 0.01, 0.014), 0.1), "y", turn=(106, 0, 14))
    elif v == 2:                                  # dome camera
        m.rod(0.06, 0.03, (0, -0.015, 0), white_plastic(), "y")
        m.lathe([(0.05, 0), (0.045, 0.022), (0.028, 0.04), (0, 0.047)], (0, -0.03, 0), plain("dome", (0.012, 0.012, 0.016), 0.08), turn=(90, 0, 0))
    else:                                         # bell
        m.box((0.09, 0.05, 0.07), (0, -0.025, -0.16), black_plastic(), 0.005)
        m.lathe([(0.1, 0), (0.1, 0.012), (0.085, 0.045), (0.03, 0.058), (0, 0.06)], (0, -0.02, 0), paint("bell", (0.36, 0.028, 0.02), 0.35, 0.8), turn=(90, 0, 0))
        m.rod(0.01, 0.012, (0, -0.084, 0), steel(), "y")


@model("Satellite dish", 2, "wall")
def satellite_dish(m, v):
    pale = paint("dish", ((0.62, 0.61, 0.56), (0.27, 0.285, 0.29))[v], 0.45, 0.6)
    r = (0.33, 0.24)[v]
    m.box((0.12, 0.012, 0.18), (0, -0.006, -0.09), steel(), 0.002)
    m.tube([(0, -0.01, 0), (0, -0.2, 0), (0, -0.24, 0.05), (0, -0.24, 0.2)], 0.018, steel(), 14)
    outer = m.place
    m.place = outer @ m._move(0, -0.29, 0.2, (62, 0, 28))
    curve = [(r * k / 8, 0.1 * r * (k / 4) ** 2) for k in range(9)]
    m.lathe([*curve, (r + 0.006, curve[-1][1]), *[(a, b - 0.006) for a, b in curve[::-1]]], (0, 0, 0), pale, sides=48, caps=False)
    m.tube([(0, -r * 0.95, 0.12 * r), (0, -r * 0.8, r * 0.7), (0, -0.02, r * 1.25)], 0.008, steel(), 10)
    m.rod(0.022, 0.07, (0, -0.01, r * 1.2), white_plastic())
    m.place = outer
    m.tube([(0.02, -0.22, 0.02), (0.05, -0.1, -0.03), (0.05, -0.012, -0.12), (0.05, -0.012, -0.9)], 0.0035, black_plastic(), 6)


@model("Garden tools", 3, "wall")
def garden_tools(m, v):
    """On hooks: z = 0 is the rail."""
    m.box((0.95, 0.025, 0.08), (0, -0.0125, -0.04), old_wood(), 0.003)
    handle, iron = pine(), scan("rusty_metal_02", 1.0, saturation=0.4, value=0.6, metal=0.7)
    kinds = (("spade", "rake", "broom", "fork"), ("broom", "spade", "hoe"), ("rake", "shovel", "hoe", "broom"))[v]
    for n, kind in enumerate(kinds):
        x, y = -0.36 + n * 0.72 / (len(kinds) - 1), -0.07
        for s in (-1, 1):
            m.tube([(x + s * 0.024, -0.02, 0.0), (x + s * 0.024, -0.09, -0.005), (x + s * 0.024, -0.1, 0.02)], 0.004, steel(), 8)
        m.rod(0.015, 1.15, (x, y, -1.05), handle, sides=16)            # upside down: the iron on top
        if kind in ("spade", "shovel"):
            w = 0.09 if kind == "spade" else 0.12
            m.shape([(-w, 0), (w, 0), (w, 0.2), (w * 0.5, 0.27), (0, 0.29), (-w * 0.5, 0.27), (-w, 0.2)], 0.004, (x, y, 0.1), iron, (90, 0, 0))
            m.rod(0.019, 0.12, (x, y, 0.02), iron)
            m.box((0.13, 0.026, 0.03), (x, y, -1.08), handle, 0.006)
        elif kind in ("rake", "fork"):
            wide, many = (0.34, 11) if kind == "rake" else (0.18, 4)
            m.box((wide, 0.018, 0.02), (x, y, 0.1), iron, 0.002)
            for k in range(many):
                t = x - wide / 2 + 0.01 + k * (wide - 0.02) / (many - 1)
                m.tube([(t, y, 0.11), (t, y - (0.06 if kind == "rake" else 0.0), 0.115 if kind == "rake" else 0.25), *([] if kind == "rake" else [(t, y - 0.02, 0.36)])], 0.004, iron, 6)
        elif kind == "hoe":
            m.box((0.16, 0.09, 0.004), (x, y - 0.045, 0.1), iron, 0.001, turn=(-15, 0, 0))
        else:
            m.box((0.36, 0.055, 0.035), (x, y, 0.1), old_wood(), 0.006)
            bristle = plain("bristle", ((0.3, 0.16, 0.05), (0.36, 0.028, 0.02), (0.02, 0.12, 0.2))[v], 0.95, bump=1.5, grain=400)
            m.box((0.35, 0.05, 0.075), (x, y, 0.135), bristle, 0.006)


@model("Canopy", 4, "wall")
def canopy(m, v):
    """Over a door. z = 0 is a little above its hole."""
    w = 1.4
    if v == 0:                                    # sheet on steel brackets
        for s in (-1, 1):
            m.box((0.035, 0.012, 0.34), (s * 0.58, -0.006, 0), dark_steel(), 0.002)
            m.tube([(s * 0.58, -0.01, 0.32), (s * 0.58, -0.8, 0.17)], 0.013, dark_steel(), 10, smooth=False)
            m.tube([(s * 0.58, -0.01, 0.02), (s * 0.58, -0.55, 0.21)], 0.01, dark_steel(), 10, smooth=False)
        m.box((w, 0.86, 0.012), (0, -0.42, 0.256), scan("corrugated_iron_02", 2.7, value=1.6, metal=0.6, family="outer sheet"), 0, turn=(10.6, 0, 0))
        m.box((w, 0.014, 0.05), (0, -0.845, 0.14), dark_steel(), 0.001)
    elif v == 1:                                  # timber, with a little pitched roof
        beam, r = scan("weathered_planks", 1.6, value=1.2, family="outer boards"), 24
        for s in (-1, 1):
            m.box((0.07, 0.07, 0.4), (s * 0.55, -0.035, -0.18), beam, 0.004)
            m.box((0.07, 0.72, 0.07), (s * 0.55, -0.36, 0.06), beam, 0.004)
            m.box((0.05, 0.5, 0.05), (s * 0.55, -0.22, -0.04), beam, 0.004, turn=(-35, 0, 0))
            m.box((0.82, 0.82, 0.03), (s * 0.366, -0.41, 0.29), scan("factory_brick", 2.6, saturation=0.08, value=0.7, family="roof slate"), 0.002, turn=(0, s * r, 0))
        m.box((1.17, 0.06, 0.07), (0, -0.69, 0.06), beam, 0.004)
        m.box((0.06, 0.06, 0.3), (0, -0.69, 0.13), beam, 0.004)
        m.rod(0.035, 0.84, (0, -0.42, 0.475), plain("lead", (0.17, 0.175, 0.185), 0.6, 0.8), "y")
    elif v == 2:                                  # striped awning
        stripes = (plain("awning light", (0.7, 0.68, 0.62), 0.85, bump=0.3, grain=300), plain("awning", (0.24, 0.09, 0.05), 0.85, bump=0.3, grain=300))
        for k in range(10):
            x = -w / 2 + (k + 0.5) * w / 10
            m.box((w / 10, 0.93, 0.004), (x, -0.43, 0.2), stripes[k % 2], 0, turn=(20, 0, 0))
            m.box((w / 10, 0.004, 0.13), (x, -0.865, -0.085), stripes[k % 2], 0)
        m.rod(0.016, w, (0, -0.862, 0.045), white_plastic(), "x")
        m.box((w, 0.06, 0.07), (0, -0.03, 0.33), white_plastic(), 0.008)
        for s in (-1, 1):
            m.tube([(s * 0.62, -0.01, 0.0), (s * 0.62, -0.45, 0.02), (s * 0.62, -0.85, 0.045)], 0.009, white_plastic(), 10)
    else:                                         # flat concrete or glass on rods
        m.box((w, 0.7, 0.025), (0, -0.36, 0.1), glass("window glass", dirt=0.4), 0.003)
        for s in (-1, 1):
            m.box((0.05, 0.72, 0.03), (s * 0.5, -0.36, 0.068), steel(), 0.003)
            m.box((0.07, 0.012, 0.12), (s * 0.5, -0.006, 0.03), steel(), 0.002)
            m.tube([(s * 0.5, -0.01, 0.38), (s * 0.5, -0.6, 0.126)], 0.007, steel(), 10, smooth=False)
            m.rod(0.025, 0.022, (s * 0.5, -0.011, 0.38), steel(), "y")
            m.rod(0.016, 0.014, (s * 0.5, -0.6, 0.13), steel(), "z")


def lean(m, x, long, wide, thick, stuff, foot, turn=0.0, **more):
    """A board against the wall. foot: how far its lower end stands out."""
    a = math.asin(foot / long)
    y, z = -foot / 2 - thick / 2, long * math.cos(a) / 2 + thick / 2 * math.sin(a)
    m.box((wide, thick, long), (x, y - 0.004, z - long / 2), stuff, 0.002, turn=(-math.degrees(a), turn, 0), **more)


@model("Leaning things", 7, "floor")
def leaning_things(m, v):
    """What people put against a wall and forget."""
    if v == 0:                                    # planks
        for n, (x, long, wide, foot) in enumerate(((-0.24, 2.3, 0.14, 0.5), (-0.07, 2.05, 0.19, 0.46), (0.13, 2.4, 0.12, 0.52), (0.29, 1.7, 0.16, 0.36))):
            lean(m, x, long, wide, 0.028, old_wood() if n % 2 else pine(), foot, turn=(-1.5, 2.0, -2.5, 1.0)[n])
    elif v in (1, 2):                             # pallets
        wood = scan("rough_wood", 0.8, turn=True)
        for n in range(v):
            a, base = math.radians(14), -0.02 - n * 0.165
            outer = m.place
            m.place = outer @ m._move(n * 0.06, base - 0.29, 0.0, (-14, 0, 0))
            for k in range(7):
                m.box((1.0, 0.02, 0.1), (0, -0.075, 0.02 + k * 0.18), wood, 0.002)
            for k in range(3):
                m.box((1.0, 0.02, 0.1), (0, 0.055, 0.02 + k * 0.54), wood, 0.002)
            for x in (-0.45, 0, 0.45):
                m.box((0.09, 0.11, 1.18), (x, -0.01, 0.02), wood, 0.002)
            m.place = outer
    elif v == 3:                                  # an old door
        door = paint("old door", (0.13, 0.2, 0.12), 0.5, 0.75, under=(0.32, 0.21, 0.12), under_metal=0)
        outer = m.place
        m.place = outer @ m._move(0, -0.42, 0.005, (-11, 0, 0))
        m.box((0.8, 0.036, 2.0), (0, 0, 0), door, 0.003)
        for x in (-0.18, 0.18):
            for z, tall in ((0.2, 0.62), (0.98, 0.8)):
                for s in (-1, 1):
                    m.box((0.02, 0.012, tall), (x + s * 0.13, -0.022, z), door, 0.003)
                    m.box((0.24, 0.012, 0.02), (x, -0.022, z + (tall - 0.02) * (s + 1) / 2), door, 0.003)
        m.rod(0.012, 0.05, (0.34, -0.04, 1.0), plain("brass", (0.62, 0.42, 0.16), 0.3, 1.0), "y")
        m.place = outer
    elif v == 4:                                  # metal sheets
        for n, (x, long, wide, foot) in enumerate(((0.05, 1.9, 0.9, 0.42), (-0.12, 1.6, 0.85, 0.5))):
            lean(m, x, long, wide, 0.008, scan("corrugated_iron_02", 2.7, value=1.4, metal=0.5) if n else scan("rusty_metal_04", 2.0, metal=0.4), foot, turn=(1.2, -2.2)[n], along=0)
    elif v == 5:                                  # pipes and rods
        for n, (x, long, r, foot) in enumerate(((-0.2, 2.4, 0.024, 0.5), (-0.13, 2.1, 0.017, 0.5), (-0.03, 2.45, 0.03, 0.55), (0.07, 1.9, 0.02, 0.4), (0.16, 2.3, 0.013, 0.5), (0.22, 2.2, 0.02, 0.42))):
            up = math.sqrt(long ** 2 - foot ** 2)
            stuff = (steel(), scan("rusty_metal_02", 1.0, saturation=0.5, value=0.6, metal=0.7), plain("gutter plastic", (0.62, 0.61, 0.57), 0.4))[n % 3]
            m.tube([(x + (n % 3 - 1) * 0.04, -foot - r, r), (x, -r - 0.004, up)], r, stuff, 14, smooth=False)
    else:                                         # a window frame and a tyre
        frame = paint("window white", (0.66, 0.65, 0.6), 0.4, 1.2, under=(0.32, 0.21, 0.12), under_metal=0)
        outer = m.place
        m.place = outer @ m._move(-0.25, -0.24, 0.005, (-13, 0, 0))
        for s in (-1, 1):
            m.box((0.06, 0.05, 1.0), (s * 0.37, 0, 0), frame, 0.003)
        for z in (0, 0.47, 0.94):
            m.box((0.69, 0.05, 0.06), (0, 0, z), frame, 0.003)
        m.box((0.69, 0.004, 0.9), (0, 0, 0.05), glass("window glass", dirt=0.6), 0)
        m.place = outer @ m._move(0.36, -0.2, 0.309, (90 - 13, 0, 0))
        wheels.tyre(m, (185, 65, 14), bare=True)
        m.place = outer


@model("Gas bottles", 3, "floor")
def gas_bottles(m, v):
    many = (2, 1, 2)[v]
    colours = (((0.62, 0.36, 0.02), (0.62, 0.36, 0.02)), ((0.27, 0.285, 0.29),), ((0.36, 0.028, 0.02), (0.025, 0.075, 0.2)))[v]
    r, h = ((0.155, 0.75), (0.19, 1.05), (0.115, 1.2))[v]
    m.box((many * 0.42 + 0.06, 0.48, 0.05), (0, -0.26, 0), scan("concrete_wall_008", 2.7, saturation=0.25, value=0.9), 0.004)
    for n in range(many):
        x, y = (n - (many - 1) / 2) * 0.4, -0.25
        body = paint(f"gas bottle {n}", colours[n], 0.4, 0.9)
        m.lathe([(r - 0.03, 0.05), (r, 0.08), (r, h - 0.12), (r * 0.8, h - 0.045), (r * 0.35, h), (0.03, h + 0.02)], (x, y, 0), body, sides=40)
        m.rod(0.016, 0.06, (x, y, h + 0.015), plain("brass", (0.62, 0.42, 0.16), 0.3, 1.0))
        m.rod(0.03, 0.014, (x, y, h + 0.075), plain("tap red", (0.5, 0.02, 0.015), 0.4))
        for k in range(3) if v < 2 else ():
            a = 2 * math.pi * k / 3 + 0.5
            m.box((0.02, 0.05, 0.15), (x + math.cos(a) * r * 0.62, y + math.sin(a) * r * 0.62, h - 0.05), body, 0.003, turn=(0, 0, math.degrees(a)))
        m.tube([(x, y, h + 0.05), (x + 0.03, y + 0.06, h + 0.09), (x * 0.3, -0.05, h + 0.13), (0, -0.02, h + 0.2)], 0.007, black_plastic(), 8)
    m.box((0.12, 0.05, 0.1), (0, -0.025, h + 0.17), steel(), 0.006)
    m.tube([(0, -0.02, h + 0.27), (0, -0.02, h + 0.4), (0, 0.03, h + 0.44)], 0.01, plain("copper", (0.62, 0.27, 0.13), 0.3, 1.0), 10)
    m.tube([(-many * 0.21, -0.01, h * 0.66), (-many * 0.2, -0.25 - r - 0.006, h * 0.64), (0, -0.25 - r - 0.008, h * 0.63), (many * 0.2, -0.25 - r - 0.006, h * 0.64), (many * 0.21, -0.01, h * 0.66)], 0.005, steel(), 8, 6)


@model("Wheelie bin", 3, "floor")
def wheelie_bin(m, v):
    w, d, h = ((0.55, 0.6, 1.0), (0.46, 0.5, 0.9), (1.2, 0.75, 1.1))[v]
    body = plain("bin plastic", ((0.02, 0.09, 0.035), (0.05, 0.052, 0.056), (0.09, 0.1, 0.11))[v], 0.55, bump=0.3)
    lid = plain("bin lid", ((0.02, 0.09, 0.035), (0.02, 0.12, 0.42), (0.6, 0.38, 0.03))[v], 0.5, bump=0.3)
    y = -d / 2 - 0.06
    for s in (-1, 1):
        m.box((0.03, d * 0.86, h - 0.16), (s * (w / 2 - 0.05), y, 0.1), body, 0.01, turn=(0, s * 2.4, 0))
        m.box((w - 0.06, 0.03, h - 0.16), (0, y + s * (d / 2 - 0.05), 0.1), body, 0.01, turn=(-s * 2.4, 0, 0))
    m.box((w - 0.09, d - 0.09, 0.03), (0, y, 0.1), body, 0.01)
    m.box((w - 0.05, d - 0.05, 0.05), (0, y, h - 0.1), body, 0.01)
    m.box((w, d + 0.02, 0.035), (0, y, h - 0.05), lid, 0.014, turn=(2.5, 0, 0))
    m.box((w * 0.8, d * 0.75, 0.02), (0, y, h - 0.025), lid, 0.008, turn=(2.5, 0, 0))
    m.rod(0.016, w * 0.8, (0, y + d / 2 + 0.03, h - 0.07), body, "x")
    for s in (-1, 1):
        for back in ((1, -1) if v == 2 else (1,)):
            m.rod(0.1 if v < 2 else 0.08, 0.05, (s * (w / 2 - 0.04), y + back * (d / 2 - 0.08), 0.1 if v < 2 else 0.08), plain("tyre", (0.02, 0.02, 0.021), 0.78, bump=0.2), "x")
        m.box((0.06, 0.05, 0.05), (s * w * 0.36, y + d / 2 + 0.01, h - 0.095), body, 0.006)
    m.card(0.16, 0.16, (0, y - d / 2 + 0.016, h * 0.62), art("bin number", svg(160, 160, '<rect width="160" height="160" fill="#e9e6dc"/>' + words(80, 104, 74, "14", "#16181b") + words(80, 140, 20, "HOUSEHOLD", "#16181b", 400))), (90 + 2.4, 0, 0))


@model("Bench", 3, "floor")
def bench(m, v):
    if v == 0:                                    # slats on iron legs
        wood, iron = old_wood(), paint("bench iron", (0.03, 0.032, 0.036), 0.45, 0.8)
        for k in range(4):
            m.box((1.4, 0.085, 0.028), (0, -0.17 - k * 0.1, 0.43), wood, 0.004)
        for k in range(3):
            m.box((1.4, 0.024, 0.085), (0, -0.095 + k * 0.022, 0.53 + k * 0.12), wood, 0.004, turn=(-10, 0, 0))
        for x in (-0.55, 0.55):
            m.tube([(x, -0.5, 0.0), (x, -0.47, 0.42), (x, -0.12, 0.42), (x, -0.04, 0.9)], 0.017, iron, 12, smooth=False)
            m.tube([(x, -0.05, 0.0), (x, -0.13, 0.42)], 0.017, iron, 12, smooth=False)
    elif v == 1:                                  # a plank on blocks
        block = scan("concrete_wall_008", 1.6, saturation=0.2)
        for x in (-0.5, 0.52):
            for k in range(2):
                m.box((0.2, 0.36, 0.19), (x + 0.012 * k, -0.24, k * 0.192), block, 0.004)
        m.box((1.55, 0.27, 0.05), (0, -0.24, 0.384), old_wood(), 0.004, turn=(0, 0, 1.2))
    else:                                         # crate with a cushion, and a tin for ends
        for z in (0.0, 0.12, 0.24, 0.36):
            for s in (-1, 1):
                m.box((0.6, 0.016, 0.09), (0, -0.25 + s * 0.18, z), old_wood(), 0.002)
                m.box((0.016, 0.344, 0.09), (s * 0.292, -0.25, z), old_wood(), 0.002)
        m.box((0.6, 0.376, 0.016), (0, -0.25, 0.45), old_wood(), 0.002)
        m.box((0.44, 0.36, 0.07), (0.03, -0.25, 0.466), scan("denim_fabric", 0.4), 0.03)
        m.lathe([(0.035, 0), (0.037, 0.004), (0.037, 0.1), (0.034, 0.1), (0.034, 0.01), (0, 0.01)], (0.42, -0.2, 0), scan("rusty_metal_02", 0.5, saturation=0.5, value=0.7, metal=0.6))


@model("Firewood", 2, "floor")
def firewood(m, v):
    w, h, d = ((1.3, 1.05, 0.32), (0.8, 0.7, 0.3))[v]
    bark, cut = scan("rough_wood", 0.5, value=0.6), scan("fine_grained_wood", 0.4, value=1.5)
    for s in (-1, 1):
        for y in (-0.05, -0.05 - d + 0.04):
            m.box((0.05, 0.045, h + 0.12), (s * (w / 2 + 0.03), y, 0), old_wood(), 0.003)
    for y in (-0.1, -d + 0.03):
        m.box((w + 0.1, 0.05, 0.06), (0, y, 0), old_wood(), 0.003)
    row, z = 0, 0.06
    while z + 0.12 < h:
        x = -w / 2 + 0.06 + 0.05 * (row % 2)
        while x < w / 2 - 0.05:
            r = m.rng.uniform(0.044, 0.062)
            y = -0.03 - d / 2 + m.rng.uniform(-0.02, 0.02)
            m.rod(r, d, (x, y, z + 0.058), bark, "y", sides=9, bevel=0)
            m.rod(r * 0.88, d + 0.004, (x, y, z + 0.058), cut, "y", sides=9, bevel=0)
            x += 2 * r + 0.004
        z += 0.1
        row += 1
    if v == 0:
        m.box((w + 0.3, d + 0.2, 0.012), (0, -0.05 - d / 2, h + 0.13), scan("corrugated_iron_02", 2.7, value=1.4, metal=0.5), 0, turn=(7, 0, 0))


@model("Water butt", 2, "floor")
def water_butt(m, v):
    if v == 0:                                    # barrel on blocks
        body, r = plain("butt plastic", (0.02, 0.09, 0.035), 0.5, bump=0.2), 0.29
        m.box((0.5, 0.5, 0.2), (0, -0.33, 0), scan("concrete_wall_008", 1.6, saturation=0.2), 0.004)
        m.lathe([(r * 0.86, 0.2), (r, 0.5), (r, 0.8), (r * 0.88, 1.08)], (0, -0.33, 0), body, sides=48)
        for z in (0.36, 0.62, 0.92):
            m.rod(r + 0.008 - 0.02 * (z != 0.62), 0.03, (0, -0.33, z), body, sides=48)
        m.rod(r * 0.92, 0.03, (0, -0.33, 1.08), body, sides=48)
        m.rod(0.012, 0.07, (0, -0.33 - r + 0.0, 0.3), black_plastic(), "y")
        m.box((0.02, 0.02, 0.05), (0, -0.33 - r - 0.03, 0.295), plain("tap red", (0.5, 0.02, 0.015), 0.4), 0.003)
    else:                                         # caged tank
        for x in (-0.44, 0, 0.44):
            m.box((0.1, 0.8, 0.09), (x, -0.46, 0), old_wood(), 0.003)
        for k in range(7):
            m.box((1.0, 0.1, 0.022), (0, -0.11 - k * 0.1167, 0.092), old_wood(), 0.002)
        m.box((0.92, 0.72, 0.86), (0, -0.46, 0.13), plain("tank white", (0.6, 0.61, 0.58), 0.4, bump=0.2), 0.05)
        for z in (0.16, 0.38, 0.6, 0.82, 1.0):
            m.tube([(-0.49, -0.07, z), (0.49, -0.07, z), (0.49, -0.85, z), (-0.49, -0.85, z), (-0.49, -0.07, z)], 0.009, steel(), 8, smooth=False)
        for k in range(6):
            for y in (-0.07, -0.85):
                m.rod(0.009, 0.88, (-0.49 + k * 0.196, y, 0.12), steel(), sides=8)
        for k in range(1, 4):
            for x in (-0.49, 0.49):
                m.rod(0.009, 0.88, (x, -0.07 - k * 0.195, 0.12), steel(), sides=8)
        m.rod(0.075, 0.03, (0, -0.46, 0.985), black_plastic())


@model("Doorstep", 4, "floor")
def doorstep(m, v):
    """In front of a door, level with the floor: what you step on, the sill, and something for your boots."""
    stone = scan("concrete_wall_008", 2.7, saturation=0.2, value=1.1, family="lintel")
    m.box((0.86, 0.105, 0.03), (0, 0.045, 0), stone if v != 3 else old_wood(), 0.004)      # the sill, in the hole of the door
    if v == 0:                                    # slab with a mat
        m.box((1.25, 0.75, 0.035), (0, -0.375, -0.012), stone, 0.006)
        m.box((0.7, 0.4, 0.014), (0, -0.34, 0.0232), plain("coir dark", (0.12, 0.07, 0.03), 0.95, bump=2.0, grain=420), 0.004)
    elif v == 1:                                  # bricks on edge, with a scraper
        clay = scan("red_plaster_weathered", 1.0, value=0.8, family="roof clay")
        for k in range(16):
            for j in range(3):
                m.box((0.07, 0.215, 0.034), (-0.585 + k * 0.078, -0.11 - j * 0.222, -0.012), clay, 0.004)
        for s in (-1, 1):
            m.rod(0.008, 0.14, (0.78 + s * 0.11, -0.2, 0), dark_steel())
        m.box((0.22, 0.006, 0.05), (0.78, -0.2, 0.07), dark_steel(), 0.001)
    elif v == 2:                                  # steel grating in a frame
        for y in (-0.03, -0.6):
            m.box((1.1, 0.03, 0.034), (0, y, -0.012), dark_steel(), 0.002)
        for s in (-1, 1):
            m.box((0.03, 0.54, 0.034), (s * 0.535, -0.315, -0.012), dark_steel(), 0.002)
        for k in range(24):
            m.box((0.005, 0.54, 0.026), (-0.5 + k * 0.0435, -0.315, -0.008), steel(), 0)
        for k in range(1, 6):
            m.box((1.04, 0.005, 0.02), (0, -0.045 - k * 0.09, -0.004), steel(), 0)
    else:                                         # boards
        wood = scan("weathered_planks", 1.6, value=1.2, family="outer boards")
        for k in range(6):
            m.box((1.3, 0.125, 0.026), (0, -0.075 - k * 0.133, -0.002), wood, 0.004)
        m.box((0.6, 0.36, 0.012), (0.05, -0.36, 0.0242), rubber(), 0.004)


@model("Drain", 2, "floor")
def drain(m, v):
    """A channel in the ground across a wide door."""
    frame = scan("concrete_wall_008", 2.7, saturation=0.2, value=0.8, family="lintel") if v == 0 else dark_steel()
    for y in (-0.05, -0.23):
        m.box((2.7, 0.03, 0.02), (0, y, -0.018), frame, 0.002)
    m.box((2.7, 0.15, 0.004), (0, -0.14, -0.0125), plain(*DARK), 0)
    for k in range(66 if v == 0 else 0):
        m.box((0.018, 0.15, 0.008), (-1.33 + k * 0.041, -0.14, -0.0085), dark_steel(), 0)
    if v:
        for y in (-0.185, -0.14, -0.095):
            m.box((2.7, 0.02, 0.008), (0, y, -0.0085), steel(), 0)
        for k in range(28):
            m.box((0.012, 0.15, 0.006), (-1.33 + k * 0.098, -0.14, -0.0085), steel(), 0)


@model("Roof vent", 5, "floor")
def roof_vent(m, v):
    """On a roof, with its foot in it."""
    if v == 0:                                    # mushroom
        m.rod(0.08, 0.36, (0, 0, -0.1), steel())
        m.lathe([(0.15, 0.24), (0.15, 0.27), (0.11, 0.32), (0, 0.345)], (0, 0, 0), steel())
        m.rod(0.12, 0.012, (0, 0, 0.0), plain("lead", (0.17, 0.175, 0.185), 0.6, 0.8))
    elif v == 1:                                  # turning ball
        m.rod(0.12, 0.26, (0, 0, -0.1), plain(*ZINC))
        m.rod(0.15, 0.02, (0, 0, 0.16), plain(*ZINC))
        for k in range(18):
            a = 2 * math.pi * k / 18
            m.tube([(0.13 * math.cos(a), 0.13 * math.sin(a), 0.18), (0.2 * math.cos(a + 0.25), 0.2 * math.sin(a + 0.25), 0.29), (0.1 * math.cos(a + 0.5), 0.1 * math.sin(a + 0.5), 0.41)], 0.013, plain(*ZINC), 6, 6)
        m.rod(0.13, 0.2, (0, 0, 0.19), plain(*DARK))
        m.rod(0.12, 0.02, (0, 0, 0.405), plain(*ZINC))
    elif v == 2:                                  # soil pipe with a wire cap
        m.rod(0.05, 0.55, (0, 0, -0.1), plain("gutter plastic", (0.62, 0.61, 0.57), 0.4))
        m.rod(0.075, 0.03, (0, 0, 0.0), plain("lead", (0.17, 0.175, 0.185), 0.6, 0.8))
        for a in (0, 60, 120):
            c, s = 0.045 * math.cos(math.radians(a)), 0.045 * math.sin(math.radians(a))
            m.tube([(-c, -s, 0.44), (-c, -s, 0.49), (0, 0, 0.53), (c, s, 0.49), (c, s, 0.44)], 0.003, steel(), 6)
    elif v == 3:                                  # box with slats
        body = paint("roof box", (0.27, 0.285, 0.29), 0.45, 0.8)
        m.box((0.4, 0.4, 0.4), (0, 0, -0.1), body, 0.004)
        for k in range(5):
            for s in (-1, 1):
                m.box((0.32, 0.03, 0.006), (0, s * 0.206, 0.08 + k * 0.04), body, 0, turn=(-s * 35, 0, 0))
                m.box((0.03, 0.32, 0.006), (s * 0.206, 0, 0.08 + k * 0.04), body, 0, turn=(0, s * 35, 0))
        m.box((0.5, 0.5, 0.03), (0, 0, 0.3), body, 0.004)
    else:                                         # aerial
        m.rod(0.016, 1.5, (0, 0, -0.1), steel())
        m.rod(0.007, 0.8, (0, 0, 1.3), steel(), "x")
        for k in range(8):
            m.rod(0.004, 0.46 - k * 0.035, (-0.36 + k * 0.1, 0, 1.312), steel(), "y", sides=8)
        m.tube([(0.02, 0, 1.28), (0.03, 0.01, 0.8), (0.02, 0, 0.2), (0.03, 0.02, -0.05)], 0.004, black_plastic(), 6)
