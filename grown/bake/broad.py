"""Leaves for the plants made from didelta_spinosa. Run it after plants.py, without the scanned models:

    python grown/bake/broad.py

That scan has one picture for bark, leaves and petals, and all its leaves are bent. So plants.py took the leaves for wood, which has no
cut edges and shows the black around them, and it took flat strips of bark for leaves. Here both go. New leaves of the size of real
ones grow from the wood, thickest where the scan had its own, and new flowers where it had flowers.
In that picture the box around a leaf also has bits of bark and of other leaves, so each leaf gets a place of its own in a new one.
"""

import json

import numpy as np

import plants
from plants import LEAF, SPAN, TO

GAP, EDGE = 14, 3                                               # dots between two leaves, and dots of its own around each
BARK = 1024                                                     # dots of the picture that has everything
PLANTS = {"Bush 1": (1500, 0.058), "Bush 5": (3400, 0.058)}      # how many leaves, and how long one is, m
TINT = {"Bush 1": (0.56, 0.66, 0.54), "Bush 5": (0.62, 0.72, 0.56)}  # the new leaves get more light than the bent ones did
PETAL = 0.026                                                   # m, how long a petal is


def parts(solid):
    """The islands of a picture: a number for each dot."""
    which, count = np.zeros(solid.shape, "i4"), 0
    for y, x in np.argwhere(solid):
        if which[y, x]:
            continue
        count += 1
        which[y, x], todo = count, [(y, x)]
        while todo:
            r, c = todo.pop()
            for i, j in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= i < len(solid) and 0 <= j < len(solid) and solid[i, j] and not which[i, j]:
                    which[i, j] = count
                    todo.append((i, j))
    return which, count


def picture():
    """The islands of the picture: a number for each dot, and of each its box, its mean colour and how much of the box it covers."""
    from PIL import Image
    solid = np.asarray(Image.open(TO / "didelta_spinosa_leaves_alpha.jpg").convert("L")) > 127
    colour = np.asarray(Image.open(TO / "didelta_spinosa_leaves_diff.jpg").convert("RGB")).astype("f4")
    which, count = parts(solid)
    found = {}
    for n in range(1, count + 1):
        y, x = np.nonzero(which == n)
        if 1500 < len(x) < 40000:
            found[n] = (np.array([x.min(), y.min(), x.max() + 1, y.max() + 1]), colour[y, x].mean(0), len(x) / (np.ptp(x) + 1) / (np.ptp(y) + 1))
    return which, found


def apart(which, islands):
    """A new picture in which nothing is near a leaf or a petal. Of each the box it was in and the one it is in now."""
    from PIL import Image
    size = len(which)
    names = {kind: TO / f"didelta_spinosa_leaves_{kind}.jpg" for kind in ("alpha", "diff", "nor")}
    old = {kind: np.asarray(Image.open(file).convert("RGB")).astype("f4") for kind, file in names.items()}
    new = {kind: np.zeros((size, size, 3), "f4") for kind in names}
    new["nor"][:] = 128, 128, 255
    own, boxes = np.zeros((size, size), bool), {}
    x, y, row = GAP, GAP, 0
    for n in sorted(islands, key=lambda n: islands[n][0][1] - islands[n][0][3]):
        x0, y0, x1, y1 = (int(v) for v in islands[n][0])
        x0, y0, x1, y1 = max(x0 - EDGE, 0), max(y0 - EDGE, 0), min(x1 + EDGE, size), min(y1 + EDGE, size)
        wide, high = x1 - x0, y1 - y0
        if x + wide + GAP > size:
            x, y, row = GAP, y + row + GAP, 0
        assert y + high + GAP <= size, "the leaves do not fit"
        mine = which[y0:y1, x0:x1] == n
        # Its edge is soft: a dot beside it counts as well.
        more = mine.copy()
        for way, axis in ((1, 0), (-1, 0), (1, 1), (-1, 1)):
            more |= np.roll(mine, way, axis)
        more &= (which[y0:y1, x0:x1] == n) | (which[y0:y1, x0:x1] == 0)
        for kind in names:
            new[kind][y:y + high, x:x + wide][more] = old[kind][y0:y1, x0:x1][more]
        own[y:y + high, x:x + wide] |= mine
        boxes[n] = (np.array([x0, y0, x1, y1]), np.array([x, y, x + wide, y + high]))
        x, row = x + wide + GAP, max(row, high)
    # Around each its own colours go on, so that no other colour shines through at its edge or from afar.
    full, colour = own.copy(), np.where(own[:, :, None], new["diff"], 0)
    for _ in range(GAP):
        total, count = np.zeros_like(colour), np.zeros(own.shape)
        for way, axis in ((1, 0), (-1, 0), (1, 1), (-1, 1)):
            there = np.roll(full, way, axis)
            total += np.roll(colour, way, axis) * there[:, :, None]
            count += there
        fresh = ~full & (count > 0)
        colour[fresh] = total[fresh] / count[fresh][:, None]
        full |= fresh
    colour[~full] = colour[own].mean(0)
    new["diff"] = colour
    for kind, file in names.items():
        Image.fromarray(new[kind].clip(0, 255).round().astype("u1")).save(file, quality=93, subsampling=0)
    return boxes


def units(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def grown(name, which, islands, boxes, about):
    many, long = PLANTS[name]
    dice = np.random.default_rng(sum(map(ord, name)))
    data = np.fromfile(TO / f"{name}.bin", "u1")
    part = about["wood"][0]
    counts = part["corners"], part["far"]
    rows = data[:sum(counts) * 32].view("<f4").reshape(-1, 8)
    wood = [rows[:counts[0]].reshape(-1, 3, 8), rows[counts[0]:].reshape(-1, 3, 8)]
    old = data[sum(counts) * 32:].view(LEAF)

    # Leaves among the wood: a loose piece that lies on a leaf, or on the black around one, in the picture of the bark.
    from PIL import Image
    bark = np.asarray(Image.open(TO / "didelta_spinosa_diff.jpg").convert("RGB")).astype("f4")
    black = bark.max(2) < 24
    cut, count = parts(~black)
    small = np.bincount(cut.ravel(), minlength=count + 1) < 40000
    leafy = black | small[cut]                      # leaves and petals are islands in the black, and the bark is all the rest
    kept, lost = [], None
    for tri in wood:
        weight = dice.dirichlet((1, 1, 1), (len(tri), 40))
        uv = np.einsum("tsk,tkc->tsc", weight, tri[:, :, 3:5].astype("f8"))
        x, y = (np.clip((q * BARK).astype(int), 0, BARK - 1) for q in (uv[:, :, 0], 1 - uv[:, :, 1]))
        gone = leafy[y, x].mean(1) > 0.25
        if lost is None:
            lost = tri[gone][:, :, :3].mean(1)
        kept.append(tri[~gone])
    print(f"{name}: {len(wood[0])} triangles of wood, now {len(kept[0])}, from afar {len(wood[1])}, now {len(kept[1])}")

    # Of the old cards only the petals.
    low, high = old["low"] / 65535, old["high"] / 65535
    box = np.stack([low[:, 0], 1 - high[:, 1], high[:, 0], 1 - low[:, 1]], 1) * len(which)
    petals = []
    for k, (x0, y0, x1, y1) in enumerate(box.round().astype(int)):
        inside = which[max(y0, 0):y1, max(x0, 0):x1].ravel()
        inside = inside[inside > 0]
        if len(inside):
            n = np.bincount(inside).argmax()
            if n in islands and islands[n][1][0] > islands[n][1][1] * 0.95 and (inside == n).mean() > 0.9 and (inside == n).sum() > 0.6 * (which == n).sum():
                petals.append(k)
    petals = np.array(petals, int)
    at = np.array(about["from"]) + old["at"][petals] / 65535 * about["span"]
    flowers = []
    while len(at):                                  # petals near each other are one flower
        near = np.linalg.norm(at - at[0], axis=1) < 0.12
        flowers.append(at[near].mean(0))
        at = at[~near]

    # New leaves, each with its foot on the wood.
    tri = kept[0][:, :, :3].astype("f8")
    size = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1)
    middle = tri.mean(1)
    near = np.linalg.norm(middle[:, None] - lost[None], axis=2).min(1)
    root = np.array([0, 0, 0.0])
    top = middle[:, 2].max()
    out_ = np.linalg.norm(middle - root, axis=1)
    chance = size ** 0.6 * (np.exp(-near / 0.05) + 0.12) * np.clip((middle[:, 2] / top - 0.22) / 0.2, 0, 1) * np.clip(out_ / out_.max() - 0.2, 0, 1)
    pick = dice.choice(len(tri), many, p=chance / chance.sum())
    weight = dice.dirichlet((1, 1, 1), many)
    foot = np.einsum("nk,nkc->nc", weight, tri[pick])
    face = units(kept[0][pick][:, :, 5:8].mean(1).astype("f8"))
    outward = units(foot - root - [0, 0, top * 0.35])
    way = units(face * 0.8 + outward * 0.7 + [0, 0, 0.25] + dice.normal(0, 0.3, (many, 3)))
    side = np.cross(way, np.array([0, 0, 1.0]) + dice.normal(0, 0.35, (many, 3)))
    side = units(side)

    kinds = [{n: v for n, v in islands.items() if v[1][1] > v[1][0] * 1.05 and len(v[0]) and (v[0][2] - v[0][0]) > 90 and (v[0][3] - v[0][1]) > 90 and 0.4 < v[2] < 0.9},
             {n: v for n, v in islands.items() if v[1][0] > v[1][1] * 0.95}]
    rows = []
    each = [(k, foot[n], way[n], side[n], long) for n, k in enumerate(dice.choice(list(kinds[0]), many))]
    points = middle[middle[:, 2] > 0.35 * top]
    for m in flowers:                               # on the end of the twig that is nearest to it
        near = points[np.linalg.norm(points - m, axis=1).argsort()[:12]]
        top_ = near[(near @ units(m - [0, 0, 0.2 * top])).argmax()]
        for own in ([0, 0, 0], [0.026, 0.012, -0.006], [-0.014, 0.026, -0.004]):
            up = units(units(top_ - [0, 0, 0.2 * top]) + [0, 0, 0.9] + dice.normal(0, 0.2, 3))
            x_ = units(np.cross(up, [1, 0, 0.1]))
            y_ = np.cross(up, x_)
            for n in range(26):
                turn, lift = n * 2.39996, 0.15 + 0.75 * n / 26
                out = units(x_ * np.cos(turn) + y_ * np.sin(turn) + up * lift)
                each.append((dice.choice(list(kinds[1])), top_ + np.array(own) * 0.6 + up * 0.006, out, units(np.cross(out, up)), PETAL * (1 - 0.4 * n / 26)))
    for k, foot_, way_, side_, long_ in each:
        (x0, y0, x1, y1), (nx0, ny0, nx1, ny1) = boxes[k]
        y, x = np.nonzero(which[y0:y1, x0:x1] == k)
        dots = np.stack([x - (x1 - x0) / 2, (y1 - y0) / 2 - y], 1)          # v goes up
        _, turn = np.linalg.eigh(np.cov(dots.T))
        axis = turn[:, 1]
        t = dots @ axis
        # The stalk is the end that is thinner.
        ends = [(np.abs(t - e) < 0.12 * np.ptp(t)).sum() for e in (t.min(), t.max())]
        if ends[0] > ends[1]:
            axis, t = -axis, -t
        scale = long_ * dice.uniform(0.7, 1.2) / np.ptp(t)
        across = np.array([axis[1], -axis[0]])
        u = side_ * across[0] + way_ * axis[0]                         # where u and v of the picture go in the world
        v = side_ * across[1] + way_ * axis[1]
        stalk = dots[t < t.min() + 0.04 * np.ptp(t)].mean(0)
        size = len(which)
        rows.append((foot_ - (u * stalk[0] + v * stalk[1]) * scale, u * scale * (x1 - x0) / 2, v * scale * (y1 - y0) / 2, (nx0 / size, 1 - ny1 / size), (nx1 / size, 1 - ny0 / size)))
    rows = [np.array(r) for r in zip(*rows)]
    leaf, base, span = plants.pack(rows, top, 2 * np.abs(middle[:, :2]).max(), dice, len(rows[0]))
    (TO / f"{name}.bin").write_bytes(b"".join(k.astype("<f4").tobytes() for k in kept) + leaf.tobytes())
    part["corners"], part["far"] = (len(k) * 3 for k in kept)
    about.update({"leaves": len(leaf), "from": base.tolist(), "span": float(span), "tint": TINT[name]})
    print(f"  now {len(leaf)} cards with {len(kinds[0])} kinds of leaf and {len(flowers)} places with flowers")


def main():
    index = json.loads((TO / "plants.json").read_text())
    if any(index[name].get("broad") for name in PLANTS):
        raise SystemExit("It has been done. Run plants.py first.")
    which, islands = picture()
    boxes = apart(which, islands)
    for name in PLANTS:
        grown(name, which, islands, boxes, index[name])
        index[name]["broad"] = True
    (TO / "plants.json").write_text(json.dumps(index, indent=1))


if __name__ == "__main__":
    main()
