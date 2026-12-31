"""Grows the hedges from the leaves of plants that are in grown/ already. After plants.py:

    python grown/bake/hedges.py

A hedge is a row of pieces that meet end to end. They are open there, as full of leaves as everywhere else, and in the same light, so
that no joint shows. Two pieces are as long as each other but have other leaves, one is short, and the last one is only the leaves that
close an end: it stands at x = 0 and faces x.
"""

import json

import numpy as np

from plants import LEAF, SPAN, TO, pack

LONG, SHORT, CLOSED = 1.5, 0.5, 0.11    # m: a piece, a short one, and how far the leaves that close it stand out. As in plants.rs, garden.cpp and edges.cpp
SMALL, OLIVE = "Bush 3", "Tree 1"       # whose leaves
HEDGES = {                              # deep and high, leaves on a m2, how long one is, the tint
    "Hedge 0": (SMALL, 0.62, 1.29, 2900, 0.060, (0.62, 0.82, 0.62)),
    "Hedge 1": (OLIVE, 0.62, 1.30, 2600, 0.085, (0.85, 0.95, 0.75)),
    "Hedge 2": (SMALL, 0.62, 1.27, 3300, 0.052, (1.0, 1.1, 0.7)),
    "Hedge 3": (SMALL, 0.92, 1.54, 2900, 0.062, (0.62, 0.82, 0.62)),
    "Hedge 4": (OLIVE, 0.92, 1.52, 2500, 0.090, (0.85, 0.95, 0.75)),
    "Hedge 5": (SMALL, 0.92, 1.50, 3300, 0.054, (1.0, 1.1, 0.7)),
}


def shapes(plant, about):
    """Half of how wide and how long each leaf of that plant is, and its part of the picture. Not the smallest ones."""
    data = (TO / f"{plant}.bin").read_bytes()
    all_ = np.frombuffer(data[len(data) - about["leaves"] * LEAF.itemsize:], LEAF)
    half = [np.linalg.norm(all_[side] / 32767 * SPAN, axis=1) for side in "ab"]
    size = half[0] + half[1]
    good = size > np.percentile(size, 30)
    return half[0][good], half[1][good], all_["low"][good] / 65535, all_["high"][good] / 65535


def grow(leaf, wide, deep, high, thick, long, dice, end=False):
    """Its leaves: where each one is, two half sides, and its part of the picture."""
    faces = np.array([wide * deep, wide * high, wide * high, end * deep * high])
    many = round(thick * faces.sum())
    pick = dice.integers(0, len(leaf[0]), many)
    half = [leaf[k][pick] for k in (0, 1)]
    size = long / 2 / np.maximum(*half) * dice.uniform(0.75, 1.25, many)
    # Most of them near the surface, where the light is.
    deep_in = dice.exponential(0.05, many).clip(0, 0.25)
    face = dice.choice(4, many, p=faces / faces.sum())
    u, v = dice.uniform(-0.5, 0.5, (2, many))
    t = dice.uniform(0.02, 1, many)
    out = np.array([[0, 0, 1], [0, 1, 0], [0, -1, 0], [1, 0, 0]], "f8")[face]
    at = np.select([(face == 0)[:, None], (face < 3)[:, None]], [np.stack([u * wide, v * deep, np.full(many, high)], 1), np.stack([u * wide, out[:, 1] * deep / 2, t * high], 1)],
                   np.stack([np.full(many, wide / 2), v * deep, t * high], 1))
    # It is cut, but never quite straight. At both ends it is, where the next piece begins.
    much = 0 if end else 0.045 * min(1, wide) * np.cos(np.pi * at[:, 0] / wide) ** 2
    turn = dice.uniform(0, 6, 3)
    wave = much * (np.sin(at[:, 0] * 5 + face + turn[0]) * np.cos(at[:, 2] * 6 + 2 * face + turn[1]) + np.sin(at[:, 1] * 9 + turn[2]))
    at = at + out * (wave - deep_in)[:, None]
    at[:, 2] = np.maximum(at[:, 2], 0.03)
    if end:
        at[:, 0] += wide / 2
    # Leaves grow outwards and up, and turn their upper side to the light.
    to = out + dice.normal(0, 0.45, (many, 3)) + np.array([0, 0, 0.35])
    to /= np.linalg.norm(to, axis=1)[:, None]
    face = np.cross(to, dice.normal(size=(many, 3)) + 1.5 * np.cross(to, out + [0.01, 0, 0.6]))
    face /= np.linalg.norm(face, axis=1)[:, None]
    return [at, np.cross(to, face) * (half[0] * size)[:, None], to * (half[1] * size)[:, None], leaf[2][pick], leaf[3][pick]]


def moved(rows, x):
    return [rows[0] + [x, 0, 0], *rows[1:]]


def core(wide, deep, high):
    """Dark inside, and what one bumps into. Two pieces touch, so it has no gaps."""
    corners = np.array([[x * wide / 2, y * (deep / 2 - 0.13), z * (high - 0.13)] for x in (-1, 1) for y in (-1, 1) for z in (0, 1)])
    sides = np.array([[0, 1, 3], [0, 3, 2], [4, 6, 7], [4, 7, 5], [0, 4, 5], [0, 5, 1], [2, 3, 7], [2, 7, 6], [1, 5, 7], [1, 7, 3], [0, 2, 6], [0, 6, 4]])
    corner = corners[sides.ravel()]
    face = np.cross(corner[1::3] - corner[::3], corner[2::3] - corner[::3])
    face /= np.linalg.norm(face, axis=1)[:, None]
    return np.concatenate([corner, np.zeros((len(corner), 2)), np.repeat(face, 3, 0)], 1).astype("<f4")


def main():
    index = json.loads((TO / "plants.json").read_text())
    for name, (plant, deep, high, thick, long, tint) in HEDGES.items():
        leaf = shapes(plant, index[plant])
        dice = np.random.default_rng(sum(map(ord, name)))
        long_, other, short = (grow(leaf, wide, deep, high, thick, long, dice) for wide in (LONG, LONG, SHORT))
        end = grow(leaf, CLOSED, deep, high, thick, long, dice, True)
        # What takes light from it: the pieces beside it.
        both = lambda rows, step, times: [np.concatenate(r) for r in zip(*(moved(rows, k * step) for k in range(-times, times + 1) if k))]
        for more, rows, wide, around in (("", long_, LONG, both(long_, LONG, 1)), (" b", other, LONG, both(other, LONG, 1)), (" short", short, SHORT, both(short, SHORT, 3)), (" end", end, 0, moved(long_, -LONG / 2))):
            all_, base, span = pack(rows, high, 1.7, dice, len(rows[0]), around)
            wood = core(wide, deep, high) if wide else np.zeros((0, 8), "<f4")
            index[name + more] = {"wood": [{"bark": None, "corners": len(wood)}] if wide else [], "leaves": len(all_), "from": base.tolist(), "span": span,
                                  "picture": index[plant]["picture"], "tint": tint, "flower": None}
            (TO / f"{name + more}.bin").write_bytes(wood.tobytes() + all_.tobytes())
            print(f"{name + more}: {len(all_)} leaves")
    (TO / "plants.json").write_text(json.dumps(index, indent=1))


if __name__ == "__main__":
    main()
