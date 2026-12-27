"""Hands for the droids: a palm, four fingers and a thumb of hard links."""

from body import BACK, DOWN, FINGERS, FRONT, LEFT, RIGHT, block, join, np, side_of, trim


def hand(d, back="gun", grip="rubber", joint="cast"):
    x = 20
    d.on("hand.L")
    d.lathe([(0, -2.2), (1.6, -2.2), (1.6, 2.2), (0, 2.2)], (x, 1, 97), BACK, joint, 32, 0.15)
    palm = trim(block((x + 0.3, 1.0, 91.8), (1.5, 4.2, 4.6), 0.6), side_of((0, -0.75, 0.66), 63.7), side_of((0, 0.75, 0.66), 65.2), k=0.4)
    palm = join(palm, block((x + 0.1, 1.0, 95.4), (1.3, 1.8, 2.2), 0.4), block((x - 1.0, -2.4, 93.2), (1.5, 1.5, 1.7), 0.4))
    d.shell(palm, [(back, None)])
    d.beam((x + 1.85, 1.0, 92.0), (2.6, 2.6, 0.2), grip, LEFT, bev=0.12)
    d.beam((x - 1.3, 1.2, 91.2), (2.9, 3.0, 0.15), grip, RIGHT, bev=0.1)
    d.shape = palm
    d.screws([(x + 2.2, 1 + y, 88.4) for y in (-3, -1, 1, 3)], LEFT, 0.2)
    for name, y in FINGERS.items():
        y += 1
        for part, top, long in (("1", 87.5, 4.2), ("2", 83.3, 3.9 if name in ("middle", "ring") else 3.3)):
            d.on(f"{name}{part}.L")
            d.lathe([(0, -0.82), (0.85, -0.82), (0.85, 0.82), (0, 0.82)], (x + 0.3, y, top), BACK, joint, 28, 0.08)
            d.prism([(-0.72, -long + 0.75), (0.72, -long + 0.75), (0.82, -0.6), (-0.82, -0.6)], (x + 0.3, y - 0.76, top), FRONT, 1.52, back, bev=0.24)
            d.beam((x - 0.52, y, top - long / 2), (0.55, long / 2 - 0.9, 0.1), grip, RIGHT, bev=0.06)
            if part == "2":
                d.lathe([(0, -0.5), (0.70, -0.5), (0.70, 0.5), (0.4, 0.95), (0, 1.0)], (x + 0.3, y, top - long + 0.8), DOWN, grip, 24, 0.1)
    way = np.array((-1.0, -2.4, -3.5)) / np.linalg.norm((1.0, 2.4, 3.5))
    for part, at, long in (("1", (x - 1.2, -3.0, 93.5), 4.36), ("2", (x - 2.2, -5.4, 90.0), 3.6)):
        d.on(f"thumb{part}.L")
        d.lathe([(0, -0.95), (0.95, -0.95), (0.95, 0.95), (0, 0.95)], at, LEFT, joint, 28, 0.08)
        d.beam(np.array(at) + way * long / 2, (0.8, 0.8, long / 2 - 0.4), back, way, LEFT, 0.22)
        if part == "2":
            d.lathe([(0, -0.6), (0.74, -0.6), (0.74, 0.3), (0.4, 0.8), (0, 0.85)], np.array(at) + way * (long - 0.3), way, grip, 24, 0.1)
