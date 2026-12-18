---
name: together-texturing
description: Use when colouring, texturing or choosing materials or palette colours for Together game assets (repo Axofox/together-): per-face vertex colours from the shared palette, a hand-made surface shader, glow parts, no image textures.
---

# Together: texturing (colour and surface)

Together has no image textures, no UVs and no normal maps. Colour is painted per face, and a shared shader adds the hand-made surface on top. This keeps the look of the references, and the game stays fast. Read the "Colour and texture" section of `style/STYLE.md`.

## Rules

- Colour lives in the vertex colour attribute `Col` (float, face corner domain, linear values).
- Two shared materials, never more: `TogetherFlat` (everything) and `TogetherGlow` (parts that give light). Never make a new material per asset.
- Only use palette keys from `PALETTE` in `tools/lowpoly.py`. Need a new colour? Add it to `PALETTE` with a clear name, then use the key. Never type hex codes into scenes.
- Palette mood: muted, warm, slightly dusty. No pure white, no pure black, no neon. Strong colour only for tiny accents (mushroom red, gold buckle, flame).

## How to paint

- Every `Prop` part takes `col=` (a palette key) when it's added.
- `jitter=` is the random brightness per face. Use 0.04 by default, 0.05 to 0.08 for nature and planks, and 0 for tiny face parts (eyes, nose).
- `top=` gives upward faces a second colour (grass on rocks, snow on roofs, moss). `top_min` sets how flat a face must be (0.7 to 0.9).
- `glow=True` makes a part a light source: lantern glass (`window_glow`), windows, flames (`flame`). See the together-lighting skill for how it lights the scene.
- `build(ground_shade=0.22)` (the default) darkens the bottom 0.6 m of a prop so it sits on the ground. Use 0 for ground tiles, paths and anything that isn't standing on the ground.
- Detail is geometry, not paint. A window frame is boxes, a belt is a box, wood grain is separate planks with different jitter.
- Contrast between neighbouring parts: wood_dark frames on plank walls, iron bands on wood barrels, darker boots under pants.

## The surface shader (`TogetherFlat`, renders)

These are built in `flat_material()`. Change them only together with `STYLE.md`.

- Paint unevenness: noise at scale 3.5, plus or minus 10 percent.
- Worn edges: pointiness brightens edges and darkens creases.
- Crease shading: ambient occlusion over 0.35 m.
- Faint bump: fine noise at scale 38, strength 0.2.
- Matte: roughness 0.82, specular 0.25.

Avoid two faces at exactly the same height that overlap. They render as black patches. Give stacked or neighbouring tiles slightly different heights or small gaps.

## Colour per house level (keeps poor vs rich readable)

| Level | Main colours |
|---|---|
| Hut | earth, straw, wood_dark, cloth_brown |
| Cottage | wood, plank, straw, cream |
| Timber house | plaster, wood_dark, roof_red |
| Stone house | stone, roof_slate, cloth_blue accents |
| Manor | stone, roof_slate, purple, cloth_red, gold |

Clothes follow the same ladder: poor players wear browns and greys, rich players wear purple, red and gold.

## Seasons and variants

Make variants by changing palette keys (`leaf` to `leaf_autumn`, a `top="cream"` snow cap), not by making new models.

## Export and game

- `lp.export_glb()` swaps in the plain `TogetherFlatGame` material during export, because the texture nodes hide the vertex colour from the exporter. Each GLB then has exactly one colour set (`COLOR_0`), plus `TogetherGlow` only where something glows. Check new exports for `COLOR_0`.
- Three.js: `MeshStandardMaterial({ vertexColors: true, flatShading: true, roughness: 0.85 })` with `addSurfaceNoise()` from `site/main.js`, which gives the same paint unevenness in the shader. Glow parts are emissive.
