"""Draws the pictures of what is inside cars: grained leather, the same with small holes, moulded plastic and carpet. Each one repeats without a seam and
is saved as textures/car_<name>_diff, _nor and _rough.jpg, as light grey as can be, so that a material gives it its colour (tint in kit.scan).
Run with any Python that has numpy and Pillow: python car_textures.py"""

from pathlib import Path

import numpy as np
from PIL import Image

SIZE = 2048
HERE = Path(__file__).resolve().parent / "textures"
Y, X = np.mgrid[0:SIZE, 0:SIZE].astype("f") / SIZE


def noise(rng, many, octaves=4):
    """Soft and seamless, 0 to 1; many: spots across the picture."""
    out, much = 0, 0
    for k in range(octaves):
        n = many * 2 ** k
        if n > SIZE // 2:
            break
        table = rng.random((n, n), dtype="f")
        x, y = X * n, Y * n
        i, j = x.astype(int), y.astype(int)
        u, v = x - i, y - j
        u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
        a, b, c, d = table[j % n, i % n], table[j % n, (i + 1) % n], table[(j + 1) % n, i % n], table[(j + 1) % n, (i + 1) % n]
        out = out + ((a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + d * u) * v) / 2 ** k
        much += 1 / 2 ** k
    return out / much


def cells(rng, many, bend=0.0, along=1.0):
    """How far each spot is from the border between two pebbles (0 there), and a number for each pebble."""
    n, m = many, round(many * along)
    dx, dy, tone = rng.random((m, n), dtype="f"), rng.random((m, n), dtype="f"), rng.random((m, n), dtype="f")
    x = X * n + bend * (noise(rng, many // 4, 2) - 0.5)
    y = Y * m + bend * (noise(rng, many // 4, 2) - 0.5)
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    first, second, who = np.full(X.shape, 9, "f"), np.full(X.shape, 9, "f"), np.zeros(X.shape, "f")
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            p, q = (i + a) % n, (j + b) % m
            far = np.hypot(i + a + 0.12 + 0.76 * dx[q, p] - x, j + b + 0.12 + 0.76 * dy[q, p] - y)
            closer = far < first
            second = np.where(closer, first, np.minimum(second, far))
            who = np.where(closer, tone[q, p], who)
            first = np.where(closer, far, first)
    return second - first, who


def save(name, height, shade, rough, wide, deep):
    """height: 0 to 1, deep metres; wide: metres the picture covers."""
    step = wide / SIZE
    dx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * deep / (2 * step)
    dy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * deep / (2 * step)
    long = np.sqrt(dx * dx + dy * dy + 1)
    nor = np.stack((-dx / long, dy / long, 1 / long), -1) * 0.5 + 0.5
    for kind, what in (("nor", nor), ("diff", np.repeat(shade[..., None], 3, 2)), ("rough", np.repeat(rough[..., None], 3, 2))):
        Image.fromarray((np.clip(what, 0, 1) * 255 + 0.5).astype("u1")).save(HERE / f"car_{name}_{kind}.jpg", quality=94, subsampling=0)


def leather(rng):
    """0.24 m: pebbles of a millimetre or two, larger folds between them."""
    edge, tone = cells(rng, 130, 1.4)
    fold, _ = cells(rng, 34, 2.6)
    pebble = np.clip(edge / 0.4, 0, 1) ** 0.6
    height = 0.62 * pebble * (0.75 + 0.25 * tone) + 0.3 * np.clip(fold / 0.16, 0, 1) ** 0.7 + 0.08 * noise(rng, 256, 3)
    cloudy = noise(rng, 5, 5)
    return height, 0.5 + 0.36 * np.clip(height, 0, 1) + 0.12 * (cloudy - 0.5), 0.62 - 0.2 * pebble + 0.22 * (cloudy - 0.5)


def main():
    rng = np.random.default_rng(5)
    height, shade, rough = leather(rng)
    save("leather", height, shade, rough, 0.24, 0.00032)
    x, y = X * 40, Y * 40                         # holes 6 mm apart, every other row half a step on
    far = np.minimum(np.hypot(x % 1 - 0.5, y % 1 - 0.5), np.hypot((x + 0.5) % 1 - 0.5, (y + 0.5) % 1 - 0.5))
    hole = np.clip((far - 0.11) / 0.07, 0, 1)
    save("holes", height * 0.45 + 0.55 * hole, shade * (0.12 + 0.88 * hole), rough + 0.4 * (1 - hole), 0.24, 0.0005)
    edge, tone = cells(rng, 230, 0.8)             # moulded plastic: finer and more even
    pebble = np.clip(edge / 0.5, 0, 1)
    cloudy = noise(rng, 4, 5)
    save("plastic", pebble * (0.7 + 0.3 * tone), 0.62 + 0.2 * pebble + 0.08 * (cloudy - 0.5), 0.66 - 0.12 * pebble + 0.16 * (cloudy - 0.5), 0.24, 0.00022)
    edge, tone = cells(rng, 300, 1.5, 0.7)        # tufts
    tuft = np.clip(edge / 0.6, 0, 1) * (0.5 + 0.5 * tone)
    save("carpet", tuft * 0.8 + 0.2 * noise(rng, 500, 2), 0.3 + 0.45 * tuft + 0.2 * (noise(rng, 6, 5) - 0.5), np.full(X.shape, 0.95), 0.3, 0.0008)


if __name__ == "__main__":
    main()
