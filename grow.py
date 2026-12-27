"""Grows plants from random rules: only numbers, no Blender. plants.py makes models of them.

A Plant collects leaves and stems. Every leaf is a real shape, folded along its middle and bending down, so light, shadows,
lasers and crashes need nothing special for it. A pointed leaf has a middle rib and its own twist, curl and wavy edge. On its picture a leaf lies at (a whole number of its own + across, along):
that is how a viewer gives each its own shade. few: the same plant with fewer, larger leaves, for training.
"""

import math

import numpy as np

UP = np.array((0.0, 0.0, 1.0))
# Half the width of a leaf at some places along it, both from 0 to 1.
OVAL = ((0.0, 0.0), (0.3, 0.46), (0.68, 0.38), (1.0, 0.0))
ROUND = ((0.0, 0.0), (0.2, 0.42), (0.6, 0.5), (1.0, 0.0))
LANCE = ((0.0, 0.0), (0.3, 0.5), (0.65, 0.34), (1.0, 0.0))
IVY = ((0.0, 0.0), (0.04, 0.34), (0.3, 0.5), (0.5, 0.27), (0.68, 0.24), (1.0, 0.0))
BLADE = ((0.0, 0.5), (0.35, 0.48), (0.7, 0.32), (1.0, 0.0))
PETAL = ((0.0, 0.08), (0.7, 0.5), (1.0, 0.22))
# The same as a smooth line, t ** a * (1 - t) ** b, for large leaves and where there are few of them.
SMOOTH = {OVAL: (0.65, 0.85), ROUND: (0.5, 0.6), LANCE: (0.75, 1.35)}
FINE = (0.0, 0.1, 0.26, 0.44, 0.62, 0.8, 0.92, 1.0)
AROUND, ALONG = (0.07, 0.24, 0.47, 0.71, 0.9), (0.3, 0.68)     # and for all others large enough to be looked at: a smooth outline, with less down the middle
KITE = ((0.0, 0.0), (0.42, 0.5), (1.0, 0.0))


def unit(v):
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)


class Plant:
    def __init__(self, seed, few=False):
        self.rng, self.few = np.random.default_rng(seed), few
        self.parts = {}                           # by material: points, triangles, places on the picture
        self.count, self.ground = 0, True         # ground: does it stand on it?

    # ------------------------------------------------------------ shapes
    def _keep(self, stuff, points, tri, uv, soft):
        self.parts.setdefault(stuff, []).append((points.reshape(-1, 3), tri.reshape(-1, 3), uv.reshape(-1, 2), soft))

    def leaves(self, stuff, at, way, face, long, wide, shape=OVAL, fold=0.25, bend=0.25, thin=True):
        """at: where each is attached, way: where it points, face: roughly where its upper side looks. fold: how much its halves
        stand up, bend: how far its end hangs down, as a part of its length. thin: may some be left out?"""
        at, way = np.atleast_2d(at).astype(float), unit(np.atleast_2d(way).astype(float))
        n = max(len(at), len(way))
        at, way = np.broadcast_to(at, (n, 3)), np.broadcast_to(way, (n, 3))
        long, wide, bend = (np.broadcast_to(np.asarray(v, float), n).copy() for v in (long, wide, bend))
        face = np.broadcast_to(np.asarray(face, float), (n, 3))
        if self.few and thin and n > 12:
            keep = self.rng.random(n) < (0.12 if n > 3000 and np.median(wide / long) >= 0.1 else 0.3)
            at, way, face, long, wide, bend = (v[keep] for v in (at, way, face, long, wide, bend))
            slim = wide < 0.1 * long               # needles and blades: broader ones would look like another plant
            n, long, wide = len(at), long * np.where(slim, 1.15, 2.1 if n > 3000 else 1.6), wide * np.where(slim, 1.2, 2.4 if n > 3000 else 1.8)
        if not n:
            return
        if self.few and shape is not PETAL:
            shape = ((0.0, 0.5), (1.0, 0.0)) if shape is BLADE else KITE
        side = np.cross(way, face)
        lost = np.linalg.norm(side, axis=1) < 1e-3
        side[lost] = np.cross(way[lost], (1.0, 0.31, 0.2))
        side = unit(side)
        top = np.cross(side, way)
        points, uv, rows = [], [], []
        own = self.rng.integers(0, 64, n).astype(float)
        ribbed = not self.few and shape[0][1] == 0 and len(shape) > 3
        if ribbed and shape in SMOOTH and (n < 400 or np.median(long) > 0.12):
            a, b = SMOOTH[shape]
            line = [t ** a * (1 - t) ** b for t in FINE]
            shape = [(t, 0.5 * h / max(line)) for t, h in zip(FINE, line)]
        round_ = ribbed and isinstance(shape, tuple) and shape in SMOOTH and np.median(long) > 0.025
        luck = np.random.default_rng(n + int(own[0]) + self.count)             # not the plant's own dice: it stays the plant it was
        turn, sweep, curl, wave, phase = (luck.normal(0, 0.38, n), luck.normal(0, 0.07, n), luck.uniform(-0.04, 0.16, n), luck.uniform(0.02, 0.1, n), luck.uniform(0, 6.3, n)) if not self.few else np.zeros((5, n))
        fold = fold * (luck.uniform(0.35, 1.7, n) if not self.few else 1.0)
        if round_:
            a, b = SMOOTH[shape]
            most = (a / (a + b)) ** a * (b / (a + b)) ** b
            edge = [(t, 0.5 * t ** a * (1 - t) ** b / most) for t in AROUND]
            shape = sorted([(0.0, 0.0), (1.0, 0.0), *edge, *((t, 0.0) for t in ALONG)])
        for t, half in shape:
            c, s_ = np.cos(turn * t)[:, None], np.sin(turn * t)[:, None]
            across, over = side * c + top * s_, top * c - side * s_
            middle = at + way * (long * t)[:, None] - UP * (long * bend * t * t)[:, None] + side * (long * sweep * t * t)[:, None] - top * (long * curl * t ** 2.5)[:, None]
            row = []
            for s in ((0,) if half == 0 else (-1, 0, 1) if ribbed and not round_ else (-1, 1)):
                row.append(sum(len(p) for p in points) // n)
                points.append(middle + across * (s * half * wide)[:, None] + over * (abs(s) * half * wide * (fold + wave * np.sin(phase + t * 8.5 + s)))[:, None])
                uv.append(np.column_stack((own + 0.5 + 0.42 * s, np.full(n, 0.02 + 0.96 * t))))
            rows.append(row)
        tri = []
        if round_:                                # each half a strip between its edge and the middle, up the one and down the other
            for s in (0, 1):
                strip, (edge, middle) = [], (rows[0][0], rows[0][0])
                for row in rows[1:]:
                    corner = row[s] if len(row) == 2 else row[0]
                    strip.append((edge, middle, corner) if s == 0 else (middle, edge, corner))
                    edge, middle = (corner, middle) if len(row) == 2 else (edge, corner)
                strip = [one for one in strip if len(set(one)) == 3]
                tri += strip if s == 0 else strip[::-1]
        for low, high in zip(rows, rows[1:]) if not round_ else ():
            if ribbed:                            # each triangle has a corner of the one before
                if len(low) == 1:
                    tri += [(low[0], high[1], high[0]), (low[0], high[2], high[1])]
                elif len(high) == 1:
                    tri += [(low[0], low[1], high[0]), (low[1], low[2], high[0])]
                else:
                    tri += [(low[0], low[1], high[1]), (low[0], high[1], high[0]), (low[1], low[2], high[2]), (low[1], high[2], high[1])]
            elif len(low) == 1:
                tri.append((low[0], high[1], high[0]))
            elif len(high) == 1:
                tri.append((low[0], low[1], high[0]))
            else:
                tri += [(low[0], low[1], high[1]), (low[0], high[1], high[0])]
        many = len(points)
        points, uv = np.stack(points, 1), np.stack(uv, 1)
        if self.ground:                           # what hangs down lies on it
            points[..., 2] = np.where(points[..., 2] < 0.003, 0.003 - 0.1 * np.clip(0.003 - points[..., 2], 0, 0.06), points[..., 2])
        self._keep(stuff, points, np.arange(n)[:, None, None] * many + np.array(tri)[None], uv, True)
        self.count += n

    def stem(self, stuff, path, radius, sides=6, wide=0.5):
        """A round stem through these places. radius: one, or one for each. wide: metres one copy of its picture covers."""
        path = np.asarray(path, float)
        radius = np.broadcast_to(np.asarray(radius, float), len(path))
        if self.few:
            sides = min(sides, 5 if radius.max() > 0.02 else 3)
        along = unit(np.gradient(path, axis=0))
        first = np.cross(along[0], UP if abs(along[0][2]) < 0.9 else (1.0, 0, 0))
        rings, a = [], np.arange(sides + 1) * 2 * math.pi / sides
        for p, d, r in zip(path, along, radius):
            first = unit(first - d * (first @ d))
            rings.append(p + r * (np.cos(a)[:, None] * first + np.sin(a)[:, None] * np.cross(d, first)))
        far = np.concatenate(((0,), np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))))
        round_ = max(1, round(2 * math.pi * radius.max() / wide)) * wide if radius.max() > 0.02 else 2 * math.pi * radius.max()
        uv = np.stack([np.column_stack((a / (2 * math.pi) * round_, np.full(sides + 1, v))) for v in far])
        k, j = np.meshgrid(np.arange(len(path) - 1), np.arange(sides), indexing="ij")
        one = (k * (sides + 1) + j).ravel()
        tri = np.concatenate((np.column_stack((one, one + 1, one + sides + 2)), np.column_stack((one, one + sides + 2, one + sides + 1))))
        self._keep(stuff, np.stack(rings), tri, uv, False)

    def ball(self, stuff, at, radius, flat=1.0):
        """Fruit, buds, the middle of a flower."""
        n, m = (4, 3) if self.few or radius < 0.008 else (10, 7)
        a, b = np.meshgrid(np.arange(n + 1) * 2 * math.pi / n, np.linspace(-math.pi / 2, math.pi / 2, m + 1))
        points = np.stack((np.cos(b) * np.cos(a), np.cos(b) * np.sin(a), np.sin(b) * flat), -1) * radius + np.asarray(at)
        k, j = np.meshgrid(np.arange(m), np.arange(n), indexing="ij")
        one = (k * (n + 1) + j).ravel()
        tri = np.concatenate((np.column_stack((one, one + 1, one + n + 2)), np.column_stack((one, one + n + 2, one + n + 1))))
        self._keep(stuff, points, tri, np.stack((a / 6.3, b), -1), False)

    # ------------------------------------------------------------ parts of plants
    def arc(self, at, way, long, hang=0.0, steps=5, wander=0.0):
        """A path from there: it wanders a little and its end hangs down (or, less than 0, turns up)."""
        way, spot, path = unit(np.asarray(way, float)), np.asarray(at, float), [np.asarray(at, float)]
        for _ in range(steps):
            way = unit(way + self.rng.normal(0, 1, 3) * wander - UP * hang / steps)
            spot = spot + way * long / steps
            path.append(spot)
        return np.array(path)

    def along(self, path, n, low=0.0, high=1.0):
        """n places on a path, and which way it goes there."""
        t = np.sort(self.rng.uniform(low, high, n)) * (len(path) - 1)
        k = np.minimum(t.astype(int), len(path) - 2)
        return path[k] + (path[k + 1] - path[k]) * (t - k)[:, None], unit(path[k + 1] - path[k])

    def around(self, ways, lift=0.4):
        """Ways to the side of these, all round, lifted up a little: how leaves stand on a twig."""
        aside = np.cross(ways, self.rng.normal(0, 1, ways.shape))
        return unit(unit(aside) + ways * 0.6 + UP * lift)

    def tuft(self, stuff, at, n, tall, wide, spread=0.5, blade=0.006, bend=0.35):
        """Grass: blades from one place, the outer ones leaning over."""
        rng = self.rng
        a, r = rng.uniform(0, 2 * math.pi, n), np.sqrt(rng.random(n))
        out = np.column_stack((np.cos(a), np.sin(a), np.zeros(n)))
        way = out * (r * spread)[:, None] + rng.normal(0, 0.1, (n, 3)) + UP
        self.leaves(stuff, np.asarray(at) + out * (r * wide)[:, None], way, -out + rng.normal(0, 0.4, (n, 3)), tall * rng.uniform(0.45, 1.0, n), blade * rng.uniform(0.7, 1.3, n),
                    BLADE, 0.3, bend * rng.uniform(0.3, 1.6, n))

    def flower(self, stuff, middle, at, way, radius, petals=8, cup=0.3, wide=0.7, eye=0.25, rows=1):
        """Petals in a ring that opens towards way. cup: 0 flat, 1 closed."""
        if self.few:
            petals, wide, rows, middle = 4, wide * 1.3, 1, None
        way = unit(np.asarray(way, float))
        one = unit(np.cross(way, (0.3, 0.9, 0.31)))
        two = np.cross(way, one)
        for row in range(rows):
            a = (np.arange(petals) + 0.5 * row) * 2 * math.pi / petals + self.rng.uniform(0, 0.2)
            out = np.cos(a)[:, None] * one + np.sin(a)[:, None] * two
            up = cup + 0.3 * row
            r = radius * (1 - 0.25 * row)
            self.leaves(stuff, np.asarray(at) + out * radius * 0.1, out * (1 - min(up, 0.95)) + way * up, way - out * up, r, wide * r * 2 * math.pi / petals, PETAL, 0.12, 0.0, thin=False)
        if middle and eye:
            self.ball(middle, np.asarray(at) + way * radius * 0.06, radius * eye, 0.6)

    # ------------------------------------------------------------ whole ones
    def branches(self, bark, at, way, long, thick, levels, split=(2, 4), angle=0.7, rise=0.25, wander=0.12, shrink=0.68, first=0.35, sides=7):
        """Branches out of branches. Returns the last ones: a path for each twig."""
        rng, twigs, todo = self.rng, [], [(np.asarray(at, float), unit(np.asarray(way, float)), long, thick, 0)]
        while todo:
            at, way, long, thick, level = todo.pop()
            path = self.arc(at, way, long, -rise if level else -0.05, 6 if level < 2 else 4, wander * (0.5 if level == 0 else 1))
            last = level == levels
            end = thick * (0.25 if last else 0.55)
            if thick > 0.0035 or not self.few:
                self.stem(bark, path, np.linspace(thick, end, len(path)), max(3, sides - 2 * level))
            if last:
                twigs.append(path)
                continue
            if level == levels - 1 and level:     # and leaves on the outer half of what carries them
                twigs.append(path[len(path) // 2:])
            many = int(rng.integers(split[0], split[1] + 1)) + (level == 0)
            places, ways = self.along(path, many, first if level == 0 else 0.3, 0.97)
            turn = rng.uniform(0, 6.3)
            for k, (p, d) in enumerate(zip(places, ways)):
                one = unit(np.cross(d, (0.2, 0.31, 0.93) if abs(d[2]) < 0.9 else (1, 0, 0)))
                two, a = np.cross(d, one), turn + 2.4 * k + rng.uniform(-0.4, 0.4)
                lean = angle * rng.uniform(0.75, 1.25)
                todo.append((p, d * math.cos(lean) + (one * math.cos(a) + two * math.sin(a)) * math.sin(lean), long * shrink * rng.uniform(0.75, 1.2), end * rng.uniform(0.6, 0.85), level + 1))
            todo.append((path[-1], path[-1] - path[-2], long * shrink * rng.uniform(0.8, 1.1), end * 0.9, level + 1))
        return twigs

    def leafy(self, stuff, twigs, each, long, wide, shape=OVAL, low=0.1, bend=0.3, lift=0.35):
        """Leaves along twigs, their upper sides to the light."""
        rng = self.rng
        at, ways = (np.concatenate(v) for v in zip(*(self.along(t, max(1, rng.poisson(each)), low, 1.0) for t in twigs)))
        n = len(at)
        self.leaves(stuff, at, self.around(ways, lift), UP + rng.normal(0, 0.45, (n, 3)), long * rng.uniform(0.65, 1.2, n), wide * rng.uniform(0.75, 1.15, n), shape, 0.22, bend * rng.uniform(0.2, 1.6, n))

    def shell(self, stuff, spots, ways, long, wide, shape=OVAL):
        """Leaves on the outside of something dense, such as a trimmed hedge."""
        rng, n = self.rng, len(spots)
        aside = unit(np.cross(ways, rng.normal(0, 1, (n, 3))))
        self.leaves(stuff, spots, aside + ways * rng.uniform(0.1, 0.9, n)[:, None] + UP * 0.25, ways + UP * 0.5, long * rng.uniform(0.7, 1.2, n), wide * rng.uniform(0.8, 1.2, n), shape, 0.2, 0.15)

    def made(self):
        """For each material: points, triangles, places on the picture (a row for each point), is it leaves?"""
        out = {}
        for stuff, parts in self.parts.items():
            starts = np.cumsum([0] + [len(p[0]) for p in parts])
            out[stuff] = np.concatenate([p[0] for p in parts]), np.concatenate([p[1] + a for p, a in zip(parts, starts)]), np.concatenate([p[2] for p in parts]), parts[0][3]
        return out
