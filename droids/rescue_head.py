"""The head and neck of the orange rescue droid, after two pictures of it."""

import math

import display

from body import BACK, FRONT, LEFT, RIGHT, UP, block, drum, form, hollow, join, np, outside, side_of, slab, soft, twin

COATS = {"main": dict(tone=(0.62, 0.17, 0.018), grain=True), "plastic": dict(tone=(0.018, 0.018, 0.019), grain=True), "second": dict(tone=(0.30, 0.30, 0.305), edge=(0.47, 0.48, 0.50), wear=0.35, reach=0.16),
         "orange": dict(tone=(0.60, 0.16, 0.012), wear=0.3)}


# What the viewer lists, and can switch off. Screws belong to what they hold.
NAMES = [*(("Head", one) for one in ("Orange cap", "Side frames", "Camera box", "Cameras", "Screen", "Upper roller", "Lower roller", "Cheek heat sinks",
                                     "Side tubes", "Back arms", "Red buttons", "Antennas", "Back heat sink", "Black skull")),
         *(("Neck", one) for one in ("Top plate", "Hanger", "Tilt motor", "Yoke", "Axle", "Brackets", "Spine", "Throat plates", "Throat rails", "Turning motors", "Toothed ring", "Cables", "Cable clamps"))]

SPLIT = -6.6, 175.8              # where the unit with the cameras and the screen meets the skull: behind it, and below it
BACK_ = 5.6, 7.0                 # how far the skull reaches to the sides at the back; the frames beside it are clear of it
ARM = 5.45, 6.55                  # the arms of the heat sink at the back, from side to side
HOLE = (0, 4.6, 174.7)           # right through the head, from side to side
# The lower edge of the cap, seen from the side, front to back. The metal below keeps this far from it, all along; both end as far out.
SEAM, GAP, FLUSH = [(-9.7, 175.75), (-6.9, 175.9), (-3.9, 179.4), (-1.0, 181.5), (11.4, 181.7)], 0.20, 6.9


# The skull tilts to the sides on a motor of its own, above the one it nods on. To make room for that, all of the skull is this much
# higher than it is drawn here.
LIFT, TILT = 3.0, (0, 2.6, 171.5)
PLATE = TILT[2] - LIFT + 1.8, TILT[2] - LIFT + 2.65           # the bottom and top of the plate that the skull stands on


def skull_(d):
    d.bones["head.tilt"], d.raised["head.tilt"] = ("head", np.array(TILT, float)), LIFT
    return d.on("head.tilt")


def beside(line, far):
    """A line of straight pieces, moved to its right by so much everywhere."""
    line = np.array(line, float)
    way = np.diff(line, axis=0)
    right = np.stack((way[:, 1], -way[:, 0]), 1) / np.linalg.norm(way, axis=1)[:, None]
    a, b = np.vstack((right[:1], right)), np.vstack((right, right[-1:]))
    return [tuple(p) for p in line + far * (a + b) / (1 + (a * b).sum(1))[:, None]]


def screw(d, at, way, r=0.285, kind="button", stick=True):
    """Real ones, r: half its head. button: ISO 7380, a low round head, for covers; 0.285 is an M3, 0.38 an M4.
    cap: ISO 4762, a tall round head on a washer, for what carries something; 0.35 is an M4."""
    p, n = d.hit(at, way) if stick else (np.array(at, float), np.array(way, float))
    start = (at[0] * 7.3 + at[1] * 3.1 + at[2] * 5.7) % 1.05                 # no two stopped at the same angle
    key = (0.40 if kind == "button" else 0.50) * r                           # half its key hole, from corner to corner
    six = lambda a, now: 0.866 / np.cos((a + start) % (math.pi / 3) - math.pi / 6) if now < key * 1.02 else np.ones(len(a))
    if kind == "button":
        top = 0.58 * r
        dome = [(r * math.cos(t), 0.08 * r + (top - 0.08 * r) * math.sin(t)) for t in np.linspace(0, 1.05, 7)]
        line = [(0, -0.1), (r, -0.1), *dome, (key * 1.25, top * 0.99), (key * 1.08, top * 0.97), (key, top * 0.88), (key, top * 0.2), (0, top * 0.12)]
        d.lathe(line, p, n, "steel", 60, 0.0, poly=six)
    else:
        d.lathe([(0, -0.1), (1.42 * r, -0.1), (1.42 * r, 0.20 * r), (0, 0.20 * r)], p, n, "steel", 48, 0.02 * r / 0.3)
        top = 1.25 * r
        d.lathe([(0, 0), (0.97 * r, 0), (r, 0.24 * r), (r, top - 0.12 * r), (r * 0.90, top), (key * 1.2, top), (key * 1.05, top - 0.04 * r), (key, top - 0.10 * r), (key, top * 0.45), (0, top * 0.40)], p, n, "steel", 60, 0.0, poly=six)


def head(d):
    for part in (cap, face, sides_, back, neck):
        part(d)


def cap(d):
    skull_(d).called("Orange cap")
    # Flat plates: a sloping front, a level top, sides that lean in and reach down beside the camera.
    side = [(-10.5, 180.9, 0.3), (-9.6, 182.2), (-4.4, 186.0), (3.8, 186.5), (6.8, 184.9), (9.0, 182.9), (11.4, 182.4, 0.2), (*SEAM[-1], 0.1), *SEAM[-2:0:-1], (*SEAM[0], 0.3), (-10.6, 176.6, 0.3)]
    whole = form(twin([(3.5, 186.8, 0.4), (4.4, 186.2, 0.3), (6.3, 182.9, 0.3), (6.9, 182.0, 0.2), (6.9, 175.0, 0.1)]), side, twin([(5.8, 11.6), (FLUSH, 9.9), (FLUSH, -9.7), (6.5, -10.8)]), 0.16, 0.4)
    whole = hollow(whole, block((0, -9.2, 177.2), (5.75, 4.6, 3.75), 0.15), form(twin([(3.0, 185.8), (5.6, 182.2), (6.0, 170)]), [(-7.0, 170), (-7.0, 182), (-4.0, 185.2), (3.2, 185.6), (8.4, 181.6), (8.4, 170)], None, 0.3), k=0.05)
    d.shell(whole, [("main", None)], dents=0.0)
    for s in (1, -1):
        for y in (-4.6, -0.9, 2.8, 6.5):                          # a row along its lower edge, and two beside the window
            screw(d, (5.89 * s, y, 183.6), (0.867 * s, 0, 0.5), 0.30)
        for y, z in ((-5.75, 178.95), (-7.45, 176.95)):
            screw(d, (12 * s, y, z), (s, 0, 0), 0.30)


def slit(d, at, rim, a, b, lean, look):
    """A cap in each end of a roller: a rim, and in it a lower face with a slit cut through, leaning back by so many degrees."""
    r, (c, s) = rim[0][0], (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    turn = lambda y, z: (at[1] + y * c + z * s, at[2] - y * s + z * c)
    edge = [(*turn((r + 0.03) * math.cos(t), (r + 0.03) * math.sin(t)), 0.02) for t in np.radians(np.arange(0, 360, 5))]
    cut = [(*turn(y * 0.15, z * r * 0.80), 0.05) for y, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for way in (1, -1):
        d.lathe(rim, at, (way, 0, 0), look, 96, 0.07)
        d.plate(edge, a * way, b * way, look, [cut], bevel=0.03, reach=0.1)


def bare():
    """The outside of the black skull and the unit with the cameras and the screen before it, as one: cut apart (see seat) they are flush."""
    under = lambda y: float(np.interp(y, *zip(*SEAM[-2:]))) - GAP
    skull = form(twin([(4.8, 184.0), (BACK_[0], 181.4), (BACK_[0], 178.0), (5.2, 176.4), (4.7, 172.6), (4.7, 170.5, 0.2)]),
                 [(-7.6, 180.44), (0, 184.0), (8.0, 182.5), (8.2, under(8.2), 0.1), (12.6, under(11.4), 0.3), (12.9, 177.0, 0.4), (8.9, 177.0, 0.3), (8.9, 170.5, 0.3), (6.1, 170.5, 0.3), (6.1, 171.6), (-3.46, 171.6), (-6.4, 175.4), (-6.4, 175.8), (-7.6, 176.2)],
                 twin([(BACK_[0], -9), (BACK_[0], 12.9, 0.8)]), 0.3)
    # Its sides come in towards the bottom just as those of the skull do.
    unit = form(twin([(BACK_[0], 183.0), (BACK_[0], 178.0), (5.2, 176.4), (4.99, 174.8)]), [(-11.7, 180.7, 0.5), (SPLIT[0], 180.9), (-2.0, 180.9), (-2.0, 174.8), (-10.4, 174.8), (-10.4, 175.8), (-11.7, 175.8, 0.5)], twin([(4.6, -2.0), (BACK_[0], -4.0), (BACK_[0], -11.7, 0.6)]), 0.3)
    # In front, below the cameras, it goes on down as a jaw that holds the two rollers: one under the camera, one in between them.
    # Its sides are flush with those above.
    jaw = form(twin([(5.2, 176.4), (4.7, 172.6), (4.7, 171.4), (3.1, 169.5), (3.1, 168.0)]), [(-9.0, 175.6), (3.0, 176), (1.0, 171.0), (-5.4, 167.4), (-8.6, 168.4)], None, 0.4)
    # It stops short of the plate that the skull stands on (see neck), with a gap between them right across.
    jaw = hollow(jaw, block((0, 4.3, 169.65), (8, 5.0, 8.5), 0.12), k=0.12)
    first = form(twin([(5.2, 176.4), (4.9, 174.15, 0.4)]), [(-11.0, 176.4), (-5.0, 176.4), (-5.0, 174.15), (-10.6, 174.15)], None, 0.3)
    second = form(twin([(3.1, 171.4), (3.1, 168.4)]), [(-10.9, 171.2), (-6.0, 171.2), (-5.2, 168.4), (-10.4, 168.6)], None, 0.3)
    return join(join(skull, unit, k=0.01), jaw, first, second, k=0.05)


def seat(p, more=0.0):
    """Where that unit is: in front of SPLIT and above its floor. Below 0 inside."""
    return np.maximum(p[..., 1] - SPLIT[0], SPLIT[1] - p[..., 2]) - more


def face(d):
    skull_(d).called("Camera box")
    # The camera: a black box with two eyes, one above the other, on its right.
    box = hollow(bare(), lambda p: -seat(p, -0.015), k=0.15)
    split = side_of((1, 0, 0), -2.75)
    d.shell(box, [("gun", split), ("gun", outside(split))], gap=0.10, thick=0.25, dents=0.0)
    d.called("Cameras")
    for z in (179.62, 177.08):                                    # two cameras, each in a housing of its own
        at = (-4.2, -11.7, z)
        d.lathe([(0, -0.3), (1.06, -0.3), (1.06, 0.12), (0.98, 0.20), (0.90, 0.20), (0.90, 0.55), (0.84, 0.62), (0.76, 0.62), (0.70, 0.30), (0.62, 0.22), (0.60, 0.05), (0, 0.05)], at, FRONT, "gun", 72, 0.03)
        d.lathe([(0.77, 0.56), (0.85, 0.56), (0.85, 0.66), (0.77, 0.66)], at, FRONT, "steel", 72, 0.02)
        d.lathe([(0.40, 0.04), (0.61, 0.04), (0.61, 0.12), (0.40, 0.07)], at, FRONT, "cast", 56, 0.01)
        d.lathe([(0, 0.03), (0.42, 0.03), (0.36, 0.11), (0.2, 0.16), (0, 0.18)], at, FRONT, "screen", 48, 0.0)
        d.lathe([(0, 0.15), (0.69, 0.15), (0.62, 0.27), (0.42, 0.37), (0.2, 0.42), (0, 0.43)], at, FRONT, "glass", 56, 0.0)
    d.called("Camera box")
    for x, z in ((-1.98, 180.0), (4.98, 180.0), (4.98, 176.6), (-1.98, 176.6)):
        screw(d, (x, -20, z), FRONT, 0.24)
    # Its screen: LEDs behind glass, in a raised frame.
    d.called("Screen")
    x, z, w, h = 1.5, 178.3, 5.2, 2.9
    d.solid(hollow(block((x, -11.75, z), (w / 2 + 0.28, 0.26, h / 2 + 0.28), 0.16), block((x, -12.2, z), (w / 2 + 0.06, 0.6, h / 2 + 0.06), 0.1), k=0.08), "cast")
    frames, there, size = display.vitals(), ((x - w / 2) / 100, (z - h / 2 + LIFT - TILT[2]) / 100), (w / 100, h / 100)
    d.looks["vitals"], d.screens["vitals"] = display.look("vitals", frames, there, size), dict(frames=frames, at=there, size=size, rate=8)
    d.beam((x, -11.72, z), (w / 2 + 0.1, h / 2 + 0.1, 0.05), "screen", bev=0)
    d.beam((x, -11.76, z), (w / 2, h / 2, 0.05), "vitals", bev=0)
    # Under it, one thing hung from another: block, roller, block, roller.
    d.called("Upper roller")
    d.lathe([(0, -5.6), (1.8, -5.8), (2.05, -5.5), (2.05, -3.6), (1.9, -3.5), (1.9, 3.5), (2.05, 3.6), (2.05, 5.5), (1.8, 5.8), (0, 5.6)], (0, -10.2, 172.3), LEFT, "gun", 72, 0.08)
    slit(d, (0, -10.2, 172.3), [(1.22, 5.5), (1.5, 5.5), (1.5, 6.1), (1.22, 6.1)], 5.5, 5.94, 0, "gun")
    d.called("Lower roller")
    d.lathe([(0, -3.8), (1.8, -4.2), (2.05, -3.9), (2.05, 3.9), (1.8, 4.2), (0, 3.8)], (0, -9.6, 167.2), LEFT, "gun", 72, 0.08)
    slit(d, (0, -9.6, 167.2), [(1.45, 4.1), (1.9, 4.1), (1.9, 4.8), (1.65, 5.1), (1.45, 5.1)], 4.1, 4.92, 30, "orange")
    d.shape = drum((0, -9.6, 167.2), LEFT, -4.2, 4.2, 2.05, 0.1)
    d.letters("GP", (2.4, -20, 167.6), FRONT, 0.75, "white")


def sides_(d):
    skull_(d)
    # A frame milled out of a plate, below the cap: hollows between its ribs.
    # Its upper edge follows that of the cap, and its face is flush with it. All of its hollows are filled with black, set back a little.
    upper = lambda end: [(y, z, 0.4) for y, z in beside([(-9.9, SEAM[0][1]), *SEAM[1:-1], (end, float(np.interp(end, *zip(*SEAM[-2:]))))], GAP)]
    lower = [(5.2, 177.5), (2.6, 176.7), (2.2, 173.6), (0.4, 170.9, 1.2), (-3.0, 170.8, 1.2), (-4.9, 172.6), (-5.2, 174.4)]
    line = [(-9.9, 174.4, 0.3), *upper(10.1), (10.2, 178.3, 0.5), *lower]
    holes = [[(1.5, 180.45), (6.0, 180.5), (3.8, 178.5)], [(7.2, 180.5), (8.4, 180.5), (8.4, 178.9), (5.3, 178.4)], [(-1.2, 179.3), (-0.2, 179.9), (2.5, 178.1), (0.8, 177.2), (-1.2, 177.3)], [(-4.2, 175.3), (-2.3, 175.7), (-2.3, 174.3), (-4.2, 173.8)], [(-1.2, 176.3), (1.2, 176.1), (1.0, 174.1), (-1.2, 173.2)]]
    pane = [(-5.65, 176.2), (-4.3, 176.2), (-2.25, 178.9), (-3.45, 178.8)]
    for s in (1, -1):
        d.called("Side frames")
        # Behind its face a layer without hollows, clear of the skull. What carries it is a spacer round each screw, as long as it is far to the skull there.
        d.plate(line, (BACK_[0] + GAP) * s, 6.2 * s, "second", bevel=0.10)
        d.plate(line, 6.2 * s, FLUSH * s, "second", [*holes, pane], bevel=0.10, reach=0.4)
        for hole in (*holes, pane):                               # black at the bottom of each, a little larger than the hole
            middle = np.mean(hole, axis=0)
            d.plate([tuple(p) for p in middle + 1.11 * (np.array(hole) - middle)], 6.05 * s, 6.55 * s, "screen", bevel=0.02, reach=0.2)
        for y, z in ((9.3, 180.7), (9.3, 178.95), (0.4, 180.68), (-8.8, 174.98), (-6.3, 174.98), (-3.0, 172.3), (0.3, 172.2)):
            screw(d, (FLUSH * s, y, z), (s, 0, 0), 0.22, stick=False)
            deep = 4.9 if y < -5 else float(np.interp(z, (172.6, 176.4, 178.0), (4.7, 5.2, BACK_[0]))) - 0.1
            d.lathe([(0, deep), (0.42, deep), (0.42, 6.0), (0, 6.0)], (0, y, z), (s, 0, 0), "steel", 48, 0.02)
        # A heat sink ahead of it, at the cheek: between the roller and the frame, touching neither.
        d.called("Cheek heat sinks")
        d.plate([(-7.85, 171.05), (-5.45, 171.05), (-5.45, 174.18), (-7.85, 174.18)], 4.3 * s, 5.75 * s, "steel", bevel=0.05, reach=0.12)
        for k in range(6):
            d.beam((6.29 * s, -6.65, 173.96 - 0.54 * k), (1.14, 0.10, 0.61), "steel", (s, 0, 0), bev=0.03)
        # One end of the hole through the head: a steel sleeve in a black collar.
        d.called("Side tubes")
        at = (0, *HOLE[1:])
        d.lathe([(2.15, 4.0), (2.15, 5.45), (1.45, 5.45), (1.45, 4.0)], at, (s, 0, 0), "gun", 72, 0.08)
        d.lathe([(1.45, 5.3), (1.72, 5.4), (1.72, 5.62), (1.30, 5.62), (1.30, 0)], at, (s, 0, 0), "steel", 72, 0.05)
        d.called("Back arms")
        # They carry the heat sink behind: each goes round under the end of the hole and stands with a foot on an ear of the neck's plate.
        # Two bolts go up through that into the foot. They touch nothing else: beside the skull, below its wide back and the frame.
        under = [(HOLE[1] + 2.5 * math.cos(t), HOLE[2] + 2.5 * math.sin(t), 0.02) for t in np.radians(np.linspace(-100, 15, 29))]
        d.plate([(6.95, 176.7, 0.4), (10.3, 176.7), (10.9, 175.0), (11.2, 172.6), (10.5, 171.3), (6.4, PLATE[1]), (2.9, PLATE[1], 0.15), (2.9, 172.2, 0.5), *under], ARM[0] * s, ARM[1] * s, "second", bevel=0.14, reach=0.8)
        for y in (3.65, 5.2):
            screw(d, (sum(ARM) / 2 * s, y, PLATE[0]), (0, 0, -1), 0.28, "cap", False)
        for y, z in ((9.7, 175.35), (9.7, 172.95)):             # two bolts, each on a raised pad, into the end of the heat sink behind
            d.lathe([(0, 0), (0.82, 0), (0.82, 0.22), (0, 0.22)], ((ARM[1] - 0.1) * s, y, z), (s, 0, 0), "second", 72, 0.05)
            screw(d, ((ARM[1] + 0.12) * s, y, z), (s, 0, 0), 0.44, "cap", False)


def aerial(d, at):
    """On the side of the skull, on two hinges: the lower one tilts it to the front and back, the upper one to the sides.
    On those a spring, a body in steps, and a thin whip."""
    d.lathe([(0, -2.3), (0.98, -2.3), (0.98, -1.70), (0, -1.70)], at, LEFT, "gun", 64, 0.06)
    d.lathe([(0, -1.75), (0.86, -1.75), (0.86, -1.36), (0, -1.36)], at, LEFT, "steel", 6, 0.05)
    d.lathe([(0, -1.4), (0.60, -1.4), (0.60, -0.56), (0, -0.56)], at, LEFT, "steel", 48, 0.04)
    d.lathe([(0, -0.6), (0.2, -0.6), (0.2, 0.5), (0, 0.5)], at, LEFT, "steel", 24, 0)
    screw(d, at + (0.52, 0, 0), LEFT, 0.30, "cap", False)

    upper = at + (0, 0, 1.55)
    for s, way in ((".L", (1, 1, 1)), (".R", (-1, 1, 1))):         # what is made for .L is made for .R too
        d.bones["aerial.fold" + s], d.bones["aerial.lean" + s] = ("head.tilt", (at + (0, 0, LIFT)) * way), ("aerial.fold" + s, (upper + (0, 0, LIFT)) * way)
        d.raised["aerial.fold" + s] = d.raised["aerial.lean" + s] = LIFT
    d.joints += [("aerial.fold.L", "x", -90, 60), ("aerial.lean.L", "y", -45, 90)]
    d.on("aerial.fold.L")                                           # an eye on the lower bolt, with a fork on top
    d.lathe([(0, -0.52), (0.70, -0.52), (0.70, 0.52), (0, 0.52)], at, LEFT, "gun", 72, 0.08)
    d.lathe([(0, 0.3), (0.44, 0.3), (0.44, 0.74), (0.68, 0.84), (0.68, 1.02), (0, 1.02)], at, UP, "gun", 64, 0.04)
    ear = [(upper[0] + 0.42 * math.cos(t), upper[2] + 0.42 * math.sin(t), 0.02) for t in np.radians(np.linspace(0, 180, 25))]
    for side in (1, -1):
        d.plate([*ear, (upper[0] - 0.42, at[2] + 0.95, 0.02), (upper[0] + 0.42, at[2] + 0.95, 0.02)], upper[1] + 0.31 * side, upper[1] + 0.53 * side, "gun", bevel=0.04, across=1, reach=0.1)
    d.lathe([(0, -0.5), (0.15, -0.5), (0.15, 0.5), (0, 0.5)], upper, FRONT, "steel", 24, 0)
    screw(d, upper + (0, 0.53, 0), BACK, 0.2, "cap", False)
    d.lathe([(0, 0.5), (0.24, 0.5), (0.24, 0.70), (0, 0.70)], upper, FRONT, "steel", 6, 0.03)

    d.on("aerial.lean.L")
    d.lathe([(0, -0.28), (0.40, -0.28), (0.40, 0.28), (0, 0.28)], upper, FRONT, "steel", 64, 0.04)
    way = np.array((0.0, 0.06, 1.0)) / math.hypot(0.06, 1)
    at = upper - 0.35 * way
    d.lathe([(0, 0.5), (0.26, 0.5), (0.26, 1.08), (0.46, 1.08), (0.56, 1.18), (0.56, 1.55), (0, 1.55)], at, way, "gun", 64, 0.04)
    d.lathe([(0, 1.5), (0.27, 1.5), (0.27, 3.6), (0, 3.6)], at, way, "gun", 32, 0)
    across = np.cross(way, (1, 0, 0)); across /= np.linalg.norm(across); other = np.cross(way, across)
    d.sweep([at + way * (1.44 + 1.97 * k / 144) + 0.40 * (math.cos(k * math.pi / 12) * across + math.sin(k * math.pi / 12) * other) for k in range(145)], 0.085, "steel", 12)
    d.lathe([(0, 3.3), (0.54, 3.3), (0.54, 3.75), (0.46, 3.85), (0, 3.85)], at, way, "steel", 64, 0.04)
    ribs = [(r, 4.15 + 0.17 * k + z) for k in range(6) for r, z in ((0.52, 0), (0.52, 0.09), (0.45, 0.10), (0.45, 0.16))]
    d.lathe([(0, 3.8), (0.50, 3.8), (0.52, 3.95), *ribs, (0.52, 5.2), (0.47, 8.1), (0.36, 8.5), (0, 8.5)], at, way, "gun", 64, 0.02)
    d.lathe([(0.40, 6.9), (0.535, 6.9), (0.53, 7.35), (0.40, 7.35)], at, way, "orange", 64, 0.03)
    d.lathe([(0, 8.4), (0.26, 8.4), (0.26, 8.85), (0.20, 8.95), (0, 8.95)], at, way, "steel", 48, 0.03)
    d.lathe([(0, 8.9), (0.14, 8.9), (0.10, 14.0), (0, 14.0)], at, way, "gun", 32, 0.02)
    d.lathe([(0, 13.8), (0.19, 13.8), (0.19, 14.2), (0.12, 14.32), (0, 14.32)], at, way, "orange", 40, 0.05)


def back(d):
    skull_(d).called("Black skull")
    # The skull: one piece from the camera to under the back of the cap, where it stands out and has the aerials and the buttons. The
    # top of that follows the lower edge of the cap, with the same gap as at the sides. Below it the back is straight, down to a
    # block that the cables end in.
    skull = hollow(bare(), lambda p: seat(p, 0.015), k=0.15)
    # That block and the soft inner corner before it stay clear of the neck's plate.
    skull = hollow(skull, block((0, 2.55, 169.75), (8, 3.5, 1.5), 0.05), k=0.1)
    # And the foot it stands on that plate with: the plate's own outline, a little smaller all round, so that no corner hangs over.
    foot = soft([(3.77, -0.17), (3.77, 5.72), (-3.77, 5.72), (-3.77, -0.17)], 0.45)
    skull = join(skull, slab(foot, 171.0, 172.1, 0.0, 2), k=0.03)
    skull = hollow(skull, drum(HOLE, LEFT, -20, 20, 1.45, 0), k=0.05)
    d.solid(skull, "gun", coarse=0.6)
    d.shape = skull
    d.sticker([(-1.7, -1.05), (1.7, -1.05), (1.7, 1.05), (-1.7, 1.05)], (1.3, 24, 179.55), BACK, "white")
    d.sticker([(-0.55, -0.45), (0.55, -0.45), (0, 0.55)], (2.2, 24, 179.55), BACK, "orange", out=0.05)
    d.sticker([(-0.75, -0.4), (0.75, -0.4), (0.75, 0.4), (-0.75, 0.4)], (0.6, 24, 179.55), BACK, "ink", out=0.05)
    # A heat sink between the two arms: its plate lies just behind the skull, reaches from one to the other and is bolted to both, its fins are clear of them.
    d.called("Back heat sink")
    d.beam((0, 9.7, 174.1), (ARM[0], 2.65, 0.7), "steel", BACK, bev=0.08)
    for k in range(5):
        d.beam((0, 10.95, 176.1 - 1.0 * k), (ARM[0] - 0.35, 0.20, 1.15), "steel", BACK, bev=0.05)
    before = {key: len(parts) for key, parts in d.made.items()}
    d.called("Red buttons")
    for z in (178.95, 177.90):                                    # two red buttons under the aerial, each in a steel collar on the box
        p, n = d.hit((24, 11.25, z), LEFT)
        d.lathe([(0, -0.2), (0.42, -0.2), (0.42, 0.14), (0.34, 0.18), (0, 0.18)], p, n, "steel", 48, 0.02)
        d.lathe([(0, 0), (0.31, 0), (0.31, 0.46), (0, 0.50)], p, n, "wire0", 48, 0.06)
    d.called("Antennas")
    aerial(d, np.array((7.6, 11.3, 180.4)))
    skull_(d)
    for key, parts in d.made.items():                             # the same on the other side
        if key[0] == d.bone:
            parts += [(p * (-1, 1, 1), [f[::-1] for f in faces], None if n is None else n * (-1, 1, 1)) for p, faces, n in parts[before.get(key, 0):]]


def neck(d):
    """The skull tilts on one motor and nods, together with that, on an axle below it. Two frames cut from plate carry that axle; they stand on a toothed ring that two motors turn."""
    ay, az, base = 1.8, 167.6, 158.2                              # the axle, and the top of the ring
    cy = 1.4
    d.joints += [("neck", "z", -180, 180, "Head", "Turn left / right"), ("head", "x", -45, 40, "Head", "Look up / down"), ("head.tilt", "y", -25, 25, "Head", "Tilt left / right")]
    # On the axle, a yoke of two plates; between them a block with a round seat, and in that the motor that tilts.
    ty, tz = TILT[1:]
    d.on("head").called("Yoke")
    for s in (1, -1):
        d.plate([(ay - 1.9, az - 0.2), (ay - 1.0, az - 1.7), (ay + 1.0, az - 1.7), (ay + 1.9, az - 0.2), (ty + 1.8, 169.9), (ty + 1.8, 171.25, 0.35), (ty - 1.8, 171.25, 0.35), (ty - 1.8, 169.6)], 2.4 * s, 3.15 * s, "second", reach=0.9)
        for y in (ty - 1.1, ty + 1.1):
            screw(d, (3.15 * s, y, 170.55), (s, 0, 0), 0.26, stick=False)
    seat = [(1.55 * math.cos(t), tz + 1.55 * math.sin(t), 0.02) for t in np.radians(np.linspace(184, 356, 41))]
    d.plate([(-2.42, 169.66, 0.1), (-2.42, tz - 0.3, 0.1), *seat, (2.42, tz - 0.3, 0.1), (2.42, 169.66, 0.1)], ty - 1.45, ty + 0.55, "steel", bevel=0.06, across=1, reach=0.2)
    for s in (1, -1):                                             # it is open in the middle at the back, where a wire goes into the motor
        d.plate([(1.3 * s, 169.66, 0.1), *[(1.55 * s * math.cos(t), tz - 1.55 * math.sin(t), 0.02) for t in np.radians(np.linspace(33, 4, 9))], (2.42 * s, tz - 0.3, 0.1), (2.42 * s, 169.66, 0.1)], ty + 0.5, ty + 1.45, "steel", bevel=0.06, across=1, reach=0.2)
    d.called("Tilt motor")
    ribs = [(r, -1.0 + 0.25 * k + y) for k in range(8) for r, y in ((1.5, 0), (1.5, 0.15), (1.36, 0.16), (1.36, 0.24))]
    d.lathe([(0, -1.95), (1.05, -1.95), (1.05, -1.8), (1.4, -1.8), (1.5, -1.7), (1.5, -1.1), *ribs, (1.5, 1.0), (1.5, 1.05), (0, 1.05)], (0, ty, tz), BACK, "cast", 96, 0.03)
    # The back end of its casing, with an outlet for its wire cast on, slanting down and back so that it passes under the plate there.
    plug, down = np.array((0.46, ay + 2.0, az + 2.75)), np.array((0, math.sin(math.radians(40)), -math.cos(math.radians(40))))
    d.solid(join(drum((0, ty, tz), BACK, 1.04, 2.1, 1.5, 0.06), drum(plug, down, -0.3, 0.80, 0.55, 0.04), k=0.16), "cast", coarse=0.4)
    d.lathe([(0, 2.0), (1.05, 2.0), (1.05, 2.25), (0, 2.25)], (0, ty, tz), BACK, "cast", 96, 0.03)
    # In that a cable gland: a six sided foot, a little of its thread, and the six sided nut with a round nose that grips the wire.
    for a, b, r in ((0.79, 1.05, 0.54), (1.12, 1.42, 0.51)):
        d.lathe([(0, a), (r - 0.03, a), (r, a + 0.03), (r, b - 0.03), (r - 0.03, b), (0, b)], plug, down, "steel", 6, 0)
    d.lathe([(0, 1.0), (0.36, 1.0), (0.36, 1.14), (0, 1.14)], plug, down, "gun", 48, 0)
    d.lathe([(0, 1.40), (0.405, 1.40), (0.405, 1.48), *[(0.348 + 0.057 * math.cos(t), 1.48 + 0.14 * math.sin(t)) for t in np.linspace(0.2, 1.57, 8)], (0.342, 1.62), (0.342, 1.5), (0, 1.5)], plug, down, "steel", 72, 0)
    # Its shaft sticks out at both ends. The skull hangs on that with two plates, under a thick one bolted to its floor.
    skull_(d).called("Hanger")
    low = tz - LIFT                                               # the skull's pieces are drawn lower, see LIFT
    d.lathe([(0, -2.6), (0.62, -2.6), (0.62, 2.95), (0, 2.95)], (0, ty, low), BACK, "steel", 40, 0.03)
    eye = [(1.5 * math.cos(t), low + 1.5 * math.sin(t), 0.02) for t in np.radians(np.linspace(190, 350, 41))]
    for s in (1, -1):
        out = 0.35 if s > 0 else 0                                # the one at the back stands further off: the wire needs room there
        d.plate([*eye, (2.9, low + 2.0, 0.3), (2.9, low + 2.6, 0.05), (-2.9, low + 2.6, 0.05), (-2.9, low + 2.0, 0.3)], ty + (2.08 + out) * s, ty + (2.75 + out) * s, "second", bevel=0.08, across=1, reach=0.3)
        d.lathe([(0, 2.6), (1.2, 2.6), (1.2, 3.05), (0.95, 3.05), (0.95, 2.9), (0, 2.9)], (0, ty + out, low), (0, s, 0), "second", 96, 0.05)
        d.lathe([(0, 2.85), (0.9, 2.85), (0.9, 3.15), (0, 3.15)], (0, ty + out, low), (0, s, 0), "plastic", 96, 0.08)
        # On top it has a flange. Two bolts go through that and the plate above, into the skull.
        a, b = sorted((ty + (1.95 + out) * s, ty + (2.92 + out) * s))
        d.plate([(3.9, a, 0.3), (3.9, b, 0.3), (-3.9, b, 0.3), (-3.9, a, 0.3)], low + 1.42, low + 1.82, "second", bevel=0.05, across=2, reach=0.2)
        for x in (3.4, -3.4):
            screw(d, (x, ty + (2.43 + out) * s, low + 1.42), (0, 0, -1), 0.28, "cap", False)
    d.called("Top plate")
    ears = [(3.95, ty - 2.95), (3.95, 2.4, 0.3), (ARM[1] + 0.2, 2.4, 0.45), (ARM[1] + 0.2, ty + 3.3)]             # at the back, for the arms of the heat sink
    d.plate(ears + [(-p[0], *p[1:]) for p in ears[::-1]], *PLATE, "second", bevel=0.1, across=2, reach=0.5)

    d.on("neck").called("Axle")
    d.lathe([(0, -4.8), (1.25, -4.8), (1.25, 4.8), (0, 4.8)], (0, ay, az), LEFT, "steel", 40, 0.08)
    d.lathe([(0, -1.05), (1.85, -1.05), (1.85, 1.05), (0, 1.05)], (0, ay, az), LEFT, "cast", 96, 0.12)
    d.called("Spine")
    # The drum on it lies in a round seat, cut into a block that stands on the top of the spine.
    seat = [(ay + 1.90 * math.cos(t), az + 1.90 * math.sin(t), 0.02) for t in np.radians(np.linspace(184, 356, 41))]
    d.plate([(ay - 2.05, az - 2.32, 0.1), (ay - 2.3, az - 1.0), (ay - 2.3, az - 0.13, 0.15), *seat, (ay + 2.3, az - 0.13, 0.15), (ay + 2.3, az - 1.0), (ay + 2.05, az - 2.32, 0.1)], -1.3, 1.3, "steel", bevel=0.07, reach=0.4)
    # The spine: joint on joint, up to that block.
    for k in range(5):
        z = base + 0.2 + 1.5 * k
        d.lathe([(0, 0), (2.7, 0), (2.9, 0.25), (2.9, 0.65), (2.6, 0.95), (0, 0.95)], (0, ay, z), UP, "cast", 48, 0.06)
        if k < 4:
            d.lathe([(0, 0.9), (1.9, 0.9), (1.9, 1.54), (0, 1.54)], (0, ay, z), UP, "steel", 40, 0.03)
        d.solid(form(twin([(0.55, z + 1.0), (0.75, z - 0.1)]), [(3.6, z + 0.95), (5.7, z + 0.55), (5.9, z - 0.2), (5.2, z - 0.3), (3.6, z + 0.05)], None, 0.2, 0.3), "cast")
        for s in (1, -1):
            d.solid(form([(p * s, q) for p, q in ((2.2, z + 0.85), (3.7, z + 0.65), (3.7, z + 0.2), (2.2, z + 0.1))], [(ay - 0.6, z + 0.9), (ay + 0.6, z + 0.9), (ay + 0.6, z), (ay - 0.6, z)], None, 0.15, 0.2), "gun")

    # The brackets: on each side a frame cut from thick plate, leaning in to the axle, on a foot as round as the ring.
    # Two webs between them keep it upright; four bolts hold the foot.
    tilt = math.atan(0.15)
    eye = [(ay + 2.5 * math.cos(t), az + 2.5 * math.sin(t), 0.02) for t in np.radians(np.linspace(195, -15, 49))]      # round about the axle
    frame_ = [*eye, (cy + 5.1, 160.2, 0.8), (cy + 5.1, 158.5, 0.2), (cy - 5.1, 158.5, 0.2), (cy - 5.1, 160.2, 0.8)]
    window = [(cy - 2.55, 162.0), (cy + 2.55, 162.0), (ay + 0.75, 164.75), (ay - 0.75, 164.75)]
    arc = np.radians(np.linspace(-50, 50, 25))
    for s in (1, -1):
        d.called("Brackets")
        d.plate(frame_, 3.8 * s, 4.8 * s, "second", [window], bevel=0.12, reach=0.6, lean=(tilt * s, 4.3 * s, az))
        foot = [(8.25 * s * math.cos(t), cy + 8.25 * math.sin(t)) for t in arc] + [(6.0 * s * math.cos(t), cy + 6.0 * math.sin(t)) for t in arc[::-1]]
        d.plate(foot, 158.2, 159.05, "second", bevel=0.12, across=2, reach=0.4)
        for y in (cy - 2.35, cy + 2.35):
            d.plate([(5.2 * s, 158.9), (7.75 * s, 158.9), (7.75 * s, 159.35), (5.55 * s, 161.5), (4.7 * s, 161.5)], y - 0.24, y + 0.24, "second", bevel=0.08, across=1, reach=0.15)
        for y in (-3.6, -1.15, 1.15, 3.6):
            screw(d, (math.sqrt(7.42 ** 2 - y * y) * s, cy + y, 159.05), UP, 0.33, "cap", False)
        # The end of the axle: a collar square to it, and a plain black plastic cap set into that, with a thin gap around.
        d.called("Axle")
        d.lathe([(0, 4.2), (2.1, 4.2), (2.1, 5.35), (1.72, 5.35), (1.72, 4.95), (0, 4.95)], (0, ay, az), (s, 0, 0), "second", 96, 0.07)
        d.lathe([(0, 4.9), (1.65, 4.9), (1.65, 5.6), (0, 5.6)], (0, ay, az), (s, 0, 0), "plastic", 96, 0.12)

    # The ring it all turns on: teeth between two flanges.
    d.called("Toothed ring")
    d.lathe([(0, 157.35), (8.45, 157.35), (8.45, 157.95), (8.25, 158.2), (0, 158.2)], (0, cy, 0), UP, "gun", 96, 0.08)
    d.on("chest")                                                 # these two stand still
    teeth = lambda many, deep, shift, wide=0.5: lambda a, now: 1 - deep * (1 - np.clip(wide + 1.3 * np.cos(many * a + shift), 0, 1))
    d.lathe([(6.0, 156.3), (8.1, 156.3), (8.1, 157.35), (6.0, 157.35)], (0, cy, 0), UP, "steel", 1200, 0.02, poly=lambda a, now: teeth(60, 0.058, 0)(a, now) if now > 7 else np.ones(len(a)))
    d.lathe([(0, 154.6), (9.9, 154.6), (9.9, 155.8), (9.6, 156.1), (8.5, 156.1), (8.3, 156.3), (0, 156.3)], (0, cy, 0), UP, "second", 96, 0.08)
    for t in (np.arange(12) + 0.5) * 2 * math.pi / 12:
        screw(d, (9.12 * math.cos(t), cy + 9.12 * math.sin(t), 156.1), UP, 0.27, "cap", False)
    d.on("neck")
    # The cogs of its motors, 12 teeth on the ring's 60: a tooth of the ring always meets a gap.
    m = np.array((4.5, 7.9, 0)) * 9.50 / math.hypot(4.5, 7.9) + (0, cy, 0)
    where = math.atan2(7.9, 4.5)
    d.called("Turning motors")
    d.gear("cog.L", "neck", (m[0], m[1], 156.8), 5)
    d.on("cog.L")
    d.lathe([(0, 156.35), (1.72, 156.35), (1.72, 157.3), (0, 157.3)], m, UP, "brass", 240, 0.02, poly=teeth(12, 0.26, math.pi - 72 * where, 0.40))
    d.lathe([(0, 156.2), (0.75, 156.2), (0.75, 156.5), (0, 156.5)], m, UP, "steel", 6, 0.04)
    d.on("neck")
    for s in (1, -1):                                             # the motors, their cogs in its teeth
        m = np.array((4.5 * s, 7.9, 0)) * 9.50 / math.hypot(4.5, 7.9) + (0, cy, 0)
        inward = np.array((0, cy, 0)) + (m - (0, cy, 0)) * 0.72
        out = math.atan2(m[1] - cy, m[0])
        arm = [(m[0] + 2.0 * math.cos(out + t), m[1] + 2.0 * math.sin(out + t)) for t in np.linspace(-1.5, 1.5, 15)] + [(inward[0] + 2.5 * math.cos(out + t), inward[1] + 2.5 * math.sin(out + t)) for t in (1.75, -1.75)]
        d.plate(arm, 157.42, 158.16, "second", bevel=0.08, across=2, reach=0.1)
        for t in (-1.05, 0, 1.05):
            screw(d, (m[0] + 1.66 * math.cos(out + t), m[1] + 1.66 * math.sin(out + t), 158.16), UP, 0.15, "cap", False)
        d.lathe([(0, 156.6), (0.5, 156.6), (0.5, 157.6), (0, 157.6)], m, UP, "steel", 24, 0.02)
        d.lathe([(0, 157.4), (1.35, 157.4), (1.35, 158.1), (1.15, 158.2), *[(1.30 if k % 2 else 1.12, 158.3 + 0.22 * k) for k in range(12)], (1.2, 161.1), (1.2, 161.7), (1.05, 161.85), (0, 161.85)], m, UP, "gun", 72, 0.03)
        # Its wire: out of the middle of its lid through a gland, over in a bow, and down into the ring beside the cables.
        d.lathe([(0, 161.8), (0.56, 161.8), (0.56, 162.2), (0, 162.2)], m, UP, "steel", 6, 0.03)
        d.lathe([(0, 162.1), (0.42, 162.1), (0.42, 162.45), (0.30, 162.95), (0.26, 163.2), (0, 163.2)], m, UP, "wire3", 40, 0.03)
        d.sweep([m + (0, 0, 162.9), m + (0, 0, 163.6), m + (-0.45 * s, -0.3, 164.35), m + (-1.15 * s, -0.75, 164.3), (3.15 * s, m[1] - 1.05, 163.4), (3.05 * s, m[1] - 1.15, 162.4), (3.05 * s, 8.35, 161.3), (3.05 * s, 7.6, 160.3), (3.05 * s, 7.35, 159.6), (3.05 * s, 7.35, 159.0)], 0.20, "wire3", 28)
        d.lathe([(0, -0.9), (0.34, -0.9), (0.34, 0.2), (0.27, 0.45), (0, 0.45)], (3.05 * s, 7.35, 159.3), UP, "steel", 48, 0.03)

    # The throat: plates like a lobster's, one over the next, each bolted from both sides to two steel rails. The rails sit on
    # the axle and stand on the ring.
    d.called("Throat rails")
    rail = [(ay - 1.95, az + 0.6, 0.9), (ay - 1.2, az + 1.5, 0.9), (ay + 1.2, az + 1.5, 0.9), (ay + 1.9, az, 0.9), (ay + 0.8, az - 1.9, 0.9), (0.55, 165.3), (-2.15, 158.9, 0.1), (-1.6, 158.2, 0.05), (-4.1, 158.2, 0.05), (-3.5, 158.9, 0.1), (-0.75, 165.6)]
    for s in (1, -1):
        d.plate(rail, 1.6 * s, 1.95 * s, "steel", bevel=0.06, lean=(math.atan(0.19) * s, 1.78 * s, az))
    d.called("Throat plates")
    for k in range(5):
        z, w, y = 166.6 - 1.95 * k, 2.75 + 0.36 * k, -1.7 - 0.72 * k
        plate = form(twin([(w - 0.5, z + 1.2), (w, z + 0.4), (w, z - 0.9), (w - 0.8, z - 1.45)]), [(y - 0.2, z + 1.2), (y - 1.25, z - 1.2), (y - 1.1, z - 1.5), (y - 0.2, z - 1.3), (y + 2.6, z - 1.0), (y + 2.6, z + 1.2)],
                     twin([(w, y + 2.6), (w, y + 0.7), (w * 0.62, y - 0.55), (w * 0.34, y - 1.25)]), 0.2, 0.35)
        plate = hollow(plate, form(twin([(w - 0.42, z + 3), (w - 0.42, z - 3)]), [(y + 0.4, z + 3), (y + 4, z + 3), (y + 4, z - 3), (y - 0.5, z - 3)],
                                   twin([(w - 0.42, y + 6), (w - 0.42, y + 0.85), (w * 0.62 - 0.30, y - 0.12), (w * 0.34 - 0.10, y - 0.80)]), 0.2), k=0.15)
        d.solid(plate, "gun", coarse=0.7)
        d.shape = plate
        for s in (1, -1):
            screw(d, (24 * s, y + 1.45, z - 0.15), (s, 0, 0), 0.24)
            d.lathe([(0, -0.75), (0.22, -0.75), (0.22, -0.2), (0, -0.2)], *d.hit((24 * s, y + 1.45, z - 0.15), (s, 0, 0)), "steel", 24, 0)       # and through to the rail

    # Its cables: side by side from the ring to the block under the skull. One brace holds them to the spine, one to that block;
    # between the two they hang loose in a bow, long enough for the head to nod.
    d.called("Cables")
    looks_ = ("wire3", "wire2", "wire0", "wire3", "wire4", "wire3")
    for k, look in enumerate(looks_):
        x, r, bow = (k - 2.5) * 0.92, 0.42 if look == "wire0" else 0.33, (0.985, 1.015, 0.99, 1.02, 0.985, 1.01)[k]
        if k == 3:                                                # this one is for the motor that tilts, and ends there; its place in the upper brace stays free, it swings through there
            d.cable(f"cable{k}", "neck", (x, 6.95, 162.6), "head", plug + 1.52 * down, BACK, 9.6, r, look, -down)
        else:
            skull_(d).lathe([(0, 169.5), (r, 169.5), (r, 171.0), (0, 171.0)], (x, 7.2, 0), UP, look, 32, 0)
            d.cable(f"cable{k}", "neck", (x, 6.95, 162.6), "head.tilt", (x, 7.2, 169.55 + LIFT), BACK, 14.6 * bow, r, look)
        d.on("neck").sweep([(x, 6.95, 162.65), (x, 6.95, 162.2), (x, 7.05, 161.3), (x, 7.25, 160.4), (x, 7.3, 159.8), (x, 7.3, 159.2)], r, look, 32)
        d.lathe([(0, -1.3), (r * 1.35, -1.3), (r * 1.35, 0.2), (r * 1.1, 0.5), (0, 0.5)], (x, 7.3, 159.3), UP, "steel", 48, 0.04)
    d.called("Cable clamps")
    d.beam((0, 7.35, 158.4), (3.5, 0.75, 0.35), "gun", UP, BACK, 0.1)
    for bone, y, z in (("neck", 6.95, 162.6), ("head.tilt", 7.2, 169.55)):
        d.on(bone)
        for side in (0.55, -0.55):
            d.beam((0, y + side, z), (3.45, 0.38, 0.16), "second", BACK, bev=0.05)
        for x in (-3.05, 3.05):                                   # a post at each end keeps the halves apart, a bolt goes through it
            top = 170.6 if bone == "head.tilt" else z + 0.32           # and up to the block
            d.beam((x, y, (z - 0.32 + top) / 2), (0.3, (top - z + 0.32) / 2, 0.5), "steel", BACK, bev=0.03)
            screw(d, (x, y + 0.71, z), BACK, 0.22, "cap", False)
    d.on("neck").beam((0, (6.95 + 4.6) / 2, 162.6), (0.5, 0.3, (6.95 - 4.6) / 2), "second", BACK, bev=0.05)          # to the spine
