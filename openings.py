"""How doors and windows open.

Every door and window comes in parts: part 0 is what stays in the wall, the others turn on their
hinges or slide. All are drawn closed and in the same place, so a part only needs one move:

    openings.move("Window", 0, 1, 0.5)        a (4, 4) to put behind the place in the wall

Amounts go from 0, closed, to 1, as far as it goes. A roll-up door rolls up instead of moving,
so its curtain is saved at a few heights: its parts 1 and up.
"""

import math

import numpy as np

# (name, variant): for part 1 and up: "turn", a place on the hinge, its direction, degrees   or   "slide", the way and how far
SWING = ("turn", (-0.3925, 0.014, 0), (0, 0, 1), -92)            # into the room
MOVES = {
    **{("Door", v): (SWING,) for v in (0, 1, 2, 3, 4)},
    ("Door", 5): (("slide", (-0.92, 0, 0)),),
    ("Door", 7): (SWING, SWING),                                  # the lower and the upper half
    ("Window", 0): (("turn", (-0.545, 0.09, 0), (0, 0, 1), 88), ("turn", (0.545, 0.09, 0), (0, 0, 1), -88)),
    ("Window", 1): (("turn", (0, 0.06, 1.17), (1, 0, 0), 55),),
    ("Window", 2): (("turn", (-0.405, 0.09, 0), (0, 0, 1), 88),),
    ("Window", 3): (("slide", (0, 0, 0.52)),),
    ("Window", 4): (("slide", (-0.8, 0, 0)),),
    ("Window", 8): (("turn", (0, 0.075, 0.41), (1, 0, 0), 38),),
}
LIFTS = (0.0, 0.35, 0.65, 0.97)                   # how far up a roll-up door is saved
SHUTTER = 6                                       # the door that rolls up as well


def parts_of(name, variant):
    """How many parts it is in, the frame included."""
    if name == "Roll-up door" or (name, variant) == ("Door", SHUTTER):
        return 1 + len(LIFTS)
    return 1 + len(MOVES.get((name, variant), ()))


def rolls(name, variant):
    return name == "Roll-up door" or (name, variant) == ("Door", SHUTTER)


def move(name, variant, part, much):
    kind, *how = MOVES[name, variant][part - 1]
    out = np.eye(4)
    if kind == "slide":
        out[:3, 3] = much * np.array(how[0])
        return out
    at, axis, most = np.array(how[0]), np.array(how[1], float), math.radians(how[2]) * much
    x, y, z = axis
    cross = np.array(((0, -z, y), (z, 0, -x), (-y, x, 0)))
    out[:3, :3] = np.eye(3) + math.sin(most) * cross + (1 - math.cos(most)) * cross @ cross
    out[:3, 3] = at - out[:3, :3] @ at
    return out
