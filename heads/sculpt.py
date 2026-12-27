"""Sculpting with formulas: shapes that melt together, turned into a mesh.

A shape is a function of points p (n, 3) giving how far each is from its surface, negative
inside. Used by the heads in this folder.
"""

import multiprocessing

import numpy as np


def ball(p, at, size):
    """An ellipsoid. size: one radius, or one for each way."""
    size = np.broadcast_to(np.asarray(size, np.float32), 3)
    q = (p - np.asarray(at, np.float32)) / size
    far = np.sqrt((q * q).sum(-1)) + 1e-6
    return far * (far - 1) / (np.sqrt(((q / size) ** 2).sum(-1)) + 1e-6)


def rod(p, a, b, ra, rb=None):
    """From a to b, as thick as ra there and rb here."""
    a, b = np.asarray(a, np.float32), np.asarray(b, np.float32)
    rb = ra if rb is None else rb
    way = b - a
    t = np.clip(((p - a) @ way) / (way @ way), 0, 1)
    return np.linalg.norm(p - a - t[..., None] * way, axis=-1) - (ra + (rb - ra) * t)


def box(p, at, half, round_=0.05, turn=0.0):
    """turn: about the axis from side to side, radians."""
    q = p - np.asarray(at, np.float32)
    if turn:
        c, s = np.cos(turn), np.sin(turn)
        q = np.stack((c * q[..., 0] + s * q[..., 2], q[..., 1], -s * q[..., 0] + c * q[..., 2]), -1)
    q = np.abs(q) - (np.asarray(half, np.float32) - round_)
    return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - round_


def add(a, b, k=0.0):
    """Both, melted together over a distance k."""
    if not k:
        return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k / 4


def cut(a, b, k=0.0):
    """a without b."""
    return -add(-a, b, k)


def both(a, b, k=0.0):
    """Only where a and b are."""
    return -add(-a, -b, k)


def noise(p, size, seed=0):
    """Smooth and random, about -1 to 1, with lumps of this size."""
    q = p / size + 100.0
    base = np.floor(q).astype(np.int64)
    f = (q - base).astype(np.float32)
    f = f * f * (3 - 2 * f)
    out = np.zeros(p.shape[:-1], np.float32)
    for corner in np.ndindex(2, 2, 2):
        i = base + corner
        h = (i[..., 0] * 73856093) ^ (i[..., 1] * 19349663) ^ (i[..., 2] * 83492791) ^ (seed * 2654435761 % (1 << 31))
        h = ((h ^ (h >> 13)) * 1274126177) & 0x7FFFFFFF
        weight = np.prod([f[..., k] if corner[k] else 1 - f[..., k] for k in range(3)], axis=0)
        out += weight * (h % 65536 / 32768.0 - 1).astype(np.float32)
    return out


_shape = None


def _work(points):
    return _shape(points)


def everywhere(shape, points):
    """The shape at all these points, worked out by several processes."""
    global _shape
    if len(points) < 40_000:
        return shape(points)
    _shape = shape                      # they are copies of this one, so they know it
    with multiprocessing.get_context("fork").Pool(12) as pool:
        return np.concatenate(pool.map(_work, np.array_split(points, max(12, len(points) // 60_000)), chunksize=1))


def mesh(shape, low, high, step):
    """(points, four-sided faces) of a shape inside a box."""
    axes = [np.arange(a, b + step, step, dtype=np.float32) for a, b in zip(low, high)]
    n = [len(a) for a in axes]
    value = np.empty(n, np.float32)
    # In blocks: one that is far from the surface needs no more than its middle worked out.
    size = 12
    blocks = [np.arange(0, k, size) for k in n]
    corner = np.stack(np.meshgrid(*blocks, indexing="ij"), -1).reshape(-1, 3)
    middle = np.asarray(low, np.float32) + (corner + size / 2) * np.float32(step)
    far = shape(middle.astype(np.float32))

    wanted = np.zeros(n, bool)
    for k in range(len(corner)):
        where = tuple(slice(c, c + size) for c in corner[k])
        value[where] = far[k]
        wanted[where] = abs(far[k]) <= size * step * 1.6
    at = np.argwhere(wanted).astype(np.float32) * np.float32(step) + np.array([a[0] for a in axes], np.float32)
    value[wanted] = everywhere(shape, at)
    inside = value < 0
    cells = np.zeros([k - 1 for k in n], np.int8)
    for c in np.ndindex(2, 2, 2):
        cells += inside[c[0]:n[0] - 1 + c[0], c[1]:n[1] - 1 + c[1], c[2]:n[2] - 1 + c[2]]
    cell = np.argwhere((cells > 0) & (cells < 8))
    number = np.full(cells.shape, -1, np.int64)
    number[tuple(cell.T)] = np.arange(len(cell))
    # A point in every cell the surface runs through, in the middle of where it crosses the sides.
    total, count = np.zeros((len(cell), 3), np.float32), np.zeros(len(cell), np.float32)
    faces = []
    for axis in range(3):
        u, v = [k for k in range(3) if k != axis]
        for du, dv in np.ndindex(2, 2):
            a = cell.copy()
            a[:, u] += du
            a[:, v] += dv
            b = a.copy()
            b[:, axis] += 1
            va, vb = value[tuple(a.T)], value[tuple(b.T)]
            cross = (va < 0) != (vb < 0)
            t = va[cross] / (va[cross] - vb[cross])
            at = a[cross].astype(np.float32)
            at[:, axis] += t
            total[cross] += at
            count[cross] += 1
        a = [slice(None)] * 3
        b = [slice(None)] * 3
        a[axis], b[axis] = slice(0, -1), slice(1, None)
        cross = inside[tuple(a)] != inside[tuple(b)]
        where = np.argwhere(cross)
        where = where[(where[:, u] > 0) & (where[:, v] > 0) & (where[:, u] < n[u] - 1) & (where[:, v] < n[v] - 1)]
        ring = []
        for du, dv in ((1, 1), (0, 1), (0, 0), (1, 0)):
            q = where.copy()
            q[:, u] -= du
            q[:, v] -= dv
            ring.append(number[tuple(q.T)])
        ring = np.stack(ring, 1)
        flip = inside[tuple(where.T)] ^ (axis == 1)
        ring[~flip] = ring[~flip][:, ::-1]
        faces.append(ring)
    points = total / count[:, None] * step + np.array([a[0] for a in axes], np.float32)
    for _ in range(3):                            # onto the surface itself
        e = step * 0.3
        move = np.eye(3, dtype=np.float32) * e
        many = everywhere(shape, np.concatenate([points] + [points + s * move[k] for k in range(3) for s in (1, -1)])).reshape(7, -1)
        d, slope = many[0], np.stack([many[1 + 2 * k] - many[2 + 2 * k] for k in range(3)], -1) / (2 * e)
        points = points - np.clip(d / np.maximum((slope ** 2).sum(-1), 0.2), -step / 2, step / 2)[:, None] * slope
    return points, np.concatenate(faces)
