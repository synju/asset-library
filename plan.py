"""Decides what a random room looks like, in milliseconds and without Blender.

    room = plan.make("Workshop", 7)

The same number always gives the same room. Blender (shuffle.py) builds the real thing
from it; training flies in it directly: room.rays, room.touches, room.spot.

Things are placed the way they would really stand: furniture against walls and clear of
doors and windows, small items on surfaces found in the mesh itself, nothing overlapping.
The items come ready made from parts/, see pack.py. The fitting itself is in fast/fast.c.
layouts.py says which shape a place has and which rooms are in it, workshop.py what stands in them.
"""

import ctypes
import fcntl
import functools
import json
import math
import random
from pathlib import Path
from types import SimpleNamespace

import numpy as np

import layouts
import maker
import openings
import pack
import plots
import views
import roofs
import sketch
import yard
from conditions import CONDITIONS

HERE = Path(__file__).resolve().parent
PARTS = pack.PARTS
WIDTHS = tuple(4.5 + 0.25 * n for n in range(9))  # rooms come in these widths, so what runs along them can be ready made
SIZES = {None: (WIDTHS, (3.7, 5.4)), "small": (WIDTHS[:3], (3.7, 4.2)), "large": (WIDTHS[-3:], (4.8, 5.4))}    # widths, and how deep
CLUTTER = {None: (0.45, 1.0), "tidy": (-0.35, -0.1), "messy": (0.9, 1.3)}         # how full, 1 is a lot
DROPS = (0.35, 0.6, 0.85)                         # how far blinds are down
STICKS = {4: 0.035, 5: 0.016, 6: 0.1, 7: 0.104, 9: 0.075, 10: 0.012, 11: 0.015}   # how far these walls stick out
FLAT_ABOVE = {4: 1.06, 5: 1.55, 10: 0.09, 11: 1.29}                   # above this height they do not
LEAST_WIDE = {6: 99.0, 7: 0.95, 9: 0.95}          # narrower things would hang free between the studs
JOISTS = {4: 0.17, 5: 0.14, 3: 0.004}             # how far these ceilings hang down
THICK = 0.12                                      # of a wall; between two rooms there are two
BACK, RIGHT, FRONT, LEFT = range(4)               # the way a wall is at
TURNS = (0, -90, 180, 90)                         # and how it is turned for that
HEIGHTS = 2.7, 3.2                                # rooms are one of these
SMALL_WINDOW = 8                                  # the one for a bathroom
INSIDE = {"bathroom": 1.0, "office": 0.75, "kitchen": 0.55, "store": 0.4}, 0.3      # how often a room has a real door, and a corridor
SKIN = 0.10                                       # the outer layer of the building's walls
FACE = THICK + SKIN                               # from the face in the room to the one outside
EAVES = 0.10                                      # how far above the ceiling the roof starts
ROLLUPS = 0.5                                     # how often there is a roll-up door, if there is a wall for it
SKYLIGHTS = 0.45                                  # how often there are windows in the roof
COVERS = 0.15, 0.15, 0.045, 0.036, 0.1, 0.06, 0.06          # how thick the roof is with each cover
OPEN = 0.45                                       # how often a window that can open is open
NOWHERE = math.nan
WALKER = 0.28                                     # half as wide as a walkway


def sizes_of(name, variant=0):
    """The sizes this is saved in: what plan.py asks for, and pack.py makes."""
    if name in ("Door", "Window", "Roll-up door"):
        return [{"part": n} for n in range(openings.parts_of(name, variant))]
    windows = sketch.sizes()[1]
    if name == "Fence":
        return [{"part": 0}, {"part": 1}]
    if name == "Beam":
        return [{"length": w} for w in WIDTHS]
    if name == "Pipe":
        return [{"length": n} for n in (2.4, *(round(w - 0.1, 3) for w in WIDTHS))]
    if name == "Duct":
        return [{"length": n} for n in (2.2, 3.4, *(round(w - 0.1, 3) for w in WIDTHS))]
    if name == "Door leaf":
        return [{"hand": 1}, {"hand": -1}]
    if name == "Window sill":
        return [{"width": w} for w in sorted({round(w + 0.12, 3) for w, _ in windows})]
    if name == "Blinds":
        return [{"width": w, "drop": d} for w, d in sorted({(round(w + 0.06, 3), round(h * f, 3)) for w, h in windows for f in DROPS if h > 0.5})]
    return [{}]


def behind(box):
    """The hole for a window in the roof: its edges end inside the boards of the shaft, or both would show in one place."""
    return box[0] - 0.01, box[1] - 0.01, box[2] + 0.01, box[3] + 0.01


class Parts:
    """The ready made items, loaded once per process and shared between processes."""

    def __init__(self):
        with pack.locked(fcntl.LOCK_SH):
            about = json.loads((PARTS / "parts.json").read_text())
            self.tri, self.node, self.skin, self.slot, self.small = (
                np.load(PARTS / f"{name}.npy", mmap_mode="r") for name in ("tri", "node", "skin", "slot", "pictures"))
        self.parts, self.counts, self.prints = about["parts"], about["counts"], about["prints"]
        self.pictures = {name: n for n, name in enumerate(about["pictures"])}
        fast = self.fast = ctypes.CDLL(str(HERE / "fast" / "fast.so"))
        whole, real, pointer = ctypes.c_int, ctypes.c_double, ctypes.c_void_p
        for name, back, given in (
                ("add_shape", whole, (pointer, pointer, pointer, pointer, pointer, pointer, whole)),
                ("new_room", pointer, ()), ("free_room", None, (pointer,)), ("empty_room", None, (pointer, ctypes.c_uint64)),
                ("set_room", None, (pointer, real, real, real, real, whole)), ("add_wall", whole, (pointer, pointer)),
                ("add_solid", whole, (pointer, pointer)), ("set_area", None, (pointer, pointer)), ("undo", None, (pointer,)),
                ("walk", whole, (pointer, pointer, pointer, whole, real, whole)),
                ("put", whole, (pointer, whole, pointer, whole)), ("on_wall", None, (pointer, whole, real, real, real, pointer)),
                ("put_many", None, (pointer, pointer, pointer, whole)), ("keep_clear", None, (pointer, whole, real, real, real, real, real)),
                ("against_wall", whole, (pointer, whole, ctypes.c_uint64, real, real, real, real, whole, whole)),
                ("on_floor", whole, (pointer, whole, pointer, real, whole, whole)),
                ("on_top", whole, (pointer, whole, whole, whole, whole, whole)), ("hang", whole, (pointer, whole, real, real, ctypes.c_uint64, real, real, whole)),
                ("stand", whole, (pointer, whole, real, real, real)),
                ("from_ceiling", whole, (pointer, whole, whole, whole)), ("wall_of", whole, (pointer,)), ("along_of", real, (pointer,)),
                ("in_wall", whole, (pointer, pointer, real)), ("pieces", whole, (pointer,)), ("places", None, (pointer, pointer, pointer)), ("crowding", real, (pointer, pointer, real)),
                ("rays", None, (pointer, pointer, pointer, whole, real, pointer)),
                ("looks", None, (pointer, pointer, pointer, whole, whole, real, pointer, pointer)), ("below", None, (pointer, pointer, pointer, pointer, real, pointer)),
                ("spot", whole, (pointer, pointer, real, real, real, real, real, real, whole, pointer)), ("can_fly", whole, (pointer, pointer, pointer, real, real)), ("set_yard", whole, (pointer, pointer, pointer, whole)),
                ("new_body", pointer, (pointer, pointer, whole)), ("touches", whole, (pointer, pointer, pointer, pointer))):
            function = getattr(fast, name)
            function.restype, function.argtypes = back, given
        self.kept, self.number = [], {}           # kept: arrays the C side points into
        for part in self.parts:
            levels = np.array(part["levels"], np.float64).reshape(-1, 7)
            sizes = [np.array(part[key], np.float64) for key in ("low", "high", "foot")]
            self.kept.append((levels, sizes))
            shape = fast.add_shape(self.tri.ctypes.data + 36 * part["first"], self.node.ctypes.data + 32 * part["node"],
                                   *(s.ctypes.data for s in sizes), levels.ctypes.data, len(levels))
            self.number[part["name"], part["variant"], tuple(part["sizes"].values())] = shape


@functools.cache
def parts():
    try:
        return Parts()
    except FileNotFoundError as problem:
        raise RuntimeError(f"the ready made items are missing: run blender -b --factory-startup -P {HERE / 'pack.py'}") from problem


class Item:
    """Something in the room. piece: its number there. sketch: for walls, floors and
    ceilings, the boxes they are made of; their pieces start at that number."""
    __slots__ = ("name", "variant", "look", "sizes", "piece", "wall", "along", "sketch")

    def __init__(self, name, variant, look, sizes, piece=-1, made=None):
        self.name, self.variant, self.look, self.sizes, self.piece, self.sketch = name, variant, look, sizes, piece, made
        self.wall = self.along = None


class Room:
    def __init__(self, kind, seed, condition=None, size=None, clutter=None, layout=None, garden=None, upkeep=None):
        self.parts = parts()
        self.fast = self.parts.fast
        self.room = self.fast.new_room()
        self.buffer = np.zeros(12)
        self.at = self.buffer.ctypes.data
        self.make(kind, seed, condition, size, clutter, layout, garden, upkeep)

    def __del__(self):
        if getattr(self, "room", None):
            self.fast.free_room(self.room)
            self.room = None

    def make(self, kind, seed, condition=None, size=None, clutter=None, layout=None, garden=None, upkeep=None):
        """Turns this room into another one. size: "small" or "large", clutter: "tidy" or "messy",
        layout: one of layouts.KINDS, garden and upkeep: see garden_plan.py; None for any."""
        if maker.wanted():                        # the same room, thought up in C++
            return maker.fill(self, kind, seed, condition, size, clutter, layout, garden, upkeep)
        self.key = kind, seed, condition, size, clutter, layout, garden, upkeep        # all that makes it this room
        self.size, self.clutter, self.layout, self.garden, self.upkeep = size, clutter, layout, garden, upkeep
        rng = self.rng = random.Random(f"room {kind} {seed}")
        self.kind, self.seed = kind, seed
        self.fast.empty_room(self.room, rng.getrandbits(64))
        self.items, self.used = [], {}
        self.windows, self.window_walls = [], []  # windows: middle, way it faces, (width, height)
        self.dark = []                            # only Blender needs these: black blocks against light leaks
        self.hidden, self.screens, self.goals = [], [], []
        self.much = {}                            # how far open each door and window is, by wall and place
        # boxes inside walls, with the way the wall faces; walls between rooms, for light: which way, where, from, to, a doorway from, to, height; where one must be able to walk
        self.solids = []                          # where nothing can be put: inside of walls, and outside
        self.blocks = []                          # what a camera cannot go through: all walls, and the roof
        self.lawn = {"tall": 0.0, "boxes": []}     # where grass is mown, and how high it stands: see garden_plan.py
        self.sheds = []                           # other buildings one can fly into: see plots.py
        self.doors = []                           # all doors to outside, shut or not: the same three of each
        self.ways = []                            # open doors and windows, of those too: middle, way it faces, (width, height)
        self.between = []                         # boxes inside the outer walls, with the way out: nobody sees what is in there
        drawn = rng.choice(sorted(CONDITIONS))
        self.condition = condition or drawn
        KINDS[kind](self)
        self.facing = (0, -90, 180, 90)[rng.choice(self.window_walls)] + rng.uniform(-14, 14)   # the sun comes in at one of the windows
        sun = CONDITIONS[self.condition]["sun"]
        sun = sun if sun and sun[3] < 0.03 else None      # behind clouds it only gives soft shadows
        self.around = views.choose(rng, rng.choice, self.plot, sun and views.sun_way(sun[0], self.facing), 90 + (0, -90, 180, 90)[self.window_walls[0]], night=CONDITIONS[self.condition]["view"][0] < 0.1)     # what is far away

    # ------------------------------------------------------------ choosing things
    def new_look(self):
        return 0 if self.rng.random() < 0.3 else self.rng.randrange(1, 10 ** 6)

    def pick(self, name, but=None):
        """A shape not used yet, or the least used. but: not that one."""
        used = self.used.setdefault(name, [0] * self.parts.counts[name])
        least = min(n for v, n in enumerate(used) if v != but)
        return self.rng.choice([v for v, n in enumerate(used) if n == least and v != but])

    def new(self, name, variant=None, look=None, **sizes):
        variant = self.pick(name) if variant is None else variant
        self.used.setdefault(name, [0] * self.parts.counts[name])[variant] += 1
        return Item(name, variant, self.new_look() if look is None else look, sizes)

    def number(self, item):
        return self.parts.number[item.name, item.variant, tuple(item.sizes.values())]

    def keep(self, item, piece):
        if piece < 0:
            return None
        item.piece = piece
        self.items.append(item)
        return item

    def put(self, item, where):
        """In this place, without checking for space."""
        spot = np.array(where, np.float64)
        return self.keep(item, self.fast.put(self.room, self.number(item), spot.ctypes.data, 0))

    def on_wall(self, k, x, z, out=0.0):
        self.fast.on_wall(self.room, k, x, z, out, self.at)
        return self.buffer.tolist()

    # ------------------------------------------------------------ walls
    # A wall is its number in self.walls. x runs along it from its middle.
    def wall(self, side, line, a, b, where, outer=False):
        """side: BACK and so on. line: where its face is, from a to b. where: the room it belongs to."""
        x, y = ((a + b) / 2, line) if side in (BACK, FRONT) else (line, (a + b) / 2)
        one = SimpleNamespace(side=side, line=line, ends=(a, b), at=(x, y), length=b - a, area=where, outer=outer, holes=[], surface=None, number=len(self.walls))
        self.walls.append(one)
        return one

    @staticmethod
    def along(wall, spot):
        """How far along the wall a spot is, from its middle."""
        off = spot[wall.side % 2] - wall.at[wall.side % 2]
        return off if wall.side in (BACK, LEFT) else -off

    def walls_of(self, where):
        """The walls around a room, going round a corner that is missing."""
        x0, y0, x1, y1 = where.box
        void, close = where.void, lambda a, b: abs(a - b) < 1e-6
        for side, line, a, b in ((BACK, y1, x0, x1), (RIGHT, x1, y0, y1), (FRONT, y0, x0, x1), (LEFT, x0, y0, y1)):
            if void:
                flat = side in (BACK, FRONT)
                edge, low, high = (void[3 if side == BACK else 1], void[0], void[2]) if flat else (void[2 if side == RIGHT else 0], void[1], void[3])
                if close(edge, line):
                    a, b = (a, low) if close(high, b) else (high, b)
            outer = close(abs(line), (self.deep if side in (BACK, FRONT) else self.wide) / 2)
            self.wall(side, line, a, b, where, outer)
        if void:
            right, top = close(void[2], x1), close(void[3], y1)
            self.wall(BACK if top else FRONT, void[1] if top else void[3], void[0], void[2], where)
            a, b = void[1], void[3]               # ends a hair behind the face of the other
            self.wall(RIGHT if right else LEFT, void[0] if right else void[2], *((a + 0.0015, b) if top else (a, b - 0.0015)), where)
            where.corner = void[0] if right else void[2], void[1] if top else void[3], -1 if right else 1, -1 if top else 1

    def body(self, wall, a, b, z0, z1, thick=THICK):
        """The box behind part of the face of a wall."""
        out = 1 if wall.side in (BACK, RIGHT) else -1
        c, d = sorted((wall.line, wall.line + out * thick))
        return (a, c, z0, b, d, z1) if wall.side in (BACK, FRONT) else (c, a, z0, d, b, z1)

    def solid(self, box):
        self.solids.append(box)
        if self.fast.add_solid(self.room, np.array(box, np.float64).ctypes.data) < 0:
            raise RuntimeError("too many walls for one room")

    def cut_to_size(self, name, variant, look, where, **sizes):
        self.used.setdefault(name, [0] * self.parts.counts[name])[variant] += 1
        made = sketch.draw(name, variant, **sizes)
        rows, spot = np.array(made.rows, np.float64), np.array(where, np.float64)
        self.items.append(Item(name, variant, look, sizes, self.fast.pieces(self.room), made))
        self.fast.put_many(self.room, spot.ctypes.data, rows.ctypes.data, len(rows))

    def shell(self):
        """Floors, ceiling, walls with a door and windows, and what is seen outside."""
        rng = self.rng
        door_size, window_sizes = sketch.sizes()
        widths, deep = SIZES[self.size]
        drawn = rng.choices(list(layouts.KINDS), list(layouts.KINDS.values()))[0]
        place = self.place = layouts.draw(rng, self.layout or drawn, rng.choice(widths), rng.uniform(*deep), self.size)
        self.wide, self.deep, self.high = place.wide, place.deep, rng.choice(HEIGHTS)
        self.areas, self.walls, joints = place.areas, [], []
        for where in self.areas:
            self.walls_of(where)
        main = self.areas[0]
        for x0, y0, x1, y1 in place.stubs:        # a wall into the room: a face on each side
            upright = x1 - x0 < y1 - y0
            for side, line in ((RIGHT, x0), (LEFT, x1)) if upright else ((BACK, y0), (FRONT, y1)):
                self.wall(side, line, *((y0, y1) if upright else (x0, x1)), main)
        for d in place.doorways:                  # a hole in both walls
            sides = [w for w in self.walls if w.side % 2 != d.along and abs(w.line - d.at[d.along]) < layouts.GAP / 2 + 1e-6 and w.ends[0] < d.at[1 - d.along] < w.ends[1]]
            for w in sides:
                w.holes.append((self.along(w, d.at), 0, d.wide, d.high, "Opening", d))
            joints.append((d, sides))

        floor = self.pick("Floor")
        ceiling = rng.choice([v for v in range(self.parts.counts["Ceiling"]) if v != 5 or len(self.areas) == 1])   # its few beams would miss the small rooms
        self.under = self.high - JOISTS.get(ceiling, 0)
        self.joists = ceiling if ceiling in (4, 5) else 0

        def split(wall):
            """Where walls that stand in the room meet this one."""
            n = wall.side % 2
            return [self.along(wall, [(s[0] + s[2]) / 2, (s[1] + s[3]) / 2]) for s in place.stubs
                    if min(abs(s[1 - n] - wall.line), abs(s[3 - n] - wall.line)) < 1e-6 and wall.ends[0] < (s[n] + s[n + 2]) / 2 < wall.ends[1]]

        def cut(wall, wide, tall, low, what, which, edge=0.35):
            reach = wall.length / 2 - wide / 2 - edge
            for _ in range(40 if reach >= 0 else 0):
                x = rng.uniform(-reach, reach)
                if all(abs(x - h[0]) > (wide + h[2]) / 2 + 0.45 for h in wall.holes) and all(abs(x - s) > wide / 2 + 0.25 for s in split(wall)):
                    wall.holes.append((x, low, wide, tall, what, which))
                    return True
            return False

        first = next((a for a in self.areas if a.job == "corridor"), main)     # where you come in
        outer = [w for w in self.walls if w.outer and w.area is first]
        rng.shuffle(outer)
        if first is not main:                     # at its end, if one of them is outside
            outer.sort(key=lambda w: w.length)
        if not any(cut(w, *door_size, 0, "Door", self.pick("Door"), 0.2) for w in outer):
            raise RuntimeError("no wall with space for the door")

        if rng.random() < ROLLUPS:                # and the big one, for what does not fit through that
            free = [w for w in self.walls if w.outer and w.area is main]
            rng.shuffle(free)
            any(cut(w, *sketch.rollup(), 0, "Roll-up door", self.pick("Roll-up door"), 0.3) for w in free)

        # All windows have their tops on one line, that of the doors, and a building has one kind of them, and a
        # narrower one for where that does not fit. On a wall they are spaced evenly.
        head = max(door_size[1], *(h[3] for w in self.walls for h in w.holes if h[4] == "Roll-up door"), 0)
        usual_window = self.pick("Window", SMALL_WINDOW)
        narrow = rng.choice([n for n in (5, 6, 7) if n != usual_window])

        def windows(wall, many, kinds=(usual_window, narrow), edge=0.35):
            """Puts so many in the longest free part of a wall, fewer if there is no space."""
            marks = sorted([(-wall.length / 2, -wall.length / 2 + edge - 0.45), (wall.length / 2 - edge + 0.45, wall.length / 2),
                            *((h[0] - h[2] / 2, h[0] + h[2] / 2) for h in wall.holes), *((x + 0.2, x - 0.2) for x in split(wall))])
            space, a = max((q[0] - p[1], p[1]) for p, q in zip(marks, marks[1:]))
            for v in kinds:
                w, h = window_sizes[v]
                for n in range(many, 0, -1):
                    gap = (space - n * w) / (n + 1)
                    if gap >= 0.45 - 1e-9:
                        for k in range(n):
                            wall.holes.append((a + gap + w / 2 + k * (w + gap), round(head - h, 4), w, h, "Window", v))
                        return True
            return False

        for where in self.areas:
            free = [w for w in self.walls if w.outer and w.area is where]
            if where is main:
                for w in rng.sample(free, min(len(free), rng.choice((1, 2, 2, 2, 3)))):
                    windows(w, rng.choice((1, 1, 2)) if w.length > 2.5 else 1)
            elif where.job == "bathroom":         # small and high
                rng.shuffle(free)
                any(windows(w, 1, (SMALL_WINDOW,), 0.15) for w in free)
            else:                                 # or it would be black in there by day
                rng.shuffle(free)
                any(windows(w, 1) for w in free) or any(windows(w, 1, (v,)) for v in (6, 5) for w in free)
        if not any(h[4] == "Window" for w in self.walls for h in w.holes):
            any(windows(w, 1, (v,)) for v in (usual_window, 6, 5) for w in self.walls if w.outer)

        for d, sides in joints:
            d.leaf = self.inner_door(d, sides, split)

        usual, looks = rng.choice((0, 1, 1, 2, 3, 4, 5, 8)), {}
        self.fast.set_room(self.room, self.wide, self.deep, self.high, self.under, self.joists)
        for where in self.areas:
            wet = {"kitchen": (1, 3, 5, 11, 11, 11), "bathroom": (10, 10, 11, 11, 11, 5)}.get(where.job)
            where.surface = rng.choice(wet) if wet else usual if where is main or rng.random() < 0.45 else rng.choice((0, 1, 1, 2, 3, 8, 8))
            around = [w for w in self.walls if w.area is where]
            for w in around:
                w.surface = where.surface
            if not wet and rng.random() < 0.65:
                w = rng.choice([w for w in around if w.length > 2] or around)
                w.surface = rng.choice((0, 1, 2, 3, 8) if w.length <= 2 or any(h[4] != "Window" for h in w.holes) else (0, 1, 2, 3, 6, 7, 8, 9))
            where.walls = sum(1 << w.number for w in around)
        for w in self.walls:
            row = np.array((*w.at, TURNS[w.side], w.length, STICKS.get(w.surface, 0.0), FLAT_ABOVE.get(w.surface, 99.0), LEAST_WIDE.get(w.surface, 0.0)), np.float64)
            if self.fast.add_wall(self.room, row.ctypes.data) < 0:
                raise RuntimeError("too many walls for one room")

        level = (1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1)
        flat = lambda x, y, z=0.0: (1, 0, 0, x, 0, 1, 0, y, 0, 0, 1, z)        # noqa: E731
        for where in self.areas:
            x0, y0, x1, y1 = where.box
            v = rng.choice((9, 9, 7, 2)) if where.job in ("kitchen", "bathroom") else floor if where is main or rng.random() < 0.4 else self.pick("Floor")
            self.cut_to_size("Floor", v, looks.setdefault(("Floor", v), self.new_look()), flat((x0 + x1) / 2, (y0 + y1) / 2), width=x1 - x0 + 0.24, depth=y1 - y0 + 0.24,
                             gaps=tuple((a - (x0 + x1) / 2, b - (y0 + y1) / 2, c - (x0 + x1) / 2, d - (y0 + y1) / 2) for a, b, c, d in self.gaps()))
        rooms = [r for a in self.areas for r in layouts.rooms_of(a)]
        self.over = self.roof_shape(rooms)
        self.skylights = self.look_up()
        self.cut_to_size("Ceiling", ceiling, self.new_look(), (*level, self.high), width=self.wide + 0.24, depth=self.deep + 0.24, gaps=(*self.gaps(), *(roofs.turned_box(behind(one[0]), self.over[1]) for one in self.skylights)))
        for w in self.walls:
            k, v = w.number, w.surface
            cuts = tuple((x - wide / 2, z, wide, h) for x, z, wide, h, *_ in w.holes)
            self.cut_to_size("Walls", v, looks.setdefault(("Walls", v), self.new_look()), self.on_wall(k, 0, 0), width=w.length, height=self.high + 0.08, holes=cuts)
            for x, z, wide, h, what, n in w.holes:
                if what == "Opening":
                    self.fast.keep_clear(self.room, k, x, 0, wide + 0.12, h + 0.1, 0.95 if n.leaf and n.leaf.wall is w else 0.75)
                    continue
                much = self.hang_in(what, n, self.on_wall(k, x, z))
                self.much[k, x] = much
                {"Door": self.doorway, "Roll-up door": self.big_doorway, "Window": self.glazed}[what](k, x, z, wide, h, n, much)
            if not w.outer:
                self.behind(w)
        self.skin()

        def out(w):
            return STICKS.get(w.surface, 0.0) + 0.022

        trim, look = rng.randrange(4), self.new_look()
        for d, sides in joints:
            c, s = (1, 0) if d.along else (0, 1)
            self.cut_to_size("Opening", trim, look, (c, -s, 0, d.at[0], s, c, 0, d.at[1], 0, 0, 1, 0), width=d.wide, height=d.high,
                             depth=round(layouts.GAP + 2 * max([out(w) for w in sides], default=0.022), 4))
            if d.leaf:
                self.hang_door(d, max(out(w) for w in sides) + 0.0025)
        for where in self.areas:                  # the corner that sticks into the room
            if where.void:
                x, y, sx, sy = where.corner
                far = max(out(w) for w in self.walls if w.area is where)
                self.cut_to_size("Post", trim % 3, look, flat(x + sx * (far - 0.05) / 2, y + sy * (far - 0.05) / 2), width=far + 0.05, depth=far + 0.05, height=self.high + 0.02)
        for stub, (one, other) in zip(place.stubs, zip(*[iter(w for w in self.walls if not w.outer and w.area is main and self.is_stub(w))] * 2)):
            x0, y0, x1, y1 = stub
            wide = layouts.GAP + 2 * max(out(one), out(other))
            upright, bx = x1 - x0 < y1 - y0, main.box
            if upright:                           # over its free end
                end = y1 if abs(y0 - bx[1]) < 1e-6 else y0
                self.cut_to_size("Post", trim % 3, look, flat((x0 + x1) / 2, end), width=wide, depth=0.07, height=self.high + 0.02)
            else:
                end = x1 if abs(x0 - bx[0]) < 1e-6 else x0
                self.cut_to_size("Post", trim % 3, look, flat(end, (y0 + y1) / 2), width=0.07, depth=wide, height=self.high + 0.02)
        kind, look = rng.randrange(1, 5), self.new_look()
        for x, y, thick in place.pillars:
            thick = {1: min(thick, 0.2), 2: min(thick, 0.2), 4: max(thick, 0.23)}.get(kind, thick)
            self.cut_to_size("Post", kind, look, flat(x, y), width=thick, depth=thick, height=self.high + 0.02)
            self.solid((x - thick / 2, y - thick / 2, 0, x + thick / 2, y + thick / 2, self.high))
            self.blocks.append(self.solids[-1])

        for x0, y0, x1, y1 in (*place.voids, *(a.void for a in self.areas if a.void)):       # what is not part of the building
            self.solid((x0, y0, -1, x1, y1, 9))
        self.middle = self.open_spot(main)
        self.enter(main)

    # ------------------------------------------------------------ from outside
    def gaps(self):
        """Where the ceiling is left out: corners that are not building, up to the middle of the wall."""
        half, out = (self.wide / 2, self.deep / 2), []
        for void in (*self.place.voids, *(a.void for a in self.areas if a.void)):
            out.append(tuple(c + math.copysign(1, c) if abs(abs(c) - half[n % 2]) < 1e-6 else c + (THICK if n < 2 else -THICK) for n, c in enumerate(void)))
        return tuple(out)

    def skin(self):
        """The outer walls, the ground and the roof, around whatever shape the rooms make together."""
        rng, high = self.rng, self.high
        rooms = [r for a in self.areas for r in layouts.rooms_of(a)]
        _, edges = layouts.outline(rooms, FACE)
        shape, quarters, cover = self.over
        v, look = self.pick("Outer wall"), self.new_look()
        style = rng.choice((0, 1, 1, 2, 2, 3))
        faces = []                                # for what hangs on them
        for side, line, a, b, more_a, more_b in edges:
            if side in (BACK, FRONT):             # these go on into the corners, the others end at them
                low, up = a - SKIN * more_a, b + SKIN * more_b
            else:
                low, up = a + SKIN * (not more_a), b - SKIN * (not more_b)
            middle, turn = (low + up) / 2, math.radians(TURNS[side])
            c, s_, way = math.cos(turn), math.sin(turn), 1 if side in (BACK, RIGHT) else -1
            base = line - way * FACE
            x, y = (middle, base) if side in (BACK, FRONT) else (base, middle)
            holes, ways_out, taken = [], [], []
            for w in self.walls:
                if w.side != side or not w.outer or abs(w.line - base) > 0.01:
                    continue
                for hx, z, wide, h, what, n in w.holes:
                    spot = self.spot_of(w, hx)
                    if what != "Opening" and a < spot < b:
                        along = (spot - middle) * (1 if side in (BACK, LEFT) else -1)
                        holes.append((round(along - wide / 2, 5), round(z + 0.06, 5), wide, h))
                        taken.append((spot, z, wide, h, what, n, self.much.get((w.number, hx), 0)))
                        if what != "Window":
                            ways_out.append((spot - wide / 2, spot + wide / 2, h))      # looking around one gets out by any door, also one that is hardly open
            ends = (not more_a, not more_b) if side in (BACK, LEFT) else (not more_b, not more_a)

            def above(spot, line=line, side=side):
                """How much higher the wall goes on there."""
                return roofs.rise(shape, roofs.turned(*((spot, line) if side in (BACK, FRONT) else (line, spot)), -quarters)[1])
            cuts = [low, up]
            if shape[0] == "gable" and (side + quarters) % 2:     # the ridge comes out here
                top = roofs.turned(0, (shape[2] + shape[3]) / 2, quarters)[side % 2]
                cuts = [low, top, up] if low + 0.01 < top < up - 0.01 else cuts
            tops = []
            for p, q in zip(cuts, cuts[1:]):
                one = [round(d, 5) for d in ((p - middle, q - middle, above(p), above(q)) if side in (BACK, LEFT) else (middle - q, middle - p, above(q), above(p)))]
                tops += [tuple(one)] if max(one[2:]) > 0.001 else []
            self.cut_to_size("Outer wall", v, look, (c, -s_, 0, x, s_, c, 0, y, 0, 0, 1, -0.06), width=up - low, height=high + EAVES + 0.06, holes=tuple(holes),
                             corners=tuple(int(e) * (1 if side in (BACK, FRONT) else 2) for e in ends), tops=tuple(tops), style=style)
            faces.append(SimpleNamespace(side=side, line=line, way=way, ends=(a, b), inner=(more_a, more_b), holes=taken, taken=[]))
            near, far = sorted((base, line))

            def block(p, q, z0, z1, near=near, far=far, side=side):
                self.blocks.append((p, near, z0, q, far, z1) if side in (BACK, FRONT) else (near, p, z0, far, q, z1))
            from_ = a
            for p, q, h in sorted(ways_out):
                block(from_, p, -1, high)
                block(p, q, h, high)
                from_ = q
            block(from_, b, -1, high)
            near, far = sorted((base + way * (THICK - 0.02), base + way * (THICK + 0.02)))
            self.between.append((way * np.eye(3)[1 - side % 2], (a - 0.3, near, -0.2, b + 0.3, far, high + 0.2) if side in (BACK, FRONT) else (near, a - 0.3, -0.2, far, b + 0.3, high + 0.2)))
        annex = plots.annex(self, faces)
        yard.dress(self, faces, self.roof(rooms, shape, quarters, cover, faces))
        plots.Plot(self, faces, rooms, FACE, annex)
        self.inner = [(x0 - THICK, y0 - THICK, x1 + THICK, y1 + THICK) for x0, y0, x1, y1 in rooms]      # each room with half its walls
        yard_, inner = np.array(self.plot, np.float64), np.array(self.inner, np.float64)
        if not self.fast.set_yard(self.room, yard_.ctypes.data, inner.ctypes.data, len(inner)):
            raise RuntimeError("too many rooms for one building")

    def inside(self, spot):
        """Is that place in the building? The garage and the shed are not."""
        x, y, z = spot
        return z < self.high and any(a < x < c and b < y < d for a, b, c, d in self.inner)

    def look_up(self):
        """Where there are windows in the roof, over the main room: (rectangle as roofs.py has it, shape, how far open)."""
        rng, (shape, quarters, _) = self.rng, self.over
        if rng.random() > SKYLIGHTS:
            return []
        v = self.pick("Skylight")
        long, wide = rng.uniform(0.7, 1.2), rng.uniform(0.55, 0.9)
        x0, y0, x1, y1 = roofs.turned_box(max(layouts.rooms_of(self.areas[0]), key=lambda r: (r[2] - r[0]) * (r[3] - r[1])), -quarters)
        stops = [roofs.turned_box(b, -quarters) for b in (*self.place.stubs, *((x, y, x, y) for x, y, _ in self.place.pillars))]
        found, y, many = [], None, rng.choice((1, 1, 2, 2, 3))
        for _ in range(60):
            if len(found) == many or x1 - x0 < wide + 1 or y1 - y0 < long + 1:
                break
            x = rng.uniform(x0 + 0.45 + wide / 2, x1 - 0.45 - wide / 2)
            at = rng.uniform(y0 + 0.45 + long / 2, y1 - 0.45 - long / 2) if y is None else y       # they stand in a row
            box = x - wide / 2, at - long / 2, x + wide / 2, at + long / 2
            if shape[0] == "gable" and abs(at - (shape[2] + shape[3]) / 2) < long / 2 + 0.25 or max(roofs.rise(shape, e) for e in box[1::2]) > 1.0:
                continue
            if any(box[0] < b[2] + 0.3 and box[2] > b[0] - 0.3 and box[1] < b[3] + 0.3 and box[3] > b[1] - 0.3 for b in stops) or any(abs(x - (f[0][0] + f[0][2]) / 2) < wide + 0.4 for f in found):
                continue
            y = at
            found.append((box, v, rng.uniform(0.3, 1.0) if v == 3 and rng.random() < 0.5 else 0.0))
        return found

    def in_skylight(self, spots):
        """Which of these places are in the shaft of a window in the roof, right above the ceiling."""
        inside = np.zeros(len(spots), bool)
        for one in self.skylights:
            x0, y0, x1, y1 = roofs.turned_box(one[0], self.over[1])       # with the boards round it, 2 cm
            inside |= (spots[:, 0] > x0 - 0.025) & (spots[:, 0] < x1 + 0.025) & (spots[:, 1] > y0 - 0.025) & (spots[:, 1] < y1 + 0.025) & (spots[:, 2] > self.high - 0.002)
        return inside

    def put_skylights(self, shape, quarters, cover):
        look = self.new_look()
        for (x0, y0, x1, y1), v, much in self.skylights:
            up = -1 if shape[0] == "gable" and (y0 + y1) > shape[2] + shape[3] else 1        # the way the roof rises
            low, high = (roofs.rise(shape, y) for y in ((y0, y1) if up > 0 else (y1, y0)))
            (ax, ay), (bx, by) = roofs.turned(0, up, quarters), roofs.turned(-up, 0, quarters)
            x, y = roofs.turned((x0 + x1) / 2, (y0 + y1) / 2, quarters)
            self.cut_to_size("Skylight", v, look, (ax, bx, 0, x, ay, by, 0, y, 0, 0, 1, self.high), long=round(y1 - y0, 5), wide=round(x1 - x0, 5),
                             low=round(EAVES + low, 5), high=round(EAVES + high, 5), top=COVERS[cover], much=much)
            a, b, c, d = roofs.turned_box((x0, y0, x1, y1), quarters)
            self.solid((a, b, self.high - 0.35, c, d, self.high + 3))        # no lamp hangs under it
            self.windows.append((((a + c) / 2, (b + d) / 2, self.high + 0.06), (0, 0, -1), (c - a, d - b)))

    def roof_shape(self, rooms):
        """(its shape, how many quarters it is turned, what lies on it): see roofs.py."""
        rng = self.rng
        kind = rng.choices(("flat", "lean", "gable"), (0.25, 0.3, 0.45))[0]
        long = self.wide >= self.deep             # the ridge usually runs the long way
        quarters = rng.choice((0, 2)) + (long == (kind != "flat" and rng.random() < 0.15))
        _, low, _, high = roofs.turned_box((-self.wide / 2 - FACE, -self.deep / 2 - FACE, self.wide / 2 + FACE, self.deep / 2 + FACE), -quarters)
        steep = rng.uniform(*{"flat": (0, 0), "lean": (5, 12), "gable": (14, 32)}[kind])
        if high - low > 7:                        # or it would get very high
            steep *= 7 / (high - low)
        least, most = {"flat": (0, 1), "lean": (2, 3) if steep < 9 else (2, 6), "gable": (2, 6)}[kind]
        used = self.used.setdefault("Roof", [0] * self.parts.counts["Roof"])
        return (kind, math.tan(math.radians(steep)), low, high), quarters % 4, rng.choice([n for n in range(least, most + 1) if not used[n]])

    def roof(self, rooms, shape, quarters, cover, faces):
        """The roof with its gutters, chimney and vents. Returns where the drainpipes are: (face, along)."""
        rng, base = self.rng, self.high + EAVES
        turn = math.radians(90 * quarters)
        c, s_ = round(math.cos(turn)), round(math.sin(turn))
        where = lambda x=0.0, y=0.0, z=0.0: (c, -s_, 0, c * x - s_ * y, s_, c, 0, s_ * x + c * y, 0, 0, 1, base + z)        # noqa: E731
        over = rng.uniform(0.1, 0.25) if shape[0] == "flat" else rng.uniform(0.2, 0.42)
        parts, edges = layouts.outline([roofs.turned_box(r, -quarters) for r in rooms], FACE + over)
        self.cut_to_size("Roof", cover, self.new_look(), where(), shape=shape, parts=tuple(r for p in parts for r in layouts.around(p, [behind(one[0]) for one in self.skylights])), edges=tuple(edges), over=over)

        self.put_skylights(shape, quarters, cover)
        runs, pipes, places = [], [], []
        flat, middle = shape[0] == "flat", (shape[2] + shape[3]) / 2
        for side, line, a, b, more_a, more_b in edges:
            down = side == 2 and (shape[0] == "lean" or line < middle) or side == 0 and shape[0] == "gable" and line > middle
            way, wall = (1, line - over) if side == 0 else (-1, line + over)
            if not (down or flat and side % 2 == 0) or b - a < 1.2:
                continue
            z = roofs.rise(shape, line)
            face = next(f for f in faces if (f.side + quarters) % 4 == side and abs(roofs.turned(*((0, f.line) if f.side % 2 == 0 else (f.line, 0)), -quarters)[1] - wall) < 0.01
                        and all(f.ends[0] - 1.0 < roofs.turned(x, wall, quarters)[f.side % 2] < f.ends[1] + 1.0 for x in (a, b)))
            for x in rng.sample((a + over + 0.3, b - over - 0.3), 2)[:1 if b - a < 7 or flat else 2]:
                for off in (0.0, 0.25, 0.5, 0.8, 1.2):
                    x_ = x + (off if x < (a + b) / 2 else -off)
                    along = roofs.turned(x_, wall, quarters)[face.side % 2]
                    if yard.free(face, along - 0.12, along + 0.12, 0, 2.5):
                        face.taken.append((along - 0.13, along + 0.13, 0, 9))
                        pipes.append((x_, line, way, z, wall))
                        places.append((face, along))
                        break
            if down:
                runs.append((a + 0.02, b - 0.02, line, way, z))
        if pipes or runs:
            self.cut_to_size("Gutter", self.pick("Gutter"), self.new_look(), where(), runs=tuple(runs), pipes=tuple(pipes), ground=-base - 0.012)

        self.top = base + max(roofs.rise(shape, y) for _, y0, _, y1 in parts for y in (y0, y1, min(max(middle, y0), y1))) + 0.25
        stands = [((a + c) / 2, (b + d) / 2, 0.75) for (a, b, c, d), *_ in self.skylights]       # what is on it

        def on_roof(half, least=0.0):
            for _ in range(40):
                x0, y0, x1, y1 = rng.choice(parts)
                x, y = (rng.uniform(low, high) if low < high else None for low, high in ((x0 + over + half + 0.3, x1 - over - half - 0.3), (y0 + over + half + 0.3, y1 - over - half - 0.3)))
                if x is None or y is None or roofs.rise(shape, y) < least or shape[0] == "gable" and abs(y - middle) < half + 0.1:
                    continue
                if all(math.hypot(x - a, y - b) > half + c + 0.3 for a, b, c in stands):
                    stands.append((x, y, half))
                    return x, y, roofs.rise(shape, y)
            return None
        if rng.random() < 0.55:
            v = self.pick("Chimney")
            half = 0.31 if v in (0, 2) else 0.1
            deep = 0.0 if flat else half * shape[1] + 0.03
            at = on_roof(half + 0.05, deep)
            if at:                                # from inside the loft to well above the ridge
                up = max(roofs.rise(shape, middle) - at[2] + 0.35, 0.8) if shape[0] == "gable" else rng.uniform(0.7, 1.1)
                self.cut_to_size("Chimney", v, self.new_look(), where(at[0], at[1], at[2] + (0.16 if flat else 0.05)), down=0.12 if flat else deep + 0.05, up=up)
                self.top = max(self.top, base + at[2] + up + 0.5)
        for _ in range(rng.choice((1, 2, 2, 3))):
            v = self.pick("Roof vent")
            at = on_roof(0.25, 0.0 if flat else 0.2 * shape[1] + 0.06)
            if at:
                self.put(self.new("Roof vent", v), where(at[0], at[1], at[2] + (0.16 if flat else 0.055)))

        over_all, _ = layouts.outline([roofs.turned_box(r, -quarters) for r in rooms], FACE)       # the loft, for cameras: in steps
        for x0, y0, x1, y1 in over_all:
            many = 1 if flat else math.ceil((y1 - y0) / 0.5)
            for n in range(many):
                low, high = (y0 + (y1 - y0) * k / many for k in (n, n + 1))
                a, b, d, e = roofs.turned_box((x0, low, x1, high), quarters)
                self.blocks.append((a, b, self.high, d, e, base + 0.17 + max(roofs.rise(shape, low), roofs.rise(shape, high))))
        return places

    def blocked(self, spot, reach):
        """Is a camera there in a wall or the roof? Outside is fine, unlike for in_wall."""
        x, y, z = spot
        return any(a - reach < x < d + reach and b - reach < y < e + reach and c < z < f for a, b, c, d, e, f in self.blocks)

    def hang_in(self, what, v, where):
        """A door or window in its hole, some of them open. Returns how far, 0 to 1."""
        rng, where = self.rng, np.array(where).reshape(3, 4)
        frame = self.put(self.new(what, v, part=0), where)
        many = openings.parts_of(what, v)
        if many == 1:
            return 0.0
        if what == "Window":
            shares = [rng.uniform(0.2, 1.0) if rng.random() < OPEN else 0.0]
        elif openings.rolls(what, v):
            shares = [rng.choices(range(len(openings.LIFTS)), (0.3, 0.15, 0.2, 0.35))[0]]
            self.put(self.new(what, v, frame.look, part=1 + shares[0]), where)
            return openings.LIFTS[shares[0]]
        else:                                     # closed, ajar, half open or wide open
            shares = [rng.choices((0.0, rng.uniform(0.15, 0.38), rng.uniform(0.42, 0.8), rng.uniform(0.85, 1.0)), (0.25, 0.2, 0.2, 0.35))[0]]
        if many == 3:                             # a pair: the other as far, closed, or its own way
            shares.append(rng.choice((shares[0], 0.0, shares[0] * rng.uniform(0.3, 1.0))))
            if what == "Door" and shares[1] < shares[0]:       # of a stable door the top opens first
                shares.reverse()
        for part, much in enumerate(shares, 1):
            self.put(self.new(what, v, frame.look, part=part), where @ openings.move(what, v, part, much))
        return sum(shares) / len(shares)

    def inner_door(self, d, sides, split):
        """Whether a doorway inside has a door, on which side its hinge is and how far it stands open."""
        rng, (often, corridor) = self.rng, INSIDE
        inner = next((w for w in sides if w.area.job in often), None)
        if len(sides) < 2 or rng.random() >= (often[inner.area.job] if inner else corridor):
            return None
        wall = inner or sides[0]
        if wall.area.job == "bathroom":           # it opens outwards, there is no space inside
            wall = sides[1 - sides.index(wall)]
        x = self.along(wall, d.at)

        def beside(way):
            """How much wall there is next to it."""
            ends = [wall.length / 2 - way * x, *(way * (h[0] - x) - h[2] / 2 for h in wall.holes if way * (h[0] - x) > 0.1), *(way * (s - x) - layouts.GAP / 2 for s in split(wall) if way * (s - x) > 0)]
            return min(ends) - d.wide / 2
        ways = sorted((-1, 1), key=beside)
        way = ways[rng.random() > 0.75]
        most = 162 if beside(way) > 0.98 else 93 if beside(way) > 0.08 else 82
        angle = rng.choices((0, rng.uniform(14, 36), rng.uniform(40, 76), rng.uniform(78, most)), (0.2, 0.2, 0.25, 0.35))[0]
        variant = rng.choice((5, 5, 0, 1, 2, 4, 6) if "bathroom" in (w.area.job for w in sides) else (0, 1, 2, 3, 4, 6))
        return SimpleNamespace(wall=wall, hinge=x + way * (d.wide / 2 - 0.034), way=way, angle=angle, variant=variant)

    def hang_door(self, d, out):
        """out: how far the frame stands out from the wall."""
        one, long = d.leaf, 0.87
        m, a = np.array(self.on_wall(one.wall.number, one.hinge, 0, out)).reshape(3, 4), math.radians(one.way * one.angle)
        turned = np.array(((math.cos(a), -math.sin(a), 0, 0), (math.sin(a), math.cos(a), 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))
        self.put(self.new("Door leaf", one.variant, hand=-one.way), m @ turned)
        if one.angle > 90:                        # nothing behind it either
            a = math.radians(one.angle)
            reach = -long * math.cos(a) + 0.1
            self.fast.keep_clear(self.room, one.wall.number, one.hinge + one.way * reach / 2, 0, reach, d.high + 0.1, long * math.sin(a) + 0.12)

    def is_stub(self, wall):
        return any(abs(wall.line - edge) < 1e-6 and abs(wall.ends[0] - ends[0]) < 1e-6 and abs(wall.ends[1] - ends[1]) < 1e-6
                   for x0, y0, x1, y1 in self.place.stubs for edges, ends, way in (((x0, x1), (y0, y1), 1), ((y0, y1), (x0, x1), 0))
                   for edge in edges if wall.side % 2 == way)

    def behind(self, wall):
        """What is inside a wall that has a room on its other side, or nothing at all."""
        openings = sorted((self.spot_of(wall, x), w, h, bool(d.leaf and d.leaf.angle < 5)) for x, _, w, h, what, d in wall.holes if what == "Opening")
        low, parts = wall.ends[0], []
        for x, w, h, _ in openings:
            parts += (low, x - w / 2, 0.0), (x - w / 2, x + w / 2, h)
            low = x + w / 2
        parts.append((low, wall.ends[1], 0.0))
        inward = (1 if wall.side in (FRONT, LEFT) else -1) * np.eye(3)[1 - wall.side % 2]
        for a, b, z in parts:
            if b - a > 1e-6:
                self.solid(self.body(wall, a, b, z, self.high))
                self.blocks.append(self.solids[-1])
                self.hidden.append((inward, self.body(wall, a, b, z - 0.1 * (z == 0), self.high + 0.1, THICK + 0.01)))
        flat, middle = wall.side % 2, wall.line + (THICK if wall.side in (BACK, RIGHT) else -THICK)
        ends = [wall.ends[0], *((a[0] + b[0]) / 2 for a, b in zip(openings, openings[1:])), wall.ends[1]]
        for n, (a, b) in enumerate(zip(ends, ends[1:])):          # the same wall seen from the other room counts once
            if not any(s[0] == flat and abs(s[1] - middle) < 0.01 and s[2] - 0.01 <= a and b <= s[3] + 0.01 for s in self.screens):
                x, w, h, shut = openings[n] if openings else (0, 0, 0, True)
                w, h = (0, 0) if shut else (w, h)
                self.screens.append((flat, middle, a, b, x - w / 2, x + w / 2, h))

    @staticmethod
    def spot_of(wall, x):
        """The other way round from along: x or y in the room of a place on a wall."""
        return wall.at[wall.side % 2] + (x if wall.side in (BACK, LEFT) else -x)

    def open_spot(self, where):
        """The place in a room that is furthest from its walls."""
        x0, y0, x1, y1 = where.box
        blocks = [b for b in (where.void, *self.place.stubs, *((x, y, x, y) for x, y, _ in self.place.pillars)) if b]

        def space(spot):
            x, y = spot
            return min([x - x0, x1 - x, y - y0, y1 - y, *(math.hypot(max(b[0] - x, 0, x - b[2]), max(b[1] - y, 0, y - b[3])) for b in blocks)])
        middle = (x0 + x1) / 2, (y0 + y1) / 2
        if not blocks:
            return middle
        spots = [(x0 + (x1 - x0) * a / 16, y0 + (y1 - y0) * b / 16) for a in range(3, 14) for b in range(3, 14)]
        return max(spots, key=lambda s: space(s) - 0.12 * math.dist(s, middle))

    def enter(self, where):
        """From now on things are put in this room."""
        self.here = where
        self.fast.set_area(self.room, np.array(where.box, np.float64).ctypes.data)

    def doorway(self, k, x, z, w, h, v, much):
        self.door = k, x, w
        m = self.on_wall(k, x, 0, 0.5)
        self.entry = np.array((m[3], m[7]))
        m = self.on_wall(k, x, 0, -FACE - 2.5)
        self.doorstep = m[3], m[7]                # a place in front of the door, outside
        self.fast.keep_clear(self.room, k, x, 0, w + 0.14, h + 0.12, 0.95)
        if v == 5:                                # the barn door slides along its rail
            self.fast.keep_clear(self.room, k, x - 0.75, 0, 1.9, h + 0.25, 0.2)
        self.day_through(k, x, w, h, much, openings.rolls("Door", v))

    def big_doorway(self, k, x, z, w, h, v, much):
        self.fast.keep_clear(self.room, k, x, 0, w + 0.2, h, 0.8 if much > 0.2 else 0.45)
        self.fast.keep_clear(self.room, k, x, h - 0.1, w + 0.2, 0.5, 2.1 if v == 2 else 0.4)
        self.day_through(k, x, w, h, much, True)

    def day_through(self, k, x, w, h, much, rolls):
        """An open door lets in light like a window does."""
        m = self.on_wall(k, x, h / 2)
        self.doors.append(((m[3], m[7], m[11]), (-m[1], -m[5]), (w, h)))
        if much > 0.1:
            part = much if rolls else 1.0
            m = self.on_wall(k, x, h * part / 2)
            self.windows.append(((m[3], m[7], m[11]), (-m[1], -m[5]), (w if rolls else w * math.sin(much * math.pi / 2), h * part)))
            self.window_walls.append(self.walls[k].side)
            self.ways.append(((m[3], m[7], m[11]), (-m[1], -m[5]), (w, h * part)))

    def glazed(self, k, x, z, w, h, v, much):
        where = self.on_wall(k, x, z + h / 2)
        self.windows.append(((where[3], where[7], where[11]), (-where[1], -where[5]), (w, h)))
        self.window_walls.append(self.walls[k].side)
        if much:
            self.ways.append(self.windows[-1])
        self.put(self.new("Window sill", width=round(w + 0.12, 3)), self.on_wall(k, x, z + 0.0015))   # just above the bricks, or both would show
        if v != SMALL_WINDOW and self.rng.random() < (0.2 if much else 0.55):
            self.put(self.new("Blinds", width=round(w + 0.06, 3), drop=round(h * self.rng.choice(DROPS), 3)), self.on_wall(k, x, z + h + 0.03))
        self.fast.keep_clear(self.room, k, x, z - 0.06, w + 0.32, h + 0.2, 0.2)

    # ------------------------------------------------------------ placing: each returns the item, or None if it did not fit
    def fixed(self, item, piece):
        if self.keep(item, piece):
            item.wall, item.along = self.fast.wall_of(self.room), self.fast.along_of(self.room)
            return item
        return None

    def against_wall(self, item, tries=60, walls=None, near=NOWHERE, spread=0.5, corner=0.0, careless=0, careful=True):
        """Stands it with its back to a wall of this room, or of these walls. See fast.c for the others."""
        return self.fixed(item, self.fast.against_wall(self.room, self.number(item), self.here.walls if walls is None else walls,
                                                       near, spread, corner, careless, careful, tries))

    def walkable(self, goals, mark=False):
        spots = np.array(goals, np.float64).reshape(-1, 2)
        return not self.fast.walk(self.room, self.entry.ctypes.data, spots.ctypes.data, len(spots), WALKER, mark)

    def furniture(self, item, tries=60, front=0.45, **where):
        """Something big against a wall, that can be walked up to and leaves the way to everything else open."""
        for _ in range(4):
            if not self.against_wall(item, tries, **where):
                return None
            part = self.parts.parts[self.number(item)]
            m = self.on_wall(item.wall, item.along, 0, part["high"][1] - part["low"][1] + front)
            goals = [*self.goals, (m[3], m[7])]
            if self.walkable(goals):
                self.goals = goals
                return item
            self.fast.undo(self.room)
            self.items.pop()
        return None

    def hang(self, item, low, high, wall=None, near=NOWHERE, tries=50, spread=0.3):
        """Fixes it to a wall, its origin between the two heights."""
        return self.fixed(item, self.fast.hang(self.room, self.number(item), low, high, self.here.walls if wall is None else 1 << wall, near, spread, tries))

    def on_floor(self, item, tries=50, edge=0.75, near=None, careful=True):
        """Stands it anywhere free, more often than not near a wall or something else."""
        if near is not None:
            self.buffer[:2] = near
        return self.keep(item, self.fast.on_floor(self.room, self.number(item), None if near is None else self.at, edge, careful, tries))

    def stand(self, item, x, y, degrees):
        """On the floor in this very place."""
        return self.keep(item, self.fast.stand(self.room, self.number(item), x, y, degrees))

    def on_top(self, item, host, tries=40, face=False, level=0):
        """Puts it on a surface of the host. level: 1 for its lower half, -1 for the upper."""
        return self.keep(item, self.fast.on_top(self.room, self.number(item), host.piece, face, level, tries))

    def from_ceiling(self, item, tries=50, edge=False):
        return self.keep(item, self.fast.from_ceiling(self.room, self.number(item), edge, tries))

    def fill(self, host, names, many, face=(), low=(), high=()):
        """low, high: what goes on the lower and on the upper half of it."""
        for _ in range(many):
            name = self.rng.choice(names)
            self.on_top(self.new(name), host, 25, name in face, (name in low) - (name in high))

    # ------------------------------------------------------------ what is in it
    def places(self):
        """(n, 3, 4) where every piece is, and (n,) which shape it has."""
        many = self.fast.pieces(self.room)
        where, shape = np.empty((many, 3, 4)), np.empty(many, np.int32)
        self.fast.places(self.room, where.ctypes.data, shape.ctypes.data)
        return where, shape

    def rays(self, start, ways, limit):
        """How far each ray gets, at most limit. ways: length 1 each."""
        start, ways = np.array(start, np.float64), np.ascontiguousarray(ways, np.float64).reshape(-1, 3)
        far = np.empty(len(ways))
        self.fast.rays(self.room, start.ctypes.data, ways.ctypes.data, len(ways), limit, far.ctypes.data)
        return far

    def crowding(self, spot, reach):
        spot = np.array(spot, np.float64)
        return self.fast.crowding(self.room, spot.ctypes.data, reach)

    def in_wall(self, spot, reach):
        spot = np.array(spot, np.float64)
        return bool(self.fast.in_wall(self.room, spot.ctypes.data, reach))

    def spot(self, start=None, reach=0.0, lowest=0.3, highest=3.0, gap=0.25, body=0.08, tries=200, outside=0.0):
        """A random free spot: in plain view of start with room to fly there, or anywhere
        clear of the furniture. outside: how often that is in the yard, 0 to 1. None if there is none."""
        begin = None if start is None else np.array(start, np.float64)
        found = np.empty(3)
        return found if self.fast.spot(self.room, None if begin is None else begin.ctypes.data, reach, lowest, highest, gap, body, outside,
                                       tries, found.ctypes.data) else None

    def near_way(self, lowest, highest, gap, tries=12):
        """A random free spot close to an open door or window, on either side, with a straight way to it. None if there is none."""
        for _ in range(tries if self.ways else 0):
            hole, way, (wide, _) = self.rng.choice(self.ways)
            hole = np.array(hole, np.float64)
            x, y, _ = hole
            far, along = self.rng.choice((-1, 1)) * self.rng.uniform(0.6, 1.8), self.rng.uniform(-0.5, 0.5) * (wide + 0.6)
            spot = np.array((x + way[0] * far - way[1] * along, y + way[1] * far + way[0] * along, self.rng.uniform(lowest, highest)))
            if not self.crowding(spot, gap) and self.fast.can_fly(self.room, hole.ctypes.data, spot.ctypes.data, gap, 0.02):
                return spot
        return None

    def through(self, start, reach, gap=0.25, body=0.08, tries=12):
        """A random free spot on the other side of an open door or window, with a straight way there. None if there is none."""
        start = np.array(start, np.float64)
        near = [w for w in self.ways if math.dist(w[0], start) < reach - 0.4]
        for _ in range(tries if near else 0):
            middle, way, (wide, high) = self.rng.choice(near)
            along = self.rng.uniform(-0.5, 0.5) * wide
            hole = np.array((middle[0] - way[1] * along, middle[1] + way[0] * along, middle[2] + self.rng.uniform(-0.5, 0.5) * high))
            line = hole - start
            far = float(np.linalg.norm(line))
            if far < 0.1 or far + 0.4 > reach:
                continue
            spot = hole + line / far * self.rng.uniform(0.4, reach - far)
            if 0.3 <= spot[2] <= 3.0 and self.fast.can_fly(self.room, start.ctypes.data, spot.ctypes.data, gap, body):
                return spot
        return None

    def viewpoint(self):
        """Where to stand and where to look: clear of everything, seeing far."""
        x0, y0, x1, y1 = self.areas[0].box
        x, y, best = (x1 - x0) / 2 - 0.4, (y1 - y0) / 2 - 0.4, None
        middle, centre = np.array((*self.middle, 0)), np.array(((x0 + x1) / 2, (y0 + y1) / 2, 0))
        for sx, sy in ((a, b) for a in (-1, -0.6, -0.25, 0.25, 0.6, 1) for b in (-1, -0.6, -0.25, 0.25, 0.6, 1) if abs(a) == 1 or abs(b) == 1):
            for z in (1.55, 1.75):
                eye = centre + (sx * x, sy * y, z)
                if self.crowding(eye, 0.25) or self.in_wall(eye, 0.1):
                    continue
                look = middle - 0.35 * (eye - middle)
                look[2] = 1.2
                ahead = (look - eye) / np.linalg.norm(look - eye)
                side = np.cross(ahead, (0, 0, 1))
                side /= np.linalg.norm(side)
                up = np.cross(side, ahead)
                ways = np.array([ahead + a * side + b * up for a in (-0.9, -0.6, -0.3, 0, 0.3, 0.6, 0.9) for b in (-0.45, -0.2, 0.05, 0.3)])
                far = self.rays(eye, ways / np.linalg.norm(ways, axis=1, keepdims=True), 4.5)
                score = float((far - 3 * (far < 1.1)).mean())
                if best is None or score > best[0]:
                    best = score, eye, look
        if best is None:                          # nowhere clear along the walls: high up in the middle
            return middle + (0, 0, self.under - 0.35), centre + (x, y, 0.8)
        return best[1:]



import workshop  # noqa: E402

KINDS = {"Workshop": workshop.furnish}            # a new kind of room is a function like this one


def make(kind, seed, condition=None, size=None, clutter=None, layout=None, garden=None, upkeep=None):
    return Room(kind, seed, condition, size, clutter, layout, garden, upkeep)
