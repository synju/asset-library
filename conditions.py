"""The lighting conditions a room can have. lighting.py sets them up in Blender; the training
rooms are drawn from the same numbers."""

OUTSIDE_LAMPS = "Outside lamp", "Yard lamp"
LAMPS = ("Strip light", "Bare bulb", "Desk lamp", "Power tools", *OUTSIDE_LAMPS)
WARM, COOL = (1.0, 0.72, 0.42), (0.84, 0.93, 1.0)

# sky: strength, colour (None is the photographed sky)     sun: the way it shines, strength, colour, softness
# window: watts per square metre, colour                   view: brightness, tint
# lamps: which are on, with colour (None is its own) and power
CONDITIONS = {
    "morning": dict(sky=(0.8, None), sun=((-0.95, -0.7, -0.42), 7.0, (1, 0.76, 0.52), 0.01), window=(34, (0.84, 0.92, 1)),
                    view=(1.0, (1, 0.92, 0.82)), lamps={}, exposure=1.4),
    "midday": dict(sky=(1.0, None), sun=((-0.55, -1.0, -0.85), 7.0, (1, 0.9, 0.76), 0.009), window=(58, (0.8, 0.9, 1)),
                   view=(1.3, (1, 1, 1)), lamps={"Strip light": (None, 1), "Bare bulb": (None, 1), "Desk lamp": (None, 1)}, exposure=1.3),
    "overcast": dict(sky=(0.9, (0.75, 0.82, 0.9)), sun=((-0.55, -1.0, -0.85), 2.2, (1, 0.97, 0.93), 0.03), window=(75, (0.86, 0.93, 1)),
                     view=(1.0, (0.86, 0.93, 1)), lamps={}, exposure=1.2),
    "sunset": dict(sky=(0.5, (1, 0.78, 0.72)), sun=((-0.6, -1.0, -0.3), 7.0, (1, 0.45, 0.17), 0.012), window=(20, (1, 0.8, 0.74)),
                   view=(0.55, (1, 0.68, 0.5)), lamps={"Desk lamp": (None, 1)}, exposure=1.5),
    "dusk": dict(sky=(0.06, (0.35, 0.5, 1)), sun=None, window=(5, (0.32, 0.48, 1)),
                 view=(0.07, (0.36, 0.52, 1)), lamps={"Desk lamp": (WARM, 4), "Bare bulb": (WARM, 6)}, exposure=2.9),
    "night-bulbs": dict(sky=(0.004, (0.3, 0.45, 1)), sun=None, window=(0.15, (0.3, 0.45, 1)),
                        view=(0.008, (0.4, 0.55, 1)), lamps={"Bare bulb": (WARM, 8), "Desk lamp": (WARM, 4)}, exposure=3.3),
    "night-strips": dict(sky=(0.004, (0.3, 0.45, 1)), sun=None, window=(0.1, (0.3, 0.45, 1)),
                         view=(0.008, (0.4, 0.55, 1)), lamps={"Strip light": (COOL, 5)}, exposure=2.3),
    "work-light": dict(sky=(0.002, (0.3, 0.45, 1)), sun=None, window=(0.05, (0.3, 0.45, 1)),
                       view=(0.004, (0.4, 0.55, 1)), lamps={"Power tools": ((1, 0.95, 0.88), 6)}, exposure=2.2),
    "moonlight": dict(sky=(0.01, (0.3, 0.45, 1)), sun=((-0.55, -1.0, -0.85), 0.35, (0.55, 0.7, 1), 0.01), window=(0.9, (0.4, 0.56, 1)),
                      view=(0.006, (0.36, 0.52, 1)), lamps={}, exposure=5.0),
    "street-light": dict(sky=(0.004, (0.3, 0.4, 0.9)), sun=((-0.45, -1.0, -0.5), 0.8, (1, 0.5, 0.12), 0.03), window=(0.8, (1, 0.52, 0.16)),
                         view=(0.006, (1, 0.55, 0.22)), lamps={}, exposure=4.6),
}


# Rooms were lit by eye, with weak light outside. What comes in at their windows is right (about 450 lux on a
# dull day), so the light outside is really this many times stronger: as bright as the windows make it. Less when lamps are lit.
OUTER = {"morning": 30, "midday": 40, "overcast": 30, "sunset": 14, "dusk": 4, "night-bulbs": 3, "night-strips": 3, "work-light": 3, "moonlight": 35, "street-light": 40}
PHOTO = 0.342, 0.434, 0.569                       # how bright the photographed sky is, without its sun
DARK = "dusk", "night-bulbs", "night-strips", "work-light", "moonlight", "street-light"          # when lamps outside are lit, if any are
for _name in DARK[:4]:                            # by moonlight and street light they are off, or there would be none of that left
    CONDITIONS[_name]["lamps"].update({_kind: (WARM, 1) for _kind in OUTSIDE_LAMPS})


# How bright the middle of a picture looks, by eye: evenings are not to look like noon.
LOOKS = {"midday": 0.17, "morning": 0.16, "overcast": 0.16, "sunset": 0.17, "dusk": 0.062}
NIGHT_LOOKS = 0.055


def sky_of(name):
    """How bright the open sky is, before OUTER."""
    strength, colour = CONDITIONS[name]["sky"]
    return tuple(strength * c for c in colour or PHOTO)


def lamps_of(name):
    """(the lamps of this condition with their colour and power, whether they are on). When none is,
    those of midday: a room keeps the light of its lamps apart, so they can be switched on."""
    own = CONDITIONS[name]["lamps"]
    outside = {kind: (WARM, 1) for kind in OUTSIDE_LAMPS} if name in DARK else {}
    return own or {**CONDITIONS["midday"]["lamps"], **outside}, bool(own)
