"""Every item in full detail, saved once, so a room for looking at only has to be put
together and lit. pack.py calls write() when a model has changed; live.py uses the rest.

parts/fine_*.npy: all items one after the other. parts/fine.json: which part is whose.
  point   place, normal, texture place, edge
  tri     triangles, cut finely enough to hold the light; slot: which material
  solid   the same surface before that cutting, for light to bounce off; solid_slot
  spot    which light spot a point belongs to: same place and same way
  site    for each light spot, where its light is measured: close ones share (next one)
  probe   those places, and which way they face, and how large the triangles are there; probe_slot: which material
  face    its flat faces: way, middle, reach
"""

import functools
import json
import re
from pathlib import Path

import numpy as np

import pack
from apart import apart, flats, islands

FINE = 0.075                                      # longest edge allowed, metres
MIDDLING = 0.16                                   # the same for slivers, such as a rung
COARSE = 0.45                                     # and for slivers of the room, such as a floor board's rounded edge
NARROW = 0.045                                    # what counts as a sliver
OUTDOORS = 0.3                                    # and outside, where the light hardly changes
OUTER = "edges", "yard_things", "facade", "vehicles", "cars", "outbuildings", "overhead", "plants"          # the files with things that only stand outside
LEAVES = 0.12                                     # leaves this near each other share their light too, whichever way they face
SHARE = 0.01                                      # points of one item this near each other, facing alike, share their light
KINDS = {"point": np.float32, "tri": np.int32, "slot": np.uint8, "solid": np.int32, "solid_slot": np.uint8,
         "spot": np.int32, "site": np.int32, "probe": np.float32, "probe_slot": np.uint8, "face": np.float32}


def corners_of(thing, where, slot, mesh=None):
    """Everything about a mesh, three rows per triangle: place, normal, texture, edge."""
    mesh = mesh or thing.data
    mesh.calc_loop_triangles()
    many = len(mesh.loop_triangles)
    if not many:
        return None
    take = np.empty(many * 3, np.int32)
    mesh.loop_triangles.foreach_get("loops", take)
    kind = np.empty(many, np.int32)
    mesh.loop_triangles.foreach_get("material_index", kind)
    vertex = np.empty(len(mesh.loops), np.int32)
    mesh.loops.foreach_get("vertex_index", vertex)
    place = np.empty(len(mesh.vertices) * 3, np.float32)
    mesh.vertices.foreach_get("co", place)
    normal = np.empty(len(mesh.loops) * 3, np.float32)
    mesh.corner_normals.foreach_get("vector", normal)
    uv = np.zeros(len(mesh.loops) * 2, np.float32)
    if mesh.uv_layers.active:
        mesh.uv_layers.active.uv.foreach_get("vector", uv)
    move = np.array(where, np.float64)
    place = place.reshape(-1, 3)[vertex[take]] @ move[:3, :3].T + move[:3, 3]
    turn = np.linalg.inv(move[:3, :3])
    normal = normal.reshape(-1, 3)[take] @ turn
    normal /= np.linalg.norm(normal, axis=1, keepdims=True) + 1e-12
    # Narrow strips that curve are the rounded edges: that is where paint chips off.
    tri, way = place.reshape(-1, 3, 3), normal.reshape(-1, 3, 3)
    longest = np.linalg.norm(tri - np.roll(tri, 1, axis=1), axis=2).max(1)
    area = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1)
    curved = np.minimum((way[:, 0] * way[:, 1]).sum(1), np.minimum((way[:, 1] * way[:, 2]).sum(1), (way[:, 2] * way[:, 0]).sum(1))) < 0.97
    edge = (area / np.maximum(longest, 1e-6) < 0.0035) & (longest > 0.012) & curved
    out = np.column_stack((place, normal, uv.reshape(-1, 2)[take], np.repeat(edge, 3))).astype(np.float32)
    return out.reshape(-1, 3, 9), slot[np.minimum(kind, len(slot) - 1)], vertex[take].reshape(-1, 3)


def refine(soup, kind, shell):
    """Cuts long edges in half until none is left. Slivers may stay longer (longest in the
    room itself, shell: rows of walls, floor and ceiling), except where a
    wider triangle next to them is cut: an edge is always cut on both of its sides."""
    sides = np.linalg.norm(soup[:, :, :3] - np.roll(soup[:, :, :3], 1, axis=1), axis=2).max(1)
    double = np.linalg.norm(np.cross(soup[:, 1, :3] - soup[:, 0, :3], soup[:, 2, :3] - soup[:, 0, :3]), axis=1)
    limit = np.where(double / np.maximum(sides, 1e-9) < NARROW, np.where(shell > 0, COARSE, MIDDLING), FINE)
    limit[shell == 3] = OUTDOORS
    limit[shell == 2] = 99                        # what only keeps light out needs no detail
    done, kinds = [], []
    while len(soup):
        ends = soup[:, :, :3], np.roll(soup[:, :, :3], -1, axis=1)
        length = np.linalg.norm(ends[0] - ends[1], axis=2)
        long = length > limit[:, None]
        maybe = ~long & (length > FINE)
        if maybe.any() and long.any():
            middle = (ends[0] + ends[1]) / 2      # an edge is known by its middle and its length
            names = np.concatenate([np.column_stack((middle[w], length[w])) for w in (long, maybe)])
            _, same = weld(names, (2e-4,) * 4)
            cut = np.zeros(same.max() + 1, bool)
            cut[same[:long.sum()]] = True
            also = np.zeros_like(long)
            also[maybe] = cut[same[long.sum():]]
            long |= also
        many = long.sum(1)
        keep = many == 0
        done.append(soup[keep])
        kinds.append(kind[keep])
        parts, sources = [], []

        def add(rows, *points):
            parts.append(np.stack(points, 1))
            sources.append(np.flatnonzero(rows))

        for turn in range(3):                     # one long edge, or two with one short
            one = (many == 1) & long[:, turn]
            p, q, r = (soup[one, (turn + n) % 3] for n in range(3))
            m = (p + q) / 2
            add(one, p, m, r)
            add(one, m, q, r)
            two = (many == 2) & ~long[:, turn]
            p, q, r = (soup[two, (turn + n) % 3] for n in range(3))
            m, n = (q + r) / 2, (r + p) / 2
            add(two, m, r, n)
            add(two, p, q, m)
            add(two, p, m, n)
        rows = many == 3
        p, q, r = (soup[rows, n] for n in range(3))
        m, n, o = (p + q) / 2, (q + r) / 2, (r + p) / 2
        for points in ((p, m, o), (m, q, n), (o, n, r), (m, n, o)):
            add(rows, *points)
        source = np.concatenate(sources)
        soup, kind, limit = np.concatenate(parts), kind[source], limit[source]
    return np.concatenate(done), np.concatenate(kinds)


def weld(rows, steps):
    """Which rows are the same: (index of one of each, number of the kind for every row)."""
    whole = np.round(rows / np.array(steps, np.float64)).astype(np.int64).astype(np.uint64)
    odd = np.random.default_rng(1).integers(1, 2 ** 63, whole.shape[1], np.uint64) | np.uint64(1)
    key = np.zeros(len(rows), np.uint64)
    with np.errstate(over="ignore"):
        for n in range(whole.shape[1]):
            key = (key ^ (whole[:, n] * odd[n])) * np.uint64(0x9E3779B97F4A7C15)
            key ^= key >> np.uint64(29)
    _, first, back = np.unique(key, return_index=True, return_inverse=True)
    return first, back.reshape(-1)


def picture_of(node, folder):
    import bpy
    image = node.image
    name = re.sub(r"\W+", "_", image.name).strip("_") + ".png"
    if not (folder / name).exists():
        copy = image.copy()
        copy.filepath_raw, copy.file_format = str(folder / name), "PNG"
        copy.save()
        bpy.data.images.remove(copy)
    return name



def prepare(soup, kind, corners, many, shell=None, outdoors=False, leafy=()):
    """Everything a room needs to know about some triangles. shell: 1 for the room itself, 2
    for what is only there to keep light out, 3 for the outside. leafy: which materials are leaves."""
    shell = np.zeros(len(soup), np.int8) if shell is None else shell
    leaf = np.isin(kind, leafy)
    if leaf.any():
        shell = np.where(leaf, 2, shell).astype(np.int8)
    place = soup[:, :, :3].astype(np.float64)
    part = islands(corners, many)
    face = np.zeros((0, 7))
    if (shell != 2).any():                        # leaves alone have no flat faces to speak of
        apart(place, corners, part, shell != 2, shell % 2 == 1)
        soup[:, :, :3] = place
        rows_, back_, way, middle, size = flats(place, corners, part, shell != 2)
        reach = np.zeros(len(size))
        np.maximum.at(reach, back_, np.linalg.norm(place[rows_] - middle[back_][:, None], axis=2).max(1))
        face = np.column_stack((way, middle, reach))[size > 5e-7]

    cut, cut_kind = refine(soup, kind, np.where(leaf, 2, 3) if outdoors else shell)
    rows = np.concatenate((cut, soup)).reshape(-1, 9)
    whose = np.repeat(np.concatenate((cut_kind, kind)), 3)
    first, back = weld(np.column_stack((rows, whose)), (2e-5,) * 3 + (0.01,) * 3 + (2e-4,) * 2 + (0.5, 1))
    point, both = rows[first], back.reshape(-1, 3)

    def whole(triangles, kinds):
        fine = (triangles[:, 0] != triangles[:, 1]) & (triangles[:, 1] != triangles[:, 2]) & (triangles[:, 2] != triangles[:, 0])
        return triangles[fine], kinds[fine]
    tri, slot = whole(both[:len(cut)], cut_kind)
    solid, solid_slot = whole(both[len(cut):], kind)

    one, spot = weld(point[:, :6], (2e-4,) * 3 + (0.02,) * 3)
    # Where to measure: on the outermost surface there (a print hides the board behind it), at a
    # corner of its largest triangle, a little inside that and above it.
    ends = point[tri][:, :, :3].astype(np.float64)
    cross = np.cross(ends[:, 1] - ends[:, 0], ends[:, 2] - ends[:, 0])
    area = np.linalg.norm(cross, axis=1)
    order = np.argsort(-np.repeat(area, 3), kind="stable")
    best = np.zeros(len(point), np.int64)         # for every point, one corner of a triangle
    best[tri.ravel()[order[::-1]]] = order[::-1]
    stuff = slot[best[one] // 3]
    group = np.column_stack((np.floor(point[one, :3] / SHARE), np.round(point[one, 3:6] / 0.35), stuff))
    soft = np.isin(stuff, leafy)
    group[soft] = np.column_stack((np.floor(point[one[soft], :3] / LEAVES), np.full((soft.sum(), 3), 9), stuff[soft]))
    _, site = weld(group, (1,) * 7)
    out = np.round((point[one, :3] * point[one, 3:6]).sum(1) / 1e-4)
    order = np.lexsort((area[best[one] // 3], out))
    chosen = np.zeros(site.max() + 1, np.int64)
    chosen[site[order]] = best[one][order]        # the last one written has the largest triangle
    at, way = point[tri.ravel()[chosen]][:, :3].astype(np.float64), cross[chosen // 3]
    way /= np.linalg.norm(way, axis=1, keepdims=True) + 1e-15
    inward = ends[chosen // 3].mean(1) - at
    far = np.linalg.norm(inward, axis=1, keepdims=True) + 1e-12
    probe = np.column_stack((at + inward / far * np.minimum(far * 0.3, 0.002) + way * 2e-4, point[tri.ravel()[chosen]][:, 3:6],
                             np.sqrt(area[chosen // 3])))
    if soft.any():                                # of a lot of leaves: the way they face together
        way = np.zeros((len(chosen), 3))
        np.add.at(way, site[soft], point[one[soft], 3:6])
        its = np.unique(site[soft])
        way = way[its] / (np.linalg.norm(way[its], axis=1, keepdims=True) + 1e-9)
        probe[its, :3] += (way - probe[its, 3:6]) * 0.002
        probe[its, 3:6], probe[its, 6] = way, 0.04
    made = {"point": point, "tri": tri, "slot": slot, "solid": solid, "solid_slot": solid_slot,
            "spot": spot, "site": site, "probe": probe, "probe_slot": slot[chosen // 3], "face": face}
    return {name: np.ascontiguousarray(data, KINDS[name]) for name, data in made.items()}


# ------------------------------------------------------------------ saving

def _soup(thing, where, slot, mesh=None):
    got = corners_of(thing, where, slot, mesh)
    return got and (got[0], got[1], got[2], len((mesh or thing.data).vertices))


def join(soups):
    """Several (triangles, materials, corners, number of points) as one."""
    starts = np.cumsum([0] + [s[3] for s in soups])
    return (np.concatenate([s[0] for s in soups]), np.concatenate([s[1] for s in soups]),
            np.concatenate([s[2] + a for s, a in zip(soups, starts)]), int(starts[-1]))


def words_of(material, folder):
    """The drone's materials were made by hand: what they look like, in words."""
    words = {"kind": "plain", "name": material.name, "colour": (0.3, 0.3, 0.3), "rough": 0.5}
    node = material.node_tree and next((n for n in material.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if node:
        get = {name: node.inputs[name].default_value for name in ("Base Color", "Metallic", "Roughness", "Transmission Weight", "Emission Strength", "Emission Color")}
        words.update(colour=tuple(get["Base Color"])[:3], rough=get["Roughness"], metal=get["Metallic"])
        if get["Emission Strength"] > 0:
            words.update(glow=get["Emission Strength"], colour=tuple(get["Emission Color"])[:3])
        if get["Transmission Weight"] > 0.5:
            words.update(kind="glass", tint=tuple(get["Base Color"])[:3])
        link = next(iter(node.inputs["Base Color"].links), None)
        if link and link.from_node.type == "TEX_IMAGE" and link.from_node.image:
            words.update(kind="art", picture=picture_of(link.from_node, folder))
    return words


def _drone():
    """The drone hovering at the origin: its triangles, its materials in words, its lights."""
    import bpy
    import shuffle
    bpy.ops.wm.read_factory_settings(use_empty=True)
    shuffle.fly_drone((0, 0, 0), 0)
    bpy.context.view_layer.update()
    folder = pack.PARTS / "drone"
    folder.mkdir(exist_ok=True)
    materials, soups, lights = [], [], []
    for one in bpy.context.evaluated_depsgraph_get().object_instances:
        thing = one.object
        if thing.type == "LIGHT":
            lights.append({"kind": thing.data.type, "at": [list(row) for row in one.matrix_world], "colour": list(thing.data.color), "energy": thing.data.energy})
        if thing.type not in ("MESH", "FONT"):
            continue
        mesh = thing.data if thing.type == "MESH" else thing.to_mesh()
        slot = np.array([materials.index(m) if m in materials else materials.append(m) or len(materials) - 1
                         for m in (s.original for s in mesh.materials if s)] or [0], np.int32)
        got = _soup(thing, one.matrix_world, slot, mesh)
        if got:
            soups.append(got)
        if thing.type == "FONT":
            thing.to_mesh_clear()
    return join(soups), [words_of(m, folder) for m in materials], lights


def write(kit, plan):
    """All of them, in Blender. The slow part is only numbers, so it runs on many cores."""
    import os
    import pickle
    import subprocess
    import sys

    import bpy
    jobs, about = [], []
    for name in kit.MODELS:
        if name in pack.CUT_TO_SIZE:
            continue
        for variant in range(kit.count(name)):
            for sizes in plan.sizes_of(name, variant):
                thing = kit.build(name, variant, **sizes)
                mesh = thing.data
                recipes = []
                for material in mesh.materials:
                    kind, args, settings = json.loads(material["recipe"])
                    if kind == "art" and len(args) > 1:
                        args[1] = ""
                    recipes.append(json.dumps([kind, args, settings]))
                jobs.append((*_soup(thing, np.eye(4), np.arange(max(len(recipes), 1), dtype=np.int32)), None, kit.MODELS[name][1][0][0].__module__ in OUTER, [k for k, r in enumerate(recipes) if json.loads(r)[0] == "leaf"]))
                about.append({"name": name, "variant": variant, "sizes": sizes, "materials": recipes})
                bpy.data.objects.remove(thing)
                bpy.data.meshes.remove(mesh)
    soup, words, lights = _drone()
    jobs.append(soup)
    about.append({"name": "Drone", "variant": 0, "sizes": {}, "words": words, "lights": lights})

    python = next((Path(sys.prefix) / "bin").glob("python3*"))
    crew = min(8, os.cpu_count() or 1)
    order = sorted(range(len(jobs)), key=lambda k: -len(jobs[k][0]))
    # Through pipes, not files: written down it would take gigabytes on the disk, twice.
    running, done = [], {}
    for n in range(crew):
        one = subprocess.Popen([str(python), str(Path(__file__).resolve())], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        with one.stdin as pipe:
            pickle.dump([(k, jobs[k]) for k in order[n::crew]], pipe, protocol=5)
        running.append(one)
    for one in running:
        with one.stdout as pipe:
            try:
                done.update(pickle.load(pipe))
            except EOFError:
                pass                                  # it failed, and said why
    if any([one.wait() for one in running]):
        raise RuntimeError("could not prepare the full detail items")
    made = [done[k] for k in range(len(jobs))]
    for name in KINDS:
        starts = np.cumsum([0] + [len(one[name]) for one in made])
        for k, one in enumerate(about):
            one[name] = [int(starts[k]), int(starts[k + 1])]
        np.save(pack.PARTS / f"fine_{name}.new.npy", np.concatenate([one[name] for one in made]))
        (pack.PARTS / f"fine_{name}.new.npy").replace(pack.PARTS / f"fine_{name}.npy")
    for one, data in zip(about, made):
        one["low"], one["high"] = data["point"][:, :3].min(0).tolist(), data["point"][:, :3].max(0).tolist()
    (pack.PARTS / "fine.json").write_text(json.dumps(about))


# ------------------------------------------------------------------ reading

class Fine:
    def __init__(self):
        self.data = {name: np.load(pack.PARTS / f"fine_{name}.npy", mmap_mode="r") for name in KINDS}
        self.about = json.loads((pack.PARTS / "fine.json").read_text())
        self.number = {(one["name"], one["variant"], tuple(one["sizes"].values())): k for k, one in enumerate(self.about)}

    def of(self, name, variant, sizes):
        """What it is made of, and the words about it."""
        about = self.about[self.number[name, variant, tuple(sizes.values())]]
        return {kind: data[slice(*about[kind])] for kind, data in self.data.items()}, about


@functools.lru_cache(maxsize=1)
def fine():
    return Fine()


if __name__ == "__main__":                        # one of write's helpers
    import os
    import pickle
    import sys
    back = os.fdopen(os.dup(1), "wb")
    os.dup2(2, 1)                                 # nothing else may get in between
    work = pickle.load(sys.stdin.buffer)
    with back:
        pickle.dump({k: prepare(*job) for k, job in work}, back, protocol=5)
