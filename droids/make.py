"""Makes the droids.

    blender -b --factory-startup -P make.py -- draft OUT kuri ...      pictures, coarser
    blender -b --factory-startup -P make.py -- save kuri ...           droids/kuri.blend, with all movements
    blender -b --factory-startup -P make.py -- steps OUT kuri walk 90  one movement in eight pictures, seen from that side
    blender -b --factory-startup -P make.py -- film OUT kuri 50 start:0.58 walk:2.32 ...
"""

import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import body  # noqa: E402
import delivery  # noqa: E402
import moves  # noqa: E402
import rescue  # noqa: E402

VIEWS = ((35, {}), (215, {}), (40, dict(middle=(0, 0, 1.66), far=2.6)), (30, dict(middle=(0, 0, 0.42), far=3.6)))
ALL = {"kuri": delivery.make, "hask": rescue.make}


def fresh(name, step):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    one = ALL[name](step)
    rig = one.finish()
    if name == "kuri":
        delivery.parcel(rig)
    return one, rig


def put(rig, name, t):
    """The droid as it is t seconds into a movement."""
    data = rig.animation_data
    if data.action is not bpy.data.actions[name]:
        data.action = bpy.data.actions[name]
        data.action_slot = data.action.slots[0]
    if "Parcel" in bpy.data.objects:
        box = bpy.data.objects["Parcel"]
        box.hide_render = box.hide_viewport = name not in ("carry", "hold")
    frame = t * moves.RATE
    bpy.context.scene.frame_set(int(frame), subframe=frame % 1)


def film(out, rig, story, turn, rate=30, **view):
    """One picture after another of [(movement, seconds)]; the droid really goes where its steps take it."""
    speed, at, heading, k = 2 * moves.STEP / moves.LONG, Vector((0, 0, 0)), turn, 0
    left = 0.0
    for name, long in story:
        whole = moves.MOVES[name][1]
        t = left
        while t < long - 1e-6:
            much = {"walk": 1, "carry": 1, "start": moves.smooth(t / whole), "stop": 1 - moves.smooth(t / whole)}.get(name, 0)
            put(rig, name, t % whole)
            rig.location = at
            body.shoot(f"{out}{k:04d}.png", heading, **view)
            at = at + Matrix.Rotation(-heading * 3.14159265 / 180, 3, "Z") @ Vector((0, -speed * much / rate, 0))
            t, k = t + 1 / rate, k + 1
        left = t - long
        if name == "turn left":
            heading -= 90


if __name__ == "__main__":
    what, *rest = sys.argv[sys.argv.index("--") + 1:]
    if what == "draft":
        for name in rest[1:]:
            fresh(name, 0.26)
            body.studio(28)
            for k, (turn, more) in enumerate(VIEWS):
                body.shoot(f"{rest[0]}/{name}-{k}.png", turn, 4, **more)
    elif what == "steps":                                  # one movement, in eight pictures from the side
        name, move, turn = rest[1:4]
        one, rig = fresh(name, 0.4)
        moves.give(rig)
        body.studio(12)
        bpy.context.scene.render.use_persistent_data = True
        for k in range(8):
            put(rig, move, moves.MOVES[move][1] * k / 8)
            body.shoot(f"{rest[0]}/{name}-step{k}.png", float(turn), 2, 420, 760, (0, 0, 0.95), 6.6, 100)
    elif what == "film":
        name, turn, *story = rest[1:]
        one, rig = fresh(name, 0.3)
        moves.give(rig)
        body.studio(12)
        bpy.context.scene.render.use_persistent_data = True
        film(f"{rest[0]}/{name}-film", rig, [(a.split(":")[0], float(a.split(":")[1])) for a in story], float(turn), tip=5, wide=640, high=800, middle=(0, 0, 0.93), far=6.6, lens=78)
    elif what == "save":
        for name in rest:
            one, rig = fresh(name, 0.24)
            moves.give(rig)
            put(rig, "walk", 0)
            scene = bpy.context.scene
            scene.frame_start, scene.frame_end = 0, round(moves.LONG * moves.RATE) - 1
            bpy.ops.wm.save_as_mainfile(filepath=str(HERE / f"{name}.blend"), compress=True, relative_remap=True)
