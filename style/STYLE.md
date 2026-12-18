# Together: style lock (v3, 2026-12-18: whimsical cottages, tall trees)

This is the locked look. Every asset follows it. Change it only on purpose, and then update this file and the skills.

References: `style/references/world-diorama.png` (world, nature), `style/references/characters-blocky.png` (people), for light and surface `light-dusk-island.jpg`, `light-soft-lake.jpg`, `light-night-glow.jpg`, and for buildings `cottage-whimsy.png` (mood and building language only: every building is our own design).
Proof renders: `renders/cottage_golden.png`, `renders/cottage_night.png` (v3 buildings and trees), `renders/look_golden.png`, `renders/look_night.png` (v2 light), `renders/characters_test.png`.

## Originality (Decided)

- The references set the **style only**. Never copy them: no reproducing their compositions, characters, props or layouts.
- Every asset and scene is an original design: randomised shapes, proportions, colour picks and layouts, built from seeds, all inside the rules below.
- The small diorama in `renders/style_test.png` is a style test, not the world.

## In one line

Faceted low poly world with whimsical, slightly crooked cottages and tall trees, chunky blocky people, matte hand-painted colours, golden-hour light with soft sky-tinted shadows and a miniature depth of field. Cosy and slightly toy-like.

## Shapes

| Thing | Rule |
|---|---|
| Nature (trees, bushes, rocks) | Faceted: icospheres (subdiv 1, max 2), 5 to 8 sided cones and cylinders. Slight random wobble so nothing is perfectly regular. |
| Pines | Tall (8 to 12 m): slim trunk, 4 stacked cones, each slightly twisted and tilted. |
| Leafy trees | Tall (7 to 10 m): slim trunk, a faceted teardrop crown (icosphere stretched upward), sometimes a smaller second crown. Sage, green or gold. |
| Rocks and cliffs | Chunky blocks or faceted lumps, slightly tilted, grass on every flat top. Cliffs are wide masses, not towers. |
| Ground | Diorama slab: green top, darker green sides. Earth sides only where the ground is cut (paths, fields). |
| Buildings | Whimsical cottage language: thick cream plaster walls on a rough stone base, chunky timber corner posts, arched glowing windows with wood frames, doors under a stone arch, a steep swooping roof of chunky crooked tiles (or thick thatch) with big overhangs, a sagging ridge that kicks up at the ends, dormers, a leaning stone chimney with faceted smoke, a lantern by the door. The whole building leans and twists a little (`wonk`). The roof dominates the house. |
| Props | Boxes with a chamfer (bevel 0.02 to 0.05). Built like the real thing, simplified: boards, beams, frames as separate boxes. |
| People | Boxes only. Head is about a third of body height. Mitten hands, stubby legs, square nose, rectangle eyes, thick brows, chunky beards. |
| Never | Smooth shading, subdivision surfaces, round smooth spheres, realistic proportions, thin fiddly details smaller than about 3 cm. |

## Colour and texture

- No image textures and no UVs. Colour is painted per face into the vertex colour attribute `Col`.
- Every face gets a small random brightness jitter (3 to 6 percent).
- Upward faces can take a second colour (grass on rock, snow, moss).
- Props get a darker band at the bottom (about 20 percent over the lowest 0.6 m), baked into the vertex colours: they sit on the ground instead of floating. Ground tiles and character parts skip it.
- Only use palette colours from `tools/lowpoly.py` (`PALETTE`). Muted and warm. No pure white, no pure black, no neon.
- Details are geometry, not paint: a plank is a box, a belt is a box, a window frame is four boxes.
- **Surface (the hand-made feel)** comes from the shared material `TogetherFlat`, on top of the vertex colour:
  - soft paint unevenness: large-scale noise, plus or minus 10 percent
  - lighter worn edges (pointiness) and darker creases (ambient occlusion)
  - a faint bump, so flat faces catch light like plaster or painted wood
  - matte: roughness 0.82, low specular
- **Glow:** parts that give light (lantern glass, windows, flames) use `glow=True`. They get the second material `TogetherGlow`, glow brighter as the light gets darker, and at dusk and night a warm point light sits inside each one.
- The game mirrors the surface with a noise term in the shader (`site/main.js`, `addSurfaceNoise`). Exports carry only the vertex colours.

## Light

Four moods, defined once in `MOODS` (`tools/lowpoly.py`) and mirrored in `site/main.js`. **Golden is the default look.**

| Mood | Sky (horizon, middle, top) | Sun | Feel |
|---|---|---|---|
| Golden | peach #f6cfae, mauve #d2b8d0, blue #8ea7cc | warm #ffb066, low (20 degrees), from behind | long soft shadows toward the camera, lavender shade |
| Day | pale #e4e9ec to blue #8fb0d4 | #fff0dc, 48 degrees | clear and readable |
| Dusk | coral #f2ab8c to indigo #5b6a9e | orange #ff9a62, 8 degrees | sunset, lights start to glow |
| Night | violet #7c5aa8 to navy #262463 | cool moon #b3b0ff, weak | purple night, warm pools of lamplight |

- The sky is a soft vertical gradient behind everything. The same gradient lights the scene, so shadows pick up its colour.
- A weak fill from the opposite side tints the shadows lavender.
- Renders: Cycles, AgX Base Contrast, depth of field on (f-stop about 0.25 at diorama distance) for the miniature look.
- In the game: gradient sky texture, warm directional sun with soft shadows, hemisphere light in the sky colours, fog in the horizon colour, sea tinted toward turquoise. A light button cycles the moods (URL `#golden`, `#day`, `#dusk`, `#night`).

## Standing on the ground

Nothing floats, and nothing is buried unless the real thing would be.

- **Buildings on a slope are built like real ones:** the site is levelled first. A flat pad sits at the average ground height under the building (cut into the uphill side, filled on the downhill side), with a flat yard of packed earth around it, and the earth is graded back to the natural slope over about 6 m. The building stands on a stone footing set into the pad, with a step at the door.
- **Every footing is real geometry:** the tavern has a dressed stone plinth, the hut a ring of rubble stones under its wattle walls. Footings reach 0.3 to 0.7 m into the ground.
- **Props, trees and rocks** sit on the lowest ground under their footprint, using the height of the terrain triangles you actually see, not a smoothed formula.
- **Check with numbers:** `?demo=ground` in the game logs how far every placed object's lowest point is from the ground (`GROUND ...`), and samples the trees and rocks. `?demo=view-tavern` and `?demo=view-hut` show a low-angle view.

## Scale and budgets

1 unit = 1 metre. Z up in Blender (Y up after export). People face -Y in Blender.

| Asset | Size | Triangle budget |
|---|---|---|
| Person (all parts) | about 1.35 m tall | 400 to 700 |
| Small prop (crate, barrel, mushroom) | | under 300 |
| Tree, rock | | under 400 |
| House exterior | 3x3 m to 6x6 m plots | 1,500 to 4,000 |
| Interior room kit piece | | under 300 each |
| Whole visible scene | | under 150,000 |

## Camera

3/4 view from above (about 30 degrees elevation), like the reference diorama. Free rotation in the game.

## Export

GLB, one file per asset, vertex colours as `COLOR_0`, Y up, origin at bottom centre (props) or at the joint (character parts). Characters are an empty with six parts: `body`, `head`, `arm_L`, `arm_R`, `leg_L`, `leg_R`. The game animates them by rotating parts, so no rig is needed.

## Built like in real life (every model)
Build in the order a carpenter would, and every part must be held by something:
1. Ground first: a footing or stone base that sits on (or slightly into) the ground. Nothing hovers.
2. Posts and walls stand on the base. Beams rest on posts or walls, never float between them.
3. Roofs rest on the walls; the eave is the lowest roof line, and nothing (beams, post tops, wall tops, signs, chimneys) pokes through tiles. A roof's sag only bends the ridge.
4. Things that hang (signs, lanterns, buckets) hang from something: a bracket set into the wall, a chain or a rope you can see.
5. Things that lean or sit (sacks, barrels, tools) rest on the ground, a shelf or a hook.
6. Parts may meet and sink a little into each other (a post into its footing), but visible faces must not cut through other visible faces.
7. Sizes are real: doors about 2 m, benches 0.45 m seats, steps 0.2 m, a person about 1.8 m.

Checks before calling a model done:
- `python3 scenes/build_check.py`: must say TOTAL floating parts: 0 (every part touches the ground or another part).
- `python3 scenes/eave_check.py` for buildings: look at every corner; nothing through the roof.
- Look at a close render from a low angle, not just the overview.

## Storybook v4 direction (Decided with Tina, 2026-12-18)
- Crooked: gently crooked all over, but neat and even, crooked on purpose. Tiles in tidy rows that follow one big roof curve, not random chunks.
- Textures: hand-painted look with a bit of dirt: soft painted gradients (darker low, lighter high, warm light, cool shadow), visible wood grain and stone shapes, plus grime, moss and worn edges.
- Details on houses: window boxes with flowers, shutters and round windows, ivy and moss on walls and roofs, weathervanes, signs, crooked chimneys.
- References: Tina is sending pictures (style only, never copied).
