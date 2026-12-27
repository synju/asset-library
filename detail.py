"""How a room is cut up for drawing: which pieces there are, where, and what can be seen from where.

A viewer only draws the pieces in its picture, and of the other rooms only what shows through the holes in their walls.
From further away a simpler copy of a piece does, see fast/coarse.c.

  pieces  every thing, and large ones (walls, ground) in parts: in which zone, its box
  rows    for each piece and material, for each copy: from which triangle, how many
  zones   the rooms in the order of room.areas, then all that is outside. -1: in a wall, seen from both sides
  ways    the holes: from which zone, to which, the way through, lowest and highest corner
"""

import ctypes

import numpy as np

import layouts

COPIES = 0.004, 0.012, 0.03                       # points this near each other become one, metres
PART = 2.5                                        # large things are cut up in parts this wide
THROUGH = 0.3                                     # how far a hole goes into and out of its wall at most
EDGE = 0.07                                       # what is on a wall belongs to its room
WALL = 0.2                                        # and this near two rooms it is in the wall between them


def zones_of(room, points):
    """For points, a bit for every room they are in, and one more for outside. None in the middle of a wall between rooms: a doorway shows that from both."""
    found, near = np.zeros(len(points), np.uint32), np.zeros(len(points), np.uint32)
    for n, area in enumerate(room.areas):
        for x0, y0, x1, y1 in layouts.rooms_of(area):
            for bits, more in ((found, EDGE), (near, WALL)):
                bits |= ((points > (x0 - more, y0 - more, -0.2)) & (points < (x1 + more, y1 + more, room.high + EDGE))).all(1).astype(np.uint32) << n
    between = near & (near - (near > 0)) != 0      # more than one bit
    return np.where((found == 0) & ~between, np.uint32(1 << len(room.areas)), found)


def ways_of(room):
    """Every hole in a wall and in the ceiling, with a door in it or not."""
    places, found, seen = {id(a): n for n, a in enumerate(room.areas)}, [], {}
    outside = len(room.areas)

    def add(a, b, middle, way, half):
        middle, way, half = (np.array(v, np.float64) for v in (middle, way, half))
        half = half + 0.05 + np.abs(way) * THROUGH
        found.append({"from": a, "to": b, "way": way.tolist(), "low": (middle - half).tolist(), "high": (middle + half).tolist()})
    for w in room.walls:
        for x, z, wide, high, what, which in w.holes:
            m = room.on_wall(w.number, x, z + high / 2)
            middle, way, half = (m[3], m[7], m[11]), (m[1], m[5], 0), (abs(m[0]) * wide / 2, abs(m[4]) * wide / 2, high / 2)
            if what != "Opening":
                add(places[id(w.area)], outside, middle, way, half)
            elif id(which) in seen:               # both rooms have a wall there
                add(seen[id(which)], places[id(w.area)], middle, [-n for n in way], half)
            else:
                seen[id(which)] = places[id(w.area)]
    for (x, y, z), way, (wide, deep) in room.windows:
        if len(way) > 2 and abs(way[2]) > 0.5:
            for n in range(outside):
                x0, y0, x1, y1 = room.areas[n].box
                if x0 < x < x1 and y0 < y < y1:
                    add(n, outside, (x, y, z), (0, 0, 1), (wide / 2, deep / 2, 0))
    return found


def fewer(points, triangles, kinds, pieces, petals):
    """Simpler copies of leaves, for each of COPIES: of plainer shape, then half of them and a quarter, which are larger for it.
    A leaf is some triangles in a row, from where it is attached to its end: see grow.py. petals: which kinds are never left out.
    Returns new points (which one each is like, where), and for each copy: triangles (new points count on from 0, below that
    is -1 - the number of an old one), kinds, pieces."""
    fresh = np.ones(len(triangles), bool)
    fresh[1:] = (triangles[1:, :, None] != triangles[:-1, None, :]).all((1, 2)) | (kinds[1:] != kinds[:-1])
    start = np.flatnonzero(fresh)
    first, last = triangles[start], triangles[np.append(start[1:], len(triangles)) - 1]
    along = points[:, 7]
    blunt, wide = np.abs(along[first[:, 0]] - along[first[:, 1]]) < 1e-3, np.abs(along[last[:, 1]] - along[last[:, 2]]) < 1e-3
    kind, piece, short = kinds[start], pieces[start], np.append(start[1:], len(triangles)) - start < 2
    # A pointed one is its widest place and both ends, one that begins wide a triangle, a petal two.
    one = np.where((~blunt)[:, None], first, np.column_stack((first[:, 0], first[:, 1], np.where(wide, last[:, 1], last[:, 2]))))
    two = np.where((~blunt)[:, None], np.column_stack((first[:, 2], first[:, 1], last[:, 2])), np.column_stack((first[:, 0], last[:, 1], last[:, 2])))
    # That widest place: of the corners on each side, the one furthest from the line between both ends.
    leaf_of = np.repeat(np.cumsum(fresh) - 1, 3)
    corners = triangles.ravel()

    def highest(much):
        """Of each leaf the corner with the most of it, the last of those that have as much."""
        most = np.maximum.reduceat(much, 3 * start)
        return corners[np.maximum.reduceat(np.where(much == most[leaf_of], np.arange(len(much)), -1), 3 * start)]
    ends = [highest(-along[corners]), highest(along[corners])]
    line = points[ends[1], :3] - points[ends[0], :3]
    line /= np.linalg.norm(line, axis=1, keepdims=True) + 1e-12
    off = points[corners, :3] - points[ends[0], :3][leaf_of]
    off = np.linalg.norm(off - (off * line[leaf_of]).sum(1, keepdims=True) * line[leaf_of], axis=1)
    across = points[corners, 6] % 1 - 0.5
    sides = [highest(np.where(across * way > 0.2, off, -1.0)) for way in (1, -1)]
    many = np.append(start[1:], len(triangles)) - start
    ribbed = ~blunt & (many > 4)
    one[ribbed] = np.column_stack((ends[0], sides[0], sides[1]))[ribbed]
    two[ribbed] = np.column_stack((sides[1], sides[0], ends[1]))[ribbed]
    both = (~blunt | wide) & ~short
    whole = petals[kind]
    dice = np.random.default_rng(5).random(len(start))
    sources, spots, made, used = [], [], [], 0
    for share, size in ((1.0, 1.0), (0.5, 1.4), (0.25, 1.95)):
        rows = np.flatnonzero(whole | (dice < share))
        large = np.where(whole[rows], 1.0, size)
        tri = np.concatenate((one[rows], two[rows][both[rows]]))
        if size == 1:
            made.append((-1 - tri, np.concatenate((kind[rows], kind[rows][both[rows]])), np.concatenate((piece[rows], piece[rows][both[rows]]))))
            continue
        base = np.concatenate((points[one[rows, 0], :3], points[one[rows, 0], :3][both[rows]]))
        large = np.concatenate((large, large[both[rows]]))
        sources.append(tri.ravel())
        spots.append((base[:, None] + (points[tri, :3] - base[:, None]) * large[:, None, None]).reshape(-1, 3))
        made.append((np.arange(used, used + 3 * len(tri)).reshape(-1, 3), np.concatenate((kind[rows], kind[rows][both[rows]])), np.concatenate((piece[rows], piece[rows][both[rows]]))))
        used += 3 * len(tri)
    return np.concatenate(sources), np.concatenate(spots).astype(np.float32), made


def cut_up(room, points, sites, triangles, kinds, whose, shell, drone, see_through, leafy, petals):
    """Sorts the triangles by material and piece, and adds the simpler copies. shell: how many of whose are not things but the building.
    drone: from which triangle on it is the drone, which stays whole and last. see_through: which materials are glass, leafy: leaves, petals: of flowers.
    Returns points, sites, triangles (all of them first, then the copies), kinds of the first ones, pieces, rows."""
    corner = points[triangles[:drone], :3]
    zone = zones_of(room, points[:, :3])[triangles[:drone]]
    zone = zone[:, 0] & zone[:, 1] & zone[:, 2]
    things, part = int(whose.max()) + 1, whose[:drone].astype(np.int64)
    low, high = np.full((things, 3), 1e9, corner.dtype), np.full((things, 3), -1e9, corner.dtype)
    for n in range(3):
        for c in range(3):
            np.minimum.at(low[:, n], part, corner[:, c, n])
            np.maximum.at(high[:, n], part, corner[:, c, n])
    large = (high - low).max(1) > 2 * PART
    large[:shell] = True
    both = np.full(things, 0xffffffff, np.uint32)
    np.bitwise_and.at(both, part, zone)
    zone = np.where(large[part], zone, both[part])
    cell = np.where(large[part][:, None], np.floor(corner.mean(1)[:, :2] / PART).astype(np.int64) + 64, 0)
    name = ((part * 128 + cell[:, 0]) * 128 + cell[:, 1]) * 4096 + zone
    leaf = leafy[kinds[:drone]]
    if leaf.any():                                # one that lies in two parts belongs to the first
        rows_ = np.flatnonzero(leaf)
        follows = np.zeros(len(rows_), bool)
        follows[1:] = (rows_[1:] == rows_[:-1] + 1) & (triangles[rows_[1:], :, None] == triangles[rows_[1:] - 1][:, None, :]).any((1, 2)) & (kinds[rows_[1:]] == kinds[rows_[1:] - 1])
        head = np.maximum.accumulate(np.where(follows, 0, np.arange(len(rows_))))
        name[rows_] = name[rows_[head]]
    _, piece = np.unique(name, return_inverse=True)
    piece = piece.ravel()
    pieces = int(piece.max()) + 1

    order = np.lexsort((kinds[:drone], piece))
    first = np.searchsorted(piece[order], np.arange(pieces + 1)).astype(np.int32)
    hard = order[~leaf[order]]                    # leaves have copies of their own
    by_piece, begin = np.ascontiguousarray(triangles[:drone][hard], np.int32), np.searchsorted(piece[hard], np.arange(pieces + 1)).astype(np.int32)
    kind_there = np.ascontiguousarray(kinds[:drone][hard], np.int32)
    where, flat, sizes = np.ascontiguousarray(points[:, :9], np.float32), len(COPIES), np.array(COPIES, np.float32)
    many, news = np.zeros((pieces, flat), np.int32), np.zeros((pieces, flat), np.int32)
    fast, at = room.fast, lambda one: ctypes.c_void_p(one.ctypes.data)
    fast.coarse.restype = ctypes.c_void_p
    made = fast.coarse(at(where), at(by_piece), at(kind_there), at(begin), pieces, at(sizes), flat, at(many), at(news))
    total, fresh = int(np.maximum(many, 0).sum()), int(news.sum())
    copy, copy_kind, source, spot = np.empty((total + 1, 3), np.int32), np.empty(total + 1, np.int32), np.empty(fresh + 1, np.int32), np.empty((fresh + 1, 3), np.float32)
    fast.coarse_take.restype = None
    fast.coarse_take(ctypes.c_void_p(made), pieces * flat, len(points), at(copy), at(copy_kind), at(source), at(spot))
    copy, copy_kind, source, spot = copy[:total], copy_kind[:total], source[:fresh], spot[:fresh]
    more = points[source].copy()
    more[:, :3] = spot
    copy_of = np.repeat(np.tile(np.arange(flat), pieces) + np.repeat(np.arange(pieces) * flat, flat), np.maximum(many, 0).ravel())

    kinds_ = int(kinds.max()) + 1
    full = np.lexsort((piece, kinds[:drone]))
    drones = drone + np.argsort(kinds[drone:], kind="stable")
    sort = np.lexsort((copy_kind, copy_of))       # copies: by piece, copy, material
    rows = np.zeros((pieces * kinds_, 1 + flat, 2), np.int32)

    def fill(level, names, start):
        there, a, n = np.unique(names, return_index=True, return_counts=True)
        rows[there, level] = np.column_stack((a + start, n))
    fill(0, kinds[full].astype(np.int64) * pieces + piece[full], 0)
    copy, copy_kind, copy_of, start = copy[sort], copy_kind[sort], copy_of[sort], len(triangles)
    for level in range(flat):
        # The rows of a copy are together for each piece and material; where there is none, the one before does.
        mine = np.flatnonzero(copy_of % flat == level)
        names = copy_kind[mine].astype(np.int64) * pieces + copy_of[mine] // flat
        there, a, n = np.unique(names, return_index=True, return_counts=True)
        rows[:, level + 1] = rows[:, level]
        rows[np.tile(many[:, level] >= 0, kinds_), level + 1] = 0
        rows[there, level + 1] = np.column_stack((mine[a] + start, n))
    if leaf.any():
        like, there_, levels = fewer(points, triangles[:drone][leaf], kinds[:drone][leaf], piece[leaf], petals)
        start, grown = len(triangles) + len(copy), [copy]
        for level, (tri, kind, its) in enumerate(levels):
            names = kind.astype(np.int64) * pieces + its
            sort = np.argsort(names, kind="stable")
            grown.append(np.where(tri < 0, -1 - tri, tri + len(points) + len(more))[sort])
            there, a, n = np.unique(names[sort], return_index=True, return_counts=True)
            rows[there, level + 1] = np.column_stack((a + start, n))
            start += len(tri)
        new = points[like].copy()
        new[:, :3] = there_
        more, source, copy = np.concatenate((more, new)), np.concatenate((source, like)), np.concatenate(grown).astype(np.int32)
    keep = np.flatnonzero(rows[:, 0, 1])
    glass = keep[see_through[keep // pieces]]
    rows[glass, 1:] = rows[glass, :1]             # stays as it is

    box = np.column_stack((np.minimum.reduceat(corner[order].min(1), first[:-1]), np.maximum.reduceat(corner[order].max(1), first[:-1]))).astype(np.float32)
    zones = np.zeros(pieces, np.uint32)
    zones[piece] = zone
    zones = np.array([int(z).bit_length() - 1 if z and not z & (z - 1) else -1 for z in zones.tolist()], np.int32)
    return (np.concatenate((points, more)), np.concatenate((sites, sites[source])), np.concatenate((triangles[:drone][full], triangles[drones], copy)),
            np.concatenate((kinds[:drone][full], kinds[drones])), (zones, box), np.column_stack((keep // pieces, keep % pieces, rows[keep].reshape(len(keep), -1))).astype(np.int32))


def on_one(points, chart, sites, triangles, whole):
    """In the simpler copies a triangle may lie across two flat surfaces, or half on one. It has to be on one of them all in all, as
    the places in shade.bin on the way from one to the other are something else: so it gets corners of its own.
    chart: which surface of panes.py each point is on, or -1. whole: how many triangles are no copies."""
    of = chart[triangles[whole:]]
    rows = np.flatnonzero((of != of[:, :1]).any(1))
    fresh = triangles[whole:][rows].ravel()
    triangles = triangles.copy()
    triangles[whole + rows] = np.arange(len(points), len(points) + len(fresh)).reshape(-1, 3)
    return np.concatenate((points, points[fresh])), np.concatenate((sites, sites[fresh])), triangles, np.concatenate((chart, np.repeat(of[rows].max(1), 3)))
