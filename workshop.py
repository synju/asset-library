"""What stands in a workshop, room by room: every room has a job and is filled for it.

Things are where people leave them: furniture square against the walls, with a way to walk
up to it, loose things along the walls and in the corners, a bin and a toolbox by the bench,
heavy things low and small ones high. A few break these rules, more of them in a messy place.
"""

import math

import plan

CARELESS = {"tidy": 0.04, None: 0.13, "messy": 0.24}   # how often a loose thing is just left somewhere
HEAVY, LIGHT = ("Crate", "Toolbox", "Bucket", "Power tools"), ("Jar", "Bottle", "Mug", "Hand tools")


def furnish(room):
    rng = room.rng
    messy = rng.uniform(*plan.CLUTTER[room.clutter])
    room.shell()
    main = room.areas[0]
    space = {id(a): size(a) for a in room.areas}

    beams(room, main)
    for a in room.areas:                          # lamps first: the light depends on them
        room.enter(a)
        light(room, a, space[id(a)])

    # The big things, then the way between them, and only then what lies around.
    made = {}
    for a in room.areas:
        room.goals += [room.on_wall(w.number, x, 0, 0.45)[3:8:4] for w in room.walls if w.area is a for x, *_, what, _ in w.holes if what == "Opening"]
    for a in room.areas:
        room.enter(a)
        made[id(a)] = {"main": big_main, "store": big_store, "office": big_office, "corridor": big_corridor, "kitchen": big_kitchen, "bathroom": big_bathroom}[a.job](room, a, space[id(a)])
    room.walkable(room.goals, mark=True)
    for a in room.areas:
        room.enter(a)
        walls(room, a, made[id(a)])
        {"main": rest_main, "store": rest_store, "office": rest_office, "corridor": rest_corridor, "kitchen": rest_kitchen, "bathroom": rest_bathroom}[a.job](room, a, messy, made[id(a)])


def size(a):
    def of(b):
        return (b[2] - b[0]) * (b[3] - b[1])
    return of(a.box) - (of(a.void) if a.void else 0)


# ------------------------------------------------------------ overhead
def beams(room, main):
    rng, (x0, y0, x1, y1) = room.rng, main.box
    if room.skylights or room.joists or room.under < room.high - 0.003 or main.void or room.place.stubs or room.place.pillars or rng.random() > 0.7:
        return
    for long, wide, along in ((x1 - x0, y1 - y0, 0), (y1 - y0, x1 - x0, 1)):      # they come ready made in some lengths
        length = next((w for w in plan.WIDTHS if abs(w - long) < 1e-6), None)
        if length:
            v, many, look = room.pick("Beam"), rng.choice((2, 3, 3, 4)), room.new_look()
            for n in range(many):
                off = ((n + 0.5) / many - 0.5) * wide
                x, y = (x0 + x1) / 2 + (off if along else 0), (y0 + y1) / 2 + (0 if along else off)
                turn = (0, -1, 0, x, 1, 0, 0, y) if along else (1, 0, 0, x, 0, 1, 0, y)
                room.put(room.new("Beam", v, look, length=length), (*turn, 0, 0, 1, room.high))
            return


def light(room, a, space):
    """Every room has both kinds of lamp: which of them is on depends on the time of day."""
    rng = room.rng
    for name, many in (("Strip light", max(1, round(space / 13))), ("Bare bulb", rng.choice((1, 1, 2)) if space > 14 else 1)):
        for _ in range(many):
            any(room.from_ceiling(room.new(name)) for _ in range(6))      # another shape if one is too long


def overhead(room, a, many=1):
    rng = room.rng
    long = a.box[2] - a.box[0]
    full = max((s["length"] for s in plan.sizes_of("Pipe") if s["length"] <= long - 0.05), default=None)
    if full is None:
        return
    if many > 1 and rng.random() < 0.65:
        lengths = [s["length"] for s in plan.sizes_of("Duct") if s["length"] <= long - 0.05]
        if lengths:
            room.from_ceiling(room.new("Duct", length=rng.choice((lengths[0], lengths[min(1, len(lengths) - 1)], lengths[-1]))), edge=True)
    for _ in range(rng.choice((1, 1, 2)) if many > 1 else 1):
        room.from_ceiling(room.new("Pipe", length=rng.choice((min(2.4, full), full, full))), edge=True)


# ------------------------------------------------------------ against the walls
def several(room, name, many, **where):
    return [one for one in (room.furniture(room.new(name), **where) for _ in range(many)) if one]


def big_main(room, a, space):
    rng, alone = room.rng, not any(b.job == "store" for b in room.areas)
    benches = several(room, "Workbench", 2 + (space > 22), tries=90)
    racks = several(room, "Metal rack", 2 if alone else 1, corner=0.4)
    cabinets = several(room, "Filing cabinet", rng.choice((1, 2)), corner=0.5)
    made = {"benches": benches, "racks": racks, "cabinets": cabinets}
    if not any(b.job == "kitchen" for b in room.areas) and rng.random() < 0.3:      # a kitchen corner
        made["counter"] = room.furniture(room.new("Kitchen counter", 2), 90, corner=0.8)
        if made["counter"]:
            made["fridge"] = beside(room, made["counter"], room.new("Fridge", rng.choice((1, 4, 4))), 1.5)
    if rng.random() < 0.8:
        ladder(room, racks)
    return made


def beside(room, thing, item, spread):
    """On the same wall, as close to it as there is space."""
    return room.furniture(item, 90, walls=1 << thing.wall, near=thing.along, spread=spread)


def ladder(room, racks):
    v = room.pick("Ladder")
    if v in (2, 3, 4):                            # leans on a wall, by the rack if there is one
        by = {"walls": 1 << racks[0].wall, "near": racks[0].along, "spread": 1.6} if racks and room.rng.random() < 0.6 else {"corner": 0.4}
        return room.furniture(room.new("Ladder", v), **by)
    return room.furniture(room.new("Ladder", v), corner=0.5)


def big_store(room, a, space):
    racks = several(room, "Metal rack", 2 + (space > 6.5) + (space > 9), corner=0.6)
    if room.rng.random() < 0.5:
        ladder(room, racks)
    return {"racks": racks, "cabinets": several(room, "Filing cabinet", room.rng.choice((0, 1)), corner=0.6)}


def big_office(room, a, space):
    rng = room.rng
    desks = several(room, "Desk", 1 + (space > 8), tries=90)
    if not desks:                                 # the smallest ones
        desks = [d for d in (room.furniture(room.new(*one), 90) for one in (("Desk", 4), ("Workbench", 6))) if d][:1]
    return {"benches": desks, "cases": several(room, "Bookcase", 1 + (space > 9), corner=0.6),
            "cabinets": several(room, "Filing cabinet", rng.choice((1, 1, 2)) + (space > 9), corner=0.6)}


def big_kitchen(room, a, space):
    rng, counter = room.rng, None
    for v in rng.sample((0, 1, 3, 4, 5), 5) + [2] if space > 6 else rng.sample((2, 3, 4), 3):      # leave space for a fridge
        counter = room.furniture(room.new("Kitchen counter", v), 40, corner=0.6)
        if counter:
            break
    made = {"counter": counter}
    big, small = rng.sample((0, 2, 3), 3), [1, 4]
    for v in big + small if rng.random() < 0.8 else small:
        made["fridge"] = (beside(room, counter, room.new("Fridge", v), 1.9) if counter else None) or room.furniture(room.new("Fridge", v), 30, corner=0.7)
        if made["fridge"]:
            break
    if space > 4.6:
        made["table"] = next((t for t in (room.furniture(room.new("Table", v), 40, 0.6, corner=0.3) for v in rng.sample(range(5), 5)) if t), None)
    return made


def big_bathroom(room, a, space):
    rng, made = room.rng, {}
    made["toilet"] = room.furniture(room.new("Toilet"), 120, 0.35, corner=0.5)
    if space > 3.1 and rng.random() < 0.6:
        made["shower"] = room.furniture(room.new("Shower"), 80, 0.3, corner=1.0)
    for v in [rng.randrange(5), 0, 1]:            # another one if it is too wide
        made["basin"] = room.furniture(room.new("Basin", v), 80, 0.35)
        if made["basin"]:
            break
    return made


def big_corridor(room, a, space):
    return {"cabinets": several(room, "Filing cabinet", room.rng.choice((0, 1, 1)), corner=0.7)}


def walls(room, a, made):
    """What hangs on them."""
    rng, benches = room.rng, made.get("benches", [])
    if a.job == "main":
        for bench in benches[:2]:
            room.hang(room.new("Tool board"), 1.9, 2.1, bench.wall, bench.along, 30)
    for w in room.walls:                          # a switch where you come in
        if w.area is a:
            for x, _, wide, _, what, _ in w.holes:
                if what in ("Door", "Opening") and (a.job != "corridor" or what == "Door"):
                    way = rng.choice((-1, 1))
                    any(room.hang(room.new("Light switch"), 1.2, 1.25, w.number, x + s * (wide / 2 + 0.2), 12) for s in (way, -way))
                    break
    first_on_the_wall(room, a, made)
    if a.job in ("main", "office", "kitchen") or (a.job != "bathroom" and rng.random() < 0.25):
        room.hang(room.new("Clock"), room.high - 0.55, room.high - 0.35)
    many = {"main": rng.choice((1, 2)), "store": rng.choice((1, 2)), "office": 1, "corridor": 0, "kitchen": rng.choice((0, 1)), "bathroom": rng.choice((0, 0, 1))}[a.job]
    made["shelves"] = [s for s in (room.hang(room.new("Wall shelf"), 1.45, 1.75) for _ in range(many)) if s]
    for bench in benches[:1]:                     # power by the bench
        room.hang(room.new("Wall socket"), 1.0, 1.25, bench.wall, bench.along + rng.choice((-1, 1)) * 0.9, 20)
    for _ in range(rng.choice((1, 2)) if a.job == "main" else rng.choice((0, 1))):
        room.hang(room.new("Wall socket"), 0.3, 0.45)
    if a.job != "corridor":
        room.hang(room.new("Vent"), room.high - 0.45, room.high - 0.3)
    if a.job == "main" and rng.random() < 0.4:
        room.hang(room.new("Tool board"), 1.85, 2.05)
    if a.job == "main" and rng.random() < 0.35:
        room.hang(room.new("Whiteboard"), 1.5, 1.65)


def first_on_the_wall(room, a, made):
    """What has its own place there."""
    rng, counter = room.rng, made.get("counter")
    if counter:
        for _ in range(rng.choice((1, 2)) if a.job == "kitchen" else 1):
            room.hang(room.new("Wall cupboard", None if counter.variant in (2, 5) else rng.randrange(4)), 1.42, 1.52, counter.wall, counter.along, 60, 0.7)
        room.hang(room.new("Wall socket"), 1.12, 1.25, counter.wall, counter.along, 30, 0.9)
        room.hang(room.new("Towel"), 1.25, 1.4, counter.wall, counter.along, 60, 1.5) or room.hang(room.new("Towel"), 1.3, 1.5)
    if a.job == "bathroom":
        basin, toilet = made["basin"], made["toilet"]
        if basin:
            v = rng.randrange(5)
            any(room.hang(room.new("Mirror", n), 1.22, 1.3, basin.wall, basin.along, 6, 0.02) for n in (v, 4, 1))
            room.hang(room.new("Towel"), 1.25, 1.45, basin.wall, basin.along, 40, 0.9) or room.hang(room.new("Towel"), 1.3, 1.5, tries=80)
        if toilet:
            room.hang(room.new("Toilet roll"), 0.66, 0.78, toilet.wall, toilet.along, 60, 0.5) or room.hang(room.new("Toilet roll"), 0.66, 0.78)
    if a.job == "office":
        for _ in range(rng.choice((1, 1, 2))):
            room.hang(room.new("Whiteboard"), 1.5, 1.62, tries=80)


# ------------------------------------------------------------ what lies around
def loose(room, name, bench=None, stack=True):
    """Along a wall or in a corner, by the bench if one is given. Some are just left somewhere."""
    rng, item = room.rng, room.new(name)
    if rng.random() < CARELESS[room.clutter]:
        thing = room.on_floor(item, 30, 0.2, careful=False)
    elif bench:
        thing = room.against_wall(item, 30, 1 << bench.wall, bench.along, 1.7, careless=12) or room.against_wall(item, 30, corner=0.4, careless=12)
    else:
        thing = room.against_wall(item, 40, corner=0.55, careless=9)
    if thing and stack and name in ("Crate", "Cardboard box") and rng.random() < 0.6:
        room.fill(thing, ("Cardboard box", "Cardboard box", "Toolbox", "Paint tins"), 3, ("Cardboard box", "Toolbox"))
    return thing


def scatter(room, messy, what, bench=None):
    rng = room.rng
    for name, many in what:
        for _ in range(round(many * (0.4 + 0.8 * messy) * rng.uniform(0.6, 1.4))):
            loose(room, name, bench if name in ("Bin", "Toolbox", "Power tools") else None)


def strewn(room, messy, many=2.2):
    """Light litter on the floor: it blows about in Play."""
    rng = room.rng
    for _ in range(round(many * messy * rng.uniform(0.3, 1.5))):
        name = rng.choice(("Drink can", "Drink can", "Loose paper", "Loose paper", "Packet", "Cup"))
        room.on_floor(room.new(name, rng.choice((3, 4, 4, 0, 2)) if name == "Drink can" else rng.choice((2, 3, 0)) if name == "Cup" else None), 30, 0.3, careful=False)


def seats(room, benches):
    where, _ = room.places()
    for bench in benches:                         # pulled up, or pushed back a little
        room.on_floor(room.new("Stool"), 40, near=(where[bench.piece] @ (0, -0.55, 0, 1))[:2], careful=False)


def sit(room, thing, name, off=0.0, side=0, gap=(0.02, 0.22)):
    """A chair at a table, looking at it. side: 0 its front, 1 and 3 its ends, 2 its back. off: how far along."""
    where, _ = room.places()
    item, part = room.new(name), room.parts.parts[room.number(thing)]
    low, high = part["low"], part["high"]
    deep = -room.parts.parts[room.number(item)]["low"][1]
    for _ in range(4):
        turn = room.rng.uniform(-14, 14)
        out = deep + 0.02 + room.rng.uniform(*gap) + 0.3 * abs(math.sin(math.radians(turn)))
        x, y = ((off, low[1] - out), (high[0] + out, off), (off, high[1] + out), (low[0] - out, off))[side]
        spot = where[thing.piece] @ (x, y, 0, 1)
        away = where[thing.piece][:2, :2] @ ((0, -1), (1, 0), (0, 1), (-1, 0))[side]       # the way from the table to the chair
        done = room.stand(item, spot[0], spot[1], math.degrees(math.atan2(-away[0], away[1])) + turn)
        if done:
            return done
    return None


def racked(room, racks, messy, names):
    for rack in racks:
        room.fill(rack, names, int(12 + 14 * messy), ("Cardboard box", "Crate", "Toolbox"), HEAVY, LIGHT)


def rest_main(room, a, messy, made):
    rng, benches, racks = room.rng, made["benches"], made["racks"]
    overhead(room, a, 2)
    for _ in range(rng.choice((1, 2))):
        room.from_ceiling(room.new("Hanging cable"))
    lit = benches and room.on_top(room.new("Power tools", 9), benches[0], 200, True)
    for bench in benches:
        room.on_top(room.new("Desk lamp"), bench, 60)
        room.fill(bench, ("Hand tools",) * 4 + ("Power tools",) * 3 + ("Mug", "Bottle", "Bottle", "Jar", "Jar", "Paint tins", "Toolbox", "Drink can", "Cup"), int(9 + 12 * messy), ("Toolbox",))
    racked(room, racks, messy, ("Cardboard box",) * 3 + ("Crate", "Crate", "Toolbox", "Paint tins", "Paint tins", "Bucket", "Bottle", "Jar", "Power tools"))
    for shelf in made["shelves"]:
        room.fill(shelf, ("Jar", "Jar", "Bottle", "Paint tins", "Mug", "Hand tools"), int(5 + 6 * messy))
    for cabinet in made["cabinets"]:
        room.fill(cabinet, ("Cardboard box", "Mug", "Toolbox", "Desk lamp", "Bottle", "Power tools"), int(2 + 3 * messy), ("Cardboard box", "Toolbox"))
    if rng.random() < 0.75:                       # in front of a bench, or somewhere
        where, _ = room.places()
        near = (where[benches[0].piece] @ (0, -0.75, 0, 1))[:2] if benches and rng.random() < 0.6 else None
        room.on_floor(room.new("Mat"), 30, 0.0, near, careful=False)
    seats(room, benches[:2])
    on_the_counter(room, made, messy)
    alone = not any(b.job == "store" for b in room.areas)
    scatter(room, messy, (("Bin", 2), ("Toolbox", 2), ("Crate", 2 + alone), ("Cardboard box", 3 + alone), ("Bucket", 2), ("Paint tins", 1), ("Power tools", 1)), benches[0] if benches else None)
    for _ in range(round(1.5 * messy * rng.uniform(0.6, 1.4))):
        room.on_floor(room.new("Floor cable"), 40, careful=False)
    strewn(room, messy, 3)
    if not lit:                                   # by every time of day, as only that changes
        room.on_floor(room.new("Power tools", 9), 200, 0, careful=False)


def rest_store(room, a, messy, made):
    racked(room, made["racks"], messy, ("Cardboard box",) * 4 + ("Crate", "Crate", "Paint tins", "Paint tins", "Paint tins", "Bucket", "Jar", "Bottle", "Toolbox"))
    for shelf in made["shelves"]:
        room.fill(shelf, ("Paint tins", "Paint tins", "Jar", "Bottle"), int(4 + 6 * messy))
    for cabinet in made["cabinets"]:
        room.fill(cabinet, ("Cardboard box", "Paint tins", "Toolbox"), 3, ("Cardboard box", "Toolbox"))
    if room.rng.random() < 0.5:
        overhead(room, a)
    scatter(room, messy, (("Cardboard box", 4), ("Crate", 3), ("Paint tins", 2), ("Bucket", 1), ("Bin", 0.7)))


def rest_office(room, a, messy, made):
    rng = room.rng
    for n, desk in enumerate(made["benches"]):
        any(sit(room, desk, name, off) for name, off in (("Office chair", rng.uniform(-0.15, 0.15)), ("Office chair", -0.35), ("Office chair", 0.35), ("Chair", 0), ("Chair", -0.4), ("Chair", 0.4)))
        if n == 0 or rng.random() < 0.6:
            any(room.on_top(room.new("Computer", v), desk, 120, True) for v in (*rng.sample((0, 2, 3), 3), 1))
        elif rng.random() < 0.6:
            room.on_top(room.new("Computer", 4), desk, 60, True)
        room.on_top(room.new("Desk lamp"), desk, 60)
        room.fill(desk, ("Papers",) * 5 + ("Mug", "Mug", "Bottle", "Hand tools", "Jar", "Cardboard box", "Loose paper", "Loose paper", "Drink can", "Cup"), int(6 + 8 * messy), ("Papers", "Cardboard box"))
    for case in made["cases"]:
        room.fill(case, ("Papers", "Papers", "Cardboard box", "Mug", "Jar", "Desk lamp"), int(4 + 7 * messy), ("Papers", "Cardboard box"))
    for cabinet in made["cabinets"]:
        room.fill(cabinet, ("Cardboard box", "Papers", "Papers", "Mug", "Bottle", "Desk lamp"), int(1 + 3 * messy), ("Cardboard box", "Papers"))
    for shelf in made["shelves"]:
        room.fill(shelf, ("Papers", "Mug", "Bottle", "Jar", "Cardboard box"), int(3 + 5 * messy), ("Cardboard box", "Papers"))
    if rng.random() < 0.6:
        room.on_floor(room.new("Mat"), 30, 0.0, careful=False)
    strewn(room, messy)
    scatter(room, messy, (("Bin", 1.3), ("Cardboard box", 1.6)), made["benches"][0] if made["benches"] else None)


def on_the_counter(room, made, messy):
    counter, fridge = made.get("counter"), made.get("fridge")
    if counter:
        room.on_top(room.new("Kettle"), counter, 80)
        if room.rng.random() < 0.85:
            room.on_top(room.new("Microwave"), counter, 80, True) or (fridge and room.on_top(room.new("Microwave"), fridge, 40, True))
        room.fill(counter, ("Dishes",) * 4 + ("Kitchen item",) * 4 + ("Mug", "Mug", "Bottle"), int(6 + 9 * messy), ("Kitchen item", "Dishes"))
    if fridge:
        room.fill(fridge, ("Kitchen item", "Cardboard box", "Bottle"), int(1 + 2 * messy), ("Kitchen item", "Cardboard box"))


def rest_kitchen(room, a, messy, made):
    rng, table = room.rng, made.get("table")
    on_the_counter(room, made, messy)
    if table:
        for side, off in rng.sample(((0, -0.28), (0, 0.28), (1, 0.0), (3, 0.0)), rng.choice((2, 3, 4))):
            sit(room, table, "Chair", off if side else off * rng.uniform(0.8, 1.2), side)
        room.fill(table, ("Dishes", "Dishes", "Mug", "Mug", "Kitchen item", "Papers", "Bottle", "Drink can", "Cup", "Packet"), int(3 + 6 * messy), ("Kitchen item", "Papers"))
    else:
        room.against_wall(room.new("Chair"), 40, corner=0.5)
    for shelf in made["shelves"]:
        room.fill(shelf, ("Kitchen item", "Dishes", "Mug", "Jar"), int(3 + 4 * messy), ("Kitchen item",))
    if rng.random() < 0.5:
        room.on_floor(room.new("Mat"), 30, 0.0, careful=False)
    if rng.random() < 0.35:
        room.against_wall(room.new("Mop", rng.randrange(3)), 40, corner=0.8)
    strewn(room, messy, 1.2)
    scatter(room, messy, (("Bin", 1.5), ("Cardboard box", 0.8), ("Crate", 0.5)))


def rest_bathroom(room, a, messy, made):
    rng = room.rng
    for thing, many in ((made["basin"], 2), (made["toilet"], 1)):
        if thing:
            for _ in range(many):
                room.on_top(room.new("Bathroom item"), thing, 60, True, -1 if thing is made["toilet"] else 0)
    for shelf in made["shelves"]:
        room.fill(shelf, ("Bathroom item",), int(2 + 3 * messy), ("Bathroom item",))
    if made["toilet"]:                            # the brush beside it
        room.against_wall(room.new("Mop", 3), 40, 1 << made["toilet"].wall, made["toilet"].along, 0.5) or room.against_wall(room.new("Mop", 3), 30)
    if rng.random() < 0.6:
        room.against_wall(room.new("Mop", rng.randrange(3)), 40, corner=0.9)
    if rng.random() < 0.4:
        room.against_wall(room.new("Bucket"), 30, corner=0.6)
    if rng.random() < 0.6:
        room.against_wall(room.new("Bin"), 30, corner=0.7)


def rest_corridor(room, a, messy, made):
    rng = room.rng
    for cabinet in made["cabinets"]:
        room.fill(cabinet, ("Cardboard box", "Toolbox", "Mug", "Bucket"), int(1 + 2 * messy), ("Cardboard box", "Toolbox"))
    if rng.random() < 0.6:
        overhead(room, a)
    if rng.random() < 0.7:                        # where you come in
        room.on_floor(room.new("Mat"), 30, 0.0, room.entry, careful=False)
    strewn(room, messy, 1.2)
    scatter(room, messy, (("Cardboard box", 1.2), ("Bucket", 0.6), ("Bin", 0.6)))
