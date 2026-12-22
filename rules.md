# Together: game rules (draft v1, 2026-12-18)

A cosy medieval life sim for 1 to 10 friends in the browser. No big agenda: you work, earn, dress up, hang out, and build a shared island together.

Marked **Decided** = Tina said it. Marked **Proposal** = an idea to confirm or drop.

## The world

- **Decided:** Everyone lives on **one shared island**.
- **Decided:** Medieval era.
- **Decided:** The island is **big**, a real world to explore, not a small diorama tile. The test render was only a style sample.
- **Working size (Claude's pick, change any time):** about **320 x 240 m** of land, plus a beach ring and sea around it.
  - Walking speed about 3 m/s: one end of the island to the other about 2 min.
- **Decided:** Day and night pass slowly by themselves, the same for all friends. **Working length (Claude's pick, change any time):** one island day is 48 real minutes, about 8 of them night.
- **Decided:** Nothing symmetric. The island is lopsided and organic: irregular coast, bays, scattered features.
- **Decided:** No fixed plots and no pre-placed village. Players **build wherever they like**.
- **Decided:** No forest zone. Trees grow in **scattered natural clumps** and **regrow** after cutting.
- **Decided:** **Tina defines the roads and mountains** herself (old map archived in `archive/island-v4/tina_map.json`; island restart 2026-12-20). The generator makes the coast, tree clumps, rocks, meadows, streams and islets around them. Current roads and mountains are placeholders.
- **Decided:** Players can **place roads** too, wherever they like. Tina's roads are only the starting ones.
- **Decided:** Trees **don't block building**. Players can build where trees stand, and the trees get cleared.
- **Decided:** Special spots for exploring and hanging out: a **hidden cave** on the mountain (screened by trees, facing away from roads), a **lookout rock** on the coast, and a **bridge with a fishing spot** on a stream. The generator places them.
- **Proposal:** The cave and lookout rock start quests (riddles, a hidden chest, a view that reveals something far away).
- **Proposal:** Cleared trees drop their wood into the builder's inventory, so clearing land pays a little.
  - Building snaps to a 1 m grid.
  - The whole island stays visible as one place (no loading screens). The game streams detail by distance.
- **Decided:** Players can **build**, and can **go inside** the buildings they built.
- **Proposal:** Only some buildings get interiors at first: your home, the tavern, and one workplace per job. The rest stay outside-only until later.

## The loop

Build → work → earn → spend → hang out → build more.

## Jobs

- **Decided:** There are **plenty** of jobs.
- **Decided:** The player **sets how long** they work. Longer shifts pay more.
- **Decided:** Jobs differ in pay, so there are **poor and rich** players.
- **Decided:** Which jobs you can take depends on **how far you upgraded your own house**.
- **Proposal:** A job is a timer at a workplace. You walk there, pick a shift length, your character plays the job animation (or you log off), and you get paid at the end.
- **Proposal:** Pay is coins per hour of shift. Shift lengths: 15 min, 1 h, 4 h, 8 h.

**Proposal: job ladder by house level**

| House level | Example jobs |
|---|---|
| 1 Hut | woodcutter, stone breaker, berry picker, farmhand, water carrier, pig herder, sweeper |
| 2 Cottage | fisher, miller's helper, baker's helper, tavern server, stable hand, rope maker |
| 3 Timber house | carpenter, mason, blacksmith, weaver, brewer, cook, guard |
| 4 Stone house | tailor, jeweller, scribe, merchant, master builder, tavern keeper |
| 5 Manor | banker, mayor, castle steward, guild master |

## Gathering and building

- **Decided:** Players can **cut trees and break rocks** to get materials for building.
- **Decided:** Resources work so that **a missing player doesn't block anything**. It just takes longer.
- **Proposal:** All gathered materials go into a **shared pool** that anyone can deliver to and build from. No role is required for progress.
- **Proposal:** Trees and rocks grow back over time. Players can plant trees.
- **Proposal:** Gathering is the free alternative to buying materials. Earn coins at a job, or collect wood and stone yourself.

## The castle (shared goal)

- **Decided:** The group builds **a castle (or something like it) together**.
- **Proposal:** The castle grows in stages instead of being one finish line, for example wall, gate, tower, great hall, keep. Each finished stage unlocks something for everyone, like new jobs, a market day or a festival.
- **Proposal:** The game shows who delivered what, as a friendly thank-you board rather than a ranking.

## Money

- **Decided:** Coins pay for **clothes, accessories, house stuff and building**.
- **Decided:** Players can **give and lend** money to each other.
- **Decided:** There's a **bar (tavern)** where you spend money on drinks.
- **Proposal:** Loans are written on a public notice board in the tavern: who owes whom and how much. The game doesn't force repayment. Friends sort it out.
- **Proposal:** If a player owns or works at the tavern, part of the drink money goes to them.

## Houses

- **Decided:** You upgrade your own house, and the upgrade level unlocks better jobs.
- **Decided (Tina, 2026-12-22):** 5 house levels, poorest to richest. You invest coins and materials to reach level 5.
- **Decided (Tina, 2026-12-22):** the price of each step, and that levels unlock the robots (`RULES.homes` in `site/net.js`, `home_costs` in the database). Alone, at 30 minutes a day, the Manor takes about 5 days. The names are a Proposal.

| Level | Home | Coins | Village wood | What you get |
|---|---|---|---|---|
| 1 | Hut | 30 | 10 | one room of old boards, patched roof |
| 2 | Cottage | 90 | 20 | stone corners, tiled roof, brick chimney; you can buy Pip |
| 3 | Timber house | 250 | 40 | a second floor, a water tank; you can buy Lug |
| 4 | Stone house | 700 | 80 | a stone wing with a steam engine, a porch |
| 5 | Manor | 1,600 | 140 | an observatory, a winter garden, a golden teapot |

- **Proposal:** one home per player, upgraded on the same plot. Taking it down gives back half of all the coins you really paid.

## Robots

- **Decided (Tina, 2026-12-22):** the island has a robot store. The eyes of the house follow whoever stands in front of it.
- **Proposal:** it is called Bolt & Buddy and sells three robots, one of each per player. They don't get used up and can't be sold back.

| Robot | Coins | What it does |
|---|---|---|
| Pip | 150 | works in your garden (see Gardens); you need a garden and a level 2 home (**Decided**) |
| Glim | 60 | a firefly that hovers beside you and lights your way in the evening |
| Lug | 300 | trots behind you and carries a second log: a delivery pays double and gives 2 village wood; you need a level 3 home (**Decided**) |

## Stamina, drinks and sleep (next, not in the game yet)

- **Decided (Tina, 2026-12-22):** villagers have stamina. Drinks give stamina and cost some money. With low stamina you go to sleep or walk slowly.
- **Decided (Tina, 2026-12-22):** later there is a fishing hut, where players fish.
- **Proposal:** 100 stamina. A log costs 3, an oak 4, a fishing cast 1; walking, chatting and gardening cost nothing. So a full rest lasts about 30 logs.
- **Proposal:** cider costs 2 coins and gives 20. A hot kettle drink costs 5 coins and gives 60. Drinks are quicker than sleep, sleep is free.
- **Proposal:** sleeping in your home fills you up: 60 seconds in the hut, 20 in the manor. Without a home you rest on a bench, 90 seconds. Being away from the game counts as sleep.
- **Proposal:** below 20 you walk slowly, at 0 you can't chop. Nothing is ever lost, and you can always walk home or to the tavern.

## Gardens

- **Decided (Tina, 2026-12-22):** players build gardens with 6 kinds of vegetables and 3 kinds of fruit, plus an extra burger plant. They pick themselves, or buy a tiny steampunk robot that hovers around the garden and does it for them.
- **Decided (Tina, 2026-12-22):** players buy seeds in a shop before they can plant, and buy the garden plot too. The shop is a greenhouse, Sprout & Sprocket (name: Proposal).
- **Proposal:** the greenhouse sells the plot for 20 coins, one per player. You place it with Build, the fence takes 5 village wood: six vegetable beds and three fruit beds. Sell the harvest at the tavern. Taking the garden down gives half the coins back.
- **Proposal:** one seed fills one bed; digging up a bed loses the seed. Vegetables are sown anew after picking, fruit is planted once and grows again. Pip, the robot, costs 150 coins at the robot store and picks what is ripe.
- **Decided (Tina, 2026-12-22):** Pip sows vegetables again from your own seeds; without a seed the bed stays empty. Its crate has room for 12 vegetables and 6 fruits, so fruit never pushes vegetables out.

| Crop | Seed | Ripe after | Sells for |
|---|---|---|---|
| Carrots | 1 | 3 min | 3 |
| Gear beets | 2 | 6 min | 5 |
| Copper cabbages | 2 | 10 min | 7 |
| Lantern tomatoes | 3 | 15 min | 10 |
| Whistle corn | 4 | 25 min | 14 |
| Boiler pumpkins | 6 | 45 min | 22 |
| Burger bush | 8 | 60 min | 28 |
| Strawberries (fruit) | 10 | 10 min | 4 |
| Clockwork apples (fruit) | 20 | 20 min | 8 |
| Glow grapes (fruit) | 30 | 40 min | 14 |

## Numbers in the game now (Proposal, easy to change)

These are live in the first playable version (`RULES` in `site/net.js` and the database functions). Change them freely.

- **Start:** 20 coins.
- **Chop a tree:** you carry 1 wood (hands full until you deliver). The tree leaves a stump. **Decided (Tina, 2026-12-22):** it regrows after 20 minutes divided by the number of players on the island, at least 2 minutes, so friends don't cost each other income.
- **Deliver to the wood workshop (Decided, Tina, 2026-12-22):** pine and apple 5 coins, birch 6, oak 8, and +1 village wood. An oak needs an axe. With a log in your hands you can't teleport.
- **A drink at the tavern:** 2 coins.
- **Build a home:** the first level costs 30 coins from you and 10 village wood (the other levels: Houses, above). Every level takes about 20 seconds, on a levelled plot of 10 x 6 m, anywhere that isn't too steep, too close to the shore, a road, a stream or another building. Trees on the spot are cleared.

## Your villager (Decided, live in the game)

- **Decided:** Anyone opening the link picks a name and one of 16 villagers. Guests are remembered in the browser. Accounts can restore a villager and outfit on another device.
- **Decided:** Tap your name at the top to change your name or villager at any time. Friends see the change right away.
- **Decided:** Actions: wave, cheer, dance, sit, bow, and say something (quick messages or up to 60 characters of your own) in a speech bubble everyone nearby sees. Walking ends sitting and dancing.
- **Decided:** A "How to play" page in the game lists these rules with the live numbers.

## Open questions

1. Can a poor player catch up quickly enough, so being poor stays fun?
2. Do day/night, weather and seasons come over from Island District?
3. What happens when someone owns a workplace: can they hire friends?
4. How do drinks work: just fun emotes, or small effects (wobbly walk, happiness)?
5. Is there a long-term end, or does the island simply keep growing?

## Friends and flowers (Decided)
- Pick flowers in the meadows (tap them). A bouquet holds up to 9. Flowers grow back after 5 minutes.
- Tap a friend to give them your bouquet. They get a message and hold the flowers. With empty hands you wave hello.
- Flowers are just for fun: no coins, no database, sent to friends as live actions.

## Controls (Decided)
- Tap to walk, or keyboard like Second Life: up and down walk forward and back, left and right turn, the camera locks behind you.

## Ideas for later (Proposal)
- Help a friend build: bring wood to their hut site so it finishes faster.
- Decorate your hut: buy furniture with coins and place it inside.
- A friendship meter: gifts, drinks together and building together raise it.
- A village goal everyone works toward (a well, then a mill, then the castle), stage by stage from the storehouse.

## First steps and friends (Decided)
- New players get a 5-step checklist: chop, deliver, drink, pick a flower, give it to a friend (or wave). A gold marker and an edge arrow point to the next step; "Show me" walks you there. Hide shrinks it. Done once per browser.
- Tap the "on the island" pill to see who is here and how far; "Go to" walks you to them. Friends you can't see get an arrow at the screen edge (tap it to walk there). "Invite a friend" shares the link.

## Places, fishing, smoke (Decided)
- Places (top bar, or tap a glowing waystone): Tavern, Storehouse, Bridge, Fishing spot, Lookout rock. Walk there or teleport. The hidden cave only appears once you've found it.
- Fishing: tap the fishing platform. You cast, wait for a bite, and reel in a perch, trout, carp, pike, a rare golden fish, or an old boot. Your count and biggest fish are kept in your browser. Friends see your rod and your catch.
- Chimneys smoke with soft, light puffs that drift with the wind.

## Proposal
- Sell fish at the tavern for a coin or two, or cook them at the hearth.

## Workshop, tools, your hut, chat (Decided)
- Bring logs to the wood workshop to get coins. The tool shop beside it sells tools: axe 8 coins (chop twice as fast, and cut oaks), hammer 12 coins (needed to build a home). Bought once, kept forever (database: players.tools, function buy_tool).
- Tap your own home to see its level, upgrade it (function upgrade_home) or take it down for half the coins back (function remove_building). Friends see it change.
- Chat: messages show in a small box for 25 s; tap the box to see the last 30 and write. Not saved.

## Proposal
- Districts: build huts along a named street with a street sign, so friends can find each other's homes.
- More tools later: pickaxe (stones), saw (planks), fishing rod upgrade.
- Accounts: see roadmap (Waiting on Tina).

## Village square (Decided)
- The tavern, storehouse, workshop and a hut stand around one levelled square with a huge village tree (hanging lanterns) and four benches: the place to meet, shop and chat. "Village square" is in Places.
- The layout lives in `planSites` (`LAYOUT`, square-local metres) so buildings can be moved around later.

## Willow Lane, the housing district (Decided)
- New flat land off the coast nearest the village (no trees), joined to the island by a lane.
- Out of use while the village is off (2026-12-20): homes stand anywhere there is room. Before: huts are built only on the 8 marked plots along Willow Lane (stakes, rope, a numbered sign). Tap Build near the district; the hut snaps onto the nearest free plot, facing the street. Removing a hut frees its plot.
- "Willow Lane (building plots)" is in Places.

## Proposal
- More streets (districts) as the island fills up, each with its own name sign; a beach district later.

## Bag, zoom, watching (Decided)
- 🎒 Bag: your tools, wood, flowers, and the fish you caught (the 12 latest are kept; "Let go" frees one). Kept in your browser.
- Quick zoom button (above +): Near, Mid, Far. ⟲ always brings the camera back to you.
- Friends list: Go to (walk), Look (the camera follows them), Teleport (appear next to them).
- Watching is not secret: the friend gets a message "👀 Tina is watching you", and everyone sees 👀 over their head (with a number when several watch).

## Camera, Second Life style (Decided)
- Default view: low and close behind you, looking out at the island.
- 🎥 Views: Behind, Shoulder, Front (see your face), Eyes (first person: drag to look; also M, or scroll/zoom all the way in).
- Look at anything: hold a finger on it (Alt+click on a computer). The camera centres on it and follows it if it moves; drag to circle, pinch or scroll to zoom.
- Esc or ⟲ always brings the camera back behind you.

## Hidden places (Decided)
- Hidden places show as ??? in Places with a Hint button (direction, a clue, how far). Close by, crystals at the cave mouth glow and pulse. Find it once and it's in Places for good.
