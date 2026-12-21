# Together: game rules (draft v1, 2026-12-18)

A cosy medieval life sim for 1 to 10 friends in the browser. No big agenda: you work, earn, dress up, hang out, and build a shared island together.

Marked **Decided** = Tina said it. Marked **Proposal** = an idea to confirm or drop.

## The world

- **Decided:** Everyone lives on **one shared island**.
- **Decided:** Medieval era.
- **Decided:** The island is **big**, a real world to explore, not a small diorama tile. The test render was only a style sample.
- **Working size (Claude's pick, change any time):** about **320 x 240 m** of land, plus a beach ring and sea around it.
  - Walking speed about 3 m/s: one end of the island to the other about 2 min.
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

**Proposal: job ladder by house level** (3 levels since 2026-12-21; the old five steps are merged)

| House level | Example jobs |
|---|---|
| 1 Hut | woodcutter, stone breaker, berry picker, farmhand, water carrier, pig herder, sweeper |
| 2 Cottage | fisher, miller's helper, baker's helper, tavern server, stable hand, rope maker, carpenter, mason, blacksmith, weaver, brewer, cook, guard |
| 3 Manor | tailor, jeweller, scribe, merchant, master builder, tavern keeper, banker, mayor, castle steward, guild master |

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
- **Decided (2026-12-21):** 3 house levels, the last one a manor. You upgrade on the same plot.
- **Proposal:** The levels are called Hut, Cottage and Manor. Each upgrade costs coins from you plus wood from the shared storehouse.
- **Proposal:** During an upgrade the old house stays in scaffolding and you can still go inside. When the time is up, the new house takes its place, also while you are away.

## Numbers in the game now (Proposal, easy to change)

These are live in the first playable version (`RULES` in `site/net.js` and the database functions). Change them freely.

- **Start:** 20 coins.
- **Chop a tree:** you carry 1 wood (hands full until you deliver). The tree leaves a stump and regrows after 20 minutes.
- **Deliver to the storehouse:** +5 coins for you, +1 wood in the shared storehouse.
- **A drink at the tavern:** 2 coins.
- **Build a hut:** 30 coins from you and 10 wood from the shared storehouse. It goes up in about 20 seconds, on a levelled site, anywhere that isn't too steep, too close to the shore, a road, a stream or another building. Trees on the spot are cleared.
- **Upgrade to a cottage (guess):** 60 coins from you, 20 wood from the storehouse, 1 minute.
- **Upgrade to a manor (guess):** 150 coins from you, 40 wood from the storehouse, 3 minutes. From nothing to a manor is 240 coins and 70 wood: about 70 trees alone, fewer when friends bring wood too.
- **Remove your home (guess for levels 2 and 3):** half of all the coins back: 15 for a hut, 45 for a cottage, 120 for a manor.

## Your villager (Decided, live in the game)

- **Decided:** Anyone opening the link picks a name and one of four villagers. The browser remembers them.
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
- The workshop (an open shed across from the storehouse) sells tools: axe 8 coins (chop twice as fast), hammer 12 coins (needed to build a hut). Bought once, kept forever (database: players.tools, function buy_tool).
- Tap your own hut to upgrade it (function upgrade_building) or remove it: you get 15 coins back for a hut (function remove_building). Friends see it disappear.
- Chat: messages show in a small box for 25 s; tap the box to see the last 30 and write. Not saved.

## Proposal
- Districts: build huts along a named street with a street sign, so friends can find each other's homes.
- More tools later: pickaxe (stones), saw (planks), fishing rod upgrade.
- Accounts: see roadmap (Waiting on Tina).

## Village square (Decided)
- The tavern, storehouse, workshop and a hut stand around one levelled square with a huge village tree (hanging lanterns) and four benches: the place to meet, shop and chat. "Village square" is in Places.
- The layout lives in `planSites` (`LAYOUT`, square-local metres) so buildings can be moved around later.

## Willow Lane, the housing district (Decided)
- On the current island (2026-12-21): the first open, level stretch near the start with room for the street and all 8 plots. The game finds it itself, so it can move if that land is reshaped in the Studio; huts already built stay where they are.
- Huts are built only on the 8 marked plots along Willow Lane (stakes, rope, a numbered sign). Tap Build near the street; the hut snaps onto the nearest free plot, facing the street. Removing a hut frees its plot.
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
