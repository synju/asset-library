# Rules for the shared asset library

What is where, and how to use it: `README.md`.

## Lamps: no lamp model may leak light

Light only leaves a lamp where it really could: never through a shade, housing, base plate or the wall behind it.
This holds for every model that glows, new or changed, not only the one a fault was seen on.

How a lamp is modelled:

- The glowing part is its own material with `glow`, on a closed shape. Nothing else in the model gets that material.
- Shades, housings and base plates are closed or overlap where they meet. A gap of a millimetre is a beam of light on the floor.
- What should let light through is `glass(...)`. Everything else blocks it.
- The glowing part sits free in its shade or on its holder. A side set into something solid is fine: it does not shine.
- Light sources that stand apart (up and down, spots on a rail, two floodlights) are separate shapes, more than 1 cm apart,
  4 at most on one thing. Each is then a lamp of its own. More than 4 count as one string of small bulbs.
- A new item that glows goes into `LAMPS` in `conditions.py`, or it shines but casts no shadows of its own.

How its light is worked out (`lamps_in` and `Glow` in `glow.py`, `glow` in `fast/glow.c`):

- Only the glowing surface itself is left out of what blocks a lamp's light. Never leave out a box or a distance around it:
  that cuts holes in shades and base plates.
- The light starts at the middle of the part that shines freely, never at a point inside the housing or between two sources.
- An app that draws the light itself follows the same two rules.

## Cars: read cars.md first

`cars.md` is a mandatory reference for anything about cars: making one, changing one, or putting them in a plot.
Go through its list of details with close-up pictures before calling a car done, and brief every agent that works on cars to do the same.
