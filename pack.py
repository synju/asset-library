"""Saves every item once, ready for making rooms in milliseconds. Run it with Blender:

    blender -b --factory-startup -P pack.py

parts/tri.npy       the triangles of all of them, corner by corner
parts/node.npy      a tree of boxes over each, to find triangles quickly
parts/skin.npy      per corner: which way it faces and its place on the texture
parts/slot.npy      which of the item's materials each triangle has
parts/pictures.npy  every texture and label, small
parts/parts.json    what is where, and the materials
parts/fine*         the same items in full detail, for rooms to look at: see fine.py

The bevels are left out: they are under 5 mm and nine tenths of all triangles. shuffle.py
runs this by itself when a model has changed.
"""

import contextlib
import fcntl
import hashlib
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
PARTS = HERE / "parts"
SOURCES = ("kit", "room", "light_furniture", "floor_items", "bench_items", "wall_ceiling", "tools",
           "more_room", "more_lights", "more_floor", "more_bench", "more_walls", "kitchen", "bathroom", "office", "outside", "facade", "edges", "yard_things", "vehicles", "shapes", "wheels", "car_shapes", "bodies", "car_inside", "cage", "car_cages", "cars", "sheds", "outbuildings", "lines", "overhead", "grow", "plants", "litter", "prints", "looks", "pack", "fine", "apart")
DRONE = Path.home() / "Projects/neural-networks/drone-nn/blender/drone.blend"
CUT_TO_SIZE = ("Walls", "Floor", "Ceiling", "Opening", "Post", "Outside view", "Outer wall", "Ground", "Kerb", "Yard wall", "Skylight", "Roof", "Gutter", "Chimney", "Shutters", "Shed", "Garage", "Wires", "Awning")
SMALL = 512                                       # pixels


@contextlib.contextmanager
def locked(how):
    """One process saves at a time (fcntl.LOCK_EX), and nobody reads meanwhile (LOCK_SH)."""
    PARTS.mkdir(exist_ok=True)
    with open(PARTS / ".lock", "w") as file:
        fcntl.flock(file, how)
        yield


def stamp():
    import plan
    made = hashlib.sha1(repr([plan.sizes_of(name) for name in ("Beam", "Pipe", "Duct", "Window sill", "Blinds", "Door leaf", "Fence", "Door", "Window", "Roll-up door")]).encode())
    for name in (*SOURCES, "openings", "roofs"):
        made.update((HERE / f"{name}.py").read_bytes())
    for pile in sorted((HERE / "piles").glob("*.json")) + sorted((HERE / "cages").glob("*.py")) + sorted((HERE / "bags").glob("*.npz")):
        made.update(pile.read_bytes())
    if DRONE.exists():
        made.update(DRONE.read_bytes())
    return made.hexdigest()


def current():
    try:
        return json.loads((PARTS / "parts.json").read_text())["stamp"] == stamp()
    except (OSError, ValueError, KeyError):
        return False


def simple(kit):
    """The same shapes without bevels and with fewer sides on thin rods."""
    box, rod, tube, shape, lathe = (getattr(kit.Model, n) for n in ("box", "rod", "tube", "shape", "lathe"))

    def sides_for(radius, sides):
        return min(sides, 8 if radius < 0.006 else 12 if radius < 0.02 else 20 if radius < 0.06 else 32)

    def plain_box(self, size, at, material, bevel=0.002, turn=(0, 0, 0), flow=False, along=None):
        box(self, size, at, material, 0, turn, flow, along)

    def plain_rod(self, radius, length, at, material, axis="z", top=None, bevel=0.0015, sides=32, turn=None):
        rod(self, radius, length, at, material, axis, top, 0, sides_for(radius, sides), turn)

    def plain_tube(self, points, radius, material, sides=12, bends=8, smooth=True):
        tube(self, points, radius, material, min(sides, 6 if radius < 0.008 else 10), min(bends, 5), smooth)

    def plain_shape(self, outline, thick, at, material, turn=(0, 0, 0), bevel=0.001):
        shape(self, outline, thick, at, material, turn, 0)

    def plain_lathe(self, profile, at, material, sides=40, turn=(0, 0, 0), wrap=False, caps=True):
        lathe(self, profile, at, material, sides_for(max(r for r, _ in profile), sides), turn, wrap, caps)

    for name, function in (("box", plain_box), ("rod", plain_rod), ("tube", plain_tube), ("shape", plain_shape), ("lathe", plain_lathe)):
        setattr(kit.Model, name, function)
    kit.Model.detail = False
    return lambda: [setattr(kit.Model, "detail", True), *(setattr(kit.Model, n, f) for n, f in (("box", box), ("rod", rod), ("tube", tube), ("shape", shape), ("lathe", lathe)))]


def triangles_of(mesh):
    import numpy as np
    mesh.calc_loop_triangles()
    many = len(mesh.loop_triangles)
    corner, slot = np.empty(many * 3, np.int32), np.empty(many, np.int32)
    mesh.loop_triangles.foreach_get("loops", corner)
    mesh.loop_triangles.foreach_get("material_index", slot)
    spots = np.empty(len(mesh.vertices) * 3, np.float32)
    mesh.vertices.foreach_get("co", spots)
    vertex = np.empty(len(mesh.loops), np.int32)
    mesh.loops.foreach_get("vertex_index", vertex)
    normal = np.empty(len(mesh.loops) * 3, np.float32)
    mesh.corner_normals.foreach_get("vector", normal)
    uv = np.empty(len(mesh.loops) * 2, np.float32)
    mesh.uv_layers.active.data.foreach_get("uv", uv)
    tri = spots.reshape(-1, 3)[vertex[corner]].reshape(-1, 3, 3)
    skin = np.column_stack((normal.reshape(-1, 3)[corner], uv.reshape(-1, 2)[corner])).reshape(-1, 3, 5)
    area = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1) / 2
    solid = area > 1e-10
    return tri[solid], skin[solid], slot[solid]


def about(tri):
    """What placing needs: size, the outline of its foot, and heights with enough flat
    surface to put something on: height, square metres, then nothing. Wire shelves are added
    to those: height, square metres, space between the wires, and two corners (kit.grate)."""
    import numpy as np
    spots = tri.reshape(-1, 3)
    low, high = spots.min(0), spots.max(0)
    foot = spots[spots[:, 2] < low[2] + 0.004, :2]
    across = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]).astype(np.float64)
    size = np.linalg.norm(across, axis=1)
    flat = across[:, 2] > 0.985 * size
    step, where = np.unique(np.round(tri[flat, :, 2].mean(1) / 0.003).astype(int), return_inverse=True)
    area = np.bincount(where, size[flat] / 2, minlength=len(step))
    return {"low": low.tolist(), "high": high.tolist(), "foot": [*foot.min(0).tolist(), *foot.max(0).tolist()],
            "levels": [[z * 0.003, a, 0, 0, 0, 0, 0] for z, a in zip(step.tolist(), area.tolist()) if a > 0.02]}


def refresh():
    """Saves them again if a model has changed. Returns whether it had to."""
    if current():
        return False
    with locked(fcntl.LOCK_EX):
        if not current():                         # another process may just have done it
            write()
    return True


def write():
    import ctypes

    import bpy
    import numpy as np

    import fine
    import kit
    import looks
    import plan
    for name in SOURCES[1:-4]:
        __import__(name)
    fast = ctypes.CDLL(str(HERE / "fast" / "fast.so"))
    pointer = ctypes.c_void_p
    fast.tree.argtypes = pointer, ctypes.c_int, pointer, pointer
    tris, skins, slots, nodes, parts = [], [], [], [], []
    many = tree = 0

    def keep(name, variant, sizes, tri, skin, slot, recipes, grates=()):
        nonlocal many, tree
        tri = np.ascontiguousarray(tri, np.float32)
        order, node = np.empty(len(tri), np.int32), np.zeros((2 * len(tri) + 2, 8), np.float32)
        used = fast.tree(tri.ctypes.data, len(tri), order.ctypes.data, node.ctypes.data)
        parts.append({"name": name, "variant": variant, "sizes": sizes, "first": many, "count": len(tri), "node": tree,
                      **about(tri), "materials": recipes})
        parts[-1]["levels"] += grates
        tris.append(tri[order])
        skins.append(skin[order].astype(np.float32))
        slots.append(slot[order].astype(np.uint8))
        nodes.append(node[:used])
        many += len(tri)
        tree += used

    def made(name, variant, sizes):
        thing = kit.build(name, variant, **sizes)
        recipes = []
        for material in thing.data.materials:
            kind, args, settings = json.loads(material["recipe"])
            if kind == "art" and len(args) > 1:
                args[1] = ""                      # the drawing itself: its picture is saved instead
            recipes.append(json.dumps([kind, args, settings]))
        tri, skin, slot = triangles_of(thing.data)
        grates = json.loads(thing.get("grates", "[]"))
        mesh = thing.data
        bpy.data.objects.remove(thing)
        bpy.data.meshes.remove(mesh)
        return tri, skin, slot, recipes, grates

    undo = simple(kit)
    try:
        for shape in ("box", "rod", "wedge", "wedge down"):              # 1 m each way, stretched to size in the room
            m = kit.Model(shape, plan.random.Random(1))
            if shape == "box":
                m.box((1, 1, 1), (0, 0, -0.5), kit.steel())
            elif shape != "rod":
                m.wedge((1, 1, 1), (0, 0, -0.5), kit.steel(), shape != "wedge")
            else:
                m.rod(0.5, 1, (0, 0, -0.5), kit.steel(), sides=12)
            thing = m.finish()
            keep(shape, 0, {}, *triangles_of(thing.data), [])
        counts = {name: kit.count(name) for name in kit.MODELS}
        for name in kit.MODELS:
            if name in CUT_TO_SIZE:
                continue
            for variant in range(counts[name]):
                for sizes in plan.sizes_of(name, variant):
                    keep(name, variant, sizes, *made(name, variant, sizes))
            print("PACK", name, many, "triangles so far", flush=True)
    finally:
        undo()

    for names in looks.PRINTS.values():           # the labels that only appear after a swap
        for name, how in names.items():
            if how:
                kit.art(name, how[0], **how[1])
    pictures, names = [], []
    for path in sorted((HERE / "textures").glob("*_diff.jpg")) + sorted((HERE / "art").glob("*.png")):
        image = bpy.data.images.load(str(path))
        image.scale(SMALL, SMALL)
        pixels = np.empty(SMALL * SMALL * 4, np.float32)
        image.pixels.foreach_get(pixels)
        bpy.data.images.remove(image)
        pictures.append((pixels.reshape(SMALL, SMALL, 4)[:, :, :3] * 255 + 0.5).clip(0, 255).astype(np.uint8))
        names.append(path.stem.removesuffix("_diff"))

    (PARTS / "parts.json").unlink(missing_ok=True)    # not finished until this is back
    for name, data in (("tri", np.concatenate(tris).reshape(-1, 9)), ("skin", np.concatenate(skins)), ("slot", np.concatenate(slots)),
                       ("node", np.concatenate(nodes)), ("pictures", np.stack(pictures))):
        np.save(PARTS / f"{name}.new.npy", data)
        (PARTS / f"{name}.new.npy").replace(PARTS / f"{name}.npy")
    fine.write(kit, plan)
    (PARTS / "parts.json").write_text(json.dumps({
        "stamp": stamp(), "counts": counts, "pictures": names, "parts": parts,
        "prints": {family: {n: bool(how) for n, how in some.items()} for family, some in looks.PRINTS.items()}}))


if __name__ == "__main__":
    began = time.time()
    with locked(fcntl.LOCK_EX):
        write()
    print(f"PACK done in {time.time() - began:.0f} s", flush=True)
