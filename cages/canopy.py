"""The bakkie of double_cab.py with a canopy over its bed."""

import numpy as np

from cages import double_cab
from car_shapes import WHITE
from shapes import area, both

# the canopy from the rail up to the edge of its roof: (half as wide, height, front, back)
SIDE = ((0.874, 1.247, 3.622, 5.236), (0.874, 1.262, 3.618, 5.232), (0.846, 1.36, 3.572, 5.178), (0.72, 1.66, 3.443, 5.013), (0.674, 1.765, 3.402, 4.955))
ROOF = ((0.595, 1.822, 3.392, 4.93), (0.41, 1.852, 3.392, 4.925), (0.21, 1.864, 3.394, 4.926), (0.0, 1.867, 3.395, 4.927))
ALONG = (0, 0.025, 0.1, 0.22, 0.36, 0.5, 0.64, 0.78, 0.9, 0.975, 1)


def add(net):
    double_cab.add(net)
    half = SIDE + ROOF
    line = [(s * y, z, a, b) for s, some in ((1, half), (-1, half[-2::-1])) for y, z, a, b in some]     # from one rail over the roof to the other
    grid = [[net.place(a + t * (b - a), y, z) for t in ALONG] for y, z, a, b in line]
    n, many = len(SIDE), len(line)
    for k in range(many - 1):
        net.patch([grid[k][::-1], grid[k + 1][::-1]], "canopy frame" if k in (0, many - 2) else "canopy")
    for end, bulge in ((0, 0.03), (-1, 0.028)):   # its front and its back
        rows_ = []
        for k in range(n - 1):
            y, z, a, b = SIDE[k]
            row = [grid[k][end]]
            for q in line[n:many - n]:
                share = q[0] / SIDE[-1][0]
                row.append(net.place((a, b)[end] + bulge * (1 - share ** 2), y * share, z))
            rows_.append(row + [grid[many - 1 - k][end]])
        rows_.append([one[end] for one in grid[n - 1:many - n + 1]])
        rows_ = rows_ if end == 0 else [one[::-1] for one in rows_]
        net.patch(rows_[:2], "canopy frame")
        if end:
            net.patch(rows_[1:], "canopy")
        else:                                     # dark behind the back window of the cab
            net.patch([row[1:-1] for row in rows_[1:n - 1]], "canopy frame")
            for some in (slice(0, 2), slice(-2, None)):
                net.patch([row[some] for row in rows_[1:n - 1]], "canopy")
            net.patch(rows_[n - 2:], "canopy")
        edge = [one[end] for one in grid]
        for a, b in zip(edge, edge[1:]):
            net.sharp[min(a, b), max(a, b)] = 1.2
    for k in (n - 1, many - n):                   # along the edges of the roof
        for a, b in zip(grid[k], grid[k][1:]):
            net.sharp[min(a, b), max(a, b)] = 0.6


PANE = (3.715, 1.352), (5.05, 1.352), (4.892, 1.69), (3.6, 1.69)
BACK = (-0.745, 1.325), (0.745, 1.325), (0.602, 1.745), (-0.602, 1.745)


def pane(p):
    return both(area(p[:, 0], p[:, 2], PANE, 0.05), 0.55 - np.abs(p[:, 1]))


def back(p):
    return both(area(p[:, 1], p[:, 2], BACK, 0.05), 4.8 - p[:, 0])


CUTS = (("canopy glass 0", lambda p: both(pane(p), p[:, 0] - 4.312)), ("canopy glass 1", lambda p: both(pane(p), 4.328 - p[:, 0])), ("canopy frame", lambda p: pane(p) - 0.022),
        ("canopy glass back", back), ("canopy door", lambda p: back(p) - 0.026))
car = {k: v for k, v in double_cab.DESIGN["car"].items() if k != "bed"}
DESIGN = dict(double_cab.DESIGN, add=add, cuts=double_cab.DESIGN["cuts"] + CUTS, clad=False, car=dict(car, colour=WHITE, canopy=(3.66, 5.23, 1.87)))
