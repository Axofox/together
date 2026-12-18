# Together: roadmap

Status check, 2026-12-18. Ticked = done and pushed. Props have their own list in `props.md`, rules in `rules.md`.

## Done

### Idea and rules
- [x] Game idea: cosy medieval life sim for 1 to 10 friends on one shared island, in the browser
- [x] Rules draft (`rules.md`): jobs by house level, gathering, shared castle, coins, lending, tavern, each rule marked Decided or Proposal
- [x] Rules added: originals only (references set style, never copied), big island, build anywhere, trees don't block building, players place roads, special spots

### Style
- [x] Style lock v1 (`style/STYLE.md`): faceted low poly world, blocky villagers, palette, budgets
- [x] Look v2: four light moods (golden default, day, dusk, night), gradient sky, depth of field, hand-made surface shader, glowing lanterns and windows
- [x] "Standing on the ground" rule: levelled building sites, real footings, nothing floats
- [x] Three skills: modeling, texturing, lighting (in `.claude/skills/` and saved to Tina's account)

### Tools
- [x] Blender toolkit (`tools/lowpoly.py`), runs headless in the cloud
- [x] Seeded island generator (`tools/island_layout.py`): organic coast, tree clumps, rocks, meadows, streams, islets
- [x] Tina's own roads and mountains file (`layout/tina_map.json`, placeholders for now)
- [x] Game asset export: models to glTF for the web (`scenes/export_game_assets.py`)
- [x] Test modes in the game: walking, beach, inside, ground check, low-angle views

### World
- [x] Island layout, 320 x 240 m, no symmetry
- [x] Hidden cave, lookout rock, bridge with fishing spot
- [x] 3D island in the browser (Three.js): faceted terrain, beach, sea, trees, roads, streams
- [x] Light button cycles the moods in the game

### Art
- [x] Villagers: blocky, 6 animatable parts, 4 looks, hats, beards, skin tones
- [x] Nature: pine, round tree, bush, rock, cliff, mushroom
- [x] Props: log pile, stone pile, notice board, bar counter, tavern table, lantern post, hearth, barrel, crate
- [x] Tavern: half-timbered, walk-in, furniture, glowing hearth, roof lifts off inside
- [x] Hut (house level 1): wattle and daub, thatched roof, stone footing

### Play
- [x] Tap to walk, with pathfinding around trees, rocks, walls and water (streams only at the bridge)
- [x] Camera follows your villager; Island button for the overview
- [x] Starter village: tavern and hut on levelled pads, lanterns, two villagers who potter about
- [x] Works on phone and desktop (WASD on desktop)

### Setup
- [x] GitHub repo `Axofox/together-`, work on `claude/` branches
- [x] Main has everything up to walking (merged)
- [x] Island preview artifact in Claude, kept up to date
- [x] Netlify project `together-island` created

## Waiting on Tina
- [ ] Say "merge claude/buildings into main" (tavern, hut, ground fix)
- [ ] Netlify: open together-island, Link repository, Axofox/together- (main). Then the game is live at a link
- [ ] Draw the real roads and mountains (placeholders now)
- [ ] Go through the Proposals in `rules.md`

## Next
1. [ ] **Friends join:** Supabase project, simple login, see each other walk around live, names over heads
2. [ ] **First loop:** chop a tree, carry wood to the storehouse, get coins, buy a drink at the tavern
3. [ ] **Build anywhere:** pick a spot, place a hut, it gets built (uses the levelled-pad system)
4. [ ] **Jobs:** first three jobs with shift timers
5. [ ] More art: storehouse, house levels 2 to 5, clothes, interior kit
