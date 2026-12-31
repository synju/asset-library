"""What is on the ground: the feet of trees without the ground they were scanned with, and fallen leaves with the pictures of real ones.
Run it once, after tidy.py:

    python grown/bake/floor.py
"""

import json

import numpy as np

from plants import LEAF, SPAN, TO

# Of each tree: up to how high the ground goes that is flat, and how far the tree goes down, both in m.
FEET = {"Tree 0": (0.09, 0.03), "Tree 1": (0.09, 0.05), "Tree 4": (0.12, 0.17), "Tree 8": (0.09, 0.05)}
DEEP = 0.15
# How many, and how far they lie from the middle. As in the asset library.
FALLEN = ((60, 0.5), (130, 0.75), (200, 1.0), (110, 0.45))


def foot(rows, high, down):
    """Without the ground around it. Where that began, the bark goes on into the soil."""
    at = rows[:, :, :3].astype(float)
    out = np.cross(at[:, 1] - at[:, 0], at[:, 2] - at[:, 0])
    up = out[:, 2] / (np.linalg.norm(out, axis=1) + 1e-12)
    rows = rows[~((np.abs(up) > 0.6) & (at[:, :, 2].mean(1) < high))]
    ends = {}
    for t, one in enumerate(np.round(rows[:, :, :3] * 1e4).astype(int)):
        for k in range(3):
            a, b = tuple(one[k]), tuple(one[(k + 1) % 3])
            if (b, a) in ends:
                del ends[b, a]
            else:
                ends[a, b] = t, k
    more = []
    for t, k in ends.values():
        a, b = rows[t, k], rows[t, (k + 1) % 3]
        if max(a[2], b[2]) > max(2 * high, down + 0.1):
            continue
        c, d = a.copy(), b.copy()
        for low in (c, d):
            low[:2] *= 1.04
            low[2] = -DEEP
        more += [[b, a, c], [b, c, d]]
    print(f"  {len(at) - len(rows)} triangles of ground gone, {len(more)} down into the soil")
    return np.concatenate([rows, np.array(more, "f4").reshape(-1, 3, 8)])


def feet(index):
    for name, (high, down) in FEET.items():
        about, data = index[name], np.fromfile(TO / f"{name}.bin", "u1")
        if about.get("foot"):
            raise SystemExit("already done")
        print(name)
        start, out = 0, []
        for wood in about["wood"]:
            for part in ("corners", "far"):
                many = wood.get(part, 0)
                if not many:
                    continue
                rows = data[start:start + 32 * many].view("<f4").reshape(-1, 3, 8).copy()
                start += 32 * many
                if "branches" not in wood["bark"]:
                    rows = foot(rows, high, down)
                rows[:, :, 2] -= down
                wood[part] = 3 * len(rows)
                out.append(rows.tobytes())
        about["from"][2] -= down
        about["foot"] = True
        (TO / f"{name}.bin").write_bytes(b"".join(out) + data[start:].tobytes())


def unit(v):
    return v / np.linalg.norm(v, axis=1)[:, None]


def fallen(index):
    """Each the picture of a leaf of a tree, lying as it fell."""
    tree = np.fromfile(TO / "Tree 1.bin", "u1")[-32 * index["Tree 1"]["leaves"]:].view(LEAF)
    _, first = np.unique(np.concatenate([tree["low"], tree["high"]], 1), axis=0, return_index=True)
    kinds = tree[first]
    size = np.stack([np.linalg.norm(kinds[side] / 32767 * SPAN, axis=1) for side in ("a", "b")], 1)
    size /= size.max(1)[:, None]
    for v, (many, far) in enumerate(FALLEN):
        dice = np.random.default_rng(900 + v)
        turn, r = dice.uniform(0, 6.3, many), far * dice.random(many) ** 0.7
        at = np.column_stack((np.cos(turn) * r, np.sin(turn) * r, dice.uniform(0.004, 0.014, many)))
        turn = dice.uniform(0, 6.3, many)
        up = unit(np.array([0, 0, 1]) + dice.normal(0, 0.16, (many, 3)))
        along = np.column_stack((np.cos(turn), np.sin(turn), np.zeros(many)))
        along = unit(along - up * (along * up).sum(1)[:, None])
        which, half = dice.integers(0, len(kinds), many), dice.uniform(0.024, 0.04, many)
        leaf = np.zeros(many, LEAF)
        base, span = at.min(0), float((at.max(0) - at.min(0)).max())
        leaf["at"] = np.round((at - base) / span * 65535)
        for side, way, k in (("a", along, 0), ("b", np.cross(up, along), 1)):
            leaf[side] = np.round(way * (half * size[which, k])[:, None] / SPAN * 32767)
        leaf["low"], leaf["high"] = kinds["low"][which], kinds["high"][which]
        leaf["light"], leaf["own"] = 235, dice.integers(0, 256, many)
        leaf["out"][:, :3] = np.round(up * 127)
        name = f"Fallen leaves {v}"
        (TO / f"{name}.bin").write_bytes(leaf.tobytes())
        index[name] = {"wood": [], "leaves": many, "from": base.tolist(), "span": span, "picture": "island_leaves", "tint": [2.6, 1.05, 0.7], "flower": [[0.62, 0.36, 0.09], 0.38]}


def main():
    index = json.loads((TO / "plants.json").read_text())
    feet(index)
    fallen(index)
    (TO / "plants.json").write_text(json.dumps(index, indent=1))


if __name__ == "__main__":
    main()
