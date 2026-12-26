# Together: props list (v1, 2026-12-18)

**v5 (2026-12-20):** buildings (tavern, workshop, tailor, tool shop, bakery, homes level 1 to 3) and their kit are now planned in `style/KIT_V5.md`; sections 4 and 6 below are the old plan.

Everything the first versions need, in build order. Tick items off as they get a GLB in `assets/`.

**3D restart (2026-12-19):** all building and prop models were removed; they are rebuilt with the kit pipeline. A tick on a building or prop below means the old version existed, not the new one. Nature in the game (trees, rocks, water) is generated in `site/main.js` and is unchanged.
**P1** = first playable (walk, gather, one job, tavern). **P2** = building and houses. **P3** = castle, clothes, polish.

Already in `tools/lowpoly.py`: ground tile, pine, round tree, bush, rock, cliff, mushroom, crate, barrel, stump with axe, villager.

## 1. World and nature (P1)

- [x] Ground tile (diorama slab)
- [x] Island shape: faceted terrain, beach, sea (in the web preview, `site/main.js`)
- [x] Water plane (faceted, see-through over the shallows), [ ] shoreline foam strip
- [x] Pine (3 sizes), [x] round tree (2 colours), [ ] autumn and winter tree variants
- [ ] Tree stump (after chopping), [ ] sapling (after planting)
- [x] Rock (3 sizes), [x] cliff, [ ] broken rock rubble (after breaking)
- [x] Bush, [ ] flowers (3 colours), [ ] tall grass tufts, [x] mushrooms
- [ ] Player-placed roads: dirt path, gravel, cobblestone (pieces that join smoothly at curves and crossings), bridge over streams
- [ ] Small waterfall and stream
- [ ] Hidden cave entrance (rock arch, dark inside, a few crystals)
- [ ] Lookout rock (big coastal rock with a worn path up and a flat top)
- [ ] Stream bridge (wooden, railings) and fishing spot (small plank platform, stool, bucket)

## 2. Gathering (P1)

- [ ] Woodcutting spot: tree with "chop" marker
- [x] Log pile (`assets/props/log_pile.glb`), [ ] plank stack
- [x] Quarry spot (now a building, `tools/quarry.py`): rock face with "break" marker
- [x] Stone block pile (`assets/props/stone_pile.glb`)
- [ ] Tools held in hand: axe, pickaxe, hammer, bucket, fishing rod, broom, basket
- [x] Shared storehouse: open shed, swooping plank roof, firewood inside (`assets/props/storehouse.glb`)

## 3. Characters (P1)

- [x] Villager base (6 parts, 4 hats, beards, 3 skin tones, overalls, belt)
- [ ] More hair: long, bun, braid, bald
- [ ] Women's dress and apron variants
- [ ] Work clothes per job: smock, leather apron, chef hat, guard tunic
- [ ] Rich clothes: cloak, fur collar, feathered hat, jewellery
- [ ] Animations (part rotations in code): idle, walk, chop, hammer, carry, drink, cheer, sit, wave

## 4. Tavern (P1)

- [x] Tavern (cottage style v3): cream plaster on stone, arched windows, stone-arched door, dormer, swooping tile roof, leaning chimney with smoke, wall lantern, 9 x 7 m, open door, lit windows, tiled roof, chimney, hanging sign; roof lifts off when you walk in (`assets/buildings/tavern.glb`)
- [x] Bar counter with tap barrel and mugs (`assets/props/bar_counter.glb`)
- [x] Table with two benches, mugs, candle, bread (`assets/props/tavern_table.glb`)
- [ ] Interior kit: stools, barrels on rack, hearth with fire, mugs, plates, candles
- [x] Notice board (loans and jobs) (`assets/props/notice_board.glb`)
- [ ] Drinks: ale mug, wine cup, cider jug

## 5. Workplaces (P1 one, P2 the rest)

- [ ] Woodcutter's camp: chopping block, saw horse
- [ ] Farm field: crop rows (wheat, cabbage), scarecrow, fence
- [ ] Pig pen with pigs, chicken coop with chickens
- [ ] Well with bucket
- [ ] Mill, bakery oven, flour sacks
- [ ] Fishing pier, fish basket, rowing boat
- [ ] Smithy: anvil, forge, bellows
- [ ] Carpenter's bench, mason's yard
- [x] Market stall with awning (four: eggs, milk, truffles, wool; `tools/market.py`)
- [ ] Weaver's loom, tailor's table
- [ ] Bank counter and chest of coins, mayor's desk

## 6. Houses (P2)

Each level: exterior plus a one-room interior from the shared kit.

- [x] Level 1 Hut (cottage style v3): crooked daub walls on stone, thick swooping thatch, arched window and door, stubby chimney, straw bed (`assets/buildings/hut.glb`), [ ] mud yard
- [ ] Level 2 Cottage: wooden walls, straw roof, small garden
- [ ] Level 3 Timber house: half-timbered, tiled roof
- [ ] Level 4 Stone house: stone walls, slate roof, chimney
- [ ] Level 5 Manor: two floors, garden, gate
- [ ] Building site (scaffold, rope, half-built walls) for every level

## 7. Interior kit (P2)

- [ ] Floors: dirt, planks, stone tiles, rug
- [ ] Walls: wattle, plank, plaster, stone, with door and window versions
- [x] Hearth with glowing fire (`assets/props/hearth.glb`), [x] barrel
- [ ] Furniture: bed (wooden, four-poster), chest, chair, stool, shelf, wardrobe, cooking pot, candle, lantern, painting frame, plant pot

## 8. Castle stages (P3)

- [ ] Stage 1: wooden palisade wall
- [ ] Stage 2: gatehouse
- [ ] Stage 3: stone tower
- [ ] Stage 4: great hall
- [ ] Stage 5: keep with flags
- [ ] Construction site version of each stage

## 9. Village decoration (P3)

- [x] Lantern on a post, glowing at night (`assets/props/lantern_post.glb`)
- [ ] Fences, gates, signposts, banners, benches
- [ ] Hay bales, carts, wheelbarrow, sacks, firewood stack
- [ ] Festival stuff: [x] bunting, [x] bonfire (`tools/bonfire.py`), maypole

## 10. Effects (P3)

- [ ] Wood chips and stone dust when gathering
- [ ] Chimney smoke, hearth fire
- [ ] Coin pop when paid
- [ ] Hearts or music notes in the tavern

- [x] Workshop (storybook smithy, `workshop()` in tools/lowpoly.py)
