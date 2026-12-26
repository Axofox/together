# Together: art direction and style lock (v5, 2026-12-20)

The v4 version of this file is in `archive/style-v4/STYLE.md`.

## Locked building style (Decided, Tina 2026-12-21): `SHOPS_STYLE.md`

The two shops set the look for every new building: models, textures, colours, light and movement. Read `SHOPS_STYLE.md` before making one. Where it disagrees with anything below, it wins.

## v5 direction (2026-12-20): read this first

Tina, 2026-12-20: "I think we are closer to what I want and imagine." Where v5 and the v4 sections below disagree, v5 wins; items marked **Proposal** still need Tina's OK before they become rules.

**One line (Decided):** cosy white storybook houses, chunky and low poly, with painted-look textures, and one steampunk gadget joke per house.

**Two flavours, combined (Decided):**
- **Cosy storybook:** white or cream plaster, stone only at the base, corners, door arch and sills, timber-framed upper floor that can jut out, big roofs with character (concave swoop, curved bargeboards, chunky uneven tiles), warm glowing windows, lamps, flower boxes, steps.
- **Cartoon steampunk:** tall narrow houses built from stacked, mismatched blocks of different heights, each with its own small roof; stovepipes and pipes running along the outside walls; outside stairs; round windows.
- Combined: a cosy white house that grew extra bits over time (a narrow tower, a coloured add-on, a pipe chimney), held together by steampunk plumbing.

**Steampunk joke (Decided):** each house gets one gadget with a job: telescope dome, little steam engine with flywheel, boiler, clock, teapot chimney. Brass and copper, pipes that go somewhere, gauges, valves, steam puffs.

**Liked:** the teapot chimney; the swooping white houses ("they have character"); the observatory house ("funny steampunk").
**Not liked:** pastel crooked houses (too childish, leaning on purpose felt "too intentional"); tall white serious townhouses (too serious); plain boxes with things stuck on (too straight).

**Proposals (ask Tina):**
- **Textures:** low poly shapes, detail painted in the texture (tiles, stones, wood grain, dark gaps, light edges, painted light). This replaces "No image textures, no UVs" in section 6: procedural painted materials in Blender, baked to one image per building for the game.
- **Lean: moved to Decided below (tilt rule, 2026-12-20).**

**Tilt rule (Decided 2026-12-20, Tina liked the 2 and the 7 degree houses from the tilt ladder, `references/ours-v5-tilt-ladder.png`):**
1. Every tilt has a reason: a tall thin part leans away from the main house, a heavy upper floor sags, a chimney leans with the wind. No reason, no tilt.
2. One gesture per block: a block leans as a whole, in one direction. Never every wall, beam and window at different angles.
3. The ground stays level: base, steps and doorstep are flat. The tilt grows with height (a shear, not a rotation): straight at the bottom, leaning at the top.
4. Numbers: two levels. **Calm** houses (most of the village): the tallest part leans 2 degrees. **Characterful** houses (the odd ones, workshops, the inventor's tower): 7 degrees. Add-ons counter-lean at 0.7 of that, the main house at 0.25. Nothing in between, never more than 7.
5. Neighbours counter-lean: if the tower leans right, the add-on leans left.
6. Hanging things stay plumb: lamps, signs, chains hang straight down. Windows and doors follow their wall.
7. Long lines sag instead of tilting: eaves, ridges and floor bands may dip slightly in the middle.
8. Test: if you would worry about walking under it, it is too much.
This replaces the v4 rule "walls lean a little (`wonk`)" in section 4.
- **Budget:** small house about 1,500 to 2,500 triangles (the first test, `ours-v5-test-painted-house.png`, has about 4,400 faces: too many, mostly small bevels).

**v5 references** (mood only, other artists' work, never copy; the repo is private, keep it that way while these are here):

| File | Use for |
|---|---|
| `references/v5-white_houses_swoop_roofs.png` | Concave swooping roofs, curved bargeboards, white walls, stone arches (main shape reference) |
| `references/v5-white_stone_cottage_scalloped_tiles.png` | White walls, stone corners, scalloped tiles, small tile awnings |
| `references/v5-observatory_telescope_house.png` | The steampunk joke: one big brass gadget on a cosy house |
| `references/v5-cartoon_steampunk_stacked_house.png`, `v5-cartoon_steampunk_stacked_house_views.png` | Stacked mismatched blocks, outside pipes and stairs, round windows |
| `references/v5-steampunk_buildings_sheet.png` | Steampunk clutter: boilers, tanks, pipes, lanterns |
| `references/v5-rpg_cottages_sheet.png` | Chunky silhouettes, painted texture detail, glowing windows |
| `references/v5-stone_base_timber_cottage.png` | Big rounded stones and chunky slates done by texture |
| `references/v5-red_tile_painted_house.png`, `v5-tall_tower_house_blue_roof.png`, `v5-timber_cottage_on_tile_base.png` | Painted low poly look, tall narrow towers, flared roofs |
| `references/v5-house_with_gazebo_dome.png`, `v5-jettied_house_box_window.png`, `v5-timber_shop_hanging_sign.png`, `v5-small_cottage_flower_box.png` | Add-ons: dome, box window, hanging sign, flower box, jetty |
| `references/ours-v5-test-*.png` | Our own tests from 2026-12-20 (painted house, wobbly house, three flavours) |

---

What Together looks like. `QUALITY.md` is the quality bar, `WORKFLOW.md` is how we work (kit in clay first, Tina's OK between steps). The skills in `.claude/skills/` are the how-to.

Marking: **Decided** = Tina agreed. **Proposal** = a starting value, check in game and ask Tina before locking it.

This is its own game, not Island District: fantasy is welcome, the camera is low behind your villager, the light is golden and hazy, the colours are warm storybook.

## 1. Identity (Decided)

See the v5 direction at the top. Feelings stay: belonging (friends, homes at human scale), wonder (discoveries, a bit of magic), warmth (golden light, cream, wood), easy to read (paths, people and things you can use always stand out).

Avoid: cold grey industrial colours, overhead strategy view as the main camera, plain boxes with things stuck on, grit and heavy dirt, neon, glossy plastic, random melted wonkiness, copying any game.

## 2. Originality (Decided)

- References set the **style only**. Never copy their compositions, buildings, characters, props or layouts.
- Every asset and layout is our own design, randomised from seeds, inside these rules.
- Small dioramas are only style tests. The island is big.

## 3. References (Decided)

v5 references are listed at the top. Still valid from earlier versions:

| File | Use for |
|---|---|
| `references/characters-blocky.png` | Blocky villagers (people, current) |
| `references/light-dusk-island.jpg`, `light-soft-lake.jpg`, `light-night-glow.jpg` | Dusk, day, night moods |

Older references (v3, v4) are in `archive/style-v4/references/`.

## 4. Shapes

**Decided:** shape first. Every asset must look good as a grey clay render before any colour.

- **Primary** (about 60 percent of what you notice): big readable masses, the roof dominates the house, slightly exaggerated.
- **Secondary** (30): how it's built: beams, quoins, recessed windows and doors, layered roof boards, footings, posts.
- **Tertiary** (10): clusters near doors, paths and things to use: window boxes, ivy, signs, lanterns, firewood. Quiet surfaces in between.
- **Tilt:** follow the v5 tilt rule at the top (calm 2 degrees, characterful 7, ground level, hanging things plumb). Never melted.
- **Nature:** faceted (icospheres subdiv 1 to 2, 5 to 8 sided cones), lumpy crowns, slight wobble. Trees 7 to 12 m.
- **Crystals:** sharp facets, clusters of different sizes and angles, rooted in rock.
- **People:** boxes only, head about a third of body height, mitten hands, stubby legs. Keep this; don't redesign villagers without Tina.
- **Never:** smooth spheres, subdivision blobs, realistic proportions, details thinner than about 3 cm.

## 5. Colours (Decided: these are the real values in `PALETTE`, `tools/lowpoly.py`)

Use palette names only. New colours go into `PALETTE` first, then here.

| Group | Names and hex |
|---|---|
| Walls | `cottage_wall` #efdcbc, `plaster` #e8dcc2, `daub` #e9d3b0, `stone` #bdb6a8, `stone_dark` #8f877a |
| Roofs | `roof_board` #d77a3e, `roof_board_dark` #b9612f, `terracotta` #c46a4a, `thatch` #c9a558, `roof_slate` #5d6470 |
| Wood | `timber` #7c5032, `wood` #a27148, `wood_dark` #6e4a30, `plank` #b88a5a, `door_wood` #8a5536, `log_end` #dcb47c |
| Accents | `shutter` #5f7f8f, `flower_red` #d65a4f, `flower_pink` #e39ab8, `flower_yellow` #e8c94a, `flower_white` #efe8da, `gold` #e2b23c, `iron` #55595e |
| Green | `grass` #5b8540, `grass_light` #7fae4a, `moss` #3f6a30, `ivy` #4c7a34, `ivy_light` #6c9c44, `leaf` #a3bb3a, `leaf_sage` #8fae6f, `leaf_gold` #c2b25a, `pine` #3f7a3c |
| Ground | `earth` #6b4a32, `sand` #d8c48e, `rock` #aeadab, `rock_dark` #82817f, `trunk` #6a4a33 |
| Water | `water` #8fb2d6, `water_light` #c6dcef, `water_deep` #5d86b0 (game river is turquoise, see `site/main.js`) |
| Glow | `window_glow` #ffc46b, `flame` #ffb347, `ember` #ff7a2e, `crystal` #c9a8e8 (lilac) |

Rules:
- Orange roofs and pink blossoms are the focal colours. Cream, wood and greens are the calm background.
- Variation inside a material (3 to 6 percent brightness jitter per face), not random unrelated colours.
- Golden light warms everything but must not turn the scene one yellow filter.
- The cave is the cool contrast: lilac crystals in darker stone.
- **Proposal:** add blossom shades (light #f6c9cd, main #e7a0b1, deep #c87998) and cave stone (#514c59, #746b79, #98909b). Check in game first.

## 6. Surfaces and textures

- **v5 Proposal:** painted-look textures do the detail (see the top). Until Tina locks it, the old rule (per-face vertex colour, `COLOR_0`, shared `TogetherFlat` material) is what the game exports.
- A bit of dirt where it makes sense: moss and ivy, worn thresholds, grime at the base. Cosy, not decayed.
- Glow parts (windows, lamps) use `TogetherGlow`.

## 7. Light and atmosphere

**Decided:** the light moves slowly by itself, the same for all friends (2026-12-22); golden stays one of the long moments and the light for renders and test pictures. Haze and sunbeams are part of the look, not an effect to remove.

| Mood | Sky (horizon, middle, top) | Sun | Feel |
|---|---|---|---|
| Morning | #ffdcc6, #cdd0e8, #8db3de | #ffcf9e, 12 degrees | thin mist over the water |
| Golden | #ffd2a0, #dfb7c6, #8c9fd0 | #ffb066, 20 degrees, from behind | long soft shadows, lavender shade |
| Day | #e3eef2, #a8cdea, #6a9fd8 | #fff0d6, 42 degrees, lights the shop fronts | clear and readable |
| Dusk | #f8b193, #b394c4, #56649f | #ff9a68, 8 degrees, sets over the sea | lights start to glow, fireflies over the water |
| Night | #544f8a, #302f68, #171a42 | moon #aab4ff, weak | stars, warm pools of lamplight |

**Snow (2026-12-23, approved by Tina):** soft white with cool shade, never plain white paint. It lies on what faces the sky, leaves eaves, walls and the beach free, lets tiles and stones show at their edges, and lies thin here and there. Stone paths, roads and garden beds are swept. Leaves turn paler, with rime. Flakes are few and slow. Rules in `site/snow.js`.

**Spring (2026-12-24, approved by Tina):** warm pale pink blossom with green showing through, never a solid pink ball. Petals are few and slow. Tulips red, yellow and pink, daffodils yellow and white, crocuses violet, white and yellow. Grass and young leaves a little fresher, not neon. Rules in `site/spring.js`.

**Autumn (2026-12-26, Proposal, waiting for Tina):** warm and mixed, no two trees alike: birches golden yellow, oaks from amber over orange to deep red, apple trees golden with red apples. Pines stay green. Leaves come down few and slow and lie loosely, never a closed carpet. Grass only a little golden. Rules in `site/autumn.js`.

- Defined in `MOODS` in `site/sky.js` (2026-12-22; `tools/lowpoly.py` holds the old values). Light button and `#golden` / `#day` / `#dusk` / `#night`.
- Hemisphere light in the sky colours, weak lavender fill, fog in the horizon colour. The sea mirrors the sky toward the horizon and melts into it.
- View curve: AgX with extra contrast, close to the Blender renders' Medium High Contrast (`CONTRAST`, `SATURATION` in `site/sky.js`). Don't go back to plain AgX: it looks grey.
- Island day (`DAY` in `site/sky.js`): 48 minutes on the real clock (Claude's pick, change any time). Cloud shadows on the ground by day. Fireflies: mostly over lake and river at dusk, few at night, rarely near trees (`site/air.js`).
- Changing the mood by hand takes 2.4 seconds: the old sun fades out before the new one comes up, lamps ease on.
- Blender renders: Cycles, AgX, small depth of field for the miniature look. In the game: no blur.
- **Proposal:** stronger haze between far layers (not near your villager), a few cheap sunbeam meshes through tree gaps, a cool glow inside the cave with readable paths. Phones first: if it's slow, simplify.

## 8. Camera and composition (Decided: this is what the game does now)

- **Follow view:** low behind your villager (about 17 degrees above the horizon, `FOLLOW.elev` 0.3), distance 10.5 m on a phone, 8.5 m wide screen, aim a little above the head (`LOOK_UP`).
- Views: Behind, Shoulder, Front, Eyes (Second Life style), quick zoom Near/Mid/Far, free Island view.
- Trees, buildings and props fade near the camera and around you (`SEE` material). People stay solid.
- Because you see the world from the side: doors, windows, eaves and footings need real depth from a low angle, not only from above. Always check a low close render.
- Lead the eye with paths, fences, light, gaps in trees and landmarks.

## 9. Standing on the ground (Decided)

- Building sites are levelled pads (cut and fill), stone footing set in, step at the door.
- Props, trees and rocks stand on the real terrain triangles.
- Check: `?demo=ground`, `?demo=view-tavern`, `?demo=view-hut`.

## 10. Built like in real life (Decided)

1. Ground first: footing or stone base on or slightly into the ground.
2. Posts and walls stand on the base; beams rest on posts or walls.
3. Roofs rest on the walls; nothing pokes through. A roof's sag only bends the ridge.
4. Hanging things hang from a bracket, chain or rope you can see.
5. Leaning or sitting things rest on the ground, a shelf or a hook.
6. Parts may sink a little into each other; visible faces must not cut through.
7. Real sizes: doors about 2 m, bench seats 0.45 m, steps 0.2 m.
8. Cut ends to fit. Where a timber meets another at an angle, its end is cut to that timber's face: a brace foot follows the post and the sill, its head follows the rail; rafters sit on the wall plate; bargeboards get a plumb cut where they meet. Never a square-ended box pushed into a neighbour.
9. 2 mm rule. No two outside surfaces may lie in the same plane and overlap (it flickers). Keep them at least 2 mm apart. Overlaps are fine only where nobody sees them (inside a wall, a spindle through a hub).
10. Same on every side. Whatever comes through one wall comes through the opposite wall the same way: joist ends, joist tails on the gables, purlins, ridge. Count the ends on opposite sides.
11. One piece or assembly. Made in one go (cast, carved, turned) is one mesh: a gear, a boiler shell, a finial. Put together by people is separate touching parts: beams, boards, stones, bolts.
12. Measure, don't guess. Place a part on another by reading the other's real surface (vertices, ray cast), not a separate formula.
13. Stone only where it does a job: plinth, corners, door and window surrounds. Plaster between. The wall continues up between the floor joists; no filler bricks.
14. Stones are dressed, not bricks: irregular outlines, clipped corners, slightly bowed edges and tilted faces; corner stones alternate long and short.
15. Gable apex: the two bargeboards are mitred and meet a finial post (drop below, carved top); the ridge caps end against it. Purlin ends come out on both gables.
16. Shingles: length at least 2 x exposure + 10 cm (two layers everywhere, no light through), staggered joints, rows along the real roof slope; ridge caps placed on the measured shingle tops.
17. Mirrored parts: point all faces outward before bevelling. A bevel on an inside-out box makes spikes.

Checks: the kit gate (0 floating, 0 flicker, normals, UVs, budget) and a low close render. In live Blender: the surface check (0 floating) and the flush-face check (0 pairs) from the kit scripts.

Review every model from every side before showing Tina: all 4 corners, each side straight on, from above, the low game camera, and a rendered close-up of every corner and joint. Solid view hides some faults (inside-out bevels); the rendered pass is required.

## 11. Buildings and details

The building list and the reusable kit are in `style/KIT_V5.md`.

## 12. Scale and budgets (Decided)

1 unit = 1 m. Z up in Blender, Y up after export.

| Asset | Size | Triangles |
|---|---|---|
| Villager | about 1.35 m | 400 to 700 |
| Small prop | | under 300 |
| Tree, rock | | under 400 |
| Building | | about 1,500 to 6,000, file under about 2 MB |
| Whole visible scene | | under 150,000 |

Reuse meshes (one board, one stone, many copies).

## 13. Interface

**Menus (2026-12-23, asked for by Tina: slim, like a real menu):** a printed menu card. Paper #fdf6e6 with a fine brass line inside the edge, the name centred in Bitter, rows of name, dotted line and price, a small line of text, slim outlined buttons (30 px high, tap area 44 px). Filled pine green only on buttons that cost coins and on Teleport (Tina). Each menu style dresses the card its own way (Tina): Brass Rail a green head with a brass edge, Pocket Compass a wooden frame and round buttons, Workshop Tabs index cards, Tool Belt stitched leather, Quiet Mode plain without lines, Original cream with gold buttons. Teleport is green in all of them. Code: `site/menu.js`, `site/menu.css`.

**Decided (current), everything else:** rounded (pills 999px, cards 12 to 20px), cream panels #f6efe2 with dark text #2e2a28, gold accent #e2b23c, red #a8453a for warnings. The HUD uses dark translucent panels rgba(46,42,40,.85).

**Proposal:** move toward all light, warm panels so the UI matches the storybook world. Ask Tina before changing.

## 14. Golden reference scene (Proposal)

Before rebuilding many buildings, make one small corner perfect in the real game: one kit-built cottage, a curved path, a fence, a blossom tree, a bit of water, your villager in follow view, golden light. Compare every new asset against it in the same light and camera. A separate small cave scene for the crystals later.

## 15. Review

For every art change, check each line as PASS, FAIL or NOT RUN, with a render as proof:

identity (looks like Together, not a generic prototype), clay shape, built like real life (kit gate clean), palette names only, low camera view, ground contact, scale, fits next to the golden scene, phone performance, original.

Never call it done because the code ran. Look at the render.

## 16. Export (Decided)

GLB per asset, vertex colours as `COLOR_0`, origin at bottom centre. Then `python3 scenes/export_game_assets.py` (writes glTF JSON into `site/assets/`). Characters: an empty with `body`, `head`, `arm_L`, `arm_R`, `leg_L`, `leg_R`.

## 17. Roads (Decided 2026-12-20)

Dirt roads are built from the road kit (`tools/road_kit.py`, game: `site/roads.js`). Look: `references/ours-v5-road-kit.png`.
- **Kit:** tiles on a 4 m grid: straight, dead end, T, cross, tight curve, wide curve (2 x 2 tiles). Three wobble variants each. Every road end meets the middle of a tile edge.
- **Shape:** 2 m wide dirt with two wheel ruts, a slight hump, a worn grassy edge that dips under the grass. Never ruler-straight: the road meanders about 30 cm and breathes a little in width.
- **Joins:** all wobble, width and noise fade to nothing in the last 0.9 m before a tile edge, so every edge has the same cross-section and any piece joins any other in any rotation. Check: border heights match (0 mm).
- **Rocks:** boulder clusters (one big, one or two small) beside the road, pebbles and grass tufts on the worn edge, the odd flat stone in the dirt. Nothing within 0.45 m of a tile edge.
- **Physics (game):** the road surface is part of the ground (`groundAt`), so feet stand on the road, not in it; boulders are obstacles for walking and pathfinding (`addObstacle`, tag `road-rock`); pebbles and tufts don't block.
- **Placing:** the layout lists `roadTiles` ({kind, x, y, rot, variant}) or `roadCells` ([i, j] grid cells, picked automatically by `autotile`). Tiles are draped over the terrain.
- **Budget:** about 500 to 1,000 triangles per tile; the kit file is about 240 KB gzipped.
- Test: `?demo=roads` lays a small network, walks it and walks into a boulder (run it by hand, no smoke test since 2026-12-23: no such tiles on the island).

## 18. Water (Decided 2026-12-20)

Rivers and lakes are built from the water kit (`tools/water_kit.py`, game: `site/water.js`). Fish, lily pads, reeds and water weed come with it.
- **Kit:** tiles on the same 4 m grid as the roads. River: straight, spring pool (end), T, cross, tight curve, wide curve (2 x 2), mouth (river into a lake). Lake: lives on grid corners (dual grid), five shapes: one corner, edge, diagonal, three corners, full. Three wobble variants each.
- **Shape:** every tile is a full 4 x 4 m patch of ground with the water dug in: grass, a bank of earth and wet sand down to the waterline, then the bed. River water 2 m wide, about 0.45 m deep; lakes a little deeper. Water sits 0.32 m below the grass.
- **Joins:** a river meets the middle of a tile edge, a lake shore crosses a tile edge at its middle. Every edge is one of four cross-sections (dry, river, lake shore, open water) and all wobble fades out at the edges, so any piece joins any other. Check: `python3 tools/water_kit.py` prints the worst seam (must be 0 mm).
- **Look:** turquoise, light in the shallows and deep teal in the middle, see-through enough to show the bed and the fish; slow waves, streaks drifting downstream, a white edge along the real shoreline only. Reeds and cattails at the waterline sway, lily pads bob, weed moves with the current.
- **Fish:** wander between deep spots, rest, dart away from people, jump now and then with a ripple.
- **Physics (game):** the tile's ground is the ground (`groundAt`), so feet stand on the banks. Water deeper than 0.1 m blocks walking; bank boulders are obstacles (tag `water-rock`); reeds, pebbles and tufts don't block. Lakes are levelled flat (cut and fill) under their tiles.
- **Placing:** the layout lists `lakeCorners` ([i, j], the grid point i*4, j*4), `riverCells` ([i, j]) and/or `waterTiles`. Water runs downhill: the game picks the flow direction from the terrain.
- **Blender island (Island_v1):** the lake and river are filled to the beds dug in the terrain (collection `Water_v1`): lake level 3.22 m (its spill height), the river falls to the sea at 0 m. Colliders like `Island_collider`: `Water_Rocks_collider` (every rock bigger than a pebble) and `Water_Deep_collider` (water deeper than 0.5 m); water surfaces carry `water=True`.
- **Sea, lake and river on the island (Proposal 2026-12-22):** one paint for all three, `site/waterlook.js`: turquoise over sand, blue-green in the deep, painted ripples, a soft net of light in the shallows, lacy foam lines that roll in, wet sand, glitter toward the sun or moon. The deep colour comes from the light mood (`sea` in `MOODS`). Life on it, `site/waterlife.js`: star glints, lily pads with blossoms on the lake, a jumping fish with rings. Keep it calm: few pads, one fish at a time.
- Test: `?demo=water` lays a small lake and river, walks at the lake, checks the fish and the seams (run it by hand, no smoke test since 2026-12-23: no such tiles on the island).
