"""Makes sections of a droid for the engine and its viewer, which swaps them in while it runs.

    blender -b --factory-startup -P part.py -- hask face cap ...      no names: all of them

A .part file: "PART", how long the words are (4 bytes), the words (JSON, filled up with spaces to 16 bytes), then the corners
as in Corner in the engine's platform.h, then three numbers of corners for each triangle, then its screens. In the words, all
in metres: `bones` (parent, place), `gears` (what it spins with, how much faster), `cables` (bones that are soft: from
a on their parent to b on another bone, which way they bow, how long, which way they go into b; their corners are those of a straight one along z), `joints` (what the viewer's keys
move: bone, axis, degrees; with a heading and a name there is a slider for it too), `looks` (see `looks_of`), `groups` (one bone,
one look, one piece: first number, how many), `pieces` (heading, name: what the viewer can switch off; a group without one has -1), `screens`. Corners are measured from the middle of their bone.
"""

import json
import shutil
import struct
import sys
from pathlib import Path

import bpy
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rescue  # noqa: E402
import version  # noqa: E402

ALL = {"hask": rescue}
CORNER = np.dtype([("at", "<f4", 3), ("way", "<i2", 2), ("edges", "<f4", 2), ("more", "<u4"), ("shade", "<u2", 2)])
WIRES = ((0.30, 0.018, 0.012), (0.34, 0.22, 0.02), (0.02, 0.05, 0.16), (0.02, 0.02, 0.02), (0.30, 0.29, 0.27), (0.02, 0.11, 0.045), (0.32, 0.09, 0.01))
LAMPS = {"blue lamp": (0.02, 0.10, 1.0), "red lamp": (1.0, 0.03, 0.02), "amber lamp": (1.0, 0.42, 0.04)}
METALS = {"steel": ((0.52, 0.51, 0.49), 0.28, 1), "cast": ((0.30, 0.295, 0.29), 0.46, 0), "brass": ((0.62, 0.40, 0.15), 0.27, 1), "copper": ((0.60, 0.27, 0.14), 0.30, 1), "chrome": ((0.66, 0.66, 0.66), 0.13, 1)}


def look_of(d, name):
    """What the engine needs to know to draw it: the same numbers as in body.coat and droid_looks.py."""
    if name in d.screens:
        return dict(kind="screen", glow=1.3)
    if name in d.coats:
        coat = d.coats[name]
        if coat.get("grain"):
            return dict(kind="plain", grain=True, tone=coat["tone"], rough=0.66)
        return dict(kind="coat", tone=coat["tone"], edge=coat.get("edge") or coat["tone"], wear=coat.get("wear", 0.2), broad=coat.get("reach", 0.35) > 0.2)
    if name in d.inks:
        return dict(kind="plain", tone=d.inks[name], rough=0.5)
    if name in METALS:
        tone, rough, brushed = METALS[name]
        return dict(kind="metal", tone=tone, rough=rough, brushed=bool(brushed), wear=d.wear)
    if name == "gun":
        return dict(kind="dark", wear=d.wear)
    if name == "rubber" or name.startswith("wire"):
        return dict(kind="rubber", tone=WIRES[int(name[4:])] if name != "rubber" else (0.016, 0.016, 0.017))
    if name == "glass":
        return dict(kind="glass")
    if name == "screen":
        return dict(kind="shiny", tone=(0.006, 0.007, 0.009), rough=0.08)
    if name in LAMPS:
        return dict(kind="glow", tone=LAMPS[name], glow=1.2)
    if name in ("lamp", "red"):
        return dict(kind="glow", tone=(1.0, 0.86, 0.66) if name == "lamp" else (1.0, 0.03, 0.015), glow=5)
    if name in d.colours:
        return dict(kind="coat", tone=d.colours[name], edge=d.colours[name], wear=d.wear, broad=True)
    return dict(kind="glow", tone=d.glow, glow=1.4)


def folded(n):
    """A direction in two numbers, as packedWay in the engine makes them."""
    n = n / np.maximum(np.abs(n).sum(1), 1e-9)[:, None]
    turned = (1 - np.abs(n[:, [1, 0]])) * np.where(n[:, :2] < 0, -1, 1)
    return np.rint(np.clip(np.where(n[:, 2:] < 0, turned, n[:, :2]), -1, 1) * 32767).astype(np.int16)


def write(d, rig, path):
    corners, triangles, groups, looks, first, many = [], [], [], [], 0, 0
    for thing in rig.children:
        data = thing.data
        data.calc_loop_triangles()
        loops, tris = len(data.loops), len(data.loop_triangles)
        of, way, three, slot = np.empty(loops, np.int32), np.empty(loops * 3, np.float32), np.empty(tris * 3, np.int32), np.empty(tris, np.int32)
        data.loops.foreach_get("vertex_index", of)
        data.corner_normals.foreach_get("vector", way)
        data.loop_triangles.foreach_get("loops", three)
        data.loop_triangles.foreach_get("material_index", slot)
        at = np.empty(len(data.vertices) * 3, np.float32)
        data.vertices.foreach_get("co", at)
        edges = np.zeros((3, len(data.vertices)), np.float32)
        for k, name in enumerate(("edge wide", "edge fine", "corner")):
            data.attributes[name].data.foreach_get("value", edges[k])
        ways = folded(way.reshape(-1, 3))
        # A point is stored again for each way it faces: that is what a sharp edge is.
        key = of.astype(np.int64) << 32 | ways.view(np.uint16)[:, 0].astype(np.int64) << 16 | ways.view(np.uint16)[:, 1]
        _, once, number = np.unique(key, return_index=True, return_inverse=True)
        part = np.zeros(len(once), CORNER)
        part["at"], part["way"], part["edges"] = at.reshape(-1, 3)[of[once]], ways[once], edges[:2, of[once]].T
        part["more"] = np.rint(np.clip(edges[2, of[once]], 0, 1) * 255)
        three = number[three].reshape(-1, 3) + first
        for k, look in enumerate(data.materials):
            mine = three[slot == k]
            if not len(mine):
                continue
            name = next(n for n, one in d.looks.items() if one == look)
            if name not in looks:
                looks.append(name)
            groups.append(dict(bone=thing.parent_bone, look=looks.index(name), first=many, many=mine.size, piece=int(thing["pieces"][k])))
            triangles.append(mine.astype("<u4"))
            many += mine.size
        corners.append(part)
        first += len(part)
    corners, triangles = np.concatenate(corners), np.concatenate(triangles)
    screens, lit = [], b""
    for name, one in d.screens.items():
        if name in looks:
            # As their square root, so that dim ones keep their steps. The top row first, the frames below one another.
            strip = np.concatenate([f.light for f in one["frames"]])
            dots = np.full((*strip.shape[:2], 4), 255, np.uint8)
            dots[..., :3] = np.rint(np.sqrt(np.clip(strip, 0, 1)) * 255)
            screens.append(dict(look=looks.index(name), wide=strip.shape[1], high=one["frames"][0].high, frames=len(one["frames"]), rate=one["rate"], at=one["at"], size=one["size"]))
            lit += dots.tobytes()
    seed = d.at % 8
    words = dict(corners=len(corners), numbers=int(many), groups=groups, pieces=d.names, screens=screens, looks=[dict(look_of(d, n), name=n, seed=seed + k) for k, n in enumerate(looks)],
                 bones={n: dict(parent=p, at=[float(t) / 100 for t in at]) for n, (p, at) in d.bones.items()}, gears={n: dict(of=p, times=t) for n, (p, t) in d.gears.items()},
                 cables={n: dict(to=to, a=list(a / 100), b=list(b / 100), bow=list(bow), long=long / 100, into=[float(t) for t in into]) for n, (to, a, b, bow, long, into) in d.bends.items()},
                 joints=[dict(zip(("bone", "axis", "least", "most", "group", "name"), one)) for one in d.joints])
    words = json.dumps(words).encode()
    words += b" " * (-(len(words) + 8) % 16)
    new = path.with_suffix(".new")
    new.write_bytes(b"PART" + struct.pack("<I", len(words)) + words + corners.tobytes() + triangles.tobytes() + lit)
    new.replace(path)                                            # only ever a whole one there
    print("#", path.stem, "made:", len(corners), "corners,", many // 3, "triangles,", path.stat().st_size >> 20, "MB", flush=True)


droid, *names = sys.argv[sys.argv.index("--") + 1:]
# Always into its newest version, the older ones stay as they are: see version.py. The code it was made with is kept beside it.
folder = version.newest(HERE / "parts" / droid)
(folder / "code").mkdir(parents=True, exist_ok=True)
for one in (*HERE.glob("*.py"), *(HERE.parent / "heads").glob("droid_*.py")):
    shutil.copy2(one, folder / "code")
for name in names or ALL[droid].PARTS:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    one = ALL[droid].part(name)
    write(one, one.finish(live=True), folder / f"{name}.part")
