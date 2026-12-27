"""The movements of every droid. They only turn the bones of the one skeleton in body.py, so what is made here fits them all.

Metres, 60 pictures a second. A movement is a function of time that says where the feet are and how the rest is
turned; the knees and hips follow from the feet, so that a foot on the floor stays where it is.
"""

import math

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

from body import FINGERS, SKELETON

RATE = 60
SIDES = {"L": 1, "R": -1}
STEP, LONG = 0.68, 1.14               # m a step, s for two of them: 1.19 m/s
AT = {n: Vector(at) / 100 for n, (_, at) in SKELETON.items()}
AT |= {n[:-1] + "R": Vector((-v.x, v.y, v.z)) for n, v in AT.items() if n.endswith(".L")}
TREE = {n: p for n, (p, _) in SKELETON.items()}
TREE |= {n[:-1] + "R": p[:-1] + "R" if p.endswith(".L") else p for n, p in TREE.items() if n.endswith(".L")}


def smooth(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def between(a, b, t):
    return a + (b - a) * smooth(t)


def turn(x=0.0, y=0.0, z=0.0):
    """Degrees. x: leaning back, y: to its left side down, z: to its left."""
    return (Matrix.Rotation(math.radians(z), 3, "Z") @ Matrix.Rotation(math.radians(y), 3, "Y") @ Matrix.Rotation(math.radians(x), 3, "X"))


class Pose:
    """How all bones are turned, each from the one it hangs on."""

    def __init__(self):
        self.way = {n: Matrix.Identity(3) for n in TREE}
        self.move = {"root": Vector(), "hips": Vector()}

    def world(self, name):
        """(which way it is turned, where it turns)"""
        up = TREE[name]
        if not up:
            return self.way[name].copy(), AT[name] + self.move["root"]
        way, at = self.world(up)
        return way @ self.way[name], at + way @ (AT[name] - AT[up] + self.move.get(name, Vector()))

    def foot(self, side, at, tip=0.0, out=4.0, toe=0.0):
        """Puts the ankle there, the foot tipped (heel up), as the root sees it. Works out hip and knee."""
        thigh, shin, foot = f"thigh.{side}", f"shin.{side}", f"foot.{side}"
        leg = f"leg.{side}"
        root, zero = self.world("root")
        hip = self.world(thigh)[1]
        point = turn(0, 0, out * SIDES[side])                         # the knee bends the way the foot points
        way = self.world("hips")[0] @ point
        goal = zero + root @ Vector(at)
        a, b = (AT[shin] - AT[thigh]).length, (AT[foot] - AT[shin]).length
        line = way.transposed() @ (goal - hip)
        far = min(line.length, (a + b) * 0.9995)
        # The bones are not quite straight as they are built: what they are turned by is counted from there.
        rest_a, rest_b = AT[shin] - AT[thigh], AT[foot] - AT[shin]
        angle = lambda v: math.atan2(v.y, -v.z)                      # how far a bone points backwards
        knee = math.pi - math.acos(max(-1, min(1, (a * a + b * b - far * far) / (2 * a * b))))
        fore = math.acos(max(-1, min(1, (a * a + far * far - b * b) / (2 * a * far))))
        roll = math.atan2(line.x, -line.z)
        flat = Vector((0, line.y, -math.hypot(line.x, line.z)))
        up = angle(flat) - fore
        whole = point @ Matrix.Rotation(-roll, 3, "Y") @ Matrix.Rotation(up - angle(rest_a), 3, "X")
        # Shared out over its joints: tilt, swing, and the twist below them.
        swing = math.asin(max(-1, min(1, -whole[1][2])))
        self.way[thigh] = Matrix.Rotation(math.atan2(whole[0][2], whole[2][2]), 3, "Y") @ Matrix.Rotation(swing, 3, "X")
        self.way[leg] = Matrix.Rotation(math.atan2(whole[1][0], whole[1][1]), 3, "Z")
        self.way[shin] = Matrix.Rotation(knee + angle(rest_a) - angle(rest_b), 3, "X")
        wanted = root @ turn(tip, 0, out * SIDES[side])
        self.way[foot] = self.world(shin)[0].transposed() @ wanted
        self.way[f"toe.{side}"] = turn(toe)

    def arm(self, side, up=0.0, out=6.0, elbow=15.0, twist=0.0, wrist=0.0, hand=0.0, curl=22.0, thumb=10.0):
        """Degrees. up: forwards, out: sideways, 90 for a T; twist: the elbow turns inward, wrist: the palm does."""
        s = SIDES[side]
        self.way[f"shoulder.{side}"] = turn(-up)
        self.way[f"upper_arm.{side}"] = turn(0, -out * s)
        self.way[f"elbow.{side}"] = turn(0, 0, -twist * s)
        self.way[f"wrist.{side}"] = turn(0, 0, -wrist * s)
        self.way[f"forearm.{side}"] = turn(-elbow)
        self.way[f"hand.{side}"] = turn(0, -hand * s)
        for k, name in enumerate(FINGERS):
            self.way[f"{name}1.{side}"] = turn(0, (curl + 3 * k) * s)
            self.way[f"{name}2.{side}"] = turn(0, (1.3 * curl + 4 * k) * s)
        self.way[f"thumb1.{side}"] = turn(-0.3 * thumb, 0.6 * thumb * s)
        self.way[f"thumb2.{side}"] = turn(-thumb)

    def hold(self):
        """Both hands under and round a box in front."""
        for side in SIDES:
            self.arm(side, up=16, out=0.5, elbow=66, twist=0, hand=0, curl=1, thumb=8)


ANKLE = AT["foot.L"].z


def tip_of(at_y, x, tip, z=0.0):
    """Where the ankle is when a foot whose sole would lie at at_y is tipped round its toes (heel up) or its heel."""
    hinge = Vector((0, AT["toe.L"].y - AT["foot.L"].y, -ANKLE)) if tip > 0 else Vector((0, 0.075, -ANKLE))
    return Vector((x, at_y, ANKLE + z)) + hinge - turn(tip) @ hinge


def walking(t, much=1.0, step=STEP, long=LONG, carry=False):
    """Two steps in `long` seconds, on the spot: the floor goes by underneath. much: 0 standing to 1 walking."""
    p, on = Pose(), 0.60                    # how much of the time a foot is down
    a = 2 * math.pi * t / long
    p.move["hips"] = Vector((0.020 * math.sin(a) * much, 0.0, -0.022 - 0.014 * much + 0.016 * much * math.cos(2 * a - 0.35)))
    p.way["hips"] = turn(-1.5 * much, 1.6 * math.sin(a + 0.5) * much, 5.0 * math.cos(a) * much)
    p.way["waist"] = turn(-1.0 * much, -1.0 * math.sin(a + 0.5) * much, -5.0 * math.cos(a) * much)
    p.way["chest"] = turn(-1.0 * much, -0.6 * math.sin(a + 0.5) * much, -4.0 * math.cos(a) * much)
    p.way["neck"] = turn(1.5 * much, 0, 2.0 * math.cos(a) * much)
    p.way["head"] = turn(2.0 * much, 0, 2.0 * math.cos(a) * much)
    speed = 2 * step / long
    for side, s in SIDES.items():
        u = (t / long + (0.0 if s > 0 else 0.5)) % 1               # 0: its heel comes down
        x, base = AT["foot.L"].x * s * (1 - 0.15 * much), AT["foot.L"].y
        reach = speed * long * on / 2 * much
        if u < on:
            y = base - reach + speed * much * long * u
            tip = -13 * (1 - smooth(u / 0.09)) * much + 27 * smooth((u - 0.40) / (on - 0.40)) * much
            at = tip_of(y, x, tip)
            toe = -min(27.0, max(0.0, tip))
        else:
            v = (u - on) / (1 - on)
            # In the air: off with the speed of the floor, on with it too, so that nothing jerks.
            d0, d1 = speed * much * long * (1 - on), speed * much * long * (1 - on)
            h = lambda a_, b_: (2 * v ** 3 - 3 * v ** 2 + 1) * a_ + (v ** 3 - 2 * v ** 2 + v) * d0 + (3 * v ** 2 - 2 * v ** 3) * b_ + (v ** 3 - v ** 2) * d1
            y = h(base + reach, base - reach)
            tip = (27 * (1 - smooth(v / 0.62)) - 13 * smooth((v - 0.45) / 0.5)) * much
            at = tip_of(y, x, tip, 0.045 * much * math.sin(math.pi * v) ** 1.5)
            toe = -27 * (1 - smooth(v / 0.35)) * much
        p.foot(side, at, tip, 4, toe)
        if not carry:
            swing = -math.cos(a) * s
            p.arm(side, up=(3 + 17 * swing) * much, out=5, elbow=14 + (8 + 8 * swing) * much, curl=24)
    if carry:
        p.hold()
        for side in SIDES:
            p.way[f"shoulder.{side}"] = p.way[f"shoulder.{side}"] @ turn(1.2 * math.cos(2 * a) * much)
    return p


def standing(t, long=6.0, carry=False):
    """Looks about a little, shifts its weight."""
    p = Pose()
    a = 2 * math.pi * t / long
    p.move["hips"] = Vector((0.010 * math.sin(a), 0, -0.022 - 0.003 * math.cos(2 * a)))
    p.way["waist"] = turn(0.5 * math.cos(2 * a), -0.8 * math.sin(a), 1.5 * math.sin(a))
    p.way["chest"] = turn(-0.8 * math.cos(2 * a))
    look = 24 * (smooth((t - 0.8) / 0.35) - smooth((t - 2.1) / 0.35)) - 30 * (smooth((t - 3.1) / 0.4) - smooth((t - 4.7) / 0.45))
    nod = 6 * (smooth((t - 3.7) / 0.25) - smooth((t - 4.4) / 0.3))
    p.way["neck"], p.way["head"] = turn(0, 0, 0.4 * look), turn(-nod, 0, 0.6 * look)
    for side, s in SIDES.items():
        p.foot(side, Vector((AT["foot.L"].x * s, AT["foot.L"].y, ANKLE)))
        p.arm(side, up=1 + math.sin(a + 0.4), out=5, elbow=14 + 1.5 * math.sin(a), curl=22 + 3 * math.sin(a + s))
    if carry:
        p.hold()
    return p


def turning(t, long=1.4, far=90.0):
    """On the spot to its left, in four small steps; the root turns with it."""
    p = Pose()
    now = far * smooth(t / long)
    p.way["root"] = turn(0, 0, now)
    look = far * smooth((t + 0.16) / long * 1.15) - now             # its head goes first
    p.way["neck"], p.way["head"] = turn(0, 0, 0.4 * look), turn(0, 0, 0.6 * look)
    p.move["hips"] = Vector((0.018 * math.sin(4 * math.pi * t / long), 0, -0.030 + 0.008 * math.cos(8 * math.pi * t / long)))
    p.way["chest"] = turn(0, 0, 0.25 * look)
    for side, s in SIDES.items():
        # Each foot stands still in the world, is lifted, and set down ahead, twice.
        first = 0.02 if s > 0 else 0.26
        done, high = 0.0, 0.0
        for k in range(2):
            u = (t / long - first - 0.48 * k) / 0.24
            done += (0.5 if s > 0 else 0.5) * smooth(u)
            high += 0.04 * math.sin(math.pi * min(1, max(0, u))) ** 1.4
        lag = far * done - now
        at = turn(0, 0, lag) @ Vector((AT["foot.L"].x * s, AT["foot.L"].y, 0))
        p.foot(side, Vector((at.x, at.y, ANKLE + high)), 0, 4 + lag * s)
        p.arm(side, up=4 * math.sin(2 * math.pi * t / long) * s, out=6, elbow=16, curl=24)
    return p


def reaching(t, long=7.4):
    """Arms out into a T, on up over its head and back; then up in front and down again."""
    p = Pose()
    out_, over = smooth(t / 0.9) - smooth((t - 3.1) / 1.0), smooth((t - 1.4) / 0.8) - smooth((t - 2.6) / 0.8)
    front = smooth((t - 4.3) / 1.1) - smooth((t - 6.0) / 1.2)
    top = max(over, front)
    p.move["hips"] = Vector((0, 0, -0.022 + 0.012 * top))
    p.way["chest"], p.way["head"] = turn(4 * top), turn(16 * top)
    for side, s in SIDES.items():
        p.foot(side, Vector((AT["foot.L"].x * s, AT["foot.L"].y, ANKLE)))
        bent = 14 * (1 - max(out_, front))
        p.arm(side, up=172 * front, out=5 + 85 * out_ + 82 * over + 3 * front, elbow=bent, curl=4 + 18 * (1 - max(out_, front)))
    return p


def starting(t, long=LONG / 2):
    return walking(t - long, smooth(t / long))


def stopping(t, long=LONG / 2):
    return walking(t, 1 - smooth(t / long))


# {name: (what, seconds, goes round)}
MOVES = {
    "stand": (standing, 6.0, True), "walk": (walking, LONG, True), "turn left": (turning, 1.4, False), "start": (starting, LONG / 2, False), "stop": (stopping, LONG / 2, False),
    "reach": (reaching, 7.4, False), "carry": (lambda t: walking(t, carry=True), LONG, True), "hold": (lambda t: standing(t, carry=True), 6.0, True),
}


def action(rig, name, what, long):
    """One of Blender's actions; it can be put on any droid."""
    made = bpy.data.actions.new(name)
    made.use_fake_user = True
    rig.animation_data_create()
    rig.animation_data.action = made
    many = round(long * RATE)
    before = {}
    for k in range(many + 1):
        pose = what(k / RATE)
        for bone in TREE:
            there = rig.pose.bones[bone]
            there.rotation_mode = "QUATERNION"
            now = pose.way[bone].to_quaternion()
            # A bone's own axes in Blender lie along the world's as it is built, see body.py.
            rest = there.bone.matrix_local.to_3x3().to_quaternion()
            now = rest.inverted() @ now @ rest
            if bone in before and before[bone].dot(now) < 0:
                now = Quaternion([-v for v in now])
            before[bone] = now
            there.rotation_quaternion = now
            there.keyframe_insert("rotation_quaternion", frame=k, group=bone)
            if bone in pose.move:
                there.location = rest.inverted() @ pose.move[bone]
                there.keyframe_insert("location", frame=k, group=bone)
    return made


def give(rig):
    """All movements, on this droid. They are shared: the same ones for every droid in the file."""
    bpy.context.scene.render.fps = RATE
    for name, (what, long, _) in MOVES.items():
        if name not in bpy.data.actions:
            action(rig, name, what, long)
    return {n: bpy.data.actions[n] for n in MOVES}
