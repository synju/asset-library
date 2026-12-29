"""The building from outside: its outer walls, roof, gutters, chimney and shutters, the ground around
it, and the roll-up workshop door. Things that hang on its walls are in facade.py."""

import math

import layouts
import roofs
from kit import black_plastic, dark_steel, glass, model, paint, plain, scan, steel
from openings import LIFTS

ROLLUP = (2.5, 2.15)                              # the hole a roll-up door fills
SKIN = 0.10                                       # how thick the outer layer of a wall is
FACE = 0.22                                       # and how far its face is from that of the room


def concrete(value=1.0):
    return scan("concrete_wall_008", 2.7, saturation=0.25, value=value, family="lintel")


@model("Outer wall", 9, "room")
def outer_wall(m, v, width=3.0, height=3.0, holes=(), corners=(1, 1), tops=(), style=0):
    """The outer layer, behind a wall of the room: the room is at -y, outside at +y. holes: as
    for Walls. corners: for both ends, 1 where a corner of the
    building sticks out, 2 where it does and the next wall covers it, 0 for an inner one. tops: what is above that height, under a sloped roof:
    (from, to, height at the one end, at the other). style: 1 corner stones, 2 the lower part painted, 3 a band above the windows."""
    middle, sheet, boards = FACE - SKIN / 2, v == 6, v == 7
    surface = (scan("factory_brick", 1.2, family="facade"), scan("red_brick_03", 1.0, family="facade"),
               scan("painted_brick", 1.8, saturation=0.06, value=1.05, family="facade"), scan("painted_plaster_wall", 2.0, value=1.5, saturation=0.5, family="facade"),
               scan("painted_plaster_wall", 2.0, tint=(0.95, 0.84, 0.66), value=1.15, family="facade"), scan("concrete_brick_wall_001", 1.5, family="facade"),
               scan("corrugated_iron_02", 2.7, value=1.6, metal=0.6, family="outer sheet"), scan("weathered_planks", 1.6, value=1.2, family="outer boards"),
               scan("brick_wall_001", 1.1, family="facade"))[v]
    m.panel(width, height, SKIN, surface, holes, at=(0, middle, 0))
    for a, b, one, two in tops:
        if min(one, two) > 0.001:
            m.box((b - a, SKIN, min(one, two)), ((a + b) / 2, middle, height), surface, 0, flow=True)
        if abs(one - two) > 0.001:
            m.wedge((b - a, SKIN, abs(one - two)), ((a + b) / 2, middle, height + min(one, two)), surface, down=one > two)
    trim = (paint("outer trim", (0.27, 0.285, 0.29), 0.45, 0.8) if sheet
            else paint("outer trim wood", (0.62, 0.61, 0.56), 0.45, 0.8, under=(0.32, 0.21, 0.12), under_metal=0))

    def strip(low, high, out, material):
        """Along the bottom, but not across a door."""
        past = [(0, out, SKIN)[c] for c in corners]
        spans, x = [], -width / 2 - past[0]
        for hx, hz, w, h in sorted(holes):
            if hz < high and hz + h > low:
                spans.append((x, hx))
                x = hx + w
        for a, b in [*spans, (x, width / 2 + past[1])]:
            if b - a > 0.01:
                m.box((b - a, out, high - low), ((a + b) / 2, FACE + out / 2, low), material, 0)
    if style == 1 and not (sheet or boards):
        stone, out = concrete(1.1), 0.018
        for side, corner in zip((-1, 1), corners):
            end = width / 2 + (0, out, SKIN)[corner]
            for k in range(int((height - 0.12) / 0.3) if corner else 0):
                long = (0.36, 0.22)[(k + (corner == 2)) % 2] + (out if corner == 1 else 0)
                m.box((long, out, 0.285), (side * (end - long / 2), FACE + out / 2, 0.06 + k * 0.3), stone, 0)
    elif style == 2 and not (sheet or boards):
        a, b = (width / 2 + (0, 0.004, SKIN)[c] for c in corners)
        x = (b - a) / 2
        m.panel(a + b, 1.0, 0.004, paint("wall paint", (0.12, 0.2, 0.3), 0.6, 0.5, under=(0.4, 0.38, 0.34), under_metal=0), [(h[0] - x, *h[1:]) for h in holes if h[1] < 1.0], at=(x, FACE + 0.002, 0))
    elif style == 3 and not (sheet or boards):
        strip(2.42, 2.54, 0.022, concrete(1.1))
        strip(2.54, 2.57, 0.04, concrete(1.1))
    if v in (3, 4):                               # a plinth
        strip(0.0, 0.42, 0.018, concrete(0.8) if v == 3 else scan("red_brick_03", 1.0, family="facade"))
    elif v == 5:
        strip(height - 0.3, height - 0.1, 0.015, concrete())
    elif sheet or boards:
        strip(0.0, 0.2, 0.012, concrete(0.8))
        for side, out in zip((-1, 1), corners):
            if out == 1:
                more = (tops[0][2] if side < 0 else tops[-1][3]) if tops else 0.0
                m.box((0.112, 0.112, height + more - 0.2), (side * (width / 2 - 0.044), FACE - 0.044, 0.2), trim, 0.001)
    for hx, hz, w, h in holes:
        x, door = hx + w / 2, hz < 0.2
        if sheet or boards:                       # boards around it
            for s in (-1, 1):
                m.box((0.08, 0.022, h + (0 if door else 0.08)), (x + s * (w / 2 + 0.036), FACE + 0.007, hz - (0 if door else 0.08)), trim, 0.002)
            m.box((w + 0.2, 0.034, 0.1), (x, FACE + 0.011, hz + h - 0.003), trim, 0.002)
        elif v in (0, 1, 8, 5):                   # a lintel
            m.box((w + 0.34, 0.03, 0.15), (x, FACE - 0.009, hz + h - 0.002), concrete(), 0.002)
        if door:                                  # over the joint between floor and ground, and 3 mm above both
            m.box((w - 0.004, SKIN + 0.012, 0.03), (x, middle + 0.004, hz - 0.027), concrete(0.8), 0.002)
        else:
            m.box((w + 0.1, 0.145, 0.045), (x, FACE - 0.022, hz - 0.043), concrete() if not (sheet or boards) else trim, 0.003)


GROUNDS = (("hangar_concrete_floor", 2.6, dict(value=1.5), "hard ground"), ("concrete_wall_008", 2.7, dict(saturation=0.2, value=1.1), "hard ground"),
           ("concrete_floor_worn_001", 3.4, dict(value=1.6), "hard ground"), ("yard_gravel", 1.6, {}, "gravel"), ("yard_dirt", 2.6, {}, "dirt"),
           ("yard_slabs", 2.0, {}, "slabs"), ("yard_paving", 1.6, {}, "paving"), ("yard_asphalt", 2.0, {}, "asphalt"),
           ("yard_grass", 1.2, {}, "lawn"), ("yard_soil", 1.4, {}, "soil"))


def ground_of(v):
    texture, size, more, family = GROUNDS[v]
    return scan(texture, size, family=family, **more)


@model("Ground", 10, "room")
def ground(m, v, area=(-15, -15, 15, 15), gaps=()):
    """Flat. gaps: where the building stands or other ground lies, (x, y, x, y)."""
    for a, b, c, d in layouts.around(area, gaps):
        m.box((c - a, d - b, 0.1), ((a + c) / 2, (b + d) / 2, -0.1), ground_of(v), 0, flow=True)


@model("Kerb", 3, "room")
def kerb(m, v, lines=((0, -2, 0, 2),)):
    """Along the edge of a driveway or path: (x, y, x, y), straight along x or y."""
    stuff = (concrete(), scan("yard_paving", 1.6, family="paving"), scan("weathered_planks", 1.6, value=1.0, family="outer boards"))[v]
    wide, tall = ((0.1, 0.05), (0.1, 0.02), (0.035, 0.04))[v]
    for a, b, c, d in lines:
        long = max(c - a, d - b)
        size = (long, wide, tall + 0.05) if c - a > d - b else (wide, long, tall + 0.05)
        m.box(size, ((a + c) / 2, (b + d) / 2, -0.062), stuff, 0.004)


@model("Yard wall", 7, "room")
def yard_wall(m, v, width=4.0, height=1.8, ends=(True, True)):
    """A wall around a plot, its middle at y = 0. ends: whether a pier stands there."""
    thick = 0.2 if v != 6 else 0.34
    stuff = (scan("factory_brick", 1.2, family="yard brick"), scan("painted_brick", 1.8, saturation=0.06, value=1.05, family="yard brick"),
             scan("painted_plaster_wall", 2.0, value=1.4, saturation=0.6, family="yard plaster"), scan("concrete_brick_wall_001", 1.5, family="facade"),
             scan("red_brick_03", 1.0, family="yard brick"), scan("yellow_plaster", 2.0, family="yard plaster"), scan("concrete_wall_008", 2.7, saturation=0.2, value=0.8, family="lintel"))[v]
    m.box((width, thick, height + 0.1), (0, 0, -0.1), stuff, 0, flow=True)
    if v in (0, 3, 2, 6):                         # a flat coping
        m.box((width + 0.02, thick + 0.09, 0.05), (0, 0, height), concrete(), 0.004)
    elif v in (1, 4):                             # bricks on edge
        m.box((width + 0.02, thick + 0.05, 0.1), (0, 0, height), scan("yard_paving", 1.6, turn=True, family="paving"), 0.004)
    else:                                         # roof tiles
        for s in (-1, 1):
            m.box((width + 0.04, 0.19, 0.02), (0, s * 0.075, height + 0.035), scan("red_plaster_weathered", 2.0, family="roof clay"), 0, turn=(-s * 28, 0, 0))
        m.rod(0.035, width + 0.04, (0, 0, height + 0.085), scan("red_plaster_weathered", 2.0, family="roof clay"), "x", sides=12)
    if v in (3, 2):
        m.box((width, thick + 0.02, 0.3), (0, 0, -0.1), concrete(0.8), 0)
    if v == 6:
        return
    many = max(1, round(width / 3.2))
    for k in range(many + 1):
        if (k == 0 and not ends[0]) or (k == many and not ends[1]):
            continue
        x = -width / 2 + 0.16 + k * (width - 0.32) / many
        m.box((0.33, thick + 0.13, height + 0.18), (x, 0, -0.1), stuff, 0, flow=True)
        m.box((0.4, thick + 0.2, 0.05), (x, 0, height + 0.08), concrete(), 0.006)


@model("Skylight", 4, "room")
def skylight(m, v, long=0.9, wide=0.7, low=0.2, high=0.4, top=0.06, much=0.0):
    """A window in a roof with its shaft down to the ceiling, at z = 0. x runs up the slope; low and high: how far up
    the roof is at both ends. much: how far it stands open, 0 to 1, for the last shape."""
    white, frame = plain("shaft white", (0.7, 0.69, 0.65), 0.8), paint("skylight frame", ((0.12, 0.135, 0.15), (0.27, 0.285, 0.29), (0.03, 0.032, 0.036), (0.12, 0.135, 0.15))[v], 0.4, 0.4)
    slope = math.atan2(high - low, long)
    lift = top / math.cos(slope)                  # the shaft goes on through the roof
    for x, tall in ((-1, low), (1, high)):
        m.box((0.02, wide + 0.04, tall + lift), (x * (long / 2 + 0.01), 0, 0), white, 0)
    for s in (-1, 1):
        m.box((long, 0.02, low + lift), (0, s * (wide / 2 + 0.01), 0), white, 0)
        if high - low > 0.001:
            m.wedge((long, 0.02, high - low), (0, s * (wide / 2 + 0.01), low + lift), white)
        m.box((long + 0.14, 0.06, 0.012), (0, s * (wide / 2 + 0.035), -0.012), white, 0.002)       # and a trim below the ceiling
        m.box((0.06, wide + 0.02, 0.012), (s * (long / 2 + 0.035), 0, -0.0118), white, 0.002)
    turn, c, s_ = -math.degrees(slope), math.cos(slope), math.sin(slope)
    span, middle = long / c + 0.02, (low + high) / 2 + lift

    def on(along, y, up, size, stuff, more=0.0):
        """In the plane of the roof: along the slope, across, above it."""
        m.box(size, (along * c - up * s_, y, middle + along * s_ + up * c - size[2] / 2), stuff, 0.002 if size[2] > 0.02 else 0, turn=(0, turn + more, 0))
    for s in (-1, 1):                             # a rim the glass lies on
        on(0, s * (wide / 2 + 0.035), 0.03, (span + 0.12, 0.05, 0.1), frame)
        on(s * (span / 2 + 0.03), 0, 0.03, (0.05, wide + 0.03, 0.099), frame)
    pane = glass("window glass", dirt=0.3)
    if v == 0:
        on(0, 0, 0.086, (span + 0.08, wide + 0.08, 0.008), pane)
        for s in (-1, 1):
            on(0, s * (wide / 2 + 0.03), 0.096, (span + 0.13, 0.04, 0.014), frame)
            on(s * (span / 2 + 0.035), 0, 0.096, (0.04, wide + 0.03, 0.0135), frame)
    elif v == 1:                                  # a cap of milky plastic
        milk = glass("roof cap", (0.93, 0.95, 0.95), rough=0.35, dirt=0.25)
        on(0, 0, 0.13, (span + 0.02, wide + 0.02, 0.006), milk)
        for s in (-1, 1):
            on(0, s * (wide / 2 + 0.03), 0.105, (span + 0.1, 0.006, 0.055), milk)
            on(s * (span / 2 + 0.03), 0, 0.105, (0.006, wide + 0.05, 0.055), milk)
    elif v == 2:                                  # wired glass between bars
        on(0, 0, 0.086, (span + 0.08, wide + 0.08, 0.008), glass("window glass", dirt=0.6))
        many = max(2, round(wide / 0.24))
        for k in range(many + 1):
            on(0, (k / many - 0.5) * wide, 0.1, (span + 0.1, 0.022, 0.024), frame)
    else:                                         # one that opens: it turns about its upper edge
        lean_ = 42 * much
        a = slope - math.radians(lean_)
        x, z = (span / 2) * c - 0.092 * s_, middle + (span / 2) * s_ + 0.092 * c
        for y, size, stuff in ((0, (span, wide, 0.008), pane), *((s * (wide / 2 + 0.01), (span + 0.08, 0.05, 0.035), frame) for s in (-1, 1))):
            m.box(size, (x - math.cos(a) * span / 2, y, z - math.sin(a) * span / 2 - size[2] / 2), stuff, 0, turn=(0, -math.degrees(a), 0))
        for along in (0.0, span):
            m.box((0.05, wide - 0.02, 0.034), (x - math.cos(a) * along, 0, z - math.sin(a) * along - 0.017), frame, 0, turn=(0, -math.degrees(a), 0))
        if much > 0.05:                           # the stays that hold it up
            end = (x - math.cos(a) * span * 0.95, z - math.sin(a) * span * 0.95)
            foot = (-span / 2 * c * 0.9 - 0.05 * s_, middle - span / 2 * s_ * 0.9 + 0.06)
            reach = math.hypot(end[0] - foot[0], end[1] - foot[1])
            for s in (-1, 1):
                m.rod(0.007, reach, ((end[0] + foot[0]) / 2, s * (wide / 2 + 0.02), (end[1] + foot[1]) / 2), steel(), sides=10, turn=(0, math.degrees(math.atan2(end[0] - foot[0], end[1] - foot[1])), 0))


def tilted(m, shape, x, wide, y0, y1, lift, thick, material, extra=0.0, **more):
    """A board on the slope of a roof, its underside so far above that of the roof. extra: degrees its
    lower edge stands up more, as tiles do."""
    z0, z1 = roofs.rise(shape, y0), roofs.rise(shape, y1)
    turn, long = roofs.slant(y0, z0, y1, z1)
    a, out = math.radians(turn), lift + thick / 2
    m.box((wide, long, thick), (x, (y0 + y1) / 2 - math.sin(a) * out, (z0 + z1) / 2 + math.cos(a) * out - thick / 2), material, 0,
          turn=(turn - math.copysign(extra, turn) if extra else turn, 0, 0), **more)


@model("Roof", 7, "room")
def roof(m, v, shape=("lean", 0.15, -2, 2), parts=((-2, -2, 2, 2),), edges=(), over=0.3):
    """z = 0 is where the lowest wall meets it. shape: see roofs.py. parts: rectangles it covers.
    edges: as layouts.outline gives them. 0 and 1 are for flat ones, the others for slopes."""
    trim = paint("roof edge", ((0.12, 0.135, 0.15), (0.62, 0.61, 0.56), (0.12, 0.135, 0.15), (0.05, 0.11, 0.085), (0.62, 0.61, 0.56), (0.03, 0.032, 0.036), (0.27, 0.285, 0.29))[v],
                 0.45, 0.8, under=(0.32, 0.21, 0.12), under_metal=0)
    edge = 0.022
    if v < 2:
        top = (plain("roof felt", (0.045, 0.046, 0.05), 0.95, bump=1.0, grain=220), scan("dirty_concrete", 1.1, value=1.2, family="roof gravel"))[v]
        for a, b, c, d in parts:
            m.box((c - a, d - b, 0.15), ((a + c) / 2, (b + d) / 2, 0), top, 0, flow=True)
        for side, line, a, b, more_a, more_b in edges:
            way = 1 if side < 2 else -1
            a, b = a - edge * (not more_a) * (side % 2 == 0), b + edge * (not more_b) * (side % 2 == 0)
            for thick, low, high in ((edge, -0.015, 0.235), (0.07, 0.235, 0.25)):         # a rim, and the metal on top
                off = line + way * (edge - thick / 2)
                m.box((b - a, thick, high - low) if side % 2 == 0 else (thick, b - a, high - low), ((a + b) / 2, off, low) if side % 2 == 0 else (off, (a + b) / 2, low), trim, 0)
        return
    deck, clay = scan("wood_planks", 1.5, value=1.1, family="outer boards"), v == 4
    cover = (scan("corrugated_iron_02", 2.7, value=1.6, metal=0.6, family="outer sheet"), paint("seam roof", (0.12, 0.135, 0.15), 0.42, 0.4),
             scan("red_plaster_weathered", 2.0, family="roof clay"), scan("factory_brick", 2.6, saturation=0.08, value=0.7, family="roof slate"),
             scan("dirty_concrete", 1.6, value=0.6, family="roof felt"))[v - 2]
    middle, top = (shape[2] + shape[3]) / 2, 0.022 + (0.02, 0.012, 0.03, 0.03, 0.03)[v - 2]
    for a, b, c, d in parts:
        x, wide = (a + c) / 2, c - a
        for y0, y1 in roofs.halves(shape, b, d):
            tilted(m, shape, x, wide, y0, y1, 0, 0.022, deck)
            up = roofs.rise(shape, y1) > roofs.rise(shape, y0)
            if v in (2, 3):
                tilted(m, shape, x, wide, y0, y1, 0.022, top - 0.022, cover, flow=True)
            else:                                 # in rows, each over the one below
                step = 0.36 if clay else 0.27
                lines = [y0, *(shape[2] + k * step for k in range(math.floor((y0 - shape[2]) / step) + 1, math.ceil((y1 - shape[2]) / step)) if y0 + 0.03 < shape[2] + k * step < y1 - 0.03), y1]
                rows = len(lines) - 1             # their lines go on past a hole
                for n, (low, high) in enumerate(zip(lines, lines[1:])):
                    more = min(0.06, (high - low) / 4)
                    tilted(m, shape, x, wide, low - (0 if up or n == 0 else more), high + (more if up and n < rows - 1 else 0), 0.026, 0.014, cover, 2.6, flow=True)
            if v == 3:                            # standing seams
                for k in range(math.ceil((a + 0.02) / 0.46), math.floor((c - 0.02) / 0.46) + 1):
                    tilted(m, shape, k * 0.46, 0.022, y0, y1, top - 0.002, 0.034, cover)
            if clay:
                z0, z1 = roofs.rise(shape, y0), roofs.rise(shape, y1)
                turn, long = roofs.slant(y0, z0, y1, z1)
                r = math.radians(turn)
                for k in range(math.ceil((a + 0.05) / 0.23), math.floor((c - 0.05) / 0.23) + 1):
                    m.rod(0.062, long, (k * 0.23, (y0 + y1) / 2 - math.sin(r) * 0.034, (z0 + z1) / 2 + math.cos(r) * 0.034), cover, sides=12, bevel=0, turn=(turn - 90, 0, 0))
        if shape[0] == "gable" and b < middle < d:
            z = roofs.rise(shape, middle)
            for y0, y1 in ((middle - 0.15, middle), (middle, middle + 0.15)):
                tilted(m, shape, x, wide + 0.03, y0, y1, top + (0.05 if clay else 0.036 if v == 3 else 0.012), 0.012, cover if clay else trim)
            m.rod(0.075 if clay else 0.03, wide + 0.03, (x, middle, z + top + (0.07 if clay else 0.045)), cover if clay else trim, "x", sides=16, bevel=0)
    for side, line, a, b, more_a, more_b in edges:
        way = 1 if side < 2 else -1
        if side % 2 == 0:                         # along the slope's foot, or its top
            z = roofs.rise(shape, line)
            a, b = a - edge * (not more_a), b + edge * (not more_b)
            m.box((b - a, edge, 0.17), ((a + b) / 2, line + way * edge / 2, z - 0.1), trim, 0)
            if v != 3:                            # the ends of the rafters
                inner = line - way * over
                for k in range(math.ceil((a + 0.1) / 0.6), math.floor((b - 0.1) / 0.6) + 1):
                    tilted(m, shape, k * 0.6, 0.045, *sorted((inner, line)), -0.085, 0.085, deck)
        else:
            for y0, y1 in roofs.halves(shape, a, b):
                tilted(m, shape, line + way * edge / 2, edge, y0, y1, -0.09, 0.16 + (0.05 if clay else 0.0), trim)


@model("Gutter", 3, "room")
def gutter(m, v, runs=((-1, 1, -2, -1, 0.0),), pipes=((0.8, -2, -1, 0.0, -1.7),), ground=-2.8):
    """In the same place as the roof. runs: (from, to, y of the roof's edge, way it faces, height there).
    pipes: (x, y of the edge, way, height there, y of the wall)."""
    stuff = (plain("gutter plastic", (0.62, 0.61, 0.57), 0.4), plain("zinc", (0.4, 0.42, 0.43), 0.5, 1.0), paint("gutter paint", (0.03, 0.032, 0.036), 0.42, 0.6))[v]
    for a, b, y, way, z in runs:
        y, long, x = y + way * 0.022, b - a, (a + b) / 2
        m.box((long, 0.075, 0.005), (x, y + way * 0.055, z - 0.055), stuff, 0)
        m.box((long, 0.005, 0.075), (x, y + way * 0.007, z - 0.053), stuff, 0, turn=(way * 12, 0, 0))
        m.box((long, 0.005, 0.075), (x, y + way * 0.103, z - 0.053), stuff, 0, turn=(-way * 12, 0, 0))
        m.box((long, 0.014, 0.012), (x, y + way * 0.111, z + 0.014), stuff, 0)
        for end in (a, b):
            m.box((0.005, 0.108, 0.076), (end, y + way * 0.055, z - 0.055), stuff, 0)
    r = 0.036

    def leg(x, y0, z0, y1, z1, radius=r):
        length = math.hypot(y1 - y0, z1 - z0)
        m.rod(radius, length, (x, (y0 + y1) / 2, (z0 + z1) / 2), stuff, sides=16, bevel=0, turn=(math.degrees(math.atan2(-(y1 - y0), z1 - z0)), 0, 0))
    for x, y, way, z, wall in pipes:
        out, near = y + way * 0.077, wall + way * 0.055
        if runs:
            high = z - 0.05
        else:                                     # from a flat roof: a box that catches the water
            high, out = z - 0.2, near
            m.box((0.24, 0.2, 0.2), (x, wall + way * 0.1, z - 0.24), stuff, 0)
            m.box((0.27, 0.23, 0.02), (x, wall + way * 0.115, z - 0.045), stuff, 0)
        bend = high - 0.1 - abs(out - near) * 0.6
        leg(x, out, high - 0.09, out, high + 0.01)
        if abs(out - near) > 0.02:
            leg(x, out, high - 0.08, near, bend - 0.02)
        m.rod(r, bend - ground - 0.16, (x, near, ground + 0.16), stuff, sides=16, bevel=0)
        leg(x, near, ground + 0.18, near + way * 0.1, ground + 0.06)
        for k in range(3):                        # what holds it
            m.box((0.1, 0.075, 0.026), (x, wall + way * 0.036, ground + 0.4 + k * (bend - ground - 0.6) / 2), stuff, 0)
            m.rod(r + 0.006, 0.06, (x, near, ground + 0.44 + k * (bend - ground - 0.6) / 2), stuff, sides=16, bevel=0)


@model("Chimney", 4, "room")
def chimney(m, v, down=0.3, up=0.9):
    """z = 0 is the roof beside it. down: how far it goes in."""
    if v in (0, 2):
        w, d = (0.62, 0.46) if v == 0 else (0.5, 0.5)
        m.box((w, d, down + up), (0, 0, -down), scan("red_brick_03", 1.0, family="facade") if v == 0 else scan("painted_plaster_wall", 2.0, value=1.5, saturation=0.5, family="facade"), 0, flow=True)
        m.box((w + 0.07, d + 0.07, 0.05), (0, 0, up - 0.14), concrete(0.8), 0)
        m.box((w + 0.12, d + 0.12, 0.07), (0, 0, up), concrete(0.8), 0)
        m.box((w + 0.05, d + 0.05, 0.1), (0, 0, 0.0), plain("lead", (0.17, 0.175, 0.185), 0.6, 0.8), 0)
        for x in (-0.14, 0.14) if v == 0 else (0,):
            clay = scan("red_plaster_weathered", 2.0, family="roof clay")
            m.rod(0.095, 0.26, (x, 0, up + 0.07), clay, sides=20, bevel=0)
            m.rod(0.11, 0.035, (x, 0, up + 0.3), clay, sides=20, bevel=0)
            m.rod(0.075, 0.004, (x, 0, up + 0.334), plain("dark hole", (0.008, 0.008, 0.008), 0.9), sides=20, bevel=0)
    else:
        r = 0.09 if v == 1 else 0.065
        pipe = steel() if v == 1 else paint("flue", (0.03, 0.032, 0.036), 0.5, 0.8)
        m.rod(r, down + up, (0, 0, -down), pipe, sides=24, bevel=0)
        m.rod(r + 0.03, 0.05, (0, 0, -0.01), plain("lead", (0.17, 0.175, 0.185), 0.6, 0.8), sides=24, bevel=0)
        for z in (up * 0.35, up * 0.75):
            m.rod(r + 0.006, 0.03, (0, 0, z), pipe, sides=24, bevel=0)
        for x, y in ((r - 0.01, 0), (-r + 0.01, 0), (0, r - 0.01), (0, -r + 0.01)):
            m.box((0.012, 0.012, 0.1), (x, y, up - 0.01), pipe, 0)
        m.rod(r + 0.05, 0.05, (0, 0, up + 0.08), pipe, top=0.03, sides=24, bevel=0)


@model("Shutters", 3, "wall")
def shutters(m, v, width=1.2, height=1.1):
    """Open ones, on both sides of a window. In front of the wall, z = 0 the bottom of the window."""
    leaf = width / 2
    colour = paint("shutter wood", ((0.05, 0.11, 0.085), (0.12, 0.2, 0.3), (0.36, 0.028, 0.02))[v], 0.45, 0.7, under=(0.32, 0.21, 0.12), under_metal=0)
    for s in (-1, 1):
        x = s * (width / 2 + 0.07 + leaf / 2)
        if v == 0:                                # planks
            many = max(2, round(leaf / 0.11))
            for k in range(many):
                m.box((leaf / many - 0.004, 0.018, height), (x + (k + 0.5) * leaf / many - leaf / 2, -0.03, 0), colour, 0.002)
            for z in (0.12, height - 0.2):
                m.box((leaf - 0.02, 0.018, 0.08), (x, -0.012, z), colour, 0.002)
                m.box((leaf - 0.04, 0.004, 0.028), (x, -0.041, z + 0.026), dark_steel(), 0)
        else:
            for t in (-1, 1):
                m.box((0.05, 0.028, height), (x + t * (leaf - 0.05) / 2, -0.026, 0), colour, 0.002)
            for z in (0, height / 2 - 0.03, height - 0.06):
                m.box((leaf - 0.09, 0.027, 0.06), (x, -0.026, z), colour, 0.002)
            if v == 1:                            # slats
                many = round((height - 0.12) / 0.055)
                for k in range(many):
                    m.box((leaf - 0.095, 0.007, 0.05), (x, -0.024, 0.06 + k * (height - 0.12) / many), colour, 0, turn=(-28, 0, 0))
            else:
                m.box((leaf - 0.09, 0.012, height - 0.1), (x, -0.024, 0.05), colour, 0)
                for z, tall in ((0.09, height / 2 - 0.15), (height / 2 + 0.06, height / 2 - 0.15)):
                    m.box((leaf - 0.16, 0.022, tall), (x, -0.026, z), colour, 0.003)
        for z in (0.14, height - 0.18):           # hinges
            m.box((0.07, 0.01, 0.03), (x - s * (leaf / 2 + 0.03), -0.01, z), dark_steel(), 0)


@model("Roll-up door", 4, "wall")
def roll_up_door(m, v, part=None):
    """Fills a hole of ROLLUP size. part 0: its frame; 1 and up: its curtain, as far up as LIFTS says."""
    w, h = ROLLUP
    iron = paint("roll-up frame", (0.27, 0.285, 0.29), 0.45, 0.8)
    if part in (None, 0):
        for s in (-1, 1):
            m.box((0.09, 0.09, h + 0.02), (s * (w / 2 + 0.02), 0.02, 0), iron, 0.002)
        if v == 2:                                # rails along the ceiling, with what they hang from
            for s in (-1, 1):
                m.box((0.035, 1.95, 0.05), (s * (w / 2 - 0.02), -0.995, h + 0.07), steel(), 0.001)
                m.box((0.04, 0.04, 0.2), (s * (w / 2 - 0.02), -1.9, h + 0.12), steel(), 0.001)
            m.rod(0.018, w, (0, -0.06, h + 0.2), steel(), "x")
            for x in (-0.6, 0.6):
                m.rod(0.045, 0.5, (x, -0.06, h + 0.2), dark_steel(), "x", sides=20)
        else:
            m.box((w + 0.16, 0.3, 0.3), (0, -0.115, h - 0.002), iron, 0.004)
            m.tube([(w / 2 - 0.08, -0.29, h + 0.05), (w / 2 - 0.08, -0.3, h - 0.5), (w / 2 - 0.08, -0.29, 0.95)], 0.004, steel(), 6)
        if part == 0:
            return
    lift = LIFTS[(part or 1) - 1] * h
    low = max(lift, 0.004)
    if v == 2:                                    # panels, one after the other round the bend and along the ceiling
        colour, tall = paint("panel door", (0.62, 0.61, 0.56), 0.42, 0.5), h / 4
        for k in range(4):
            a, b = k * tall + lift, (k + 1) * tall + lift
            if b <= h + 0.09:                     # still upright
                m.panel(w - 0.03, tall - 0.004, 0.04, colour, [(x - 0.2, 0.14, 0.4, 0.26) for x in (-0.9, -0.3, 0.3, 0.9)] if k == 2 else (), at=(0, 0.06, a + 0.002))
                if k == 2:
                    for x in (-0.9, -0.3, 0.3, 0.9):
                        m.box((0.4, 0.006, 0.26), (x, 0.06, a + 0.142), glass("window glass", dirt=0.35), 0)
                else:
                    m.box((w - 0.2, 0.046, 0.2), (0, 0.06, a + tall / 2 - 0.1), colour, 0.003)
            else:
                y = 0.0 - max(a - h, 0.0)
                m.box((w - 0.06, tall - 0.004, 0.04), (0, y - tall / 2, h + 0.1), colour, 0.003)
    else:
        slat = (scan("corrugated_iron_02", 2.7, value=1.7, metal=0.6, family="sheet metal"), paint("shutter paint", (0.055, 0.12, 0.17), 0.42, 0.9),
                None, scan("rusty_metal_04", 2.0, metal=0.4, family="sheet metal"))[v]
        z = low + 0.07
        while z < h - 0.01:
            m.box((w - 0.03, 0.022, 0.092), (0, 0.062, z), slat, 0.007)
            z += 0.095
        m.box((w - 0.03, 0.045, 0.07), (0, 0.06, low), steel(), 0.003)
        m.box((w - 0.03, 0.03, 0.012), (0, 0.06, low - 0.004), black_plastic(), 0.002)
        for x in (-0.35, 0.35):
            m.tube([(x - 0.06, 0.08, low + 0.035), (x - 0.055, 0.115, low + 0.035), (x + 0.055, 0.115, low + 0.035), (x + 0.06, 0.08, low + 0.035)], 0.006, dark_steel(), 10, 4)
