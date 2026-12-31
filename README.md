# Asset library

Realistic Blender models, textures and lighting, shared by all projects.
How to set it all up, and how to contribute: [CONTRIBUTING.md of drone-nn](https://github.com/synju/drone-nn/blob/main/CONTRIBUTING.md).

Units are metres, z is up, and a model's front faces -y.

- `library.blend` holds every shape, one collection per model, marked as assets.
- `previews/` shows what there is.
- `textures/` are Poly Haven scans (CC0). `get_textures.py` downloads them again.
- `grown/` holds trees, bushes, hedges and fallen leaves for viewing in real time, made from Poly Haven scans (CC0). `plants.json` lists them, each has its shapes in a `.bin` file, and `grown/bake/` has the scripts that make them. SimLAB draws them where a plot has a plant of the same name, and in forests. `plants.py` and `pack.py` do not use them.

## Use it from a script

```python
import os, sys; sys.path.insert(0, os.path.expanduser("~/Projects/asset-library"))
import kit, bench_items, more_bench      # the files with the models you want
thing = kit.build("Mug", 2)              # third mug
thing = kit.build("Mug", 2, look=7)      # the same mug in other textures, any number
```

- `kit.count("Mug")` is how many shapes it has.
- `looks.dress(thing, 7)` changes the textures of something already built.
- `lighting.light("dusk", windows)` sets the sky, sun, windows, lamps and exposure.
- Lights: morning, midday, overcast, sunset, dusk, night-bulbs, night-strips, work-light, moonlight, street-light.

## Random rooms

```python
import shuffle
room = shuffle.make("Workshop", 7)       # the same number always gives the same room
```

- `plan.py` decides what goes where: against walls, on real surfaces, never overlapping, clear of doors and windows. It needs no Blender and takes milliseconds.
- `shuffle.py` builds that room in Blender. drone-nn's training flies in it directly.
- `layouts.py` draws the shape of a place: one plain room, an L, two rooms, side rooms, a corridor, dividing walls, or three to five rooms with a kitchen and a bathroom.
- `outside.py` holds the building from outside, cut to size: "Outer wall" (9 looks, a layer behind every wall that is one), "Roof" (2 flat, 5 sloped),
  "Gutter", "Chimney", "Shutters", "Skylight", "Ground" (8 kinds), "Kerb" and "Yard wall", and also "Roll-up door". `plan.Room.skin()` puts them around whatever shape the rooms make.
- `roofs.py` has the shapes of roofs as numbers: flat, rising to one side, or with a ridge, over any outline.
- `facade.py` holds what hangs on outer walls, stands against them, lies at the doors and sits on the roof. `yard.py` decides what goes where.
- `cars.py` makes the cars: 12 kinds modelled by hand and the wrecks. Read `cars.md` before you touch one. A body starts as a cage of points
  (`car_cages.py`, one for each kind, with the measures in `car_shapes.py`), `cage.py` rounds it off, `bodies.py` cuts it into panels, windows and
  lamps with even gaps. `car_inside.py` holds the inside, `car_textures.py` draws its materials, `wheels.py` the tyres and rims, `shapes.py` the sums they all share.
  "Car windows" is the glass, up or down. Colours, mud and age are picked for each plot in `looks.py`.
- `vehicles.py` holds the trailers, `sheds.py` the garden shed and a garage's doors and ceiling (cut to size), `outbuildings.py` what
  stands in them. `sheds_plan.py` decides where garage, shed, cars and trailer stand on a plot, and fills them.
- `overhead.py` holds power poles, washing lines and lamps on posts, `lines.py` wires and awnings (cut to size). `overhead_plan.py` decides
  where they go; `yard.py` places the awnings.
- `grow.py` grows plants from random rules, only with numbers: leaves, stems, tufts, flowers, branches. `plants.py` makes models of them: grass,
  weeds, flowers, pots, bushes, hedges, climbers, trees, fallen leaves. Each number of a model is another plant; for another kind, add a
  branch there. Every leaf is a real shape, so light, shadows, lasers and crashes need nothing special. In training the same plant has
  fewer, larger leaves. The material is `kit.leaf`: two colours, each leaf has its own shade between them, and light comes through.
- `outbuildings.earth` fills a pot with soil: uneven, with loose crumbs on it.
- `litter.py` holds light things that can be knocked about: cans, cups, packets, paper, and what they weigh (`WEIGHTS`). `live.py` puts them in
  `loose.bin`, apart from the room, with their shapes for falling and rolling in `room.json`; it also lists the bulbs and cables that swing.
- `garden_plan.py` decides what grows on a plot: how much of it is garden, how well it is kept, lawns, beds, patio, trees, climbers, weeds.
  Trees keep their whole crown away from buildings and wires, and what people walk on stays open.
- Flying in and out: `room.spot(..., outside=0.4)` is in the yard that often, `room.near_way(...)` close to an open door or window, `room.through(start, reach)` on the other side of one.
  `room.ways` lists what is open, the garage and the shed too; `room.inside(spot)` tells whether a place is in the building.
- Light outside is much stronger than in a room: `conditions.OUTER` says how many times. `lighting.light(..., outside=True)` and `shuffle.expose(room, outside=True)`
  are for pictures from outside. Outside lamps are lit from dusk on, but not by moonlight or street light.
- `views.py` says which round photo is far away and how it is turned: its sun is where the light comes from. All renderers use it.
  `sky_masks.py` works out where its sky is, so a viewer can put clouds there.
- `edges.py` holds fences, gates and what is on top of walls, `yard_things.py` what stands about in a yard. `plots.py` lays out the plot around a
  building: size, edges, gate, driveway, path, ground and things. Rough things are kept
  together in the far corners, the way from gate to door stays open, and a few things stand where they do not belong. `ground_textures.py` draws the gravel, asphalt, dirt and paving textures.
- `openings.py` says how doors and windows open. They are in parts: `part=0` is the frame, the others move. A plan opens some of them at random;
  they never move after that. `room.blocked(spot, reach)` tells whether a camera is in a wall, `room.in_wall` also counts everything outside.
- `kitchen.py`, `bathroom.py` and `office.py` hold what stands in those rooms. "Door leaf" is a door for a doorway inside, its origin at the hinge.
  Which one, its measurements, its doorways and which way round it is are random.
- `workshop.py` furnishes a workshop: each room has a job (main, store, office, corridor) and gets what belongs there.
  Furniture stays out of the walkways from the door to every room and bench; a few loose things break the rules, more in a messy place.
- A new kind of room is a function like `furnish` in `workshop.py`, added to `KINDS` in `plan.py`.
- `pack.py` saves every item ready made in `parts/`, about 8 minutes and 2 GB. The packed ones are also online, as files of the release "parts"; `share_parts` puts new ones there. `shuffle.py` and `live.py` run it by themselves after a model changed; for training alone, run `blender -b --factory-startup -P pack.py`.
- `sketch.py` makes walls, floors and ceilings without Blender. They may only use `box`, `rod` and `panel`.
- `fast/fast.c` does the fitting, lasers and touching, `fast/light.c` evens out the light. `fast/build` compiles it.
- `live.py` turns a room into files for real-time viewing, with its soft light worked out for every time of day at once, in about 10 to 20 s. Its first lines say how.
- `glow.py` with `fast/glow.c` works out that light: the sky, every way the sun shines and every kind of lamp apart, so a viewer can go from day to night.
- `effects.py` makes `effects/`: fire, smoke, sparks and dust for the engine, in Effekseer's own format. With `pictures` it also makes their pictures anew.
- `detail.py` with `fast/coarse.c` cuts a room up for drawing: pieces, which room they are in, the holes between rooms, and simpler copies for further away.
  Leaves have simpler copies of their own: plainer ones, then half and a quarter of them, larger. A lot of leaves close together share their light
  (`LEAVES` in `fine.py`). `lawn.bin` says where short grass grows: a viewer draws its blades itself, around the camera.
- `sharper.py` builds the walls so that no seam shows.
- `fine.py` keeps the full detail items `live.py` puts together, already cut finely and with no two faces in one plane.
- drone-nn's Play tab uses both.

## Heads

- `heads/brandt.py` makes Brandt, our own cyborg: `brandt.blend` in full detail and `brandt.glb`, 25 mm high, to stand on a drone. Its first lines list the commands.
- `heads/droids.py` makes our own ten droids: Tully, Brack, Wisp, Kestrel, Onder, Bathos, Halyard, Gant, Pike and Ember. A new one is a function like `tully`. `droid_parts.py` has the parts they are built from, `droid_looks.py` their materials.
- `heads/far/` holds a simple version of each droid, for a drone among many. The heads with one there are in Drone NN's Head list.
- `heads/sculpt.py` turns formulas into shapes. `heads/base/` holds Blender Studio's Human Base Meshes (CC0), where his face starts from.

## Droids

- `droids/` holds whole droids that move. They are hard parts on joints: nothing in them bends or stretches.
- `droids/body.py` has their one skeleton, the same for every droid, and the parts they are built from. Never change the skeleton for one droid: it is what lets them share movements.
- `droids/moves.py` makes the movements, once for all of them: stand, reach, walk, start, stop, turn, hold and carry.
- `droids/make.py` makes the Blender files and pictures. Its first lines list the commands.
- `droids/delivery.py` is Kuri, the courier. A new droid is a file like it.

**The viewer:** `droids/view` shows a droid in our own viewer, `model_viewer` of the engine (`~/Projects/engine`). Middle mouse
turns, the wheel zooms, shift + middle mouse moves, A and D turn the head, W and S tilt both antennas back and forward, Q and E tilt them in and out, the arrows up and down make the head nod, left and right tilt it to the sides (the panel has sliders for these), R goes back to the start, F is full screen. A droid has versions, `droids/parts/hask/1/`, `2/` and so on, which the viewer lists under its sliders: only the newest is ever changed,
and `python3 droids/version.py hask` starts the next one. Each keeps the code it was made with in `code/`, and in `name` what it is called if it was renamed in the viewer. Each section is a file in it, made with
`blender -b --factory-startup -P droids/part.py -- hask face` (no names: all of them); the viewer swaps it in while it
runs. A new section goes into `PARTS` in the droid's own file.
What is in such a `.part` file is written at the top of `droids/part.py`. A new material needs its line in `look_of` there.

## Add to it

- New shapes: a function under `@model("Mug", how_many, "bench")`. The same name adds to the shapes already there.
- A shelf made of wires: call `m.grate(...)` after drawing them, or nothing will be put on it.
- New file: add its name to the list at the top of `make.py`.
- Other textures: add to `FAMILIES` in `looks.py`. Other labels: `prints.py`.
- Loose piles (screws, nails): `settle.py` drops them with real physics.
- Rubbish bags: `bags.py` ties them with cloth physics around lumpy rubbish and keeps the result in `bags/`. Five shapes, part of "Bin".

`make.py` rebuilds `library.blend` and makes the pictures; its first lines list the commands.
