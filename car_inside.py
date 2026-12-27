"""What is inside the cars of cars.py: dashboard, dials, steering wheel, gears, pedals, door cards with winders or window switches, seats and belts.

Coordinates as in bodies.py: x runs from the nose back, y to the right (the driver sits there), z up. Material names start with "cabin", so no mud gets on them.
"""

import math

import numpy as np
from mathutils import Matrix

from bench_items import svg, words
from kit import art, plain, scan

OLD = "classic", "saloon", "wagon", "field", "cruiser", "single cab"
AUTO = "executive", "suv", "explorer", "large", "muscle"
LEATHER = "executive", "large", "explorer", "coupe", "muscle", "rear engine", "roadster", "sport cab"


def soft(): return scan("car_leather", 0.17, tint=(0.075, 0.075, 0.078), bump=1.3, family="cabin top")
def hard(): return scan("car_plastic", 0.18, tint=(0.085, 0.085, 0.089), family="cabin plastic")
def shiny(): return plain("cabin gloss", (0.01, 0.01, 0.011), 0.14, coat=0.6)
def silver(): return plain("cabin silver", (0.42, 0.42, 0.43), 0.34, 0.7)
def bright(): return plain("cabin chrome", (0.72, 0.73, 0.74), 0.12, 1.0)
def hole(): return plain("cabin dark", (0.007, 0.007, 0.007), 0.9)
def cloth(): return scan("denim_fabric", 0.3, saturation=0.05, value=0.42, family="cabin cloth")
def carpet(): return scan("car_carpet", 0.3, tint=(0.085, 0.085, 0.088), family="cabin carpet")
def leather(): return scan("car_leather", 0.17, tint=(0.06, 0.06, 0.063), bump=1.2, family="cabin leather")
def holes(): return scan("car_holes", 0.24, tint=(0.06, 0.06, 0.063), family="cabin leather holes")
def thread(): return plain("cabin thread", (0.42, 0.41, 0.38), 0.7)
def rubber(): return scan("car_plastic", 0.18, tint=(0.032, 0.032, 0.034), rough=0.8, family="cabin rubber")


def grid(m, put, points, material, close=False):
    """points: rows of places next to each other, (n, k, 3)."""
    n, k = points.shape[:2]
    i, j = (q.ravel() for q in np.meshgrid(np.arange(n - 1), np.arange(k - 1 + close), indexing="ij"))
    a, b = i * k + j, i * k + (j + 1) % k
    put(points.reshape(-1, 3), np.concatenate((np.column_stack((a, a + k, b + k)), np.column_stack((a, b + k, b)))), material)


def flat(at, tilt=0.0, turn=0.0):
    """A plane that looks at someone who sits behind it: x to their right, y up, z towards them. tilt: how far it looks up, turn: to the left, degrees."""
    c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    where = Matrix(((0, -s, c, at[0]), (1, 0, 0, at[1]), (0, c, s, at[2]), (0, 0, 0, 1)))
    return where @ Matrix.Rotation(math.radians(turn), 4, "Y")


def dials(old, name):
    """The instruments: a speedometer and a rev counter, with small ones."""
    def one(x, y, r, top, step, red):
        out = [f'<circle cx="{x}" cy="{y}" r="{r}" fill="#0b0b0c" stroke="#8d8f92" stroke-width="3"/>']
        n = round(top / step)
        for k in range(n * 2 + 1):
            a = math.radians(135 + 270 * k / (2 * n))
            big = k % 2 == 0
            c, s = math.cos(a), math.sin(a)
            hue = "#d33" if red and k / 2 / n > 0.8 else "#eee"
            out.append(f'<line x1="{x + c * r * 0.93:.1f}" y1="{y + s * r * 0.93:.1f}" x2="{x + c * r * (0.8 if big else 0.86):.1f}" y2="{y + s * r * (0.8 if big else 0.86):.1f}" stroke="{hue}" stroke-width="{4 if big else 2}"/>')
            if big:
                out.append(words(round(x + c * r * 0.63, 1), round(y + s * r * 0.63 + 7, 1), 19, str(round(step * k / 2)), hue, 400))
        a = math.radians(135)
        out.append(f'<line x1="{x}" y1="{y}" x2="{x + math.cos(a) * r * 0.78:.1f}" y2="{y + math.sin(a) * r * 0.78:.1f}" stroke="#e5532d" stroke-width="5"/><circle cx="{x}" cy="{y}" r="{r * 0.13:.1f}" fill="#222"/>')
        return "".join(out)
    middle = ('<rect x="262" y="60" width="116" height="110" rx="6" fill="#152238"/>' + words(320, 100, 22, "22 °C", "#cfe2f5", 400) + words(320, 132, 20, "84 512 km", "#cfe2f5", 400) + words(320, 160, 20, "P", "#cfe2f5")
              if not old else one(320, 78, 46, 4, 2, False) + one(320, 178, 46, 4, 2, True))
    return art(f"cabin dials {name}", svg(640, 250, '<rect width="640" height="250" rx="30" fill="#050506"/>' + one(135, 125, 108, 8, 1, True) + one(505, 125, 108, 220, 20, False) + middle), rough=0.2, coat=0.5)


def screen(name):
    tiles = "".join(f'<rect x="{24 + 122 * (k % 4)}" y="{70 + 100 * (k // 4)}" width="104" height="82" rx="12" fill="{hue}"/><circle cx="{76 + 122 * (k % 4)}" cy="{111 + 100 * (k // 4)}" r="19" fill="none" stroke="#e8eef4" stroke-width="5"/>'
                    for k, hue in enumerate(("#24507a", "#2f6b52", "#6b4a2f", "#59336b", "#7a2f36", "#37506b", "#4d5d2c", "#33363c")))
    return art(f"cabin screen {name}", svg(520, 290, '<rect width="520" height="290" fill="#0c1118"/>' + words(70, 44, 26, "09:41", "#dfe7ee") + words(455, 44, 22, "FM 94.7", "#9fb0bf", 400) + tiles), rough=0.12, coat=0.6)


def radio():
    keys = "".join(f'<rect x="{120 + 48 * k}" y="78" width="40" height="22" rx="3" fill="#2a2a2c"/>' + words(140 + 48 * k, 95, 15, str(k + 1), "#d8d8d2", 400) for k in range(6))
    return art("cabin radio", svg(520, 120, '<rect width="520" height="120" rx="6" fill="#101011"/><rect x="120" y="16" width="280" height="50" rx="4" fill="#1d2b1a"/>' + words(260, 52, 34, "98.2 FM", "#9ad27c") + keys), rough=0.35)


def gate(auto):
    if auto:
        return art("cabin gears auto", svg(60, 200, '<rect width="60" height="200" rx="8" fill="#0c0c0d"/>' + "".join(words(30, 40 + 45 * k, 30, one, "#f08a3c" if k == 0 else "#d8d8d8") for k, one in enumerate("PRND"))), rough=0.3)
    return art("cabin gears", svg(200, 200, '<circle cx="100" cy="100" r="98" fill="#141415"/><path d="M55 65V135M100 65V135M145 65V135M55 100H145" stroke="#e4e4e0" stroke-width="6" fill="none"/>'
                                  + "".join(words(x, y, 30, one, "#e4e4e0") for x, y, one in ((55, 55, "1"), (55, 165, "2"), (100, 55, "3"), (100, 165, "4"), (145, 55, "5"), (145, 165, "R")))), rough=0.25, coat=0.5)


def cushion(m, put, place, wide, high, thick, sides, middle, bolster=0.03, rows=4):
    """A piece of a seat in the plane place: x across, y up, z towards who sits on it. The middle of its lower edge is at the origin."""
    n, k = (19, 17) if m.detail else (5, 4)
    u, v = np.meshgrid(np.concatenate((np.linspace(-1, -0.62, n // 3), np.linspace(-0.6, 0.6, n - 2 * (n // 3)), np.linspace(0.62, 1, n // 3))), np.linspace(-1, 1, k))
    round_ = (np.clip(1 - np.abs(u) ** 7, 0, 1) * np.clip(1 - np.abs(v) ** 9, 0, 1)) ** 0.4
    t = np.clip((np.abs(u) - 0.55) / 0.25, 0, 1)
    z = thick * round_ + bolster * t * t * (3 - 2 * t) * round_ - 0.012 * np.exp(-((np.abs(u) - 0.61) / 0.03) ** 2)
    if rows:                                      # seams across the middle
        z -= 0.006 * np.exp(-((((v + 1) * rows / 2 + 0.5) % 1 - 0.5) / 0.09) ** 2) * (np.abs(u) < 0.62) * (np.abs(v) < 0.9)
    p = np.stack((u * wide / 2 * (1 - 0.04 * v), (v + 1) * high / 2, z), -1)
    turn, move = np.array(place.to_3x3()), np.array(place.translation)
    p = p @ turn.T + move
    a, b = n // 3, n - n // 3
    grid(m, put, p[:, a - 1:b + 1], middle)
    grid(m, put, p[:, :a], sides)
    grid(m, put, p[:, b:], sides)
    if m.detail:                                  # sewn along both sides of the middle
        for s in (-1, 1):
            for t in np.linspace(-0.88, 0.86, 44):
                q = np.array([(s * 0.655 * wide / 2 * (1 - 0.04 * w), (w + 1) * high / 2, float(np.interp(w, v[:, 0], z[:, np.argmin(np.abs(u[0] - s * 0.655))])) + 0.0012) for w in (t, t + 0.024)]) @ turn.T + move
                m.tube([tuple(e) for e in q], 0.0008, thread(), 4, smooth=False)
    back = np.stack((u * wide / 2 * (1 - 0.04 * v), (v + 1) * high / 2, -0.35 * thick * round_), -1)[:, ::-1] @ turn.T + move
    grid(m, put, back[:, ::3] if m.detail else back, sides)


def seat(m, put, x, y, floor, wide, side, middle, head=True, belt=1, low=0.0):
    """x: where its back begins, floor: how high one sits."""
    from cars import blob, body_free
    cushion(m, put, Matrix.Translation((x + 0.06, y, floor)) @ Matrix(((0, -1, 0, 0), (1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))) @ Matrix.Rotation(math.radians(7), 4, "X"), wide, 0.52, 0.085, side, middle, 0.028)
    back = Matrix.Translation((x + 0.13, y, floor + 0.04)) @ Matrix(((0, math.sin(0.33), -math.cos(0.33), 0), (-1, 0, 0, 0), (0, math.cos(0.33), math.sin(0.33), 0), (0, 0, 0, 1)))
    cushion(m, put, back, wide * 0.97, 0.6 - low, 0.075, side, middle, 0.045, 5)
    if head:
        blob(m, body_free, np.array((x + 0.33 - low * 0.33, y, floor + 0.73 - low)), (0.05, 0.13, 0.08), side, 3.4)
        for s in (-1, 1):
            m.rod(0.006, 0.1, (x + 0.33 - low * 0.33, y + s * 0.05, floor + 0.6 - low), bright(), sides=8)
    if belt and m.detail:
        m.box((0.03, 0.022, 0.05), (x - 0.02, y - belt * (wide / 2 + 0.015), floor + 0.03), plain("cabin buckle", (0.55, 0.02, 0.015), 0.35), 0.004)
        m.box((0.022, 0.012, 0.14), (x - 0.02, y - belt * (wide / 2 + 0.015), floor - 0.1), hole(), 0.002)


def steering(m, put, at, old, deep=26):
    from cars import blob, body_free
    base = m.place
    m.place = base @ flat(at, deep)
    r = 0.195 if old else 0.182
    m.tube([(r * math.cos(a), r * math.sin(a) * (1 if old else 0.97), 0) for a in np.linspace(0, 2 * math.pi, 41)], 0.0095 if old else 0.0155, rubber() if old else leather(), 10, smooth=False)
    m.rod(0.036, 0.16, (0, 0, -0.16), hard(), top=0.03, sides=18)
    if m.detail and not old:                      # sewn along the inside
        for a in np.linspace(0, 2 * math.pi, 110, endpoint=False):
            m.tube([((r - 0.0152) * math.cos(a + d), (r - 0.0152) * 0.99 * math.sin(a + d), z) for d, z in ((-0.012, 0.0035), (0.012, 0.0075))], 0.0007, thread(), 4, smooth=False)
    if old:                                       # two flat spokes and a padded bar
        blob(m, body_free, np.array((0, -0.012, -0.012)), (0.085, 0.045, 0.026), hard(), 4)
        for s in (-1, 1):
            m.box((r - 0.06, 0.028, 0.008), (s * (0.06 + (r - 0.06) / 2), -0.012, -0.022), hard(), 0.003, turn=(0, -s * 8, 0))
        m.lathe([(0.018, 0.012), (0.017, 0.016), (0, 0.0165)], (0, -0.012, 0), silver(), sides=20, caps=False)
    else:
        blob(m, body_free, np.array((0, -0.01, -0.014)), (0.072, 0.064, 0.03), hard(), 3.4)
        for s in (-1, 1):
            m.box((r - 0.055, 0.046, 0.013), (s * (0.05 + (r - 0.055) / 2), 0.008, -0.02), hard(), 0.005)
            m.box((0.036, 0.04, 0.005), (s * 0.103, 0.01, -0.008), shiny(), 0.003)
            for j in (-0.012, 0.0, 0.012):
                m.box((0.026, 0.008, 0.003), (s * 0.103, 0.01 + j, -0.0035), hard(), 0.001)
            m.tube([(s * 0.128, 0.03, -0.012), (s * 0.122, 0.0, -0.01), (s * 0.13, -0.014, -0.012)], 0.0035, silver(), 6)
        m.box((0.052, r - 0.055, 0.013), (0, -0.045 - (r - 0.055) / 2, -0.02), hard(), 0.005)
        m.box((0.024, r - 0.085, 0.004), (0, -0.058 - (r - 0.085) / 2, -0.007), silver(), 0.002)
        m.lathe([(0.02, 0.013), (0.019, 0.0175), (0, 0.018)], (0, -0.006, 0), silver(), sides=20, caps=False)
    for s in (-1, 1):                             # stalks for lights and wipers
        m.tube([(s * 0.03, 0.0, -0.075), (s * 0.12, 0.012, -0.062), (s * 0.165, 0.016, -0.055)], 0.0055, hard(), 8)
        m.rod(0.0085, 0.045, (s * 0.15, 0.0155, -0.057), hard(), "x", sides=10)
    m.rod(0.006, 0.02, (0.05, -0.03, -0.09), silver(), "x", sides=10)
    m.place = base


def vent(m, x, y, wide, high):
    """In a flat() plane."""
    m.box((wide + 0.014, high + 0.014, 0.006), (x, y, -0.002), silver(), 0.004)
    m.box((wide, high, 0.003), (x, y, 0.0025), hole(), 0.001)
    for k in range(4):
        m.box((wide - 0.004, 0.0035, 0.007), (x, y + ((k + 0.5) / 4 - 0.5) * high, 0.002), hard(), 0.001, turn=(-25, 0, 0))
    m.box((0.004, high - 0.004, 0.008), (x + wide * 0.12, y, 0.002), hard(), 0.001)


def knob(m, x, y, r, z=0.0):
    m.lathe([(r * 1.25, z), (r * 1.25, z + 0.002), (r * 1.05, z + 0.003), (r, z + 0.02), (r * 0.88, z + 0.023), (0, z + 0.0235)], (x, y, 0), hard(), sides=22, caps=False)
    m.lathe([(r * 1.32, z), (r * 1.32, z + 0.003), (r * 1.2, z + 0.004)], (x, y, 0), bright(), sides=22, caps=False)
    m.box((0.0025, r * 0.7, 0.001), (x, y + r * 0.5, z + 0.0232), plain("cabin mark", (0.75, 0.75, 0.73), 0.5), 0)


def board(m, body, put, name, front, belt, wide, x1, driver):
    """The dashboard. Gives the x its face is at."""
    old = name in OLD
    face = front + 0.3 + (0.16 if not old else 0.1) * (x1 - front) + 0.06
    n = 45 if m.detail else 9
    y = np.linspace(-wide / 2, wide / 2, n)
    hood = np.exp(-((y - driver) / 0.2) ** 6)
    stack = np.exp(-(y / 0.17) ** 6)
    ends = np.clip((wide / 2 - np.abs(y)) / 0.08, 0, 1) ** 0.5
    #          how far from the windscreen to the face, below the window line; which part of it. The hood over the dials, the middle and the ends change it
    if old:
        line = [(0, -0.03), (0.6, -0.012), (0.93, -0.01), (1.0, -0.03), (0.98, -0.075), (0.93, -0.085), (0.91, -0.2), (0.95, -0.215), (0.95, -0.245), (0.8, -0.27), (0.5, -0.3)]
        parts = ((0, 5, soft()), (5, 7, hard()), (7, 11, soft()))
    else:
        line = [(0, -0.025), (0.5, -0.004), (0.85, 0.0), (0.96, -0.012), (1.0, -0.04), (0.985, -0.075), (0.95, -0.09), (0.95, -0.125), (0.97, -0.14), (0.97, -0.21), (0.92, -0.3), (0.82, -0.37), (0.5, -0.4)]
        parts = ((0, 6, soft()), (6, 8, silver() if name not in ("city", "crossover", "double cab", "canopy", "minibus", "panel van") else shiny()), (8, 13, hard()))
    rows = []
    for t, z in line:
        above = max(0.0, 1 + z / 0.05)
        rows.append(np.column_stack((front + (face - front) * t + 0.05 * hood * above * (t > 0.8) - 0.05 * (1 - ends) * (t > 0.3) + 0.03 * stack * (z < -0.05),
                                     y, belt + z + (0.045 if not old else 0.03) * hood * above * min(1, t * 1.6) + 0.0 * y)))
    rows = np.array(rows)
    for a, b, stuff in parts:
        grid(m, put, rows[a:b + (b < len(line))], stuff)
    if not m.detail:
        return face
    base = m.place
    # the dials, under their hood
    m.place = base @ flat((face - (0.035 if not old else 0.012), driver, belt - 0.045), 14)
    m.box((0.33, 0.128, 0.03), (0, 0, -0.034), hole(), 0.004)
    m.card(0.312, 0.118, (0, 0, -0.0035), dials(old, "old" if old else "new"), (0, 0, 0))
    for x in (-0.16, 0.16):
        m.box((0.008, 0.11, 0.036), (x, -0.008, -0.022), soft(), 0.002)
    # the middle: a screen or a radio, vents, the heater
    m.place = base @ flat((face + (0.012 if not old else 0.026), 0, belt - 0.02), 10)
    if old:
        for x in (-0.095, 0.095):
            vent(m, x, -0.055, 0.15, 0.05)
        m.box((0.196, 0.062, 0.02), (0, -0.128, -0.01), hole(), 0.003)
        m.card(0.18, 0.052, (0, -0.128, 0.0105), radio(), (0, 0, 0))
        for x in (-0.077, 0.077):
            knob(m, x, -0.128, 0.0095, 0.01)
        for k in (-1, 0, 1):
            knob(m, k * 0.07, -0.195, 0.015, 0.0)
    else:
        m.box((0.245, 0.142, 0.016), (0, 0.005, -0.006), shiny(), 0.006)
        m.card(0.222, 0.124, (0, 0.005, 0.0104), screen("one"), (0, 0, 0))
        for x in (-0.068, 0.068):
            vent(m, x, -0.105, 0.118, 0.042)
        m.box((0.25, 0.062, 0.012), (0, -0.176, -0.004), shiny(), 0.006)
        for x in (-0.09, 0.0, 0.09):
            knob(m, x, -0.176, 0.02, 0.008)
        for k in range(7):
            m.box((0.027, 0.012, 0.005), ((k - 3) * 0.032, -0.225, -0.002), hard() if k != 3 else plain("cabin buckle", (0.55, 0.02, 0.015), 0.35), 0.0015)
    # vents at the ends, the glove box, the light switch
    for s in (-1, 1):
        m.place = base @ flat((face - 0.018, s * (wide / 2 - 0.13), belt - 0.075), 8, -s * 10)
        vent(m, 0, 0, 0.1, 0.06 if not old else 0.045)
    m.place = base @ flat((face - 0.012 if not old else face - 0.026, -driver, belt - (0.2 if not old else 0.15)), 0)
    w, h = 0.19, 0.055 if old else 0.075
    m.tube([(-w, h, 0), (w, h, 0), (w * 0.96, -h, 0), (-w * 0.96, -h, 0), (-w, h, 0)], 0.0022, hole(), 5, smooth=False)
    m.box((0.075, 0.02, 0.008), (0, h - 0.022, -0.002), shiny(), 0.003)
    m.place = base @ flat((face - 0.012, driver + 0.21, belt - 0.2), 0)
    knob(m, 0, 0, 0.016)
    m.place = base
    return face


def console(m, body, put, name, face, floor, seat_x, hip, driver):
    """Between the seats: gears, handbrake, a place for cups."""
    from cars import blob, body_free
    old, auto = name in OLD, name in AUTO
    high = floor + (0.1 if old else 0.2)
    a, b = face - 0.16, seat_x + 0.1
    m.box((b - a, 0.2, high - floor), ((a + b) / 2, 0, floor), hard(), 0.03)
    if not m.detail:
        return
    m.box((0.2, 0.15, 0.006), (face + 0.12, 0, high - 0.002), shiny() if not old else rubber(), 0.004)
    x = face + 0.13
    if auto:
        m.box((0.15, 0.11, 0.008), (x, 0, high + 0.002), silver(), 0.004)
        m.box((0.115, 0.03, 0.004), (x, 0.012, high + 0.0085), hole(), 0.001)
        m.card(0.03, 0.1, (x, 0.042, high + 0.0106), gate(True), (0, 0, 90))
        m.rod(0.0075, 0.075, (x - 0.03, 0.012, high), bright(), sides=12)
        blob(m, body_free, np.array((x - 0.026, 0.012, high + 0.1)), (0.024, 0.021, 0.034), leather(), 3)
    else:                                         # a boot in folds, a stick and a knob with the gears on it
        folds = [(0.052 - 0.036 * t + 0.004 * (1 if k % 2 else -1), 0.075 * t) for k, t in enumerate(np.linspace(0, 1, 10))]
        m.lathe(folds, (x, 0, high), leather(), sides=20, caps=False)
        m.lathe([(0.06, 0), (0.06, 0.007), (0.05, 0.009)], (x, 0, high), silver(), sides=24, caps=False)
        tall = 0.27 if old else 0.15
        top = np.array((x + 0.03, 0.0, high + tall))
        m.tube([(x, 0, high + 0.05), tuple(top)], 0.0065, bright() if not old else hard(), 10, smooth=False)
        blob(m, body_free, top + (0, 0, 0.012), (0.022, 0.022, 0.029), hard() if old else leather(), 2.3)
        m.card(0.027, 0.027, tuple(top + (0.002, 0, 0.0415)), gate(False), (0, 0, 90))
    for k in (0, 1):                              # cups
        m.lathe([(0.04, 0.006), (0.036, 0.007), (0.034, 0.0015), (0, 0.001)], (face + 0.26 + 0.085 * k, 0.03 if old else 0, high), hole(), sides=22, caps=False)
        m.lathe([(0.042, 0.002), (0.042, 0.007), (0.037, 0.0075)], (face + 0.26 + 0.085 * k, 0.03 if old else 0, high), silver() if not old else hard(), sides=22, caps=False)
    hand = [(seat_x - 0.02, 0.045, high + 0.005), (seat_x - 0.12, 0.045, high + 0.035), (seat_x - 0.24, 0.045, high + 0.055)]
    m.tube([tuple(q) for q in hand], 0.0115, leather() if not old else rubber(), 10)
    m.rod(0.0075, 0.02, (seat_x - 0.246, 0.045, high + 0.0565), bright(), "x", sides=10)
    if not old:                                   # an arm rest
        blob(m, body_free, np.array((seat_x + 0.13, 0, high + 0.07)), (0.15, 0.085, 0.045), leather(), 4)


def pedals(m, name, face, floor, driver):
    base, x = m.place, face - 0.16
    for y, wide, high in ((0.115, 0.05, 0.13), (-0.005, 0.075 if name not in AUTO else 0.11, 0.055), (-0.12, 0.065, 0.055))[:2 if name in AUTO else 3]:
        z = floor + (0.1 if high > 0.1 else 0.15)
        m.tube([(x - 0.12, driver + y, z + 0.24), (x - 0.06, driver + y, z + 0.13), (x - 0.012, driver + y, z)], 0.007, plain("cabin arm", (0.03, 0.03, 0.032), 0.5, 0.4), 8)
        m.place = base @ flat((x, driver + y, z), 32)
        m.box((wide, high, 0.012), (0, 0, -0.006), rubber(), 0.004)
        m.box((wide + 0.006, high + 0.006, 0.005), (0, 0, -0.009), silver(), 0.002)
        for k in range(round(high / 0.012)):
            m.box((wide - 0.012, 0.004, 0.004), (0, (k + 0.5) * 0.012 - high / 2, 0.005), rubber(), 0.0012)
        m.place = base
    m.place = base @ flat((x - 0.03, driver - 0.2, floor + 0.1), 40)                          # where the left foot rests
    m.box((0.07, 0.2, 0.012), (0, 0, 0), rubber(), 0.004)
    m.place = base


def door_card(m, body, put, name, n, s, a, b, floor, belt_of, driver_side):
    """The inside of door n on side s, between a and b."""
    from cars import blob, body_free
    old = name in OLD
    k, q = 15, 13
    x = np.linspace(a, b, k)
    low = floor + 0.02
    rows = []
    for t in np.linspace(0, 1, q):
        z = low + (belt_of(x) - 0.012 - low) * t
        out = np.minimum(body.side(x, z), body.half) - 0.075 - 0.02 * math.exp(-((t - 0.98) / 0.06) ** 2) - (0.035 * math.exp(-((t - 0.15) / 0.13) ** 2) if not old else 0.0)
        rows.append(np.column_stack((x, s * out, z)))
    rows = np.array(rows)
    # plastic below, a field of cloth, a soft edge on top
    for i, j, stuff in ((0, 6, hard()), (6, 10, cloth() if name not in LEATHER else leather()), (10, q, soft())):
        grid(m, put, rows[i:min(j + 1, q)], stuff)
    if not m.detail:
        return

    def at(x_, t, off=0.0):
        z = low + (float(belt_of(x_)) - 0.012 - low) * t
        y = float(min(body.side(np.array([x_]), np.array([z]))[0], body.half)) - 0.075 - off
        p = np.array((x_, s * y, z))
        return body.dent(p[None])[0] if body.dent is not None else p
    base, long = m.place, b - a
    # the arm rest with a grip
    middle = a + long * 0.56
    p = at(middle, 0.56, 0.028)
    blob(m, body_free, p, (min(0.24, long * 0.3), 0.034, 0.03), leather() if name in LEATHER else hard(), 4)
    m.tube([tuple(at(middle - 0.2, 0.6, 0.012)), tuple(at(middle - 0.17, 0.64, 0.045)), tuple(at(middle - 0.06, 0.62, 0.05)), tuple(at(middle - 0.02, 0.58, 0.03))], 0.0095, silver() if not old else hard(), 8)
    # the handle that opens it
    p = at(a + long * (0.24 if n == 0 else 0.3), 0.8, 0.002)
    m.box((0.115, 0.008, 0.048), (p[0], p[1], p[2] - 0.024), hole(), 0.003)
    m.box((0.09, 0.014, 0.016), (p[0] + 0.006, p[1] - s * 0.01, p[2] - 0.004), bright(), 0.005)
    m.rod(0.005, 0.014, (p[0] - 0.045, p[1] - s * 0.006, p[2] + 0.034), hard(), "y", sides=10)
    if old:                                       # a winder for the window
        p = at(a + long * 0.36, 0.42, 0.006)
        m.rod(0.024, 0.014, tuple(p), hard(), "y", sides=20)
        way = np.array((math.cos(0.9 + n), 0, -math.sin(0.9 + n))) * 0.105
        m.tube([tuple(p - (0, s * 0.012, 0)), tuple(p + way * 0.55 - (0, s * 0.02, 0)), tuple(p + way - (0, s * 0.022, 0))], 0.0072, bright(), 8)
        m.rod(0.0125, 0.034, tuple(p + way - (0, s * 0.04, 0)), hard(), "y", sides=14)
    else:                                         # window switches at the front of the arm rest: all four for the driver
        p = at(middle - 0.13, 0.56, 0.036)
        m.box((0.125 if driver_side else 0.06, 0.055, 0.012), (p[0], p[1], p[2] + 0.022), shiny(), 0.004, turn=(0, 6, 0))
        for i, j in ((-1, -1), (-1, 1), (1, -1), (1, 1)) if driver_side else ((0, 0),):
            m.box((0.026, 0.017, 0.008), (p[0] + i * 0.024 - 0.01 * driver_side, p[1] + j * 0.012, p[2] + 0.0325), hard(), 0.0025, turn=(0, 14, 0))
        if driver_side:
            m.box((0.014, 0.03, 0.005), (p[0] + 0.047, p[1], p[2] + 0.0335), silver(), 0.002)
    if n == 0:                                    # a loudspeaker and a pocket
        p = at(a + 0.17, 0.2, 0.004 if old else 0.012)
        m.lathe([(0.078, 0), (0.078, 0.006), (0.07, 0.009), (0.066, 0.005), (0.035, 0.009), (0, 0.01)], tuple(p), rubber(), sides=26, turn=(90 * s, 0, 0), caps=False)
        for r in (0.02, 0.036, 0.052):
            m.lathe([(r, 0.0085), (r + 0.003, 0.0112), (r + 0.006, 0.0085)], tuple(p), hard(), sides=26, turn=(90 * s, 0, 0), caps=False)
    p = at(a + long * 0.6, 0.12, 0.03)
    m.box((long * 0.42, 0.045, 0.1), (p[0], p[1], p[2] - 0.05), hard(), 0.012)
    m.box((long * 0.39, 0.028, 0.004), (p[0], p[1], p[2] + 0.0485), hole(), 0.001)
    m.place = base


def cabin(m, body, put, name, front, end, floor, belt, wide, x0, x1, z1, x2, x3, z2, z3, rows, heads=True):
    """All of it. rows: (x, [y, ...], how wide) of the seats behind the front ones."""
    car, lines, lean = body.car, body.lines, name in LEATHER
    driver = 0.25 * wide
    side, middle = (leather(), holes()) if lean else (cloth(), cloth()) if name in OLD else (scan("denim_fabric", 0.3, saturation=0.03, value=0.3, family="cabin seat side"), cloth())
    face = board(m, body, put, name, front, belt, wide, x1, driver)
    hip = floor + 0.17 + 0.1 * (car["size"][2] > 1.6) - 0.06 * (car["size"][2] < 1.36)
    pane = x3 - (hip + 0.74 - z3) / (z2 - z3) * (x3 - x2)
    place = min(max(face + 0.74, x1 + 0.05), max(pane - 0.44, face + 0.56))
    m.box((end - front, wide * 0.97, 0.02), ((front + end) / 2, 0, floor), carpet(), 0)
    steering(m, put, (face + 0.17, driver, belt - 0.035), name in OLD)
    console(m, body, put, name, face, floor, place, hip, driver)
    # as high as fits under the roof and the back window
    above = lambda x: min(float(lines["roof"](x)), z3 + (x3 - x) * (z2 - z3) / (x3 - x2))             # noqa: E731
    low = min(0.3, max(0.0, max(hip + 0.82 - above(place + 0.33 + dx) + 0.075 for dx in (-0.05, 0.05))))
    for y in (-driver, driver):
        seat(m, put, place, y, hip, 0.5, side, middle, belt=1 if y > 0 else -1, low=low)
        m.box((0.42, 0.4, hip - floor - 0.03), (place - 0.16, y, floor + 0.01), hard(), 0.02)
    for x, places, w in rows:
        for y in places:
            seat(m, put, x, y, hip, w, side, middle, heads, belt=0, low=0.075 if heads else 0.1)
        m.box((0.42, wide * 0.86, hip - floor - 0.02), (x - 0.14, 0, floor + 0.01), hard(), 0.02)
    doors = car["doors"]
    for n, (a, b) in enumerate(zip(doors, doors[1:])):
        if n > 1:
            break
        for s in (-1, 1):
            door_card(m, body, put, name, n, s, a + 0.05, min(b, end) - 0.05, floor, lines["belt"], n == 0 and s > 0)
    if not m.detail:
        return place
    pedals(m, name, face, floor, driver)
    for s in (-1, 1):                             # next to the feet
        x = doors[0] + 0.1
        m.box((max(x - front, 0.1), 0.02, belt - floor - 0.06), ((x + front) / 2, s * (wide / 2 - 0.03), floor), hard(), 0.004)
    for y in (-driver, driver):                   # rubber mats with ribs
        m.box((0.5, 0.42, 0.008), (place - 0.5, y, floor + 0.02), rubber(), 0.003)
        for k in range(9):
            m.box((0.44, 0.008, 0.003), (place - 0.5, y + (k - 4) * 0.044, floor + 0.0275), rubber(), 0.001)
    # belts from the pillars, sun visors
    for s in (-1, 1):
        x = min(doors[1] + 0.03, place + 0.34)
        z = belt + (z1 - belt) * 0.72
        y = float(body.shell(np.array([x]), np.array([z]))[0]) - 0.05
        points = np.array(((x, s * y, z), (x + 0.004, s * (y + 0.0), belt - 0.05), (x + 0.004, s * (wide / 2 - 0.07), floor + 0.12)))
        strip = np.stack((points - (0.022, 0, 0), points + (0.022, 0, 0)), 1)
        grid(m, put, strip, plain("cabin belt", (0.02, 0.02, 0.022), 0.7, bump=0.4, grain=600))
        m.box((0.05, 0.02, 0.035), (x, s * (y + 0.004), z - 0.015), hard(), 0.006)
        m.box((0.12, 0.32, 0.014), (x1 + 0.1, s * driver, z1 - 0.045), plain("cabin light", (0.4, 0.39, 0.36), 0.9), 0.006, turn=(0, 8, 0))
    m.box((0.02, 0.22, 0.06), (x1 + 0.05, 0, z1 - 0.14), hard(), 0.012)
    m.box((0.004, 0.205, 0.048), (x1 + 0.0605, 0, z1 - 0.134), plain("cabin mirror", (0.85, 0.86, 0.87), 0.03, 1.0), 0.002)
    m.rod(0.007, 0.07, (x1 + 0.045, 0, z1 - 0.09), hard(), sides=8)
    return place
