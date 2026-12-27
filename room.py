"""The room itself: checklist items 1 to 10."""

import math

import layouts
import views

from kit import (TEXTURES, black_plastic, dark_steel, glass, model, oak, old_wood, paint,
                 plain, scan, steel, white_plastic, _image, _new, _node)

WALLS = (("factory_brick", dict(size=1.2)),
         ("painted_plaster_wall", dict(size=2.0, value=1.15)),
         ("concrete_wall_008", dict(size=2.7, saturation=0.35)),
         ("painted_brick", dict(size=1.8, saturation=0.06, value=1.05)))


def wall_surface(kind):
    texture, how = WALLS[kind]
    return scan(texture, family="wall", **how)


@model("Walls", 4, "room")
def walls(m, v, width=3.0, height=2.8, holes=()):
    m.panel(width, height, 0.12, wall_surface(v), holes, at=(0, 0.06, 0))


@model("Floor", 4, "room")
def floor(m, v, width=3.0, depth=3.0, gaps=()):
    surface = (scan("concrete_floor_worn_001", 3.0, family="floor"),
               scan("old_wood_floor", 3.0, value=1.3, family="floor"),
               scan("concrete_floor_painted", 2.0, value=1.1, saturation=0.55, family="floor"),
               scan("rubber_tiles", 2.0, value=1.4, family="floor"))[v]
    lay(m, (width, depth, 0.05), (0, 0, -0.05), surface, 0, gaps, flow=True)


def lay(m, size, at, material, bevel=0, gaps=(), **more):
    """A flat box, cut away where there is a gap (x, y, x, y): there is no building there."""
    if not gaps:
        return m.box(size, at, material, bevel, **more)
    (w, d, tall), (x, y, z) = size, at
    if more.get("turn"):                          # a narrow strip on its side: cut across, not along
        for a, _, b, _ in layouts.around((x - w / 2, y - 0.001, x + w / 2, y + 0.001), gaps):
            m.box((b - a, d, tall), ((a + b) / 2, y, z), material, bevel, **more)
        return None
    for a, b, c, e in layouts.around((x - w / 2, y - d / 2, x + w / 2, y + d / 2), gaps):
        m.box((c - a, e - b, tall), ((a + c) / 2, (b + e) / 2, z), material, bevel, **more)
    return None


@model("Ceiling", 3, "room")
def ceiling(m, v, width=3.0, depth=3.0, gaps=()):
    surface = (scan("painted_plaster_wall", 2.0, value=1.3, family="ceiling"),
               scan("corrugated_iron_02", 2.7, value=1.6, metal=0.6, family="ceiling"),
               scan("wood_planks", 1.5, value=1.2, family="ceiling"))[v]
    lay(m, (width, depth, 0.04), (0, 0, 0), surface, 0, gaps, flow=True)


@model("Beam", 3, "ceiling")
def beam(m, v, length=3.0):
    if v == 0:                                   # rough timber
        m.box((length, 0.14, 0.2), (0, 0, -0.2), old_wood(), bevel=0.008)
    elif v == 1:                                 # steel I-beam
        red = paint("beam red", (0.23, 0.045, 0.03), 0.55, 0.7)
        m.box((length, 0.13, 0.012), (0, 0, -0.012), red)
        m.box((length, 0.009, 0.176), (0, 0, -0.188), red, bevel=0)
        m.box((length, 0.13, 0.012), (0, 0, -0.2), red)
    else:                                        # planed joists with a steel strap
        wood = scan("fine_grained_wood", 0.6, value=1.3)
        for y in (-0.028, 0.028):
            m.box((length, 0.05, 0.18), (0, y, -0.18), wood, bevel=0.004)
        for x in (-length * 0.3, length * 0.3):
            m.box((0.045, 0.118, 0.19), (x, 0, -0.186), dark_steel(), bevel=0.001)
            for z in (-0.05, -0.13):
                m.rod(0.008, 0.128, (x, 0, z), steel(), "y", sides=6)


DOOR = (0.86, 2.04)


@model("Door", 3, "wall")
def door(m, v, part=None):
    """Fills a hole of DOOR size; the frame overlaps the wall around it. part: None for all of it, 0 for
    the frame, 1 for the door itself: see openings.py."""
    w, h = DOOR
    leaf = (paint("door blue", (0.055, 0.12, 0.17), 0.45, 0.45, under=(0.32, 0.21, 0.12), under_metal=0),
            oak(), paint("door grey", (0.21, 0.225, 0.22), 0.4, 0.55))[v]
    trim = (paint("trim white", (0.62, 0.6, 0.54), 0.45, 0.35, under=(0.32, 0.21, 0.12), under_metal=0),
            old_wood(), dark_steel())[v]
    if part in (None, 0):
        for side in (-1, 1):
            m.box((0.07, 0.17, h + 0.07), (side * (w / 2 + 0.005), 0.055, 0), trim, 0.004)
        m.box((w + 0.08, 0.17, 0.072), (0, 0.055, h - 0.002), trim, 0.004)   # just below the bricks, or both would show
    if part == 0:
        return
    lw, lh, front = w - 0.075, h - 0.012, 0.03
    if v == 0:                                   # four sunk panels
        m.box((lw, 0.026, lh), (0, front + 0.008, 0.008), leaf, 0.002)
        for x in (-lw / 2 + 0.055, 0, lw / 2 - 0.055):
            m.box((0.11, 0.042, lh), (x, front + 0.008, 0.008), leaf, 0.004)
        for z, tall in ((0.008, 0.2), (0.92, 0.17), (lh - 0.112, 0.12)):
            m.box((lw, 0.0415, tall), (0, front + 0.008, z), leaf, 0.004)
    elif v == 1:                                 # planks with ledges and a brace
        planks = 6
        for k in range(planks):
            m.box((lw / planks - 0.003, 0.028, lh), ((k + 0.5) * lw / planks - lw / 2, front + 0.015, 0.008),
                  leaf, 0.003)
        for z in (0.25, 1.0, 1.72):
            m.box((lw - 0.03, 0.022, 0.11), (0, front - 0.009, z), leaf, 0.003)
        for z in (0.305, 1.055):
            angle = math.degrees(math.atan2(0.62, lw - 0.16))
            m.box((math.hypot(0.62, lw - 0.16), 0.02, 0.09), (0, front - 0.009, z + 0.315), leaf, 0.003,
                  turn=(0, -angle, 0))
        for z in (0.305, 1.775):
            m.box((0.38, 0.005, 0.035), (-lw / 2 + 0.2, front - 0.022, z - 0.017), dark_steel(), 0.001)
    else:                                        # steel fire door with a small window
        m.panel(lw, lh, 0.044, leaf, [(-0.12, 1.32, 0.24, 0.42)], at=(0, front + 0.008, 0.008))
        for x, z, sx, sz in ((0, 1.31, 0.29, 0.03), (0, 1.738, 0.29, 0.03), (-0.13, 1.31, 0.03, 0.458),
                             (0.13, 1.31, 0.03, 0.458)):
            m.box((sx, 0.054, sz), (x, front + 0.008, z), trim, 0.002)
        m.box((0.24, 0.006, 0.42), (0, front + 0.008, 1.328), glass(), 0)
        for k in range(5):
            m.box((0.0012, 0.0012, 0.42), (-0.08 + k * 0.04, front + 0.008, 1.328), dark_steel(), 0)
        for k in range(9):
            m.box((0.24, 0.0012, 0.0012), (0, front + 0.008, 1.37 + k * 0.042), dark_steel(), 0)
        m.box((lw - 0.04, 0.0015, 0.2), (0, front - 0.0145, 0.04), steel(), 0.0005)
    face = front - (0.021 if v == 0 else 0.0 if v == 1 else 0.015)
    x = lw / 2 - 0.06
    if v == 1:
        m.tube([(x, face, 0.98), (x, face - 0.04, 1.0), (x, face - 0.04, 1.1), (x, face, 1.12)], 0.008,
               dark_steel())
    else:
        m.box((0.045, 0.006, 0.2), (x, face, 0.93), steel(), 0.002)
        m.rod(0.009, 0.05, (x, face - 0.022, 1.05), steel(), "y")
        m.tube([(x, face - 0.045, 1.05), (x - 0.03, face - 0.05, 1.05), (x - 0.115, face - 0.045, 1.05)],
               0.009, steel())
        m.rod(0.005, 0.003, (x, face - 0.004, 0.975), black_plastic(), "y")
    m.rod(0.024, 0.008, (x, 0.064, 1.05), steel(), "y")                  # and outside
    m.rod(0.01, 0.04, (x, 0.08, 1.05), steel(), "y")
    m.box((0.12, 0.016, 0.02), (x - 0.045, 0.1, 1.04), steel(), 0.004)
    for z in (0.25, 1.0, 1.75):
        m.rod(0.007, 0.09, (-lw / 2 - 0.004, front - 0.016, z), steel())


# The hole each window fills, in order, more_room.py included.
WINDOWS = ((1.2, 1.1), (1.5, 1.2), (0.9, 0.7), (1.0, 1.3), (1.8, 1.0), (0.7, 1.6), (1.0, 0.8), (0.8, 1.0), (0.6, 0.45))


@model("Window", 3, "wall")
def window(m, v, part=None):
    """Fills a hole of its WINDOWS size, base at the bottom of the hole. part: None for all of it, 0 for
    the frame, 1 and up for what opens: see openings.py."""
    w, h = WINDOWS[v]
    frame = (paint("window white", (0.66, 0.65, 0.6), 0.4, 0.5, under=(0.32, 0.21, 0.12), under_metal=0),
             paint("window black", (0.03, 0.032, 0.033), 0.4, 0.6),
             paint("window green", (0.06, 0.12, 0.085), 0.45, 0.6, under=(0.32, 0.21, 0.12), under_metal=0))[v]
    pane = glass("window glass", dirt=0.35)
    bar, deep = (0.055, 0.03, 0.045)[v], (0.07, 0.05, 0.065)[v]
    if part in (None, 0):
        for side in (-1, 1):
            m.box((bar, deep, h), (side * (w - bar) / 2, 0.06, 0), frame, 0.003)
        for z in (0, h - bar):
            m.box((w, deep, bar), (0, 0.06, z), frame, 0.003)

    def sash(x0, x1, rails=0):
        """A frame with glass that turns, between these."""
        low, high, wide, x = bar + 0.002, h - bar - 0.002, x1 - x0 - 0.004, (x0 + x1) / 2
        for s in (-1, 1):
            m.box((0.045, 0.045, high - low), (x + s * (wide - 0.045) / 2, 0.064, low), frame, 0.003)
        for z in (low, high - 0.045):
            m.box((wide - 0.08, 0.044, 0.045), (x, 0.064, z), frame, 0.003)
        for k in range(1, rails + 1):
            m.box((wide - 0.08, 0.036, 0.028), (x, 0.064, low + k * (high - low) / (rails + 1) - 0.014), frame, 0.002)
        m.box((wide - 0.07, 0.005, high - low - 0.07), (x, 0.064, low + 0.035), pane, 0)
    if v == 0:                                   # a pair, with a post between them
        if part in (None, 0):
            m.box((0.06, 0.068, h - 2 * bar + 0.004), (0, 0.06, bar - 0.002), frame, 0.002)
        for n, s in ((1, -1), (2, 1)):
            if part in (None, n):
                sash(*sorted((s * 0.03, s * (w / 2 - bar))), rails=1)
                m.rod(0.008, 0.03, (s * 0.06, 0.03, h * 0.47), steel(), "y")
                m.box((0.014, 0.01, 0.09), (s * 0.06, 0.018, h * 0.47 - 0.07), steel(), 0.003)
    elif v == 1:                                 # a steel grid; the middle of its top half opens
        side, half = w * 0.3, h / 2
        if part in (None, 0):
            for k in range(1, 5):
                tall = h - bar if k in (1, 4) else half - bar / 2
                m.box((0.018, deep * 0.8, tall), (k * w / 5 - w / 2, 0.06, bar / 2), frame, 0.002)
            for k in (1, 2, 3):
                for a, b in ((-w / 2 + bar / 2, w / 2 - bar / 2),) if k < 3 else ((-w / 2 + bar / 2, -side), (side, w / 2 - bar / 2)):
                    m.box((b - a, deep * 0.7, 0.018), ((a + b) / 2, 0.06, k * h / 4 - 0.009), frame, 0.002)
            m.box((w - bar, 0.005, half - bar / 2), (0, 0.062, bar / 2), pane, 0)
            for s in (-1, 1):
                m.box((w / 2 - side - bar / 2, 0.005, half - bar / 2), (s * (side + w / 2 - bar / 2) / 2, 0.062, half), pane, 0)
        if part in (None, 1):
            low, high = half + 0.011, h - bar - 0.002
            for s in (-1, 0, 1):
                m.box((0.022, 0.03, high - low), (s * (side - 0.022) if s else -w * 0.1, 0.062, low), frame, 0.002)
            m.box((0.018, 0.03, high - low), (w * 0.1, 0.062, low), frame, 0.002)
            for z in (low, high - 0.022):
                m.box((2 * side - 0.024, 0.029, 0.022), (0, 0.062, z), frame, 0.002)
            m.box((2 * side - 0.03, 0.004, high - low - 0.03), (0, 0.062, low + 0.015), pane, 0)
            m.box((0.02, 0.05, 0.012), (0, 0.03, low + 0.004), steel(), 0.002)
    elif part in (None, 1):
        sash(-w / 2 + bar, w / 2 - bar)
        m.box((0.014, 0.012, 0.1), (w / 2 - bar - 0.025, 0.036, h / 2 - 0.05), steel(), 0.003)


@model("Vent", 3, "wall")
def vent(m, v):
    from mathutils import Matrix         # here: the walls are also made without Blender, see sketch.py

    if v == 0:                                   # steel louvre grille
        w, h, frame = 0.4, 0.25, paint("vent white", (0.6, 0.6, 0.57), 0.4, 0.5)
        m.box((w - 0.02, 0.004, h - 0.02), (0, -0.002, 0.01), plain("dark hole", (0.008, 0.008, 0.008), 0.9), 0)
        for z in (0, h - 0.025):
            m.box((w, 0.014, 0.025), (0, -0.007, z), frame)
        for x in (-1, 1):
            m.box((0.025, 0.014, h), (x * (w - 0.025) / 2, -0.007, 0), frame)
            for z in (0.0125, h - 0.0125):
                m.rod(0.005, 0.004, (x * (w - 0.025) / 2, -0.015, z), steel(), "y", sides=16)
        for k in range(9):
            m.box((w - 0.04, 0.02, 0.0015), (0, -0.01, 0.033 + k * 0.023), frame, 0, turn=(38, 0, 0))
    elif v == 1:                                 # extractor fan
        shell, r = plain("fan plastic", (0.62, 0.6, 0.53), 0.45), 0.15
        s = 2 * r + 0.06
        m.box((s, 0.035, s), (0, -0.0175, -s / 2), shell, 0.012)
        m.rod(r, 0.004, (0, -0.036, 0), plain("dark hole", (0.008, 0.008, 0.008), 0.9), "y")
        for k in range(5):
            m.box((0.062, 0.002, r * 0.86), (r * 0.47 * math.sin(k * 1.2566), -0.052,
                  r * 0.47 * math.cos(k * 1.2566) - r * 0.43), black_plastic(), 0.0005,
                  turn=[math.degrees(t) for t in (Matrix.Rotation(k * 1.2566, 3, "Y") @ Matrix.Rotation(math.radians(20), 3, "Z")).to_euler()])       # leaning about its own length, so none sticks out
        m.rod(0.034, 0.026, (0, -0.052, 0), shell, "y", bevel=0.005)
        for ring in range(1, 8):
            points = [(ring * r / 7 * math.cos(a * math.pi / 24), -0.076, ring * r / 7 * math.sin(a * math.pi / 24))
                      for a in range(49)]
            m.tube(points, 0.0016, steel(), sides=6, smooth=False)
        for k in range(6):
            a = k * math.pi / 6
            m.box((2 * r, 0.002, 0.003), (0, -0.074, -0.0015), steel(), 0, turn=(0, math.degrees(a), 0))
            m.rod(0.0022, 0.043, (r * math.cos(2 * a), -0.0545, r * math.sin(2 * a)), steel(), "y", sides=8)       # what holds it
    else:                                        # cast iron air brick
        iron = scan("green_metal_rust", 1.0, saturation=0.3, value=0.7)
        m.panel(0.24, 0.16, 0.012, iron, [(-0.1 + c * 0.0345, 0.022 + r * 0.044, 0.022, 0.03)
                                          for c in range(6) for r in range(3)], at=(0, -0.006, 0))
        m.box((0.23, 0.002, 0.15), (0, 0.001, 0.005), plain("dark hole", (0.008, 0.008, 0.008), 0.9), 0)


@model("Blinds", 3, "wall")
def blinds(m, v, width=1.3, drop=1.1):
    """Hangs from its origin, down over a window."""
    if v in (0, 1):                              # slats, open or half drawn
        slat = plain("blind", (0.66, 0.64, 0.58), 0.42) if v == 0 else plain("blind steel", (0.42, 0.43, 0.44), 0.35, 0.9)
        m.box((width, 0.04, 0.035), (0, -0.03, -0.035), slat, 0.003)
        length = drop if v == 0 else drop * 0.55
        count = int(length / 0.022)
        for k in range(count):
            off = m.rng.uniform(-0.6, 0.6) + (3.0 if m.rng.random() < 0.05 else 0)
            m.box((width - 0.01, 0.025, 0.0007), (0, -0.03, -0.055 - k * 0.022), slat, 0,
                  turn=(28 + m.rng.uniform(-3, 3), off * 0.25, 0))
        end = -0.055 - count * 0.022
        m.box((width - 0.01, 0.024, 0.014), (0, -0.03, end - 0.004), slat, 0.003)
        for x in (-width * 0.36, 0, width * 0.36):
            for y in (-0.043, -0.017):
                m.box((0.0012, 0.0012, -end - 0.03), (x, y, end), white_plastic(), 0)
        m.tube([(width * 0.44, -0.054, -0.03), (width * 0.442, -0.056, -0.4), (width * 0.437, -0.055, -0.75)],
               0.0015, white_plastic(), 6)
        m.rod(0.005, 0.03, (width * 0.437, -0.055, -0.78), white_plastic(), top=0.003)
    else:                                        # roller blind
        cloth = plain("blind cloth", (0.33, 0.31, 0.24), 0.9, bump=0.4, grain=900)
        m.rod(0.024, width, (0, -0.032, -0.03), cloth, "x")
        m.box((width - 0.03, 0.001, drop * 0.62), (0, -0.0555, -0.03 - drop * 0.62), cloth, 0)
        m.box((width - 0.03, 0.01, 0.025), (0, -0.0555, -0.05 - drop * 0.62), cloth, 0.004)
        for x in (-1, 1):
            m.box((0.004, 0.06, 0.06), (x * (width / 2 + 0.003), -0.03, -0.06), steel(), 0.001)
        for y in (-0.045, -0.02):
            m.tube([(width / 2 - 0.006, y, -0.03), (width / 2 - 0.006, y, -0.8)], 0.0018, steel(), 6)


@model("Window sill", 3, "wall")
def sill(m, v, width=1.4):
    """Its top is level with its origin, so it sits right under the window."""
    if v == 0:
        board = paint("sill white", (0.62, 0.61, 0.56), 0.42, 0.6, under=(0.32, 0.21, 0.12), under_metal=0)
        m.box((width, 0.2, 0.028), (0, -0.04, -0.028), board, 0.009)
        m.box((width - 0.06, 0.016, 0.05), (0, -0.008, -0.078), board, 0.004)
    elif v == 1:
        m.box((width, 0.24, 0.05), (0, -0.05, -0.05), scan("concrete_wall_008", 2.7, saturation=0.3), 0.006)
    else:
        m.box((width, 0.22, 0.038), (0, -0.05, -0.038), oak(), 0.006)
        for x in (-width * 0.36, width * 0.36):
            m.box((0.03, 0.12, 0.004), (x, -0.06, -0.042), dark_steel(), 0.001)
            m.box((0.03, 0.004, 0.12), (x, -0.003, -0.158), dark_steel(), 0.001)


@model("Outside view", 3, "room")
def outside(m, v, far=30.0, heading=0.0, sharp=True):
    """Everything far away: a round photo on a dome, lit by itself. See views.py. sharp: the large copy of it."""
    view(m, v, far, heading, sharp)


def view(m, v, far, heading, sharp):
    import bmesh                                  # not up there: sketch.py reads this file without Blender
    from mathutils import Matrix
    name = views.NAMES[v]
    material, tree, shader = _new(f"view {name}")
    picture = _node(tree, "ShaderNodeTexImage")
    picture.image = _image(TEXTURES / f"{'around' if sharp else 'sky'}_{name}.jpg")
    shine = _node(tree, "ShaderNodeEmission", {"Strength": 1.3})
    shine.name = "Shine"                         # lighting.py dims this
    tree.links.new(picture.outputs["Color"], shine.inputs["Color"])
    tree.links.new(shine.outputs["Emission"], tree.nodes["Material Output"].inputs["Surface"])
    part, high = bmesh.new(), views.GROUND + views.TALL
    layer, sides = part.loops.layers.uv.verify(), 96
    low = -math.asin(views.TALL / far)
    edge = far * math.cos(low)                    # where the dome comes to its ground
    rings = [(edge * (k / 10) ** 2, views.GROUND) for k in range(1, 11)]
    rings += [(far * math.cos(a), high + far * math.sin(a)) for a in (low + (math.pi / 2 - 0.004 - low) * k / 40 for k in range(1, 41))]
    spots = [[part.verts.new((r * math.cos(2 * math.pi * n / sides), r * math.sin(2 * math.pi * n / sides), z)) for n in range(sides)] for r, z in rings]
    for k, (one, two) in enumerate(zip(spots, spots[1:])):
        for n in range(sides):
            face = part.faces.new((one[n], two[n], two[(n + 1) % sides], one[(n + 1) % sides]))
            for loop, (r, z), step in zip(face.loops, (rings[k], rings[k + 1], rings[k + 1], rings[k]), (n, n, n + 1, n + 1)):
                loop[layer].uv = heading - step / sides, views.spot_in(0, r, 0, z - high)[1]
    m._add(part, material, Matrix.Identity(4), mapped=True)
