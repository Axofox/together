---
name: "together-lighting"
description: "Use when lighting, rendering, framing or checking a render of Together game assets or scenes (repo Axofox/together), in Blender or in the Three.js game: warm soft light, 3/4 view, few small check images."
---

# Together: lighting and rendering

One lighting setup for every check render, mirrored in the game so assets look the same in both places. Style is v5 since 2026-12-20 (`style/STYLE.md`): judge renders against `style/references/ours-v5-test-painted-house.png`.

**Token budget (Tina, 2026-12-20):** check quietly at small size (max_size 512 to 700), show Tina ONE combined final picture, not every step.

**Tina's live Blender:** if she can't see well, set the viewport to Material Preview, turn off relationship lines (`overlay.show_relationship_lines`), and frame the asset; in the .blend use a warm sun from the side plus a weak sky fill.

## Buildings: day and night (2026-12-21)
- Judge against `style/references/ours-shops-day.jpg` and `ours-shops-night.jpg`.
- `stage()` in `tools/shops.py`: golden sun 5.0 (1, .70, .42), 28 degrees above the horizon, lavender fill .7, sky from peach to blue at .55, AgX Medium High Contrast.
- `tools/shops_scene.py` makes one file with the scenes "Golden hour" and "Night" (moon .8, dark violet sky, exposure 1.0) and a 240-frame loop.
- Every building has warm lamp lights and one more in front, so the name can be read at night.
- In the game, lamps follow the light mood: `LIGHT` and `setShopLight` in `site/shops.js`. One real light per building, no shadows from it.

## Blender check renders

Use `python3 tools/shops.py --shots clay|paint --only <name>` (the other building scripts take the same flags). It sets up the light with `stage()`: Cycles on CPU, 24 samples, denoise on, AgX Medium High Contrast.
- **Character lineups:** lower camera (elev about 14), wider image (1200x600).
- **Single props:** put them on a small `ground_tile` so you judge them on grass, not on a void.

## Always check

After rendering, Read the PNG and check it against `style/references/`:

1. Shapes read clearly and the painted textures (tiles, stones, wood) are visible, not flat-lit.
2. Colours stay muted and warm, with no blown-out greens.
3. Shadows are soft and fall to the lower right.
4. The silhouette reads at small size. Squint, or downscale to 200 px.
5. Nothing pokes through where it shouldn't.

Fix the asset and render again before showing Tina. Send her the render with one line saying what changed.

## Game (Three.js)

All light lives in `site/sky.js` (moods in `MOODS`, the island day in `DAY`, its own tone mapping). When the game and the Blender render differ, tune the game until it matches the render, not the other way round.

## Day, night and seasons

Already built: `site/sky.js` (day and night), `site/snow.js`, `site/spring.js`, `site/autumn.js`. Read the light notes in the repo (`docs/notes/seasons-light.md`, or CLAUDE.md if that file is not there) before changing them.