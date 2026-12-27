"""Labels and prints that can stand in for each other when textures are swapped.

STANDARD names the ones the models come with; the rest are drawn here.
"""

from bench_items import svg, words
from looks import PRINTS, print_of
from wall_ceiling import dial

STANDARD = {"mug": ("mug print",), "beer": ("beer label",), "spray": ("spray label",), "glue": ("glue label",), "drum": ("drum label",),
            "dial": ("dial white", "dial cream"), "pegboard": ("pegboard", "pegboard brown"), "tin": ("tin HARBOUR", "tin BRICK RED", "tin OCHRE", "tin FERN")}
for family, names in STANDARD.items():
    PRINTS.setdefault(family, {}).update(dict.fromkeys(names))

for n, (back, ink, top, below) in enumerate((("#17324d", "#f2ead6", "WORLD'S", "OKAYEST DAD"), ("#dcdad2", "#9c2a1c", "I LOVE", "MONDAYS"),
                                             ("#e0b13a", "#1d1d1f", "DO NOT", "TOUCH"), ("#dcdad2", "#1f5a3c", "CAPE", "TOWN"))):
    print_of("mug", f"mug print {n}", svg(100, 100, f'<rect width="100" height="100" fill="{back}"/>' + words(50, 46, 19, top, ink) + words(50, 66, 13, below, ink)),
             rough=0.2, coat=0.6)
for n, (back, ink, name, kind) in enumerate((("#123c2c", "#e6cf8a", "KAROO", "PALE ALE"), ("#efe9da", "#1f3f7a", "TIDE", "LAGER"), ("#231a16", "#d98b2b", "EMBER", "STOUT"))):
    print_of("beer", f"beer label {n}", svg(130, 100, f'<rect width="130" height="100" fill="{back}"/><circle cx="65" cy="44" r="36" fill="none" stroke="{ink}" stroke-width="2"/>'
             + words(65, 50, 20, name, ink) + words(65, 91, 11, kind, ink)))
for n, (back, band, name, use) in enumerate((("#12386e", "#e8e6df", "SLICK", "SILICONE SPRAY"), ("#2c2d30", "#d9561c", "MATT", "BLACK PAINT"), ("#1f6b46", "#f0e34a", "CLEAN", "CONTACT CLEANER"))):
    print_of("spray", f"spray label {n}", svg(110, 100, f'<rect width="110" height="100" fill="{back}"/><rect y="50" width="110" height="24" fill="{band}"/>'
             + words(55, 36, 22, name, "#fff") + words(55, 66, 10, use, "#1a1a1a")), rough=0.25, coat=0.5)
for n, (back, ink, name) in enumerate((("#b3261c", "#fff", "CONTACT"), ("#e9b52a", "#222", "CRAFT"), ("#e9e6dc", "#1c6b3f", "TILE"))):
    print_of("glue", f"glue label {n}", svg(120, 100, f'<rect width="120" height="100" fill="{back}"/>' + words(60, 48, 21, name, ink) + words(60, 74, 20, "GLUE", ink)), rough=0.35)
for n, (band, top, code) in enumerate((("#1f5f9c", "COOLANT", "MIX 1:4"), ("#a8231a", "FLAMMABLE", "SOLVENT"), ("#2f7a44", "VEGETABLE", "OIL"))):
    print_of("drum", f"drum label {n}", svg(260, 170, f'<rect width="260" height="170" fill="#e2ddcd"/><rect width="260" height="42" fill="{band}"/>'
             + words(130, 31, 25, top, "#fff") + words(130, 98, 40, code, "#1a1a1a") + words(130, 140, 20, "205 LITRES", "#1a1a1a", 400)), rough=0.5)
for n, (back, ink, numbers) in enumerate((("#16181b", "#e9e6da", True), ("#e9e7e0", "#a02018", True), ("#24425c", "#eee9da", False), ("#e0b13a", "#1b1b1d", True))):
    print_of("dial", f"dial {n}", dial(back, ink, numbers), rough=0.6)
HOLES = "".join(f'<circle cx="{12.5 + 25 * i}" cy="{12.5 + 25 * j}" r="3.4" fill="#0c0d0f"/>' for i in range(44) for j in range(28))
for n, back in enumerate(("#b98d5c", "#dcdad2", "#a33124", "#2f5673", "#26282c")):
    print_of("pegboard", f"pegboard {n}", svg(1100, 700, f'<rect width="1100" height="700" fill="{back}"/>{HOLES}'), width=2200, rough=0.5)
for n, (shade, name) in enumerate((("#5b4a86", "PLUM"), ("#d9d4c4", "CHALK"), ("#33363b", "SOOT"), ("#c96f8a", "ROSE"))):
    print_of("tin", f"tin swap {n}", svg(640, 200, f'<rect width="640" height="200" fill="{shade}"/><rect x="190" y="30" width="260" height="140" fill="#f1ede2"/>'
             + words(320, 88, 40, "VELDT", "#26272b") + words(320, 118, 15, "WALLS &amp; TRIM", "#26272b", 400) + words(320, 152, 24, name, "#26272b")), width=1280, rough=0.3)
