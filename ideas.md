# Together: ideas

Tina's ideas, not started and not decided. When one is picked, it moves to `roadmap.md` (Next or Later).

## Homes
- [ ] Upgrade houses (hut -> cottage -> house); roofs start as hay/thatch and upgrade to other materials (shingle, tile, slate)
- [ ] Building a hut is real work: the player hammers away and sees it go up in stages (frame, walls, roof), no balloon growing
- [ ] A name sign above each hut with the owner's name, customizable

## Scarce trees, jobs and relying on each other (Tina, 2026-12-22)

Only the planting is in the game. The boxes are Tina's ideas, Decided is what Tina has chosen, the lines marked Proposal are Claude's numbers to confirm or change.

### Trees run out
- [x] Players cut the trees down. Once only 10 are left, the greenhouse sells tree seeds and players plant new ones (in the game, numbers in `rules.md`)
- [ ] The number of trees fits the number of players, so everyone runs out of wood at about the same level and has to plant to get further
  - Decided (Tina, 2026-12-22): a cut tree no longer grows back by itself, only its stump stays. Players buy seeds and plant to get wood again. This replaces today's regrowth
  - Decided (Tina, 2026-12-22): the last 10 trees are protected, nobody can cut them. The island never looks empty
  - Proposal: 50 trees for each player plus the 10 protected ones. The island has 210 today, so it fits exactly 4 players. Everyone then gets to a level 2 home and Pip, and runs out on the way to level 3
  - Proposal: with more than 4 players, new trees come in with each newcomer (a patch of 50 saplings). 10 players would need 510 trees, and it has to be tested first if phones can draw that many
  - Decided (Tina, 2026-12-22): a planted tree grows for 50 seconds, slowly and visibly, before it can be cut

| Players | Trees each today (200 to cut) | Where they run out | Trees needed for 50 each |
|---|---|---|---|
| 2 | 100 | on the way to level 4 | 110 |
| 4 | 50 | on the way to level 3 | 210 |
| 6 | 33 | just before a level 2 home | 310 |
| 10 | 20 | on the way to level 2 | 510 |

From start to finish one player needs about 10 trees for level 1, 35 for level 2, 75 to 85 for level 3, 125 to 185 for level 4 and 195 to 305 for level 5. The low number is with a garden, the high one without. All robots are bought on the way.

### A home gives storage
- [ ] Robot helpers only from a certain home level
- [ ] The home has storage that grows with it, for food and for robots

| Proposal: home | Food it holds | Robots that can live there |
|---|---|---|
| 1 Hut | 6 | 0 |
| 2 Cottage | 12 | 1 |
| 3 Timber house | 20 | 2 |
| 4 Stone house | 35 | 3 |
| 5 Manor | 60 | 3, plus room for later ones |

### People need each other
- [ ] Nobody can do everything alone, players rely on others
- [ ] Food gives stamina, or lets you walk faster for a while
- [x] Farmers have more plots for food than other players. At most two farmers for now (2026-12-22: a field with 9 beds each, on top of the garden)
- [ ] Farm houses need a design. The first one stands: Cluck & Cog, the mechanical hen (2026-12-22)
  - In the game since 2026-12-22: two farmers share it, each with a field and six nests; the tavern cooks omelettes from the eggs. A second farm house is still open
  - Proposal: two different farms, a vegetable farm and an orchard, so the two farmers don't sell the same things. Each needs its own farm house, barn and field in the locked building style
  - Cow, pig and goat farms (Tina, 2026-12-23: "Can we design farms for cows and pigs and goats?"): designed as three buildings that are the animal, like the hen: Moo & Motor, Snout & Steam, Wool & Whistle (`tools/farms.py`, animals `tools/livestock.py`). In the game to visit since the same day, in the countryside away from the shops (Tina). Proposal: milk, truffles and wool, no animal is eaten. For sale since the same day (Tina: "open for sale? But not to the same person that already has a farm", "Include the hen"): one farm for each player
  - Proposal: no animal is ever eaten. Cows give milk (the tavern makes hot milk and cheese omelettes), pigs dig up truffles in the forest (rare and dear), goats give wool (yarn for hats and scarves)
  - Proposal: the circle is farmers sell to the tavern, the tavern cooks meals, meals give woodcutters stamina, woodcutters bring the wood that homes and robots are made of
  - Proposal: drinks give stamina, a cooked meal also makes you walk a quarter faster for 10 minutes. Raw food gives only a little

### Owning a shop
- [ ] A player could own the robot shop, the tavern and so on. How would they get it?
  - Proposal: you buy it. You need the home level and the coins below, and you can own one business only. A farm counts as one, too
  - Proposal: every shop also runs by itself. Without an owner, or when the owner is away, everything can still be bought at the normal price, so a missing player never blocks the others
  - Proposal: the owner has to supply the shop, buys the goods from other players and keeps the profit. Shops run by an owner sell a little cheaper, so friends like to buy there
  - Proposal: an owner who isn't on the island for 14 days gets half the coins back, and the shop is for sale again
  - Proposal: the wood workshop is not for sale, because it is everyone's first income

| Proposal: shop | Home level | Coins | The owner needs |
|---|---|---|---|
| Tool shop | 3 | 400 | wood from woodcutters |
| Greenhouse | 3 | 500 | harvest from farmers, for seeds |
| Tavern | 4 | 800 | harvest from farmers, later fish |
| Robot store | 4 | 1,000 | wood, later stone and metal |

- Proposal: jobs open only from 3 active players on. One or two players can do everything themselves, or they would get stuck
- Robots are bought once, so the robot store needs something that sells every day. Proposal: robots need oil, one can for each island day they work

### Still to decide
- Are shops bought with coins, or does the group vote on who gets one?

## Work and businesses
- [ ] Players can open a farm, a brewery, a garden or a shop
- [x] A quarry (break stone, stone for upgrades): Mole & Mallet, 2026-12-23
- [ ] Marketplace: order from friends, buy goods for farms and houses, and clothing to change your look

## Nature
- [x] If trees get scarce, plant trees to bring nature back (seeds come from the greenhouse)
- [ ] Weather: rain, wind (snow in winter is in the game since 2026-12-23, `site/snow.js`)
- [ ] Seasons (winter since 2026-12-23, spring since 2026-12-24, autumn since 2026-12-26), and with each change of season a giant passes by: so big you only see its legs, the rest hidden in the clouds. Each step shakes the ground (camera shake, rumble), and it walks off into the sea
  - A distant rumble a few seconds before it appears, so people look up
  - Footprints that stay on the beach until the next season
  - Everyone online sees it at the same moment, so friends can watch it together

## Editing the island
- [ ] Island editor: an edit mode in the game to delete, move, rotate and add rocks, trees and props, change tree looks, terraform and grow the land like a Second Life sim, and later simple shapes. Becomes the base for the players' Sims-style build mode. Full plan: `plans/island-editor.md`

## Look and feel
- [ ] Better avatars
