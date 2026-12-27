"""Things on benches and shelves: checklist items 26 to 30."""

import math

from mathutils import Matrix

from kit import art, black_plastic, glass, model, oak, paint, plain, rubber, steel


def svg(width, height, inside):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">{inside}</svg>'


def words(x, y, size, text, colour, weight=700):
    return (f'<text x="{x}" y="{y}" text-anchor="middle" font-family="sans" font-weight="{weight}" '
            f'font-size="{size}" fill="{colour}">{text}</text>')


@model("Mug", 4, "bench")
def mug(m, v):
    r, h = ((0.041, 0.095), (0.043, 0.082), (0.038, 0.1), (0.044, 0.09))[v]
    glaze = (plain("mug white", (0.72, 0.71, 0.67), 0.16, coat=0.6), plain("mug blue", (0.02, 0.07, 0.16), 0.2, coat=0.6),
             plain("mug green", (0.09, 0.17, 0.09), 0.25, coat=0.5), plain("enamel", (0.68, 0.67, 0.62), 0.2, coat=0.5))[v]
    t = 0.0035 if v != 3 else 0.0015
    low = 0.86 if v == 1 else 1.0
    m.lathe([(0, 0.003), (r * low - 0.006, 0.003), (r * low - 0.004, 0), (r * low - 0.001, 0.003), (r * (low + 1) / 2 + 0.0005, h * 0.4),
             (r, h - 0.002), (r - t / 2, h), (r - t, h - 0.002), (r * low - t, 0.01), (r * low - t - 0.006, 0.006), (0, 0.006)],
            (0, 0, 0), glaze, 56)
    m.tube([(r - 0.002, 0, h * 0.82), (r + 0.017, 0, h * 0.84), (r + 0.028, 0, h * 0.62), (r + 0.021, 0, h * 0.34), (r * (low + 1) / 2 - 0.002, 0, h * 0.24)],
           0.0052 if v != 3 else 0.0035, glaze, 14)
    if v != 2:
        m.lathe([(0, 0), (r * 0.94, 0)], (0, 0, h * (0.72 if v != 1 else 0.5)), plain("coffee", (0.035, 0.014, 0.006), 0.08), 40)
    if v == 3:
        m.tube([(r * math.cos(k * math.pi / 24), r * math.sin(k * math.pi / 24), h) for k in range(49)], 0.0016,
               plain("enamel rim", (0.015, 0.03, 0.09), 0.2), 8, smooth=False)
    if v == 0:
        m.label(r + 0.0009, 0.05, 0.05, (0, 0, h * 0.5), art("mug print", svg(100, 100, '<rect width="100" height="100" fill="#dcdad2"/>'
                '<g stroke="#26313d" stroke-width="5" fill="none"><path d="M26 30L74 70M74 30L26 70"/><circle cx="24" cy="28" r="13"/><circle cx="76" cy="28" r="13"/>'
                '<circle cx="24" cy="72" r="13"/><circle cx="76" cy="72" r="13"/></g><rect x="39" y="40" width="22" height="20" rx="4" fill="#c2401c"/>'), rough=0.2, coat=0.6))
        m.tube([(0.024, 0.006, 0.008), (-0.0355, 0, h - 0.002), (-0.056, -0.002, h + 0.033)], 0.0018, steel(), 8, smooth=False)


@model("Bottle", 4, "bench")
def bottle(m, v):
    if v == 0:                                   # brown glass
        brown = glass("brown glass", (0.42, 0.16, 0.03))
        outline = [(0, 0.006), (0.024, 0.004), (0.029, 0), (0.0305, 0.005), (0.0305, 0.125), (0.027, 0.15), (0.0145, 0.178), (0.0128, 0.215), (0.0138, 0.218),
                   (0.0138, 0.226), (0.0115, 0.228), (0.0105, 0.215), (0.012, 0.178), (0.0245, 0.149), (0.028, 0.124), (0.028, 0.008), (0, 0.01)]
        m.lathe(outline, (0, 0, 0), brown, 48)
        m.label(0.0309, 0.085, 0.065, (0, 0, 0.07), art("beer label", svg(130, 100, '<rect width="130" height="100" fill="#d9cfae"/><rect x="5" y="5" width="120" height="90" fill="none" stroke="#7c2a1b" stroke-width="3"/>'
                + words(65, 48, 21, "OLD OAK", "#7c2a1b") + words(65, 68, 12, "DARK LAGER", "#33271a") + words(65, 84, 9, "330 ml", "#33271a", 400))))
    elif v == 1:                                 # spray can
        body = plain("can red", (0.4, 0.025, 0.018), 0.25, coat=0.5)
        m.lathe([(0, 0.004), (0.028, 0.003), (0.0325, 0), (0.0335, 0.004), (0.0325, 0.008)], (0, 0, 0), steel(), 48)
        m.rod(0.0325, 0.142, (0, 0, 0.007), body, sides=48)
        m.lathe([(0.0325, 0), (0.0338, 0.002), (0.0325, 0.005), (0.026, 0.017), (0.015, 0.024), (0.015, 0.028), (0, 0.028)], (0, 0, 0.149), steel(), 48)
        m.rod(0.007, 0.014, (0, 0, 0.177), plain("can nozzle", (0.7, 0.69, 0.64), 0.4), sides=20)
        m.label(0.0329, 0.11, 0.1, (0, 0, 0.082), art("spray label", svg(110, 100, '<rect width="110" height="100" fill="#8e1a12"/><path d="M0 62L110 38V68L0 92Z" fill="#f0c419"/>'
                + words(55, 30, 15, "RUST-OFF", "#fff") + words(55, 71, 9, "LOOSENS RUST", "#2a1a10")), rough=0.25, coat=0.5))
    elif v == 2:                                 # white squeeze bottle of glue
        body = plain("glue white", (0.68, 0.66, 0.58), 0.35)
        m.lathe([(0, 0.002), (0.026, 0), (0.03, 0.004), (0.03, 0.12), (0.027, 0.135), (0.012, 0.15), (0.011, 0.158), (0, 0.158)], (0, 0, 0), body, 40)
        orange = plain("glue cap", (0.72, 0.16, 0.01), 0.4)
        m.lathe([(0.0135, 0), (0.0135, 0.014), (0.009, 0.02), (0.004, 0.05), (0.0025, 0.055), (0, 0.055)], (0, 0, 0.154), orange, 32)
        m.label(0.0304, 0.09, 0.08, (0, 0, 0.065), art("glue label", svg(120, 100, '<rect width="120" height="100" fill="#14407c"/><circle cx="60" cy="52" r="34" fill="#f1ede0"/>'
                + words(60, 50, 16, "WOOD", "#14407c") + words(60, 67, 16, "GLUE", "#c2401c")), rough=0.35))
    else:                                        # clear plastic with a spray head
        clear = glass("clear plastic", (0.62, 0.8, 0.9), rough=0.05)
        m.lathe([(0, 0.004), (0.036, 0), (0.04, 0.005), (0.04, 0.12), (0.034, 0.15), (0.016, 0.18), (0.0135, 0.2), (0.012, 0.2), (0.0145, 0.179), (0.0325, 0.149),
                 (0.0385, 0.119), (0.0385, 0.007), (0, 0.007)], (0, 0, 0), clear, 48)
        m.lathe([(0, 0.008), (0.038, 0.008), (0.038, 0.085), (0, 0.085)], (0, 0, 0), glass("blue liquid", (0.18, 0.5, 0.78)), 48)
        blue = plain("trigger blue", (0.02, 0.12, 0.42), 0.4)
        m.rod(0.0165, 0.02, (0, 0, 0.196), blue, bevel=0.002)
        m.box((0.074, 0.02, 0.022), (-0.014, 0, 0.222), blue, 0.006)
        m.rod(0.007, 0.012, (-0.055, 0, 0.233), plain("glue cap", (0.72, 0.16, 0.01), 0.4), "x")
        m.box((0.007, 0.014, 0.05), (-0.034, 0, 0.176), blue, 0.003, turn=(0, 18, 0))
        m.tube([(0, 0, 0.2), (0.002, 0, 0.1), (0.012, 0, 0.012)], 0.002, plain("dip tube", (0.6, 0.62, 0.62), 0.4), 8)


def loose(m, kind, n):
    """One screw, nail, nut and so on, the shape that settle.py dropped."""
    metal = plain("brass", (0.62, 0.42, 0.16), 0.3, 1.0) if n % 3 == 0 and kind in ("screw", "bolt") else steel()
    if kind == "screw":
        m.rod(0.0016, 0.023, (0, 0, -0.011), metal, sides=8, bevel=0)
        m.lathe([(0.0016, 0.0095), (0.0034, 0.0118), (0.003, 0.0128), (0, 0.0128)], (0, 0, 0), metal, 12, caps=False)
    elif kind == "nail":
        m.lathe([(0, -0.015), (0.0011, -0.012), (0.0011, 0.0145), (0.0026, 0.0147), (0.0026, 0.0156), (0, 0.0156)], (0, 0, 0), metal, 8, caps=False)
    elif kind == "nut":
        m.lathe([(0.0033, -0.0027), (0.0066, -0.0027), (0.0066, 0.0027), (0.0033, 0.0027), (0.0033, -0.0027)], (0, 0, 0), metal, 6, caps=False)
    elif kind == "washer":
        m.lathe([(0.0034, -0.0007), (0.0068, -0.0007), (0.0068, 0.0007), (0.0034, 0.0007), (0.0034, -0.0007)], (0, 0, 0), metal, 20, caps=False)
    elif kind == "plug":
        colour = ((0.6, 0.03, 0.015), (0.3, 0.31, 0.32), (0.62, 0.4, 0.02))[n % 3]
        m.lathe([(0, -0.0135), (0.0025, -0.0135), (0.0032, -0.009), (0.0034, 0.011), (0.0040, 0.012), (0.0040, 0.0135), (0.0022, 0.0135), (0.0022, 0.004), (0, 0.004)],
                (0, 0, 0), plain(f"plug {n % 3}", colour, 0.45), 10, caps=False)
    elif kind == "bolt":
        m.rod(0.0032, 0.024, (0, 0, -0.013), metal, sides=10, bevel=0.0004)
        m.rod(0.0068, 0.0052, (0, 0, 0.0092), metal, sides=6, bevel=0.0004)


@model("Jar", 3, "bench")
def jar(m, v):
    r, h = ((0.036, 0.095), (0.042, 0.12), (0.034, 0.075))[v]
    clear = glass("jar glass", (0.95, 0.985, 0.965))
    m.lathe([(0, 0.004), (r - 0.006, 0.003), (r - 0.003, 0), (r, 0.004), (r, h * 0.8), (r - 0.005, h * 0.88), (r - 0.005, h), (r - 0.007, h), (r - 0.0072, h * 0.88),
             (r - 0.0022, h * 0.8), (r - 0.0022, 0.007), (r - 0.007, 0.0055), (0, 0.0055)], (0, 0, 0), clear, 56)
    inside = r - 0.005
    if v < 2:
        lid = paint("jar lid", (0.5, 0.36, 0.05), 0.3, 0.5) if v == 0 else plain("brass", (0.62, 0.42, 0.16), 0.3, 1.0)
        m.rod(r - 0.0025, 0.014, (0, 0, h - 0.008), lid, sides=56)
    if v < 2:
        m.pile(("screws", "nuts")[v], lambda kind, n: loose(m, kind, n))
    else:                                        # brushes standing in murky water
        m.lathe([(0, 0.0065), (r - 0.0026, 0.0068), (r - 0.0026, h * 0.55), (0, h * 0.55)], (0, 0, 0), glass("murky water", (0.45, 0.48, 0.42)), 48)
        for k, (lean, spin, colour) in enumerate(((29, 10, (0.5, 0.05, 0.02)), (-28, 60, (0.05, 0.12, 0.25)), (29, 130, (0.5, 0.36, 0.05)))):
            a = math.radians(spin)
            x, y = -0.0165 * math.cos(a) * (1 if lean > 0 else -1), -0.0165 * math.sin(a) * (1 if lean > 0 else -1)
            m.place = Matrix.Translation((x, y, 0.0085)) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(math.radians(lean), 4, "Y")
            m.lathe([(0, 0), (0.003, 0.004), (0.0048, 0.018), (0.004, 0.026)], (0, 0, 0), plain("bristle", (0.2, 0.12, 0.05), 0.9, bump=1.0, grain=900), 14)
            m.rod(0.0042, 0.02, (0, 0, 0.025), steel(), sides=14)
            m.lathe([(0.0034, 0.045), (0.0052, 0.07), (0.003, 0.15), (0.0022, 0.165), (0, 0.167)], (0, 0, 0), plain(f"brush handle {k}", colour, 0.3, coat=0.4), 14)
        m.place = Matrix.Identity(4)


# ------------------------------------------------ hand tools, also hung on tool boards
# Each hangs from its origin against a wall behind it, and is as thick as it is.

def hammer(m):
    m.box((0.026, 0.02, 0.3), (0, -0.013, -0.315), oak(), 0.008)
    m.box((0.03, 0.024, 0.12), (0, -0.013, -0.32), rubber(), 0.009)
    m.box((0.03, 0.025, 0.032), (0, -0.0135, -0.032), steel(), 0.003)
    m.rod(0.0105, 0.032, (-0.03, -0.0135, -0.017), steel(), "x")
    m.rod(0.0145, 0.018, (-0.052, -0.0135, -0.017), steel(), "x", bevel=0.003)
    for s in (-1, 1):
        m.tube([(0.012, -0.0135 + s * 0.004, -0.015), (0.038, -0.0135 + s * 0.006, -0.013), (0.066, -0.0135 + s * 0.0095, -0.03)], 0.005, steel(), 8)


def screwdriver(m, colour=(0.62, 0.05, 0.02)):
    m.lathe([(0, 0), (0.009, 0), (0.0145, -0.006), (0.0155, -0.03), (0.0125, -0.05), (0.0145, -0.075), (0.011, -0.095), (0.006, -0.1)][::-1],
            (0, -0.0155, 0), plain(f"grip {colour[0]:.2f}", colour, 0.3, coat=0.4), 8)
    m.rod(0.0034, 0.115, (0, -0.0155, -0.21), steel(), sides=12)
    m.box((0.0075, 0.0018, 0.013), (0, -0.0155, -0.221), steel(), 0.0004)


def spanner(m, size=1.0):
    t, long = 0.007 * size, 0.19 * size
    m.lathe([(0.0075 * size, -t / 2), (0.0135 * size, -t / 2), (0.0135 * size, t / 2), (0.0075 * size, t / 2), (0.0075 * size, -t / 2)],
            (0, -t / 2 - 0.0005, -0.0135 * size), steel(), 24, (90, 0, 0), caps=False)
    m.box((0.0125 * size, t * 0.7, long - 0.034 * size), (0, -t / 2 - 0.0005, -long + 0.01 * size), steel(), 0.0015)
    jaw = [(-0.006, 0.02), (0.006, 0.02), (0.0165, 0.008), (0.0165, -0.012), (0.0095, -0.017), (0.0075, -0.012), (0.0075, 0.0), (-0.0075, 0.0),
           (-0.0075, -0.012), (-0.0095, -0.017), (-0.0165, -0.012), (-0.0165, 0.008)]
    m.shape([(x * size, y * size) for x, y in jaw], t, (0, -t / 2 - 0.0005, -long), steel(), turn=(90, 12, 0))


def pliers(m):
    grip = plain("plier grip", (0.02, 0.09, 0.33), 0.45)
    for s in (-1, 1):
        m.shape([(0, 0.0), (s * 0.0045, 0.0), (s * 0.0125, -0.035), (s * 0.0125, -0.056), (0, -0.062)][::s], 0.01, (0, -0.0075, 0), steel(), turn=(90, 0, 0))
        m.tube([(-s * 0.003, -0.0075, -0.052), (s * 0.016, -0.0075, -0.082), (s * 0.026, -0.0075, -0.13), (s * 0.021, -0.0075, -0.185)], 0.0062, grip, 12)
    m.rod(0.008, 0.013, (0, -0.0075, -0.047), steel(), "y")


def saw(m):
    long, teeth = 0.44, 62
    edge = [(0.105 - 0.06 * (k / teeth / 2) + (0 if k % 2 else 0.0035), -0.085 - long * k / teeth / 2) for k in range(2 * teeth + 1)]
    m.shape([(-0.012, -0.085), *[(-0.012, -0.085 - long)], *reversed(edge)], 0.0012, (-0.04, -0.012, 0), steel(), turn=(90, 0, 0), bevel=0)
    loop = [(-0.03, -0.012), (0.028, -0.006), (0.052, -0.03), (0.046, -0.075), (0.05, -0.108), (0.0, -0.122), (-0.036, -0.105), (-0.028, -0.06), (-0.03, -0.012), (0.0, -0.003)]
    m.tube([(x, -0.012, z) for x, z in loop], 0.0105, oak(), 12)
    for x, z in ((-0.028, -0.1), (0.03, -0.108)):
        m.rod(0.005, 0.0235, (x, -0.012, z), plain("brass", (0.62, 0.42, 0.16), 0.3, 1.0), "y", sides=16)


def tape_measure(m):
    yellow = plain("tape yellow", (0.72, 0.42, 0.01), 0.35)
    m.box((0.074, 0.036, 0.07), (0, -0.0185, -0.07), yellow, 0.012)
    m.rod(0.024, 0.0372, (0.002, -0.0185, -0.036), black_plastic(), "y")
    m.box((0.03, 0.0365, 0.01), (0.016, -0.0185, -0.071), black_plastic(), 0.003)
    m.box((0.07, 0.022, 0.0008), (0.07, -0.0185, -0.0685), yellow, 0)
    m.box((0.0015, 0.022, 0.012), (0.105, -0.0185, -0.077), steel(), 0.0003)


TOOLS = (hammer, screwdriver, spanner, pliers, saw, tape_measure)


@model("Hand tools", 6, "bench")
def hand_tools(m, v):
    """Lying on a bench, long side across."""
    if v == 5:
        m.place = Matrix.Translation((0, 0, 0.078))
        tape_measure(m)
        m.place = Matrix.Identity(4)
        m.rest()
    else:
        m.lay(TOOLS[v])


@model("Paint tins", 4, "bench")
def paint_tins(m, v):
    r, h = ((0.085, 0.19), (0.052, 0.12), (0.085, 0.19), (0.036, 0.07))[v]
    shade, name = (("#2f6f8f", "HARBOUR"), ("#b5452c", "BRICK RED"), ("#d8b23a", "OCHRE"), ("#3f6b46", "FERN"))[v]
    colour = [(int(shade[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5)]
    wet = plain(f"paint {name}", tuple(colour), 0.18, coat=0.5)
    m.lathe([(0, 0.004), (r - 0.004, 0.003), (r + 0.001, 0), (r + 0.0015, 0.004), (r, 0.007), (r, h - 0.007), (r + 0.0015, h - 0.004), (r + 0.001, h),
             (r - 0.007, h), (r - 0.008, h - 0.005), (r - 0.002, h - 0.007), (r - 0.002, 0.007), (0, 0.007)], (0, 0, 0), steel(), 64)
    m.label(r + 0.0006, 2 * math.pi * r * 0.999, h - 0.018, (0, 0, h / 2), art(
        f"tin {name}", svg(640, 200, f'<rect width="640" height="200" fill="#e8e4d8"/><rect y="118" width="640" height="82" fill="{shade}"/><rect y="112" width="640" height="6" fill="#26272b"/>'
                           + words(320, 62, 46, "MERIDIAN", "#26272b") + words(320, 92, 17, "INTERIOR &amp; WOOD PAINT", "#26272b", 400) + words(320, 168, 34, name, "#f7f4ea")
                           + f'<rect x="40" y="26" width="96" height="66" fill="{shade}"/>' + "".join(f'<rect x="500" y="{28 + k * 11}" width="{104 - k * 13 % 40}" height="4" fill="#777"/>' for k in range(7))),
        width=1280, rough=0.3), sides=64)
    if v == 2:                                   # open, with a brush across it
        m.lathe([(0, 0), (r - 0.0085, 0)], (0, 0, h - 0.035), wet, 48)
        m.place = Matrix.Translation((-0.02, 0.0, h + 0.006)) @ Matrix.Rotation(math.radians(25), 4, "Z")
        m.box((0.05, 0.045, 0.012), (-0.075, 0, -0.005), plain("bristle", (0.2, 0.12, 0.05), 0.9, bump=1.0, grain=900), 0.003)
        m.box((0.028, 0.0455, 0.0125), (-0.1, 0, -0.0052), wet, 0.004)
        m.box((0.032, 0.048, 0.014), (-0.036, 0, -0.006), steel(), 0.001)
        m.shape([(-0.02, -0.022), (0.02, -0.02), (0.05, -0.009), (0.12, -0.0115), (0.15, -0.007), (0.15, 0.007), (0.12, 0.0115), (0.05, 0.009), (0.02, 0.02), (-0.02, 0.022)],
                0.012, (0, 0, 0.001), oak(), bevel=0.004)
        m.place = Matrix.Identity(4)
    else:
        m.lathe([(0, -0.002), (r * 0.72, -0.002), (r * 0.76, -0.004), (r - 0.013, -0.004), (r - 0.01, 0.0015), (r - 0.006, 0.0015)], (0, 0, h), steel(), 64)
    if v != 3:                                   # wire handle, dropped
        points = [((r + 0.004) * math.cos(math.pi * k / 16), -(r + 0.004) * math.sin(math.pi * k / 16) * 0.98 - 0.003, h * 0.8 - r * 0.42 * math.sin(math.pi * k / 16)) for k in range(17)]
        m.tube(points, 0.0014, steel(), 6, smooth=False)
        for s in (-1, 1):
            m.rod(0.007, 0.004, (s * (r + 0.002), 0, h * 0.8), steel(), "x")
    for k in range((9, 5, 14, 3)[v]):            # drips
        a = m.rng.uniform(0, 6.28)
        long = m.rng.uniform(0.012, 0.055) * h / 0.19
        m.box((0.004, 0.0016, long), (math.cos(a) * (r + 0.0012), math.sin(a) * (r + 0.0012), h - long - 0.002), wet, 0.0007, turn=(0, 0, math.degrees(a) + 90))
