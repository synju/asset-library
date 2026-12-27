"""Trailers of our own design. Their middle is at the origin, on the ground, their hitch at -y. The cars are in cars.py."""

import math

from mathutils import Matrix, Vector

import wheels
from bench_items import svg, words
from kit import art, black_plastic, dark_steel, glass, model, old_wood, paint, plain, scan, steel

def plate(m, name, text, x, y, z, back=False):
    m.box((0.44, 0.012, 0.115), (x, y, z), black_plastic(), 0.003)
    picture = art(f"plate {name}", svg(440, 110, '<rect width="440" height="110" rx="8" fill="#ece9da"/><rect x="5" y="5" width="430" height="100" rx="6" fill="none" stroke="#222" stroke-width="4"/>' + words(220, 80, 74, text, "#1b1b1b")), rough=0.4)
    m.card(0.43, 0.105, (x, y + (0.0065 if back else -0.0065), z + 0.0575), picture, (90, 0, 180) if back else (90, 0, 0))


@model("Trailer", 2, "floor")
def trailer(m, v):
    """Hitch at -y, resting on its little wheel."""
    iron, long, wide = plain("zinc", (0.4, 0.42, 0.43), 0.5, 1.0), (2.05, 2.5)[v], (1.15, 1.3)[v]
    y, floor, r = 0.45, 0.46, 0.254
    front, back = y - long / 2, y + long / 2
    for s in (-1, 1):
        m.box((0.05, long, 0.07), (s * (wide / 2 - 0.03), y, floor - 0.07), iron, 0.003)
        m.tube([(s * (wide / 2 - 0.06), front + 0.35, floor - 0.1), (0.03 * s, front - 0.75, floor - 0.1)], 0.026, iron, 12, smooth=False)
        wheels.wheel(m, (s * (wide / 2 + 0.13), y + 0.12, r), (145, 70, 12), "steel" if v else "van", s, 4, 0.6 * s, drum=True)
        guard = [(y + 0.12 + 0.34 * math.cos(a), r + 0.34 * math.sin(a)) for a in (math.radians(8 + 164 * k / 14) for k in range(15))]
        for (p, q), (p1, q1) in zip(guard, guard[1:]):
            m.box((0.2, math.hypot(p1 - p, q1 - q) + 0.004, 0.006), (s * (wide / 2 + 0.13), (p + p1) / 2, (q + q1) / 2 - 0.003), black_plastic(), 0, turn=(math.degrees(math.atan2(q1 - q, p1 - p)), 0, 0))
        m.box((0.16, 0.035, 0.1), (s * (wide / 2 - 0.05), back + 0.03, floor - 0.1), plain("tail lamp", (0.42, 0.012, 0.01), 0.12, coat=1.0), 0.008)
        m.rod(0.028, 0.008, (s * (wide / 2 + 0.005), front + 0.2, floor - 0.03), plain("indicator", (0.62, 0.2, 0.01), 0.2), "x", sides=18)
    for k in range(4):
        m.box((wide - 0.06, 0.04, 0.05), (0, front + 0.05 + k * (long - 0.1) / 3, floor - 0.06), iron, 0.002)
    m.rod(0.026, wide + 0.1, (0, y + 0.12, r), dark_steel(), "x", sides=14)
    m.box((wide - 0.01, long, 0.015), (0, y, floor), scan("plywood", 0.9, value=0.8) if v == 0 else scan("metal_plate", 0.5, saturation=0.25, value=1.3, metal=0.8), 0.001)
    m.box((0.09, 0.5, 0.06), (0, front - 0.78, floor - 0.13), iron, 0.004)              # the hitch
    m.box((0.1, 0.2, 0.09), (0, front - 1.0, floor - 0.14), dark_steel(), 0.02)
    m.tube([(0, front - 0.92, floor - 0.02), (0, front - 0.72, floor + 0.09)], 0.012, plain("tap red", (0.5, 0.02, 0.015), 0.4), 10, smooth=False)
    m.rod(0.022, 0.62, (0.1, front - 0.62, 0.11), iron, sides=14)         # the little wheel
    m.rod(0.1, 0.045, (0.1, front - 0.62, 0.1), plain("tyre", (0.02, 0.02, 0.021), 0.78, bump=0.2), "x", sides=26)
    m.tube([(0.1, front - 0.62, 0.72), (0.2, front - 0.62, 0.74), (0.2, front - 0.62, 0.82)], 0.008, iron, 8, smooth=False)
    plate(m, "trailer", "TRD 056", 0, back + 0.022, floor - 0.12, back=True)
    if v == 0:                                    # a box with plywood sides and a load
        side = scan("plywood", 0.9, value=1.05)
        for s in (-1, 1):
            m.box((0.018, long, 0.38), (s * (wide / 2 - 0.009), y, floor + 0.015), side, 0.001)
            m.box((0.03, long + 0.02, 0.03), (s * (wide / 2 - 0.009), y, floor + 0.39), iron, 0.002)
        for p in (front, back):
            m.box((wide, 0.018, 0.38), (0, p, floor + 0.015), side, 0.001)
            m.box((wide + 0.02, 0.03, 0.03), (0, p, floor + 0.39), iron, 0.002)
            for s in (-1, 1):
                m.box((0.045, 0.045, 0.4), (s * (wide / 2 - 0.002), p, floor + 0.01), iron, 0.002)
        for k, (x, turn) in enumerate(((-0.3, 4), (-0.12, -3), (0.1, 7), (0.3, 1))):
            m.box((0.14, 1.7, 0.03), (x, y + 0.03, floor + 0.02 + 0.031 * k), old_wood(), 0.003, turn=(0, 0, turn))
        m.box((0.4, 0.3, 0.26), (0.28, front + 0.28, floor + 0.15), black_plastic(), 0.03, turn=(0, 0, 12))
    else:                                         # open, with rails and a ramp
        for s in (-1, 1):
            for z in (0.2, 0.4):
                m.rod(0.015, long, (s * (wide / 2 - 0.03), y, floor + z), iron, "y", sides=12)
            for k in range(5):
                m.rod(0.015, 0.41, (s * (wide / 2 - 0.03), front + 0.02 + k * (long - 0.04) / 4, floor), iron, sides=12)
        for k in range(12):                       # the ramp stands up at the back
            m.box((wide - 0.1, 0.02, 0.02), (0, back + 0.02, floor + 0.05 + k * 0.08), iron, 0.001)
        for x in (-wide / 2 + 0.06, 0, wide / 2 - 0.06):
            m.box((0.035, 0.03, 1.0), (x, back + 0.045, floor + 0.0), iron, 0.002)
        m.rod(0.015, wide - 0.06, (0, front + 0.02, floor + 0.4), iron, "x", sides=12)
        m.tube([(-0.4, y - 0.2, floor + 0.03), (0.0, y + 0.1, floor + 0.035), (0.3, y - 0.1, floor + 0.03), (0.1, y - 0.4, floor + 0.04), (-0.3, y - 0.3, floor + 0.05)], 0.014, plain("tow rope", (0.55, 0.28, 0.02), 0.7), 8)
