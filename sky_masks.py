"""Where in the round photos of what is far away (views.py) there is sky, so a viewer can put another sky there.

    python sky_masks.py                needs numpy and Pillow

writes textures/skymask_<name>.png, one for each textures/around_<name>.jpg: white is sky.
"""

from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent / "textures"
WIDE, HIGH = 4096, 2048


def spread(seed, free):
    """All of free that can be reached from seed, going round the picture sideways."""
    while True:
        had = seed.sum()
        for axis, back in ((0, False), (1, False), (0, True), (1, True)):
            order = range(seed.shape[axis])
            before = np.take(seed, 0 if not back else -1, axis).copy()
            for n in (reversed(order) if back else [*order, *order] if axis else order):
                line = seed[n] if axis == 0 else seed[:, n]
                line |= before & (free[n] if axis == 0 else free[:, n])
                before = line.copy()
        if seed.sum() == had:
            return seed


def mask(path):
    p = np.asarray(Image.open(path).convert("RGB").resize((WIDE, HIGH), Image.LANCZOS), float)
    r, g, b = p[..., 0], p[..., 1], p[..., 2]
    light, grey = p.mean(2), p.max(2) - p.min(2)
    lean = np.maximum(np.abs(np.gradient(light, axis=0)), np.abs(np.gradient(light, axis=1)))
    blue = (b > r + 6) & (b > g - 3) & (light > 62)
    free = blue | (light > 150) & (grey < 42) & (b > r - 12) | (light > 205) & (b > r - 40)          # the last: round the sun
    free[HIGH // 2:] = False
    calm = free & (lean < 9)                      # sky has no hard edges: what is reached over those is not
    seed = np.zeros_like(calm)
    top = np.arange(HIGH)[:, None] < HIGH * 0.3
    smooth = np.asarray(Image.fromarray((255 * (calm & top)).astype(np.uint8)).resize((WIDE // 16, HIGH // 16), Image.BOX).resize((WIDE, HIGH), Image.NEAREST)) > 250
    seed[smooth & calm] = True
    sky = spread(seed, calm)
    wide = lambda one: np.asarray(Image.fromarray(one.astype(np.float32)).resize((WIDE // 32, HIGH // 32), Image.BOX).resize((WIDE, HIGH), Image.BILINEAR), float)
    near = wide(sky)                              # how much sky there is close by, and what colour it has: pale concrete beside it is none
    there = np.stack([wide(sky * p[..., k]) for k in range(3)], 2) / np.maximum(near, 1e-3)[..., None]
    like = np.abs(p - there).max(2) < 26
    return Image.fromarray((255 * (sky | free & like & (near > 0.047))).astype(np.uint8)).resize((WIDE // 2, HIGH // 2), Image.BOX)      # and what is seen between leaves


if __name__ == "__main__":
    for path in sorted(HERE.glob("around_*.jpg")):
        mask(path).save(HERE / f"skymask_{path.stem[7:]}.png", optimize=True)
