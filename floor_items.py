"""Things that stand on the floor: checklist items 17 to 25."""

import math

from kit import (art, black_plastic, cardboard, dark_steel, model, oak, old_wood, paint, pine, plain,
                 rubber, scan, steel)


def ring(radius, z, n=32, x=0.0, y=0.0):
    return [(x + radius * math.cos(2 * math.pi * k / n), y + radius * math.sin(2 * math.pi * k / n), z)
            for k in range(n + 1)]


@model("Stool", 3)
def stool(m, v):
    if v == 0:                                   # turned wood
        h = 0.62
        m.lathe([(0, 0), (0.135, 0), (0.158, 0.008), (0.163, 0.02), (0.158, 0.033), (0.13, 0.036), (0, 0.03)],
                (0, 0, h), oak(), 48)
        for k in range(4):
            a = math.pi / 4 + k * math.pi / 2
            c, s = math.cos(a), math.sin(a)
            m.tube([(0.2 * c, 0.2 * s, 0), (0.095 * c, 0.095 * s, h + 0.005)], 0.0155, pine(), 16, smooth=False)
        for k, z in enumerate((0.2, 0.27, 0.2, 0.27)):
            a, b = (math.pi / 4 + n * math.pi / 2 for n in (k, k + 1))
            r = 0.2 - 0.105 * z / h
            m.tube([(r * math.cos(a), r * math.sin(a), z), (r * math.cos(b), r * math.sin(b), z)], 0.0095, pine(), 12, smooth=False)
    elif v == 1:                                 # pressed steel, square
        red = paint("stool red", (0.36, 0.028, 0.02), 0.35, 0.9)
        h = 0.64
        m.box((0.31, 0.31, 0.028), (0, 0, h), red, 0.012)
        m.box((0.05, 0.05, 0.002), (0, 0, h + 0.0275), plain("dark hole", (0.008, 0.008, 0.008), 0.9), 0.0005)
        for x in (-1, 1):
            for y in (-1, 1):
                m.tube([(x * 0.205, y * 0.205, 0.004), (x * 0.135, y * 0.135, h + 0.006)], 0.0175, red, 8, smooth=False)
                m.rod(0.021, 0.014, (x * 0.205, y * 0.205, 0), rubber())
        for z in (0.17, 0.44):
            r = 0.205 - 0.07 * z / h
            for s in (-1, 1):
                m.box((2 * r, 0.004, 0.028), (0, s * r, z), red, 0.001)
                m.box((0.004, 2 * r, 0.028), (s * r, 0, z), red, 0.001)
    else:                                        # workshop swivel stool
        vinyl = plain("black vinyl", (0.02, 0.02, 0.022), 0.4, bump=0.5, grain=500)
        h = 0.56
        m.lathe([(0, 0), (0.15, 0), (0.172, 0.01), (0.178, 0.032), (0.168, 0.056), (0.12, 0.066), (0, 0.064)], (0, 0, h), vinyl, 48)
        m.rod(0.02, h - 0.16, (0, 0, 0.16), steel())
        m.rod(0.028, 0.2, (0, 0, 0.1), black_plastic(), bevel=0.004)
        m.tube(ring(0.19, 0.24, 40), 0.009, steel(), 12, smooth=False)
        for k in range(5):
            a = k * 2 * math.pi / 5
            c, s = math.cos(a), math.sin(a)
            m.tube([(0.02 * c, 0.02 * s, 0.115), (0.13 * c, 0.13 * s, 0.1), (0.255 * c, 0.255 * s, 0.07)], 0.014, black_plastic(), 12)
            m.tube([(0.02 * c, 0.02 * s, 0.24), (0.19 * c, 0.19 * s, 0.24)], 0.005, steel(), 8, smooth=False)
            for side in (-1, 1):
                m.rod(0.026, 0.015, (0.262 * c - side * 0.012 * s, 0.262 * s + side * 0.012 * c, 0.026), black_plastic(),
                      turn=(90, 0, math.degrees(a)), bevel=0.004)


@model("Bin", 3)
def bin_(m, v):
    if v == 0:                                   # ribbed galvanised, with a lid
        zinc = scan("rusty_metal_02", 1.6, saturation=0.35, value=0.75, metal=0.75)
        profile = [(0, 0.012), (0.19, 0.012), (0.195, 0)]
        profile += [(0.198 + 0.052 * k / 30 + (0.0045 if k % 3 == 1 else 0), 0.02 + 0.55 * k / 30) for k in range(31)]
        m.lathe([*profile, (0.257, 0.576), (0.257, 0.584)], (0, 0, 0), zinc, 72)
        m.lathe([(0.262, -0.02), (0.266, -0.018), (0.266, 0.004), (0.24, 0.018), (0.235, 0.03), (0.12, 0.062), (0, 0.07)],
                (0, 0, 0.584), zinc, 72)
        m.tube([(-0.05, 0, 0.645), (-0.048, 0, 0.682), (0.048, 0, 0.682), (0.05, 0, 0.645)], 0.006, dark_steel(), 10, 4)
        for x in (-1, 1):
            m.tube([(x * 0.243, -0.06, 0.44), (x * 0.285, -0.055, 0.43), (x * 0.285, 0.055, 0.43), (x * 0.243, 0.06, 0.44)],
                   0.0055, dark_steel(), 10, 4)
    elif v == 1:                                 # pedal bin
        chrome = plain("brushed steel", (0.5, 0.5, 0.51), 0.33, 1.0)
        m.lathe([(0, 0), (0.148, 0), (0.15, 0.004), (0.15, 0.032)], (0, 0, 0), black_plastic(), 56)
        m.rod(0.146, 0.44, (0, 0, 0.032), chrome, sides=56)
        m.lathe([(0.15, 0), (0.152, 0.004), (0.152, 0.02), (0.13, 0.05), (0.07, 0.07), (0, 0.075)], (0, 0, 0.474), chrome, 56)
        m.rod(0.153, 0.007, (0, 0, 0.468), black_plastic(), sides=56)
        m.box((0.06, 0.07, 0.007), (0, -0.172, 0.014), black_plastic(), 0.003)
    else:                                        # wire basket with crumpled paper
        wire = plain("black wire", (0.02, 0.02, 0.022), 0.4, 0.6)
        h, low, high = 0.31, 0.105, 0.14
        for k in range(36):
            a = 2 * math.pi * k / 36
            m.tube([(low * math.cos(a), low * math.sin(a), 0.005), (high * math.cos(a), high * math.sin(a), h)], 0.0012, wire, 5, smooth=False)
        for k in range(12):
            z = 0.005 + k * (h - 0.01) / 11
            m.tube(ring(low + (high - low) * z / h, z, 36), 0.0032 if k == 11 else 0.0012, wire, 6, smooth=False)
        m.rod(low, 0.002, (0, 0, 0.003), wire, bevel=0)
        paper = plain("crumpled paper", (0.72, 0.71, 0.67), 0.85, bump=0.6, grain=60)
        def ball(kind, n):
            size = 0.031
            profile = [(0, -size)] + [(size * math.cos(t) * m.rng.uniform(0.86, 1.04), size * math.sin(t) * m.rng.uniform(0.9, 1.02))
                                      for t in (-1.0, -0.5, 0.0, 0.5, 1.0)] + [(0, size)]
            m.lathe(profile, (0, 0, 0), paper, 8)
        m.pile("paper", ball)


@model("Cardboard box", 4)
def cardboard_box(m, v):
    w, d, h = ((0.46, 0.34, 0.3), (0.38, 0.38, 0.38), (0.58, 0.4, 0.26), (0.3, 0.22, 0.16))[v]
    board = cardboard((1.0, 0.92, 1.1, 1.0)[v])
    tape = plain("tape", (0.42, 0.27, 0.12), 0.22, coat=0.5)
    ink = art("box print", '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 150"><rect width="300" height="150" fill="#b08a5e"/>'
              '<g stroke="#2c211a" fill="none" stroke-width="7"><path d="M40 118V48M22 66L40 40L58 66M96 118V48M78 66L96 40L114 66M18 128H118"/>'
              '<path d="M150 40h40l-5 34q-15 14-30 0zM170 82v34M152 120h36"/></g>'
              '<text x="206" y="66" font-family="sans" font-weight="700" font-size="24" fill="#2c211a">THIS</text>'
              '<text x="206" y="94" font-family="sans" font-weight="700" font-size="24" fill="#2c211a">WAY</text>'
              '<text x="206" y="122" font-family="sans" font-weight="700" font-size="24" fill="#2c211a">UP</text></svg>', rough=0.85)
    label = art("shipping label", '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 140"><rect width="200" height="140" fill="#e9e7e0"/>'
                '<rect x="6" y="6" width="188" height="128" fill="none" stroke="#222" stroke-width="2"/><path d="M6 46H194M110 46V134" stroke="#222" stroke-width="2"/>'
                + "".join(f'<rect x="{14 + k * 4.4:.1f}" y="12" width="{(1, 2.6, 1.6)[k * 7 % 3]}" height="28" fill="#111"/>' for k in range(40))
                + "".join(f'<rect x="14" y="{56 + k * 12}" width="{80 - k * 11 % 34}" height="5" fill="#444"/>' for k in range(6))
                + '<text x="122" y="104" font-family="sans" font-weight="700" font-size="42" fill="#111">24</text></svg>', rough=0.5)
    if v != 1:                                   # taped shut
        m.box((w, d, h), (0, 0, 0), board, 0.004)
        for s in (-1, 1):
            m.box((w - 0.002, d / 2 - 0.0015, 0.003), (0, s * d / 4, h - 0.0005), board, 0.001)
        m.box((w + 0.001, 0.05, 0.0006), (0, 0, h + 0.0024), tape, 0)
        for s in (-1, 1):
            m.box((0.0006, 0.05, 0.075), (s * (w / 2 + 0.0003), 0, h - 0.073), tape, 0)
    else:                                        # open, flaps out
        t = 0.004
        for s in (-1, 1):
            m.box((w, t, h), (0, s * (d - t) / 2, 0), board, 0.001)
            m.box((t, d, h), (s * (w - t) / 2, 0, 0), board, 0.001)
        m.box((w, d, t), (0, 0, 0), board, 0)
        for s, lean in ((-1, 38), (1, 62)):
            a = math.radians(lean)
            m.box((w - 0.01, t, d / 2), (0, s * (d / 2 + d / 4 * math.sin(a)), h - d / 4 + d / 4 * math.cos(a)), board, 0.001, turn=(-s * lean, 0, 0))
        for s, lean in ((-1, 118), (1, 48)):
            a = math.radians(lean)
            m.box((t, d - 0.01, d / 2), (s * (w / 2 + d / 4 * math.sin(a)), 0, h - d / 4 + d / 4 * math.cos(a)), board, 0.001, turn=(0, s * lean, 0))
    if v in (0, 1, 2):
        m.card(0.17, 0.085, (w * 0.18, -d / 2 - 0.0008, h * 0.3), ink)
    if v in (0, 3):
        m.card(0.11, 0.077, (-w * 0.2, -d / 2 - 0.0009, h * 0.55), label)


@model("Crate", 3)
def crate(m, v):
    if v == 0:                                   # slatted fruit crate
        w, d, h, wood = 0.5, 0.34, 0.27, pine()
        for x in (-1, 1):
            for y in (-1, 1):
                m.box((0.03, 0.03, h), (x * (w / 2 - 0.018), y * (d / 2 - 0.026), 0), wood, 0.002)
        for k in range(3):
            z = 0.008 + k * 0.09
            for s in (-1, 1):
                m.box((w, 0.01, 0.075), (0, s * (d / 2 - 0.005), z), wood, 0.002, turn=(0, m.rng.uniform(-0.5, 0.5), 0))
                m.box((0.012, d - 0.022, 0.075), (s * (w / 2 - 0.008), 0, z), wood, 0.002)
                for x in (-1, 1):
                    for dz in (0.02, 0.055):
                        m.rod(0.0028, 0.0015, (x * (w / 2 - 0.018), s * (d / 2 + 0.0004), z + dz), dark_steel(), "y", sides=10)
        for k in range(5):
            m.box((w - 0.02, 0.054, 0.008), (0, (k - 2) * 0.062, 0.006), wood, 0.001)
    elif v == 1:                                 # heavy shipping crate, closed
        w, d, h, wood = 0.62, 0.48, 0.46, old_wood()
        planks = scan("weathered_planks", 1.6, value=1.5, turn=True)
        m.box((w - 0.03, d - 0.03, h - 0.02), (0, 0, 0.01), planks, 0.002, along=0)
        for s in (-1, 1):
            for z in (0, h - 0.07):
                m.box((w, 0.02, 0.07), (0, s * (d / 2 - 0.01), z), wood, 0.003)
                m.box((0.02, d - 0.04, 0.07), (s * (w / 2 - 0.01), 0, z), wood, 0.003)
            for x in (-1, 1):
                m.box((0.07, 0.02, h - 0.14), (x * (w / 2 - 0.035), s * (d / 2 - 0.01), 0.07), wood, 0.003)
                m.box((0.02, 0.07, h - 0.14), (x * (w / 2 - 0.01), s * (d / 2 - 0.055), 0.07), wood, 0.003)
            run, rise = w - 0.14, h - 0.14
            m.box((math.hypot(run, rise) - 0.03, 0.016, 0.06), (0, s * (d / 2 - 0.012), h / 2 - 0.03), wood, 0.003,
                  turn=(0, -s * math.degrees(math.atan2(rise, run)), 0))
            m.box((w, 0.07, 0.02), (0, s * (d / 2 - 0.035), h - 0.012), wood, 0.003)
            m.box((0.07, d - 0.14, 0.02), (s * (w / 2 - 0.035), 0, h - 0.012), wood, 0.003)
    else:                                        # stacking plastic crate
        w, d, h = 0.4, 0.3, 0.26
        blue = plain("crate plastic", (0.03, 0.1, 0.3), 0.42, bump=0.1)
        for s in (-1, 1):
            m.panel(w, h, 0.004, blue, [(-0.165 + c * 0.0565, 0.03 + r * 0.05, 0.045, 0.038) for c in range(6) for r in range(3)],
                    at=(0, s * (d / 2 - 0.004), 0))
            m.box((0.004, d - 0.008, h * 0.68), (s * (w / 2 - 0.004), 0, 0), blue, 0.001)
            m.box((0.004, d - 0.008, 0.024), (s * (w / 2 - 0.004), 0, h - 0.024), blue, 0.001)
            for y in (-1, 1):
                m.box((0.012, 0.1, h * 0.25), (s * (w / 2 - 0.005), y * 0.098, h * 0.67), blue, 0.002)
            m.box((w + 0.012, 0.014, 0.012), (0, s * (d / 2 + 0.002), h - 0.012), blue, 0.003)
            m.box((0.014, d + 0.016, 0.012), (s * (w / 2 + 0.002), 0, h - 0.012), blue, 0.003)
            for k in range(5):
                m.box((0.005, 0.012, h - 0.01), ((k - 2) * 0.094, s * (d / 2), 0), blue, 0.001)
        m.box((w - 0.01, d - 0.01, 0.006), (0, 0, 0.004), blue, 0.001)


@model("Toolbox", 3)
def toolbox(m, v):
    if v == 0:                                   # red steel, humped lid
        w, d, h = 0.5, 0.21, 0.15
        red = paint("toolbox red", (0.4, 0.02, 0.014), 0.3, 0.95)
        m.box((w, d, h), (0, 0, 0), red, 0.005)
        m.box((w + 0.004, d + 0.004, 0.012), (0, 0, h - 0.004), red, 0.003)
        lid = [(-d / 2, 0), (d / 2, 0), (d / 2, 0.02), (d / 2 - 0.05, 0.068), (-d / 2 + 0.05, 0.068), (-d / 2, 0.02)]
        m.shape(lid, w, (0, 0, h + 0.008), red, turn=(90, 0, 90), bevel=0.004)
        m.tube([(-0.09, 0, h + 0.074), (-0.085, 0, h + 0.108), (0.085, 0, h + 0.108), (0.09, 0, h + 0.074)], 0.0065, steel(), 12, 4)
        m.rod(0.012, 0.13, (0, 0, h + 0.108), black_plastic(), "x", bevel=0.004)
        for x in (-0.15, 0.15):
            m.box((0.034, 0.006, 0.055), (x, -d / 2 - 0.004, h - 0.03), steel(), 0.002)
            m.box((0.022, 0.006, 0.02), (x, -d / 2 - 0.009, h - 0.018), steel(), 0.003)
        m.box((0.12, 0.002, 0.03), (0, -d / 2 - 0.001, 0.05), plain("brass", (0.62, 0.42, 0.16), 0.3, 1.0), 0.0005)
    elif v == 1:                                 # black and yellow plastic
        w, d, h = 0.46, 0.24, 0.17
        yellow = plain("toolbox yellow", (0.75, 0.4, 0.015), 0.42, bump=0.1)
        m.box((w, d, h), (0, 0, 0), black_plastic(), 0.014)
        m.box((w + 0.008, d + 0.008, 0.055), (0, 0, h - 0.012), yellow, 0.014)
        m.box((w * 0.86, d * 0.8, 0.02), (0, 0, h + 0.034), black_plastic(), 0.008)
        for x in (-0.13, 0.13):
            m.box((0.05, 0.014, 0.07), (x, -d / 2 - 0.006, h - 0.045), yellow, 0.005)
        for k in range(7):
            m.box((0.008, 0.008, h - 0.06), ((k - 3) * 0.055, -d / 2 - 0.001, 0.02), black_plastic(), 0.002)
        m.tube([(-0.1, 0, h + 0.045), (-0.095, 0, h + 0.085), (0.095, 0, h + 0.085), (0.1, 0, h + 0.045)], 0.013, black_plastic(), 14, 5)
    else:                                        # open wooden tote with a dowel
        w, d = 0.52, 0.24
        wood = oak()
        end = [(-d / 2, 0), (d / 2, 0), (d / 2, 0.13), (0.035, 0.27), (-0.035, 0.27), (-d / 2, 0.13)]
        for x in (-1, 1):
            m.shape(end, 0.018, (x * (w / 2 - 0.009), 0, 0), wood, turn=(90, 0, 90), bevel=0.002)
        for y in (-1, 1):
            m.box((w - 0.036, 0.014, 0.12), (0, y * (d / 2 - 0.007), 0), wood, 0.002)
        m.box((w - 0.036, d - 0.028, 0.012), (0, 0, 0), wood, 0)
        m.rod(0.014, w, (0, 0, 0.238), pine(), "x")
        m.rod(0.008, 0.2, (-0.08, 0.05, 0.05), steel(), turn=(0, 70, 8))
        m.rod(0.015, 0.1, (-0.21, 0.035, 0.1), plain("handle orange", (0.65, 0.13, 0.01), 0.35), turn=(0, 70, 8), bevel=0.005)
        m.box((0.28, 0.025, 0.045), (0.04, -0.05, 0.05), plain("level", (0.6, 0.42, 0.02), 0.4), 0.003, turn=(0, -4, 3))


@model("Bucket", 3)
def bucket(m, v):
    r0, r1, h = ((0.105, 0.145, 0.26), (0.11, 0.15, 0.27), (0.13, 0.145, 0.33))[v]
    if v == 0:
        body = scan("rusty_metal_02", 1.3, saturation=0.4, value=0.8, metal=0.75)
    elif v == 1:
        body = plain("bucket black", (0.022, 0.022, 0.024), 0.55, bump=0.4, grain=120)
    else:
        body = plain("bucket white", (0.66, 0.66, 0.62), 0.4, bump=0.1)
    t = 0.003
    bands = [(r0 + (r1 - r0) * f + (0.004 if 0.72 < f < 0.8 or 0.12 < f < 0.18 else 0), 0.004 + (h - 0.008) * f)
             for f in (0, 0.1, 0.13, 0.17, 0.2, 0.5, 0.7, 0.73, 0.79, 0.82, 1)]
    profile = [(0, 0.008), (r0 - 0.006, 0.008), (r0 - 0.002, 0), *bands, (r1 + 0.006, h - 0.004), (r1 + 0.006, h + 0.002),
               (r1 - t, h + 0.002), (r0 - t, 0.012), (0, 0.012)]
    m.lathe(profile, (0, 0, 0), body, 64)
    for s in (-1, 1):
        m.box((0.008, 0.035, 0.045), (s * (r1 + 0.002), 0, h - 0.05), dark_steel() if v == 0 else body, 0.002)
    points = []                                  # the handle, fallen to one side
    lean = math.radians((62, 78, 70)[v])
    for k in range(17):
        a = math.pi * k / 16
        out = 0.95 * r1 * math.sin(a)
        points.append(((r1 + 0.007) * math.cos(a), -out * math.sin(lean), h - 0.026 + out * math.cos(lean)))
    m.tube(points, 0.0028, steel(), 8, smooth=False)
    if v:
        spot = points[8]
        m.rod(0.011, 0.09, (spot[0], spot[1], spot[2]), black_plastic(), "x", bevel=0.003)
    if v == 1:                                   # half full of dried mortar
        m.lathe([(0, 0.0), (r0 + 0.018, 0.006)], (0, 0, 0.15), scan("concrete_wall_008", 1.0, saturation=0.2, value=0.9), 48)
    if v == 2:
        m.label(r0 + (r1 - r0) * 0.64 + 0.001, 0.15, 0.11, (0, 0, h * 0.45), art(
            "bucket label", '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 150 110"><rect width="150" height="110" fill="#1f5c44"/>'
            '<rect y="70" width="150" height="40" fill="#e8e3d2"/><text x="75" y="44" text-anchor="middle" font-family="sans" font-weight="700" font-size="30" fill="#f2efe4">FILLER</text>'
            '<text x="75" y="60" text-anchor="middle" font-family="sans" font-size="10" fill="#cfe0d6">ready mixed - interior</text>'
            '<text x="75" y="98" text-anchor="middle" font-family="sans" font-weight="700" font-size="22" fill="#1f5c44">10 L</text></svg>'))


@model("Ladder", 3)
def ladder(m, v):
    alu = plain("aluminium", (0.55, 0.56, 0.57), 0.38, 1.0)
    if v == 0:                                   # aluminium stepladder
        h, steps, wide = 1.6, 6, 0.46
        lean = 0.42
        for s in (-1, 1):
            m.tube([(s * wide / 2, -lean, 0), (s * wide * 0.36, 0, h)], 0.017, alu, 4, smooth=False)
            m.tube([(s * wide / 2, lean * 1.1, 0), (s * wide * 0.36, 0.03, h - 0.03)], 0.014, alu, 4, smooth=False)
            for y in (-lean, lean * 1.1):
                m.box((0.04, 0.045, 0.03), (s * wide / 2, y, 0), black_plastic(), 0.006)
            m.tube([(s * wide * 0.43, -lean * 0.52, h * 0.48), (s * wide * 0.43, lean * 0.58, h * 0.47)], 0.005, steel(), 8, smooth=False)
        for k in range(steps - 1):
            f = (k + 1) / steps
            m.box((wide * (1 - 0.28 * f) - 0.01, 0.085, 0.022), (0, -lean * (1 - f) + 0.012, h * f - 0.02), alu, 0.003)
            for n in range(4):
                m.box((wide * (1 - 0.28 * f) - 0.03, 0.006, 0.0015), (0, -lean * (1 - f) - 0.018 + n * 0.019, h * f + 0.0015), black_plastic(), 0)
        for z in (0.3, 0.9):
            f = z / h
            m.box((wide * (1 - 0.28 * f), 0.02, 0.025), (0, lean * 1.1 * (1 - f) + 0.02, z), alu, 0.002)
        m.box((wide * 0.8, 0.25, 0.03), (0, 0.01, h - 0.01), plain("ladder orange", (0.7, 0.16, 0.01), 0.42), 0.008)
    elif v == 1:                                 # paint-splashed wooden steps
        h, steps, wide, lean, wood = 1.25, 5, 0.44, 0.36, scan("plywood", 0.7, value=1.1)
        a = math.degrees(math.atan2(lean, h))
        for s in (-1, 1):
            m.box((0.024, 0.085, math.hypot(h, lean)), (s * wide / 2, -lean / 2, -0.02), wood, 0.003, turn=(-a, 0, 0))
            m.box((0.024, 0.045, math.hypot(h, lean) - 0.05), (s * (wide / 2 - 0.03), lean / 2 + 0.05, 0), wood, 0.003, turn=(a, 0, 0))
        for k in range(steps - 1):
            f = (k + 1) / steps
            m.box((wide - 0.02, 0.1, 0.022), (0, -lean * (1 - f), h * f - 0.02), wood, 0.003)
        m.box((wide + 0.06, 0.17, 0.024), (0, 0.0, h - 0.02), wood, 0.004)
        for z in (0.25, 0.8):
            m.box((wide - 0.06, 0.018, 0.05), (0, lean * (1 - z / h) + 0.06, z), wood, 0.002)
        for s in (-1, 1):
            m.tube([(s * 0.12, -lean * 0.6, 0.4), (s * 0.12, 0, 0.33), (s * 0.12, lean * 0.72, 0.4)], 0.004, plain("rope", (0.4, 0.31, 0.18), 0.9, bump=0.8, grain=900), 8)
        splash = [plain(f"splash {k}", c, 0.4) for k, c in enumerate(((0.7, 0.69, 0.64), (0.05, 0.15, 0.25)))]
        for k in range(26):
            f = m.rng.randint(1, steps - 1) / steps
            r = m.rng.uniform(0.002, 0.009)
            m.rod(r, 0.0007, (m.rng.uniform(-0.19, 0.19), -lean * (1 - f) + m.rng.uniform(-0.04, 0.04), h * f + 0.0018), splash[k % 2], sides=10, bevel=0)
    else:                                        # straight one, leaning on the wall behind
        h, wide, lean = 2.3, 0.4, 0.55
        for s in (-1, 1):
            m.tube([(s * wide / 2, -lean, 0.0), (s * wide / 2, -0.025, h)], 0.022, alu, 4, smooth=False)
            m.box((0.045, 0.05, 0.04), (s * wide / 2, -lean, 0), black_plastic(), 0.008)
            m.box((0.04, 0.045, 0.03), (s * wide / 2, -0.03, h - 0.015), black_plastic(), 0.008)
        for k in range(9):
            f = (k + 0.7) / 9.3
            m.rod(0.0145, wide, (0, -lean + (lean - 0.025) * f, h * f), alu, "x", sides=16)


@model("Mat", 3)
def mat(m, v):
    if v == 0:                                   # rubber ring mat
        w, d = 0.9, 0.6
        sheet = rubber()
        for s in (-1, 1):
            m.box((w, 0.03, 0.012), (0, s * (d - 0.03) / 2, 0), sheet, 0.004)
            m.box((0.03, d, 0.012), (s * (w - 0.03) / 2, 0, 0), sheet, 0.004)
        cols, rows = 20, 13
        for i in range(cols):
            for j in range(rows):
                x, y = (i - (cols - 1) / 2) * 0.0425, (j - (rows - 1) / 2) * 0.0425
                m.lathe([(0.0145, 0), (0.0215, 0), (0.0215, 0.011), (0.0145, 0.011), (0.0145, 0)], (x, y, 0), sheet, 12, caps=False)
    elif v == 1:                                 # coir doormat
        w, d = 0.7, 0.42
        m.box((w, d, 0.006), (0, 0, 0), rubber(), 0.002)
        coir = plain("coir", (0.3, 0.19, 0.09), 0.95, bump=2.0, grain=420)
        m.box((w - 0.02, d - 0.02, 0.014), (0, 0, 0.004), coir, 0.004)
        dark = plain("coir dark", (0.035, 0.028, 0.022), 0.95, bump=2.0, grain=420)
        for s in (-1, 1):
            m.box((w - 0.08, 0.022, 0.0012), (0, s * (d / 2 - 0.05), 0.0176), dark, 0)
            m.box((0.022, d - 0.08, 0.0012), (s * (w / 2 - 0.05), 0, 0.0176), dark, 0)
    else:                                        # cushioned standing mat, yellow edges
        w, d = 1.2, 0.55
        m.box((w - 0.08, d - 0.08, 0.016), (0, 0, 0), rubber(), 0.004)
        yellow = plain("mat yellow", (0.7, 0.42, 0.015), 0.6, bump=0.2)
        for s in (-1, 1):
            m.box((w, 0.045, 0.012), (0, s * (d - 0.045) / 2, 0), yellow, 0.005)
            m.box((0.045, d, 0.012), (s * (w - 0.045) / 2, 0, 0), yellow, 0.005)
        for i in range(26):
            for j in range(10):
                m.box((0.022, 0.006, 0.002), ((i - 12.5) * 0.0415, (j - 4.5) * 0.045, 0.0155), rubber(), 0.0008, turn=(0, 0, 45 if (i + j) % 2 else -45))


@model("Floor cable", 3)
def floor_cable(m, v):
    if v == 0:                                   # orange extension lead, coiled
        orange = plain("cable orange", (0.72, 0.13, 0.008), 0.45)
        points = []
        for k in range(200):
            a = k * 2 * math.pi / 24
            r = 0.135 + 0.018 * math.sin(k * 0.37) + 0.02 * math.sin(k * 0.081)
            points.append((r * math.cos(a) + 0.008 * math.sin(k * 0.21), r * math.sin(a), 0.005 + 0.0052 * (k // 24) + 0.003 * math.sin(k * 0.9) ** 2))
        x, y, _ = points[-1]
        points += [(x + 0.06, y - 0.09, 0.02), (x + 0.16, y - 0.12, 0.005), (x + 0.3, y - 0.06, 0.005)]
        m.tube(points, 0.0045, orange, 8, 3)
        m.box((0.055, 0.032, 0.028), (x + 0.325, y - 0.045, 0), black_plastic(), 0.007, turn=(0, 0, 22))
        for s in (-1, 1):
            m.rod(0.0022, 0.02, (x + 0.362, y - 0.03 + s * 0.007, 0.014), plain("brass", (0.62, 0.42, 0.16), 0.3, 1.0), turn=(0, 90, 22))
    elif v == 1:                                 # power strip with its lead
        white = plain("strip white", (0.62, 0.61, 0.56), 0.4)
        m.box((0.34, 0.058, 0.036), (0, 0, 0), white, 0.007)
        for k in range(4):
            x = (k - 1.35) * 0.068
            m.rod(0.021, 0.0015, (x, 0, 0.0353), plain("socket well", (0.4, 0.39, 0.36), 0.5), sides=32)
            for s in (-1, 1):
                m.rod(0.0028, 0.0008, (x + s * 0.0095, 0, 0.0366), black_plastic(), sides=12, bevel=0)
        m.box((0.016, 0.026, 0.008), (0.146, 0, 0.034), plain("switch red", (0.6, 0.02, 0.01), 0.3, glow=0.6), 0.002)
        m.tube([(-0.17, 0, 0.018), (-0.23, 0.01, 0.006), (-0.32, 0.09, 0.0045), (-0.42, 0.02, 0.0045), (-0.5, -0.08, 0.0045), (-0.66, -0.03, 0.0045), (-0.8, 0.06, 0.0045)], 0.0042, white, 10)
    else:                                        # two loose leads, one taped down
        blue = plain("cable blue", (0.02, 0.08, 0.32), 0.5)
        for colour, y, seed in ((black_plastic(), 0.0, 0.0), (blue, 0.05, 1.7)):
            m.tube([((k / 14 - 0.5) * 1.6, y + 0.075 * math.sin(k * 0.9 + seed) + 0.03 * math.sin(k * 2.1), 0.0045 + (0.006 if k in (5, 6) and y else 0))
                    for k in range(15)], 0.004, colour, 10)
        tape = plain("hazard tape", (0.62, 0.45, 0.02), 0.4)
        for x in (-0.35, 0.4):
            m.box((0.05, 0.26, 0.001), (x, 0.03, 0.0098), tape, 0, turn=(0, 0, m.rng.uniform(-8, 8)))
