"""The garden shed, and the inside and doors of a garage. Both are cut to size, so only boxes, rods
and wedges. Their middle is at the origin, their front at -y. plots.py says where they stand; the
walls and roof of a garage are those of any building (outside.py)."""

import math

from kit import black_plastic, dark_steel, glass, model, old_wood, paint, plain, scan, steel

BAY = (2.5, 2.15)                                 # the hole of a garage door: the same as a roll-up door's
SHED_DOOR = (0.84, 1.9)
SKIN = 0.10                                       # of a garage wall


def hinged(m, x, y, way, degrees):
    """Draws on a door that opens outwards. way: 1 when its hinge is on the left. The function it gives:
    a box so far from the hinge, so wide; so far inwards, so thick; from that height, so high."""
    a = math.radians(degrees)
    ahead, inward = (way * math.cos(a), -math.sin(a)), (way * math.sin(a), math.cos(a))

    def box(u, wide, w, thick, z, high, material, flow=False):
        u += wide / 2
        w += thick / 2
        m.box((wide, thick, high), (x + u * ahead[0] + w * inward[0], y + u * ahead[1] + w * inward[1], z), material, 0 if flow else 0.002, turn=(0, 0, -way * degrees), flow=flow)
    return box


@model("Shed", 3, "room")
def shed(m, v, width=2.4, depth=2.4, high=2.1, roof=("gable", 0.35), door=0.0, way=1, much=50.0, window=None):
    """0 wood, 1 metal, 2 plastic. roof: "gable" or "lean" (rises to the right), and its slope. door: where
    its middle is. way: 1 when it is hinged on the left. much: degrees it is open. window: (side, -1 or 1, where along it)."""
    x1, y1, t = width / 2, depth / 2, (0.022, 0.014, 0.03)[v]
    dw, dh = SHED_DOOR
    skin = (scan("weathered_planks", 1.6, value=1.2, family="outer boards"), scan("corrugated_iron_02", 2.7, value=1.6, metal=0.6, family="outer sheet"),
            plain("shed plastic", (0.42, 0.4, 0.35), 0.5, bump=0.25, grain=220))[v]
    trim = (paint("shed trim", (0.62, 0.61, 0.56), 0.45, 0.8, under=(0.32, 0.21, 0.12), under_metal=0), paint("shed metal trim", (0.05, 0.11, 0.085), 0.45, 0.8), plain("shed plastic dark", (0.06, 0.07, 0.066), 0.5))[v]
    kind, slope = roof
    up = slope * width * (0.5 if kind == "gable" else 1.0)
    m.box((width - 0.01, depth - 0.01, 0.0118), (0, 0, -0.0118), (scan("wood_planks", 1.5, value=1.1, family="outer boards"), scan("concrete_wall_008", 2.7, saturation=0.25, family="lintel"), plain("shed floor", (0.12, 0.12, 0.115), 0.7, bump=0.4))[v], 0)
    for y, holes in ((-y1 + t / 2, [(door - dw / 2, 0, dw, dh)]), (y1 - t / 2, [])):
        m.panel(width, high, t, skin, holes, at=(0, y, 0))
        if kind == "gable":
            m.wedge((x1, t, up), (-x1 / 2, y, high), skin)
            m.wedge((x1, t, up), (x1 / 2, y, high), skin, down=True)
        else:
            m.wedge((width, t, up), (0, y, high), skin)
    long, pane = depth - 2 * t, glass("shed glass", (0.94, 0.97, 0.95))
    for s in (-1, 1):
        x, tall = s * (x1 - t / 2), high + (up if kind == "lean" and s == 1 else 0)
        if window and window[0] == s:
            y, half, z0, z1 = window[1], 0.3, 1.35, dh                # its top on one line with the door's
            m.box((t, long, z0), (x, 0, 0), skin, 0, flow=True)
            m.box((t, long, tall - z1), (x, 0, z1), skin, 0, flow=True)
            for a, b in ((-long / 2, y - half), (y + half, long / 2)):
                m.box((t, b - a, z1 - z0), (x, (a + b) / 2, z0), skin, 0, flow=True)
            m.box((0.004, 2 * half, z1 - z0), (x, y, z0), pane, 0)
            for a in (-half, 0, half):
                m.box((t + 0.024, 0.035, z1 - z0 + 0.03), (x, y + a, z0 - 0.015), trim, 0.002)
            for z in (z0 - 0.02, z1 - 0.015):
                m.box((t + 0.03, 2 * half + 0.05, 0.035), (x, y, z), trim, 0.002)
        else:
            m.box((t, long, tall), (x, 0, 0), skin, 0, flow=True)
    # the roof
    cover = (plain("roof felt", (0.045, 0.046, 0.05), 0.95, bump=1.0, grain=220), skin, trim)[v]
    a, over = math.atan(slope), 0.14
    turn, deep = math.degrees(a), depth + 2 * over
    halves = ((-x1 - over, 0.0, -1), (0.0, x1 + over, 1)) if kind == "gable" else ((-x1 - over, x1 + over, -1),)
    for x0, x2, side in halves:
        middle, wide = (x0 + x2) / 2, (x2 - x0) / math.cos(a)
        z = high + slope * (x1 + middle if side < 0 else x1 - middle)
        layers = ((0.0, 0.018, scan("wood_planks", 1.5, value=1.1, family="outer boards")), (0.018, 0.012, cover)) if v == 0 else ((0.0, 0.02, cover),)
        for low, thick, stuff in layers:
            off = low + thick / 2
            m.box((wide, deep, thick), (middle + side * math.sin(a) * off, 0, z + math.cos(a) * off - thick / 2), stuff, 0, turn=(0, side * turn, 0))
        for y in (-deep / 2, deep / 2):           # a board along its edge
            m.box((wide, 0.02, 0.09), (middle, y, z - 0.055), trim, 0.002, turn=(0, side * turn, 0))
        if v == 0:
            for k in range(1, int(depth / 0.6) + 1):         # rafters
                y = -y1 + k * depth / (int(depth / 0.6) + 1)
                m.box((wide - 0.3, 0.045, 0.07), (middle, y, z - 0.075), scan("rough_wood", 0.8, turn=True), 0.002, turn=(0, side * turn, 0))
    if kind == "gable":
        m.box((0.16, deep, 0.012), (0, 0, high + up + 0.026), cover, 0.004)
    # inside: what holds it up
    if v == 0:
        beam = scan("rough_wood", 0.8, turn=True)
        for s in (-1, 1):
            for k in range(int(depth / 0.6) + 2):
                y = -y1 + 0.05 + k * (depth - 0.1) / (int(depth / 0.6) + 1)
                if not (window and window[0] == s and abs(y - window[1]) < 0.33):
                    m.box((0.05, 0.045, high), (s * (x1 - t - 0.025), y, 0), beam, 0.002)
            m.box((0.04, depth - 0.1, 0.06), (s * (x1 - t - 0.025), 0, 1.0), beam, 0.002)
        for k in range(1, int(width / 0.6) + 1):
            m.box((0.045, 0.05, high), (-x1 + k * width / (int(width / 0.6) + 1), y1 - t - 0.025, 0), beam, 0.002)
        m.box((width - 0.1, 0.04, 0.06), (0, y1 - t - 0.025, 1.0), beam, 0.002)
    else:
        for z in (0.0, 1.02, high - 0.05):
            for s in (-1, 1):
                if not (window and window[0] == s and 0.5 < z < 1.9):
                    m.box((0.03, depth - 0.06, 0.05), (s * (x1 - t - 0.015), 0, z), trim, 0.002)
            m.box((width - 0.06, 0.03, 0.05), (0, y1 - t - 0.015, z), trim, 0.002)
    for s in (-1, 1):                             # corner boards
        for y in (-1, 1):
            m.box((0.075, 0.075, high + (up if kind == "lean" and s == 1 else 0) - 0.01), (s * (x1 - 0.026), y * (y1 - 0.026), 0), trim, 0.002)
    if v == 2:                                    # moulded ribs
        for y in (-y1, y1):
            for k in range(1, int(width / 0.3)):
                x = -x1 + k * 0.3
                if y > 0 or abs(x - door) > dw / 2 + 0.05:
                    m.box((0.07, 0.016, high - 0.06), (x, y, 0.03), skin, 0.007)
    # the door
    for s in (-1, 1):
        m.box((0.05, t + 0.05, dh + 0.04), (door + s * (dw / 2 + 0.022), -y1 + t / 2, 0), trim, 0.002)
    m.box((dw + 0.1, t + 0.05, 0.05), (door, -y1 + t / 2, dh - 0.003), trim, 0.002)
    leaf, long = hinged(m, door - way * (dw / 2 - 0.004), -y1 - 0.006, way, much), dw - 0.01
    if v == 0:
        for k in range(6):
            leaf(k * long / 6, long / 6 - 0.003, 0, 0.02, 0.012, dh - 0.02, skin, flow=True)
        for z in (0.2, 0.95, 1.65):
            leaf(0.03, long - 0.06, 0.02, 0.022, z, 0.1, skin)
    else:
        leaf(0, long, 0, 0.022, 0.012, dh - 0.02, skin, flow=True)
        for z in (0.02, 0.93, dh - 0.09):
            leaf(0.02, long - 0.04, -0.008, 0.038, z, 0.07, trim)
    for z in (0.24, 1.69):
        leaf(-0.015, 0.34 if v == 0 else 0.08, -0.006, 0.006, z, 0.035, dark_steel())
    leaf(long - 0.1, 0.05, -0.012, 0.012, 0.95, 0.12, dark_steel())
    leaf(long - 0.085, 0.02, -0.05, 0.04, 0.99, 0.02, dark_steel())


@model("Garage", 3, "room")
def garage(m, v, width=3.4, depth=5.8, high=2.7, flat=True, doors=((0.0, "tilt", 0.6),), window=None):
    """What a garage has besides its walls and roof: the ceiling, the frames of its doors, and the doors
    but for those that roll up. doors: (middle, "roll", "tilt" or "pair", how far open from 0 to 1).
    window: (side, -1 or 1, where along it, width, height, from what height)."""
    x1, y1 = width / 2 - SKIN, depth / 2 - SKIN
    wood = scan("rough_wood", 0.8, turn=True)
    if flat:
        m.box((2 * x1, 2 * y1, 0.022), (0, 0, high - 0.022), scan("wood_planks", 1.5, value=1.1, family="outer boards"), 0, flow=True)
    many = round(2 * y1 / (0.6 if flat else 1.3))
    for k in range(1, many):
        m.box((2 * x1, 0.06, 0.15), (0, -y1 + k * 2 * y1 / many, high - 0.17), wood, 0.002)
    bw, bh = BAY
    leaf_of = (scan("weathered_planks", 1.6, value=1.2, family="outer boards"), paint("garage door", (0.27, 0.285, 0.29), 0.42, 0.6), paint("garage door light", (0.62, 0.61, 0.56), 0.42, 0.6))[v]
    iron = paint("roll-up frame", (0.27, 0.285, 0.29), 0.45, 0.8)
    for x, kind, much in doors:
        y = -y1 + 0.045                           # just behind the wall
        if kind != "roll":
            for s in (-1, 1):
                m.box((0.09, 0.08, bh + 0.05), (x + s * (bw / 2 + 0.03), y, 0), iron, 0.002)
            m.box((bw + 0.15, 0.08, 0.09), (x, y, bh - 0.01), iron, 0.002)
        if kind == "tilt":
            for s in (-1, 1):
                m.box((0.035, 2.0, 0.05), (x + s * (bw / 2 - 0.03), y + 1.03, bh + 0.05), steel(), 0.001)
                m.box((0.03, 0.03, high - bh - 0.2), (x + s * (bw / 2 - 0.03), y + 1.95, bh + 0.09), steel(), 0.001)
            a, long = math.radians(87 * much), bh - 0.05
            top, up, out = (y + 0.02 + 1.5 * much, bh + 0.0 - 0.02 * much), (math.sin(a), math.cos(a)), (-math.cos(a), math.sin(a))

            def strip(s, tall, off, thick, wide, material, at=0.0):
                """s: how far its middle is below the top edge."""
                m.box((wide, thick, tall), (x + at, top[0] - s * up[0] + off * out[0], top[1] - s * up[1] + off * out[1] - tall / 2), material, 0.002, turn=(-math.degrees(a), 0, 0), flow=material is leaf_of)
            rows = 9
            for k in range(rows):
                strip((k + 0.5) * long / rows, long / rows - 0.006, 0.012, 0.024, bw - 0.05, leaf_of)
            for at in (-bw / 2 + 0.09, 0.0, bw / 2 - 0.09):          # its frame, inside
                strip(long / 2, long, -0.018, 0.035, 0.045, iron, at)
            strip(0.03, 0.05, -0.018, 0.035, bw - 0.06, iron)
            strip(long - 0.03, 0.05, -0.018, 0.035, bw - 0.06, iron)
            strip(long - 0.8, 0.03, 0.05, 0.02, 0.14, black_plastic())
            strip(long - 0.8, 0.06, 0.03, 0.02, 0.04, black_plastic())
        elif kind == "pair":
            for way in (1, -1):
                angle, wide = 112 * (much if way == 1 else min(1.0, much * 1.15)), bw / 2 - 0.02
                leaf = hinged(m, x - way * (bw / 2 - 0.012), -depth / 2 + 0.01, way, angle)
                for k in range(7):
                    leaf(k * wide / 7, wide / 7 - 0.003, 0, 0.024, 0.02, bh - 0.04, leaf_of, flow=True)
                for z in (0.18, 1.0, 1.85):
                    leaf(0.03, wide - 0.06, 0.024, 0.03, z, 0.12, leaf_of)
                    leaf(-0.02, 0.62, -0.007, 0.007, z + 0.035, 0.045, dark_steel())
                leaf(wide - 0.11, 0.035, -0.045, 0.02, 0.95, 0.2, dark_steel())
                for z in (0.97, 1.11):
                    leaf(wide - 0.105, 0.025, -0.026, 0.026, z, 0.02, dark_steel())
    if window:
        s, y, wide, tall, z = window
        x, frame = s * (width / 2 - 0.055), leaf_of if v != 1 else iron
        m.box((0.005, wide, tall), (x, y, z), glass("shed glass", (0.94, 0.97, 0.95)), 0)
        for a in (-wide / 2 + 0.02, 0, wide / 2 - 0.02):
            m.box((0.05, 0.04, tall), (x, y + a, z), frame, 0.002)
        for a in (z, z + tall - 0.04):
            m.box((0.05, wide, 0.04), (x, y, a), frame, 0.002)
