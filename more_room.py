"""More shapes for the room: walls to outside views."""

import math

from kit import (black_plastic, dark_steel, glass, model, oak, old_wood, paint, pine, plain, scan, steel, white_plastic)
from openings import LIFTS
from room import DOOR, WINDOWS, lay, view, wall_surface


def clip(holes, low, high):
    """The parts of the holes between two heights, measured from the lower one."""
    return [(x, max(z, low) - low, w, min(z + h, high) - max(z, low)) for x, z, w, h in holes if z < high and z + h > low]


def band(m, low, high, out, material, width, holes, y=0.0):
    """A strip of wall covering, standing out from the wall."""
    m.panel(width, high - low, out, material, clip(holes, low, high), at=(0, y - out / 2, low))


def upright(m, x, wide, out, material, height, holes, y=0.0):
    """A post up the wall, broken where a door or window is in the way."""
    low = 0.0
    for z0, z1 in sorted((z, z + h) for hx, z, w, h in holes if hx < x + wide / 2 and hx + w > x - wide / 2) + [(height, height)]:
        if z0 - low > 0.02:
            m.box((wide, out, z0 - low), (x, y - out / 2, low), material, 0.003)
        low = max(low, z1)


@model("Walls", 8, "room")
def more_walls(m, v, width=3.0, height=2.8, holes=()):
    base = {0: 1, 1: 1, 2: 0, 3: 2, 4: 2, 5: 3, 6: 1, 7: 1}[v]
    tiles = scan("long_white_tiles", 1.3, family="tiles")
    m.panel(width, height, 0.12, tiles if v == 6 else wall_surface(base), holes, at=(0, 0.06, 0))
    if v == 0:                                   # boarded up to the waist
        board = paint("wainscot", (0.13, 0.2, 0.12), 0.45, 0.4, under=(0.32, 0.21, 0.12), under_metal=0)
        band(m, 0.1, 1.0, 0.012, board, width, holes)
        for k in range(int(width / 0.1)):
            upright(m, -width / 2 + 0.05 + k * 0.1, 0.09, 0.016, board, 1.0, holes)
        band(m, 1.0, 1.05, 0.035, board, width, holes)
        band(m, 0.0, 0.12, 0.026, board, width, holes)
    elif v == 1:                                 # tiled to shoulder height
        band(m, 0.0, 1.5, 0.01, scan("long_white_tiles", 1.3, family="wall"), width, holes)
        band(m, 1.5, 1.54, 0.016, plain("tile trim", (0.02, 0.1, 0.12), 0.2, coat=0.5), width, holes)
    elif v == 2:                                 # brick piers and a ledge
        for x in (-width / 2 + 0.17, 0.0, width / 2 - 0.17):
            if not any(hx < x + 0.17 and hx + w > x - 0.17 for hx, _, w, _ in holes):
                m.box((0.34, 0.1, height), (x, -0.05, 0), wall_surface(0), 0.004, flow=True)
        band(m, 0.0, 0.22, 0.05, wall_surface(0), width, holes)
    elif v == 3:                                 # bare studs and sheet
        band(m, 0.0, height, 0.012, scan("plywood", 0.9, value=1.5), width, holes)
        for k in range(int(width / 0.45) + 1):
            upright(m, -width / 2 + 0.024 + k * (width - 0.048) / int(width / 0.45), 0.045, 0.09, pine(), height, holes, -0.012)
        for low in (0.0, height / 2, height - 0.045):
            band(m, low, low + 0.045, 0.088, pine(), width, holes, -0.012)
    elif v == 4:                                 # two-tone paint with a line
        band(m, 0.0, 1.2, 0.002, scan("painted_plaster_wall", 2.0, tint=(0.2, 0.34, 0.33), value=1.2, family="wall"), width, holes)
        band(m, 1.2, 1.225, 0.003, plain("paint line", (0.02, 0.02, 0.022), 0.5), width, holes)
        band(m, 0.0, 0.1, 0.018, paint("skirting", (0.05, 0.052, 0.056), 0.4, 0.6), width, holes)
    elif v == 6:                                 # tiled all the way up
        band(m, 0.0, 0.08, 0.012, plain("tile trim", (0.02, 0.1, 0.12), 0.2, coat=0.5), width, holes)
    elif v == 7:                                 # tiled up to the hand basin
        band(m, 0.0, 1.25, 0.01, tiles, width, holes)
        band(m, 1.25, 1.28, 0.015, plain("tile trim", (0.02, 0.1, 0.12), 0.2, coat=0.5), width, holes)
    else:                                        # iron sheet on steel rails
        band(m, 0.0, height, 0.02, scan("corrugated_iron_02", 2.7, value=1.6, metal=0.6, family="wall"), width, holes)
        rail = paint("girt", (0.23, 0.045, 0.03), 0.5, 0.9)
        for low in (0.1, 1.0, 1.95, height - 0.12):
            band(m, low, low + 0.08, 0.05, rail, width, holes, -0.02)


@model("Floor", 6, "room")
def more_floor(m, v, width=3.0, depth=3.0, gaps=()):
    if v == 0:                                   # real boards with gaps
        lay(m, (width, depth, 0.03), (0, 0, -0.055), plain("under floor", (0.012, 0.01, 0.009), 0.95), 0, gaps)
        rows = int(depth / 0.14)
        for k in range(rows):
            y = -depth / 2 + (k + 0.5) * depth / rows
            joint = m.rng.uniform(-0.35, 0.35) * width
            for a, b in ((-width / 2, joint - 0.0015), (joint + 0.0015, width / 2)):
                lay(m, (b - a, depth / rows - 0.003, 0.025), ((a + b) / 2, y, -0.025), pine(), 0.0012, gaps, along=0)
        return
    base = scan("square_tiles_03", 2.0, value=1.5, saturation=0.5, family="tiles") if v == 5 else (None, scan("concrete_floor_worn_001", 3.0, family="floor"), scan("dirty_concrete", 3.0, family="floor"),
            scan("interior_tiles", 1.9, family="floor"), scan("metal_plate", 0.5, saturation=0.25, value=1.3, metal=0.8, family="floor"))[v]
    lay(m, (width, depth, 0.05), (0, 0, -0.05), base, 0, gaps, flow=True)
    if v == 1:                                   # painted walkway
        line = paint("floor line", (0.62, 0.42, 0.02), 0.5, 1.2, under=(0.2, 0.2, 0.2), under_metal=0)
        for y in (-0.45, 0.45):
            m.box((width, 0.075, 0.0008), (0, y, 0), line, 0)
    elif v == 2:                                 # cut joints and a drain
        dark = plain("dark hole", (0.008, 0.008, 0.008), 0.9)
        for k in range(1, int(width / 1.5) + 1):
            m.box((0.008, depth, 0.0006), (-width / 2 + k * 1.5, 0, 0), dark, 0)
        for k in range(1, int(depth / 1.5) + 1):
            m.box((width, 0.008, 0.0006), (0, -depth / 2 + k * 1.5, 0), dark, 0)
        m.box((0.24, 0.24, 0.0008), (0.3, 0.3, 0), dark, 0)
        for k in range(9):
            m.box((0.011, 0.24, 0.004), (0.3 + (k - 4) * 0.028, 0.3, 0), dark_steel(), 0.0005)
    elif v == 4:                                 # plate edges and bolts
        for x in [-width / 2 + k * 1.0 for k in range(1, int(width))]:
            m.box((0.006, depth, 0.0008), (x, 0, 0), plain("dark hole", (0.008, 0.008, 0.008), 0.9), 0)
            for k in range(int(depth / 0.5)):
                for s in (-1, 1):
                    m.rod(0.011, 0.004, (x + s * 0.04, -depth / 2 + 0.25 + k * 0.5, 0), steel(), sides=6)


@model("Ceiling", 4, "room")
def more_ceiling(m, v, width=3.0, depth=3.0, gaps=()):
    if v == 0:                                   # office tiles in a grid
        lay(m, (width, depth, 0.03), (0, 0, 0.004), plain("ceiling tile", (0.62, 0.61, 0.57), 0.95, bump=1.4, grain=160), 0, gaps)
        white = white_plastic()
        for k in range(int(width / 0.6) + 1):
            lay(m, (0.024, depth, 0.008), (-width / 2 + k * 0.6, 0, -0.002), white, 0.0005, gaps)
        for k in range(int(depth / 0.6) + 1):
            lay(m, (width, 0.024, 0.0078), (0, -depth / 2 + k * 0.6, -0.002), white, 0.0005, gaps)
    elif v == 1:                                 # open joists under the boards above
        lay(m, (width, depth, 0.025), (0, 0, 0.0), scan("weathered_planks", 1.6, value=1.3, family="ceiling"), 0, gaps, flow=True)
        for k in range(int(width / 0.42) + 1):
            lay(m, (0.048, depth, 0.17), (-width / 2 + 0.03 + k * (width - 0.06) / int(width / 0.42), 0, -0.17), pine(), 0.003, gaps)
    elif v == 2:                                 # steel deck on purlins
        sheet = scan("corrugated_iron_02", 2.7, value=1.6, metal=0.6, family="ceiling")
        for k in range(int(depth / 0.2)):
            y = -depth / 2 + 0.1 + k * 0.2
            lay(m, (width, 0.11, 0.004), (0, y, 0.0), sheet, 0.001, gaps)
            lay(m, (width, 0.1, 0.004), (0, y + 0.1, 0.045), sheet, 0.001, gaps)
            for s in (-1, 1):
                lay(m, (width, 0.047, 0.003), (0, y + s * 0.053, 0.0225), sheet, 0, gaps, turn=(s * 80, 0, 0))
        for x in (-width / 2 + 0.3, 0, width / 2 - 0.3):
            for z, wide in ((-0.012, 0.07), (-0.14, 0.07)):
                lay(m, (wide, depth, 0.008), (x, 0, z), paint("purlin", (0.27, 0.285, 0.29), 0.45, 0.7), 0.001, gaps)
            lay(m, (0.006, depth, 0.12), (x, 0, -0.132), paint("purlin", (0.27, 0.285, 0.29), 0.45, 0.7), 0, gaps)
    else:                                        # narrow painted boards
        board = paint("ceiling board", (0.62, 0.61, 0.56), 0.45, 0.4, under=(0.32, 0.21, 0.12), under_metal=0)
        for k in range(int(depth / 0.09)):
            lay(m, (width, 0.087, 0.018), (0, -depth / 2 + 0.045 + k * 0.09, 0), board, 0.004, gaps)


@model("Beam", 4, "ceiling")
def more_beams(m, v, length=3.0):
    if v == 0:                                   # open steel truss
        iron = paint("truss grey", (0.27, 0.285, 0.29), 0.45, 0.8)
        for z in (-0.03, -0.33):
            for y in (-0.024, 0.024):
                m.box((length, 0.035, 0.005), (0, y, z), iron, 0.001)
                m.box((length, 0.005, 0.035), (0, y * 0.32, z - (0.034 if z > -0.1 else 0) + (0.004 if z < -0.1 else 0)), iron, 0.001)
        bays = int(length / 0.3)
        zig = [(-length / 2 + 0.03 + k * (length - 0.06) / bays, 0, -0.05 if k % 2 == 0 else -0.31) for k in range(bays + 1)]
        m.tube(zig, 0.0085, iron, 8, smooth=False)
    elif v == 1:                                 # concrete, chamfered
        m.box((length, 0.24, 0.3), (0, 0, -0.3), scan("concrete_wall_008", 2.7, saturation=0.3), 0.022)
    elif v == 2:                                 # a round log
        bark = old_wood()
        points = [(-length / 2 + k * length / 10, 0.012 * math.sin(k * 1.3), -0.115 + 0.008 * math.sin(k * 2.1)) for k in range(11)]
        m.tube(points, 0.1, bark, 24, 4)
    else:                                        # layered timber, with a hanger at each end
        wood = pine()
        for k in range(6):
            m.box((length, 0.115, 0.0385), (0, 0, -0.0395 * (k + 1)), wood, 0.0015, along=0)
        for x in (-1, 1):
            for y in (-1, 1):
                m.box((0.09, 0.004, 0.2), (x * (length / 2 - 0.05), y * 0.0595, -0.21), steel(), 0.001)
            m.box((0.09, 0.12, 0.004), (x * (length / 2 - 0.05), 0, -0.242), steel(), 0.001)


def door_frame(m, trim, part=None):
    w, h = DOOR
    if part in (None, 0):
        for side in (-1, 1):
            m.box((0.07, 0.17, h + 0.07), (side * (w / 2 + 0.005), 0.055, 0), trim, 0.004)
        m.box((w + 0.08, 0.17, 0.072), (0, 0.055, h - 0.002), trim, 0.004)   # just below the bricks, or both would show
    return w - 0.075, h - 0.012


def handle(m, x, y, metal=None):
    metal = metal or steel()
    m.rod(0.026, 0.008, (x, y - 0.004, 1.03), metal, "y")
    m.rod(0.009, 0.05, (x, y - 0.025, 1.03), metal, "y")
    m.lathe([(0, 0), (0.014, 0.002), (0.025, 0.014), (0.026, 0.024), (0.018, 0.034), (0.01, 0.036)][::-1], (x, y - 0.03, 1.03), metal, 28, (-90, 0, 0))


def knob(m, x, y):
    """On the outside. y: the face it is on."""
    m.rod(0.026, 0.008, (x, y + 0.004, 1.03), steel(), "y")
    m.rod(0.01, 0.04, (x, y + 0.024, 1.03), steel(), "y")
    m.box((0.12, 0.016, 0.02), (x - 0.045, y + 0.044, 1.02), steel(), 0.004)


@model("Door", 5, "wall")
def more_doors(m, v, part=None):
    """part: None for all of it, 0 for what stays in the wall, 1 and up for what moves: see openings.py."""
    leaf_too = part != 0
    wood_under = dict(under=(0.32, 0.21, 0.12), under_metal=0)
    front = 0.03
    if v == 0:                                   # glass in the top half
        colour = paint("door green", (0.05, 0.11, 0.085), 0.4, 0.5, **wood_under)
        lw, lh = door_frame(m, paint("trim cream", (0.5, 0.46, 0.35), 0.45, 0.4, **wood_under), part)
        if not leaf_too:
            return
        m.panel(lw, lh, 0.04, colour, [(-lw / 2 + 0.11, 0.98, lw / 2 - 0.13, 0.9), (0.02, 0.98, lw / 2 - 0.13, 0.9)], at=(0, front + 0.012, 0.008))
        m.box((lw - 0.2, 0.005, 0.92), (0, front + 0.012, 0.98), glass("window glass", dirt=0.35), 0)
        for z, tall in ((0.16, 0.66),):
            m.box((lw - 0.22, 0.012, tall), (0, front - 0.009, z), colour, 0.006)
        handle(m, lw / 2 - 0.055, front - 0.008, plain("brass", (0.62, 0.42, 0.16), 0.3, 1.0))
        knob(m, lw / 2 - 0.055, front + 0.032)
    elif v == 1:                                 # plain veneer, flush
        lw, lh = door_frame(m, pine(), part)
        if not leaf_too:
            return
        knob(m, lw / 2 - 0.055, front + 0.032)
        m.box((lw, 0.04, lh), (0, front + 0.012, 0.008), scan("rosewood_veneer1", 1.6, value=1.1, turn=True), 0.002)
        handle(m, lw / 2 - 0.055, front - 0.008)
        m.box((lw - 0.08, 0.002, 0.16), (0, front - 0.009, 0.05), steel(), 0.0005)
        m.card(0.16, 0.05, (0, front - 0.0085, 1.55), plain("sign", (0.04, 0.05, 0.06), 0.35))
    elif v == 2:                                 # sliding barn door on its rail
        wood, iron = old_wood(), dark_steel()
        w, h = DOOR
        door_frame(m, pine(), part)
        width, tall, y = w + 0.12, h + 0.03, -0.075
        if part in (None, 0):
            m.box((width * 1.9, 0.008, 0.045), (-width * 0.42, y, tall + 0.09), iron, 0.001)
            for x in (-width * 1.3, -width * 0.45, width * 0.45):
                m.rod(0.012, -y, (x, y / 2, tall + 0.11), iron, "y")
        if not leaf_too:
            return
        for k in range(7):
            m.box((width / 7 - 0.003, 0.026, tall), ((k + 0.5) * width / 7 - width / 2, y, 0.012), wood, 0.003)
        for z in (0.03, tall / 2 - 0.06, tall - 0.12):
            m.box((width, 0.022, 0.12), (0, y - 0.024, z), wood, 0.003)
        for s in (-1, 1):
            m.box((0.12, 0.022, tall - 0.02), (s * (width / 2 - 0.06), y - 0.0235, 0.02), wood, 0.003)
        for x in (-width / 2 + 0.16, width / 2 - 0.16):
            m.rod(0.045, 0.016, (x, y - 0.012, tall + 0.155), iron, "y", bevel=0.003)
            m.box((0.036, 0.006, 0.3), (x, y - 0.04, tall - 0.14), iron, 0.001)
            m.rod(0.01, 0.05, (x, y - 0.026, tall + 0.155), iron, "y")
        m.tube([(width / 2 - 0.09, y - 0.035, 0.92), (width / 2 - 0.09, y - 0.08, 0.95), (width / 2 - 0.09, y - 0.08, 1.12), (width / 2 - 0.09, y - 0.035, 1.15)], 0.009, iron)
    elif v == 3:                                 # roller shutter
        w, h = DOOR
        slat = scan("corrugated_iron_02", 2.7, value=1.5, metal=0.6, family="sheet metal")
        if part in (None, 0):
            for s in (-1, 1):
                m.box((0.065, 0.07, h), (s * (w / 2 + 0.01), 0.02, 0), dark_steel(), 0.002)
            m.box((w + 0.1, 0.2, 0.202), (0, -0.045, h - 0.002), paint("shutter box", (0.27, 0.285, 0.29), 0.45, 0.7), 0.004)
        if not leaf_too:
            return
        low = LIFTS[(part or 1) - 1] * h          # rolled up this far
        z = low + 0.05
        while z < h + 0.02:
            m.rod(0.041, w - 0.03, (0, 0.05, z), slat, "x", sides=10, bevel=0)
            z += 0.08
        m.box((w - 0.02, 0.035, 0.06), (0, 0.012, low), steel(), 0.003)
        for x in (-0.18, 0.18):
            m.tube([(x - 0.05, -0.005, low + 0.03), (x - 0.045, -0.04, low + 0.03), (x + 0.045, -0.04, low + 0.03), (x + 0.05, -0.005, low + 0.03)], 0.006, dark_steel(), 10, 4)
    else:                                        # split stable door, the top standing open
        colour = paint("stable red", (0.36, 0.028, 0.02), 0.5, 1.0, **wood_under)
        lw, lh = door_frame(m, paint("trim cream", (0.5, 0.46, 0.35), 0.45, 0.4, **wood_under), part)
        iron = dark_steel()

        def leaf(tall, low, angle):
            a = math.radians(angle)
            for k in range(6):
                d = (k + 0.5) * lw / 6
                m.box((lw / 6 - 0.003, 0.03, tall), (-lw / 2 + d * math.cos(a), front + 0.01 - d * math.sin(a), low), colour, 0.003, turn=(0, 0, -angle))
            for z in (low + 0.08, low + tall - 0.18):
                d = lw / 2
                m.box((lw - 0.04, 0.02, 0.1), (-lw / 2 + d * math.cos(a) - 0.024 * math.sin(a), front + 0.01 - d * math.sin(a) - 0.024 * math.cos(a), z), colour, 0.003, turn=(0, 0, -angle))
                d = 0.17
                m.box((0.34, 0.005, 0.034), (-lw / 2 + d * math.cos(a) - 0.036 * math.sin(a), front + 0.01 - d * math.sin(a) - 0.036 * math.cos(a), z + 0.033), iron, 0.001, turn=(0, 0, -angle))
        if part in (None, 1):
            leaf(1.05, 0.01, 0)
            m.box((lw, 0.07, 0.022), (0, front, 1.06), colour, 0.004)
            m.rod(0.008, 0.14, (lw / 2 - 0.1, front - 0.03, 0.92), iron, "x")
        if part in (None, 2):
            leaf(lh - 1.092, 1.087, 0 if part else 68)


@model("Window", 6, "wall")
def more_windows(m, v, part=None):
    """part: as for doors."""
    w, h = WINDOWS[3 + v]
    wood = dict(under=(0.32, 0.21, 0.12), under_metal=0)
    pane = glass("window glass", dirt=0.35)
    if v == 3:                                   # glass blocks
        block = glass("glass block", (0.88, 0.96, 0.94), rough=0.12)
        size = 0.19
        for i in range(int(w / 0.2)):
            for j in range(int(h / 0.2)):
                x, z = -w / 2 + 0.1 + i * 0.2, 0.005 + j * 0.2
                m.box((size, 0.08, size), (x, 0.06, z), block, 0.012)
        mortar = scan("concrete_wall_008", 2.7, saturation=0.2)
        for i in range(int(w / 0.2) + 1):
            m.box((0.012, 0.07, h), (min(max(-w / 2 + i * 0.2, -w / 2 + 0.006), w / 2 - 0.006), 0.06, 0), mortar, 0)
        for j in range(int(h / 0.2) + 1):
            m.box((w, 0.07, 0.012), (0, 0.06, min(max(j * 0.2 - 0.006, 0), h - 0.012)), mortar, 0)
        return
    frame = (paint("sash white", (0.66, 0.65, 0.6), 0.4, 0.6, **wood), plain("window aluminium", (0.42, 0.43, 0.44), 0.4, 0.9),
             paint("factory green", (0.09, 0.24, 0.22), 0.45, 1.0), None, plain("window aluminium", (0.42, 0.43, 0.44), 0.4, 0.9),
             paint("sash white", (0.66, 0.65, 0.6), 0.4, 0.6, **wood))[v]
    bar, deep = (0.05, 0.045, 0.035, 0, 0.035, 0.035)[v], (0.09, 0.09, 0.045, 0, 0.08, 0.07)[v]
    if part in (None, 0):
        for side in (-1, 1):
            m.box((bar, deep, h), (side * (w - bar) / 2, 0.06, 0), frame, 0.003)
        for z in (0, h - bar):
            m.box((w, deep, bar), (0, 0.06, z), frame, 0.003)
    if v == 0:                                   # sliding sash
        for n, (z, y) in enumerate(((h / 2 - 0.02, 0.078), (0.05, 0.045))):
            if part not in (None, n):
                continue
            low, tall, wide = z, h / 2 - 0.03, w - 2 * bar
            for s in (-1, 1):
                m.box((0.04, 0.03, tall), (s * (wide - 0.04) / 2, y, low), frame, 0.002)
            for dz in (0, tall - 0.04):
                m.box((wide, 0.03, 0.04), (0, y, low + dz), frame, 0.002)
            for k in (-1, 0, 1):
                m.box((0.018, 0.024, tall), (k * wide / 4, y, low), frame, 0.002)
            m.box((wide, 0.024, 0.018), (0, y, low + tall / 2), frame, 0.002)
            m.box((wide - 0.04, 0.004, tall - 0.04), (0, y, low + 0.02), pane, 0)
        for x in (-0.2, 0.2) if part != 0 else ():
            m.box((0.05, 0.018, 0.012), (x, 0.022, 0.06), plain("brass", (0.62, 0.42, 0.16), 0.3, 1.0), 0.003)
    elif v == 1:                                 # wide aluminium slider
        for n, (x, y) in enumerate(((-w / 4 + 0.02, 0.078), (w / 4 - 0.02, 0.045))):
            if part not in (None, n):
                continue
            wide = w / 2
            for s in (-1, 1):
                m.box((0.04, 0.026, h - 2 * bar), (x + s * (wide - 0.04) / 2, y, bar), frame, 0.002)
            for z in (bar, h - bar - 0.04):
                m.box((wide, 0.026, 0.04), (x, y, z), frame, 0.002)
            m.box((wide - 0.05, 0.005, h - 2 * bar - 0.05), (x, y, bar + 0.025), pane, 0)
        if part != 0:
            m.box((0.018, 0.016, 0.1), (0.055, 0.026, h / 2 - 0.05), black_plastic(), 0.004)
    elif v == 2:                                 # tall factory window with one broken pane
        for k in (-1, 0, 1):
            m.box((0.016, 0.035, h), (k * w / 4, 0.06, 0), frame, 0.001)
        rows = 6
        for k in range(1, rows):
            m.box((w, 0.035, 0.016), (0, 0.06, k * h / rows - 0.008), frame, 0.001)
        for i in range(4):
            for j in range(rows):
                x, z = (i - 1.5) * w / 4, j * h / rows
                if (i, j) == (2, 4):
                    corner = [(-0.08, -0.12), (0.08, -0.12), (0.075, -0.05), (0.02, -0.075), (-0.02, 0.02), (-0.06, -0.02), (-0.08, 0.09)]
                    m.shape(corner, 0.003, (x, 0.06, z + h / rows / 2), pane, turn=(90, 0, 0), bevel=0)
                elif (i, j) == (0, 2):           # boarded up
                    m.box((w / 4 - 0.02, 0.008, h / rows - 0.02), (x, 0.045, z + 0.01), pine(), 0.001)
                else:
                    m.box((w / 4 - 0.012, 0.003, h / rows - 0.012), (x, 0.06, z + 0.006), pane, 0)
    elif v == 5:                                 # small and frosted, for a bathroom
        if part == 0:
            return
        wide, tall = w - 2 * bar - 0.004, h - 2 * bar - 0.004
        for side in (-1, 1):
            m.box((0.035, 0.03, tall), (side * (wide - 0.035) / 2, 0.052, bar + 0.002), frame, 0.002)
            m.box((wide - 0.0705, 0.0295, 0.035), (0, 0.052, bar + 0.002 if side < 0 else h - bar - 0.037), frame, 0.002)
        m.box((wide - 0.06, 0.005, tall - 0.06), (0, 0.054, bar + 0.032), glass("frosted glass", (0.95, 0.98, 0.97), rough=0.35), 0)
        m.box((0.014, 0.012, 0.08), (0, 0.031, bar + 0.012), steel(), 0.003)
    else:                                        # glass louvres, tilted open
        for k in range(8):
            m.box((w - 2 * bar, 0.005, 0.135), (0, 0.06, bar + k * (h - 2 * bar) / 8 - 0.005), pane, 0, turn=(-38, 0, 0))
            for s in (-1, 1):
                m.box((0.012, 0.03, 0.06), (s * (w / 2 - bar - 0.006), 0.06, bar + 0.035 + k * (h - 2 * bar) / 8), steel(), 0.002, turn=(-38, 0, 0))
        m.box((0.012, 0.03, 0.09), (w / 2 - bar, 0.005, h * 0.4), steel(), 0.003)


@model("Vent", 4, "wall")
def more_vents(m, v):
    dark = plain("dark hole", (0.008, 0.008, 0.008), 0.9)
    if v == 0:                                   # round grille
        shell = white_plastic()
        m.rod(0.072, 0.003, (0, -0.0035, 0), dark, "y")
        m.lathe([(0.07, 0), (0.088, 0), (0.088, 0.008), (0.08, 0.016), (0.07, 0.014), (0.07, 0)], (0, 0, 0), shell, 48, (90, 0, 0), caps=False)
        for k in range(9):
            z = (k - 4) * 0.0155
            m.box((2 * math.sqrt(0.071 ** 2 - z ** 2), 0.012, 0.0022), (0, -0.0085, z), shell, 0, turn=(35, 0, 0))
    elif v == 1:                                 # sliding hit-and-miss plate
        metal = plain("brass", (0.62, 0.42, 0.16), 0.3, 1.0)
        m.box((0.24, 0.003, 0.16), (0, -0.002, -0.08), dark, 0)
        m.panel(0.25, 0.17, 0.004, metal, [(-0.105 + k * 0.0315, 0.025, 0.016, 0.12) for k in range(7)], at=(0, -0.0055, -0.085))
        m.panel(0.22, 0.14, 0.003, metal, [(-0.098 + k * 0.0315, 0.012, 0.015, 0.116) for k in range(6)], at=(0.004, -0.009, -0.07))
        m.rod(0.008, 0.014, (0.0, -0.016, 0), metal, "y")
    elif v == 2:                                 # large return grille
        w, h, white = 0.6, 0.6, paint("vent white", (0.6, 0.6, 0.57), 0.4, 0.5)
        m.box((w - 0.03, 0.003, h - 0.03), (0, -0.002, -h / 2 + 0.015), dark, 0)
        for s in (-1, 1):
            m.box((0.03, 0.016, h), (s * (w - 0.03) / 2, -0.008, -h / 2), white)
            m.box((w, 0.016, 0.03), (0, -0.008, s * (h - 0.03) / 2 - 0.015), white)
        for k in range(1, 22):
            m.box((0.0015, 0.011, h - 0.04), (-w / 2 + k * w / 22, -0.008, -h / 2 + 0.02), white, 0)
            m.box((w - 0.04, 0.011, 0.0015), (0, -0.008, -h / 2 + k * h / 22), white, 0)
    else:                                        # outlet with hinged flaps
        shell, s = plain("flap vent", (0.42, 0.42, 0.41), 0.45), 0.2
        m.box((s, 0.02, s), (0, -0.01, -s / 2), shell, 0.004)
        m.box((s - 0.03, 0.003, s - 0.03), (0, -0.0205, -s / 2 + 0.015), dark, 0)
        for k in range(3):
            m.box((s - 0.034, 0.003, 0.062), (0, -0.036, 0.03 - k * 0.056), shell, 0.0008, turn=(-(14 + 9 * k), 0, 0))


@model("Blinds", 4, "wall")
def more_blinds(m, v, width=1.3, drop=1.1):
    if v == 0:                                   # upright strips
        cloth = plain("strip cloth", (0.5, 0.44, 0.33), 0.9, bump=0.4, grain=900)
        m.box((width, 0.04, 0.035), (0, -0.03, -0.035), plain("window aluminium", (0.42, 0.43, 0.44), 0.4, 0.9), 0.003)
        count = int(width / 0.075)
        for k in range(count):
            if k == count - 3:
                continue                         # one has fallen off
            m.box((0.088, 0.0008, drop), (-width / 2 + 0.04 + k * (width - 0.08) / (count - 1), -0.03, -0.04 - drop), cloth, 0,
                  turn=(0, m.rng.uniform(-0.4, 0.4), 52 + m.rng.uniform(-9, 9)))
    elif v == 1:                                 # a pair of curtains on a pole
        cloth = scan("denim_fabric", 0.4, tint=(0.95, 0.7, 0.5), saturation=0.25, family="cloth")
        pole = dark_steel()
        m.rod(0.012, width + 0.24, (0, -0.07, -0.02), pole, "x")
        for s in (-1, 1):
            m.lathe([(0, -0.02), (0.02, 0), (0, 0.025)], (s * (width / 2 + 0.13), -0.07, -0.02), pole, 20, (0, 90, 0))
            m.rod(0.007, 0.07, (s * (width / 2 + 0.06), -0.035, -0.02), pole, "y")
            wide, folds = width * 0.32, 60
            outer = s * (width / 2 + 0.05)
            line = [(outer - s * wide * k / folds, -0.07 + 0.028 * math.sin(k * 0.95) + 0.006 * math.sin(k * 0.37)) for k in range(folds + 1)]
            line = line if s < 0 else line[::-1]
            back = [(x, y + 0.002) for x, y in reversed(line)]
            m.shape(line + back, drop + 0.15, (0, 0, -0.035 - (drop + 0.15) / 2), cloth, bevel=0)
            for k in range(7):
                m.tube([(outer - s * wide * k / 6.2, -0.07 + 0.0165 * math.cos(a * math.pi / 6), -0.022 + 0.0165 * math.sin(a * math.pi / 6)) for a in range(13)], 0.0018, pole, 6, smooth=False)
    elif v == 2:                                 # wooden slats, hanging crooked
        wood = oak()
        m.box((width, 0.05, 0.045), (0, -0.032, -0.045), wood, 0.003)
        count = int(drop * 0.75 / 0.044)
        for k in range(count):
            sag = 0.05 * k / count
            m.box((width - 0.012, 0.047, 0.0028), (0, -0.032, -0.085 - k * 0.044 - sag / 2), wood, 0.0008, turn=(18, math.degrees(math.atan2(sag, width)), 0))
        for x in (-width * 0.36, width * 0.36):
            m.box((0.022, 0.001, count * 0.044 + 0.03), (x, -0.058, -0.075 - count * 0.044), white_plastic(), 0)
    else:                                        # soft folds, drawn half up
        cloth = scan("denim_fabric", 0.5, family="cloth")
        m.box((width, 0.03, 0.03), (0, -0.018, -0.03), pine(), 0.002)
        m.box((width, 0.004, drop * 0.45), (0, -0.036, -drop * 0.45), cloth, 0.001)
        for k in range(4):
            m.rod(0.016 + 0.004 * k, width, (0, -0.045 - 0.004 * k, -drop * 0.45 - 0.012 + k * 0.03), cloth, "x", bevel=0.002, sides=20)


@model("Window sill", 3, "wall")
def more_sills(m, v, width=1.4):
    if v == 0:                                   # bricks on edge
        count = int(width / 0.078)
        for k in range(count):
            m.box((width / count - 0.008, 0.2, 0.1), ((k + 0.5) * width / count - width / 2, -0.04, -0.105),
                  scan("red_plaster_weathered", 1.2, value=0.8, family="stone"), 0.004, turn=(-4, 0, 0))
        m.box((width - 0.004, 0.17, 0.085), (0, -0.035, -0.1), scan("concrete_wall_008", 2.7, saturation=0.2), 0)
    elif v == 1:                                 # tiles with a lip
        m.box((width, 0.2, 0.03), (0, -0.04, -0.038), scan("concrete_wall_008", 2.7, saturation=0.2), 0.001)
        glaze = plain("sill tile", (0.09, 0.24, 0.22), 0.2, coat=0.6)
        count = int(width / 0.15)
        for k in range(count):
            x = (k + 0.5) * width / count - width / 2
            m.box((width / count - 0.004, 0.2, 0.009), (x, -0.042, -0.009), glaze, 0.002)
            m.box((width / count - 0.004, 0.009, 0.045), (x, -0.1465, -0.046), glaze, 0.002)
    else:                                        # folded steel
        sheet = paint("sill steel", (0.27, 0.285, 0.29), 0.4, 0.9)
        m.box((width, 0.2, 0.003), (0, -0.045, -0.003), sheet, 0.0008)
        m.box((width, 0.003, 0.05), (0, -0.1445, -0.05), sheet, 0.0008)
        m.box((width, 0.022, 0.003), (0, -0.134, -0.05), sheet, 0.0008)


@model("Outside view", 5, "room")
def more_views(m, v, far=30.0, heading=0.0, sharp=True):
    view(m, v + 3, far, heading, sharp)


def trims():
    return (paint("trim white", (0.62, 0.6, 0.54), 0.45, 0.35, under=(0.32, 0.21, 0.12), under_metal=0), old_wood(), dark_steel(), pine())


@model("Opening", 4, "room")
def opening(m, v, width=0.94, height=2.08, depth=0.3):
    """Lines a doorway without a door, right through the wall. Its origin is in the middle of the floor."""
    trim = trims()[v]
    for side in (-1, 1):
        m.box((0.075, depth, height + 0.072), (side * (width / 2 + 0.005), 0, 0), trim, 0.004)
    m.box((width + 0.08, depth, 0.074), (0, 0, height - 0.003), trim, 0.004)
    m.box((width - 0.066, 0.24, 0.007), (0, 0, -0.001), trims()[(1, 1, 2, 3)[v]], 0.002)       # over the joint of the two floors


@model("Post", 5, "room")
def post(m, v, width=0.3, depth=0.3, height=2.8):
    """Holds up the ceiling, or covers the corner of a wall."""
    surface = (*trims()[:3], scan("concrete_wall_008", 2.7, saturation=0.3), wall_surface(0))[v]
    m.box((width, depth, height), (0, 0, 0), surface, 0.004, flow=v == 4)
