"""Kuri, a courier: teal and cream, a peaked head with a screen for a face. Our own, after the look of a delivery droid."""

from body import *  # noqa: F401,F403
import bpy

from body import BACK, DOWN, FINGERS, FRONT, LEFT, RIGHT, UP, Body, above, below, block, capsule, drum, frame, hollow, inside, join, math, np, oval, outside, side_of, slab, trim, wedge

TEAL, CREAM = (0.013, 0.215, 0.235), (0.72, 0.60, 0.36)
INKS = {"white": (0.8, 0.8, 0.78), "ink": (0.02, 0.02, 0.022), "yellow": (0.75, 0.50, 0.02), "orange": (0.55, 0.13, 0.02), "red paint": (0.42, 0.012, 0.02)}


def bird(size):
    """Our courier's mark: a swallow in flight."""
    line = [(-1, .12), (-.45, .30), (-.12, .16), (.25, .62), (.95, .80), (.42, .22), (.62, .05), (.98, .02), (.64, -.14), (.30, -.22), (.10, -.62), (-.45, -.95), (-.18, -.30), (-.50, -.08)]
    return [(size * x, size * y) for x, y in line][::-1]


def badge(d, at, way, size, plate="yellow", up=UP):
    a = np.arange(28) * 2 * math.pi / 28
    d.sticker([(1.45 * size * math.cos(t), size * math.sin(t)) for t in a], at, way, plate, up, 0.02)
    d.sticker(bird(0.80 * size), at, way, "ink", up, 0.05)


def code(d, at, way, wide=1.6, high=1.1):
    """A white label with stripes."""
    d.sticker([(-wide / 2, -high / 2), (wide / 2, -high / 2), (wide / 2, high / 2), (-wide / 2, high / 2)], at, way, "white", out=0.02)
    p, n = d.hit(at, way)
    f = frame(n)
    for k, w in enumerate((.05, .1, .04, .04, .11, .06, .1, .04, .08)):
        x = (-0.40 + 0.1 * k) * wide
        d.prism([(-w / 2, -high * .1), (w / 2, -high * .1), (w / 2, high * .36), (-w / 2, high * .36)], p + x * f[0] + 0.045 * n, n, 0.1, "ink", bev=0)


def make(step=0.2):
    d = Body("Kuri", dict(main=TEAL, second=CREAM), INKS, 0.28, step, glow=(0.95, 0.93, 0.78))
    head(d), trunk(d), arm(d), leg(d)
    return d


def head(d):
    d.on("head")
    # The cap, with a deep peak open below.
    cap = trim(block((0, -3.5, 182.6), (8.9, 14.8, 4.5), 0.7), wedge((0.62, 0, 0.78), 149.9), side_of((0, -0.42, 0.91), 175.3), side_of((0, 0.35, 0.94), 175.6), side_of((0, -0.447, -0.894), -154.4), k=0.3)
    cap = hollow(cap, block((0, -14.8, 178.0), (7.7, 6.6, 4.6), 0.5), k=0.15)
    d.shell(cap, [("second", side_of(FRONT, -0.6)), ("second", side_of(BACK, 0.6))])
    d.slots([(5, 4, 187), (5, -3, 187), (-5, 4, 187), (-5, -3, 187), (5, -9, 187), (-5, -9, 187)], UP, up=FRONT)
    for s in (1, -1):
        d.slots([(9 * s, -2.2, 184.8), (9 * s, 1.0, 180.0), (9 * s, 3.0, 184.6)], (s, 0, 0), 1.2, 0.45)
        badge(d, (9 * s, 6.0, 181.8), (s, 0, 0), 1.75)
        d.letters("配達員", (9 * s, -6.4, 181.6), (s, 0, 0), 2.5, "ink")
    # Teal below it: a box behind, the cheeks in front.
    back = trim(block((0, 4.0, 175.0), (7.4, 7.2, 4.6), 0.6), side_of((0, 0.6, -0.8), -132.8))
    cheek = trim(block((0, -5.4, 173.6), (7.7, 3.6, 6.4), 0.7), side_of((0, 0.55, -0.83), -141.6), side_of((0, 0.7, 0.7), 121.0))
    d.shell(back, [("main", side_of(UP, 175.2)), ("main", side_of(DOWN, -175.2))])
    for s in (1, -1):
        code(d, (7.4 * s, 3.2, 177.2), (s, 0, 0))
        d.sticker([(-.8, -.55), (.8, -.55), (.8, .55), (-.8, .55)], (7.4 * s, 7.4, 177.3), (s, 0, 0), "orange")
        d.slots([(7.4 * s, 9.6, 173.2), (7.4 * s, 0.6, 173.4)], (s, 0, 0), 0.9, 0.4)
    d.vent((0, 11.2, 175.6), (4.6, 2.2), BACK, slats=5)
    d.shell(cheek, [("main", None)])
    d.hub((7.4, -4.6, 175.8), LEFT, 2.1, "main", True, 6, "gun", 0.7)
    for s in (1, -1):
        d.slots([(7.7 * s, -7.6, 170.6), (7.7 * s, -7.6, 178.4), (7.7 * s, -4.4, 170.0)], (s, 0, 0), 0.9, 0.4)
    d.solid(block((0, 0, 174.5), (6.2, 8.5, 5.0), 0.5), "gun", coarse=1.5)
    # The face.
    d.solid(trim(block((0, -10.4, 173.8), (6.9, 2.6, 6.9), 0.5), side_of((0, -0.93, 0.37), 77.0)), "gun")
    f = (0, -1, 0.0)
    d.visor((0, -13.0, 175.0), (4.9, 4.2), f, corner=0.9)
    d.prism([(-4.5, -3.7), (4.5, -3.7), (4.5, 3.7), (-4.5, 3.7)], (0, -13.1, 175.0), f, 0.12, "glow", bev=0)
    d.prism(bird(2.6), (0, -13.15, 175.1), f, 0.1, "ink", bev=0)
    d.lens((3.4, -12.9, 168.8), FRONT, 0.75, 0.7, "gun", kind="deep", teeth=False)
    d.lens((1.1, -12.9, 168.8), FRONT, 0.45, 0.5, "gun", kind="dark", teeth=False)
    d.leds([(-3.4 + 0.9 * k, -12.9, 168.7) for k in range(3)], FRONT, 0.16, "red", False)
    d.sweep([(-5.0, -11.0, 167.6), (-5.0, -14.4, 167.2), (-4.6, -15.2, 167.2), (4.6, -15.2, 167.2), (5.0, -14.4, 167.2), (5.0, -11.0, 167.6)], 0.42, "second", 14)
    d.aerial((-6.4, 9.4, 186.0), (-7.0, 10.6, 199.0), 0.17)
    # Neck
    d.on("neck")
    d.lathe([(3.4, -5), (3.4, 0.5), (4.1, 0.9), (4.1, 2.2), (3.2, 2.6), (3.2, 6.0), (3.9, 6.4), (3.9, 7.4), (0, 7.4)], (0, 2, 163), UP, "gun", 56, 0.12)
    d.solid(hollow(trim(drum((0, 2.6, 0), UP, 160.0, 169.0, 5.6, 0.5), side_of((0, -0.75, 0.66), 107.5)), drum((0, 2.0, 0), UP, 150, 180, 4.6, 0.1)), "main")
    for s in (1, -1):
        d.cable([(3.6 * s, -1.4, 169.6), (5.0 * s, -3.4, 167.4), (5.3 * s, -2.0, 163.6), (4.6 * s, 0.6, 161.0)], 0.75, "rubber", rib=0.14)
        d.cable([(2.0 * s, 6.6, 169.4), (2.6 * s, 8.8, 166.6), (2.8 * s, 8.4, 163.0), (2.4 * s, 6.0, 160.6)], 0.5, "rubber", rib=0.14)


def trunk(d):
    d.on("chest")
    # In front a big cream box, teal round its foot; black shoulders over it.
    front = trim(block((0, -5.6, 151.4), (13.8, 8.8, 9.9), 1.5), wedge((0.985, 0, 0.17), 38.9), side_of((0, -0.90, -0.44), -53.4), side_of((0, -0.93, 0.37), 68.6), k=0.8)
    d.shell(front, [("second", above(146.4)), ("main", inside(below(146.4), above(120)))])
    badge(d, (0, -15, 153.4), FRONT, 2.6)
    d.letters("K-0523", (6.4, -15, 144.2), FRONT, 1.7, "white")
    d.sticker([(-1.2, -1.1), (1.2, -1.1), (1.2, 1.1), (-1.2, 1.1)], (-5.6, -15, 144.2), FRONT, "orange")
    d.letters("90", (-5.6, -15, 144.2), FRONT, 1.2, "white", out=0.06)
    d.slots([(s * x, -15, z) for s in (1, -1) for x, z in ((11.4, 148.6), (10.8, 157.8), (11.6, 144.0))])
    for s in (1, -1):
        d.slots([(14 * s, -8, 148.4), (14 * s, -2, 148.4), (14 * s, -8, 144.0)], (s, 0, 0))
    yoke = trim(block((0, -2.2, 161.4), (12.8, 10.4, 3.4), 0.8), side_of((0, -0.60, 0.80), 136.2), wedge((0.5, 0, 0.87), 146.0), k=0.4)
    yoke = hollow(yoke, drum((0, 2, 0), UP, 150, 180, 6.4, 0.2))
    d.shell(yoke, [("gun", None)])
    d.sticker([(-4.4, -.62), (4.4, -.62), (4.4, .62), (-4.4, .62)], (-1.4, -13, 160.6), FRONT, "yellow")
    d.letters("この面を上に ▲", (-1.4, -13, 160.6), FRONT, 0.85, "ink", out=0.06)
    d.leds([(5.0 + 1.1 * k, -13, 160.6) for k in range(3)], FRONT, 0.2, "red")
    d.hub((11.6, -8.4, 157.0), (0.93, -0.36, 0), 2.5, "second", True, 8, "second", 0.5)
    # Its frame: black, open at the side.
    rib = hollow(slab([(-6, 142), (7, 142), (9, 147), (9, 160), (4, 164), (-6, 164)], -12.4, 12.4, 0.5), slab([(-3.5, 146), (3.4, 146), (-1.2, 154)], -30, 30, 0.4), slab([(5.6, 147.5), (6.4, 153), (1.6, 153)], -30, 30, 0.4))
    d.solid(rib, "gun")
    d.solid(block((0, 1, 152), (9.4, 7.0, 9.0), 0.8), "cast", coarse=1.4)
    d.solid(slab([(-2.5, 150.5), (6, 150.5), (6, 154.5), (-2.5, 154.5)], -12.9, 12.9, 0.4), "main")
    # Its back: batteries.
    pack = trim(block((0, 10.4, 152.0), (10.6, 5.0, 10.6), 1.0), side_of((0, 0.86, 0.5), 88.2), side_of((0, 0.86, -0.5), -64.6), wedge((0.9, 0.42, 0), 14.0), k=0.5)
    d.shell(pack, [("main", above(154.6)), ("second", inside(below(154.6), above(147.4))), ("main", below(147.4))])
    d.vent((0, 15.3, 151.0), (5.0, 2.2), BACK, slats=6)
    d.slots([(s * 7.4, 16, z) for s in (1, -1) for z in (157.0, 152.6, 149.0, 145.6)], BACK)
    d.handle((-3.4, 12.0, 161.0), (3.4, 12.0, 161.0), 2.2, look="gun", r=0.45)
    d.letters("配達員", (0, 16, 156.6), BACK, 2.2, "white")
    # What the axle of the arms turns in.
    d.lathe([(5.6, 0), (5.6, 1.6), (5.0, 2.0), (0, 2.0)], (11.2, 1.5, 158), LEFT, "cast", 64, 0.15, True)
    d.around((13.2, 1.5, 158), LEFT, 12, 5.05, 0.15, pair=True)
    # The waist: a black drum of plates, and the ring it turns on.
    d.on("waist")
    for k in range(8):
        w = 9.4 - 0.4 * abs(k - 2.6)
        d.solid(oval((0, 1.0), w, w * 0.70, 126.0 + 2.05 * k, 127.75 + 2.05 * k, 0.5), "rubber")
    d.solid(oval((0, 1.0), 7.4, 5.0, 124.5, 144.0, 0.3), "gun", coarse=1.5)
    d.on("hips")
    ring = hollow(oval((0, 1.0), 13.4, 9.6, 121.4, 125.6, 0.7), oval((0, 1.0), 9.6, 6.4, 123.6, 130, 0.2))
    d.shell(ring, [("main", None)])
    d.slots([(x, -12, 123.5) for x in (-6.5, 6.5)], FRONT, 1.8, 0.6, LEFT)
    for s in (1, -1):
        d.sweep([(12.6 * s, -4.6, 123.6), (15.0 * s, -4.0, 123.6), (15.4 * s, 1, 123.6), (15.0 * s, 5.6, 123.6), (12.6 * s, 6.2, 123.6)], 0.55, "main", 14)
    d.beam((0, -9.4, 124.2), (2.6, 2.6, 0.8), "main", bev=0.3)
    d.beam((0, -10.1, 124.2), (1.5, 1.7, 0.4), "gun")
    # The hips: a cream shield, black plates and the axle of the legs.
    d.solid(join(block((0, 1, 114.5), (7.4, 6.6, 8.0), 1.0), drum((0, 1, 109), LEFT, -7.8, 7.8, 5.0, 0.5)), "gun")
    shield = trim(block((0, -6.2, 112.0), (7.0, 3.0, 8.6), 0.8), wedge((0.86, 0, -0.5), -48.8), side_of((0, -0.85, -0.52), -51.2), k=0.4)
    d.shell(shield, [("second", above(114.2)), ("second", below(114.2))])
    d.sticker([(-1.3, -1.3), (1.3, -1.3), (1.3, 1.3), (-1.3, 1.3)], (0, -12, 110.6), FRONT, "orange")
    d.sticker(bird(1.0), (0, -12, 110.6), FRONT, "white", out=0.05)
    d.screws([(3.0, -12, 117.6), (2.0, -12, 106.2)], FRONT, 0.26, "cast", pair=True)
    seat = trim(block((0, 7.4, 113.6), (7.2, 3.0, 6.6), 0.9), side_of((0, 0.8, -0.6), -58.6), k=0.4)
    d.shell(seat, [("main", None)])
    d.vent((0, 10.4, 115.0), (4.0, 1.9), BACK, slats=5)


def arm(d):
    # The axle, and the fork on it that the arm hangs in.
    d.on("shoulder.L")
    y = 1.5
    d.lathe([(0, 0), (4.3, 0), (4.3, 2.6), (0, 2.6)], (13.0, y, 158), LEFT, "gun", 56, 0.2)
    cheeks = join(drum((22, y, 158), BACK, -6.6, 6.6, 4.9, 0.4), slab([(14.9, 154.2), (22, 153.3), (22, 162.7), (14.9, 162.4)], y - 6.6, y + 6.6, 0.5, 1))
    cheeks = hollow(cheeks, block((25.0, y, 158), (8.4, 4.1, 12), 0.3))
    d.shell(cheeks, [("second", None)])
    d.solid(hollow(slab([(13.6, 162.0), (14.2, 165.4), (17.8, 166.0), (20.6, 162.0)], y - 3.6, y + 3.6, 0.6, 1), block((25.0, y, 158), (8.6, 9, 4.9), 0.1)), "gun")
    for way, at in ((FRONT, y - 6.6), (BACK, y + 6.6)):
        d.hub((22, at, 158), way, 3.3, "gun", many=8, inner="cast", out=0.6)

    d.on("upper_arm.L")
    d.lathe([(0, -3.9), (4.2, -3.9), (4.5, -3.5), (4.5, 3.5), (4.2, 3.9), (0, 3.9)], (22, y, 158), BACK, "cast", 56, 0.15)
    d.solid(block((22.8, y, 153.4), (3.4, 3.5, 4.2), 0.5), "gun")
    shell_ = trim(block((23, y, 145.4), (5.1, 6.4, 7.2), 1.0), side_of((0.9, 0, 0.44), 87.6), side_of((-0.96, 0, -0.28), -58.6), side_of((0.7, -0.7, 0), 21.8), side_of((0.7, 0.7, 0), 23.8), k=0.5)
    d.shell(shell_, [("second", side_of((-1, 0, 0), -19.9)), ("main", side_of((1, 0, 0), 19.9))])
    d.beam((23.2, -4.9, 145.8), (2.6, 4.2, 0.25), "gun", FRONT, bev=0.2)
    d.hub((23.2, -5.0, 147.4), FRONT, 1.7, "gun", many=6, out=0.5)
    d.slots([(29, -2.6, 141.4), (29, 5.4, 141.4), (29, 1.5, 149.4), (29, 5.4, 148.0)], LEFT, 1.5)
    d.slots([(24, 9, 149.4), (24, 9, 141)], BACK)
    d.on("elbow.L")
    d.lathe([(0, -1), (4.1, -1), (4.1, 5.4), (4.9, 5.4), (4.9, 7.2), (4.4, 7.6), (0, 7.6)], (23, 1.5, 138.6), DOWN, "gun", 64, 0.15)
    for k in range(3):
        d.lathe([(4.0, 0), (4.22, 0.1), (4.22, 0.4), (4.0, 0.5)], (23, 1.5, 137.4 - 1.2 * k), DOWN, "steel", 64, 0.05)
    # The fork of the elbow
    d.solid(hollow(join(trim(drum((23, 1.5, 0), UP, 128.0, 133.2, 4.7, 0.6), k=0.2), drum((23, 1.5, 128), LEFT, -4.9, 4.9, 3.9, 0.5), k=1.0), block((23, 1.5, 125), (2.9, 9, 6.6), 0.3)), "main")
    d.hub((27.9, 1.5, 128), LEFT, 2.2, "gun", many=6, inner="cast", out=0.6)
    d.lathe([(2.0, 0), (2.0, 0.4), (1.2, 0.6), (0, 0.6)], (18.1, 1.5, 128), RIGHT, "gun", 40, 0.1)

    d.on("forearm.L")
    d.lathe([(0, -2.75), (3.5, -2.75), (3.7, -2.3), (3.7, 2.3), (3.5, 2.75), (0, 2.75)], (23, 1.5, 128), LEFT, "cast", 56, 0.1)
    fore = join(capsule((23, 1.5, 126), (23, 1.3, 109.5), 3.4, 3.5), block((23, 1.5, 117.0), (3.7, 4.4, 5.4), 1.4), k=1.4)
    fore = trim(fore, above(108.6), side_of((1, 0, 0), 26.6), side_of((-1, 0, 0), -19.4), below(125.0), k=0.4)
    d.shell(fore, [("main", above(114.0)), ("main", below(114.0))])
    d.beam((26.55, 1.5, 119.0), (1.7, 3.6, 0.18), "gun", LEFT, bev=0.15)
    d.slots([(30, 3.8, 112.0), (30, -1.0, 112.0)], LEFT, 1.0, 0.45)
    d.letters("右左"[1], (30, 1.4, 111.4), LEFT, 1.7, "white")
    d.on("wrist.L")
    d.lathe([(0, 0), (3.5, 0), (3.5, 1.7), (2.9, 2.0), (2.9, 4.2), (2.3, 4.6), (0, 4.6)], (23, 1.3, 109.0), DOWN, "gun", 56, 0.12)
    d.on("forearm.L")
    d.cable([(23, 5.4, 121.0), (23, 8.2, 122.6), (23, 8.6, 118.0), (23, 6.0, 114.6), (23, 4.8, 113.6)], 0.62, "rubber", rib=0.14)
    d.on("wrist.L")
    d.beam((23, 1.2, 103.6), (1.5, 2.2, 1.9), "cast", bev=0.3)

    hand(d)


def hand(d):
    """Black, four fingers and a thumb of hard links."""
    d.on("hand.L")
    d.lathe([(0, -2.4), (1.7, -2.4), (1.7, 2.4), (0, 2.4)], (23, 1, 102), BACK, "cast", 32, 0.15)
    palm = trim(block((23.3, 1.0, 96.8), (1.55, 4.3, 4.6), 0.6), side_of((0, -0.75, 0.66), 67.0), side_of((0, 0.75, 0.66), 68.5), k=0.4)
    palm = join(palm, block((23.1, 1.0, 100.4), (1.35, 1.9, 2.2), 0.4), block((22.0, -2.4, 98.2), (1.5, 1.5, 1.7), 0.4))
    d.shell(palm, [("gun", None)])
    d.beam((25.0, 1.0, 97.0), (2.6, 2.6, 0.15), "rubber", LEFT, bev=0.1)
    d.beam((21.7, 1.2, 96.2), (2.9, 3.0, 0.15), "rubber", RIGHT, bev=0.1)
    d.screws([(25.2, 1 + y, 93.4) for y in (-3, -1, 1, 3)], LEFT, 0.2)
    for name, y in FINGERS.items():
        y += 1
        for part, top, long in (("1", 92.5, 4.2), ("2", 88.3, 3.9 if name in ("middle", "ring") else 3.3)):
            d.on(f"{name}{part}.L")
            d.lathe([(0, -0.82), (0.85, -0.82), (0.85, 0.82), (0, 0.82)], (23.3, y, top), BACK, "cast", 28, 0.08)
            d.prism([(-0.8, -long + 0.75), (0.8, -long + 0.75), (0.8, -0.6), (-0.8, -0.6)], (23.3, y - 0.78, top), FRONT, 1.56, "gun", bev=0.22)
            d.beam((22.45, y, top - long / 2), (0.55, long / 2 - 0.9, 0.1), "rubber", RIGHT, bev=0.06)
            if part == "2":
                d.lathe([(0, -0.5), (0.72, -0.5), (0.72, 0.5), (0.4, 0.95), (0, 1.0)], (23.3, y, top - long + 0.8), DOWN, "rubber", 24, 0.1)
    way = np.array((-1.0, -2.4, -3.5)) / np.linalg.norm((1.0, 2.4, 3.5))
    for part, at, long in (("1", (21.8, -3.0, 98.5), 4.36), ("2", (20.8, -5.4, 95.0), 3.6)):
        d.on(f"thumb{part}.L")
        d.lathe([(0, -0.95), (0.95, -0.95), (0.95, 0.95), (0, 0.95)], at, LEFT, "cast", 28, 0.08)
        d.beam(np.array(at) + way * long / 2, (0.8, 0.8, long / 2 - 0.4), "gun", way, LEFT, 0.22)
        if part == "2":
            d.lathe([(0, -0.6), (0.74, -0.6), (0.74, 0.3), (0.4, 0.8), (0, 0.85)], np.array(at) + way * (long - 0.3), way, "rubber", 24, 0.1)


def leg(d):
    x = 11.5
    d.on("thigh.L")
    # Up here a teal block on the axle, then black plates, then the big shell.
    hip = trim(join(block((x + 1.4, 1, 109.6), (4.7, 5.4, 6.8), 0.9), drum((x + 1.4, 1, 109), LEFT, -4.7, 4.7, 5.6, 0.7), k=0.6), side_of((0, -0.7, 0.7), 80.4), k=0.4)
    d.shell(hip, [("main", None)])
    d.hub((x + 6.1, 1, 109), LEFT, 3.4, "main", many=6, inner="gun", out=0.8)
    d.hub((x + 1.4, -4.5, 107.4), FRONT, 2.0, "main", many=6, inner="gun", out=0.6)
    d.slots([(x - 1.6, -9, 112.4), (x + 4.4, -9, 112.4), (x - 1.8, -9, 104.4), (x + 4.6, -9, 104.4)], FRONT, 0.9, 0.4)
    for k in range(3):
        d.solid(block((x + 0.8, 1, 101.6 - 1.9 * k), (4.3 + 0.3 * k, 4.9 + 0.3 * k, 0.8), 0.35), "gun")
    d.lathe([(0, -4), (3.7, -4), (3.7, 4), (0, 4)], (x, 1, 99.4), UP, "cast", 48, 0.15)
    d.on("leg.L")
    thigh = trim(block((x + 0.8, 0.0, 76.2), (6.9, 8.2, 20.4), 1.1), side_of((0, -0.90, -0.44), -18.9), side_of((0, 0.92, -0.40), -16.6), side_of((0.985, 0, -0.17), 8.6), side_of((-0.985, 0, -0.17), -15.2),
                 side_of((0.7, -0.7, 0), 17.6), side_of((-0.7, -0.7, 0), 0.2), side_of((0.7, 0.7, 0), 17.6), side_of((-0.7, 0.7, 0), 0.2), k=0.5)
    window = block((x + 0.8, -8.6, 85.6), (3.4, 1.3, 4.9), 0.25)
    thigh = hollow(thigh, block((x, 8.0, 60.5), (4.6, 14.6, 9.0), 0.5), window)
    split = side_of((1, 0, 0), x + 0.8)
    d.shell(thigh, [("main", inside(above(70.2), split)), ("main", inside(above(70.2), outside(split))), ("second", below(70.2))])
    d.letters("90kgまで", (x + 0.8, -12, 74.0), FRONT, 2.3, "white")
    d.slots([(x + 0.8 + s * a, -12, z) for s in (1, -1) for a, z in ((4.6, 93.2), (4.8, 71.8))])
    d.slots([(x + 9, -5, z) for z in (93.0, 80.0, 71.8)], LEFT)
    # Black covers with ribs on both sides.
    for side, at in ((1, x + 8.5), (-1, x - 6.6)):
        cover = [(-3.3, -8.4), (2.2, -8.4), (3.5, -5.8), (3.5, 8.4), (-3.3, 8.4)]
        d.prism([(side * u, v) for u, v in cover][::side], (at, 1.4, 84.0), (side, 0, 0), 1.0, "gun", bev=0.25)
        d.prism([(side * u * 0.72, v * 0.80) for u, v in cover][::side], (at + 0.2 * side, 1.4, 84.6), (side, 0, 0), 0.6, "rubber", bev=0.12)
        for k in range(4):
            d.beam((at + 0.25 * side, 1.4, 79.6 + 3.2 * k), (2.2, 0.25, 0.25), "gun", (side, 0, 0), bev=0.1)
    d.hub((x + 6.0, 0, 60), LEFT, 3.3, "second", many=8, inner="second", out=0.6)
    d.hub((x - 4.4, 0, 60), RIGHT, 3.0, "second", many=8, inner="second", out=0.6)
    d.sweep([(x + 0.4, 8.2, 71.6), (x + 0.4, 10.8, 69.0), (x + 0.4, 11.4, 65.4), (x + 0.4, 10.0, 62.0), (x + 0.4, 8.2, 60.4)], 0.3, "orange", 10)
    for k in (-1, 1):
        d.sweep([(x + 0.4 + 0.5 * k, 8.2, 71.6), (x + 0.4 + 0.5 * k, 10.8, 69.0), (x + 0.4 + 0.5 * k, 11.4, 65.4), (x + 0.4 + 0.5 * k, 10.0, 62.0), (x + 0.4 + 0.5 * k, 8.2, 60.4)], 0.3, "orange", 10)
    d.cable([(x + 3.0, 7.0, 94.4), (x + 3.4, 10.6, 95.0), (x + 3.6, 11.2, 89.0), (x + 3.2, 10.4, 83.0), (x + 3.0, 7.0, 82.0)], 0.62, "rubber", rib=0.14)

    d.on("shin.L")
    d.lathe([(0, -4.0), (4.0, -4.0), (4.3, -3.6), (4.3, 3.6), (4.0, 4.0), (0, 4.0)], (x, 0, 60), LEFT, "cast", 64, 0.12)
    line = [(-3.6, 62), (-4.6, 50), (-3.4, 34), (-2.8, 20), (-2.6, 12), (4.4, 12), (3.8, 24), (5.0, 34), (8.0, 45), (7.6, 54), (4.0, 62)]
    calf = hollow(slab(line, x - 3.7, x + 3.7, 0.5), slab([(-1.4, 53), (4.6, 53), (0.6, 45.4)], -40, 40, 0.3), slab([(5.6, 50.6), (5.4, 45.6), (2.0, 44.2)], -40, 40, 0.3), slab([(-1.2, 43.0), (4.0, 41.6), (0.4, 34.4)], -40, 40, 0.3),
                  slab([(-0.8, 31.0), (2.4, 32.4), (1.6, 23.4), (-0.4, 23.4)], -40, 40, 0.3))
    d.solid(calf, "gun")
    d.solid(slab([(-1.6, 57), (3.5, 57), (5.6, 46), (2.8, 32), (1.6, 20), (-1.4, 20), (-1.8, 40)], x - 2.2, x + 2.2, 0.3), "rubber", coarse=1.4)
    d.sweep([(x, -4.7, 57.0), (x, -4.7, 50.0), (x, -4.2, 44.0)], 0.34, "steel", 10, 0.3, 0.8)          # a chain down its front
    for y, z in ((6.2, 52.2), (4.2, 38.4), (-2.4, 36.0), (-2.9, 54.0)):
        d.lathe([(0, 0), (0.75, 0), (0.75, 0.25), (0.4, 0.3), (0.35, 0.05), (0, 0.05)], (x + 3.7, y, z), LEFT, "steel", 24, 0.04)
        d.lathe([(0, 0), (0.75, 0), (0.75, 0.25), (0.4, 0.3), (0.35, 0.05), (0, 0.05)], (x - 3.7, y, z), RIGHT, "steel", 24, 0.04)
    d.beam((x, -4.9, 40.6), (1.5, 1.6, 1.6), "gun", bev=0.3)
    d.lathe([(0, -2.6), (3.0, -2.6), (3.0, 2.6), (0, 2.6)], (x, 1, 10), LEFT, "cast", 48, 0.15)
    d.shock((x, -6.4, 39.4), (x, -8.0, 14.6), "shin.L", "foot.L", 1.25, "red paint")

    d.on("foot.L")
    fork = hollow(slab([(4.2, 21.5), (0.2, 23.0), (-2.6, 18.0), (-9.6, 13.4), (-11.4, 10.0), (-9.0, 6.4), (0, 4.6), (4.6, 6.6), (5.4, 12.0)], x - 4.8, x + 4.8, 0.6), slab([(12, 40), (-9.0, 40), (-7.6, 15.2), (-2.8, 13.0), (-2.6, 7.0), (12, 4.0)], x - 3.1, x + 3.1, 0.3))
    d.solid(fork, "main")
    d.hub((x + 4.8, 1, 10), LEFT, 2.4, "gun", many=0, inner="cast", out=0.7)
    d.hub((x - 4.8, 1, 10), RIGHT, 2.4, "gun", many=0, inner="cast", out=0.7)
    d.hub((x + 4.8, -7.4, 9.4), LEFT, 1.5, "gun", many=0, inner="gun", out=0.5)
    d.hub((x - 4.8, -7.4, 9.4), RIGHT, 1.5, "gun", many=0, inner="gun", out=0.5)
    d.shape = fork
    d.slots([(x + 8, 2.6, 17.6), (x + 8, 3.6, 14.4)], LEFT, 0.8, 0.5)
    d.beam((x, -8.2, 13.6), (1.6, 1.4, 1.4), "gun", bev=0.25)
    shoe = trim(block((x, -9.6, 3.6), (5.4, 13.0, 3.6), 0.9), side_of((0, -0.36, 0.93), 10.2), side_of((0, 0.3, 0.95), 4.4), side_of((0.8, -0.6, 0), 24.4), side_of((-0.8, -0.6, 0), 6.0), k=0.7)
    toe = side_of(FRONT, 9.5)                            # behind here it is the foot
    knuckle = drum((x, -9.5, 2.2), LEFT, -9, 9, 2.2, 0.1)
    d.shell(shoe, [("second", inside(toe, above(1.5)))], thick=0.5)
    d.solid(inside(shoe, side_of(FRONT, 9.7), below(1.6)), "rubber")
    d.solid(inside(lambda p: shoe(p) + 0.5, side_of(FRONT, 9.6)), "gun", coarse=1.4)
    # The wheel at its heel
    d.lathe([(3.3, -1.3), (4.2, -1.3), (4.2, 1.3), (3.3, 1.3), (3.3, -1.3)], (x, 9.4, 4.2), LEFT, "rubber", 64, 0.25)
    d.lathe([(3.05, -0.9), (3.4, -0.9), (3.4, 0.9), (3.05, 0.9), (3.05, -0.9)], (x, 9.4, 4.2), LEFT, "steel", 64, 0.05)
    d.beam((x, 9.4, 4.2), (3.3, 0.5, 0.7), "gun", LEFT, bev=0.12)
    d.solid(slab([(2.0, 4.6), (6.4, 3.2), (9.6, 3.2), (9.6, 5.2), (6.2, 6.6), (3.4, 9.0)], x - 0.9, x + 0.9, 0.3), "gun")
    d.lathe([(0, -1.6), (1.1, -1.6), (1.1, 1.6), (0, 1.6)], (x, 9.4, 4.2), LEFT, "cast", 28, 0.1)

    d.on("toe.L")
    d.shell(shoe, [("second", inside(side_of(BACK, -9.8), above(1.5)))], thick=0.5)
    d.solid(inside(shoe, side_of(BACK, -9.9), below(1.6)), "rubber")
    d.solid(inside(lambda p: shoe(p) + 0.5, side_of(BACK, -9.7)), "gun", coarse=1.4)
    d.solid(inside(knuckle, lambda p: shoe(p) + 0.25), "cast", coarse=1.2)
    d.shape = shoe
    d.slots([(x + s * 3.2, -13.6, 9) for s in (1, -1)], UP, 1.3, 0.5, FRONT)



def parcel(rig):
    """The box it carries, held to its chest. Hidden until it is needed."""
    d = Body("Parcel", {"main": (0.34, 0.19, 0.095)}, INKS, 0.0, 0.3)
    d.inks = {**INKS, "tape": (0.30, 0.17, 0.08)}
    d.on("chest")
    at = (0, -31.0, 119.0)
    d.shell(block(at, (20.6, 13.5, 10.5), 0.35), [("main", None)])
    d.sticker([(-2.6, -13.6), (2.6, -13.6), (2.6, 13.6), (-2.6, 13.6)], at, UP, "tape", FRONT)
    d.sticker([(-2.6, -2.6), (2.6, -2.6), (2.6, 2.6), (-2.6, 2.6)], (0, -31, 126.9), FRONT, "tape")
    d.sticker(bird(4.0), (0, -31, 117.0), FRONT, "ink")
    d.sticker([(-4.5, -3), (4.5, -3), (4.5, 3), (-4.5, 3)], (12.5, -30, 119), UP, "white", FRONT)
    d.letters("KURI 0523", (12.5, -31, 119), UP, 1.2, "ink", FRONT, out=0.05)
    code(d, (13.5, -40, 113.0), FRONT, 7, 4)
    other = d.finish()
    box = bpy.data.objects["Parcel chest"]
    there = box.matrix_world.copy()
    box.parent, box.parent_type, box.parent_bone = rig, "BONE", "chest"
    bpy.context.view_layer.update()
    bpy.data.objects.remove(other)
    box.matrix_world, box.name = there, "Parcel"
    box.hide_render = box.hide_viewport = True
    return box
