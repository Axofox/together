# Together

Cosy storybook life sim (white cottages + cartoon steampunk) for 1 to 10 friends, in the browser. One shared island: work, earn, dress up, hang out at the tavern, build a castle together.

- Roadmap: `roadmap.md` (Now, 3 at most; Waiting on Tina; Next; Later). When an item lands, move it to `done.md`. Tina's ideas: `ideas.md`.
- Rules: `rules.md` (Decided vs Proposal, keep that marking)
- Art direction and style lock: `style/STYLE.md` (read before making any asset: identity, references, palette, light, camera, UI)
- Art v5 (2026-12-20): building list and reusable kit in `style/KIT_V5.md`; quality and workflow in `style/QUALITY.md`, `style/WORKFLOW.md`. Villagers are kept. Old style material is in `archive/style-v4/`.
- Props to build: `props.md` (ticks on buildings and props refer to the removed old versions)
- Villager toolkit: `tools/lowpoly.py` (`pip install --break-system-packages bpy`, runs headless). Its building and prop functions are the old approach: don't build on them.
- Island (2026-12-20): comes from Tina's Blender (collection `Island_v1`, object `Island_terrain`; trees from `FreshGrass_Trees`, the `_grown` ones). Run `tools/blender_export_island.py` in Blender, copy `island.json` and `trees.json` into `site/assets/island/`, then `python3 tools/island_from_blender.py` writes `site/island_layout.json` (coast at sea level, start spot, scattered trees). The game draws the Blender mesh as the terrain (`buildMeshTerrain`, heights from `meshHeight`). The village meshes are switched off (`VILLAGE = false` in `site/main.js`, code kept); the tests that need them are skipped. The old generator and layouts are in `archive/island-v4/`.
- Island Studio (2026-12-21): `studio.html` (sign-in), `editor.js`, shared world `world.js` (terrain `land.js`, models `inventory.js`, `materials.js`). Drafts save to Supabase `island_edits`; Publish makes them live. Once published, the game draws the Studio island instead of the Blender one (`STUDIO` in `site/main.js`; `?classic` for the old one). See `site/STUDIO.md`.
- Web preview: `site/` (Three.js, vendored, no build step). `site/main.js` builds the 3D island from `site/island_layout.json`. Netlify publishes `site/`.
- Game assets: `python3 scenes/export_game_assets.py` exports villagers and writes every model in `assets/` into `site/assets/` as glTF JSON (the artifact preview can't serve .glb). Missing buildings and props are drawn as clay placeholders from `site/assets/placeholders.json` (their walls, footprint, door and size); remove an entry there when its new model arrives.
- Walking: tap to walk with A* pathfinding over a 1 m grid (`buildNav`, `findPath` in `site/main.js`). Test mode: `?demo` walks 4 s on load, `?demo=sea` walks to the beach, `?demo=inside` walks into the tavern; all log `DEMO ...` to the console. `?demo=ground` logs a ground-contact report, `?demo=view-tavern` / `?demo=view-hut` show low-angle views.
- Ground: building sites are levelled pads (cut and fill, `makeSite`, `padAt`); everything else stands on the real terrain triangles (`groundAt`, `groundUnder`). See STYLE.md, Standing on the ground.
- Roads: road kit v5, `python3 tools/road_kit.py` writes `site/assets/roads/road_kit.json`; `site/roads.js` places tiles (layout `roadTiles` or `roadCells`), drapes them on the terrain, adds the road surface to `groundAt` and roadside boulders as obstacles. Rules: STYLE.md, Roads. Test: `?demo=roads`.
- Water: water kit v5, `python3 tools/water_kit.py` writes `site/assets/water/water_kit.json`; `site/water.js` places river and lake tiles (layout `lakeCorners`, `riverCells`, `waterTiles`), hides the terrain under them, levels lakes, adds the banks to `groundAt`, blocks deep water, and runs fish, pads and swaying reeds. Rules: STYLE.md, Water. Test: `?demo=water`.
- Trees: `tools/island_from_blender.py` plants about 200: a forest on the side away from the start spot (thick and thin patches, species in stands), rare trees near the start.
- Buildings: a building model is an empty with `shell` and `roof`; the empty's custom properties (walls, footprint, door) reach the game as glTF extras (placeholders carry the same data). The game turns walls into obstacles, adds an invisible floor to walk on, and hides the roof while you're inside (`placeBuilding` in `site/main.js`).
- Home levels: 3 (hut, cottage, manor). Prices and times: `HOMES` in `site/net.js` (same numbers in the database). Models and footprints: `HOME_MODEL` in `site/main.js` (`hut`, `home_2`, `home_3`; clay placeholders until the art lands). Test: `?demo=upgrade`.
- Network: `site/net.js`. Online = Supabase project `together` (id gchsnjqwenqoqnsjkjtz, Frankfurt), database functions `join_island`, `save_position`, `chop_tree`, `deliver`, `buy_drink`, `build`, `buy_tool`, `my_tools`, `remove_building`, `upgrade_building` (each checks the player's secret). Realtime channel `island` for positions, actions and presence. Offline = same rules in the browser (the artifact preview can't reach Supabase). The cloud workspace can't reach supabase.co either: test game rules with SQL through the Supabase tools, and the game in solo mode.
- Database changes: every change is a file in `supabase/migrations/` (see `supabase/README.md`). Never change the live database without one.
- Camera: follow mode (locked on your villager, swings behind while walking, no pan) and free mode (Island button). Trees, buildings and props use the `SEE` material: they fade near the camera and in a circle around your villager (`seeThroughUpdate`). People stay solid.
- Villager: tap your name (`#meBtn`) to rename or change look (`WORLD.rename`); Actions sheet for emotes (`EMOTE_TIME`) and speech bubbles (`say`), sent to friends as `act` broadcasts; How to play (`showHelp`) builds the rules from `RULES`.
- Play test modes: `?demo=forest` (stand in a dense clump, checks the see-through), `?demo=play` (chop, deliver, drink, build, logs `PLAY ...`), `?demo=friends` (three simulated players).
- Build checks: the old `build_check.py` and `eave_check.py` were removed with the old models; the kit gate replaces them. Rules in STYLE.md, Built like in real life.
- Tests: `tests/` (Playwright smoke tests over the demo modes, see `tests/README.md`). GitHub runs them on every pull request (`.github/workflows/checks.yml`). Run `cd tests && npm run test:chrome` before pushing a change to `site/`. Keep tests few: only the core loop and fragile spots. When something breaks and gets fixed, add a test for it.
- Skills: the old repo skills (modeling, texturing, lighting) were removed with the old approach.
- Scripts list: `scenes/README.md`. `archive/`: old things, reference only. Move things there instead of deleting.

Working rules:
- References set the style only. Never copy the reference art: every asset and layout is an original, seeded, randomised design in that style.
- The island is big. Small dioramas are only for style tests.
- Tina works from her phone. Show renders, keep replies short, no em dashes.
- Look at every render before calling an asset done.
- Work on `claude/` branches, one task per branch, and open a pull request. Merge only when Tina says so and the checks are green.
