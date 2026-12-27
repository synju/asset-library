"""Smooth shapes from formulas, only with numbers: a shape is a function that is below 0 inside. bodies.py makes cars of them.

skin() finds the surface as triangles, split() cuts it along any line that another function draws on it, border() finds the edge of a part.
"""

import numpy as np


def unit(v):
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)


class Line:
    """A smooth line through points (at, value) that never swings beyond them. After its ends it stays the same."""

    def __init__(self, points):
        self.x, self.y = (np.array(v, float) for v in zip(*points))
        h, d = np.diff(self.x), np.diff(self.y) / np.diff(self.x)
        m = np.zeros(len(self.x))
        for k in range(1, len(d)):
            if d[k - 1] * d[k] > 0:
                a, b = 2 * h[k] + h[k - 1], h[k] + 2 * h[k - 1]
                m[k] = (a + b) / (a / d[k - 1] + b / d[k])
        m[0], m[-1] = (d[0], d[-1]) if len(d) > 1 else (d[0], d[0])
        self.m, self.h = m, h

    def __call__(self, x):
        x = np.clip(x, self.x[0], self.x[-1])
        k = np.clip(np.searchsorted(self.x, x, side="right") - 1, 0, len(self.h) - 1)
        h = self.h[k]
        t = (x - self.x[k]) / h
        return ((1 + 2 * t) * (1 - t) ** 2 * self.y[k] + t * (1 - t) ** 2 * h * self.m[k] + t * t * (3 - 2 * t) * self.y[k + 1] + t * t * (t - 1) * h * self.m[k + 1])

    def slope(self, x):
        return (self(x + 0.004) - self(x - 0.004)) / 0.008


def both(a, b, k=0.0):
    """Where two shapes overlap; k: how round the edge between them is."""
    if not np.any(k):
        return np.maximum(a, b)
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.maximum(a, b) + h * h * k / 4


def either(a, b, k=0.0):
    return -both(-a, -b, k)


def area(x, y, corners, r=0.0):
    """How far a place is from an outline in a plane, below 0 inside. r: how round its corners are."""
    corners = np.asarray(corners, float)
    if r:                                         # pull the outline in, and let it grow again round its corners
        turn = np.sum(corners[:, 0] * np.roll(corners[:, 1], -1) - np.roll(corners[:, 0], -1) * corners[:, 1])
        c = corners if turn > 0 else corners[::-1]
        before, after = unit(c - np.roll(c, 1, 0)), unit(np.roll(c, -1, 0) - c)
        n1, n2 = np.column_stack((-before[:, 1], before[:, 0])), np.column_stack((-after[:, 1], after[:, 0]))
        corners = c + (n1 + n2) * (r / np.maximum(1 + (n1 * n2).sum(1), 0.25))[:, None]
    far, inside = np.full(np.shape(x), np.inf), np.zeros(np.shape(x), bool)
    for (ax, ay), (bx, by) in zip(corners, np.roll(corners, -1, 0)):
        ex, ey, wx, wy = bx - ax, by - ay, x - ax, y - ay
        t = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey + 1e-15), 0, 1)
        far = np.minimum(far, (wx - ex * t) ** 2 + (wy - ey * t) ** 2)
        if by != ay:
            inside ^= ((ay > y) != (by > y)) & (x < ex * (y - ay) / (by - ay) + ax)
    return np.where(inside, -1, 1) * np.sqrt(far) - r


def ways(shape, p, h=0.0015):
    """Which way it grows fastest: out of the surface."""
    out = np.empty_like(p)
    for n in range(3):
        step = np.zeros(3)
        step[n] = h
        out[:, n] = shape(p + step) - shape(p - step)
    return out / (2 * h)


def onto(shape, p, reach, rounds=4):
    """Moves points to the nearest place on the surface."""
    for _ in range(rounds):
        g = ways(shape, p)
        step = shape(p)[:, None] * g / np.maximum((g * g).sum(1, keepdims=True), 0.05)
        far = np.linalg.norm(step, axis=1, keepdims=True)
        p = p - step * np.minimum(1, reach / np.maximum(far, 1e-9))
    return p


def skin(shape, low, high, cell):
    """Points and triangles of its surface, all about one cell large, turned outwards."""
    low = np.asarray(low, float)
    many = np.ceil((np.asarray(high) - low) / cell).astype(int) + 1
    axes = [low[n] + np.arange(many[n]) * cell for n in range(3)]
    grid = np.stack(np.meshgrid(*axes, indexing="ij"), -1).reshape(-1, 3)
    v = shape(grid).reshape(many)
    inside = v < 0
    cells = np.zeros(many - 1, int)
    for i in (0, 1):
        for j in (0, 1):
            for k in (0, 1):
                cells += inside[i:many[0] - 1 + i, j:many[1] - 1 + j, k:many[2] - 1 + k]
    name = np.full(many - 1, -1)
    used = (cells > 0) & (cells < 8)
    name[used] = np.arange(used.sum())
    total, count = np.zeros((used.sum(), 3)), np.zeros(used.sum())
    quads = []
    for axis in range(3):
        one, two = (axis + 1) % 3, (axis + 2) % 3
        a, b = (np.take(v, range(s, many[axis] - 1 + s), axis) for s in (0, 1))
        at = np.argwhere((a < 0) != (b < 0))
        t = a[tuple(at.T)] / (a[tuple(at.T)] - b[tuple(at.T)])
        place = at.astype(float)
        place[:, axis] += t
        place = low + place * cell
        four = []
        good = np.ones(len(at), bool)
        for i, j in ((0, 0), (1, 0), (1, 1), (0, 1)):
            c = at.copy()
            c[:, one] -= i
            c[:, two] -= j
            ok = ((c >= 0) & (c < many - 1)).all(1)
            good &= ok
            n = np.where(ok, name[tuple(np.clip(c, 0, many - 2).T)], -1)
            np.add.at(total, n[ok], place[ok])
            np.add.at(count, n[ok], 1)
            four.append(n)
        four = np.stack(four, 1)[good]
        quads.append(four)                        # turned outwards below, all at once
    points = onto(shape, total / count[:, None], cell * 0.6)
    quads = np.concatenate(quads)
    tri = np.concatenate((quads[:, :3], quads[:, [0, 2, 3]]))
    g = ways(shape, points[tri].mean(1))
    n = np.cross(points[tri[:, 1]] - points[tri[:, 0]], points[tri[:, 2]] - points[tri[:, 0]])
    wrong = (n * g).sum(1) < 0
    tri[wrong] = tri[wrong][:, ::-1]
    return points, tri[np.linalg.norm(n, axis=1) > 1e-9]


def split(points, tri, value, move=None, near=0.0012, where=None):
    """Cuts triangles where value (one for each point) goes through 0. move: puts new points where they belong, such as onto().
    where: what value was worked out with, to find the exact place on curved lines."""
    value = np.where(np.abs(value) < near, 0.0, value)
    sign = np.sign(value[tri])
    cut = (sign.min(1) < 0) & (sign.max(1) > 0)
    if not cut.any():
        return points, tri
    t, s = tri[cut], sign[cut]
    zero = (s == 0).any(1)
    # turn each so that its first corner is the one alone, or the one the line goes through
    first = np.where(zero, np.argmax(s == 0, 1), np.argmax(s == -np.sign(s.sum(1))[:, None], 1))
    t = np.take_along_axis(t, (first[:, None] + np.arange(3)) % 3, 1)
    edges = np.concatenate((t[~zero][:, [0, 1]], t[~zero][:, [0, 2]], t[zero][:, [1, 2]]))
    names, back = np.unique(np.sort(edges, 1), axis=0, return_inverse=True)
    back = back.ravel()
    a, b = value[names[:, 0]], value[names[:, 1]]
    at = a / (a - b)
    if where:
        low, high = np.zeros(len(a)), np.ones(len(a))
        for _ in range(12):
            here = where((points[names[:, 0]] + (points[names[:, 1]] - points[names[:, 0]]) * at[:, None])[:, :3])
            same = np.sign(here) == np.sign(a)
            low, high = np.where(same, at, low), np.where(same, high, at)
            at = (low + high) / 2
    new = points[names[:, 0]] + (points[names[:, 1]] - points[names[:, 0]]) * at[:, None]
    if move:
        new = move(new)
    ids, n = back + len(points), int((~zero).sum())
    p, q, o = ids[:n], ids[n:2 * n], ids[2 * n:]
    x, y = t[~zero], t[zero]
    return np.concatenate((points, new)), np.concatenate((tri[~cut], np.column_stack((x[:, 0], p, q)), np.column_stack((p, x[:, 1], x[:, 2])), np.column_stack((p, x[:, 2], q)),
                                                          np.column_stack((y[:, 0], y[:, 1], o)), np.column_stack((y[:, 0], o, y[:, 2]))))


def finer(points, tri, which, move=None, whose=False):
    """Four for one, where asked. Triangles next to those are cut in two or three, so that no gaps open.
    whose: also gives which triangle each one was part of."""
    n = len(points)
    code = lambda e: np.minimum(e[:, 0], e[:, 1]).astype(np.int64) * n + np.maximum(e[:, 0], e[:, 1])         # noqa: E731
    sides = np.stack([code(tri[:, k]) for k in ([0, 1], [1, 2], [2, 0])], 1)
    names = np.unique(sides[which])
    new = (points[names // n] + points[names % n]) / 2
    if move:
        new = move(new)
    at = np.minimum(np.searchsorted(names, sides), max(len(names) - 1, 0))
    cut = names[at] == sides
    many, mid, out = cut.sum(1), at + n, [tri[cut.sum(1) == 0]]
    was = [np.flatnonzero(many == 0)]
    first = np.where(many == 1, np.argmax(cut, 1), (np.argmin(cut, 1) + 1) % 3)                               # the first side that is cut
    turn = (first[:, None] + np.arange(3)) % 3
    t, m = np.take_along_axis(tri, turn, 1), np.take_along_axis(mid, turn, 1)
    for k, whole in ((1, ((0, "a", 2), ("a", 1, 2))), (2, (("a", 1, "b"), (0, "a", "b"), (0, "b", 2))), (3, ((0, "a", "c"), ("a", 1, "b"), ("c", "b", 2), ("a", "b", "c")))):
        for one in whole:
            out.append(np.column_stack([m[many == k, "abc".index(c)] if isinstance(c, str) else t[many == k, c] for c in one]))
            was.append(np.flatnonzero(many == k))
    return (np.concatenate((points, new)), np.concatenate(out)) + ((np.concatenate(was),) if whose else ())


def alone(points, tri):
    """Only the points these triangles use. Also gives which ones they were."""
    used, back = np.unique(tri, return_inverse=True)
    return points[used], back.reshape(-1, 3), used


def border(points, tri):
    """The edges of a part (in the direction of its triangles), and for each point the way into the part, 0 where it is not at the edge."""
    edges = np.concatenate((tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]))
    third = np.concatenate((tri[:, 2], tri[:, 0], tri[:, 1]))
    key = np.sort(edges, 1)
    names, back, many = np.unique(key[:, 0].astype(np.int64) * len(points) + key[:, 1], return_inverse=True, return_counts=True)
    single = many[back.ravel()] == 1
    edges, third = edges[single], third[single]
    along = unit(points[edges[:, 1]] - points[edges[:, 0]])
    into = points[third] - points[edges[:, 0]]
    into = unit(into - along * (into * along).sum(1, keepdims=True))
    way = np.zeros_like(points)
    np.add.at(way, edges[:, 0], into)
    np.add.at(way, edges[:, 1], into)
    size = np.linalg.norm(way, axis=1, keepdims=True)
    return edges, way / np.maximum(size, 1e-9) * np.minimum(2 / np.maximum(size, 0.7), 1.5) * (size > 1e-9)
