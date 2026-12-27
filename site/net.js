// Together: network layer.
// Online: Supabase (database functions for anything that moves coins or goods,
// Realtime broadcast for positions and actions, presence for who's here,
// database change feeds for trees, buildings and the storehouse).
// Offline (no network, or the artifact preview): the same rules, run locally and
// saved in this browser, so the game is always playable solo.
import { SHELL_BOOK } from './shellbook.js';
import { createClient } from './vendor/supabase.js';

export const SUPABASE_URL = 'https://roxfwtxfertonpfxecjl.supabase.co';
export const SUPABASE_KEY = 'sb_publishable_uD4TcjPM6eLIvRqMp9jgeg_CDOmf9CS';   // publishable: safe in the page
// wood: coins for one log of each tree (tree_pay in the database). An oak needs an axe.
export const RULES = { wood: { pine: 5, apple: 5, birch: 6, oak: 8 }, startCoins: 20, buildMs: 20 * 1000, flowerRegrowMs: 5 * 60 * 1000, bouquetMax: 9,
  // Stamina, 0 to 100. Same numbers as chop_cost, buy_drink and _stamina_now in the database. Below `tired` you walk slowly, without enough left you can't chop.
  // chop: what a tree or a stone costs you. sit: seconds from empty to full while you sit down or are away. sleep: the same in your own bed, by home level.
  stamina: { full: 100, tired: 20, slow: 0.55, chop: { pine: 3, apple: 3, birch: 3, oak: 4, stone: 4 }, sit: 360, sleep: [120, 100, 80, 60, 40] },
  drinks: {
    cider: { name: 'Cider', price: 2, gives: 20, what: 'Cold and fizzy, from the island apples' },
    kettle: { name: 'Hot kettle brew', price: 5, gives: 60, what: 'Spiced and steaming, wakes up tired arms' },
    soup: { name: 'Garden soup', price: 4, gives: 45, food: true, what: 'Whatever the gardens gave today, slowly cooked' },
    // menu: on sale once the database knows this menu (World.menu)
    beer: { name: 'Beer', price: 3, gives: 32, menu: 2, what: 'Golden, under a good hat of foam' },
    vodka: { name: 'Vodka', price: 6, gives: 68, menu: 2, strong: true, what: 'Clear as lake ice, in a small glass' },
    tequila: { name: 'Tequila', price: 7, gives: 78, menu: 2, strong: true, what: 'Sunny gold, with a slice of lime' },
    palinca: { name: 'Pălincă', price: 8, gives: 88, menu: 2, strong: true, what: 'Plum brandy from Transylvania, warms you to the toes' },
  },
  // a strong drink makes your feet unsteady for so many seconds, more of them for longer, up to `most`. For show only: nobody walks slower or anywhere else
  tipsy: { lasts: 40, most: 90 },
  // Cravings: now and then your villager fancies one of the dishes or company. first, every: until the first and the next one, lasts: then the bubble fades,
  // happy: so long you are happy when you got it, and chopping costs `less`. near: metres, so close counts as eating together. Same numbers as crave() and _glow in the database.
  craving: { first: 4 * 60, every: 20 * 60, lasts: 8 * 60, happy: 5 * 60, less: 1, near: 20 },
  // a cut tree stays a stump until somebody plants there. seeds: coins for one; growMs: from seed to tree; the last `keep` trees are protected;
  // ownMs: so long after it has grown only the planter may cut it. Same numbers in the planting migration.
  trees: { seeds: { pine: 1, apple: 1, birch: 2, oak: 3 }, growMs: 50 * 1000, keep: 10, ownMs: 5 * 60 * 1000 },
  // Clover, the robot that plants the stumps: everyone puts coins into one jar, it belongs to the whole island. workMs: gathering a seed and planting it.
  // It plants what stood there before, and its trees are free for everyone at once. Same numbers in the forester migration.
  forester: { name: 'Clover', price: 400, workMs: 60 * 1000 },
  // seconds: from the cast to the fish in your hands (Tina, 2026-12-22). bag: so many fish fit in. The same numbers as fish_kinds() and cast_line in the database.
  // cm: smallest and biggest, w: how often it bites, pay: coins at the tavern
  // nets: from the hut, one level after the other. brings: fewest and most fish with one cast, bag: what fits in your bag then, w: how often each kind bites
  // (without it: as with the rod). The same numbers as fish_nets(), _bites() and _fish_bag() in the database.
  fishing: { seconds: 10, bag: 12, nets: [
    { id: 'net', name: 'Fishing net', price: 40, brings: [2, 2], bag: 12, what: 'Two fish with every cast instead of one' },
    { id: 'shoalnet', name: 'Shoal net', price: 120, brings: [5, 15], bag: 24, w: { perch: 85, trout: 15 }, what: 'Wide and fine: 5 to 15 small fish at once. With a bag for 24' },
    { id: 'goldnet', name: 'Golden net', price: 350, brings: [2, 2], bag: 24, w: { perch: 12, trout: 23, carp: 25, pike: 30, 'golden fish': 10 }, what: 'Two fish with every cast. The golden one bites three times as often, pikes twice' },
  ], kinds: [
    { name: 'perch', cm: [14, 30], w: 32, pay: 1 },
    { name: 'trout', cm: [22, 45], w: 30, pay: 2 },
    { name: 'carp', cm: [30, 70], w: 22, pay: 2 },
    { name: 'pike', cm: [45, 95], w: 13, pay: 4 },
    { name: 'golden fish', cm: [10, 18], w: 3, pay: 12 },
  ] },
  // The farm: two farmers at most (`farmers`), each with a field of nine beds (like a garden, no robot) and `nests` nests. home: the level your own home needs first,
  // coins and wood: to become a farmer (half the coins come back). A nest holds one egg, eggMs: from one egg to the next,
  // pay: coins at the tavern, share: the farmer's coins for every omelette somebody else eats, awayDays: then somebody else may take over. Same numbers in the farm migration.
  farm: { name: 'The farm', farmers: 2, home: 2, coins: 120, wood: 25, nests: 6, eggMs: 60 * 1000, pay: 3, share: 2, awayDays: 7 },
  // The cow, pig and goat farm: one owner each, and one farm for each player, the hen farm counts too (Tina, 2026-12-23). home, awayDays: as at the hen farm.
  // coins and wood: the price (half the coins come back), good: what it makes, everyMs: from one to the next, most: so many wait there, pay: coins for one at the tavern.
  // The same numbers as pasture_kinds() in the animal farms migration.
  pastures: { home: 2, awayDays: 7, kinds: {
    cow: { name: 'cow farm', coins: 150, wood: 25, good: 'milk', most: 4, everyMs: 3 * 60 * 1000, pay: 9 },
    pig: { name: 'pig farm', coins: 180, wood: 25, good: 'truffle', most: 3, everyMs: 5 * 60 * 1000, pay: 16 },
    goat: { name: 'goat farm', coins: 120, wood: 25, good: 'wool', most: 5, everyMs: 2 * 60 * 1000, pay: 6 },
  } },
  // The farmers market: one of what the farms make, bought for coins. price: twice what the tavern pays, so buying and selling never earns anything.
  // The half that the tavern would pay goes to whoever runs that farm (not when you buy from your own). The same numbers as buy_goods in the market migration.
  market: { goods: {
    egg: { name: 'Fresh egg', price: 6, what: 'Laid this morning at Cluck & Cog' },
    milk: { name: 'Milk', price: 18, what: 'A full can from the cow farm' },
    truffle: { name: 'Truffle', price: 32, what: 'Dug up by the pigs' },
    wool: { name: 'Wool', price: 12, what: 'A soft bundle from the goat farm' },
  } },
  // Daily orders on the board at the square: one from each slot every day, the same for everyone, new ones at midnight UTC. A slot's pool goes round in order;
  // 8, 7 and 9 orders long, so the same three come back together only after 504 days. pay: coins. needs: [item, how many], or [item, how many, other item, how many]
  // when either will do (eggs: only farmers have them). Items: a crop, egg, fish (any kind), fish_<kind>, log_<tree>. Same lists as order_pool() in the orders migration.
  orders: [
    { pay: 15, pool: [                                        // small: a fishing rod and two hands are enough
      { who: 'The tavern cook', says: 'Soup day! Any fish will do.', needs: [['fish', 4]] },
      { who: 'The spoon carver', says: 'One log to carve, one trout for lunch.', needs: [['log_pine', 1], ['fish_trout', 1]] },
      { who: 'The tavern cat', says: 'Meow. Small ones, please.', needs: [['fish_perch', 2]] },
      { who: 'The baker', says: 'Birch burns best in my oven.', needs: [['log_birch', 1], ['fish', 2]] },
      { who: 'The boiler keeper', says: 'Two carp keep the water tank clean.', needs: [['fish_carp', 2]] },
      { who: 'The clockmaker', says: 'Apple wood for a cuckoo, a fish to keep it happy.', needs: [['log_apple', 1], ['fish', 1]] },
      { who: 'The net mender', says: 'I mend nets all day and never catch a thing.', needs: [['fish_trout', 2]] },
      { who: 'The tavern cook', says: 'One proud pike for the big plate.', needs: [['fish_pike', 1]] },
    ] },
    { pay: 30, pool: [                                        // garden: vegetables that are ripe within half an hour
      { who: 'The hat maker', says: 'My rabbits work hard. They want carrots.', needs: [['carrot', 5]] },
      { who: 'The gear cutter', says: 'I need spare cogs. Beets have some.', needs: [['beet', 3]] },
      { who: 'The coppersmith', says: 'Stew for the whole workshop.', needs: [['cabbage', 2], ['carrot', 1]] },
      { who: 'The lamplighter', says: 'My lamp is broken. Tomatoes glow too.', needs: [['tomato', 2]] },
      { who: 'The tavern cook', says: 'Red and orange, for a sunset salad.', needs: [['carrot', 3], ['beet', 2]] },
      { who: 'The bandmaster', says: 'The whistle player lost her whistle.', needs: [['corn', 1], ['carrot', 2]] },
      { who: 'The barrel maker', says: 'Winter comes, and I love sauerkraut.', needs: [['cabbage', 3]] },
    ] },
    { pay: 55, pool: [                                        // big: several things together, some take their time
      { who: 'The harbour master', says: 'Guests tonight! Something red, something fresh.', needs: [['tomato', 2], ['fish_trout', 2]] },
      { who: 'The boat builder', says: 'An oak keel, and supper for the crew.', needs: [['corn', 1], ['fish_perch', 3], ['log_oak', 1]] },
      { who: 'The storyteller', says: 'A pumpkin for a coach. The carp is the coachman.', needs: [['pumpkin', 1], ['fish_carp', 1]] },
      { who: 'The pastry cook', says: 'I bake a pie nobody has tried before.', needs: [['egg', 3, 'tomato', 1], ['beet', 3]] },
      { who: 'The inventor', says: 'I skipped lunch. For a week.', needs: [['burger', 1], ['carrot', 2]] },
      { who: 'The balloon pilot', says: 'A picnic basket, please. We leave at noon.', needs: [['egg', 4, 'corn', 1], ['fish', 4]] },
      { who: 'The castle dreamer', says: 'One beam for my castle, and soup for me.', needs: [['cabbage', 2], ['log_oak', 1], ['fish', 2]] },
      { who: 'The birthday baker', says: 'Cake for a friend! Hush, it is a secret.', needs: [['strawberry', 3, 'tomato', 1], ['egg', 2, 'carrot', 2], ['log_apple', 1]] },
      { who: 'The lantern keeper', says: 'A feast under the big tree.', needs: [['pumpkin', 1], ['corn', 1]] },
    ] },
  ],
  omelette: { name: 'Fresh omelette', price: 6, what: 'Golden, folded once, with herbs' },     // one egg from the farm, all your stamina back
  tools: { axe: { price: 8, name: 'Axe', what: 'Chop twice as fast, and cut oaks too' }, hammer: { price: 12, name: 'Hammer', what: 'You need it to build a home' } },
  // your home, level 1 to 5: what each step costs you (coins) and the village (wood, and stone from the quarry for the last two). Same numbers as home_costs in the database.
  // Robots ask for a home level: the numbers are `home` below, checked in garden_robot and buy_robot.
  homes: [
    { name: 'Hut', coins: 30, wood: 10, what: 'One room of old boards, patched where the wind got in' },
    { name: 'Cottage', coins: 90, wood: 20, what: 'Stone corners, a tiled roof and a real chimney' },
    { name: 'Timber house', coins: 250, wood: 40, what: 'A second floor and warm water from the tank' },
    { name: 'Stone house', coins: 700, wood: 80, stone: 40, what: 'More rooms in stone, a steam engine and a roof over the door' },
    { name: 'Manor', coins: 1600, wood: 140, stone: 80, what: 'A golden teapot, and one grand wonder on the roof or beside it' },
  ],
  // The quarry: everyone breaks stone for the village, and the two finest homes need it. seconds: for one stone, coins: for you. You go on by yourself until you
  // walk away or get too tired. pile: from so many stones on, each part of the stacks beside the rails can be seen. Same numbers as break_stone in the database.
  quarry: { name: 'Mole & Mallet', seconds: 8, coins: 2, pile: [1, 10, 25, 45, 70, 100] },
  // The castle, first part: the gate, built by everyone in five stages (Tina, 2026-12-23). Nobody knows what it will be or for whom until the last one is finished, so no text
  // that players can read before says castle, gate or dragon's home (secret: what it is called until then). When a stage begins, `tasks` (from, to) of them are
  // drawn at random and share what the stage needs; `open` of them at a time, for taskMs each. One that isn't done by then comes back later and keeps what was brought.
  // needs: item: [how many, weight: how many of the tasks are about it]. tool: each player buys it once, it is for building (BUILT); everything else is brought.
  // load: stones in one round of building, bag: stones you can carry for the castle, seconds: for a round. coin: instead of one of these, twice what the tavern pays
  // (dishes: their price there). The same numbers as castle_needs(), castle_tools(), castle_prices() and the castle functions in the database.
  castle: { name: 'Cog & Crown', secret: 'The mystery building', tasks: [10, 35], open: 3, taskMs: 8 * 60 * 60 * 1000, load: 5, bag: 10, seconds: 8, find: 5, point: 20, stages: [
    { name: 'Foundations', tool: 'shovel', needs: { stone: [130, 10], egg: [40, 6], omelette: [10, 3] } },
    { name: 'Something round, something wide', tool: 'trowel', needs: { stone: [170, 10], fish: [60, 6], coins: [2000, 4] } },
    { name: 'Up and up', tool: 'pulley', needs: { stone: [100, 6], wood: [100, 6], veg: [80, 5], soup: [20, 3] } },
    { name: 'A roof for whom?', tool: 'ladder', needs: { stone: [50, 3], wood: [100, 7], wool: [25, 4] } },
    { name: 'The last pieces', tool: 'oilcan', needs: { oil: [100, 6], shell: [40, 5], coins: [3000, 4], milk: [20, 3], truffle: [12, 2] } },
  ], tools: {
    shovel: { name: 'Shovel', price: 15, what: 'For digging the foundations' },
    trowel: { name: 'Trowel', price: 25, what: 'For the mortar between the stones' },
    pulley: { name: 'Pulley', price: 45, what: 'Lifts stones and beams up high' },
    ladder: { name: 'Ladder', price: 60, what: 'For working on the roof' },
    oilcan: { name: 'Oil can', price: 80, what: 'For cogs that have not turned in a very long time' },
  }, coin: { egg: 6, fish: 4, veg: 8, wool: 12, milk: 18, truffle: 32, omelette: 6, soup: 4, coins: 1 } },
  // the robots that follow you, from the robot store. Same prices as buy_robot in the database; logs: how many one delivery is worth, pace: how much faster you walk.
  robots: {
    glim: { name: 'Glim', price: 60, what: 'A clockwork firefly. Hovers beside you and lights your way in the evening' },
    lug: { name: 'Lug', price: 300, home: 3, logs: 2, what: 'A barrel on four legs. Trots behind you and carries a second log, so every delivery pays double' },
    gust: { name: 'Gust', price: 400, home: 4, pace: 1.25, what: 'A flying bellows. Blows you along from behind, so you walk a quarter faster. When you are tired, it rests too' },
  },
  // For show only, they make nobody stronger. Hats: bought once at the tailor, worn as often as you like. Models: tools/hats.py. Same prices as buy_hat in the database.
  hats: {
    beanie: { name: 'Bobble hat', price: 30, what: 'Warm wool in the colour of your outfit' },
    straw: { name: 'Sun hat', price: 50, what: 'Straw, a ribbon in your colour and two daisies' },
    acorn: { name: 'Acorn cap', price: 90, what: 'Fell from a very big oak' },
    mushroom: { name: 'Toadstool', price: 150, what: 'Dry feet, dry shoulders, dry everything' },
    teapot: { name: 'Teapot', price: 350, what: 'Copper, with a brass lid. Please do not pour' },
    inventor: { name: 'Inventor\'s top hat', price: 900, what: 'Goggles, a chimney and two gears that really turn' },
  },
  // Sold by the tailor, bought once, kept with the tools (buy_tool in the database). Without them you slip about on the frozen lake in your boots.
  // For show only too: shoes from the tailor. Models: tools/shoe_shop.py. Same prices as buy_shoes in the database.
  shoes: {
    clogs: { name: 'Tulip clogs', price: 25, what: 'Carved from one piece of wood. Everybody hears you coming' },
    bunnies: { name: 'Bunny slippers', price: 45, what: 'Soft and warm, with ears that flop. They are scared of foxes' },
    ducks: { name: 'Duck feet', price: 80, what: 'Webbed, with a cuff of yellow down. Puddles are no problem' },
    frogs: { name: 'Frog wellies', price: 140, what: 'Rubber boots that look back at you' },
    wings: { name: 'Winged boots', price: 320, what: 'Golden toes, in the colour of your outfit. They flap, but nobody has taken off yet' },
    steamers: { name: 'Steam boots', price: 850, what: 'A boiler on each heel, two chimneys and a gear that really turns' },
  },
  // Any pair will do. The cheapest skates worst, the dearest best (skill, see skating below), the ones between alike. Models: site/skates.js.
  skates: {
    spoons: { name: 'Soup spoons', price: 10, skill: 'clumsy', what: 'Two spoons and some string. Slow and wobbly, and every trick ends on your bottom' },
    trout: { name: 'Frozen trout', price: 25, what: 'Stiff as a board. Please do not let them thaw' },
    runners: { name: 'Curly runners', price: 60, what: 'Proper steel with a brass knob. The ones everybody knows' },
    swans: { name: 'Swan skates', price: 250, what: 'White feathers and golden blades. They look down on ducks' },
    royals: { name: 'Royal steamers', price: 900, skill: 'grand', what: 'Gold, rubies and a steam engine on every heel. The fastest on the ice, with the biggest tricks' },
  },
  // On the ice. fast: times your walking speed. grip: how hard you push off and turn. brake: how soon you stop gliding. Only in the game, nothing of it is in the database.
  skating: {
    boots: { fast: 0.8, grip: 3.2, brake: 1.1 },
    clumsy: { fast: 1.3, grip: 4, brake: 0.9 },
    normal: { fast: 1.9, grip: 6.5, brake: 0.5 },
    grand: { fast: 2.6, grip: 11, brake: 0.3 },
  },
  // Special things that turn up somewhere on the island, the same for everyone: one every six minutes, gone after ten. Whoever is there first has it.
  // Sell it at the tool shop (pay), or show one of each kind on the stand in front of your home, where friends see it. w: how often each kind comes, out of 100.
  // The same numbers as find_kinds() and _find_slots() in the finds migration. Models: tools/treasures.py.
  finds: { everyMs: 6 * 60 * 1000, lastsMs: 10 * 60 * 1000, kinds: {
    cog: { name: 'Lost cog', w: 30, pay: 3, what: 'Some machine is missing it' },
    key: { name: 'Brass key', w: 25, pay: 6, what: 'Nobody knows which door it opens' },
    spyglass: { name: 'Spyglass', w: 18, pay: 12, what: 'Good for looking out for more finds' },
    musicbox: { name: 'Music box', w: 13, pay: 25, what: 'Turn the crank and the bird turns too' },
    beetle: { name: 'Clockwork beetle', w: 8, pay: 50, what: 'It still ticks' },
    star: { name: 'Fallen star', w: 6, pay: 100, what: 'Somebody caught it in a lantern' },
  } },
  // Sea shells: every tide brings `each` to another stretch of beach, your own ones (site/shells.json has the kinds and how rare they are). Same numbers as _tide() and _shell_at() in the shells migration.
  // The collection you picked (`first`, until you pick one) makes up half of them, from the next tide on. The tailor pays `pay` for a spare one and `full` for a whole collection. At most `offers` swaps open.
  shells: { everyMs: 12 * 60 * 1000, each: 10, first: 'storybook', pay: { common: 1, special: 2, rare: 8 }, full: 300, offers: 3 },
  // Paint for your home, paid each time; the first colour comes back for free. home: from this level on (a hut has no tiled roof). Same numbers and names as paint_home.
  paint: { door: { name: 'Door and shutters', price: 25, home: 1 }, roof: { name: 'Roof', price: 75, home: 2 },
    colors: { teal: '#2c8a86', sky: '#5a93cf', plum: '#80498f', rose: '#dc7391', berry: '#b32f45', honey: '#e2a02c', moss: '#6f8f30', slate: '#566273' } },
  // Hearts between two friends: points from which each heart is full, and at most `day` points a day (UTC). for: what counts. scarf: hearts for the scarf you share, gold: for golden stripes on it.
  // The same numbers as _befriend, friend_deed, wear_scarf and the functions that call _befriend in the database.
  hearts: { points: [5, 15, 35, 70, 120], day: 12, for: { water: 1, flowers: 1, letter: 2, treat: 3, swap: 3, game: 3 }, scarf: 3, gold: 5 },
  // Letters for the mailbox in front of every home: how long, how many of yours may wait unread at one friend, and the biggest present of each kind. Same numbers as send_letter.
  letters: { long: 240, wait: 3, coins: 20, crop: 5, shell: 1 },
  // your garden: six vegetable beds and three fruit beds. Same numbers as crops() and the garden functions in the database.
  // The greenhouse sells the plot and the seeds (shed: what you bought there and still have to plant or place). wood: for the fence, from the village.
  garden: { coins: 20, wood: 5, crate: 18, crateVeg: 12, crateFruit: 6, robot: { name: 'Pip', price: 150, home: 2 },
    // seed: coins per bed at the greenhouse, pay: coins at the tavern, minutes: until ripe. Fruit stays and grows again, vegetables are sown anew.
    // thieves take only part of a crop: this many ripe beds of a kind stay with the owner, more for what sells for more ([pay from, beds that stay], the first that fits). Same as _beds_left.
    leave: [[20, 3], [10, 2], [0, 1]],
    // friends can water what grows, every bed once for each harvest: it is ripe this part of its time sooner. Same as garden_water.
    water: 0.25,
    crops: {
      carrot: { name: 'Carrots', seed: 1, pay: 3, minutes: 3, what: 'Plain, honest and quick' },
      beet: { name: 'Gear beets', seed: 2, pay: 5, minutes: 6, what: 'Every root wears a brass cog' },
      cabbage: { name: 'Copper cabbages', seed: 2, pay: 7, minutes: 10, what: 'Hearts wrapped in beaten copper' },
      tomato: { name: 'Lantern tomatoes', seed: 3, pay: 10, minutes: 15, what: 'They glow in the evening' },
      corn: { name: 'Whistle corn', seed: 4, pay: 14, minutes: 25, what: 'A tiny brass whistle on every cob' },
      pumpkin: { name: 'Boiler pumpkins', seed: 6, pay: 22, minutes: 45, what: 'Mind the pressure valve' },
      burger: { name: 'Burger bush', seed: 8, pay: 28, minutes: 60, what: 'Nobody knows how. Extra cheese, no weeding' },
      strawberry: { name: 'Strawberries', seed: 10, pay: 4, minutes: 10, fruit: true, what: 'A tower of three half barrels' },
      apple: { name: 'Clockwork apples', seed: 20, pay: 8, minutes: 20, fruit: true, what: 'Wind the stalk before you bite' },
      grape: { name: 'Glow grapes', seed: 30, pay: 14, minutes: 40, fruit: true, what: 'They climb a copper pipe and shine at night' },
    } } };
// What stands where tree `c` (WORLD.cut) was cut: 'stump', 'growing' or 'tree'. at: when it is a tree again, null: a stump until someone plants
export const treeState = (c, now = Date.now()) => (!c || (c.at != null && c.at <= now) ? 'tree' : c.by ? 'growing' : 'stump');
// The same count as forest() in the database. world.standing (set by site/main.js): the numbers of all trees that did not make room for a building
function countTrees(world) {
  if (!world.standing) return null;
  const all = world.standing().map(tree => world.cut.get(tree)), n = (state) => all.filter(c => treeState(c) === state).length, left = n('tree');
  return { left, free: left - all.filter(c => treeState(c) === 'tree' && treeOwner(c)).length, growing: n('growing'), stumps: n('stump'), open: false };
}
// ---- special finds. A find's number says when it turned up: number * everyMs
export const findSlots = (now = Date.now()) => { const { everyMs, lastsMs } = RULES.finds, last = Math.floor(now / everyMs), out = []; for (let s = last; s * everyMs + lastsMs > now; s--) out.push(s); return out; };
export const findWorth = (finds) => Object.entries(finds || {}).reduce((sum, [kind, n]) => sum + n * (RULES.finds.kinds[kind]?.pay || 0), 0);
export const seeded = (s) => () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };      // the same numbers on every screen
const kindOfFind = (slot) => { let r = seeded(slot)() * 100; return Object.entries(RULES.finds.kinds).find(([, k]) => (r -= k.w) < 0)[0]; };       // solo only, online the database draws it
export const shellsOf = (of) => Object.keys(SHELL_BOOK.kinds).filter(k => SHELL_BOOK.kinds[k].of === of);
// what the tailor pays for every shell you have more than once
export const spareShells = (bag) => Object.entries(bag ?? {}).filter(([k, n]) => n > 1 && SHELL_BOOK.kinds[k]).reduce((o, [k, n]) => ({ n: o.n + n - 1, worth: o.worth + (n - 1) * RULES.shells.pay[SHELL_BOOK.kinds[k].rare] }), { n: 0, worth: 0 });
const kindOfShell = (id, tide, i, pick) => {                 // solo only, online the database draws it
  const random = seeded([...`${id}:${tide}:${i}`].reduce((h, c) => Math.imul(h ^ c.charCodeAt(0), 16777619), 2166136261)), kinds = Object.entries(SHELL_BOOK.kinds);
  let r = random() * 100; const rare = Object.entries(SHELL_BOOK.chances).find(([, w]) => (r -= w) < 0)?.[0], others = Object.keys(SHELL_BOOK.collections).filter(o => o !== pick), from = random() < 0.5 ? pick : others[Math.floor(random() * others.length)], of = kinds.filter(([, k]) => k.rare === rare && k.of === from);
  return of[Math.floor(random() * of.length)]?.[0];
};
const NO_SHELLS = () => /[?&]demo/.test(location.search) && !/[?&]demo=(shells|castle)/.test(location.search);
const NO_FINDS = () => /[?&]demo/.test(location.search) && !/[?&]demo=finds/.test(location.search);          // the other test modes stay as they are
// ---- the castle. BUILT: with a tool and your hands, everything else is brought. DISHES: bought at the tavern for the builders
export const BUILT = ['stone', 'wood', 'oil'], DISHES = ['omelette', 'soup'];
// shells for the builders: only the ones you have twice, one of each kind stays in your collection
export const castleOver = (c) => !!c && c.stage > RULES.castle.stages.length;
// how many of an item you have with you, for a task of the castle
export const castleHas = (me, item) => (item === 'stone' ? me.stones : item === 'wood' ? (me.carrying === 'wood' ? logsOf(me) : 0) : item === 'egg' ? me.eggs : item === 'fish' ? me.fish.length : item === 'veg' ? countOf(me.basket)
  : item === 'shell' ? spareShells(me.shells).n : item === 'coins' ? me.coins : DISHES.includes(item) ? Math.floor(me.coins / RULES.castle.coin[item]) : item === 'oil' ? 1 : me.goods[item]) || 0;
// the tasks of a stage, the same way as _castle_draw: every item gets one, then each further one goes to the item with the fewest for its weight
export function drawTasks(stage, count, random = Math.random) {
  const needs = Object.entries(RULES.castle.stages[stage - 1].needs).map(([item, [need, w]]) => ({ item, need, w, k: 1 })), out = [];
  for (let n = needs.length; n < count; n++) needs.filter(o => o.k < o.need).sort((a, b) => b.w / (b.k + 1) - a.w / (a.k + 1) || (a.item < b.item ? -1 : 1))[0].k++;
  for (const { item, need, k } of needs) for (let i = 1; i <= k; i++) out.push({ item, need: Math.floor(need * i / k) - Math.floor(need * (i - 1) / k), got: 0, endsAt: null });
  for (let i = out.length - 1; i > 0; i--) { const j = Math.floor(random() * (i + 1)); [out[i], out[j]] = [out[j], out[i]]; }
  return out.map((t, i) => ({ nr: stage * 100 + i, place: i, ...t }));
}
export const FORESTER = 'forester';                    // `by` of a tree the forester planted
// whoever planted a tree cuts it first. Returns the planter while that lasts
export const treeOwner = (c, now = Date.now()) => (c?.by && c.by !== FORESTER && c.at + RULES.trees.ownMs > now ? c.by : null);
export const payOf = (me) => (RULES.wood[me.log] ?? RULES.wood.pine) * logsOf(me);         // coins for the log in your hands
// me.robots are the ones with you (only they do anything), me.parked the ones you detached
function moveRobot(me, robot, on) {
  const from = on ? 'parked' : 'robots', to = on ? 'robots' : 'parked';
  me[from] = me[from].filter(r => r !== robot); me[to] = [...me[to], robot];
}
export const logsOf = (me) => (me.robots?.includes('lug') ? RULES.robots.lug.logs : 1);     // logs in one delivery
// how fast someone walks, 1 is normal: Gust helps while you are fresh, tired people are slow with or without it
export const paceOf = (robots, tired) => (tired ? RULES.stamina.slow : Array.isArray(robots) && robots.includes('gust') ? RULES.robots.gust.pace : 1);
export const VEG_BEDS = 6;                          // beds 0 to 5 are for vegetables, 6 to 8 for fruit
export const countOf = (basket) => Object.values(basket || {}).reduce((sum, n) => sum + n, 0);
export const worthOf = (basket) => Object.entries(basket || {}).reduce((sum, [crop, n]) => sum + n * (RULES.garden.crops[crop]?.pay || 0), 0);
export const fishPay = (name) => RULES.fishing.kinds.find(k => k.name === name)?.pay || 0;
export const fishWorth = (fish) => (fish || []).reduce((sum, f) => sum + fishPay(f.name), 0);
// eggs waiting in the nests. Egg number `taken` is the oldest one, and egg n always lies in the farmer's nest n % nests, so everyone sees the same nests full.
export const eggsLaid = (farm, now = Date.now()) => (farm?.owner ? Math.max(0, Math.min(RULES.farm.nests, Math.floor((now - farm.laidAt) / RULES.farm.eggMs))) : 0);
const freshFarms = () => Array.from({ length: RULES.farm.farmers }, (_, i) => ({ id: i + 1, owner: null, beds: Array(9).fill(null), laidAt: 0, taken: 0, kitchen: 0, jar: 0, rev: 0 }));
export const farmRefund = Math.floor(RULES.farm.coins / 2);
const toFarm = (r) => ({ id: r.id, owner: r.owner, beds: r.beds, laidAt: Number(r.laid_at), taken: r.taken, kitchen: r.kitchen, jar: r.jar, rev: r.rev });
// The cow, pig and goat farm: what waits there for its owner, what a good pays, what you carry
const KINDS = RULES.pastures.kinds, ONE_FARM = 'You have a farm already. One is all a farmer can manage.';
export const goodsWaiting = (p, now = Date.now()) => (p?.owner ? Math.max(0, Math.min(KINDS[p.id].most, Math.floor((now - p.madeAt) / KINDS[p.id].everyMs))) : 0);
export const pastureOf = (good) => Object.values(KINDS).find(k => k.good === good);
export const goodsPay = (goods) => Object.entries(goods || {}).reduce((sum, [good, n]) => sum + n * (pastureOf(good)?.pay || 0), 0);
export const pastureRefund = (id) => Math.floor(KINDS[id].coins / 2);
const freshPastures = () => Object.keys(KINDS).map(id => ({ id, owner: null, madeAt: 0, rev: 0 }));
const toPasture = (r) => ({ id: r.id, owner: r.owner, madeAt: Number(r.made_at), rev: r.rev });
export const netsOf = (me) => RULES.fishing.nets.filter(n => me?.tools?.includes(n.id));                  // yours, the best one last
export const fishBag = (me) => netsOf(me).reduce((most, n) => Math.max(most, n.bag), RULES.fishing.bag);
export function pickFish(rnd = Math.random, w = null) {      // w: a net's own chances
  const kinds = RULES.fishing.kinds.map(k => (w ? { ...k, w: w[k.name] ?? 0 } : k)).filter(k => k.w);
  let r = rnd() * kinds.reduce((a, f) => a + f.w, 0), i = 0;
  while (i < kinds.length - 1 && (r -= kinds[i].w) >= 0) i++;
  const { name, cm: [a, b] } = kinds[i];
  return { name, size: Math.round(a + rnd() * (b - a)) };
}
// ---- daily orders. The same rules as my_orders, fill_order, _set_aside and the three sell functions in the database.
const DAY_MS = 24 * 60 * 60 * 1000;
export const orderDay = (now = Date.now()) => Math.floor(now / DAY_MS);
export const ordersOf = (day) => RULES.orders.map(({ pay, pool }, slot) => ({ slot, pay, ...pool[day % pool.length] }));
export function countItem(me, item) {              // how many of it you have with you
  const [kind, what] = item.split('_');
  if (kind === 'fish') return me.fish.filter(f => !what || f.name === what).length;
  if (kind === 'log') return me.carrying === 'wood' && me.log === what ? 1 : 0;
  return item === 'egg' ? me.eggs || 0 : me.basket[item] || 0;
}
// what you would hand in for one line of an order: [item, how many], or null while something is missing
export const lineFrom = (me, [a, n, b, m]) => (countItem(me, a) >= n ? [a, n] : b && countItem(me, b) >= m ? [b, m] : null);
export const canFill = (me, order) => !order.done && order.needs.every(line => lineFrom(me, line));
// your goods in two parts, those that `want` ({ item: how many }) asks for and the rest. Any fish will do: then the cheapest ones go first.
export function setAside(me, want) {
  const kept = { basket: {}, fish: [], eggs: Math.min(me.eggs || 0, want.egg || 0) }, rest = { basket: {}, fish: [], eggs: (me.eggs || 0) - kept.eggs };
  for (const [crop, n] of Object.entries(me.basket)) { const k = Math.min(n, want[crop] || 0); if (k) kept.basket[crop] = k; if (n > k) rest.basket[crop] = n - k; }
  const left = { ...want }, keep = new Set(), cheap = me.fish.map((f, i) => i).sort((a, b) => fishPay(me.fish[a].name) - fishPay(me.fish[b].name) || a - b);
  for (const i of me.fish.keys()) { const key = 'fish_' + me.fish[i].name; if (left[key] > 0) { left[key]--; keep.add(i); } }
  for (const i of cheap) if (left.fish > 0 && !keep.has(i)) { left.fish--; keep.add(i); }
  me.fish.forEach((f, i) => (keep.has(i) ? kept : rest).fish.push(f));
  return { kept, rest };
}
export const goodsWorth = (g) => worthOf(g.basket) + fishWorth(g.fish) + (g.eggs || 0) * RULES.farm.pay;
export const gardenRefund = (g) => Math.floor(RULES.garden.coins / 2) + (g.robotAt ? Math.floor(RULES.garden.robot.price / 2) : 0);
export const ripeAt = (bed) => bed.at + RULES.garden.crops[bed.crop].minutes * 60000;
// A friend's garden: how many ripe beds of this crop always stay with the owner, and whether there is one more to take
export const bedsLeft = (crop) => RULES.garden.leave.find(([pay]) => RULES.garden.crops[crop].pay >= pay)[1];
export const canSteal = (g, crop, now = Date.now()) => g.beds.filter(b => b?.crop === crop && ripeAt(b) <= now).length > bedsLeft(crop);
export const stealLimit = (crop) => (bedsLeft(crop) > 1 ? `The last ${bedsLeft(crop)} ripe beds of this stay with the owner` : 'The last ripe bed of this stays with the owner');
const put = (basket, crop, n = 1) => ({ ...basket, [crop]: (basket[crop] || 0) + n });
const take = (shed, item, n = 1) => { const { [item]: had = 0, ...rest } = shed; return had > n ? { ...rest, [item]: had - n } : rest; };
// watered already for the harvest that grows now?
export const isWet = (bed) => bed?.wet != null && bed.wet === bed.n;
// ---- hearts. How many are full, and how far the next one is (0 to 1)
export const heartsOf = (points) => RULES.hearts.points.filter(p => points >= p).length;
// The scarf two friends share: a colour worked out from both ids, so both see the same, and golden stripes with five hearts. [colour, gold] is what goes to everyone.
export const SCARVES = 8;
export function scarfOf(a, b, points) {
  let n = 2166136261;
  for (const c of [a, b].sort().join(':')) n = Math.imul(n ^ c.charCodeAt(0), 16777619);
  return [((n ^ (n >>> 13)) >>> 0) % SCARVES, heartsOf(points) >= RULES.hearts.gold ? 1 : 0];
}
export const seedText = (n, crop) => `${n} ${RULES.garden.crops[crop].fruit ? 'plant' : 'seed'}${n > 1 ? 's' : ''}`;
const isFruit = (crop) => !!RULES.garden.crops[crop]?.fruit;
// how much room the crate has left: vegetables and fruit have their own part, so fruit never pushes vegetables out
export function crateRoom(crate) {
  const fruit = Object.entries(crate).reduce((n, [crop, k]) => n + (isFruit(crop) ? k : 0), 0);
  return { veg: RULES.garden.crateVeg - countOf(crate) + fruit, fruit: RULES.garden.crateFruit - fruit };
}
// your seeds: the robot takes vegetable seeds from the same shed, so with a robot they are kept with the garden
export const shedOf = (me, g) => (g?.robotAt ? { ...me.shed, ...tend(g).seeds } : me.shed);
// What the robot has done up to now: it picks whatever was ripe first, until that part of the crate is full.
// It sows a vegetable again if there is a seed for it, else the bed stays empty. Fruit grows again by itself.
// Same rules as _tend in the database, so every screen shows the same without asking.
export function tend(g, now = Date.now()) {
  if (!g.robotAt) return g;
  const out = { ...g, seeds: g.seeds ?? {}, beds: g.beds.slice() };
  for (;;) {
    const room = crateRoom(out.crate);
    let first = null;
    out.beds.forEach((bed, i) => { if (bed && room[isFruit(bed.crop) ? 'fruit' : 'veg'] > 0) { const at = Math.max(ripeAt(bed), g.robotAt); if (at <= now && (!first || at < first.at)) first = { i, at }; } });
    if (!first) break;
    const bed = out.beds[first.i];
    out.crate = put(out.crate, bed.crop);
    const seed = isFruit(bed.crop) || out.seeds[bed.crop] > 0;
    if (seed && !isFruit(bed.crop)) out.seeds = take(out.seeds, bed.crop);
    out.beds[first.i] = seed ? { ...bed, at: first.at, n: bed.n + 1 } : null;
  }
  return out;
}
export const toGarden = (r) => ({ id: r.id, owner: r.owner, x: r.x, y: r.y, yaw: r.yaw, beds: r.beds, crate: r.crate, seeds: r.seeds ?? {}, robotAt: r.robot_at == null ? null : Number(r.robot_at), rev: r.rev });
// half of all the coins you put into a home come back when you take it down
const priceUpTo = (level) => RULES.homes.slice(0, level).reduce((sum, h) => sum + h.coins, 0);
export const homeRefund = (b) => Math.floor((b.paid ?? priceUpTo(b.level)) / 2);
export const toBuilding = (r) => ({ ...r, level: r.level ?? 1, doneAt: Date.parse(r.done_at) });

const store = {
  get(k, d = null) { try { const v = localStorage.getItem('together.' + k); return v == null ? d : JSON.parse(v); } catch { return d; } },
  set(k, v) { try { localStorage.setItem('together.' + k, JSON.stringify(v)); } catch { /* storage off: fine */ } },
};
const rid = (n) => Array.from(crypto.getRandomValues(new Uint8Array(n)), b => b.toString(16).padStart(2, '0')).join('');

function withTimeout(p, ms) {
  return Promise.race([p, new Promise((_, rej) => setTimeout(() => rej(new Error('timeout')), ms))]);
}

class Emitter {
  constructor() { this.h = {}; }
  on(e, f) { (this.h[e] ||= []).push(f); return this; }
  emit(e, ...a) { (this.h[e] || []).forEach(f => f(...a)); }
}

// ---------------------------------------------------------------- stamina, the same for both worlds
// me.stamina is what you had at me.staminaAt; resting (me.rest: 'sit' or 'sleep') adds to it with time, so nothing has to run in the background.
// me.stamina is null on a database without stamina: then nobody ever gets tired.
export const chopCost = (wood) => RULES.stamina.chop[wood] ?? RULES.stamina.chop.pine;
class World extends Emitter {
  // ---- who is who: the names on the signs in front of homes and gardens, also of friends who are not here now
  names = new Map();                  // player id -> name
  nameOf(id) { return (id === this.id && this.me?.name) || this.names.get(id) || null; }
  heard(id, name) { if (id && name && this.names.get(id) !== name) { this.names.set(id, name); this.emit('named', id); } }
  sleepLevel() {                      // the home you can sleep in: while the builders are busy it is the level before. 0: no bed yet
    const b = this.buildings.find(o => o.owner === this.id && o.kind === 'home');
    return b ? b.level - (b.doneAt > Date.now() ? 1 : 0) : 0;
  }
  fillSeconds(rest = this.me.rest) { return rest === 'sit' ? RULES.stamina.sit : rest === 'sleep' && this.sleepLevel() ? RULES.stamina.sleep[this.sleepLevel() - 1] : Infinity; }
  get stamina() {
    const { me } = this;
    if (me?.stamina == null) return null;
    return Math.min(RULES.stamina.full, me.stamina + (Date.now() - me.staminaAt) / 1000 * RULES.stamina.full / this.fillSeconds());
  }
  // ---- friends. friends: [{ id, name, points, today }], the closest first; null on a database without hearts, and when you play alone. me.scarf: the friend whose scarf you wear
  friends = null;
  friend(id) { return this.friends?.find(f => f.id === id) ?? null; }
  get scarf() { const f = this.friend(this.me?.scarf); return f ? scarfOf(this.id, f.id, f.points) : null; }
  setFriends({ friends, scarf }) { const old = this.friends; this.friends = friends; this.me.scarf = scarf ?? null; for (const f of friends) this.heard(f.id, f.name); this.emit('friends', friends, old); }
  // letters in your mailbox: [{ id, from, name, at, opened, body, gift: { kind, item, n } }], closed ones first and without what is in them; null on a database without letters
  letters = null;
  get unread() { return (this.letters ?? []).filter(l => !l.opened).length; }
  setLetters(list) { this.letters = list; this.emit('letters', list); }
  // ---- special finds. finds: what lies on the island now, [{ slot, kind, until }]; null on a database without them. me.finds: { kind: how many } in your bag; shown on a home: the kinds on its stand
  finds = null;
  myHome() { return this.buildings.find(b => b.owner === this.id && b.kind === 'home') ?? null; }
  showStand(shown) { const b = this.myHome(); if (b) { b.shown = shown; this.emit('shown', b); } }
  setFinds(list) { this.finds = list; this.emit('finds', list); }
  // ---- the castle: { stage, rev, count, done, tasks: [{ nr, item, need, got, endsAt }] (the open ones), items: { item: [got, need] } of the stage, helpers }, null on a database
  // without it. me.stones: in your bag, undefined without a castle.
  castle = null;
  setCastle(next) { const old = this.castle; if (old && next && old.rev > next.rev) return; this.castle = next; this.emit('castle', next, old); }
  // ---- sea shells. shells: what this tide brought you, { tide, until, kinds: ten of them, taken: a bit for each one you have picked up }; null on a database without them. me.shells: { kind: how many } in your bag
  shells = null;
  // me.shellPick: the collection you want to find, me.shellSold: { collection: how often you sold it full }; both undefined on a database with one collection only
  // swaps: what is on offer, [{ id, owner, name, give, want }]; null on a database without swaps, and when you play alone. swapsDone: your own ones a friend took and you have not heard of yet
  swaps = null; swapsDone = [];
  setSwaps(open, done = []) { this.swaps = open; this.swapsDone = done; this.emit('swaps', open, done); }
  setShells(next) { const news = next && next.tide !== this.shells?.tide; this.shells = next; this.emit('shells', next, news); }
  setForester(next) { const old = this.forester; this.forester = next; this.emit('forester', next, old); }
  setStamina(value, rest = this.me.rest ?? null) { Object.assign(this.me, { stamina: value == null ? null : Math.max(0, Math.min(RULES.stamina.full, value)), staminaAt: Date.now(), rest }); }
  get tired() { return this.stamina != null && this.stamina < RULES.stamina.tired; }
  get farm() { return this.farms?.find(f => f.owner === this.id) ?? null; }                      // your place at the farm; null: you are no farmer
  get pasture() { return this.pastures?.find(p => p.owner === this.id) ?? null; }              // your cow, pig or goat farm. WORLD.pastures is null on a database that doesn't sell them
  get kitchen() { return (this.farms ?? []).reduce((n, f) => n + f.kitchen, 0); }               // eggs the tavern can cook
  canChop(wood) { return this.stamina == null || this.stamina >= this.costOf(wood); }
  costOf(wood) { return chopCost(wood) - (this.happy ? RULES.craving.less : 0); }
  // ---- cravings. me.craving: { what, until } or null, what: a dish or 'company'; me.craveNext: when the next one comes, undefined on a database without cravings
  get craving() { return this.me?.craving && this.me.craving.until > Date.now() ? this.me.craving.what : null; }
  get happy() { return (this.me?.happyUntil ?? 0) > Date.now(); }
  company = () => [];                 // who else is here: [{ id, name, d: metres }], set by site/main.js
  // which menu the tavern has: 1 cider, brew, soup and omelettes, 2 also beer, vodka, tequila and pălincă. The database says it in crave()
  get menu() { return this.me?.menu ?? 1; }
  // is it time to ask crave() again? A craving begins or ends, or the omelettes ran out
  get craveDue() {
    const { me } = this;
    if (me?.craveNext == null) return false;
    return me.craving ? me.craving.until <= Date.now() || (me.craving.what === 'omelette' && !this.kitchen) : me.craveNext <= Date.now() && !this.happy;
  }
  keepCraving({ what, left, next, happy, menu }) {        // seconds from now
    const now = Date.now();
    if (menu) this.me.menu = menu;
    Object.assign(this.me, { craving: what ? { what, until: now + left * 1000 } : null, craveNext: now + next * 1000, happyUntil: now + happy * 1000 });
  }
  // ---- daily orders. me.orders: the day you last handed something in and which slots are done; null on a database without orders, then there are none
  get orders() {                      // { list: today's three orders with `done`, left: milliseconds until the next ones }
    const o = this.me?.orders;
    if (!o) return null;
    const now = Date.now() + (o.skew || 0), day = orderDay(now);
    return { day, left: (day + 1) * DAY_MS - now, list: ordersOf(day).map(order => ({ ...order, done: o.day === day && o.done.includes(order.slot) })) };
  }
  goods() {                           // { kept: what today's open orders still need, the tavern leaves it in your bag; rest: what it buys }
    const want = {};
    for (const { done, needs } of this.orders?.list ?? []) if (!done) for (const [a, n, b, m] of needs) { want[a] = (want[a] || 0) + n; if (b) want[b] = (want[b] || 0) + m; }
    return setAside(this.me, want);
  }
}

// ---------------------------------------------------------------- shared shape
// world: { online, village: {wood}, cut: Map(tree -> {at, wood, by}: see treeState; wood and by: what was planted, by whom), forest: {left, free, growing, stumps, open}, buildings: [{id, owner, kind, level, x, y, yaw, doneAt}] }
export async function loadWorld() {
  const id = store.get('id') || rid(8), secret = store.get('secret') || rid(16);
  store.set('id', id); store.set('secret', secret);
  if (/[?&]demo=homes?\b/.test(location.search)) return new TrialWorld(id, secret, 'trying out homes');
  if (/[?&]demo=garden(test)?\b/.test(location.search)) {
    for (const c of Object.values(RULES.garden.crops)) c.minutes /= 20;       // everything grows 20 times faster
    return new TrialWorld(id, secret, 'trying out gardens');
  }
  if (/[?&]demo=thief(test)?\b/.test(location.search)) return new TrialWorld(id, secret, 'trying out garden thieves');
  if (/[?&]demo=pals(test)?\b/.test(location.search)) return new TrialWorld(id, secret, 'trying out letters and hearts');
  if (/[?&]demo=plant(test)?\b/.test(location.search)) return new TrialWorld(id, secret, 'trying out planting');
  if (/[?&]demo=clover(test)?\b/.test(location.search)) return new TrialWorld(id, secret, 'trying out the forester');
  if (/[?&]demo=fish(test)?\b/.test(location.search)) return new TrialWorld(id, secret, 'trying out fishing');
  if (/[?&]demo=robots(test)?\b/.test(location.search)) return new TrialWorld(id, secret, 'trying out robots');
  if (/[?&]demo=orders(test)?\b/.test(location.search)) return new TrialWorld(id, secret, 'trying out the daily orders');
  if (/[?&]demo=skate(test)?\b/.test(location.search)) return new TrialWorld(id, secret, 'trying out the ice');
  if (/[?&]demo=(dress|manners)(test)?\b/.test(location.search)) return new TrialWorld(id, secret, 'trying out hats and paint');
  if (/[?&]demo=farm(test)?\b/.test(location.search)) {
    for (const c of Object.values(RULES.garden.crops)) c.minutes /= 20;       // like the garden
    return new TrialWorld(id, secret, 'trying out the farm');
  }
  if (/[?&]demo=animals(test)?\b/.test(location.search)) {
    if (!/demo=animalstest/.test(location.search)) for (const k of Object.values(RULES.pastures.kinds)) k.everyMs /= 20;
    return new TrialWorld(id, secret, 'trying out the animal farms');
  }
  if (/[?&]demo=crave(test)?\b/.test(location.search)) return new TrialWorld(id, secret, 'trying out cravings');
  if (/[?&]demo=castle(test)?\b/.test(location.search)) return new TrialWorld(id, secret, 'trying out the castle');
  if (/[?&]demo=quarry(test)?\b/.test(location.search)) return new TrialWorld(id, secret, 'trying out the quarry');
  if (/[?&]demo=finds(test)?\b/.test(location.search)) { RULES.finds.everyMs /= 12; RULES.finds.lastsMs /= 4; return new TrialWorld(id, secret, 'trying out special finds'); }      // one every half minute
  if (/[?&]demo=shells(test)?\b/.test(location.search)) { RULES.shells.everyMs /= 6; return new TrialWorld(id, secret, 'trying out sea shells'); }      // a tide every two minutes
  if (/[?&]demo=market(test)?\b/.test(location.search)) return new TrialWorld(id, secret, 'trying out the farmers market');
  if (/[?&]demo=stamina(test)?\b/.test(location.search)) return new TrialWorld(id, secret, 'trying out stamina');
  try {
    const sb = createClient(SUPABASE_URL, SUPABASE_KEY, { auth: { persistSession: false } });
    const forester = sb.rpc('forester');                       // first it plants what fell due while nobody was here, then we look at the trees
    const [v, c, b, g, f, h, costs, a] = await withTimeout(Promise.all([
      sb.from('village').select('wood,stone').eq('id', 1).single(),
      forester.then(() => sb.from('cut_trees').select('*')),
      sb.from('buildings').select('*'),
      sb.from('gardens').select('*'),
      sb.from('farm').select('*').order('id'),
      forester,
      sb.rpc('home_costs'),                                   // with stone in it: the quarry is open
      sb.from('pasture').select('*').order('id'),
    ]), 4000);
    if (v.error || c.error || b.error) throw v.error || c.error || b.error;
    if (costs.error || !costs.data?.some(l => l.stone)) v.data.stone = null;
    return new OnlineWorld(sb, id, secret, v.data, c.data, b.data, g.error ? null : g.data, f.error || f.data.length < RULES.farm.farmers ? null : f.data, h.error ? null : h.data, a.error ? null : a.data);   // no gardens table yet: the island still opens
  } catch (e) {
    return new OfflineWorld(id, secret, String(e.message || e));
  }
}

// ---------------------------------------------------------------- online
const toForester = (r) => ({ jar: r.jar, tree: r.tree, due: r.ms == null ? null : Date.now() + r.ms, planted: r.planted, givers: r.givers });
// a growing tree is never further away than its growing time, also when this clock runs behind
const toCut = (r) => ({ at: r.regrow_at ? (r.planted_by ? Math.min(Date.parse(r.regrow_at), Date.now() + RULES.trees.growMs) : Date.parse(r.regrow_at)) : null, wood: r.wood ?? null, by: r.planted_by ?? null });
class OnlineWorld extends World {
  constructor(sb, id, secret, village, cut, buildings, gardens = null, farms = null, forester = null, pastures = null) {
    super();
    Object.assign(this, { sb, id, secret, online: true });
    this.village = { wood: village.wood, stone: village.stone };   // stone: null on a database from before the quarry, then no home needs it
    this.cut = new Map(cut.map(r => [r.tree, toCut(r)]));
    this.buildings = buildings.map(toBuilding);
    this.gardens = gardens && gardens.map(toGarden);
    this.forester = forester && toForester(forester); // null: a database from before Clover
    this.farms = farms && farms.map(toFarm);          // null: a database from before the farm
    this.pastures = pastures && pastures.map(toPasture);
    this.me = null;
    this.peers = new Map();
    this.askNames([...buildings, ...(gardens || []), ...(pastures || []).filter(p => p.owner)].map(r => r.owner));
  }
  async askNames(ids) {
    ids = [...new Set(ids)].filter(id => id !== this.id && !this.names.has(id));
    for (let i = 0; i < ids.length; i += 50) {
      const { data } = await this.sb.from('players').select('id,name').in('id', ids.slice(i, i + 50));
      for (const p of data || []) this.heard(p.id, p.name);
    }
  }
  savedName() { return store.get('name'); }
  savedLook() { return store.get('look',1); }
  async accountRequest(action,{name=null,password=null,look=null,x=0,y=0}={},session=this) {
    const {data,error}=await this.sb.rpc('island_account',{
      p_action:action,p_name:name,p_password:password,p_look:look,p_x:x,p_y:y,
      p_id:session.id,p_secret:session.secret
    });
    if(error)throw new Error(error.code==='PGRST202'?'Accounts are not available yet. You can play as a guest.':'Could not reach island accounts. Try again.');
    const messages={
      taken:'That island name is taken. Choose another or log in.',
      credentials:'Check your island name and password.',
      wait:'Too many attempts. Try again in a minute.',
      expired:'This session has ended. Log in again.',
      invalid:'Enter an island name and password.'
    };
    if(data.error)throw Object.assign(new Error(messages[data.error]||'Please try again.'),{code:data.error});
    return data;
  }
  async resumeAccount() {
    let saved;
    try{saved=JSON.parse(sessionStorage.getItem('together.account'))}catch{}
    if(!saved)return null;
    try{
      const data=await this.accountRequest('resume',{},saved);
      this.account=true;this.id=data.id;this.secret=saved.secret;
      return data;
    }catch(error){
      if(error.code==='expired')sessionStorage.removeItem('together.account');
      return {error:error.message};
    }
  }
  async authenticate(action,details) {
    if(action==='logout'){
      await this.accountRequest('logout');
      sessionStorage.removeItem('together.account');
      location.reload();
      return;
    }
    try{sessionStorage.setItem('together.probe','1');sessionStorage.removeItem('together.probe')}
    catch{throw new Error('Enable browser storage to log in.')}
    const data=await this.accountRequest(action,details);
    sessionStorage.setItem('together.account',JSON.stringify({id:data.id,secret:data.token}));
    // A converted guest can no longer be joined with its old local secret.
    if(action==='create'){
      for(const field of ['id','secret','look','name'])store.set(field,field==='look'?1:null);
    }
    if(this.me){
      // Reconnect with the new presence key instead of mutating the old channel.
      location.reload();
      return;
    }
    this.account=true;this.id=data.id;this.secret=data.token;
    return {name:data.name,look:data.look};
  }
  async join(name, look, x, y) {
    if(!this.account){store.set('name', name); store.set('look', look);}
    const rested = await this.sb.rpc('rest', { p_id: this.id, p_secret: this.secret, p_kind: null });     // before joining: the time you were away counts as rest
    const crave = await this.sb.rpc('crave', { p_id: this.id, p_secret: this.secret });                     // before joining too: just back, you first settle in
    const { data, error } = await this.sb.rpc('join_island', { p_id: this.id, p_secret: this.secret, p_name: name, p_look: this.account ? look : 1 + (look - 1) % 4, p_x: x, p_y: y });
    if (error) throw Object.assign(new Error(error.message), { taken: error.code === '23505' });
    // Guests remain compatible with pre-account databases.
    this.me = { ...data[0], look };
    if (!this.account) store.set('name', this.me.name);      // you may have kept another name: no two players share one
    this.setStamina(rested.error ? null : rested.data ?? RULES.stamina.full, null);     // an error: this database has no stamina yet. No answer: you are new here
    if (!crave.error) this.keepCraving(crave.data ?? { what: null, left: 0, next: RULES.craving.first, happy: 0 });
    if (!crave.error && !crave.data) await this.crave();       // new here: it had no answer before you joined, and it says what is on the menu
    const t = await this.sb.rpc('my_tools', { p_id: this.id, p_secret: this.secret });
    this.me.tools = t.data || [];
    if (this.me.carrying) this.me.log = (await this.sb.rpc('my_log', { p_id: this.id, p_secret: this.secret })).data;
    this.me.robots = (await this.sb.rpc('my_robots', { p_id: this.id, p_secret: this.secret })).data ?? null;     // null: this database has no robots yet
    this.me.parked = (await this.sb.rpc('my_parked', { p_id: this.id, p_secret: this.secret })).data ?? null;     // detached robots; null: this database can't detach yet
    const { hats = null, hat = null } = (await this.sb.rpc('my_hats', { p_id: this.id, p_secret: this.secret })).data || {};                         // null: this database has no hats yet
    const { shoes = null, shoe = null } = (await this.sb.rpc('my_shoes', { p_id: this.id, p_secret: this.secret })).data || {};                     // null: this database has no shoes yet
    Object.assign(this.me, { hats, hat, shoes, shoe });
    this.me.basket = this.gardens ? (await this.sb.rpc('my_basket', { p_id: this.id, p_secret: this.secret })).data || {} : {};
    this.me.shed = this.gardens ? (await this.sb.rpc('my_shed', { p_id: this.id, p_secret: this.secret })).data || {} : {};
    this.me.fish = (await this.sb.rpc('my_fish', { p_id: this.id, p_secret: this.secret })).data || [];
    this.me.eggs = this.farms ? (await this.sb.rpc('my_eggs', { p_id: this.id, p_secret: this.secret })).data || 0 : 0;
    if (this.farms) await this.askFarmers();
    if (this.pastures) { this.me.goods = await this.farmCall('my_goods').catch(() => null) || {}; await this.askPastures(); }
    await this.askOrders();
    const mine = (await this.sb.rpc('my_finds', { p_id: this.id, p_secret: this.secret })).data;                                    // nothing: this database has no finds yet
    this.me.finds = mine ?? {};
    await this.sb.rpc('my_castle', { p_id: this.id, p_secret: this.secret }).then(({ data }) => { if (data) this.keepMine(data); });
    await this.askShells();
    if (this.me.shellPick) await this.askSwaps();
    await this.askFriends(); if (this.friends) await this.askLetters();
    this.me.chat = (await this.sb.rpc('chat_since_login', { p_id: this.id, p_secret: this.secret })).data || [];   // empty on a database without the chat history
    this.channel = this.sb.channel('island', { config: { presence: { key: this.id }, broadcast: { self: false } } })
      .on('broadcast', { event: 'pos' }, ({ payload }) => { if (this.peers.has(payload.id)) { this.heard(payload.id, payload.name); this.emit('peer', payload); } })
      .on('broadcast', { event: 'act' }, ({ payload }) => this.emit('act', payload))
      .on('presence', { event: 'sync' }, () => {
        const here = this.channel.presenceState();
        for (const pid of [...this.peers.keys()]) if (!here[pid]) { this.peers.delete(pid); this.emit('leave', pid); }
        for (const [pid, metas] of Object.entries(here)) {
          if (pid === this.id) continue;
          const m = metas[0];
          this.heard(pid, m.name);
          if (!this.peers.has(pid)) { this.peers.set(pid, m); this.emit('peer', { id: pid, name: m.name, look: m.look, hat: m.hat, shoe: m.shoe, robots: m.robots, scarf: m.scarf, x: m.x, y: m.y, yaw: 0 }); }
        }
        this.here = Object.keys(here).length;
        this.emit('count', this.here);
      })
      .on('postgres_changes', { event: '*', schema: 'public', table: 'cut_trees' }, ({ new: r }) => {
        if (r?.tree == null) return;
        const c = toCut(r), old = this.cut.get(r.tree);
        if (c.by && treeState(old) !== 'tree') c.at = old.by ? old.at : Date.now() + RULES.trees.growMs;       // just planted: count from now, whatever this clock says
        this.cut.set(r.tree, c); this.emit('tree', r.tree); this.countForest();
      })
      .on('postgres_changes', { event: 'UPDATE', schema: 'public', table: 'village' }, ({ new: r }) => {
        this.village.wood = r.wood; if (this.village.stone != null) this.village.stone = r.stone; this.emit('village', this.village);
      })
      .on('postgres_changes', { event: 'INSERT', schema: 'public', table: 'buildings' }, ({ new: r }) => {
        if (this.buildings.some(b => b.id === r.id)) return;
        const b = toBuilding(r);
        this.buildings.push(b); this.askNames([b.owner]); this.emit('building', b);
      })
      .on('postgres_changes', { event: 'UPDATE', schema: 'public', table: 'buildings' }, ({ new: r }) => {
        const b = this.buildings.find(o => o.id === r.id);
        if (!b) return;
        if (b.level !== r.level) { Object.assign(b, toBuilding(r)); this.emit('upgraded', b); }
        else if (b.door !== r.door || b.roof !== r.roof) { Object.assign(b, toBuilding(r)); this.emit('painted', b); }
        if (String(b.shown) !== String(r.shown)) { b.shown = r.shown; this.emit('shown', b); }
      })
      .on('postgres_changes', { event: 'DELETE', schema: 'public', table: 'buildings' }, ({ old: r }) => {
        this.buildings = this.buildings.filter(b => b.id !== r.id); this.emit('unbuilt', r.id);
      });
    if (this.gardens) this.channel
      .on('postgres_changes', { event: 'INSERT', schema: 'public', table: 'gardens' }, ({ new: r }) => this.keepGarden(r))
      .on('postgres_changes', { event: 'UPDATE', schema: 'public', table: 'gardens' }, ({ new: r }) => this.keepGarden(r))
      .on('postgres_changes', { event: 'DELETE', schema: 'public', table: 'gardens' }, ({ old: r }) => {
        this.gardens = this.gardens.filter(g => g.id !== r.id); this.emit('ungarden', r.id);
      });
    if (this.forester) this.channel.on('postgres_changes', { event: 'UPDATE', schema: 'public', table: 'forester' }, ({ new: r }) => {
      const f = this.forester;
      if (f.tree !== r.tree || f.planted !== r.planted || f.jar !== r.jar) this.askForester();             // asking can write that row: only ask when it says something new, or all screens keep each other busy for ever
    });
    if (this.me.stones != null) this.channel.on('postgres_changes', { event: 'UPDATE', schema: 'public', table: 'castle' }, ({ new: r }) => { if (!(this.castle?.rev >= r.rev)) this.askCastle(); });
    if (mine) this.channel.on('postgres_changes', { event: 'UPDATE', schema: 'public', table: 'finds' }, ({ new: r }) => { if (r.taken) this.setFinds((this.finds ?? []).filter(f => f.slot !== Number(r.slot))); });
    if (this.pastures) this.channel.on('postgres_changes', { event: 'UPDATE', schema: 'public', table: 'pasture' }, ({ new: r }) => this.keepPasture(r));
    if (this.farms) this.channel.on('postgres_changes', { event: 'UPDATE', schema: 'public', table: 'farm' }, ({ new: r }) => this.keepFarm(r));
    await new Promise(res => this.channel.subscribe(st => { if (st === 'SUBSCRIBED') res(); }));
    await this.channel.track({ name: this.me.name, look: this.me.look, hat: this.me.hat, shoe: this.me.shoe, robots: this.me.robots, scarf: this.scarf, x, y });
    await this.countForest(0);
    await this.askForester();
    if (mine) await this.askFinds();
    if (this.me.stones != null) await this.askCastle();
    return this.me;
  }
  // What lies on the island. Asking is also what makes the next thing turn up, nothing runs in the background.
  async askFinds() {
    clearTimeout(this.nextFind);
    const { data } = await this.sb.rpc('island_finds');
    if (data) this.setFinds(data.list.map(f => ({ slot: Number(f.slot), kind: f.kind, until: Date.now() + f.ms })));
    this.nextFind = setTimeout(() => this.askFinds(), data ? data.next + 200 + Math.random() * 1500 : 30000);        // not all friends in the same moment
  }
  // ---- the castle. Asking is also what closes a task that is over and opens the next one, nothing runs in the background.
  keepMine({ n, ...mine }) { Object.assign(this.me, mine); return n; }
  async askCastle() {
    const { data } = await this.sb.rpc('castle');
    if (data) this.setCastle({ ...data, tasks: data.tasks.map(({ ms, ...t }) => ({ ...t, endsAt: Date.now() + ms })) });
    clearTimeout(this.nextTask);
    const next = Math.min(...(data?.tasks ?? []).map(t => t.ms), 2 * 60000);           // every two minutes, also in a tab in the background, or when the first one is over
    this.nextTask = setTimeout(() => this.askCastle(), Math.max(1000, next + 200 + Math.random() * 1500));
  }
  async castleCall(name, args = {}) {            // returns how many were taken, null: too tired
    if (this.me.stones == null) throw new Error('Building starts soon');
    const { data, error } = await this.sb.rpc(name, { p_id: this.id, p_secret: this.secret, ...args });
    if (error) { if (/over/.test(error.message)) this.askCastle(); throw new Error(error.code === 'P0001' ? error.message : 'That didn\'t go through. Try again.'); }
    if (!data) { await this.rest(null); return null; }
    return this.keepMine(data) ?? 1;
  }
  async tiring(name, args) { const n = await this.castleCall(name, args); if (n && this.stamina != null) this.setStamina(this.stamina - this.costOf('stone'), null); return n; }
  async breakCastleStone() { return this.tiring('break_castle_stone'); }
  async castleBuild(nr) { const n = await this.tiring('castle_build', { p_task: nr }); await this.askCastle(); return n; }
  async castleGive(nr, n, { coins = false, find = null } = {}) { const got = await this.castleCall('castle_give', { p_task: nr, p_n: n, p_coins: coins, p_find: find }); await this.askCastle(); return got; }
  async buyCastleTool(tool) { return this.castleCall('buy_castle_tool', { p_tool: tool }); }
  async castleStonesBack() { return this.castleCall('castle_stones_back'); }
  async findCall(name, args) {
    const { data, error } = await this.sb.rpc(name, { p_id: this.id, p_secret: this.secret, ...args });
    if (error) throw new Error(error.message);
    Object.assign(this.me, { coins: data.coins, finds: data.finds });
    if (data.shown) this.showStand(data.shown);
  }
  async pickFind(slot) {
    try { await this.findCall('pick_find', { p_slot: slot }); }
    finally { this.setFinds((this.finds ?? []).filter(f => f.slot !== slot)); }       // yours now, or somebody else's
  }
  async sellFind(kind, n = 1) { await this.findCall('sell_find', { p_kind: kind, p_n: n }); }
  async showFind(kind) { await this.findCall('show_find', { p_kind: kind }); }
  async unshowFind(kind) { await this.findCall('unshow_find', { p_kind: kind }); }      // back into your bag
  async askShells() {
    clearTimeout(this.nextTide);
    const { data, error } = await this.sb.rpc('my_shells', { p_id: this.id, p_secret: this.secret });
    if (data) { Object.assign(this.me, { shells: data.bag, shellPick: data.pick, shellSold: data.sold }); this.setShells({ tide: Number(data.tide), until: Date.now() + data.ms, kinds: data.kinds, taken: data.taken }); }
    if (error && /my_shells/.test(error.message) && !this.shells) return;                      // this database has no shells yet
    this.nextTide = setTimeout(() => this.askShells(), data ? data.ms + 200 + Math.random() * 1500 : 30000);
  }
  async pickShell(i) {
    const { tide } = this.shells, { data, error } = await this.sb.rpc('pick_shell', { p_id: this.id, p_secret: this.secret, p_tide: tide, p_i: i });
    if (error) { this.askShells(); throw new Error(error.message); }
    this.me.shells = data.bag;
    if (this.shells.tide === tide) this.setShells({ ...this.shells, taken: data.taken });
  }
  async shellCall(name, args = {}) {
    const { data, error } = await this.sb.rpc(name, { p_id: this.id, p_secret: this.secret, ...args });
    if (error) throw new Error(error.message);
    return data;
  }
  async chooseShells(of) { this.me.shellPick = await this.shellCall('choose_shells', { p_of: of }); }
  async sellShells(of = null) {
    const data = await this.shellCall('sell_shells', { p_of: of });
    Object.assign(this.me, { coins: data.coins, shells: data.bag, shellSold: data.sold });
  }
  async swapCall(name, args) {
    const data = await this.shellCall(name, args);
    this.me.shells = data.bag; this.setSwaps(data.open, data.done);
  }
  async askSwaps(seen = []) { await this.swapCall('my_swaps', { p_seen: seen }).catch(() => {}); }
  async offerSwap(give, want) { await this.swapCall('offer_swap', { p_give: give, p_want: want }); this.sendAct('swaps', { give, want }); }
  async cancelSwap(id) { await this.swapCall('cancel_swap', { p_swap: id }); this.sendAct('swaps'); }
  async takeSwap(id) {
    const s = this.swaps.find(o => o.id === id);
    try { await this.swapCall('take_swap', { p_swap: id }); }
    catch (e) { this.askSwaps(); throw e; }
    this.sendAct('swaps', { to: s?.owner }); this.askFriends();
  }
  // ---- friends: hearts, scarves, letters and help in the garden
  async friendCall(name, args = {}) {
    const { data, error } = await this.sb.rpc(name, { p_id: this.id, p_secret: this.secret, ...args });
    if (error) throw new Error(error.code === 'P0001' ? error.message : 'That didn\'t go through. Try again.');
    return data;
  }
  async askFriends() { const data = await this.friendCall('my_friends').catch(() => null); if (data) this.setFriends(data); }
  async deed(friend, what) { if (this.friends) { const data = await this.friendCall('friend_deed', { p_friend: friend, p_what: what }).catch(() => null); if (data) this.setFriends(data); } }
  async wearScarf(friend = null) { this.setFriends(await this.friendCall('wear_scarf', { p_friend: friend })); }
  async askLetters() { const data = await this.friendCall('my_letters').catch(() => null); if (data) this.setLetters(data.map(l => ({ ...l, at: Date.parse(l.at) }))); }
  async sendLetter(to, body, gift = null) {
    Object.assign(this.me, await this.friendCall('send_letter', { p_to: to, p_body: body, p_gift: gift }));
    this.sendAct('letter', { to }); this.askFriends();
  }
  async openLetter(id) {
    const { body, gift, ...bag } = await this.friendCall('open_letter', { p_letter: id });
    Object.assign(this.me, bag); await this.askLetters();
    return { body, gift };
  }
  async burnLetter(id) { await this.friendCall('burn_letter', { p_letter: id }); await this.askLetters(); }
  async water(garden, bed) { const g = this.keepGarden(await this.friendCall('garden_water', { p_garden: garden, p_bed: bed })); this.askFriends(); return g; }
  // who watered your garden: like thefts()
  async helpers(seen = 0) {
    if (!this.friends) return [];
    const data = await this.friendCall('garden_helpers', { p_seen: seen }).catch(() => null);
    return (data || []).map(t => ({ ...t, at: Date.parse(t.at) }));
  }
  // How many trees are left: the database counts, so everyone sees the same number. Several changes at once are one question.
  async countForest(wait = 300) {
    clearTimeout(this.counting);
    if (wait) { this.counting = setTimeout(() => this.countForest(0), wait); return; }
    const { data } = await this.sb.rpc('forest');
    this.forest = data ?? countTrees(this);                                   // no data: a database from before planting
    if (this.forest) this.emit('forest', this.forest);
    if (this.forester?.jar >= RULES.forester.price && this.forester.tree == null && this.forest?.stumps) this.askForester();      // it was resting: now there is something to plant
  }
  // What Clover is up to. Asking is also what makes it plant: whoever asks first when its minute is over does it for everyone.
  // Asked while an answer is on its way: one more question after it, so what you get is never older than your call.
  askForester() {
    if (!this.forester) return Promise.resolve();
    if (this.asking) return this.askAgain ??= this.asking.then(() => { this.askAgain = null; return this.askForester(); });
    return this.asking = this.fetchForester().finally(() => { this.asking = null; });
  }
  async fetchForester() {
    const { data } = await this.sb.rpc('forester');
    if (data) this.setForester(toForester(data));
    clearTimeout(this.nextSeed);
    if (this.forester.due) this.nextSeed = setTimeout(() => this.askForester(), data ? Math.max(1000, this.forester.due - Date.now() + 100 + Math.random() * 900) : 15000);     // not all friends in the same moment
  }
  async giveForester(n) {
    if (!this.forester) throw new Error('Clover is still being built');
    const { data, error } = await this.sb.rpc('forester_give', { p_id: this.id, p_secret: this.secret, p_coins: n });
    if (error) throw new Error(error.message);
    this.me.coins = data; await this.askForester();
  }
  async nameTaken(name) {            // no two players share a name; a database without that rule has no such function
    const { data } = await this.sb.rpc('name_free', { p_id: this.id, p_name: name });
    return data === false;
  }
  async rename(name, look) {        // change your name or villager; friends see it right away
    const { data, error } = await this.sb.rpc('join_island', { p_id: this.id, p_secret: this.secret, p_name: name, p_look: this.account ? look : 1 + (look - 1) % 4, p_x: this.me.x, p_y: this.me.y });
    if (error) throw new Error(error.message);
    Object.assign(this.me, { name: data[0].name, look });
    if(!this.account){store.set('name', this.me.name); store.set('look', look);}
    await this.channel?.track({ name: this.me.name, look: this.me.look, hat: this.me.hat, shoe: this.me.shoe, robots: this.me.robots, scarf: this.scarf, x: this.me.x, y: this.me.y });
    return this.me;
  }
  retrack(x, y) { this.channel?.track({ name: this.me.name, look: this.me.look, hat: this.me.hat, shoe: this.me.shoe, robots: this.me.robots, scarf: this.scarf, x, y }); }   // keep presence up to date for late joiners
  sendPos(p) {            // a few times a second while moving; nobody else here: nobody to tell
    if (!this.peers.size) return;
    this.channel?.send({ type: 'broadcast', event: 'pos', payload: { id: this.id, name: this.me.name, look: this.me.look, hat: this.me.hat ?? null, shoe: this.me.shoe ?? null, robots: this.me.robots, scarf: this.scarf, ...p } });
  }
  // To friends at once, and into the history. True when it left this phone (status 0: no connection).
  async sendChat(text) {
    try {
      const [sent, saved] = await Promise.all([
        this.sendAct('say', { text }),
        this.sb.rpc('save_chat', { p_id: this.id, p_secret: this.secret, p_text: text }),
      ]);
      return sent === 'ok' && saved.status !== 0;
    } catch { return false; }
  }
  sendAct(act, extra = {}) { return this.channel?.send({ type: 'broadcast', event: 'act', payload: { id: this.id, act, ...extra } }); }
  savePos(x,y) {
    const saved=this.sb.rpc('save_position',{p_id:this.id,p_secret:this.secret,p_x:x,p_y:y}).then(()=>{});
    if(this.account && Date.now()>(this.nextSessionCheck||0)){
      this.nextSessionCheck=Date.now()+30000;
      this.accountRequest('resume').catch(error=>{
        if(error.code==='expired')location.reload();
      });
    }
    return saved;
  }
  async chop(tree, wood) {              // wood: what kind of tree it is; the database looks that up itself
    const { data, error } = await this.sb.rpc('chop_tree', { p_id: this.id, p_secret: this.secret, p_tree: tree });
    if (!error && data) {
      this.me.carrying = 'wood'; this.me.log = wood; this.cut.set(tree, { ...this.cut.get(tree), at: null, by: null }); this.countForest();
      if (this.stamina != null) this.setStamina(this.stamina - this.costOf(wood), null);
    } else await this.rest(null);                                             // maybe too tired: ask how much stamina is left
    return !error && data;
  }
  async breakStone() {                // one stone for the village; false: too tired
    if (this.village.stone == null) throw new Error('The quarry opens soon');
    const { data, error } = await this.sb.rpc('break_stone', { p_id: this.id, p_secret: this.secret });
    if (error) throw new Error(error.message);
    if (!data) { await this.rest(null); return false; }
    this.me.coins = data.coins; this.village.stone = data.stone;
    if (this.stamina != null) this.setStamina(this.stamina - this.costOf('stone'), null);
    return true;
  }
  async buyTreeSeeds(wood, n = 1) {
    this.me.shed = await this.gardenCall('buy_tree_seeds', { p_wood: wood, p_n: n });
    this.me.coins = Math.max(0, this.me.coins - n * RULES.trees.seeds[wood]);                             // with empty pockets the seed was a gift
  }
  async plantTree(tree, wood) {
    await this.gardenCall('plant_tree', { p_tree: tree, p_wood: wood });
    this.me.shed = take(this.me.shed, 'tree_' + wood);
    this.cut.set(tree, { at: Date.now() + RULES.trees.growMs, wood, by: this.id }); this.countForest();
  }
  async deliver() {
    const { data, error } = await this.sb.rpc('deliver', { p_id: this.id, p_secret: this.secret });
    if (error || data == null) return null;
    this.me.coins = data; this.me.carrying = this.me.log = null;
    return data;
  }
  async removeBuilding(bid) {
    const { data, error } = await this.sb.rpc('remove_building', { p_id: this.id, p_secret: this.secret, p_building: bid });
    if (error || data == null) return null;
    for (const kind of this.myHome()?.shown ?? []) this.me.finds = put(this.me.finds, kind);        // what stood in front of it is in your bag again
    this.me.coins = data; this.buildings = this.buildings.filter(b => b.id !== bid);
    return data;
  }
  async buyTool(tool) {
    const { data, error } = await this.sb.rpc('buy_tool', { p_id: this.id, p_secret: this.secret, p_tool: tool });
    if (error || data == null) return null;
    this.me.coins = data; this.me.tools = [...(this.me.tools || []), tool];
    return data;
  }
  async buyBuddy(robot) {           // a robot that follows you
    const { data, error } = await this.sb.rpc('buy_robot', { p_id: this.id, p_secret: this.secret, p_robot: robot });
    if (error) throw new Error(error.message);
    this.me.coins = data; this.me.robots = [...(this.me.robots || []), robot];
    this.retrack(this.me.x, this.me.y);
  }
  async setRobot(robot, on) {       // detach a robot, or take it along again
    const { error } = await this.sb.rpc('set_robot', { p_id: this.id, p_secret: this.secret, p_robot: robot, p_on: on });
    if (error) throw new Error(error.message);
    moveRobot(this.me, robot, on);
    this.retrack(this.me.x, this.me.y);
  }
  async buyHat(hat) {               // bought is worn
    const { data, error } = await this.sb.rpc('buy_hat', { p_id: this.id, p_secret: this.secret, p_hat: hat });
    if (error) throw new Error(error.message);
    Object.assign(this.me, { coins: data, hats: [...(this.me.hats || []), hat], hat });
    this.retrack(this.me.x, this.me.y);
  }
  async buyShoes(shoe) {            // bought is worn
    const { data, error } = await this.sb.rpc('buy_shoes', { p_id: this.id, p_secret: this.secret, p_shoe: shoe });
    if (error) throw new Error(error.code === 'P0001' ? error.message : 'That didn\'t go through. Try again.');
    Object.assign(this.me, { coins: data, shoes: [...(this.me.shoes || []), shoe], shoe });
    this.retrack(this.me.x, this.me.y);
  }
  async wearShoes(shoe) {           // null: back into your own boots
    const { error } = await this.sb.rpc('wear_shoes', { p_id: this.id, p_secret: this.secret, p_shoe: shoe });
    if (error) throw new Error(error.code === 'P0001' ? error.message : 'That didn\'t go through. Try again.');
    this.me.shoe = shoe; this.retrack(this.me.x, this.me.y);
  }
  async wearHat(hat) {              // null: take it off
    const { error } = await this.sb.rpc('wear_hat', { p_id: this.id, p_secret: this.secret, p_hat: hat });
    if (error) throw new Error(error.message);
    this.me.hat = hat; this.retrack(this.me.x, this.me.y);
  }
  async paintHome(part, color) {    // part: door or roof; color null: as it was built, free
    const { data, error } = await this.sb.rpc('paint_home', { p_id: this.id, p_secret: this.secret, p_part: part, p_color: color });
    if (error) throw new Error(error.message);
    if (color) this.me.coins -= RULES.paint[part].price;
    return Object.assign(this.buildings.find(o => o.id === data.id), toBuilding(data));
  }
  // sit down ('sit'), go to bed ('sleep') or get up (null)
  async rest(kind) {
    if (this.stamina == null) return;
    this.setStamina(this.stamina, kind);
    const at = this.me.staminaAt, { data, error } = await this.sb.rpc('rest', { p_id: this.id, p_secret: this.secret, p_kind: kind });
    if (!error && data != null && this.me.staminaAt === at) this.setStamina(data, kind);       // unless something else happened meanwhile
  }
  async drink(kind = 'cider') {
    const { data, error } = await this.sb.rpc('buy_drink', { p_id: this.id, p_secret: this.secret, ...(kind === 'cider' ? {} : { p_drink: kind }) });
    if (error || data == null) return null;
    this.me.coins = data;
    if (this.stamina != null) this.setStamina(this.stamina + RULES.drinks[kind].gives);
    if (this.me.craving) await this.crave();
    return data;
  }
  async crave() {                     // how your villager feels: the database decides
    if (this.me.craveNext == null) return;
    const { data } = await this.sb.rpc('crave', { p_id: this.id, p_secret: this.secret, ...(this.menu > 1 ? { p_menu: 2 } : {}) });     // p_menu: this game can draw the wishes of menu 2
    if (data) this.keepCraving(data); else this.me.craveNext = Date.now() + 60000;                   // no answer: ask again in a minute
  }
  // buy a friend the dish they crave: both of you are happy
  async treat(friend, what) {
    const { data, error } = await this.sb.rpc('treat_friend', { p_id: this.id, p_secret: this.secret, p_friend: friend, p_what: what });
    if (error || data == null) return null;
    this.me.coins = data;
    await this.crave();
    return data;
  }
  async build(kind, x, y, yaw) {
    const { data, error } = await this.sb.rpc('build', { p_id: this.id, p_secret: this.secret, p_kind: kind, p_x: x, p_y: y, p_yaw: yaw });
    if (error) throw new Error(error.message);
    this.me.coins -= RULES.homes[0].coins;
    const b = toBuilding(data);
    if (!this.buildings.some(o => o.id === b.id)) this.buildings.push(b);
    return b;
  }
  async upgradeHome(bid) {
    const { data, error } = await this.sb.rpc('upgrade_home', { p_id: this.id, p_secret: this.secret, p_building: bid });
    if (error) throw new Error(error.message);
    const b = this.buildings.find(o => o.id === bid);
    this.me.coins -= RULES.homes[data.level - 1].coins;
    return Object.assign(b, toBuilding(data));
  }
  // ---- gardens
  keepGarden(r) {                    // the newest state wins, whether it came as an answer or as news
    const g = toGarden(r), old = this.gardens.find(o => o.id === g.id);
    if (old && old.rev >= g.rev) return old;
    if (!old) this.askNames([g.owner]);
    this.gardens = [...this.gardens.filter(o => o !== old), g];
    this.emit('garden', g);
    return g;
  }
  async gardenCall(name, args = {}) {
    if (!this.gardens) throw new Error('Gardens open soon');
    const { data, error } = await this.sb.rpc(name, { p_id: this.id, p_secret: this.secret, ...args });
    if (error) throw new Error(error.message);
    return data;
  }
  async refreshGarden() {
    const { data } = await this.sb.from('gardens').select('*').eq('owner', this.id).maybeSingle();
    if (data) this.keepGarden(data);
  }
  async refreshShed() { this.me.shed = await this.gardenCall('my_shed') || {}; }
  async refreshBasket() { this.me.basket = await this.gardenCall('my_basket') || {}; }
  // buy n seeds of a crop, or 'plot'
  async buySeeds(item, n = 1) {
    this.me.shed = await this.gardenCall('buy_seeds', { p_item: item, p_n: n });
    if (this.gardens.some(g => g.owner === this.id && g.robotAt)) await this.refreshGarden();       // the robot's seeds are kept with the garden
    this.me.coins -= n * (item === 'plot' ? RULES.garden.coins : RULES.garden.crops[item].seed);
  }
  async makeGarden(x, y, yaw) {
    const r = await this.gardenCall('garden_make', { p_x: x, p_y: y, p_yaw: yaw });
    this.me.shed = take(this.me.shed, 'plot');
    return this.keepGarden(r);
  }
  async plant(beds, crop) {
    const r = await this.gardenCall('garden_plant', { p_beds: beds, p_crop: crop });
    if (r.robot_at == null || RULES.garden.crops[crop].fruit) this.me.shed = take(this.me.shed, crop, beds.length);
    return this.keepGarden(r);
  }
  async pick(bed, crop) {
    const r = await this.gardenCall('garden_pick', { p_bed: bed });
    this.me.basket = put(this.me.basket, crop);
    return this.keepGarden(r);
  }
  // ripe things in a friend's garden: yours if you take them, but they will hear about it
  async steal(garden, bed, crop) {
    const { data, error } = await this.sb.rpc('garden_steal', { p_id: this.id, p_secret: this.secret, p_garden: garden, p_bed: bed });
    if (error) throw new Error(error.code === 'PGRST202' ? 'You can pick here soon.' : error.message);
    this.me.basket = put(this.me.basket, crop);
    return this.keepGarden(data);
  }
  // who took what from your garden: [{ id, name, crop, at }]. seen: the last id you have been shown, forgotten from then on
  async thefts(seen = 0) {
    if (!this.gardens) return [];
    const { data } = await this.sb.rpc('garden_thefts', { p_id: this.id, p_secret: this.secret, p_seen: seen });
    return (data || []).map(t => ({ ...t, at: Date.parse(t.at) }));
  }
  async clearBed(bed) { return this.keepGarden(await this.gardenCall('garden_clear', { p_bed: bed })); }
  async emptyCrate() {
    const r = await this.gardenCall('garden_empty');
    await this.refreshBasket();
    return this.keepGarden(r);
  }
  async buyRobot() {
    const r = await this.gardenCall('garden_robot');
    this.me.coins -= RULES.garden.robot.price;
    await this.refreshShed();
    return this.keepGarden(r);
  }
  // the tavern buys what today's orders don't need; all: those things too
  async sellHarvest(all = false) {
    const coins = await this.gardenCall('sell_harvest', this.keeping(all));
    if (coins == null) return null;
    this.me.coins = coins; await this.refreshBasket();
    return coins;
  }
  keeping(all) { return this.me.orders ? { p_all: all } : {}; }          // a database without orders has no such choice
  // ---- daily orders: the database knows the day and what you handed in
  async askOrders() {
    const { data } = await this.sb.rpc('my_orders', { p_id: this.id, p_secret: this.secret });
    this.me.orders = data ? { day: data.day, done: data.done, skew: data.now - Date.now() } : null;
  }
  async fillOrder(slot) {
    const { data, error } = await this.sb.rpc('fill_order', { p_id: this.id, p_secret: this.secret, p_day: this.orders.day, p_slot: slot });
    if (error) { await this.askOrders(); throw new Error(error.code === 'P0001' ? error.message : 'That didn\'t go through. Try again.'); }
    const { day, done, ...goods } = data;
    Object.assign(this.me, goods, { orders: { ...this.me.orders, day, done } });
  }
  // ---- fishing: the database picks the fish at the cast and hands it over ten seconds later
  async fishCall(name, args = {}) {
    const { data, error } = await this.sb.rpc(name, { p_id: this.id, p_secret: this.secret, ...args });
    if (error) throw new Error(error.code === 'PGRST202' ? 'Fishing opens again soon.' : 'That didn\'t go through. Try again.');
    return data;
  }
  // net: which of your nets. A database from before the nets knows only the rod
  async castLine(net) { const hooked = await this.fishCall('cast_line', net ? { p_net: net } : {}); return hooked && [].concat(hooked); }
  async landFish() {
    const fish = await this.fishCall('land_fish');
    if (fish) this.me.fish = fish;
    return !!fish;
  }
  async releaseFish(i) { this.me.fish = await this.fishCall('release_fish', { p_at: i }) ?? this.me.fish; }
  async sellFish(all = false) {
    const coins = await this.fishCall('sell_fish', this.keeping(all));
    if (coins == null) return null;
    this.me.coins = coins; this.me.fish = await this.fishCall('my_fish') || [];
    return coins;
  }
  // ---- the farm
  keepFarm(r) {                       // the newest state wins, as with gardens
    const old = this.farms.find(f => f.id === r.id);
    if (old.rev >= r.rev) return;
    const f = { ...toFarm(r), ...(r.owner === old.owner ? { name: old.name, gone: old.gone } : {}) };
    this.farms = this.farms.map(o => (o === old ? f : o));
    this.emit('farm', f, old);
    if (r.owner !== old.owner) this.askFarmers();
  }
  async askFarmers() {                // who the farmers are, and whether one was away so long that somebody else may take over
    const { data } = await this.sb.rpc('farmers');
    for (const f of this.farms) { const who = data?.find(d => d.id === f.id); Object.assign(f, { name: who?.name ?? null, gone: !!who?.gone }); }
  }
  async farmCall(name, args = {}) {
    if (!this.farms) throw new Error('The farm opens soon');
    const { data, error } = await this.sb.rpc(name, { p_id: this.id, p_secret: this.secret, ...args });
    if (error) throw new Error(error.message);
    return data;
  }
  async claimFarm() { this.keepFarm(await this.farmCall('farm_claim')); this.me.coins -= RULES.farm.coins; }
  async collectEggs(n = 1) {          // the oldest first, and the coins from the jar; 0: only the jar. Returns how many eggs you got
    const r = await this.farmCall('farm_collect', { p_n: n });
    Object.assign(this.me, { eggs: r.eggs, coins: r.coins }); this.keepFarm(r.farm);
    return r.got;
  }
  async leaveFarm() { this.me.coins = await this.farmCall('farm_leave'); await this.refreshFarm(); }
  async sellEggs(all = false) {
    const coins = await this.farmCall('sell_eggs', this.keeping(all));
    if (coins == null) return null;
    this.me.coins = coins; this.me.eggs = await this.farmCall('my_eggs') || 0; await this.refreshFarm();
    return coins;
  }
  async eatOmelette() {
    const coins = await this.farmCall('buy_omelette');
    await this.refreshFarm();
    if (coins == null) return null;
    this.me.coins = coins;
    if (this.stamina != null) this.setStamina(RULES.stamina.full);
    if (this.me.craving) await this.crave();
    return coins;
  }
  async refreshFarm() {
    const { data } = await this.sb.from('farm').select('*').order('id');
    data?.forEach(r => this.keepFarm(r));
  }
  // ---- the cow, pig and goat farm
  keepPasture(r) {                    // the newest state wins
    const old = this.pastures.find(p => p.id === r.id);
    if (old.rev >= r.rev) return;
    const p = { ...toPasture(r), gone: r.owner === old.owner && old.gone };
    this.pastures = this.pastures.map(o => (o === old ? p : o));
    this.emit('pasture', p, old);
    if (r.owner !== old.owner) this.askPastures();
  }
  async askPastures() {               // the owners' names, and who was away so long that somebody else may take over
    const { data } = await this.sb.rpc('pasture_owners');
    for (const p of this.pastures) { const who = data?.find(d => d.id === p.id); p.gone = !!who?.gone; if (who) this.heard(p.owner, who.name); }
  }
  async buyPasture(id) { this.keepPasture(await this.farmCall('pasture_buy', { p_farm: id })); this.me.coins -= KINDS[id].coins; }
  async collectGoods() {              // everything that waits. Returns how many you got
    const r = await this.farmCall('pasture_collect');
    this.me.goods = r.goods; this.keepPasture(r.farm);
    return r.got;
  }
  async leavePasture() {
    this.me.coins = await this.farmCall('pasture_leave');
    const { data } = await this.sb.from('pasture').select('*');
    data?.forEach(r => this.keepPasture(r));
  }
  // one thing from the farmers market. Returns { owner, share }: who got how much of the price (owner null: nobody)
  async buyGood(good) {
    const { data, error } = await this.sb.rpc('buy_goods', { p_id: this.id, p_secret: this.secret, p_good: good });
    if (error) throw new Error(error.code === 'PGRST202' ? 'The market opens soon' : error.code === 'P0001' ? error.message : 'That didn\'t go through. Try again.');
    Object.assign(this.me, { coins: data.coins, eggs: data.eggs, goods: data.goods });
    return { owner: data.owner, share: data.share };
  }
  async sellPastureGoods() {
    const coins = await this.farmCall('sell_goods');
    if (coins == null) return null;
    Object.assign(this.me, { coins, goods: {} });
    return coins;
  }
  // your field: like the garden beds
  async plantField(beds, crop) {
    this.keepFarm(await this.farmCall('field_plant', { p_beds: beds, p_crop: crop }));
    await this.refreshShed();
    if (this.gardens?.some(g => g.owner === this.id && g.robotAt)) await this.refreshGarden();      // the robot's seeds are kept with the garden
  }
  async pickField(bed, crop) {
    this.keepFarm(await this.farmCall('field_pick', { p_bed: bed }));
    this.me.basket = put(this.me.basket, crop);
  }
  async clearField(bed) { this.keepFarm(await this.farmCall('field_clear', { p_bed: bed })); }
  async removeGarden() {
    const id = this.gardens.find(g => g.owner === this.id)?.id;
    this.me.coins = await this.gardenCall('garden_remove');
    this.gardens = this.gardens.filter(g => g.id !== id);
    await Promise.all([this.refreshBasket(), this.refreshShed()]);
    return this.me.coins;
  }
}

// ---------------------------------------------------------------- offline (solo, saved in this browser)
class OfflineWorld extends World {
  constructor(id, secret, why) {
    super();
    Object.assign(this, { id, secret, online: false, why });
    const s = store.get('solo', {});
    this.village = { wood: s.wood ?? 0, stone: s.stone ?? 0 };
    this.cut = new Map((s.cut || []).map(([tree, c]) => [tree, typeof c === 'number' ? { at: c, wood: null, by: null } : c]));     // a number: saved before planting
    this.seedsOpen = !!s.seedsOpen;
    this.buildings = s.buildings || [];
    this.gardens = s.gardens || [];
    this.forester = s.forester || { jar: 0, tree: null, due: null, planted: 0, givers: [] };
    this.farms = s.farms || freshFarms();
    this.pastures = s.pastures || freshPastures();
    this.gate = s.gate || { stage: 1, tasks: [], points: 0 };                 // the castle: all tasks of this stage
    this.me = null;
    this.peers = new Map();
  }
  savedName() { return store.get('name'); }
  savedLook() { return store.get('look',1); }
  async nameTaken() { return false; }
  persist() {
    store.set('solo', { wood: this.village.wood, stone: this.village.stone, cut: [...this.cut], seedsOpen: this.seedsOpen, buildings: this.buildings, gardens: this.gardens, farms: this.farms, pastures: this.pastures, forester: this.forester, taken: this.taken, picked: this.picked, gate: this.gate, me: this.me });
  }
  async join(name, look, x, y) {
    store.set('name', name); store.set('look', look);
    const old = store.get('solo', {}).me;
    this.me = { id: this.id, name, look, x: old?.x ?? x, y: old?.y ?? y, coins: old?.coins ?? RULES.startCoins, carrying: old?.carrying ?? null, log: old?.log ?? null, tools: old?.tools ?? [], robots: old?.robots ?? [], parked: old?.parked ?? [], hats: old?.hats ?? [], hat: old?.hat ?? null, shoes: old?.shoes ?? [], shoe: old?.shoe ?? null, basket: old?.basket ?? {}, shed: old?.shed ?? {},
      fish: old?.fish ?? store.get('fish')?.bag ?? [], line: old?.line ?? null, eggs: old?.eggs ?? 0, goods: old?.goods ?? {}, finds: old?.finds ?? {}, stones: old?.stones ?? 0, shells: old?.shells ?? {}, shellPick: old?.shellPick, shellSold: old?.shellSold, shellBefore: old?.shellBefore, orders: old?.orders ?? { day: 0, done: [] } };                      // the bag in 'fish': caught before the tavern bought fish
    this.keepCraving({ what: null, left: 0, next: RULES.craving.first, happy: Math.max(0, ((old?.happyUntil ?? 0) - Date.now()) / 1000) });
    this.me.seen = old?.seen; this.setStamina(old?.stamina ?? RULES.stamina.full, null);
    await this.rest(null);
    if (!old) { this.me.x = x; this.me.y = y; }
    this.persist();
    this.askFinds(); this.askShells(); this.askCastle();
    this.emit('count', 1);
    return this.me;
  }
  async rename(name, look) {
    store.set('name', name); store.set('look', look);
    Object.assign(this.me, { name, look });
    this.persist();
    return this.me;
  }
  sendPos() {}
  retrack() {}
  sendAct() {}
  async sendChat() { return true; }
  savePos(x, y) { if (this.me) { Object.assign(this.me, { x, y, seen: Date.now() }); this.setStamina(this.stamina); this.persist(); } }
  async rest(kind) {                 // the time you were away counts as rest, as in the database
    const now = Date.now(), away = (now - (this.me.seen ?? now)) / 1000;
    this.setStamina(this.stamina + (away > 60 && !this.me.rest ? away * RULES.stamina.full / RULES.stamina.sit : 0), kind);
    this.me.seen = now; this.persist();
  }
  async chop(tree, wood) {
    const c = this.cut.get(tree), own = treeOwner(c);
    if (this.me.carrying || treeState(c) !== 'tree' || (wood === 'oak' && !this.me.tools.includes('axe'))) return false;
    if (!own && this.forest?.free <= RULES.trees.keep) return false;
    if (!this.canChop(wood)) return false;
    this.setStamina(this.stamina - this.costOf(wood), null);
    this.cut.set(tree, { ...c, at: null, by: null }); this.me.carrying = 'wood'; this.me.log = wood; this.countForest(); this.persist();
    return true;
  }
  async breakStone() {
    if (!this.canChop('stone')) return false;
    this.setStamina(this.stamina - this.costOf('stone'), null);
    this.me.coins += RULES.quarry.coins; this.village.stone += 1; this.persist();
    this.emit('village', this.village);
    return true;
  }
  async countForest() {
    const f = countTrees(this);
    if (!f) return;
    if (f.free <= RULES.trees.keep) this.seedsOpen = true;
    this.forest = { ...f, open: this.seedsOpen };
    this.emit('forest', this.forest);
    this.askForester();
  }
  // the same rules as _forester_work in the database. treeAt (set by site/main.js): where a tree stands
  async askForester() {
    const { price, workMs } = RULES.forester, now = Date.now(), h = { ...this.forester };
    clearTimeout(this.nextSeed);
    if (h.jar < price || !this.standing) return;
    const stumps = new Set(this.standing().filter(t => treeState(this.cut.get(t)) === 'stump')), grown = [];
    while (h.tree == null || !stumps.has(h.tree) || h.due <= now) {
      const from = h.tree == null ? null : this.treeAt(h.tree), far = (t) => { const [x, y] = this.treeAt(t); return from ? Math.hypot(x - from[0], y - from[1]) : t; };
      if (stumps.delete(h.tree)) { this.cut.set(h.tree, { ...this.cut.get(h.tree), at: h.due + RULES.trees.growMs, by: FORESTER }); h.planted++; grown.push(h.tree); }
      h.tree = [...stumps].reduce((best, t) => (best == null || far(t) < far(best) ? t : best), null);
      h.due = h.tree == null ? null : Math.min(h.due ?? now, now) + workMs;
      if (h.tree == null) break;
    }
    if (h.due) this.nextSeed = setTimeout(() => this.askForester(), h.due - now + 50);
    if (h.tree === this.forester.tree && h.due === this.forester.due && !grown.length) return;
    this.setForester(h); this.persist();
    for (const t of grown) this.emit('tree', t);
    if (grown.length) this.countForest();
  }
  async giveForester(n) {
    const h = this.forester, give = Math.min(n, RULES.forester.price - h.jar);
    if (give <= 0) throw new Error('The jar is full already');
    this.pay({ coins: give, wood: 0 });
    this.setForester({ ...h, jar: h.jar + give, givers: [{ name: this.me.name, coins: (h.givers[0]?.coins ?? 0) + give }] }); this.persist();
    await this.askForester();
  }
  async buyTreeSeeds(wood, n = 1) {
    if (!this.seedsOpen) throw new Error(`Tree seeds come when only ${RULES.trees.keep} trees are left`);
    const gift = wood === 'pine' && n === 1 && !this.me.coins && !this.me.carrying && !Object.keys(this.me.shed).some(k => k.startsWith('tree_'));
    if (!gift) this.pay({ coins: n * RULES.trees.seeds[wood], wood: 0 });
    this.me.shed = put(this.me.shed, 'tree_' + wood, n); this.persist();
  }
  async plantTree(tree, wood) {
    if (treeState(this.cut.get(tree)) !== 'stump') throw new Error('Something grows here already');
    if (!this.me.shed['tree_' + wood]) throw new Error('You have no seeds left. The greenhouse sells them.');
    this.me.shed = take(this.me.shed, 'tree_' + wood);
    this.cut.set(tree, { at: Date.now() + RULES.trees.growMs, wood, by: this.id }); this.countForest(); this.persist();
  }
  async deliver() {
    if (this.me.carrying !== 'wood') return null;
    const logs = logsOf(this.me);
    this.me.coins += payOf(this.me); this.me.carrying = this.me.log = null; this.village.wood += logs; this.persist();
    this.emit('village', this.village);
    return this.me.coins;
  }
  async removeBuilding(bid) {
    const b = this.buildings.find(o => o.id === bid);
    if (!b) return null;
    for (const kind of b.shown ?? []) this.me.finds = put(this.me.finds, kind);
    this.buildings = this.buildings.filter(o => o !== b); this.me.coins += homeRefund(b); this.persist();
    return this.me.coins;
  }
  async buyTool(tool) {
    const t = RULES.fishing.nets.find(n => n.id === tool) || RULES.skates[tool] || RULES.tools[tool], level = RULES.fishing.nets.indexOf(t);
    if (!t || this.me.coins < t.price || this.me.tools.includes(tool) || (level > 0 && !this.me.tools.includes(RULES.fishing.nets[level - 1].id))) return null;
    if (level >= 0) this.me.line = null;                                      // a new net starts empty
    this.me.coins -= t.price; this.me.tools = [...this.me.tools, tool]; this.persist();
    return this.me.coins;
  }
  async buyBuddy(robot) {
    if (this.me.robots.includes(robot) || this.me.parked.includes(robot)) throw new Error('This robot already lives with you');
    this.needHome(RULES.robots[robot]);
    this.pay({ coins: RULES.robots[robot].price, wood: 0 });
    this.me.robots = [...this.me.robots, robot]; this.persist();
  }
  async setRobot(robot, on) {
    if (!(on ? this.me.parked : this.me.robots).includes(robot)) throw new Error('That robot does not live with you');
    moveRobot(this.me, robot, on); this.persist();
  }
  async buyHat(hat) {
    if (this.me.hats.includes(hat)) throw new Error('This hat is yours already');
    this.pay({ coins: RULES.hats[hat].price, wood: 0 });
    this.me.hats = [...this.me.hats, hat]; this.me.hat = hat; this.persist();
  }
  async buyShoes(shoe) {
    if (this.me.shoes.includes(shoe)) throw new Error('These shoes are yours already');
    this.pay({ coins: RULES.shoes[shoe].price, wood: 0 });
    this.me.shoes = [...this.me.shoes, shoe]; this.me.shoe = shoe; this.persist();
  }
  async wearShoes(shoe) {
    if (shoe && !this.me.shoes.includes(shoe)) throw new Error('These shoes are not yours');
    this.me.shoe = shoe; this.persist();
  }
  async wearHat(hat) {
    if (hat && !this.me.hats.includes(hat)) throw new Error('This hat is not yours');
    this.me.hat = hat; this.persist();
  }
  // ---- the castle: the same rules as the database functions. castleSkew: the test's clock runs ahead
  async askCastle() {
    if (this.me.stones == null) return;
    const R = RULES.castle, now = Date.now() + (this.castleSkew || 0), c = this.gate;
    const undone = () => c.tasks.filter(t => t.got < t.need), open = () => undone().filter(t => t.endsAt);
    while (!castleOver(c) && !undone().length) { if (c.tasks.length) c.stage++; if (!castleOver(c)) c.tasks = drawTasks(c.stage, R.tasks[0] + Math.floor(Math.random() * (R.tasks[1] - R.tasks[0] + 1))); else c.tasks = []; }
    const last = Math.max(0, ...c.tasks.map(t => t.place));
    for (const t of open()) if (t.endsAt <= now) { t.endsAt = null; t.place += last + 1; }
    for (let next; open().length < R.open && (next = undone().filter(t => !t.endsAt).sort((a, b) => open().some(o => o.item === a.item) - open().some(o => o.item === b.item) || a.place - b.place)[0]);) next.endsAt = now + R.taskMs;
    const items = {};
    for (const t of c.tasks) { const i = items[t.item] ??= [0, 0]; i[0] += t.got; i[1] += t.need; }
    this.gate = c; this.persist();
    this.setCastle({ stage: c.stage, rev: (this.castle?.rev ?? 0) + 1, count: c.tasks.length, done: c.tasks.length - undone().length, items, helpers: c.points ? [{ name: this.me.name, points: c.points }] : [],
      tasks: open().sort((a, b) => a.endsAt - b.endsAt || a.place - b.place).map(({ place, ...t }) => ({ ...t, endsAt: t.endsAt - (this.castleSkew || 0) })) });
    clearTimeout(this.nextTask);
    if (open().length) this.nextTask = setTimeout(() => this.askCastle(), Math.min(2 * 60000, Math.min(...open().map(t => t.endsAt)) - now + 50));
  }
  castleTask(nr) {
    const t = this.gate.tasks.find(o => o.nr === nr && o.got < o.need && o.endsAt > Date.now() + (this.castleSkew || 0));
    if (!t) { this.askCastle(); throw new Error('This task is over. Have a look at what comes next.'); }
    return t;
  }
  async castleAdd(t, n, points = n) { t.got += n; this.gate.points = (this.gate.points || 0) + points; await this.askCastle(); return n; }
  async breakCastleStone() {
    if (this.me.stones >= RULES.castle.bag) throw new Error('Ten stones are all you can carry. Bring them to the building site.');
    if (!this.canChop('stone')) return null;
    this.setStamina(this.stamina - this.costOf('stone'), null); this.me.stones++; this.persist();
    return 1;
  }
  async castleBuild(nr) {
    const t = this.castleTask(nr), { me } = this, R = RULES.castle, { tool } = R.stages[this.gate.stage - 1];
    if (!me.tools.includes(tool)) throw new Error('You need the tool of this stage. The tool shop sells it.');
    if (!BUILT.includes(t.item)) throw new Error('This is something to bring, not to build');
    const n = Math.min(t.item === 'stone' ? R.load : 2, castleHas(me, t.item), t.need - t.got);
    if (!n) throw new Error(t.item === 'stone' ? 'You have no stones with you. Break some at the quarry.' : 'You have no log with you. Chop a tree first.');
    if (!this.canChop('stone')) return null;
    this.setStamina(this.stamina - this.costOf('stone'), null);
    if (t.item === 'stone') me.stones -= n;
    if (t.item === 'wood') me.carrying = me.log = null;
    return this.castleAdd(t, n);
  }
  async castleGive(nr, most, { coins = false, find = null } = {}) {
    const t = this.castleTask(nr), { me } = this, R = RULES.castle, { item } = t, missing = t.need - t.got;
    let n = Math.min(most, missing);
    if (BUILT.includes(item)) throw new Error('This is built, not brought');
    if (find) {
      if (item !== 'shell' || !me.finds[find]) throw new Error('Nobody asked for this');
      me.finds = take(me.finds, find);
      return this.castleAdd(t, Math.min(R.find, missing));
    }
    if (coins || item === 'coins' || DISHES.includes(item)) {
      if (!R.coin[item]) throw new Error('Coins can\'t replace these');
      this.pay({ coins: n * R.coin[item], wood: 0 });
      return this.castleAdd(t, n, item === 'coins' ? Math.floor(n / R.point) : n);
    }
    n = Math.min(n, castleHas(me, item));
    if (!n) throw new Error('You have none of these with you');
    if (item === 'shell') { let left = n; for (const kind of Object.keys(me.shells).sort((a, b) => me.shells[b] - me.shells[a] || (a < b ? -1 : 1))) { const k = Math.min(left, me.shells[kind] - 1); if (k) me.shells = take(me.shells, kind, k); left -= k; } }
    else if (item === 'egg') me.eggs -= n;
    else if (item === 'fish') { const cheap = me.fish.map((f, i) => i).sort((a, b) => fishPay(me.fish[a].name) - fishPay(me.fish[b].name) || a - b).slice(0, n); me.fish = me.fish.filter((_, i) => !cheap.includes(i)); }
    else if (item === 'veg') { let left = n; for (const crop of Object.keys(me.basket).sort((a, b) => RULES.garden.crops[a].pay - RULES.garden.crops[b].pay)) { const k = Math.min(left, me.basket[crop]); if (k) me.basket = take(me.basket, crop, k); left -= k; } }
    else me.goods = take(me.goods, item, n);
    return this.castleAdd(t, n);
  }
  async buyCastleTool(tool) {
    if (RULES.castle.stages.findIndex(s => s.tool === tool) >= this.gate.stage) throw new Error('This tool comes with a later stage');
    if (this.me.tools.includes(tool)) throw new Error('You have this tool already');
    this.pay({ coins: RULES.castle.tools[tool].price, wood: 0 }); this.me.tools = [...this.me.tools, tool]; this.persist();
  }
  async castleStonesBack() { this.village.stone += this.me.stones; this.me.coins += this.me.stones * RULES.quarry.coins; this.me.stones = 0; this.persist(); this.emit('village', this.village); }
  // ---- special finds: the same rules as the database functions. findSkew: the test's clock runs ahead
  taken = store.get('solo', {}).taken ?? [];
  askFinds() {
    if (NO_FINDS()) return;
    clearTimeout(this.nextFind);
    const now = Date.now() + (this.findSkew || 0), { everyMs, lastsMs } = RULES.finds, slots = findSlots(now);
    this.taken = this.taken.filter(s => slots.includes(s));
    this.setFinds(slots.filter(s => !this.taken.includes(s)).map(slot => ({ slot, kind: this.nextKind?.[slot] ?? kindOfFind(slot), until: Date.now() + slot * everyMs + lastsMs - now })));
    this.nextFind = setTimeout(() => this.askFinds(), (slots[0] + 1) * everyMs - now + 50);
  }
  async pickFind(slot) {
    const f = this.finds.find(o => o.slot === slot);
    if (!f || f.until <= Date.now()) throw new Error('It is gone. Somebody was faster.');
    this.taken = [...this.taken, slot]; this.me.finds = put(this.me.finds, f.kind); this.persist();
    this.setFinds(this.finds.filter(o => o !== f));
  }
  // ---- sea shells: the same rules as the database functions. tideSkew: the test's clock runs ahead
  picked = store.get('solo', {}).picked ?? { tide: 0, taken: 0 };
  askShells() {
    if (NO_SHELLS()) return;
    clearTimeout(this.nextTide);
    const { everyMs, each } = RULES.shells, now = Date.now() + (this.tideSkew || 0), tide = Math.floor(now / everyMs), left = (tide + 1) * everyMs - now;
    this.me.shells ??= {}; this.me.shellPick ??= RULES.shells.first; this.me.shellSold ??= {};
    const was = this.me.shellBefore, pick = was && was.tide === tide ? was.pick : this.me.shellPick;       // a new choice counts from the next tide on
    this.setShells({ tide, until: Date.now() + left, kinds: Array.from({ length: each }, (_, i) => this.nextShell?.[i] ?? kindOfShell(this.id, tide, i, pick)), taken: this.picked.tide === tide ? this.picked.taken : 0 });
    this.nextTide = setTimeout(() => this.askShells(), left + 50);
  }
  async pickShell(i) {
    const { tide, taken, kinds, until } = this.shells;
    if (until <= Date.now()) throw new Error('The sea has taken it back.');
    if (taken & (1 << i)) throw new Error('You have this one already');
    this.me.shells = put(this.me.shells, kinds[i]); this.picked = { tide, taken: taken | (1 << i) }; this.persist();
    this.setShells({ ...this.shells, taken: this.picked.taken });
  }
  async chooseShells(of) {
    const { me } = this, { tide } = this.shells;
    if (me.shellBefore?.tide !== tide) me.shellBefore = { tide, pick: me.shellPick };
    me.shellPick = of; this.persist();
  }
  async sellShells(of = null) {
    const { me } = this, spare = spareShells(me.shells);
    if (of) {
      const all = shellsOf(of);
      if (!all.every(k => me.shells[k])) throw new Error('This collection is not complete yet');
      for (const k of all) me.shells = take(me.shells, k);
      me.coins += RULES.shells.full; me.shellSold = put(me.shellSold, of);
    } else {
      if (!spare.n) throw new Error('You have no spare shells');
      me.shells = Object.fromEntries(Object.keys(me.shells).map(k => [k, 1])); me.coins += spare.worth;
    }
    this.persist();
  }
  // hearts and letters need friends: only the test mode has any here (TrialWorld)
  async askFriends() {} async askLetters() {}
  befriend(id, n) {
    const { day } = RULES.hearts, friends = this.friends.map(f => { const more = f.id === id ? Math.min(n, day - f.today) : 0; return { ...f, points: f.points + more, today: f.today + more }; });
    this.setFriends({ friends: friends.sort((a, b) => b.points - a.points), scarf: this.me.scarf });
  }
  async deed(friend, what) { if (this.friend(friend)) this.befriend(friend, RULES.hearts.for[what]); }
  async wearScarf(friend = null) {
    if (friend && heartsOf(this.friend(friend)?.points ?? 0) < RULES.hearts.scarf) throw new Error('You need three hearts together first');
    this.setFriends({ friends: this.friends, scarf: friend });
  }
  async sendLetter(to, body, gift = null) {
    const { me } = this, R = RULES.letters, said = body.trim();
    if (!said || said.length > R.long) throw new Error('A letter has 1 to 240 letters');
    this.posted ??= [];
    if (this.posted.filter(p => p.to === to).length >= R.wait) throw new Error('Three of your letters still wait there. Let your friend read them first.');
    if (gift && !(gift.n >= 1 && gift.n <= R[gift.kind])) throw new Error('That does not fit into a letter');
    if (gift?.kind === 'coins') this.pay({ coins: gift.n, wood: 0 });
    if (gift?.kind === 'crop') { if (!(me.basket[gift.item] >= gift.n)) throw new Error('You don\'t have that many'); me.basket = take(me.basket, gift.item, gift.n); }
    if (gift?.kind === 'shell') this.useSpare(gift.item);
    this.posted.push({ to, body: said, gift }); await this.befriendIf(to, RULES.hearts.for.letter);
  }
  async befriendIf(id, n) { if (this.friend(id)) this.befriend(id, n); }
  async openLetter(id) {
    const l = this.letters.find(o => o.id === id), { me } = this;
    if (!l || l.opened) throw new Error('This letter is open already');
    if (l.gift?.kind === 'coins') me.coins += l.gift.n;
    if (l.gift?.kind === 'crop') me.basket = put(me.basket, l.gift.item, l.gift.n);
    if (l.gift?.kind === 'shell') me.shells = put(me.shells, l.gift.item);
    this.setLetters(this.letters.map(o => (o === l ? { ...l, opened: true } : o)).sort((a, b) => !!a.opened - !!b.opened || b.id - a.id));
    return { body: l.body, gift: l.gift };
  }
  async burnLetter(id) { this.setLetters(this.letters.filter(l => l.id !== id || !l.opened)); }
  async water(garden, i) {
    const old = this.gardens.find(g => g.id === garden);
    if (!old) throw new Error('This garden is gone');
    if (old.owner === this.id) throw new Error('Only a friend can water your garden');
    const g = tend(old), bed = g.beds[i];
    if (!bed) throw new Error('Nothing grows here');
    if (ripeAt(bed) <= Date.now()) throw new Error('This is ripe already');
    if (isWet(bed)) throw new Error('This bed has had its water');
    const at = bed.at - RULES.garden.crops[bed.crop].minutes * 60000 * RULES.garden.water;
    await this.befriendIf(old.owner, RULES.hearts.for.water);
    return this.saveGarden({ ...g, beds: g.beds.map((b, k) => (k === i ? { ...bed, at, wet: bed.n } : b)) });
  }
  helped = [];
  async helpers(seen = 0) { return this.helped = this.helped.filter(h => h.id > seen); }
  // swaps need friends: only the test mode has any here (TrialWorld)
  useSpare(kind) { if (!(this.me.shells[kind] > 1)) throw new Error('You have no spare one of these'); this.me.shells = take(this.me.shells, kind); }
  async askSwaps(seen = []) { if (this.swaps) this.setSwaps(this.swaps, this.swapsDone.filter(s => !seen.includes(s.id))); }
  async offerSwap(give, want) {
    if (this.swaps.filter(s => s.owner === this.id).length >= RULES.shells.offers) throw new Error('You have three swaps open already');
    this.useSpare(give); this.swapId = (this.swapId ?? 100) + 1;
    this.setSwaps([...this.swaps, { id: this.swapId, owner: this.id, name: this.me.name, give, want }], this.swapsDone);
  }
  async cancelSwap(id) {
    const s = this.swaps.find(o => o.id === id && o.owner === this.id);
    if (!s) throw new Error('This swap is gone');
    this.me.shells = put(this.me.shells, s.give); this.setSwaps(this.swaps.filter(o => o !== s), this.swapsDone);
  }
  async takeSwap(id) {
    const s = this.swaps.find(o => o.id === id);
    if (!s) throw new Error('Somebody was faster. This swap is gone.');
    this.useSpare(s.want); this.me.shells = put(this.me.shells, s.give); this.setSwaps(this.swaps.filter(o => o !== s), this.swapsDone);
  }
  async sellFind(kind, n = 1) {
    if (n < 1 || (this.me.finds[kind] || 0) < n) throw new Error('You don\'t have that many');
    this.me.finds = take(this.me.finds, kind, n); this.me.coins += n * RULES.finds.kinds[kind].pay; this.persist();
  }
  async showFind(kind) {
    const shown = this.myHome()?.shown ?? [];
    if (!this.myHome()) throw new Error('You have no home yet');
    if (shown.includes(kind)) throw new Error('One of these stands there already');
    if (!this.me.finds[kind]) throw new Error('You don\'t have that many');
    this.me.finds = take(this.me.finds, kind); this.showStand([...shown, kind]); this.persist();
  }
  async unshowFind(kind) {
    const shown = this.myHome()?.shown ?? [];
    if (!shown.includes(kind)) throw new Error('It does not stand there');
    this.me.finds = put(this.me.finds, kind); this.showStand(shown.filter(k => k !== kind)); this.persist();
  }
  async paintHome(part, color) {
    const b = this.buildings.find(o => o.owner === this.id && o.kind === 'home'), { price, home } = RULES.paint[part];
    if (!b) throw new Error('You have no home yet');
    if (b.doneAt > Date.now()) throw new Error('The builders are still busy');
    if (b.level < home) throw new Error(`The roof needs a home of level ${home}`);
    if ((b[part] ?? null) === color) throw new Error('It has this colour already');
    if (color) this.pay({ coins: price, wood: 0 });
    b[part] = color; this.persist();
    return b;
  }
  async drink(kind = 'cider') {
    const { price, gives } = RULES.drinks[kind];
    if (this.me.coins < price) return null;
    this.me.coins -= price; this.setStamina(this.stamina + gives); this.ate(kind); this.persist();
    return this.me.coins;
  }
  // ---- cravings: the same rules as the database functions
  get menu() { return 2; }
  async crave() {
    const { me } = this, now = Date.now(), { every, lasts } = RULES.craving;
    if (me.craving?.until <= now) Object.assign(me, { craving: null, craveNext: now + every * 1000 });
    if (me.craving?.what === 'omelette' && !this.kitchen) me.craving.what = this.pickCraving();
    if (!me.craving && me.craveNext <= now && !this.happy) me.craving = { what: this.pickCraving(), until: now + lasts * 1000 };
    this.persist();
  }
  pickCraving() {
    const all = [...Object.keys(RULES.drinks), ...(this.kitchen ? Array(4).fill('omelette') : []), ...(this.company().length ? Array(4).fill('company') : [])];
    return all[Math.floor(Math.random() * all.length)];
  }
  ate(what) {
    const want = this.craving, people = this.company();
    if (want === what || (want === 'company' && (!people.length || people.some(p => p.d <= RULES.craving.near)))) this.glow(true);
  }
  glow(met) {
    const now = Date.now(), { happy, every } = RULES.craving;
    this.me.happyUntil = now + happy * 1000;
    if (met) Object.assign(this.me, { craving: null, craveNext: now + every * 1000 });
  }
  async treat(friend, what) {         // solo only for trying it out
    const { price } = what === 'omelette' ? RULES.omelette : RULES.drinks[what];
    if (this.me.coins < price) return null;
    this.me.coins -= price; this.glow(false); this.persist();
    return this.me.coins;
  }
  async build(kind, x, y, yaw) {
    if (this.buildings.some(b => b.kind === 'home')) throw new Error('You already have a home');
    this.pay(RULES.homes[0]);
    const b = { id: rid(8), owner: this.id, kind, level: 1, paid: RULES.homes[0].coins, x, y, yaw, doneAt: Date.now() + RULES.buildMs };
    this.buildings.push(b); this.persist();
    this.emit('village', this.village);
    return b;
  }
  needHome({ name, home = 0 }) {
    if (home > (this.buildings.find(b => b.owner === this.id && b.kind === 'home')?.level ?? 0)) throw new Error(`${name} needs a home of level ${home}`);
  }
  pay({ coins, wood, stone = 0 }) {
    if (this.village.stone == null) stone = 0;                     // an island without a quarry
    if (this.village.wood < wood) throw new Error(`The wood workshop needs ${wood} wood`);
    if (stone && this.village.stone < stone) throw new Error(`The quarry needs ${stone} stone`);
    if (this.me.coins < coins) throw new Error(`You need ${coins} coins`);
    this.me.coins -= coins; this.village.wood -= wood; if (stone) this.village.stone -= stone;
  }
  async upgradeHome(bid) {
    const b = this.buildings.find(o => o.id === bid);
    if (!b || b.level >= RULES.homes.length) throw new Error('This home is already the finest');
    if (b.doneAt > Date.now()) throw new Error('The builders are still busy');
    this.pay(RULES.homes[b.level]);
    b.paid = (b.paid ?? priceUpTo(b.level)) + RULES.homes[b.level].coins;
    b.level += 1; b.doneAt = Date.now() + RULES.buildMs; this.persist();
    this.emit('village', this.village);
    return b;
  }
  // ---- gardens: the same rules as the database functions
  myGarden() {
    const g = this.gardens.find(o => o.owner === this.id);
    if (!g) throw new Error('You have no garden yet');
    return tend(g);
  }
  saveGarden(g) {
    g = { ...g, rev: g.rev + 1 };
    this.gardens = [...this.gardens.filter(o => o.id !== g.id), g];
    this.persist(); this.emit('garden', g);
    return g;
  }
  async buySeeds(item, n = 1) {
    const plot = item === 'plot';
    if (plot && (this.me.shed.plot || this.gardens.some(g => g.owner === this.id))) throw new Error('One garden is enough for one gardener');
    this.pay({ coins: n * (plot ? RULES.garden.coins : RULES.garden.crops[item].seed), wood: 0 });
    const g = this.gardens.find(o => o.owner === this.id);
    if (g?.robotAt && !plot && !isFruit(item)) { const now = tend(g); this.saveGarden({ ...now, seeds: put(now.seeds, item, n) }); }
    else this.me.shed = put(this.me.shed, item, n);
    this.persist();
  }
  async makeGarden(x, y, yaw) {
    if (this.gardens.some(g => g.owner === this.id)) throw new Error('You already have a garden');
    if (!this.me.shed.plot) throw new Error('Buy a garden plot at the greenhouse first');
    this.pay({ coins: 0, wood: RULES.garden.wood }); this.emit('village', this.village);
    this.me.shed = take(this.me.shed, 'plot');
    return this.saveGarden({ id: rid(8), owner: this.id, x, y, yaw, beds: Array(9).fill(null), crate: {}, seeds: {}, robotAt: null, rev: 0 });
  }
  async plant(beds, crop) {
    const g = this.myGarden(), c = RULES.garden.crops[crop];
    if (beds.some(i => (i >= VEG_BEDS) !== !!c.fruit)) throw new Error('That does not grow in this bed');
    if (beds.some(i => g.beds[i])) throw new Error('Something grows here already');
    if ((shedOf(this.me, g)[crop] || 0) < beds.length) throw new Error('You have no seeds left. The greenhouse sells them.');
    const seeds = g.robotAt && !c.fruit ? take(g.seeds, crop, beds.length) : g.seeds;
    if (seeds === g.seeds) this.me.shed = take(this.me.shed, crop, beds.length);
    return this.saveGarden({ ...g, seeds, beds: g.beds.map((b, i) => (beds.includes(i) ? { crop, at: Date.now(), n: 0 } : b)) });
  }
  async pick(i) {
    const g = this.myGarden(), bed = g.beds[i];
    if (!bed) throw new Error('Nothing grows here');
    if (ripeAt(bed) > Date.now()) throw new Error('Not ripe yet');
    this.me.basket = put(this.me.basket, bed.crop);
    const next = RULES.garden.crops[bed.crop].fruit ? { ...bed, at: Date.now(), n: bed.n + 1 } : null;
    return this.saveGarden({ ...g, beds: g.beds.map((b, k) => (k === i ? next : b)) });
  }
  // Solo you are alone, so this is only for trying it out: the neighbour's garden, and what a neighbour took from yours
  async steal(garden, i, crop, thief = this.id) {
    const row = this.gardens.find(o => o.id === garden);
    if (!row) throw new Error('This garden is gone');
    if (row.owner === thief) throw new Error('This is your own garden');
    const g = tend(row), bed = g.beds[i];
    if (!bed) throw new Error('Nothing grows here');
    if (ripeAt(bed) > Date.now()) throw new Error('Not ripe yet');
    if (!canSteal(g, bed.crop)) throw new Error(stealLimit(bed.crop));
    if (thief === this.id) this.me.basket = put(this.me.basket, bed.crop);
    if (row.owner === this.id) this.stolen.push({ id: ++this.stolenId, name: this.nameOf(thief), crop: bed.crop, at: Date.now() });
    const next = isFruit(bed.crop) ? { ...bed, at: Date.now(), n: bed.n + 1 } : null;
    return this.saveGarden({ ...g, beds: g.beds.map((b, k) => (k === i ? next : b)) });
  }
  stolen = []; stolenId = 0;
  async thefts(seen = 0) { return (this.stolen = this.stolen.filter(t => t.id > seen)).slice(); }
  async clearBed(i) { const g = this.myGarden(); return this.saveGarden({ ...g, beds: g.beds.map((b, k) => (k === i ? null : b)) }); }
  async emptyCrate() {
    const g = this.myGarden();
    for (const [crop, n] of Object.entries(g.crate)) this.me.basket = put(this.me.basket, crop, n);
    return this.saveGarden({ ...g, crate: {}, robotAt: g.robotAt && Date.now() });
  }
  async buyRobot() {
    const g = this.myGarden();
    if (g.robotAt) throw new Error('You already have a robot');
    this.needHome(RULES.garden.robot);
    this.pay({ coins: RULES.garden.robot.price, wood: 0 });
    const veg = Object.entries(this.me.shed).filter(([crop]) => RULES.garden.crops[crop] && !isFruit(crop));
    this.me.shed = Object.fromEntries(Object.entries(this.me.shed).filter(([crop]) => !veg.some(([v]) => v === crop)));
    return this.saveGarden({ ...g, seeds: Object.fromEntries(veg), robotAt: Date.now() });
  }
  forSale(all) { return all ? { kept: { basket: {}, fish: [], eggs: 0 }, rest: this.me } : this.goods(); }
  async fillOrder(slot) {
    const { day, list } = this.orders, order = list[slot], { me } = this;
    if (order.done) throw new Error('You did this order already');
    if (!canFill(me, order)) throw new Error('Something is still missing for this order');
    const give = Object.fromEntries(order.needs.map(line => lineFrom(me, line))), { rest } = setAside(me, give);
    if (Object.keys(give).some(item => item.startsWith('log_'))) me.carrying = me.log = null;
    Object.assign(me, rest, { coins: me.coins + order.pay, orders: { ...me.orders, day, done: [...(me.orders.day === day ? me.orders.done : []), slot] } });
    this.persist();
  }
  async sellHarvest(all = false) {
    const { kept, rest } = this.forSale(all), worth = worthOf(rest.basket);
    if (!worth) return null;
    this.me.coins += worth; this.me.basket = kept.basket; this.persist();
    return this.me.coins;
  }
  // ---- fishing: the same rules as the database functions
  async castLine(id) {
    const nets = netsOf(this.me), net = nets.find(n => n.id === id) ?? nets.at(-1), room = fishBag(this.me) - this.me.fish.length;
    if (this.me.carrying || room <= 0) return null;
    const [least, most] = net?.brings ?? [1, 1], n = least + Math.floor(Math.random() * (most - least + 1));
    this.me.line = [].concat(this.me.line ?? Array.from({ length: n }, () => pickFish(Math.random, net?.w))).slice(0, room);      // walk off and they are still there next time
    this.persist();
    return this.me.line;
  }
  async landFish() {
    if (!this.me.line) return false;
    this.me.fish = [...this.me.fish, ...[].concat(this.me.line)]; this.me.line = null; this.persist();
    return true;
  }
  async releaseFish(i) { this.me.fish = this.me.fish.filter((_, k) => k !== i); this.persist(); }
  async sellFish(all = false) {
    const { kept, rest } = this.forSale(all);
    if (!rest.fish.length) return null;
    this.me.coins += fishWorth(rest.fish); this.me.fish = kept.fish; this.persist();
    return this.me.coins;
  }
  // ---- the farm: the same rules as the database functions
  setFarm(f, change) { const next = { ...f, ...change, rev: f.rev + 1 }; this.farms = this.farms.map(o => (o.id === f.id ? next : o)); this.persist(); this.emit('farm', next, f); }
  myFarm() { if (!this.farm) throw new Error('Only a farmer can do that'); return this.farm; }
  async claimFarm() {
    if (this.farm) throw new Error('You are a farmer already');
    if (this.pasture) throw new Error(ONE_FARM);
    const f = this.farms.find(o => !o.owner);
    if (!f) throw new Error('The island has two farmers already');
    this.needHome(RULES.farm); this.pay(RULES.farm); this.emit('village', this.village);
    this.setFarm(f, { owner: this.id, name: this.me.name, laidAt: Date.now(), jar: 0, beds: Array(9).fill(null) });
  }
  async collectEggs(n = 1) {
    const f = this.myFarm(), got = Math.min(n, eggsLaid(f)), { nests, eggMs } = RULES.farm;
    this.me.eggs += got; this.me.coins += f.jar;
    this.setFarm(f, { laidAt: Math.max(f.laidAt, Date.now() - nests * eggMs) + got * eggMs, taken: f.taken + got, jar: 0 });
    return got;
  }
  async leaveFarm() {
    const f = this.myFarm();
    this.me.coins += farmRefund + f.jar; this.setFarm(f, { owner: null, name: null, jar: 0, beds: Array(9).fill(null) });
  }
  setPasture(p, change) { const next = { ...p, ...change, rev: p.rev + 1 }; this.pastures = this.pastures.map(o => (o.id === p.id ? next : o)); this.persist(); this.emit('pasture', next, p); }
  myPasture() { if (!this.pasture) throw new Error('This is not your farm'); return this.pasture; }
  async buyPasture(id) {
    const p = this.pastures.find(o => o.id === id), k = KINDS[id];
    if (this.farm || this.pasture) throw new Error(ONE_FARM);
    if (p.owner) throw new Error('This farm belongs to somebody already');
    this.needHome({ name: 'The ' + k.name, home: RULES.pastures.home }); this.pay(k); this.emit('village', this.village);
    this.setPasture(p, { owner: this.id, madeAt: Date.now() });
  }
  async collectGoods() {
    const p = this.myPasture(), { good, most, everyMs } = KINDS[p.id], got = goodsWaiting(p);
    if (!got) return 0;
    this.me.goods = put(this.me.goods, good, got);
    this.setPasture(p, { madeAt: Math.max(p.madeAt, Date.now() - most * everyMs) + got * everyMs });
    return got;
  }
  async leavePasture() { const p = this.myPasture(); this.me.coins += pastureRefund(p.id); this.setPasture(p, { owner: null }); }
  async buyGood(good) {          // solo: nobody else gets a share
    const { price } = RULES.market.goods[good];
    if (this.me.coins < price) throw new Error(`You need ${price} coins`);
    this.me.coins -= price;
    if (good === 'egg') this.me.eggs += 1; else this.me.goods = put(this.me.goods, good, 1);
    this.persist();
    return { owner: null, share: 0 };
  }
  async sellPastureGoods() {
    const worth = goodsPay(this.me.goods);
    if (!worth) return null;
    this.me.coins += worth; this.me.goods = {}; this.persist();
    return this.me.coins;
  }
  async sellEggs(all = false) {
    const { kept, rest: { eggs: n } } = this.forSale(all), f = this.farm ?? this.farms.find(o => !o.owner) ?? this.farms[0];
    if (!n) return null;
    this.me.coins += n * RULES.farm.pay; this.me.eggs = kept.eggs; this.setFarm(f, { kitchen: f.kitchen + n });
    return this.me.coins;
  }
  async eatOmelette() {
    const f = this.farms.reduce((a, b) => (b.kitchen > a.kitchen ? b : a));                     // the eggs of whoever has the most in the kitchen
    if (!f.kitchen || this.me.coins < RULES.omelette.price) return null;
    this.me.coins -= RULES.omelette.price; this.setStamina(RULES.stamina.full); this.ate('omelette');
    this.setFarm(f, { kitchen: f.kitchen - 1, jar: f.jar + (f.owner && f.owner !== this.id ? RULES.farm.share : 0) });
    return this.me.coins;
  }
  async plantField(beds, crop) {
    const f = this.myFarm(), c = RULES.garden.crops[crop], mine = this.gardens.find(o => o.owner === this.id), g = mine && tend(mine);
    if (beds.some(i => (i >= VEG_BEDS) !== !!c.fruit)) throw new Error('That does not grow in this bed');
    if (beds.some(i => f.beds[i])) throw new Error('Something grows here already');
    if ((shedOf(this.me, g)[crop] || 0) < beds.length) throw new Error('You have no seeds left. The greenhouse sells them.');
    if (g?.robotAt && !c.fruit) this.saveGarden({ ...g, seeds: take(g.seeds, crop, beds.length) });
    else this.me.shed = take(this.me.shed, crop, beds.length);
    this.setFarm(f, { beds: f.beds.map((b, i) => (beds.includes(i) ? { crop, at: Date.now(), n: 0 } : b)) });
  }
  async pickField(i) {
    const f = this.myFarm(), bed = f.beds[i];
    if (!bed) throw new Error('Nothing grows here');
    if (ripeAt(bed) > Date.now()) throw new Error('Not ripe yet');
    this.me.basket = put(this.me.basket, bed.crop);
    this.setFarm(f, { beds: f.beds.map((b, k) => (k !== i ? b : isFruit(bed.crop) ? { ...bed, at: Date.now(), n: bed.n + 1 } : null)) });
  }
  async clearField(i) { const f = this.myFarm(); this.setFarm(f, { beds: f.beds.map((b, k) => (k === i ? null : b)) }); }
  async removeGarden() {
    const g = await this.emptyCrate();
    for (const [crop, n] of Object.entries(g.seeds ?? {})) this.me.shed = put(this.me.shed, crop, n);
    this.gardens = this.gardens.filter(o => o.id !== g.id); this.me.coins += gardenRefund(g); this.persist();
    return this.me.coins;
  }
}

// ?demo=home, ?demo=homes, ?demo=garden, ?demo=robots, ?demo=plant, ?demo=clover, ?demo=stamina, ?demo=fish, ?demo=farm and ?demo=orders: try things out with full pockets. Nothing is saved, your own game stays as it is.
class TrialWorld extends OfflineWorld {
  constructor(...a) { super(...a); this.village = { wood: 400, stone: /demo=quarry/.test(location.search) ? 36 : 200 }; this.cut = new Map(); this.gardens = []; this.seedsOpen = false; this.forester = { jar: 0, tree: null, due: null, planted: 0, givers: [] };
    this.farms = freshFarms(); this.pastures = freshPastures(); this.gate = { stage: 1, tasks: [], points: 0 };
    // the robots and the farms ask for a home: one out at sea, never drawn
    this.buildings = /demo=(garden|robots|farm|animals)/.test(location.search) ? [{ id: 'trial', owner: this.id, kind: 'home', level: 4, x: -380, y: -310, yaw: 0, doneAt: 0 }]
      : /demo=quarry/.test(location.search) ? [{ id: 'trial', owner: this.id, kind: 'home', level: 3, x: -60, y: 18, yaw: 0.6, doneAt: 0 }] : [];      // a real one near the quarry, four stones short of the next level
  }
  async join(name, look, x, y) {
    this.me = { id: this.id, name, look, x, y, coins: 3000, carrying: null, log: null, tools: ['hammer'], robots: [], parked: [], hats: [], hat: null, shoes: [], shoe: null, basket: {}, shed: {}, fish: [], line: null, eggs: 0, goods: {}, finds: {}, shells: {}, orders: null };      // no orders in the other test modes: the tavern buys everything there
    this.taken = []; this.askFinds(); this.picked = { tide: 0, taken: 0 }; this.askShells(); this.trySwaps();
    if (/demo=castle/.test(location.search)) { Object.assign(this.me, { stones: 0 }); this.askCastle(); }          // in the other test modes nobody builds
    if (/demo=orders/.test(location.search)) this.me.orders = { day: 0, done: [], skew: 0 };
    this.tryFriends();
    this.setStamina(RULES.stamina.full, null); this.keepCraving({ what: null, left: 0, next: RULES.craving.first, happy: 0 });
    this.emit('count', 1);
    return this.me;
  }
  persist() {}
  // ?demo=pals: two friends who are not really there, two letters and somebody who watered your garden
  tryFriends() {
    if (!/demo=pals/.test(location.search)) return;
    const ago = (minutes) => Date.now() - minutes * 60000;
    Object.assign(this.me, { basket: { carrot: 3, tomato: 1 }, shells: { whelk: 2, fan_rose: 3, clam: 1 } });
    this.setFriends({ friends: [{ id: 'moss', name: 'Moss', points: 68, today: 0 }, { id: 'juno', name: 'Juno', points: 33, today: 0 }], scarf: null });
    this.setLetters([{ id: 2, from: 'moss', name: 'Moss', at: ago(50), body: 'Thank you for the pumpkins! Shall we sit by the fire tonight?', gift: { kind: 'coins', item: null, n: 12 } },
      { id: 1, from: 'juno', name: 'Juno', at: ago(60 * 26), opened: true, body: 'I found this on the beach and thought of you.', gift: { kind: 'shell', item: 'whelk', n: 1 } }]);
    this.helped = [0, 1, 2].map(i => ({ id: i + 1, name: i < 2 ? 'Juno' : 'Moss', crop: 'carrot', at: ago(90) }));
  }
  // ?demo=shells: a complete collection, some spares, and two friends who swap (they are not really there)
  trySwaps() {
    if (!/demo=shells/.test(location.search)) return;
    if (!/demo=shellstest/.test(location.search)) this.me.shells = { ...Object.fromEntries(shellsOf('storybook').map(k => [k, 1])), fan_rose: 3, cockle_cocoa: 2, limpet_berry: 2, whelk: 2, fan_tide: 1, urchin_teal: 1, star_coral: 1, dollar_night: 2, cog_brass: 1 };
    this.setSwaps([{ id: 1, owner: 'mika', name: 'Mika', give: 'windup', want: 'whelk' }, { id: 2, owner: 'juno', name: 'Juno', give: 'dollar_lilac', want: 'fan_rose' }, { id: 3, owner: 'juno', name: 'Juno', give: 'engine', want: 'clam' }]);
  }
  async offerSwap(give, want) {
    await super.offerSwap(give, want);
    const id = this.swapId;
    setTimeout(() => {                                                        // Mika takes it after a while
      const s = this.swaps.find(o => o.id === id);
      if (!s) return;
      this.me.shells = put(this.me.shells, s.want);
      this.setSwaps(this.swaps.filter(o => o !== s), [...this.swapsDone, { ...s, name: 'Mika' }]);
    }, 15000);
  }
  get trial() { return true; }
  fillPockets() {                     // ?demo=orders: what today's orders ask for, except logs
    const { me } = this;
    Object.assign(me, { basket: {}, fish: [], eggs: 0 });
    for (const { needs } of this.orders.list) for (const [item, n] of needs) {
      const [kind, what = 'perch'] = item.split('_');
      if (kind === 'fish') for (let i = 0; i < n; i++) me.fish.push({ name: what, size: 25 + i });
      else if (item === 'egg') me.eggs += n;
      else if (kind !== 'log') me.basket[item] = (me.basket[item] || 0) + n;
    }
  }
}

// The island published from Island Studio (table island_edits, slot 'live'), or null: none yet, offline, or ?classic.
export async function loadLiveIsland() {
  if (/[?&]classic\b/.test(location.search)) return null;
  // the island is big: a slow phone may take as long as it needs, we give up only when nothing arrives for 20 seconds
  const ctl = new AbortController();
  let timer;
  const wait = () => { clearTimeout(timer); timer = setTimeout(() => ctl.abort(), 20000); };
  try {
    wait();
    const r = await fetch(`${SUPABASE_URL}/rest/v1/island_edits?slot=eq.live&select=state`, { headers: { apikey: SUPABASE_KEY }, signal: ctl.signal });
    if (!r.ok) return null;
    const parts = [], reader = r.body.getReader();
    for (;;) {
      wait();
      const { done, value } = await reader.read();
      if (done) break;
      parts.push(value);
    }
    const rows = JSON.parse(await new Blob(parts).text());
    return rows[0]?.state ?? null;
  } catch { return null; } finally { clearTimeout(timer); }
}
