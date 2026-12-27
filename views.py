"""What is far away, beyond a plot: round photos on a dome around it. Only numbers, no Blender.

A place in such a photo is (heading - angle / a full circle, 0.5 + how high / half a circle): see spot_in.
textures/around_*.jpg are the photos, textures/sky_*.jpg small copies.
"""

import math
from types import SimpleNamespace

NAMES = "abandoned_tank_farm_03", "urban_street_01", "studio_garden", "construction_yard", "suburban_garden", "urban_courtyard_02", "canary_wharf", "wide_street_01"
SUN = 0.6                                         # where the sun is in those that show it, as a fraction of the width
SUNNY, DULL = (0, 3, 4, 7), (1, 3, 5, 6)          # which have one, and which are cloudy; not 2: a house stands right beside its camera, and would tower over a plot
GROUND, TALL = -0.05, 1.65                        # the photo's own ground, and how high above it the camera stood


def choose(rng, pick, plot, sun, front, night=False):
    """pick: a photo from some of them. sun: the way it shines, or None. front: degrees of the wall whose view matters most."""
    v = pick([n for n in range(len(NAMES)) if n != 2] if night else SUNNY if sun else DULL)
    if sun:                                       # the sun in the photo is where the light comes from
        heading = SUN + math.atan2(-sun[1], -sun[0]) / (2 * math.pi)
    else:
        heading = rng.random() if front is None else BEST[v] + 0.15 + math.radians(front) / (2 * math.pi)
    x0, y0, x1, y1 = plot
    return SimpleNamespace(variant=v, name=NAMES[v], heading=heading % 1.0, middle=((x0 + x1) / 2, (y0 + y1) / 2), far=math.hypot(x1 - x0, y1 - y0) / 2 + 12)


BEST = 0.02, 0.55, 0.5, 0.3, 0.05, 0.35, 0.45, 0.4        # the start of the best part of each


def sun_way(way, facing):
    """The way the sun shines, turned to the window it comes in at (facing: degrees)."""
    a = math.radians(facing)
    return way[0] * math.cos(a) - way[1] * math.sin(a), way[0] * math.sin(a) + way[1] * math.cos(a), way[2]


def spot_in(heading, x, y, z):
    """Where that direction is in the photo."""
    long = math.sqrt(x * x + y * y + z * z)
    return heading - math.atan2(y, x) / (2 * math.pi), 0.5 + math.asin(max(-1.0, min(1.0, z / long))) / math.pi
