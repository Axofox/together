# Database (Supabase)

Project `together` (id `roxfwtxfertonpfxecjl`, Frankfurt). Moved here on 2026-12-27 from the project `gchsnjqwenqoqnsjkjtz` in the organization Neruma, so the game has its own limits: same structure, all data, only the Studio sign-in was set up again. `migrations/` holds every change ever applied, in order. Together they rebuild the database from empty.

| File | What it does |
|---|---|
| `20261218100418_together_core.sql` | Tables (players, village, cut trees, buildings), read-only access for everyone, first game functions |
| `20261218100513_player_secret.sql` | A secret per browser; every function checks it. Clears test data |
| `20261218100521_join_island_fix.sql` | Fixes joining (column name clash) |
| `20261218135254_workshop_tools.sql` | Tools on players, `buy_tool` (axe 8, hammer 12), `my_tools` |
| `20261218135503_remove_building.sql` | `remove_building`: remove your own hut, 15 coins back |
| `20261221140000_studio_developers.sql` | Island Studio sign-in: who may open the Studio (was made by hand, now recorded) |
| `20261221141000_island_edits.sql` | Studio edits in the database: `draft` (saved as you work), `live` (after Publish, everyone reads it), `publish_island` |
| `20261222003844_island_accounts.sql` | Optional registered players, password hashes, session rotation and 128 appearances |
| `20261222010000_homes_five_levels.sql` | Homes with five levels: `level` on buildings, one home per player, `home_costs`, `upgrade_home`, half the coins back. |
| `20261222120000_gardens.sql` | Gardens: one per player, crops, basket, robot, greenhouse (`buy_seeds`, `my_shed`), `garden_*` functions, `sell_harvest`; homes keep off gardens |
| `20261222140000_chat_history.sql` | Chat history since your last login: `save_chat`, `chat_since_login`, private tables `chat` and `logins`. On the live database since 2026-12-22, 17:36 UTC, applied together with the fair prices. Test: `tests/chat.sql` |
| `20261223010000_chat_since_login_only.sql` | Replaces the 30 days: `tidy_chat` deletes a message once everyone who was here in the last 7 days has seen it, 7 days at most. On the live database since 2026-12-22. Test: `tests/chat.sql` |
| `20261222150000_robots.sql` | Robots that follow you: `robots` on players, `buy_robot` (glim 60, lug 200), `my_robots`; `deliver` pays double with Lug |
| `20261222170000_fair_prices.sql` | Fairness and prices: pay per kind of tree (`tree_wood`, `tree_pay`, `my_log`), oaks need an axe, trees grow back faster with more players (`regrow_at`), new home prices and `paid`, Pip needs home level 2 and sows your seeds (`seeds` on gardens), Lug needs level 3 and costs 300. Test: `tests/prices.sql` |
| `20261222180000_planting.sql` | Planting: a cut tree stays a stump (`regrow_at` empty) until someone plants (`plant_tree`, 50 seconds, `wood`, `planted_by`), the last 10 are protected, tree seeds (`buy_tree_seeds`, `seeds_open` on village), `forest` counts what is left. Trees can only be cut on a published Studio island. Test: `tests/planting.sql` |
| `20261222190000_stamina.sql` | Stamina: `stamina`, `stamina_at` and `rest` on players, `rest` (sit, sleep, get up), `chop_tree` costs stamina, `buy_drink` sells cider and kettle brew. Test: `tests/stamina.sql` |
| `20261222200000_roomier_landing.sql` | The plots of the shops and the stone paths after the landing was rearranged (`_shop_plots`), so the count of trees left fits. Test: `tests/planting.sql` |
| `20261222210000_fish.sql` | Fish: `fish`, `line` and `line_at` on players, `fish_kinds` (chances and prices), `cast_line`, `land_fish` ten seconds later, `release_fish`, `sell_fish`, `my_fish`. Test: `tests/fish.sql` |
| `20261222220000_unique_names.sql` | No two players share a name (`_name_key`, index `one_player_per_name`), `name_free` for the name form; players who already shared one get a number. **Not applied yet**: waits for Tina. Test: `tests/names.sql` |
| `20261222230000_garden_thieves.sql` | Picking in a friend's garden (`garden_steal`) and telling the owner who it was (`garden_thefts`, private table). On the live database since 2026-12-22. Test: `tests/thieves.sql` |
| `20261222233000_farm.sql` | The farm: table `farm` (one row: farmer, eggs, the tavern's kitchen, the farmer's jar), `eggs` on players, `farm_claim`, `farm_collect`, `farm_leave`, `sell_eggs`, `buy_omelette`, `my_eggs`, `farmer`. Applied 2026-12-22. Test: `tests/farm.sql` |
| `20261222234000_two_farmers.sql` | Two farmers at the farm: a second row in `farm`, a level 2 home first, six nests each, the field (`beds`, `field_plant`, `field_pick`, `field_clear`), `farmers` instead of `farmer`. Comes after `20261222233000_farm.sql`. Applied 2026-12-22. Test: `tests/farm.sql` |
| `20261223000000_tree_numbers.sql` | Permanent tree numbers: `publish_island` writes each tree's number into the live island and keeps it, so stumps and planted trees stay with their tree when others are deleted in the Studio. Changes functions only, no data. Applied 2026-12-22. Test: `tests/tree_numbers.sql` |
| `20261226120000_detach_robots.sql` | Detach a robot: `parked` on players, `set_robot`, `my_parked`; `buy_robot` counts detached robots as yours. Applied 2026-12-26. Test: `tests/robots.sql` |
| `20261223010000_gust.sql` | `buy_robot` sells Gust too: 400 coins, home level 4. Applied 2026-12-22. Test: `tests/robots.sql` |
| `20261223021000_fishing_net.sql` | Fishing nets from the hut, three levels: `fish_nets` (prices, fish per cast, bag), `_bites` (chances), `buy_tool` sells them, `cast_line` takes the net you throw, `land_fish`. Applied 2026-12-22. Test: `tests/net.sql` |
| `20261223020000_partial_theft.sql` | Thieves take only part of a crop: `garden_steal` leaves 1 to 3 ripe beds of a kind, by selling price (`_beds_left`). Applied 2026-12-23. Test: `tests/thieves.sql` |
| `20261223030000_forester.sql` | Clover, everyone's planting robot: table `forester` (one row: jar, its next stump, when it is planted), private `forester_givers`, `forester` (what it is up to, and does what fell due), `forester_give`; `_forest` leaves its trees free for all. Applied 2026-12-23. Test: `tests/forester.sql` |
| `20261227110000_forester_rests.sql` | Clover writes its row only when something changed. Before, a stump that can't be planted made all screens ask each other without end (513,000 writes). Applied 2026-12-27. Test: `tests/forester.sql` |
| `20261223040000_orders.sql` | Daily orders: `orders_day` and `orders_done` on players, `order_pool` (the lists), `my_orders`, `fill_order`; `sell_harvest`, `sell_fish` and `sell_eggs` keep what open orders need (`p_all` sells it too). Applied 2026-12-23. Test: `tests/orders.sql` |
| `20261223045000_hats_and_paint.sql` | Hats (`hats`, `hat` on players, `buy_hat`, `wear_hat`, `my_hats`) and home colours (`door`, `roof` on buildings, `paint_home`). Goes live together with pull request 68, 2026-12-23. Test: `tests/hats.sql` |
| `20261223050000_cravings.sql` | Cravings: `craving`, `crave_until`, `crave_next` and `happy_until` on players, `crave`, `treat_friend`; garden soup in `buy_drink`; free rest takes twice as long; happy villagers tire more slowly. Applied 2026-12-23. Test: `tests/cravings.sql` |
| `20261223060000_tailor_plot.sql` | The tailor's plot in `_shop_plots`, so the count of trees left fits. No data changes. **Not applied yet**: goes live together with the tailor. Test: `tests/planting.sql` |
| `20261223070000_finds.sql` | Special finds: table `finds` (what lies on the island), `finds` on players, `shown` on buildings, `find_kinds` (chances and prices), `island_finds`, `pick_find`, `sell_find`, `show_find`, `unshow_find`, `my_finds`. Goes live together with pull request 74, 2026-12-23. Test: `tests/finds.sql` |
| `20261223080000_quarry.sql` | The quarry: `break_stone` (one stone into `village.stone`, 2 coins, 4 stamina), `stone_at` on players, `home_costs` with a `stone` column (40 for level 4, 80 for level 5), `_pay_home` takes it. Applied 2026-12-23. Test: `tests/quarry.sql` |
| `20261223100000_animal_farms.sql` | The cow, pig and goat farm for sale: table `pasture`, `goods` on players, `pasture_kinds` (prices, what they give), `pasture_buy`, `pasture_collect`, `pasture_leave`, `sell_goods`, `my_goods`, `pasture_owners`; `farm_claim` refuses their owners, so everyone has one farm at most. Applied 2026-12-23. Test: `tests/animal_farms.sql` |
| `20261223110000_skates.sql` | `buy_tool` sells the tailor's five pairs of ice skates too (10 to 900 coins). Changes one function, no data. Applied 2026-12-23. Test: `tests/skates.sql` |
| `20261224000000_shells.sql` | Sea shells: `shells`, `shell_tide` and `shell_taken` on players, `shell_kinds`, `my_shells` (what this tide brought you), `pick_shell`. Applied 2026-12-24. Test: `tests/shells.sql` |
| `20261224010000_shell_trade.sql` | Sea shells, part two: `shell_kinds` with four collections, `shell_pick`, `shell_pick_before`, `shell_pick_from` and `shell_sold` on players, `choose_shells`, `sell_shells`, swaps (`island_private.shell_swaps`, `my_swaps`, `offer_swap`, `cancel_swap`, `take_swap`). Goes live together with its pull request. Test: `tests/shells.sql` |
| `20261224090000_castle.sql` | The castle's gate: tables `castle` (stage), `castle_tasks`, `castle_helpers`; `stones`, `built_at` on players; `castle_needs`, `castle_tools`, `castle_prices`, `castle` (what is open, and does what fell due), `my_castle`, `buy_castle_tool`, `break_castle_stone`, `castle_stones_back`, `castle_build`, `castle_give` (shells: only spare ones, from `players.shells`). Goes live together with pull request 83, 2026-12-24. Test: `tests/castle.sql` |
| `20261226100000_market.sql` | The farmers market: `buy_goods` (egg, milk, truffle or wool for twice what the tavern pays, half to the farm's owner) and the market's plot in `_shop_plots`. Applied 2026-12-26. Test: `tests/market.sql` |
| `20261226130000_shoes.sql` | Shoes from the tailor: `shoes`, `shoe` on players, `buy_shoes`, `wear_shoes`, `my_shoes`. New columns and functions only. Applied 2026-12-26. Test: `tests/shoes.sql` |
| `20261227090000_more_drinks.sql` | Beer, vodka, tequila and pălincă in `buy_drink` and `treat_friend`, and as cravings: `crave` got `p_menu` (which wishes the game can draw) and answers with `menu`. Goes live together with pull request 115. Test: `tests/drinks.sql` |
| `20261227100000_letters_help_hearts.sql` | Letters (`send_letter`, `my_letters`, `open_letter`, `burn_letter`), watering a friend's garden (`garden_water`, `garden_helpers`), hearts (`my_friends`, `friend_deed`, `wear_scarf`, private table `friendships`), `scarf` on players; `take_swap` counts for hearts. **Not applied yet**: goes live together with its pull request. Test: `tests/friends.sql` |

## Island accounts

Registered island names are case-insensitive. Guest names are unique too, across guests and accounts (`one_player_per_name`). A player can register an existing guest on the same browser to preserve online inventory and ownership. Solo saves stay on their original device. Accounts are separate from Studio developer access.

The picker sends credentials only to the island_account RPC. Passwords are never stored in the browser by the game. The tab keeps a random token in session storage. Login and logout rotate the credential used by the game RPCs. Signing in on another device ends the previous session. Five wrong attempts pause login for a minute. There is no email or password recovery.

Run tests/accounts.sql in an isolated migrated database as anon to check registration, session rotation, inventory, outfits and throttling. The test rolls back.

## Changing the database
1. Write the change as a new file `migrations/<yyyymmddhhmmss>_<name>.sql`.
2. Apply it with the Supabase `apply_migration` tool, using the same name.
3. Commit the file in the same pull request as the game change that needs it.

Never change the live database without a migration file. Checked on 2026-12-19: these files match the live database exactly.
