"""Makes the plants of the street from the scanned models of Poly Haven (CC0), from ~/.cache/asset-library/plants to grown/.

    python grown/bake/get_plants.py ~/.cache/asset-library/plants 2k tree_small_02 jacaranda_tree island_tree_01 island_tree_02 island_tree_03 \\
        fir_sapling_medium searsia_lucida searsia_burchellii didelta_spinosa
    python grown/bake/plants.py
    python grown/bake/hedges.py

Wood gets fewer triangles. Each leaf becomes one flat card with the picture of a real leaf. The cards are shuffled, so the
first part of them is the whole crown with fewer leaves. The view draws less of them when they are far, and makes them larger.
"""

import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
FROM = Path.home() / ".cache/asset-library/plants"
TO = HERE.parent
KINDS = {5121: "u1", 5123: "u2", 5125: "u4", 5126: "f4"}
WIDE = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
LEAF = np.dtype([("at", "<u2", 3), ("light", "u1"), ("own", "u1"), ("a", "<i2", 3), ("b", "<i2", 3), ("low", "<u2", 2), ("high", "<u2", 2), ("out", "i1", 4)])
assert LEAF.itemsize == 32
SPAN = 0.7                      # m of the longest half side that a card can have

# What stands for which plant of the asset library: the model, its object, how high it is and how far it may reach, m; how many triangles
# of wood, how many leaves at most, the tint of its leaves, and the colour and share of its flowers.
JACARANDA, OLIVE, PINE, FIR, ROUND, SMALL, BROAD = "jacaranda_tree", "island_tree_01", "tree_small_02", "fir_sapling_medium", "searsia_burchellii", "searsia_lucida", "didelta_spinosa"
PLANTS = {
    "Tree 0": (JACARANDA, "jacaranda_tree_LOD0", 5.7, 3.7, 26000, 40000, (1, 1, 1), None),
    "Tree 1": (OLIVE, "island_tree_01_LOD0", 4.86, 2.5, 22000, 40000, (1.15, 1.1, 0.9), None),
    "Tree 2": (PINE, "tree_small_02_LOD0", 6.16, 2.3, 14000, 30000, (1, 1, 1), None),
    "Tree 3": (ROUND, "searsia_burchellii_medium_LOD0", 2.72, 1.7, 14000, 24000, (1, 1.05, 0.9), None),
    "Tree 4": ("island_tree_03", "island_tree_03_LOD0", 2.82, 1.6, 16000, 24000, (0.85, 1, 0.8), None),
    "Tree 6": (FIR, "fir_sapling_medium_a_LOD0", 5.25, 1.8, 6000, 40000, (1, 1, 1), None),
    "Tree 7": (ROUND, "searsia_burchellii_small_LOD0", 2.72, 1.1, 8000, 9000, (1.1, 1.1, 0.9), None),
    "Tree 8": ("island_tree_02", "island_tree_02_LOD0", 4.95, 2.6, 22000, 9000, (1.8, 1.15, 0.8), None),
    "Bush 0": (SMALL, "searsia_lucida_c_LOD0", 0.83, 0.75, 5000, 5000, (1, 1, 1), None),
    "Bush 1": (BROAD, "didelta_spinosa_small_LOD0", 1.02, 0.75, 4000, 3000, (0.7, 0.8, 0.7), None),
    "Bush 2": (SMALL, "searsia_lucida_f_LOD0", 0.5, 0.45, 2500, 3000, (1.5, 1.4, 1), None),
    "Bush 3": (SMALL, "searsia_lucida_a_LOD0", 1.1, 0.8, 6000, 6000, (1.2, 1.15, 1.3), None),
    "Bush 4": (SMALL, "searsia_lucida_d_LOD0", 0.66, 0.6, 4000, 4000, (3.0, 0.55, 0.8), None),
    "Bush 5": (BROAD, "didelta_spinosa_medium_LOD0", 1.28, 1.0, 6000, 4000, (0.9, 0.95, 0.9), None),
    "Bush 6": (SMALL, "searsia_lucida_c_LOD0", 0.86, 0.7, 3500, 5000, (0.9, 1, 0.9), ((0.16, 0.2, 0.62), 0.35)),
    "Bush 7": (SMALL, "searsia_lucida_b_LOD0", 1.08, 0.75, 6000, 6000, (0.8, 0.95, 0.8), ((0.6, 0.03, 0.04), 0.22)),
    "Bush 8": (SMALL, "searsia_lucida_e_LOD0", 0.77, 0.7, 2500, 5000, (0.9, 1, 0.8), ((0.75, 0.16, 0.36), 0.55)),
}
# Grown here: a cone full of leaves of that model. How wide, deep and high, how many leaves, how long a leaf is. hedges.py grows the hedges.
GROWN = {
    "Tree 5": (PINE, (1.15, 1.15, 5.0), 26000, 0.13, (0.75, 0.9, 0.8)),
}


def model(name):
    """The pieces of each object: material, places, uv and triangles. Up is z, and v goes up."""
    about = json.loads((FROM / name / f"{name}.gltf").read_text())
    data = np.fromfile(FROM / name / about["buffers"][0]["uri"], "u1")

    def numbers(k):
        one = about["accessors"][k]
        view = about["bufferViews"][one["bufferView"]]
        kind = np.dtype("<" + KINDS[one["componentType"]])
        many, first = WIDE[one["type"]], view.get("byteOffset", 0) + one.get("byteOffset", 0)
        step = view.get("byteStride") or many * kind.itemsize
        return np.ndarray((one["count"], many), kind, data.data, first, (step, kind.itemsize)).copy()

    out = {}
    for node in (n for n in about["nodes"] if "mesh" in n):
        x, y, z, w = node.get("rotation", (0, 0, 0, 1))
        turn = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
        turn = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]]) @ turn
        pieces = []
        for one in about["meshes"][node["mesh"]]["primitives"]:
            uv = numbers(one["attributes"]["TEXCOORD_0"]).astype("f8")
            pieces.append((about["materials"][one["material"]]["name"], numbers(one["attributes"]["POSITION"]) @ turn.T, np.stack([uv[:, 0], 1 - uv[:, 1]], 1), numbers(one["indices"]).reshape(-1, 3).astype("i8")))
        out[node["name"]] = pieces
    return out


def loose(at, uv, tri):
    """Which loose piece each triangle belongs to."""
    key = np.unique(np.concatenate([np.round(at * 2e4), np.round(uv * 8192)], 1).astype("i8"), axis=0, return_inverse=True)[1].ravel()
    corner = key[tri]
    label = np.arange(key.max() + 1)
    while True:
        least = label[corner].min(1)
        new = label.copy()
        for k in range(3):
            np.minimum.at(new, corner[:, k], least)
        new = new[new]
        if (new == label).all():
            return np.unique(label[corner[:, 0]], return_inverse=True)[1].ravel()
        label = new


def cards(at, uv, tri, which):
    """One flat card for each loose piece: its middle, two half sides, and its part of the picture. How far the piece is from flat."""
    many = which.max() + 1
    one, p, q = np.repeat(which, 3), at[tri.ravel()], uv[tri.ravel()]
    much = np.bincount(one, minlength=many)
    mean = lambda v: np.stack([np.bincount(one, v[:, k], many) for k in range(v.shape[1])], 1) / much[:, None]
    p0, q0 = mean(p), mean(q)
    dp, dq = p - p0[one], q - q0[one]
    uu, uvs, vv = (np.bincount(one, dq[:, i] * dq[:, j], many) + (i == j) * 1e-12 for i, j in ((0, 0), (0, 1), (1, 1)))
    right = np.stack([np.stack([np.bincount(one, dq[:, i] * dp[:, k], many) for k in range(3)], 1) for i in range(2)], 1)
    det = np.maximum(uu * vv - uvs * uvs, 1e-24)[:, None]
    along = (vv[:, None] * right[:, 0] - uvs[:, None] * right[:, 1]) / det
    up = (uu[:, None] * right[:, 1] - uvs[:, None] * right[:, 0]) / det
    off = np.bincount(one, ((dp - along[one] * dq[:, :1] - up[one] * dq[:, 1:]) ** 2).sum(1), many) / np.maximum(np.bincount(one, (dp ** 2).sum(1), many), 1e-18)
    low, high = np.full((many, 2), 9.0), np.full((many, 2), -9.0)
    np.minimum.at(low, one, q)
    np.maximum.at(high, one, q)
    middle, half = (low + high) / 2, (high - low) / 2
    return p0 + along * (middle - q0)[:, :1] + up * (middle - q0)[:, 1:], along * half[:, :1], up * half[:, 1:], low, high, off


def leaves(rows, high, wide, dice, around=None):
    """Where each leaf stands in the crown: how much of the sky it sees, and which way out is. around: others that take light from these."""
    own = len(rows[0])
    at, a, b, low, top = rows if around is None else (np.concatenate(both) for both in zip(rows, around))
    size = np.linalg.norm(np.cross(a, b), axis=1)
    first, step = at.min(0) - 0.2 * high / 5, max(wide, high) / 26
    cells = np.ceil((at.max(0) + 0.2 * high / 5 - first) / step).astype(int) + 1
    k = ((at - first) / step).astype(int)
    thick = np.zeros(cells)
    np.add.at(thick, tuple(k.T), size * 2 / step ** 2 * 0.5)
    ways = dice.normal(size=(24, 3))
    ways[:, 2] = np.abs(ways[:, 2])
    ways /= np.linalg.norm(ways, axis=1)[:, None]
    if around is not None:                          # it stands beside others that are turned round, so no side may get more
        ways = np.concatenate([ways * [x, y, 1] for x in (-1, 1) for y in (-1, 1)])
    light, lean = np.zeros(len(at)), np.zeros((len(at), 3))
    for way in np.concatenate([ways, ways * [1, 1, -1]]):
        passed = np.zeros(len(at))
        for n in range(1, 16):
            j = ((at + way * step * n - first) / step).astype(int)
            passed += np.where((j >= 0).all(1) & (j < cells).all(1), thick[tuple(np.clip(j, 0, cells - 1).T)], 0)
        left = np.exp(-passed)
        lean += left[:, None] * way
        light += left * max(way[2], 0) / np.maximum(ways[:, 2].sum(), 1e-9)
    lean += np.linalg.norm(lean, axis=1)[:, None] * [0, 0, 0.15] + 1e-9
    return np.clip(light, 0, 1)[:own], (lean / np.linalg.norm(lean, axis=1)[:, None])[:own]


def pack(rows, high, wide, dice, most, around=None):
    order = dice.permutation(len(rows[0]))
    share = min(1.0, most / len(order))
    order = order[:most]
    light, out = leaves(rows, high, wide, dice, around)
    at, a, b, low, top = (r[order] for r in rows)
    a, b = a / np.sqrt(share), b / np.sqrt(share)
    base = np.array([at[:, 0].min(), at[:, 1].min(), at[:, 2].min()])
    span = (at.max(0) - base).max()
    all_ = np.zeros(len(order), LEAF)
    all_["at"] = np.round((at - base) / span * 65535)
    for name, side in (("a", a), ("b", b)):
        all_[name] = np.round(np.clip(side / SPAN, -1, 1) * 32767)
    all_["low"], all_["high"] = np.round(np.clip(low, 0, 1) * 65535), np.round(np.clip(top, 0, 1) * 65535)
    all_["light"], all_["own"] = np.round(light[order] * 255), dice.integers(0, 256, len(order))
    all_["out"][:, :3] = np.round(out[order] * 127)
    return all_, base, span


def fits(pieces, high, reach):
    """Where its root is, and how much smaller it becomes."""
    at = np.concatenate([p[1] for p in pieces])
    wood = pieces[-1][1] if len(pieces) == 1 else max(pieces, key=lambda p: -p[1][:, 2].min())[1]
    root = wood[wood[:, 2] < at[:, 2].min() + 0.03 * np.ptp(at[:, 2])].mean(0)
    root[2] = at[:, 2].min()
    far = np.percentile(np.linalg.norm(at[:, :2] - root[:2], axis=1), 99)
    return root, min(high / np.ptp(at[:, 2]), reach / far)


def scanned(name, dice):
    source, key, high, reach, triangles, most, tint, flower = PLANTS[name]
    pieces = model(source)[key]
    root, scale = fits(pieces, high, reach)
    wood, flat = {}, []
    for kind, at, uv, tri in pieces:
        at = (at - root) * scale
        if kind.startswith("searsia") and "twigs" in kind:
            continue                                # flat twigs without a leaf, between those that are round
        if any(k in kind for k in ("leaves", "twigs")) or source == BROAD:
            which = loose(at, uv, tri)
            *rows, off = cards(at, uv, tri, which)
            good = off < (0.35 if source != BROAD else 0.22)
            if source == BROAD:                     # one mesh for all: what is not nearly flat is a stalk
                size = np.linalg.norm(rows[1], axis=1) + np.linalg.norm(rows[2], axis=1)
                good &= size < 0.12
                keep = ~good[which]
                wood[kind] = [at, uv, tri[keep], None]
            print(f"  {name}: {len(good)} loose pieces of {kind}, {good.mean():.0%} nearly flat")
            rows = [r[good] for r in rows]
            flat.append(sprays(rows, dice) if source == FIR else rows)
        else:
            wood[kind] = [at, uv, tri, None]
    total = sum(len(w[2]) for w in wood.values())
    for w in wood.values():
        w[3] = max(int(triangles * len(w[2]) / total), 200)
        # A loose twig cannot get simpler than about thirty triangles, so the smallest ones go.
        at, tri = w[0], w[2]
        which = loose(at, np.zeros((len(at), 2)), tri)
        low, top = np.full((which.max() + 1, 3), 1e9), np.full((which.max() + 1, 3), -1e9)
        np.minimum.at(low, which, at[tri].min(1))
        np.maximum.at(top, which, at[tri].max(1))
        size = np.linalg.norm(top - low, axis=1)
        if len(size) > w[3] / 32:
            w[2] = tri[size[which] >= np.sort(size)[-(w[3] // 32)]]
        # From afar one sees the trunk and its thickest branches.
        few = max(w[3] // 25 // 16, 1)
        w.append(tri[size[which] >= np.sort(size)[-min(few, len(size))]])
    rows = [np.concatenate([f[k] for f in flat]) for k in range(5)]
    return wood, pack(rows, high, 2 * reach, dice, most), leaf_picture(source), tint, flower


def sprays(rows, dice):
    """The model has single needles, thousands of them. In their place come whole sprays, from the same picture."""
    at, a, b, _, _ = rows
    longer = np.linalg.norm(a, axis=1) > np.linalg.norm(b, axis=1)
    way = np.where(longer[:, None], a, b)
    pick = dice.choice(len(at), 24000, replace=False)
    at, way = at[pick], way[pick]
    out = at * [1, 1, 0] / (np.linalg.norm(at[:, :2], axis=1)[:, None] + 1e-6)
    way = way / np.linalg.norm(way, axis=1)[:, None]
    way *= np.sign((way * out).sum(1))[:, None]
    way = way * 0.6 + out * 0.7 + [0, 0, -0.12] + dice.normal(0, 0.25, at.shape)
    way /= np.linalg.norm(way, axis=1)[:, None]
    flat = np.cross(way, np.array([0, 0, 1.0]) + dice.normal(0, 0.35, at.shape))
    flat /= np.linalg.norm(flat, axis=1)[:, None]
    boxes = np.array([[0.20, 0.69, 0.42, 0.95], [0.66, 0.64, 0.94, 0.95], [0.31, 0.22, 0.64, 0.59], [0.64, 0.18, 0.95, 0.51]])[dice.integers(0, 4, len(at))]
    half = dice.uniform(0.045, 0.075, len(at))[:, None]
    return [at, flat * half * ((boxes[:, 2] - boxes[:, 0]) / (boxes[:, 3] - boxes[:, 1]))[:, None], way * half, boxes[:, :2], boxes[:, 2:]]


def grown(name, dice):
    source, (wide, _, high), many, long, tint = GROWN[name]
    key = next(iter(model(source)))
    kind, at, uv, tri = next(p for p in model(source)[key] if "leaves" in p[0])
    *rows, off = cards(at, uv, tri, loose(at, uv, tri))
    size = np.linalg.norm(rows[1], axis=1) + np.linalg.norm(rows[2], axis=1)
    some = np.flatnonzero((off < 0.3) & (size > np.percentile(size, 30)))
    pick = dice.choice(some, many)
    half = [np.linalg.norm(rows[k][pick], axis=1) for k in (1, 2)]
    grow = long / 2 / np.maximum(half[0], half[1]) * dice.uniform(0.75, 1.25, many)
    # Most of them near the surface, where the light is.
    deep_in = dice.exponential(0.05, many).clip(0, 0.25)
    t = 1 - np.sqrt(dice.uniform(0, 1, many)) * 0.985
    angle = dice.uniform(0, 2 * np.pi, many)
    thick = wide / 2 * np.minimum(1, (t + 0.03) * 9) ** 0.6 * (1 - t ** 1.7) * (1 + 0.10 * np.sin(angle * 5 + t * 23) + 0.08 * np.sin(angle * 3 - t * 41))
    out = np.stack([np.cos(angle), np.sin(angle), np.full(many, 0.25)], 1)
    at = np.stack([np.cos(angle) * (thick - deep_in).clip(0.01), np.sin(angle) * (thick - deep_in).clip(0.01), 0.12 + t * (high - 0.15)], 1)
    core = [(-r, r, -r, r, z, z + high / 12) for z, r in ((high * k / 12, 0.62 * wide / 2 * min(1, (k / 12 + 0.05) * 6) * (1 - ((k + 1) / 12) ** 1.7)) for k in range(12))]
    # Leaves grow outwards and up, and turn their upper side to the light.
    to = out + dice.normal(0, 0.45, (many, 3)) + np.array([0, 0, 1.6])
    to /= np.linalg.norm(to, axis=1)[:, None]
    b = to * (half[1] * grow)[:, None]
    a = np.cross(to, out)                           # its sprays lie flat on the tree
    a *= (half[0] * grow / np.linalg.norm(a, axis=1))[:, None]
    corners = np.array([[x, y, z] for x in (0, 1) for y in (0, 1) for z in (0, 1)])
    sides = np.array([[0, 1, 3], [0, 3, 2], [4, 6, 7], [4, 7, 5], [0, 4, 5], [0, 5, 1], [2, 3, 7], [2, 7, 6], [1, 5, 7], [1, 7, 3], [0, 2, 6], [0, 6, 4]])
    inside = [np.array([[c[0 + p[0]], c[2 + p[1]], c[4 + p[2]]] for p in corners]) for c in core]
    dark = (np.concatenate(inside), np.concatenate([sides + 8 * n for n in range(len(core))]))
    return dark, pack([at, a, b, rows[3][pick], rows[4][pick]], high, wide, dice, many), leaf_picture(source), tint, None


def run(*command):
    subprocess.run([str(c) for c in command], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def spread(diff, mask, cut, to, wide=1024):
    """Around a leaf its own colours go on, so no black shines through at its edge."""
    read = lambda f, *how: np.frombuffer(subprocess.run(["magick", str(f), *how, "-resize", f"{wide}x{wide}!", "-depth", "8", "rgb:-"], check=True, capture_output=True).stdout, "u1").reshape(wide, wide, 3).astype("f4")
    much = (read(mask, *cut, "-alpha", "off", "-colorspace", "gray")[:, :, :1] / 255) ** 2
    levels = [np.concatenate([read(diff, *cut) * much, much], 2)]
    while len(levels[-1]) > 1:
        one = levels[-1]
        levels.append((one[::2, ::2] + one[1::2, ::2] + one[::2, 1::2] + one[1::2, 1::2]) / 4)
    full = levels[-1]
    for one in levels[-2::-1]:
        full = full.repeat(2, 0).repeat(2, 1)
        share = one[:, :, 3:].clip(0, 1)
        colour = one / np.maximum(one[:, :, 3:], 1e-6)
        full = np.where(one[:, :, 3:] > 1e-4, colour * share + full / np.maximum(full[:, :, 3:], 1e-6) * (1 - share), full / np.maximum(full[:, :, 3:], 1e-6))
    pixels = full[:, :, :3].clip(0, 255).round().astype("u1").tobytes()
    subprocess.run(["magick", "-size", f"{wide}x{wide}", "-depth", "8", "rgb:-", "-quality", "90", str(to)], input=pixels, check=True)


def leaf_picture(source):
    return "island_leaves" if source.startswith("island") else f"{source}_leaves"


def pictures(source, kind):
    """The files of one material."""
    base = FROM / source / "textures"
    found = [f for f in base.glob("*_diff_*.jpg") if f.name.startswith(kind + "_diff") or f.name.startswith(kind.removesuffix("_dead").replace("branches", "branch").removesuffix("_trunk") + "_diff") or f.name.startswith(kind.removesuffix("_dead") + "_diff")]
    diff = found[0]
    return diff, Path(str(diff).replace("_diff_", "_nor_gl_")), Path(str(diff).replace("_diff_", "_arm_"))


def main():
    TO.mkdir(parents=True, exist_ok=True)
    work = Path(sys.argv[1]) if len(sys.argv) > 1 else TO
    only = sys.argv[2:]
    names = [n for n in [*PLANTS, *GROWN] if not only or n in only]
    made, jobs = {}, []
    for name in names:
        dice = np.random.default_rng(sum(map(ord, name)))
        source = (PLANTS.get(name) or GROWN[name])[0]
        made[name] = (source, *(scanned if name in PLANTS else grown)(name, dice))
        wood = made[name][1]
        if name in PLANTS:
            file = work / f"{name}.npz"
            np.savez(file, **{f"{kind}/{k}": v for kind, w in wood.items() for k, v in zip(("at", "uv", "tri", "many", "large"), w)})
            jobs.append((file, work / f"{name} less.npz"))
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(lambda j: run("blender", "-b", "--factory-startup", "--python-exit-code", 1, "-t", 2, "-P", HERE / "wood.py", "--", *j), jobs))

    # Of each picture only the part that is used, so the leaves are as sharp as they can be.
    used = {}
    for source, wood, (leaf, _, _), picture, _, _ in made.values():
        low, high = used.get(picture, (np.ones(2), np.zeros(2)))
        used[picture] = np.minimum(low, leaf["low"].min(0) / 65535), np.maximum(high, leaf["high"].max(0) / 65535)
    for _, _, (leaf, _, _), picture, _, _ in made.values():
        low, high = used[picture]
        for side in ("low", "high"):
            leaf[side] = np.round(((leaf[side] / 65535 - low) / (high - low)).clip(0, 1) * 65535)
    index, barks, crowns = {}, {}, {}
    for name, (source, wood, (leaf, base, span), picture, tint, flower) in made.items():
        rows, parts = [], []
        if name in PLANTS:
            less = np.load(work / f"{name} less.npz")
            for kind in wood:
                many = len(less[f"{kind}/at"])
                barks[kind] = source
                parts.append({"bark": kind, "corners": many})
                rows.append(np.concatenate([less[f"{kind}/at"], less[f"{kind}/uv"], less[f"{kind}/out"]], 1).astype("<f4"))
                parts[-1]["far"] = len(less[f"{kind} far/at"])
                rows.append(np.concatenate([less[f"{kind} far/{k}"] for k in ("at", "uv", "out")], 1).astype("<f4"))
        else:
            at, tri = wood
            corner = at[tri.ravel()]
            face = np.cross(corner[1::3] - corner[::3], corner[2::3] - corner[::3])
            face /= np.linalg.norm(face, axis=1)[:, None] + 1e-9
            parts.append({"bark": None, "corners": len(corner)})
            rows.append(np.concatenate([corner, np.zeros((len(corner), 2)), np.repeat(face, 3, 0)], 1).astype("<f4"))
        crowns[picture] = source
        index[name] = {"wood": parts, "leaves": len(leaf), "from": base.tolist(), "span": span, "picture": picture, "tint": tint, "flower": flower}
        (TO / f"{name}.bin").write_bytes(b"".join(r.tobytes() for r in rows) + leaf.tobytes())
        print(f"{name}: {sum(p['corners'] for p in parts) // 3} triangles of wood, {sum(p.get("far", 0) for p in parts) // 3} from afar, {len(leaf)} leaves")
    old = {name: one for name, one in json.loads((TO / "plants.json").read_text()).items() if only or name.startswith("Hedge")} if (TO / "plants.json").exists() else {}
    (TO / "plants.json").write_text(json.dumps({**old, **index}, indent=1))

    jobs = []
    for kind, source in barks.items():
        diff, bump, arm = pictures(source, kind)
        jobs += [("magick", diff, "-resize", "1024x1024!", "-quality", 88, TO / f"{kind}_diff.jpg"), ("magick", bump, "-resize", "1024x1024!", "-quality", 88, TO / f"{kind}_nor.jpg"),
                 ("magick", arm, "-channel", "G", "-separate", "-resize", "1024x1024!", "-quality", 85, TO / f"{kind}_rough.jpg")]
    for picture, source in crowns.items():
        base = FROM / source / "textures"
        mask = next(f for f in (base / "leaves_alpha.png", base / "twigs_alpha.png", base / "Alpha.png") if f.exists())
        kind = {FIR: f"{FIR}_twigs", BROAD: BROAD, SMALL: SMALL, ROUND: ROUND}.get(source, f"{source}_leaves")
        diff, bump, _ = pictures(source, kind)
        low, high = used[picture]
        cut = ("-gravity", "none", "-crop", f"{round((high[0] - low[0]) * 2048)}x{round((high[1] - low[1]) * 2048)}+{round(low[0] * 2048)}+{round((1 - high[1]) * 2048)}", "+repage")
        spread(diff, mask, cut, TO / f"{picture}_diff.jpg")
        jobs += [("magick", mask, *cut, "-alpha", "off", "-colorspace", "gray", "-resize", "1024x1024!", "-quality", 92, TO / f"{picture}_alpha.jpg"),
                 ("magick", bump, *cut, "-resize", "1024x1024!", "-quality", 88, TO / f"{picture}_nor.jpg")]
    with ThreadPoolExecutor(6) as pool:
        list(pool.map(lambda j: run(*j), jobs))


if __name__ == "__main__":
    main()
