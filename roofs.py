"""The shapes of roofs, for a building of any outline, and the sizes of fences: only numbers, no models.

One plane, or two that meet in a ridge, lie over the whole building, and what is not building is
left out. A roof is worked out with its slopes along y; the building is turned to fit.

A shape is (kind, slope, low, high): kind "flat", "lean" (rises from low to high) or "gable" (rises
from both to the middle). low and high are where the walls' faces are.
"""

import math

PANEL = 2.0                                       # metres: the length fences come in
LEAF = 1.6                                        # how wide a gate is saved
FENCES = ("boards", "pickets", "slats", "old boards", "sheets", "palisade", "railings", "mesh", "panels", "stones", "tall slats", "bars")


def rise(shape, y):
    """How much higher the underside is there than where the lowest wall meets it."""
    kind, slope, low, high = shape
    return slope * {"flat": 0.0, "lean": y - low, "gable": min(y - low, high - y)}[kind]


def halves(shape, y0, y1):
    """The parts of a stretch that lie on one plane each."""
    middle = (shape[2] + shape[3]) / 2
    return [(y0, middle), (middle, y1)] if shape[0] == "gable" and y0 < middle - 1e-6 and y1 > middle + 1e-6 else [(y0, y1)]


def turned(x, y, quarters):
    """A spot, turned a number of quarters to the left."""
    for _ in range(quarters % 4):
        x, y = -y, x
    return x, y


def turned_box(box, quarters):
    a, b = turned(*box[:2], quarters), turned(*box[2:], quarters)
    return min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])


def slant(y0, z0, y1, z1):
    """(degrees, length) of a line that goes from one to the other."""
    return math.degrees(math.atan2(z1 - z0, y1 - y0)), math.hypot(y1 - y0, z1 - z0)
