# Together: done

Everything that has landed, in the order it was built. The plan is in `roadmap.md`.

## Idea and rules
- [x] Game idea: cosy medieval life sim for 1 to 10 friends on one shared island, in the browser
- [x] Rules draft (`rules.md`): jobs by house level, gathering, shared castle, coins, lending, tavern, each rule marked Decided or Proposal
- [x] Rules added: originals only (references set style, never copied), big island, build anywhere, trees don't block building, players place roads, special spots

## Style
- [x] Style lock v1 (`style/STYLE.md`): faceted low poly world, blocky villagers, palette, budgets
- [x] Look v2: four light moods (golden default, day, dusk, night), gradient sky, depth of field, hand-made surface shader, glowing lanterns and windows
- [x] Style lock v3: whimsical crooked cottages (swooping roofs, arches, stone bases, leaning chimneys with smoke) and tall trees (8 to 12 m)
- [x] "Standing on the ground" rule: levelled building sites, real footings, nothing floats
- [x] Three skills: modeling, texturing, lighting (in `.claude/skills/` and saved to Tina's account)

## Tools
- [x] Water kit v5 (`tools/water_kit.py`, `site/water.js`): river and lake tiles with banks, animated water, fish, lily pads, swaying reeds, physics (2026-12-20)
- [x] Homes of level 3, 4 and 5 come in five designs each, picked at random on every upgrade; the twelve new ones are bigger and built round one big machine each (`tools/home_designs.py`, `designOf` in `site/homes.js`, 2026-12-23)
- [x] Special finds: six things that turn up on the island and go again, to sell or to show on a stand in front of your home (`tools/treasures.py`, `site/finds.js`, `RULES.finds`, 2026-12-23)
- [x] Six hats that fit all 16 villagers, and paint for doors, shutters and roofs (`tools/hats.py`, `RULES.hats`, `RULES.paint`, 2026-12-23)
- [x] All 16 villagers rebuilt to match their pictures, with the thing each one carries in the gallery and when choosing a character (`tools/villagers.py`, `tools/villager_kit.py`, 2026-12-24)
- [x] All 16 villagers modelled again, much closer to their pictures: hair, hats, clothes and tools shaped from single cubes and laid over the picture (`tools/villager_box.py`, 2026-12-26)
- [x] The tailor's six hats modelled again in the same way: knitted ribs, woven straw, acorn scales, gills, rivets, gears that turn (`tools/hat_shop.py`, 2026-12-26)
- [x] Six pairs of shoes at the tailor, for all 16 villagers: clogs, bunnies, duck feet, frogs, wings, steam boots (`tools/shoe_shop.py`, `RULES.shoes`, 2026-12-26)
- [x] Every pair of shoes leaves its own footprints in snow, on sand and on dirt roads (`site/footprints.js`, 2026-12-26)
- [x] Every villager walks in their own way and plays a small scene of their trade when they stand still, with the tool from their picture (`site/manners.js`, 2026-12-26)
- [x] The farm can be claimed: hens in the yard, eggs to collect, fresh omelettes at the tavern (`tools/chicken.py`, `RULES.farm`, 2026-12-22)
- [x] Buy the farm: two farmers at most, a level 2 home first, a field with nine more beds each (`site/farm.js`, `RULES.farm`, 2026-12-22)
- [x] Farmer's house Cluck & Cog: a mechanical hen in a straw hat, with her own egg machine (`tools/farm.py`, `site/farm.js`, 2026-12-22)
- [x] Fishing hut Gill & Gear: a mechanical fish on a deck in the lake, bridge, two fishing spots, ten seconds per catch, water that moves around the piles (`tools/fishhut.py`, `site/fishhut.js`, `site/fishing.js`, 2026-12-22)
- [x] Fishing nets, three levels: net (two fish), shoal net (5 to 15 small fish), golden net (more rare fish), sold at the hut (`site/fishing.js`, 2026-12-22)
- [x] New water look: sea, lake and river share one painted look, shore foam, glitter, lily pads and a jumping fish on the lake (`site/waterlook.js`, `site/waterlife.js`, 2026-12-22)
- [x] Water in the Blender island: lake, river and sea filled into the dug beds, reeds, pads, rocks, fish, colliders (2026-12-20)
- [x] Trees re-planted on the Blender island (`tools/island_from_blender.py`): forest on one side, rare trees on the other, 205 instead of 307 (2026-12-20)
- [x] Blender toolkit (`tools/lowpoly.py`), runs headless in the cloud
- [x] Seeded island generator (`tools/island_layout.py`): organic coast, tree clumps, rocks, meadows, streams, islets
- [x] Tina's own roads and mountains file (`layout/tina_map.json`, placeholders for now)
- [x] Game asset export: models to glTF for the web (`scenes/export_game_assets.py`)
- [x] Test modes in the game: walking, beach, inside, ground check, low-angle views

## World
- [x] Island layout, 320 x 240 m, no symmetry
- [x] Hidden cave, lookout rock, bridge with fishing spot
- [x] 3D island in the browser (Three.js): faceted terrain, beach, sea, trees, roads, streams
- [x] Light button cycles the moods in the game

## Art
- [x] Villagers: blocky, 6 animatable parts, 4 looks, hats, beards, skin tones
- [x] Nature: pine, round tree, bush, rock, cliff, mushroom
- [x] Props: log pile, stone pile, notice board, bar counter, tavern table, lantern post, hearth, barrel, crate
- [x] Tavern: half-timbered, walk-in, furniture, glowing hearth, roof lifts off inside
- [x] Hut (house level 1): wattle and daub, thatched roof, stone footing

## Play
- [x] Tap to walk, with pathfinding around trees, rocks, walls and water (streams only at the bridge)
- [x] Camera follows your villager; Island button for the overview
- [x] Starter village: tavern and hut on levelled pads, lanterns, two villagers who potter about
- [x] Works on phone and desktop (WASD on desktop)

## Friends and the first loop
- [x] Supabase project `together` (Frankfurt): players, storehouse, cut trees, buildings, game rules as database functions
- [x] Join with a name and a villager look; a secret key in your browser protects your coins
- [x] See friends walk around live, names over heads, their chopping and drinking
- [x] Your position, coins and what you carry are saved; you come back where you left off
- [x] Chop a tree (stump, regrows in 20 min), carry the log, deliver to the storehouse for coins
- [x] Buy a drink at the tavern bar
- [x] Build a hut anywhere: placement preview, rules for good spots, levelled site, trees cleared, goes up in 20 s, everyone sees it
- [x] Solo mode when the server can't be reached (the artifact preview): same rules, saved in the browser

## Camera
- [x] Follow camera: closer, lower, smooth, swings behind while walking
- [x] Phone gestures: one finger turns, pinch zooms; + and - buttons
- [x] See-through: trees and walls fade so your villager is never hidden
- [x] Typing your name works (walking keys ignored while typing)
- [x] Buttons moved above the Netlify badge

## Your villager
- [x] Change your name and villager (tap your name at the top)
- [x] Actions: wave, cheer, dance, sit, bow
- [x] Speech bubbles: quick messages or your own text, friends see them
- [x] How to play page with the rules and live numbers

## Setup
- [x] GitHub repo `Axofox/together-`, work on `claude/` branches
- [x] Main has everything up to the tavern, hut and ground fix (merged)
- [x] Island preview artifact in Claude, kept up to date
- [x] Netlify project `together-island` created

## Physics
- [x] Shadows start at the feet, soft contact shadow under every villager
- [x] Hills you feel: slower uphill, faster downhill, lean into the slope, smooth steps
- [x] Walk on the bridge deck and the fishing platform
- [x] Villagers push apart instead of overlapping

## Friends and flowers
- [x] Arrow keys like Second Life: forward, back, turn; camera locks behind you, lower over-the-shoulder view
- [x] No more walking through streams or over the bridge railings (water checked along its whole length)
- [x] Pick flowers, carry a bouquet, tap a friend to give it (or wave hello)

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

## From Tina's ideas (look and feel)
- [x] Build everything the way it is built in real life: no parts overlapping or floating, joints that make sense; improve the Blender skills and options for that
- [x] Textures: a bit of dirt and material variation so it feels more real, still storybook
- [x] Better benches (they look odd now)
- [x] More lanterns around the island

## Foundation (2026-12-19)
- [x] Smoke tests (walking, inside, play loop, friends) and a GitHub check on every pull request, with the build check
- [x] Database changes in git (`supabase/migrations/`, matches the live database)
- [x] Roadmap split: plan (`roadmap.md`), done (`done.md`), ideas (`ideas.md`)

## Island from Blender (2026-12-20)
- [x] Game shows only the villagers on Tina's Blender island (volcano, lake, river) with her kit trees scattered over the grass; village meshes switched off, code kept

## Shops (2026-12-21)
- [x] Wood workshop and tool shop from one Blender kit (`tools/shops.py`), painted maps sculpted and baked in Blender (`tools/shop_textures.py`), working saw and clockwork sign in the game; they replace Timber & Co. and Cinder & Cog
- [x] Shops, second version after Tina's review: more space, worn round edges, new stone, brick chimneys, shade, dirt, rust and chipped paint
- [x] Shops, third version: company names, goods in the window, plants, movement, smoke, night glow, new coins; Tina locked the building style (`style/SHOPS_STYLE.md`)
- [x] Five homes, poorest to richest: hut, cottage, timber house, stone house, manor. Build one, upgrade it on its plot with coins and village wood, friends see it grow
- [x] The building kit as a Blender asset library (`tools/kit_library.py`)
- [x] The tavern, Kettle & Keg, from the kit (`tools/tavern.py`): guest rooms, an open bar that sells cider, a terrace with lanterns, a brewing kettle that stirs itself; it replaces the warehouse at the landing
- [x] Rail fence and gate in the kit, in the Studio's inventory and on the island
- [x] Street pieces from the kit (`tools/street.py`): street lights that follow the evening, picket fence and gate, stone wall, benches and boxes, in the Studio's inventory under Street
- [x] Light mood: painted sky with slow clouds, sun, moon and stars, haze that melts the sea into the sky, richer colours close to the Blender renders, soft changes between moods (`site/sky.js`)
- [x] Living light: a slow day and night on the real clock, the same for all friends, cloud shadows, fireflies over the water at dusk, morning mist (`site/sky.js`, `site/air.js`)
- [x] Wild flowers in 46 natural patches: poppies, daisies, buttercups, cosmos, lupins, bluebells; a real bouquet in your hand (`tools/flowers.py`, `site/flowers.js`) (2026-12-22)
- [x] Trees, step 1 (2026-12-22): a new oak in the locked style replaces all old oaks (`tools/trees.py`, `site/trees.js`), with sway, falling leaves and its own stump
- [x] Trees, step 2 (2026-12-22): birch, pine, apple tree and a second oak replace all old trees, in several sizes
- [x] Trees, step 3 (2026-12-22): Island Studio shows the same new trees, seasons included
- [x] Robot store, Bolt & Buddy (2026-12-22): a house with a face, eyes that follow whoever stands in front, and a giant wind-up key; sells Pip, and two new robots that follow you, Glim and Lug (`tools/robotstore.py`, `site/buddies.js`)
- [x] Greenhouse shop, Sprout & Sprocket (2026-12-22): sells garden plots and seeds (`tools/greenhouse.py`)
- [x] Gardens (2026-12-22): six vegetables, a burger bush and three fruits to sow, pick and sell at the tavern, and Pip, a hovering robot that picks for you (`tools/garden.py`, `site/garden.js`)
- [x] Giant lantern tree (2026-12-22): the biggest tree on the island, 28 hanging lanterns and small lights in the crown, on the meadow south of the lake (`site/lanterntree.js`)
- [x] Fluid HUD (2026-12-22): nothing covers anything else in all six menu styles, panels open next to their button, soft movement, thumb reach on phones, and one button for the next thing to do (`site/hud.js`, `site/hud.css`)
- [x] Calmer chat on the phone (2026-12-22): sending no longer makes the keyboard and the island jump, the empty field stays empty while you type, your own messages are green with a tick once sent
- [x] Calmer HUD (2026-12-22): slimmer buttons, one row at the bottom instead of a stack, chat messages that fade, your next task beside the coins, and the chat history since your last login (`supabase/migrations/20261222140000_chat_history.sql`)
- [x] Roomier landing with stone paths (2026-12-22): a paved square, dark grey paths with a raised border and an opening for every building; the paving is a set in the Studio too (`tools/paving.py`, `site/paving.js`); street lights along it, grass at the border, wild bushes in loose groups and six pigeons, one of them a wind-up toy (`tools/pigeon.py`, `site/pigeons.js`)
- [x] Island Studio mirrors the game (2026-12-22): it draws the shops, stone paths, fishing hut, farm, lantern tree and the homes of friends, in the game's light and with its sea; what makes room in the game makes room there; tree tints, leaning trees and older lamps come through to the game (`site/scenery.js`, `site/plots.js`)
- [x] No more accidental text selection on the phone (2026-12-23): a long press selects nothing, except in text fields and in the open chat

## Balance (2026-12-22)
- [x] Fairness and prices: trees pay by kind, trees grow back faster with friends, new home prices, homes unlock robots, Pip sows your seeds
- [x] `rules.md` rewritten: the rules in the game now come first, with every number
- [x] Planting trees (2026-12-22): stumps stay, everyone sees how many trees are left, the last 10 are protected, seeds from the greenhouse, a tree grows in 50 seconds
- [x] Clover, the forester (2026-12-22, new look 2026-12-23: the garden robot's cousin with a watering can, seeds and a leaf on its head): a hovering robot that everyone buys together, it gathers seeds, plants the stumps and waters them, one a minute (`tools/forester.py`, `site/forester.js`)
- [x] Stamina (2026-12-22): chopping makes you tired, tired villagers walk slowly, drinks cost coins, sleep at home is free
- [x] Selling fish (2026-12-22): the tavern buys your catch, 1 to 12 coins a fish, and the bag holds 12 (`supabase/migrations/20261222210000_fish.sql`)
- [x] No two players share a name; one home per player is now a decided rule (`20261222220000_unique_names.sql`, 2026-12-22)
- [x] Garden thieves and name signs (2026-12-22): pick ripe crops in a friend's garden, the owner reads who it was; a teal sign with the owner's name in front of every home and garden (`site/namesign.js`)
- [x] Stumps and planted trees stay with their tree when other trees are deleted in the Studio (`20261223000000_tree_numbers.sql`, 2026-12-22)
- [x] Gust, a flying bellows from the robot store that makes you walk a quarter faster (`tools/robotstore.py`, `site/buddies.js`, 2026-12-22)
- [x] Thieves take only part of a crop, less of what sells for more (`20261223020000_partial_theft.sql`, 2026-12-22)
- [x] Daily orders (2026-12-23): a board on the arrival square asks for three things a day, the same for everyone, and pays 15, 30 and 55 coins. Numbers in `rules.md`, all proposals
- [x] Cravings (2026-12-23): now and then a villager fancies a dish or company, everyone sees the bubble, and whoever gets it is happy, with little hearts; free rest is twice as slow (`site/cravings.js`, `20261223050000_cravings.sql`)
- [x] The tailor, Bobbin & Brass (2026-12-23): a shop that is one big sewing table, a steam sewing machine on top sews its awning; sells the hats, which moved there from the tool shop (`tools/tailor.py`)
- [x] The quarry, Mole & Mallet (2026-12-23): a mechanical mole digs into the mountain behind the lake, a wagon brings the stone out on rails and tips it, everyone breaks stone there, and levels 4 and 5 of a home need it (`tools/quarry.py`, `site/quarry.js`, `20261223080000_quarry.sql`)
- [x] Slimmer menus that look like a printed menu card: name, dots and price, small buttons, the bag as a list, in the look of the menu style you picked (`site/menu.js`, `site/menu.css`, 2026-12-23)
- [x] Dirt roads to the places outside the village (2026-12-23): the painted road goes on to the goats, the quarry, the fishing hut, the cows and the pigs, and around the farmer's field (`site/dirtroads.js`)
- [x] Cow, pig and goat farms (2026-12-23): three buildings that are the animal, out in the countryside, with small wind-up animals that walk and graze; to visit only, the rules are still open (`site/livestock.js`, `tools/farms.py`)
- [x] Cow, pig and goat farm for sale (2026-12-23): one owner each, one farm for each player, the hen farm counts too; milk, truffles and wool to collect and sell at the tavern (`RULES.pastures`)
- [x] The island tidied up, layout A (2026-12-23): all farms on one lane south of the lake, a bridge over the river with a paddle wheel, stone steps from the road up to the quarry, new dirt roads on level ground, rocks in groups along the shore (`tools/crossing.py`, `site/bridge.js`, `site/steps.js`, `site/tidy.js`)
- [x] Winter (2026-12-23): snow lies on ground, roofs and trees from December to February, falls in showers, everyone leaves footprints; each player can choose the season for their own screen (`site/snow.js`)
- [x] Update news: when a new version is live, everyone playing gets one line in the chat with a Reload button (`site/updates.js`, 2026-12-23)
- [x] Ice skating (2026-12-23): the lake freezes in winter, you glide over it on one of five pairs of skates from the tailor (soup spoons to golden steam engines), they leave lines, and do a twirl, a jump or a swan; the royal steamers skate best, the soup spoons worst, their tricks end on your bottom; the fishing hut keeps its water open (`site/ice.js`)
- [x] Places menu in groups: Yours (home, garden, farm, field) on top, then Shops, Farms and Around the island; the farm is called Chicken farm (`placeGroups` in `site/main.js`, 2026-12-23)
- [x] Spring (2026-12-24): from March to May the apple trees blossom and drop petals, bushes turn golden, tulips, daffodils and crocuses come up and can be picked, everything is a fresher green; a choice on the Season button too (`site/spring.js`)
- [x] The castle, first part: a gate on the mountain that everybody builds together in five stages, and the dragon it is for (`tools/castle.py`, `site/castle.js`, `RULES.castle`, 2026-12-24)
- [x] Autumn (2026-12-26): from September to November birches turn yellow, oaks orange and red, apple trees golden, pines stay green; leaves drift down and lie in the grass; a choice on the Season button too (`site/autumn.js`)
- [x] Farmers market, Pumpkin & Piston (2026-12-26): four stalls with what the farms make, a kissing booth, a group photo booth, a pumpkin Ferris wheel, a gate with towers, steam knights, a cauldron, lights and pennants (`tools/market.py`, `site/marketplan.js`, `site/market.js`)
- [x] Letters, help and hearts (2026-12-26): a copper mailbox at every home, letters with a small present, watering a friend's garden, friendship hearts and a scarf two friends share (`site/friends.js`, `site/scarf.js`)
- [x] Beer, vodka, tequila and pălincă at the tavern and the market tables, each with its own glass in the hand and its own craving (`RULES.drinks`, `GLASSES` in `site/main.js`, 2026-12-26)
- [x] A short tipsy walk after vodka, tequila and pălincă (`Walker.stagger` in `site/main.js`, `RULES.tipsy`, 2026-12-26)
