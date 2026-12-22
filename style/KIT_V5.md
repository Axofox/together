# Together v5: building list and reusable kit (draft, 2026-12-20)

Target look: `references/ours-v5-test-painted-house.png` (Tina: "very close to what I want"). Style rules: `STYLE.md` v5 section and tilt rule.
Status: **Proposal**. Tina approves this list, then the kit is built in grey clay, then the buildings (WORKFLOW.md).

## 1. Buildings (what the game needs)

| Building | Size (m) | Tilt | Steampunk joke | Inside (game) | Notes |
|---|---|---|---|---|---|
| **Tavern** | 9 x 7, 2 floors | calm 2 | Beer boiler: copper brewing kettle on the side wall, pipe into the bar, steam whistle at closing time | Bar with taps, tables and benches, hearth, stairs | The village meeting place; biggest windows, hanging sign, outdoor benches |
| **Workshop** (inventor) | 7 x 5 + tower | characterful 7 | Telescope or crane on a stacked tower; steam engine with flywheel driving the workbench | Workbench, gears on the wall, tool rack | The odd one: stacked mismatched blocks, outside stairs, most pipes |
| **Tailor** | 5 x 4, 2 floors | calm 2 | Steam-powered sewing machine in the shop window, a giant brass needle and thread spool as the sign, pipe puffing from the treadle | Counter, cloth rolls, mannequin, mirror | Narrow and tall, fabric awning |
| **Tool shop** | 6 x 5 | calm 2 | Giant wrench and hammer crossed over the door; a gear-driven tool rack that turns in the window | Counter, tool racks, crates | Goods (barrels of nails, shovels) outside the door |
| **Bakery** | 6 x 5 | calm 2 | Steam oven chimney shaped like a loaf or a whisk, bread smell puffs; conveyor that slides loaves out of the wall | Oven, counter, bread shelves, flour sacks | Big chimney, warm glow, bread display window |
| **Homes: replaced by the five levels below (2026-12-22)** | | | | | |
| **Home, level 1** | 4 x 3 | calm 2 | Teapot chimney | One room: bed, table, stove | Every player's first home |
| **Home, level 2** | 5 x 4, 2 floors | calm 2 | Rooftop water tank with gauge, or a little windmill | Two rooms | Jettied upper floor |
| **Home, level 3** | 6 x 5 + add-on | characterful 7 on the add-on | Weather machine or clock on the gable | Three rooms | Stacked add-on, outside stairs |

**Homes (Decided 2026-12-20):** players upgrade their own home on the same plot, levels 1 to 3. More levels can come later. Each level keeps the look of the one before and grows (a floor, then an add-on), so a friend recognises your house after an upgrade.
**Five levels (Tina, 2026-12-22), built in `tools/homes.py`:** 1 hut of patched boards, 2 cottage, 3 timber house with a second floor, 4 stone house (stone wing, steam engine, porch), 5 manor (observatory tower, winter garden). Picture: `references/ours-homes-levels.jpg`. The door, the front window and the teapot on the chimney keep their place at every level. The smoke comes out of the teapot's spout; at level 5 it is gold.
**Shops (Decided 2026-12-20):** tailor, tool shop and bakery first.

Every building: its own silhouette, same family; one joke each; built from the kit below.
**Open:** more buildings from `props.md` later (storehouse, market stall, bank, smithy, mill, pier).

## 2. Reusable kit (one part, many buildings)

Each part has 2 to 3 variants (seeded), the painted material set, and is checked once (floating, flicker, all sides).

| Group | Parts | Used by |
|---|---|---|
| **Base** | stone plinth, corner quoins (long/short), stone steps (1 to 3), stone stairs with landing | all |
| **Walls** | white plaster ground wall, stone ground wall, coloured plaster (red, ochre, sage) for add-ons, wall corner | all |
| **Timber** | sill beam, joist ends (jetty), corner post, mid post, top plate, brace (cut to fit), king post | timber floors |
| **Openings** | arched door with stone surround, plank door, shop window (wide), stone-framed window, timber window, round attic window, porthole | all |
| **Roof** | swoop roof (sizes 4, 5, 6, 9 m), curved bargeboards, ridge caps, gable wall following the curve, small awning, dormer | all |
| **Tower / add-on** | narrow tower block (1.4 x 1.6), coloured add-on block, small own roof, tilt (shear 2 or 7) | workshop, Home level 3 |
| **Chimneys** | plaster chimney with stone band, flashing, brass cowl, stovepipe, smoke puffs | all |
| **Steampunk** | copper pipe straight/elbow/flange/clamp, valve wheel, pressure gauge, boiler on saddles, firebox, flywheel, gear, steam whistle, water tank | the jokes |
| **Details** | wall lamp on bracket, hanging sign, flower box, shutters, barrel, crate, bench | all |

## 3. Materials (painted look, one set for everything)

white plaster, coloured plasters, stone (big rounded stones, dark gaps), wood (calm grain), roof tiles (chunky, follow the curve), slate (blue), copper, brass, iron, window glow.
Made procedurally in Blender, then baked into one texture per building for the game (**Proposal**, see STYLE.md).

## 4. Build order

1. Kit parts in grey clay, one showcase sheet: Tina OK.
2. Home level 1 (smallest, tests the kit), then Tavern (most important), Bakery, Tailor, Tool shop, Workshop, Home levels 2 and 3. Tina OK after each.
3. Painted materials and baking: Tina OK.
4. Export to the game, replace the placeholders.

## 5. Budgets

Home level 1 under 2,000 triangles, Home levels 2 and 3 and the shops under 3,500, Tavern and Workshop under 6,000. Reuse meshes (one tile, many copies). The first test house has about 4,400 faces, mostly small bevels: the kit versions use fewer.
