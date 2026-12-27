"""Where power lines, lamps on posts and a washing line go on a plot. In the plot's directions, like sheds_plan.py."""

import math

import roofs
import yard
from plots import BEYOND, LEVEL

# As in overhead.py: where wires are tied to each pole, and how far before its middle.
TIES = (((-0.62, 6.28), (-0.22, 6.28), (0.62, 6.28)), ((-0.12, 6.35), (0.12, 5.85)), ((-0.5, 6.3), (0.5, 6.3)))
AHEAD = 0.11, 0.0, 0.0
OUT = 0.16                                        # from the wall to where a wire is tied


def bow(line, t):                                 # as in lines.py
    x0, y0, z0, x1, y1, z1, sag, _ = line
    return x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t - 4 * sag * t * (1 - t)


def power(plot, faces):
    """A line along one side, just outside, and from there a wire to the building."""
    rng, room, (x0, y0, x1, y1) = plot.rng, plot.room, plot.box
    sides = [side for side in range(4) if side not in plot.neighbours]
    if not sides or rng.random() > 0.65:
        return
    side = 2 if 2 in sides and rng.random() < 0.5 else rng.choice(sides)
    low, high = (x0, x1) if side % 2 == 0 else (y0, y1)
    way = 1 if side < 2 else -1
    line = (y1, x1, y0, x0)[side] + way * rng.uniform(1.4, 2.4)
    v, apart = room.pick("Power pole"), rng.uniform(15, 19)
    for _ in range(30):                           # not in front of the gate
        first = rng.uniform(low + 1, high - 1)
        spots = [first + k * apart for k in (-2, -1, 0, 1, 2) if low - BEYOND - 6 < first + k * apart < high + BEYOND + 6]
        if side != 2 or all(abs(p - plot.gate) > plot.wide / 2 + 1.0 for p in spots):
            break
    else:
        return
    at = lambda along, off: (along, line + off) if side % 2 == 0 else (line + off, along)          # noqa: E731
    turn = 90 if side % 2 == 0 else 0             # its wires run along the edge
    look, lines = room.new_look(), []
    plot.masts = [at(p, 0) for p in spots]
    for p in spots:
        room.put(room.new("Power pole", v, look), plot.matrix(*at(p, 0), 0.0 + LEVEL, turn))
    ties = []                                     # the same for every pole: how far to the side, how high
    for x, z in TIES[v]:
        ties.append((-AHEAD[v], x, z) if side % 2 == 0 else (x, -AHEAD[v], z))
    for a, b in zip(spots, spots[1:]):
        sag = rng.uniform(0.35, 0.6)
        for dx, dy, z in ties:
            if side % 2 == 0:                     # turned a quarter: x of the pole runs along y
                p, q = (a - dx, line + dy), (b - dx, line + dy)
            else:
                p, q = (line + dx, a + dy), (line + dx, b + dy)
            lines.append((*p, z, *q, z, sag, 0.008))
    # to the building, where nothing is in between
    options = []
    for face in faces:
        for _ in range(4):
            if face.ends[1] - face.ends[0] < 1.4:
                continue
            spot, z = rng.uniform(face.ends[0] + 0.4, face.ends[1] - 0.4), room.high - 0.32
            there = (spot, face.line + face.way * OUT) if face.side % 2 == 0 else (face.line + face.way * OUT, spot)
            there = roofs.turned(*there, -plot.quarters)
            near = min(spots, key=lambda p, there=there: math.dist(at(p, 0), there))
            wire = (*at(near, 0), 5.6, *there, z, 0.02 * math.dist(at(near, 0), there), 0.007)
            out = roofs.turned(*((0, face.way) if face.side % 2 == 0 else (face.way, 0)), -plot.quarters)
            ahead = (wire[0] - wire[3]) * out[0] + (wire[1] - wire[4]) * out[1]
            if ahead < 0.35 * math.dist(wire[:2], wire[3:5]) or not yard.free(face, spot - 0.1, spot + 0.1, z - 0.5, z + 0.05):
                continue
            if all(clear(plot, bow(wire, t / 40), 0.12) for t in range(1, 39)):
                options.append((math.dist(wire[:2], wire[3:5]), wire, face, spot, z))
    if options:
        _, wire, face, spot, z = min(options, key=lambda one: one[0])
        yard.hang(room, face, "Wire bracket", spot, z, must=True)
        lines.append(wire)
    plot.wires = [(*one[:2], *one[3:5]) for one in lines]
    if lines:
        done = tuple((*plot.turned(*one[:2]), one[2], *plot.turned(*one[3:5]), *one[5:]) for one in lines)
        room.cut_to_size("Wires", 0, 0, (1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0), lines=tuple(tuple(round(float(n), 4) for n in one) for one in done))
    room.top = max(room.top, 6.9)


def clear(plot, spot, reach):
    """Is there no building there?"""
    x, y = plot.turned(*spot[:2])
    return not any(a - reach < x < d + reach and b - reach < y < e + reach and c - reach < spot[2] < f + reach for a, b, c, d, e, f in plot.room.blocks)


def posts(plot):
    """Lamps by the gate or the path, and a washing line in the open."""
    rng = plot.rng
    if rng.random() < 0.45:
        v = plot.room.pick("Yard lamp")
        many = {0: rng.choice((1, 1, 2)), 1: rng.choice((2, 3, 4)), 2: 1}[v]
        for _ in range(many):
            a, b, c, d = rng.choice(plot.ways)    # beside where one walks
            plot.stand("Yard lamp", v, 0.0 if v != 2 else 0.8, by=(rng.uniform(a, c), rng.uniform(b, d)))
    if rng.random() < 0.35:
        plot.stand("Washing line", None, 0.0, by=plot.door.at)
