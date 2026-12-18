---
name: together-texturing
description: Use when colouring, texturing or choosing materials or palette colours for Together game assets (repo Axofox/together-): per-face vertex colours from the shared palette, one flat material, no image textures.
---

# Together: texturing (colour)

In Together, "texturing" means painting flat colour per face. There are no image textures, no UVs and no normal maps. This keeps the look of the references, and the game stays fast because everything shares one material.

## Rules

- Colour lives in the vertex colour attribute `Col` (float, face corner domain, linear values).
- One shared material for every asset: `TogetherFlat` (`lp.flat_material()`). Never make a new material per asset.
- Only use palette keys from `PALETTE` in `tools/lowpoly.py`. Need a new colour? Add it to `PALETTE` with a clear name, then use the key. Never type hex codes into scenes.
- Palette mood: muted, warm, slightly dusty. No pure white, no pure black, no neon, no strong saturation except tiny accents (mushroom red, gold buckle).

## How to paint

- Every `Prop` part takes `col=` (a palette key) when it's added.
- `jitter=` is the random brightness per face. Use 0.04 by default, 0.05 to 0.06 for nature, and 0 for tiny face parts (eyes, nose) so they stay clean.
- `top=` gives upward faces a second colour (grass on rocks, snow on roofs, moss). `top_min` sets how flat a face must be (0.7 to 0.9).
- Detail is geometry, not paint. A window frame is boxes, a belt is a box, wood grain is separate planks with slightly different jitter.
- Contrast between neighbouring parts: wood_dark frames on plank walls, iron bands on wood barrels, darker boots under pants.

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

Make variants by changing palette keys (`leaf` → `leaf_autumn`, a `top="cream"` snow cap), not by new models.

## In the game

Three.js: `MeshStandardMaterial({ vertexColors: true, flatShading: true, roughness: 0.85, metalness: 0 })`, one shared instance. The GLB carries the colours as `COLOR_0`.
