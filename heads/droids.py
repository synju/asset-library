"""Our own droid heads, ten of them.

    blender -b --factory-startup -P droids.py -- draft OUT tully brack       pictures, a little coarser
    blender -b --factory-startup -P droids.py -- save OUT tully             makes tully.blend and tully.glb, and a picture
    blender -b --factory-startup -P droids.py -- list
"""

import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import droid_looks as looks  # noqa: E402
from droid_parts import *  # noqa: E402,F401,F403
from droid_parts import BACK, DOWN, FRONT, LEFT, UP, Droid, unit, block, capsule, drum, egg, hollow, inside, join, outside, side_of, sides, trim, wedge  # noqa: E402

CREAM, WHITE, GREY, BLACK = (0.50, 0.42, 0.29), (0.60, 0.59, 0.55), (0.17, 0.17, 0.165), (0.022, 0.022, 0.024)
MINT, TEAL, OCHRE, ORANGE, RED = (0.085, 0.27, 0.22), (0.02, 0.15, 0.17), (0.46, 0.22, 0.03), (0.52, 0.12, 0.015), (0.34, 0.028, 0.018)
BLUE, NAVY, OLIVE, SAND, VIOLET = (0.03, 0.12, 0.36), (0.018, 0.035, 0.085), (0.10, 0.11, 0.045), (0.36, 0.27, 0.15), (0.10, 0.045, 0.21)
CYAN, AMBER, LIME, PINK, ICE = (0.08, 0.75, 1.0), (1.0, 0.42, 0.06), (0.35, 1.0, 0.12), (1.0, 0.12, 0.45), (0.65, 0.85, 1.0)
ALL = {}


def droid(make):
    ALL[make.__name__] = make
    return make


def above(z):
    return side_of(DOWN, -z)


def below(z):
    return side_of(UP, z)


def ahead(y):
    return side_of(BACK, y)


def behind(y):
    return side_of(FRONT, -y)


@droid
def tully(new):
    """A courier: a drum with a flat face, three lenses that do not match and a handle."""
    d = new(dict(main=MINT, second=CREAM), 0.55, code="T3", words=("COURIER", "HANDLE WITH CARE", "LIFT HERE"), glow=AMBER, spot=(3.3, 0.2))
    shape = hollow(trim(drum((0, 0.6, 0), UP, -5.6, 5.2, 7.8, 1.2), ahead_of(-6.1), k=0.6), block((0, -6.6, -0.2), (5.2, 1.2, 3.7), 0.9), drum((0, 0.6, 5.6), UP, -0.6, 2, 4.9, 0.1))
    band = 3.95
    d.body(shape, [("second", above(band)), ("second", below(-4.4)), ("main", inside(below(band), above(-4.4), ahead(3.0))), ("main", inside(below(band), above(-4.4), behind(3.0)))])
    d.beam((0, -5.5, -0.2), (4.7, 3.2, 0.25), "gun")
    d.screws([(4.3, -6, z) for z in (2.6, -3.0)], pair=True, r=0.17)
    d.lens((-1.75, -5.75, 0.1), r=2.05, out=1.5, kind="ring")
    d.lens((2.65, -5.75, 1.35), r=1.15, out=1.1, trim="steel", kind="deep")
    d.lens((2.5, -5.75, -1.75), r=0.8, out=0.8, kind="eye", glow="red")
    d.lathe([(4.7, 4.6), (4.6, 5.5), (3.6, 6.1), (2.2, 6.35), (0, 6.4)], (0, 0.6, 0), UP, "cast", 72, 0.15)
    d.around((0, 0.6, 5.9), UP, 12, 4.05, 0.14)
    d.handle((-2.4, 0.6, 6.2), (2.4, 0.6, 6.2), 1.9)
    d.hub((7.3, 0.6, -0.2), LEFT, 2.3, "second", True, 8, out=1.2)
    d.aerial((5.2, 4.4, 4.9), (6.3, 5.4, 11.0))
    for z in (2.9, -3.6):
        d.screws([(5.6, -4.4, z), (7.0, 5.6, z)], LEFT, 0.16, pair=True)
    d.beam((0, 7.9, 0), (3.25, 2.15, 0.7), "gun", BACK)
    d.vent((0, 9.3, 0), (3.0, 1.9), BACK, slats=6)
    d.neck(3.7)
    return d


def ahead_of(y):
    """Cut off flat in front."""
    return side_of(FRONT, -y)


@droid
def brack(new):
    """A heavy worker: a wedge with a thick brow, a slit of lights and exhausts."""
    d = new(dict(main=GREY, second=OCHRE), 0.75, code="B-88", words=("HEAVY LOADER", "MAX 900 KG", "HOT"), glow=CYAN, spot=(-2.8, 3.2))
    shape = trim(block((0, 0.8, 0), (6.6, 7.0, 5.6), 0.7), wedge((0.93, 0, 0.36), 6.6), side_of((0, -0.80, -0.60), 5.9), side_of((0, 0.75, 0.66), 7.4))
    shape = hollow(shape, block((0, -6.7, 0.35), (5.3, 2.3, 1.2), 0.25), block((0, -5.9, -3.7), (3.4, 1.7, 1.35), 0.25, 37))
    top, low = above(2.0), below(-1.9)
    d.body(shape, [("main", inside(top, ahead(1.2))), ("main", inside(top, behind(1.2))), ("main", inside(below(2.0), above(-1.9))), ("main", low)])
    d.visor((0, -4.6, 0.35), (4.7, 0.75), glow="glow", many=7)
    brow = [(-5.6, -0.7), (5.6, -0.7), (5.0, 0.75), (-5.0, 0.75)]
    d.prism(brow, (0, -7.9, 2.45), (0, -1, 0.14), 2.2, "second", bev=0.2)
    for x in (1.4, 4.3):
        d.screw((x, -7.92, 2.5), (0, -1, 0.14), 0.2, pair=True, stick=False)
    for k in range(7):
        d.beam((-2.7 + 0.9 * k, -5.2, -3.6), (0.16, 1.35, 0.6), "cast", (0, -0.8, -0.6))
    d.beam((0, -4.3, -3.2), (3.3, 1.4, 0.4), "gun", (0, -0.8, -0.6))
    d.prism([(-1.0, -1.6), (0.7, -1.9), (1.0, 1.3), (-0.6, 1.7)], (4.75, -6.6, -2.9), (0.15, -0.85, -0.5), 1.2, "second", bev=0.18, pair=True)
    d.vent((6.95, 2.4, -0.6), (2.4, 2.0), LEFT, "second", 6, pair=True, upright=True)
    for k, x in enumerate((-3.0, 3.0)):
        d.sweep([(x, 4.4, 2.0), (x, 5.5, 4.8), (x, 5.9, 6.6), (x * 1.05, 7.1, 8.2)], 0.78, "cast", 28)
        d.lathe([(0.98, 0), (0.98, 0.9), (0.7, 0.9), (0.66, 0.2), (0, 0.2)], (x * 1.05, 7.0, 8.05), (0, 0.6, 0.8), "gun", 36)
        d.lathe([(0.95, -0.15), (0.95, 0.15)], (x, 5.6, 5.1), (0, 0.2, 1), "steel", 32)
    d.cable([(5.4, -3.4, -4.0), (6.9, -2.4, -4.9), (7.0, 0.4, -5.2), (5.6, 3.0, -5.0)], 0.34, "rubber", True, rib=0.12)
    d.screws([(3.2, -3.0, 5), (5.4, -3.0, 4.6), (3.2, 0.2, 5), (3.2, 2.2, 5)], UP, 0.17, pair=True)
    d.neck(4.0, "pistons")
    return d


@droid
def wisp(new):
    """A scout: a long smooth skull with one big lens to the side and fins laid back."""
    d = new(dict(main=WHITE, second=VIOLET), 0.6, code="W", words=("SCOUT", "OPTICS CLEAN", "SENSOR"), glow=PINK, spot=(-3.4, 2.8))
    skull = join(egg((0, 1.6, 0.6), (5.7, 8.8, 5.9)), egg((0, -1.9, -2.2), (4.3, 5.2, 4.1)), k=2.2)
    face = join(egg((-1.4, -7.0, 0.5), (3.5, 2.9, 3.1)), egg((2.3, -7.0, -0.6), (1.9, 2.7, 3.0)), k=1.2)
    shape = hollow(skull, face, sides(drum((6.0, 2.0, -0.6), LEFT, -1.2, 2, 1.7, 0.1)), k=0.2)
    back, jaw, right = side_of((0, -1, 0.35), -3.2), side_of((0, -0.28, 1), -2.9), side_of(LEFT, 1.1)
    d.body(shape, [("second", back), ("main", inside(outside(back), jaw)), ("main", inside(outside(back), outside(jaw), right)), ("main", inside(outside(back), outside(jaw), outside(right)))])
    d.solid(lambda p: np.maximum(skull(p) + 1.5, -p[..., 1] - 5.0), "gun")
    d.lens((-1.35, -5.1, 0.75), (-0.10, -1, 0.03), 2.0, 1.5, kind="ring")
    for z, r in ((1.45, 0.68), (-0.35, 0.68), (-1.95, 0.5)):
        d.lens((2.35, -4.9, z), (0.18, -1, 0), r, 0.8, "steel", kind="eye", teeth=False)
    d.hub((5.35, 2.0, -0.6), (1, 0, 0.05), 1.45, "cast", True, 5, out=1.3)
    d.solid(trim(sides(block((5.9, 7.0, 2.6), (0.17, 5.4, 1.0), 0.12, 18)), side_of((0, 0.12, 1), 4.8)), "second")
    for k in range(3):
        d.cable([(2.7 + 0.35 * k, -3.6 + 0.9 * k, -4.7), (3.6 + 0.3 * k, -2.2 + 0.9 * k, -6.3), (3.2, 0.4 + 0.7 * k, -7.2), (2.6, 1.0 + 0.4 * k, -8.2)], 0.17, f"wire{k}", True)
    d.screws([(3.6, -2.5, 4), (3.8, 1.5, 4)], (0.5, 0, 1), 0.14, pair=True)
    d.neck(3.0, "joint")
    return d


@droid
def kestrel(new):
    """A patrol droid: a slab visor under a peaked helmet, two aerials laid back."""
    d = new(dict(main=SAND, second=OLIVE, third=ORANGE), 0.7, code="K-21", words=("RANGE PATROL", "NO STEP", "GROUND HERE"), glow=AMBER, spot=(-3.6, 3.9))
    shape = trim(join(block((0, 1.2, 1.6), (5.2, 7.4, 4.0), 1.5), block((0, 0.2, -2.6), (4.1, 5.2, 3.0), 0.9), k=1.0), side_of((0, -0.50, 0.87), 6.0), side_of((0, 0.6, 0.8), 7.2), wedge((0.9, 0, 0.42), 5.7), side_of((0, -0.86, -0.5), 5.6))
    shape = hollow(shape, block((0, -6.2, 0.9), (7, 2.7, 1.45), 0.3))
    top, chin = above(2.6), below(-1.0)
    d.body(shape, [("main", inside(top, side_of(LEFT, -1.5))), ("second", inside(top, side_of((-1, 0, 0), 1.5), side_of(LEFT, 1.5))), ("main", inside(top, side_of((-1, 0, 0), -1.5))),
                   ("main", inside(below(2.6), above(-1.0))), ("second", chin)])
    d.solid(trim(block((0, -2.6, 0.9), (4.75, 3.2, 1.3), 0.9), wedge((0.9, -0.42, 0), 5.0)), "screen")
    d.lens((-2.2, -5.35, 0.9), r=0.95, out=0.8, kind="ring", trim="steel")
    d.lens((2.3, -5.45, 1.15), r=0.55, out=0.6, kind="eye", glow="red", teeth=False)
    d.lens((3.5, -5.2, 0.75), (0.25, -1, 0), r=0.4, out=0.5, kind="dark", teeth=False)
    d.prism([(-5.0, 0), (5.0, 0), (4.2, 1.9), (-4.2, 1.9)], (0, -5.9, 2.75), (0, -0.50, 0.87), 0.45, "second", up=(0, 0.87, 0.5), bev=0.14)
    for x in (1.2, 3.6):
        d.screw((x, -5.45, 3.0), (0, -0.50, 0.87), 0.15, pair=True, stick=False)
    d.hub((4.9, 2.6, 0.6), LEFT, 1.75, "second", True, 6, out=1.3)
    d.beam((5.7, 5.0, 2.2), (1.5, 0.7, 0.45), "gun", LEFT, pair=True)
    d.aerial((5.6, 5.4, 2.9), (6.6, 9.0, 9.4), pair=True)
    d.vent((0, -4.45, -3.0), (1.9, 1.0), (0, -0.86, -0.5), slats=5)
    for x in (2.9,):
        d.lathe([(0.75, -1), (0.75, 0.9), (0.55, 0.9), (0.5, 0.3), (0, 0.3)], (x, -4.3, -2.9), (0.15, -0.86, -0.5), "cast", 36, pair=True)
        d.cable([(x + 0.7, -3.6, -3.6), (5.2, -2.0, -3.8), (5.0, 0.8, -2.2), (4.6, 1.6, -0.9)], 0.2, "rubber", True, rib=0.12)
    d.lamp((-3.0, -3.2, 5.0), (0, -1, 0), 0.75)
    d.beam((-3.0, -2.2, 4.5), (0.5, 0.35, 0.9), "gun")
    d.plate(d.hit((3.0, 1.5, 5), UP)[0], (0.9, 1.5), d.hit((3.0, 1.5, 5), UP)[1], "steel")
    d.screws([(3.6, 1.0, -3.2), (3.6, 3.6, -3.2), (4.8, -3.0, 2.0)], LEFT, 0.16, pair=True)
    d.neck(3.1, "pistons")
    return d


@droid
def onder(new):
    """A watcher: one great camera on a boxy head, with all its wires at the back."""
    d = new(dict(main=GREY, second=RED, third=CREAM), 0.6, code="01", words=("DO NOT TOUCH LENS", "CLASS 2 LASER", "EYE SAFE 2 M"), glow=(1.0, 0.13, 0.03), spot=(-2.8, 0.5))
    shape = trim(block((0, 0.8, 0.4), (5.0, 5.8, 4.6), 0.35), wedge((0.8, 0.6, 0), 7.1), side_of((0, 0.7, 0.7), 6.1), side_of((0, -0.7, -0.7), 5.8), side_of((0, -0.75, 0.66), 5.9), k=0.15)
    d.body(shape, [("second", ahead(-3.0)), ("main", inside(behind(-3.0), above(2.8))), ("main", inside(behind(-3.0), below(2.8), above(-2.9))), ("main", inside(behind(-3.0), below(-2.9)))])
    d.lathe([(4.0, -1), (4.0, 0.5), (3.7, 0.9), (3.0, 0.9), (3.0, 0)], (-0.7, -5.0, 0.4), FRONT, "gun", 72, 0.1)
    d.around((-0.7, -5.9, 0.4), FRONT, 12, 3.38, 0.13)
    d.lens((-0.7, -6.0, 0.4), r=2.5, out=2.5, kind="ring", trim="gun", deep=1.0)
    d.hood((-0.7, -6.6, 0.4), FRONT, 2.35, 3.6)
    d.lens((3.75, -5.0, 2.6), r=0.75, out=0.9, kind="eye", glow="red", trim="steel", teeth=False)
    d.lens((3.75, -5.0, 0.6), r=0.5, out=0.7, kind="dark", trim="steel", teeth=False)
    d.leds([(3.75, -5, -0.9), (3.75, -5, -1.6)], FRONT, 0.15)
    d.fins((0, 2.4, 5.0), (3.4, 2.6), UP, 11)
    d.beam((2.9, -1.4, 5.5), (0.95, 0.75, 1.5), "third")
    d.lens((2.9, -2.8, 5.5), r=0.5, out=0.6, kind="deep", teeth=False)
    d.fan((5.05, 2.7, 0.9), LEFT, 1.8, pair=True)
    for k in range(5):
        z = 2.2 - 0.9 * k
        d.cable([(-2 + k, 6.6, z), (-2.2 + 1.1 * k, 8.4, z - 0.4), (-1.6 + 0.8 * k, 8.0, -4.4), (-1.0 + 0.5 * k, 4.0, -7.2)], 0.24, ("rubber", "wire0", "wire4", "wire1", "rubber")[k])
    d.screws([(4.9, -1.9, 3.6), (4.9, -1.9, -2.9), (4.9, 4.4, 3.4)], LEFT, 0.17, pair=True)
    d.aerial((-3.8, 4.4, 4.2), (-4.4, 5.6, 9.6))
    d.neck(2.8, "stack")
    return d


@droid
def bathos(new):
    """A diver: a riveted copper bell with thick windows in brass."""
    d = new(dict(main=TEAL, second=CREAM), 0.75, code="40 m", words=("DEPTH RATED", "CHECK SEALS", "OPEN SLOWLY"), glow=(0.45, 0.95, 0.75), spot=(4.6, 2.2))
    shape = join(egg((0, 0.6, 0.6), (6.9, 6.9, 6.5)), drum((0, 0.6, 0), UP, -5.8, -2.6, 6.3, 0.5), k=1.4)
    d.body(shape, [("copper", inside(above(-2.6), side_of(LEFT, 0))), ("copper", inside(above(-2.6), side_of((-1, 0, 0), 0))), ("main", below(-2.6))], gap=0.06, dents=0.10)
    d.lathe([(6.55, -0.5), (7.15, -0.5), (7.15, 0.5), (6.55, 0.5)], (0, 0.6, -2.7), UP, "brass", 96, 0.12)
    d.around((0, 0.6, -2.2), UP, 20, 6.85, 0.17, "brass")
    f = (0, -1, 0)
    d.lathe([(3.5, -2), (3.5, 0.5), (3.2, 0.8), (2.6, 0.8), (2.5, 0.2), (2.4, -0.8), (0, -0.8)], (0, -5.6, 0.9), f, "brass", 72, 0.12)
    d.around((0, -6.4, 0.9), f, 10, 2.93, 0.2, "steel")
    d.lens((0, -5.0, 0.9), r=1.5, out=0.7, kind="ring", trim="gun")
    d.lathe([(0, 0.35), (2.5, 0.35), (2.3, 0.72), (1.4, 1.1), (0, 1.25)], (0, -5.6, 0.9), f, "glass", 64, 0.0)
    for k in (-1, 0, 1):
        d.sweep([(1.15 * k, -6.3, -1.6), (1.15 * k, -7.5, -1.0), (1.15 * k, -7.75, 0.9), (1.15 * k, -7.5, 2.8), (1.15 * k, -6.3, 3.4)], 0.15, "brass", 12)
    d.lathe([(2.1, -1.5), (2.1, 0.5), (1.6, 0.6), (1.5, 0.1), (0, 0.1)], (6.2, 0.2, 1.2), LEFT, "brass", 56, 0.1, True)
    d.around((6.75, 0.2, 1.2), LEFT, 8, 1.85, 0.13, "steel", pair=True)
    d.lathe([(0, 0.2), (1.5, 0.2), (1.2, 0.5), (0, 0.75)], (6.2, 0.2, 1.2), LEFT, "glass", 48, 0, True)
    d.lathe([(0.9, -0.1), (0.9, 0.18), (0, 0.18)], (6.2, 0.2, 1.2), LEFT, "glow", 32, 0.05, True)
    d.lathe([(1.7, -1), (1.7, 0.5), (1.2, 0.8), (1.2, 1.3), (0, 1.3)], (0, 0.6, 6.7), UP, "brass", 6, 0.12)
    d.lamp((0, -2.2, 8.0), (0, -1, -0.12), 1.15)
    d.sweep([(0, -1.4, 8.0), (0, 0.2, 8.2), (0, 0.6, 7.6)], 0.32, "brass")
    d.sweep([(2.6, 5.6, 3.4), (3.4, 8.2, 3.0), (3.4, 8.8, -1.0), (2.4, 5.6, -5.4)], 0.55, "rubber", 20, 0.12, 0.5, True)
    d.lathe([(0.95, -0.4), (0.95, 0.4), (0.7, 0.7)], (2.6, 5.6, 3.4), (0.25, 0.9, 0.15), "brass", 6, 0.06, True)
    d.neck(3.9, "stack", foot="cast")
    return d


@droid
def halyard(new):
    """A ship's hand: a wide flat head like a hammer, an eye at each end."""
    d = new(dict(main=WHITE, second=ORANGE, third=GREY), 0.6, code="DECK 4", words=("RIGGING CREW", "KEEP CLEAR", "TETHER"), glow=ICE, spot=(0.6, 9), low=-4.6)
    bar = trim(block((0, 0.2, 2.2), (9.2, 3.9, 2.3), 1.0), wedge((0.72, 0.69, 0), 8.3), side_of((0, -0.55, 0.83), 5.0))
    shape = join(bar, trim(block((0, 0.6, -2.4), (3.7, 3.6, 3.0), 0.8), wedge((0.94, 0, -0.34), 4.0)), k=0.8)
    d.body(shape, [("second", side_of((-1, 0, 0), -5.6)), ("second", side_of(LEFT, -5.6)), ("main", inside(side_of((-1, 0, 0), 5.6), side_of(LEFT, 5.6), above(0.1))), ("third", below(0.1))])
    d.lens((7.0, -3.3, 2.1), r=1.55, out=1.6, kind="ring", trim="gun", pair=True)
    d.hood((7.0, -3.7, 2.1), FRONT, 1.5, 1.9, "second", True)
    d.visor((0, -3.72, 2.1), (4.2, 0.62), many=0, corner=0.4)
    d.lens((-1.6, -3.7, 2.1), r=0.45, out=0.35, kind="eye", glow="red", teeth=False)
    d.leds([(1.0 + 0.6 * k, -3.76, 2.1) for k in range(5)], FRONT, 0.12, stick=False)
    d.vent((0, -3.0, -2.2), (1.9, 1.3), FRONT, "gun", 7)
    d.piston((2.9, -1.6, -3.6), (6.2, -0.6, 0.0), 0.38, True)
    d.piston((2.9, 2.6, -3.6), (6.2, 2.2, 0.0), 0.38, True)
    d.beacon((0, 1.6, 4.5), UP, 0.8, "red", 1.7)
    d.handle((-4.4, 1.0, 4.45), (-2.0, 1.0, 4.45), 1.2)
    d.fins((3.4, 1.0, 4.45), (1.3, 1.9), UP, 7)
    d.screws([(x, -1.6, 4.6) for x in (1.2, 5.2, 6.4)], UP, 0.16, pair=True)
    d.screws([(1.5, -4, 3.6), (5.0, -4, 0.9), (2.5, -3, -1.0)], FRONT, 0.15, pair=True)
    d.cable([(1.4, 4.0, 1.2), (2.4, 6.0, 0.4), (2.4, 5.8, -3.6), (1.6, 2.8, -6.6)], 0.32, "rubber", True, rib=0.12)
    d.hub((9.0, 0.6, 2.2), LEFT, 1.35, "cast", True, 5, out=0.9)
    d.neck(3.0, "joint")
    return d


@droid
def gant(new):
    """A stripped machine: an open frame with its works showing and a cluster of eyes."""
    d = new(dict(main=OLIVE, second=ORANGE), 0.95, code="7", words=("SALVAGE", "LIVE PARTS", "RETURN TO YARD"), glow=(1.0, 0.09, 0.02), spot=(3.4, 3.4), low=-5.2)
    crown = trim(block((0, 1.2, 3.4), (5.4, 6.0, 2.5), 0.9), side_of((0, -0.55, 0.83), 6.3), side_of((0, 0.6, 0.8), 6.4), wedge((0.85, 0, 0.52), 6.0), above(1.7), k=0.25)
    core = join(crown, block((0, 1.2, -0.4), (3.3, 4.2, 4.6), 0.5))
    d.body(hollow(core, block((0, -5, 4.2), (1.1, 2.4, 1.6), 0.2)), [("main", inside(above(1.75), side_of(LEFT, 1.6))), ("second", inside(above(1.75), side_of((-1, 0, 0), -1.6))), ("cast", below(1.75))])
    d.lens((0, -3.6, 4.0), (0, -1, 0), 0.72, 1.0, "steel", kind="ring")
    d.beam((0, -3.0, 4.0), (1.05, 1.5, 0.3), "gun")
    for (x, z, r, kind) in ((-1.5, 0.2, 1.55, "ring"), (1.75, 0.9, 1.0, "deep"), (1.2, -1.5, 0.7, "eye"), (2.9, -0.7, 0.55, "deep"), (-3.3, 1.4, 0.5, "eye")):
        d.lens((x, -3.6, z), r=r, out=1.5 * r ** 0.5, kind=kind, trim="gun" if r > 0.9 else "steel", teeth=r > 0.9, deep=1.6)
    d.fan((3.5, 2.6, -0.4), LEFT, 1.9, "gun", True)
    d.prism([(-1.4, -0.6), (1.0, -0.6), (1.4, 0.6), (-1.0, 0.6)], (0, -3.4, -3.2), FRONT, 1.0, "cast", bev=0.12)
    d.sweep([(3.9, -3.8, 2.3), (4.4, -4.6, -0.6), (3.6, -3.9, -3.4), (2.2, -2.7, -4.4)], 0.32, "steel", 16, pair=True)
    d.sweep([(4.4, 5.6, 2.3), (4.8, 5.4, -1.6), (3.0, 4.2, -4.4)], 0.32, "steel", 16, pair=True)
    d.sweep([(4.35, -4.4, -0.8), (5.4, -1.0, -1.9), (4.75, 5.4, -1.4)], 0.22, "steel", 14, pair=True)
    for k in range(5):
        d.cable([(-3.0, 0.2 + 0.7 * k, 1.6), (-4.4 - 0.1 * k, -1.0 + 0.6 * k, 0.4), (-4.1, -1.6 + 0.5 * k, -2.8), (-2.4, -1.2 + 0.5 * k, -4.9)], 0.17, f"wire{k}")
    d.cable([(3.1, -1.8, -3.0), (4.3, -2.6, -3.8), (3.4, -2.2, -5.6), (1.8, -0.8, -6.8)], 0.3, "rubber", rib=0.13)
    d.lathe([(1.2, -2), (1.2, 2.2), (1.05, 2.4), (0.4, 2.4), (0.4, 2.9), (0, 2.9)], (0, 5.6, -1.6), UP, "brass", 48, 0.1)
    d.beam((0, 5.6, -0.6), (1.35, 0.22, 1.3), "gun", BACK)
    d.aerial((3.6, 5.0, 4.6), (4.4, 6.4, 12.0))
    d.aerial((3.0, 5.2, 4.6), (3.2, 6.8, 9.0), spring=False)
    d.screws([(2.6, -2.4, 6), (2.6, 1.6, 6), (4.4, 2.0, 5)], (0.3, 0, 1), 0.18, pair=True)
    d.neck(3.0, "pistons")
    return d


@droid
def pike(new):
    """A runner: a long armoured snout, narrow eyes at the sides and plates laid over each other."""
    d = new(dict(main=NAVY, second=GREY, third=ORANGE), 0.55, code="P9", words=("FAST RESPONSE", "PUSH TO RELEASE", "DATA PORT"), glow=ICE, spot=(3.9, 1.3), low=-4.0)
    skull = join(egg((0, 2.6, 1.4), (4.9, 6.2, 4.7)), capsule((0, 0, 0.4), (0, -7.4, -1.6), 3.7, 2.1), k=2.0)
    shape_of = shape = trim(skull, side_of((0, -0.36, 0.93), 4.4), wedge((0.95, -0.12, 0.28), 4.35), side_of((0, 0.12, -1), 4.0), side_of(FRONT, 8.6), k=0.4)
    eye = sides(block((3.8, -3.2, 1.0), (1.3, 2.0, 0.62), 0.25, -14, 14))
    shape = hollow(shape, eye)
    nose, jaw = side_of((0, 1, 0.3), -5.4), side_of((0, -0.16, 1), -1.4)
    d.body(shape, [("second", nose), ("second", inside(outside(nose), jaw)), ("main", inside(outside(nose), outside(jaw), behind(1.8))), ("main", inside(outside(nose), outside(jaw), ahead(1.8), side_of(LEFT, 0))),
                   ("main", inside(outside(nose), outside(jaw), ahead(1.8), side_of((-1, 0, 0), 0)))], dents=0.03)
    d.solid(inside(sides(block((3.8, -3.2, 1.0), (2.6, 2.2, 0.8), 0.25, -14, 14)), lambda p: shape_of(p) + 0.42), "screen")
    for y in (-4.3, -3.2, -2.1):
        at, way = d.hit((3.4, y, 1.0 - 0.25 * (y + 3.2)), (1, -0.3, 0.1))
        d.lens(np.array(at) - 0.15 * way, way, 0.36, 0.3, "gun", kind="eye", teeth=False, pair=True, deep=0.5)
    for k in range(3):
        d.beam((0, 0.4 + 2.1 * k, 5.1 + 0.55 * k - 0.25 * k * k), (0.42, 1.15, 0.6), "third" if k == 1 else "second", (0, -0.34 + 0.32 * k, 1), up=(0, 1, 0.3), bev=0.15)
    d.lens((0, -8.0, -1.4), (0, -1, -0.1), 0.95, 0.8, "gun", kind="deep")
    for x in (1.5,):
        d.lens((x, -7.7, -2.3), (0.2, -1, -0.1), 0.36, 0.5, "steel", kind="dark", teeth=False, pair=True)
    d.vent((3.35, -1.6, -1.6), (1.4, 0.6), (1, -0.18, -0.05), "gun", 4, pair=True, screws=False)
    d.hub((4.3, 3.2, 0.8), LEFT, 1.7, "second", True, 6, out=1.2)
    d.solid(trim(sides(block((5.6, 7.2, 3.6), (0.2, 4.2, 0.75), 0.14, 24)), behind(3.4)), "third")
    d.solid(trim(sides(block((5.55, 6.4, 1.6), (0.2, 3.2, 0.55), 0.14, 12)), behind(3.4)), "second")
    d.piston((1.5, -4.0, -3.0), (1.6, -0.9, -6.0), 0.3, True)
    d.socket((0, 8.6, 1.6), BACK, 0.9)
    d.screws([(2.0, -4.6, 2), (2.6, -0.6, 4), (3.0, 4.6, 5)], (0.4, 0, 1), 0.15, pair=True)
    d.neck(2.9, "joint")
    return d


@droid
def ember(new):
    """A furnace hand: a welder's mask with two round eyes and filters on its cheeks."""
    d = new(dict(main=RED, second=BLACK, third=CREAM), 0.9, code="F-3", words=("FURNACE CREW", "HOT SURFACE", "1200 C"), glow=(1.0, 0.33, 0.04), spot=(2.6, 2.0))
    skull = join(egg((0, 0.9, 1.4), (5.7, 6.2, 5.0)), drum((0, 0.4, 0), UP, -5.4, 1.0, 5.2, 0.6), k=1.2)
    mask = trim(join(egg((0, 0.4, 1.0), (6.3, 7.1, 5.7)), capsule((0, -1.0, 0), (0, -2.0, -4.6), 5.6, 3.8), k=1.4), ahead(-0.6), side_of((0, -0.95, 0.32), 6.3), side_of((0, -0.9, -0.42), 6.2), k=0.35)
    shape = hollow(join(skull, mask), sides(drum((2.35, -5.6, 1.2), (0.12, -1, 0.05), -0.4, 4, 1.95, 0.1)))
    d.body(shape, [("main", inside(ahead(-0.6), above(-1.3))), ("third", inside(ahead(-0.6), below(-1.3))), ("second", inside(behind(-0.6), above(-1.8))), ("cast", inside(behind(-0.6), below(-1.8)))], dents=0.09)
    d.lens((2.35, -5.35, 1.2), (0.12, -1, 0.05), 1.55, 1.3, "steel", kind="ring", pair=True)
    d.around((2.40, -5.75, 1.22), (0.12, -1, 0.05), 6, 1.78, 0.0001 + 0.1, pair=True)
    way = unit((0.62, -0.75, -0.25))
    d.lathe([(1.5, -1.6), (1.5, 0.1), (1.85, 0.2), (1.85, 1.9), (1.6, 2.1), (1.35, 2.1), (1.3, 1.8), (0, 1.8)], (3.3, -4.4, -3.1), way, "gun", 56, 0.09, True)
    for off in (0.5, 0.85, 1.2):
        d.lathe([(0.22 + off - 0.15, 1.8), (0.22 + off - 0.15, 1.95), (0.22 + off - 0.03, 1.95), (0.22 + off - 0.03, 1.8)], (3.3, -4.4, -3.1), way, "steel", 40, 0.02, True)
    d.vent((0, -6.0, -2.6), (0.95, 1.1), (0, -0.93, -0.36), "steel", 5, screws=False)
    d.prism([(-0.55, -2.4), (0.55, -2.4), (0.8, 2.4), (-0.8, 2.4)], (0, -6.35, 2.1), (0, -0.95, 0.32), 0.5, "third", up=(0, 0.32, 0.95), bev=0.15)
    d.screws([(0, -7, 3.7), (0, -7, 0.4)], FRONT, 0.17)
    d.hub((5.8, 0.4, 1.0), LEFT, 1.6, "cast", True, 6, out=1.5)
    d.sweep([(4.2, 5.0, 2.6), (4.6, 7.2, 3.6), (4.7, 7.4, 6.4)], 0.62, "copper", 24, pair=True)
    d.lathe([(0.8, -0.2), (0.8, 0.9), (0.6, 0.9), (0.55, 0.2), (0, 0.2)], (4.7, 7.4, 6.2), UP, "gun", 32, pair=True)
    d.cable([(4.5, -3.0, -4.6), (6.2, -0.8, -5.6), (5.8, 3.0, -5.0), (4.4, 4.4, -3.2)], 0.42, "rubber", True, rib=0.12)
    d.screws([(3.6, -3.6, 4), (4.7, -1.6, 3.6), (4.8, -1.8, -0.6)], (0.7, -0.6, 0.3), 0.18, pair=True)
    d.neck(3.5, "bellows", foot="cast")
    return d


def picture(out, names, step=0.11, samples=64, views=((-32, 9), (0, 2), (88, 6), (150, 20)), wide=520, high=520):
    for name in names:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        ALL[name](lambda *a, **k: Droid(name, *a, step=step, **k)).finish()
        looks.studio(samples)
        for k, (turn, tip) in enumerate(views):
            looks.shoot(f"{out}/{name}-{k}.png", turn, tip, wide, high, far=72.0)


SMALL = 0.0014              # m on the drone for every cm here


def far(name, most=4500):
    """heads/far/NAME.glb: the same with few triangles and no pictures, for a drone that is one of many."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(HERE / f"{name}.glb"))
    for thing in [t for t in bpy.data.objects if t.type == "MESH"]:
        bpy.context.view_layer.objects.active = thing
        less = thing.modifiers.new("Less", "DECIMATE")
        less.ratio = min(1.0, (200 if thing.name.startswith("glass") else most) / len(thing.data.polygons))
        bpy.ops.object.modifier_apply(modifier="Less")
    (HERE / "far").mkdir(exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(HERE / "far" / f"{name}.glb"), export_image_format="NONE")


def light(name, size=1024):
    """The light one for on a drone: far fewer points, its wear in pictures. Its face to +x, standing on 0, 0, 0."""
    scene = bpy.context.scene
    things = [t for t in scene.collection.all_objects if t.type == "MESH"]
    low = min((t.matrix_world @ v.co).z for t in things for v in t.data.vertices)
    clear = [t for t in things if t.name == "glass"]
    solid = [t for t in things if t.name != "glass"]
    for thing in things:
        bpy.context.view_layer.objects.active = thing
        faces = sum(len(p.vertices) - 2 for p in thing.data.polygons)
        less = thing.modifiers.new("Less", "DECIMATE")
        less.ratio = min(1.0, (7000 if thing.name in ("main", "steel", "gun") else 1200 if thing.name == "glass" else 4000) / faces)
        bpy.ops.object.modifier_apply(modifier="Less")
    bpy.ops.object.select_all(action="DESELECT")
    for thing in solid:
        thing.select_set(True)
    bpy.context.view_layer.objects.active = one = solid[0]
    bpy.ops.object.join()
    one.name = name
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.0015)
    bpy.ops.object.mode_set(mode="OBJECT")
    scene.cycles.samples, scene.render.bake.margin = 8, 4
    images = {}
    for what in ("Base Color", "Roughness", "Metallic", "Emission Color"):
        image = images[what] = bpy.data.images.new(f"{name} {what}", size, size, float_buffer=what != "Base Color" and what != "Emission Color")
        undo = []
        for look in one.data.materials:
            nodes, links = look.node_tree.nodes, look.node_tree.links
            shader, out = nodes["Principled BSDF"], next(n for n in nodes if n.type == "OUTPUT_MATERIAL")
            glow, there = nodes.new("ShaderNodeEmission"), nodes.new("ShaderNodeTexImage")
            there.image, nodes.active = image, there
            socket = shader.inputs[what]
            if what == "Emission Color" and shader.inputs["Emission Strength"].default_value == 0:
                glow.inputs[0].default_value = (0, 0, 0, 1)
            elif socket.links:
                links.new(socket.links[0].from_socket, glow.inputs[0])
            else:
                v = socket.default_value
                glow.inputs[0].default_value = tuple(v) if socket.type == "RGBA" else (v, v, v, 1)
            links.new(glow.outputs[0], out.inputs[0])
            undo.append((nodes, links, shader, out, glow, there))
        bpy.ops.object.bake(type="EMIT")
        for nodes, links, shader, out, glow, there in undo:
            links.new(shader.outputs[0], out.inputs[0])
            nodes.remove(glow)
            nodes.remove(there)
    rough, metal = (np.array(images[w].pixels[:], np.float32).reshape(-1, 4)[:, 0] for w in ("Roughness", "Metallic"))
    mixed = bpy.data.images.new(f"{name} Surface", size, size)
    mixed.colorspace_settings.name = "Non-Color"
    mixed.pixels.foreach_set(np.stack((np.ones_like(rough), rough, metal, np.ones_like(rough)), 1).ravel())
    look = bpy.data.materials.new(name)
    look.use_nodes = True
    nodes, links = look.node_tree.nodes, look.node_tree.links
    shader = nodes["Principled BSDF"]
    for image, to in ((images["Base Color"], "Base Color"), (images["Emission Color"], "Emission Color"), (mixed, None)):
        image.pack()
        read = nodes.new("ShaderNodeTexImage")
        read.image = image
        if to:
            links.new(read.outputs[0], shader.inputs[to])
        else:
            apart = nodes.new("ShaderNodeSeparateColor")
            links.new(read.outputs[0], apart.inputs[0])
            links.new(apart.outputs[1], shader.inputs["Roughness"])
            links.new(apart.outputs[2], shader.inputs["Metallic"])
    shader.inputs["Emission Strength"].default_value = 2.0
    one.data.materials.clear()
    one.data.materials.append(look)
    one.data.polygons.foreach_set("material_index", np.zeros(len(one.data.polygons), np.int32))
    window = bpy.data.materials.new("Glass")
    window.use_nodes = True
    shader = window.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value, shader.inputs["Alpha"].default_value, shader.inputs["Roughness"].default_value = (0.05, 0.06, 0.07, 1), 0.22, 0.04
    window.surface_render_method = "BLENDED"
    place = Matrix.Rotation(math.pi / 2, 4, "Z") @ Matrix.Scale(SMALL, 4) @ Matrix.Translation((0, -0.6, -low))
    for thing in (one, *clear):
        thing.data.transform(place)
        thing.data.update()
    for thing in clear:
        thing.data.materials.clear()
        thing.data.materials.append(window)
        thing.select_set(True)
    one.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(HERE / f"{name}.glb"), use_selection=True, export_image_format="JPEG", export_jpeg_quality=88)
    tall = max(v.co.z for t in (one, *clear) for v in t.data.vertices)
    print("@", name, "mm high", round(1000 * tall, 1), "triangles", sum(len(p.vertices) - 2 for t in (one, *clear) for p in t.data.polygons), flush=True)


if __name__ == "__main__":
    what, *rest = sys.argv[sys.argv.index("--") + 1:]
    if what == "list":
        print(len(ALL), " ".join(ALL))
    elif what == "draft":
        picture(rest[0], rest[1:] or ALL)
    elif what == "save":
        for name in rest[1:]:
            picture(rest[0], [name], 0.07, 128, ((-32, 9),), 1000, 1000)
            bpy.ops.wm.save_as_mainfile(filepath=str(HERE / f"{name}.blend"), compress=True)
            light(name)
            far(name)
    elif what == "far":
        for name in rest:
            far(name)
