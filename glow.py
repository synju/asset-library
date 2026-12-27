"""The soft light of a room for looking at, for every time of day at once, in a second or two.

fast/glow.c looks around from every place on a surface once and keeps the sky, every way the sun shines and each kind
of lamp apart ("channels"). A time of day is a sum of them, which the viewer makes: Glow.mix says how much of each.
What has sharp shadows is left to the viewer too: the sun, and the lamps in Glow.lamps that are "live".
"""

import ctypes
import math

import numpy as np

import panes
import views
from conditions import CONDITIONS, LAMPS, LOOKS, NIGHT_LOOKS, OUTER, OUTSIDE_LAMPS, lamps_of, sky_of

BOUNCES = 4
LIVE = 24                                         # lamps the viewer draws the light of itself, at most: the strongest
SPOTS = 64                                        # places on a lamp its light is said to come from
THROUGH = 0.86                                    # of the light, what a pane of glass lets through
WIDE = 1024                                       # sites in a row of the picture that holds the light
SUM = np.array((0.21, 0.72, 0.07), np.float32)
SUNS = {}                                         # every way the sun shines, and how much stronger it is outside: the times that have it
for _name, _one in CONDITIONS.items():
    if _one["sun"]:
        SUNS.setdefault(_one["sun"][0], []).append(_name)
OTHERS = "Others"                                 # screens and small lights, which are always on
GROUPS = [*(kind for kind in LAMPS if kind not in OUTSIDE_LAMPS), OUTSIDE_LAMPS[0], OTHERS]         # those outside are always on together
CHANNELS = 1 + len(SUNS) + len(GROUPS)


GROUND = 0.03                                     # metres: side of the squares in Glow.ground


def group_of(kind):
    return GROUPS.index(OUTSIDE_LAMPS[0] if kind in OUTSIDE_LAMPS else kind)


class _Room(ctypes.Structure):
    _fields_ = [(name, ctypes.c_void_p) for name in ("point", "tri", "tri_kind", "site_of", "clear", "probe", "back", "out", "gate", "sun", "spot", "lamp", "flat", "shed", "door")] \
        + [(name, ctypes.c_int) for name in ("tris", "kinds", "sites", "gates", "suns", "lamps", "groups", "drone_tri", "drone_site", "drone_end", "bounces", "sheds", "doors", "rough")] + [("cell", ctypes.c_void_p)]


def colour_of(words, small):
    """What a material gives back of the light on it, all in all. small(name): a small copy of a picture, or None."""
    kind, colour = words["kind"], np.array(words.get("colour", (0.3, 0.3, 0.3)), np.float64)
    if kind == "glass":
        return np.full(3, 0.04)
    if kind == "leaf":
        colour = (colour + words["other"]) / 2
    if kind == "paint":
        colour = 0.92 * colour                    # it is a little uneven
    elif kind == "cardboard":
        colour = np.array((0.36, 0.23, 0.12)) * words.get("shade", 1)
    picture = small(words["texture"] if kind == "scan" else words["name"]) if kind in ("scan", "art") else None
    if picture is not None:
        colour = ((picture / 255.0) ** 2.2).mean((0, 1))
        if kind == "scan":
            high = colour.max()
            colour = (high - (high - colour) * words.get("saturation", 1)) * words.get("value", 1) * np.array(words.get("tint") or (1, 1, 1))
    return np.clip(colour, 0, 0.92)


def gates_of(ways):
    """Windows and open doors: middle, the way in, half their width, half their height."""
    made = []
    for middle, way, (w, h) in ways:
        way = np.array((*way, 0)[:3], np.float64)
        flat = abs(way[2]) > 0.5
        made.append((*middle, *way, *((w / 2, 0, 0) if flat else (-way[1] * w / 2, way[0] * w / 2, 0)), *((0, h / 2, 0) if flat else (0, 0, h / 2))))
    return np.array(made, np.float32).reshape(-1, 12)


def sheds_of(room):
    """The other buildings one can go into, lowest and highest corner, and their open doors as in gates_of. A door is a little inside."""
    boxes = [(s.box[0] - 0.03, s.box[1] - 0.03, -0.1, s.box[2] + 0.03, s.box[3] + 0.03, s.top + 0.02) for s in room.sheds]
    doors = []
    for middle, way, size in room.ways:
        way = np.array((*way, 0)[:3], np.float64)
        for b in boxes:
            into = next((np.array(middle) + way * off for off in (0.05, 0.1, 0.15) if (np.array(middle) + way * off > b[:3]).all() and (np.array(middle) + way * off < b[3:]).all()), None)
            if into is not None:
                doors.append((into, way, size))
                break
    return np.array(boxes, np.float32).reshape(-1, 6), gates_of(doors)


def apart_in(ends):
    """Which of a lamp's triangles belong together: two spots on one rail are two lamps. A string of many small ones stays one."""
    _, corner = np.unique(np.round(ends.reshape(-1, 3) * 2000), axis=0, return_inverse=True)
    corner, name = corner.reshape(-1, 3), np.arange(corner.max() + 1)
    while True:
        least = name[corner].min(1)
        new = name.copy()
        np.minimum.at(new, corner.ravel(), np.repeat(least, 3))
        if (new == name).all():
            break
        name = new
    part = np.unique(name[corner[:, 0]], return_inverse=True)[1].ravel()
    boxes = [[ends[part == n].min((0, 1)) - 0.005, ends[part == n].max((0, 1)) + 0.005, [n]] for n in range(min(part.max() + 1, 200))]
    k = 0
    while k < len(boxes):                         # parts right next to each other are one
        near = [b for b in boxes[k + 1:] if (b[0] < boxes[k][1]).all() and (b[1] > boxes[k][0]).all()]
        for b in near:
            boxes[k] = [np.minimum(boxes[k][0], b[0]), np.maximum(boxes[k][1], b[1]), boxes[k][2] + b[2]]
        boxes = [b for b in boxes if not any(b is one for one in near)]
        k = 0 if near else k + 1
    return [np.isin(part, b[2]) for b in boxes] if 1 < len(boxes) <= 4 else [np.ones(len(ends), bool)]


def lamps_in(points, triangles, kind_of, item_of, words, drone_tri):
    """Everything that shines, one for each thing: where, how large from six sides, how long. Strongest first."""
    shines = np.array([bool(one.get("glow")) for one in words])
    rows = np.flatnonzero(shines[kind_of[:drone_tri]])
    if not len(rows):
        return []
    ends = points[triangles[rows]][:, :, :3].astype(np.float64)
    way = np.cross(ends[:, 1] - ends[:, 0], ends[:, 2] - ends[:, 0]) / 2
    way *= np.where((way * points[triangles[rows, 0]][:, 3:6]).sum(1) < 0, -1, 1)[:, None]
    area = np.linalg.norm(way, axis=1)
    whose = item_of[rows].astype(np.int64) * len(words) + kind_of[rows]
    found, rng = [], np.random.default_rng(1)
    for one, mine in [(one, all_[part]) for one in np.unique(whose) for all_ in [np.flatnonzero((whose == one) & (area > 0))] if len(all_) for part in apart_in(ends[all_])]:
        about, e, a = words[one % len(words)], ends[mine], area[mine]
        low, high = e.min((0, 1)), e.max((0, 1))
        size = high - low
        long = int(size.argmax())
        axis = np.zeros(3)
        thick = (size.sum() - size[long]) / 4
        axis[long] = max(size[long] / 2 - thick, 0)
        picked = mine[rng.choice(len(mine), SPOTS, p=a / a.sum())]
        u, v = np.sqrt(rng.random(SPOTS)), rng.random(SPOTS)
        at = ends[picked, 0] * (1 - u)[:, None] + ends[picked, 1] * (u * (1 - v))[:, None] + ends[picked, 2] * (u * v)[:, None]
        colour = np.array(about["mean"] if about["kind"] == "art" else about["colour"], np.float64) * about["glow"]
        found.append({"kind": about.get("lamp", OTHERS), "at": (e.mean(1) * a[:, None]).sum(0) / a.sum(), "low": low, "high": high, "axis": axis, "thick": thick,
                      "seen": [float(np.maximum(s * way[mine, n], 0).sum()) for n in range(3) for s in (1, -1)], "colour": colour,
                      "spots": np.column_stack((at, way[picked] / area[picked, None], np.repeat([colour * a.sum() / SPOTS], SPOTS, 0)))})
    found.sort(key=lambda one: -one["spots"][:, 6:].sum())
    most = found[0]["spots"][:, 6:].sum()
    found = [one for one in found if one["spots"][:, 6:].sum() > 1e-4 * most]
    for n, one in enumerate([one for one in found if one["kind"] != OTHERS]):
        one["live"] = n < LIVE
    return found


class Glow:
    """points, triangles and so on: all of the room, the drone last. site_of: for every point, whose light it has.
        charts: the flat surfaces of panes.py, flat: which sites are on one. drone_site: its first, and the one after its last."""

    def __init__(self, room, points, triangles, kind_of, item_of, site_of, probe, probe_kind, out, words, back, drone_tri, drone_site, charts, flat):
        self.room, self.out, self.back, self.kind, self.words = room, out, back[probe_kind].astype(np.float32), probe_kind, words
        self.lamps = lamps_in(points, triangles, kind_of, item_of, words, drone_tri)
        suns = [(*(np.array(views.sun_way(way, room.facing)) / np.linalg.norm(way)), OUTER[names[0]]) for way, names in SUNS.items()]
        shed, door = sheds_of(room)
        given = {"point": (points, np.float32), "tri": (triangles, np.int32), "tri_kind": (kind_of, np.int32), "site_of": (site_of, np.int32),
                 "clear": ([THROUGH if one["kind"] == "glass" else 0 for one in words], np.float32), "probe": (probe, np.float32), "back": (self.back, np.float32),
                 "out": (out + 2 * np.array([one["kind"] == "leaf" for one in words])[probe_kind], np.uint8), "gate": (gates_of(room.windows), np.float32), "shed": (shed, np.float32), "door": (door, np.float32), "sun": (suns, np.float32),
                 "spot": (np.concatenate([np.zeros((1, 9)), *(one["spots"] for one in self.lamps)]), np.float32),
                 "flat": (flat, np.uint8),
                 "lamp": ([(1 + n * SPOTS, SPOTS, group_of(one["kind"]), one.get("live", False)) for n, one in enumerate(self.lamps)] or np.zeros((0, 4)), np.int32)}
        self.kept = {name: np.ascontiguousarray(data, kind) for name, (data, kind) in given.items()}
        self.about = _Room(**{name: data.ctypes.data for name, data in self.kept.items()}, tris=len(triangles), kinds=len(words), sites=len(probe), gates=len(self.kept["gate"]),
                           suns=len(suns), lamps=len(self.lamps), groups=len(GROUPS), drone_tri=drone_tri, drone_site=drone_site[0], drone_end=drone_site[1], bounces=BOUNCES, sheds=len(shed), doors=len(door))
        self.direct, self.soft = (np.zeros((len(probe), 3, CHANNELS), np.float32) for _ in range(2))
        self.pane = np.zeros((len(probe), 3, 1 + len(SUNS)), np.float32)
        reach = np.zeros((len(self.lamps) + 1, 6), np.float32)
        x0, y0, x1, y1 = room.plot
        self.ground = np.zeros((math.ceil((y1 - y0) / GROUND), math.ceil((x1 - x0) / GROUND)), np.uint8)      # how open the ground is, see shades in glow.c
        shines = np.zeros(len(self.kept["spot"]), np.float32)
        self._call("glow", self.direct, self.soft, self.pane, reach, shines, np.array((x0, y0, GROUND), np.float32), *self.ground.shape[::-1], self.ground)
        self.shade = np.zeros((charts.high, panes.WIDE), np.uint8)
        self._call("shade", np.ascontiguousarray(charts.box, np.float32), len(charts.box), panes.WIDE, self.shade)
        for lamp, box in zip(self.lamps, reach):
            lamp["from"], lamp["to"] = box[:3], box[3:]
        for n, lamp in enumerate(self.lamps):     # what of it is set into something shines nowhere, and is not where its light comes from
            free, spots = shines[1 + n * SPOTS:][:SPOTS], lamp["spots"]
            if 0 < free.mean() < 0.97:
                lamp["at"] = free @ spots[:, :3] / free.sum()
                whole = sum(lamp["seen"][:2]) / max(np.abs(spots[:, 3]).mean(), 1e-6) if np.abs(spots[:, 3]).mean() > 0.05 else sum(lamp["seen"]) / np.abs(spots[:, 3:6]).sum(1).mean()
                lamp["seen"] = [float((free * np.maximum(s * spots[:, 3 + c], 0)).mean() * whole) for c in range(3) for s in (1, -1)]

    def _call(self, name, *given):
        function = getattr(self.room.fast, name)
        function.restype = None
        function(ctypes.byref(self.about), *(ctypes.c_void_p(one.ctypes.data) if isinstance(one, np.ndarray) else one for one in given))

    def mix(self, name):
        """How much of each channel makes this time of day in the rooms, as (channels, 3): what comes from outside, without the sun
        itself, and what the lamps give, on or not. Both as irradiance / pi. What a room gets of the sky is given by its windows, in
        CONDITIONS; outside it is sky_of times OUTER instead."""
        one, (want, _) = CONDITIONS[name], lamps_of(name)
        day, lamps = np.zeros((CHANNELS, 3)), np.zeros((CHANNELS, 3))
        day[0] = one["window"][0] / math.pi * np.array(one["window"][1])
        if one["sun"]:
            way, strength, colour, _ = one["sun"]
            day[1 + list(SUNS).index(way)] = strength * np.array(colour)
        day[-1] = 1                               # the small lights that are always on
        for kind, (colour, power) in want.items():
            own = [lamp["colour"] / lamp["colour"].max() for lamp in self.lamps if lamp["kind"] == kind]
            lamps[1 + len(SUNS) + group_of(kind)] = power * (np.array(colour) / np.maximum(np.mean(own, 0), 0.05) if colour and own else np.ones(3))
        return day, lamps

    def sees(self, eye, look):
        """What a camera there looks at, a small picture of it: for each spot a site, or less than 0."""
        ahead = np.array(look, np.float64) - np.array(eye, np.float64)
        ahead /= np.linalg.norm(ahead)
        right = np.cross(ahead, (0, 0, 1))
        right /= np.linalg.norm(right)
        x, y = np.meshgrid(*((np.arange(n) + 0.5) / n * 2 - 1 for n in (96, 60)))
        half = 18 / 14                            # a 14 mm lens
        way = ahead + x[..., None] * half * right + y[..., None] * half * 60 / 96 * np.cross(right, ahead)
        way = np.ascontiguousarray(way.reshape(-1, 3) / np.linalg.norm(way.reshape(-1, 3), axis=1, keepdims=True), np.float32)
        site = np.empty(len(way), np.int32)
        self._call("meets", np.array(eye, np.float32), way, len(way), site)
        return site

    def exposure(self, name, site):
        """What a photographer would choose: dark walls do not make a dark picture, but a night still looks like one."""
        one, (day, lamps), at = CONDITIONS[name], self.mix(name), np.maximum(site, 0)
        lamps = lamps * lamps_of(name)[1]
        seen = np.einsum("scn,nc->sc", self.soft[at], day) + 0.8 * np.einsum("scn,nc->sc", self.pane[at], day[:1 + len(SUNS)])        # some of it is in the shade
        seen[self.out[at]] *= np.array(sky_of(name)) * OUTER[name] / day[0]
        seen += np.einsum("scn,nc->sc", self.soft[at] + self.direct[at], lamps)
        if one["sun"]:
            seen += self.direct[at, :, 1 + list(SUNS).index(one["sun"][0])] * one["sun"][1] * np.array(one["sun"][2])
        seen *= self.back[at]
        seen[site < 0] = 0.4 * one["view"][0] * np.array(one["view"][1])
        middle = float(np.exp(np.log(seen @ SUM + 1e-5).mean()))
        return max(one["exposure"] - 1.5, min(one["exposure"] + 2.5, math.log2(LOOKS.get(name, NIGHT_LOOKS) / middle)))

    def save(self, path):
        """The light as the viewer wants it: a picture for each channel of soft, then for each kind of lamp of direct, then of pane,
        with a dot of 4 bytes for each site. Returns how many pictures, and their rows."""
        rows, layers = -(-len(self.soft) // WIDE), CHANNELS + len(GROUPS) - 1 + 1 + len(SUNS)
        out = np.zeros((layers, rows, WIDE, 4), np.uint8)
        self._call("pack", self.direct, self.soft, self.pane, out, ctypes.c_long(rows * WIDE * 4))
        out.tofile(path)
        return layers, rows
