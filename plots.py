"""Lays out the plot around a building: how large it is, its edges and gate, the ground, and what stands about.

It is worked out as if the gate were in front, at the low end of y, and then turned to the side it is
really on. A stretch is (what it is made of, shape, height, more): see KINDS_OF_EDGE.
"""

import math
from types import SimpleNamespace

import numpy as np

import layouts
import plan
import roofs
import yard
from roofs import FENCES, LEAF, PANEL

LEVEL = -0.012                                    # the ground, a hair under the floor inside
SMALLEST, LARGEST = 15.0, 30.0                    # metres along a side
BEYOND = 7.0                                      # how far the ground goes on behind the edges
PLAIN = {"concrete": (0, 1, 2), "gravel": (3,), "dirt": (4,), "slabs": (5,), "paving": (6,), "asphalt": (7,), "lawn": (8,), "soil": (9,)}      # which shapes of "Ground"
BASES = {"concrete": 3, "gravel": 3, "dirt": 3, "asphalt": 1.5, "slabs": 0.7}
FULL = [n for n, name in enumerate(FENCES) if name not in ("pickets", "stones")]
TALL = {"boards": 1.85, "slats": 1.75, "old boards": 1.7, "sheets": 1.93, "palisade": 2.05, "railings": 1.55, "mesh": 2.0, "panels": 1.9, "tall slats": 2.05, "bars": 1.85}
GATES = {"boards": (0, 0), "pickets": (4, 0), "slats": (0, 0), "old boards": (4, 0), "sheets": (2, 1), "palisade": (1, 1), "railings": (1, 1), "mesh": (3, 1),
         "panels": (2, 3), "stones": (4, 0), "tall slats": (2, 1), "bars": (3, 1)}      # which gate and posts go with a fence


def annex(room, faces):
    """Sometimes a garage against one of the walls, before anything is put on them: the wall, the way its
    doors face, its box, both in the room's directions. Only against high walls: its roof stays under theirs."""
    rng = room.rng
    if room.high < 3 or rng.random() > 0.65:
        return None
    door = next(f for f in faces for h in f.holes if h[4] == "Door")
    wide, deep = rng.uniform(3.3, 3.9), rng.uniform(5.5, 6.3)
    whole = [pick(v for f in faces for v in (f.ends if f.side % 2 == n else (f.line,))) for pick, n in ((min, 0), (min, 1), (max, 0), (max, 1))]
    options = []
    for f in faces:
        n = f.side % 2
        if f.side == door.side or any(f.inner) or abs(f.line - whole[(3, 2, 1, 0)[f.side]]) > 0.01:
            continue                              # not where the door is, and only on the outside of the whole
        for front in ((1, 3) if n == 0 else (0, 2)):
            if door.side == (front + 2) % 4 and rng.random() < 0.7:
                continue
            for _ in range(6):                    # its front a little behind that of the building, or before it
                out = 1 if front < 2 else -1
                edge = f.ends[1 if out > 0 else 0] + out * rng.uniform(-1.2, 1.4)
                a, b = sorted((edge, edge - out * deep))
                shared = min(b, f.ends[1]) - max(a, f.ends[0])
                if shared < 2.5 or any(h[0] + h[2] / 2 + 0.9 > a and h[0] - h[2] / 2 - 0.9 < b for h in f.holes):
                    continue
                near, far = sorted((f.line + f.way * 0.004, f.line + f.way * wide))
                options.append((f, front, (a, near, b, far) if n == 0 else (near, a, far, b), a, b))
    if not options:
        return None
    f, front, box, a, b = rng.choice(options)
    f.taken.append((a - 0.15, b + 0.15, 0, 9))
    return SimpleNamespace(face=f, front=front, box=box)


import garden_plan                                # noqa: E402  they need the numbers above
import overhead_plan                              # noqa: E402
import sheds_plan                                 # noqa: E402


class Plot:
    def __init__(self, room, faces, rooms, skin, annex=None):
        """skin: how far the outer faces are from those of the rooms. annex: a garage against one of them."""
        self.room, self.rng, self.rooms_ = room, room.rng, rooms
        rng = self.rng
        doors = {what: next(((f, h) for f in faces for h in f.holes if h[4] == what), None) for what in ("Door", "Roll-up door")}
        big = doors["Roll-up door"]
        self.garage = None                        # its box in the plot's directions, how many cars wide
        own = not annex and rng.random() < (0.3 if big else 0.45)       # one on its own
        self.drive = bool(annex) or own or rng.random() < (0.85 if big else 0.35)
        front = (big or doors["Door"])[0] if self.drive and not own else doors["Door"][0]
        self.quarters = (2 - (annex.front if annex else front.side)) % 4
        self.house = self.inward((-room.wide / 2 - skin, -room.deep / 2 - skin, room.wide / 2 + skin, room.deep / 2 + skin))
        self.big, self.door = (one and self.way_out(*one) for one in (big, doors["Door"]))
        self.taken = list(layouts.outline([self.inward(r) for r in rooms], skin + 1.05)[0])     # the metre in front of the walls is for what yard.py puts there
        self.margin = list(self.taken)
        self.built = [self.house]                 # what stands on the plot
        if annex:
            self.garage = SimpleNamespace(box=self.inward(annex.box), cars=1, annex=True)
            self.built.append(self.garage.box)
            self.house = tuple(pick(p, q) for pick, p, q in zip((min, min, max, max), self.house, self.garage.box))
            self.big = None                       # the driveway goes to the garage
        self.much = {"tidy": 0.4, "messy": 1.6}.get(room.clutter, 1.0) * rng.uniform(0.6, 1.3)
        self.garden = garden_plan.choose(self)
        self.wires, self.masts = [], []           # where power lines run: see overhead_plan.py
        self.size(own)
        self.gate_place()
        self.neighbours = set()                   # sides where another building stands
        self.edges()
        self.grounds(faces)
        sheds_plan.garage(self)
        sheds_plan.cars(self)
        sheds_plan.shed(self)
        garden_plan.seats(self)
        overhead_plan.posts(self)
        overhead_plan.power(self, faces)
        garden_plan.trees(self)
        self.things()
        garden_plan.plant(self, faces)
        x0, y0, x1, y1 = room.plot = self.outward(self.box)
        room.reach = max(-x0, x1) + 1.5, max(-y0, y1) + 1.5, max(room.top, 4.5) + 3.5     # how far a camera can go

    # ------------------------------------------------------------ turning
    def turned(self, x, y):
        """A spot, in the room's directions."""
        return roofs.turned(x, y, self.quarters)

    def inward(self, box):
        return roofs.turned_box(box, -self.quarters)

    def outward(self, box):
        return roofs.turned_box(box, self.quarters)

    def way_out(self, face, hole):
        """Of a door: the side it is on, where along it, how wide."""
        along = (hole[0], face.line) if face.side % 2 == 0 else (face.line, hole[0])
        side = (face.side + self.quarters) % 4
        return SimpleNamespace(side=side, at=roofs.turned(*along, -self.quarters), wide=hole[2])

    def matrix(self, x, y, z=LEVEL, degrees=0.0, scale=(1, 1, 1), lean=0.0):
        a, b = math.radians(degrees + 90 * self.quarters), math.radians(lean)
        c, s, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b)
        x, y = roofs.turned(x, y, self.quarters)
        turn = np.array(((c, -s * cb, s * sb), (s, c * cb, -c * sb), (0, sb, cb))) * scale
        return np.column_stack((turn, (x, y, z)))

    # ------------------------------------------------------------ how large
    def size(self, own=False):
        """own: with a garage on its own, beside the building."""
        rng, (a, b, c, d) = self.rng, self.house
        room = [rng.uniform(*rng.choice(((1.7, 2.6), (3, 5.5), (3, 5.5), (5.5, 9)))) for _ in range(4)]      # left, front, right, back
        room[1] = rng.uniform(6.5, 12.5) if self.drive else rng.uniform(4, 10)
        n = {2: 1, 1: 2, 0: 3, 3: 0}[self.door.side]
        room[n] = max(room[n], 3.2)
        if self.garage:                           # and more of the driveway than one car long
            room[1] = max(room[1], 6.0)
        if own:
            two = rng.random() < 0.55
            wide, deep, gap = rng.uniform(6.0, 6.7) if two else rng.uniform(3.3, 3.9), rng.uniform(5.6, 6.4), rng.uniform(2.2, 3.4)
            sides = [side for side in (0, 2) if n != side] or [0, 2]
            side = rng.choice(sides)
            back = max(d - b - deep, 0)
            start = b + rng.uniform(0, back) if rng.random() < 0.75 else b + back
            room[side], room[3] = max(gap + wide + rng.uniform(0.75, 1.8), room[side] if room[side] < 8 else 0), max(room[3], start + deep + 0.8 - d)
            space = LARGEST - (c - a) - room[side]
            room[2 - side] = min(room[2 - side], space)
            if space >= 1.7 and room[1] + room[3] + d - b <= LARGEST:
                x = c + gap if side == 2 else a - gap - wide
                self.garage = SimpleNamespace(box=(x, start, x + wide, start + deep), cars=1 + two, annex=False)
                self.built.append(self.garage.box)
                self.big = None
        for low, high, long in ((0, 2, c - a), (1, 3, d - b)):
            short = SMALLEST - long - room[low] - room[high]
            if short > 0:
                part = rng.uniform(0.3, 0.9)
                room[low] += short * part
                room[high] += short * (1 - part)
            over = room[low] + room[high] + long - LARGEST
            if over > 0:
                room[low if room[low] > room[high] else high] -= over
        self.box = a - room[0], b - room[1], c + room[2], d + room[3]

    def gate_place(self):
        rng, (x0, y0, x1, _) = self.rng, self.box
        self.wide = 2 * LEAF + 0.1 if self.drive else rng.uniform(1.05, 1.3)
        reach = self.wide / 2 + 0.7
        if self.garage:
            x = (self.garage.box[0] + self.garage.box[2]) / 2
        elif self.drive and self.big and self.big.side == 2:
            x = self.big.at[0]
        elif self.drive:                          # beside the building, to park there
            x = rng.uniform(x0 + reach, x1 - reach)
        else:
            x = self.door.at[0] + rng.uniform(-4, 4)
        self.gate = min(max(x, x0 + reach), x1 - reach)
        self.taken.append((self.gate - self.wide / 2 - 0.2, y0, self.gate + self.wide / 2 + 0.2, y0 + 2.2))

    # ------------------------------------------------------------ edges
    def kind(self, but=(), front=False):
        """What a stretch of edge is made of."""
        rng = self.rng
        if len(set(but)) >= 3:                    # no more than three kinds on a plot
            return rng.choice([one for one in but if not (front and one[0] == "neighbour")])
        for _ in range(20):
            what = rng.choices(("fence", "wall", "low wall", "stones", "pickets", "neighbour", "hedge"), (6, 3, 1.2, 0.7, 0.5, 0 if front else 1.1, 4 * self.garden.share))[0]
            if what == "fence":
                v = rng.choice(FULL)
                name = FENCES[v]
                tops = {"mesh": (None,), "sheets": (None, None, 0, 1), "panels": (None, None, 0, 1), "palisade": (None, None, None, 0)}.get(name, (None,))
                one = "fence", v, self.full / TALL[name], rng.choice(tops)
            elif what in ("stones", "pickets"):
                one = "fence", FENCES.index(what), self.low / (1.36 if what == "stones" else 1.13), None
            elif what == "neighbour":
                one = "neighbour", rng.randrange(6), rng.choice(plan.HEIGHTS) + 0.1, None
            elif what == "hedge":                 # trimmed, or gone wild
                one = "hedge", rng.randrange(3) + 3 * (self.garden.kept == "overgrown" or self.garden.kept == "lived in" and rng.random() < 0.4), rng.choice((self.full, self.full, self.low + 0.1)), None
            elif what == "wall":
                one = "wall", rng.randrange(7), self.full, rng.choice((None, None, None, 0, 1))
            else:                                 # with a fence on it, or just low
                one = "wall", rng.randrange(7), self.low, rng.choice((None, "railings", "slats", "bars"))
            if all(one[:2] != other[:2] for other in but):
                return *one, self.room.new_look()
        return *one, self.room.new_look()

    def edges(self):
        rng, (x0, y0, x1, y1) = self.rng, self.box
        self.full, self.low = rng.uniform(1.75, 2.1), rng.uniform(0.8, 1.05)       # all edges of a plot have one of two heights
        usual = self.kind(front=True)
        sides, used = [], [usual]
        for side in range(4):                     # one kind on most of them, and others
            own = usual if rng.random() < 0.45 else self.kind(used, side == 2)
            used.append(own)
            sides.append(own)
        if all(one is usual for one in sides):
            sides[rng.choice((0, 1, 3))] = self.kind(used)
        self.solid_faces = []
        for side, own in enumerate(sides):
            line, a, b = ((y1, x0, x1), (x1, y0, y1), (y0, x0, x1), (x0, y0, y1))[side]
            if side % 2:                          # these end just short of the corners
                a, b = a + 0.24, b - 0.24
            if side == 2:
                self.hang_gate(own)
                left, right = self.gate - self.wide / 2 - 0.14, self.gate + self.wide / 2 + 0.14
                self.stretch(side, line, a, left, own)
                self.stretch(side, line, right, b, own)
            elif rng.random() < 0.25 and b - a > 9:       # it changes on the way
                cut = rng.uniform(a + 3.5, b - 3.5)
                self.stretch(side, line, a, cut - (0.0 if own[0] == "hedge" else 0.1), own)      # room for a post, which a hedge has not
                used.append(self.kind(used))
                self.stretch(side, line, cut + (0.0 if used[-1][0] == "hedge" else 0.1), b, used[-1])
            else:
                self.stretch(side, line, a, b, own)

    def along(self, side, line, spot):
        return (spot, line) if side % 2 == 0 else (line, spot)

    def panels(self, side, line, a, b, v, look, tall=1.0, z=LEVEL, name="Fence"):
        """Lengths of fence in a row, and its last post."""
        rng, room, turn = self.rng, self.room, (0, -90, 180, 90)[side]
        many = max(1, round((b - a) / PANEL))
        long, first = (b - a) / many, side in (0, 3)          # first: do they start at a?
        old = name == "Fence" and FENCES[v] in ("old boards", "pickets", "boards", "mesh")
        for n in range(many + (name == "Fence")):
            spot = a + (n + 0.5) * long if first else b - (n + 0.5) * long
            sizes = {"part": int(n == many)} if name == "Fence" else {}
            room.put(room.new(name, v, look, **sizes), self.matrix(*self.along(side, line, spot), z, turn, (long / PANEL, 1, tall), rng.uniform(-1.8, 1.8) if old and z == LEVEL else 0.0))

    def stretch(self, side, line, a, b, kind):
        what, v, tall, top, look = kind
        rng, room, long = self.rng, self.room, b - a
        if long < 0.25:
            return
        way = 1 if side < 2 else -1               # outwards
        near, high = 0.1, tall
        if what == "fence":
            self.panels(side, line, a, b, v, look, tall)
            high = TALL.get(FENCES[v], 1.1) * tall
            near = 0.25 if FENCES[v] == "stones" else 0.08
        elif what == "wall":
            turn = (0, -90, 180, 90)[side]
            room.cut_to_size("Yard wall", v, look, self.matrix(*self.along(side, line, (a + b) / 2), LEVEL, turn), width=round(long, 4), height=round(tall, 4))
            near = 0.19
            if isinstance(top, str):              # between it and the coping there is a little space for the posts
                self.panels(side, line, a + 0.05, b - 0.05, FENCES.index(top), look, (self.full - tall - 0.05) / TALL[top], LEVEL + tall + 0.05)
        elif what == "hedge":
            garden_plan.hedge(self, side, line, a, b, v, look, tall)
            return
        else:
            self.neighbours.add(side)
            deep = rng.uniform(4, 6)
            ends = [line, line + way * deep]
            box = (a, min(ends), b, max(ends)) if side % 2 == 0 else (min(ends), a, max(ends), b)
            face = self.building(self.outward(box), v, look, tall, (side + 2 - self.quarters) % 4)
            for name, low, up in (("Outside vent", 0, 0), ("Air conditioner", 1.2, 2.0), ("Wall cable", 1.3, 1.7)):
                if rng.random() < 0.7:
                    yard.somewhere(room, [face], name, low, up)
            self.solid_faces.append((side, line, a, b, 0.0, face))
            return
        if isinstance(top, int):
            z = LEVEL + tall + (0.09 if what == "wall" else 0.0) if what == "wall" else LEVEL + high
            self.panels(side, line, a, b, top, room.new_look(), 1.0, z, "Fence top")
        if high > 1.5 and what == "wall" or what == "fence" and FENCES[v] in ("boards", "panels", "tall slats"):
            real = (side + 2 - self.quarters) % 4                 # the way it faces, in the room
            spots = [roofs.turned(*self.along(side, line - way * near, end), self.quarters) for end in (a, b)]
            ends = sorted(spot[real % 2] for spot in spots)
            face = SimpleNamespace(side=real, line=spots[0][1 - real % 2], way=1 if real < 2 else -1, ends=tuple(ends), inner=(0, 0), holes=[], taken=[])
            self.solid_faces.append((side, line, a, b, near, face))

    def building(self, box, v, look, high, seen, holes=(), roof=None, walls=(0, 1, 2, 3), solid=True):
        """A block, in the room's own directions. Returns its face on that side. holes: (side, spot, from what height,
        width, height). roof: (which way it is turned, slope, cover, how far it sticks out) for one with a ridge. solid: is there no way in?"""
        room = self.room
        quarters, slope, cover, over = roof or (0, 0.0, 0, 0.12)
        turned = roofs.turned_box(box, -quarters)
        shape = ("gable" if slope else "flat", slope, turned[1], turned[3])
        for side, line, a, b, *_ in layouts.outline([box], 0)[1]:
            if side not in walls:
                continue
            low, up = (a, b) if side % 2 == 0 else (a + 0.1, b - 0.1)
            turn, way = math.radians((0, -90, 180, 90)[side]), 1 if side < 2 else -1
            c, s = round(math.cos(turn)), round(math.sin(turn))
            x, y = ((low + up) / 2, line - way * 0.22) if side % 2 == 0 else (line - way * 0.22, (low + up) / 2)
            room.cut_to_size("Outer wall", v, look, (c, -s, 0, x, s, c, 0, y, 0, 0, 1, -0.06), width=round(up - low, 5), height=round(high + 0.06, 5), corners=(1, 1) if side % 2 == 0 else (2, 2),
                             holes=tuple((round((spot - (low + up) / 2) * (1 if side in (0, 3) else -1) - w / 2, 5), round(z + 0.06, 5), w, h) for s_, spot, z, w, h in holes if s_ == side),
                             tops=self.tops(shape, quarters, side, line, low, up))
        parts, edges = layouts.outline([turned], over)
        c, s = ((1, 0), (0, 1))[quarters]
        room.cut_to_size("Roof", cover, look, (c, -s, 0, 0, s, c, 0, 0, 0, 0, 1, high), shape=shape, parts=tuple(parts), edges=tuple(edges), over=over)
        a, b, c, d = box
        if solid:
            room.blocks.append((a, b, -1, c, d, high + 0.2))
        n = seen % 2
        return SimpleNamespace(side=seen, line=box[(3, 2, 1, 0)[seen]], way=1 if seen < 2 else -1, ends=(box[n], box[n + 2]), inner=(0, 0), holes=[], taken=[])

    @staticmethod
    def tops(shape, quarters, side, line, low, up):
        """What a wall has above it under a ridge: see "Outer wall"."""
        if shape[0] == "flat" or (side + quarters) % 2 == 0:
            return ()
        middle, half = (low + up) / 2, (up - low) / 2
        rises = [round(roofs.rise(shape, shape[2] + d), 5) for d in ((shape[3] - shape[2]) / 2 - half, (shape[3] - shape[2]) / 2)]
        return (round(-half, 5), 0.0, max(rises[0], 0.0), rises[1]), (0.0, round(half, 5), rises[1], max(rises[0], 0.0))

    def hang_gate(self, kind):
        rng, room, y = self.rng, self.room, self.box[1]
        what, v, tall, top, look = kind
        tops_out = self.full if isinstance(top, str) else tall if what in ("wall", "hedge") else TALL.get(FENCES[v], 1.2) * tall
        gate, post = GATES[FENCES[v]] if what == "fence" else (rng.choice((0, 1, 1, 2, 3)), {0: 2, 4: 2, 3: 3}.get(v, 3))
        high = (self.low + 0.15 if tops_out < self.low + 0.2 else self.full) / 1.85
        own = room.new_look()
        for way in (-1, 1):
            room.put(room.new("Gate post", post, look if post in (0, 2) else own), self.matrix(self.gate + way * (self.wide / 2 + (0.2 if post == 2 else 0.08)), y, scale=(1, 1, high * 0.96)))
        if self.drive and rng.random() < 0.3:     # it slides along behind the fence
            v, much = rng.randrange(2), rng.choice((0.0, rng.uniform(0.3, 0.7), 1.0))
            ways = [way for way, space in ((-1, self.gate - self.box[0]), (1, self.box[2] - self.gate)) if space > 1.5 * self.wide + 0.4]
            way = rng.choice(ways or [0])
            room.put(room.new("Sliding gate", v), self.matrix(self.gate + way * much * (self.wide - 0.1), y + 0.32, degrees=180))
            if way and much:
                a, b = sorted((self.gate, self.gate + way * 1.5 * self.wide))
                self.taken.append((a, y, b, y + 0.6))
            return
        shares = [rng.choices((0.0, rng.uniform(12, 40), rng.uniform(40, 85), rng.uniform(85, 100)), (0.2, 0.2, 0.25, 0.35))[0]]
        if self.drive:
            shares.append(rng.choice((shares[0], 0.0, shares[0] * rng.uniform(0.5, 1))))
            rng.shuffle(shares)
        long = (self.wide - 0.06) / len(shares) / LEAF
        leaf = room.new("Gate", gate)
        for n, angle in enumerate(shares):        # hinged left and right, opening inwards
            x, turn = (self.gate - self.wide / 2 + 0.02, angle) if n == 0 else (self.gate + self.wide / 2 - 0.02, 180 - angle)
            room.put(leaf if n == 0 else room.new("Gate", gate, leaf.look), self.matrix(x, y, degrees=turn, scale=(long, 1, high)))

    # ------------------------------------------------------------ ground
    def grounds(self, faces):
        """The driveway, the path to the door, sometimes a part of another kind, and the rest."""
        rng, room, (x0, y0, x1, y1), (a, b, c, d) = self.rng, self.room, self.box, self.house
        base = "lawn" if self.garden.all else rng.choices(list(BASES), list(BASES.values()))[0]
        self.looks, laid, kerbs = {}, [self.outward(r) for r in layouts.outline([self.inward(r) for r in self.rooms_], 0.12)[0]], []

        def lay(kind, boxes, first=()):
            """In the plot's directions; what lies there already stays."""
            v = self.looks.setdefault(kind, (rng.choice(PLAIN[kind]), room.new_look()))
            for box in boxes:
                box = self.outward(box)
                if box[2] - box[0] > 0.02 and box[3] - box[1] > 0.02 and layouts.around(box, laid):       # not where all of it is covered
                    room.cut_to_size("Ground", v[0], v[1], (1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, LEVEL), area=box, gaps=tuple(laid))
                    laid.append(box)
        if self.garage:                           # its floor
            v, look, box = rng.choice(PLAIN["concrete"]), room.new_look(), self.outward(self.garage.box)
            room.cut_to_size("Ground", v, look, (1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, LEVEL), area=box)
            laid.append(box)
            self.taken.append((*(n - 0.35 for n in self.garage.box[:2]), *(n + 0.35 for n in self.garage.box[2:])))
        self.lane, self.drives = None, []
        if self.drive:
            half = rng.uniform(1.4, 1.65)
            if self.garage:
                end = self.garage.box[1]
            elif self.big and self.big.side == 2:
                end = self.big.at[1]
            else:
                end = min(y0 + rng.uniform(5.5, 7.5), b - 1.0) if a - half < self.gate < c + half else y0 + rng.uniform(5.5, 9)
            self.lane = self.gate - half, y0 - 0.3, self.gate + half, end
            self.taken.append(self.lane)
            self.drives.append(self.lane)
            kind = rng.choice([k for k in ("concrete", "gravel", "asphalt", "paving", "slabs") if k != base])
            if base in ("gravel", "dirt", "lawn") and rng.random() < 0.35:        # only two tracks
                lay(rng.choice(("concrete", "slabs")), [(self.gate + s * 0.75 - 0.3, y0 - 0.3, self.gate + s * 0.75 + 0.3, end) for s in (-1, 1)])
            else:
                lay(kind, [self.lane])
                if self.garage and self.garage.cars == 2:         # wider in front of the doors
                    x0_, y_, x1_, _ = self.garage.box
                    apron = x0_ + 0.15, max(y_ - rng.uniform(4.5, 6), y0 + 0.5), x1_ - 0.15, y_
                    lay(kind, [apron])
                    self.taken.append(apron)
                    self.drives.append(apron)
                if rng.random() < 0.5:
                    kerbs += [(self.gate + s * (half + 0.05), y0 + 0.4, self.gate + s * (half + 0.05), end - 0.6) for s in (-1, 1)]
        path = self.path()
        kind = rng.choice([k for k in ("slabs", "paving", "concrete", "gravel") if k != base]) if rng.random() < 0.8 else base
        lay(kind, path)
        self.taken += path
        self.ways = [*path, (self.gate - self.wide / 2 - 0.2, y0, self.gate + self.wide / 2 + 0.2, y0 + 2.2)]          # what stays open whatever happens
        sheds_plan.find_shed(self)
        if self.shed:
            way = sheds_plan.way_to(self)
            if way:
                lay(kind, way)
                self.taken += way
                self.ways += way
        garden_plan.ground(self, lay, faces, kind)
        if rng.random() < 0.55 - 0.5 * self.garden.share:        # a strip along one edge
            side, wide = rng.choice((0, 1, 3)), rng.uniform(1.0, 2.6)
            strip = ((x0, y1 - wide, x1, y1), (x1 - wide, y0, x1, y1), None, (x0, y0, x0 + wide, y1))[side]
            lay(rng.choice([k for k in ("dirt", "gravel", "concrete") if k != base]), [strip])
        lay(base, [(x0, y0, x1, y1)])
        outer = x0 - BEYOND, y0 - BEYOND, x1 + BEYOND, y1 + BEYOND
        lay(rng.choice([k for k in ("asphalt", "dirt", "concrete") if k != base]), [outer])
        if kerbs:
            room.cut_to_size("Kerb", room.pick("Kerb"), room.new_look(), (1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0), lines=tuple(self.outward(k) for k in kerbs))

    def path(self):
        """From the door to the gate or the driveway, round the building: rectangles."""
        rng, (a, b, c, d) = self.rng, self.house
        half, (x, y), side = rng.uniform(0.45, 0.6), self.door.at, self.door.side
        ahead = b - min(1.35, (b - self.box[1]) / 2)             # along the front
        spots = [(x, y)]
        beside = self.garage and not self.garage.annex and (3 if self.garage.box[0] < a else 1)         # where a garage on its own is
        if side in (1, 3):
            out = (c if side == 1 else a) + (1.35 if side == 1 else -1.35)
            spots += [(out, y), (out, ahead)]
        elif side == 0:
            left = x - a < c - x and a - self.box[0] > 2.1 or c + 2.1 > self.box[2]
            left = beside == 1 if beside else left
            out = a - 1.3 if left else c + 1.3
            spots += [(x, d + 1.3), (out, d + 1.3), (out, ahead)]
        else:
            spots.append((x, ahead))
        spots.append((self.gate, ahead))
        if not self.drive:
            spots.append((self.gate, self.box[1] - 0.2))
        elif self.lane[3] < ahead - half:         # the driveway ends before it gets there
            spots.append((self.gate, self.lane[3]))
        boxes = []
        for (p, q), (r, s) in zip(spots, spots[1:]):
            if abs(p - r) + abs(q - s) > 0.05:
                start = 0 if (p, q) == spots[0] else half
                if p == r:
                    low, high = (q - start, s) if s > q else (s, q + start)
                    boxes.append((p - half, low, p + half, high))
                else:
                    boxes.append((min(p, r) - half, q - half, max(p, r) + half, q + half))
        return boxes

    # ------------------------------------------------------------ what stands about
    def free(self, box, inset=0.1, taken=None):
        x0, y0, x1, y1 = self.box
        return box[0] > x0 + inset and box[1] > y0 + inset and box[2] < x1 - inset and box[3] < y1 - inset \
            and not any(box[0] < t[2] and box[2] > t[0] and box[1] < t[3] and box[3] > t[1] for t in (self.taken if taken is None else taken))

    def stand(self, name, v=None, near=0.8, tries=40, flat=False, by=None, stray=False):
        """Puts it on the ground. near: how often it is along an edge. flat: it lies under everything else. by: a
        place it should be close to. stray: it may stand on the driveway too, but never where one walks."""
        best = None
        rng, room, (x0, y0, x1, y1) = self.rng, self.room, self.box
        v = room.pick(name) if v is None else v
        part = room.parts.parts[room.parts.number[name, v, ()]]
        low, high = part["low"], part["high"]
        for _ in range(tries):
            side = rng.randrange(4) if rng.random() < near else None
            turn = ((0, -90, 180, 90)[side] if side is not None else rng.choice((0, 90, 180, -90))) + rng.uniform(-7, 7)
            a = math.radians(turn)
            c, s = math.cos(a), math.sin(a)
            spots = [(c * x - s * y, s * x + c * y) for x in (low[0], high[0]) for y in (low[1], high[1])]
            p, q, r, t = (pick(one[n] for one in spots) for pick in (min, max) for n in (0, 1))
            if r - p > x1 - x0 - 1 or t - q > y1 - y0 - 1:
                continue
            x, y = rng.uniform(x0 - p + 0.3, x1 - r - 0.3), rng.uniform(y0 - q + 0.3, y1 - t - 0.3)
            gap = rng.uniform(0.3, 0.55)
            x, y = {0: (x, y1 - t - gap), 1: (x1 - r - gap, y), 2: (x, y0 - q + gap), 3: (x0 - p + gap, y)}.get(side, (x, y))
            box = x + p, y + q, x + r, y + t
            if flat:                              # not under the building, but on driveways and paths
                if all(box[0] > c + 0.1 or box[2] < a - 0.1 or box[1] > d + 0.1 or box[3] < b - 0.1 for a, b, c, d in self.built) and self.box[0] < box[0] and self.box[1] < box[1] and box[2] < self.box[2] and box[3] < self.box[3]:
                    return room.put(room.new(name, v), self.matrix(x, y, LEVEL + 0.0008, turn))
                continue
            fits = self.free(box)
            if stray and not fits:                # it must leave more than half of the driveway
                fits = self.lane and self.free(box, taken=[t for t in self.taken if t not in self.drives]) and max(self.lane[2] - box[2], box[0] - self.lane[0]) > 1.6
            if fits and by:                       # the closest of a few
                far = math.dist(by, (x, y))
                if best is None or far < best[0]:
                    best = far, x, y, turn, box
                continue
            if fits:
                best = 0, x, y, turn, box
                break
        if best:
            _, x, y, turn, box = best
            self.taken.append((box[0] - 0.12, box[1] - 0.12, box[2] + 0.12, box[3] + 0.12))
            return room.put(room.new(name, v), self.matrix(x, y, LEVEL + 0.0005, turn))
        return None

    def things(self):
        rng, room = self.rng, self.room
        space = (self.box[2] - self.box[0]) * (self.box[3] - self.box[1]) - (self.house[2] - self.house[0]) * (self.house[3] - self.house[1])
        busy = self.much * space / 250 * (1 - (0.75 if self.garden.kept == "neat" else 0.5) * self.garden.share)            # 1 for a yard of the usual size
        def some(often):                          # noqa: E306
            many = often * busy
            return int(many) + (rng.random() < many % 1)
        for side, line, a, b, near, face in self.solid_faces:            # what leans against a wall
            for _ in range(some(0.7)):
                name = rng.choice(("Leaning things", "Leaning things", "Firewood", "Bench"))
                spot, v = rng.uniform(*face.ends), room.pick(name)
                part = room.parts.parts[room.parts.number[name, v, ()]]
                p, q = yard.span(face, spot, part["low"][0], part["high"][0])
                deep = 1.05
                box = (p, *sorted((face.line, face.line + face.way * deep)), q)
                box = self.inward((box[0], box[1], box[3], box[2]) if face.side % 2 == 0 else (box[1], box[0], box[2], box[3]))
                if self.free(box, -0.3) and yard.hang(room, face, name, spot, 0, v, standing=True):
                    self.taken.append(box)
        x0, y0, x1, y1 = self.box
        ends = sorted(((x0, y0), (x1, y0), (x0, y1), (x1, y1)), key=lambda c: -math.dist(c, self.door.at) - rng.uniform(0, 5))
        heaps, gate = ends[:rng.choice((1, 1, 2))], (self.gate, y0 + 1)          # rough things are kept together, away from the door
        water = rng.choice(ends[1:])
        if self.much > 0.5 and rng.random() < 0.4:        # a lorry has to reach it
            self.stand("Skip", by=(self.gate, y0 + 5))
        if rng.random() < 0.35:
            self.stand("Water tank", by=water)
        for name, often, near, by in (("Pallets", 1.6, 0.85, heaps), ("Scrap", 1.4, 0.9, heaps), ("Heap", 0.5, 0.6, heaps), ("Blocks", 0.7, 0.85, heaps), ("Drum", 1.6, 0.85, heaps), ("Cable drum", 0.7, 0.6, heaps),
                                      ("Wheelbarrow", 0.7, 0.5, heaps), ("Wheelie bin", 0.5, 1.0, [gate]), ("Cone", 0.8, 0.3, [gate, *heaps]), ("Crate", 1.0, 0.7, [self.door.at, *heaps]), ("Bucket", 1.0, 0.5, [self.door.at, water]),
                                      ("Tyres", 0.5, 0.9, [heaps[0], self.garage and self.garage.box[:2] or heaps[-1]])):
            for _ in range(some(often)):
                self.stand(name, rng.choice((1, 3, 7)) if name == "Crate" else None, near, by=rng.choice(by), tries=14)
        for _ in range({"tidy": rng.choice((0, 0, 1)), "messy": rng.choice((2, 3, 4))}.get(room.clutter, rng.choice((0, 1, 2)))):       # and some where they do not belong
            name = rng.choice(("Bucket", "Crate", "Cone", "Wheelbarrow", "Pallets", "Drum", "Tyres"))
            self.stand(name, rng.choice((1, 3, 7)) if name == "Crate" else 0 if name == "Tyres" else 1 if name == "Drum" else None, 0.0, stray=True)
        for _ in range(some(rng.choice((0, 0, 1.5, 3)))):
            self.stand("Puddle", None, 0.1, flat=True)
        for _ in range(some(3.5)):                # light litter that blew up against the edges
            name = rng.choice(("Drink can", "Drink can", "Packet", "Loose paper", "Cup"))
            self.stand(name, rng.choice((3, 4)) if name == "Drink can" else rng.choice((2, 3)) if name == "Cup" else None, 0.75, stray=True)
        if self.lane:                             # where cars stand
            for _ in range(rng.choice((0, 1, 1, 2))):
                x0, y0, x1, y1 = self.lane
                room.put(room.new("Oil stain"), self.matrix(rng.uniform(x0 + 0.7, x1 - 0.7), rng.uniform(y0 + 1.2, y1 - 0.8), LEVEL + 0.0012, rng.uniform(0, 360)))
