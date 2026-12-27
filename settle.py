"""Drops loose things into their containers with real physics, so that they lie on each
other and on the bottom. The resting places go into piles/, which the models read.

    blender -b --factory-startup -P settle.py
"""

import json
import math
import random
from pathlib import Path

import bpy
from mathutils import Euler

GROW = 20            # simulated this much larger: the physics is poor at tiny sizes

# container radius at the bottom and at height 0.3 m, its floor, then the pieces:
# (kind, how many), and the height above which stray pieces are left out.
FILLS = {
    "screws": (0.0332, 0.0332, 0.0060, [("screw", 165)], 0.074),
    "nuts": (0.0392, 0.0392, 0.0060, [("nut", 190), ("washer", 60)], 0.095),
    "nails": (0.0332, 0.0332, 0.0060, [("nail", 170)], 0.074),
    "plugs": (0.0392, 0.0392, 0.0060, [("plug", 120)], 0.095),
    "bolts": (0.0392, 0.0392, 0.0060, [("bolt", 85)], 0.095),
    "mixed": (0.0312, 0.0312, 0.0060, [("screw", 40), ("nut", 40), ("washer", 25), ("plug", 18)], 0.055),
    "paper": (0.1015, 0.1355, 0.0055, [("ball", 26)], 0.30),
    "offcuts": (0.115, 0.150, 0.0130, [("block", 34)], 0.26),
}


def ring(radius, z, sides):
    return [(radius * math.cos(2 * math.pi * k / sides), radius * math.sin(2 * math.pi * k / sides), z) for k in range(sides)]


def outline(kind):
    """The corners of each piece; its middle is its origin, its length runs up."""
    if kind == "screw":
        return ring(0.0016, -0.011, 6) + ring(0.0034, 0.011, 8) + ring(0.0034, 0.0128, 8)
    if kind == "nail":
        return ring(0.0011, -0.015, 6) + ring(0.0026, 0.0145, 8) + ring(0.0026, 0.0156, 8)
    if kind == "nut":
        return ring(0.0066, -0.0027, 6) + ring(0.0066, 0.0027, 6)
    if kind == "washer":
        return ring(0.0068, -0.0007, 12) + ring(0.0068, 0.0007, 12)
    if kind == "plug":
        return ring(0.0032, -0.0135, 8) + ring(0.0040, 0.0135, 8)
    if kind == "bolt":
        return ring(0.0032, -0.013, 8) + ring(0.0068, 0.009, 6) + ring(0.0068, 0.0145, 6)
    if kind == "ball":
        return [p for z, r in ((-0.031, 0.008), (-0.018, 0.026), (0, 0.032), (0.018, 0.026), (0.031, 0.008)) for p in ring(r, z, 10)]
    return [(x, y, z) for x in (-0.018, 0.018) for y in (-0.011, 0.011) for z in (-0.034, 0.034)]


def solid(name, points):
    import bmesh
    shape = bmesh.new()
    for point in points:
        shape.verts.new([GROW * c for c in point])
    bmesh.ops.convex_hull(shape, input=shape.verts)
    mesh = bpy.data.meshes.new(name)
    shape.to_mesh(mesh)
    shape.free()
    return mesh


def physical(things, kind):
    for thing in bpy.context.selected_objects:
        thing.select_set(False)
    for thing in things:
        thing.select_set(True)
    bpy.context.view_layer.objects.active = things[0]
    bpy.ops.rigidbody.objects_add(type=kind)
    for thing in things:
        body = thing.rigid_body
        body.collision_shape = "CONVEX_HULL"
        body.use_margin, body.collision_margin = True, 0.002
        body.friction, body.restitution = 0.45, 0.05
        body.linear_damping, body.angular_damping = 0.12, 0.25


def settle(name):
    low, high, bottom, pieces, limit = FILLS[name]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene, rng = bpy.context.scene, random.Random(name)
    bpy.ops.rigidbody.world_add()
    world = scene.rigidbody_world
    world.substeps_per_frame, world.solver_iterations = 30, 30
    link = scene.collection.objects.link
    # Thick slabs around and below, so that nothing can slip through a thin wall.
    around, sides = [], 28
    slope = (high - low) / 0.3
    tall = 3.4
    for k in range(sides):
        a0, a1 = (2 * math.pi * (k + s * 0.56) / sides for s in (-1, 1))
        corners = []
        for z in (bottom - 0.03, tall):
            for a in (a0, a1):
                for out in (0, 0.05):
                    r = (low + slope * min(z - bottom, 0.3)) / math.cos(math.pi / sides * 0.5) + out
                    corners.append((r * math.cos(a), r * math.sin(a), z))
        around.append(bpy.data.objects.new("wall", solid("wall", corners)))
    around.append(bpy.data.objects.new("floor", solid("floor", ring(low + 0.06, bottom - 0.04, 24) + ring(low + 0.06, bottom, 24))))
    for one in around:
        link(one)
    kinds = [kind for kind, many in pieces for _ in range(many)]
    rng.shuffle(kinds)
    meshes = {kind: solid(kind, outline(kind)) for kind, _ in pieces}
    reach = max(max(abs(c) for c in p) for kind, _ in pieces for p in outline(kind))
    loose, level, z = [], 0, bottom + reach
    while kinds:
        ring_ = max(1, int(math.pi * (low - reach) / (reach * 1.25))) if low > 2 * reach else 1
        for k in range(ring_):
            if not kinds:
                break
            kind = kinds.pop()
            a = 2 * math.pi * k / ring_ + level
            r = (low - reach * 1.05) * (1 if ring_ > 1 else 0)
            thing = bpy.data.objects.new(kind, meshes[kind])
            thing.location = [GROW * c for c in (r * math.cos(a), r * math.sin(a), z)]
            thing.rotation_euler = [rng.uniform(0, 6.28) for _ in range(3)]
            link(thing)
            loose.append(thing)
        z += reach * 2.05
        level += 1
    if z > tall:
        raise SystemExit(f"{name}: the pieces start above the container walls ({z:.2f} m)")
    physical(around, "PASSIVE")
    physical(loose, "ACTIVE")
    world.point_cache.frame_end = scene.frame_end = 480
    fastest = 0.0
    before = {}
    for frame in range(1, 481):
        scene.frame_set(frame)
        if frame == 468:
            before = {t.name: t.matrix_world.translation.copy() for t in loose}
    placed = []
    for thing in loose:
        spot = thing.matrix_world
        fastest = max(fastest, (spot.translation - before[thing.name]).length / GROW / 0.5)
        x, y, z = (c / GROW for c in spot.translation)
        r = math.hypot(x, y)
        if z < limit and z > bottom - 0.002 and r < low + slope * max(z - bottom, 0) + 0.002:
            turn = spot.to_quaternion()
            placed.append([thing.name.split(".")[0], *(round(c, 5) for c in (x, y, z)), *(round(c, 4) for c in turn)])
    top = max(p[3] for p in placed)
    print(f"PILE {name}: {len(placed)} of {len(loose)} in place, top at {top * 1000:.0f} mm, still moving {fastest * 1000:.1f} mm/s")
    return placed


def main():
    import sys
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else list(FILLS)
    here = Path(__file__).resolve().parent / "piles"
    here.mkdir(exist_ok=True)
    for name in names:
        (here / f"{name}.json").write_text(json.dumps(settle(name)))


main()
