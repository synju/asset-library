"""Leaf pictures in which each leaf has a place of its own. Run it after plants.py, hedges.py and broad.py, without the scanned models:

    python grown/bake/tidy.py

A leaf is a flat card that shows a box of the picture. In the pictures of the scans that box also has bits of other leaves, of twigs
or of plain colour, and those hung in the air beside the leaf. Here each box is moved to where nothing else is in it, and cards that
show no leaf at all go.
"""

import json

import numpy as np
from PIL import Image

from plants import LEAF, TO

SIZE, GAP, GRID = 1024, 12, 6
# Of each picture: how far apart the bits of one leaf may be, and half the width of what is too thin for a leaf, both in dots.
PICTURES = {"searsia_lucida_leaves": (2, 0), "tree_small_02_leaves": (2, 20), "jacaranda_tree_leaves": (9, 0), "fir_sapling_medium_leaves": (7, 0), "island_leaves": (4, 0), "searsia_burchellii_leaves": (4, 0)}


def spread(mask, r):
    """Larger by r dots all round, or smaller when r is below 0."""
    if r < 0:
        return ~spread(~mask, -r)
    out = mask.copy()
    for step in range(r):
        one = out.copy()
        one[1:] |= out[:-1]
        one[:-1] |= out[1:]
        one[:, 1:] |= out[:, :-1]
        one[:, :-1] |= out[:, 1:]
        if step % 2:                                # so that it grows round and not to a diamond
            one[1:, 1:] |= out[:-1, :-1]
            one[:-1, :-1] |= out[1:, 1:]
            one[1:, :-1] |= out[:-1, 1:]
            one[:-1, 1:] |= out[1:, :-1]
        out = one
    return out


def largest(mask):
    """The largest island of it."""
    left, best = mask.copy(), np.zeros_like(mask)
    while left.sum() > best.sum():
        y, x = np.argwhere(left)[0]
        todo, own = [(y, x)], np.zeros_like(mask)
        left[y, x], own[y, x] = False, True
        while todo:
            r, c = todo.pop()
            for i, j in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= i < mask.shape[0] and 0 <= j < mask.shape[1] and left[i, j]:
                    left[i, j], own[i, j] = False, True
                    todo.append((i, j))
        if own.sum() > best.sum():
            best = own
    return best


def leaf_of(solid, colour, near, thin):
    """What of a box is its leaf. None: nothing is."""
    if thin:
        plain = np.minimum(*(np.abs(colour - c).max(2) for c in ((126, 138, 62), (92, 100, 45)))) < 16
        if not solid.any() or (plain & solid).sum() > 0.35 * solid.sum():
            return None                             # plain olive, not a leaf
        thick = spread(spread(np.pad(solid, thin), -thin), thin + 1)[thin:-thin, thin:-thin] & solid
        red, green, blue = (colour[:, :, k] for k in range(3))
        stalk = solid & (red > 0.74 * green) & (green > 95) & (green > 1.3 * blue)      # lighter than what is wrong beside it
        solid = thick | stalk
    joined = spread(solid, near)
    own = largest(joined) & solid
    return own if own.sum() > 40 else None


def sized(some, scale):
    """A cut of a picture, or a mask, at another size."""
    if scale == 1:
        return some
    size = [max(round(n * scale), 2) for n in some.shape[1::-1]]
    if some.dtype == bool:
        return np.asarray(Image.fromarray((some * 255).astype("u1")).resize(size, Image.LANCZOS)) > 127
    return np.asarray(Image.fromarray(some.clip(0, 255).astype("u1")).resize(size, Image.LANCZOS)).astype("f4")


def places_of(found, gone):
    """The largest first, each where its box has nothing of another and it is in no other box. None: there is no room."""
    full, taken, places = np.zeros((SIZE, SIZE), bool), np.zeros((SIZE, SIZE), bool), {}
    for k in sorted((k for k in range(len(found)) if k not in gone), key=lambda k: -found[k][1].size):
        own = found[k][1]
        high, wide = own.shape
        wider = spread(np.pad(own, GAP), GAP)
        some = np.argwhere(own)[::23]
        spot = None
        for y in range(GAP, SIZE - high - GAP + 1, GRID):
            for x in range(GAP, SIZE - wide - GAP + 1, GRID):
                if full[y + high // 2, x + wide // 2] or taken[y + some[:, 0], x + some[:, 1]].any() or full[y:y + high, x:x + wide].any():
                    continue
                if not (taken[y - GAP:y + high + GAP, x - GAP:x + wide + GAP] & wider).any():
                    spot = y, x
                    break
            if spot:
                break
        if not spot:
            return None
        y, x = places[k] = spot
        full[y - GAP:y + high + GAP, x - GAP:x + wide + GAP] |= wider
        taken[y:y + high, x:x + wide] = True
    return places


def tidy(name, near, thin, index):
    users = [n for n, one in index.items() if one["picture"] == name]
    leaves = {n: np.fromfile(TO / f"{n}.bin", "u1") for n in users}
    cards = {n: leaves[n][-32 * index[n]["leaves"]:].view(LEAF).copy() for n in users}
    keys = {n: np.concatenate([c["low"], c["high"]], 1) for n, c in cards.items()}
    # Two plants can show the same leaf with boxes that are not quite the same.
    def alike(a, b):
        both = np.prod(np.maximum(np.minimum(a[2:], b[2:]) - np.maximum(a[:2], b[:2]), 0).astype(float))
        return both > 0.8 * max(np.prod((a[2:] - a[:2]).astype(float)), np.prod((b[2:] - b[:2]).astype(float)))
    each, boxes = np.unique(np.concatenate(list(keys.values())), axis=0).astype(int), []
    for one in each:
        same = next((b for b in boxes if alike(b[0], one)), None)
        boxes.append([one]) if same is None else same.append(one)
    of = np.concatenate([[k] * len(b) for k, b in enumerate(boxes)])
    each = np.concatenate(boxes)
    boxes = np.array([[*np.min(b, 0)[:2], *np.max(b, 0)[2:]] for b in boxes])
    old = {kind: np.asarray(Image.open(TO / f"{name}_{kind}.jpg").convert("RGB")).astype("f4") for kind in ("alpha", "diff", "nor")}
    found, gone = [], []
    for low_x, low_y, high_x, high_y in boxes / 65535 * SIZE:
        x0, y0, x1, y1 = int(low_x), int(SIZE - high_y), int(np.ceil(high_x)), int(np.ceil(SIZE - low_y))
        cut = np.s_[y0:y1, x0:x1]
        own = leaf_of(old["alpha"][cut][:, :, 0] > 127, old["diff"][cut], near, thin)
        if own is None:
            gone.append(len(found))
        found.append((cut, own))
    for scale in (1, 0.96, 0.92, 0.88, 0.84, 0.8):
        less = [(cut, None if own is None else sized(own, scale)) for cut, own in found]
        places = places_of(less, gone)
        if places:
            break
    else:
        return print(f"{name}: no room for all its leaves, left as it is")
    starts, found = [(cut[1].start, cut[0].start) for cut, _ in found], less
    new = {kind: np.zeros((SIZE, SIZE, 3), "f4") for kind in old}
    new["nor"][:] = 128, 128, 255
    solid = np.zeros((SIZE, SIZE), bool)
    for k, (y, x) in places.items():
        cut, own = found[k]
        there = np.s_[y:y + own.shape[0], x:x + own.shape[1]]
        soft = spread(own, 1) & ((sized(old["alpha"][cut], scale)[:, :, 0] <= 127) | own)
        for kind in old:
            new[kind][there][soft] = sized(old[kind][cut], scale)[soft]
        solid[there] |= own
    # Around each its own colours go on, so that no other colour shines through at its edge or from afar.
    colour, done = np.where(solid[:, :, None], new["diff"], 0), solid.copy()
    for _ in range(GAP):
        total, count = np.zeros_like(colour), np.zeros(done.shape)
        for way, axis in ((1, 0), (-1, 0), (1, 1), (-1, 1)):
            next_ = np.roll(done, way, axis)
            total += np.roll(colour, way, axis) * next_[:, :, None]
            count += next_
        fresh = ~done & (count > 0)
        colour[fresh] = total[fresh] / count[fresh][:, None]
        done |= fresh
    colour[~done] = colour[solid].mean(0)
    new["diff"] = colour
    for kind in old:
        Image.fromarray(new[kind].clip(0, 255).round().astype("u1")).save(TO / f"{name}_{kind}.jpg", quality=93, subsampling=0)

    lost = 0
    for n in users:
        which = of[(keys[n][:, None] == each[None]).all(2).argmax(1)]
        c = cards[n]
        for k, (y, x) in places.items():
            mine = which == k
            # The box of old was not in whole dots, so it keeps its part of one.
            for side in ("low", "high"):
                u, v = (c[side][mine] / 65535 * SIZE).T
                c[side][mine] = np.round(np.stack([x + (u - starts[k][0]) * scale, SIZE - y - (SIZE - v - starts[k][1]) * scale], 1) / SIZE * 65535).clip(0, 65535)
        keep = ~np.isin(which, gone)
        lost += (~keep).sum()
        for side in ("a", "b"):                     # the others make up for those that are gone
            c[side] = np.round(c[side] / np.sqrt(keep.mean())).clip(-32767, 32767)
        (TO / f"{n}.bin").write_bytes(leaves[n][:-32 * len(c)].tobytes() + c[keep].tobytes())
        index[n]["leaves"] = int(keep.sum())
    print(f"{name}: {len(places)} leaves apart, at {scale} of their size, {len(gone)} boxes without a leaf, {lost} cards gone, in {len(users)} plants")


def main():
    index = json.loads((TO / "plants.json").read_text())
    for name, how in PICTURES.items():
        tidy(name, *how, index)
        (TO / "plants.json").write_text(json.dumps(index, indent=1))


if __name__ == "__main__":
    main()
