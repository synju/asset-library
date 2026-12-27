"""Downloads the scanned textures the models use from Poly Haven (CC0, free to use).

    python3 get_textures.py
"""

import json
import subprocess
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent / "textures"
API = "https://api.polyhaven.com"
NAMES = ("factory_brick painted_brick painted_plaster_wall concrete_wall_008 "
         "concrete_floor_worn_001 concrete_floor_painted old_wood_floor wood_planks "
         "corrugated_iron_02 plywood wood_table_worn rough_wood weathered_planks "
         "fine_grained_wood green_metal_rust rusty_metal_02 rubber_tiles "
         # to swap with
         "dark_wood kitchen_wood synthetic_wood rosewood_veneer1 wood_table_001 brown_planks_03 "
         "blue_painted_planks wood_peeling_paint_weathered green_rough_planks "
         "metal_plate rusty_metal_04 rusty_metal_03 blue_metal_plate rusty_painted_metal "
         "red_brick_03 brick_wall_001 concrete_brick_wall_001 damaged_plaster peeling_painted_wall "
         "yellow_plaster white_rough_plaster long_white_tiles decrepit_wallpaper "
         "red_plaster_weathered interior_tiles square_tiles_03 granite_tile wood_floor_worn "
         "hangar_concrete_floor dirty_concrete terrazzo_tiles fabric_pattern_05 "
         "denim_fabric "
         # the ground outside
         "asphalt_02 gravel_floor_02 dirt farm_soil red_brick_pavers concrete_tiles_02 bark_brown_02").split()
SKY = "abandoned_tank_farm_03"
# What is seen through windows: which part of the round picture, as fractions of it.
VIEWS = {"abandoned_tank_farm_03": 0.02, "urban_street_01": 0.55, "studio_garden": 0.5,
         "construction_yard": 0.3, "suburban_garden": 0.05, "urban_courtyard_02": 0.35,
         "canary_wharf": 0.45, "wide_street_01": 0.4}
MAPS = {"diff": "Diffuse", "rough": "Rough", "nor": "nor_gl"}


def fetch(url):
    ask = urllib.request.Request(url, headers={"User-Agent": "texture-fetch/1.0"})
    with urllib.request.urlopen(ask, timeout=60) as reply:
        return reply.read()


def texture(name):
    files = json.loads(fetch(f"{API}/files/{name}"))
    for short, key in MAPS.items():
        target = HERE / f"{name}_{short}.jpg"
        if not target.exists():
            found = files.get(key) or files["col_01"]      # some call their colour picture that
            target.write_bytes(fetch(found["2k"]["jpg"]["url"]))


def view(name):
    """Cuts a quarter of the full circle out of a panorama, from below to above eye level."""
    target = HERE / f"view_{name}.jpg"
    if target.exists():
        return
    whole = HERE / f"whole_{name}.jpg"
    whole.write_bytes(fetch(json.loads(fetch(f"{API}/files/{name}"))["tonemapped"]["url"]))
    size = subprocess.run(["magick", "identify", "-format", "%w %h", str(whole)],
                          check=True, capture_output=True, text=True).stdout.split()
    wide, high = map(int, size)
    cut = f"{int(wide * 0.3)}x{int(high * 0.4)}+{int(wide * VIEWS[name])}+{int(high * 0.27)}"
    subprocess.run(["magick", str(whole), "-crop", cut, "+repage", "-resize", "2048x",
                    "-quality", "90", str(target)], check=True)
    whole.unlink()


def around(name):
    """The whole round picture, for looking out of a window in any direction."""
    target = HERE / f"around_{name}.jpg"
    whole = HERE / f"whole_{name}.jpg"
    if target.exists() and target.stat().st_size > 1_000_000:   # a smaller one is only a stand-in
        return
    whole.write_bytes(fetch(json.loads(fetch(f"{API}/files/{name}"))["tonemapped"]["url"]))
    subprocess.run(["magick", str(whole), "-resize", "8192x4096!", "-quality", "88", str(target)], check=True)
    whole.unlink()


def small(name):
    """A small copy of that, for the light and for what drones see."""
    target = HERE / f"sky_{name}.jpg"
    if not target.exists():
        subprocess.run(["magick", str(HERE / f"around_{name}.jpg"), "-resize", "2048x1024!", "-quality", "90", str(target)], check=True)


def main():
    HERE.mkdir(exist_ok=True)
    sky = HERE / f"{SKY}.hdr"
    if not sky.exists():
        files = json.loads(fetch(f"{API}/files/{SKY}"))
        sky.write_bytes(fetch(files["hdri"]["2k"]["hdr"]["url"]))
    with ThreadPoolExecutor(8) as pool:
        list(pool.map(texture, NAMES))
        list(pool.map(view, VIEWS))
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(around, VIEWS))
        list(pool.map(small, VIEWS))


if __name__ == "__main__":
    main()
