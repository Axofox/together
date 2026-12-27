# Smoke tests

Open the game in a real browser, run the test modes (`?demo=...`) and check what they log. Supabase is blocked, so the game runs in solo mode and nothing is written to the real database.

| Test | Checks |
|---|---|
| walking, HUD and chat | one load of the plain game: the villager walks more than 5 m; nothing covers anything else in any menu style; a message fades by itself, the history stays one tap away, a new version of the game is announced once, a phone keyboard moves nothing |
| inside | the villager walks through the door to a spot inside the tavern |
| beach | walking toward the sea stops on the sand at the waterline, never in the water |
| flowers | patches grow on the grass, a tap near a bloom finds it, three can be picked, none float or stand inside a shop |
| friends | a tap on a friend, close beside them, among flowers, or while they walk away: you walk up and hand over the bouquet; three simulated friends show up at once; one tap to walk is a message or two, and on a friend's screen you still walk where you really are and stop where you stop; a newcomer hears you at once |
| bridge | crossing the bridge keeps you up on the deck |
| long walk | a path to the hidden cave exists |
| ground | buildings, props, trees and rocks touch the ground, nothing floats |
| loading | the loading picture and video show before the game code arrives, covers the buttons, and leaves when the game asks who you are; you can play before the farms, quarry, building site and fishing hut have loaded, and they stand afterwards |
| slow connection | the published island takes seven seconds to arrive: it is waited for, the old one is not drawn instead |
| names | the form refuses a name that is in use, and asks again when someone else took it a moment earlier |
| paths | from the square to every counter over the stone paths: you arrive, the border opens in front of the counter, feet stand on the stones, no home fits on them; a path tile placed in the Studio is walkable; the street lights stand beside the paths, pigeons fly off when you come close and land on the stones again, no bush on a path or taller than a villager |
| shops | a log is sold at the wood workshop, axe and hammer are bought at the tool shop, both buildings block walking |
| tavern | on a Studio island: walk to the bar, buy a drink in its sheet; the kettle speeds up, house, kettle and table block, the plot is level |
| stamina | chopping costs stamina, tired you walk slowly and can't chop, sitting, a drink and sleep at home help, walking wakes you, a sleeping friend is not on the lawn |
| homes | on levelled Studio ground: build a home, upgrade it to level 5, take it down; coins, wood, walls and a free doorstep at every level; all 15 designs of levels 3 to 5 have their files and a free way to the door |
| cravings | the first wish comes after 4 minutes, the wrong dish doesn't help, the right one makes you happy and chop for less, a missed one costs nothing, company must be close, treating a friend, the innkeeper when everybody left |
| garden | walk to the greenhouse, buy a plot and seeds, make a garden, reach every bed, sow, pick by hand, sell at the tavern, the robot asks for a level 2 home, fills its crate and sows while there are seeds, remove |
| garden thieves | the signs show the owners' names and block walking, you pick a ripe bed next door but the last ones stay with the owner, the owner's list says who took what and shows once, a new name reaches the signs |
| planting | cut down to the last 10 trees (protected), seeds go on sale, plant a pine where a birch stood, it grows step by step, only the planter cuts it first |
| forester | Clover stands beside the store, its propellers still, 400 coins go into the jar in parts, it flies to a tree and to the stump, sinks down, plants and waters, the same kind grows, everyone may cut it, after a night all stumps are planted |
| robot store | walk to the counter, no Lug without a level 3 home, buy Glim, Lug and Gust, a quarter faster with Gust but not when tired, deliver two oak logs for 16 coins; the robots stay close and out of walls, a friend's robot shows up and leaves with them |
| daily orders | read the board, the tavern keeps what the orders need, hand in all three for 100 coins, only the right log counts, once a day, new ones tomorrow |
| animal farms | the cow, pig and goat farm stand far from the shops on level ground without trees, you can walk to each, no home may be built there, the animals walk about and stay in their paddocks; buy the cow farm (level 2 home first), a second farm is refused, the hens too and the other way round, collect the milk, sell it, give the farm up |
| farm | walk there from the end of the stone path, the house blocks, no farm without a level 2 home, become a farmer, all 18 beds of both fields can be reached, sow and pick, one round collects your 6 eggs, sell them, an omelette fills your stamina, nobody takes another farmer's eggs, the right farmer gets the share |
| manners | every villager plays their scene with their own tool; walking off, an emote, a log or other clothes put it away; some take quicker steps |
| hats | from above, no head and no hair comes up through a brim: all villagers with the sun hat and the top hat, Wren with their own hat |
| hats and paint | walk to the tailor, its machine sews and it blocks walking; trying on is free and goes back, a bought hat stays on, take it off; the house shows a colour before you pay, paint stays when it grows, the first colour is free; a friend's hat shows up; the same for shoes, which wait while you wear skates |
| special finds | 40 places are free, reachable and the same every time, one turns up with a notice, pick it up, nobody gets it twice, what nobody takes is gone, sell at the tool shop, show at home, take back, the home taken down |
| sea shells | forty tides with ten free places by the water each, the word about the tide, gulls, fine models close by, pick all up, the collection page, the next tide, pick a collection, swap, sell |
| fishing hut | walk over the bridge, feet on the planks, ten seconds to a fish, a friend on the other spot, walking off ends it, a full bag stops you, the tavern buys the catch; buy the three nets, two fish or a shoal with one cast |
| trees | every planted tree is drawn with one of the five models, an oak needs an axe, chopping gives wood and leaves a stump, no teleport with a log, the stump stays |
| lantern tree | the giant tree stands free, its lanterns light up at night and hang high enough, the trunk blocks and the path leads around it, no home fits under it |
| light | the light button goes through all moods, one island day passes without a jump, fireflies at dusk and mist in the morning at the lake, the sky compiles |
| snow | it lies and falls in winter, you leave footprints, each pair of shoes its own, on sand and dirt roads without snow too, nothing of it is left in summer, it melts slowly, the Season button goes through spring, summer, autumn, winter and the calendar, the shaders compile |
| spring | petals fall and lie under the apple trees and go when a tree is cut, tulips, daffodils and crocuses come up where nothing stands and can be picked, nothing of it is left in summer, it comes slowly, the calendar |
| autumn | oaks, birches and apple trees turn, pines stay green, leaves fall and lie in the grass near you and go when a tree is cut, nothing of it is left in summer, it comes slowly, the calendar |
| skating | in winter the lake carries you, the hut's water and the river stay open, in boots you slither, the tailor sells five pairs, each once, you wear the one you choose and friends see it, you walk from the shore onto the ice, skate faster than you walk and glide on, three tricks, the cheapest pair is slow and falls over, the dearest is fastest and jumps highest, never into open water, special finds lie in the same places; in summer you stand on the shore and a skating friend swims |
| street | street lights brighten at night and swing, fences, bench and crate block, the way leads through the gate |
| bridge and steps | you teleport to the bridge, its planks end flush with the banks, you walk over it, the ropes block, you get from the landing to the quarry and climb the middle of its stone steps, all equally high with no ground showing through, no road is blocked, and the heaped rocks end up in groups on the shore |
| quarry | the wagon goes one smooth round and tips, the ground is level, rock and rails block, all three places at the heap can be reached, four stones in a row after one tap, walking or tired arms end it, a friend keeps their place, level 4 of a home takes 40 stone |
| castle | every stage draws 10 to 35 tasks that add up, its building spots can be reached, no home fits there; nothing gives the secret away before the end; tool, giving, coins, stones from the quarry, two rounds of building, a task that runs out keeps what was brought; the dragon arrives when stage 3 is finished, lies down, blocks and melts the snow, and at the end flies home and thanks everyone; the warm scale beside a shell |
| farmers market | walk to all four stalls and buy one of each, kiss a friend in the booth, take a group photo, one round on the Ferris wheel |
| away | after half an hour (an hour at the bonfire) the game asks "Still here?", a tap starts the time again and does not stop a dance, no answer and you leave the island; one tap brings you back with your flowers |
| mirror | the Studio draws the same objects and trees on the same ground as the game, with the shops, paths, lantern tree and a friend's home |
| studio island | a published Studio island (`fixtures-live-island.json`) is drawn: its trees and objects, its raised land is the ground, the tavern stands in the warehouse's place and blocks; its trees keep the numbers Publish gave them |

Paused since 2026-12-20 (village meshes off, island from Blender): inside, bridge, long walk, ground.

The last five cover things that broke before (see the Fix lines in `roadmap.md`).

Every test also fails on any page error or console error.

## Run
```
cd tests && npm ci && npx playwright install chromium && npm test
```
With an installed Chrome instead of Playwright's browser: `npm run test:chrome`.

Without a GPU, drawing the island takes far longer than playing it. So the tests hold the picture still: `openGame` sets `window.__still`, the draw loops of the game and the Studio skip drawing, and each test draws one picture at the end, so a broken shader still fails it. Only the tests set it: a `?demo=...` you open yourself draws as always. The loading test draws all the time, like a real visit. On failure, screenshots and traces are in `test-results/`.

## On GitHub
`.github/workflows/checks.yml` runs these tests on every pull request and push to main. Merge only when they are green.

## Adding a test
Add a `?demo=<name>` mode in `site/main.js` that logs one line starting with a fixed word, then add a test in `smoke.spec.js` that waits for that word with `openGame(page, '<name>', 'WORD')` and checks the line.
