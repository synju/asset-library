"""What hangs and stands high in a yard: poles for power lines, washing lines and lamps on posts. lines.py has the wires."""

import math

import bmesh
from mathutils import Matrix

from kit import dark_steel, glass, model, old_wood, paint, plain, scan, steel

# Where wires are tied to each pole: (x, height).
TIES = (((-0.62, 6.28), (-0.22, 6.28), (0.62, 6.28)), ((-0.12, 6.35), (0.12, 5.85)), ((-0.5, 6.3), (0.5, 6.3)))


@model("Power pole", 3, "floor")
def pole(m, v):
    """0 wood, 1 concrete, 2 steel. The wires run along y."""
    china = plain("insulator", (0.32, 0.12, 0.05), 0.12, coat=1.0)
    if v == 0:
        wood = scan("rough_wood", 0.8)
        m.rod(0.13, 6.75, (0, 0, 0), wood, top=0.09, sides=24)
        m.box((1.45, 0.09, 0.11), (0, -0.11, 6.08), old_wood(), 0.006)
        for s in (-1, 1):
            m.box((0.03, 0.006, 0.62), (s * 0.24, -0.135, 5.66), steel(), 0.001, turn=(0, s * 42, 0))
        m.box((0.24, 0.004, 0.18), (0, -0.125, 1.7), plain("sign yellow", (0.62, 0.42, 0.02), 0.45), 0.002)
        for k in range(9):                        # to climb
            m.tube([(0.1 * (-1) ** k, 0, 2.4 + k * 0.36), (0.22 * (-1) ** k, 0, 2.4 + k * 0.36), (0.22 * (-1) ** k, 0, 2.43 + k * 0.36)], 0.008, dark_steel(), 6, smooth=False)
    elif v == 1:
        grey = scan("concrete_wall_008", 2.7, saturation=0.25, family="lintel")
        m.rod(0.18, 6.7, (0, 0, 0), grey, top=0.1, sides=4, turn=None)
        m.box((0.03, 0.03, 0.5), (0, 0, 6.1), dark_steel(), 0.002)
    else:
        m.rod(0.09, 6.6, (0, 0, 0), paint("steel pole", (0.27, 0.285, 0.29), 0.45, 0.6), top=0.055, sides=24)
        m.box((0.26, 0.26, 0.03), (0, 0, 0), dark_steel(), 0.004)
        m.rod(0.028, 1.15, (0, 0, 6.18), paint("steel pole", (0.27, 0.285, 0.29), 0.45, 0.6), "x", sides=14)
    for x, z in TIES[v]:
        y = -0.11 if v == 0 else 0.0
        if v == 1:
            m.box((abs(x) + 0.02, 0.025, 0.025), (x / 2, 0, z - 0.1), dark_steel(), 0.002)
        m.rod(0.009, 0.1, (x, y, z - 0.11), dark_steel(), sides=10)
        m.lathe([(0.02, -0.06), (0.042, -0.055), (0.042, -0.035), (0.026, -0.03), (0.038, -0.02), (0.036, 0.0), (0.018, 0.006), (0.02, 0.02), (0, 0.024)], (x, y, z), china, sides=20)


@model("Wire bracket", 1, "wall")
def bracket(m, v):
    """Where a wire comes to a building. It is tied 0.16 m out."""
    m.box((0.06, 0.012, 0.2), (0, -0.006, -0.14), dark_steel(), 0.002)
    m.tube([(0, -0.01, -0.06), (0, -0.16, -0.06), (0, -0.16, -0.02)], 0.009, dark_steel(), 8, smooth=False)
    m.lathe([(0.018, -0.04), (0.034, -0.035), (0.034, -0.018), (0.022, -0.012), (0.03, 0.0), (0, 0.012)], (0, -0.16, 0), plain("insulator", (0.32, 0.12, 0.05), 0.12, coat=1.0), sides=18)
    m.tube([(0, -0.15, -0.0), (0.02, -0.08, -0.13), (0.03, -0.02, -0.2), (0.03, -0.012, -0.5)], 0.007, plain("power line", (0.02, 0.02, 0.021), 0.6), 8)


def hanging(m, x0, x1, y, top, high, colour, phase=0.0, pins=True, line=None):
    """A piece of washing between two places on a line. line: how high it hangs at x."""
    part, columns, rows = bmesh.new(), max(3, round((x1 - x0) / 0.09)), max(3, round(high / 0.12))
    if not m.detail:
        columns, rows = 2, 2
    faces = []
    for side in (-1, 1):
        grid = []
        for i in range(columns + 1):
            x = x0 + (x1 - x0) * i / columns
            z = line(x) if line else top
            grid.append([])
            for j in range(rows + 1):
                t = j / rows
                wave = 0.035 * t * math.sin(9 * x + phase + 1.2 * t) + 0.05 * t * t * math.sin(2.3 * x + phase)
                grid[-1].append(part.verts.new((x + 0.012 * t * math.sin(5 * t + phase), y + wave + side * 0.0018, z - high * t + 0.008 * math.sin(7 * x + phase) * t)))
        for a, b in zip(grid, grid[1:]):
            for j in range(rows):
                corners = (a[j], a[j + 1], b[j + 1], b[j])
                faces.append(part.faces.new(corners if side < 0 else corners[::-1]))
    cloth = plain(f"washing {colour}", colour, 0.92, bump=0.5, grain=260)
    m.soft.append(cloth)
    m._add(part, cloth, Matrix.Identity(4))
    if pins:
        for x in (x0 + 0.04, x1 - 0.04):
            m.box((0.013, 0.016, 0.07), (x, y, (line(x) if line else top) - 0.045), plain("peg", (0.5, 0.33, 0.16), 0.7), 0.002)


def wash(m, x0, x1, y, top, first, line=None):
    """Clothes from x0 on until the line is full."""
    colours = ((0.7, 0.7, 0.67), (0.06, 0.12, 0.3), (0.45, 0.07, 0.06), (0.62, 0.55, 0.38), (0.09, 0.1, 0.11), (0.2, 0.36, 0.3), (0.56, 0.62, 0.7))
    x, k = x0, first
    while True:
        kind = ("shirt", "towel", "trousers", "sheet", "shirt", "socks", "towel")[k % 7]
        wide = {"shirt": 0.52, "towel": 0.55, "trousers": 0.4, "sheet": 1.15, "socks": 0.3}[kind]
        if x + wide > x1:
            if kind != "sheet":
                return
            k += 1
            continue
        colour, at = colours[(k * 3 + first) % 7], k * 1.7
        if kind == "shirt":
            hanging(m, x, x + wide, y, top, 0.68, colour, at, line=line)
            for s, edge in ((-1, x), (1, x + wide)):          # its sleeves hang down
                hanging(m, edge - 0.02 - 0.12 * (s < 0), edge + 0.02 + 0.12 * (s > 0), y + 0.006, top - 0.01, 0.3, colour, at + 1, False, line)
        elif kind == "trousers":
            for s in (0, 1):
                hanging(m, x + s * 0.205, x + s * 0.205 + 0.195, y, top, 0.98, colour, at + s * 0.8, s == 0, line)
        elif kind == "socks":
            for s in range(3):
                hanging(m, x + s * 0.11, x + s * 0.11 + 0.08, y, top, 0.32, colour, at + s, False, line)
        else:
            hanging(m, x, x + wide, y, top, 1.25 if kind == "sheet" else 0.8, colour, at, line=line)
        x += wide + 0.2 + 0.07 * (k % 3)
        k += 1


@model("Washing line", 3, "floor")
def washing(m, v):
    """0 between two steel posts, 1 a dryer that turns, 2 one line between wooden posts."""
    cord = plain("washing cord", (0.5, 0.52, 0.5), 0.6)
    if v == 0:
        post = paint("washing post", (0.05, 0.11, 0.085), 0.45, 0.9)
        for s in (-1, 1):
            m.rod(0.03, 1.95, (s * 1.9, 0, 0), post, sides=18)
            m.rod(0.022, 1.2, (s * 1.9, 0, 1.95), post, "y", sides=14)
        for n, y in enumerate((-0.52, -0.18, 0.18, 0.52)):
            def low(x):
                return 1.95 - 0.06 * (1 - (x / 1.9) ** 2)
            m.tube([(x, y, low(x)) for x in (-1.9, -1.2, -0.6, 0, 0.6, 1.2, 1.9)], 0.0025, cord, 5, smooth=False)
            if n != 2:
                wash(m, -1.65 + 0.2 * n, 1.7, y, 0, 2 * n + 1, low)
    elif v == 1:
        m.rod(0.026, 2.05, (0, 0, 0), steel(), sides=18)
        for k in range(4):
            a = math.pi / 2 * k + 0.4
            m.tube([(0, 0, 1.25), (1.25 * math.cos(a), 1.25 * math.sin(a), 1.98)], 0.011, steel(), 8, smooth=False)
            m.tube([(0, 0, 1.95), (0.62 * math.cos(a), 0.62 * math.sin(a), 1.615)], 0.007, steel(), 6, smooth=False)
        outer = m.place
        for ring in (0.45, 0.7, 0.95, 1.2):
            z = 1.25 + 0.73 * ring / 1.25
            spots = [(ring * math.cos(math.pi / 2 * k + 0.4), ring * math.sin(math.pi / 2 * k + 0.4), z) for k in range(5)]
            m.tube(spots, 0.0025, cord, 5, smooth=False)
            if ring > 1:
                for k in (0, 1, 3):
                    half = ring * math.sin(math.pi / 4)
                    m.place = outer @ Matrix.Rotation(math.pi / 2 * k + 0.4 + math.pi / 4 - math.pi / 2, 4, "Z")
                    wash(m, -half + 0.12, half - 0.08, half, z, k * 2 + 1)
                    m.place = outer
    else:
        for s in (-1, 1):
            m.box((0.08, 0.08, 2.1), (s * 2.2, 0, 0), old_wood(), 0.006, turn=(0, s * 2.5, 0))

        def low(x):
            return 2.0 - 0.17 * (1 - (x / 2.2) ** 2)
        m.tube([(x, 0, low(x)) for x in (-2.2, -1.5, -0.75, 0, 0.75, 1.5, 2.2)], 0.004, cord, 6, smooth=False)
        wash(m, -1.95, 1.95, 0, 0, 3, low)


@model("Yard lamp", 3, "floor")
def yard_lamp(m, v):
    """0 a lantern on a post, 1 a low one, 2 two floodlights on a pole."""
    milk, black = plain("lamp glass", (0.7, 0.69, 0.64), 0.25, glow=(50.0, 17.0, 0.0)[v]), paint("yard lamp", (0.03, 0.032, 0.036), 0.42, 0.6)
    if v == 0:
        m.lathe([(0.12, 0), (0.12, 0.03), (0.07, 0.06), (0.06, 0.5), (0.035, 0.54), (0.03, 2.15), (0.055, 2.18), (0.03, 2.22), (0, 2.22)], (0, 0, 0), black, sides=24)
        m.lathe([(0.15, 0.29), (0.17, 0.31), (0.06, 0.42), (0.02, 0.48), (0, 0.5)], (0, 0, 2.2), black, sides=6, caps=False)
        m.lathe([(0.115, 0.03), (0.142, 0.29)], (0, 0, 2.2), glass("window glass"), sides=6, caps=False)
        m.rod(0.12, 0.03, (0, 0, 2.2), black, sides=6)
        m.rod(0.035, 0.16, (0, 0, 2.24), milk, sides=16)
    elif v == 1:
        m.rod(0.055, 0.78, (0, 0, 0), black, sides=24)
        m.rod(0.05, 0.13, (0, 0, 0.78), milk, sides=24)
        m.rod(0.062, 0.03, (0, 0, 0.91), black, sides=24)
        m.rod(0.085, 0.012, (0, 0, 0), black, sides=24)
    else:
        pole = plain("zinc", (0.4, 0.42, 0.43), 0.5, 1.0)
        m.rod(0.045, 3.6, (0, 0, 0), pole, sides=20)
        m.box((0.24, 0.24, 0.02), (0, 0, 0), pole, 0.003)
        m.box((0.75, 0.04, 0.04), (0, 0, 3.52), pole, 0.003)
        for s in (-1, 1):
            m.box((0.3, 0.07, 0.22), (s * 0.27, -0.06, 3.3), black, 0.01, turn=(28, 0, s * 14))
            m.box((0.27, 0.006, 0.19), (s * 0.27 - s * 0.006, -0.097, 3.295), plain("led field", (0.75, 0.7, 0.45), 0.5, glow=60.0), 0, turn=(28, 0, s * 14))
