"""The shape of a place, seen from above: which rooms it has, and how you get from one to
the next. plan.py puts the walls around it.

A layout is made in one corner of a sheet of paper, always the same way round, and then
turned and mirrored at random. Everything is in metres.
"""

from types import SimpleNamespace

GAP = 0.24                                        # between two rooms: a wall for each, back to back
DOORWAY = (0.94, 2.08)
KINDS = {"box": 1.0, "l-shape": 2.0, "two-rooms": 2.0, "side-rooms": 2.0, "corridor": 1.6, "divided": 2.0,
         "kitchen-side": 2.4, "back-rooms": 2.0, "hall": 2.0, "hallway": 1.6}    # and how often


def area(job, x0, y0, x1, y1, void=None):
    """void: a corner that is not part of it."""
    return SimpleNamespace(job=job, box=(x0, y0, x1, y1), void=void)


def through(x, y, along):
    """A doorway, its middle, and which way you walk through it: 0 for x, 1 for y."""
    return SimpleNamespace(at=(x, y), along=along, wide=DOORWAY[0], high=DOORWAY[1])


def box(rng, wide, deep, much):
    return [area("main", 0, 0, wide, deep)], {}


def l_shape(rng, wide, deep, much):
    wide, deep = wide + rng.uniform(0.4, 1.3) * much, deep + rng.uniform(0.5, 1.2) * much
    a, b = min(rng.uniform(0.36, 0.56) * wide, wide - 2.0), min(rng.uniform(0.36, 0.52) * deep, deep - 2.0)
    return [area("main", 0, 0, wide, deep, (wide - a, deep - b, wide, deep))], {}


def two_rooms(rng, wide, deep, much):
    job = rng.choice(("store", "store", "office", "kitchen", "bathroom"))
    w, d = rng.uniform(2.4, 3.5) * much, max(rng.uniform(0.6, 1.1) * deep, 2.3)
    if job == "bathroom":
        w, d = rng.uniform(1.25, 1.6), rng.uniform(1.95, 2.4)
    d = deep if deep - d < 0.5 else d
    x = wide + GAP
    return ([area("main", 0, 0, wide, deep), area(job, x, 0, x + w, d)],
            {"doorways": [through(wide + GAP / 2, rng.uniform(0.75, d - 0.75), 0)],
             "voids": [(wide, d, x + w, deep)] if d < deep else []})


def side_rooms(rng, wide, deep, much):
    deep = max(deep, 4.4)
    w, d, x = rng.uniform(2.2, 3.0) * much, rng.uniform(0.43, 0.57) * (deep - GAP), wide + GAP
    jobs = rng.sample(("store", "office", "kitchen"), 2)
    return ([area("main", 0, 0, wide, deep), area(jobs[0], x, 0, x + w, d), area(jobs[1], x, d + GAP, x + w, deep)],
            {"doorways": [through(wide + GAP / 2, rng.uniform(0.72, d - 0.72), 0),
                          through(wide + GAP / 2, rng.uniform(d + GAP + 0.72, deep - 0.72), 0)]})


def corridor(rng, wide, deep, much):
    wide, deep, high = min(wide, 5.5), min(deep, 4.5), rng.uniform(1.4, 1.75)
    long, y = wide + GAP + rng.uniform(2.1, 2.8) * much, high + GAP
    jobs = rng.sample(("store", "office", "kitchen"), 2)
    areas = [area("main", 0, y, wide, y + deep), area(jobs[0], wide + GAP, y, long, y + deep), area("corridor", 0, 0, long, high)]
    doorways = [through(rng.uniform(0.75, wide - 0.75), high + GAP / 2, 1), through(rng.uniform(wide + GAP + 0.72, long - 0.72), high + GAP / 2, 1)]
    voids = []
    if rng.random() < 0.55:                       # a room on the other side too
        w, d = min(rng.uniform(2.6, 3.8) * much, long - 1.2), rng.uniform(2.2, 2.8)
        x = rng.choice((0, long - w))
        areas.append(area(jobs[1], x, -GAP - d, x + w, -GAP))
        doorways.append(through(rng.uniform(x + 0.72, x + w - 0.72), -GAP / 2, 1))
        voids.append((w, -GAP - d, long, 0) if x == 0 else (0, -GAP - d, long - w, 0))
    return areas, {"doorways": doorways, "voids": voids}


def divided(rng, wide, deep, much):
    wide, deep = wide + rng.uniform(0.6, 1.6) * much, max(deep, 4.5) + rng.uniform(0, 0.7) * much
    void = None
    if rng.random() < 0.45:
        a, b = rng.uniform(1.0, 1.7), rng.uniform(0.9, 1.5)
        void = (wide - a, deep - b, wide, deep)
    stubs, side = [], rng.randrange(2)
    many = rng.choice((1, 2)) if wide > 5.6 else 1
    for n in range(many):
        x = wide * ((0.36, 0.68)[n] if many == 2 else rng.uniform(0.4, 0.6)) + rng.uniform(-0.25, 0.25)
        long = rng.uniform(0.34, 0.55) * deep
        if void:                                  # the corner is at the top right: stay clear of it
            x = min(x, void[0] - 1.1)
        if stubs and x - stubs[-1][2] < 1.2:
            continue
        low = side if n == 0 else 1 - side        # from the one wall, then from the other
        stubs.append((x - GAP / 2, 0, x + GAP / 2, long) if low else (x - GAP / 2, deep - long, x + GAP / 2, deep))
    pillars, thick = [], rng.uniform(0.16, 0.34)
    for _ in range(60):
        if len(pillars) >= 2 or (pillars and rng.random() < 0.02):
            break
        x, y = rng.uniform(1.0, wide - 1.0), rng.uniform(1.0, deep - 1.0)
        taken = [*stubs, *([void] if void else []), *((p[0], p[1], p[0], p[1]) for p in pillars)]
        if all(max(b[0] - x, x - b[2], b[1] - y, y - b[3]) > 0.95 for b in taken):
            pillars.append((x, y, thick))
    return [area("main", 0, 0, wide, deep, void)], {"stubs": stubs, "pillars": pillars}


def kitchen_side(rng, wide, deep, much):
    """A kitchen and a bathroom next to each other, both off the main room."""
    deep = max(deep, 4.6)
    bw, bd, kw = rng.uniform(1.25, 1.55), rng.uniform(1.95, 2.3), rng.uniform(2.2, 3.0) * much
    x, top = wide + GAP, deep - bd - GAP
    void = None
    if rng.random() < 0.35:                       # a corner missing on the far side
        a, b = rng.uniform(0.3, 0.45) * wide, rng.uniform(0.3, 0.45) * deep
        void = (0, deep - b, a, deep)
    return ([area("main", 0, 0, wide, deep, void), area("kitchen", x, 0, x + kw, top), area("bathroom", x, deep - bd, x + bw, deep)],
            {"doorways": [through(wide + GAP / 2, rng.uniform(0.75, top - 0.75), 0), through(wide + GAP / 2, rng.uniform(deep - bd + 0.72, deep - 0.72), 0)],
             "voids": [(x + bw, top, x + kw, deep)]})


def row(rng, jobs, x, y, long, deep):
    """Rooms next to each other from x on. The bathroom is small, the others share what is left."""
    small = rng.uniform(1.3, 1.6)
    left = long - GAP * (len(jobs) - 1) - small * ("bathroom" in jobs)
    others = [rng.uniform(0.85, 1.15) for j in jobs if j != "bathroom"]
    shares, rooms = iter(left * n / sum(others) for n in others), []
    for job in jobs:
        end = x + (small if job == "bathroom" else next(shares))
        rooms.append(area(job, x, y, end, y + deep))
        x = end + GAP
    return rooms


def back_rooms(rng, wide, deep, much):
    """Three small rooms side by side, behind the main one."""
    wide, d = max(wide, 5.75), rng.uniform(2.1, 2.7)
    jobs = rng.choice((["bathroom", "kitchen", "office"], ["bathroom", "kitchen", "store"], ["kitchen", "bathroom", "office"], ["office", "kitchen", "bathroom"]))
    rooms = row(rng, jobs, 0, deep + GAP, wide, d)
    return ([area("main", 0, 0, wide, deep), *rooms],
            {"doorways": [through(rng.uniform(r.box[0] + 0.66, r.box[2] - 0.66), deep + GAP / 2, 1) for r in rooms]})


def hall(rng, wide, deep, much):
    """A short hall beside the main room, with small rooms on both sides of it."""
    long, high = rng.uniform(4.2, 5.0) * much, rng.uniform(1.3, 1.55)
    low, up = rng.uniform(2.4, 3.0), rng.uniform(2.1, 2.6)
    y = low + GAP
    top = y + high + GAP
    whole = max(top + up, deep)
    start = rng.uniform(max(0, y + high + 0.1 - deep), min(whole - deep, y - 0.1))      # of the main room: the hall comes out in it
    start = 0 if start < 0.5 else whole - deep if whole - deep - start < 0.5 else start
    x = wide + GAP
    jobs = ["kitchen", "bathroom"]
    rng.shuffle(jobs)
    above, below = row(rng, jobs, x, top, long, whole - top), area(rng.choice(("office", "office", "store")), x, 0, x + long, low)
    ways = [through(wide + GAP / 2, y + high / 2, 0), through(rng.uniform(x + 0.72, x + long - 0.72), y - GAP / 2, 1),
            *(through(rng.uniform(r.box[0] + 0.66, r.box[2] - 0.66), top - GAP / 2, 1) for r in above)]
    voids = [v for v, gap in (((0, 0, wide, start), start), ((0, start + deep, wide, whole), whole - start - deep)) if gap > 0.01]
    return [area("main", 0, start, wide, start + deep), area("corridor", x, y, x + long, y + high), below, *above], {"doorways": ways, "voids": voids}


def hallway(rng, wide, deep, much):
    """A long hall: the main room and an office on one side, kitchen and bathroom on the other."""
    wide, deep, high = min(wide, 5.5), min(deep, 4.5), rng.uniform(1.35, 1.7)
    long, y = wide + GAP + rng.uniform(2.3, 3.0) * much, high + GAP
    w, d = rng.uniform(4.2, 4.9), rng.uniform(2.1, 2.6)
    x = rng.choice((0, long - w))
    jobs = ["kitchen", "bathroom"]
    rng.shuffle(jobs)
    below = row(rng, jobs, x, -GAP - d, w, d)
    areas = [area("main", 0, y, wide, y + deep), area(rng.choice(("office", "office", "store")), wide + GAP, y, long, y + deep), area("corridor", 0, 0, long, high), *below]
    ways = [through(rng.uniform(0.75, wide - 0.75), high + GAP / 2, 1), through(rng.uniform(wide + GAP + 0.72, long - 0.72), high + GAP / 2, 1),
            *(through(rng.uniform(r.box[0] + 0.66, r.box[2] - 0.66), -GAP / 2, 1) for r in below)]
    return areas, {"doorways": ways, "voids": [(w, -GAP - d, long, 0) if x == 0 else (0, -GAP - d, long - w, 0)]}


def around(box, gaps):
    """What is left of a rectangle (x, y, x, y) without some others, as rectangles."""
    x0, y0, x1, y1 = box
    xs = sorted({x0, x1, *(x for g in gaps for x in (g[0], g[2]) if x0 < x < x1)})
    left, open_ = [], {}                          # open_: strips that may go on in the next column
    for a, b in zip(xs, xs[1:]):
        spans, y = [], y0
        for low, high in sorted((g[1], g[3]) for g in gaps if g[0] < (a + b) / 2 < g[2]):
            if low > y + 1e-9:
                spans.append((y, min(low, y1)))
            y = max(y, high)
        if y < y1 - 1e-9:
            spans.append((y, y1))
        left += [(start, c, a, d) for (c, d), start in open_.items() if (c, d) not in spans]
        open_ = {span: open_.get(span, a) for span in spans if span[1] - span[0] > 1e-9}
    return left + [(start, c, x1, d) for (c, d), start in open_.items()]


def rooms_of(where):
    """The rectangles a room is made of: two when a corner of it is missing."""
    return around(where.box, [where.void] if where.void else [])


def outline(boxes, out):
    """All those rectangles, each larger by out, as one shape: (rectangles that do not overlap, its
    edges). An edge: the way it faces (0 to +y, 1 to +x, 2 to -y, 3 to -x), where it is, from,
    to, and for both ends whether the shape goes on there round an inner corner."""
    grown = [(a - out, b - out, c + out, d + out) for a, b, c, d in boxes]
    xs, ys = (sorted({round(g[n + k], 5) for g in grown for k in (0, 2)}) for n in (0, 1))
    whole = (xs[0], ys[0], xs[-1], ys[-1])

    def inside(x, y):
        return any(a < x < c and b < y < d for a, b, c, d in grown)
    edges, tiny = [], 1e-4
    for side, lines, spans in ((0, ys, xs), (1, xs, ys), (2, ys, xs), (3, xs, ys)):
        way = 1 if side < 2 else -1

        def at(line, along, off):
            return (along, line + off * way) if side % 2 == 0 else (line + off * way, along)
        for line in lines:
            start = None
            for a, b in [*zip(spans, spans[1:]), (spans[-1], spans[-1] + 1)]:
                edge = inside(*at(line, (a + b) / 2, -tiny)) and not inside(*at(line, (a + b) / 2, tiny))
                if edge and start is None:
                    start = a
                elif not edge and start is not None:
                    edges.append((side, line, start, a, inside(*at(line, start - tiny, tiny)), inside(*at(line, a + tiny, tiny))))
                    start = None
    return around(whole, around(whole, grown)), edges


def draw(rng, kind, wide, deep, size=None):
    """kind: one of KINDS. size: "small", "large" or None."""
    much = {"small": 0.88, "large": 1.12}.get(size, 1.0)
    areas, more = {"box": box, "l-shape": l_shape, "two-rooms": two_rooms, "side-rooms": side_rooms, "corridor": corridor,
                   "divided": divided, "kitchen-side": kitchen_side, "back-rooms": back_rooms, "hall": hall, "hallway": hallway}[kind](rng, wide, deep, much)
    doorways, voids, stubs, pillars = (more.get(name, []) for name in ("doorways", "voids", "stubs", "pillars"))
    boxes = [a.box for a in areas]
    low, high = [min(b[n] for b in boxes) for n in (0, 1)], [max(b[n + 2] for b in boxes) for n in (0, 1)]
    middle = [(a + b) / 2 for a, b in zip(low, high)]
    flip, swap = [rng.choice((-1, 1)) for _ in range(2)], rng.random() < 0.5

    def spot(x, y):
        x, y = (x - middle[0]) * flip[0], (y - middle[1]) * flip[1]
        return (y, x) if swap else (x, y)

    def turned(b):
        (a, c), (d, e) = spot(*b[:2]), spot(*b[2:])
        return min(a, d), min(c, e), max(a, d), max(c, e)

    for a in areas:
        a.box, a.void = turned(a.box), a.void and turned(a.void)
    for d in doorways:
        d.at, d.along = spot(*d.at), 1 - d.along if swap else d.along
    size = [b - a for a, b in zip(low, high)]
    return SimpleNamespace(kind=kind, areas=areas, doorways=doorways, voids=[turned(v) for v in voids], stubs=[turned(s) for s in stubs],
                           pillars=[(*spot(x, y), thick) for x, y, thick in pillars], wide=size[swap], deep=size[1 - swap])
