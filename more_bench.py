"""More mugs, bottles, jars and paint tins."""

import math

from mathutils import Matrix

from bench_items import loose, svg, words
from kit import art, black_plastic, glass, model, paint, plain, steel

BRASS = ("brass", (0.62, 0.42, 0.16), 0.3, 1.0)


@model("Mug", 4, "bench")
def more_mugs(m, v):
    coffee = plain("coffee", (0.035, 0.014, 0.006), 0.08)
    if v == 0:                                   # travel cup with a lid
        body = plain("travel cup", (0.05, 0.11, 0.085), 0.35, 0.3)
        m.lathe([(0, 0), (0.028, 0), (0.031, 0.003), (0.039, 0.14), (0, 0.14)], (0, 0, 0), body, 48)
        m.lathe([(0.034, 0.048), (0.0353, 0.05), (0.038, 0.098), (0.0365, 0.1)], (0, 0, 0), black_plastic(), 48, caps=False)
        m.lathe([(0.0405, 0), (0.042, 0.004), (0.041, 0.012), (0.036, 0.018), (0, 0.018)], (0, 0, 0.138), black_plastic(), 48)
        m.box((0.014, 0.02, 0.005), (0, -0.018, 0.155), black_plastic(), 0.002)
    elif v == 1:                                 # paper cup, card sleeve
        m.lathe([(0, 0.004), (0.027, 0.004), (0.0285, 0), (0.041, 0.106), (0.0428, 0.108), (0.041, 0.1105), (0.0395, 0.108), (0.027, 0.006), (0, 0.006)], (0, 0, 0), plain("cup paper", (0.7, 0.68, 0.62), 0.7), 48)
        m.lathe([(0.0328, 0.03), (0.0335, 0.03), (0.0392, 0.078), (0.0385, 0.078)], (0, 0, 0), plain("folder", (0.5, 0.36, 0.17), 0.85), 48, caps=False)
        m.lathe([(0, 0), (0.0385, 0)], (0, 0, 0.096), coffee, 40)
    elif v == 2:                                 # squat bowl-like cup on a saucer
        glaze = plain("saucer glaze", (0.55, 0.3, 0.16), 0.22, coat=0.6)
        m.lathe([(0, 0.003), (0.03, 0.002), (0.032, 0), (0.05, 0.007), (0.073, 0.015), (0.074, 0.0175), (0.05, 0.01), (0, 0.007)], (0, 0, 0), glaze, 56)
        m.lathe([(0, 0.008), (0.022, 0.008), (0.024, 0.0105), (0.042, 0.03), (0.049, 0.066), (0.0475, 0.068), (0.046, 0.066), (0.039, 0.031), (0.022, 0.014), (0, 0.013)], (0, 0, 0), glaze, 56)
        m.tube([(0.045, 0, 0.056), (0.066, 0, 0.056), (0.069, 0, 0.038), (0.041, 0, 0.032)], 0.0042, glaze, 12)
        m.lathe([(0, 0), (0.0445, 0)], (0, 0, 0.055), coffee, 40)
    else:                                        # a clean one, upside down
        glaze = plain("mug mustard", (0.62, 0.36, 0.03), 0.22, coat=0.6)
        m.lathe([(0.04, 0.0), (0.0415, 0.002), (0.0415, 0.088), (0.038, 0.095), (0.033, 0.094), (0.031, 0.091), (0, 0.091)], (0, 0, 0), glaze, 56, caps=False)
        m.tube([(0.04, 0, 0.018), (0.06, 0, 0.018), (0.069, 0, 0.04), (0.062, 0, 0.066), (0.04, 0, 0.074)], 0.005, glaze, 14)


@model("Bottle", 5, "bench")
def more_bottles(m, v):
    if v == 0:                                   # big oil jug with a handle
        body = plain("oil jug", (0.6, 0.02, 0.012), 0.35, bump=0.05)
        side = [(-0.07, 0), (0.07, 0), (0.07, 0.17), (0.035, 0.235), (-0.02, 0.235), (-0.07, 0.19)]
        m.shape(side, 0.085, (0, 0, 0), body, turn=(90, 0, 0), bevel=0.01)
        m.tube([(-0.055, 0, 0.2), (-0.075, 0, 0.255), (-0.02, 0, 0.272), (0.0, 0, 0.23)], 0.011, body, 14)
        m.rod(0.02, 0.026, (0.028, 0, 0.23), black_plastic(), bevel=0.003)
        m.card(0.11, 0.1, (0, -0.0428, 0.09), art("oil label", svg(110, 100, '<rect width="110" height="100" fill="#efe9da"/><rect width="110" height="34" fill="#1d1d1f"/>'
               + words(55, 25, 19, "MOTOR", "#e9b52a") + words(55, 62, 22, "10W-40", "#1d1d1f") + words(55, 86, 11, "5 LITRES", "#1d1d1f", 400)), rough=0.35))
    elif v == 1:                                 # flat tin of thinners
        body = paint("thinners tin", (0.025, 0.075, 0.2), 0.3, 0.6)
        m.box((0.1, 0.055, 0.15), (0, 0, 0), body, 0.006)
        m.rod(0.013, 0.016, (0.028, 0, 0.149), plain("glue cap", (0.72, 0.16, 0.01), 0.4), bevel=0.002)
        m.tube([(-0.04, 0, 0.149), (-0.036, 0, 0.166), (-0.004, 0, 0.166), (0, 0, 0.149)], 0.0025, steel(), 8, 4)
        m.card(0.086, 0.1, (0, -0.0279, 0.072), art("thinners label", svg(86, 100, '<rect width="86" height="100" fill="#e9e4d6"/>' + words(43, 25, 13, "THINNERS", "#14407c")
               + '<path d="M43 36L64 57L43 78L22 57Z" fill="#fff" stroke="#c2221a" stroke-width="3"/><path d="M43 46q10 11 0 22q-10 -11 0 -22" fill="#1a1a1a"/>' + words(43, 93, 8, "FLAMMABLE", "#c2221a")), rough=0.3))
    elif v == 2:                                 # clear drinks bottle, half empty
        clear = glass("clear plastic", (0.62, 0.8, 0.9), rough=0.03)
        m.lathe([(0, 0.008), (0.018, 0.004), (0.028, 0), (0.0325, 0.008), (0.031, 0.05), (0.0325, 0.055), (0.031, 0.1), (0.0325, 0.105), (0.0325, 0.14), (0.026, 0.17), (0.0125, 0.196),
                 (0.0125, 0.212), (0.0115, 0.212), (0.0115, 0.196), (0.025, 0.169), (0.0315, 0.139), (0.0315, 0.01), (0, 0.011)], (0, 0, 0), clear, 48)
        m.lathe([(0, 0.0115), (0.0302, 0.0115), (0.0302, 0.09), (0, 0.09)], (0, 0, 0), glass("water", (0.9, 0.97, 1.0)), 40)
        m.rod(0.0145, 0.014, (0, 0, 0.204), plain("trigger blue", (0.02, 0.12, 0.42), 0.4), bevel=0.0015)
    elif v == 3:                                 # oil can with a long spout
        metal = paint("oil can", (0.05, 0.11, 0.085), 0.35, 1.0)
        m.lathe([(0, 0), (0.05, 0), (0.052, 0.004), (0.05, 0.05), (0.03, 0.082), (0.012, 0.094), (0, 0.094)], (0, 0, 0), metal, 48)
        m.tube([(0, 0, 0.09), (0.004, 0, 0.13), (0.045, 0, 0.19), (0.095, 0, 0.225)], 0.0045, steel(), 12)
        m.tube([(-0.044, 0, 0.055), (-0.085, 0, 0.07), (-0.08, 0, 0.11), (-0.02, 0, 0.09)], 0.005, metal, 10)
        m.rod(0.013, 0.012, (0, 0, 0.092), plain(*BRASS), sides=8)
    else:                                        # washing-up liquid
        body = plain("soap bottle", (0.1, 0.32, 0.05), 0.25, coat=0.3)
        m.place = Matrix.Diagonal((1.25, 0.75, 1, 1))
        m.lathe([(0, 0.002), (0.026, 0), (0.029, 0.005), (0.026, 0.07), (0.029, 0.13), (0.022, 0.165), (0.011, 0.176), (0, 0.176)], (0, 0, 0), body, 48)
        m.place = Matrix.Identity(4)
        m.lathe([(0.0125, 0), (0.0125, 0.012), (0.006, 0.018), (0.005, 0.03), (0, 0.031)], (0, 0, 0.174), plain("can nozzle", (0.7, 0.69, 0.64), 0.4), 24)


def jar_glass(m, r, h, neck=0.005):
    m.lathe([(0, 0.004), (r - 0.006, 0.003), (r - 0.003, 0), (r, 0.004), (r, h * 0.8), (r - neck, h * 0.88), (r - neck, h), (r - neck - 0.002, h), (r - neck - 0.0022, h * 0.88),
             (r - 0.0022, h * 0.8), (r - 0.0022, 0.007), (r - 0.007, 0.0055), (0, 0.0055)], (0, 0, 0), glass("jar glass", (0.95, 0.985, 0.965)), 56)


@model("Jar", 5, "bench")
def more_jars(m, v):
    if v == 0:                                   # nails, no lid
        jar_glass(m, 0.036, 0.1)
        m.pile("nails", lambda kind, n: loose(m, kind, n))
    elif v == 1:                                 # wall plugs, wire clip and glass lid
        r, h = 0.042, 0.125
        jar_glass(m, r, h)
        m.lathe([(0, 0), (r - 0.003, 0), (r - 0.003, 0.004), (r - 0.012, 0.011), (0, 0.013)], (0, 0, h + 0.002), glass("jar glass", (0.95, 0.985, 0.965)), 48)
        m.lathe([(r - 0.008, 0), (r - 0.003, 0), (r - 0.003, 0.003), (r - 0.008, 0.003), (r - 0.008, 0)], (0, 0, h - 0.0005), plain("glue cap", (0.72, 0.16, 0.01), 0.4), 48, caps=False)
        m.tube([((r - 0.003) * math.cos(k * math.pi / 20), (r - 0.003) * math.sin(k * math.pi / 20), h * 0.92) for k in range(41)], 0.0013, steel(), 6, smooth=False)
        m.tube([(0, -r + 0.002, h * 0.92), (0, -r - 0.006, h * 0.8), (0, -r - 0.005, h * 0.97), (0, -r + 0.008, h + 0.012)], 0.0014, steel(), 6)
        m.pile("plugs", lambda kind, n: loose(m, kind, n))
    elif v == 2:                                 # bolts, white screw lid, taped name
        r, h = 0.042, 0.12
        jar_glass(m, r, h)
        m.rod(r - 0.002, 0.016, (0, 0, h - 0.009), plain("jar lid white", (0.7, 0.69, 0.64), 0.35), sides=56)
        m.label(r + 0.0004, 0.05, 0.02, (0, 0, 0.075), art("jar tape", svg(100, 40, '<rect width="100" height="40" fill="#e2d6a8"/>' + words(50, 28, 22, "M6 x 25", "#1d2a52", 400)), rough=0.7))
        m.pile("bolts", lambda kind, n: loose(m, kind, n))
    elif v == 3:                                 # odds and ends in an old food tin
        r, h = 0.0335, 0.08
        rings = [(r + (0.0008 if k % 2 else 0), 0.006 + k * 0.004) for k in range(17)]
        m.lathe([(0, 0.004), (r - 0.002, 0.004), (r, 0), (r + 0.0012, 0.003), *rings, (r + 0.0012, h - 0.003), (r, h), (r - 0.0016, h - 0.002), (r - 0.0016, 0.0055), (0, 0.0055)], (0, 0, 0), steel(), 56)
        m.pile("mixed", lambda kind, n: loose(m, kind, n))
    else:                                        # pencils and pens in a stone jar
        clay = plain("stone jar", (0.42, 0.28, 0.16), 0.55, bump=0.25, grain=500)
        r, h = 0.042, 0.1
        m.lathe([(0, 0.003), (r - 0.008, 0.003), (r - 0.005, 0), (r, 0.01), (r, h - 0.01), (r - 0.003, h), (r - 0.006, h), (r - 0.0065, 0.01), (0, 0.009)], (0, 0, 0), clay, 48)
        for k in range(7):
            a = k * 2 * math.pi / 7
            wood = (plain("pencil yellow", (0.72, 0.42, 0.01), 0.35), plain("pencil red", (0.6, 0.02, 0.012), 0.35), black_plastic(), plain("pencil blue", (0.02, 0.12, 0.42), 0.35))[k % 4]
            # foot against the far wall, shaft over the near rim
            low, high, long = 0.026, 0.0315, 0.17 + 0.006 * (k % 3)
            lean = math.atan2(low + high, h - 0.012)
            m.place = Matrix.Translation((-low * math.cos(a), -low * math.sin(a), 0.013)) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(lean, 4, "Y") @ Matrix.Translation((0, 0.0042 * (k % 3 - 1), 0))
            m.rod(0.0036, long, (0, 0, 0), wood, sides=6, bevel=0.0003)
            m.lathe([(0.0036, 0), (0.0009, 0.016), (0, 0.018)], (0, 0, long), plain("bristle tip", (0.55, 0.36, 0.18), 0.7), 6)
        m.place = Matrix.Identity(4)


@model("Paint tins", 4, "bench")
def more_tins(m, v):
    if v == 0:                                   # big plastic pail
        white = plain("paint pail", (0.7, 0.69, 0.64), 0.4)
        r, h = 0.125, 0.29
        m.lathe([(0, 0.004), (r * 0.9, 0.004), (r * 0.92, 0), (r * 0.93, 0.004), (r * 0.985, 0.03), (r * 0.985, h * 0.84), (r + 0.007, h * 0.85), (r + 0.007, h * 0.88), (r, h * 0.89), (r, h), (0, h)], (0, 0, 0), white, 64)
        m.lathe([(0, 0.004), (r - 0.012, 0.004), (r - 0.008, 0.01), (r + 0.006, 0.01), (r + 0.007, -0.01), (r + 0.002, -0.012)], (0, 0, h), white, 64)
        m.label(r * 0.985 + 0.0007, 0.3, 0.15, (0, 0, h * 0.44), art("pail label", svg(300, 150, '<rect width="300" height="150" fill="#ded8c6"/><path d="M0 95Q75 60 150 95T300 95V150H0Z" fill="#2f6f8f"/>'
                + words(150, 52, 36, "VELDT", "#26272b") + words(150, 76, 15, "CEILING WHITE  10 L", "#26272b", 400)), rough=0.35), sides=32)
        m.tube([((r + 0.009) * math.cos(math.pi * k / 20), -(r + 0.009) * math.sin(math.pi * k / 20), h * 0.86 - 0.07 * math.sin(math.pi * k / 20)) for k in range(21)], 0.0022, steel(), 8, smooth=False)
    elif v == 1:                                 # roller tray with a roller in it
        tray, wet = plain("roller tray", (0.05, 0.052, 0.056), 0.4), plain("paint CREAM", (0.62, 0.5, 0.28), 0.2, coat=0.5)
        side = [(-0.17, 0.0), (-0.05, 0.0), (0.17, 0.055), (0.17, 0.07), (-0.17, 0.07)]
        for s in (-1, 1):
            m.shape([(x, z) for x, z in side], 0.003, (0, s * 0.13, 0), tray, turn=(90, 0, 0), bevel=0)
        m.shape([(-0.17, 0.0), (-0.05, 0.0), (0.17, 0.055), (0.17, 0.058), (-0.05, 0.003), (-0.17, 0.003)], 0.26, (0, 0, 0), tray, turn=(90, 0, 0), bevel=0)
        for x in (-0.17, 0.17):
            m.box((0.003, 0.26, 0.07 if x < 0 else 0.015), (x, 0, 0 if x < 0 else 0.055), tray, 0)
        m.box((0.13, 0.254, 0.0005), (-0.105, 0, 0.018), wet, 0)
        m.rod(0.022, 0.2, (0.06, 0, 0.0535), wet, "y", bevel=0.003)
        m.tube([(0.06, 0.1, 0.0535), (0.06, 0.122, 0.0535), (0.09, 0.122, 0.075), (0.12, 0.0, 0.09), (0.16, 0.0, 0.1)], 0.0032, steel(), 8, 4)
        m.rod(0.0125, 0.12, (0.215, 0, 0.114), plain("tool shell", (0.72, 0.16, 0.01), 0.4), turn=(0, 76, 0), bevel=0.004)
    elif v == 2:                                 # three small ones stacked
        for k, (shade, name) in enumerate((("#5b4a86", "PLUM"), ("#c96f8a", "ROSE"), ("#33363b", "SOOT"))):
            r, h, x, y, z = 0.036, 0.07, (0.0, 0.078, 0.036)[k], (0.0, 0.006, 0.004)[k], (0, 0, 0.0705)[k]
            m.lathe([(0, 0.003), (r - 0.002, 0.002), (r + 0.001, 0), (r + 0.001, 0.004), (r, 0.006), (r, h - 0.006), (r + 0.001, h - 0.003), (r - 0.003, h), (r - 0.008, h - 0.003), (0, h - 0.003)], (x, y, z), steel(), 48)
            m.label(r + 0.0005, 2 * math.pi * r * 0.999, h - 0.016, (x, y, z + h / 2), art(f"small tin {name}", svg(450, 110, f'<rect width="450" height="110" fill="{shade}"/>'
                    + words(225, 62, 30, name, "#f7f4ea") + words(225, 86, 13, "TESTER 250 ml", "#f7f4ea", 400)), width=900, rough=0.3), sides=48)
    else:                                        # one on its side, used up
        r, h = 0.085, 0.19
        shade = paint("bare tin", (0.23, 0.045, 0.03), 0.4, 1.4)
        m.place = Matrix.Translation((0, 0, r + 0.0016)) @ Matrix.Rotation(math.radians(48), 4, "Z") @ Matrix.Rotation(math.radians(-90), 4, "Y")
        m.lathe([(0, 0.004), (r - 0.004, 0.003), (r + 0.001, 0), (r + 0.0015, 0.004), (r, 0.007), (r, h - 0.007), (r + 0.0015, h - 0.004), (r + 0.001, h), (r - 0.007, h), (r - 0.008, h - 0.005),
                 (r - 0.002, h - 0.007), (r - 0.002, 0.007), (0, 0.007)], (0, 0, -h / 2), shade, 64)
        m.lathe([(0, 0.0075), (r - 0.0025, 0.0075), (r - 0.0025, 0.05), (r - 0.0028, 0.05), (r - 0.003, 0.009), (0, 0.009)], (0, 0, -h / 2), plain("paint OLD", (0.5, 0.46, 0.35), 0.35), 48)
        m.place = Matrix.Identity(4)
