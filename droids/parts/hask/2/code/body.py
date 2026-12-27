"""Whole droids: hard pieces on joints. Nothing bends or stretches: every piece turns with one bone.

Built from the parts of ../heads (droid_parts.py), in centimetres, standing on 0: x to its left, y backwards,
z up. Pieces of a bone that ends in .L are made for .R too. In Blender it becomes metres.
"""

import math
import subprocess
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.geometry import tessellate_polygon

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "heads"))
import droid_looks as looks  # noqa: E402
from droid_parts import BACK, DOWN, FRONT, LEFT, RIGHT, UP, Droid, block, both, capsule, drum, frame, hollow, inside, join, noise, outside, side_of, sides, trim, unit, wedge  # noqa: E402,F401

AROUND = ((-60, -45, -4), (60, 60, 215))       # cm, all of a droid fits in it


def oval(at, wide, deep, low, high, r=0.6):
    """An upright column that is wider than deep, from low to high."""
    size = np.array((wide - r, deep - r), np.float32)

    def shape(p):
        q = (p[..., :2] - np.array(at, np.float32)) / size
        far = np.linalg.norm(q, axis=-1) + 1e-6
        d = np.stack((far * (far - 1) / (np.linalg.norm(q / size, axis=-1) + 1e-6), np.abs(p[..., 2] - (low + high) / 2) - (high - low) / 2 + r), -1)
        return np.linalg.norm(np.maximum(d, 0), axis=-1) + np.minimum(d.max(-1), 0) - r
    return shape


def soft(outline, reach=0.6, many=4):
    """An outline with its corners rounded off this far from each, the sides between them straight. A third number is a corner's own."""
    out = []
    for k, now in enumerate(outline):
        far = now[2] if len(now) > 2 else reach
        now, before, after = np.array(now[:2], float), np.array(outline[k - 1][:2], float), np.array(outline[(k + 1) % len(outline)][:2], float)
        la, lb = np.linalg.norm(before - now), np.linalg.norm(after - now)
        e = min(far, 0.45 * la, 0.45 * lb)
        if e < 0.02:
            out.append(tuple(now))
            continue
        p, q = now + (before - now) / la * e, now + (after - now) / lb * e
        out += [tuple((1 - t) ** 2 * p + 2 * t * (1 - t) * now + t * t * q) for t in np.linspace(0, 1, many)]
    return out


def form(front, side, top=None, k=0.5, reach=0.6):
    """A shape as one draws it: its outline from the front [(x, z)], from the side [(y, z)] and from above [(x, y)]."""
    parts = [slab(soft(front, reach), -70, 70, 0.0, 1), slab(soft(side, reach), -70, 70, 0.0)] + ([slab(soft(top, reach), -10, 220, 0.0, 2)] if top else [])

    def shape(p):
        d = parts[0](p)
        for one in parts[1:]:
            d = both(d, one(p), k)
        return d
    return shape


def twin(outline):
    """The left half of an outline [(x, z)], from top to bottom, and the same on the right."""
    return list(outline) + [(-p[0], *p[1:]) for p in outline[::-1]]


def slab(outline, a, b, r=0.3, across=0):
    """An outline [(y, z)] from x = a to b. across=1: [(x, z)] from y = a to b; 2: [(x, y)] from z = a to b."""
    corners = np.array(outline, np.float32)
    u, w = ((1, 2), (0, 2), (0, 1))[across]

    def shape(p):
        q = np.stack((p[..., u], p[..., w]), -1)
        near, within = np.full(q.shape[:-1], np.inf, np.float32), np.zeros(q.shape[:-1], bool)
        for one, two in zip(corners, np.roll(corners, -1, 0)):
            way, to = two - one, q - one
            t = np.clip((to @ way) / (way @ way), 0, 1)
            near = np.minimum(near, np.linalg.norm(to - t[..., None] * way, axis=-1))
            over = (one[1] > q[..., 1]) != (two[1] > q[..., 1])
            if way[1]:
                within ^= over & (q[..., 0] < way[0] * (q[..., 1] - one[1]) / way[1] + one[0])
        d = np.stack((np.where(within, -near, near), np.abs(p[..., across] - (a + b) / 2) - abs(b - a) / 2), -1) + r
        return np.linalg.norm(np.maximum(d, 0), axis=-1) + np.minimum(d.max(-1), 0) - r
    return shape


# The one skeleton of every droid, so that a movement made once fits them all: never change it for one droid.
# {name: (what it hangs on, where it turns)}, centimetres. Arms hang straight down, palms inward.
# Like in a real machine every joint turns one way, or has a part of its own for each: the shoulder swings the arm forwards
# and up (about x), the upper arm hangs in a fork and is lifted sideways (about y), the elbow twists (about z) with the
# forearm hinged in it (x), the wrist twists (z) with the hand in it. The thigh swings (x) and tilts (y), the leg below it twists (z).
FINGERS = {"index": -3.0, "middle": -1.0, "ring": 1.0, "little": 3.0}
SKELETON = {
    "root": ("", (0, 0, 0)), "hips": ("root", (0, 1, 104)), "waist": ("hips", (0, 1, 112)), "chest": ("waist", (0, 1, 121)),
    "neck": ("chest", (0, 1.4, 156)), "head": ("neck", (0, 1.8, 167.6)),
    "shoulder.L": ("chest", (11, 1.5, 151)), "upper_arm.L": ("shoulder.L", (19, 1.5, 151)), "elbow.L": ("upper_arm.L", (20, 1.5, 126)), "forearm.L": ("elbow.L", (20, 1.5, 121)),
    "wrist.L": ("forearm.L", (20, 1.3, 103)), "hand.L": ("wrist.L", (20, 1, 97)),
    **{f"{name}1.L": ("hand.L", (20.3, 1 + y, 87.5)) for name, y in FINGERS.items()}, **{f"{name}2.L": (f"{name}1.L", (20.3, 1 + y, 83.3)) for name, y in FINGERS.items()},
    "thumb1.L": ("hand.L", (18.8, -3.0, 93.5)), "thumb2.L": ("thumb1.L", (17.8, -5.4, 90.0)),
    "thigh.L": ("hips", (9.5, 1, 104)), "leg.L": ("thigh.L", (9.5, 1, 95)), "shin.L": ("leg.L", (9.5, 0, 56)), "foot.L": ("shin.L", (9.5, 1, 10)), "toe.L": ("foot.L", (9.5, -9.5, 2.2)),
}


def above(z):
    return side_of(DOWN, -z)


def below(z):
    return side_of(UP, z)


class Body(Droid):
    """A droid on the one skeleton."""

    def __init__(self, name, colours, inks=None, wear=0.3, step=0.2, glow=(1.0, 0.5, 0.15)):
        super().__init__(name, colours, wear, step, glow=glow)
        self.bones = {}
        for bone, (parent, at) in SKELETON.items():
            self.bones[bone] = (parent, np.array(at, float))
            if bone.endswith(".L"):
                self.bones[bone[:-1] + "R"] = (parent[:-1] + "R" if parent.endswith(".L") else parent, np.array(at, float) * (-1, 1, 1))
        self.inks = inks or {}
        self.bone, self.pistons, self.gears, self.screens, self.font, self.machined = None, [], {}, {}, {}, set()
        self.raised = {}                                         # bones whose pieces are drawn lower than they are, and how far
        self.bends = {}                                          # the cables, see there
        self.names, self.piece = [], -1                           # what can be switched off in the viewer: (heading, name), in its order; which of them is being made, see called()
        self.joints = []                                         # what can be moved by hand: bone, axis, least and most degrees; then a heading and a name, for a slider

    def on(self, bone):
        self.bone = bone
        return self

    def called(self, name):
        """What is made from here on belongs to the piece with this name, one of self.names."""
        self.piece = [one for _, one in self.names].index(name)
        return self

    def look(self, name):
        if name not in self.looks and name in self.inks:
            made = bpy.data.materials.new(name)
            made.use_nodes = True
            shader = made.node_tree.nodes["Principled BSDF"]
            shader.inputs["Base Color"].default_value, shader.inputs["Roughness"].default_value = (*self.inks[name], 1), 0.5
            self.looks[name] = made
        if name not in self.looks:
            code, self.code = self.code, " "
            main = self.colours.pop("main", None)            # its markings are letters here, not a picture
            if name in getattr(self, "coats", {}):
                one = dict(self.coats[name])
                made = (plastic if one.pop("grain", False) else coat)(name, at=self.at + len(self.looks), **one)
                self.looks[name] = made
            elif name == "main":
                made = looks.paint("main", main, self.wear, None, self.ink, self.at)
                self.looks[name] = made
            else:
                made = super().look(name)
            if name.endswith(" lamp"):
                made = looks.light(name, {"blue": (0.02, 0.10, 1.0), "red": (1.0, 0.03, 0.02), "amber": (1.0, 0.42, 0.04)}[name.split()[0]], 1.2)
                self.looks[name] = made
            if name == "glow":
                made.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1.4
            if main:
                self.colours["main"] = main
            self.code = code
            # The materials are thought out in centimetres, Blender gets metres.
            for node in made.node_tree.nodes:
                if node.type == "BEVEL":
                    node.inputs["Radius"].default_value *= 0.01
                elif node.type == "AMBIENT_OCCLUSION":
                    node.inputs["Distance"].default_value *= 0.01
                elif node.type == "BUMP":
                    node.inputs["Distance"].default_value *= 0.01
                elif node.type == "MAPPING" and node.inputs[0].links and node.inputs[0].links[0].from_node.type == "TEX_COORD":
                    node.inputs["Scale"].default_value = (100, 100, 100)
        return self.looks[name]

    def put(self, points, faces, look, pair=False, normals=None):
        points = np.asarray(points, float)
        other = points * (-1, 1, 1), [f[::-1] for f in faces], None if normals is None else normals * (-1, 1, 1)
        self.made.setdefault((self.bone, look, self.piece), []).append((points, faces, normals))
        if self.bone.endswith(".L"):
            self.made.setdefault((self.bone[:-1] + "R", look, self.piece), []).append(other)
        elif pair:
            self.made[self.bone, look, self.piece].append(other)

    # ---- shapes find their own box
    def solid(self, shape, look, box=None, coarse=1.0, pair=False):
        super().solid(shape, look, box or self.around_it(shape), coarse, pair)

    @staticmethod
    def around_it(shape, grid=4.0):
        axes = [np.arange(a, b, grid, dtype=np.float32) for a, b in zip(*AROUND)]
        at = np.stack(np.meshgrid(*axes, indexing="ij"), -1).reshape(-1, 3)
        near = at[shape(at) < grid * 1.0]
        if not len(near):
            print("! nothing there", flush=True)
            return ((0, 0, 0), (1, 1, 1))
        return near.min(0) - 1, near.max(0) + 1

    def shell(self, shape, panels, gap=0.16, thick=0.45, inner="gun", dents=0.03):
        """A closed piece in panels: [(look, where)], dark in the gaps."""
        box, seed = self.around_it(shape), self.at
        self.shape = shape

        def bent(p):
            return shape(p) + dents * self.wear * noise(p, 4.0, seed)
        for look, where in panels:
            self.solid((lambda p, w=where: both(bent(p), w(p) + gap / 2, 0.12)) if where else bent, look, box)
        if len(panels) > 1:
            self.solid(lambda p: shape(p) + thick, inner, box, 1.5)

    def hit(self, at, way):
        w = unit(way)
        p = np.array(at, float) + 30 * w
        for _ in range(250):
            d = float(self.shape(p[None].astype(np.float32))[0])
            if d < 0.004:
                break
            p = p - w * d * 0.8
        else:
            print("! missed", self.bone, at, way, flush=True)
            return np.array(at, float), w
        e = np.eye(3) * 0.03
        n = np.array([float(self.shape((p + e[k])[None].astype(np.float32))[0] - self.shape((p - e[k])[None].astype(np.float32))[0]) for k in range(3)])
        return p, unit(n)

    # ---- cut from a plate
    def plate(self, outline, a, b, look, holes=(), bevel=0.12, across=0, reach=0.5, lean=None):
        """A plate cut to an outline, with holes right through it and its edges bevelled: exact, however near one looks.

        outline and holes [(y, z)] from x = a to b, corners rounded as in soft(); across as in slab(). lean: (radians, x, z),
        turned about a line along y through there.
        """
        a, b = min(a, b), max(a, b)
        turns = np.linspace(0, math.pi / 2, 4)
        steps = [(-t, bevel * (1 - math.cos(t)), a + bevel * (1 - math.sin(t))) for t in turns[::-1]] + [(t, bevel * (1 - math.cos(t)), b - bevel * (1 - math.sin(t))) for t in turns]      # which way it faces, how far in, where
        points, faces, normals, start = [], [], [], 0
        low, high = [], []
        for k, one in enumerate((outline, *holes)):
            line = np.array(soft(one, reach, 9))
            line = line[np.linalg.norm(line - np.roll(line, 1, 0), axis=1) > 1e-4]
            area = (line[:, 0] * np.roll(line[:, 1], -1) - line[:, 1] * np.roll(line[:, 0], -1)).sum()
            if (area < 0) == (k == 0):
                line = line[::-1]                                # what it is made of is always on the left
            way = np.roll(line, -1, 0) - line
            left = np.stack((-way[:, 1], way[:, 0]), 1) / np.linalg.norm(way, axis=1)[:, None]
            before = np.roll(left, 1, 0)
            into = (left + before) / (1 + (left * before).sum(1))[:, None]
            flat, n = -into / np.linalg.norm(into, axis=1)[:, None], len(line)
            for t, far, height in steps:
                points.append(np.column_stack((line + into * far, np.full(n, height))))
                normals.append(np.column_stack((flat * math.cos(t), np.full(n, math.sin(t)))))
            for row in range(len(steps) - 1):
                p, q = start + row * n, start + (row + 1) * n
                faces += [[p + j, p + (j + 1) % n, q + (j + 1) % n, q + j] for j in range(n)]
            start += n * len(steps)
            low.append(line + into * steps[0][1])
            high.append(line + into * steps[-1][1])
        for rings, height, up in ((low, a, -1), (high, b, 1)):
            flat = np.concatenate(rings)
            for one in tessellate_polygon([[Vector((*p, 0)) for p in ring] for ring in rings]):
                p, q, r = flat[list(one)]
                turn = (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
                if abs(turn) > 1e-9:
                    faces.append([start + j for j in (one if turn * up > 0 else one[::-1])])
            points.append(np.column_stack((flat, np.full(len(flat), height))))
            normals.append(np.tile((0.0, 0.0, up), (len(flat), 1)))
            start += len(flat)
        order = ((2, 0, 1), (0, 2, 1), (0, 1, 2))[across]
        points, normals = np.concatenate(points)[:, order], np.concatenate(normals)[:, order]
        if across == 1:
            faces = [f[::-1] for f in faces]
        if lean:
            c, s = math.cos(lean[0]), math.sin(lean[0])
            turn, at = np.array(((c, 0, -s), (0, 1, 0), (s, 0, c))), np.array((lean[1], 0, lean[2]))
            points, normals = (points - at) @ turn.T + at, normals @ turn.T
        self.machined.add(id(normals))
        self.put(points, faces, look, False, normals)

    # ---- more parts
    def slots(self, places, way=FRONT, long=1.5, wide=0.55, up=UP, look="gun"):
        """The little dark slots a cover is held by."""
        for at in places:
            p, n = self.hit(at, way)
            a = np.linspace(0, math.pi, 8)
            half, r = long / 2 - wide / 2, wide / 2
            outline = [(r * math.cos(t), half + r * math.sin(t)) for t in a] + [(-r * math.cos(t), -half - r * math.sin(t)) for t in a]
            self.prism(outline, p + 0.05 * n, n, 0.3, look, up, 0.02)

    def letters(self, text, at, way, high, look, up=UP, bold=True, stick=True, out=0.03):
        """Words painted on. Never mirrored, on the other side they read the same."""
        self._letters(text, at, way, high, look, up, bold, stick, out, self.bone)
        if self.bone.endswith(".L"):
            self._letters(text, np.array(at) * (-1, 1, 1), np.array(way) * (-1, 1, 1), high, look, up, bold, stick, out, self.bone[:-1] + "R")

    def _letters(self, text, at, way, high, look, up, bold, stick, out, bone):
        kind = "Noto Sans CJK JP" if any(ord(c) > 0x2fff for c in text) else "sans"
        kind += ":bold" if bold else ""
        if kind not in self.font:
            path = subprocess.run(["fc-match", "-f", "%{file}", kind], capture_output=True, text=True).stdout
            self.font[kind] = bpy.data.fonts.load(path)
        line = bpy.data.curves.new("words", "FONT")
        line.body, line.font, line.size, line.align_x, line.align_y = text, self.font[kind], high * 1.38, "CENTER", "CENTER"
        line.resolution_u = 3
        thing = bpy.data.objects.new("words", line)
        bpy.context.scene.collection.objects.link(thing)
        bpy.context.view_layer.update()
        data = thing.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        flat = np.array([v.co[:2] for v in data.vertices])
        faces = [list(p.vertices) for p in data.polygons]
        bpy.data.objects.remove(thing)
        mirrored = bone != self.bone
        shape = self.shape
        if mirrored:
            self.shape = lambda p: shape(p * np.array((-1, 1, 1), np.float32))
        n = unit(way)
        if stick:
            at, n = self.hit(at, way)
        f = frame(n, up)
        points = np.array(at) + flat[:, :1] * f[0] + flat[:, 1:] * f[1] + out * f[2]
        self.shape = shape
        self.made.setdefault((bone, look, self.piece), []).append((points, faces, None))

    def sticker(self, outline, at, way, look, up=UP, out=0.02):
        """A flat thing glued on: an outline [(sideways, up)]."""
        p, n = self.hit(at, way)
        self.prism(outline, p + out * n, n, 0.12, look, up, 0)

    def shock(self, a, b, upper, lower, r=1.0, spring=None, rod=0.52, body=0.6):
        """A cylinder on one bone with a rod out of the other. Both keep pointing at each other, so it slides."""
        a, b = np.array(a, float), np.array(b, float)
        name = f"slide{len(self.pistons) // 2}"
        side = upper[-2:] if upper.endswith(".L") else ""
        side = side or ".M"
        for one, at, to, parent in ((f"{name}a{side}", a, b, upper), (f"{name}b{side}", b, a, lower)):
            self.pistons.append((one, at, to, parent))
        before, long, way = self.bone, np.linalg.norm(b - a), unit(b - a)
        self.on(self.pistons[-2][0])
        self.lathe([(0, 0), (r, 0), (r, long * body), (r * 1.12, long * body), (r * 1.12, long * (body + 0.06)), (r * rod, long * (body + 0.07))], a, way, "gun", 32, 0.05)
        self.lathe([(0, -r * 1.1), (r * 1.05, -r * 1.1), (r * 1.05, r * 1.1), (0, r * 1.1)], a, LEFT, "cast", 28, 0.06)
        if spring:
            f, turns = frame(way), 7
            t = np.linspace(0, 1, 26 * turns)
            self.sweep([a + way * long * (0.16 + 0.44 * x) + 1.38 * r * (math.cos(x * turns * 2 * math.pi) * f[0] + math.sin(x * turns * 2 * math.pi) * f[1]) for x in t], 0.24 * r, spring, 10, smooth=False)
            for x in (0.14, 0.62):
                self.lathe([(r, -0.2), (r * 1.7, -0.2), (r * 1.7, 0.2), (r, 0.2)], a + way * long * x, way, "steel", 32, 0.05)
        self.on(self.pistons[-1][0])
        self.lathe([(0, 0), (r * rod, 0), (r * rod, long * 0.62), (0, long * 0.62)], b, -way, "chrome", 24, 0)
        self.lathe([(0, -r * 1.1), (r * 0.95, -r * 1.1), (r * 0.95, r * 1.1), (0, r * 1.1)], b, LEFT, "cast", 28, 0.06)
        self.bone = before

    def gear(self, name, parent, at, ratio):
        """A cog on its own upright axle, on both sides if its name ends in .L: it spins `ratio` times as far as its parent turns."""
        for one, there in ((name, np.array(at, float)), (name[:-1] + "R", np.array(at, float) * (-1, 1, 1)))[:2 if name.endswith(".L") else 1]:
            self.bones[one] = (parent, there)
            self.gears[one] = (parent, ratio)

    def cable(self, name, low, a, high, b, bow, long, r, look, into=UP):
        """A cable from a on the bone `low`, where it is upright, up to b on the bone `high`, where it goes in along `into`. It is longer than that way, and what is
        too much bows out in the direction of `bow`. It is stored as a straight one; it is bent while it is drawn."""
        self.bones[name], self.bends[name] = (low, np.zeros(3)), (high, np.array(a, float), np.array(b, float), np.array(bow, float), long, unit(into))
        was = self.bone
        self.on(name).lathe([(0, 0), *[(r, long * k / 72) for k in range(73)], (0, long)], (0, 0, 0), UP, look, 28, 0)
        self.on(was)

    # ---- into Blender
    def finish(self, live=False):
        """live: for the viewer."""
        bones = {n: (p, at, None) for n, (p, at) in self.bones.items()}
        for name, at, to, parent in self.pistons:
            bones[name] = (parent, at, to)
            bones[f"at {name}"] = (parent, at, None)
            if name.endswith(".L"):
                for one, there in ((name, to * (-1, 1, 1)), (f"at {name}", None)):
                    bones[one[:-1] + "R"] = (parent[:-1] + "R", at * (-1, 1, 1), there)
        scene = bpy.context.scene
        rig = bpy.data.objects.new(self.name, bpy.data.armatures.new(self.name))
        scene.collection.objects.link(rig)
        rig.data.display_type, rig.show_in_front = "STICK", True
        bpy.context.view_layer.objects.active = rig
        bpy.ops.object.mode_set(mode="EDIT")
        for name, (parent, at, to) in bones.items():
            bone = rig.data.edit_bones.new(name)
            at = Vector(at) / 100
            # Bones stand upright, with their own x, y, z along the world's: a turn about x is a turn about x.
            bone.head = at
            bone.tail = Vector(to) / 100 if to is not None else at + Vector((0, 0.05, 0))
            bone.roll = 0
            if parent:
                bone.parent = rig.data.edit_bones[parent]
        bpy.ops.object.mode_set(mode="OBJECT")
        for name, (parent, at, to) in bones.items():
            if to is not None:
                follow = rig.pose.bones[name].constraints.new("DAMPED_TRACK")
                follow.target, follow.track_axis = rig, "TRACK_Y"
                follow.subtarget = "at " + name.replace("a.", "b.") if "a." in name else name.replace("b.", "a.")
        for name, (of, ratio) in self.gears.items():
            rig.pose.bones[name].rotation_mode = "XYZ"
            drive = rig.pose.bones[name].driver_add("rotation_euler", 2).driver
            turn = drive.variables.new()
            turn.name, turn.type = "turn", "TRANSFORMS"
            one = turn.targets[0]
            one.id, one.bone_target, one.transform_type, one.rotation_mode, one.transform_space = rig, of, "ROT_Z", "SWING_TWIST_Z", "LOCAL_SPACE"
            drive.expression = f"turn * {ratio}"
        by_bone = {}
        for (bone, look, piece), parts in self.made.items():
            by_bone.setdefault(bone, []).append((look, piece, parts))
        total = 0
        for bone, kinds in by_bone.items():
            pivot = np.array(bones[bone][1], float)
            points, faces, normals, which, start = [], [], [], [], 0
            worns = []
            data = bpy.data.meshes.new(bone)
            for k, (look, _, parts) in enumerate(kinds):
                data.materials.append(self.look(look))
                for p, f, n in parts:
                    points.append((p + (0, 0, self.raised.get(bone, 0)) - pivot) / 100)
                    faces += [[i + start for i in one] for one in f]
                    which += [k] * len(f)
                    normals.append(n if n is not None else np.zeros_like(p))
                    if live:
                        one = worn(p, f, n, self.step) if n is not None and id(n) not in self.machined else (np.zeros(len(p)),) * 3
                        worns.append(np.stack(one))
                    start += len(p)
            data.from_pydata(np.concatenate(points).tolist(), [], faces)
            data.update()
            data.polygons.foreach_set("material_index", np.array(which, np.int32))
            data.polygons.foreach_set("use_smooth", np.ones(len(faces), bool))
            data.set_sharp_from_angle(angle=math.radians(38))
            normals = np.concatenate(normals)
            loops = np.empty(len(data.loops), np.int32)
            data.loops.foreach_get("vertex_index", loops)
            data.normals_split_custom_set(normals[loops].tolist())
            for name, values in zip(("edge wide", "edge fine", "corner"), np.concatenate(worns, 1)) if live else ():
                data.attributes.new(name, "FLOAT", "POINT").data.foreach_set("value", values.astype(np.float32))
            thing = bpy.data.objects.new(f"{self.name} {bone}", data)
            scene.collection.objects.link(thing)
            thing.parent, thing.parent_type, thing.parent_bone = rig, "BONE", bone
            thing["pieces"] = [piece for _, piece, _ in kinds]    # which one each of its materials belongs to
            bpy.context.view_layer.update()
            thing.matrix_world = Matrix.Translation(Vector(pivot) / 100)
            total += len(faces)
        print("#", self.name, len(by_bone), "pieces", total, "faces", flush=True)
        self.rig = rig
        return rig


def plastic(name, tone, at=0.0):
    """Matt plastic out of a mould that was made rough: grainy, one colour."""
    a = looks.Look(name, at)
    grain = a.noise(16, 3, 0.6)
    a.bump(grain, 0.6, 0.02)
    a.set(Base_Color=a.mix(grain, tuple(0.86 * t for t in tone), tuple(1.12 * t for t in tone)), Roughness=0.68, Specular_IOR_Level=0.35)
    return a.look


def coat(name, tone, edge=None, wear=0.2, at=0.0, reach=0.35):
    """Clean paint, a little used: its edges in another colour if wanted, bare where it gets knocked, dark in the corners."""
    a = looks.Look(name, at)
    broad, fine = a.noise(0.35, 4, 0.55), a.noise(4.0, 10, 0.7)
    colour = a.mix(a.between(broad, 0.3, 0.7), tuple(0.93 * t for t in tone), tuple(1.05 * t for t in tone))
    if edge:
        colour = a.mix(a.between(a.edge(reach), 0.10, 0.55), colour, edge)
    field = a.sum("ADD", a.sum("MULTIPLY", a.edge(0.09), 0.75), a.sum("ADD", a.sum("MULTIPLY", fine, 1.0), a.sum("MULTIPLY", a.noise(0.8, 5), 0.8)))
    chip = a.between(a.sum("SUBTRACT", field, 1.72 - 0.30 * wear), 0.0, 0.03)
    colour = a.mix(chip, colour, (0.10, 0.09, 0.085))
    a.bump(a.sum("ADD", a.sum("SUBTRACT", 1.0, chip), a.sum("MULTIPLY", a.noise(9, 4, 0.5), 0.10)), 0.35, 0.02)
    a.set(Coat_Weight=0.25, Coat_Roughness=0.3)
    return a.dirty(colour, a.sum("ADD", 0.34, a.sum("MULTIPLY", fine, 0.16)), 0.0, 0.55, 0.05)


def worn(points, faces, normals, step):
    """How much each point lies on an outward edge, 0 to 1: (within 4 mm of one, within 1 mm), and how much in a corner."""
    faces = np.array([f if len(f) == 4 else (*f, f[2]) for f in faces])
    a = np.concatenate([faces[:, k] for k in range(4)])
    b = np.concatenate([faces[:, (k + 1) % 4] for k in range(4)])
    a, b = a[a != b], b[a != b]
    a, b = np.concatenate((a, b)), np.concatenate((b, a))
    count, many = np.bincount(a, minlength=len(points)) + 1.0, len(points)
    mean, at, out = normals.astype(float).copy(), points.astype(float).copy(), {}
    rounds = {"wide": max(2, int(2 * (0.40 / step) ** 2)), "fine": max(1, int(2 * (0.10 / step) ** 2))}
    for k in range(1, rounds["wide"] + 1):
        for t in (mean, at):
            t[:] = np.stack([(t[:, j] + np.bincount(a, t[b, j], many)) / count for j in range(3)], 1)
        for name, when in rounds.items():
            if k == when:
                bent = np.clip((0.992 - np.linalg.norm(mean, axis=1)) / 0.075, 0, 1)
                outward = ((at - points) * normals).sum(1) < 0
                out[name] = bent * outward
                if name == "wide":
                    out["corner"] = bent * ~outward
    return out["wide"], 0.5 * out["fine"], out["corner"]


def studio(samples=48, tall=1.9):
    """A plain grey studio, for pictures."""
    looks.studio(samples)
    scene = bpy.context.scene
    for lamp in [t for t in scene.objects if t.type == "LIGHT"]:
        bpy.data.objects.remove(lamp)
    for at, power, size, colour in (((2.6, -3.4, 3.6), 190, 1.6, (1, 0.95, 0.88)), ((-3.6, -1.8, 1.6), 60, 2.6, (0.78, 0.88, 1)), ((-1.6, 3.4, 3.0), 170, 1.4, (0.94, 0.97, 1))):
        lamp = bpy.data.lights.new("Lamp", "AREA")
        lamp.energy, lamp.size, lamp.color = power, size, colour
        thing = bpy.data.objects.new("Lamp", lamp)
        thing.location = at
        thing.rotation_euler = (Vector((0, 0, tall / 2)) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
        scene.collection.objects.link(thing)
    floor = bpy.data.meshes.new("Floor")
    n = 24
    line = [(4.0 - 0.0, 0.0)] + [(-4 - 1.5 * math.sin(t), 1.5 - 1.5 * math.cos(t)) for t in np.linspace(0, math.pi / 2, n)] + [(-5.5, 9)]
    points = [(x, -y, z) for y, z in line for x in (-14, 14)]
    points[0], points[1] = (-14, -9, 0), (14, -9, 0)
    floor.from_pydata(points, [], [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(line) - 1)])
    floor.polygons.foreach_set("use_smooth", [True] * len(floor.polygons))
    look = bpy.data.materials.new("Floor")
    look.use_nodes = True
    look.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.36, 0.37, 0.38, 1)
    look.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.55
    floor.materials.append(look)
    # Lines half a metre apart, so that one sees what the feet do.
    nodes, links = look.node_tree.nodes, look.node_tree.links
    where, tiles = nodes.new("ShaderNodeTexCoord"), nodes.new("ShaderNodeTexBrick")
    tiles.offset, tiles.squash = 0, 1
    for name, value in dict(Scale=1.0, Color1=(0.36, 0.37, 0.38, 1), Color2=(0.36, 0.37, 0.38, 1), Mortar=(0.22, 0.225, 0.23, 1)).items():
        tiles.inputs[name].default_value = value
    tiles.inputs["Mortar Size"].default_value, tiles.inputs["Brick Width"].default_value, tiles.inputs["Row Height"].default_value = 0.006, 0.5, 0.5
    links.new(where.outputs["Object"], tiles.inputs[0])
    links.new(tiles.outputs[0], nodes["Principled BSDF"].inputs["Base Color"])
    scene.collection.objects.link(bpy.data.objects.new("Floor", floor))


def shoot(out, turn, tip, wide=700, high=1000, middle=(0, 0, 0.97), far=6.6, lens=105):
    """turn: which way the droid stands; the studio stays as it is."""
    scene = bpy.context.scene
    rig = next(t for t in scene.objects if t.type == "ARMATURE")
    rig.rotation_euler.z = math.radians(-turn)
    middle = rig.location + Matrix.Rotation(math.radians(-turn), 3, "Z") @ Vector(middle)
    a, b = math.radians(-90), math.radians(tip)
    at = middle + Vector((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b))) * far
    scene.camera.data.lens = lens
    scene.camera.data.clip_start = 0.02
    scene.camera.location = at
    scene.camera.rotation_euler = (middle - at).to_track_quat("-Z", "Y").to_euler()
    scene.render.resolution_x, scene.render.resolution_y = wide, high
    scene.render.filepath = str(out)
    bpy.ops.render.render(write_still=True)
