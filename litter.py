"""Light things that get knocked over and blown about in Play: empty cans, paper and plastic cups, packets, loose paper.
Every one is hollow or thin, so it weighs next to nothing; what it weighs and how it rolls is in WEIGHTS and live.py."""

import math

from mathutils import Matrix, Vector, noise

from bench_items import svg, words
from kit import art, dark_steel, model, plain
from looks import print_of

# Grams, one for each shape: an empty 330 ml can is about 13 g, a slim one 10 g, a paper cup 11 g with its lid 14 g, a party cup 8 g,
# an empty crisp packet 4 g, a sheet of A4 at 80 g/m2 5 g.
WEIGHTS = {"Drink can": (13, 13, 10, 13, 13), "Cup": (14, 8, 14, 8), "Packet": (4, 4, 2, 18), "Loose paper": (5, 5, 5, 1)}


def tin(): return plain("can metal", (0.72, 0.73, 0.74), 0.24, 1.0)


def lying(m, radius):
    """What is drawn from now on lies on its side along x, on the ground."""
    m.place = Matrix.Translation((0, 0, radius)) @ Matrix.Rotation(math.radians(90), 4, "Y") @ Matrix.Rotation(math.radians(m.rng.uniform(0, 360)), 4, "Z")


def can_print(name, back, second, ink, big, small, shape):
    """Goes all the way round, so the name is on it twice."""
    one = "".join((f'<g transform="translate({x} 0)">' + shape + words(130, 150, 54 if len(big) < 6 else 42, big, ink, 900) + words(130, 180, 16, small, ink, 600)
                   + words(130, 312, 13, "330 ml", ink, 500) + "</g>") for x in (0, 260))
    lines = "".join(f'<rect x="{238 + k * 3.1}" y="225" width="{1 + k * 7 % 3 * 0.7:.1f}" height="44" fill="#111"/>' for k in range(13))
    return print_of("can", name, svg(520, 340, f'<rect width="520" height="340" fill="{back}"/><rect y="296" width="520" height="44" fill="{second}"/><rect width="520" height="16" fill="{second}"/>'
                    + one + f'<rect x="234" y="221" width="48" height="60" fill="#f4f2ea"/>{lines}'), width=1024, rough=0.22, coat=0.5)


CANS = (("can RUSH", "#b3141a", "#7d0b10", "#fff4e6", "RUSH", "COLA", '<path d="M10 205C70 175 190 235 250 200V218C190 253 70 193 10 223Z" fill="#fff4e6"/>'),
        ("can LIMO", "#1d7f3c", "#e9d21c", "#ffffff", "LIMO", "LEMON &amp; LIME", '<circle cx="130" cy="70" r="34" fill="#e9d21c"/><path d="M130 40V100M100 70H160M109 49L151 91M151 49L109 91" stroke="#1d7f3c" stroke-width="4"/>'),
        ("can VOLT", "#15171c", "#2fd0e0", "#2fd0e0", "VOLT", "ENERGY", '<path d="M145 30L100 92H126L112 128L162 62H134Z" fill="#2fd0e0"/>'),
        ("can SUNDOWN", "#e8751a", "#f7c948", "#fffaf0", "SUNDOWN", "ORANGE", '<circle cx="130" cy="82" r="40" fill="#f7c948"/>'),
        ("can KAROO", "#d8d4c8", "#28406b", "#28406b", "KAROO", "LAGER", '<path d="M50 100L90 55L115 82L150 40L210 100Z" fill="#28406b"/>'))
PRINTED = {}


def printed(name):
    """Drawn when it is first used."""
    from looks import PRINTS
    text, settings = PRINTS["can"][name]
    return art(name, text, **settings)


for one_ in CANS:
    can_print(*one_)


def can(m, name, r=0.0331, h=0.1152):
    metal, neck = tin(), r - 0.0066
    m.lathe([(0, 0.010), (r * 0.5, 0.0072), (r * 0.69, 0.0012), (r * 0.715, 0), (r * 0.745, 0.0008), (r * 0.84, 0.006), (r - 0.0008, 0.0118), (r, 0.0145)], (0, 0, 0), metal, 56, caps=False)
    m.lathe([(r, 0.0145), (r, h - 0.019), (r - 0.0008, h - 0.0155)], (0, 0, 0), printed(name), 56, wrap=True, caps=False)
    m.lathe([(r - 0.0008, h - 0.0155), (neck + 0.0015, h - 0.0055), (neck + 0.0002, h - 0.0032), (neck + 0.0009, h - 0.0008), (neck, h), (neck - 0.0011, h - 0.0008), (neck - 0.0017, h - 0.0062),
             (neck - 0.0032, h - 0.0065), (neck - 0.0042, h - 0.0048), (0, h - 0.0046)], (0, 0, 0), metal, 56, caps=False)
    dark, top = plain("dark hole", (0.004, 0.004, 0.004), 0.9), h - 0.0046
    m.shape([(0.0085 * math.cos(a), 0.0065 * math.sin(a)) for a in (k * math.pi / 10 for k in range(20))], 0.0003, (0, 0.0125, top), dark, bevel=0)
    m.shape([((0.0075 if math.sin(a) < 0 else 0.0062) * math.cos(a), 0.0125 * math.sin(a)) for a in (k * math.pi / 12 for k in range(24))], 0.0009, (0, -0.005, top + 0.0009), metal, bevel=0.0003)
    m.rod(0.0021, 0.0022, (0, 0.0015, top), metal, sides=12, bevel=0.0005)
    m.shape([(0.0042 * math.cos(a), 0.0034 * math.sin(a)) for a in (k * math.pi / 8 for k in range(16))], 0.0002, (0, -0.0115, top + 0.0018), dark_steel(), bevel=0)


def crushed(m, r, h):
    """Stood on: flatter in the middle, creased, one end leaning in. In the can's own place, before it is laid down."""
    back = m.place.inverted()
    for spot in m.whole.verts:
        p = back @ spot.co
        t, a = p.z / h, math.atan2(p.y, p.x)
        much = math.exp(-((t - 0.5) / 0.24) ** 2)
        crease = 0.5 + 0.5 * math.cos(3 * a + 9 * t)
        p.y *= 1 - 0.68 * much
        p.x *= 1 + 0.24 * much
        far = math.hypot(p.x, p.y)
        if far > r * 0.6:
            p.x -= p.x / far * 0.0075 * much * crease
            p.y -= p.y / far * 0.0075 * much * crease
        p.y += 0.012 * (t - 0.5) * abs(t - 0.5) * 4 + 0.004 * math.sin(7 * t)
        p.z -= 0.012 * much * (t - 0.5) + 0.17 * h * t * (0.55 + 0.45 * math.cos(a))
        spot.co = m.place @ p


@model("Drink can", 5, "bench")
def drink_can(m, v):
    r, h = (0.0331, 0.1152) if v != 2 else (0.0265, 0.134)
    if v > 2:
        lying(m, r)
    can(m, ("can RUSH", "can LIMO", "can VOLT", "can SUNDOWN", "can KAROO")[v], r, h)
    if v == 4:
        crushed(m, r, h)
        m.place = Matrix.Identity(4)
        m.rest()


def paper(): return plain("paper cup", (0.78, 0.76, 0.71), 0.55)


@model("Cup", 4, "bench")
def cup(m, v):
    if v in (0, 2):                               # coffee to go, with its lid
        low, high, h = 0.029, 0.0405, 0.108
        if v == 2:
            tilt = math.atan2(high + 0.003 - low, h + 0.006)
            m.place = Matrix.Rotation(math.radians(90) - 0.0, 4, "Y")
        sleeve = art("cup print", svg(400, 200, '<rect width="400" height="200" fill="#e9e4d6"/><rect y="70" width="400" height="86" fill="#5b3a24"/>' + "".join(
            f'<g transform="translate({x} 0)">' + words(100, 122, 30, "BEAN &amp; GONE", "#e9e4d6", 900) + words(100, 142, 12, "careful, hot", "#e9e4d6", 500) + "</g>" for x in (0, 200))), width=1024, rough=0.55)
        m.lathe([(0, 0.004), (low - 0.001, 0.004), (low, 0)], (0, 0, 0), paper(), 48, caps=False)
        m.lathe([(low, 0), (high, h)], (0, 0, 0), sleeve, 48, wrap=True, caps=False)
        lid = plain("cup lid", (0.03, 0.03, 0.032), 0.32)
        m.lathe([(high + 0.0002, h - 0.007), (high + 0.0026, h - 0.006), (high + 0.0028, h + 0.001), (high + 0.0008, h + 0.003), (high - 0.002, h + 0.0085), (high - 0.004, h + 0.0092),
                 (high - 0.0056, h + 0.0075), (high - 0.007, h + 0.004), (0, h + 0.004)], (0, 0, 0), lid, 48, caps=False)
        m.box((0.011, 0.0032, 0.0004), (0, high - 0.0042, h + 0.0091), plain("dark hole", (0.004, 0.004, 0.004), 0.9), 0)
    else:                                         # a party cup, open
        low, high, h = 0.0285, 0.0465, 0.118
        if v == 3:
            m.place = Matrix.Rotation(math.radians(90), 4, "Y")
        colour = plain("cup plastic", ((0.5, 0.02, 0.018), (0.03, 0.13, 0.42))[v == 3], 0.3, coat=0.3)
        steps = [(low, 0.0), (low + 0.0045, 0.03), (low + 0.0053, 0.031), (low + 0.0095, 0.062), (low + 0.0103, 0.063), (high - 0.001, h - 0.004)]
        m.lathe([(0, 0.005), (low - 0.002, 0.005), (low - 0.001, 0.0005), *steps, (high + 0.0014, h - 0.0036), (high + 0.0022, h - 0.0018), (high + 0.0014, h), (high - 0.0002, h - 0.0004)], (0, 0, 0), colour, 56, caps=False)
        m.lathe([(high - 0.0002, h - 0.0004), *[(r - 0.0009, z) for r, z in reversed(steps[1:])], (low - 0.0006, 0.0062), (0, 0.0062)], (0, 0, 0), plain("cup inside", (0.7, 0.69, 0.66), 0.35), 56, caps=False)
    if v > 1:                                     # until it lies on its side, wide end and all
        m.place = Matrix.Identity(4)
        m.rest()


def sheet_of(m, wide, high, across, up, lift, front, back, thick=0.0003):
    """A thin sheet. lift(x, y): how high it is there, or the whole spot (x, y, z)."""
    spots, uv = [], []
    for j in range(up + 1):
        for i in range(across + 1):
            x, y = (i / across - 0.5) * wide, (j / up - 0.5) * high
            z = lift(x, y)
            spots.append(tuple(z) if isinstance(z, (tuple, Vector)) else (x, y, z))
            uv.append((i / across, j / up))
    tri = [t for j in range(up) for i in range(across) for a in (j * (across + 1) + i,) for t in ((a, a + 1, a + across + 2), (a, a + across + 2, a + across + 1))]
    lowest = min(s[2] for s in spots)
    spots = [(x, y, z - lowest + thick) for x, y, z in spots]
    m.skin(spots, tri, front, uv)
    m.skin([(x, y, z - thick) for x, y, z in spots], [t[::-1] for t in tri], back, uv)


@model("Packet", 4, "bench")
def packet(m, v):
    foil = plain("foil inside", (0.7, 0.7, 0.71), 0.3, 0.9)
    if v < 2:                                     # crisps, empty: some air is left in it
        back, ink, big, small, wave = (("#c8261c", "#ffe9a8", "CRUNCH", "SALT &amp; VINEGAR", "#f0b51e"), ("#1f4f9a", "#ffffff", "ZIGGY'S", "CHEESE PUFFS", "#f08a1e"))[v]
        front = art(f"packet {big.strip(chr(39)).lower().replace(chr(39), '')}", svg(300, 400, f'<rect width="300" height="400" fill="{back}"/><path d="M0 250C80 200 220 300 300 240V400H0Z" fill="{wave}"/>'
                    + words(150, 150, 58, big, ink, 900) + words(150, 185, 20, small, ink, 700) + "".join(f'<ellipse cx="{70 + k * 42}" cy="{300 + 22 * math.sin(k * 2.1):.0f}" rx="30" ry="19" fill="#f3cf73" stroke="#c98f2c" stroke-width="3" transform="rotate({k * 37 % 60 - 30} {70 + k * 42} 300)"/>' for k in range(5))
                    + words(150, 385, 14, "36 g", ink, 600)), width=768, rough=0.28, coat=0.4)
        w, h, seed = 0.15, 0.2, 3.1 * v

        def puff(x, y, side):
            u, t = abs(2 * x / w), abs(2 * y / h)
            full = max(1 - u ** 3, 0) ** 0.6 * max(1 - (t / 0.93) ** 4, 0) ** 0.7 if t < 0.93 else 0.0
            creases = noise.fractal(Vector((x * 26 + seed, y * 26, side * 3.0)), 0.9, 2.1, 3) + 0.7 * abs(noise.noise(Vector((x * 60, y * 22 + seed, side))))
            ends = 0.0009 * math.sin(x * 900) * (t > 0.93)
            return side * (0.0004 + 0.015 * full * (1 + 0.1 * side)) + 0.0062 * creases * min(full * 3, 1) + ends + 0.011 * noise.noise(Vector((x * 9 + seed, y * 9, 0)))
        for side, material in ((1, front), (-1, foil)):
            spots = [((i / 40 - 0.5) * w * (1 - 0.05 * (1 - abs(2 * j / 54 - 1) ** 2)), (j / 54 - 0.5) * h, 0) for j in range(55) for i in range(41)]
            spots = [(x, y, puff(x, y, side)) for x, y, _ in spots]
            tri = [t for j in range(54) for i in range(40) for a in (j * 41 + i,) for t in ((a, a + 1, a + 42), (a, a + 42, a + 41))]
            m.skin(spots, tri if side > 0 else [t[::-1] for t in tri], material, [(i / 40, j / 54) for j in range(55) for i in range(41)])
        low = min(p.co.z for p in m.whole.verts)
        for p in m.whole.verts:
            p.co.z -= low
    elif v == 2:                                  # a chocolate wrapper, torn open
        front = art("wrapper", svg(400, 260, '<rect width="400" height="260" fill="#4a1f63"/><rect y="150" width="400" height="26" fill="#e7b73c"/>' + words(200, 120, 62, "DUSK", "#e7b73c", 900) + words(200, 215, 22, "milk chocolate", "#f4ead2", 600)), width=768, rough=0.3, coat=0.4)

        def curled(x, y):
            a = x / 0.032
            return (0.026 * math.sin(a) * (1 + 0.15 * a * a * 0.2), y + 0.004 * noise.noise(Vector((x * 40, y * 30, 1))), 0.03 * (1 - math.cos(a)) + 0.004 * noise.fractal(Vector((x * 50, y * 40, 2)), 0.9, 2, 3))
        sheet_of(m, 0.105, 0.15, 34, 44, curled, foil, front)
    else:                                         # a small carton that something came in, one end open
        front = art("carton print", svg(300, 200, '<rect width="300" height="200" fill="#e8e6de"/><rect width="300" height="54" fill="#0f6a70"/>' + words(150, 38, 28, "LUMEN", "#fff", 900) + words(150, 110, 20, "LED BULB  E27", "#22333a", 700) + words(150, 140, 15, "9 W  806 lm  2700 K", "#22333a", 500)), width=768, rough=0.5)
        card, inside, w, d, h, t = plain("carton card", (0.72, 0.7, 0.64), 0.6), plain("carton inside", (0.42, 0.34, 0.24), 0.75), 0.115, 0.062, 0.062, 0.0007
        m.box((w, d, t), (0, 0, 0), card, 0)
        m.box((w, d, t), (0, 0, h - t), card, 0)
        m.card(w, d, (0, 0, h + 0.0002), front, (0, 0, 0))
        for s in (-1, 1):
            m.box((w, t, h - 2 * t), (0, s * (d - t) / 2, t), card, 0)
            m.card(w, h, (0, s * (d / 2 + 0.0002), h / 2), front, (90, 0, 0 if s < 0 else 180))
        m.box((t, d - 2 * t, h - 2 * t), (w / 2 - t, 0, t), card, 0)
        m.box((t, d - 0.004, 0.045), (-w / 2 - 0.018, 0, h - 0.033), inside, 0, turn=(0, 38, 0))
        for s in (-1, 1):
            m.box((0.024, t, h - 0.008), (-w / 2 - 0.0095, s * (d / 2 + 0.004), 0.004), inside, 0, turn=(0, 0, -s * 28))


def writing(name, lined):
    rng, text = __import__("random").Random(name), ""
    if lined:                                     # notes by hand
        text = "".join(f'<path d="M0 {y}H210" stroke="#9db7d6" stroke-width="0.35"/>' for y in range(30, 290, 8)) + '<path d="M24 0V297" stroke="#d98a8a" stroke-width="0.4"/>'
        for y in range(36, 200, 8):
            x, path = 28.0, ""
            while x < rng.uniform(120, 195):
                path += f"M{x:.1f} {y}" + "".join(f"q{rng.uniform(0.5, 1.4):.1f} {-rng.uniform(1.5, 4.5):.1f} {rng.uniform(1.4, 2.4):.1f} {rng.uniform(-0.4, 0.4):.1f}" for _ in range(rng.randint(2, 6)))
                x += rng.uniform(9, 19)
            text += f'<path d="{path}" fill="none" stroke="#1c2f6e" stroke-width="0.55"/>'
    else:                                         # a delivery note
        text = words(76, 32, 13, "DELIVERY NOTE", "#1a1a1a", 800) + '<path d="M15 40H195M15 230H195" stroke="#222" stroke-width="0.6"/>'
        for y in range(52, 226, 7):
            text += f'<rect x="15" y="{y}" width="{rng.uniform(40, 95):.0f}" height="2.2" fill="#444"/><rect x="135" y="{y}" width="{rng.uniform(8, 18):.0f}" height="2.2" fill="#444"/><rect x="172" y="{y}" width="20" height="2.2" fill="#444"/>'
        text += '<circle cx="160" cy="255" r="17" fill="none" stroke="#b02a2a" stroke-width="1.4"/>' + words(160, 258, 8, "PAID", "#b02a2a", 800)
    return art(name, svg(210, 297, f'<rect width="210" height="297" fill="#efece2"/>{text}'), width=1024, rough=0.8)


@model("Loose paper", 4, "bench")
def loose_paper(m, v):
    white = plain("paper", (0.74, 0.73, 0.69), 0.85)
    if v < 3 and v != 2:                          # a sheet that does not lie quite flat
        front = writing(("loose note", "loose delivery")[v], v == 0)
        n = 5.0 * v
        sheet_of(m, 0.21, 0.297, 30, 42, lambda x, y: 0.0045 * noise.noise(Vector((x * 7 + n, y * 6, n))) + 0.022 * max((x + y) / 0.25 - 0.55, 0) ** 2 + 0.012 * max((-x + 0.6 * y) / 0.19 - 0.5, 0) ** 2, front, white)
    elif v == 2:                                  # a ball of it
        import bmesh
        part = bmesh.new()
        bmesh.ops.create_icosphere(part, subdivisions=5, radius=0.031)
        flats = [(Vector([m.rng.gauss(0, 1) for _ in range(3)]).normalized(), m.rng.uniform(0.023, 0.031)) for _ in range(34)]
        for spot in part.verts:                   # flat pieces that meet in folds, with sharp creases pressed in
            way = spot.co.normalized()
            far = min([far / way.dot(flat) for flat, far in flats if way.dot(flat) > 0.3] + [0.036])
            creases = abs(noise.noise(way * 3.1 + Vector((4, 1, 2)))) ** 0.6 + 0.5 * abs(noise.noise(way * 7.0 + Vector((1, 7, 2)))) ** 0.6
            spot.co = way * (far - 0.0035 + 0.0085 * (creases - 0.45))
        low = min(spot.co.z for spot in part.verts)
        for spot in part.verts:
            spot.co.z -= low
        m._add(part, plain("crumpled paper", (0.74, 0.73, 0.68), 0.85), Matrix.Identity(4))
        for face in m.whole.faces:
            face.smooth = False
    else:                                         # a till slip, still curled from the roll
        text = words(28, 14, 5, "CORNER HARDWARE", "#333", 800) + "".join(f'<rect x="4" y="{y}" width="{18 + y * 13 % 15}" height="1.8" fill="#555"/><rect x="44" y="{y}" width="8" height="1.8" fill="#555"/>' for y in range(24, 100, 5)) + words(28, 114, 7, "THANK YOU", "#333", 700)
        front = art("till slip", svg(57, 130, f'<rect width="57" height="130" fill="#f0eee6"/>{text}'), width=512, rough=0.6)
        sheet_of(m, 0.057, 0.13, 10, 50, lambda x, y: (x, 0.048 * math.sin(y / 0.048), 0.048 * (1 - math.cos(y / 0.048))), front, white, 0.0002)
