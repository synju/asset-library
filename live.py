"""Turns random rooms into files a real-time viewer can draw.

    blender -b --factory-startup -P live.py

waits for lines on stdin like {"kind": "Workshop", "seed": 7, "folder": "/some/folder"}, if wanted
with "condition", "size", "clutter", "layout", "garden" and "upkeep" as in plan.py,
and answers with JSON lines: {"doing": "..."} on the way and {"done": 7} at the end.

The items are ready made (fine.py), only walls, floor and ceiling are built here. All the
soft light in the room (sky, lamps, light bouncing around) is worked out in some seconds by glow.py and
stored for spots on the mesh, which is cut finely enough to hold it. The sky, every way the sun
shines and every kind of lamp are kept apart, so the viewer can make any time of day out of them and
go from one to the other. The direct sun and the strongest lamps are left to the viewer, because
their shadows are sharp. "condition" is the room's own time of day, "times" has all of them.

folder/room.json   materials, times of day, lamps, camera, what is outside the windows
folder/room.bin    points: place, normal, texture place, edge, place in shade.bin (edge: 2 more for what is outside: there light from outside is
                   really "outer" times stronger, see conditions.py), which spot of light.bin; then triangles
folder/light.bin   the light of every spot, a layer for each source, see pack in fast/glow.c
folder/pieces.bin  in which pieces it is drawn, see detail.py: zones, boxes, rows
folder/loose.bin   the light things that move in Play, one after the other as in loose_of: points (place from its middle, normal, texture
                   place, edge), then triangles. They are in none of the other files
folder/shade.bin   how much of the light of the windows reaches every flat surface indoors, see panes.py
folder/ground.bin  how open the ground of the plot is, a byte for every 3 cm, for the shade of what stands on it
"""

import ctypes
import json
import math
import os
import random
import re
import shutil
import sys
import time
import traceback
from pathlib import Path

import bpy
from concurrent.futures import ThreadPoolExecutor

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit  # noqa: E402

for extra in ("light_furniture", "floor_items", "bench_items", "tools", "wall_ceiling",
              "more_room", "more_lights", "more_floor", "more_bench", "more_walls", "outside", "facade", "edges", "yard_things", "vehicles", "cars", "sheds", "outbuildings", "lines", "overhead", "plants", "litter", "prints"):
    __import__(extra)
import detail  # noqa: E402
import fine  # noqa: E402
import glow  # noqa: E402
import pack  # noqa: E402
import panes  # noqa: E402
import plan  # noqa: E402
import sharper  # noqa: E402
import shuffle  # noqa: E402
import sketch  # noqa: E402
import views  # noqa: E402
from conditions import CONDITIONS, DARK, LAMPS, LOOKS, NIGHT_LOOKS, OUTER, lamps_of, sky_of  # noqa: E402
import layouts  # noqa: E402
import litter  # noqa: E402

VERSION = 42                                      # one more whenever rooms made before are not good enough any more
THICK = 0.235                                     # metres: from the inside of an outer wall to just past its outside
COVER = 0.05                                      # metres: the steps of how low rain falls, in ground.bin
LAWN = 0.05, 0.3                                  # metres: the squares of lawn_of
OUTSIDE = "Outer wall", "Ground", "Kerb", "Yard wall", "Roof", "Gutter", "Chimney", "Shutters"        # these need less detail


def say(**words):
    print("@" + json.dumps(words), flush=True)


# ------------------------------------------------------------------ geometry

def unseen(soup, room):
    """Triangles on the outside of the room: the backs of its walls and so on."""
    middle, away = soup[:, :, :3].mean(1), soup[:, :, 3:6].mean(1)
    half = np.array((room.wide / 2, room.deep / 2))
    out = np.zeros(len(soup), bool)
    for n in (0, 1):
        for s in (-1, 1):
            out |= (middle[:, n] * s > half[n] + 0.002) & (away[:, n] * s > 0.7)
    out |= (middle[:, 2] < -0.002) & (away[:, 2] < 0.7)
    out |= (middle[:, 2] > room.high + 0.002) & (away[:, 2] > -0.3)
    for inward, box in room.hidden:               # and all that is inside a wall between two rooms
        low, high = np.array(box[:3]) - 0.002, np.array(box[3:]) + 0.002
        low[inward < 0] += 0.022
        high[inward > 0] -= 0.022
        out |= ((soup[:, :, :3] > low) & (soup[:, :, :3] < high)).all((1, 2)) & (away @ inward < 0.5)
    for way, box in room.between:                 # and between the two layers of the outer walls
        out |= ((soup[:, :, :3] > box[:3]) & (soup[:, :, :3] < box[3:])).all((1, 2)) & (np.abs(away @ way) > 0.7)
    return out


def spread(which, spots, *given):
    """which(spots, *given) for all of them, in parts at the same time. It looks at each place by itself; what is as long as spots in
    given is cut up with it."""
    many, ends = len(spots), np.linspace(0, len(spots), 1 + max(1, min(12, len(spots) // 100000))).astype(int)
    parts = [[one[a:b] if isinstance(one, np.ndarray) and len(one) == many else one for one in (spots, *given)] for a, b in zip(ends, ends[1:])]
    with ThreadPoolExecutor(8) as pool:
        return np.concatenate(list(pool.map(lambda part: which(*part), parts)))


def outdoors(spots, room):
    """Which of these places, with the way they face, are outside of the rooms."""
    at, inside = spots[:, :3] + 0.03 * spots[:, 3:6], np.zeros(len(spots), bool)
    for area in room.areas:
        for x0, y0, x1, y1 in layouts.rooms_of(area):
            inside |= (at > (x0 - 0.07, y0 - 0.07, -0.2)).all(1) & (at < (x1 + 0.07, y1 + 0.07, room.high + 0.07)).all(1)
    def reaches(x0, y0, x1, y1, x, y):
        return (at[:, :2] > (x0 - x, y0 - y)).all(1) & (at[:, :2] < (x1 + x, y1 + y)).all(1)
    slack = layouts.GAP + 0.01                      # straight out from a room only: round its corners is the outside of the house
    beside = [np.any([reaches(*box, slack, 0.07) | reaches(*box, 0.07, slack) for box in layouts.rooms_of(area)], 0) for area in room.areas]       # once for each room, however many boxes it is made of
    inside |= (np.sum(beside, 0) > 1) & (at[:, 2] > -0.2) & (at[:, 2] < room.high + 0.07)       # in the wall between two rooms
    return ~inside | room.in_skylight(at)         # the room's daylight starts at the lower end of a shaft: the shaft itself has the light of the sky


def doorways(spots, names, openings):
    """Which of these places are a door to outside or the sides of its opening. Those are as bright as things on the side one
    looks from: no line between indoors and outdoors runs across them. names: the item each is of, "" for the walls.
    openings: room.ways for what light comes in at, and room.doors for the shut ones too."""
    found, door = np.zeros(len(spots), bool), np.isin(names, ("Door", "Door leaf", "Roll-up door"))
    for middle, way, (w, h) in openings:
        if len(way) == 3 and abs(way[2]) > 0.5 or middle[2] - h / 2 > 0.1:
            continue
        off, way = spots[:, :3] - np.array(middle), np.array((*way, 0)[:3], np.float64)
        out, aside = -(off @ way), np.abs(off @ np.array((-way[1], way[0], 0)))
        found |= door & (np.hypot(out, aside) < w * 1.15)
        found |= (names == "") & (out > -0.05) & (out < THICK) & (spots[:, 5] < 0.5) & (aside < w / 2 + 0.06) & (np.abs(off[:, 2]) < h / 2 + 0.09) & (np.abs(spots[:, 3:6] @ way) < 0.5)
    return found


# What cloth over a window comes in. None near black: from below, in its own shadow, that is a hole in the picture.
# Here and not in looks.py: that would save all items again.
AWNINGS = [(0.66, 0.2, 0.13), (0.27, 0.5, 0.35), (0.3, 0.44, 0.64), (0.76, 0.62, 0.4), (0.72, 0.71, 0.66), (0.74, 0.52, 0.2)]


def shell_of(room):
    """Walls, floor and ceiling, prepared like the ready made items. Also their materials."""
    materials, soups, shells = [], [], []
    for thing in [t for t in bpy.context.scene.objects if t.type == "MESH" and t.get("model") != "Outside view"]:
        if thing.get("model") == "Awning":        # its materials: a rail, the cloth, for a striped one the light stripes, its arms
            thing.data.materials[1] = kit.plain("awning", random.Random(f"awning {thing.get('look', 0)}").choice(AWNINGS), 0.85, bump=0.3, grain=300)
            if thing["variant"] == 0:
                thing.data.materials[2] = kit.plain("awning light", (0.7, 0.68, 0.62), 0.85, bump=0.3, grain=300)
        slot = np.array([materials.index(m) if m in materials else materials.append(m) or len(materials) - 1
                         for m in thing.data.materials], np.int32)
        got = fine.corners_of(thing, thing.matrix_world, slot)
        soups.append((*got, len(thing.data.vertices)))
        shells.append(np.full(len(got[1]), 5 if thing.get("model") in ("Skylight", "Shed", "Garage") else 3 if thing.get("model") in OUTSIDE else 1 if thing.get("model") else 2, np.int8))   # 2: only keeps light out, 5: seen from inside too
        thing.hide_render = True
    soup, kind, corners, many = fine.join(soups)
    shell = np.concatenate(shells)
    shell[unseen(soup, room) & (shell == 1)] = 2  # still needed: they give the walls their thickness for the sun
    return fine.prepare(soup, kind, corners, many, shell), [m["recipe"] for m in materials]


def nudge(fast, made, moves, boxes):
    """Moves items a fraction of a millimetre where their faces share a plane: see light.c."""
    faces = []
    for one, move in zip(made, moves):
        way = one["face"][:, :3] @ np.linalg.inv(move[:, :3])
        way /= np.linalg.norm(way, axis=1, keepdims=True)
        size = np.linalg.norm(move[:, :3], axis=0).max()
        faces.append(np.column_stack((way, one["face"][:, 3:6] @ move[:, :3].T + move[:, 3], one["face"][:, 6] * size)))
    first = np.cumsum([0] + [len(f) for f in faces], dtype=np.int32)
    faces, boxes, by = np.ascontiguousarray(np.concatenate(faces), np.float64), np.array(boxes, np.float64).reshape(-1, 6), np.zeros((len(made), 3))
    call(fast.nudge, len(made), first, faces, boxes, by)
    for move, one in zip(moves, by):
        move[:, 3] += one


def call(function, *given):
    function.restype = None
    function(*(ctypes.c_void_p(one.ctypes.data) if isinstance(one, np.ndarray) else one for one in given))


# ------------------------------------------------------------------ materials

# Which way the grain of a wood runs in its picture: 1 across, 2 up (measured: where it changes least). Close by the shader draws fibres that way.
FIBRES = {**dict.fromkeys(("blue_painted_planks", "dark_wood", "green_rough_planks", "old_wood_floor", "plywood", "wood_floor_worn", "wood_peeling_paint_weathered", "wood_planks", "wood_table_worn", "yard_birch"), 1),
          **dict.fromkeys(("brown_planks_03", "fine_grained_wood", "kitchen_wood", "rosewood_veneer1", "rough_wood", "synthetic_wood", "weathered_planks", "wood_table_001", "yard_bark", "bark_brown_02"), 2)}


def describe(recipe, folder):
    """A material in words the viewer understands."""
    kind, args, more = json.loads(recipe) if isinstance(recipe, str) else recipe
    names = {"scan": ("texture", "size", "tint", "saturation", "value", "bump", "metal", "rough", "turn", "family"),
             "plain": ("name", "colour", "rough", "metal", "bump", "grain", "glow", "coat"),
             "paint": ("name", "colour", "rough", "wear", "under", "under_metal"),
             "glass": ("name", "tint", "rough", "dirt"), "art": ("name", "svg", "width", "rough", "glow", "coat"),
             "cardboard": ("shade",), "leaf": ("name", "colour", "other", "rough", "through")}[kind]
    words = {**dict(zip(names, args)), **more, "kind": kind}
    if kind == "scan" and words["texture"] in FIBRES:
        words["grain"] = FIBRES[words["texture"]]
    words.pop("svg", None)
    words.pop("width", None)
    if kind == "art":
        words["picture"] = f"{re.sub(r'[^A-Za-z0-9]+', '_', words['name'])}.png"
        shutil.copyfile(kit.ART / f"{words['name']}.png", folder / words["picture"])
    return words


def outside(room):
    """What is far away: which round photo, how it is turned, and how far and around what: see views.py."""
    far = room.around
    return {"picture": f"around_{far.name}.jpg", "heading": far.heading, "far": far.far, "middle": [*far.middle, views.GROUND + views.TALL], "ground": views.GROUND}


def lawn_of(room, points, sites, solid, folder):
    """Where short grass grows and whose light it gets, for a viewer that draws its blades: two pictures of the plot from above.
    solid: triangles that are no leaves; no blade grows through those that lie on the lawn.
    First one byte for every FINE square, then for every WIDE one the number of the light of the ground there."""
    lawn, (x0, y0, x1, y1) = room.lawn, room.plot
    if not lawn["boxes"]:
        return {"tall": 0}
    wide, high = (math.ceil((b - a) / LAWN[1]) for a, b in ((x0, x1), (y0, y1)))
    many = round(LAWN[1] / LAWN[0])
    x, y = (a + (np.arange(n * many) + 0.5) * LAWN[0] for a, n in ((x0, wide), (y0, high)))
    grass = np.zeros((high * many, wide * many), bool)
    for a, b, c, d in lawn["boxes"]:
        grass[np.ix_((y > b) & (y < d), (x > a) & (x < c))] = True
    middle, normal = solid.mean(1), np.cross(solid[:, 1] - solid[:, 0], solid[:, 2] - solid[:, 0])
    flat = solid[(middle[:, 2] > -0.008) & (middle[:, 2] < lawn["tall"] * 1.2) & (np.abs(normal[:, 2]) > 4e-4) & (np.abs(normal[:, 2]) > 0.9 * np.linalg.norm(normal, axis=1))]
    flat, x, y, bare = np.ascontiguousarray(flat[..., :2], np.float64), *(np.ascontiguousarray(one, np.float64) for one in (x, y)), np.zeros(grass.shape, np.uint8)
    room.fast.mow(ctypes.c_void_p(flat.ctypes.data), len(flat), *(ctypes.c_void_p(one.ctypes.data) for one in (x, y)), len(x), len(y), ctypes.c_double(LAWN[0]), ctypes.c_void_p(bare.ctypes.data))
    grass &= bare == 0
    low = np.flatnonzero((np.abs(points[:, 2] + 0.012) < 0.002) & (points[:, 5] > 0.9))
    cell = ((points[low, :2] - (x0, y0)) / LAWN[1]).astype(int)
    fits = ((cell >= 0) & (cell < (wide, high))).all(1)
    whose = np.full((high, wide), -1, np.int32)
    whose[cell[fits, 1], cell[fits, 0]] = sites[low[fits]]
    while (whose < 0).any() and (whose >= 0).any():         # empty ones take that of a neighbour
        for way, axis in ((1, 0), (-1, 0), (1, 1), (-1, 1)):
            other = np.roll(whose, way, axis)
            whose = np.where(whose < 0, other, whose)
    with open(folder / "lawn.bin", "wb") as file:
        file.write(np.maximum(whose, 0).astype(np.float32).tobytes() + (255 * grass).astype(np.uint8).tobytes())
    return {"tall": lawn["tall"], "wide": wide, "high": high, "side": LAWN[1], "fine": many}


def loose_of(item, data, about, move, kinds, words, file):
    """Writes a light thing that can be knocked about to loose.bin, and says what it is: see flying/things.cpp in drone-nn. It is left out of the
    light, as no shadow should stay behind when it moves. kinds: the numbers of its materials."""
    low, high = np.array(about["low"]), np.array(about["high"])
    middle, half, (x, y, z) = (low + high) / 2, (high - low) / 2, high - low
    if item.name == "Drink can" and item.variant < 4:
        lies = item.variant == 3
        shape = {"kind": "round", "axis": [1, 0, 0] if lies else [0, 0, 1], "r0": z / 2 if lies else x / 2, "r1": z / 2 if lies else x / 2, "h": x if lies else z}
    elif item.name == "Cup":
        r0, r1, h = (0.029, 0.0433, 0.1172) if item.variant in (0, 2) else (0.0285, 0.0487, 0.118)
        tilt = math.atan2(r1 - r0, h) if item.variant > 1 else math.pi / 2
        shape = {"kind": "round", "axis": [math.cos(tilt), 0, math.sin(tilt)], "r0": r0, "r1": r1, "h": h}
        if item.variant > 1:                      # the middle of its axis: on its side the wide end is higher
            middle = np.array([(low[0] + r0 * math.sin(tilt) + high[0] - r1 * math.sin(tilt)) / 2, 0, (r0 + r1) / 2 * math.cos(tilt)])
    elif item.name == "Loose paper" and item.variant == 2:
        shape = {"kind": "ball", "r0": float(z / 2)}
    else:
        shape = {"kind": "flat" if z < 0.02 or item.name == "Loose paper" or item.name == "Packet" and item.variant < 2 else "box"}
    points, tri, slot = np.array(data["point"][:, :9], np.float32), data["tri"], np.array(data["slot"])
    points[:, :3] -= middle
    for n, kind in enumerate(kinds):              # texture places as the viewer uses them, as in make
        mine = np.unique(tri[slot == n])
        if words[kind]["kind"] == "scan":
            points[mine, 6:8] /= words[kind].get("size", 1.0)
    order = np.argsort(slot, kind="stable")
    for part in (points[:, :3], points[:, 3:6], points[:, 6:8], points[:, 8:9]):
        file.write(np.ascontiguousarray(part, np.float32).tobytes())
    file.write(np.ascontiguousarray(tri[order], np.uint32).tobytes())
    ends = np.searchsorted(slot[order], np.arange(len(kinds) + 1))
    for kind in kinds:
        words[kind]["loose"] = 1                  # so its pictures are fetched
    return {"name": item.name, "points": len(points), "triangles": len(tri), "groups": [[int(a) * 3, int(b - a) * 3, kind] for kind, a, b in zip(kinds, ends, ends[1:]) if b > a],
            "at": (move[:, :3] @ middle + move[:, 3]).tolist(), "rot": (move[:, :3] / np.linalg.norm(move[:, :3], axis=0)).ravel().tolist(), "grams": litter.WEIGHTS[item.name][item.variant],
            "shape": {**shape, "half": half.tolist()}}


# Bulbs and cables on their own cord: they swing when they are bumped. (name, variant): about how heavy, in grams
HANGING = {("Bare bulb", 0): 90, ("Bare bulb", 1): 160, ("Bare bulb", 2): 110, ("Bare bulb", 3): 250, ("Bare bulb", 4): 130, ("Bare bulb", 5): 700, ("Hanging cable", 1): 500, ("Hanging cable", 2): 260, ("Hanging cable", 4): 90}


# ------------------------------------------------------------------ all of it

def make(kind, seed, folder, condition=None, size=None, clutter=None, layout=None, garden=None, upkeep=None):
    if not pack.current():
        say(doing="A model changed: saving all items again, about a minute")
    if pack.refresh():                            # first: it empties Blender
        plan.parts.cache_clear()
        fine.fine.cache_clear()
    began = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    kit._made.clear()
    say(doing="Choosing and placing things")
    room = shuffle.Room(kind, seed, condition, size, clutter, layout, garden, upkeep)
    usual, kit.Model.panel = kit.Model.panel, sharper.panel
    try:
        room.build(only_shell=True)
    finally:
        kit.Model.panel = usual
    bpy.context.view_layer.update()
    eye, look = room.eye, room.look = [shuffle.Vector(spot) for spot in room.viewpoint()]
    hover = room.hover(eye, look)
    turn = math.radians(room.rng.uniform(0, 360))

    folder = Path(folder)
    fresh = folder.with_name(folder.name + ".new")
    shutil.rmtree(fresh, ignore_errors=True)
    fresh.mkdir(parents=True)
    words, numbers = [], {}                       # materials: in words, and which number each has

    def number(recipe, lamp=None):
        """lamp: of which kind of lamp it is a part, as each can be on or off."""
        key = recipe if isinstance(recipe, str) else json.dumps(recipe), lamp
        if key not in numbers:
            numbers[key] = len(words)
            words.append(describe(recipe, fresh))
            if lamp and words[-1].get("glow"):
                words[-1]["lamp"] = lamp
        return numbers[key]

    shell, recipes = shell_of(room)
    made, moves, slots, names = [shell], [np.eye(4)[:3]], [[number(r) for r in recipes]], [""]
    boxes = [(shell["point"][:, :3].min(0), shell["point"][:, :3].max(0))]

    def add(data, about, move, numbers_):
        ends = np.array([[about[side][n] for n, side in enumerate(pick)] for pick in np.array(np.meshgrid(*[("low", "high")] * 3)).T.reshape(-1, 3)])
        ends = ends @ move[:, :3].T + move[:, 3]
        made.append(data)
        names.append(about["name"])
        moves.append(move)
        slots.append(numbers_)
        boxes.append((ends.min(0), ends.max(0)))

    prints = room.parts.prints
    where, _ = room.places()
    light_ones, hangs, loose_file = [], [], open(fresh / "loose.bin", "wb")
    for item in room.items:
        if item.sketch:
            continue
        data, about = fine.fine().of(item.name, item.variant, item.sizes)
        if item.name in litter.WEIGHTS:
            kinds = [number(r) for r in sketch.dress(item.name, item.variant, about["materials"], item.look, None, prints)]
            light_ones.append(loose_of(item, data, about, where[item.piece], kinds, words, loose_file))
            continue
        if (item.name, item.variant) in HANGING:
            spots = data["point"][:, :3] @ where[item.piece][:, :3].T + where[item.piece][:, 3]
            hangs.append({"low": spots.min(0).tolist(), "high": spots.max(0).tolist(), "pivot": where[item.piece][:, 3].tolist(), "grams": HANGING[item.name, item.variant]})
        lamp = item.name if item.name in LAMPS else None
        add(data, about, where[item.piece].copy(), [number(r, lamp) for r in sketch.dress(item.name, item.variant, about["materials"], item.look, (True, None, 1) if lamp else None, prints)])
    loose_file.close()
    data, about = fine.fine().of("Drone", 0, {})
    flying = np.array([[math.cos(turn), -math.sin(turn), 0, hover[0]], [math.sin(turn), math.cos(turn), 0, hover[1]], [0, 0, 1, hover[2]]])
    add(data, about, flying, list(range(len(words), len(words) + len(about["words"]))))
    words += about["words"]
    for picture in (pack.PARTS / "drone").glob("*.png"):
        shutil.copyfile(picture, fresh / picture.name)
    nudge(room.fast, made, moves, boxes)

    # Everything in one: points, triangles by material, and which light belongs to which point.
    def starts(name):
        return np.cumsum([0] + [len(one[name]) for one in made])
    points = np.concatenate([one["point"] for one in made])
    probe = np.concatenate([one["probe"] for one in made])
    for all_, name in ((points, "point"), (probe, "probe")):
        for a, one, move in zip(starts(name), made, moves):
            rows = all_[a:a + len(one[name])]
            rows[:, :3] = rows[:, :3] @ move[:, :3].T.astype(np.float32) + move[:, 3].astype(np.float32)
            rows[:, 3:6] = rows[:, 3:6] @ np.linalg.inv(move[:, :3]).astype(np.float32)
            rows[:, 3:6] /= np.linalg.norm(rows[:, 3:6], axis=1, keepdims=True) + 1e-12
    first = starts("point")
    triangles, solid = (np.concatenate([one[name] + a for one, a in zip(made, first)]) for name in ("tri", "solid"))
    kind_of, solid_kind, probe_kind = (np.concatenate([np.array(slot, np.int32)[one[name]] for one, slot in zip(made, slots)]) for name in ("slot", "solid_slot", "probe_slot"))
    sites, spots = starts("probe"), starts("site")
    spot = np.concatenate([one["spot"] + a for one, a in zip(made, spots)])
    site = np.concatenate([one["site"] + a for one, a in zip(made, sites)])
    placed = time.time() - began

    say(doing="Lighting it")
    # The outside of a window pane catches all the daylight, but what shows is its inside.
    beyond = np.zeros(len(probe), bool)
    for n, half in enumerate((room.wide / 2, room.deep / 2)):
        beyond |= (probe[:, n] * np.sign(probe[:, 3 + n]) * (np.abs(probe[:, 3 + n]) > 0.7) > half) & (np.abs(probe[:, n]) < half + 0.35)       # not of a car
    beyond |= (probe[:, 2] > room.high) & (probe[:, 5] > 0.7)       # and of one in the roof
    probe[beyond & np.array([one["kind"] == "glass" for one in words])[probe_kind], 3:6] *= -1
    # Inside a garage or shed its walls go on through their corners, up to the outside, and into the ground: there it is as light as just inside.
    for one in room.sheds:
        low, high = np.array((*one.box[:2], 0.0)), np.array((*one.box[2:], one.top))
        for n in (0, 1):
            for face, way in ((low[n], 1), (high[n], -1)):
                own = (np.abs(probe[:, n] - face) < 0.03) & (probe[:, 3 + n] * way > 0.9) & ((probe[:, :3] > low - 0.3) & (probe[:, :3] < high + 0.3)).all(1)
                for c in (1 - n, 2):
                    probe[own, c] = np.clip(probe[own, c], low[c] + 0.03, high[c] - 0.03 if c < 2 else np.inf)
        lies = (np.abs(probe[:, 2]) < 0.05) & (probe[:, 5] > 0.9)       # and its floor goes on under them
        within = lies & ((probe[:, :2] > low[:2] + 0.3) & (probe[:, :2] < high[:2] - 0.3)).all(1)
        own = lies & np.isin(probe_kind, np.unique(probe_kind[within])) & ((probe[:, :2] > low[:2] - 0.12) & (probe[:, :2] < high[:2] + 0.12)).all(1)
        probe[own, :2] = np.clip(probe[own, :2], low[:2] + 0.03, high[:2] - 0.03)
    # Flat surfaces indoors get points and light of their own: their shadows are in a picture.
    whose, drone_site, drone_tri = np.repeat(np.arange(len(made)), np.diff(starts("tri"))), sites[-2], starts("tri")[-2]
    outer = spread(outdoors, points, room) | spread(doorways, points, np.repeat(names, np.diff(first)), room.ways)
    fit = np.array([one["kind"] not in ("glass", "leaf") and not one.get("glow") for one in words])[kind_of] & ~outer[triangles].any(1)
    fit[drone_tri:] = False
    charts, light_of = panes.Charts(points, triangles, site[spot], whose, [move[:, :3] for move in moves], fit), site[spot]
    again, others, light_of = charts.apart(triangles, light_of)
    points, probe, probe_kind, of_item = np.concatenate((points, points[again])), np.concatenate((probe, probe[others])), np.concatenate((probe_kind, probe_kind[others])), np.repeat(names, np.diff(sites))
    of_item, of_point = np.concatenate((of_item, of_item[others])), np.repeat(names, np.diff(first))
    of_point, flat = np.concatenate((of_point, of_point[again])), np.zeros(len(probe), bool)
    flat[light_of[charts.of >= 0]] = True
    pictures = plan.parts()
    back = np.array([glow.colour_of(one, lambda name: pictures.small[pictures.pictures[name]] if name in pictures.pictures else None) for one in words])
    for one, colour in zip(words, back):
        if one["kind"] == "art" and one.get("glow"):
            one["mean"] = colour.tolist()
    light = glow.Glow(room, points, triangles, kind_of, whose, light_of,
                      probe, probe_kind, spread(outdoors, probe, room) & ~spread(doorways, probe, of_item, room.ways), words, back, drone_tri, (drone_site, sites[-1]), charts, flat)
    seen, times = light.sees(eye, look), {}
    layers, rows = light.save(fresh / "light.bin")
    tops, solid_ = np.zeros(light.ground.shape, np.float32), triangles[~np.array([one["kind"] == "leaf" for one in words])[kind_of]].astype(np.int32)
    room.fast.cover(points.ctypes.data_as(ctypes.c_void_p), points.shape[1], solid_.ctypes.data_as(ctypes.c_void_p), ctypes.c_long(len(solid_)),
                    np.array((*room.plot[:2], glow.GROUND), np.float32).ctypes.data_as(ctypes.c_void_p), tops.shape[1], tops.shape[0], tops.ctypes.data_as(ctypes.c_void_p))
    np.dstack((light.ground, np.clip(np.ceil(tops / COVER), 0, 255).astype(np.uint8))).tofile(fresh / "ground.bin")       # how open the ground is, and how low rain falls there
    for name, one in CONDITIONS.items():
        (day, lamps), (want, on), sun = light.mix(name), lamps_of(name), one["sun"]
        times[name] = {"lit": on, "exposure": light.exposure(name, seen), "outer": OUTER[name], "sky": sky_of(name), "looks": LOOKS.get(name, NIGHT_LOOKS), "dark": name in DARK,
                       "day": day.tolist(), "bulbs": lamps.tolist(), "lamps": want, "tint": [one["view"][0] * c for c in one["view"][1]],
                       "sun": sun and {"way": views.sun_way(sun[0], room.facing), "strength": sun[1], "colour": sun[2], "soft": sun[3]}}
    light.direct = light.soft = light.pane = light.kept = light.about = None       # that is a gigabyte
    lit = time.time() - began - placed

    # texture places as the viewer uses them: one copy of the picture is 1
    uv = points[:, 6:8].copy()
    used = np.zeros(len(points), np.int32)
    used[triangles.ravel()] = np.repeat(kind_of, 3)
    scale = np.array([one.get("size", 1.0) if one["kind"] == "scan" else 1.0 for one in words], np.float32)
    uv /= scale[used][:, None]
    turned = np.array([one["kind"] == "scan" and bool(one.get("turn")) for one in words])[used]
    uv[turned] = np.column_stack((-uv[turned, 1], uv[turned, 0]))
    points[:, 6:8], points[:, 8] = uv, points[:, 8] + np.where(spread(doorways, points, of_point, room.ways + room.doors), 4, 2 * spread(outdoors, points, room))
    light_points = len(points)
    whole = len(triangles)
    points = np.column_stack((points, charts.of.astype(np.float32)))
    hard = points[triangles[~np.array([one["kind"] == "leaf" for one in words])[kind_of]], :3]
    points, sites_, triangles, kind_of, (zones, box), parts_ = detail.cut_up(room, points, light_of, triangles, kind_of, whose, 1, starts("tri")[-2], *(np.array(which) for which in ([one["kind"] == "glass" for one in words], [one["kind"] == "leaf" for one in words], [one["kind"] == "leaf" and not one["name"].startswith("leaf") for one in words])))
    points, sites_, triangles, chart = detail.on_one(points[:, :9], points[:, 9].astype(np.int32), sites_, triangles, whole)
    in_shade = charts.spots(points, chart)
    light.shade.tofile(fresh / "shade.bin")
    with open(fresh / "pieces.bin", "wb") as file:
        for part in (zones, box, parts_):
            file.write(np.ascontiguousarray(part).tobytes())
    with open(fresh / "room.bin", "wb") as file:
        for part in (points[:, :3], points[:, 3:6], points[:, 6:8], points[:, 8:9], sites_[:, None], in_shade):
            file.write(np.ascontiguousarray(part, np.float32).tobytes())
        file.write(triangles.astype(np.uint32).tobytes())
    lawn = lawn_of(room, points[:light_points], sites_, hard, fresh)
    starts_ = np.searchsorted(kind_of, np.arange(len(words) + 1))
    about = {
        "version": VERSION,
        "kind": kind, "seed": seed, "name": folder.name, "condition": room.condition, "times": times, "light": {"wide": glow.WIDE, "rows": rows, "layers": layers, "channels": glow.CHANNELS, "suns": len(glow.SUNS), "shade": light.shade.shape[::-1], "kinds": {kind: glow.group_of(kind) for kind in LAMPS}},
        "points": len(points), "triangles": whole, "index": len(triangles), "pieces": len(zones), "rows": len(parts_), "copies": detail.COPIES, "ways": detail.ways_of(room),
        "size": [room.wide, room.deep, room.high], "layout": room.place.kind, "solids": room.blocks, "reach": room.reach, "top": room.top, "plot": room.plot, "lawn": {**lawn, "look": next((n for n, one in enumerate(words) if one.get("family") == "lawn"), -1)},
        "ground": {"wide": light.ground.shape[1], "high": light.ground.shape[0], "side": glow.GROUND}, "areas": len(room.areas),
        "voids": [list(map(float, v)) for v in (*(a.void for a in room.areas if a.void), *room.place.voids)],
        "rooms": [{"low": [*a.box[:2], 0], "high": [*a.box[2:], room.high], "eye": [*room.open_spot(a), min(1.75, room.high * 0.6)]} for a in room.areas]
        + [{"low": [*s.box[:2], 0], "high": [*s.box[2:], s.top], "eye": [(s.box[0] + s.box[2]) / 2, (s.box[1] + s.box[3]) / 2, 1.9]} for s in room.sheds] + [{"low": [*room.plot[:2], 0], "high": [*room.plot[2:], 12], "eye": [*room.doorstep, 1.6]}],
        "materials": [{**one, "start": int(a) * 3, "count": int(b - a) * 3} for one, a, b in zip(words, starts_, starts_[1:])],
        "loose": light_ones, "hangs": hangs, "around": outside(room), "eye": list(eye), "look": list(look), "drone": list(hover),
        "lamps": [{"kind": one["kind"], **{key: list(map(float, one[key])) for key in ("at", "low", "high", "axis", "seen", "colour", "from", "to")}, "thick": float(one["thick"])} for one in light.lamps if one.get("live")],
    }
    (fresh / "room.json").write_text(json.dumps(about))
    shutil.rmtree(folder, ignore_errors=True)
    os.replace(fresh, folder)
    say(done=seed, condition=room.condition, points=len(points), triangles=whole, materials=len(words),
        seconds=[round(t, 1) for t in (placed, lit, time.time() - began)])


def main():
    say(ready=True)
    for line in sys.stdin:
        if not line.strip():
            continue
        try:
            make(**json.loads(line))
        except Exception as problem:
            traceback.print_exc()
            say(failed=f"{type(problem).__name__}: {problem}")


main()
