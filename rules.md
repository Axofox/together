# Together: game rules

A cosy life sim for 1 to 10 friends in the browser. No big agenda: you work, earn, dress up, hang out, and build a shared island together.

**Decided** = Tina said it. **Proposal** = an idea or a number to confirm or drop, also when it is already in the game.

1. [The rules in the game now](#the-rules-in-the-game-now)
2. [The bigger plan, partly built](#the-bigger-plan-partly-built)
3. [Proposals and open questions](#proposals-and-open-questions)

The numbers live in `RULES` in `site/net.js` and in the database functions (`supabase/migrations/`). Change both, then this page.

---

# The rules in the game now

## The loop

Chop trees, grow a garden or go fishing → earn coins → build and upgrade your home → unlock robots → earn more. Chopping makes you tired: sleep, or have a drink. In between: flowers, chat and friends.

- **Start:** 20 coins, empty hands.
- **First steps (Decided):** chop, deliver, drink, pick a flower, give it to a friend (or wave).
- **Shared:** the island, its trees and the village wood. **Yours alone:** coins, tools, home, garden, robots.

## Trees and wood

You carry one log at a time. Deliver it to the wood workshop: coins for you, 1 village wood for everyone.

| Tree | Coins for a log | Needs |
|---|---|---|
| Pine | 5 | nothing |
| Apple | 5 | nothing |
| Birch | 6 | nothing |
| Oak | 8 | an axe |

- **Decided (Tina, 2026-12-22):** the prices above, and that an oak needs an axe.
- **Decided (Tina, 2026-12-22):** a cut tree stays a stump. It doesn't grow back by itself, somebody has to plant there.
- **Decided (Tina, 2026-12-22):** everyone sees how many trees are left (the tree in the pill at the top). The database counts, so the number is the same for all.
- **Decided (Tina, 2026-12-22):** the last 10 trees are protected. The first time it gets that far, the greenhouse starts to sell tree seeds, and keeps selling them.
- **Decided (Tina, 2026-12-22):** with a log in your hands you can't teleport.
- The giant lantern tree can't be chopped.
- Trees never block building: they are cleared from the plot.

### Planting

Buy a seed at the greenhouse, tap a stump, and the tree grows. You choose the kind, whatever stood there before.

| Seed | Coins | The log pays |
|---|---|---|
| Pine | 1 | 5 |
| Apple | 1 | 5 |
| Birch | 2 | 6 |
| Oak | 3 | 8 |

- **Decided (Tina, 2026-12-22):** the tree grows slowly before your eyes, 50 seconds from seed to tree. Before that it can't be cut.
- **Proposal:** the seed prices. Planting only works where a stump is, so the island never gets more trees than Tina put there.
- **Proposal:** for 5 minutes after it has grown only the planter may cut it, then it is free for everyone. A planted tree doesn't open up the protected ones.
- **Proposal:** with no coins and no seeds, the gardener gives you a pine seed for free, so nobody is ever stuck.

### Clover, the forester

- **Decided (Tina, 2026-12-22):** a robot that everyone buys together, that gathers seeds and plants the trees again. It hovers, resembles nature, has circles of air underneath its propellers, sinks down, waters the tree and leaves. It costs 400 coins.
- **Decided (Tina, 2026-12-23):** it resembles the garden robot, holds a watering can and seeds, has a leaf on its head, moves slowly while it plants and is quicker for a moment when it is done.
- **Proposal:** the name Clover, and all other numbers below.

| What | Number |
|---|---|
| Price, paid by everyone into one jar at the robot store | 400 coins (decided), any amount from anyone |
| Pace | one stump a minute, the nearest one next |
| 90 stumps | an hour and a half |

- It works day and night, also while nobody is on the island. Without a stump it hovers beside the robot store.
- It plants the kind that stood there last. Seeds cost nothing, it gathers them from a tree nearby.
- Its trees grow for 50 seconds like all others, and then everyone may cut them at once.
- You can still plant yourself: you choose the kind, and the tree is yours first. If you plant the stump it is on its way to, it takes the next one.
- The jar says who gave how much. Coins in the jar don't come back.

## Stamina

- **Decided (Tina, 2026-12-22):** villagers have stamina. Drinks give stamina and cost some money. With low stamina you go to sleep or walk slowly.
- **Proposal:** all numbers below, and that sitting down helps too, so nobody without coins or a home gets stuck.

| What | Stamina | Price |
|---|---|---|
| Full | 100, about 33 logs | |
| Chop a pine, apple or birch | costs 3 | |
| Chop an oak | costs 4 | |
| Break a stone | costs 4 | |
| Cider | gives 20 | 2 coins |
| Hot kettle brew | gives 60 | 5 coins |
| Garden soup | gives 45 | 4 coins |
| Beer | gives 32 | 3 coins |
| Vodka | gives 68 | 6 coins |
| Tequila | gives 78 | 7 coins |
| Pălincă | gives 88 | 8 coins |
| Fresh omelette, while there are [farm](#the-farm-cluck--cog) eggs | fills you up to 100 | 6 coins |
| Sleep at home | from empty to full in 120, 100, 80, 60 or 40 seconds (level 1 to 5) | free |
| Sit down, anywhere | from empty to full in 6 minutes | free |
| Away from the game | the same as sitting down | free |

- **Decided (Tina, 2026-12-26):** more drinks: tequila, vodka, beer, pălincă. **Proposal:** their prices and stamina above. A coin buys about as much stamina as with the old drinks, the strong ones save you a second round, and the omelette stays the best deal.
- **Decided (Tina, 2026-12-26):** the strong ones (vodka, tequila, pălincă) make you walk tipsy for a short while. **Proposal:** 40 seconds a glass, 90 at most, with a hiccup now and then. For show only: you walk as fast as ever and arrive where you tapped.
- Below 20 you walk at about half speed. Without enough stamina for a tree you can't chop it. Nothing is ever lost.
- Walking, building, gardening and chatting cost nothing.
- Tap your home to sleep. You are inside, friends see Zzz over your door. A tap gets you up, and so does being fully rested.
- The bar under your coins shows your stamina and the number. It turns red when you are tired.

- **Decided (Tina, 2026-12-22):** free rest is slower than before, so food and drinks are worth their coins. **Proposal:** twice as slow.

## Cravings

- **Decided (Tina, 2026-12-22):** from time to time, not often, a villager craves a dish from the tavern or somebody to eat with. Everyone sees it in a bubble over the head. When it is met the villager is happy for a while. Ignoring it costs nothing.
- **Decided (Tina, 2026-12-23):** a happy villager has little hearts floating up. No sparkles, no glow.
- **Proposal:** all numbers below, garden soup as a dish that is always there, treating a friend, and that whoever helps is happy too.

| What | Number |
|---|---|
| First craving | 4 minutes after you arrive |
| The next one | 20 minutes after the last one was met or faded |
| The bubble fades after | 8 minutes |
| You are happy for | 5 minutes, with a spring in your step |
| While you are happy | chopping costs 1 stamina less (a pine 2, an oak 3) |
| Eating together | a friend within 20 m when you eat or drink at the tavern |

- **Proposal:** villagers also crave the four new drinks. Omelettes and company come up about as often as before.
- Villagers only crave what the tavern has. When the omelettes run out, the wish turns into another dish.
- "Somebody to eat with" only comes up while another player is on the island. If everybody leaves, the innkeeper joins you instead.
- **Treat a friend:** the tavern lists friends who crave a dish. You pay, they get the dish and its stamina, and you are both happy.
- When company was the wish, everyone at the table is happy.

## Tools (tool shop)

Bought once, kept forever.

| Tool | Coins | What it does |
|---|---|---|
| Axe | 8 | chops twice as fast (1.2 instead of 2.4 seconds) and cuts oaks |
| Hammer | 12 | needed to build a home |

## Hats and paint (for show only)

- **Decided (Tina, 2026-12-22):** players can buy hats and new colours for their home.
- **Decided (Tina, 2026-12-23):** these six hats, because they are funny.
- **Decided (Tina, 2026-12-23):** the prices below, for show only: nothing here makes anybody stronger.

| Hat (the tailor, Bobbin & Brass) | Coins |
|---|---|
| Bobble hat, in the colour of your outfit | 30 |
| Sun hat | 50 |
| Acorn cap | 90 |
| Toadstool | 150 |
| Teapot | 350 |
| Inventor's top hat, with gears that turn | 900 |

- A hat is bought once and stays yours. Every hat fits every villager: their own hat comes off, hair on top is tucked in, braids and buns stay. Trying on is free. Change hats in your bag.
- **Decided (Tina, 2026-12-23):** a tailor of its own, Bobbin & Brass, sells the hats. Home paint stays at your own home. **Open:** what else the tailor sells.
- **Decided (Tina, 2026-12-26):** the tailor sells shoes too: funny pairs with different prices, like the hats, for show only.
- **Proposal:** these six pairs and their prices:

| Shoes (the tailor, Bobbin & Brass) | Coins |
|---|---|
| Tulip clogs | 25 |
| Bunny slippers, with ears that flop | 45 |
| Duck feet | 80 |
| Frog wellies | 140 |
| Winged boots, in the colour of your outfit, the wings flap | 320 |
| Steam boots, with a gear that turns | 850 |

- A pair is bought once and stays yours. Every pair fits every villager, trying on is free, change in your bag. On skates you wear your own boots, the shoes come back on land.
- **Decided (Tina, 2026-12-26):** each kind of shoe leaves its own marks on the ground. **Proposal:** in snow for about a minute, on sand a minute (14 seconds close to the water), on dirt roads 40 seconds; grass and stones keep none.

## Ice skating (winter)

- **Decided (Tina, 2026-12-23):** players can skate on the frozen lake, for fun. Skates come from the tailor in five styles with different prices, weird ones for the poor and pretty ones for the rich. You need a pair to skate, any pair will do. The best skates skate best, the worst skate worst, the others are normal (Tina, 2026-12-24).
- **Proposal:** the styles and prices: soup spoons 10 coins, frozen trout 25, curly runners 60, swan skates 250, royal steamers 900. Each pair is bought once, you can own several and choose which one you wear (at the tailor or in your bag), and friends see it.
- **Proposal:** on the ice you put them on by yourself and can do a twirl, a jump and a swan. How well depends on the pair:

| Skates | Speed (walking = 1) | How they skate |
|---|---|---|
| Boots | 0.8 | you slither, no tricks |
| Soup spoons | 1.3 | wobbly, wide bows, every trick ends on your bottom |
| Frozen trout, curly runners, swan skates | 1.9 | normal |
| Royal steamers | 2.6 | tight bows, long glide, grand twirl, triple jump, swan with a turn |

- In boots you may go onto the ice too, but you slither along slower than on land.
- The lake is frozen while there is snow on your screen. The water around the fishing hut and the river stay open.

| Paint (tap your home) | Coins, each time | From home level |
|---|---|---|
| Door and shutters | 25 | 1 |
| Roof | 75 | 2 |

- Eight colours: teal, sky, plum, rose, berry, honey, moss, slate. The house shows a colour before you pay. The first colour comes back for free. Paint stays when the home grows, and is gone when you take the home down (no coins back for it).

## Farmers market

- **Decided (Tina, 2026-12-26):** a farmers market where the farms are: players buy goods that are made at the farms, a kissing booth, a group photo booth, a Ferris wheel and decorations, steampunk and medieval.
- **Proposal:** the cow and the pig farm stand next door now, a little further west, on a road of their own. The hen farm, the goat farm and the fields stayed. Whoever owned a farm still owns it.
- **Proposal:** all numbers below, that the stalls never run out, and that the booths and the wheel are free.

| Stall | Coins | Half goes to |
|---|---|---|
| Fresh egg | 6 | one of the hen farmers |
| Milk | 18 | the owner of the cow farm |
| Truffle | 32 | the owner of the pig farm |
| Wool | 12 | the owner of the goat farm |

- **Decided (Tina, 2026-12-26):** the pot and the table give soups and drinks.
- **Proposal:** the pot over the fire serves the tavern's Garden soup, both barrel tables its drinks (Cider, Hot kettle brew, Beer, Vodka, Tequila, Pălincă), at the tavern's prices and with the same stamina and cravings. Nothing new in the database.
- A stall asks twice what the tavern pays, so buying and selling again earns nothing. Nobody gets a share of what they buy from their own farm; without an owner the whole price is gone.
- What you buy is in your basket like your own: for the tavern, the orders and the castle.
- **Kissing booth:** when two stand in it, either can give the kiss. Both lean in and hearts float. Alone you can blow a kiss.
- **Photo booth:** up to six. Anyone in it takes the photo, everyone in it gets it after three seconds and can save it. The game keeps no copy.
- **Ferris wheel:** eight gondolas for two, so up to 16 ride at once and see each other. One round takes 48 seconds, the same turn for everyone. You can get off at any time.

## Special finds

- **Decided (Tina, 2026-12-23):** special things turn up on the island from time to time, worth more or less, and disappear if nobody picks them up. You sell them, or show them off at home.
- **Proposal:** the six things and all numbers below.

| Find | Out of 100 | Sells for |
|---|---|---|
| Lost cog | 30 | 3 |
| Brass key | 25 | 6 |
| Spyglass | 18 | 12 |
| Music box | 13 | 25 |
| Clockwork beetle | 8 | 50 |
| Fallen star | 6 | 100 |

- One every 6 minutes, the same for everyone, gone after 10. Whoever is there first has it. It lies on open ground, at most 45 m from a place with a name.
- A notice says roughly where it is, the bag does too. Friends read who found what.
- The tool shop buys them. Average 18 coins, so a player who runs after every single one gets about 3 coins a minute on top.
- **At home:** a stand in front of your home, right of the name sign, holds one of each kind. It comes with the first thing you show. You can take things back any time, and they go into your bag when the home is taken down.

## Sea shells

- **Decided (Tina, 2026-12-23):** people pick up shells from the beach, in every season, snow too. The game says that the tide brought something, and the collection is in the bag. Shells are very finely modelled.
- **Proposal:** the names, all numbers below, and that everyone has their own shells.

| What | Number |
|---|---|
| A new tide | every 12 minutes, day and night |
| It brings | 10 shells to one stretch of beach, another one each time |
| They stay | until the next tide |
| Common, special, rare | 75, 20 and 5 of 100 |
| Collections | 4: Storybook Shore, Deep Blue, Moonlight, Clockwork |
| In each collection | 9 common, 4 special and 2 rare kinds |
| From the collection you picked | half of your shells, from the next tide on |
| The tailor pays for a full collection | 300 coins, one of each kind goes away |
| The tailor pays for a spare shell | 1 coin common, 2 special, 8 rare |
| Swaps you can have open | 3 |

- **Tina's idea (2026-12-23), built 2026-12-24:** 4 collections of 15 shells each, you pick the one you want to find, swap with friends to fill it, then sell it.
- Swaps: offer a shell you have more than once and say which one you want for it. It waits outside your bag. A friend with a spare one of what you want can take the swap, also while you are away. You can take your offer back.
- One of each kind always stays with you when you sell spares or swap.
- The places are the same for everyone, the shells are your own: nobody can take yours, and your friends find other kinds.
- Gulls circle above the shells until you have picked up the last one. Collecting costs no stamina.
- The bag opens the collection. A missing shell is a shadow there.

## The farm (Cluck & Cog)

- **Decided (Tina, 2026-12-22):** a farmer's house in the steampunk style of the fishing hut, a building that shows at first sight who lives there.
- **Proposal:** a mechanical hen with a straw hat, on the farm lane south of the lake, beside the cow, pig and goat farms.
- **Decided (Tina, 2026-12-22):** somebody can claim the farm for coins and wood, and the game says why that is a good idea. Chickens walk around the house. The farmer collects the eggs and sells them to the tavern. While the tavern has eggs from the farmer, other players can buy a fresh omelette, which gives better stamina.
- **Decided (Tina, 2026-12-22):** you buy the farm with coins once your home is big enough, at most two farmers on the island, and a farmer gets more beds for food than others.
- **Proposal:** all numbers below, that the two farmers share the house, that an absent farmer can be replaced, and the farmer's share.

| What | Number |
|---|---|
| Farmers on the island | 2 at most, first come, first served |
| Become a farmer | a level 2 home, 120 coins and 25 village wood |
| Field | 9 beds beside the farm (6 vegetables, 3 fruit), on top of the garden everyone can have, so 18 in all |
| Nests | 6 for each farmer, one egg a minute, also while you are away, then they wait |
| An egg at the tavern | 3 coins, so full nests bring 18 |
| Fresh omelette | 6 coins, one egg, all your stamina back |
| The farmer's share | 2 coins for each omelette somebody else eats from your eggs, collected at the farm |
| Give up the farm | 60 coins back, what grows in the field is lost |
| Farmer away for 7 days | somebody else may take over, the old farmer gets 60 coins back |

- Both farmers live at Cluck & Cog. Their two fields lie side by side at the end of the lane.
- The field follows the rules of a garden: same seeds, times and prices. Pip works in the garden only, the field is picked by hand.
- One tap on a nest (or on the pill) walks a round from nest to nest, the oldest egg first. Eggs in your basket stay yours, whatever happens to the farm.
- Only you can take your eggs and your harvest. Everyone sees the same nests full; the hens themselves walk differently on every screen.
- A farmer of the hens can't own the cow, pig or goat farm as well, see [Cow, pig and goat farm](#cow-pig-and-goat-farm).
- The tavern cooks from the eggs of the farmer who has the most in the kitchen, and that farmer gets the share.
- Estimate: a farmer who empties the nests in time has the 120 coins back after 40 minutes of egg laying, sooner with the field and omelette fans.

## Cow, pig and goat farm

- **Decided (Tina, 2026-12-23):** the three farms are for sale, but not to somebody who already has a farm. The hen farm counts, so everyone has one farm at most.
- **Proposal:** all numbers below, and what the animals give. No animal is eaten.

| | Cow farm, Moo & Motor | Pig farm, Snout & Steam | Goat farm, Wool & Whistle |
|---|---|---|---|
| Price (and a level 2 home) | 150 coins, 25 village wood | 180 coins, 25 village wood | 120 coins, 25 village wood |
| Gives | a can of milk every 3 minutes | a truffle every 5 minutes | a ball of wool every 2 minutes |
| So many wait there | 4 | 3 | 5 |
| The tavern pays | 9 coins each, 36 for all | 16 coins each, 48 for all | 6 coins each, 30 for all |
| Give it up | 75 coins back | 90 coins back | 60 coins back |

- One owner for each farm, first come, first served. The sign on the fence says "For sale" and the price, or the owner's name.
- It goes on while you are away, until no more fits. One walk to the counter collects everything, only the owner can.
- What you carry stays yours if you give up the farm. What still waits there is lost.
- An owner who is away for 7 days can be replaced and gets half the coins back, as at the hen farm.
- Every farm brings 180 to 192 coins an hour if you never let it fill up, like the eggs (180).
- Daily orders never ask for milk, truffles or wool.

## Fishing (Gill & Gear)

- **Decided (Tina, 2026-12-22):** a fishing hut on the lake with two fishing spots, one person per spot. Catching a fish takes 10 seconds, every time. You can sell fish.
- **Proposal:** the tavern buys them, the prices, and that 12 fish fit in your bag (24 from the shoal net on). A tap on the tavern sells everything, harvest too.

| Fish | Bites | Sells for |
|---|---|---|
| Perch | 32 of 100 | 1 |
| Trout | 30 of 100 | 2 |
| Carp | 22 of 100 | 2 |
| Pike | 13 of 100 | 4 |
| Golden fish | 3 of 100 | 12 |

- **Decided (Tina, 2026-12-22):** you can buy a fishing net at the hut and use it instead of the rod, and nets have levels: many small fish, up to 15 with one cast, or more rare ones.
- **Proposal:** the numbers. You buy one level after the other and choose at the hut which of your nets you throw. A cast always takes ten seconds.

| Net | Coins | One cast | Bag | Coins a minute (estimate, with the walk to the tavern) |
|---|---|---|---|---|
| Rod | free | 1 fish | 12 | 7 |
| 1 Fishing net | 40 | 2 fish | 12 | 10 |
| 2 Shoal net | 120 | 5 to 15 small fish: 85 of 100 perch, 15 trout | 24 | 13 |
| 3 Golden net | 350 | 2 fish: 12 of 100 perch, 23 trout, 25 carp, 30 pike, 10 golden | 24 | 21 |

- A full bag is worth about 27 coins. Estimate, with the walk to the tavern: 7 to 8 coins a minute, about the same as chopping pines. Size doesn't change the price.
- Fishing costs no stamina, so it is something to do while you are too tired to chop. **Proposal:** casting a line costs 1 stamina (not built).
- Walk off before the ten seconds are over and the same fish bites next time, with the net too.

## Daily orders (the board on the square)

- **Decided (Tina, 2026-12-22):** there are daily orders: something new every day that pays extra.
- **Proposal:** everything below.

| Order | Coins | Asks for | Goods worth at the tavern |
|---|---|---|---|
| Small | 15 | fish, sometimes a log | 2 to 10 |
| Garden | 30 | vegetables that ripen in 25 minutes or less | 15 to 21 |
| Big | 55 | two or three things together, some ripen for an hour | 21 to 36 |
| **All three** | **100** | | **about 50** |

- Three a day, the same for everyone. Each player can do each one once. An order you skip costs nothing.
- New orders come at midnight UTC (1 or 2 in the morning in Germany). The lists have 8, 7 and 9 orders and go round, so the same three come back together only after 504 days.
- Only farmers have eggs. An order that asks for eggs always takes something else instead, so everyone can do it.
- The tavern leaves what your open orders need in your bag. "Sell anyway" at the bar sells it too.
- A log for an order goes to the customer: no village wood.
- With everything in your bag, one tap on the pill or the board hands it in. The bag shows how many orders you did today.
- Not built: orders that ask for time with a friend. The database can't check that yet.

## Bridge and steps

- **Decided (Tina, 2026-12-23):** the island is tidied up (layout A): the farms stand together, a bridge crosses the river on the right side of the island, stone steps lead from the dirt road up to the quarry. You can teleport to the bridge.
- **Proposal:** the exact places. All of it is free.

## The quarry (Mole & Mallet)

- **Decided (Tina, 2026-12-23):** a quarry with a wagon that goes in and out, and its stone is used for homes of level 4 and 5.
- **Proposal:** the name, the mechanical mole, the place in the mountain behind the lake, and all numbers below.

| What | Number |
|---|---|
| Break one stone | 8 seconds, 4 stamina (3 while you are happy) |
| It gives | 1 stone for the whole village and 2 coins for you |
| Working at once | 3, one at each big block of the heap |
| The wagon | one round in 36 seconds, the same for everyone |

- One tap is enough: your villager goes on until you walk away or they are too tired. The quarry lends the pickaxe.
- Stone belongs to everyone, like village wood. The number is beside the wood (on a phone while you are at the quarry), and the stacks next to the rails grow with it.
- The wagon is for show: the stone comes from the people.
- Not with a log in your hands. Take it to the wood workshop first.
- Estimate: one player needs about 6 minutes and 160 stamina for the 40 stones of a level 4 home.

## Homes

- **Decided (Tina, 2026-12-22):** five levels, poorest to richest, paid with your coins and village wood. The prices, and that levels unlock robots.
- **Decided (Tina, 2026-12-23):** levels 4 and 5 also need stone from the [quarry](#the-quarry-mole--mallet). **Proposal:** how much, on top of the coins and wood.
- **Decided (Tina, 2026-12-22):** one home per player, upgraded on the same plot. To build somewhere else, take the old one down first.
- **Decided (Tina, 2026-12-23):** from level 3 on every upgrade is a surprise: one of five designs of that level, picked at random, all in the same style.
- **Proposal:** the names. Every design costs the same and does the same. A home keeps the design it got, and friends see the same one. After taking a home down, the next one gets new designs.

| Level | Home | Coins | Village wood | Stone | What you get |
|---|---|---|---|---|---|
| 1 | Hut | 30 | 10 | 0 | one room of old boards, patched roof |
| 2 | Cottage | 90 | 20 | 0 | stone corners, tiled roof, brick chimney; **you can buy Pip** |
| 3 | Timber house | 250 | 40 | 0 | a second floor, a water tank; gable, big cog, boiler house, diver or great wheel; **you can buy Lug** |
| 4 | Stone house | 700 | 80 | 40 | more rooms in stone, a steam engine; engine wing, organ house, flying machine, rocket or locomotive; **you can buy Gust** |
| 5 | Manor | 1,600 | 140 | 80 | a golden teapot; observatory, clockwork tower, airship, planets or great teapot |
| | **All five** | **2,670** | **290** | **120** | |

- Every level takes about 20 seconds to build.
- **Where:** anywhere on a plot of 10 x 6 m that isn't too steep or too close to the water, a road, a shop, the lantern tree, a garden or another home.
- **Taking it down** gives back half of the coins you really paid. The wood and the stone are gone.

## Gardens (greenhouse, Sprout & Sprocket)

- **Decided (Tina, 2026-12-22):** vegetables, fruit and a burger plant; you buy the plot and the seeds at the greenhouse; you pick yourself or let a tiny robot do it.
- **Proposal:** the numbers. The plot costs 20 coins and the fence 5 village wood, one garden per player: six vegetable beds and three fruit beds. Taking it down gives back 10 coins, and 75 for Pip.
- One seed fills one bed. Vegetables are sown anew after picking. Fruit is planted once and grows again. Digging up a bed loses the seed.
- Sell the harvest at the tavern.
- **Decided (Tina, 2026-12-22):** you can harvest from someone else's garden. The owner is told when they enter the game.
- **Proposal:** the owner reads who took what, and gets a short notice at once if they are on the island. Pip's crate is safe. A fruit plant stays and grows again.
- **Decided (Tina, 2026-12-22):** thieves take only part of a crop, how much depends on its selling price.
- **Proposal:** a few ripe beds of every kind always stay with the owner: 1 of what sells for less than 10 coins, 2 from 10 coins, 3 from 20 coins. With six ripe beds a thief gets five of carrots, four of corn, three of pumpkins; with three fruit beds two of strawberries, one of grapes.
- **Decided (Tina, 2026-12-22):** every garden and every home has a sign with its owner's name.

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

## Robots (robot store, Bolt & Buddy)

One of each per player. They don't get used up and can't be sold back at the store.

You can detach Glim, Lug and Gust, in your bag or at the store: a detached robot stays behind and does nothing (no light, no second log, no faster walking) until you take it along again. Pip stays with the garden.

| Robot | Coins | You need first | What it does |
|---|---|---|---|
| Glim | 60 | nothing | hovers beside you and lights your way in the evening |
| Pip | 150 | a garden and a level 2 home | picks what is ripe in your garden, also while you are away |
| Lug | 300 | a level 3 home | carries a second log: a delivery pays double and gives 2 village wood |
| Gust | 400 | a level 4 home | a flying bellows that blows you along: you walk a quarter faster |

- **Decided (Tina, 2026-12-22):** the store, whose eyes follow whoever stands in front of it; the prices of Pip and Lug and the home levels they need.
- **Decided (Tina, 2026-12-22):** Pip sows vegetables again from your own seeds. Without a seed the bed stays empty. Its crate has room for 12 vegetables and 6 fruits, so fruit never pushes vegetables out.
- **Decided (Tina, 2026-12-22):** a robot that helps you walk faster.
- **Decided (Tina, 2026-12-26):** you can detach robots. **Proposal:** how (a detached robot does nothing, nothing to pay).
- **Proposal:** the names, the price of Glim, and everything about Gust: a quarter faster, 400 coins, a level 4 home. Below 20 stamina it rests as well, so tired people are equally slow with or without it.
- Why 400: faster feet bring in up to about a fifth more from woodcutting, so on the way to the Manor (1,600 coins) Gust earns back roughly what it costs. It is a comfort, not a must.

## Tavern (Kettle & Keg)

- **Decided:** a bar where you spend money on drinks.
- Cider, hot kettle brew, garden soup, beer, vodka, tequila and pălincă, prices under [Stamina](#stamina).
- Fresh omelettes while the kitchen has eggs from the farm, see [The farm](#the-farm-cluck--cog).
- The first tap sells your harvest, fish and eggs, the next one opens the bar.

## Friends

- **Flowers (Decided):** pick up to 9 in the meadows, tap a friend to give them. They grow back after 5 minutes. No coins, just for fun.
- **Actions (Decided):** wave, cheer, dance, sit, bow, and speech bubbles of up to 60 characters. Walking ends sitting and dancing.
- **Chat:** everyone on the island reads it. You see what was said since your last login. A message is deleted once everyone who was here in the last 7 days has seen it, after 7 days at the latest.
- **Game updates (Decided, Tina, 2026-12-23):** when a new version is live, everyone who is playing gets one line in the chat, asking to reload. It never says what changed.
- **Friends list (Decided):** Go to (walk), Look (the camera follows them), Teleport. Watching is not secret: your friend gets a message and everyone sees 👀 over their head.

## Letters, help and hearts

- **Decided (Tina, 2026-12-26):** letters in a mailbox at every home, helping in a friend's garden while they are away, and friendship hearts that unlock something. Small games follow.
- **Proposal:** all numbers below.

| What | Number |
|---|---|
| A letter | up to 240 characters, 3 unread ones from you to the same friend |
| Present in a letter | up to 20 coins, 5 of one crop, or 1 spare shell |
| Watering a friend's bed | ripe a quarter of its time sooner, once for each harvest |
| Hearts 1 to 5 | 5, 15, 35, 70 and 120 points together |
| Most in one day | 12 points for each pair of friends |
| Points | watering a bed 1, giving flowers 1, a letter 2, treating a friend 3, a shell swap 3, a small game 3 |
| Three hearts | a scarf you share: both can wear it, the colour belongs to the two of you |
| Five hearts | golden stripes in the scarf |

- Only the owner of a mailbox can read what is in it. A red flag goes up while a letter waits. The last 20 opened letters are kept.
- Tap a growing bed in a friend's garden to water it, you go on with the next one by yourself. The friend is told who helped.
- Hearts never go down.

## Your villager (Decided)

- Pick a name and a villager, change both at any time. **Decided (Tina, 2026-12-22):** no two players share a name; capitals and extra spaces make no difference. Guests are remembered in the browser. An account restores your villager on another device.
- Your bag shows tools, wood, seeds, harvest and flowers.

## Getting around

- **Controls (Decided):** tap to walk, or use the keyboard like Second Life.
- **Speed:** about 3.4 m a second, 4.25 with Gust, slower uphill.
- **Places:** a list in four groups: Yours (home, garden, farm, field), Shops, Farms, Around the island. Walk there or teleport. **Decided (Tina, 2026-12-23):** what is yours comes first, and the hens' farm is called chicken farm.
- **Camera (Decided):** low and close behind you; views Behind, Shoulder, Front and Eyes; hold a finger on anything to look at it. Esc or ⟲ comes back.

## Time

- **Decided:** day and night pass slowly by themselves, the same for all friends. One island day is 48 real minutes, about 8 of them night (the length is Claude's pick).

## Why these numbers

- Estimate for a player who never pauses, 30 minutes a day: first home after 7 minutes, Pip on day 1, Lug on day 2, the Manor on day 5. With four friends the Manor takes about 6 days.
- Before 2026-12-22 everything was bought by day 3, and four friends earned about half as much each as one player alone.
- Fast crops pay more per minute but need you there. Slow crops pay more per visit.

---

# The bigger plan, partly built

Jobs, the castle, going inside, placing roads, clothes and lending coins are not in the game yet.

## The world

- **Decided:** Everyone lives on **one shared island**.
- **Decided:** Medieval era.
- **Decided:** The island is **big**, a real world to explore, not a small diorama tile. The test render was only a style sample.
- **Working size (Claude's pick, change any time):** about **320 x 240 m** of land, plus a beach ring and sea around it.
  - Walking speed about 3 m/s: one end of the island to the other about 2 min.
- **Decided:** Day and night pass slowly by themselves, the same for all friends. **Working length (Claude's pick, change any time):** one island day is 48 real minutes, about 8 of them night.
- **Decided:** Nothing symmetric. The island is lopsided and organic: irregular coast, bays, scattered features.
- **Decided:** No fixed plots and no pre-placed village. Players **build wherever they like**.
- **Decided:** No forest zone. Trees grow in **scattered natural clumps**. They used to regrow after cutting; since 2026-12-22 players plant them.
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

## Gathering

- **Decided:** Players can **cut trees and break rocks** to get materials for building.
- **Decided:** Resources work so that **a missing player doesn't block anything**. It just takes longer.
- **Proposal:** All gathered materials go into a **shared pool** that anyone can deliver to and build from. No role is required for progress.
- **Proposal:** Rocks grow back over time. Trees are planted by players (in the game).
- **Proposal:** Gathering is the free alternative to buying materials. Earn coins at a job, or collect wood and stone yourself.

## The castle (shared goal)

- **Decided:** The group builds **a castle (or something like it) together**.
- **Decided (Tina, 2026-12-23):** the castle is built next, and the gate comes first.
- **Proposal:** The castle grows in stages instead of being one finish line: gate, wall, great hall, tower. Each finished stage gives everyone something.
- **Proposal:** The game shows who delivered what, as a friendly thank-you board rather than a ranking.

### First part: the gate, Cog & Crown (in the game since 2026-12-24)

**Decided (Tina, 2026-12-23)**
- **It is a mystery** what is being built, and for whom. Until the end no task, tool, price tag, sign or banner gives it away.
- At **stage 4** a dragon flies in, circles around the building and falls asleep beside it. Why he came stays a mystery, so everyone keeps building.
- At the end the dragon **has found his home again**, and thanks everyone in the chat. If there is snow, it melts around him, up to a certain distance.
- Hints before he comes.
- The place (Tina, 2026-12-24): a ledge on the left shoulder of the mountain, high above the lake, with stairs up to it. It replaces the slope by the lake road.
- Prices and resources higher than in the first draft, also food, fish, eggs, dishes, shells or special finds. More stone than wood.
- Five stages that everybody can see, the building is animated, and players buy the tools each stage needs. Each stage has **10 to 35 tasks, drawn at random**.
- A tap on the building site shows the prices with a progress bar.
- What is needed comes as tasks in the chat, for a certain time. If nobody completes one, the next one comes and nothing bad happens. Players who were offline, and those with the game in an idle tab, see it too.

**Everything below is a Proposal** (the numbers are in `RULES.castle`)

| Stage | What you see | The story |
|---|---|---|
| 1 Foundations | two stone rings, stakes with a cord | a plan without a name lay on the beach |
| 2 Something round, something wide | the gateway stands | much too wide for a door |
| 3 Up and up | the scaffold, both towers | who would live here? |
| 4 A roof for whom? | roof, flag, banners without a sign on them | he comes flying from the sea, circles and falls asleep on the ledge |
| 5 The last pieces | the scaffold goes, the cog wheels turn | he wakes, flies up and lands on the gate, gets his crown, the name board appears and his steam lifts the gate |

- **Hints in stages 1 to 3:** every six minutes a shadow with wings glides over the island, from another side each time. Once, everyone finds a warm green scale as big as a plate beside a shell.
- **Snow:** asleep he keeps 6 m free, at home 26 m. It melts slowly outwards.
- **His two great moments** (arriving and coming home) play for everyone who is there. Whoever was away sees them on the next visit.

| Stage | Tool, bought once by each player | Build | Bring |
|---|---|---|---|
| 1 | Shovel, 15 coins | 130 stone | 40 eggs, 10 omelettes |
| 2 | Trowel, 25 coins | 170 stone | 60 fish of any kind, 2,000 coins |
| 3 | Pulley, 45 coins | 100 stone, 100 wood | 80 vegetables or fruits, 20 garden soups |
| 4 | Ladder, 60 coins | 50 stone, 100 wood | 25 wool |
| 5 | Oil can, 80 coins | 100 rounds of oiling the cogs | 40 shells (a special find counts as 5), 3,000 coins, 20 milk, 12 truffles |
| **All** | **225 coins** | **450 stone, 200 wood** | **5,000 coins**, the food, the wool and the shells |

**Tasks**
- When a stage begins, its 10 to 35 tasks share what the stage needs. More tasks means smaller ones, never more work.
- Three are open at a time, the same for everyone, for 8 hours each. Done early: the next one opens at once.
- Time is up: another one opens. The old one comes back later and keeps what was brought. Nothing is lost.
- You give any amount. What you gave doesn't come back.
- Nobody gets stuck: missing goods can be paid in coins, at twice the tavern's price. Not wood, stone or shells, everyone can get those. Dishes cost what they cost at the tavern.
- Estimate: 6 to 19 days for the whole gate if every task takes its full time, 12 on average. Faster when you play together.

**Building**
- The tool shop sells the tool of the stage that is being built, and the ones before. Only building needs it: whoever has no tool can still bring things.
- Stones for the site come from the quarry: it asks whom they are for. Up to 10 fit into your bag, they earn no coins. What is left over the village takes for 2 coins each.
- A round takes 8 seconds and lays up to 5 stones or 2 logs. It costs as much stamina as breaking a stone. Friends see you dig, lay stones, hoist, climb or oil, and the next part of the building rises with every task.

**Shells:** the ones the tide brings (Sea shells). A task takes only those you have twice or more: one of each kind always stays in your collection.

**Who sees it, and when:** the open tasks are pinned over the chat, and a new one shows as a message with a button. On your next login one message says what happened meanwhile and what is open. In an idle tab the title shows that there is news, and it is up to date when you come back. Nothing runs in the background: whoever asks first after the time is up moves the island on, as with the special finds.

**Not built yet, only an idea:** market day when he is home. Every day a trader at the gate pays half as much again for one kind of farm goods or harvest, up to 10 pieces for each player.

**The place, measured on the live island:** x -66, y 82, about 29 m up, 20 m above the lake road, looking west to the landing. Four flights of steps with lamps lead up from the road north of the lake; the banks beside them are too steep to walk. A low old wall runs along the edge. Behind the gate is a small yard, then the rock: later parts can grow up the mountain.

## Money

- **Decided:** Coins pay for **clothes, accessories, house stuff and building**.
- **Decided:** Players can **give and lend** money to each other.
- **Proposal:** Loans are written on a public notice board in the tavern: who owes whom and how much. The game doesn't force repayment. Friends sort it out.
- **Proposal:** If a player owns or works at the tavern, part of the drink money goes to them.

## Paused with the old village (since 2026-12-20)

These worked in the old village and are switched off while the island comes from Blender and the Studio. The code is kept.

- **Decided:** village square with the big tree and benches as a place to meet.
- **Decided:** Willow Lane, a district with 8 marked plots. Homes now stand anywhere there is room.
- **Decided:** hidden places show as ??? in Places with a Hint button. Find one once and it stays in Places. The cave, the lookout rock, the bridge and the fishing platform need new spots on the island.

---

# Proposals and open questions

## From the balance review (2026-12-22)

- **Dish of the day:** one crop pays double for the first 6 you sell.
- **Later home levels:** level 4 adds a bigger order, level 5 lets you host a feast.
- **Village projects:** everyone pays into one project at a time, priced per active player: Village well, Lantern walk, Market stop, Orchard picnic, fishing hut, then the castle. Each gives everyone something.

## Sea shells, the next step

- **Proposal:** whoever has sold all four collections earns a shell hat (the database already counts what you sold).

## Ideas

- Help a friend build: bring wood to their site so it finishes faster.
- Decorate your home: buy furniture with coins and place it inside.
- A friendship meter: gifts, drinks together and building together raise it.
- Districts with a name sign, so friends find each other's homes; a beach district later.
- More tools: pickaxe (stones), saw (planks), fishing rod upgrade.
- Cook fish at the hearth.

## Open questions

1. Can a poor player catch up quickly enough, so being poor stays fun?
2. Do day/night, weather and seasons come over from Island District?
3. What happens when someone owns a workplace: can they hire friends?
4. Is there a long-term end, or does the island simply keep growing?
