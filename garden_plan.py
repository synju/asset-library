"""What grows on a plot: how much of it is garden, how well that is kept, and where everything goes.
In the plot's directions, like sheds_plan.py. The plants themselves are in plants.py.

share: 0 for a bare yard, 1 where all that is not built or driven on is garden. kept: "neat", "lived in" or "overgrown".
"""

import math
from types import SimpleNamespace

import layouts
import roofs
import yard
from plots import LEVEL

HEDGE = 1.5, 1.2                                  # as in plants.py: how long and high a piece is
BROAD, SLIM = (0, 1), (2, 5, 7)                   # trees: the large ones, those that need little space
LOW, UPRIGHT = (0, 1, 2, 5, 6, 9), (3, 4, 7, 8)   # weeds
GARDENS = "bare", "part", "garden"                # how much of a plot is garden
GRASS = {"neat": 0.03, "lived in": 0.05, "overgrown": 0.085}         # metres: how high a lawn stands


def choose(plot):
    """A workshop is more often a bare yard. The room's garden can be "bare", "part" or "garden", its upkeep "neat", "lived-in" or "overgrown"."""
    rng, room = plot.rng, plot.room
    shares = 0.0, rng.uniform(0.2, 0.55), rng.uniform(0.7, 1.0)
    share = rng.choices(shares, (0.4, 0.34, 0.26))[0]
    share = dict(zip(GARDENS, shares)).get(room.garden, share)
    kept = rng.choices(("neat", "lived in", "overgrown"), {"tidy": (0.7, 0.3, 0), "messy": (0, 0.45, 0.55)}.get(plot.room.clutter, (0.35, 0.4, 0.25)))[0]
    kept = {"lived-in": "lived in"}.get(room.upkeep, room.upkeep or kept)
    return SimpleNamespace(share=share, kept=kept, lawns=[], beds=[], patio=None, all=share > 0.65, looks=[plot.room.new_look() for _ in range(5)])


def outside(box, area):
    """Is it in there?"""
    return area[0] <= box[0] and area[1] <= box[1] and area[2] >= box[2] and area[3] >= box[3]


def apart(p, q):
    """Do these boxes not touch?"""
    return p[0] >= q[2] or p[2] <= q[0] or p[1] >= q[3] or p[3] <= q[1]


def far(x, y, box):
    return math.hypot(max(box[0] - x, 0, x - box[2]), max(box[1] - y, 0, y - box[3]))


# ------------------------------------------------------------------ ground

def lawns(plot):
    """Which parts of the plot are grass."""
    g, rng, (x0, y0, x1, y1), (a, b, c, d) = plot.garden, plot.rng, plot.box, plot.house
    if g.all:
        g.lawns = [plot.box]
        return
    if not g.share:
        return
    gap = rng.choice((0.0, 0.7, 1.1))             # a strip of the yard may run along the building
    parts = [(x0, y0, x1, b - gap), (x0, d + gap, x1, y1), (x0, b - gap, a - gap, d + gap), (c + gap, b - gap, x1, d + gap)]
    parts = [p for p in parts if p[2] - p[0] > 1.5 and p[3] - p[1] > 1.5]
    size = lambda p: (p[2] - p[0]) * (p[3] - p[1])                          # noqa: E731
    want = g.share * sum(size(p) for p in parts)
    rng.shuffle(parts)
    for part in sorted(parts, key=lambda p: -size(p) * rng.uniform(0.5, 1.5)):
        if want <= 1:
            break
        g.lawns.append(part)
        want -= size(part)


def runs(low, high, good, step=0.2):
    """Where along an edge something fits: (from, to)."""
    found, start, at = [], None, low
    while at < high + step:
        fits = at + step <= high and good(at, at + step)
        if fits and start is None:
            start = at
        if not fits and start is not None:
            found.append((start, at))
            start = None
        at += step
    return found


def beds(plot, faces):
    """Along the edges and against the walls: (box, which way is its back)."""
    g, rng, (x0, y0, x1, y1) = plot.garden, plot.rng, plot.box
    if not g.share:
        return
    for side in range(4):
        if rng.random() > 0.35 + 0.4 * g.share:
            continue
        line, low, high = ((y1, x0, x1), (x1, y0, y1), (y0, x0, x1), (x0, y0, y1))[side]
        way, deep = -1 if side < 2 else 1, rng.uniform(0.6, 1.15)

        def box(p, q):
            ends = sorted((line, line + way * deep))
            return (p, ends[0], q, ends[1]) if side % 2 == 0 else (ends[0], p, ends[1], q)
        for p, q in runs(low, high, lambda p, q: plot.free(box(p, q), -0.1) and all(apart(box(p, q), b) for b, _ in g.beds)):
            if q - p < 1.6:
                continue
            long = (q - p) * rng.uniform(0.4, 1.0) if rng.random() < 0.6 else q - p
            p = rng.uniform(p, q - long)
            g.beds.append((box(p, p + long), side))
            plot.taken.append(box(p, p + long))
    for face in faces:                            # against the building, under the windows
        if rng.random() > 0.25 + 0.45 * g.share:
            continue
        deep = rng.uniform(0.45, 0.65)

        def against(p, q):
            ends = sorted((face.line, face.line + face.way * deep))
            return plot.inward((p, ends[0], q, ends[1]) if face.side % 2 == 0 else (ends[0], p, ends[1], q))
        open_ = [*plot.ways, *plot.drives, *([plot.garage.box] if plot.garage else [])]
        for p, q in runs(*face.ends, lambda p, q: yard.free(face, p, q, 0, 0.55) and all(apart(against(p, q), b) for b in (*open_, *(b for b, _ in g.beds)))):
            if q - p > 1.0 and rng.random() < 0.75:
                g.beds.append((against(p, q), (face.side + plot.quarters) % 4 ^ 2))       # its back is to the wall
                face.taken.append((p, q, 0, 0.12))


def patio(plot):
    """Paved, against the building, to sit on."""
    g, rng, (a, b, c, d) = plot.garden, plot.rng, plot.house
    if rng.random() > 0.3 + 0.6 * g.share or not g.share:
        return
    others = [t for t in plot.taken if t not in plot.margin]
    options = []
    for _ in range(30):
        side, wide, deep = rng.randrange(4), rng.uniform(2.8, 4.5), rng.uniform(2.4, 3.4)
        low, high = (a, c) if side % 2 == 0 else (b, d)
        at = rng.uniform(low, max(high - wide, low + 0.1))
        box = ((at, d, at + wide, d + deep), (c, at, c + deep, at + wide), (at, b - deep, at + wide, b), (a - deep, at, a, at + wide))[side]
        if plot.free(box, 0.4, others):
            options.append((side == 2, box))
    if options:                                   # rather not on the side of the street
        g.patio = min(options, key=lambda one: one[0])[1]


def ground(plot, lay, faces, path):
    """Before the rest of the ground is laid. path: what kind the paths are."""
    g, rng = plot.garden, plot.rng
    lawns(plot)
    patio(plot)
    beds(plot, faces)
    if g.patio:
        lay(rng.choice((path, "slabs", "paving")) if path != "gravel" else rng.choice(("slabs", "paving")), [g.patio])
    lay("soil", [box for box, _ in g.beds])
    lay("lawn", g.lawns)


# ------------------------------------------------------------------ plants

def grow(plot, name, v, x, y, scale=1.0, turn=None, tall=None, look=None, z=LEVEL):
    rng, room = plot.rng, plot.room
    wide = scale * rng.uniform(0.92, 1.08), scale * rng.uniform(0.92, 1.08)
    turn = rng.uniform(0, 360) if turn is None else turn
    look = rng.choice(plot.garden.looks) if look is None else look
    return room.put(room.new(name, v, look), plot.matrix(x, y, z, turn, (*wide, tall or scale * rng.uniform(0.9, 1.12))))


def part(room, name, v):
    return room.parts.parts[room.parts.number[name, v, ()]]


def on_lawn(plot, x, y, reach=0.0):
    here = (x - reach, y - reach, x + reach, y + reach)
    return any(outside(here, box) for box in plot.garden.lawns)


def trees(plot):
    """Nowhere near enough to the building for a branch to go in, nor in a wire."""
    g, rng, room, (x0, y0, x1, y1) = plot.garden, plot.rng, plot.room, plot.box
    space = (x1 - x0) * (y1 - y0) - sum((c - a) * (d - b) for a, b, c, d in plot.built)
    many = rng.choice((0, 0, 0, 1)) if not g.share else round(g.share * space / 75 + rng.uniform(0, 1.6))
    walls = [*plot.built, *((plot.shed.box,) if plot.shed else ())]
    kinds, stood = rng.sample(range(9), 4), []
    for _ in range(min(many, 6)):
        for _ in range(60):
            v = rng.choice(kinds if rng.random() < 0.8 else SLIM)
            about = part(room, "Tree", v)
            scale = rng.uniform(0.7, 1.15)
            reach = max(abs(n) for pick in ("low", "high") for n in about[pick][:2]) * scale * 1.05
            x, y = rng.uniform(x0 + 0.7, x1 - 0.7), rng.uniform(y0 + 0.7, y1 - 0.7)
            if min(far(x, y, w) for w in walls) < reach + 0.15 or not plot.free((x - 0.35, y - 0.35, x + 0.35, y + 0.35), 0.3):
                continue
            if g.share and not on_lawn(plot, x, y, 0.3) and rng.random() < 0.85:
                continue
            if any(math.dist((x, y), (p, q)) < 0.7 * (reach + r) for p, q, r in stood):
                continue
            if any((side == 0 and y1 - y or side == 1 and x1 - x or side == 2 and y - y0 or side == 3 and x - x0) < reach + 0.1 for side in plot.neighbours):
                continue
            if any(near_line(x, y, wire) < reach + 0.2 for wire in plot.wires) and about["high"][2] * scale > 2.6:
                continue
            if any(math.dist((x, y), p) < reach + 0.3 for p in plot.masts):
                continue
            grow(plot, "Tree", v, x, y, scale)
            stood.append((x, y, reach))
            plot.taken.append((x - 0.35, y - 0.35, x + 0.35, y + 0.35))
            if g.kept != "neat" and v in (0, 1, 2, 3, 8) or rng.random() < 0.25:
                for _ in range(rng.choice((1, 2, 3))):
                    a, r = rng.uniform(0, 6.3), reach * rng.uniform(0, 0.8)
                    leaves(plot, x + r * math.cos(a), y + r * math.sin(a))
            break


def near_line(x, y, wire):
    a, b, c, d = wire
    t = max(0, min(1, ((x - a) * (c - a) + (y - b) * (d - b)) / ((c - a) ** 2 + (d - b) ** 2 + 1e-9)))
    return math.dist((x, y), (a + (c - a) * t, b + (d - b) * t))


def leaves(plot, x, y):
    v = plot.rng.randrange(4)
    r = part(plot.room, "Fallen leaves", v)["high"][0] * 1.1
    walls = [*plot.built, *((plot.shed.box,) if plot.shed else ())]
    if plot.free((x - r, y - r, x + r, y + r), 0.1, []) and min(far(x, y, w) for w in walls) > r:
        grow(plot, "Fallen leaves", v, x, y, z=LEVEL + (GRASS[plot.garden.kept] * 0.6 if on_lawn(plot, x, y) else 0.001))


def fill_beds(plot):
    """Low ones in front, taller behind."""
    g, rng, room = plot.garden, plot.rng, plot.room
    for (a, b, c, d), side in g.beds:
        kinds = rng.sample(range(10), rng.choice((1, 2, 3)))
        looks = {v: rng.choice(g.looks) for v in kinds}
        long, deep = (c - a, d - b) if side % 2 == 0 else (d - b, c - a)
        back = 1 if side < 2 else -1

        def at(u, w):
            """u: along it, w: from its front to its back, 0 to 1."""
            w = w if back > 0 else 1 - w
            return (a + u, b + w * deep) if side % 2 == 0 else (a + w * deep, b + u)
        shrub, u, bushes = rng.choice((0, 0, 1)) if deep > 0.75 else 0, 0.6, []
        while shrub and u < long - 0.6:
            v = rng.randrange(9)
            reach = max(part(room, "Bush", v)["high"][:2])
            scale = min(rng.uniform(0.6, 0.95), deep * 0.62 / reach)
            grow(plot, "Bush", v, *at(u, 0.55), scale, tall=scale * rng.uniform(1, 1.25))
            bushes.append((u, reach * scale))
            u += rng.uniform(1.3, 2.6)
        rows = max(1, round((deep - 0.15) / 0.36))
        for row in range(rows):
            u = 0.2 + rng.uniform(0, 0.15)
            v = kinds[row % len(kinds)]
            while u < long - 0.18:
                if rng.random() < 0.18:           # in groups
                    v = rng.choice(kinds)
                if all(abs(u - p) > r * 0.75 for p, r in bushes) and rng.random() < (0.93 if g.kept == "neat" else 0.7):
                    size = rng.uniform(0.7, 1.0) * (0.75 if v in (6, 7, 9) else 1)
                    grow(plot, "Flowers", v, *at(u, (row + 0.5) / rows * 0.9 + 0.04 + rng.uniform(-0.04, 0.04)), size, look=looks[v])
                u += rng.uniform(0.27, 0.42) * (1.35 if v in (6, 7, 9) else 1)
        for _ in range(int(long * {"neat": 0.1, "lived in": 1, "overgrown": 3}[g.kept])):
            grow(plot, "Weed", rng.randrange(10), *at(rng.uniform(0.1, long - 0.1), rng.uniform(0.1, 0.9)), rng.uniform(0.6, 1.1))


def seats(plot):
    g, rng = plot.garden, plot.rng
    if g.patio:
        a, b, c, d = g.patio
        x, y = (a + c) / 2, (b + d) / 2
        v = rng.choice((1, 2, 2, 0)) if min(c - a, d - b) > 2.5 else 2
        grow(plot, "Garden table", v, x, y, 1.0, rng.choice((0, 90)) + rng.uniform(-6, 6), 1.0)
        plot.taken.append(g.patio)
        for x, y in ((a + 0.35, b + 0.35), (c - 0.35, b + 0.35), (a + 0.35, d - 0.35), (c - 0.35, d - 0.35)):
            if rng.random() < 0.5 and all(far(x, y, w) > 0.32 for w in plot.built):
                grow(plot, "Potted plant", rng.randrange(8), x, y, rng.uniform(0.8, 1.05))
    elif g.share > 0.4 and rng.random() < 0.4:
        plot.stand("Garden table", rng.choice((0, 0, 1)), 0.0)


def bushes(plot):
    g, rng = plot.garden, plot.rng
    for _ in range(round(g.share * rng.uniform(1, 6) * (1.5 if g.kept == "overgrown" else 1)) + (g.kept == "overgrown") * rng.choice((0, 1, 2))):
        v, (x0, y0, x1, y1) = rng.randrange(9), plot.box
        scale = rng.uniform(0.65, 1.1)
        reach = max(abs(n) for pick in ("low", "high") for n in part(plot.room, "Bush", v)[pick][:2]) * scale * 1.05
        for _ in range(30):
            x, y = rng.uniform(x0 + reach, x1 - reach), rng.uniform(y0 + reach, y1 - reach)
            if rng.random() < 0.75:               # against the edge
                x, y = rng.choice(((x0 + reach + 0.15, y), (x1 - reach - 0.15, y), (x, y0 + reach + 0.15), (x, y1 - reach - 0.15)))
            box = x - reach, y - reach, x + reach, y + reach
            if plot.free(box) and (on_lawn(plot, x, y) or g.kept == "overgrown"):
                grow(plot, "Bush", v, x, y, scale)
                plot.taken.append(box)
                break


def on_walls(plot, faces):
    """Climbers, and pots beside the doors."""
    g, rng, room = plot.garden, plot.rng, plot.room
    much = g.share + {"neat": 0.0, "lived in": 0.15, "overgrown": 0.55}[g.kept]
    kinds = rng.sample(range(6), 2)
    for _ in range(int(much * rng.uniform(0, 4) + 0.3)):
        yard.somewhere(room, faces, "Climber", standing=True, v=rng.choice(kinds), tries=12)
    for side, line, a, b, near, face in plot.solid_faces:
        for _ in range(int(much * rng.uniform(0, 2.5) + 0.2)):
            v = rng.choice((0, 2, 5) if side not in plot.neighbours else (0, 1, 2, 3, 4, 5))
            yard.somewhere(room, [face], "Climber", standing=True, v=v, tries=6)
    for face in faces:
        for middle, _, wide, *_, in [h[:5] for h in face.holes if h[4] == "Door"]:
            if rng.random() < 0.25 + 0.5 * g.share:
                v = rng.randrange(8)
                for way in rng.choice(((-1, 1), (1,), (-1,))):
                    yard.hang(room, face, "Potted plant", middle + way * (wide / 2 + rng.uniform(0.38, 0.5)), 0, v, standing=True)


def wild(plot, faces):
    """What nobody planted: weeds at the foot of walls and edges and in cracks, long grass where nobody mows."""
    g, rng, (x0, y0, x1, y1) = plot.garden, plot.rng, plot.box
    much = {"neat": 0.12, "lived in": 0.6, "overgrown": 1.6}[g.kept]
    looks = rng.sample(g.looks, 3)

    def one(x, y, upright):
        if rng.random() < 0.35:
            grow(plot, "Long grass", rng.randrange(8), x, y, rng.uniform(0.35, 0.9) * min(1.0, 0.6 + 0.3 * much), look=looks[0])
        else:
            grow(plot, "Weed", rng.choice(UPRIGHT if rng.random() < upright else LOW), x, y, rng.uniform(0.55, 1.15), look=looks[1])
    for face in faces:
        for _ in range(int((face.ends[1] - face.ends[0]) * much * 0.7)):
            p, out = rng.uniform(*face.ends), face.line + face.way * rng.uniform(0.04, 0.2)
            if yard.free(face, p - 0.12, p + 0.12, 0, 0.5, 0.0):
                x, y = roofs.turned(*((p, out) if face.side % 2 == 0 else (out, p)), -plot.quarters)
                if all(far(x, y, w) > 0.15 for w in plot.ways):
                    one(x, y, 0.15)
    around = 2 * (x1 - x0 + y1 - y0)
    for _ in range(int(around * much * 1.1)):      # along the edges
        x, y, off = rng.uniform(x0, x1), rng.uniform(y0, y1), abs(rng.gauss(0, 0.18)) + 0.17
        x, y = rng.choice(((x0 + off, y), (x1 - off, y), (x, y0 + off), (x, y1 - off)))
        if plot.free((x - 0.08, y - 0.08, x + 0.08, y + 0.08), 0.12):
            one(x, y, 0.35 if much > 0.5 else 0.05)
    space = (x1 - x0) * (y1 - y0)
    for _ in range(int(space * much * 0.13)):      # and anywhere else, rarely where one walks
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        if plot.free((x - 0.1, y - 0.1, x + 0.1, y + 0.1), 0.2, plot.taken if rng.random() < 0.9 else [*plot.margin, *plot.built]):
            one(x, y, 0.25 if on_lawn(plot, x, y) and much > 1 else 0.0)
    if g.kept != "neat":                           # patches of long grass on the lawn
        size = sum((c - a) * (d - b) for a, b, c, d in g.lawns)
        spots = [(rng.uniform(x0, x1), rng.uniform(y0, y1), rng.uniform(0.6, 2.2)) for _ in range(6)]
        for _ in range(min(int(size * (0.35 if g.kept == "lived in" else 2.0)), 420)):
            if rng.random() < 0.7:
                p, q, r = rng.choice(spots)
                x, y = rng.gauss(p, r), rng.gauss(q, r)
            else:
                x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
            if on_lawn(plot, x, y, 0.05) and plot.free((x - 0.1, y - 0.1, x + 0.1, y + 0.1)):
                grow(plot, "Long grass", rng.randrange(8), x, y, rng.uniform(0.5, 1.0) * (0.7 if g.kept == "lived in" else 1.0), look=looks[2])


def plant(plot, faces):
    """Everything but the trees, after the things on the plot."""
    fill_beds(plot)
    bushes(plot)
    on_walls(plot, faces)
    wild(plot, faces)
    g = plot.garden
    laid = [t for t in (*plot.ways, *plot.drives, *(b for b, _ in g.beds), *([g.patio] if g.patio else ()), *plot.built, *((plot.shed.box,) if plot.shed else ()))]
    houses = layouts.outline([plot.inward(r) for r in plot.rooms_], 0.12)[0]
    plot.room.lawn = {"tall": GRASS[g.kept], "boxes": [plot.outward(p) for i, box in enumerate(g.lawns) for p in layouts.around(box, (*houses, *laid, *g.lawns[:i])) if p[2] - p[0] > 0.02 and p[3] - p[1] > 0.02]}


def hedge(plot, side, line, a, b, v, look, tall):
    """An edge that grows."""
    rng, room, long = plot.rng, plot.room, b - a
    many = max(1, round(long / HEDGE[0]))
    for n in range(many):
        spot = a + (n + 0.5) * long / many
        room.put(room.new("Hedge", v, look), plot.matrix(*plot.along(side, line, spot), LEVEL, (0, 90)[side % 2] + rng.choice((0, 180)), (long / many / HEDGE[0], 1, tall / HEDGE[1])))
