"""The things on the outer walls of the building and against them. plots.py does the rest of the plot.

A face is one straight outer wall: side, line (where it is), way (1 or -1, the way it faces along
its axis), ends (from, to), inner (is there an inner corner at that end), holes (middle, height,
width, height, what, shape, how far open) and taken, what is in use: (from, to, low, high).
"""

import math
from types import SimpleNamespace

ROUND = {0: 180, 1: 90, 2: 0, 3: -90}             # degrees that turn a thing's front to where the wall faces


def place(face, along, z, out=0.0):
    """Where something goes on that wall. It hangs with its back to it."""
    a = math.radians(ROUND[face.side])
    c, s = round(math.cos(a)), round(math.sin(a))
    line = face.line + face.way * out
    x, y = (along, line) if face.side % 2 == 0 else (line, along)
    return c, -s, 0, x, s, c, 0, y, 0, 0, 1, z


def span(face, along, low, high):
    """What it takes up along the wall: its own x may run the other way."""
    return (along - high, along - low) if face.side in (0, 3) else (along + low, along + high)


def free(face, a, b, low, high, gap=0.06):
    ends = [end + (0.6 if inner else 0.15) * way for end, inner, way in zip(face.ends, face.inner, (1, -1))]
    if a < ends[0] or b > ends[1]:
        return False
    for middle, z, wide, tall, what, v, much in face.holes:
        side = 0.75 if what == "Window" and v in (0, 2) and much else 0.2       # those swing out
        over, under = (0.75, 0.75) if side > 0.5 else (0.3, 0.2)
        if a < middle + wide / 2 + side and b > middle - wide / 2 - side and low < z + tall + over and high > (z - under if what == "Window" else 0):
            return False
    return all(b < p - gap or a > q + gap or high < c - gap or low > d + gap for p, q, c, d in face.taken)


VENTS = ((1.9, 2.2), (1.8, 2.2), (1.5, 2.0), (0.35, 0.5), (1.2, 1.5))            # how high each kind of vent sits


def hang(room, face, name, along, z, v=None, standing=False, must=False, lift=0.0):
    """Puts it there if there is space. standing: on the ground, z is ignored. lift: how much
    higher than the ground, for what is sunk into it."""
    v = room.pick(name) if v is None else v
    part = room.parts.parts[room.parts.number[name, v, ()]]
    (x0, _, z0), (x1, y1, z1) = part["low"], part["high"]
    a, b = span(face, along, x0, x1)
    low, high = (0.0, z1) if standing else (z + z0, z + z1)
    if not must and (high > room.high - 0.12 or low < -0.02 or not free(face, a, b, low, high)):
        return None
    face.taken.append((a, b, low, high))
    item = room.new(name, v)
    room.put(item, place(face, along, -0.0115 + lift if standing else z, max(y1, 0) + 0.02 if standing else 0.0))
    return item


def somewhere(room, faces, name, low=0.0, high=0.0, standing=False, tries=30, v=None):
    """The same, anywhere on these walls."""
    rng = room.rng
    v = room.pick(name) if v is None else v
    low, high = VENTS[v] if name == "Outside vent" else (low, high)
    for _ in range(tries):
        face = rng.choices(faces, [f.ends[1] - f.ends[0] for f in faces])[0]
        if hang(room, face, name, rng.uniform(*face.ends), rng.uniform(low, high), v, standing):
            return True
    return False


def awning(room, face, middle, top, wide, kind):
    """Over a window or the roll-up door, if it fits under the roof."""
    rng = room.rng
    out, drop, z = rng.uniform(0.75, 1.2), rng.uniform(0.26, 0.36), min(top + 0.42, room.high - 0.2)
    if z - drop < top + 0.02 or not free(SimpleNamespace(**{**vars(face), "holes": []}), middle - wide / 2, middle + wide / 2, top + 0.02, z + 0.06):
        return False
    face.taken.append((middle - wide / 2, middle + wide / 2, top + 0.02, z + 0.06))
    room.cut_to_size("Awning", *kind, place(face, middle, z), width=round(wide, 4), out=round(out, 4), drop=round(drop, 4))
    return True


def dress(room, faces, pipes):
    """pipes: where the drainpipes are, (face, along)."""
    rng, look = room.rng, None
    shade = (room.pick("Awning"), room.new_look()) if rng.random() < 0.35 else None        # one kind on the whole building
    for face in faces:                            # first what belongs to a door or window
        for middle, z, wide, tall, what, v, much in face.holes:
            covered = shade and what != "Door" and wide > 0.85 and not (what == "Window" and much) and rng.random() < 0.7 and awning(room, face, middle, z + tall, wide + 0.3, shade)
            if what == "Door":
                hang(room, face, "Doorstep", middle, 0, must=True)
                covered = rng.random() < 0.65 and hang(room, face, "Canopy", middle, tall + 0.24, must=True)
                way = rng.choice((-1, 1))
                near = wide / 2 + 0.36
                if not covered:
                    hang(room, face, "Outside lamp", middle, tall + 0.42, rng.choice((0, 1, 2, 3)), must=True)
                else:
                    hang(room, face, "Outside lamp", middle - way * near, 1.95, rng.choice((0, 3, 4)))
                hang(room, face, "House number", middle + way * near, 1.75)
                hang(room, face, "Letter box", middle + way * (near + 0.05), 1.3)
                if rng.random() < 0.6:
                    hang(room, face, "Bench", middle - way * (near + rng.uniform(0.6, 0.9)), 0, standing=True)
            elif what == "Roll-up door":
                hang(room, face, "Drain", middle, 0, standing=True, must=True, lift=0.011)      # the ground has no hole for it
                if room.high > 2.75 and not covered:
                    for off in (-0.7, 0.7) if rng.random() < 0.4 else (0,):
                        hang(room, face, "Outside lamp", middle + off, tall + 0.36, rng.choice((1, 2)), must=True)
                hang(room, face, "Wall sign", middle + rng.choice((-1, 1)) * (wide / 2 + 0.45), 1.75, 2)
            elif not (v in (0, 2) and much) and rng.random() < 0.5 and wide < 1.6:
                leaf = wide / 2 + 0.1             # shutters, if they fit on both sides
                rows = [(middle + s * wide / 2 + min(0, s * leaf), middle + s * wide / 2 + max(0, s * leaf), z, z + tall) for s in (-1, 1)]
                holes, face.holes = face.holes, [h for h in face.holes if h[0] != middle]
                fits = all(free(face, *row) for row in rows)
                face.holes = holes
                if fits:
                    face.taken += rows
                    look = look or (room.pick("Shutters"), room.new_look())       # all in the same colour
                    room.cut_to_size("Shutters", *look, place(face, middle, z), width=wide, height=tall)
    for face, along in pipes:                     # a barrel catches the rain
        if rng.random() < 0.35:
            kept = face.taken
            face.taken = [t for t in kept if t[3] < 9]        # its own pipe may run behind it
            hang(room, face, "Water butt", along + rng.choice((-1, 1)) * 0.42, 0, standing=True)
            face.taken = kept + [t for t in face.taken if t not in kept]
    long = sum(f.ends[1] - f.ends[0] for f in faces)
    many = lambda each: round(long / each + rng.uniform(-0.5, 0.5))         # noqa: E731  one for so many metres of wall
    wishes = [("Meter box", 1.25, 1.35, 1), ("Air conditioner", 0.9, 1.9, rng.choice((0, 1, 1, 2))), ("Outside vent", 0.35, 2.3, many(6)),
              ("Hose", 0.95, 1.1, rng.choice((0, 1, 1))), ("Wall sign", 1.7, 2.1, rng.choice((1, 1, 2))), ("Wall cable", 1.1, 1.7, many(9)), ("Alarm", 2.1, 2.4, rng.choice((1, 2, 2))),
              ("Satellite dish", 1.8, 2.2, rng.choice((0, 1))), ("Garden tools", 1.35, 1.45, rng.choice((0, 1, 1))), ("Outside lamp", 1.9, 2.2, many(12))]
    stand = [("Wheelie bin", rng.choice((1, 1, 2, 3))), ("Leaning things", many(8)), ("Gas bottles", rng.choice((0, 1, 1))), ("Firewood", rng.choice((0, 1))),
             ("Bench", rng.choice((0, 1))), ("Ladder", rng.choice((0, 1))), ("Crate", rng.choice((0, 1, 2))), ("Bucket", rng.choice((0, 1, 1)))]
    for name, count in stand:                     # the large ones first
        for _ in range(count):
            somewhere(room, faces, name, standing=True, v=rng.choice((2, 3, 4)) if name == "Ladder" else rng.choice((1, 3, 7)) if name == "Crate" else None)
    for name, low, high, count in wishes:
        for _ in range(count):
            somewhere(room, faces, name, low, high)
    for face in faces:                            # and no long wall stays empty
        for _ in range(12):
            spots = sorted([face.ends[0], face.ends[1], *(s for t in face.taken for s in t[:2]), *(h[0] + s * h[2] / 2 for h in face.holes for s in (-1, 1))])
            gap, a = max((q - p, p) for p, q in zip(spots, spots[1:]))
            if gap < 1.7:
                break
            name, z, standing = rng.choice((("Leaning things", 0, True), ("Wall cable", 1.4, False), ("Wall sign", 1.8, False), ("Firewood", 0, True), ("Air conditioner", 1.5, False)))
            hang(room, face, name, a + gap * rng.uniform(0.4, 0.6), z, standing=standing)
