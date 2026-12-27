"""What stands about in a yard. Each has its middle at the origin, on the ground."""

import math

import wheels
from bench_items import svg, words
from kit import art, black_plastic, dark_steel, model, old_wood, paint, plain, scan, steel


def pallet(m, z=0.0, turn=0.0, x=0.0, y=0.0):
    wood, outer = old_wood(), m.place
    m.place = outer @ m._move(x, y, z, (0, 0, turn))
    for k in range(3):
        m.box((1.2, 0.1, 0.02), (0, (k - 1) * 0.35, 0), wood, 0.002)
        for j in range(3):
            m.box((0.12, 0.1, 0.08), ((j - 1) * 0.54, (k - 1) * 0.35, 0.02), wood, 0.002)
    for j in range(3):
        m.box((0.1, 0.8, 0.018), ((j - 1) * 0.54, 0, 0.1), wood, 0.002)
    for k in range(7):
        m.box((1.2, 0.09, 0.02), (0, (k - 3) * 0.118, 0.118), wood, 0.002)
    m.place = outer
    return z + 0.138


@model("Pallets", 4, "floor")
def pallets(m, v):
    z = 0.0
    for n in range((5, 2, 1, 1)[v]):
        z = pallet(m, z, (0.6, -1.5, 2.0, -0.4, 5.0)[n], 0.02 * (n % 2), -0.015 * (n % 3))
    if v == 2:                                    # with bricks
        clay = scan("red_plaster_weathered", 1.0, value=0.85, family="roof clay")
        for layer in range(6):
            for i in range(5 if layer < 5 else 3):
                for j in range(3):
                    m.box((0.2, 0.235, 0.076), (-0.43 + i * 0.215, (j - 1) * 0.245, z + layer * 0.079), clay, 0.003, turn=(0, 0, (i * 7 + layer * 3 + j) % 5 - 2))
    if v == 3:                                    # with bags of cement
        for layer in range(4):
            for i in range(2):
                for j in range(2 if layer < 3 else 1):
                    m.box((0.54, 0.36, 0.11), (-0.28 + i * 0.56, -0.19 + j * 0.38, z + layer * 0.104), plain("cement bag", (0.42, 0.36, 0.26), 0.9, bump=0.8, grain=60), 0.045, turn=(0, 0, (i + layer * 2 + j) % 3 * 2 - 2))


@model("Drum", 5, "floor")
def drum(m, v):
    def one(x, y, colour, lying=0.0, look=0.7):
        body, r, h = paint(f"drum {colour[0]}", colour, 0.42, look), 0.286, 0.88
        outer = m.place
        m.place = outer @ (m._move(x, y, r + 0.012, (90, 0, lying)) @ m._move(0, 0, -h / 2, (0, 0, 0)) if lying else m._move(x, y, 0, (0, 0, x * 900)))
        m.lathe([(r - 0.012, 0), (r, 0.0), (r, 0.012), (r - 0.008, 0.02), (r - 0.008, h * 0.32), (r + 0.006, h * 0.335), (r - 0.008, h * 0.35), (r - 0.008, h * 0.65),
                 (r + 0.006, h * 0.665), (r - 0.008, h * 0.68), (r - 0.008, h - 0.02), (r, h - 0.012), (r, h), (r - 0.012, h), (r - 0.014, h - 0.016), (0, h - 0.016)], (0, 0, 0), body, sides=44)
        m.rod(0.035, 0.012, (0.17, 0, h - 0.018), steel(), sides=20)
        m.rod(0.016, 0.01, (-0.2, 0, h - 0.018), steel(), sides=14)
        m.place = outer
    blue, red, green, rust = (0.025, 0.075, 0.2), (0.36, 0.028, 0.02), (0.05, 0.11, 0.085), (0.23, 0.09, 0.03)
    if v == 0:
        one(0, 0, blue)
    elif v == 1:
        one(-0.3, 0.05, red), one(0.31, 0.0, blue), one(0.02, -0.52, green, look=1.2)
    elif v == 2:                                  # lying, held by wedges
        one(0, 0, green, 12.0, 1.2)
        for s in (-1, 1):
            m.box((0.1, 0.12, 0.07), (s * 0.2, 0.1, 0), old_wood(), 0.003)
    elif v == 3:                                  # cut open, burnt out
        iron = scan("rusty_metal_02", 1.2, saturation=0.7, value=0.5, metal=0.4)
        m.lathe([(0, 0.02), (0.28, 0.02), (0.285, 0), (0.285, 0.62), (0.277, 0.62), (0.277, 0.3)], (0, 0, 0), iron, sides=44, caps=False)
        m.lathe([(0, 0.34), (0.1, 0.33), (0.277, 0.3)], (0, 0, 0), plain("ash", (0.06, 0.058, 0.055), 0.95, bump=2.0, grain=120), sides=30, caps=False)
        for k in range(8):
            a = math.pi * k / 4
            m.rod(0.018, 0.012, (0.285 * math.cos(a), 0.285 * math.sin(a), 0.12), plain("dark hole", (0.008, 0.008, 0.008), 0.9), "x", sides=12, turn=(0, 90, math.degrees(a)))
        for x, y, tilt, turn in ((-0.06, 0.05, 20, 30), (0.08, -0.04, -24, 80), (0.03, 0.1, 16, 140)):
            m.box((0.05, 0.03, 0.75), (x, y, 0.25), scan("rough_wood", 0.8, turn=True, value=0.5), 0.004, turn=(tilt, tilt / 2, turn))
    else:                                         # plastic, with a lid
        stuff = plain("barrel plastic", (0.02, 0.12, 0.42), 0.45, bump=0.2)
        m.lathe([(0.24, 0), (0.27, 0.05), (0.29, 0.3), (0.29, 0.62), (0.25, 0.85), (0.22, 0.9), (0.22, 0.93)], (0, 0, 0), stuff, sides=44)
        m.rod(0.235, 0.05, (0, 0, 0.9), black_plastic(), sides=44)
        for z in (0.3, 0.6):
            m.rod(0.296, 0.03, (0, 0, z), stuff, sides=44)


@model("Skip", 2, "floor")
def skip(m, v):
    """A steel box for rubble, sloping at both ends."""
    iron, inside = paint("skip", ((0.62, 0.36, 0.02), (0.05, 0.11, 0.085))[v], 0.5, 0.65), scan("rusty_metal_04", 2.0, metal=0.3)
    long, low, wide, tall = (3.2, 1.9, 1.6, 1.15) if v == 0 else (2.4, 1.4, 1.4, 0.95)
    side = [(-low / 2, 0), (low / 2, 0), (long / 2, tall), (-long / 2, tall)]
    for s in (-1, 1):
        m.shape(side, 0.012, (0, s * wide / 2, 0.06), iron, (90, 0, 0))
        m.box((long + 0.06, 0.06, 0.06), (0, s * wide / 2, tall + 0.03), iron, 0.004)
        for x in (-low * 0.3, low * 0.3):
            m.box((0.07, 0.04, tall - 0.02), (x, s * (wide / 2 + 0.02), 0.06), iron, 0.003)
        m.rod(0.045, 0.1, (long * 0.28, s * (wide / 2 + 0.05), tall * 0.8), dark_steel(), "y", sides=20)
        m.rod(0.045, 0.1, (-long * 0.28, s * (wide / 2 + 0.05), tall * 0.8), dark_steel(), "y", sides=20)
        run = (long - low) / 2
        length = math.hypot(run, tall)
        m.box((length, wide, 0.012), (s * (low + long) / 4, 0, 0.06 + tall / 2 - 0.006), iron, 0, turn=(0, -s * math.degrees(math.atan2(tall, run)), 0))
        m.box((0.06, wide, 0.06), (s * long / 2, 0, tall + 0.03), iron, 0.004)
        m.box((low, 0.1, 0.06), (0, s * wide * 0.3, 0), iron, 0.003)
    m.box((low, wide - 0.01, 0.012), (0, 0, 0.06), inside, 0)
    rng = m.rng                                   # half full
    fill = tall * (0.5 if v == 0 else 0.62)
    bed = low + (long - low) * fill / tall
    m.box((bed - 0.06, wide - 0.05, 0.03), (0, 0, 0.03 + fill), scan("yard_dirt", 1.6, value=0.9, family="dirt"), 0.004)
    stuff = (scan("concrete_wall_008", 1.2, saturation=0.2), scan("red_brick_03", 0.8), old_wood(), scan("painted_plaster_wall", 1.0, value=1.2))
    for n in range(46):
        a, b, c = rng.uniform(0.08, 0.3), rng.uniform(0.06, 0.2), rng.uniform(0.04, 0.12)
        far = rng.uniform(-0.42, 0.42)
        m.box((a, b, c), (far * bed, rng.uniform(-0.4, 0.4) * wide, 0.05 + fill + (0.5 - abs(far)) * rng.uniform(0, 0.28)), stuff[n % 4], 0.006, turn=[rng.uniform(-28, 28), rng.uniform(-28, 28), rng.uniform(0, 180)])
    for n in range(5):
        m.box((1.3, 0.09, 0.025), (rng.uniform(-0.15, 0.15) * long, rng.uniform(-0.25, 0.25) * wide, 0.22 + fill), old_wood(), 0.003, turn=(0, rng.uniform(-14, 14), rng.uniform(-50, 50)))


@model("Wheelbarrow", 3, "floor")
def wheelbarrow(m, v):
    outer = m.place
    if v == 2:                                    # tipped up against something: on its nose
        m.place = outer @ m._move(-0.1, 0, 0.32, (0, 62, 0)) @ m._move(-0.35, 0, -0.1, (0, 0, 0))
    tray, frame = paint("barrow tray", ((0.05, 0.11, 0.085), (0.36, 0.028, 0.02), (0.27, 0.285, 0.29))[v], 0.42, 1.0), steel()
    for s in (-1, 1):
        m.tube([(0.62, s * 0.05, 0.2), (0.3, s * 0.2, 0.3), (-0.35, s * 0.26, 0.42), (-0.75, s * 0.28, 0.56)], 0.016, frame, 12, smooth=False)
        m.tube([(-0.75, s * 0.28, 0.56), (-0.87, s * 0.285, 0.6)], 0.021, black_plastic(), 12, smooth=False)
        m.tube([(-0.28, s * 0.25, 0.4), (-0.36, s * 0.24, 0.012), (-0.2, s * 0.24, 0.012), (0.05, s * 0.23, 0.34)], 0.013, frame, 10, smooth=False)
        m.shape([(-0.28, 0), (0.26, 0), (0.5, 0.3), (-0.45, 0.24)], 0.004, (0, s * 0.27, 0.37), tray, (90 - s * 14, 0, 0))
    m.box((0.54, 0.5, 0.005), (-0.01, 0, 0.37), tray, 0)
    m.box((0.385, 0.6, 0.005), (0.375, 0, 0.518), tray, 0, turn=(0, -51.5, 0))
    m.box((0.3, 0.58, 0.005), (-0.365, 0, 0.488), tray, 0, turn=(0, 54.5, 0))
    here = m.place
    m.place = here @ m._move(0.62, 0, 0.2, (90, 0, 0))
    wheels.tyre(m, (90, 100, 8.66))
    m.place = here
    m.rod(0.11, 0.03, (0.62, 0, 0.2), tray, "y", sides=30)
    if v == 1:                                    # with sand in it and a spade
        m.lathe([(0.3, 0.0), (0.24, 0.06), (0.1, 0.15), (0, 0.17)], (0.0, 0, 0.46), scan("yard_dirt", 1.4, value=1.3, family="dirt"), sides=24, caps=False)
        m.rod(0.015, 0.9, (-0.2, 0.05, 0.88), old_wood(), turn=(12, -40, 0), sides=14)
    m.place = outer


@model("Scrap", 4, "floor")
def scrap(m, v):
    """Heaps of what is left over."""
    rng = m.rng
    rust = [scan("rusty_metal_02", 1.2, saturation=0.7, value=0.6, metal=0.5), scan("rusty_metal_04", 1.5, metal=0.4), scan("rusty_metal_03", 1.4, metal=0.2), steel(), paint("scrap paint", (0.025, 0.075, 0.2), 0.5, 1.2)]
    if v == 0:                                    # metal
        for n in range(26):
            r, a = rng.uniform(0, 0.55), rng.uniform(0, 6.3)
            high = 0.45 * (1 - r / 0.7) * rng.uniform(0.2, 1)
            turn = (rng.uniform(-30, 30), rng.uniform(-30, 30), rng.uniform(0, 180))
            size = rng.choice(((0.7, 0.04, 0.04), (0.9, 0.06, 0.02), (0.4, 0.3, 0.006), (0.3, 0.2, 0.15), (1.0, 0.03, 0.03)))
            low = 0.5 * (abs(math.sin(math.radians(turn[1]))) * size[0] + abs(math.sin(math.radians(turn[0]))) * size[1])
            m.box(size, (r * math.cos(a), 0.8 * r * math.sin(a), high + low), rust[n % 5], 0.002, turn=turn)
        for n in range(4):
            m.rod(0.02 + 0.01 * (n % 2), 1.3, (rng.uniform(-0.2, 0.2), rng.uniform(-0.2, 0.2), 0.3), rust[n], turn=(80 + 5 * n, 0, n * 47), sides=14)
        m.lathe([(0.15, -0.06), (0.17, -0.07), (0.17, 0.07), (0.15, 0.06), (0.13, 0.02), (0.05, 0.02), (0.05, 0.0), (0.13, -0.01), (0.15, -0.06)], (0.5, 0.35, 0.14), rust[1], sides=36, turn=(62, 0, 40), caps=False)
    elif v == 1:                                  # tyres in a pile
        here = m.place
        for x, y, z, tilt in ((0, 0, 0.1, 0), (0.03, 0.02, 0.29, 0), (-0.02, 0.03, 0.48, 2), (0.6, 0.1, 0.1, 0), (0.62, 0.08, 0.29, -1), (0.33, -0.48, 0.17, 18)):
            m.place = here @ m._move(x - 0.25, y, z, (tilt, 0, 0))
            wheels.tyre(m, (185, 65, 14), bare=True)
        m.place = here
    elif v == 2:                                  # rubble
        stuff = (scan("concrete_wall_008", 1.0, saturation=0.2), scan("red_brick_03", 0.8), scan("concrete_brick_wall_001", 1.0))
        m.lathe([(0.85, 0), (0.6, 0.12), (0.3, 0.3), (0, 0.38)], (0, 0, -0.01), scan("yard_dirt", 1.6, value=0.9, family="dirt"), sides=26, caps=False)
        for n in range(60):
            r, a, size = rng.uniform(0, 0.95), rng.uniform(0, 6.3), rng.uniform(0.06, 0.2)
            m.box((size, size * 0.6, size * 0.45), (r * math.cos(a), r * math.sin(a), max(0, 0.36 * (1 - r / 0.85))), stuff[n % 3], size * 0.07, turn=(rng.uniform(-25, 25), rng.uniform(-25, 25), rng.uniform(0, 180)))
    else:                                         # an old cooker and a sink
        white = paint("old white", (0.62, 0.61, 0.56), 0.4, 0.45)
        m.box((0.55, 0.56, 0.86), (-0.35, 0, 0), white, 0.012, turn=(0, 0, 8))
        m.box((0.42, 0.02, 0.4), (-0.31, -0.3, 0.12), plain("oven glass", (0.012, 0.012, 0.014), 0.12), 0.004, turn=(0, 0, 8))
        m.rod(0.01, 0.4, (-0.305, -0.33, 0.58), steel(), turn=(0, 90, 8), sides=12)
        for k in range(4):
            m.rod(0.022, 0.025, (-0.47 + k * 0.1, -0.32 + k * 0.014, 0.73), black_plastic(), "y", sides=16)
        for x in (-0.13, 0.13):
            for y in (-0.13, 0.13):
                m.rod(0.075, 0.012, (-0.35 + x, y, 0.86), plain("hob ring", (0.03, 0.03, 0.032), 0.6), sides=26)
        m.box((0.75, 0.45, 0.012), (0.42, -0.05, 0.19), steel(), 0.003, turn=(16, 24, 0))
        m.tube([(0.2, 0.3, 0.02), (0.6, 0.35, 0.03), (0.95, 0.2, 0.02)], 0.028, rust[0], 14)


@model("Water tank", 2, "floor")
def water_tank(m, v):
    r, h = ((0.72, 1.75), (0.95, 2.05))[v]
    stuff = plain("tank green", ((0.03, 0.12, 0.06), (0.42, 0.34, 0.22))[v], 0.45, bump=0.15)
    m.rod(r + 0.12, 0.1, (0, 0, -0.01), scan("concrete_wall_008", 2.7, saturation=0.2, value=0.9, family="lintel"), sides=48)
    ring = [(r - 0.015, 0.09)]
    for k in range(9):
        z = 0.12 + k * (h - 0.35) / 9
        ring += [(r, z + 0.02), (r, z + (h - 0.35) / 9 - 0.05), (r - 0.018, z + (h - 0.35) / 9 - 0.03), (r - 0.018, z + (h - 0.35) / 9 - 0.005)]
    m.lathe([*ring, (r, h - 0.22), (r * 0.75, h - 0.06), (r * 0.33, h)], (0, 0, 0), stuff, sides=64)
    m.rod(r * 0.3, 0.06, (0, 0, h - 0.01), black_plastic(), sides=40)
    m.rod(0.03, 0.12, (0, -r - 0.03, 0.25), plain("brass", (0.62, 0.42, 0.16), 0.3, 1.0), "y", sides=20)
    m.box((0.09, 0.015, 0.02), (0, -r - 0.07, 0.285), plain("tap red", (0.5, 0.02, 0.015), 0.4), 0.004)
    m.tube([(r * 0.6, 0.1, h - 0.12), (r + 0.06, 0.1, h - 0.1), (r + 0.07, 0.1, h - 0.3), (r + 0.07, 0.1, 0.0)], 0.03, plain("gutter plastic", (0.62, 0.61, 0.57), 0.4), 14)


@model("Cable drum", 2, "floor")
def cable_drum(m, v):
    """The wooden reel cable comes on; lying it makes a table."""
    wood, outer = old_wood(), m.place
    if v == 0:
        m.place = outer @ m._move(0, 0, 0.45, (90, 0, 0)) @ m._move(0, 0, -0.3, (0, 0, 0))
    for z in (0.0, 0.55):
        for k in range(8):                        # boards sawn round
            a, b = -0.45 + k * 0.1125, -0.45 + (k + 1) * 0.1125 - 0.004
            edge = [(x, s * math.sqrt(max(0.45 ** 2 - x * x, 0.0016))) for s, xs in ((-1, (a, (a + b) / 2, b)), (1, (b, (a + b) / 2, a))) for x in xs]
            m.shape(edge, 0.045, (0, 0, z + 0.0225), wood)
        m.rod(0.04, 0.003, (0, 0, z + (0.045 if z else -0.002)), plain("dark hole", (0.008, 0.008, 0.008), 0.9), sides=20)
    m.rod(0.2, 0.51, (0, 0, 0.043), wood, sides=24)
    if v == 0:
        for k in range(9):
            m.rod(0.33 - 0.004 * (k % 2), 0.054, (0, 0, 0.05 + k * 0.055), black_plastic(), sides=40)
    m.place = outer


@model("Blocks", 3, "floor")
def blocks(m, v):
    if v < 2:
        stuff = scan("concrete_wall_008", 1.2, saturation=0.15, value=(1.0, 0.8)[v])
        rows = ((4, 3, 4), (3, 2, 3))[v]
        for layer in range(rows[2]):
            for i in range(rows[0]):
                for j in range(rows[1]):
                    if layer == rows[2] - 1 and i * 2 + j > rows[0]:
                        continue
                    m.box((0.39, 0.188, 0.186), ((i - (rows[0] - 1) / 2) * 0.4, (j - (rows[1] - 1) / 2) * 0.2, layer * 0.19), stuff, 0.005, turn=(0, 0, (i * 5 + j * 3 + layer) % 4 - 1.5))
    else:                                         # paving slabs on edge
        for k in range(9):
            m.box((0.5, 0.045, 0.5), (0, k * 0.052 - 0.2, 0.0), scan("concrete_wall_008", 1.2, saturation=0.15, value=1.1), 0.004, turn=(-7, 0, 0))
        m.box((0.6, 0.12, 0.09), (0, 0.33, 0), old_wood(), 0.004)


@model("Heap", 2, "floor")
def heap(m, v):
    """Sand or gravel, tipped out."""
    stuff = scan("yard_dirt", 2.2, tint=(1.0, 0.86, 0.62), value=1.7) if v == 0 else scan("yard_gravel", 1.6, family="gravel")
    r, h = ((1.0, 0.62), (0.85, 0.5))[v]
    m.lathe([(r * 1.12, 0), (r, 0.03), (r * 0.8, h * 0.26), (r * 0.5, h * 0.6), (r * 0.22, h * 0.9), (0, h)], (0, 0, -0.012), stuff, sides=30, caps=False)
    m.lathe([(r * 0.62, 0), (r * 0.5, 0.05), (r * 0.25, h * 0.4), (0, h * 0.55)], (r * 0.62, r * 0.3, -0.012), stuff, sides=24, caps=False)
    if v == 0:
        m.rod(0.016, 1.1, (-0.15, -0.1, 0.8), old_wood(), turn=(20, 14, 0), sides=14)
        m.box((0.13, 0.026, 0.03), (0.0, -0.3, 1.31), old_wood(), 0.006, turn=(20, 14, 0))


@model("Cone", 3, "floor")
def cone(m, v):
    if v == 0:
        orange = plain("road orange", (0.72, 0.13, 0.01), 0.5)
        m.box((0.36, 0.36, 0.03), (0, 0, 0), black_plastic(), 0.01)
        m.lathe([(0.14, 0.03), (0.115, 0.17)], (0, 0, 0), orange, caps=False)
        m.lathe([(0.115, 0.17), (0.088, 0.32)], (0, 0, 0), plain("road white", (0.72, 0.72, 0.7), 0.35), caps=False)
        m.lathe([(0.088, 0.32), (0.04, 0.6), (0.03, 0.61), (0, 0.61)], (0, 0, 0), orange)
    elif v == 1:                                  # a trestle with a striped board
        for x in (-0.55, 0.55):
            for s in (-1, 1):
                m.box((0.05, 0.03, 0.88), (x, s * 0.17, 0.0), old_wood(), 0.003, turn=(s * 21, 0, 0))
        m.card(1.38, 0.2, (0, -0.0601, 0.68), art("barrier", svg(690, 100, '<rect width="690" height="100" fill="#ece9e0"/>' + "".join(f'<path d="M{k * 115} 0H{k * 115 + 57}L{k * 115 + 7} 100H{k * 115 - 50}Z" fill="#b3261c"/>' for k in range(7)))))
        m.box((1.4, 0.022, 0.21), (0, -0.048, 0.575), old_wood(), 0.002)
    else:                                         # a sign on a foot
        m.box((0.5, 0.36, 0.06), (0, 0, 0), black_plastic(), 0.012)
        m.rod(0.02, 1.25, (0, 0, 0.05), steel(), sides=14)
        m.box((0.5, 0.008, 0.36), (0, -0.026, 0.94), plain("sign back", (0.4, 0.42, 0.43), 0.5, 0.8), 0.001)
        m.card(0.496, 0.356, (0, -0.0306, 1.12), art("sign deliveries", svg(500, 360, '<rect width="500" height="360" fill="#1f4f9c"/>' + words(250, 130, 62, "DELIVERIES", "#fff") + words(250, 220, 44, "RING THE BELL", "#fff", 400)
               + '<path d="M130 285H330V262L390 298L330 334V311H130Z" fill="#fff"/>'), rough=0.4))


@model("Puddle", 4, "floor")
def puddle(m, v):
    """Water in a low spot: flat, so nothing about the ground changes."""
    rng, size = m.rng, (0.7, 0.45, 0.85, 0.3)[v]
    waves = [(rng.uniform(0.25, 0.5) / n, rng.uniform(0, 6.3), n) for n in (2, 3, 4, 5, 7)]
    for grow, stuff, z in ((1.12, plain("stain wet", (0.05, 0.046, 0.04), 0.45), 0.0006), (1.0, plain("puddle", (0.022, 0.023, 0.024), 0.03), 0.0014)):
        edge = []
        for k in range(48):
            a = 2 * math.pi * k / 48
            r = size * grow * (1 + sum(much * math.sin(n * a + turn) for much, turn, n in waves))
            edge.append((r * math.cos(a), 0.62 * r * math.sin(a)))
        m.shape(edge, 0.0008, (0, 0, z), stuff, bevel=0)


@model("Oil stain", 3, "floor")
def oil_stain(m, v):
    rng = m.rng
    for k in range((1, 3, 5)[v]):
        size, x, y = rng.uniform(0.08, 0.24), rng.uniform(-0.35, 0.35) * (v > 0), rng.uniform(-0.3, 0.3) * (v > 0)
        waves = [(rng.uniform(0.05, 0.22) / n, rng.uniform(0, 6.3), n) for n in (2, 3, 5)]
        edge = []
        for j in range(26):
            a = 2 * math.pi * j / 26
            r = size * (1 + sum(much * math.sin(n * a + turn) for much, turn, n in waves))
            edge.append((r * math.cos(a), r * math.sin(a)))
        m.shape(edge, 0.0006, (x, y, 0.0005 + 0.0003 * k), plain("stain oil", (0.018, 0.016, 0.014), 0.3), bevel=0)
