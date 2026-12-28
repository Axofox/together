# Together

Cosy storybook life sim (white cottages + cartoon steampunk) for 1 to 10 friends, in the browser. One shared island: work, earn, dress up, hang out at the tavern, build a castle together.

## Start here
- Roadmap: `roadmap.md` (Now, 3 at most; Waiting on Tina; Next; Later). When an item lands, move it to `done.md`. Tina's ideas: `ideas.md`.
- Building style (locked by Tina, 2026-12-21): `style/SHOPS_STYLE.md`, models and textures. Every new building follows it and uses the kit in `tools/shops.py`.
- Rules: `rules.md` (what is in the game now with all numbers, what comes next, the bigger plan; keep the Decided and Proposal marking). Change a number in `RULES`, the database and `rules.md` together.
- Art direction and style lock: `style/STYLE.md` (read before making any asset: identity, references, palette, light, camera, UI)
- Art v5 (2026-12-20): building list and reusable kit in `style/KIT_V5.md`; quality and workflow in `style/QUALITY.md`, `style/WORKFLOW.md`. Villagers are kept. Old style material is in `archive/style-v4/`.
- Props to build: `props.md` (ticks on buildings and props refer to the removed old versions)
- Web preview: `site/` (Three.js, vendored, no build step). `site/main.js` builds the 3D island from `site/island_layout.json`. Netlify publishes `site/`.

## Notes for each feature: read the matching one before changing it
- `docs/notes/buildings.md`: shops, homes, tavern, tailor, greenhouse, robot store, fences, street pieces, name boards, exports
- `docs/notes/places.md`: bonfire, quarry, castle, farmers market
- `docs/notes/garden-farm.md`: gardens, thieves, Clover the forester, hens, fields, cow, pig and goat farms
- `docs/notes/villagers.md`: villager models, hats, paint, shoes, footprints, manners, renaming, unique names
- `docs/notes/play.md`: stamina, cravings, drinks, fishing, daily orders, finds, shells, prices, planting, ice skating
- `docs/notes/island.md`: Studio, terrain, layout, dirt roads, bridge, landing, rocks, water, trees, flowers, walking
- `docs/notes/seasons-light.md`: sky, lamps, snow, spring, autumn
- `docs/notes/network.md`: Supabase, live messages, away, downloads, update news, loading order
- `docs/notes/screen.md`: places menu, camera, loading screen, menus, HUD

Not sure which one? `grep -rn "<word>" docs/notes`. A new feature gets its note there, never here: this file is loaded in every session, so keep it short.

## Rules that touch everything
- Numbers live in three places: `RULES` in `site/net.js`, the database and `rules.md`. Change them together, in both the online and the offline world.
- Database: every change is a file in `supabase/migrations/`, never straight on the live one. The game must still work on a database without the newest migration.
- Live messages are limited: send what you are about to do once, never a stream of steps, and nothing while alone (`docs/notes/network.md`).
- A database function that screens call after a table changed must not write that table when nothing changed.
- The cloud workspace can't reach supabase.co: test rules with SQL through the Supabase tools, the game in solo mode.
- Buildings use the shop kit. After a model change run `--macro` together with `--export`; floating parts and visible flush faces must be 0.
- `tools/shop_textures.py` and `tools/shop_signs.py` without `--only` write every shared map again.
- A new building at the landing needs a plot in `site/plots.js` and a row in `_shop_plots` (new migration).
- Sizes that exist in a model and in a site file: change both.
- What moves or glows gets `material.defines.NO_SNOW = ''`, also after `clone()`.
- Menus come from `site/menu.js` and `site/menu.css`, never own button styles.
- The castle is a secret: no text a player can read before the last stage may say castle, gate or whose it is.

## Tests and leftovers
- Play test modes: `?demo=forest` (stand in a dense clump, checks the see-through), `?demo=play` (chop, deliver, drink, build, logs `PLAY ...`), `?demo=friends` (three simulated players).
- Build checks: the old `build_check.py` and `eave_check.py` were removed with the old models; the kit gate replaces them. Rules in STYLE.md, Built like in real life.
- Tests: `tests/` (Playwright smoke tests over the demo modes, see `tests/README.md`). GitHub runs them on every pull request (`.github/workflows/checks.yml`). Run `cd tests && npm run test:chrome` before pushing a change to `site/`. They hold the picture still (`window.__still`, set only by the tests) and draw once at the end: without a GPU drawing takes most of the time. Keep tests few: only the core loop and fragile spots. When something breaks and gets fixed, add a test for it.
- Skills for this game live in `.claude/skills/` (`together-buildings` with texturing and light, `together-roads`, `together-characters`) and are changed here by pull request. General Blender and 3D rules are in the skill `blender-3d` in Tina's account; where they disagree, this repo wins.
- Scripts list: `scenes/README.md`. `archive/`: old things, reference only. Move things there instead of deleting.

Working rules:
- References set the style only. Never copy the reference art: every asset and layout is an original, seeded, randomised design in that style.
- The island is big. Small dioramas are only for style tests.
- Tina works from her phone. Show renders, keep replies short, no em dashes.
- Look at every render before calling an asset done.
- Work on `claude/` branches, one task per branch, and open a pull request. Merge only when Tina says so and the checks are green.
