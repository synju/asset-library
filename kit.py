"""The tools every model in the library is made with: materials, shapes and the list
of models.

Units are metres, z up. A model's front faces -y. Its origin is where it attaches:
the middle of its base for floor and bench items, the wall behind it for wall items,
the ceiling above it for ceiling items.
"""

import json
import math
import random
import os
import subprocess
from pathlib import Path

import bmesh
import bpy
from mathutils import Euler, Matrix, Quaternion, Vector

HERE = Path(__file__).resolve().parent
TEXTURES = HERE / "textures"
ART = HERE / "art"

MODELS = {}          # name -> (where it goes, [(function, how many shapes it draws), ...])


def model(name, shapes=3, goes="floor"):
    """Marks a function that draws a model. Using it again on another function with the
    same name adds that function's shapes after the ones already there."""
    def keep(function):
        MODELS.setdefault(name, (goes, []))[1].append((function, shapes))
        return function
    return keep


def count(name):
    return sum(shapes for _, shapes in MODELS[name][1])


def build(name, variant, look=0, size=0, **sizes):
    """One object. look 0 is as designed; any other number gives it other textures.
    size 0 is as designed; any other number changes its proportions a little."""
    goes, functions = MODELS[name]
    made = Model(f"{name} {variant + 1}", random.Random(f"{name}{variant}"))
    left = variant
    for function, shapes in functions:
        if left < shapes:
            break
        left -= shapes
    function(made, left, **sizes)
    thing = made.finish()
    thing["model"], thing["variant"], thing["goes"] = name, variant, goes
    if size:
        rng = random.Random(f"size {name}{size}")
        whole = rng.uniform(0.88, 1.13)
        thing.data.transform(Matrix.Diagonal([whole * rng.uniform(0.94, 1.06) for _ in range(3)] + [1]))
    if look:
        import looks
        looks.dress(thing, look)
    return thing


# ---------------------------------------------------------------- materials

_made = {}


def _new(name):
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    tree = material.node_tree
    return material, tree, tree.nodes["Principled BSDF"]


def _node(tree, kind, inputs=None, **settings):
    node = tree.nodes.new(kind)
    for key, value in settings.items():
        setattr(node, key, value)
    for key, value in (inputs or {}).items():
        node.inputs[key].default_value = value
    return node


def _image(path, colour=True):
    image = bpy.data.images.load(str(path), check_existing=True)
    if not colour:
        image.colorspace_settings.name = "Non-Color"
    return image


def cached(function):
    def look_up(*args, **settings):
        key = (function.__name__, args, tuple(sorted(settings.items())))
        if key not in _made:
            # grime and age: how dirty and how old, see dress() in looks.py; only the live view draws them.
            _made[key] = function(*args, **{k: v for k, v in settings.items() if k not in ("grime", "age")})
            # What it was made from, so that looks.py can swap it for something alike.
            _made[key]["recipe"] = json.dumps([function.__name__, args, settings])
        return _made[key]
    return look_up


@cached
def scan(texture, size=1.0, tint=None, saturation=1.0, value=1.0, bump=1.0,
         metal=0.0, rough=0.0, turn=False, family=""):
    """A scanned texture. size: metres one copy covers. turn: the grain runs up the
    picture and has to be laid along the length of the piece."""
    material, tree, shader = _new(texture)
    link = tree.links.new
    where = _node(tree, "ShaderNodeTexCoord")
    scale = _node(tree, "ShaderNodeMapping")
    scale.inputs["Scale"].default_value = (1 / size, 1 / size, 1)
    if turn:
        scale.inputs["Rotation"].default_value = (0, 0, math.pi / 2)
    link(where.outputs["UV"], scale.inputs["Vector"])

    def picture(kind, colour):
        node = _node(tree, "ShaderNodeTexImage")
        node.image = _image(TEXTURES / f"{texture}_{kind}.jpg", colour)
        link(scale.outputs["Vector"], node.inputs["Vector"])
        return node.outputs["Color"]

    colour = picture("diff", True)
    if saturation != 1 or value != 1:
        change = _node(tree, "ShaderNodeHueSaturation",
                       {"Saturation": saturation, "Value": value})
        link(colour, change.inputs["Color"])
        colour = change.outputs["Color"]
    if tint:
        mix = _node(tree, "ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
        mix.inputs["Factor"].default_value = 1
        mix.inputs["B"].default_value = (*tint, 1)
        link(colour, mix.inputs["A"])
        colour = mix.outputs["Result"]
    link(colour, shader.inputs["Base Color"])
    if rough:
        shader.inputs["Roughness"].default_value = rough
    else:
        link(picture("rough", False), shader.inputs["Roughness"])
    normal = _node(tree, "ShaderNodeNormalMap", {"Strength": bump})
    link(picture("nor", False), normal.inputs["Color"])
    link(normal.outputs["Normal"], shader.inputs["Normal"])
    shader.inputs["Metallic"].default_value = metal
    return material


@cached
def plain(name, colour, rough=0.5, metal=0.0, bump=0.0, grain=300.0, glow=0.0, coat=0.0):
    """One colour, with slightly uneven shine so it does not look computer made."""
    material, tree, shader = _new(name)
    link = tree.links.new
    shader.inputs["Base Color"].default_value = (*colour, 1)
    shader.inputs["Metallic"].default_value = metal
    shader.inputs["Coat Weight"].default_value = coat
    where = _node(tree, "ShaderNodeTexCoord")
    noise = _node(tree, "ShaderNodeTexNoise", {"Scale": 9.0, "Detail": 6.0})
    link(where.outputs["Object"], noise.inputs["Vector"])
    spread = _node(tree, "ShaderNodeMapRange",
                   {"To Min": max(rough - 0.13, 0.02), "To Max": min(rough + 0.13, 1.0)})
    link(noise.outputs["Fac"], spread.inputs["Value"])
    link(spread.outputs["Result"], shader.inputs["Roughness"])
    if bump:
        fine = _node(tree, "ShaderNodeTexNoise", {"Scale": grain, "Detail": 3.0})
        link(where.outputs["Object"], fine.inputs["Vector"])
        lift = _node(tree, "ShaderNodeBump", {"Strength": bump, "Distance": 0.001})
        link(fine.outputs["Fac"], lift.inputs["Height"])
        link(lift.outputs["Normal"], shader.inputs["Normal"])
    if glow:
        shader.inputs["Emission Color"].default_value = (*colour, 1)
        shader.inputs["Emission Strength"].default_value = glow
    return material


@cached
def paint(name, colour, rough=0.42, wear=0.5, under=(0.17, 0.14, 0.12), under_metal=0.7):
    """Painted metal or wood: chipped along its edges, scuffed and dusty in places."""
    material, tree, shader = _new(name)
    link = tree.links.new
    where = _node(tree, "ShaderNodeTexCoord")
    noise = _node(tree, "ShaderNodeTexNoise", {"Scale": 26.0, "Detail": 9.0, "Roughness": 0.7})
    large = _node(tree, "ShaderNodeTexNoise", {"Scale": 3.0, "Detail": 5.0})
    for one in (noise, large):
        link(where.outputs["Object"], one.inputs["Vector"])
    # How far the surface turns within a few millimetres: high only along edges.
    rounded = _node(tree, "ShaderNodeBevel", {"Radius": 0.007}, samples=4)
    shape = _node(tree, "ShaderNodeNewGeometry")
    facing = _node(tree, "ShaderNodeVectorMath", operation="DOT_PRODUCT")
    link(rounded.outputs["Normal"], facing.inputs[0])
    link(shape.outputs["Normal"], facing.inputs[1])
    edge = _node(tree, "ShaderNodeMapRange",
                 {"From Min": 0.995, "From Max": 0.80, "To Min": 0.0, "To Max": 0.42})
    link(facing.outputs["Value"], edge.inputs["Value"])
    total = _node(tree, "ShaderNodeMath", operation="ADD")
    link(edge.outputs["Result"], total.inputs[0])
    link(noise.outputs["Fac"], total.inputs[1])
    chipped = _node(tree, "ShaderNodeMapRange",
                    {"From Min": 0.88 - 0.26 * wear, "From Max": 0.92 - 0.26 * wear})
    link(total.outputs["Value"], chipped.inputs["Value"])
    chip = chipped.outputs["Result"]

    shade = _node(tree, "ShaderNodeMix", data_type="RGBA")
    shade.inputs["A"].default_value = (*(c * 0.72 for c in colour), 1)
    shade.inputs["B"].default_value = (*(min(c * 1.12 + 0.01, 1) for c in colour), 1)
    link(large.outputs["Fac"], shade.inputs["Factor"])
    mix = _node(tree, "ShaderNodeMix", data_type="RGBA")
    link(chip, mix.inputs["Factor"])
    link(shade.outputs["Result"], mix.inputs["A"])
    mix.inputs["B"].default_value = (*under, 1)
    link(mix.outputs["Result"], shader.inputs["Base Color"])
    metal = _node(tree, "ShaderNodeMath", operation="MULTIPLY")
    link(chip, metal.inputs[0])
    metal.inputs[1].default_value = under_metal
    link(metal.outputs["Value"], shader.inputs["Metallic"])
    shine = _node(tree, "ShaderNodeMapRange",
                  {"From Min": 0.3, "From Max": 0.7, "To Min": rough - 0.1, "To Max": rough + 0.2})
    link(large.outputs["Fac"], shine.inputs["Value"])
    link(shine.outputs["Result"], shader.inputs["Roughness"])
    dent = _node(tree, "ShaderNodeBump", {"Strength": 0.4, "Distance": 0.0006}, invert=True)
    link(chip, dent.inputs["Height"])
    link(dent.outputs["Normal"], shader.inputs["Normal"])
    return material


@cached
def glass(name="glass", tint=(1, 1, 1), rough=0.0, dirt=0.0):
    """Lets light and shadow rays straight through, so rooms are lit through it."""
    material, tree, shader = _new(name)
    link = tree.links.new
    shader.inputs["Base Color"].default_value = (*tint, 1)
    shader.inputs["Transmission Weight"].default_value = 1
    shader.inputs["Roughness"].default_value = rough
    shader.inputs["IOR"].default_value = 1.45
    clear = _node(tree, "ShaderNodeBsdfTransparent")
    clear.inputs["Color"].default_value = (*(0.92 * c for c in tint), 1)
    path = _node(tree, "ShaderNodeLightPath")
    either = _node(tree, "ShaderNodeMath", operation="MAXIMUM")
    link(path.outputs["Is Shadow Ray"], either.inputs[0])
    link(path.outputs["Is Diffuse Ray"], either.inputs[1])
    mix = _node(tree, "ShaderNodeMixShader")
    link(either.outputs["Value"], mix.inputs[0])
    out = tree.nodes["Material Output"]
    front = shader.outputs["BSDF"]
    if dirt:
        film = _node(tree, "ShaderNodeBsdfDiffuse")
        film.inputs["Color"].default_value = (0.55, 0.52, 0.46, 1)
        noise = _node(tree, "ShaderNodeTexNoise", {"Scale": 5.0, "Detail": 8.0})
        where = _node(tree, "ShaderNodeTexCoord")
        link(where.outputs["Object"], noise.inputs["Vector"])
        amount = _node(tree, "ShaderNodeMapRange",
                       {"From Min": 0.45, "From Max": 0.8, "To Max": dirt})
        link(noise.outputs["Fac"], amount.inputs["Value"])
        dirty = _node(tree, "ShaderNodeMixShader")
        link(amount.outputs["Result"], dirty.inputs[0])
        link(front, dirty.inputs[1])
        link(film.outputs["BSDF"], dirty.inputs[2])
        front = dirty.outputs["Shader"]
    link(front, mix.inputs[1])
    link(clear.outputs["BSDF"], mix.inputs[2])
    link(mix.outputs["Shader"], out.inputs["Surface"])
    return material


@cached
def art(name, svg, width=512, rough=0.6, glow=0.0, coat=0.0):
    """A drawn picture (label, dial, print) that fills the face it is put on."""
    ART.mkdir(exist_ok=True)
    target = ART / f"{name}.png"
    drawn = ART / f"{name}.{os.getpid()}.tmp"     # so two Blenders can draw it at once
    subprocess.run(["rsvg-convert", "-w", str(width), "-o", str(drawn)], input=svg.encode(), check=True)
    drawn.replace(target)
    material, tree, shader = _new(name)
    node = _node(tree, "ShaderNodeTexImage")
    node.image = _image(target)
    node.image.reload()
    tree.links.new(node.outputs["Color"], shader.inputs["Base Color"])
    shader.inputs["Roughness"].default_value = rough
    shader.inputs["Coat Weight"].default_value = coat
    if glow:
        tree.links.new(node.outputs["Color"], shader.inputs["Emission Color"])
        shader.inputs["Emission Strength"].default_value = glow
    return material


@cached
def cardboard(shade=1.0):
    material, tree, shader = _new("cardboard")
    link = tree.links.new
    where = _node(tree, "ShaderNodeTexCoord")
    noise = _node(tree, "ShaderNodeTexNoise", {"Scale": 7.0, "Detail": 10.0, "Roughness": 0.65})
    link(where.outputs["Object"], noise.inputs["Vector"])
    ramp = _node(tree, "ShaderNodeMix", data_type="RGBA")
    ramp.inputs["A"].default_value = (0.25 * shade, 0.145 * shade, 0.07 * shade, 1)
    ramp.inputs["B"].default_value = (0.47 * shade, 0.31 * shade, 0.17 * shade, 1)
    link(noise.outputs["Fac"], ramp.inputs["Factor"])
    link(ramp.outputs["Result"], shader.inputs["Base Color"])
    shader.inputs["Roughness"].default_value = 0.85
    ribs = _node(tree, "ShaderNodeTexWave", {"Scale": 45.0, "Distortion": 0.4})
    link(where.outputs["UV"], ribs.inputs["Vector"])
    lift = _node(tree, "ShaderNodeBump", {"Strength": 0.12, "Distance": 0.0008})
    link(ribs.outputs["Fac"], lift.inputs["Height"])
    link(lift.outputs["Normal"], shader.inputs["Normal"])
    return material


# Shared by many models.
@cached
def leaf(name, colour, other, rough=0.5, through=0.45):
    """A leaf or petal. Each has a shade of its own between the two colours: see grow.py. through: how much light comes through it."""
    material, tree, shader = _new(name)
    link, where = tree.links.new, _node(tree, "ShaderNodeTexCoord")
    split, own, noise_ = _node(tree, "ShaderNodeSeparateXYZ"), _node(tree, "ShaderNodeMath", operation="FLOOR"), _node(tree, "ShaderNodeTexWhiteNoise", noise_dimensions="1D")
    link(where.outputs["UV"], split.inputs["Vector"])
    link(split.outputs["X"], own.inputs[0])
    link(own.outputs["Value"], noise_.inputs["W"])
    mix = _node(tree, "ShaderNodeMix", data_type="RGBA")
    mix.inputs["A"].default_value, mix.inputs["B"].default_value = (*colour, 1), (*other, 1)
    link(noise_.outputs["Value"], mix.inputs["Factor"])
    link(mix.outputs["Result"], shader.inputs["Base Color"])
    shader.inputs["Roughness"].default_value = rough
    behind, both = _node(tree, "ShaderNodeBsdfTranslucent"), _node(tree, "ShaderNodeMixShader", {"Fac": through * 0.6})
    link(mix.outputs["Result"], behind.inputs["Color"])
    link(shader.outputs["BSDF"], both.inputs[1])
    link(behind.outputs["BSDF"], both.inputs[2])
    link(both.outputs["Shader"], tree.nodes["Material Output"].inputs["Surface"])
    return material


def steel(): return plain("steel", (0.56, 0.57, 0.58), 0.30, 1.0)
def dark_steel(): return plain("dark steel", (0.16, 0.16, 0.17), 0.42, 1.0)
def black_plastic(): return plain("black plastic", (0.018, 0.018, 0.02), 0.45, bump=0.12)
def white_plastic(): return plain("white plastic", (0.74, 0.73, 0.69), 0.38)
def rubber(): return plain("rubber", (0.02, 0.02, 0.021), 0.78, bump=0.2)
def pine(): return scan("plywood", 0.7, value=1.35)
def oak(): return scan("wood_table_worn", 0.9, value=1.5)
def old_wood(): return scan("rough_wood", 0.8, turn=True)


# ------------------------------------------------------------------ shapes

class Model:
    """Collects shapes into one mesh."""

    def __init__(self, name, rng):
        self.name, self.rng = name, rng
        self.whole = bmesh.new()
        self.uv = self.whole.loops.layers.uv.new("UVMap")
        self.materials = []
        self.place = Matrix.Identity(4)          # where the next shapes go, all together
        self.grates, self.soft = [], []          # soft: materials without hard edges

    def _add(self, part, material, move, mapped=False, smooth=True, flow=False, along=None):
        """mapped: the shape already has its picture coordinates. flow: neighbouring
        pieces share one continuous texture. along: axis the grain follows."""
        if material not in self.materials:
            self.materials.append(material)
        index = self.materials.index(material)
        layer = part.loops.layers.uv.verify()
        part.normal_update()
        if not mapped:
            low = Vector([min(v.co[i] for v in part.verts) for i in range(3)])
            high = Vector([max(v.co[i] for v in part.verts) for i in range(3)])
            if along is None:
                along = max(range(3), key=lambda i: (high - low)[i])
            shift = (move.translation if flow
                     else Vector([self.rng.uniform(0, 3) for _ in range(3)]))
            for face in part.faces:
                axis = max(range(3), key=lambda i: abs(face.normal[i]))
                sides = [i for i in range(3) if i != axis]
                if along == sides[1] and not flow:
                    sides.reverse()
                for loop in face.loops:
                    spot = loop.vert.co + shift
                    loop[layer].uv = (spot[sides[0]], spot[sides[1]])
        for face in part.faces:
            face.material_index = index
            face.smooth = smooth
        part.transform(self.place @ move)
        mesh = bpy.data.meshes.new("part")
        part.to_mesh(mesh)
        part.free()
        mesh.uv_layers[0].name = "UVMap"          # the same one for all parts, grown ones too
        self.whole.from_mesh(mesh)
        bpy.data.meshes.remove(mesh)

    @staticmethod
    def _move(x, y, z, turn):
        angle = Euler([math.radians(a) for a in turn]).to_matrix().to_4x4()
        return Matrix.Translation((x, y, z)) @ angle

    def box(self, size, at, material, bevel=0.002, turn=(0, 0, 0), flow=False, along=None):
        """at: middle of the base. Turned about its own middle."""
        part = bmesh.new()
        bmesh.ops.create_cube(part, size=1, matrix=Matrix.Diagonal((*size, 1)))
        bevel = min(bevel, min(size) * 0.45)
        if bevel > 0:
            bmesh.ops.bevel(part, geom=list(part.edges), offset=bevel, segments=2, profile=0.5,
                            affect="EDGES", clamp_overlap=True)
        x, y, z = at
        self._add(part, material, self._move(x, y, z + size[2] / 2, turn), flow=flow, along=along)

    def wedge(self, size, at, material, down=False):
        """Half a box, cut from corner to corner: it rises to the right, or to the left. at: as for a box."""
        w, d, h = (n / 2 for n in size)
        ends = ((-w, -h), (w, -h), (-w, h) if down else (w, h))
        part = bmesh.new()
        front, back = ([part.verts.new((x, y, z)) for x, z in ends] for y in (-d, d))
        part.faces.new(front)
        part.faces.new(back[::-1])
        for n in range(3):
            part.faces.new((front[n], back[n], back[(n + 1) % 3], front[(n + 1) % 3]))
        bmesh.ops.recalc_face_normals(part, faces=part.faces)
        x, y, z = at
        self._add(part, material, self._move(x, y, z + h, (0, 0, 0)), flow=True)

    def lathe(self, profile, at, material, sides=40, turn=(0, 0, 0), wrap=False, caps=True):
        """profile: (radius, height) from bottom to top, spun around the upright axis.
        One that starts in the middle and ends on a level stretch outwards is a sheet seen from
        above, such as a lid or the coffee in a mug: a cap would lie in the same place."""
        (r0, z0), (r1, z1) = profile[-2:]
        sheet = caps and profile[0][0] < 1e-6 and r1 > r0 and abs(z1 - z0) < 1e-6
        if sheet and len(profile) == 2:           # the rim may be inside the wall of a cup: keep that dark at the edge
            profile = [(0, z0), (r1 * 0.5, z0), (r1 * 0.85, z0), (r1 * 0.94, z0), (r1, z0)]
        part = bmesh.new()
        layer = part.loops.layers.uv.verify()
        rings = []
        for radius, height in profile:
            if radius < 1e-6:
                rings.append([part.verts.new((0, 0, height))])
            else:
                rings.append([part.verts.new((radius * math.cos(2 * math.pi * k / sides),
                                              radius * math.sin(2 * math.pi * k / sides), height))
                              for k in range(sides)])
        run = [0.0]
        for (r0, z0), (r1, z1) in zip(profile, profile[1:]):
            run.append(run[-1] + math.hypot(r1 - r0, z1 - z0))
        round_ = 1.0 if wrap else 2 * math.pi * max(r for r, _ in profile)
        full = run[-1] if wrap else 1.0
        for i, (low, high) in enumerate(zip(rings, rings[1:])):
            for k in range(sides):
                n = (k + 1) % sides
                u0, u1 = k / sides * round_, (k + 1) / sides * round_
                v0, v1 = run[i] / full, run[i + 1] / full
                if len(low) == 1 and len(high) == 1:
                    continue
                if len(low) == 1:
                    corners, uvs = (low[0], high[n], high[k]), ((u0, v0), (u1, v1), (u0, v1))
                elif len(high) == 1:
                    corners, uvs = (low[k], low[n], high[0]), ((u0, v0), (u1, v0), (u0, v1))
                else:
                    corners = (low[k], low[n], high[n], high[k])
                    uvs = ((u0, v0), (u1, v0), (u1, v1), (u0, v1))
                if sheet:
                    corners, uvs = corners[::-1], uvs[::-1]
                face = part.faces.new(corners)
                for loop, uv in zip(face.loops, uvs):
                    loop[layer].uv = uv
        if caps and not sheet:
            for ring, flip in ((rings[0], True), (rings[-1], False)):
                if len(ring) > 1:
                    face = part.faces.new(list(reversed(ring)) if flip else ring)
                    for loop in face.loops:
                        loop[layer].uv = loop.vert.co.xy
        self._add(part, material, self._move(*at, turn), mapped=True)

    def rod(self, radius, length, at, material, axis="z", top=None, bevel=0.0015, sides=32,
            turn=None):
        """A cylinder. Upright: at is the middle of its base. Lying: at is its centre."""
        top = radius if top is None else top
        b = min(bevel, radius * 0.4, top * 0.4, length * 0.4)
        profile = [(radius - b, 0), (radius, b), (top, length - b), (top - b, length)]
        if axis != "z" or turn:
            profile = [(r, z - length / 2) for r, z in profile]
        spin = turn or {"z": (0, 0, 0), "x": (0, 90, 0), "y": (90, 0, 0)}[axis]
        self.lathe(profile, at, material, sides, spin)

    def tube(self, points, radius, material, sides=12, bends=8, smooth=True):
        """A cable, pipe or bent bar through the points."""
        points = [Vector(p) for p in points]
        line = []
        if smooth and len(points) > 2:
            padded = [2 * points[0] - points[1], *points, 2 * points[-1] - points[-2]]
            for a, b, c, d in zip(padded, padded[1:], padded[2:], padded[3:]):
                for k in range(bends):
                    t = k / bends
                    line.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2
                                       + (3 * b - a - 3 * c + d) * t ** 3))
            line.append(points[-1])
        else:
            line = points
        part = bmesh.new()
        layer = part.loops.layers.uv.verify()
        ahead = (line[1] - line[0]).normalized()
        side = ahead.orthogonal().normalized()
        rings, run = [], 0.0
        runs = []
        for i, spot in enumerate(line):
            before = line[max(i - 1, 0)]
            after = line[min(i + 1, len(line) - 1)]
            now = (after - before).normalized()
            side = (ahead.rotation_difference(now) @ side).normalized()
            ahead = now
            up = now.cross(side)
            run += (spot - before).length
            runs.append(run)
            rings.append([part.verts.new(spot + radius * (math.cos(a) * side + math.sin(a) * up))
                          for a in (2 * math.pi * k / sides for k in range(sides))])
        for i, (low, high) in enumerate(zip(rings, rings[1:])):
            for k in range(sides):
                n = (k + 1) % sides
                face = part.faces.new((low[k], low[n], high[n], high[k]))
                across = 2 * math.pi * radius / sides
                for loop, uv in zip(face.loops, ((runs[i], k * across), (runs[i], (k + 1) * across),
                                                 (runs[i + 1], (k + 1) * across),
                                                 (runs[i + 1], k * across))):
                    loop[layer].uv = uv
        part.faces.new(list(reversed(rings[0])))
        part.faces.new(rings[-1])
        self._add(part, material, Matrix.Identity(4), mapped=True)

    def card(self, width, height, at, material, turn=(90, 0, 0)):
        """A flat picture facing -y unless turned; at is its middle."""
        part = bmesh.new()
        layer = part.loops.layers.uv.verify()
        corners = [(-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)]
        face = part.faces.new([part.verts.new((x * width, y * height, 0)) for x, y in corners])
        for loop, (x, y) in zip(face.loops, corners):
            loop[layer].uv = (x + 0.5, y + 0.5)
        self._add(part, material, self._move(*at, turn), mapped=True)

    def label(self, radius, width, height, at, material, sides=16):
        """A picture stuck around the front of something round; at is its middle."""
        part = bmesh.new()
        layer = part.loops.layers.uv.verify()
        rows = []
        for k in range(sides + 1):
            a = (k / sides - 0.5) * width / radius
            rows.append([part.verts.new((radius * math.sin(a), -radius * math.cos(a), s * height / 2)) for s in (-1, 1)])
        for k in range(sides):
            face = part.faces.new((rows[k][0], rows[k + 1][0], rows[k + 1][1], rows[k][1]))
            for loop, uv in zip(face.loops, ((k, 0), (k + 1, 0), (k + 1, 1), (k, 1))):
                loop[layer].uv = (uv[0] / sides, uv[1])
        self._add(part, material, Matrix.Translation(at), mapped=True)

    def pile(self, name, draw):
        """Loose pieces lying as settle.py left them. draw(kind, number) draws one, its
        middle at the origin and its length upright."""
        outer = self.place
        for n, (kind, x, y, z, *turn) in enumerate(json.loads((HERE / "piles" / f"{name}.json").read_text())):
            self.place = outer @ Matrix.Translation((x, y, z)) @ Quaternion(turn).to_matrix().to_4x4()
            draw(kind, n)
        self.place = outer

    detail = True                                 # pack.py turns it off for the simple shapes

    def draped(self, name, material, few=900):
        """A bag as bags.py left it. few: about how many triangles the simple one has."""
        import numpy as np
        kept = np.load(HERE / "bags" / f"{name}.npz")
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(kept["place"].tolist(), [], [f[:3] if f[2] == f[3] else f for f in kept["faces"].tolist()])
        part = bmesh.new()
        if self.detail:
            part.from_mesh(mesh)
        else:
            thing = bpy.data.objects.new(name, mesh)
            bpy.context.scene.collection.objects.link(thing)
            fewer = thing.modifiers.new("fewer", "DECIMATE")
            fewer.ratio = few / sum(len(f.vertices) - 2 for f in mesh.polygons)
            part.from_object(thing, bpy.context.evaluated_depsgraph_get())
            bpy.data.objects.remove(thing)
        bpy.data.meshes.remove(mesh)
        for _ in range(12 if self.detail else 0): # crumples too fine for its points are spikes: those only
            sharp = []
            for v in part.verts:
                around = [e.other_vert(v).co for e in v.link_edges]
                if (sum(around, Vector()) / len(around) - v.co).length > 0.22 * sum((c - v.co).length for c in around) / len(around):
                    sharp.append(v)
            bmesh.ops.smooth_vert(part, verts=sharp, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
        bmesh.ops.translate(part, verts=part.verts, vec=(0, 0, -min(v.co.z for v in part.verts)))      # on the ground
        self.soft.append(material)
        self._add(part, material, Matrix.Identity(4))

    def disc(self, radius, at, material, sides=64):
        """A round picture facing -y."""
        part = bmesh.new()
        layer = part.loops.layers.uv.verify()
        spots = [(math.cos(2 * math.pi * n / sides), math.sin(2 * math.pi * n / sides)) for n in range(sides)]
        face = part.faces.new([part.verts.new((x * radius, y * radius, 0)) for x, y in spots])
        for loop, (x, y) in zip(face.loops, spots):
            loop[layer].uv = (x / 2 + 0.5, y / 2 + 0.5)
        self._add(part, material, self._move(*at, (90, 0, 0)), mapped=True)

    def bellows(self, points, radius, ridge, material, sides=32):
        """A ribbed hose: every other point is a ridge."""
        part = bmesh.new()
        rings = []
        for n, (x, y, z) in enumerate(points):
            r = radius + (ridge if n % 2 else 0)
            rings.append([part.verts.new((x, y + r * math.cos(2 * math.pi * s / sides), z + r * math.sin(2 * math.pi * s / sides)))
                          for s in range(sides)])
        for low, high in zip(rings, rings[1:]):
            for s in range(sides):
                n = (s + 1) % sides
                part.faces.new((low[s], low[n], high[n], high[s]))
        self._add(part, material, Matrix.Identity(4))

    def shape(self, outline, thick, at, material, turn=(0, 0, 0), bevel=0.001):
        """A flat cut-out: outline points in x and y, given thickness."""
        part = bmesh.new()
        base = part.faces.new([part.verts.new((x, y, -thick / 2)) for x, y in outline])
        base.normal_update()
        if base.normal.z > 0:
            base.normal_flip()
        grown = bmesh.ops.extrude_face_region(part, geom=[base])
        bmesh.ops.translate(part, vec=(0, 0, thick),
                            verts=[v for v in grown["geom"] if isinstance(v, bmesh.types.BMVert)])
        bmesh.ops.recalc_face_normals(part, faces=part.faces)
        if bevel:
            rims = [e for e in part.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-7]
            bmesh.ops.bevel(part, geom=rims, offset=min(bevel, thick * 0.4), segments=2,
                            profile=0.5, affect="EDGES", clamp_overlap=True)
        self._add(part, material, self._move(*at, turn))

    def panel(self, width, height, thick, material, holes=(), at=(0, 0, 0)):
        """An upright wall. holes: (left, bottom, width, height), left from its middle."""
        x0, y0, z0 = at
        xs = sorted({-width / 2, width / 2, *(h[0] for h in holes), *(h[0] + h[2] for h in holes)})
        for left, right in zip(xs, xs[1:]):
            middle = (left + right) / 2
            blocked = sorted((h[1], h[1] + h[3]) for h in holes if h[0] < middle < h[0] + h[2])
            floor = 0.0
            for low, high in [*blocked, (height, height)]:
                if low - floor > 1e-6:
                    self.box((right - left, thick, low - floor), (x0 + middle, y0, z0 + floor),
                             material, bevel=0, flow=True)
                floor = high

    def grown(self, plant, at=(0, 0, 0)):
        """A plant of grow.py, all at once."""
        for material, (points, tri, uv, leaves) in plant.made().items():
            if material not in self.materials:
                self.materials.append(material)
            mesh = bpy.data.meshes.new("part")
            mesh.from_pydata((points + at).tolist(), [], tri.tolist())
            mesh.uv_layers.new(name="UVMap").uv.foreach_set("vector", uv[tri.ravel()].astype("f").ravel())
            mesh.polygons.foreach_set("material_index", [self.materials.index(material)] * len(tri))
            mesh.polygons.foreach_set("use_smooth", [True] * len(tri))
            self.whole.from_mesh(mesh)
            bpy.data.meshes.remove(mesh)
            if material not in self.soft:
                self.soft.append(material)

    def skin(self, points, tri, material, uv=None, normal=None):
        """Triangles worked out elsewhere, smooth all over, without hard edges. uv: metres on the picture for each point, worked out if
        not given. normal: which way the surface looks at each point, if that is known better than from its triangles."""
        import numpy as np
        points, tri = np.asarray(points, float), np.asarray(tri, int)
        if not len(tri):
            return
        if uv is None:
            across = np.cross(points[tri[:, 1]] - points[tri[:, 0]], points[tri[:, 2]] - points[tri[:, 0]])
            sides = np.array(((1, 2), (0, 2), (0, 1)))[np.abs(across).argmax(1)]
            uv = np.take_along_axis(points[tri], sides[:, None].repeat(3, 1), 2).reshape(-1, 2)
        else:
            uv = np.asarray(uv)[tri.ravel()]
        move = np.array(self.place)
        if material not in self.materials:
            self.materials.append(material)
        mesh = bpy.data.meshes.new("part")
        mesh.from_pydata((points @ move[:3, :3].T + move[:3, 3]).tolist(), [], tri.tolist())
        mesh.uv_layers.new(name="UVMap").uv.foreach_set("vector", uv.astype("f").ravel())
        mesh.polygons.foreach_set("material_index", [self.materials.index(material)] * len(tri))
        mesh.polygons.foreach_set("use_smooth", [True] * len(tri))
        if normal is None:                        # each one's own, averaged by size
            across = np.cross(points[tri[:, 1]] - points[tri[:, 0]], points[tri[:, 2]] - points[tri[:, 0]])
            normal = np.zeros_like(points)
            for n in range(3):
                np.add.at(normal, tri[:, n], across)
        normal = np.asarray(normal) @ move[:3, :3].T
        normal /= np.linalg.norm(normal, axis=1, keepdims=True) + 1e-12
        mesh.attributes.new("looks", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", normal.astype("f").ravel())
        self.whole.from_mesh(mesh)
        bpy.data.meshes.remove(mesh)
        self.known = True

    known = False                                 # are there parts of skin() in it?

    def grate(self, low, high, z, gap):
        """Says that the wires drawn between two corners (x, y) are a shelf: their tops at
        this height, this far apart. Things wide enough to lie across them can stand there."""
        self.grates.append([z, (high[0] - low[0]) * (high[1] - low[1]), gap, *low, *high])

    def rest(self):
        """Tips what has been drawn until it lies on the ground the way it would really
        come to rest: touching on both sides of its balance point."""
        self.whole.normal_update()
        for _ in range(4):
            for axis in (0, 1):
                weight = sum(f.calc_area() for f in self.whole.faces)
                balance = sum(f.calc_area() * f.calc_center_median()[axis] for f in self.whole.faces) / weight
                under = []
                for spot in sorted((v.co[axis], v.co.z) for v in self.whole.verts):
                    while len(under) > 1 and ((under[-1][0] - under[-2][0]) * (spot[1] - under[-2][1])
                                              <= (under[-1][1] - under[-2][1]) * (spot[0] - under[-2][0])):
                        under.pop()
                    under.append(spot)
                for (a, low), (b, high) in zip(under, under[1:]):
                    if a <= balance <= b and b > a:
                        slope = math.atan2(high - low, b - a)
                        self.whole.transform(Matrix.Rotation(slope if axis == 0 else -slope, 4, "XY"[1 - axis]))
                        break
            lowest = min(v.co.z for v in self.whole.verts)
            self.whole.transform(Matrix.Translation((0, 0, -lowest)))

    def lay(self, draw, yaw=74.0):
        """Draws something that hangs (its back to the wall) and lays it down on its back."""
        self.place = Matrix.Rotation(math.radians(-90), 4, "X")
        draw(self)
        self.place = Matrix.Identity(4)
        self.rest()
        self.whole.transform(Matrix.Rotation(math.radians(yaw), 4, "Z"))

    def finish(self):
        mesh = bpy.data.meshes.new(self.name)
        self.whole.to_mesh(mesh)
        self.whole.free()
        for material in self.materials:
            mesh.materials.append(material)
        mesh.set_sharp_from_angle(angle=math.radians(38))
        soft = {n for n, material in enumerate(self.materials) if material in self.soft}
        if soft and "sharp_edge" in mesh.attributes:
            edges = {e for face in mesh.polygons if face.material_index in soft for e in face.edge_keys}
            for edge in mesh.edges:
                if edge.key in edges:
                    edge.use_edge_sharp = False
        if self.known:
            import numpy as np
            normal, vertex, known = np.empty(len(mesh.loops) * 3, "f"), np.empty(len(mesh.loops), int), np.empty(len(mesh.vertices) * 3, "f")
            mesh.corner_normals.foreach_get("vector", normal)
            mesh.loops.foreach_get("vertex_index", vertex)
            mesh.attributes["looks"].data.foreach_get("vector", known)
            normal, known = normal.reshape(-1, 3), known.reshape(-1, 3)[vertex]
            mesh.normals_split_custom_set(np.where((np.abs(known).sum(1) > 0.1)[:, None], known, normal).tolist())
        thing = bpy.data.objects.new(self.name, mesh)
        if self.grates:
            thing["grates"] = json.dumps(self.grates)
        return thing
