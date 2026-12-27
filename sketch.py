"""Walls, floors and ceilings without Blender.

They are cut to size for every room, so they cannot be saved ready made like everything
else. Their models (room.py, more_room.py) only use boxes and rods, so here those same
functions run with a stand-in for kit.py that notes the boxes and rods down instead of
building a mesh. looks.py runs the same way, so a look number gives the same textures as
in Blender.
"""

import functools
import importlib
import json
import random
import sys
import types
from pathlib import Path

import maker

HERE = Path(__file__).resolve().parent
OUTSIDE = []
BOX, ROD, WEDGE = 0, 1, 2                         # the first shapes in the parts file; after the wedge comes one that falls


def _recipe(kind):
    @functools.cache
    def make(*args, **settings):
        return {"recipe": json.dumps([kind, args, settings])}
    return make


scan, plain, paint, glass, art, cardboard, leaf = (_recipe(k) for k in ("scan", "plain", "paint", "glass", "art", "cardboard", "leaf"))


class Model:
    """Takes the same calls as kit.Model, as far as walls, floors and ceilings use it."""

    def __init__(self, rng):
        self.rng = rng
        self.rows = []                            # middle, turn, size, shape: see put_many in fast.c
        self.grain = []                           # how the texture lies: shift, and which way it runs (-1: with its neighbours)
        self.slots = []                           # material of each row
        self.materials = []

    def _add(self, x, y, z, turn, size, shape, material, flow, along):
        if material not in self.materials:
            self.materials.append(material)
        self.slots.append(self.materials.index(material))
        self.rows.append((x, y, z, *turn, *size, shape))
        if flow:
            self.grain.append((x, y, z, -1))
        else:
            shift = [self.rng.uniform(0, 3) for _ in range(3)]
            self.grain.append((*shift, size.index(max(size)) if along is None else along))

    def box(self, size, at, material, bevel=0.002, turn=(0, 0, 0), flow=False, along=None):
        self._add(at[0], at[1], at[2] + size[2] / 2, turn, tuple(size), BOX, material, flow, along)

    def rod(self, radius, length, at, material, axis="z", top=None, bevel=0.0015, sides=32, turn=None):
        up = axis == "z" and not turn
        spin = turn or {"z": (0, 0, 0), "x": (0, 90, 0), "y": (90, 0, 0)}[axis]
        self._add(at[0], at[1], at[2] + (length / 2 if up else 0), spin, (2 * radius, 2 * radius, length), ROD, material, False, None)

    def wedge(self, size, at, material, down=False):
        self._add(at[0], at[1], at[2] + size[2] / 2, (0, 0, 0), tuple(size), WEDGE + down, material, True, None)

    def panel(self, width, height, thick, material, holes=(), at=(0, 0, 0)):
        x0, y0, z0 = at
        xs = sorted({-width / 2, width / 2, *(h[0] for h in holes), *(h[0] + h[2] for h in holes)})
        for left, right in zip(xs, xs[1:]):
            middle = (left + right) / 2
            low = 0.0
            for a, b in [*sorted((h[1], h[1] + h[3]) for h in holes if h[0] < middle < h[0] + h[2]), (height, height)]:
                if a - low > 1e-6:
                    self.box((right - left, thick, a - low), (x0 + middle, y0, z0 + low), material, flow=True)
                low = b


def _stand_in():
    kit = types.ModuleType("kit")
    models = {}

    def model(name, shapes=3, goes="floor"):
        def keep(function):
            models.setdefault(name, []).append((function, shapes))
            return function
        return keep

    vars(kit).update(
        MODELS=models, model=model, TEXTURES=HERE / "textures", _image=None, _new=None, _node=None,
        scan=scan, plain=plain, paint=paint, glass=glass, art=art, cardboard=cardboard, leaf=leaf,
        # as at the end of the materials in kit.py
        steel=lambda: plain("steel", (0.56, 0.57, 0.58), 0.30, 1.0),
        dark_steel=lambda: plain("dark steel", (0.16, 0.16, 0.17), 0.42, 1.0),
        black_plastic=lambda: plain("black plastic", (0.018, 0.018, 0.02), 0.45, bump=0.12),
        white_plastic=lambda: plain("white plastic", (0.74, 0.73, 0.69), 0.38),
        pine=lambda: scan("plywood", 0.7, value=1.35),
        oak=lambda: scan("wood_table_worn", 0.9, value=1.5),
        old_wood=lambda: scan("rough_wood", 0.8, turn=True))
    return kit


@functools.cache
def _load():
    """The model functions and looks.py, tied to the stand-in. The real kit.py, if Blender
    has it loaded, is put back afterwards."""
    names = ("kit", "room", "more_room", "outside", "sheds", "lines", "looks")
    kept = {name: sys.modules.pop(name, None) for name in names}
    kit = sys.modules["kit"] = _stand_in()
    try:
        room = importlib.import_module("room")
        importlib.import_module("more_room")
        OUTSIDE[:] = [importlib.import_module("outside").ROLLUP]
        importlib.import_module("sheds")
        importlib.import_module("lines")
        looks = importlib.import_module("looks")
    finally:
        for name in names:
            sys.modules.pop(name, None)
            if kept[name]:
                sys.modules[name] = kept[name]
    return kit.MODELS, room, looks


def sizes():
    """(width and height of the door, of every window)."""
    room = _load()[1]
    return room.DOOR, room.WINDOWS


def rollup():
    """(width and height of the roll-up door)."""
    _load()
    return OUTSIDE[0]


def draw(name, variant, **sizes):
    made = Model(random.Random(f"{name}{variant}"))
    left = variant
    for function, shapes in _load()[0][name]:
        if left < shapes:
            break
        left -= shapes
    function(made, left, **sizes)
    return made


class _Thing(dict):
    def __init__(self, name, variant, materials):
        super().__init__(model=name, variant=variant)
        self.name, self.data = name, types.SimpleNamespace(materials=materials)


def dress(name, variant, recipes, look, lamp=None, prints=None):
    """The materials of a thing as [kind, args, settings], after looks.py swapped them for
    this look. lamp: None, or (on, colour, power)."""
    if maker.wanted():
        return maker.dress(name, variant, recipes, look, lamp)
    looks = _load()[2]
    if prints and not looks.PRINTS:
        looks.PRINTS.update({family: {n: ("", {}) if drawn else None for n, drawn in names.items()} for family, names in prints.items()})
    thing = _Thing(name, variant, [{"recipe": r} if isinstance(r, str) else r for r in recipes])
    if look:
        looks.dress(thing, look)
    if lamp:
        looks.switch(thing, *lamp)
    return [json.loads(m["recipe"]) for m in thing.data.materials]
