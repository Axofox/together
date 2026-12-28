---
name: "together-road-kit"
description: "Use when making, changing or placing dirt roads or paths for Tina's Together game (repo Axofox/together): wobbly 4 m road tiles with roadside rocks and walkable physics."
---

# Together road kit

Tina approved this look on 2026-12-20 ("way better"). Source of truth: `style/STYLE.md` section 17 (Roads) in the repo. Also read the road notes in `docs/notes/island.md`: the island's dirt roads are now drawn by `site/dirtroads.js`. Reference renders: `style/references/ours-v5-road-kit.png`, `ours-v5-road-kit-in-game.png`.

## Where things live
- Generator: `tools/road_kit.py` (pure Python, no Blender). `python3 tools/road_kit.py` writes `site/assets/roads/road_kit.json`.
- Game: `site/roads.js` (`loadRoadKit`, `autotile`, `placeRoads`), hooked into `site/main.js` (`layRoads`, `groundAt` includes the road surface, boulders via `addObstacle(..., 'road-rock')`).
- Layout: `roadTiles` ({kind, x, y, rot in degrees anticlockwise, variant}) or `roadCells` ([i, j]; tile centre at i*4+2, j*4+2, picked by `autotile`).
- In Tina's live Blender: exec `tools/road_kit.py`, then `blender_build(build_piece(kind, variant), name, location, rotation)`.

## The look (keep it)
- 4 m grid, road 2 m wide, worn grassy edge 0.45 m that dips under the grass.
- Two wheel ruts, a slight hump in the middle, warm brown dirt.
- Wobbly, never ruler-straight: about 30 cm meander and a little width breathing.
- Rocks: boulder clusters (one big 0.16 to 0.3 m, one or two small) beside the road; pebbles and grass tufts on the worn edge; the odd flat stone in the dirt.
- Pieces: straight, end, tee, cross, curve_s (one tile), curve_l (2 x 2). Three wobble variants each.

## Rules that make joins seamless
- Every road end meets the middle of a tile edge.
- All wobble, width variation, height noise and colour noise are multiplied by a border fade that is 0 on every 4 m grid line (0.9 m ramp). So every edge has the same cross-section and any piece joins any other in any rotation.
- No decoration within 0.45 m of a tile edge.
- Check after any change: border heights of neighbouring pieces match (0 mm).

## Physics (never skip)
- The road surface is part of the ground (`groundAt` = max of terrain and road surface), so feet stand on the road, not 5 to 7 cm inside it.
- Boulders are obstacles for walking and pathfinding; pebbles and tufts are not.
- Tiles are draped over the terrain per vertex.

## Test before showing Tina
- `?demo=roads` lays a test network near the camp, walks along it and into a boulder, logs `ROADS {...}`. Smoke test in `tests/smoke.spec.js` expects: most samples on the road, feet within 5 cm of the surface, boulder blocked, villager stops before it.
- Locally: Playwright's browser download is blocked; run with the installed Chrome: `cd tests && PW_CHANNEL=chrome npx playwright test`.
- Look at a screenshot of the roads in the game before saying it's done.

## Budget
About 500 to 1,000 triangles per tile, kit file about 240 KB gzipped (positions in mm, colours 0 to 255). Merge all placed tiles into one surface mesh and one decoration mesh.