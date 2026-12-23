# The locked building style (Decided, Tina 2026-12-21)

"We need to lock this style, I am loving it." The wood workshop (Knot & Plank) and the tool shop (Crank & Spanner) are the reference for every new building. Where an older note disagrees, this file wins.

Look at first: `references/ours-tavern.jpg`, `references/ours-shops-day.jpg`, `references/ours-shops-night.jpg`, `references/ours-shops-textures.jpg` (top: wood, stone, block, brick, roof; bottom: plaster, paint, iron, copper, metal).

## Models
- **One kit:** `tools/shops.py`, class `Kit`. A new building is a new function made of kit parts, added to `BUILD`. No new one-off way of making a beam, a stone or a window.
- **Breathable:** few, large parts with space between them. Leave some wall empty. Props stand in small groups, away from the door and the counter.
- **Nothing is ruler straight:** every edge is worn round (about 3 cm on wood, 5 cm on stone), long beams bow about 1 cm, stones are slightly turned, the ridge sags 7 cm, the eave line wobbles.
- **Shape:** calm lean of 2 degrees, big swooping roof on the measured wall top, curved bargeboards, ridge tiles.
- **Stone** only at the base, corners, door arch and steps. **Chimneys are old brick** with a corbelled top and a clay pot, never stone.
- **Company name** on a framed teal board: across the timber floor, or on posts on the roof when the front is low. Lettering: `NAMES` in `tools/shop_signs.py`.
- **Goods** stand on a shelf inside a window box that sticks out from the wall, never on the sill outside.
- **Plants as accent:** grass and broad-leaf clumps at the foot of the walls, two to four ivy stems, a few violet flowers. Never in front of a door or counter.
- **One steampunk machine** that has a real job.
- **Checks:** 0 flicker, 0 floating (printed by the script), then look at all four sides.
- **Triangles:** these two have 12,720 and 13,911, far above the 6,000 guideline in section 12 of STYLE.md. Proposal: up to 14,000 for a main shop. Homes (`tools/homes.py`): 5,000 for level 1 up to 21,000 for level 5 (the bigger designs with a machine each, `tools/home_designs.py`: 15,000 to 36,000); `k.light = True` gives timbers flat ends and saves a third. The tavern (`tools/tavern.py`) has 22,100: it carries a terrace, a lantern rope and the kettle. Not tested on a phone yet. The greenhouse (`tools/greenhouse.py`) has 25,200: the crops inside are the players' own garden models. Look: `references/ours-greenhouse.jpg`. The robot store (`tools/robotstore.py`) has 24,100, its three robots in the window included. Look: `references/ours-robotstore.jpg`. The fishing hut (`tools/fishhut.py`) is the heaviest with 35,000: deck, bridge, ropes and the open inside. Look: `references/ours-fishhut.jpg`. The farmer's house (`tools/farm.py`) has 27,700, about 130 feathers included. The tailor (`tools/tailor.py`) has 21,700. Look: `references/ours-tailor.jpg`. Look: `references/ours-farm.jpg`.

## Textures
- **Method:** `tools/shop_textures.py` sculpts a real height mesh, then bakes colour, normal and occlusion/roughness/metal from it. Every map repeats. Grain, chips, gaps and edges come from the sculpt, so they always line up.
- **Colour in layers:** base tone per piece, stains, grain, light on the lower lip, age, painted light from above, dark gaps, worn edges last.

| Texture | Size | What makes it | Used for |
|---|---|---|---|
| `wood` | 2 m | wide planks, long soft grain, few knots | boards; darker tint for beams, redder for doors |
| `stone` | 2 m | field stones in rows, mossy joints, grey with some sand | base, paving |
| `block` | 1 m | one dressed stone, pits and soft chips | corners, arches, steps; orange tint for clay |
| `brick` | 1 m | uneven red brick, sooty patches | chimneys |
| `roof` | 2 m | thick hand-made tiles, 8 rows | roofs, awnings |
| `plaster` | 2 m | warm cream, hairline cracks, flaked spots | walls |
| `paint` | 2 m | teal over the wood sculpt, chipped along edges and grain | shutters, signs |
| `straw` | 1 m | four layers of loose stalks, yellow, combed one way | the farm's nest, bales and hat |
| `softcopper` | 1 m | the same plates, looked after: warm copper, a hint of green (Tina, 2026-12-22: rust milder) | copper on all homes |
| `iron`, `copper`, `metal` | 1 m | rust flakes, green patina, hammered plates with rivets | straps and stovepipes, boilers, brass and steel |

- **One map per building** (`--macro`), on a second UV: red is shade in corners, green is dirt (splashed up from the ground, washed down in streaks), blue is a broad change of tone.
- **Age, not too much:** dirt 0.68, dust 0.30 on faces that look up (`DIRT_AMOUNT`, `DUST_AMOUNT`). A little rust, a few paint chips. Cosy and used, never a ruin.

## Colours
Wood orange-brown, tiles red-orange, plaster cream, stone warm grey. Accents: teal paint, copper with green patina, leaf green, violet flowers, gold for coins only.

## Light and movement
- Lamps and windows follow the light mood (`LIGHT` in `site/shops.js`): faint by day, strong at night, with one real light in front of each building.
- Something always moves, slowly: the machine and its wheel, a hanging thing, smoke, leaves. It speeds up when a player uses the shop (`kick`). The wind is slow and uneven.

## The kit in Blender
`python3 tools/kit_library.py <folder>` writes `together-kit.blend`: 26 materials and 42 parts, marked as assets in nine groups (`references/ours-kit-overview.jpg`). In Blender: Preferences, File Paths, Asset Libraries, add the folder, then drag parts in from the Asset Browser. Its materials work out shade and dirt live; a finished building gets the baked map.

## Making a building
1. Write the building function in `tools/shops.py` (homes: `tools/homes.py`, tavern: `tools/tavern.py`, greenhouse: `tools/greenhouse.py`, same flags), check it with `--shots clay`.
2. `--macro --shots paint`, look at all sides.
3. `--macro --export`, then add it with `loadShop` in `site/main.js`.
4. `tools/shops_scene.py` puts the buildings in one Blender file with movement, a golden-hour scene and a night scene.
