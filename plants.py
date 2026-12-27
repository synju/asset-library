"""Everything that grows: grass, weeds, flowers, bushes, hedges, climbers, pots and trees. grow.py does the growing.

Each number of a model is another plant, grown from its own random rules; garden_plan.py turns, stretches and recolours them.
"""

import math

import numpy as np

import grow
from grow import BLADE, IVY, LANCE, OVAL, ROUND, UP
from kit import Model, black_plastic, leaf, model, old_wood, plain, scan, steel, white_plastic
from outbuildings import earth, terracotta

GREENS = {"grass": ((0.075, 0.13, 0.022), (0.15, 0.2, 0.05)), "dry": ((0.3, 0.24, 0.1), (0.42, 0.35, 0.17)), "dark": ((0.022, 0.06, 0.014), (0.05, 0.1, 0.022)),
          "mid": ((0.05, 0.11, 0.02), (0.1, 0.17, 0.035)), "light": ((0.1, 0.17, 0.03), (0.18, 0.25, 0.05)), "grey": ((0.12, 0.16, 0.1), (0.2, 0.24, 0.16)),
          "red": ((0.12, 0.02, 0.018), (0.2, 0.045, 0.025)), "autumn": ((0.3, 0.12, 0.02), (0.42, 0.26, 0.04))}
PETALS = {"white": ((0.8, 0.79, 0.74), (0.72, 0.7, 0.62)), "yellow": ((0.8, 0.55, 0.03), (0.75, 0.42, 0.02)), "red": ((0.55, 0.02, 0.02), (0.42, 0.012, 0.025)), "pink": ((0.72, 0.25, 0.36), (0.62, 0.14, 0.27)),
          "purple": ((0.24, 0.1, 0.42), (0.33, 0.17, 0.52)), "orange": ((0.78, 0.24, 0.02), (0.7, 0.15, 0.015)), "blue": ((0.12, 0.17, 0.55), (0.2, 0.27, 0.62))}


def green(kind="mid", rough=0.5):
    return leaf(f"leaf {kind}", *GREENS[kind], rough=rough, through=0.45)


def petal(kind):
    return leaf(f"petal {kind}", *PETALS[kind], rough=0.6, through=0.5)


def stalk(): return plain("stalk green", (0.1, 0.15, 0.04), 0.6)
def heart(): return plain("stalk yellow", (0.6, 0.33, 0.03), 0.8)
def twig(): return plain("stalk brown", (0.11, 0.075, 0.045), 0.85)
def bark(value=1.0): return scan("yard_bark", 0.8, value=value, family="bark")


def plant(name, v):
    return grow.Plant(sum(ord(c) * 31 ** k for k, c in enumerate(name)) % 10 ** 8 + v, few=not getattr(Model, "detail", True))


# ------------------------------------------------------------------ grass and weeds

@model("Long grass", 8, "floor")
def long_grass(m, v):
    """A tuft of what is not mown: green, half dry, or with ears."""
    p = plant("grass", v)
    tall = (0.16, 0.24, 0.34, 0.45, 0.55, 0.22, 0.38, 0.3)[v]
    for _ in range((3, 4, 4, 3, 3, 5, 3, 4)[v]):
        x, y = p.rng.normal(0, 0.055, 2)
        p.tuft(green("grass"), (x, y, -0.005), 30, tall * p.rng.uniform(0.75, 1.1), 0.05, 0.42, 0.005 + tall * 0.005, 0.4)
        p.tuft(green("dry"), (x, y, -0.005), 14 if v in (4, 6) else 4, tall * 0.9, 0.05, 0.6, 0.004, 0.5)
    if v in (3, 4, 6):                            # ears on thin stalks
        for _ in range(9):
            path = p.arc((*p.rng.normal(0, 0.05, 2), 0), (*p.rng.normal(0, 0.2, 2), 1), tall * p.rng.uniform(1.15, 1.6), 0.35)
            p.stem(green("dry"), path, 0.0009, 3)
            at, way = p.along(path, 14, 0.75, 1.0)
            p.leaves(green("dry"), at, p.around(way, 0.3), UP, 0.014, 0.004, LANCE, thin=False)
    m.grown(p)


@model("Weed", 10, "floor")
def weed(m, v):
    """What comes up by itself: in cracks, along walls and where nobody walks."""
    p, rng = plant("weed", v), None
    rng = p.rng
    if v in (0, 1, 2):                            # dandelions: a rosette, and flowers or none
        n = (14, 20, 11)[v]
        a = np.arange(n) * 2.4 + rng.normal(0, 0.15, n)
        way = np.column_stack((np.cos(a), np.sin(a), rng.uniform(0.15, 0.9, n)))
        p.leaves(green("mid"), (0, 0, 0.002), way, UP, rng.uniform(0.08, 0.17, n), 0.034, LANCE, 0.3, 0.35, thin=False)
        for k in range((3, 0, 5)[v]):
            path = p.arc((0, 0, 0), (*rng.normal(0, 0.35, 2), 1), rng.uniform(0.09, 0.2), -0.1, 4)
            p.stem(stalk(), path, 0.0016, 5)
            p.flower(petal("yellow"), None, path[-1], path[-1] - path[-2], 0.018, 16, 0.25, 0.9, rows=2)
    elif v in (3, 4):                             # upright, with leaves all the way: nettles and the like
        for _ in range((5, 3)[v - 3]):
            path = p.arc((*rng.normal(0, 0.05, 2), 0), (*rng.normal(0, 0.12, 2), 1), rng.uniform(0.35, 0.65), 0.1, 6, 0.04)
            p.stem(stalk(), path, np.linspace(0.0035, 0.0015, len(path)), 5)
            p.leafy(green("dark" if v == 3 else "mid"), [path], 34, 0.075, 0.034, LANCE, 0.08, 0.35)
    elif v in (5, 6):                             # low and spreading: clover, chickweed
        n = (150, 90)[v - 5]
        a, r = rng.uniform(0, 6.3, n), 0.2 * np.sqrt(rng.random(n))
        at = np.column_stack((np.cos(a) * r, np.sin(a) * r, rng.uniform(0.012, 0.045, n) * (1.2 - r / 0.2)))
        for k in range(3):                        # three to a stalk
            b = a + 2.1 * k
            p.leaves(green("mid"), at, np.column_stack((np.cos(b), np.sin(b), np.full(n, 0.25))), UP, 0.018, 0.017, ROUND, 0.1, 0.1)
        if v == 5:
            for i in rng.choice(n, 9):
                p.stem(stalk(), [at[i] * (1, 1, 0), at[i] + (0, 0, 0.035)], 0.0008, 3)
                p.ball(petal("white"), at[i] + (0, 0, 0.038), 0.009)
    elif v == 7:                                  # broad leaves, such as dock
        n = 13
        a = np.arange(n) * 2.4
        p.leaves(green("mid"), (0, 0, 0), np.column_stack((np.cos(a), np.sin(a), rng.uniform(0.4, 1.6, n))), UP, rng.uniform(0.16, 0.34, n), 0.085, LANCE, 0.25, 0.3, thin=False)
        path = p.arc((0, 0, 0), (0.05, 0.1, 1), 0.6, 0.1)
        p.stem(twig(), path, 0.003, 5)
        at, way = p.along(path, 90, 0.5, 1.0)
        p.leaves(green("autumn"), at, p.around(way), UP, 0.014, 0.011, ROUND)
    elif v == 8:                                  # a thistle
        path = p.arc((0, 0, 0), (0.06, -0.03, 1), 0.55, 0.05, 6, 0.05)
        p.stem(stalk(), path, np.linspace(0.006, 0.003, len(path)), 6)
        p.leafy(green("grey"), [path], 30, 0.13, 0.034, LANCE, 0.0, 0.3)
        for k in range(4):
            twig_ = p.arc(path[-1 - k // 2], (*rng.normal(0, 0.6, 2), 1), 0.1, 0, 3)
            p.stem(stalk(), twig_, 0.002, 4)
            p.ball(green("mid"), twig_[-1], 0.012)
            p.tuft(petal("purple"), twig_[-1] + (0, 0, 0.007), 26, 0.022, 0.007, 0.6, 0.0016, 0)
    else:                                         # a tuft of grass in a crack
        p.tuft(green("grass"), (0, 0, -0.003), 34, 0.13, 0.03, 0.8, 0.005, 0.5)
        p.tuft(green("dry"), (0, 0, -0.003), 9, 0.12, 0.03, 0.9, 0.004, 0.6)
    m.grown(p)


@model("Fallen leaves", 4, "floor")
def fallen(m, v):
    """Lying flat, more of them towards the middle."""
    p = plant("fallen", v)
    n, r = (60, 130, 200, 110)[v], (0.5, 0.75, 1.0, 0.45)[v]
    for stuff, share in (("autumn", 0.6), ("dry", 0.25), ("mid", 0.15)):
        k = int(n * share)
        a, far, b = p.rng.uniform(0, 6.3, k), r * p.rng.random(k) ** 0.7, p.rng.uniform(0, 6.3, k)
        at = np.column_stack((np.cos(a) * far, np.sin(a) * far, p.rng.uniform(0.002, 0.008, k)))
        p.leaves(green(stuff), at, np.column_stack((np.cos(b), np.sin(b), p.rng.uniform(0.0, 0.22, k))), UP + p.rng.normal(0, 0.12, (k, 3)), p.rng.uniform(0.04, 0.075, k), 0.034, OVAL, 0.25, 0.06, thin=False)
    m.grown(p)


# ------------------------------------------------------------------ flowers and small plants for beds

def small(p, v, size=1.0):
    """The plants of beds and pots, growing from (0, 0, 0)."""
    rng = p.rng
    def stems(n, tall, lean, width):                                        # noqa: E306
        return [p.arc((*rng.normal(0, width, 2), 0), (*rng.normal(0, lean, 2), 1), tall * rng.uniform(0.7, 1.1) * size, 0.15, 5, 0.03) for _ in range(n)]
    if v in (0, 1, 2):                            # daisies: many stalks over a leafy cushion
        what = ("white", "pink", "orange")[v]
        paths = stems(16, 0.34, 0.35, 0.035)
        p.leafy(green("mid"), [q[:4] for q in paths], 11, 0.07, 0.022, LANCE, 0.0)
        for q in paths:
            p.stem(stalk(), q, 0.0014, 4)
            p.flower(petal(what), heart(), q[-1], q[-1] - q[-2] + UP * 0.05, 0.026 * size, 13, 0.12, 0.85)
    elif v == 3:                                  # lavender
        paths = stems(60, 0.45, 0.4, 0.05)
        p.leafy(green("grey"), [q[:4] for q in paths], 12, 0.045, 0.006, LANCE, 0.0)
        for q in paths:
            p.stem(stalk(), q, 0.0009, 3)
            at, way = p.along(q, 24, 0.76, 1.0)
            p.leaves(petal("purple"), at, p.around(way, 0.3), UP, 0.011, 0.008, ROUND)
    elif v in (4, 5):                             # tulips, a few together
        paths = stems(9, 0.36, 0.12, 0.06)
        for q in paths:
            p.stem(stalk(), q, 0.003, 5)
            p.leaves(green("grey"), q[[0, 0]], [(*rng.normal(0, 0.5, 2), 1) for _ in "ab"], q[0] * 0 + (0.3, 0.2, 0.5), 0.24 * size, 0.045, LANCE, 0.35, 0.3, thin=False)
            p.flower(petal(("red", "yellow")[v - 4]), None, q[-1], UP + rng.normal(0, 0.1, 3), 0.055 * size, 6, 0.8, 0.95, rows=2)
    elif v == 6:                                  # hosta: wide leaves in a heap
        n = 34
        a = np.arange(n) * 2.4
        way = np.column_stack((np.cos(a), np.sin(a), np.linspace(0.45, 2.2, n)))
        out = p.arc
        for k in range(n):
            q = out((0, 0, 0), way[k], 0.16 * size * rng.uniform(0.8, 1.3), 0.5, 3)
            p.stem(stalk(), q, 0.002, 4)
            p.leaves(green("light" if v % 2 else "mid"), q[-1:], q[-1:] - q[-2:-1], UP, 0.2 * size * rng.uniform(0.8, 1.15), 0.12 * size, ROUND, 0.22, 0.45, thin=False)
    elif v == 7:                                  # a fern
        for k in range(15):
            a = k * 2.4
            q = p.arc((0, 0, 0), (math.cos(a), math.sin(a), rng.uniform(1.0, 2.2)), 0.5 * size * rng.uniform(0.75, 1.1), 1.1, 9)
            p.stem(stalk(), q, np.linspace(0.0025, 0.0006, len(q)), 4)
            t = np.linspace(0.12, 0.99, 26)
            i = np.minimum((t * 9).astype(int), 8)
            at, way = q[i] + (q[i + 1] - q[i]) * (t * 9 - i)[:, None], grow.unit(q[i + 1] - q[i])
            side = grow.unit(np.cross(way, UP))
            for s in (-1, 1):
                p.leaves(green("light"), at, side * s + way * 0.45, UP, 0.105 * size * np.sin(math.pi * (0.12 + 0.86 * t)) + 0.008, 0.017 * size, LANCE, 0.1, 0.2, thin=False)
    elif v == 8:                                  # geraniums: round leaves, red balls of flowers
        paths = stems(17, 0.26, 0.55, 0.03)
        p.leafy(green("mid"), paths, 8, 0.06, 0.062, ROUND, 0.2)
        for q in paths[:9]:
            top = p.arc(q[-2], (*rng.normal(0, 0.2, 2), 1), 0.12 * size, 0, 3)
            p.stem(stalk(), top, 0.0015, 4)
            for _ in range(9):
                d = grow.unit(rng.normal(0, 1, 3) + UP * 0.7)
                p.flower(petal("red"), None, top[-1] + d * 0.02 * size, d, 0.015 * size, 5, 0.2, 0.9)
    else:                                         # ornamental grass: a fountain
        p.tuft(green("light"), (0, 0, 0), 190, 0.62 * size, 0.05, 0.55, 0.007, 0.65)
        p.tuft(green("dry"), (0, 0, 0), 25, 0.6 * size, 0.05, 0.7, 0.006, 0.7)


@model("Flowers", 10, "floor")
def flowers(m, v):
    p = plant("flowers", v)
    small(p, v)
    m.grown(p)


@model("Potted plant", 8, "floor")
def potted(m, v):
    r, h = ((0.15, 0.27), (0.19, 0.34), (0.12, 0.2), (0.22, 0.3), (0.17, 0.42), (0.14, 0.24), (0.24, 0.42), (0.2, 0.36))[v]
    full = 0.86
    if v in (3, 6):                               # square, of wood or concrete
        stuff = old_wood() if v == 3 else scan("concrete_wall_008", 1.2, saturation=0.15, value=1.1)
        for x, y, turn in ((0, -r, 0), (0, r, 0), (-r, 0, 90), (r, 0, 90)):
            m.box((2 * r + (0.022 if turn == 0 else -0.022), 0.022, h), (x, y, 0), stuff, 0.003, turn=(0, 0, turn))
        m.box((2 * r - 0.02, 2 * r - 0.02, h * full - 0.03), (0, 0, 0.004), plain("leaf shade", (0.012, 0.022, 0.006), 0.95), 0)
        earth(m, (0, 0, h * full), r - 0.01, square=True)
    else:
        stuff = terracotta() if v in (0, 1, 2, 5) else plain("pot glaze", (0.05, 0.12, 0.2), 0.2, coat=0.5) if v == 4 else plain("pot stone", (0.3, 0.29, 0.27), 0.8, bump=0.3)
        m.lathe([(r * 0.66, 0), (r * 0.7, 0.004), (r * 0.94, h * 0.82), (r, h * 0.83), (r, h), (r * 0.91, h), (r * 0.87, h * 0.82), (r * 0.62, 0.015), (0, 0.015)], (0, 0, 0), stuff, sides=64)
        earth(m, (0, 0, h * full), r * 0.885)
    p = plant("potted", v)
    p.ground = False
    if v in (1, 6):                               # a clipped ball, on a stem or not
        stem_, ball = (0.45, 0.2) if v == 1 else (0.0, 0.3)
        middle = np.array((0, 0, stem_ + ball * 0.9))
        if stem_:
            p.stem(bark(), p.arc((0, 0, -0.02), (0.02, 0, 1), stem_ + ball * 0.6, 0, 5, 0.02), 0.011, 8)
        d = grow.unit(p.rng.normal(0, 1, (1500 if v == 1 else 3200, 3)))
        p.ball(green("dark"), middle, ball * 0.76)
        p.shell(green("dark"), middle + d * ball * p.rng.uniform(0.8, 1.0, len(d))[:, None], d, 0.038, 0.024)
    else:
        small(p, {0: 8, 2: 0, 3: 3, 4: 9, 5: 1, 7: 6}[v], 0.95)
    m.grown(p, (0, 0, h * full))


# ------------------------------------------------------------------ bushes, hedges and climbers

@model("Bush", 9, "floor")
def bush(m, v):
    """Wild and round ones; the last three flower."""
    p, rng = plant("bush", v), None
    rng = p.rng
    r, tall, kind, long, wide, shape = ((0.55, 1.0, "mid", 0.055, 0.03, OVAL), (0.75, 1.35, "dark", 0.075, 0.034, OVAL), (0.45, 0.6, "light", 0.035, 0.02, OVAL), (0.65, 1.5, "grey", 0.085, 0.016, LANCE),
                                        (0.5, 0.85, "red", 0.045, 0.03, ROUND), (0.9, 1.7, "mid", 0.07, 0.036, OVAL), (0.6, 1.0, "mid", 0.07, 0.045, OVAL), (0.55, 1.2, "dark", 0.05, 0.03, OVAL), (0.7, 0.95, "dark", 0.08, 0.026, LANCE))[v]
    twigs = []
    for k in range(13):
        a = k * 2.4 + rng.uniform(-0.3, 0.3)
        lean = (0.1 + 1.25 * (k + 0.5) / 13) * r / tall * 1.4
        twigs += p.branches(twig(), (0.05 * math.cos(a), 0.05 * math.sin(a), -0.02), (lean * math.cos(a), lean * math.sin(a), 1), tall * 0.42 * (1.05 - 0.022 * k), 0.011, 2, (3, 4), 0.8, 0.12, 0.16, 0.62, 0.15, 6)
    p.leafy(green(kind), twigs, 4300 / len(twigs) * (r / 0.55) ** 1.5 * (0.055 / long) ** 1.2, long * 1.1, wide * 1.15, shape, 0.0)
    if v >= 6:
        ends = np.array([t[-1] for t in twigs])
        out = grow.unit(ends - (0, 0, tall * 0.4))
        for i in rng.permutation(len(ends))[:46]:
            if v == 6:                            # hydrangeas: balls of small ones
                for _ in range(16):
                    d = grow.unit(rng.normal(0, 1, 3) + out[i])
                    p.flower(petal("blue"), None, ends[i] + out[i] * 0.03 + d * 0.05, d, 0.016, 4, 0.1, 0.95)
            else:
                p.flower(petal("red" if v == 7 else "pink"), None if v == 7 else heart(), ends[i] + out[i] * 0.02, out[i] + UP * 0.3, 0.036, 6, 0.35, 1.2, rows=3 if v == 7 else 1)
    m.grown(p)


HEDGE = 1.5, 1.2, 0.5                             # metres: how long, high and deep a piece of hedge is


@model("Hedge", 6, "floor")
def hedge(m, v):
    """A piece of HEDGE, its middle at y = 0: three trimmed, three gone wild. Pieces stand in a row."""
    p = plant("hedge", v)
    rng, (wide, high, deep), wild = p.rng, HEDGE, v > 2
    kind, long, broad = (("dark", 0.05, 0.034), ("mid", 0.066, 0.046), ("light", 0.048, 0.031))[v % 3]
    inner = 0.6                                   # leaves stand at all depths around a dark middle
    m.box((wide * 1.0, deep * inner, high * 0.85), (0, 0, 0.05), plain("leaf shade", (0.02, 0.042, 0.012), 0.95), 0)      # so nobody looks through it
    n = int((wide * high * 2 + wide * deep) * (2600 if not wild else 2300) * (0.034 / long) ** 1.3)
    side = rng.choice(3, n, p=np.array((high, high, deep)) / (2 * high + deep))
    x, t = rng.uniform(-wide / 2, wide / 2, n), rng.random(n)
    soft = (rng.normal(0, 0.012, n) if not wild else 0.035 * np.sin(x * 9 + side) + 0.03 * np.sin(t * 14 + x * 5) + rng.normal(0, 0.025, n)) - 0.02 - 0.09 * rng.random(n) ** 1.6
    spots = np.where((side == 2)[:, None], np.column_stack((x, (t - 0.5) * deep, high + soft)), np.column_stack((x, np.where(side == 0, -1, 1) * (deep / 2 + soft), 0.04 + t * (high - 0.04))))
    ways = np.where((side == 2)[:, None], UP, np.column_stack((np.zeros(n), np.where(side == 0, -1.0, 1.0), np.zeros(n))))
    p.shell(green(kind), spots, ways, long * 1.12, broad * 1.15)
    # Large ones close to the dark middle: they hide its straight edges.
    n = int((wide * high * 2 + wide * deep) * 900 * (0.034 / long) ** 1.3)
    side, x, t, off = rng.choice(3, n, p=np.array((high, high, deep)) / (2 * high + deep)), rng.uniform(-wide / 2, wide / 2, n), rng.random(n), rng.uniform(0.012, 0.045, n)
    spots = np.where((side == 2)[:, None], np.column_stack((x, (t - 0.5) * deep * (inner + 0.2), 0.05 + high * 0.85 + off)),
                     np.column_stack((x, np.where(side == 0, -1, 1) * (deep * inner / 2 + off), 0.03 + t * (high * 0.85 + 0.06))))
    ways = np.where((side == 2)[:, None], UP, np.column_stack((np.zeros(n), np.where(side == 0, -1.0, 1.0), np.zeros(n))))
    p.shell(green(kind), spots, ways, long * 1.7, broad * 1.8)
    for x in np.arange(-wide / 2 + 0.15, wide / 2, 0.3):
        p.stem(twig(), p.arc((x + rng.uniform(-0.05, 0.05), rng.uniform(-0.05, 0.05), -0.02), (0, 0, 1), 0.3, 0, 3, 0.05), 0.012, 6)
    if wild:                                      # shoots that stick out
        twigs = []
        for _ in range(26):
            a, s = rng.uniform(-wide / 2, wide / 2), rng.choice((-1, 0, 0, 1))
            twigs.append(p.arc((a, s * deep * 0.45, high * (rng.uniform(0.4, 0.95) if s else 0.95)), (rng.normal(0, 0.3), s, 0.9), rng.uniform(0.15, 0.4), 0.3, 4, 0.08))
            p.stem(twig(), twigs[-1], np.linspace(0.003, 0.001, 5), 4)
        p.leafy(green(kind), twigs, 22, long * 1.1, broad * 1.1)
    m.grown(p)


@model("Climber", 6, "wall")
def climber(m, v):
    """On a wall or fence, from the ground up: its back at y = 0, a piece of about 2 m wide."""
    p = plant("climber", v)
    rng = p.rng
    wide, high, kind, long, broad, shape, many = ((1.8, 1.7, "dark", 0.06, 0.058, IVY, 2300), (2.4, 2.3, "dark", 0.06, 0.056, IVY, 3600), (1.4, 1.2, "mid", 0.055, 0.05, IVY, 1200),
                                                  (2.0, 2.2, "red", 0.1, 0.085, IVY, 1300), (1.7, 1.9, "mid", 0.06, 0.03, OVAL, 1700), (2.6, 1.6, "mid", 0.06, 0.055, IVY, 2100))[v]
    paths = []
    for k in range(int(9 * wide)):                # creeping up and to the sides
        spot, turn = np.array((rng.normal(0, wide * 0.13), 0.0)), rng.normal(math.pi / 2, 0.55)
        path = [spot]
        for _ in range(int(high / 0.09 * rng.uniform(0.5, 1.15))):
            turn += rng.normal(0, 0.28) + (math.pi / 2 - turn) * 0.05
            spot = spot + 0.09 * np.array((math.cos(turn), math.sin(turn)))
            if abs(spot[0]) > wide / 2 or not 0 <= spot[1] <= high:
                break
            path.append(spot)
        if len(path) > 3:
            path = np.array(path)
            paths.append(np.column_stack((path[:, 0], np.full(len(path), -0.008) - rng.uniform(0, 0.012), path[:, 1])))
            p.stem(twig(), paths[-1], np.linspace(0.007, 0.002, len(path)), 5)
    whole, many = sum(len(q) for q in paths), round(many * 1.7)
    # First a layer of large ones flat on the wall, that nothing of it shows through.
    at = np.concatenate([p.along(q, max(1, round(many * 0.45 * len(q) / whole)))[0] for q in paths])
    n = len(at)
    at = at + np.column_stack((rng.normal(0, 0.075, n), -rng.uniform(0.004, 0.02, n), rng.normal(0, 0.075, n)))
    at[:, 2] = np.abs(at[:, 2])
    p.leaves(green(kind), at, np.column_stack((rng.normal(0, 0.7, n), np.full(n, -0.12), -np.abs(rng.normal(0.7, 0.4, n)))), np.array((0, -1.0, 0.2)) + rng.normal(0, 0.12, (n, 3)),
             long * rng.uniform(1.1, 1.6, n), broad * rng.uniform(1.1, 1.6, n), shape, 0.12, 0.06)
    at = np.concatenate([p.along(q, max(1, round(many * len(q) / whole)))[0] for q in paths])
    n = len(at)
    at = at + np.column_stack((rng.normal(0, 0.05, n), -rng.uniform(0.012, 0.075, n), rng.normal(0, 0.05, n)))
    at[:, 2] = np.abs(at[:, 2])
    p.leaves(green(kind), at, np.column_stack((rng.normal(0, 0.6, n), np.full(n, -0.35), -np.abs(rng.normal(0.7, 0.4, n)))), np.array((0, -1.0, 0.45)) + rng.normal(0, 0.25, (n, 3)),
             long * rng.uniform(0.6, 1.15, n), broad * rng.uniform(0.7, 1.1, n), shape, 0.18, 0.1)
    if v == 4:
        for i in rng.permutation(n)[:60]:
            p.flower(petal("pink"), heart(), at[i] + (0, -0.03, 0), (rng.normal(0, 0.3), -1, 0.3), 0.034, 6, 0.3, 1.2, rows=2)
    m.grown(p)


# ------------------------------------------------------------------ trees

@model("Tree", 9, "floor")
def tree(m, v):
    """Broad ones, a birch, fruit trees, a cypress, a pine, a young one tied to a stake and a bare one."""
    p = plant("tree", v)
    rng = p.rng
    if v in (0, 1):                               # broad
        tall = (2.3, 1.9)[v]
        twigs = p.branches(bark(), (0, 0, -0.05), (0.03, 0.02, 1), tall, (0.13, 0.1)[v], 4, (3, 4), 0.85, 0.16, 0.1, 0.66, 0.62, 10)
        p.leafy(green(("mid", "light")[v]), twigs, (15000, 12000)[v] / len(twigs), 0.11, 0.074, OVAL)
    elif v == 2:                                  # birch: slim, its twigs hanging
        path = p.arc((0, 0, -0.05), (0.03, -0.02, 1), 5.6, 0, 9, 0.03)
        p.stem(scan("yard_birch", 0.6, family="birch"), path, np.linspace(0.085, 0.012, len(path)), 10)
        twigs = []
        at, way = p.along(path, 46, 0.22, 1.0)
        for k, (a, d) in enumerate(zip(at, way)):
            turn, long = 2.4 * k, 1.5 * (1.08 - a[2] / 5.9) + 0.25
            twigs += p.branches(twig(), a, (math.cos(turn), math.sin(turn), 1.0), long, 0.014, 1, (3, 5), 0.6, -0.55, 0.1, 0.62, 0.3, 6)
        p.leafy(green("light"), twigs, 11500 / len(twigs), 0.062, 0.05, ROUND, 0.0, 0.4, -0.1)
    elif v in (3, 4):                             # apples and oranges
        twigs = p.branches(bark(0.8), (0, 0, -0.05), (0.05, -0.04, 1), 1.3, 0.075, 3, (4, 5), 0.95, 0.22, 0.12, 0.66, 0.68, 9)
        p.leafy(green(("mid", "dark")[v - 3]), twigs, 8500 / len(twigs), 0.09, 0.052, OVAL)
        fruit = plain("fruit apple", (0.42, 0.045, 0.02), 0.35) if v == 3 else plain("fruit orange", (0.75, 0.27, 0.015), 0.5, bump=0.3)
        for i in rng.permutation(len(twigs))[:44]:
            at = twigs[i][2] - (0, 0, 0.075)
            p.stem(twig(), [twigs[i][2], at + (0, 0, 0.03)], 0.0015, 4)
            p.ball(fruit, at, rng.uniform(0.03, 0.038), 0.92)
    elif v == 5:                                  # cypress: a column
        tall, n = 4.6, 11500
        t = rng.random(n) ** 1.25
        r = 0.42 * np.minimum(1, (1 - t) * 2.1) ** 0.8 * np.minimum(1, 0.55 + t * 3)
        a = rng.uniform(0, 6.3, n)
        far = r * rng.uniform(0.72, 1.05, n) * (1 + 0.12 * np.sin(a * 5 + t * 9))
        out = np.column_stack((np.cos(a), np.sin(a), np.zeros(n)))
        p.stem(bark(0.8), [(0, 0, -0.05), (0, 0, tall * 0.9)], (0.07, 0.01), 9)
        for k in range(9):                        # a dark inside, or one looks right through
            z = 0.25 + k * tall / 10
            p.ball(plain("leaf shade", (0.012, 0.022, 0.006), 0.95), (0, 0, z + 0.25), 0.3 * min(1, (1 - z / tall) * 2.0) + 0.01, 1.3)
        p.leaves(green("dark"), out * far[:, None] + UP * (0.18 + t * tall)[:, None], out * 0.45 + UP + rng.normal(0, 0.2, (n, 3)), out, 0.13 * rng.uniform(0.6, 1.2, n), 0.022, LANCE, 0.3, 0.0)
    elif v == 6:                                  # pine: rings of branches with needles
        path = p.arc((0, 0, -0.05), (0.02, 0.01, 1), 5.2, 0, 9, 0.02)
        p.stem(bark(), path, np.linspace(0.1, 0.012, len(path)), 10)
        twigs = []
        for j in range(120):
            z = 0.7 + 4.4 * (j + rng.uniform(-1, 1)) / 120
            a, long = j * 2.4 + rng.uniform(-0.3, 0.3), (1.6 * (1.03 - z / 5.35) + 0.1) * rng.uniform(0.75, 1.1)
            q = p.arc((0, 0, z), (math.cos(a), math.sin(a), 0.1 + 0.12 * z), long, 0.5, 5, 0.04)
            p.stem(twig(), q, np.linspace(0.014, 0.003, len(q)), 5)
            twigs.append(q)
            at, way = p.along(q, max(4, int(long * 14)), 0.12, 0.97)
            for i, (b, d) in enumerate(zip(at, way)):
                aside = grow.unit(np.cross(d, UP)) * (1 if i % 2 else -1)
                twigs.append(p.arc(b, aside + d * 0.8 + UP * rng.uniform(-0.3, 0.3), long * 0.3 * rng.uniform(0.6, 1.1), 0.2, 3))
        p.leafy(green("dark"), twigs, 62000 / len(twigs), 0.1, 0.0062, ((0.0, 0.5), (1.0, 0.0)), 0.0, 0.0, 0.2)
    elif v == 7:                                  # a young one, tied to a stake
        path = p.arc((0, 0, -0.05), (0.03, 0, 1), 2.1, 0, 7, 0.03)
        p.stem(bark(), path, np.linspace(0.02, 0.009, len(path)), 8)
        twigs = []
        for k, (a, d) in enumerate(zip(*p.along(path, 11, 0.5, 1.0))):
            twigs += p.branches(twig(), a, (math.cos(2.4 * k), math.sin(2.4 * k), 1.3), 0.5, 0.007, 1, (2, 3), 0.6, 0.2, 0.1, 0.7, sides=5)
        p.leafy(green("light"), twigs, 1900 / len(twigs), 0.085, 0.056, OVAL)
        m.rod(0.022, 1.5, (0.13, 0.02, -0.05), old_wood(), sides=16)
        for z in (0.75, 1.25):
            m.box((0.17, 0.004, 0.03), (0.065, 0.02, z), black_plastic(), 0.001)
    else:                                         # dead or in winter: only branches
        twigs = p.branches(bark(1.2), (0, 0, -0.05), (0.06, 0.02, 1), 1.8, 0.09, 5, (2, 3), 0.7, 0.3, 0.13, 0.72, 0.6, 9)
        p.leafy(green("dry"), twigs, 0.25, 0.05, 0.03, OVAL)
    m.grown(p)


# ------------------------------------------------------------------ to sit in

@model("Garden table", 3, "floor")
def garden_table(m, v):
    """A table with chairs or benches, for a patio or a lawn."""
    if v == 0:                                    # a picnic table
        wood = old_wood()
        for k in range(5):
            m.box((1.7, 0.135, 0.035), (0, (k - 2) * 0.145, 0.715), wood, 0.004)
        for y in (-0.68, 0.68):
            for k in (-0.5, 0.5):
                m.box((1.7, 0.135, 0.035), (0, y + k * 0.145, 0.42), wood, 0.004)
        for x in (-0.6, 0.6):
            m.box((0.045, 1.55, 0.09), (x, 0, 0.33), wood, 0.003)
            m.box((0.045, 0.68, 0.07), (x, 0, 0.645), wood, 0.003)
            for s in (-1, 1):
                m.box((0.045, 0.09, 0.8), (x * 0.92, s * 0.42, -0.035), wood, 0.003, turn=(s * 27, 0, 0))
        return
    paint = white_plastic() if v == 1 else plain("garden iron", (0.03, 0.045, 0.035), 0.45, bump=0.2)
    r = (0.45, 0.35)[v - 1]
    m.lathe([(r - 0.01, 0.7), (r, 0.71), (r, 0.725), (r - 0.012, 0.735), (0, 0.735)], (0, 0, 0), paint, sides=56, caps=False)
    m.rod(r - 0.01, 0.012, (0, 0, 0.695), paint, sides=56)
    for k in range(4 if v == 1 else 3):
        a = k * 2 * math.pi / (4 if v == 1 else 3) + 0.4
        m.tube([(r * 0.75 * math.cos(a), r * 0.75 * math.sin(a), 0.7), (r * 0.55 * math.cos(a), r * 0.55 * math.sin(a), 0.35), (r * 0.85 * math.cos(a), r * 0.85 * math.sin(a), 0.012)], 0.014, paint)
    for k in range(3 if v == 1 else 2):
        a = k * 2 * math.pi / (3 if v == 1 else 2) + 1.0 + 0.2 * k
        c, s, far = math.cos(a), math.sin(a), r + 0.32

        def at(x, y):
            return far * c - s * x + c * y, far * s + c * x + s * y
        turn = math.degrees(a) - 90
        m.box((0.42, 0.42, 0.025), (*at(0, 0), 0.43), paint, 0.008, turn=(0, 0, turn))
        for x in (-0.18, 0.18):
            m.rod(0.013, 0.44, (*at(x, -0.17), 0), paint, sides=16)
            m.tube([(*at(x, 0.18), 0.008), (*at(x, 0.19), 0.45), (*at(x, 0.27), 0.87)], 0.013, paint)
        for z in (0.55, 0.66, 0.77, 0.86):
            x0, x1 = at(-0.18, 0.2 + (z - 0.45) * 0.17), at(0.18, 0.2 + (z - 0.45) * 0.17)
            m.tube([(*x0, z), (*x1, z)], 0.012 if v == 2 else 0.022, paint)
