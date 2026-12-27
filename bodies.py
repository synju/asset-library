"""Bodies of cars as smooth shapes: Body makes one from the measures in car_shapes.py, and cuts it into panels, windows and lamps.

Here x runs from the nose back, y across and z up.
"""

import numpy as np

import shapes
from car_shapes import CARS  # noqa: F401
from shapes import Line, area, both, either


class Body:
    """fine: how large its triangles are. dent(points): moves them, for a car that has been in the wars."""

    def __init__(self, car, detail=True, dent=None):
        car = dict(car)
        self.car, self.detail, self.dent = car, detail, dent
        (self.long, wide, self.high), self.half = car["size"], car["size"][1] / 2
        self.lines = {key: Line(car[key]) for key in ("top", "nose", "tail", "sides", "belt", "roof")}
        self.r = car["tyre"][2] * 0.0127 + car["tyre"][0] * car["tyre"][1] / 1e5
        self.arch = self.r + (0.055 if car.get("clad") else 0.045)
        self.corner, self.made = car["corner"], None
        self.creases = [(Line(line), line[0][0], line[-1][0], deep, wide_, way) for line, deep, wide_, way in car["creases"]]
        (x0, z0), (x1, z1), (x2, _), (x3, _) = car["screens"]
        # the side windows run along the windscreen, under the edge of the roof, and end as the car says
        a, b, more = car["rear"]
        front = lambda z: x0 + (z - z0) * (x1 - x0) / (z1 - z0)                               # noqa: E731
        low, over = float(self.lines["belt"](x0 + 0.35)) + 0.015, 0.1 if self.corner > 0.045 else 0.09
        high = float(self.lines["roof"](x1 + 0.25)) - over
        # as far behind the windscreen all the way up, so that the pillar between them is even
        across = lambda z: float(self.shell(np.array([front(z)]), np.array([z]))[0]) / self.half           # noqa: E731
        begin = [(front(z) + 0.13 * across(z) ** 2.5 + 0.088 + 0.012 * (z == high), z) for z in np.linspace(low, high, 5)]
        begin = [one for one in begin if one[0] < a - 0.1]
        top = [(x, float(self.lines["roof"](x)) - over) for x in np.linspace(begin[-1][0] + 0.12, a, 5)]
        end = [(b, float(self.lines["belt"](b)) + 0.015 + more)]
        base = [(x, float(self.lines["belt"](x)) + 0.015) for x in np.linspace(b - 0.22 * (more > 0.02), begin[0][0], 5)[(more <= 0.02):-1]]
        car["window"] = tuple(begin + top + end + base)
        car.setdefault("sill", car["bottom"] + 0.12)
        car["lid"] = (car["bumper"][1] if "bumper" in car else car["beam"][1]) + 0.012
        if "bed" in car and car["bed"] or car.get("canopy"):
            car["lid"] = max(car["lid"], 0.55)
        car["lid_wide"] = self.half * (0.8 if self.corner > 0.045 else 0.84)

    # ------------------------------------------------------------ the shape
    def wheel(self, x, z):
        """How far from the nearest wheel's middle, seen from the side."""
        return np.minimum(*(np.hypot(x - w, z - self.r - 0.008) for w in self.car["wheels"]))

    def side(self, x, z):
        """How far out the lower body stands there."""
        car, end = self.car, np.minimum(x / self.long, 1 - x / self.long)
        low = car["bottom"]
        share = np.clip((z - low) / (self.lines["belt"](x) - low), 0, 1.0)
        out = self.half * self.lines["sides"](share) * (1 - 0.055 * np.clip(1 - end / 0.24, 0, 1) ** 2)
        far = self.wheel(x, z)
        lip = np.exp(-((far - self.arch) / (0.055 if not car.get("clad") else 0.09)) ** 2)
        out = out + lip * (0.012 if not car.get("clad") else 0.028) * np.clip((z - low) * 8, 0, 1)
        for line, a, b, deep, wide, way in self.creases:                                      # sharp on one side, fading away on the other
            u = np.clip(way * (line(x) - z), 0, None) / (wide * 0.5)
            ends = np.clip((x - a) / 0.55, 0, 1) * np.clip((b - x) / 0.55, 0, 1)
            out = out - deep * u * np.exp(1 - u) * ends * ends * (3 - 2 * ends)
        if "hips" in car:                         # wider over the back wheels
            out = out + car["hips"] * np.exp(-((x - car["wheels"][1] + 0.05) / 0.42) ** 2) * np.exp(-((z - self.r * 2 - 0.05) / 0.2) ** 2)
        for a, b in car.get("panels", ()):        # pressed fields in the sides of a van
            d = area(x, z, [(a, self.lines["belt"](a) + 0.03), (b, self.lines["belt"](b) + 0.03), (b, self.high - 0.24), (a, self.high - 0.24)], 0.06)
            out = out - 0.012 * np.clip(0.5 - d / 0.02, 0, 1)
        return out

    def bumper(self, x, n):
        """The height of the upper edge of the front (0) or back (1) bumper."""
        return self.car["bumper"][n] + (0.05 * np.clip(x - 0.15, 0, 1) if n == 0 else 0)

    def shell(self, x, z):
        """How far out the sides of the cabin stand there."""
        (wide, lean), (x2, _), (x3, _) = self.car["cabin"], *self.car["screens"][2:]
        up = z - self.lines["belt"](x)
        press = 0.0
        for a, b in self.car.get("panels", ()):
            d = area(x, z, [(a, self.lines["belt"](a) + 0.03), (b, self.lines["belt"](b) + 0.03), (b, self.high - 0.24), (a, self.high - 0.24)], 0.06)
            press = press + 0.012 * np.clip(0.5 - d / 0.02, 0, 1)
        return wide - press - lean * up * (0.75 + 0.55 * np.clip(up / 0.45, 0, 1)) - 0.03 * np.clip((x - x2 + 0.5) / (x3 - x2 + 0.5), 0, 1)

    def __call__(self, p):
        car, L = self.car, self.lines
        x, y, z = p[:, 0], np.abs(p[:, 1]), p[:, 2]
        across = np.clip(y / self.half, 0, 1.1)
        (x0, z0), (x1, z1), (x2, z2), (x3, z3) = car["screens"]
        slope = L["top"].slope(x)
        dome = 0.0
        if "dome" in car:                         # the raised middle of the bonnet, with an edge along each side
            a, b, high = car["dome"]
            t = np.clip((a + (b - a) * np.clip(x / x0, 0, 1) - y) / 0.07 + 0.5, 0, 1)
            dome = high * t * t * (3 - 2 * t) * np.clip((x - 0.1) / 0.3, 0, 1) * np.clip((x0 + 0.35 - x) / 0.3, 0, 1)
        top = (z - L["top"](x) - dome + 0.035 * across ** 2.4) / np.sqrt(1 + slope ** 2)
        ends = np.maximum(0, 1 - np.minimum(x, self.long - x) / 0.5)
        bottom = car["bottom"] - z + 0.05 * ends ** 2
        def ledge(n):                             # bumpers stand out a little
            t = np.clip((self.bumper(x, n) - z) / 0.03 + 0.5, 0, 1) if "bumper" in car else 1.0
            return 0.01 * t * t * (3 - 2 * t) if "bumper" in car else 0.0
        nose = (L["nose"](z) + 0.01 * ("bumper" in car) - ledge(0) + car["sweep"][0] * across ** car["square"] - x) * 0.92
        tail = (x - self.long + L["tail"](z) + 0.01 * ("bumper" in car) - ledge(1) + car["sweep"][1] * across ** car["square"]) * 0.95
        d = both(both(y - self.side(x, z), nose, self.corner * 1.6), tail, self.corner * 1.5)
        d = both(both(d, top, self.corner), bottom, 0.05)
        if "beam" in car:                         # bumpers of their own
            a, b, out = car["beam"]
            bar = both(np.abs(z - (a + b) / 2) - (b - a) / 2, both(y - self.side(x, z) - out * 0.35, both(nose, tail) - out, 0.06), 0.025)
            bar = both(bar, np.minimum(x - car["wheels"][0] + self.arch + 0.03, car["wheels"][1] + self.arch + 0.03 - x), 0.02)     # in front of the front wheels, behind the others
            d = either(d, bar, 0.008)
        # the cabin: two screens, a roof and sides that lean in
        shell = self.shell(x, z)
        front = ((z - z0) * (x1 - x0) - (x - x0 - 0.13 * across ** 2.5) * (z1 - z0)) / np.hypot(x1 - x0, z1 - z0) + 0.012 * np.sin(np.pi * np.clip((z - z0) / (z1 - z0), 0, 1)) * -1
        back = self.behind(x, y, z)
        roof = z - L["roof"](x) + 0.045 * across ** 2
        cabin = both(both(both(y - shell, front, 0.07), back, 0.07), roof, 0.085 if self.corner > 0.045 else 0.06)
        cabin = both(cabin, self.lines["belt"](x) - 0.1 - z)
        d = either(d, both(cabin, tail, 0.03), 0.02)
        if car.get("canopy"):                     # on the back of a bakkie
            a, b, high = car["canopy"]
            up = z - L["top"](x)
            front = -0.03 - back                  # from inside the back of the cab
            box = both(both(both(y - self.half + 0.022 + 0.15 * np.clip(up, 0, 1) + 0.1 * np.clip(up, 0, 1) ** 2, front * 0.93, 0.05), (x - b + 0.36 * np.clip(up, 0, 1)) * 0.94, 0.06), z - high + 0.05 * across ** 2 + 0.03 * np.clip((x - b + 0.7) / 0.7, 0, 1), 0.08)
            d = either(d, both(box, -up - 0.05), 0.0)
        return d

    def behind(self, x, y, z):
        """How far behind the back of the cabin."""
        (x2, z2), (x3, z3) = self.car["screens"][2:]
        return ((z - z3) * (x3 - x2) + (x - x3 + 0.09 * np.clip(np.abs(y) / self.half, 0, 1.1) ** 2.5) * (z2 - z3)) / np.hypot(x3 - x2, z2 - z3)

    def reach(self, p, axis, way):
        """Where one gets to the surface, coming from outside along an axis. p: a place on that line."""
        p = np.atleast_2d(np.array(p, float))
        low, high = {0: (-0.16, self.long + 0.16), 1: (-self.half - 0.1, self.half + 0.1), 2: (0.0, self.high + 0.1)}[axis]
        line = np.linspace(high, low, 240) if way > 0 else np.linspace(low, high, 240)
        q = np.repeat(p, len(line), 0)
        q[:, axis] = np.tile(line, len(p))
        inside = (self(q) < 0).reshape(len(p), -1)
        first = np.argmax(inside, 1)
        out = p.copy()
        out[:, axis] = line[first]
        step = (high - low) / 239 * (1 if way > 0 else -1)
        for _ in range(12):                       # halve it
            step /= 2
            here = self(out) < 0
            out[:, axis] += np.where(here, step, -step)
        return out[0] if len(out) == 1 else out

    def fog_lamp(self):
        """The middle of the one on the side where y is above 0."""
        y, z, _ = self.car["fog"]
        at = np.array((0.0, y, z))
        for _ in range(6):                        # car_shapes.py measures round the corner
            at = self.reach((0, y - 0.9 * at[0], z), 0, -1)
        return at

    # ------------------------------------------------------------ its parts
    def round_lamps(self):
        """[(middle, which way it looks)] of the round lamps on the side where y is above 0. They lean back a little with the nose."""
        out = []
        for y, z, _ in self.car.get("round_") or ():
            at = self.reach((0, y, z), 0, -1)
            out.append((at, shapes.unit(shapes.unit(shapes.ways(self, at[None]))[0] * 0.85 + (-0.28, 0, 0))))
        return out

    def outlines(self):
        """[(name, function of points: below 0 in that part)], the first one that holds counts."""
        car, L = self.car, self.lines
        (x0, z0), (x1, z1), (x2, z2), (x3, z3) = car["screens"]
        cut = self.arch                           # nothing is left there: cars.py makes its inside. The same for a loading bed
        bed = car.get("bed")
        out = [("arch", lambda p: both(self.wheel(p[:, 0], p[:, 2]) - cut, self.half - 0.37 - np.abs(p[:, 1])))]
        if bed:
            out.append(("bed", lambda p: both(area(p[:, 0], p[:, 1], [(bed[0], -self.half + 0.09), (bed[1], -self.half + 0.09), (bed[1], self.half - 0.09), (bed[0], self.half - 0.09)], 0.04), L["top"](p[:, 0]) - 0.1 - p[:, 2])))
        out.append(("under", lambda p: p[:, 2] - car["bottom"] - 0.012 - 0.05 * np.maximum(0, 1 - np.minimum(p[:, 0], self.long - p[:, 0]) / 0.5) ** 2))
        front = lambda p: (np.abs(p[:, 1]) + 0.9 * p[:, 0], p[:, 2])                          # noqa: E731
        rear = lambda p: (np.abs(p[:, 1]) + 0.9 * (self.long - p[:, 0]), p[:, 2])             # noqa: E731
        middle = car["wheels"][0]

        def on(where, corners, r, side):
            whole = [(a, b) for a, b in corners]
            if abs(whole[0][0]) < 1e-6:           # over the middle: the other half too
                whole = whole + [(-a, b) for a, b in whole[::-1] if a > 0]
            return lambda p: both(area(*where(p), whole, r), (p[:, 0] - middle - 0.6) if side < 0 else (middle + 0.6 - p[:, 0]))
        for n, (at, way) in enumerate(self.round_lamps()):
            def disc(p, at=at, way=way, r=car["round_"][n][2]):
                off = np.column_stack((p[:, 0], np.abs(p[:, 1]), p[:, 2])) - at
                return both(np.linalg.norm(off - np.outer(off @ way, way), axis=1) - r, p[:, 0] - 0.5)
            out.append((f"round {n}", disc))
        if car["lamp"]:
            out.append(("lamp", on(front, car["lamp"], 0.012, -1)))
        for n, one in enumerate(car["tails"]):
            out.append((f"tail {n}", on(rear, one, 0.015, 1)))
        for n, one in enumerate(car["grilles"]):
            out.append((f"grille {n}", on(front, one, 0.015, -1)))
        if "corners" in car:                      # round the fog lamps, or instead of them
            corner = on(front, car["corners"], 0.02, -1)
        if "fog" in car:
            y, z, r = car["fog"]
            out.append(("fog", lambda p, y=y, z=z, r=r: both(np.hypot(front(p)[0] - y, p[:, 2] - z) - r, p[:, 0] - 0.6)))
        if "corners" in car:
            out.append(("corner", corner))
        if car.get("canopy"):
            a, b, high = car["canopy"]
            t = L["top"](a)
            pane = [(x3 + 0.17, t + 0.13), (b - 0.17, t + 0.13), (b - 0.3, high - 0.11), (x2 + 0.31, high - 0.11)]
            split_ = (x3 + b) / 2 - 0.08
            for n, side in enumerate((lambda p: p[:, 0] - split_ + 0.008, lambda p: split_ + 0.008 - p[:, 0])):
                out.append((f"canopy glass {n}", lambda p, pane=pane, side=side: both(both(area(p[:, 0], p[:, 2], pane, 0.05), side(p)), 0.5 - np.abs(p[:, 1]))))
            out.append(("canopy frame", lambda p, pane=pane: both(area(p[:, 0], p[:, 2], pane, 0.05) - 0.022, 0.5 - np.abs(p[:, 1]))))
            rear_ = [(-self.half + 0.2, t + 0.06), (self.half - 0.2, t + 0.06), (self.half - 0.31, high - 0.1), (-self.half + 0.31, high - 0.1)]
            out.append(("canopy glass back", lambda p, b=b: both(area(p[:, 1], p[:, 2], rear_, 0.05), b - 0.5 - p[:, 0])))
            out.append(("canopy door", lambda p, b=b: both(area(p[:, 1], p[:, 2], rear_, 0.05) - 0.028, b - 0.5 - p[:, 0])))
            out.append(("canopy", lambda p, b=b: both(both(L["top"](p[:, 0]) + 0.004 - p[:, 2], 0.002 - self.behind(*p.T)), p[:, 0] - b - 0.1)))
        # windows
        g = lambda z: car["cabin"][0] - car["cabin"][1] * (z - L["belt"](2.0))                # noqa: E731
        def screen(a, b, inside, side):           # noqa: E306
            if side < 0:                          # as wide as the cabin at each height
                z = np.linspace(a[1], b[1], 6)
                wide = self.shell(x0 + (z - z0) * (x1 - x0) / (z1 - z0), z) - inside
                pane = list(zip(-wide, z))[::-1] + list(zip(wide, z))
                return lambda p: both(area(p[:, 1], p[:, 2], pane, 0.03), p[:, 0] - x1 - 0.12)
            low, high = min(a[1], b[1]), max(a[1], b[1])
            pane = [(-g(low) + inside, low), (g(low) - inside, low), (g(high) - inside, high), (-g(high) + inside, high)]
            return lambda p: both(area(p[:, 1], p[:, 2], pane, 0.05), (p[:, 0] - x1 - 0.12) if side < 0 else (x2 - 0.25 - p[:, 0]))
        out.append(("windscreen", screen((0, z0 + 0.045), (0, z1 - 0.045), 0.072, -1)))
        out.append(("back window", screen((0, z3 + 0.06), (0, z2 - 0.05), 0.13 if x3 - x2 > 0.2 else 0.17, 1)))
        edge = screen((0, z0 + 0.0), (0, z1 - 0.022), 0.05, -1)
        behind = screen((0, z3 + 0.025), (0, z2 - 0.025), 0.095 if x3 - x2 > 0.2 else 0.135, 1)
        out.append(("screen edge back", lambda p: both(behind(p), 0.012 - self.behind(*p.T) - 0.045)))
        out.append(("screen edge", lambda p: both(edge(p), x0 + 0.13 * (np.abs(p[:, 1]) / self.half) ** 2.5 - 0.02 - p[:, 0])))
        glass = self.window
        upper = lambda p: np.where(p[:, 2] > L["belt"](p[:, 0]) + 0.05, self.shell(p[:, 0], p[:, 2]) - 0.13, self.half * 0.5) - np.abs(p[:, 1])      # noqa: E731
        for n, (a, b) in enumerate(self.panes()):
            out.append((f"window {n}", lambda p, a=a, b=b: both(both(glass(p, 0.0), both(a(p), b(p))), upper(p))))
        out.append(("window edge", lambda p: both(glass(p, 0.02), upper(p))))
        if car.get("soft") or car.get("roof_dark"):
            line = (lambda p: L["belt"](p[:, 0]) + 0.02) if car.get("soft") else (lambda p: L["roof"](p[:, 0]) - 0.092)
            begin = (lambda p: x1 - 0.03 - p[:, 0]) if car.get("soft") else (lambda p: x1 - 0.05 - 0.6 * (z1 - p[:, 2]) - p[:, 0])
            out.append(("roof", lambda p: both(both(line(p) - p[:, 2], begin(p)), p[:, 0] - (x3 if car.get("soft") else x2 + 0.1))))
        # doors
        sill, doors = car["sill"], car["doors"]
        lower = lambda p, a, b: both(both(a - p[:, 0], p[:, 0] - b), both(sill - p[:, 2], p[:, 2] - L["belt"](p[:, 0]) - 0.03), 0.09)        # noqa: E731

        def door(a, b, n):
            def inside(p):
                x = p[:, 0]
                frame = both(glass(p, 0.0), both(a - 0.25 - x if n == 0 else a - x, x - b - (0.3 if n == len(doors) - 2 and n else 0)))
                return both(both(either(lower(p, a, b), frame, 0.0), self.arch + 0.05 - self.wheel(x, p[:, 2])), upper(p))
            return inside
        for n, (a, b) in enumerate(zip(doors, doors[1:])):
            out.append((f"door {n}", door(a, b, n)))
        if "slide" in car:
            a, b = car["slide"]
            out.append(("slide", lambda p: both(both(both(a - p[:, 0], p[:, 0] - b), both(sill - p[:, 2], p[:, 2] - self.high + 0.2)), upper(p))))
        if car.get("clad"):
            out.append(("clad", lambda p: both(np.minimum(self.wheel(p[:, 0], p[:, 2]) - self.arch - car["clad"], both(p[:, 2] - car.get("skirt", sill) + 0.012, both(car["wheels"][0] - p[:, 0], p[:, 0] - car["wheels"][1]))), self.half * 0.55 - np.abs(p[:, 1]))))
        if "beam" in car:
            a, b, _ = car["beam"]
            out.append(("beam", lambda p: both(np.abs(p[:, 2] - (a + b) / 2) - (b - a) / 2 - 0.013, np.minimum(p[:, 0] - car["wheels"][0] + self.arch + 0.02, car["wheels"][1] + self.arch + 0.02 - p[:, 0]))))
        if "bumper" in car:
            out.append(("valance", lambda p: both(both(p[:, 2] - car["bottom"] - 0.13 + 0.06 * (p[:, 1] / self.half) ** 4, np.abs(p[:, 1]) - self.half * 0.8, 0.03), self.long - 0.45 - p[:, 0])))
            out.append(("bumper front", lambda p: both(p[:, 2] - self.bumper(p[:, 0], 0), p[:, 0] - car["wheels"][0] + self.arch * 0.5)))
            out.append(("bumper back", lambda p: both(p[:, 2] - self.bumper(p[:, 0], 1), car["wheels"][1] + self.arch * 0.2 - p[:, 0])))
        if not bed and not car.get("canopy"):
            top = x2 - 0.06 if x3 - x2 < 0.7 else x3 - 0.04
            out.append(("lid", lambda p: both(both(np.abs(p[:, 1]) - car["lid_wide"] - 0.03, top - p[:, 0]), car["lid"] - p[:, 2])))
        else:
            out.append(("lid", lambda p: both(both(np.abs(p[:, 1]) - 0.74, self.long - 0.06 - p[:, 0]), both(car["lid"] - p[:, 2], p[:, 2] - L["top"](p[:, 0]) + 0.004))))
        out.append(("hood", lambda p: both(both(np.abs(p[:, 1]) - self.half * (0.82 if self.corner > 0.05 else 0.88) + 0.12 * np.clip(0.4 - p[:, 0], 0, 1), p[:, 0] - x0 + 0.045 - 0.13 * (p[:, 1] / self.half) ** 2),
                                            both(0.07 + 0.2 * (np.abs(p[:, 1]) / self.half) ** 3 * (self.corner > 0.05) - p[:, 0], L["top"](p[:, 0]) - 0.075 - p[:, 2]))))
        out.append(("cowl", lambda p: both(both(p[:, 0] - x0 - 0.12, x0 - 0.05 - p[:, 0] + 0.13 * (p[:, 1] / self.half) ** 2), both(np.abs(p[:, 1]) - self.half * 0.84, L["top"](p[:, 0]) - 0.08 - p[:, 2]))))
        if not bed and not self.car.get("spare") and not car.get("canopy") and "slide" not in car:
            x, z = car["wheels"][1] - 0.02, self.r + self.arch + 0.13
            out.append(("flap", lambda p: both(both(area(p[:, 0], p[:, 2], [(x - 0.08, z - 0.07), (x + 0.08, z - 0.07), (x + 0.08, z + 0.07), (x - 0.08, z + 0.07)], 0.03), p[:, 2] - L["belt"](x) + 0.06), 0.3 - p[:, 1])))
        return out

    def window(self, p, more=0.0):
        """All side windows together, more: that much larger."""
        return area(p[:, 0], p[:, 2], self.car["window"], 0.035) - more

    def panes(self):
        """For each side window, two functions that are below 0 between its pillars."""
        cuts = []
        for one in self.car["pillars"]:
            x, thick = one if isinstance(one, tuple) else (one, 0.042)
            low, high = (x + 0.012, x - 0.022) if self.corner > 0.045 else (x, x - 0.01)
            (_, a), (_, b) = (0, self.lines["belt"](low)), (0, self.high - 0.1)
            cuts.append((lambda p, low=low, high=high, a=a, b=b: p[:, 0] - low - (high - low) * (p[:, 2] - a) / (b - a), thick))
        first = lambda p: np.full(len(p), -1.0)                                               # noqa: E731
        before = [first] + [lambda p, c=c, t=t: t - c(p) for c, t in cuts]
        after = [lambda p, c=c, t=t: c(p) + t for c, t in cuts] + [first]
        return list(zip(before, after))

    def surface(self):
        """(points, triangles, which way they look, the names of the parts, which part each triangle is)"""
        if self.made is None:
            cell = 0.046 if self.detail else 0.1
            points, tri = shapes.skin(self, (-0.12, -self.half - 0.12, self.car["bottom"] - 0.08), (self.long + 0.12, self.half + 0.12, self.high + 0.08), cell)
            back = lambda p: shapes.onto(self, p, cell * 0.4, 2)                              # noqa: E731
            parts = self.outlines()
            skip = () if self.detail else ("cowl", "flap", "screen edge", "hood", "lid", "bumper", "fog", "valance", "window edge", "door", "slide")
            parts = [one for one in parts if not one[0].startswith(skip)] if skip else parts
            if self.detail:                       # finer where lamps and grilles are
                for name, where in parts:
                    if name.startswith(("grille", "corner", "lamp", "round", "fog", "tail", "beam")):
                        points, tri = shapes.finer(points, tri, where(points[tri].mean(1)) < cell * 0.7, back)
                for name, where in parts:         # and finer still along the edges of lamps
                    if name.startswith(("lamp", "round", "tail")):
                        points, tri = shapes.finer(points, tri, np.abs(where(points[tri].mean(1))) < cell * 0.26, back)
            if self.detail and "bumper" in self.car:
                q = points[tri].mean(1)
                end = np.minimum(q[:, 0], self.long - q[:, 0]) < 0.6
                points, tri = shapes.finer(points, tri, end & (np.minimum(*(np.abs(q[:, 2] - self.bumper(q[:, 0], n)) for n in (0, 1))) < cell), back)
            if self.detail:                       # corners of triangles exactly on the lines pressed into the sides
                for line, a, b, _, wide, way in self.creases:
                    at = lambda q: q[:, 2] - line(q[:, 0])                                    # noqa: E731, B023
                    q = points[tri].mean(1)
                    side = (np.abs(q[:, 1]) > self.half * 0.8) & (q[:, 0] > a) & (q[:, 0] < b)
                    points, tri = shapes.finer(points, tri, side & (np.abs(at(q)) < cell * 0.6), back)
                    value = np.where((points[:, 0] > a) & (points[:, 0] < b) & (np.abs(points[:, 1]) > self.half * 0.75), at(points), 1.0)
                    points, tri = shapes.split(points, tri, value, None, 0.002)
                    value = np.where((points[:, 0] > a) & (points[:, 0] < b) & (np.abs(points[:, 1]) > self.half * 0.75), at(points) + way * 0.0055, 1.0)
                    points, tri = shapes.split(points, tri, value, back, 0.001)               # a narrow strip next to it, so that it is as sharp everywhere
                if "dome" in self.car:            # the edges on the bonnet
                    (a, b, _), x0 = self.car["dome"], self.car["screens"][0][0]
                    for wide in (1.4, 0.8):
                        q = points[tri].mean(1)
                        points, tri = shapes.finer(points, tri, (np.abs(a + (b - a) * np.clip(q[:, 0] / x0, 0, 1) - np.abs(q[:, 1])) < cell * wide) & (q[:, 0] < x0) & (q[:, 2] > self.lines["top"](q[:, 0]) - 0.1), back)
                for name, where in parts:         # so that corners of doors come out round
                    if name.startswith(("door", "slide", "hood", "lid", "canopy", "windscreen", "window edge", "back window", "flap")):
                        points, tri = shapes.finer(points, tri, np.abs(where(points[tri].mean(1))) < cell * 0.3, back)
            fixed = np.zeros(len(points), bool)   # those that already lie on an outline, or on a line in the sides
            for line, a, b, *_ in self.creases if self.detail else ():
                fixed |= (np.abs(points[:, 2] - line(points[:, 0])) < 0.0025) & (points[:, 0] > a) & (points[:, 0] < b) & (np.abs(points[:, 1]) > self.half * 0.75)
            for name, where in parts:
                value = where(points)
                if self.detail:
                    near = np.flatnonzero((np.abs(value) < 0.008) & ~fixed)
                    if len(near):
                        p, v = points[near], value[near]
                        way = np.stack([(where(p + step) - where(p - step)) / 0.002 for step in np.eye(3) * 0.001], 1)
                        size = np.linalg.norm(way, axis=1)
                        good = (size > 0.5) & (size < 1.6)
                        moved = back(p[good] - way[good] * (v[good] / size[good] ** 2)[:, None])
                        fine = np.abs(where(moved)) < 0.0011
                        near = near[good][fine]
                        old, new = points, points.copy()
                        new[near] = moved[fine]
                        touched = tri[np.isin(tri, near).any(1)]
                        for _ in range(4):        # not where a triangle would turn over or become a splinter
                            n0, n1 = (np.cross(q[touched[:, 1]] - q[touched[:, 0]], q[touched[:, 2]] - q[touched[:, 0]]) for q in (old, new))
                            bad = (n0 * n1).sum(1) < 0.12 * (n0 * n0).sum(1)
                            if not bad.any():
                                break
                            again = np.unique(touched[bad])
                            new[again] = old[again]
                        stay = np.abs(new[near] - old[near]).sum(1) > 0
                        points, near = new, near[stay | (np.abs(value[near]) < 0.0011)]
                        value[near] = 0.0
                        fixed[near] = True
                many = len(points)
                points, tri = shapes.split(points, tri, value, back, 0.0012 if self.detail else 0.004)
                fixed = np.concatenate((fixed | (np.abs(value) < 0.0012), np.ones(len(points) - many, bool)))
            middle = points[tri].mean(1)
            which = np.full(len(tri), len(parts))
            for n in range(len(parts) - 1, -1, -1):
                which[parts[n][1](middle) < 0] = n
            look = points.copy()                  # on a sharp line all points look the way the side above it does, or its edge would waver
            for line, a, b, _, _, way in self.creases if self.detail else ():
                off = points[:, 2] - line(points[:, 0])
                on = (np.abs(off) < 0.0028) & (points[:, 0] > a) & (points[:, 0] < b) & (np.abs(points[:, 1]) > self.half * 0.7)
                look[on, 2] += way * 0.0045 - off[on]
            self.made = points, tri, shapes.unit(shapes.ways(self, look)), [name for name, _ in parts] + ["body"], which
        return self.made

    def part(self, names, keep=None):
        """Points, triangles and normals of some parts together. keep: function of the middles of triangles, which ones to keep."""
        points, tri, normal, all_, which = self.surface()
        wanted = np.isin(which, [n for n, name in enumerate(all_) if name in names])
        if keep is not None:
            wanted &= keep(points[tri].mean(1))
        p, t, used = shapes.alone(points, tri[wanted]) if wanted.any() else (np.empty((0, 3)), np.empty((0, 3), int), [])
        return p, t, normal[used] if len(used) else p
