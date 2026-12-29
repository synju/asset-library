"""Fences and gates for the edges of a plot.

A fence comes in lengths of PANEL metres: x runs along it, its left post at x = -PANEL / 2, its front
(-y) faces the plot. part 0 is a length, part 1 only the post, for where it ends. They may be stretched a
little to fit, and some made lower. A gate's hinge is at x = 0 and it reaches to the right.
"""

import math

from kit import (black_plastic, dark_steel, model, old_wood, paint, pine, plain, scan, steel)
from roofs import FENCES, LEAF, PANEL


def concrete(value=1.0):
    return scan("concrete_wall_008", 1.9, saturation=0.2, value=value, family="lintel")


@model("Fence", 12, "wall")
def fence(m, v, part=0):
    kind, half = FENCES[v], PANEL / 2
    wood = (scan("weathered_planks", 1.6, value=1.3, family="outer boards"), paint("picket paint", (0.62, 0.61, 0.56), 0.5, 0.9, under=(0.32, 0.21, 0.12), under_metal=0), pine())
    if kind in ("boards", "slats", "old boards", "tall slats", "pickets"):
        tall = {"boards": 1.85, "slats": 1.75, "old boards": 1.7, "tall slats": 2.0, "pickets": 1.15}[kind]
        stuff = {"boards": old_wood(), "slats": wood[2], "old boards": old_wood(), "tall slats": paint("slat paint", (0.03, 0.032, 0.036), 0.5, 0.5, under=(0.32, 0.21, 0.12), under_metal=0), "pickets": wood[1]}[kind]
        post = concrete() if kind == "boards" else stuff
        m.box((0.1, 0.1, tall + 0.18), (-half, 0.02, -0.1), post, 0.006)
        if kind != "boards":
            m.box((0.12, 0.12, 0.02), (-half, 0.02, tall + 0.08), post, 0.005)
        if part:
            return
        if kind == "pickets":
            for z in (0.3, 0.85):
                m.box((PANEL - 0.1, 0.035, 0.07), (0, 0.0, z), stuff, 0.003)
            for k in range(14):
                x = -half + 0.12 + k * (PANEL - 0.24) / 13
                m.box((0.075, 0.02, 1.0), (x, -0.028, 0.06), stuff, 0.003)
                m.shape([(-0.0375, 0), (0.0375, 0), (0, 0.07)], 0.02, (x, -0.028, 1.06), stuff, (90, 0, 0))
        elif kind == "boards":
            m.box((PANEL - 0.1, 0.04, 0.3), (0, 0.02, -0.08), concrete(0.9), 0.003)
            for z in (0.35, 1.0, 1.6):
                m.box((PANEL - 0.1, 0.04, 0.08), (0, 0.035, z), stuff, 0.003)
            for k in range(15):
                x = -half + 0.115 + k * (PANEL - 0.23) / 14
                m.box((0.14, 0.017, 1.58), (x, 0.003 - 0.012 * (k % 2), 0.22), stuff, 0.002)
            m.box((PANEL - 0.1, 0.075, 0.03), (0, 0.005, 1.8), stuff, 0.004)
        elif kind == "old boards":                # gaps, slipped and missing ones
            for z, lean in ((0.32, 0.8), (1.28, -0.9)):
                m.box((PANEL - 0.06, 0.04, 0.08), (0, 0.03, z), stuff, 0.004, turn=(0, lean, 0))
            for k in range(13):
                if k in (4, 9):
                    continue
                x, tall_ = -half + 0.13 + k * (PANEL - 0.26) / 12, 1.62 - 0.05 * (k * 5 % 4)
                m.box((0.125, 0.018, 0.9 if k == 7 else tall_), (x, 0.0, 0.02 + 0.02 * (k * 3 % 3)), stuff, 0.003, turn=(0, (1.2, -0.8, 2.6, 0.2, -1.6)[k % 5], 0))
            m.box((0.12, 0.018, 1.5), (0.52, -0.16, -0.01), stuff, 0.003, turn=(-11, 3, 0))       # one leans against it
        else:
            many, high = (9, 0.17) if kind == "slats" else (17, 0.09)
            gap = (tall - 0.08) / many
            for k in range(many):
                m.box((PANEL - 0.004, 0.02, high if kind == "slats" else 0.085), (0.002, -0.041, 0.07 + k * gap), stuff, 0.003)
            m.box((0.05, 0.05, tall), (0, 0.0, 0), stuff, 0.004)
    elif kind == "sheets":                        # corrugated iron on a frame
        iron = steel()
        m.box((0.06, 0.06, 2.05), (-half, 0.03, -0.1), iron, 0.003)
        if part:
            return
        for z in (0.35, 1.55):
            m.box((PANEL - 0.06, 0.04, 0.05), (0, 0.022, z), iron, 0.003)
        sheet = scan("corrugated_iron_02", 2.7, value=1.5, metal=0.5, family="outer sheet")
        # The second one lies on the first, and both end at the same height.
        for x in (-0.5, 0.5):
            m.box((1.06, 0.004, 1.86), (x, -0.004 * (x > 0), 0.03), sheet, 0)
        for x in (-0.85, -0.4, 0.05, 0.45, 0.9):
            for z in (0.375, 1.575):
                m.rod(0.012, 0.008, (x, -0.008, z), iron, "y", sides=10)
    elif kind == "palisade":
        iron = paint("palisade", (0.4, 0.42, 0.43), 0.45, 0.6)
        m.box((0.1, 0.06, 2.1), (-half, 0.05, -0.1), iron, 0.003)
        if part:
            return
        for z in (0.35, 1.55):
            m.box((PANEL, 0.045, 0.05), (0, 0.022, z), iron, 0.002)
        for k in range(13):
            x = -half + 0.08 + k * PANEL / 13
            for s in (-1, 1):                     # a bent strip, split into three points
                m.box((0.036, 0.004, 1.86), (x + s * 0.016, -0.008, 0.05), iron, 0, turn=(0, 0, s * 26))
                m.shape([(-0.016, 0), (0.016, 0), (s * 0.02, 0.13)], 0.004, (x + s * 0.018, -0.01, 1.91), iron, (90, 0, 0))
            m.shape([(-0.012, 0), (0.012, 0), (0, 0.17)], 0.004, (x, -0.016, 1.91), iron, (90, 0, 0))
    elif kind in ("railings", "bars"):
        iron = paint("railing", (0.03, 0.032, 0.036) if kind == "railings" else (0.05, 0.11, 0.085), 0.42, 0.7)
        tall = 1.5 if kind == "railings" else 1.8
        m.box((0.06, 0.06, tall + 0.16), (-half, 0, -0.1), iron, 0.003)
        m.box((0.075, 0.075, 0.02), (-half, 0, tall + 0.06), iron, 0.003)
        if part:
            return
        if kind == "railings":
            for z in (0.14, tall - 0.16):
                m.box((PANEL - 0.06, 0.04, 0.012), (0, 0, z), iron, 0.001)
            for k in range(16):
                x = -half + 0.12 + k * (PANEL - 0.24) / 15
                m.rod(0.008, tall - 0.08, (x, 0, 0.08), iron, sides=8)
                m.rod(0.013, 0.07, (x, 0, tall), iron, top=0.001, sides=8)
        else:                                     # welded rods with folds
            for k in range(33):
                m.box((0.005, 0.005, tall - 0.06), (-half + 0.05 + k * (PANEL - 0.1) / 32, -0.03, 0.05), iron, 0)
            for z in (0.12, 0.42, 0.72, 1.02, 1.32, 1.62):
                m.box((PANEL - 0.06, 0.007, 0.007), (0, -0.036, z), iron, 0)
                m.box((PANEL - 0.06, 0.007, 0.007), (0, -0.036, z + 0.1), iron, 0)
    elif kind == "mesh":                          # chain link with barbed wire above
        iron = plain("zinc", (0.4, 0.42, 0.43), 0.5, 1.0)
        m.rod(0.026, 2.15, (-half, 0.02, -0.1), iron, sides=14)
        m.tube([(-half, 0.02, 2.0), (-half, 0.02, 2.06), (-half, 0.22, 2.3)], 0.016, iron, 10, smooth=False)
        if part:
            return
        wire, low, high, step = plain("mesh wire", (0.34, 0.36, 0.37), 0.5, 0.9), 0.04, 1.9, 0.0915
        for way in (-1, 1):                       # 65 mm from wire to wire
            k = -math.ceil((high - low) / step)
            while k * step < PANEL:
                a = max(k * step, 0.0)
                b = min(k * step + high - low, PANEL)
                if b - a > 0.02:
                    z0, z1 = low + a - k * step, low + b - k * step
                    m.tube([(way * (a - half), way * 0.0016, z0), (way * (b - half), way * 0.0016, z1)], 0.0017, wire, 3, smooth=False)
                k += 1
        for z in (0.06, 0.98, 1.88):
            m.rod(0.002, PANEL, (0, 0.004, z), wire, "x", sides=6)
        for t in (0.35, 0.68, 1.0):
            y, z = 0.02 + 0.2 * t, 2.06 + 0.24 * t
            m.rod(0.0022, PANEL, (0, y, z), wire, "x", sides=6)
            for k in range(16):
                x = -half + 0.06 + k * 0.125
                m.tube([(x - 0.008, y - 0.014, z - 0.012), (x, y + 0.003, z), (x + 0.008, y + 0.012, z + 0.014)], 0.0016, wire, 4, smooth=False)
    elif kind == "panels":                        # concrete ones between posts
        m.box((0.14, 0.13, 2.02), (-half, 0.0, -0.1), concrete(0.95), 0.008)
        m.shape([(-0.07, 0), (0.07, 0), (0.03, 0.05), (-0.03, 0.05)], 0.13, (-half, 0, 1.92), concrete(0.95), (90, 0, 0))
        if part:
            return
        for k in range(4):
            m.box((PANEL - 0.12, 0.05, 0.446), (0, 0, k * 0.45), concrete(1.05), 0.006)
            if k == 3:
                for j in range(9):
                    m.box((0.12, 0.054, 0.2), (-0.8 + j * 0.2, 0, 1.47), concrete(0.8), 0.004)
    else:                                         # stones, laid dry
        rng = m.rng
        tall = 1.2
        if part:
            m.box((0.3, 0.46, tall + 0.05), (-half + 0.05, 0, -0.08), scan("concrete_wall_008", 1.0, saturation=0.4, value=0.75, family="wall stone"), 0.03)
            return
        z, row = -0.06, 0
        kinds = [scan("concrete_wall_008", 0.9, saturation=0.5, value=n, tint=t, family="wall stone") for n, t in ((0.8, (1, 0.93, 0.82)), (0.6, (0.95, 0.95, 1)), (1.05, (1, 0.96, 0.88)))]
        while z < tall - 0.1:
            high, x = rng.uniform(0.09, 0.17), -half - 0.06 * (row % 2)
            while x < half - 0.05:
                long = min(rng.uniform(0.14, 0.42), half - x)
                if half - x - long < 0.09:
                    long = half - x
                deep = 0.42 - 0.12 * z / tall
                m.box((long + 0.012, deep + rng.uniform(-0.05, 0.03), high + 0.014), (x + long / 2, rng.uniform(-0.015, 0.015), z), rng.choice(kinds), 0.02, turn=(rng.uniform(-3, 3), rng.uniform(-2, 2), rng.uniform(-3, 3)))
                x += long
            z += high
            row += 1
        x = -half
        while x < half - 0.04:                    # upright ones on top
            long = min(rng.uniform(0.07, 0.15), half - x)
            m.box((long, 0.33, rng.uniform(0.14, 0.2)), (x + long / 2, 0, z - 0.01), rng.choice(kinds), 0.02, turn=(0, rng.uniform(-10, 10), rng.uniform(-3, 3)))
            x += long


@model("Fence top", 2, "wall")
def fence_top(m, v):
    """On a wall or fence, as long as a length of fence. z = 0 is what it stands on."""
    half, wire = PANEL / 2, plain("mesh wire", (0.45, 0.46, 0.47), 0.35, 1.0)
    for x in (-half + 0.03, 0.0):
        m.box((0.03, 0.03, 0.36), (x, 0, -0.04), steel(), 0.002)
    if v == 0:                                    # razor wire in loops
        spots = []
        for k in range(12 * 12 + 1):
            a = 2 * math.pi * k / 12
            spots.append((-half + PANEL * k / 144, 0.2 * math.cos(a), 0.24 + 0.2 * math.sin(a)))
        m.tube(spots, 0.0022, wire, 4, smooth=False)
        for n, (x, y, z) in enumerate(spots[:-1:2]):
            m.box((0.004, 0.028, 0.012), (x, y, z - 0.006), wire, 0, turn=(n * 60 + 90, 0, 0))
    else:                                         # three barbed wires
        for z in (0.08, 0.2, 0.31):
            m.rod(0.0022, PANEL, (0, 0, z), wire, "x", sides=6)
            for k in range(16):
                x = -half + 0.06 + k * 0.125
                m.tube([(x - 0.008, -0.014, z - 0.012), (x, 0.003, z), (x + 0.008, 0.012, z + 0.014)], 0.0016, wire, 4, smooth=False)


@model("Gate", 5, "wall")
def gate(m, v):
    """One leaf, LEAF wide."""
    w = LEAF
    if v == 0:                                    # boards
        wood = old_wood()
        for k in range(12):
            x = 0.07 + k * (w - 0.1) / 12 + 0.02
            m.box((0.118, 0.02, 1.6 + 0.12 * math.sin(math.pi * (x / w) / 2)), (x + 0.02, -0.02, 0.08), wood, 0.003)
        for z in (0.25, 1.4):
            m.box((w - 0.04, 0.035, 0.1), (w / 2, 0.008, z), wood, 0.004)
        long = math.hypot(w - 0.2, 1.05)
        m.box((long, 0.034, 0.09), (w / 2, 0.008, 0.83), wood, 0.004, turn=(0, -math.degrees(math.atan2(1.05, w - 0.2)), 0))
        for z in (0.29, 1.44):
            m.box((0.55, 0.006, 0.04), (0.28, -0.033, z), dark_steel(), 0.001)
    elif v == 1:                                  # bars with points
        iron = paint("railing", (0.03, 0.032, 0.036), 0.42, 0.7)
        for x in (0.03, w - 0.03):
            m.box((0.045, 0.045, 1.75), (x, 0, 0.06), iron, 0.003)
        for z in (0.1, 0.8, 1.6):
            m.box((w - 0.08, 0.035, 0.035), (w / 2, 0, z), iron, 0.002)
        for k in range(12):
            x = 0.14 + k * (w - 0.28) / 11
            m.rod(0.008, 1.65, (x, 0, 0.12), iron, sides=8)
            m.rod(0.014, 0.08, (x, 0, 1.77), iron, top=0.001, sides=8)
        m.box((0.3, 0.05, 0.2), (w - 0.17, 0, 0.86), iron, 0.003)
    elif v == 2:                                  # sheet metal in a frame
        iron = paint("gate paint", (0.05, 0.11, 0.085), 0.45, 1.0)
        m.box((w - 0.06, 0.012, 1.66), (w / 2, -0.01, 0.12), iron, 0.001)
        for x in (0.03, w / 2, w - 0.03):
            m.box((0.05, 0.05, 1.75), (x, 0.01, 0.07), iron, 0.003)
        for z in (0.08, 0.92, 1.78):
            m.box((w - 0.05, 0.045, 0.05), (w / 2, 0.01, z), iron, 0.003)
        for k in range(1, 8):
            m.box((0.014, 0.012, 1.6), (k * w / 8, -0.018, 0.15), iron, 0.003)
    elif v == 3:                                  # tubes with mesh
        iron, wire = plain("zinc", (0.4, 0.42, 0.43), 0.5, 1.0), plain("mesh wire", (0.34, 0.36, 0.37), 0.5, 0.9)
        for x in (0.03, w - 0.03):
            m.rod(0.022, 1.75, (x, 0, 0.08), iron, sides=12)
        for z in (0.1, 0.95, 1.81):
            m.rod(0.022, w - 0.06, (w / 2, 0, z), iron, "x", sides=12)
        for k in range(1, 26):
            m.box((0.0035, 0.0035, 1.7), (k * w / 26, -0.004, 0.1), wire, 0)
        for k in range(1, 28):
            m.box((w - 0.06, 0.0035, 0.0035), (w / 2, 0.0, 0.1 + k * 0.061), wire, 0)
    else:                                         # a farm gate of planks
        wood = pine()
        for x in (0.05, w - 0.05):
            m.box((0.09, 0.05, 1.25), (x, 0.0, 0.1), wood, 0.005)
        for z in (0.16, 0.42, 0.68, 0.94, 1.2):
            m.box((w, 0.028, 0.1), (w / 2, -0.036, z), wood, 0.004)
        long = math.hypot(w - 0.2, 1.0)
        m.box((long, 0.026, 0.09), (w / 2, -0.012, 0.68), wood, 0.004, turn=(0, -math.degrees(math.atan2(1.0, w - 0.2)), 0))
        m.box((0.12, 0.03, 0.03), (w - 0.02, 0.03, 0.95), dark_steel(), 0.003)
    for z in (0.32, 1.3):                         # hinges
        m.rod(0.013, 0.09, (0.0, 0, z), dark_steel(), sides=12)


@model("Sliding gate", 2, "wall")
def sliding_gate(m, v):
    """In one piece, 3.4 m wide with its middle at x = 0, on wheels."""
    iron = paint("gate paint", ((0.03, 0.032, 0.036), (0.27, 0.285, 0.29))[v], 0.42, 0.6)
    w = 3.4
    for x in (-w / 2 + 0.03, 0, w / 2 - 0.03):
        m.box((0.05, 0.05, 1.72), (x, 0, 0.09), iron, 0.003)
    for z in (0.08, 1.8):
        m.box((w, 0.06, 0.07), (0, 0, z), iron, 0.003)
    if v == 0:
        for k in range(28):
            m.box((0.02, 0.02, 1.68), (-w / 2 + 0.1 + k * (w - 0.2) / 27, 0, 0.13), iron, 0.001)
    else:
        for k in range(11):
            m.box((w - 0.04, 0.014, 0.125), (0, -0.03, 0.18 + k * 0.147), iron, 0.002)
    for x in (-w * 0.4, w * 0.4):
        m.rod(0.05, 0.03, (x, 0, 0.05), dark_steel(), "y", sides=20)


@model("Gate post", 4, "wall")
def gate_post(m, v):
    """Its middle at x = 0."""
    if v == 0:
        m.box((0.16, 0.16, 2.0), (0, 0, -0.1), old_wood(), 0.01)
        m.shape([(-0.09, 0), (0.09, 0), (0, 0.07)], 0.18, (0, 0, 1.9), old_wood(), (90, 0, 0))
    elif v == 1:
        iron = paint("railing", (0.03, 0.032, 0.036), 0.42, 0.7)
        m.box((0.11, 0.11, 2.05), (0, 0, -0.1), iron, 0.004)
        m.box((0.13, 0.13, 0.015), (0, 0, 1.95), iron, 0.004)
        m.rod(0.045, 0.06, (0, 0, 1.96), iron, top=0.01, sides=20)
    elif v == 2:
        brick = scan("red_brick_03", 1.0, family="yard brick")
        m.box((0.4, 0.4, 2.1), (0, 0, -0.1), brick, 0)
        m.box((0.5, 0.5, 0.07), (0, 0, 2.0), concrete(), 0.01)
        m.box((0.36, 0.36, 0.06), (0, 0, 2.07), concrete(), 0.02)
    else:
        m.box((0.2, 0.2, 2.1), (0, 0, -0.1), concrete(0.95), 0.012)
        m.box((0.05, 0.06, 0.3), (0, -0.1, 1.2), black_plastic(), 0.004)
