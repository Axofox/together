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
- [x] Style lock v3: whimsical crooked cottages (swooping roofs, arches, stone bases, leaning chimneys with smoke) and tall trees (8 to 12 m)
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

### Friends and the first loop
- [x] Supabase project `together` (Frankfurt): players, storehouse, cut trees, buildings, game rules as database functions
- [x] Join with a name and a villager look; a secret key in your browser protects your coins
- [x] See friends walk around live, names over heads, their chopping and drinking
- [x] Your position, coins and what you carry are saved; you come back where you left off
- [x] Chop a tree (stump, regrows in 20 min), carry the log, deliver to the storehouse for coins
- [x] Buy a drink at the tavern bar
- [x] Build a hut anywhere: placement preview, rules for good spots, levelled site, trees cleared, goes up in 20 s, everyone sees it
- [x] Solo mode when the server can't be reached (the artifact preview): same rules, saved in the browser

### Camera
- [x] Follow camera: closer, lower, smooth, swings behind while walking
- [x] Phone gestures: one finger turns, pinch zooms; + and - buttons
- [x] See-through: trees and walls fade so your villager is never hidden
- [x] Typing your name works (walking keys ignored while typing)
- [x] Buttons moved above the Netlify badge

### Your villager
- [x] Change your name and villager (tap your name at the top)
- [x] Actions: wave, cheer, dance, sit, bow
- [x] Speech bubbles: quick messages or your own text, friends see them
- [x] How to play page with the rules and live numbers

### Setup
- [x] GitHub repo `Axofox/together-`, work on `claude/` branches
- [x] Main has everything up to the tavern, hut and ground fix (merged)
- [x] Island preview artifact in Claude, kept up to date
- [x] Netlify project `together-island` created

## Waiting on Tina
- [ ] Draw the real roads and mountains (placeholders now)
- [ ] Go through the Proposals in `rules.md`

## Physics
- [x] Shadows start at the feet, soft contact shadow under every villager
- [x] Hills you feel: slower uphill, faster downhill, lean into the slope, smooth steps
- [x] Walk on the bridge deck and the fishing platform
- [x] Villagers push apart instead of overlapping

## Friends and flowers
- [x] Arrow keys like Second Life: forward, back, turn; camera locks behind you, lower over-the-shoulder view
- [x] No more walking through streams or over the bridge railings (water checked along its whole length)
- [x] Pick flowers, carry a bouquet, tap a friend to give it (or wave hello)
- [ ] Help a friend build, decorate your hut, friendship meter, village goal (ideas in rules.md)

## First steps and friends
- [x] First-steps checklist with a gold marker, edge arrow and Show me
- [x] Friends list (who, how far, Go to), edge arrows for friends out of view, Invite a friend
- [x] Fix: friends who were already on the island were never shown (and friends standing still stayed invisible)
- [x] Fix: building walls didn't block (their data was read from the wrong node)
- [x] Places with waystones: walk or teleport; the hidden cave unlocks when found
- [x] Fishing on the platform: cast, bite, catch animation
- [x] Live chimney smoke: light, translucent, drifting
- [x] Step marker floats above the tree crown (not inside it)
- [x] Workshop with tools (axe, hammer), hammer needed to build
- [x] Remove your own hut (15 coins back)
- [x] Chat box with recent messages
- [x] Village square: buildings around a levelled square with a well and benches
- [x] Storybook pass 1: workshop rebuilt in the tavern's style, dreamy trees (bent trunks, cloud crowns, blossom trees, drooping pines), soft path ends
- [x] Fixes: pine tiers were inside out; gable walls poked through curved roofs
- [x] New trees (oak, round, birch, cypress, fir, blossom) and a faceted turquoise river with sandy banks, stones and lily pads
- [x] Willow Lane: extended land with 8 building plots, street and name sign; huts only on plots
- [x] Bag (inventory), quick zoom Near/Mid/Far, Look at and teleport to friends, 👀 shows who is being watched
- [x] Camera: low default view, views (Behind, Shoulder, Front, Eyes), look at anything (hold or Alt+click), Esc back
- [ ] Storybook pass 2: beach area with beach buildings, fixed building plots, more hidden places to discover
- [ ] Next UX ideas: labels on tappable things, sound
- [ ] Waiting on Tina: keep your villager across devices and browser resets (email login code or a personal island key)

## Foundation (current focus, before new features)
- [x] Smoke tests (walking, inside, play loop, friends) and a GitHub check on every pull request, with the build check
- [ ] One task per pull request, branches deleted after merge (GitHub setting: Automatically delete head branches)
- [ ] Database changes in git (`supabase/migrations/`)
- [ ] Split `site/main.js` into modules (camera, walking, world, network, UI)
- [ ] Roadmap tidy: Now (3 max), Next, Later; ideas in their own file

## Art direction: sculpted storybook kit
- [ ] Kit test in grey clay: 3 beams, 3 stones, 3 shingles, a recessed window, a board door, a curved roof section (style/WORKFLOW.md step 1)
- [ ] Tina approves the parts
- [ ] Rebuild the tavern from the kit, then the hut, workshop and storehouse
- [ ] Painted textures with a bit of dirt

## Next
1. [ ] **Jobs:** first three jobs with shift timers (woodcutter, tavern server, builder)
2. [ ] **Your own hut:** go inside, sleep, decorate; a list of who owns which hut
4. [ ] More art: house levels 2 to 5, clothes, interior kit, more trees to chop (pines vs leafy)

## Ideas from Tina (not started, 2026-12-18)
Homes
- [ ] Upgrade houses (hut -> cottage -> house); roofs start as hay/thatch and upgrade to other materials (shingle, tile, slate)
- [ ] Building a hut is real work: the player hammers away and sees it go up in stages (frame, walls, roof), no balloon growing
- [ ] A name sign above each hut with the owner's name, customizable
Work and businesses
- [ ] Players can open a farm, a brewery, a garden or a shop
- [ ] A quarry (break stone, stone for upgrades)
- [ ] Marketplace: order from friends, buy goods for farms and houses, and clothing to change your look
Nature
- [ ] If trees get scarce, seeds appear around the island; pick them up and plant trees to bring nature back
- [ ] Weather: rain, snow, wind
- [ ] Seasons, and with each change of season a giant passes by: so big you only see its legs, the rest hidden in the clouds. Each step shakes the ground (camera shake, rumble), and it walks off into the sea
  - A distant rumble a few seconds before it appears, so people look up
  - Footprints that stay on the beach until the next season
  - Everyone online sees it at the same moment, so friends can watch it together
Look and feel
- [x] Build everything the way it is built in real life: no parts overlapping or floating, joints that make sense; improve the Blender skills and options for that
- [x] Textures: a bit of dirt and material variation so it feels more real, still storybook
- [x] Better benches (they look odd now)
- [ ] Better avatars
- [x] More lanterns around the island
