"""What the droids are made of: worn paint on metal, bare metal, rubber, glass and lights.

Chips, scratches, rust and dust are worked out in the material itself, so they stay sharp from close by.
"""

import math
import subprocess
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

TEXTURES = Path(__file__).resolve().parent.parent / "textures"


class Look:
    """Short words for putting a material together."""

    def __init__(self, name, at=0.0):
        """at: which bit of the endless worn surface, so no two droids wear alike."""
        self.look = bpy.data.materials.new(name)
        self.look.use_nodes = True
        self.nodes, self.links = self.look.node_tree.nodes, self.look.node_tree.links
        self.shader = self.nodes["Principled BSDF"]
        self.place = self.nodes.new("ShaderNodeTexCoord").outputs["Object"]
        self.where = self.place
        self.where = self.moved((1, 1, 1), (at * 31.7, at * 17.3, at * 23.9))

    def put(self, node, **values):
        for name, value in values.items():
            self.join(value, node.inputs[name.replace("_", " ")])

    def join(self, value, socket):
        if isinstance(value, bpy.types.NodeSocket):
            self.links.new(value, socket)
        else:
            if socket.type == "RGBA" and len(value) == 3:
                value = (*value, 1)
            socket.default_value = value

    def set(self, **values):
        for name, value in values.items():
            self.join(value, self.shader.inputs[name.replace("_", " ")])

    def edge(self, reach=0.11):
        """1 on a sharp edge, 0 where it is flat."""
        soft, real, dot = self.nodes.new("ShaderNodeBevel"), self.nodes.new("ShaderNodeNewGeometry"), self.nodes.new("ShaderNodeVectorMath")
        soft.samples, dot.operation = 6, "DOT_PRODUCT"
        soft.inputs["Radius"].default_value = reach
        self.links.new(soft.outputs[0], dot.inputs[0])
        self.links.new(real.outputs["Normal"], dot.inputs[1])
        return self.between(dot.outputs["Value"], 0.995, 0.80)

    def sum(self, how, a, b=0.0, c=0.0):
        node = self.nodes.new("ShaderNodeMath")
        node.operation = how
        for socket, value in zip(node.inputs, (a, b, c)):
            self.join(value, socket)
        return node.outputs[0]

    def between(self, value, low, high, a=0.0, b=1.0):
        node = self.nodes.new("ShaderNodeMapRange")
        node.interpolation_type = "SMOOTHSTEP"
        for socket, one in zip(node.inputs, (value, low, high, a, b)):
            self.join(one, socket)
        return node.outputs[0]

    def mix(self, much, a, b):
        node = self.nodes.new("ShaderNodeMix")
        node.data_type = "RGBA"
        self.join(much, node.inputs[0])
        self.join(a, node.inputs[6])
        self.join(b, node.inputs[7])
        return node.outputs[2]

    def blend(self, much, a, b):
        return self.sum("ADD", self.sum("MULTIPLY", a, self.sum("SUBTRACT", 1.0, much)), self.sum("MULTIPLY", b, much))

    def moved(self, stretch, at=(0, 0, 0), turn=(0, 0, 0)):
        node = self.nodes.new("ShaderNodeMapping")
        self.put(node, Vector=self.where, Location=at, Rotation=turn, Scale=stretch)
        return node.outputs[0]

    def noise(self, scale, detail=6.0, rough=0.6, where=None):
        node = self.nodes.new("ShaderNodeTexNoise")
        self.put(node, Vector=where or self.where, Scale=scale, Detail=detail, Roughness=rough)
        return node.outputs["Fac"]

    def scan(self, name, kind, size=14.0):
        """A scanned surface, laid on from all sides; size: cm a copy."""
        node = self.nodes.new("ShaderNodeTexImage")
        node.image = bpy.data.images.load(str(TEXTURES / f"{name}_{kind}.jpg"), check_existing=True)
        if kind != "diff":
            node.image.colorspace_settings.name = "Non-Color"
        node.projection, node.projection_blend = "BOX", 0.35
        self.links.new(self.moved((1 / size,) * 3), node.inputs[0])
        return node.outputs[0]

    def corner(self, reach):
        """1 out in the open, 0 deep in a corner."""
        node = self.nodes.new("ShaderNodeAmbientOcclusion")
        node.samples = 6
        node.inputs["Distance"].default_value = reach
        return node.outputs["AO"]

    def upward(self):
        node = self.nodes.new("ShaderNodeNewGeometry")
        apart = self.nodes.new("ShaderNodeSeparateXYZ")
        self.links.new(node.outputs["Normal"], apart.inputs[0])
        return apart.outputs

    def bump(self, height, much, far):
        node = self.nodes.new("ShaderNodeBump")
        self.put(node, Height=height, Strength=much, Distance=far)
        self.set(Normal=node.outputs[0])

    def dirty(self, colour, rough, metal, dirt=0.7, dust=0.35):
        """Grease in the corners and dust on what faces up, over everything."""
        spots = self.noise(1.6, 8, 0.65)
        grime = self.sum("MULTIPLY", self.between(self.sum("ADD", self.corner(0.9), self.sum("MULTIPLY", self.sum("SUBTRACT", spots, 0.5), 0.9)), 0.82, 0.30), dirt)
        colour = self.mix(grime, colour, (0.018, 0.013, 0.009))
        fall = self.sum("MULTIPLY", self.between(self.upward()[2], 0.35, 0.95), self.between(self.noise(2.3, 9, 0.7), 0.36, 0.66))
        fall = self.sum("MULTIPLY", fall, dust)
        colour = self.mix(fall, colour, (0.20, 0.165, 0.125))
        off = self.sum("MAXIMUM", grime, fall)
        self.set(Base_Color=colour, Roughness=self.blend(off, rough, 0.78), Metallic=self.sum("MULTIPLY", metal, self.sum("SUBTRACT", 1.0, off)))
        return self.look


def paint(name, tone, wear=0.5, decal=None, ink=(0.02, 0.02, 0.02), at=0.0, spot=(2.4, -0.2)):
    """Paint on sheet metal. wear: 0 looked after to 1 a wreck."""
    a = Look(name, at)
    edge = a.edge()
    broad, fine = a.noise(0.55, 5, 0.6), a.noise(3.6, 12, 0.72)
    field = a.sum("ADD", a.sum("MULTIPLY", edge, 0.62), a.sum("ADD", a.sum("MULTIPLY", broad, 1.1), a.sum("MULTIPLY", fine, 1.15)))
    field = a.sum("SUBTRACT", field, 1.62 - 0.36 * wear)
    lines = [a.between(a.noise(1.0, 3, 0.5, a.moved((0.9, 0.9, 26), turn=t)), 0.68, 0.71) for t in ((0.5, 0.3, 0), (1.9, -0.4, 0.6))]
    scratch = a.sum("MULTIPLY", a.sum("MAXIMUM", *lines), a.between(a.noise(0.7, 4, 0.6, a.moved((1, 1, 1), (7, 3, 1))), 0.52 - 0.12 * wear, 0.64))
    chip = a.sum("MAXIMUM", a.between(field, 0.0, 0.025), a.sum("MULTIPLY", scratch, 0.65))
    primer = a.between(field, -0.075, -0.05)
    colour = tone
    if decal:
        node = a.nodes.new("ShaderNodeTexImage")
        node.image, node.extension = bpy.data.images.load(str(decal), check_existing=False), "CLIP"
        node.image.colorspace_settings.name = "Non-Color"
        apart, there = a.nodes.new("ShaderNodeSeparateXYZ"), a.nodes.new("ShaderNodeCombineXYZ")
        a.links.new(a.place, apart.inputs[0])
        side = a.sum("SIGN", apart.outputs[0])
        a.links.new(a.sum("ADD", a.sum("DIVIDE", a.sum("MULTIPLY", side, a.sum("SUBTRACT", apart.outputs[1], spot[0])), 8.0), 0.5), there.inputs[0])
        a.links.new(a.sum("ADD", a.sum("DIVIDE", a.sum("SUBTRACT", apart.outputs[2], spot[1]), 8.0), 0.5), there.inputs[1])
        a.links.new(there.outputs[0], node.inputs[0])
        flat = a.between(a.sum("ABSOLUTE", a.upward()[0]), 0.72, 0.82)
        there_is = a.sum("MULTIPLY", a.sum("MULTIPLY", node.outputs[0], flat), a.between(fine, 0.30, 0.38))
        colour = a.mix(there_is, colour, ink)
    faded = a.nodes.new("ShaderNodeHueSaturation")
    a.put(faded, Color=colour, Saturation=a.between(broad, 0.3, 0.7, 0.84, 1.04), Value=a.between(a.noise(1.3, 7, 0.65), 0.25, 0.75, 0.78, 1.12))
    colour = a.mix(a.sum("MULTIPLY", scratch, 0.5), faded.outputs[0], (0.5, 0.48, 0.45))
    colour = a.mix(primer, colour, (0.11, 0.075, 0.06))
    colour = a.mix(chip, colour, (0.42, 0.41, 0.40))
    rusting = a.between(a.sum("ADD", a.sum("MULTIPLY", a.noise(1.9, 9, 0.7, a.moved((1, 1, 1), (3, 9, 4))), 1.0), a.sum("MULTIPLY", field, 0.55)), 0.60 - 0.09 * wear, 0.68 - 0.09 * wear)
    rust = a.sum("MULTIPLY", rusting, a.between(field, -0.12, 0.0))
    colour = a.mix(rust, colour, a.scan("rusty_metal_02", "diff", 9))
    runs = a.sum("MULTIPLY", a.between(a.noise(2.2, 4, 0.55, a.moved((1, 1, 0.07))), 0.56, 0.76), 0.40 + 0.40 * wear)
    colour = a.mix(runs, colour, (0.055, 0.034, 0.020))
    rough = a.sum("ADD", 0.24, a.sum("MULTIPLY", a.noise(4.5, 10, 0.75), 0.30))
    rough = a.blend(chip, rough, a.sum("ADD", 0.18, a.sum("MULTIPLY", a.scan("metal_plate", "rough", 8), 0.35)))
    rough = a.blend(rust, rough, 0.86)
    height = a.sum("ADD", a.sum("MULTIPLY", a.sum("SUBTRACT", 1.0, a.between(field, -0.01, 0.02)), 1.0), a.sum("MULTIPLY", a.noise(9, 4, 0.5), 0.16))
    height = a.sum("ADD", height, a.sum("MULTIPLY", a.sum("MULTIPLY", rust, a.noise(12, 8, 0.7)), 1.4))
    a.bump(height, 0.55, 0.035)
    a.set(Coat_Weight=a.sum("MULTIPLY", a.sum("SUBTRACT", 1.0, a.sum("MAXIMUM", primer, rust)), 0.35), Coat_Roughness=0.22)
    return a.dirty(colour, rough, a.sum("MULTIPLY", chip, a.sum("SUBTRACT", 1.0, rust)), 0.72, 0.25 + 0.4 * wear)


def metal(name, tone=(0.50, 0.49, 0.47), rough=0.30, wear=0.5, brushed=True, at=0.0):
    """Bare metal, turned or cast."""
    a = Look(name, at)
    edge = a.edge()
    lines = a.noise(2.0, 5, 0.6, a.moved((3, 3, 40))) if brushed else a.noise(14, 6, 0.7)
    spots = a.noise(1.4, 9, 0.68)
    colour = a.mix(a.between(spots, 0.3, 0.75), tone, tuple(0.55 * t for t in tone))
    colour = a.mix(a.sum("MULTIPLY", edge, 0.6), colour, tuple(min(1, 1.35 * t + 0.06) for t in tone))
    rust = a.sum("MULTIPLY", a.between(a.noise(2.2, 10, 0.72, a.moved((1, 1, 1), (5, 2, 8))), 0.66 - 0.12 * wear, 0.74 - 0.10 * wear), 0.85)
    colour = a.mix(rust, colour, a.scan("rusty_metal_03", "diff", 9))
    shine = a.sum("ADD", rough - 0.08, a.sum("ADD", a.sum("MULTIPLY", lines, 0.14), a.sum("MULTIPLY", spots, 0.22)))
    a.bump(a.sum("ADD", lines, a.sum("MULTIPLY", a.sum("MULTIPLY", rust, a.noise(12, 8, 0.7)), 3.0)), 0.25 if brushed else 0.45, 0.02)
    return a.dirty(colour, a.blend(rust, shine, 0.85), a.sum("SUBTRACT", 1.0, rust), 0.85, 0.25)


def dark(name, wear=0.5, at=0.0):
    """Black coated metal, rubbed through on its edges."""
    a = Look(name, at)
    edge = a.edge()
    fine = a.noise(5.0, 11, 0.72)
    field = a.sum("ADD", a.sum("MULTIPLY", edge, 0.8), a.sum("ADD", a.sum("MULTIPLY", fine, 1.0), a.sum("MULTIPLY", a.noise(0.9, 5), 0.8)))
    bare = a.between(a.sum("SUBTRACT", field, 1.62 - 0.30 * wear), 0.0, 0.08)
    colour = a.mix(bare, a.mix(a.noise(1.5, 6), (0.012, 0.012, 0.014), (0.035, 0.034, 0.034)), (0.36, 0.35, 0.34))
    a.bump(a.noise(16, 4, 0.6), 0.22, 0.02)
    return a.dirty(colour, a.blend(bare, a.sum("ADD", 0.30, a.sum("MULTIPLY", fine, 0.26)), 0.30), bare, 0.5, 0.42)


def rubber(name, tone=(0.016, 0.016, 0.017), at=0.0):
    """Rubber, or the skin of a cable."""
    a = Look(name, at)
    edge = a.edge()
    a.bump(a.noise(10, 8, 0.7), 0.30, 0.025)
    return a.dirty(a.mix(a.sum("MULTIPLY", edge, 0.4), tone, tuple(2.2 * t + 0.03 for t in tone)), a.sum("ADD", 0.48, a.sum("MULTIPLY", a.noise(3, 8), 0.26)), 0.0, 0.4, 0.55)


def glass(name):
    a = Look(name)
    a.set(Base_Color=(0.90, 0.93, 0.95), Transmission_Weight=1.0, IOR=1.5, Roughness=a.between(a.noise(2.2, 10, 0.75), 0.52, 0.80, 0.0, 0.16),
          Coat_Weight=1.0, Coat_Roughness=0.01, Thin_Film_Thickness=430.0, Thin_Film_IOR=1.38)
    return a.look


def screen(name):
    """Dark glass one cannot see into."""
    a = Look(name)
    a.bump(a.noise(0.8, 2), 0.03, 0.05)
    a.set(Base_Color=(0.006, 0.007, 0.009), Coat_Weight=1.0, Coat_Roughness=0.02, Coat_IOR=1.7,
          Roughness=a.between(a.noise(1.8, 12, 0.75), 0.45, 0.78, 0.06, 0.34), Specular_IOR_Level=0.7)
    return a.look


def light(name, colour, strength=7.0):
    a = Look(name)
    a.set(Base_Color=colour, Emission_Color=colour, Emission_Strength=strength, Roughness=0.2)
    return a.look


def stencil(out, code, words):
    """Markings for on its sides, white on black: a number, some words, stripes."""
    font = subprocess.run(["fc-match", "-f", "%{file}", "sans:bold:condensed"], capture_output=True, text=True).stdout
    subprocess.run(["magick", "-size", "1024x1024", "xc:black", "-fill", "white", "-font", font,
                    "-pointsize", "150", "-annotate", "+500+800", code, "-pointsize", "38", "-annotate", "+504+850", words[0], "-annotate", "+504+894", words[1],
                    "-draw", "rectangle 500,915 900,925", "-draw", "polygon 180,250 240,250 210,300", "-pointsize", "30", "-annotate", "+250+290", words[2], str(out)], check=True)
    return out


# ---------------------------------------------------------------- looking at it

def studio(samples=96):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    chosen = bpy.context.preferences.addons["cycles"].preferences
    chosen.compute_device_type = "OPTIX"
    chosen.get_devices()
    for device in chosen.devices:
        device.use = device.type == "OPTIX"
    scene.cycles.device, scene.cycles.samples, scene.cycles.use_denoising = "GPU", samples, True
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    world = bpy.data.worlds.new("Outside")
    world.use_nodes = True
    nodes, links = world.node_tree.nodes, world.node_tree.links
    sky = nodes.new("ShaderNodeTexEnvironment")
    sky.image = bpy.data.images.load(str(TEXTURES / "abandoned_tank_farm_03.hdr"))
    seen, plain, which, way = nodes.new("ShaderNodeBackground"), nodes.new("ShaderNodeBackground"), nodes.new("ShaderNodeMixShader"), nodes.new("ShaderNodeLightPath")
    links.new(sky.outputs[0], seen.inputs[0])
    seen.inputs[1].default_value = 0.55
    plain.inputs[0].default_value, plain.inputs[1].default_value = (0.045, 0.048, 0.054, 1), 1.0
    links.new(way.outputs["Is Camera Ray"], which.inputs[0])
    links.new(seen.outputs[0], which.inputs[1])
    links.new(plain.outputs[0], which.inputs[2])
    links.new(which.outputs[0], nodes["World Output"].inputs[0])
    scene.world = world
    for at, power, size, colour in (((45, -50, 50), 60000, 22, (1, 0.93, 0.84)), ((-60, -30, 8), 14000, 40, (0.72, 0.85, 1)), ((-28, 58, 40), 60000, 20, (0.92, 0.96, 1))):
        lamp = bpy.data.lights.new("Lamp", "AREA")
        lamp.energy, lamp.size, lamp.color = power, size, colour
        thing = bpy.data.objects.new("Lamp", lamp)
        thing.location = at
        thing.rotation_euler = (-Vector(at)).to_track_quat("-Z", "Y").to_euler()
        scene.collection.objects.link(thing)
    lens = bpy.data.cameras.new("Camera")
    lens.lens, lens.clip_end = 95, 1000
    camera = bpy.data.objects.new("Camera", lens)
    scene.collection.objects.link(camera)
    scene.camera = camera


def shoot(out, turn, tip, wide=560, high=600, middle=(0, 0.8, 0.6), far=82.0):
    scene, middle = bpy.context.scene, Vector(middle)
    a, b = math.radians(turn - 90), math.radians(tip)
    at = middle + Vector((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b))) * far
    scene.camera.location = at
    scene.camera.rotation_euler = (middle - at).to_track_quat("-Z", "Y").to_euler()
    scene.render.resolution_x, scene.render.resolution_y = wide, high
    scene.render.filepath = str(out)
    bpy.ops.render.render(write_still=True)
