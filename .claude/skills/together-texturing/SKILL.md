---
name: "together-texturing"
description: "Use when colouring, texturing or choosing materials for Together game assets (repo Axofox/together): the locked look (sculpted and baked wood, stone, brick, tiles, plaster, chipped paint, rust) and how the game gets it."
---

# Together: texturing (locked style, 2026-12-21)

**Tina locked the look on 2026-12-21** ("I am loving it"): wood and stones included. Source of truth: `style/SHOPS_STYLE.md` in the repo, pictures `style/references/ours-shops-*.jpg`. Where the notes below disagree with it, it wins.

## Use what exists first
- Ready materials: `together-kit.blend` (asset library, project files `kit/`), built by `tools/kit_library.py`.
- Maps: `tools/shop_textures.py` (wood, stone, block, brick, roof, plaster, paint, metal, copper, iron). It sculpts a height mesh, then bakes colour, normal and occlusion/roughness/metal, so grain, chips and gaps line up with the colour. Name boards: `tools/shop_signs.py`.
- New colour of an existing surface: a tint in `MATS` (`tools/shops.py`), not a new texture. New surface: a new function plus an entry in `LOOK`, same layers.
- Colour layers in this order: tone per piece, stains, grain, light lower lip, age, painted light from above, dark gaps, worn edges last.
- Each building bakes one map of its own on a second UV (`--macro`): red shade, green dirt, blue tone. This gives the depth Tina asked for. Bake again after every model change.
- Age, not too much: some dirt at the base, light dust on top faces, a little rust, a few paint chips.
- Lessons: bright outlines round chips and bricks look fake (keep `wear` about .4); flat random stones look fake (lay them in rows); in the game, pale yellow metal washes out, so gold starts deep.

The old rule "no image textures, detail is geometry, colour per face only" is replaced: in v5 the shapes stay low poly and the painted texture does the detail. Read `style/STYLE.md` (v5 section and section 6) and `style/QUALITY.md`. Target: `style/references/ours-v5-test-painted-house.png`.

## Status
- Painted-look procedural materials in Blender: Decided as the look.
- Buildings in the game: shared painted maps plus one shade and dirt map per building (Decided, `site/shops.js`). Vertex colours (`COLOR_0`, `TogetherFlat`) are only for villagers, trees and roads.
- Roads: colour is baked into vertex colours by `tools/road_kit.py` (see the together-road-kit skill).

## The painted look
- Detail in the texture where geometry would be too heavy: roof tiles, stones, wood grain, dark gaps, light edges.
- Painted light: ambient occlusion darkens creases and gaps; each stone and tile a little lighter at its centre or lower edge.
- Stone: big rounded stones (Voronoi distance-to-edge, scale about 1.2), dark mortar, two stone tones, highlight towards the stone centre.
- Plaster: white or cream, very soft noise.
- Wood: calm streaky grain from soft noise, never stripy waves.
- Roof tiles: chunky brick-pattern tiles on UVs that follow the roof curve (u along the ridge in metres, v = arc length down the slope), each row lighter at its lower edge.
- Metals: copper and brass metallic with low roughness; iron dark and matte; window glow emissive warm.
- Cosy dirt only where it makes sense: grime at the base, worn thresholds, a little moss. Not decay.

## Colours
Warm, slightly dusty. Walls white/cream; roofs red-orange tiles or blue-grey slate; wood medium brown; stone light warm grey; accents brass, copper, green shutters, coloured plaster on add-ons (red, ochre, sage). No neon, no pure black. New building and prop colours go into `MATS` in `tools/shops.py`, nowhere else. Roads keep theirs in `COL` in `tools/road_kit.py`. `PALETTE` in `tools/lowpoly.py` is the old list and no other script reads it (checked 2026-12-28): don't add to it, even where STYLE.md section 5 still says so.

## Rules
- One shared material set for every building (stone, white plaster, coloured plasters, wood, door wood, tiles, slate, copper, brass, iron, glow), so the island looks like one artist made it.
- Keep material scripts as text blocks in the .blend and in the repo, reusable by any chat.
- Avoid two faces at exactly the same height that overlap (black or flickering patches): keep 2 mm apart.
- Variants and seasons: change colours, not models.
- Look at a rendered close-up before saying a material is done (stripy wood and tiny busy stones were early mistakes).

## Export and game (current)
- Buildings: `python3 tools/shops.py --macro --export` (the other building scripts take the same flags). The game puts the shared maps on them in `site/shops.js`.