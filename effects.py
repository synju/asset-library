"""Fire, smoke, sparks and dust, for the engine: effects/*.efk and their pictures.
   ../neural-networks/drone-nn/.venv/bin/python effects.py [pictures]       (pictures: those anew too)
The files are in Effekseer's own format, as version 1.6 of its editor wrote them, which every later one still reads. So the editor
is not needed; what each number means is in Effekseer's code (engine/third_party/effekseer), in the order it reads them.
Up is y; a second has 60 steps."""
import os, struct, sys
import numpy as np

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "effects")
NONE, ALWAYS = 0x7ffffffe, 0x7fffffff
BLEND, ADD = 1, 2
SHINES, LIT = 0, 7
FACES, UPRIGHT, ALONG = 0, 1, 4                    # turns to the eye; the same, but stays upright; lies along the way it goes

def i(*v): return struct.pack(f"<{len(v)}i", *v)
def f(*v): return struct.pack(f"<{len(v)}f", *v)
def span(v): return f(*reversed(v)) if isinstance(v, tuple) else f(v, v)           # they want the most first
def spans(v):                                      # x, y, z, each one number or (least, most)
    low, high = zip(*[(p if isinstance(p, tuple) else (p, p)) for p in v]); return f(*high, *low)

def sort(picture, *, every, life, at=(0, 0, 0), speed=(0, 0, 0), pull=(0, 0, 0), size=1, grows=0, wide=1, high=1, foot=0.5, turned=0, turns=0,
         colours=((0, 1, 1, 1, 1),), solid=((0, 1), (1, 1)), strip=None, bright=1, over=BLEND, light=SHINES, faces=FACES, soft=0.1, many=ALWAYS, start=0, bumps=-1):
    """One kind of thing in an effect. every: steps between two; life: steps; size: m, and grows: m a step; speed: m a step; pull: a step more each step;
    foot: how much of it is under its middle; colours: (when, red, green, blue, how bright) as on a screen; solid: (when, how much);
    strip: (columns, rows, steps for each picture)."""
    own = lambda v: span(v)
    out = i(2, 1)                                  # a sprite, drawn; when, write puts between
    common = i(-1, *[-1] * 6, many, 1, 0, 0, 1, 0, 0) + i(*(reversed(life) if isinstance(life, tuple) else (life, life))) + own(every) + own(start)
    out += i(len(common)) + common
    move = i(*[-1] * 6) + spans(at) + spans(speed) + spans(pull)
    out += i(1, len(move)) + move + i(0)           # no forces
    if turned or turns: turn = i(*[-1] * 6) + spans((0, 0, turned)) + spans((0, 0, turns)) + spans((0, 0, 0)); out += i(1, len(turn)) + turn
    else: out += i(NONE)
    grow = own(size) + own(grows) + own(0); out += i(3, len(grow)) + grow
    out += i(0, 0) + spans((0, 0, 0))              # where they start: at
    out += f(0) + i(0, 0) + f(1, 3.4e38) + i(0, 0) + f(0)
    out += i(light) + f(bright) + i(picture, bumps, -1, -1, -1, -1, -1) + i(over)
    out += i(1, 1) * 7 + i(1, 0) + i(0, 0)         # smooth, not repeated; no fades: that is in solid
    if strip: across, down, step = strip; out += i(2) + f(0, 0, 1 / across, 1 / down) + i(step, across, down, 1, across * down - 1, 0, 1)
    else: out += i(0)
    out += i(0, 0) + f(0) + i(0, -1, 0, 0) + f(0) + i(0) + f(0) + i(0, 0)
    out += i(0, 0) + f(soft, 0.15, 0.05)           # softer where it meets something, and right before the eye
    out += i(2, 0, faces, 4, len(colours)) + b"".join(f(*c) for c in colours) + i(len(solid)) + b"".join(f(*s) for s in solid)
    x, low, top = wide / 2, -foot * high, (1 - foot) * high
    return out + i(0, 0) + f(-x, low, x, low, -x, top, x, top) + i(0, 0)

def write(name, pictures, sorts, bumps=()):
    names = lambda all_: i(len(all_)) + b"".join(i(len(n) + 1) + (n + "\0").encode("utf-16-le") for n in all_)
    head = b"SKFE" + i(1610) + names(pictures) + names(bumps) + i(0, 0, 0, 0, 0, 0, 0, 0, len(sorts), 0) + f(1) + i(-1, 0)
    with open(os.path.join(HERE, name + ".efk"), "wb") as file: file.write(head + i(-1, len(sorts)) + b"".join(one[:8] + i(k) + one[8:] for k, one in enumerate(sorts)))

# ---- the pictures ----------------------------------------------------------------------------------------------------------
def save(name, dots):
    from PIL import Image
    Image.fromarray((np.clip(dots, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA").save(os.path.join(HERE, name + ".png"), optimize=True)

def noise(h, w, cells, seed, octaves=4, tall=1):
    import torch
    dice = torch.Generator().manual_seed(seed); out = torch.zeros(1, 1, h, w); much = 1.0
    for k in range(octaves):
        n = cells * 2 ** k
        out += much * torch.nn.functional.interpolate(torch.rand(1, 1, n * tall, n, generator=dice) - 0.5, (h, w), mode="bicubic", align_corners=True); much *= 0.55
    return out[0, 0]

def flames(across=8, down=8, w=128, h=256, blend=16, seed=4):
    """Hot gas that streams upwards, ever faster, narrows as it does, and is torn into tongues by swirls that rise along with it."""
    import torch
    from torch.nn.functional import grid_sample, avg_pool2d
    ys, xs = torch.meshgrid(torch.linspace(-1, 1, h), torch.linspace(-1, 1, w), indexing="ij"); home = torch.stack((xs, ys), -1)[None]
    big, small = noise(2048, 512, 7, seed, 1, 4)[None, None], noise(2048, 512, 16, seed + 1, 2, 4)[None, None]
    def swirls(field, t, rise):                                        # from what turns around in it, so nothing piles up
        look = torch.stack((xs * 0.24, (ys * 0.24 - t * rise) / 4 + 0.9), -1)[None]
        n = grid_sample(field, look, mode="bicubic", padding_mode="reflection", align_corners=True)[0, 0]
        return (torch.roll(n, -1, 0) - torch.roll(n, 1, 0)) * h / 4, -(torch.roll(n, -1, 1) - torch.roll(n, 1, 1)) * w / 4
    heat = torch.zeros(1, 1, h, w); up = (ys + 1) / 2
    bed = torch.exp(-((xs / 0.5) ** 4)) * torch.exp(-((ys + 0.9) / 0.09) ** 2)                # row 0 is the lowest
    all_, many = [], across * down
    for step in range(120 + (many + blend) * 2):
        t = step * 0.01
        a, b = swirls(big, t, 0.55); c, d = swirls(small, t, 0.8); much = 0.25 + up
        vx = -0.55 * xs * (0.3 + heat[0, 0]) + much * (0.30 * a + 0.13 * c); vy = 0.75 + 0.9 * up ** 0.6 + much * (0.22 * b + 0.10 * d)
        from_ = home - torch.stack((vx, vy), -1)[None] * 0.025
        heat = grid_sample(heat, from_, mode="bicubic", align_corners=True).clamp(0, 1.25)
        lick = 0.75 + 0.45 * sum(torch.sin(xs * (4 + 5 * k) + t * (9 + 5 * k) * (-1) ** k + k * 1.7) for k in range(4)) / 2
        heat = torch.maximum(heat, (bed * lick.clamp(0.2, 1.2))[None, None])
        heat = heat + 0.12 * (avg_pool2d(heat, 3, 1, 1) - heat)               # hot gas spreads: no threads
        heat = (heat - 0.016 - 0.012 * up - 0.018 * (xs.abs() / 0.8) ** 2).clamp(0)
        if step >= 120 and step % 2 == 0: all_.append(heat[0, 0].clone())
    all_ = torch.stack(all_)
    for k in range(blend): s = (k + 0.5) / blend; all_[k] = all_[k] * s + all_[many + k] * (1 - s)           # the end runs into the start
    hot = (all_[:many] * torch.clamp((1 - xs.abs()) / 0.15, 0, 1) * torch.clamp((1 - ys) / 0.15, 0, 1) * torch.clamp((ys + 1) / 0.12, 0, 1)).numpy()
    keys = np.array([0, 0.12, 0.3, 0.55, 0.85, 1.2]); rows = np.array([[0.5, 0.05, 0], [0.75, 0.13, 0.02], [0.95, 0.36, 0.06], [1, 0.62, 0.17], [1, 0.83, 0.42], [1, 0.93, 0.68]])
    dots = np.stack([np.interp(hot, keys, rows[:, c]) for c in range(3)] + [np.clip(hot * 1.5, 0, 1) ** 1.35], -1)[:, ::-1]
    print("how much of it burns", float((hot > 0.12).mean()), "how high", [round(float((np.nonzero((one > 0.12).any(1))[0].max(initial=0) / h)), 2) for one in hot[::8]])
    save("flames", dots.reshape(down, across, h, w, 4).swapaxes(1, 2).reshape(down * h, across * w, 4))

def puffs(side=256):
    """Smoke or dust: four of them. Their bumps say which way each part faces."""
    ys, xs = np.mgrid[-1:1:side * 1j, -1:1:side * 1j]; rows, bumps = [], []
    for k in range(4):
        n = noise(side, side, 4, 10 + k, 5).numpy(); round_ = noise(side, side, 4, 10 + k, 3).numpy(); r = np.hypot(xs, ys)
        thick = np.clip((0.95 - r + n * 0.9) * 1.25, 0, 1) * np.clip((1 - r) * 3, 0, 1); thick = thick ** 1.7
        gy, gx = np.gradient(np.clip(1 - r, 0, 1) * 40 + round_ * 34); deep = np.sqrt(1 + gx ** 2 + gy ** 2)
        shade = 0.94 + 0.06 * np.clip(round_ * 2, -1, 1)
        rows.append(np.stack([shade, shade, shade, thick], -1)); bumps.append(np.stack([-gx / deep / 2 + 0.5, gy / deep / 2 + 0.5 + 0.18 * -ys, 1 / deep / 2 + 0.5, np.ones_like(n)], -1))
    square = lambda four: np.concatenate([np.concatenate(four[:2], 1), np.concatenate(four[2:], 1)], 0)
    save("puffs", square(rows)); save("puffs_bumps", square(bumps))

def spark(side=64):
    ys, xs = np.mgrid[-1:1:side * 1j, -1:1:side * 1j]; r = np.hypot(xs, ys)
    save("spark", np.stack([np.ones_like(r)] * 3 + [np.clip(1 - r, 0, 1) ** 2], -1))

# ---- the effects -----------------------------------------------------------------------------------------------------------
def effects():
    flames, puffs, dot = 0, 1, 2; pictures = ["flames.png", "puffs.png", "spark.png"]
    FALLS = -9.81 / 3600                           # m a step more each step
    one_of_four = (2, 2, ALWAYS)
    def smoke(at, much, grey, sand=(1, 1, 1), **more):
        how = dict(every=9, life=(200, 320), speed=((-0.0012, 0.0012), (0.0055, 0.0085), (-0.0012, 0.0012)), size=(0.18, 0.3), grows=(0.0022, 0.0034), turned=(-3.1, 3.1), turns=(-0.004, 0.004))
        return sort(puffs, **{**how, **more}, at=at, colours=((0, *(grey * c for c in sand), 1),), solid=((0, 0), (0.12, much), (0.45, 0.55 * much), (1, 0)), strip=one_of_four, light=LIT, bumps=0, soft=0.25)
    hot = ((0, 1, 0.93, 0.72, 1), (0.35, 1, 0.72, 0.3, 1), (0.75, 1, 0.4, 0.08, 1), (1, 0.7, 0.12, 0.02, 1))

    # A fire of about half a metre, on y = 0. Four or so flames at once, each some way round and into the strip, so it never looks the same twice.
    rise = ((0, 0), (0.25, 1), (0.7, 1), (1, 0))
    fire = [smoke(((-0.05, 0.05), (0.5, 0.65), (-0.05, 0.05)), 0.3, 0.6, every=12),
            sort(flames, every=16, life=(60, 84), at=((-0.07, 0.07), -0.02, (-0.07, 0.07)), size=(0.85, 1.1), wide=0.34, high=0.68, foot=0.045, solid=rise, strip=(8, 8, 2), over=ADD, faces=UPRIGHT, soft=0.04),
            sort(flames, every=26, life=(40, 60), at=((-0.13, 0.13), -0.02, (-0.13, 0.13)), size=(0.4, 0.62), wide=0.34, high=0.68, foot=0.045, solid=rise, strip=(8, 8, 2), over=ADD, faces=UPRIGHT, soft=0.04),
            sort(dot, every=(5, 22), life=(50, 130), at=((-0.1, 0.1), (0.1, 0.4), (-0.1, 0.1)), speed=((-0.003, 0.003), (0.008, 0.019), (-0.003, 0.003)), pull=((-0.00004, 0.00004), 0, (-0.00004, 0.00004)),
                 size=(0.005, 0.009), colours=hot, solid=((0, 1), (0.7, 1), (1, 0)), over=ADD, soft=0.01)]
    write("fire", pictures, fire, ["puffs_bumps.png"])

    write("smoke", pictures, [smoke(((-0.06, 0.06), 0.02, (-0.06, 0.06)), 0.8, 0.93), smoke(((-0.06, 0.06), 0.02, (-0.06, 0.06)), 0.8, 0.84, every=10, size=(0.1, 0.18))], ["puffs_bumps.png"])

    # As from metal on a grinding wheel, 0.9 m up: they fly in a fan and are pulled down.
    fly = dict(at=(0, 0.9, 0), pull=(0, FALLS, 0), colours=hot, over=ADD, faces=ALONG, soft=0.01)
    write("sparks", pictures, [sort(dot, every=0.5, life=(18, 42), speed=((0.03, 0.085), (-0.02, 0.028), (-0.016, 0.016)), size=(0.5, 1), wide=0.006, high=0.07, solid=((0, 1), (0.6, 0.9), (1, 0)), bright=2.5, **fly),
                               sort(dot, every=3, life=(20, 34), speed=((0.02, 0.05), (-0.01, 0.04), (-0.03, 0.03)), size=(0.4, 0.8), wide=0.005, high=0.04, solid=((0, 1), (1, 0)), bright=2.5, **fly),
                               sort(dot, every=2, life=(4, 7), at=(0, 0.9, 0), size=(0.025, 0.05), colours=((0, 1, 0.8, 0.5, 1),), solid=((0, 0), (0.3, 0.9), (1, 0)), over=ADD, bright=2, soft=0.05)])

    # Dust that was kicked up, low over the floor, and motes that hang in the air of a few metres around.
    air = lambda wide, low, high: ((-wide, wide), (low, high), (-wide, wide))
    write("dust", pictures, [smoke(air(0.9, 0.06, 0.25), 0.5, 1.0, (1, 0.93, 0.82), every=8, life=(300, 480), speed=((-0.0016, 0.0016), (0.0002, 0.0009), (-0.0016, 0.0016)), size=(0.35, 0.6), grows=(0.0006, 0.0014)),
                             sort(dot, every=0.8, life=(300, 600), at=air(1.8, 0.1, 2.2), speed=((-0.0006, 0.0006), (-0.0005, 0.0004), (-0.0006, 0.0006)), size=(0.004, 0.009), colours=((0, 0.95, 0.92, 0.86, 1),),
                                  solid=((0, 0), (0.2, 1), (0.8, 1), (1, 0)), light=LIT, soft=0.01)], ["puffs_bumps.png"])

if __name__ == "__main__":
    if "pictures" in sys.argv: flames(); puffs(); spark()
    effects(); print(sorted((n, os.path.getsize(os.path.join(HERE, n))) for n in os.listdir(HERE)))
