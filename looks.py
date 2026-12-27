"""Swaps the textures of anything already built.

dress(thing, look) gives an object other woods, paints, metals and plastics. The same
look number always gives the same result, and there is no limit to the numbers. Every
model works, because each material remembers what it was made from: wood is swapped
for wood, paint for paint. Things that only make sense one way (coffee, paper, lit
bulbs, holes) stay as they are.

switch(thing, on, colour, power) turns the lamps inside an object on or off.
"""

import colorsys
import json
import random

import kit
from kit import art, cardboard, glass, leaf, paint, plain, scan

# Scanned surfaces that can stand in for each other: (texture, metres per copy, settings).
# turn: the grain runs up the picture.
FAMILIES = {
    "fine wood": [("plywood", 0.7, dict(value=1.35)), ("wood_table_worn", 0.9, dict(value=1.5)),
                  ("fine_grained_wood", 0.6, dict(value=1.4)), ("dark_wood", 1.3, dict(value=1.2)),
                  ("kitchen_wood", 0.7, dict(value=1.4, turn=True)), ("rosewood_veneer1", 1.6, dict(value=1.1, turn=True)),
                  ("wood_table_001", 1.4, dict(value=1.6, turn=True)), ("plywood", 0.7, dict(value=1.95, saturation=0.65)),
                  ("plywood", 0.8, dict(value=0.7, saturation=0.9)), ("wood_table_worn", 0.9, dict(value=2.0, saturation=0.55))],
    "rough wood": [("rough_wood", 0.8, dict(turn=True)), ("rough_wood", 0.8, dict(turn=True, value=0.55)),
                   ("rough_wood", 0.7, dict(turn=True, tint=(1.0, 0.72, 0.48), value=1.2)),
                   ("rough_wood", 0.9, dict(turn=True, value=1.5, saturation=0.5)),
                   ("wood_peeling_paint_weathered", 0.8, dict(value=1.2)), ("fine_grained_wood", 0.7, dict(value=0.9))],
    "boards": [("weathered_planks", 1.6, dict(value=1.5, turn=True)), ("wood_planks", 1.5, dict(value=1.2)),
               ("brown_planks_03", 1.0, dict(value=1.2, turn=True)), ("green_rough_planks", 1.5, {}),
               ("blue_painted_planks", 1.0, {}), ("wood_floor_worn", 2.0, dict(value=1.1)), ("old_wood_floor", 3.0, dict(value=1.4))],
    "wall": [("factory_brick", 1.2, {}), ("painted_plaster_wall", 2.0, dict(value=1.15)), ("concrete_wall_008", 2.7, dict(saturation=0.35)),
             ("painted_brick", 1.8, dict(saturation=0.06, value=1.05)), ("painted_brick", 1.8, dict(saturation=0.7)),
             ("red_brick_03", 1.0, {}), ("brick_wall_001", 1.1, {}), ("concrete_brick_wall_001", 1.5, {}), ("damaged_plaster", 1.9, {}),
             ("peeling_painted_wall", 1.8, {}), ("peeling_painted_wall", 1.8, dict(tint=(0.55, 0.95, 0.9))), ("yellow_plaster", 2.0, {}),
             ("white_rough_plaster", 1.0, {}), ("long_white_tiles", 1.3, {}), ("decrepit_wallpaper", 2.5, dict(value=1.3)),
             ("red_plaster_weathered", 2.0, {}), ("painted_plaster_wall", 2.0, dict(tint=(0.5, 0.68, 0.62), value=1.2)),
             ("painted_plaster_wall", 2.0, dict(tint=(0.36, 0.46, 0.62), value=1.2)), ("dirty_concrete", 3.0, {}),
             ("wood_planks", 1.5, dict(value=1.2)), ("corrugated_iron_02", 2.7, dict(value=1.6, metal=0.6))],
    "floor": [("concrete_floor_worn_001", 3.0, {}), ("concrete_floor_worn_001", 3.0, dict(tint=(1.0, 0.62, 0.5), value=1.4)),
              ("concrete_floor_worn_001", 3.0, dict(value=1.8)), ("old_wood_floor", 3.0, dict(value=1.3)), ("rubber_tiles", 2.0, dict(value=1.4)),
              ("concrete_floor_painted", 2.0, dict(value=1.1, saturation=0.55)), ("hangar_concrete_floor", 2.0, dict(value=1.6)),
              ("dirty_concrete", 3.0, {}), ("interior_tiles", 1.9, {}), ("square_tiles_03", 2.0, {}), ("granite_tile", 2.3, {}),
              ("wood_floor_worn", 2.0, {}), ("terrazzo_tiles", 2.0, dict(saturation=0.5, value=1.2)), ("wood_planks", 1.5, dict(value=0.9)),
              ("metal_plate", 0.5, dict(saturation=0.25, value=1.3, metal=0.8))],
    "ceiling": [("painted_plaster_wall", 2.0, dict(value=1.3)), ("corrugated_iron_02", 2.7, dict(value=1.6, metal=0.6)),
                ("wood_planks", 1.5, dict(value=1.2)), ("white_rough_plaster", 1.0, dict(value=1.1)), ("concrete_wall_008", 2.7, dict(saturation=0.3)),
                ("weathered_planks", 1.8, dict(value=1.3)), ("dirty_concrete", 3.0, {}), ("rusty_painted_metal", 2.2, dict(saturation=0.4))],
    "sheet metal": [("rusty_metal_02", 1.6, dict(saturation=0.35, value=0.75, metal=0.75)), ("rusty_metal_04", 2.0, dict(metal=0.4)),
                    ("rusty_metal_03", 1.4, dict(metal=0.2)), ("green_metal_rust", 1.0, dict(metal=0.2, value=1.2)),
                    ("blue_metal_plate", 2.5, dict(metal=0.2, value=1.2)), ("rusty_metal_02", 2.5, dict(saturation=0.08, value=0.62, metal=0.9, rough=0.36, bump=0.3))],
    "facade": [("factory_brick", 1.2, {}), ("red_brick_03", 1.0, {}), ("brick_wall_001", 1.1, {}), ("concrete_brick_wall_001", 1.5, {}),
               ("painted_brick", 1.8, dict(saturation=0.06, value=1.05)), ("painted_brick", 1.8, dict(saturation=0.7)), ("painted_plaster_wall", 2.0, dict(value=1.5, saturation=0.5)),
               ("yellow_plaster", 2.0, {}), ("damaged_plaster", 2.6, {}), ("red_plaster_weathered", 2.0, {}), ("painted_plaster_wall", 2.0, dict(value=1.2)),
               ("painted_plaster_wall", 2.0, dict(tint=(0.95, 0.84, 0.66), value=1.15)), ("concrete_wall_008", 2.7, dict(saturation=0.35))],
    "outer sheet": [("corrugated_iron_02", 2.7, dict(value=1.6, metal=0.6)), ("corrugated_iron_02", 2.7, dict(value=1.2, metal=0.3, tint=(0.45, 0.7, 0.55))),
                    ("corrugated_iron_02", 2.7, dict(value=1.2, metal=0.3, tint=(0.5, 0.62, 0.85))), ("corrugated_iron_02", 2.7, dict(value=1.1, metal=0.2, tint=(1.0, 0.5, 0.36)))],
    "outer boards": [("weathered_planks", 1.6, dict(value=1.2)), ("weathered_planks", 1.6, dict(value=0.5, saturation=0.6)), ("green_rough_planks", 1.5, {}),
                     ("wood_planks", 1.5, dict(value=1.0)), ("brown_planks_03", 1.0, dict(value=1.0))],
    "lintel": [("concrete_wall_008", 2.7, dict(saturation=0.25)), ("concrete_wall_008", 2.7, dict(saturation=0.2, value=0.75)),
               ("concrete_wall_008", 2.7, dict(saturation=0.25, value=1.3)), ("hangar_concrete_floor", 2.0, dict(saturation=0.5, value=1.6))],
    "roof clay": [("red_plaster_weathered", 2.0, {}), ("red_plaster_weathered", 2.0, dict(value=0.65, saturation=0.8)), ("red_plaster_weathered", 1.7, dict(value=1.2, saturation=0.9)),
                  ("dirty_concrete", 2.0, dict(value=1.0, saturation=0.4)), ("red_plaster_weathered", 2.0, dict(value=0.4, saturation=0.3))],
    "roof slate": [("factory_brick", 2.6, dict(saturation=0.08, value=0.7)), ("factory_brick", 2.6, dict(saturation=0.1, value=0.45, tint=(0.8, 0.9, 1.0))),
                   ("factory_brick", 2.6, dict(saturation=0.5, value=0.6)), ("factory_brick", 2.6, dict(saturation=0.05, value=0.8, tint=(0.75, 0.9, 0.78)))],
    "roof felt": [("dirty_concrete", 1.6, dict(value=0.6)), ("dirty_concrete", 1.6, dict(value=0.6, tint=(1.0, 0.5, 0.4))), ("dirty_concrete", 1.6, dict(value=0.7, tint=(0.55, 0.85, 0.6)))],
    "roof gravel": [("dirty_concrete", 1.1, dict(value=1.2)), ("dirty_concrete", 1.1, dict(value=0.7)), ("concrete_floor_worn_001", 1.5, dict(value=1.4))],
    "wall stone": [("concrete_wall_008", 0.9, dict(saturation=0.5, tint=(1, 0.93, 0.82), value=0.9)), ("concrete_wall_008", 0.9, dict(saturation=0.3, value=0.65)),
                   ("concrete_wall_008", 0.9, dict(tint=(1, 0.82, 0.62), value=0.95)), ("concrete_wall_008", 0.9, dict(tint=(0.85, 0.9, 1), value=0.8))],
    "gravel": [("gravel_floor_02", 2.0, dict(value=0.85)), ("gravel_floor_02", 2.0, dict(value=0.55, saturation=0.7)), ("gravel_floor_02", 2.0, dict(tint=(1.0, 0.84, 0.66), value=0.85)), ("yard_gravel", 1.6, {}), ("yard_gravel", 1.6, dict(value=1.35, saturation=0.5)), ("yard_gravel", 1.6, dict(tint=(1.0, 0.82, 0.64), value=1.2)), ("yard_gravel", 1.9, dict(value=0.7, saturation=0.4))],
    "dirt": [("dirt", 2.0, dict(value=1.2)), ("dirt", 2.0, dict(value=0.9)), ("dirt", 2.0, dict(tint=(1.0, 0.8, 0.62), value=1.4)), ("yard_dirt", 2.6, {}), ("yard_dirt", 2.6, dict(value=0.7)), ("yard_dirt", 2.6, dict(tint=(1.0, 0.75, 0.58), value=1.15)), ("yard_dirt", 2.6, dict(saturation=0.6, value=1.3))],
    "slabs": [("concrete_tiles_02", 1.825, dict(value=1.5)), ("concrete_tiles_02", 1.825, dict(value=1.1)), ("concrete_tiles_02", 1.825, dict(tint=(1.0, 0.88, 0.72), value=1.5)), ("yard_slabs", 2.0, {}), ("yard_slabs", 2.0, dict(value=0.75)), ("yard_slabs", 1.6, dict(tint=(1.0, 0.86, 0.7))), ("yard_slabs", 2.4, dict(value=1.2))],
    "paving": [("red_brick_pavers", 1.8, dict(value=1.25)), ("red_brick_pavers", 1.8, dict(value=1.4, saturation=0.45)), ("red_brick_pavers", 1.8, dict(value=1.5, saturation=0.08)), ("yard_paving", 1.6, {}), ("yard_paving", 1.6, dict(saturation=0.1, value=1.15)), ("yard_paving", 1.6, dict(saturation=0.5, value=0.75)), ("yard_paving", 1.6, dict(tint=(1.0, 0.95, 0.65), value=1.3, saturation=0.8))],
    "lawn": [("yard_grass", 1.2, {}), ("yard_grass", 1.2, dict(value=0.8)), ("yard_grass", 1.3, dict(tint=(1.15, 1.0, 0.75), value=1.1)), ("yard_grass", 1.2, dict(saturation=0.85, value=0.95))],
    "soil": [("farm_soil", 2.0, {}), ("farm_soil", 2.0, dict(value=0.7)), ("farm_soil", 2.0, dict(tint=(1.0, 0.86, 0.72), value=1.25)), ("yard_soil", 1.4, {}), ("yard_soil", 1.4, dict(value=0.75)), ("yard_soil", 1.4, dict(tint=(1.0, 0.85, 0.7), value=1.3))],
    "potting": [("farm_soil", 0.9, dict(value=0.7)), ("yard_potting", 0.35, {}), ("yard_potting", 0.35, dict(value=1.35)), ("yard_potting", 0.35, dict(value=1.15, tint=(1.0, 0.86, 0.72)))],
    "bark": [("bark_brown_02", 1.0, {}), ("bark_brown_02", 1.0, dict(value=0.75, saturation=0.7)), ("bark_brown_02", 1.0, dict(value=1.15, saturation=0.5)), ("yard_bark", 0.8, {}), ("yard_bark", 0.8, dict(value=0.7)), ("yard_bark", 0.7, dict(value=1.3, saturation=0.7)), ("yard_bark", 0.9, dict(tint=(1.0, 0.85, 0.72)))],
    "birch": [("yard_birch", 0.6, {}), ("yard_birch", 0.6, dict(value=0.85))],
    "asphalt": [("asphalt_02", 3.0, {}), ("asphalt_02", 3.0, dict(value=0.7)), ("asphalt_02", 3.0, dict(value=1.3)), ("yard_asphalt", 2.0, {}), ("yard_asphalt", 2.0, dict(value=1.6)), ("yard_asphalt", 2.3, dict(value=1.25))],
    "yard brick": [("factory_brick", 1.2, {}), ("red_brick_03", 1.0, {}), ("brick_wall_001", 1.1, {}), ("painted_brick", 1.8, dict(saturation=0.06, value=1.05)), ("painted_brick", 1.8, dict(saturation=0.7))],
    "yard plaster": [("painted_plaster_wall", 2.0, dict(value=1.4, saturation=0.6)), ("yellow_plaster", 2.0, {}), ("damaged_plaster", 2.6, {}), ("red_plaster_weathered", 2.0, {}), ("painted_plaster_wall", 2.0, dict(tint=(0.95, 0.84, 0.66), value=1.15))],
    "hard ground": [("hangar_concrete_floor", 2.6, dict(value=1.5)), ("concrete_wall_008", 2.7, dict(saturation=0.2, value=1.1)), ("concrete_floor_worn_001", 3.4, dict(value=1.6)),
                    ("hangar_concrete_floor", 2.6, dict(value=0.9)), ("concrete_floor_worn_001", 3.0, dict(value=1.1))],
    "tiles": [("long_white_tiles", 1.3, {}), ("long_white_tiles", 1.3, dict(tint=(0.55, 0.78, 0.72))), ("long_white_tiles", 1.3, dict(tint=(0.5, 0.66, 0.85))),
              ("long_white_tiles", 1.3, dict(tint=(0.95, 0.85, 0.62))), ("square_tiles_03", 2.0, {}), ("square_tiles_03", 2.0, dict(value=1.5, saturation=0.5)),
              ("granite_tile", 2.3, dict(value=1.4)), ("terrazzo_tiles", 2.0, dict(saturation=0.5, value=1.3)), ("interior_tiles", 1.9, dict(value=1.2))],
    "cloth": [("denim_fabric", 0.4, dict(tint=(0.95, 0.7, 0.5), saturation=0.25)), ("denim_fabric", 0.4, {}), ("fabric_pattern_05", 0.5, {}),
              ("denim_fabric", 0.4, dict(saturation=0.1, value=1.5)), ("denim_fabric", 0.4, dict(saturation=0.1, value=0.3)),
              ("denim_fabric", 0.4, dict(tint=(1.0, 0.3, 0.2), saturation=0.2, value=1.2)), ("denim_fabric", 0.4, dict(tint=(0.4, 0.7, 0.35), saturation=0.2))],
    "cabin cloth": [("denim_fabric", 0.3, dict(saturation=0.05, value=0.42)), ("denim_fabric", 0.3, dict(saturation=0.05, value=0.75)), ("fabric_pattern_05", 0.3, dict(saturation=0.15, value=0.45)),
                    ("denim_fabric", 0.3, dict(saturation=0.35, value=0.55)), ("fabric_pattern_05", 0.35, dict(saturation=0.5, value=0.6)), ("denim_fabric", 0.3, dict(saturation=0.15, value=1.1, tint=(1.0, 0.88, 0.7)))],
    "stone": [("concrete_wall_008", 2.7, dict(saturation=0.3)), ("dirty_concrete", 3.0, {}), ("granite_tile", 2.3, {}),
              ("terrazzo_tiles", 2.0, dict(saturation=0.4, value=1.3)), ("hangar_concrete_floor", 2.0, dict(value=1.4))],
}
# Which family a texture belongs to when the model did not say.
KIND = {"plywood": "fine wood", "wood_table_worn": "fine wood", "fine_grained_wood": "fine wood", "dark_wood": "fine wood",
        "kitchen_wood": "fine wood", "rosewood_veneer1": "fine wood", "wood_table_001": "fine wood",
        "rough_wood": "rough wood", "wood_peeling_paint_weathered": "rough wood",
        "weathered_planks": "boards", "wood_planks": "boards", "green_rough_planks": "boards", "brown_planks_03": "boards",
        "blue_painted_planks": "boards", "rusty_metal_02": "sheet metal", "rusty_metal_04": "sheet metal", "rusty_metal_03": "sheet metal",
        "green_metal_rust": "sheet metal", "blue_metal_plate": "sheet metal", "concrete_wall_008": "stone"}

PAINTS = [(0.36, 0.028, 0.02), (0.23, 0.045, 0.03), (0.6, 0.15, 0.015), (0.62, 0.36, 0.02), (0.05, 0.11, 0.085), (0.13, 0.2, 0.12),
          (0.09, 0.24, 0.22), (0.055, 0.12, 0.17), (0.025, 0.075, 0.2), (0.12, 0.2, 0.3), (0.03, 0.032, 0.036), (0.12, 0.135, 0.15),
          (0.27, 0.285, 0.29), (0.62, 0.61, 0.56), (0.5, 0.46, 0.35), (0.3, 0.22, 0.13), (0.24, 0.09, 0.12), (0.42, 0.28, 0.2)]
PLASTICS = [(0.6, 0.02, 0.012), (0.72, 0.16, 0.01), (0.72, 0.42, 0.01), (0.1, 0.32, 0.05), (0.02, 0.2, 0.18), (0.02, 0.12, 0.42),
            (0.03, 0.04, 0.2), (0.2, 0.04, 0.24), (0.5, 0.06, 0.16), (0.02, 0.02, 0.022), (0.34, 0.35, 0.36), (0.7, 0.68, 0.62)]
NEUTRALS = [(0.018, 0.018, 0.02), (0.05, 0.052, 0.056), (0.2, 0.205, 0.21), (0.42, 0.42, 0.41), (0.72, 0.71, 0.67), (0.5, 0.44, 0.33)]
BAGS = [(0.012, 0.012, 0.014)] * 6 + [(0.012, 0.045, 0.02)] * 2 + [(0.62, 0.62, 0.6), (0.02, 0.09, 0.3), (0.05, 0.052, 0.056), (0.6, 0.38, 0.03)]    # what rubbish bags come in, mostly black
METALS = [("steel", (0.56, 0.57, 0.58), 0.30), ("dark steel", (0.16, 0.16, 0.17), 0.42), ("brass", (0.62, 0.42, 0.16), 0.3),
          ("bronze", (0.24, 0.13, 0.06), 0.4), ("copper", (0.62, 0.27, 0.13), 0.3), ("dull zinc", (0.4, 0.42, 0.43), 0.55),
          ("chrome", (0.72, 0.73, 0.75), 0.12), ("worn iron", (0.2, 0.16, 0.13), 0.6)]
STAY = ("stalk", "leaf shade", "fruit ", "coffee", "bristle", "coir", "rope", "filament", "dark hole", "paper", "crumpled paper", "switch dot", "switch red", "splash",
        "paint ", "clock hand", "second hand", "dip tube", "folder", "light cover", "blind cloth dark", "solder", "murky", "bronze wool", "sponge",
        "screen", "glue stick", "sand", "level bubble", "porcelain", "mirror", "water", "hob ring", "crumb", "fruit", "stalk", "splinter", "bucket yellow",
        "splash", "soap bar", "cork", "desk leather", "led ", "tyre", "bin plastic", "bin lid", "lead", "lamp glass", "gutter plastic", "shaft white", "cement bag", "stain", "puddle", "road", "tank ", "mesh wire", "power line", "insulator", "washing cord", "peg", "sign yellow", "wheel", "head lamp", "tail lamp", "indicator", "chrome", "cabin ", "car glass", "car lining", "car seat", "car trim", "wheel", "engine", "lamp", "block", "rim", "soil", "strobe", "lens", "dome")
# Labels and prints that can stand in for each other: family -> names (see kit.art).
PRINTS = {}


def print_of(family, name, svg, **settings):
    """A drawn label that has alternatives; the first one asked for is the design."""
    PRINTS.setdefault(family, {})[name] = (svg, settings)
    return name


# Cars as they are on the road: mostly white, grey, silver and black. (colour, how often, how much metal is in it)
CARS = (((0.76, 0.76, 0.74), 30, 0.0), ((0.5, 0.51, 0.52), 14, 0.45), ((0.17, 0.18, 0.19), 14, 0.4), ((0.014, 0.014, 0.016), 9, 0.15), ((0.045, 0.1, 0.26), 8, 0.35), ((0.33, 0.018, 0.016), 9, 0.15),
        ((0.12, 0.27, 0.45), 4, 0.3), ((0.42, 0.36, 0.26), 4, 0.3), ((0.02, 0.075, 0.045), 3, 0.25), ((0.16, 0.022, 0.03), 3, 0.3), ((0.62, 0.45, 0.13), 2, 0.0), ((0.5, 0.13, 0.02), 2, 0.2))


LEATHERS = [(0.06, 0.06, 0.063)] * 4 + [(0.17, 0.17, 0.18), (0.62, 0.5, 0.36), (0.36, 0.05, 0.035), (0.3, 0.14, 0.07)]     # what seats come in


def swap(material, rng):
    """Something alike, made from the same kind of recipe."""
    if "recipe" not in material:
        return material
    kind, args, settings = json.loads(material["recipe"])
    args = [tuple(value) if isinstance(value, list) else value for value in args]
    settings = {key: tuple(value) if isinstance(value, list) else value for key, value in settings.items()}
    if args and str(args[0]).startswith("car paint"):
        colour, _, metal = rng.choices(CARS, [much for _, much, _ in CARS])[0]
        if kind == "paint":                       # sun and years took the shine off
            grey = sum(colour) / 3
            return paint(args[0], tuple(round(0.8 * c + 0.2 * grey + 0.02, 3) for c in colour), *args[2:], **settings)
        return plain(args[0], colour, 0.18, metal, coat=1.0)
    if settings.get("family", "").startswith("cabin leather"):      # the same choice for the plain and the pierced
        return scan(*args, **{**settings, "tint": random.Random(f"{rng.getstate()[1][0]} leather").choice(LEATHERS)})
    if settings.get("family", "") in ("cabin top", "cabin plastic", "cabin carpet", "cabin rubber", "cabin seat side"):
        return material
    if kind == "scan":
        family = settings.get("family") or KIND.get(args[0])
        if not family:
            return material
        texture, size, more = rng.choice(FAMILIES[family])
        return scan(texture, size, family=family, **more)
    if kind == "paint":
        if settings.get("under_metal", 0.7) and rng.random() < 0.12:
            texture, size, more = rng.choice(FAMILIES["sheet metal"][2:5])
            return scan(texture, size, family="sheet metal", **more)
        shade = rng.choice(PAINTS)
        shade = tuple(round(min(c * rng.choice((0.8, 1.0, 1.25)), 0.8), 3) for c in shade)
        keep = {key: settings[key] for key in ("under", "under_metal") if key in settings}
        return paint("paint swap", shade, rng.choice((0.3, 0.4, 0.5)), rng.choice((0.25, 0.6, 0.9, 1.2)), **keep)
    if kind == "cardboard":
        return cardboard(rng.choice((0.8, 0.95, 1.1, 1.25)))
    if kind == "art":
        for family, names in PRINTS.items():
            if args[0] in names:
                name = rng.choice(sorted(n for n in names if names[n]) + [args[0]])
                if names[name] is None:          # one of the standard ones, drawn by its model
                    return material
                svg, more = names[name]
                return art(name, svg, **more)
        return material
    if kind == "leaf":                            # as green as before, a little darker, lighter or yellower; petals may be another colour
        # One of a few, as every other one is drawn apart.
        turn = rng.choice((-0.022, 0.0, 0.025)) if args[0].startswith("leaf") else rng.choice((0.0, 0.0, 0.06, -0.08, 0.5, 0.75))
        light, much = rng.choice((0.78, 1.0, 1.25)), 0.95

        def other(colour):
            h, s, v = colorsys.rgb_to_hsv(*colour)
            return tuple(round(c, 4) for c in colorsys.hsv_to_rgb((h + turn) % 1, min(s * much, 1), min(v * (light if args[0].startswith("leaf") else 1), 0.85)))
        return leaf(args[0], other(args[1]), other(args[2]), **settings)
    if kind == "glass":
        if args and args[0] in ("brown glass", "blue liquid", "clear plastic"):
            tint = rng.choice(((0.42, 0.16, 0.03), (0.1, 0.42, 0.14), (0.95, 0.98, 0.96), (0.2, 0.5, 0.8), (0.85, 0.5, 0.12), (0.7, 0.2, 0.3)))
            return glass("swapped glass", tint, rough=settings.get("rough", 0.0))
        return material
    # plain
    name, colour = args[0], args[1]
    if settings.get("glow") or any(name.startswith(word) for word in STAY):
        return material
    rough = args[2] if len(args) > 2 else settings.get("rough", 0.5)
    metal = args[3] if len(args) > 3 else settings.get("metal", 0.0)
    bump = settings.get("bump", 0.0)
    if metal > 0.5:
        if rng.random() < 0.7:
            return material
        name, colour, rough = rng.choice(METALS)
        return plain(name, colour, rough, 1.0)
    if name == "bin bag":
        colour = rng.choice(BAGS)
        return plain(name, colour, rough, 0.0, bump=bump, grain=settings.get("grain", 300.0))
    _, vivid, _ = colorsys.rgb_to_hsv(*colour)
    choice = rng.choice(PLASTICS if vivid > 0.35 else NEUTRALS)
    return plain("plastic swap", choice, rough, 0.0, bump=bump, grain=settings.get("grain", 300.0), coat=settings.get("coat", 0.0))


IN_PARTS = "Door", "Window", "Roll-up door"     # see openings.py


def dress(thing, look):
    rng = random.Random(f"look {thing.get('model', thing.name)} {thing.get('variant', 0)} {look}")
    slots = thing.data.materials
    for n in range(len(slots)):
        if thing.get("model", thing.name) in IN_PARTS:         # the same for its frame and what opens in it
            rng = random.Random(f"look {thing.get('model', thing.name)} {thing.get('variant', 0)} {look} {slots[n].get('recipe')}")
        slots[n] = swap(slots[n], rng)
    if thing.get("model", thing.name) in ("Car", "Car windows"):
        road(slots, random.Random(f"road {look}"))
    thing["look"] = look
    return thing


def road(slots, rng):
    """Dust and mud on some cars, sun and rust on some; a car and its windows alike when they have the same look. Not on what is inside."""
    grime = rng.choices((0.0, 0.3, 0.65, 1.1), (34, 32, 22, 12))[0]
    age = rng.choices((0.0, 0.35, 0.8), (56, 28, 16))[0]
    recipes = [json.loads(slot["recipe"]) if "recipe" in slot else None for slot in slots]
    if any(one and one[1] and one[1][0] == "car paint worn" for one in recipes):
        grime, age = max(grime, 0.75), max(age, 0.7)
    make = {"plain": plain, "paint": paint, "glass": glass, "scan": scan}
    for n, one in enumerate(recipes):
        if one and one[0] in make and not str(one[1][0]).startswith("cabin") and not one[2].get("family", "").startswith("cabin") and (grime or age):
            slots[n] = make[one[0]](*(tuple(a) if isinstance(a, list) else a for a in one[1]), **{**{k: tuple(v) if isinstance(v, list) else v for k, v in one[2].items()}, "grime": grime, "age": age})


def switch(thing, on=True, colour=None, power=1.0):
    """Turns what glows in an object on or off, or changes its colour and strength."""
    slots = thing.data.materials
    for n in range(len(slots)):
        kept = slots[n].get("lamp") or slots[n].get("recipe")   # how it was before any switching
        recipe = json.loads(kept) if kept else [None]
        if recipe[0] != "plain" or not recipe[2].get("glow"):
            continue
        (name, shade, *rest), settings = recipe[1], dict(recipe[2])
        if on:
            settings["glow"] = settings["glow"] * power
            slots[n] = plain(f"{name} lit", tuple(colour or shade), *rest, **settings)
        else:
            del settings["glow"]
            slots[n] = plain(f"{name} off", (0.62, 0.61, 0.57), *rest, **settings)
        slots[n]["lamp"] = kept
    return thing
