"""Ties rubbish bags with real cloth physics: thin plastic around lumpy rubbish, drawn together
at the neck, that then slumps. What comes out goes into bags/, which more_floor.py reads.

    blender -b --factory-startup -P bags.py [-- NAME...]
"""

import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

HERE = Path(__file__).resolve().parent
FRAMES = 105

# How wide the bag is (radius when opened, m), how long, how the rubbish lies: half its width both ways and its
# height; how many lumps; where the neck ends up; how much is left above it; ears: tied with its own corners.
KINDS = {
    "full": dict(around=144, wide=0.245, long=0.80, fill=(0.200, 0.185, 0.40), lumps=34, neck=(0.015, -0.01, 0.50), left=0.15),
    "sagging": dict(wide=0.235, long=0.78, fill=(0.205, 0.180, 0.22), lumps=22, neck=(0.05, 0.03, 0.335), left=0.17),
    "leaning": dict(wide=0.240, long=0.80, fill=(0.250, 0.170, 0.28), lumps=30, neck=(-0.23, 0.03, 0.31), left=0.15),
    "ears": dict(wide=0.225, long=0.72, fill=(0.175, 0.170, 0.33), lumps=28, neck=(-0.01, 0.01, 0.415), left=0.13, ears=True),
    "small": dict(wide=0.170, long=0.56, fill=(0.135, 0.125, 0.23), lumps=20, neck=(0.02, 0.0, 0.305), left=0.11),
}


def rubbish(kind, rng):
    """Boxes, bottles and balls of stuff, heaped up as a mound, as one shape."""
    a, b, tall = kind["fill"]
    heap = bmesh.new()
    core = bmesh.ops.create_icosphere(heap, subdivisions=3, radius=1)["verts"]
    for v in core:
        v.co = Vector((v.co.x * a * 0.80, v.co.y * b * 0.80, 0.02 + (v.co.z * 0.5 + 0.5) * tall * 0.86))
    for n in range(kind["lumps"]):
        up = (n + 0.5) / kind["lumps"]
        round_ = n * 2.399963 + rng.uniform(-0.3, 0.3)
        belly = math.sqrt(max(1 - (up * 1.02 - 0.18) ** 2 / 0.95, 0.05)) if up > 0.18 else 0.92
        size = rng.uniform(0.035, 0.068) * (a / 0.2)
        spot = Vector((math.cos(round_) * (a - size) * belly, math.sin(round_) * (b - size) * belly, size + 0.008 + up * (tall - 2 * size)))
        turn = Euler([rng.uniform(0, 6.28) for _ in range(3)]).to_matrix().to_4x4()
        shape = Matrix.Diagonal((size * rng.uniform(0.7, 1.25), size * rng.uniform(0.7, 1.1), size * rng.uniform(0.6, 1.2), 1))
        if rng.random() < 0.55:
            made = bmesh.ops.create_cube(heap, size=1.7, matrix=Matrix.Translation(spot) @ turn @ shape)["verts"]
        else:
            made = bmesh.ops.create_icosphere(heap, subdivisions=2, radius=1, matrix=Matrix.Translation(spot) @ turn @ shape)["verts"]
        low = min(v.co.z for v in made)
        for v in made:
            v.co.z += max(0.008 - low, 0)
    mesh = bpy.data.meshes.new("rubbish")
    heap.to_mesh(mesh)
    heap.free()
    return mesh


def tie(name):
    kind = KINDS[name]
    AROUND = kind.get("around", 112)              # points around the bag
    rng = random.Random(name)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.threads_mode, scene.render.threads = "FIXED", 4
    link = scene.collection.objects.link

    def solid(label, mesh, friction):
        thing = bpy.data.objects.new(label, mesh)
        link(thing)
        thing.modifiers.new("Collision", "COLLISION")
        thing.collision.thickness_outer, thing.collision.cloth_friction = 0.003, friction
        thing.collision.use_culling = False
        return thing

    flat = bpy.data.meshes.new("floor")
    flat.from_pydata([(-3, -3, 0), (3, -3, 0), (3, 3, 0), (-3, 3, 0)], [], [(0, 1, 2, 3)])
    solid("floor", flat, 30)
    solid("rubbish", rubbish(kind, rng), 8)

    # The bag, open and upright around it: rings from the middle of the bottom to the top.
    step = 2 * math.pi * kind["wide"] / AROUND
    base = [k / 14 * kind["wide"] * 0.97 for k in range(1, 15)]
    rise = [k * step for k in range(1, int(kind["long"] / step))]
    rings = [(r, 0.005) for r in base] + [(kind["wide"], 0.012 + z) for z in rise]
    waves = [(rng.uniform(0, 6.28), rng.randint(5, 17), rng.uniform(0.002, 0.006)) for _ in range(6)]
    points = [(0, 0, 0.005)]
    for r, z in rings:
        for k in range(AROUND):
            t = 2 * math.pi * k / AROUND
            out = r + (sum(s * math.sin(m * t + p + z * 9) for p, m, s in waves) if z > 0.02 else 0) + rng.uniform(-0.0004, 0.0004)
            points.append((out * math.cos(t), out * math.sin(t), z))
    faces = [(0, 1 + k, 1 + (k + 1) % AROUND) for k in range(AROUND)][::1]
    for n in range(len(rings) - 1):
        for k in range(AROUND):
            m = (k + 1) % AROUND
            a, b = 1 + n * AROUND, 1 + (n + 1) * AROUND
            faces.append((a + k, b + k, b + m, a + m) if n < 13 else (a + k, a + m, b + m, b + k))
    if name:                                      # the bottom looks down
        faces = [f[::-1] if i < AROUND else f for i, f in enumerate(faces)]
    mesh = bpy.data.meshes.new("bag")
    mesh.from_pydata(points, [], faces)
    bag = bpy.data.objects.new("bag", mesh)
    link(bag)

    # The neck: a band of points held by a hand, that draws together and comes down.
    neck = len(rings) - max(3, int(kind["left"] / step))
    held = [1 + n * AROUND + k for n in (neck, neck + 1) for k in range(AROUND)]
    group = bag.vertex_groups.new(name="held")
    group.add(held, 1.0, "REPLACE")
    bag.shape_key_add(name="open")
    tied = bag.shape_key_add(name="tied")
    x, y, z = kind["neck"]
    twist = rng.uniform(0.5, 0.9)
    lean = Vector((x, y, 0.45)).normalized().to_track_quat("Z", "Y").to_matrix()
    folds = 9
    for n in range(neck, len(rings)):
        over = (n - neck) * step
        for k in range(AROUND):
            t = 2 * math.pi * k / AROUND + twist
            pinch = 0.012 + 0.0045 * math.sin(folds * t) + over * 0.55
            spot = lean @ Vector((pinch * math.cos(t), pinch * math.sin(t), over))
            tied.data[1 + n * AROUND + k].co = spot + Vector((x, y, z))
    for frame, value in ((1, 0.0), (55, 1.0)):
        tied.value = value
        tied.keyframe_insert("value", frame=frame)

    cloth = bag.modifiers.new("Cloth", "CLOTH")
    how, hit = cloth.settings, cloth.collision_settings
    how.quality, how.mass, how.air_damping = 5, 0.12, 2.0
    how.tension_stiffness = how.compression_stiffness = 25
    how.shear_stiffness, how.bending_stiffness = 12, 0.35
    how.tension_damping = how.compression_damping = how.shear_damping = 8
    how.bending_damping = 0.8
    how.vertex_group_mass, how.pin_stiffness = "held", 1.0
    how.use_pressure, how.uniform_pressure_force = True, -0.35       # pressed flat onto what is in it
    hit.collision_quality, hit.distance_min = 3, 0.003
    hit.use_self_collision, hit.self_distance_min, hit.self_friction = True, 0.0022, 5
    cloth.point_cache.frame_end = scene.frame_end = FRAMES
    for frame in range(1, FRAMES + 1):
        scene.frame_set(frame)
    done = bag.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    place = np.empty(len(done.vertices) * 3, np.float32)
    done.vertices.foreach_get("co", place)
    place = place.reshape(-1, 3)
    print(f"BAG {name}: {len(place)} points, low {place.min(0).round(3)}, high {place.max(0).round(3)}", flush=True)
    quads = np.array([f if len(f) == 4 else (*f, f[2]) for f in faces], np.int32)
    (HERE / "bags").mkdir(exist_ok=True)
    np.savez_compressed(HERE / "bags" / f"{name}.npz", place=place, faces=quads, neck=np.array(kind["neck"]), held=place[held].mean(0))


for one in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else list(KINDS)):
    tie(one)
