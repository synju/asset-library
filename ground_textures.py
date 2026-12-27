"""Draws the ground textures nobody had to photograph: gravel, asphalt, dirt, paving and slabs.

    python ground_textures.py          writes textures/yard_*_diff.jpg, _nor.jpg and _rough.jpg

They repeat without a seam. How many metres one covers is in SIZES (outside.py uses the same).
"""

from pathlib import Path

import numpy as np
from PIL import Image

SIDE = 1024
OUT = Path(__file__).resolve().parent / "textures"
Y, X = np.mgrid[0:SIDE, 0:SIDE] / SIDE


def noise(rng, cells, rounds=5, fade=0.55):
    """Soft clouds between 0 and 1. cells: how many across for the largest."""
    out, much, total = np.zeros((SIDE, SIDE)), 1.0, 0.0
    for _ in range(rounds):
        grid = rng.random((cells, cells))
        x, y = X * cells, Y * cells
        i, j = x.astype(int), y.astype(int)
        u, v = (t * t * (3 - 2 * t) for t in (x - i, y - j))
        at = lambda a, b: grid[(j + b) % cells, (i + a) % cells]        # noqa: E731
        out += much * ((at(0, 0) * (1 - u) + at(1, 0) * u) * (1 - v) + (at(0, 1) * (1 - u) + at(1, 1) * u) * v)
        total += much
        much *= fade
        cells = min(cells * 2, SIDE)
    return out / total


def stones(rng, cells):
    """(how far to the nearest stone's middle, how far its edge is, a number of its own for each)"""
    spots, own = rng.random((cells, cells, 2)) * 0.8 + 0.1, rng.random((cells, cells))
    x, y = X * cells, Y * cells
    i, j = x.astype(int), y.astype(int)
    first, second, which = np.full(X.shape, 9.0), np.full(X.shape, 9.0), np.zeros(X.shape)
    for b in range(-2, 3):
        for a in range(-2, 3):
            spot = spots[(j + b) % cells, (i + a) % cells]
            far = np.hypot(i + a + spot[..., 0] - x, j + b + spot[..., 1] - y)
            nearer = far < first
            second = np.where(nearer, first, np.minimum(second, far))
            which = np.where(nearer, own[(j + b) % cells, (i + a) % cells], which)
            first = np.where(nearer, far, first)
    return first, second - first, which


def save(name, colour, height, rough, deep):
    """height in 0..1, deep: how strong its slopes look."""
    colour = np.clip(colour, 0, 1) ** (1 / 2.2)
    dx, dy = ((np.roll(height, -1, n) - np.roll(height, 1, n)) * deep for n in (1, 0))
    way = np.dstack((-dx, dy, np.ones_like(dx)))
    way /= np.linalg.norm(way, axis=2, keepdims=True)
    for kind, data in (("diff", colour), ("nor", way / 2 + 0.5), ("rough", np.repeat(np.clip(rough, 0, 1)[..., None], 3, 2))):
        Image.fromarray((data * 255 + 0.5).astype(np.uint8)).save(OUT / f"yard_{name}_{kind}.jpg", quality=90)


def tone(low, high, much):
    return np.array(low) + (np.array(high) - np.array(low)) * much[..., None]


def bricks(rng, across, down, joint):
    """Rows of bricks, half a brick shifted: (inside of one: 0 in the joint to 1, its own number)"""
    y = Y * down
    row = y.astype(int)
    x = (X * across + 0.5 * (row % 2)) % across
    column = x.astype(int)
    edge = np.minimum(np.minimum(x - column, column + 1 - x) / across, np.minimum(y - row, row + 1 - y) / down)
    return np.clip((edge - joint) / joint, 0, 1), rng.random((down, across))[row, column]


def main():
    rng = np.random.default_rng(7)
    clouds, grit = noise(rng, 4), noise(rng, 256, 2)

    # Gravel, 1.6 m: large and small stones
    height, colour = np.zeros((SIDE, SIDE)), tone((0.06, 0.052, 0.042), (0.12, 0.105, 0.085), grit)
    for cells, share in ((110, 1.0), (64, 0.55)):
        middle, edge, own = stones(rng, cells)
        there = (own * 7.3 % 1 < share) & (edge > 0.06)
        top = np.clip(edge * 1.6, 0, 1) ** 0.6 * (0.6 + 0.4 * own) * (1 if cells == 64 else 0.7)
        up = there & (top > height)
        shade = tone((0.17, 0.155, 0.135), (0.42, 0.39, 0.34), own * 3.7 % 1) * (0.8 + 0.4 * grit[..., None]) * (0.55 + 0.45 * np.clip(edge * 3, 0, 1))[..., None]
        shade = np.where((own * 11 % 1 < 0.12)[..., None], shade * (1.0, 0.78, 0.6), shade)
        colour, height = np.where(up[..., None], shade, colour), np.where(up, top, height)
    save("gravel", colour * (0.8 + 0.4 * clouds[..., None]), height, 0.85 + 0.1 * grit, 9)

    # Asphalt, 2 m: small stones in black, worn paler in places
    # Of all sizes up to 8 mm, broken, worn flat and level with the tar: large round ones look like rubber
    stones(rng, 230)                              # so the dice fall as before for the ones below
    wear, dice = np.clip((noise(rng, 5) - 0.42) * 3, 0, 1), np.random.default_rng(11)
    colour, height = tone((0.02, 0.02, 0.021), (0.05, 0.049, 0.047), grit), 0.35 * grit
    for cells, share in ((560, 0.75), (400, 0.6), (250, 0.3)):
        _, edge, own = stones(dice, cells)
        there = (own * 7.3 % 1 < share) & (edge > 0.1 + 0.12 * grit)
        shade = tone((0.05, 0.05, 0.05), (0.25, 0.245, 0.235), (own * 3.7 % 1) ** 2.2) * (0.75 + 0.5 * grit[..., None]) * (0.6 + 0.4 * wear)[..., None]
        shade = np.where((own * 11 % 1 < 0.1)[..., None], shade * (1.15, 0.95, 0.78), shade)
        colour, height = np.where(there[..., None], shade, colour), np.where(there, 0.5 + 0.25 * own + 0.25 * grit, height)
    save("asphalt", colour + 0.006 * wear[..., None], height, 0.82 + 0.14 * grit, 1.5)

    # Trodden dirt, 2.6 m, with a few stones
    middle, edge, own = stones(rng, 90)
    stone = (own > 0.95) & (middle < 0.12 + 5 * (own - 0.95))
    lumps = noise(rng, 24, 5, 0.7)
    colour = tone((0.10, 0.066, 0.040), (0.27, 0.195, 0.13), 0.55 * lumps + 0.45 * clouds)
    colour = np.where(stone[..., None], tone((0.13, 0.105, 0.08), (0.27, 0.235, 0.19), own * 9 % 1), colour)
    save("dirt", colour, 0.6 * lumps + 0.25 * grit + np.where(stone, 0.3 * np.sqrt(np.clip(1 - (middle / 0.36) ** 2, 0, 1)), 0), 0.92 - 0.1 * stone, 6)

    # Paving bricks 20 x 10 cm, 1.6 m
    body, own = bricks(rng, 8, 16, 0.0016)
    colour = tone((0.21, 0.085, 0.06), (0.36, 0.2, 0.155), own) * (0.72 + 0.5 * clouds[..., None] * (0.6 + 0.4 * grit[..., None]))
    save("paving", np.where(body[..., None] > 0.3, colour, tone((0.09, 0.075, 0.055), (0.17, 0.145, 0.11), grit)), 0.85 * body + 0.15 * grit * body + 0.06 * own, 0.8 + 0.12 * grit, 6)

    # Slabs of 50 cm, 2 m
    x, y = X * 4, Y * 4
    edge = np.minimum(np.minimum(x % 1, 1 - x % 1), np.minimum(y % 1, 1 - y % 1)) / 4
    body, own = np.clip((edge - 0.002) / 0.002, 0, 1), rng.random((4, 4))[y.astype(int), x.astype(int)]
    colour = tone((0.27, 0.262, 0.24), (0.42, 0.41, 0.385), 0.5 * own + 0.5 * clouds) * (0.85 + 0.3 * grit[..., None])
    stain = np.clip((noise(rng, 6) - 0.55) * 4, 0, 1)
    save("slabs", np.where(body[..., None] > 0.3, colour * (1 - 0.16 * stain[..., None]), (0.075, 0.07, 0.055)), 0.8 * body + 0.12 * grit, 0.82 + 0.1 * grit, 6)

    grown(np.random.default_rng(11))


def potting(rng):
    """Soil in pots, 0.35 m: loose crumbs of all sizes, fibres, bits of bark and a few white grains."""
    from PIL import ImageDraw
    height, shade = 0.25 * noise(rng, 9, 6, 0.7), 0.35 * noise(rng, 14, 6, 0.8)
    for cells, much in ((30, 0.5), (62, 0.3), (128, 0.16)):            # crumbs, each round, with dark gaps between
        near, edge, own = stones(rng, cells)
        there = own > 0.35
        lump = np.sqrt(np.clip(1 - (near / (0.3 + 0.4 * own)) ** 2, 0, 1)) * there
        height += much * lump * (0.6 + 0.4 * own)
        shade += much * lump * (0.4 + 0.9 * (own * 13 % 1))
    dark = np.clip(shade / 0.95, 0, 1)
    colour = tone((0.007, 0.0045, 0.003), (0.13, 0.082, 0.05), dark ** 1.25)
    bits, high = Image.new("RGBA", (SIDE, SIDE)), Image.new("L", (SIDE, SIDE))
    draw, deep = ImageDraw.Draw(bits), ImageDraw.Draw(high)
    def put(shape, paint, up):                    # noqa: E306
        for dx in (-SIDE, 0, SIDE):
            for dy in (-SIDE, 0, SIDE):
                moved = [(x + dx, y + dy) for x, y in shape]
                draw.polygon(moved, fill=(*(int(255 * v ** (1 / 2.2)) for v in paint), 255))
                deep.polygon(moved, fill=up)
    def chunk(long, wide, corners):               # noqa: E306
        x, y, turn = *rng.uniform(0, SIDE, 2), rng.uniform(0, 6.283)
        a = np.sort(rng.uniform(0, 6.283, corners))
        u, v = np.cos(a) * long * rng.uniform(0.7, 1.1, corners), np.sin(a) * wide * rng.uniform(0.7, 1.1, corners)
        return list(zip(x + u * np.cos(turn) - v * np.sin(turn), y + u * np.sin(turn) + v * np.cos(turn)))
    for _ in range(420):                          # fibres
        x, y, turn, bend, long = *rng.uniform(0, SIDE, 2), rng.uniform(0, 6.283), rng.uniform(-1.2, 1.2), rng.uniform(15, 60)
        path = [(x + np.cos(turn + bend * t) * long * t, y + np.sin(turn + bend * t) * long * t) for t in np.linspace(0, 1, 5)]
        put(path + [(a + 1.6, b + 1.6) for a, b in reversed(path)], np.array((0.17, 0.105, 0.055)) * rng.uniform(0.4, 1.2), 150)
    for _ in range(150):                          # bark
        long = rng.uniform(8, 26)
        put(chunk(long, long * rng.uniform(0.3, 0.6), 7), np.array((0.12, 0.062, 0.032)) * rng.uniform(0.35, 1.4), int(rng.uniform(150, 220)))
    for _ in range(75):                           # white grains
        long = rng.uniform(3, 7)
        put(chunk(long, long * 0.8, 8), np.array((0.62, 0.59, 0.52)) * rng.uniform(0.6, 1.0), 220)
    bits, high = np.asarray(bits) / 255.0, np.asarray(high) / 255.0
    there = bits[..., 3:]
    colour = colour * (1 - there) + there * bits[..., :3] ** 2.2 * (0.6 + 0.6 * dark[..., None])
    height = np.where(high > 0, np.maximum(height, 0.4 + 0.5 * high + 0.2 * height), height)
    save("potting", colour, height, 0.95 - 0.08 * there[..., 0], 7)


def tyre(rng):
    """A tyre, 0.4 m: the left half is its tread, the right half its side, from the rim outwards. It goes round along the picture."""
    from PIL import ImageDraw, ImageFont
    import subprocess
    x = X * 2                                     # tread: 0 to 1, side: 1 to 2
    tread, side = x < 1, x - 1
    height = np.full(X.shape, 0.75)
    for at in (0.21, 0.4, 0.6, 0.79):             # grooves all the way round
        height -= 0.75 * np.clip(1.6 - np.abs(x - at) / 0.014, 0, 1) * tread
    slant = Y * 16 + 1.3 * (x - 0.5) ** 2 * np.sign(x - 0.5) * 4
    across = np.abs((slant + 0.5 * (x > 0.5)) % 1 - 0.5)
    height -= 0.55 * np.clip(1.5 - np.abs(across) / 0.05, 0, 1) * tread * ((x < 0.19) | (x > 0.81))                                     # blocks at the shoulders
    height -= 0.4 * np.clip(1.5 - np.abs(np.abs(slant * 2 % 1 - 0.5)) / 0.045, 0, 1) * tread * (((x > 0.24) & (x < 0.37)) | ((x > 0.63) & (x < 0.76)))
    height -= 0.18 * (np.abs(slant * 6 % 1 - 0.5) < 0.09) * tread * (np.abs(((x * 5.2) % 1) - 0.5) < 0.36)                               # fine cuts
    lines = np.where((side > 0.04) & (side < 0.1) | (side > 0.86), 0.12 * (np.sin(Y * 2 * np.pi * 90) > 0), 0)                           # ribs by the rim and the shoulder
    for at in (0.13, 0.3, 0.74, 0.84):
        lines = lines + 0.25 * np.clip(1.5 - np.abs(side - at) / 0.006, 0, 1)
    font = subprocess.run(["fc-match", "-f", "%{file}", "sans:bold"], capture_output=True, text=True).stdout
    sheet = Image.new("L", (SIDE, SIDE // 2), 0)  # written along the way round, turned afterwards
    pen = ImageDraw.Draw(sheet)
    pen.text((SIDE * 0.04, SIDE * 0.2), "KESTREL", font=ImageFont.truetype(font, 92), fill=255)
    pen.text((SIDE * 0.56, SIDE * 0.215), "ROADHOLD 4", font=ImageFont.truetype(font, 46), fill=230)
    pen.text((SIDE * 0.56, SIDE * 0.268), "TUBELESS  RADIAL", font=ImageFont.truetype(font, 25), fill=200)
    pen.text((SIDE * 0.05, SIDE * 0.345), "MAX LOAD 615 KG   MAX PRESS 300 KPA   M+S", font=ImageFont.truetype(font, 17), fill=160)
    words = np.zeros((SIDE, SIDE))
    words[:, SIDE // 2:] = np.asarray(sheet.rotate(90, expand=True)) / 255.0
    height = np.where(tread, height, 0.4 + lines + 0.4 * words)
    dirt = noise(rng, 6, 6, 0.65)
    worn = np.clip(height, 0, 1)
    colour = tone((0.008, 0.008, 0.0085), (0.034, 0.033, 0.032), 0.25 + 0.5 * dirt + 0.25 * worn) + 0.022 * np.clip(dirt - 0.52, 0, 1)[..., None] * np.array((1.0, 0.86, 0.68)) * 2 + 0.012 * (words * ~tread)[..., None]
    save("tyre", colour, height, 0.86 - 0.16 * words - 0.1 * (worn * tread), 3.2)


def grown(rng):
    """Lawn from above, soil of a flower bed, and the bark of trees."""
    from PIL import ImageDraw
    big = SIDE * 2                                # Lawn, 1.2 m: blades, the low ones dark
    shade, high = Image.new("RGB", (big, big), (16, 15, 8)), Image.new("L", (big, big), 0)
    draw, deep = ImageDraw.Draw(shade), ImageDraw.Draw(high)
    many = 52000
    for k in range(many):
        t = k / many
        x, y, a, long, wide = *rng.uniform(0, big, 2), rng.uniform(0, 6.283), rng.uniform(28, 78), rng.uniform(3, 6)
        c, s, turn = np.cos(a), np.sin(a), rng.uniform(-0.5, 0.5)
        middle, end = (x + c * long * 0.55, y + s * long * 0.55), (x + np.cos(a + turn) * long, y + np.sin(a + turn) * long)
        dry, light = rng.random() < 0.09, (0.3 + 0.7 * t) * rng.uniform(0.75, 1.15)
        colour = np.array((0.27, 0.235, 0.11) if dry else (0.085 + 0.05 * rng.random(), 0.15 + 0.035 * rng.random(), 0.027)) * light
        colour = tuple(int(255 * min(v, 1) ** (1 / 2.2)) for v in colour)
        for dx in (0, -big if x > big / 2 else big):
            for dy in (0, -big if y > big / 2 else big):
                shape = [(x - s * wide / 2 + dx, y + c * wide / 2 + dy), (x + s * wide / 2 + dx, y - c * wide / 2 + dy), (middle[0] + s * wide * 0.4 + dx, middle[1] - c * wide * 0.4 + dy), (end[0] + dx, end[1] + dy), (middle[0] - s * wide * 0.4 + dx, middle[1] + c * wide * 0.4 + dy)]
                draw.polygon(shape, fill=colour)
                deep.polygon(shape, fill=int(40 + 210 * t))
    colour = (np.asarray(shade.resize((SIDE, SIDE), Image.LANCZOS)) / 255.0) ** 2.2
    clouds = noise(rng, 5)
    save("grass", colour * (0.78 + 0.44 * clouds[..., None]) * (1 + 0.25 * (noise(rng, 3)[..., None] - 0.5) * (1.0, 0.1, 0.0)), np.asarray(high.resize((SIDE, SIDE), Image.LANCZOS)) / 255.0, 0.8 + 0.1 * clouds, 2.2)

    height, shade = 0.5 * noise(rng, 12, 6, 0.7), 0.4 * noise(rng, 16, 6, 0.8)           # Soil, 1.4 m: clods, crumbs, a few bits of bark
    for cells, much, most in ((46, 0.55, 0.62), (95, 0.35, 0.4), (190, 0.2, 0.25)):
        near, edge, own = stones(rng, cells)
        lump = np.sqrt(np.clip(1 - (near / (0.25 + 0.42 * own)) ** 2, 0, 1)) * (own > most)
        height += much * lump * (0.5 + 0.5 * own)
        shade += much * lump * (0.3 + 0.8 * (own * 13 % 1))
    first, edge, own = stones(rng, 90)
    chip = (own > 0.955) & (edge > 0.15) & (first < 0.42)
    height = np.where(chip, height + 0.25, height)
    dark = np.clip(shade / 0.95, 0, 1)
    save("soil", np.where(chip[..., None], tone((0.045, 0.024, 0.013), (0.12, 0.068, 0.038), own * 31 % 1) * (0.5 + 0.8 * dark[..., None]), tone((0.013, 0.008, 0.0045), (0.14, 0.086, 0.05), dark ** 1.15)), height, 0.94 - 0.06 * chip, 5.5)

    potting(np.random.default_rng(12))

    # Bark, 0.8 m: ridges that run up and join
    bend = 0.05 * (noise(rng, 4) - 0.5)
    def up(cells, stretch):                       # noqa: E306
        spots = rng.random((cells, cells))
        x, y = ((X + bend) % 1) * cells, Y * (cells // stretch)
        i, j = x.astype(int), y.astype(int)
        u, v = (t * t * (3 - 2 * t) for t in (x - i, y - j))
        at = lambda a, b: spots[(j + b) % (cells // stretch), (i + a) % cells]        # noqa: E731
        return (at(0, 0) * (1 - u) + at(1, 0) * u) * (1 - v) + (at(0, 1) * (1 - u) + at(1, 1) * u) * v
    ridge = 1 - np.abs(2 * (0.6 * up(40, 5) + 0.4 * up(80, 4)) - 1)
    ridge = np.clip((ridge - 0.45) * 2.4, 0, 1)
    body = (1 - ridge) * 0.8 + 0.2 * up(160, 4)
    save("bark", tone((0.03, 0.022, 0.016), (0.2, 0.155, 0.115), body) * (0.8 + 0.4 * noise(rng, 6)[..., None]), body, 0.92 - 0.05 * body, 9)

    flat, pale = np.clip((noise(rng, 6) - 0.36) * 4, 0, 1), noise(rng, 5)              # Birch, 0.6 m: white, with dark dashes across
    dash = np.zeros((SIDE, SIDE))
    for _ in range(230):
        x, y, w, h = rng.integers(0, SIDE), rng.integers(0, SIDE), int(rng.uniform(14, 95)), int(rng.uniform(2, 7))
        ys, xs = np.mgrid[-h:h + 1, -w:w + 1]
        rows, columns = (y + ys) % SIDE, (x + xs) % SIDE
        dash[rows, columns] = np.maximum(dash[rows, columns], np.clip(1.4 * (1 - (xs / w) ** 2 - (ys / h) ** 2), 0, 1))
    save("birch", np.where(dash[..., None] > 0.35, (0.035, 0.03, 0.027), tone((0.4, 0.36, 0.3), (0.7, 0.67, 0.62), 0.6 * flat + 0.4 * pale)), 0.6 - 0.45 * dash + 0.1 * noise(rng, 256, 2), 0.7 + 0.2 * dash, 3)


if __name__ == "__main__":
    main()
