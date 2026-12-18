# Together: style lock (v1, 2026-12-18)

This is the locked look. Every asset follows it. Change it only on purpose, and then update this file and the skills.

References: `style/references/world-diorama.png` (world, nature) and `style/references/characters-blocky.png` (people).
Proof renders: `renders/style_test.png`, `renders/characters_test.png`.

## Originality (Decided)

- The references set the **style only**. Never copy them: no reproducing their compositions, characters, props or layouts.
- Every asset and scene is an original design: randomised shapes, proportions, colour picks and layouts, built from seeds, all inside the rules below.
- The small diorama in `renders/style_test.png` is a style test, not the world.

## In one line

Faceted low poly world plus chunky blocky people, flat matte colours, soft warm studio light, cosy and slightly toy-like.

## Shapes

| Thing | Rule |
|---|---|
| Nature (trees, bushes, rocks) | Faceted: icospheres (subdiv 1, max 2), 5 to 8 sided cones and cylinders. Slight random wobble so nothing is perfectly regular. |
| Pines | Thin trunk, 2 to 4 stacked cones, each slightly twisted and tilted. |
| Leafy trees | Thin trunk, 2 to 3 overlapping faceted balls. |
| Rocks and cliffs | Chunky blocks or faceted lumps, slightly tilted, grass on every flat top. Cliffs are wide masses, not towers. |
| Ground | Diorama slab: green top, darker green sides. Earth sides only where the ground is cut (paths, fields). |
| Buildings and props | Boxes with a small chamfer (bevel 0.01 to 0.03, 1 segment). Built like the real thing, simplified: boards, beams, frames as separate boxes. |
| People | Boxes only. Head is about a third of body height. Mitten hands, stubby legs, square nose, rectangle eyes, thick brows, chunky beards. |
| Never | Smooth shading, subdivision surfaces, round smooth spheres, realistic proportions, thin fiddly details smaller than about 3 cm. |

## Colour and "texturing"

- No image textures and no UVs. Colour is painted per face into the vertex colour attribute `Col`.
- One shared material for everything (`TogetherFlat`): vertex colour into a matte Principled BSDF, roughness 0.85, low specular.
- Every face gets a small random brightness jitter (3 to 6 percent). That is what makes it look hand-made, like the references.
- Upward faces can take a second colour (grass on rock, snow, moss).
- Only use palette colours from `tools/lowpoly.py` (`PALETTE`). Muted and warm. No pure white, no pure black, no neon.
- Details are geometry, not paint: a plank is a box, a belt is a box, a window frame is four boxes.

## Light

- Warm key sun from upper left front (50 degrees down), soft shadows (about 8 degree sun angle).
- Cool, weak fill from the opposite side (25 percent of the key).
- Low ambient (world strength 0.55) so facets stay readable.
- Backdrop for renders: `backdrop` (#7a7378). Tone mapping AgX, Medium High Contrast.
- In the game (Three.js): `DirectionalLight` warm #fff0dc, `HemisphereLight` sky #cfdcff / ground #5b8540 at low intensity, soft shadows on, `MeshStandardMaterial({ vertexColors: true, flatShading: true, roughness: 0.85 })`.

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
