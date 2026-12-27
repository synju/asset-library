"""Car bodies modelled as a net of four-sided faces that is then rounded off (as a modeller does with a subdivision surface): the lines of the net lie where a real
car has its edges, so gaps, pillars and creases come out clean. The folder cages has a net for each car. Here x runs from the nose back, y across and z up.

The net has rows along the car, from the sill (0) over the belt line (5) and the edge of roof and bonnet (6) to its middle (10), and columns across it, from the middle
of the nose round the front corner, along the side, round the back corner to the middle of the tail. Rows above 6 only exist from the front of the bonnet to the
back window: they end at the columns f4 and g4, where they meet the columns f3 ... f0 and g3 ... g0 of row 6. There can be more rows in between (2.5), but not above 6.

What a design has: columns, rows, part(row, column) -> name of the face above and behind that place (None: open there), arches, lip, windows, glass, along, across (sharp lines), and if it
needs them car (measures that differ from car_shapes.py) and add(net), which puts more faces in with net.place() and net.patch() before it is rounded off. Also, if wanted: window top (the row
the side windows end at, 6 if not given), window round (how round the corners of their glass are) and cuts ((name, function of points: below 0 in that part), ...), pieces cut out of the skin.
"""

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import shapes
from bodies import Body
from shapes import area, both


def rounder(points, faces, sharp, tags):
    """Every face becomes four. sharp: {edge: how many times it stays sharp}. The old points come first, in the same order."""
    n, m = len(points), len(faces)
    sides = np.stack((faces, np.roll(faces, -1, 1)), -1).reshape(-1, 2)
    names, back, many = np.unique(np.sort(sides, 1), axis=0, return_inverse=True, return_counts=True)
    back = back.ravel()
    middle = points[faces].mean(1)
    s = np.array([sharp.get((a, b), 0.0) for a, b in names.tolist()])
    s[many == 1] = 9.0
    near = np.zeros((len(names), 3))
    np.add.at(near, back, np.repeat(middle, 4, 0))
    straight = points[names].mean(1)
    t = np.minimum(s, 1)[:, None]
    edge = straight * t + (1 - t) * (points[names].sum(1) + near) / (2 + many[:, None])
    # the old points
    count, total, half = np.zeros(n), np.zeros((n, 3)), np.zeros((n, 3))
    np.add.at(count, faces.ravel(), 1)
    np.add.at(total, faces.ravel(), np.repeat(middle, 4, 0))
    ends, far = np.zeros(n), np.zeros((n, 3))
    for k in (0, 1):
        np.add.at(half, names[:, k], straight)
        np.add.at(ends, names[:, k], 1)
    k = np.maximum(count, 1)[:, None]
    smooth = (total / k + 2 * half / np.maximum(ends, 1)[:, None] + (k - 3) * points) / k
    bent, much = np.zeros(n), np.zeros(n)
    on = s > 0
    for a, b in ((0, 1), (1, 0)):
        np.add.at(bent, names[on, a], 1)
        np.add.at(much, names[on, a], s[on])
        np.add.at(far, names[on, a], points[names[on, b]])
    crease = (6 * points + far) / 8
    hard = np.where((bent == 2)[:, None], crease, points)
    t = np.where(bent >= 2, np.minimum(much / np.maximum(bent, 1), 1), 0)[:, None]
    old = hard * t + smooth * (1 - t)
    e, f = n + back.reshape(-1, 4), n + len(names) + np.arange(m)
    new = np.stack([np.stack((faces[:, k], e[:, k], f, e[:, k - 1]), 1) for k in range(4)], 1).reshape(-1, 4)
    more = {}
    for (a, b), v, i in zip(names[on & (many > 1)].tolist(), s[on & (many > 1)], np.flatnonzero(on & (many > 1))):
        if v > 1:
            more[a, n + int(i)] = more[b, n + int(i)] = v - 1
    return np.concatenate((old, edge, middle)), new, more, np.repeat(tags, 4)


class Net:
    """rows: {row: [(x, y, z) for each column]}, the lines of the net on the side where y is above 0; rows from 7 on: {column: (x, y, z)}."""

    def __init__(self, design):
        self.columns, rows, self.names = design["columns"], design["rows"], []
        self.at = {(r, c): p for r, line in rows.items() for c, p in (zip(self.columns, line) if not isinstance(line, dict) else line.items())}
        self.points, self.ids, self.faces, self.tags, self.sharp = [], {}, [], [], {}
        self.bend, self.cuts = design.get("window round", 0.0), design.get("cuts", ())
        self.levels = sorted(rows)
        low, high = self.levels[0], self.levels[-1]
        sides = [k for k in self.levels if 0 <= k <= 3]
        first, last = self.columns.index("f4"), self.columns.index("g4")
        self.top = high
        holes = self.holes = {}
        for x, z, r, ring in design["arches"]:    # places on a circle for the points round a wheel
            around = [(k, ring[0]) for k in sides] + [(3, c) for c in ring[1:-1]] + [(k, ring[-1]) for k in sides[::-1]]
            begin = np.arcsin((self.at[0, ring[0]][2] - z) / (r + design["lip"]))
            turn = np.linspace(np.pi - begin, begin, len(around))
            for key, a in zip(around, turn):
                self.at[key] = (x + (r + design["lip"]) * np.cos(a), self.at[key][1], z + (r + design["lip"]) * np.sin(a))
            for k in [k for k in self.levels if k < 0]:               # below it
                for c in (ring[0], ring[-1]):
                    self.at[k, c] = (self.at[0, c][0], *self.at[k, c][1:])
            holes[tuple(ring)] = around, turn, x, z, r
        for s in (-1, 1):
            for r, up in zip(self.levels, self.levels[1:]):
                for i, (c, d) in enumerate(zip(self.columns, self.columns[1:])):
                    if r >= 6 and not first <= i < last or r < 3 and any(c in ring[:-1] for ring in holes):
                        continue
                    self.face([(r, c), (r, d), (up, d), (up, c)], s, design["part"](r, c))
            for around, turn, x, z, r in holes.values():
                loops = [[self.key(*k, s) for k in around]]
                bend = {}                         # a gap that runs into the arch goes straight on over its rolled edge
                for end, i in ((around[0][1], -1), (around[-1][1], 1)):
                    j = self.columns.index(end) + i
                    c = self.columns[min(j, j - i)]
                    if design["part"](2, c) != design["part"](3, c):
                        p, w = np.array(self.at[3, end])[[0, 2]] - (x, z), np.array(self.at[3, end])[[0, 2]] - np.array(self.at[3, self.columns[j]])[[0, 2]]
                        bend[3, end] = p, w / np.linalg.norm(w)
                for n, (more, out) in enumerate(((0.012, 0.004), (0.0, 0.001), (0.0, -0.035))):
                    loop = []
                    for key, a in zip(around, turn):
                        name = (key, n, s, "ring", x)
                        self.ids[name] = len(self.points)
                        if key in bend:
                            p, w = bend[key]
                            root = (p @ w) ** 2 - p @ p + (r + more) ** 2
                            q = p + w * (-(p @ w) - max(root, 0) ** 0.5)
                            a = a + np.clip(np.arctan2(q[1], q[0]) - a, -0.24, 0.24)
                        self.points.append((x + (r + more) * np.cos(a), s * (self.at[key][1] + out), z + (r + more) * np.sin(a)))
                        loop.append(self.ids[name])
                    for k in range(len(around) - 1):
                        a, b, c, d = loops[-1][k], loops[-1][k + 1], loop[k + 1], loop[k]
                        self.faces.append((d, c, b, a) if s < 0 else (a, b, c, d))
                        # it belongs to what it is the edge of
                        (q, here), (w, there) = around[k], around[k + 1]
                        i = self.columns.index(here)
                        side_ = self.columns[i - 1] if here == around[0][1] else here
                        self.tags.append("clad" if design.get("clad") else design["part"](min(q, w), side_) if here == there else design["part"](3, here))
                        self.sharp[min(d, c), max(d, c)] = (0.2, 2.0, 0)[n]
                    loops.append(loop)
                for k, key in enumerate(around):  # the gap stays one line, without a claw at its end
                    if key in bend:
                        for one, two in zip(loops, loops[1:]):
                            self.sharp[min(one[k], two[k]), max(one[k], two[k])] = 3.0
        ends = [self.columns.index(c) for around, *_ in holes.values() for c in (around[0][1], around[-1][1])]
        for i, (c, d) in enumerate(zip(self.columns, self.columns[1:])):                 # the gap over the bumpers
            if (i < min(ends) or i >= max(ends)) and design["part"](2, c) != design["part"](3, c) and (3, c) in self.at:
                self.edge((3, c), (3, d), 3.0)
        for (r, c, d, much) in design["along"]:   # sharp lines along the car
            i, j = self.columns.index(c), self.columns.index(d)
            for one, two in zip(self.columns[i:j], self.columns[i + 1:j + 1]):
                self.edge((r, one), (r, two), much)
        for (c, q, r, much) in design["across"]:
            for k, up in zip(self.levels, self.levels[1:]):
                if q <= k < r:
                    self.edge((k, c), (up, c), much)
        if "add" in design:
            design["add"](self)
        self.points, self.faces = np.array(self.points, float), np.array(self.faces)
        self.names = sorted(set(self.tags))
        self.tags = np.array([self.names.index(t) for t in self.tags])

    def place(self, x, y, z):
        """A point of its own, not joined to the rest. Gives its number."""
        self.points.append((x, y, z))
        return len(self.points) - 1

    def patch(self, grid, tag, sharp=0.0):
        """Faces between rows of point numbers: seen from outside, along a row is to the right and the next row is above it. sharp: along the outer edge of the patch."""
        for low, high in zip(grid, grid[1:]):
            for a, b, c, d in zip(low, low[1:], high[1:], high):
                self.faces.append((a, b, c, d))
                self.tags.append(tag)
        if sharp:
            rim = [*grid[0], *[row[-1] for row in grid[1:]], *grid[-1][-2::-1], *[row[0] for row in grid[-2::-1]]]
            for a, b in zip(rim, rim[1:]):
                self.sharp[min(a, b), max(a, b)] = sharp

    def key(self, r, c, s):
        if r > 6 and c in ("f4", "g4"):           # the end of the upper rows
            r, c = 6, c[0] + str(10 - r)
        p = self.at[r, c]
        name = (r, c, 0 if p[1] == 0 else s)
        if name not in self.ids:
            self.ids[name] = len(self.points)
            self.points.append((p[0], s * p[1], p[2]))
        return self.ids[name]

    def face(self, corners, s, tag):
        if tag is None:                           # open there, as over the bed of a bakkie
            return
        four = [self.key(*k, s) for k in corners]
        self.faces.append(four if s < 0 else four[::-1])
        self.tags.append(tag)

    def edge(self, a, b, much):
        for s in (-1, 1):
            i, j = self.key(*a, s), self.key(*b, s)
            self.sharp[min(i, j), max(i, j)] = max(much, self.sharp.get((min(i, j), max(i, j)), 0))

    def round(self, times):
        """The finished surface: it goes through the points of the net, not just near them."""
        goal = self.points
        net = goal.copy()
        for _ in range(5):
            p, f, s, t = net, self.faces, self.sharp, self.tags
            for _ in range(2):
                p, f, s, t = rounder(p, f, s, t)
            net = net + 0.8 * (goal - p[:len(goal)])
        p, f, s, t = net, self.faces, self.sharp, self.tags
        for _ in range(times):
            p, f, s, t = rounder(p, f, s, t)
        for around, turn, x, z, r in self.holes.values():                                # each arch exactly round
            for side in (-1, 1):
                far, a = np.hypot(p[:, 0] - x, p[:, 2] - z), (np.arctan2(p[:, 2] - z, p[:, 0] - x) + np.pi / 2) % (2 * np.pi) - np.pi / 2
                y = np.interp(-a, -turn, [self.at[k][1] for k in around])
                near = (p[:, 1] * side > y - 0.055) & (far < r + 0.14) & (a > turn[-1] - 0.02) & (a < turn[0] + 0.02)
                if times < 2 or not near.any():
                    continue
                cell = np.linspace(turn[-1] - 0.02, turn[0] + 0.02, 41 if times > 2 else 15)
                which = np.clip(np.searchsorted(cell, a[near]) - 1, 0, len(cell) - 2)
                low = np.full(len(cell) - 1, np.inf)
                np.minimum.at(low, which, far[near])
                good = np.isfinite(low)
                inner = np.interp(a[near], ((cell[1:] + cell[:-1]) / 2)[good], low[good])
                push = (r - inner) * np.clip(1 - (far[near] - inner) / 0.12, 0, 1) ** 2 * np.clip(np.minimum(a[near] - turn[-1], turn[0] - a[near]) / 0.2, 0, 1)
                p[near, 0] += push * np.cos(a[near])
                p[near, 2] += push * np.sin(a[near])
        return p, f, t

    def line(self, places, more=6):
        """A smooth line through points of the net on the side where y is above 0."""
        p = np.array([self.at[k] for k in places], float)
        t = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))))
        at = np.linspace(0, t[-1], (len(p) - 1) * more + 1)
        return np.column_stack([shapes.Line(list(zip(t, p[:, n])))(at) for n in range(3)])


class Shaped(Body):
    """A body from a net. Its measures in car_shapes.py still say where lamps, grilles, seats and wheels go."""

    def __init__(self, car, design, detail=True, dent=None):
        super().__init__({**car, **design.get("car", {})}, detail, dent)
        self.design, self.net, self.arch, self.tree = design, Net(design), design["arches"][0][2], None
        side = design["windows"]
        self.car["window"] = tuple((p[0], p[2]) for p in np.concatenate((self.net.line([(5, c) for c in side]), self.net.line([(design.get("window top", 6), c) for c in side])[::-1])))
        self.screens = {}
        for name, (a, b) in design["glass"].items():
            across = lambda c: self.net.line([(r, c) if c[0] not in "fg" else (6, c[0] + str(10 - r)) for r in (10, 9, 8, 7)])       # noqa: E731
            i, j = (self.net.columns.index(c) for c in (a, b))
            up = self.net.line([(7, c) if c[0] not in "fg" else (6, c[0] + "3") for c in self.net.columns[i:j + 1]])
            half = np.concatenate((across(a)[:, 1:], up[1:-1, 1:], across(b)[::-1, 1:]))
            self.screens[name] = np.concatenate((half, (half * (-1, 1))[::-1]))

    def liner(self, x, many):
        """Points along the inner edge of a wheel arch, on the side where y is above 0, for what is behind it."""
        around, turn, x, z, r = next(hole for hole in self.net.holes.values() if abs(hole[2] - x) < 0.2)
        a = np.linspace(turn[0], turn[-1], many)
        y = np.interp(-a, -turn, [self.net.at[k][1] for k in around])
        return np.column_stack((x + (r + 0.004) * np.cos(a), y - 0.028, z + (r + 0.004) * np.sin(a)))

    def waist(self):
        """The line under the side windows from the front to the back, in pieces: one for each door it runs over."""
        cs, part = list(self.design["windows"]), self.design["part"]
        i = self.net.columns.index
        cs = [c for c in cs if part(4, c) is not None]
        breaks = [c for b, c in zip(cs, cs[1:]) if part(4, self.net.columns[i(c) - 1]) != part(4, c)]
        line = self.net.line([(5, c) for c in cs], 10)
        cuts = [line[0, 0], *[self.net.at[5, c][0] for c in breaks], line[-1, 0]]
        return [[(x, np.interp(x, line[:, 0], line[:, 2])) for x in np.linspace(a + (0.003 if n else 0), b - (0.003 if n < len(cuts) - 2 else 0), max(4, int((b - a) / 0.03)))] for n, (a, b) in enumerate(zip(cuts, cuts[1:]))]

    def window(self, p, more=0.0):
        return area(p[:, 0], p[:, 2], self.car["window"], self.net.bend) + 0.024 - more

    def surface(self):
        if self.made is None:
            p, quads, tags = self.net.round(3 if self.detail else 2)
            tri, which = np.concatenate((quads[:, :3], quads[:, [0, 2, 3]])), np.concatenate((tags, tags))
            normal = self.normals(p, tri)
            names = list(self.net.names)
            self.tree = BVHTree.FromPolygons(p.tolist(), tri.tolist())
            cuts = [(name, where, None) for name, where in self.outlines() if name.startswith(("lamp", "round", "fog", "tail", "grille", "corner", "valance") + (("flap",) if self.detail else ()))]
            if "flap_at" in self.car:             # the fuel flap that much further back and up
                off = np.array((self.car["flap_at"][0], 0, self.car["flap_at"][1]))
                cuts = [(name, (lambda q, where=where: where(q - off)) if name == "flap" else where, only) for name, where, only in cuts]
            for n, (a, b) in enumerate(self.panes()):
                cuts.append((f"window {n}", lambda q, a=a, b=b: both(self.window(q), both(a(q), b(q)), self.net.bend), "window edge"))
            for name, line in self.screens.items():
                cuts.append((name, lambda q, line=line: area(q[:, 1], q[:, 2], line) + 0.034, "screen edge" if name == "windscreen" else "screen edge back"))
            cuts += [(name, where, None) for name, where in self.net.cuts if self.detail or name.startswith("canopy")]
            whole, free = np.column_stack((p, normal)), np.ones(len(tri), bool)
            for name, where, only in cuts:        # cut exactly along each outline; what has a name already keeps it
                names.append(name)
                box = where(whole[:, :3])
                here = np.zeros(len(tri), bool)
                here[(box[tri].min(1) < 0.03)] = True
                if only:
                    here &= which == names.index(only)
                here &= free
                for turn in range(2 if self.detail and name.startswith("tail") and self.design.get("tail fine") or (name, where) in self.net.cuts and (name == "corner" or name == "flap" and self.net.cuts[0][1] is where) else 1 if (name.startswith(("lamp", "round", "fog", "tail", "corner", "grille", "flap", "canopy")) or name.startswith("window") and self.design.get("window fine")) and self.detail else 0):
                    whole, tri, which, free = self.refine(whole, tri, which, free, (here if len(here) == len(tri) else free) & (np.abs(where(whole[tri, :3].mean(1))) < (0.03 if not name.startswith("canopy") else 0.012, 0.012)[turn]))
                value = where(whole[:, :3])
                tri2, tag = tri, np.column_stack((which, free))
                whole, tri, tag = self.cut(whole, tri2, tag, value, where)
                which, free = tag[:, 0].copy(), tag[:, 1].astype(bool)
                inside = (where(whole[tri, :3].mean(1)) < 0) & free
                if only:
                    inside &= which == names.index(only)
                which[inside] = len(names) - 1
                free[inside] = False
            self.made = whole[:, :3], tri, shapes.unit(whole[:, 3:]), names, self.scraps(whole[:, :3], tri, which)
        return self.made

    @staticmethod
    def scraps(p, tri, which):
        """Tiny loose bits left between two cuts go to the part they touch most."""
        n = len(tri)
        edge = np.sort(np.concatenate((tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]])), 1)
        key, who = edge[:, 0].astype(np.int64) * len(p) + edge[:, 1], np.tile(np.arange(n), 3)
        order = np.argsort(key, kind="stable")
        pair = np.flatnonzero(key[order][1:] == key[order][:-1])
        a, b = who[order][pair], who[order][pair + 1]
        same = which[a] == which[b]
        name = np.arange(n)
        while True:                               # the lowest number of each connected bit
            new = name.copy()
            np.minimum.at(new, name[a[same]], name[b[same]])
            np.minimum.at(new, name[b[same]], name[a[same]])
            new = new[new][name]
            new = new[new]
            if (new == name).all():
                break
            name = new
        size = np.bincount(name, np.linalg.norm(np.cross(p[tri[:, 1]] - p[tri[:, 0]], p[tri[:, 2]] - p[tri[:, 0]]), axis=1) / 2, n)
        which = which.copy()
        for one in np.unique(name[size[name] < 0.0004]):
            touch = np.concatenate((which[b[(name[a] == one) & ~same]], which[a[(name[b] == one) & ~same]]))
            if len(touch):
                which[name == one] = np.bincount(touch).argmax()
        return which

    @staticmethod
    def normals(p, tri):
        n = np.cross(p[tri[:, 1]] - p[tri[:, 0]], p[tri[:, 2]] - p[tri[:, 0]])
        out = np.zeros_like(p)
        for k in range(3):
            np.add.at(out, tri[:, k], n)
        return shapes.unit(out)

    @staticmethod
    def refine(whole, tri, which, free, where):
        """As shapes.finer, keeping track of what each triangle belongs to."""
        if not where.any():
            return whole, tri, which, free
        new, small, parent = shapes.finer(whole, tri, where, whose=True)
        return new, small, which[parent], free[parent]

    @staticmethod
    def cut(whole, tri, tag, value, where=None):
        """shapes.split, one name at a time, so that each piece stays what it was."""
        value = np.where(np.abs(value) < 0.0004, 0.0, value)
        sign = np.sign(value[tri])
        crossed = (sign.min(1) < 0) & (sign.max(1) > 0)
        if not crossed.any():
            return whole, tri, tag
        new, tri2 = shapes.split(whole, tri, value, near=0.0004, where=where)
        zero = (sign[crossed] == 0).any(1)
        own = tag[crossed]
        tags = np.concatenate((tag[~crossed], own[~zero], own[~zero], own[~zero], own[zero], own[zero]))
        assert len(tags) == len(tri2)
        return new, tri2, tags

    # ------------------------------------------------------------ where its surface is
    def ray(self, p, way):
        if self.tree is None:                     # it is there before the lamps are cut
            self.surface()
        hit = self.tree.ray_cast(Vector(p), Vector(way))
        return np.array(hit[0]) if hit[0] is not None else None

    def reach(self, p, axis, way):
        out = np.atleast_2d(np.array(p, float)).copy()
        for q in out:
            begin = q.copy()
            begin[axis] = way * 9.0
            go = np.zeros(3)
            go[axis] = -way
            hit = self.ray(begin, go)
            if hit is None:                       # past its edge: the nearest place
                begin[axis] = {0: self.long * (way > 0), 1: way * self.half, 2: self.high}[axis]
                hit = np.array(self.tree.find_nearest(Vector(begin))[0])
            q[:] = hit
        return out[0] if len(out) == 1 else out

    def __call__(self, p):
        if self.tree is None:                     # it is there before the lamps are cut
            self.surface()
        out = np.empty(len(p))
        for n, q in enumerate(p):
            at, way, _, far = self.tree.find_nearest(Vector(q))
            out[n] = far if (Vector(q) - at).dot(way) > 0 else -far
        return out
