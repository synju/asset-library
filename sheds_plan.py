"""Where a garage, a garden shed, cars and a trailer stand on a plot, and what is in them. sheds.py and
outbuildings.py draw them. All in the plot's directions: its gate is in front, at the low end of y.

room.sheds has an entry for each place one can fly into: its box inside, how high it is under the eaves
and at the top, and how much of its walls is open.
"""

import math
from types import SimpleNamespace

import roofs

HIGH = 2.7                                        # of a garage: the lower of the two heights walls have
SKIN = 0.10
BAY = (2.5, 2.15)                                 # as in sheds.py
SHED_DOOR = (0.84, 1.9)
LEVEL = -0.012
WINDOWS = 7                                       # how many ways "Car windows" has them open, see cars.py
TURN = {0: 0, 1: -90, 2: 180, 3: 90}              # a thing's back to that side


def real(plot, side):
    """That side, in the room's directions."""
    return (side - plot.quarters) % 4


def spot_on(plot, side, x, y):
    """How far along a wall on that side a place is, in the room's directions."""
    return roofs.turned(x, y, plot.quarters)[real(plot, side) % 2]


def fill(plot, box, door, wishes, hung, taken):
    """Puts things along the walls inside. door: the side that is left free. wishes: (name, shape). hung: (name, shape, height)."""
    rng, room = plot.rng, plot.room
    sides = [side for side in range(4) if side != door]
    for name, v, z in hung:
        part = room.parts.parts[room.parts.number[name, v, ()]]
        low, high = part["low"], part["high"]
        for _ in range(12):
            side = rng.choice(sides)
            a, b = (box[0], box[2]) if side % 2 == 0 else (box[1], box[3])
            if b - a < high[0] - low[0] + 0.3:
                continue
            spot = rng.uniform(a + 0.15 - min(low[0], -high[0]), b - 0.15 - max(high[0], -low[0]))
            line, deep = (box[3], box[2], box[1], box[0])[side], high[1] - low[1]
            way = 1 if side < 2 else -1
            x, y = (spot, line) if side % 2 == 0 else (line, spot)
            half = max(high[0], -low[0]) + 0.05
            ends = sorted((line, line - way * (deep + 0.05)))
            own = (spot - half, ends[0], spot + half, ends[1]) if side % 2 == 0 else (ends[0], spot - half, ends[1], spot + half)
            if any(own[0] < t[2] and own[2] > t[0] and own[1] < t[3] and own[3] > t[1] for t in taken):
                continue
            taken.append(own)
            room.put(room.new(name, v), plot.matrix(x, y, z, TURN[side]))
            break
    for name, v in wishes:
        v = room.pick(name) if v is None else v
        part = room.parts.parts[room.parts.number[name, v, ()]]
        low, high = part["low"], part["high"]
        for _ in range(25):
            side = rng.choice(sides)
            turn = TURN[side] + rng.uniform(-3, 3)
            a = math.radians(turn)
            c, s = math.cos(a), math.sin(a)
            spots = [(c * x - s * y, s * x + c * y) for x in (low[0], high[0]) for y in (low[1], high[1])]
            p, q, r, t = (pick(one[n] for one in spots) for pick in (min, max) for n in (0, 1))
            if r - p > box[2] - box[0] - 0.05 or t - q > box[3] - box[1] - 0.05:
                continue
            x, y = rng.uniform(box[0] - p, box[2] - r), rng.uniform(box[1] - q, box[3] - t)
            x, y = {0: (x, box[3] - t - 0.02), 1: (box[2] - r - 0.02, y), 2: (x, box[1] - q + 0.02), 3: (box[0] - p + 0.02, y)}[side]
            own = x + p, y + q, x + r, y + t
            if any(own[0] < k[2] and own[2] > k[0] and own[1] < k[3] and own[3] > k[1] for k in taken):
                continue
            taken.append(tuple(n + d for n, d in zip(own, (-0.04, -0.04, 0.04, 0.04))))
            room.put(room.new(name, v), plot.matrix(x, y, LEVEL + 0.0125, turn))
            break


def fence_in(plot, box, thick, high, door, ways, top):
    """What a camera cannot go through: the walls with their ways in, (from, to, height that is open), and the roof."""
    x0, y0, x1, y1 = box
    walls = [(x0, y1 - thick, x1, y1), (x1 - thick, y0, x1, y1), (x0, y0, x1, y0 + thick), (x0, y0, x0 + thick, y1)]
    rows = [(*w, -1, high) for side, w in enumerate(walls) if side != door]
    x = x0
    for a, b, open_ in sorted(ways):
        rows += [(x, y0, a, y0 + thick, -1, high), (a, y0, b, y0 + thick, open_, high)]
        x = b
    rows += [(x, y0, x1, y0 + thick, -1, high), (x0, y0, x1, y1, high, top)]
    for a, b, c, d, low, up in rows:
        if c > a and d > b and up > low:
            p, q, r, t = plot.outward((a, b, c, d))
            plot.room.blocks.append((p, q, low, r, t, up))


def garage(plot):
    """The walls, roof, doors and what is in it."""
    if not plot.garage:
        return
    rng, room, (x0, y0, x1, y1), cars = plot.rng, plot.room, plot.garage.box, plot.garage.cars
    wall = next(i for i in room.items if i.name == "Outer wall")
    same = plot.garage.annex or rng.random() < 0.6         # as the building is, or of its own
    v, look = (wall.variant, wall.look) if same else (room.pick("Outer wall"), room.new_look())
    middles = [(x0 + x1) / 2] if cars == 1 else [(x0 + x1) / 2 + s * (x1 - x0) / 4 for s in (-1, 1)]
    kind = rng.choice(("roll", "roll", "tilt", "tilt", "pair", "pair"))
    if kind == "roll":
        steps = [0.0, 0.35, 0.65, 0.97]           # openings.LIFTS
        shares = [rng.choices(steps, (0.2, 0.1, 0.25, 0.45))[0] for _ in middles]
    else:
        shares = [rng.choices((0.0, rng.uniform(0.25, 0.6), rng.uniform(0.6, 1.0)), (0.2, 0.3, 0.5))[0] for _ in middles]
    shut = max(shares) == 0
    holes = [(real(plot, 2), spot_on(plot, 2, x, y0), 0, *BAY) for x in middles]
    window = None
    if not shut and rng.random() < 0.7:
        out = [s for s in (-1, 1) if not plot.garage.annex or abs((x1 if s > 0 else x0) - (plot.house[2] if s > 0 else plot.house[0])) < 0.01]
        s, wide, tall = rng.choice(out), rng.choice((0.8, 1.1)), 0.6
        y, z = rng.uniform(y0 + 1.6, y1 - 1.2), BAY[1] - tall     # its top on one line with the doors'
        side = 1 if s > 0 else 3
        holes.append((real(plot, side), spot_on(plot, side, x1 if s > 0 else x0, y), z, wide, tall))
        window = s, round(y - (y0 + y1) / 2, 5), wide, tall, z
    ridge = not plot.garage.annex and rng.random() < 0.6
    front = real(plot, 2)
    roof = ((front + 1) % 2, math.tan(math.radians(rng.uniform(14, 26))) if cars == 1 else math.tan(math.radians(rng.uniform(12, 18))), rng.randint(2, 6), rng.uniform(0.15, 0.3)) if ridge else None
    plot.building(plot.outward(plot.garage.box), v, look, HIGH, front, holes, roof, solid=False)
    rise = roof[1] * (x1 - x0) / 2 if ridge else 0.0
    room.top = max(room.top, HIGH + rise + 0.4)
    room.cut_to_size("Garage", room.pick("Garage"), room.new_look(), plot.matrix((x0 + x1) / 2, (y0 + y1) / 2, 0.0), width=round(x1 - x0, 4), depth=round(y1 - y0, 4), high=HIGH, flat=not ridge,
                     doors=tuple((round(x - (x0 + x1) / 2, 4), kind, round(much, 3)) for x, much in zip(middles, shares)), window=window)
    if kind == "roll":
        shape, own = room.pick("Roll-up door"), room.new_look()
        for x, much in zip(middles, shares):
            for part in (0, 1 + steps.index(much)):
                room.put(room.new("Roll-up door", shape, own, part=part), plot.matrix(x, y0 + SKIN + 0.05, 0.0, 180))
    fence_in(plot, plot.garage.box, SKIN, HIGH, 2, [(x - BAY[0] / 2, x + BAY[0] / 2, much * BAY[1] if kind != "pair" else BAY[1] * (much > 0.3)) for x, much in zip(middles, shares)], HIGH + 0.25)
    inner = x0 + SKIN, y0 + SKIN, x1 - SKIN, y1 - SKIN
    space = 2 * (inner[2] - inner[0] + inner[3] - inner[1]) * HIGH + (inner[2] - inner[0]) * (inner[3] - inner[1])
    room.sheds.append(SimpleNamespace(box=plot.outward(inner), high=HIGH, top=HIGH + rise, open=(sum(shares) * BAY[0] * BAY[1] + (window[2] * window[3] if window else 0)) / space))
    for x, much in zip(middles, shares):
        high = much * BAY[1] if kind != "pair" else BAY[1] * (much > 0.3)
        if high > 0.3:
            m = plot.matrix(x, y0 + SKIN / 2, high / 2)
            room.ways.append((tuple(m[:, 3]), tuple(m[:2, 1]), (BAY[0], high)))
    if shut:                                      # nobody sees what is in it
        return
    taken = [(x - BAY[0] / 2, inner[1], x + BAY[0] / 2, inner[1] + 0.5) for x in middles]
    for x in middles:                             # a car, or an empty place that stays free to fly in
        if rng.random() < (0.45 if cars == 1 else 0.5):
            shape = room.pick("Car")
            low = room.parts.parts[room.parts.number["Car", shape, ()]]["low"]
            y = inner[3] + low[1] - rng.uniform(0.25, 0.6)
            if y + low[1] > inner[1] + 0.12:
                park(plot, shape, plot.matrix(x, y, LEVEL + 0.0005, rng.choice((0, 0, 180)) + rng.uniform(-1, 1)))
                taken.append((x + low[0] - 0.08, y + low[1] - 0.05, x - low[0] + 0.08, y - low[1] + 0.05))
                continue
        taken.append((x - 0.75, inner[1], x + 0.75, inner[3] - 1.3))
    much = min(plot.much, 1.6)
    wishes = [("Storage shelf", None), ("Tyres", None), ("Bicycle", None), ("Metal rack", None), ("Cardboard box", None), ("Toolbox", None), ("Storage shelf", None),
              ("Spare wood", 0), ("Mower", None), ("Drum", 0), ("Cardboard box", None), ("Bucket", None)]
    fill(plot, inner, 2, [w for w in wishes if rng.random() < 0.55 * much + 0.15], [("Garden tools", room.pick("Garden tools"), 1.45)] if rng.random() < 0.5 else [], taken)


def park(plot, shape, matrix):
    """A car, and the glass in its doors: all up more often than not, else one or two of them some way down."""
    room, how = plot.room, 0 if plot.rng.random() < 0.55 else plot.rng.randrange(1, WINDOWS)
    look = plot.rng.randrange(1, 10 ** 6)         # colour, dirt and age, the same for both
    room.put(room.new("Car", shape, look), matrix)
    room.put(room.new("Car windows", shape * WINDOWS + how, look), matrix)


def cars(plot):
    """On the driveway, and a trailer somewhere."""
    rng, room = plot.rng, plot.room
    if not plot.lane:
        return
    x0, y0, x1, y1 = plot.lane
    y0 = plot.box[1] + 2.2                        # not in the way of the gate
    y1 -= 1.7 if plot.garage or plot.big else 0.4
    if rng.random() < 0.6:
        shape = room.pick("Car")
        half = -room.parts.parts[room.parts.number["Car", shape, ()]]["low"][1]
        if y1 - y0 > 2 * half:
            x, y = (x0 + x1) / 2 + rng.uniform(-0.2, 0.2), rng.uniform(y0 + half, y1 - half)
            park(plot, shape, plot.matrix(x, y, LEVEL + 0.0005, rng.choice((0, 180, 180)) + rng.uniform(-3, 3)))
    if rng.random() < 0.4:
        plot.stand("Trailer", None, 0.8)


def find_shed(plot):
    """Where a shed stands: in a corner or along an edge, its door to the inside of the plot."""
    rng, (x0, y0, x1, y1) = plot.rng, plot.box
    plot.shed = None
    if rng.random() > 0.6:
        return
    for n in range(60):
        wide, deep = (rng.uniform(1.9, 3.0), rng.uniform(1.9, 4.0)) if n < 20 else (rng.uniform(1.9, 2.3), rng.uniform(1.9, 2.4))
        side = rng.choice((0, 0, 1, 3, 2))        # what its back is to
        w, d = (wide, deep) if side % 2 == 0 else (deep, wide)
        gaps = [rng.uniform(0.35, 0.7) for _ in range(2)]
        low, high = (x0 + gaps[0], x1 - gaps[0] - w) if side % 2 == 0 else (y0 + gaps[0], y1 - gaps[0] - d)
        along = rng.choice((low, high)) if rng.random() < 0.65 else rng.uniform(low, high)
        x, y = {0: (along, y1 - gaps[1] - d), 1: (x1 - gaps[1] - w, along), 2: (along, y0 + gaps[1]), 3: (x0 + gaps[1], along)}[side]
        box = x, y, x + w, y + d
        clear = {0: (x, y - 1.15, x + w, y), 1: (x - 1.15, y, x, y + d), 2: (x, y + d, x + w, y + d + 1.15), 3: (x + w, y, x + w + 1.15, y + d)}[side]
        whole = min(box[0], clear[0]), min(box[1], clear[1]), max(box[2], clear[2]), max(box[3], clear[3])
        if plot.free(whole, 0.2):
            plot.shed = SimpleNamespace(box=box, side=side, wide=wide, deep=deep, door=rng.uniform(-1, 1) * (wide / 2 - 0.6), way=rng.choice((-1, 1)))
            plot.taken += [(box[0] - 0.2, box[1] - 0.2, box[2] + 0.2, box[3] + 0.2), clear]
            plot.built.append(box)
            return


def way_to(plot):
    """A path from the shed's door to the nearest path or driveway, with one corner. Nothing when a building is in the way."""
    one, half = plot.shed, 0.42
    middle = (one.box[0] + one.box[2]) / 2, (one.box[1] + one.box[3]) / 2
    p, q = roofs.turned(one.door, -one.deep / 2, {0: 0, 1: 3, 2: 2, 3: 1}[one.side])
    x, y = middle[0] + p, middle[1] + q
    out = {0: (0, -1), 1: (-1, 0), 2: (0, 1), 3: (1, 0)}[one.side]
    found = []
    for a, b, c, d in (*plot.ways, *plot.drives):
        for u, v in ((min(max(x, a + half), c - half), min(max(y, b + half), d - half)), ((a + c) / 2, (b + d) / 2)):
            for corner in ((x, v), (u, y)):
                legs = []
                for (e, f), (g, h) in (((x, y), corner), (corner, (u, v))):
                    if abs(e - g) + abs(f - h) > 0.05:
                        legs.append((min(e, g) - half * (e == g or legs != []), min(f, h) - half * (f == h or legs != []), max(e, g) + half * (e == g or legs != []), max(f, h) + half * (f == h or legs != [])))
                first = corner if corner != (x, y) else (u, v)
                if (first[0] - x) * out[0] + (first[1] - y) * out[1] < 0.4 or abs((first[0] - x) * out[1]) + abs((first[1] - y) * out[0]) > 0.05:
                    continue                      # it starts straight ahead of the door
                if any(l[0] < k[2] + 0.4 and l[2] > k[0] - 0.4 and l[1] < k[3] + 0.4 and l[3] > k[1] - 0.4 for l in legs for k in plot.built if k is not one.box) or any(l[0] < plot.box[0] + 0.2 or l[1] < plot.box[1] + 0.2 or l[2] > plot.box[2] - 0.2 or l[3] > plot.box[3] - 0.2 for l in legs):
                    continue
                found.append((abs(x - u) + abs(y - v), legs))
    return min(found)[1] if found else []


def shed(plot):
    """The shed itself, and what is in it."""
    if not plot.shed:
        return
    rng, room, one = plot.rng, plot.room, plot.shed
    box, side, wide, deep, door, way = one.box, one.side, one.wide, one.deep, one.door, one.way
    v, kind = room.pick("Shed"), rng.choice(("gable", "gable", "lean"))
    slope, high = (rng.uniform(0.3, 0.55) if kind == "gable" else rng.uniform(0.1, 0.18)), 2.1
    much = rng.choices((0.0, rng.uniform(25, 60), rng.uniform(60, 125)), (0.12, 0.33, 0.55))[0]
    window = None
    if v != 1 and rng.random() < 0.6:
        window = rng.choice((-1, 1)), round(rng.uniform(-1, 1) * (deep / 2 - 0.7), 4)
    turn = TURN[side]
    where = plot.matrix((box[0] + box[2]) / 2, (box[1] + box[3]) / 2, 0.0, turn)
    room.cut_to_size("Shed", v, room.new_look(), where, width=round(wide, 4), depth=round(deep, 4), high=high, roof=(kind, round(slope, 4)), door=round(door, 4), way=way, much=round(much, 2), window=window)
    rise = slope * wide * (0.5 if kind == "gable" else 1.0)
    # inside, worked out as if its door were in front, and turned like it
    middle = ((box[0] + box[2]) / 2, (box[1] + box[3]) / 2)
    skin = 0.075 if v == 0 else 0.05
    inner = -wide / 2 + skin, -deep / 2 + skin, wide / 2 - skin, deep / 2 - skin

    class Inside:                                 # the same calls, from the shed's own middle
        rng, room = plot.rng, plot.room

        @staticmethod
        def matrix(x, y, z=LEVEL, degrees=0.0):
            p, q = roofs.turned(x, y, {0: 0, 90: 1, 180: 2, -90: 3}[turn])
            return plot.matrix(middle[0] + p, middle[1] + q, z, degrees + turn)

        @staticmethod
        def outward(one):
            a, b, c, d = roofs.turned_box(one, {0: 0, 90: 1, 180: 2, -90: 3}[turn])
            return plot.outward((a + middle[0], b + middle[1], c + middle[0], d + middle[1]))
    dw, dh = SHED_DOOR
    fence_in(Inside, (-wide / 2, -deep / 2, wide / 2, deep / 2), 0.04, high, 2, [(door - dw / 2, door + dw / 2, dh * (much > 30))], high + rise)
    space = 2 * (wide + deep) * high + wide * deep
    room.sheds.append(SimpleNamespace(box=Inside.outward(inner), high=high, top=high + rise, open=(dw * dh * math.sin(math.radians(min(much, 90))) + (0.33 if window else 0)) / space))
    if much > 30:
        m = Inside.matrix(door, -deep / 2, dh / 2)
        room.ways.append((tuple(m[:, 3]), tuple(m[:2, 1]), (dw, dh)))
    if much == 0 and not window:
        return
    # the way in stays free, and some space to turn round
    taken = [(door - 0.5, inner[1], door + 0.5, inner[1] + min(1.0, deep * 0.45)), (min(door, 0) - 0.3, inner[1], max(door, 0) + 0.3, deep / 2 - 0.75)]
    busy = min(plot.much, 1.6)
    wishes = [("Storage shelf", rng.choice((1, 2))), ("Mower", None), ("Soil bags", None), ("Plant pots", None), ("Wheelbarrow", None), ("Watering can", None), ("Bucket", None), ("Spare wood", 0), ("Plant pots", None), ("Tyres", 0)]
    hung = [("Garden tools", room.pick("Garden tools"), 1.4)] + ([("Hose", 0, 1.2)] if rng.random() < 0.3 else [])
    fill(Inside, inner, 2, [w for w in wishes if rng.random() < 0.5 * busy + 0.25], hung, taken)
