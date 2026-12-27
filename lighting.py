"""Lighting conditions for a room.

light(name, windows) sets up everything at once: sky, sun, what comes in at the windows,
how bright the view outside is, which lamps are on, and the camera's exposure. Call it
again with another name to change the light; nothing is left over from the last one.

windows: for each, its middle, the way it faces into the room (x, y), and (width, height).
"""

import math

import bpy
from mathutils import Matrix, Vector

import kit
import views
from conditions import CONDITIONS, LAMPS, OUTER
from looks import switch


def _lamp(kind, name, colour, energy):
    data = bpy.data.lights.new(name, kind)
    data.color, data.energy = colour, energy
    lamp = bpy.data.objects.new(name, data)
    lamp["lighting"] = True
    bpy.context.scene.collection.objects.link(lamp)
    return lamp


def _sky(strength, colour, sun=None):
    """sun: the way it shines. The photographed sky is turned so that its own glow is there too."""
    world = bpy.data.worlds.new("Sky")
    bpy.context.scene.world = world
    world.use_nodes = True
    tree = world.node_tree
    back = tree.nodes["Background"]
    back.inputs["Strength"].default_value = strength
    if colour:
        back.inputs["Color"].default_value = (*colour, 1)
        return
    picture = tree.nodes.new("ShaderNodeTexEnvironment")
    picture.image = kit._image(kit.TEXTURES / "abandoned_tank_farm_03.hdr")
    if sun:
        where, turn = tree.nodes.new("ShaderNodeTexCoord"), tree.nodes.new("ShaderNodeMapping")
        turn.inputs["Rotation"].default_value[2] = math.radians(144) - math.atan2(-sun[1], -sun[0])
        tree.links.new(where.outputs["Generated"], turn.inputs["Vector"])
        tree.links.new(turn.outputs["Vector"], picture.inputs["Vector"])
    least = tree.nodes.new("ShaderNodeVectorMath")          # without its sun: there is a lamp for that
    least.operation, least.inputs[1].default_value = "MINIMUM", (4, 4, 4)
    tree.links.new(picture.outputs["Color"], least.inputs[0])
    tree.links.new(least.outputs["Vector"], back.inputs["Color"])


def _view(thing, strength, tint):
    """Dims and tints what is far away. It is only to look at: the light comes from the sky."""
    thing.visible_shadow = thing.visible_diffuse = False
    for material in thing.data.materials:
        tree = material.node_tree
        shine = tree.nodes.get("Shine")
        if not shine:
            continue
        shine.inputs["Strength"].default_value = strength
        shade = tree.nodes.get("Shade")
        if not shade:
            shade = tree.nodes.new("ShaderNodeVectorMath")
            shade.name, shade.operation = "Shade", "MULTIPLY"
            link = shine.inputs["Color"].links[0]
            tree.links.new(link.from_socket, shade.inputs[0])
            tree.links.new(shade.outputs[0], shine.inputs["Color"])
        shade.inputs[1].default_value = tint


def light(name, windows=(), facing=0, outside=False):
    """facing: degrees to turn the sun, 0 for a window in the back wall. outside: for a picture from outside, where
    rooms are as much darker as they really are."""
    want, less = CONDITIONS[name], 1 / OUTER[name] if outside else 1
    for thing in [t for t in bpy.data.objects if t.get("lighting")]:
        bpy.data.objects.remove(thing)
    _sky(*want["sky"], want["sun"] and views.sun_way(want["sun"][0], facing))
    if want["sun"]:
        way, energy, colour, soft = want["sun"]
        sun = _lamp("SUN", "Sun", colour, energy)
        sun.data.angle = soft
        sun.rotation_euler = (Matrix.Rotation(math.radians(facing), 3, "Z") @ Vector(way)).to_track_quat("-Z", "Y").to_euler()
    for middle, way, size in windows:
        power, colour = want["window"]
        pane = _lamp("AREA", "Window light", colour, less * power * size[0] * size[1])
        pane.data.shape, pane.data.size, pane.data.size_y = "RECTANGLE", *size
        inward = Vector((*way, 0)[:3])           # straight down for one in the roof
        pane.location = Vector(middle) - 0.1 * inward     # in the frame: further out it would light the wall outside
        pane.rotation_euler = (inward - Vector((0, 0, 0.25))).to_track_quat("-Z", "Y").to_euler()
        for rays in ("camera", "transmission", "glossy"):
            setattr(pane, f"visible_{rays}", False)
    for thing in bpy.data.objects:
        kind = thing.get("model")
        if kind == "Outside view":
            _view(thing, *want["view"])
        elif kind in LAMPS:
            colour, power = want["lamps"].get(kind, (None, 1))
            switch(thing, kind in want["lamps"], colour, power * less)
    bpy.context.scene.view_settings.exposure = want["exposure"]
