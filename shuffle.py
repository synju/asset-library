"""Builds a random room out of the models. The same number always gives the same room.

    room = shuffle.make("Workshop", 7)

puts everything into the current scene and returns the room: its size, its windows, which
lighting condition was drawn, and where to look from.

What goes where is decided in plan.py, the same rules the training rooms come from.
"""

import math
import os
import tempfile

import bpy
import numpy as np
from mathutils import Matrix, Vector

import kit
import lighting
from conditions import LOOKS, NIGHT_LOOKS
import pack
import plan



def matrix(rows):
    rows = [float(n) for n in np.ravel(rows)]
    return Matrix((rows[:4], rows[4:8], rows[8:], (0, 0, 0, 1)))


class Room(plan.Room):
    def build(self, only_shell=False):
        """Puts all of it into the scene, or only walls, floor, ceiling and what is outside."""
        link = bpy.context.scene.collection.objects.link
        where, _ = self.places()
        for item in self.items:
            if only_shell and not item.sketch:
                continue
            thing = kit.build(item.name, item.variant, item.look, **item.sizes)
            link(thing)
            if item.sketch:                       # its pieces are the boxes it is made of: undo the first one's own place
                x, y, z, a, b, c, *size, _ = item.sketch.rows[0]
                own = kit.Model._move(x, y, z, (a, b, c)) @ Matrix.Diagonal((*size, 1))
                thing.matrix_world = matrix(where[item.piece]) @ own.inverted()
            else:
                thing.matrix_world = matrix(where[item.piece])
        far = self.around
        thing = kit.build("Outside view", far.variant, far=far.far, heading=far.heading, sharp=not only_shell)
        link(thing)
        thing.location = (*far.middle, 0)
        for size, spot in self.dark:              # something black that keeps the light out
            made = kit.Model("Dark", self.rng)
            made.box(size, (0, 0, 0), kit.plain("dark hole", (0.008, 0.008, 0.008), 0.9), 0)
            thing = made.finish()
            link(thing)
            thing.matrix_world = matrix(spot)

    def hover(self, eye, look):
        """A free spot for the drone, in sight."""
        ahead = (look - eye).normalized()
        side = ahead.cross(Vector((0, 0, 1)))
        return min((eye + ahead * far + side * s + Vector((0, 0, up)) for far in (1.2, 1.5, 1.8) for s in (-0.45, 0.45, -0.2, 0.2) for up in (0, 0.12, 0.25)),
                   key=lambda s: self.crowding(s, 0.4) + 100 * self.in_wall(s, 0.3))


def fly_drone(at, turn):
    with bpy.data.libraries.load(str(pack.DRONE)) as (_, wanted):
        wanted.collections = ["Drone"]
    drone = wanted.collections[0]
    for thing in drone.all_objects:              # its scene is 1 unit = 10 mm
        if thing.type == "LIGHT":
            thing.data.energy /= 10000
    flying = bpy.data.objects.new("Drone", None)
    bpy.context.scene.collection.objects.link(flying)
    flying.location, flying.rotation_euler.z = at, math.radians(turn)
    flying.instance_type, flying.instance_collection = "COLLECTION", drone
    flying.scale = (0.01, 0.01, 0.01)


def expose(room, outside=False):
    """Sets the camera the way a photographer would for this room, from a tiny picture of
    it: dark walls do not make a dark picture, but a night still looks like one."""
    scene = bpy.context.scene
    render, cycles = scene.render, scene.cycles
    old = render.engine, render.resolution_x, render.resolution_y, cycles.samples, render.filepath, scene.camera, render.image_settings.file_format
    eye, look = room.eye, room.look
    lens = bpy.data.cameras.new("Meter")
    lens.lens = 14
    meter = bpy.data.objects.new("Meter", lens)
    scene.collection.objects.link(meter)
    meter.matrix_world = Matrix.Translation(eye) @ (look - eye).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    render.engine, render.resolution_x, render.resolution_y, cycles.samples, scene.camera = "CYCLES", 96, 60, 48, meter
    render.image_settings.file_format = "OPEN_EXR"
    render.filepath = os.path.join(tempfile.gettempdir(), f"meter-{os.getpid()}.exr")
    bpy.ops.render.render(write_still=True)
    picture = bpy.data.images.load(render.filepath)
    light = np.array(picture.pixels[:]).reshape(-1, 4)[:, :3] @ (0.21, 0.72, 0.07)
    bpy.data.images.remove(picture)
    os.unlink(render.filepath)
    bpy.data.objects.remove(meter)
    bpy.data.cameras.remove(lens)
    render.engine, render.resolution_x, render.resolution_y, cycles.samples, render.filepath, scene.camera, render.image_settings.file_format = old
    middle = float(np.exp(np.log(light + 1e-5).mean()))
    want = math.log2(LOOKS.get(room.condition, NIGHT_LOOKS) / middle)
    usual = lighting.CONDITIONS[room.condition]["exposure"]
    room.exposure = scene.view_settings.exposure = want if outside else max(usual - 1.5, min(usual + 2.5, want))


def make(kind, seed, condition=None):
    if pack.refresh():
        plan.parts.cache_clear()
    room = Room(kind, seed, condition)
    room.build()
    lighting.light(room.condition, room.windows, room.facing)
    bpy.context.view_layer.update()
    room.eye, room.look = (Vector(spot) for spot in room.viewpoint())
    expose(room)
    return room
