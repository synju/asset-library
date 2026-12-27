"""Rooms thought up by engine/maker, in C++, instead of plan.py. Only after use(), as in drone-nn, or when ROOM_MAKER=cpp is set.

It decides the same things with the same dice, so the same number gives the same room. fill() turns a plan.Room into that one;
dress() swaps materials like looks.py. What is cut to size (walls, roofs, sheds) still gets its boxes from sketch.py here.
Build it once: cd engine/maker; cmake -B build -G Ninja; ninja -C build. ROOM_MAKER_LIBRARY names another libmaker.so.
"""

import ctypes
import functools
import json
import os
import random
from pathlib import Path
from types import SimpleNamespace

import numpy as np

LIBRARY = Path(__file__).resolve().parent.parent / "engine" / "maker" / "build" / "libmaker.so"


used = False


def use():
    """From now on in this program, but not in those it starts: Blender packs the ready made items this needs."""
    global used
    _load()                                       # here, as rooms are made on other threads
    used = True


def wanted():
    return used or os.environ.get("ROOM_MAKER") == "cpp"


@functools.cache
def _load():
    """The library, and the ready made items in it."""
    import pack
    file = os.environ.get("ROOM_MAKER_LIBRARY") or str(LIBRARY)
    if not os.path.exists(file):
        raise RuntimeError(f"the room maker is not built: {file} is missing, see the top of {__file__}")
    lib = ctypes.CDLL(file)
    pointer, text = ctypes.c_void_p, ctypes.c_char_p
    for name, back, given in (
            ("maker_new", pointer, (text,)), ("maker_problem", text, ()), ("maker_make", pointer, (pointer, *[text] * 8)), ("maker_room_free", None, (pointer,)),
            ("maker_room_json", text, (pointer,)), ("maker_room_places", ctypes.c_size_t, (pointer, ctypes.POINTER(ctypes.POINTER(ctypes.c_double)))),
            ("maker_room_first", ctypes.c_uint64, (pointer,)), ("maker_room_last", ctypes.c_uint64, (pointer,)),
            ("maker_dress", pointer, (pointer, text, ctypes.c_int, ctypes.POINTER(text), ctypes.c_size_t, ctypes.c_int64, ctypes.c_int, ctypes.POINTER(ctypes.c_double), ctypes.c_double)),
            ("maker_dressed_json", text, (pointer,)), ("maker_dressed_free", None, (pointer,))):
        function = getattr(lib, name)
        function.restype, function.argtypes = back, given
    return lib, _sure(lib, lib.maker_new(str(pack.PARTS).encode()))


def _sure(lib, made):
    if not made:
        raise RuntimeError(f"engine/maker: {lib.maker_problem().decode()}")
    return made


def _tuples(one):
    if isinstance(one, list):
        return tuple(_tuples(each) for each in one)
    return {key: _tuples(each) for key, each in one.items()} if isinstance(one, dict) else one


def _think(*asked):
    """All about a room, where its items are, and what the dice of fast.c came to."""
    lib, maker = _load()
    made = _sure(lib, lib.maker_make(maker, *(None if one is None else str(one).encode() for one in asked)))
    try:
        at = ctypes.POINTER(ctypes.c_double)()
        many = lib.maker_room_places(made, ctypes.byref(at))
        return _tuples(json.loads(lib.maker_room_json(made))), np.ctypeslib.as_array(at, (many, 3, 4)).copy(), lib.maker_room_last(made)
    finally:
        lib.maker_room_free(made)


def fill(room, kind, seed, condition=None, size=None, clutter=None, layout=None, garden=None, upkeep=None):
    """Turns a plan.Room into another one, as its own make() does."""
    about, where, dice = _think(kind, seed, condition, size, clutter, layout, garden, upkeep)
    room.key = kind, seed, condition, size, clutter, layout, garden, upkeep
    room.size, room.clutter, room.layout, room.garden, room.upkeep = size, clutter, layout, garden, upkeep
    room.kind, room.seed, room.dark = kind, seed, []
    room.rng = random.Random()
    room.rng.setstate((3, (*about["dice"]["words"], about["dice"]["at"]), about["dice"]["kept"]))
    for name in ("condition", "facing", "wide", "deep", "high", "under", "joists", "top", "over", "middle", "doorstep", "door", "plot", "reach"):
        setattr(room, name, about[name])
    for name in ("windows", "window_walls", "doors", "ways", "screens", "goals", "solids", "blocks", "skylights", "inner"):
        setattr(room, name, list(about[name]))
    room.hidden, room.between = ([(np.array(way), box) for way, box in about[name]] for name in ("hidden", "between"))
    room.around, room.entry = SimpleNamespace(**about["around"]), np.array(about["entry"])
    room.much = {(k, x): much for k, x, much in about["much"]}
    room.lawn = {"tall": about["lawn"]["tall"], "boxes": list(about["lawn"]["boxes"])}
    room.sheds = [SimpleNamespace(**one) for one in about["sheds"]]
    room.used = {name: list(many) for name, many in about["used"].items()}
    _rooms(room, about)
    _pieces(room, about, where, dice)


def _rooms(room, about):
    """The areas, the doorways between them and the walls, which point at each other."""
    place = room.place = SimpleNamespace(**about["place"])
    room.areas = place.areas = [SimpleNamespace(**one) for one in place.areas]
    place.doorways = [SimpleNamespace(**one) for one in place.doorways]
    place.voids, place.stubs, place.pillars = list(place.voids), list(place.stubs), list(place.pillars)
    room.walls = [SimpleNamespace(**one) for one in about["walls"]]
    for wall in room.walls:
        wall.area = room.areas[wall.area]
        wall.holes = [(*hole, place.doorways[which] if hole[4] == "Opening" else which) for *hole, which in wall.holes]
    for doorway in place.doorways:
        if doorway.leaf:
            doorway.leaf = SimpleNamespace(**{**doorway.leaf, "wall": room.walls[doorway.leaf["wall"]]})
    room.here = room.areas[about["here"]]


def _pieces(room, about, where, dice):
    """Does in fast.c what was done while the room was thought up, in the same order, now with what is cut to size as well."""
    import plan
    import sketch
    fast, own = room.fast, room.room

    def numbers(row):
        kept.append(np.array(row, np.float64))
        return kept[-1].ctypes.data
    kept = []
    fast.empty_room(own, dice)
    fast.set_room(own, room.wide, room.deep, room.high, room.under, room.joists)
    for w in room.walls:
        row = (*w.at, plan.TURNS[w.side], w.length, plan.STICKS.get(w.surface, 0.0), plan.FLAT_ABOVE.get(w.surface, 99.0), plan.LEAST_WIDE.get(w.surface, 0.0))
        if fast.add_wall(own, numbers(row)) < 0:
            raise RuntimeError("too many walls for one room")
    for box in room.solids:
        if fast.add_solid(own, numbers(box)) < 0:
            raise RuntimeError("too many walls for one room")
    clears, walked = list(about["clears"]), about["walked"]
    room.items = []
    for n in range(len(about["items"]) + 1):
        while clears and clears[0][0] == n:
            fast.keep_clear(own, *clears.pop(0)[1:])
        if walked and walked[0] == n:
            goals = np.array(walked[1], np.float64).reshape(-1, 2)
            fast.walk(own, room.entry.ctypes.data, goals.ctypes.data, len(goals), plan.WALKER, 1)
        if n == len(about["items"]):
            break
        name, variant, look, sizes, wall, along, cut, taken = about["items"][n]
        item = plan.Item(name, variant, look, sizes)
        if cut:
            item.sketch, item.piece = sketch.draw(name, variant, **sizes), fast.pieces(own)
            rows = np.array(item.sketch.rows, np.float64)
            fast.put_many(own, where[n].ctypes.data, rows.ctypes.data, len(rows))
        else:
            item.piece, item.wall, item.along = fast.put(own, room.number(item), where[n].ctypes.data, taken), wall, along
        room.items.append(item)
    fast.set_area(own, numbers(room.here.box))
    inner = np.array(room.inner, np.float64)
    if not fast.set_yard(own, numbers(room.plot), inner.ctypes.data, len(inner)):
        raise RuntimeError("too many rooms for one building")


def dress(name, variant, recipes, look, lamp=None):
    """As sketch.dress: the materials of a thing as [kind, args, settings], swapped for this look."""
    lib, maker = _load()
    texts = [one if isinstance(one, str) else one["recipe"] for one in recipes]
    on, colour, power = lamp or (None, None, 1)
    made = _sure(lib, lib.maker_dress(maker, name.encode(), variant, (ctypes.c_char_p * len(texts))(*(one.encode() for one in texts)), len(texts), look,
                                      0 if on is None else 1 if on else 2, (ctypes.c_double * 3)(*colour) if colour else None, power))
    try:
        return json.loads(lib.maker_dressed_json(made))
    finally:
        lib.maker_dressed_free(made)
