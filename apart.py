"""Keeps flat faces from lying in exactly the same place.

Where two parts share a plane, such as the bars of a frame at its corners, a viewer cannot
tell which is in front and swaps them from one frame to the next. Here they are moved a fraction
of a millimetre apart, so the same one always wins. What was on top, such as paint on a
board, stays on top. The same goes for the two sides of a sheet without thickness.
"""

from collections import defaultdict

import numpy as np

CLOSE = 0.0003                                    # nearer than this counts as the same plane
GAP, SMALL = 0.0004, 0.00015                      # what is put between them, and between little faces
LITTLE = 0.00015                                  # square metres
MOST = 0.002                                      # never move a face further than this
LEVEL = 0.00001                                   # further apart than this, one is on top
TOUCH = 0.0003                                    # sharing less than this is only touching


def islands(corners, many):
    """For every triangle, a number shared by all triangles connected to it."""
    label = np.arange(many)
    while True:
        low = label[corners].min(1)
        fresh = label.copy()
        for n in range(3):
            np.minimum.at(fresh, corners[:, n], low)
        fresh = fresh[fresh]
        if (fresh == label).all():
            return label[corners[:, 0]]
        label = fresh


def flats(place, corners, part, use):
    """The flat faces of every part: which triangles, where they lie, how large.
    Triangles that share an edge and look the same way are one face."""
    cross = np.cross(place[:, 1] - place[:, 0], place[:, 2] - place[:, 0])
    double = np.linalg.norm(cross, axis=1)
    rows = np.flatnonzero(use & (double > 1e-7))
    way = cross[rows] / double[rows, None]
    ends = np.sort(corners[rows][:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2), axis=1).astype(np.int64)
    edge = ends[:, 0] * (corners.max() + 1) + ends[:, 1]
    order = np.argsort(edge, kind="stable")
    same = edge[order][1:] == edge[order][:-1]
    one, two = order[:-1][same] // 3, order[1:][same] // 3
    level = (way[one] * way[two]).sum(1) > 0.99999
    one, two = one[level], two[level]
    label = np.arange(len(rows))
    while True:
        fresh = label.copy()
        low = np.minimum(label[one], label[two])
        np.minimum.at(fresh, one, low)
        np.minimum.at(fresh, two, low)
        fresh = fresh[fresh]
        if (fresh == label).all():
            break
        label = fresh
    _, first, back = np.unique(label, return_index=True, return_inverse=True)
    back = back.reshape(-1)
    size = np.bincount(back, double[rows] / 2)
    # for a little face far from the middle of the room, one corner is not exact enough
    whole = np.stack([np.bincount(back, cross[rows, k]) for k in range(3)], 1)
    whole /= np.maximum(np.linalg.norm(whole, axis=1), 1e-12)[:, None]
    middle = np.stack([np.bincount(back, place[rows].mean(1)[:, k] * double[rows]) for k in range(3)], 1)
    middle /= np.bincount(back, double[rows])[:, None]
    return rows, back, whole, middle, size


def trims(corners, rows, back, way, size):
    """Faces such as the rounded strip along an edge, that lean against a larger face.
    They share its points, so they go along with it by themselves."""
    points, faces = corners[rows].reshape(-1), np.repeat(back, 3)
    order = np.argsort(size[faces], kind="stable")
    largest = np.zeros(corners.max() + 1, np.int64)
    largest[points[order]] = faces[order]         # the last one written is the largest
    main = largest[points]
    leans = (main != faces) & (np.abs((way[main] * way[faces]).sum(1)) > 0.1)
    return np.bincount(faces, leans, minlength=len(size)) > 0


def clashes(place, corners, part, use):
    """Pairs of flat faces of different parts in one plane, looking the same way, overlapping:
    (one, other, how far the other lies above the one)."""
    rows, back, way, middle, size = flats(place, corners, part, use)
    big = np.flatnonzero((size > 5e-7) & ~trims(corners, rows, back, way, size))
    owner = np.empty(len(size), np.int64)
    owner[back] = part[rows]
    order = np.argsort(back, kind="stable")
    starts = np.searchsorted(back[order], np.arange(len(size) + 1))
    pairs = {}
    for shift in (0, 0.5):                        # twice, for those on the border between two groups
        look = defaultdict(list)
        for n, key in zip(big, np.round(way[big] * 100 + shift).astype(int)):
            look[tuple(key)].append(n)
        for group in look.values():
            if len(group) < 2:
                continue
            group = np.array(group)
            n = way[group[np.argmax(size[group])]]
            group = group[np.argsort(middle[group] @ n)]
            side = np.cross(n, (0, 0, 1) if abs(n[2]) < 0.9 else (1, 0, 0))
            side /= np.linalg.norm(side)
            flat = np.stack((side, np.cross(n, side)), 1)
            spots = [place[rows[order[starts[g]:starts[g + 1]]]].reshape(-1, 3) for g in group]
            low = np.array([(s @ flat).min(0) for s in spots])
            high = np.array([(s @ flat).max(0) for s in spots])
            d = middle[group] @ n
            # faces that lean a little (they may, by a hundredth) differ more in the middle
            wide = 0.02 * (high - low).max(1)
            last = np.searchsorted(d, d + CLOSE + MOST + np.minimum(wide, 0.01), "right")
            for i in range(len(group)):
                j = np.arange(i + 1, last[i])
                if not len(j):
                    continue
                share = np.minimum(high[i], high[j]) - np.maximum(low[i], low[j])
                for k in j[(share > TOUCH).all(1) & (owner[group[j]] != owner[group[i]])]:
                    a, b = group[i], group[k]
                    main = a if size[a] > size[b] else b
                    above = (middle[b] - middle[a]) @ way[main]
                    if abs(above) < CLOSE + MOST:
                        pairs[min(a, b), max(a, b)] = above if a < b else -above
    return [(a, b, above) for (a, b), above in pairs.items()], (rows, back, way, middle, size)


def sheets(place, corners, part, use):
    """Moves the front of a sheet away from its back, where one part has both in one place.
    Its triangles come loose from the rest: the back often has the same points."""
    if not use.any():
        return 0
    rows, back, way, middle, size = flats(place, corners, part, use)
    order = np.argsort(back, kind="stable")
    starts = np.searchsorted(back[order], np.arange(len(size) + 1))
    owner = np.empty(len(size), np.int64)
    owner[back] = part[rows]
    big = np.flatnonzero(size > 5e-7)
    big = big[np.argsort(owner[big], kind="stable")]
    moved = 0
    for faces in np.split(big, np.flatnonzero(np.diff(owner[big])) + 1):
        done = set()
        for n, one in enumerate(faces):
            others = faces[n + 1:]
            across = np.abs((middle[others] - middle[one]) @ way[one])
            for other in others[(way[others] @ way[one] < -0.9999) & (across < SMALL)]:
                spots = [place[rows[order[starts[f]:starts[f + 1]]]].reshape(-1, 3) for f in (one, other)]
                side = np.cross(way[one], (0, 0, 1) if abs(way[one][2]) < 0.9 else (1, 0, 0))
                flat = np.stack((side / np.linalg.norm(side), np.cross(way[one], side / np.linalg.norm(side))), 1)
                a, b = (s @ flat for s in spots)
                if (np.minimum(a.max(0), b.max(0)) - np.maximum(a.min(0), b.min(0)) < TOUCH).any():
                    continue
                front = min((one, other), key=lambda f: size[f])
                if front not in done:
                    done.add(front)
                    place[rows[order[starts[front]:starts[front + 1]]]] += way[front] * (SMALL if size[front] < LITTLE else GAP)
                    moved += 1
    return moved


def apart(place, corners, part, use, first):
    """Moves faces until none share a plane. place: triangles x 3 x 3, changed in place.
    corners: the point of every triangle corner. first: triangles that must stay (walls)."""
    pairs, (rows, back, way, _, size) = clashes(place, corners, part, use)
    stays = np.bincount(back, first[rows], minlength=len(size)) > 0
    rules = []                                    # (lower, upper, how much is missing between them, share the lower one moves)
    for a, b, above in pairs:
        if abs(above) <= LEVEL:                   # level: walls and floors go below, else the larger, so nothing small is buried
            up = (not stays[b], -size[b], b) > (not stays[a], -size[a], a)
        else:
            up = above > 0
        low, high, apart_ = (a, b, above) if up else (b, a, -above)
        gap = SMALL if min(size[a], size[b]) < LITTLE else GAP
        share = 0.0 if stays[low] > stays[high] else 1.0 if stays[high] > stays[low] else min(max(size[high] / (size[low] + size[high]), 0.05), 0.95)
        rules.append((low, high, gap - apart_, share))
    # All of them together, so that a whole stack of faces finds room: push apart what is too close, again and again.
    moved = defaultdict(float)
    for _ in range(400):
        worst = 0.0
        for low, high, missing, share in rules:
            short = missing - moved[high] + moved[low]
            if short > 1e-6:
                worst = max(worst, short)
                moved[low] = max(moved[low] - short * share, -MOST)
                moved[high] = min(moved[high] + short * (1.0 - share), MOST)
        if worst < 5e-6:
            break
    move = np.zeros((corners.max() + 1, 3))
    order = np.argsort(back, kind="stable")
    starts = np.searchsorted(back[order], np.arange(len(size) + 1))
    for face, by in moved.items():
        if abs(by) > 1e-7:
            move[np.unique(corners[rows[order[starts[face]:starts[face + 1]]]])] += way[face] * by
    place += move[corners]
    return sheets(place, corners, part, use & ~first) + sum(abs(by) > 1e-7 for by in moved.values())
