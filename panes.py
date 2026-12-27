"""Where the light of windows falls on flat things, as a fine picture: the shadows of chairs, bottles and boxes in it.

The light of a place is kept for spots some centimetres apart (glow.py): too far apart for the shadow of a chair's leg. So
what comes straight in at the windows is kept apart from it: how much there would be if nothing stood in the way, for
those spots, and how much of that is left, in shade.bin: one byte for every dot of every flat surface indoors.

    charts = Charts(...)     before the light is worked out: which triangles lie on a flat surface, and where that is in the picture
    charts.spots(points)     the place of each point in the picture, 0 to 1; 0, 0 for those that are on none
"""

import numpy as np

WIDE = 4096                                       # dots in a row
LEAST = 0.012                                     # square metres: smaller surfaces are left as they are
FLOOR, UP, SIDE, WALL, CEILING = 0.0125, 0.007, 0.012, 0.022, 0.05       # metres: the side of a dot on each kind of surface


class Charts:
    """points: place, way first. site_of: whose light each has. whose: which thing each triangle is of, 0 the building.
    turns: how each thing is turned. fit: which triangles may be on one at all."""

    def __init__(self, points, triangles, site_of, whose, turns, fit):
        rows = np.flatnonzero(fit)
        ends = points[triangles[rows], :3].astype(np.float64)
        way = np.cross(ends[:, 1] - ends[:, 0], ends[:, 2] - ends[:, 0])
        size = np.linalg.norm(way, axis=1)
        way /= np.maximum(size, 1e-15)[:, None]
        ways = points[triangles[rows], 3:6]
        way *= np.where((way * ways.sum(1)).sum(1) < 0, -1, 1)[:, None]
        good = (size > 1e-10) & (np.einsum("tcn,tn->tc", ways, way).min(1) > 0.7)
        rows, ends, way, size = rows[good], ends[good], way[good], size[good] / 2
        off = np.einsum("tcn,tn->tc", ends, way).mean(1)
        name = np.column_stack((whose[rows], np.round(way * 50), np.round(off * 500))).astype(np.int64)
        _, name = np.unique(name, axis=0, return_inverse=True)
        name = name.ravel()
        area = np.bincount(name, size)
        self.box, self.of = [], np.full(len(points), -1, np.int32)           # box: corner, both sides, way (3 each); first column, first row, columns, rows
        chart_of = np.full(len(area), -1)
        order = np.argsort(name, kind="stable")
        first = np.append(np.searchsorted(name[order], np.arange(len(area))), len(order))
        for n in np.flatnonzero(area > LEAST):
            mine = order[first[n]:first[n + 1]]
            normal = (way[mine] * size[mine, None]).sum(0)
            normal /= np.linalg.norm(normal)
            turn = turns[whose[rows[mine[0]]]]
            axes = turn / np.linalg.norm(turn, axis=0)
            a = axes[:, np.abs(normal @ axes).argmin()]
            a = a - normal * (a @ normal)
            a /= np.linalg.norm(a)
            b = np.cross(normal, a)
            spots = ends[mine].reshape(-1, 3)
            u, v, w = spots @ a, spots @ b, float((spots @ normal).mean())
            wide, high = np.ptp(u), np.ptp(v)
            if min(wide, high) < 0.02 or wide * high > 12 * area[n] and whose[rows[mine[0]]]:
                continue
            up = normal[2]
            if whose[rows[mine[0]]]:
                dot = UP if up > 0.7 else SIDE
            else:
                dot = FLOOR if up > 0.7 else CEILING if up < -0.7 else WALL
            columns, lines = (int(np.clip(np.ceil(side / dot) + 1, 4, WIDE - 2)) for side in (wide, high))
            chart_of[n] = len(self.box)
            self.box.append((*(a * u.min() + b * v.min() + normal * w), *(a * wide), *(b * high), *normal, 0, 0, columns, lines))
        self.box = np.array(self.box, np.float64).reshape(-1, 16)
        # Next to one another in rows, the highest first.
        x, y, tall = 1, 1, 0
        for k in np.argsort(-self.box[:, 15], kind="stable"):
            columns, lines = self.box[k, 14:16]
            if x + columns > WIDE:
                x, y, tall = 1, y + tall, 0
            self.box[k, 12:14] = x, y
            x, tall = x + columns, max(tall, lines)
        self.high = int(y + tall)
        on = chart_of[name]
        self.rows, self.on = rows[on >= 0], on[on >= 0]

    def apart(self, triangles, site_of):
        """Gives each surface points and spots of light of its own, where it shares them with something round.
        Returns which old points and which old spots there are again, at the end; triangles are changed."""
        corners, charts = triangles[self.rows].ravel(), np.repeat(self.on, 3)
        free = np.ones(len(triangles), bool)
        free[self.rows] = False
        taken = np.zeros(len(site_of), bool)
        taken[triangles[free].ravel()] = True
        again, sites = [], []

        def split(old, chart, taken, many):
            """For every pair the number it gets: its own if it is the only one, else a new one."""
            pair, back = np.unique(old.astype(np.int64) * (len(self.box) + 1) + chart, return_inverse=True)
            who = pair // (len(self.box) + 1)
            keeps = ~taken[who] & np.append(True, who[1:] != who[:-1])
            number = np.where(keeps, who, 0)
            number[~keeps] = many + np.arange((~keeps).sum())
            return number[back.ravel()], who[~keeps], pair % (len(self.box) + 1), number
        new, again, chart, number = split(corners, charts, taken, len(site_of))
        triangles[self.rows] = new.reshape(-1, 3)
        site_of = np.concatenate((site_of, site_of[again]))
        self.of = np.full(len(site_of), -1, np.int32)
        self.of[number] = chart
        points = np.flatnonzero(self.of >= 0)
        others = np.zeros(int(site_of.max()) + 1, bool)
        others[site_of[self.of < 0]] = True
        moved, sites, _, _ = split(site_of[points], self.of[points], others, len(others))
        site_of[points] = moved
        return again, sites, site_of

    def places(self, spots, chart):
        """Where they are in the picture, 0 to 1. Always on the surface itself."""
        box, out = self.box[chart], np.zeros((len(spots), 2), np.float32)
        off = spots - box[:, :3]
        for n, (side, many) in enumerate(((box[:, 3:6], box[:, 14]), (box[:, 6:9], box[:, 15]))):
            along = np.clip((off * side).sum(1) / (side * side).sum(1), 0, 1)
            out[:, n] = (box[:, 12 + n] + 0.5 + along * (many - 1)) / (WIDE, self.high)[n]
        return out

    def spots(self, points, chart):
        out, on = np.zeros((len(points), 2), np.float32), np.flatnonzero(chart >= 0)
        out[on] = self.places(points[on, :3].astype(np.float64), chart[on])
        return out
