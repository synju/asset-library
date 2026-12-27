"""Builds the models, and pictures of them.

    blender -b --factory-startup -P make.py                        saves library.blend
    blender -b --factory-startup -P make.py -- show OUT.png NAME...  close-ups of models
    blender -b --factory-startup -P make.py -- looks OUT.png NAME:2...  number 2 of it in six textures
    blender -b --factory-startup -P make.py -- room OUT.png          the bare room
    blender -b --factory-startup -P make.py -- workshop OUT.png [LOOK] [LIGHT]  the room, furnished, in other textures and light
    blender -b --factory-startup -P make.py -- shuffle OUT NUMBER[:LIGHT]...  random workshops
    blender -b --factory-startup -P make.py -- lights OUT [LIGHT...]  the workshop in every light
"""

import math
import subprocess
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit  # noqa: E402
import lighting  # noqa: E402
import room  # noqa: E402
import shuffle  # noqa: E402

for extra in ("light_furniture", "floor_items", "bench_items", "tools", "wall_ceiling",
              "more_room", "more_lights", "more_floor", "more_bench", "more_walls", "kitchen", "bathroom", "office", "outside", "facade", "edges", "yard_things", "vehicles", "cars", "sheds", "outbuildings", "lines", "overhead", "plants", "litter", "prints"):
    if (kit.HERE / f"{extra}.py").exists():
        __import__(extra)


FONT = subprocess.run(["fc-match", "-f", "%{file}", "sans"], capture_output=True, text=True).stdout


def use_graphics_card(scene, samples, size):
    scene.render.engine = "CYCLES"
    chosen = bpy.context.preferences.addons["cycles"].preferences
    chosen.compute_device_type = "OPTIX"
    chosen.get_devices()
    for device in chosen.devices:
        device.use = device.type == "OPTIX"
    scene.cycles.device = "GPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPTIX"
    scene.cycles.max_bounces = 10
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"


def put(thing, at=(0, 0, 0), turn=0.0):
    bpy.context.scene.collection.objects.link(thing)
    thing.location = at
    thing.rotation_euler.z = math.radians(turn)
    return thing


def area(name, at, look, size, power, colour=(1, 1, 1)):
    data = bpy.data.lights.new(name, "AREA")
    data.shape, data.size, data.size_y = "RECTANGLE", *size
    data.energy, data.color = power, colour
    lamp = put(bpy.data.objects.new(name, data), at)
    lamp.rotation_euler = (Vector(look) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    return lamp


def camera(at, look, lens):
    data = bpy.data.cameras.new("Camera")
    data.lens = lens
    eye = put(bpy.data.objects.new("Camera", data), at)
    eye.rotation_euler = (Vector(look) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = eye
    return eye


def world(strength, sky=True):
    made = bpy.data.worlds.new("World")
    bpy.context.scene.world = made
    made.use_nodes = True
    tree = made.node_tree
    back = tree.nodes["Background"]
    back.inputs["Strength"].default_value = strength
    if sky:
        picture = tree.nodes.new("ShaderNodeTexEnvironment")
        picture.image = kit._image(kit.TEXTURES / "abandoned_tank_farm_03.hdr")
        tree.links.new(picture.outputs["Color"], back.inputs["Color"])
    else:
        back.inputs["Color"].default_value = (0.75, 0.82, 0.95, 1)


def box_of(thing):
    corners = [Vector(v.co) for v in thing.data.vertices]
    return (Vector([min(c[i] for c in corners) for i in range(3)]),
            Vector([max(c[i] for c in corners) for i in range(3)]))


def tiles(names, target, looks=0):
    """A close-up of every variant of each model, put together into one sheet. With looks:
    the one variant given after a colon, in that many different textures."""
    scene = bpy.context.scene
    grey = kit.plain("studio", (0.17, 0.175, 0.19), 0.55)
    world(0.25, sky=False)
    pictures = []
    for name in names:
        extra = []
        things, x = [], 0.0
        sizes = []
        name, _, one = name.partition(":")
        first, _, last = one.partition("-")
        shown = range(int(first or 1) - 1, int(last or first or kit.count(name)))
        for v, look in ([(int(one) - 1, k) for k in range(looks)] if looks else [(v, 0) for v in shown]):
            thing = kit.build(name, v, look)
            low, high = box_of(thing)
            sizes.append((thing, low, high))
        rows = 2 if len(sizes) > 5 and not looks else 1
        gap = max((high - low).x for _, low, high in sizes) * 0.14
        stacked = max((high - low).x for _, low, high in sizes) > 4 * max((high - low).z for _, low, high in sizes)
        seen, y = [], 0.0
        for n, (thing, low, high) in enumerate(sizes):
            if rows == 2 and not stacked and n == len(sizes) // 2:
                x, front = 0.0, sizes[n:]
                y = -max(1.15 * max((h - l).z for _, l, h in front), 0.0) - max((h - l).y for _, l, h in sizes)
            if stacked:                          # long, low things go one behind the other
                at = Vector((-low.x - (high - low).x / 2, x - low.y, -low.z))
                x += (high - low).y + 0.25 * (high - low).x
            else:
                at = Vector((x - low.x, y - (low.y + high.y) / 2, -low.z))
                x += (high - low).x + gap
            things.append(put(thing, at))
            seen += [Vector((i, j, k)) + at for i in (low.x, high.x) for j in (low.y, high.y) for k in (low.z, high.z)]
        low = Vector([min(p[i] for p in seen) for i in range(3)])
        high = Vector([max(p[i] for p in seen) for i in range(3)])
        middle, s = (low + high) / 2, (high - low).length
        bend = [(6 * s, -0.0005)] + [(-1.5 * s - 0.8 * s * math.sin(a), 0.8 * s * (1 - math.cos(a)) - 0.0005)
                                     for a in (k * math.pi / 40 for k in range(21))] + [(-2.3 * s, 6 * s)]
        mesh = bpy.data.meshes.new("Studio")
        mesh.from_pydata([(middle.x + side * 9 * s, middle.y - y, z) for y, z in bend for side in (-1, 1)], [],
                         [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(bend) - 1)])
        mesh.materials.append(grey)
        for face in mesh.polygons:
            face.use_smooth = True
        extra.append(put(bpy.data.objects.new("Studio", mesh)))
        for one in (("Key", (-0.8, -0.8, 1.1), (0.6, 0.6), 34, (1, 0.94, 0.86)),
                    ("Fill", (1.0, -0.7, 0.5), (0.8, 0.8), 8, (0.85, 0.92, 1)),
                    ("Rim", (0.4, 0.9, 0.9), (0.9, 0.3), 26, (1, 1, 1))):
            label, at, size, power, colour = one
            extra.append(area(label, middle + Vector(at) * s, middle, [n * s for n in size], power * s * s, colour))
        up, side = math.radians(20), math.radians(-14)
        eye = camera(middle + 3 * s * Vector((math.sin(side) * math.cos(up), -math.cos(side) * math.cos(up),
                                              math.sin(up))), middle, 60)
        extra.append(eye)
        bpy.context.view_layer.update()
        place, _ = eye.camera_fit_coords(bpy.context.evaluated_depsgraph_get(), [c for p in seen for c in p])
        eye.location = place + (place - middle) * 0.07
        eye.data.clip_start, eye.data.clip_end = 0.01, 500
        scene.render.filepath = f"{target}.{len(pictures)}.png"
        bpy.ops.render.render(write_still=True)
        pictures += ["-label", name, scene.render.filepath]
        for thing in things + extra:
            bpy.data.objects.remove(thing)
    across = 2 if len(names) <= 4 else 3
    subprocess.run(["magick", "montage", "-background", "#16181c", "-fill", "#e8e8e8", "-font", FONT, "-pointsize", "26", *pictures,
                    "-geometry", "+6+6", "-tile", f"{across}x", target], check=True)
    for picture in pictures[2::3]:
        Path(picture).unlink()


def shoot(target):
    bpy.context.scene.render.filepath = target
    bpy.ops.render.render(write_still=True)


# Where the light comes in: middle of the window, the way it faces into the room, its size.
WINDOWS = (((1.05, 2.0, 1.6), (0, -1), (1.5, 1.2)), ((2.5, 0, 1.6), (-1, 0), (1.2, 1.1)))


def bare_room(look=0):
    """The room pieces put together: 5 x 4 m, seen from a corner."""
    def with_size(name, variant, **sizes):
        return kit.build(name, variant, look if name != "Outside view" else 0, **sizes)

    wide, deep, high = 5.0, 4.0, 2.8
    put(with_size("Floor", 0, width=wide, depth=deep))
    put(with_size("Ceiling", 0, width=wide, depth=deep), (0, 0, high))
    w1, w2 = room.WINDOWS[0], room.WINDOWS[1]
    put(with_size("Walls", 0, width=wide, height=high,
                  holes=((0.3, 1.0, *w2), (-1.95, 0, *room.DOOR))), (0, deep / 2, 0))
    put(with_size("Walls", 1, width=deep, height=high, holes=((-0.6, 1.05, *w1),)), (wide / 2, 0, 0), -90)
    put(with_size("Walls", 1, width=deep, height=high), (-wide / 2, 0, 0), 90)
    put(with_size("Walls", 1, width=wide, height=high), (0, -deep / 2, 0), 180)
    put(with_size("Door", 0), (-1.95 + room.DOOR[0] / 2, deep / 2, 0))
    put(with_size("Window", 1), (0.3 + w2[0] / 2, deep / 2, 1.0))
    put(with_size("Window sill", 2, width=1.65), (0.3 + w2[0] / 2, deep / 2, 1.0))
    put(with_size("Window", 0), (wide / 2, 0.0, 1.05), -90)
    put(with_size("Window sill", 0, width=1.35), (wide / 2, 0, 1.05), -90)
    put(with_size("Blinds", 0, width=1.28, drop=0.75), (wide / 2, 0, 2.2), -90)
    put(with_size("Vent", 0), (-0.5, deep / 2, 2.4))
    for y in (-1.2, 0, 1.2):
        put(with_size("Beam", 0, length=wide), (0, y, high))
    put(with_size("Outside view", 0, far=15.0, heading=0.42))
    lighting.light("midday", WINDOWS)
    camera((-2.2, -1.75, 1.6), (0.75, 1.3, 1.25), 19)


def workshop(look=0):
    """The bare room filled with one arrangement of the models, and the drone."""
    bare_room(look)
    high, bench, back = 2.8, 0.88, 2.0
    # name, variant, place, turn (degrees; 0 faces the camera side, -90 faces left)
    for name, v, at, turn in (
            ("Workbench", 0, (1.05, 1.58, 0), 0), ("Workbench", 1, (2.12, -0.12, 0), -90),
            ("Metal rack", 1, (2.24, 1.32, 0), -90), ("Filing cabinet", 1, (-0.18, 1.66, 0), 0),
            ("Tool board", 6, (-0.3, back, 1.95), 0), ("Clock", 1, (-1.5, back, 2.38), 0),
            ("Light switch", 0, (-0.96, back, 1.2), 0), ("Wall socket", 1, (1.93, back, 1.2), 0),
            ("Strip light", 1, (0.75, 0.6, high), 0), ("Bare bulb", 1, (-0.9, 0.7, high), 0),
            ("Pipe", 0, (0.3, 1.82, high), 0), ("Duct", 0, (2.24, -0.1, 2.6), 90),
            ("Hanging cable", 0, (0.1, 0.0, 2.6), 0),
            ("Stool", 1, (0.75, 0.88, 0), 24), ("Mat", 0, (0.95, 0.88, 0), 0),
            ("Bin", 0, (-0.72, 1.66, 0), 15), ("Bucket", 0, (0.02, 1.02, 0), 40),
            ("Crate", 1, (1.45, -1.25, 0), 12), ("Cardboard box", 2, (1.45, -1.25, 0.468), -6),
            ("Cardboard box", 1, (-0.4, 0.75, 0), 28), ("Ladder", 0, (2.12, -1.35, 0), -78),
            ("Floor cable", 0, (0.55, -0.1, 0), 200), ("Toolbox", 1, (0.35, 0.35, 0), 34),
            # on the timber bench
            ("Desk lamp", 0, (1.72, 1.66, bench), 200), ("Toolbox", 0, (1.2, 1.66, bench), 6),
            ("Mug", 0, (0.72, 1.42, bench), -20), ("Jar", 0, (0.9, 1.55, bench), 0),
            ("Jar", 1, (0.86, 1.68, bench), 0), ("Hand tools", 0, (1.15, 1.36, bench), 12),
            ("Hand tools", 3, (1.45, 1.38, bench), -20), ("Bottle", 2, (0.99, 1.68, bench), 10),
            ("Power tools", 0, (0.44, 1.55, bench), 25), ("Hand tools", 20, (1.62, 1.38, bench), 15),
            ("Hand tools", 23, (0.72, 1.7, bench), 0),
            # on the steel bench
            ("Power tools", 1, (2.03, -0.68, 0.86), 60), ("Power tools", 8, (2.25, 0.53, 0.86), -90),
            ("Power tools", 9, (-0.75, 0.0, 0), 140),
            ("Paint tins", 2, (2.15, 0.35, 0.86), -70), ("Paint tins", 0, (2.24, 0.1, 0.86), -80),
            ("Paint tins", 1, (2.05, 0.02, 0.86), -60), ("Jar", 2, (2.0, 0.2, 0.86), 0),
            ("Bottle", 3, (2.2, -0.2, 0.86), -100), ("Bottle", 1, (2.25, -0.34, 0.86), -80),
            ("Desk lamp", 1, (2.25, -0.65, 0.86), 20), ("Mug", 3, (1.98, -0.45, 0.86), -60),
            # on the rack
            ("Cardboard box", 0, (2.22, 1.6, 0.197), -90), ("Crate", 2, (2.22, 1.05, 0.197), -90),
            ("Crate", 0, (2.22, 1.6, 0.713), -90), ("Paint tins", 0, (2.2, 1.18, 0.713), -90),
            ("Paint tins", 3, (2.1, 1.0, 0.713), -90), ("Paint tins", 1, (2.25, 0.96, 0.713), -90),
            ("Toolbox", 2, (2.22, 1.58, 1.23), -90), ("Cardboard box", 3, (2.2, 1.05, 1.23), -84),
            ("Cardboard box", 2, (2.24, 1.5, 1.747), -90), ("Bucket", 1, (2.2, 0.95, 1.747), 0)):
        put(kit.build(name, v, look), at, turn)
    shuffle.fly_drone((-1.36, -1.56, 1.66), 222)


def save():
    """One collection per model, each marked so it shows up in Blender's asset browser."""
    scene = bpy.context.scene
    y = 0.0
    for name in kit.MODELS:
        group = bpy.data.collections.new(name)
        scene.collection.children.link(group)
        x = deep = 0.0
        for v in range(kit.count(name)):
            thing = kit.build(name, v)
            low, high = box_of(thing)
            group.objects.link(thing)
            thing.location = (x - low.x, y, 0)
            x += (high - low).x + 0.5
            deep = max(deep, (high - low).y)
            thing.asset_mark()
        y += deep + 0.8
    world(1.0)
    bpy.ops.file.pack_all()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(kit.HERE / "library.blend"), compress=True)


def main():
    words = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if not words:
        use_graphics_card(bpy.context.scene, 256, (1600, 1000))
        save()
    elif words[0] in ("room", "workshop"):
        use_graphics_card(bpy.context.scene, 220, (1600, 1000))
        (bare_room if words[0] == "room" else workshop)(int(words[2]) if len(words) > 2 else 0)
        if len(words) > 3:
            lighting.light(words[3], WINDOWS)
        shoot(words[1])
    elif words[0] == "shuffle":                  # OUT-7.png and so on, for each number given
        for seed in words[2:]:
            bpy.ops.wm.read_factory_settings(use_empty=True)
            kit._made.clear()
            use_graphics_card(bpy.context.scene, 110, (1100, 700))
            seed, _, condition = seed.partition(":")
            made = shuffle.make("Workshop", seed, condition or None)
            eye, look = made.eye, made.look
            shuffle.fly_drone(made.hover(eye, look), made.rng.uniform(0, 360))
            camera(eye, look, 17)
            print("ROOM", seed, made.condition, round(made.exposure - lighting.CONDITIONS[made.condition]["exposure"], 2), len(made.items), sum(len(t.data.polygons) for t in bpy.data.objects if t.type == "MESH"), flush=True)
            shoot(f"{words[1]}-{seed}.png")
    elif words[0] == "lights":                   # OUT-midday.png and so on, all of them or those named
        use_graphics_card(bpy.context.scene, 160, (1200, 750))
        bpy.context.scene.render.use_persistent_data = True
        workshop()
        for name in words[2:] or lighting.CONDITIONS:
            lighting.light(name, WINDOWS)
            shoot(f"{words[1]}-{name}.png")
    elif words[0] == "looks":
        use_graphics_card(bpy.context.scene, 96, (1100, 420))
        tiles(words[2:], words[1], looks=6)
    else:
        use_graphics_card(bpy.context.scene, 96, (860, 560))
        tiles(words[2:], words[1])


main()
