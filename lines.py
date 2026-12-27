"""Wires and awnings, cut to size: only boxes and rods. overhead.py has the poles they hang from."""

import math

from kit import dark_steel, model, plain, steel


def bow(line, t):
    """Where a wire is, from 0 at its one end to 1 at the other. line: from x, y, z to x, y, z, how far it sags, how thick."""
    x0, y0, z0, x1, y1, z1, sag, _ = line
    return x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t - 4 * sag * t * (1 - t)


@model("Wires", 1, "room")
def wires(m, v, lines=((-4, 0, 5, 4, 0, 5, 0.4, 0.007),)):
    stuff = plain("power line", (0.02, 0.02, 0.021), 0.6)
    for line in lines:
        many = max(5, min(14, round(math.dist(line[:3], line[3:6]) / 1.1)))
        spots = [bow(line, k / many) for k in range(many + 1)]
        for a, b in zip(spots, spots[1:]):
            way = [q - p for p, q in zip(a, b)]
            long = math.hypot(*way)
            m.rod(line[7], long * 1.004, [(p + q) / 2 for p, q in zip(a, b)], stuff, bevel=0, sides=8,
                  turn=(0, math.degrees(math.acos(way[2] / long)), math.degrees(math.atan2(way[1], way[0]))))


@model("Awning", 3, "room")
def awning(m, v, width=1.6, out=1.0, drop=0.35):
    """Against a wall at y = 0, z = 0 where the cloth starts. 0 striped, 1 plain, 2 a sheet of plastic."""
    light, dark = plain("awning light", (0.7, 0.68, 0.62), 0.85, bump=0.3, grain=300), plain("awning", (0.24, 0.09, 0.05), 0.85, bump=0.3, grain=300)
    turn, long = math.degrees(math.atan2(drop, out)), math.hypot(out, drop)
    m.box((width, 0.07, 0.07), (0, -0.036, -0.02), steel(), 0.004)
    many = max(4, round(width / 0.17)) if v == 0 else 1
    cloth = plain("awning sheet", (0.5, 0.52, 0.5), 0.35) if v == 2 else dark
    for k in range(many):
        x, stuff = -width / 2 + (k + 0.5) * width / many, (light if v == 0 and k % 2 else cloth)
        m.box((width / many, long, 0.005), (x, -out / 2 - 0.02, -drop / 2 + 0.02), stuff, 0, turn=(turn, 0, 0))
        if v < 2:
            m.box((width / many, 0.005, 0.12), (x, -out - 0.022, -drop - 0.1), stuff, 0)
    m.rod(0.016, width, (0, -out - 0.015, -drop + 0.012), steel(), "x", sides=12)
    for s in (-1, 1):                             # its arms, from lower on the wall
        x, low = s * (width / 2 - 0.06), -drop - 0.12
        a, b = (-0.02, low), (-out, -drop + 0.005)
        m.rod(0.011, math.dist(a, b), (x, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2), dark_steel(), sides=10, turn=(math.degrees(math.atan2(-(b[0] - a[0]), b[1] - a[1])), 0, 0))
        m.box((0.05, 0.02, 0.12), (x, -0.01, low - 0.06), dark_steel(), 0.003)
