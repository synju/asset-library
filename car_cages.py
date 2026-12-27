"""Finds the net of each car (cage.py) in the folder cages: a file for each, named as in car_shapes.py with _ for a space, with DESIGN in it. The places in them were
laid out by hand from photos of common real cars; the designs are our own. Metres. Rows: -2 and -1 underneath, 0 and 1 the sill, 2 the crease low in the doors, 3 the
top of the wheel arches and the edge of the bumpers, 4 the shoulder, 5 the belt line, 6 the edge of the bonnet, the pillars and the roof, 7 to 10 over the bonnet,
screens and roof to the middle."""

import importlib
from pathlib import Path


class Rows:
    """Helps to write rows down. x: where each column usually is, long: of the car."""

    def __init__(self, columns, x, long):
        self.columns, self.x, self.long = columns, dict(zip(columns, x)), long

    def line(self, z, y, **at):
        """A row along the middle of the car, with the places that differ given by column: (x, y, z), None for as usual."""
        return [tuple(b if a is None else a for a, b in zip(at.get(c) or (None,) * 3, (self.x[c], y, z))) for c in self.columns]

    def ends(self, front, z, back, zb, wide=0.0, nose=((0, 0), (0.18, 0.006), (0.34, 0.03), (0.475, 0.072), (0.605, 0.145)), tail=((0, 0), (0.18, 0.004), (0.34, 0.018), (0.475, 0.044), (0.62, 0.096))):
        """The round ends of a row, f0 to f4 and g0 to g4: how far from the nose and the tail its middle is, and how high it is there. nose, tail: (y, how far back)."""
        out = {f"f{n}": (front + x, y * (1 + wide), z) for n, (y, x) in enumerate(nose)}
        out.update({f"g{n}": (self.long - back - x, y * (1 + wide), zb) for n, (y, x) in enumerate(tail)})
        return out


class Cages:
    """Kind of car -> its design, read when it is asked for."""
    here = Path(__file__).resolve().parent / "cages"

    def __contains__(self, kind):
        return (self.here / f"{kind.replace(' ', '_')}.py").exists()

    def __getitem__(self, kind):
        return importlib.import_module(f"cages.{kind.replace(' ', '_')}").DESIGN


CAGES = Cages()
