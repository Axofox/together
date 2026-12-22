# Database (Supabase)

Project `together` (id `gchsnjqwenqoqnsjkjtz`, Frankfurt). `migrations/` holds every change ever applied, in order. Together they rebuild the database from empty.

| File | What it does |
|---|---|
| `20261218100418_together_core.sql` | Tables (players, village, cut trees, buildings), read-only access for everyone, first game functions |
| `20261218100513_player_secret.sql` | A secret per browser; every function checks it. Clears test data |
| `20261218100521_join_island_fix.sql` | Fixes joining (column name clash) |
| `20261218135254_workshop_tools.sql` | Tools on players, `buy_tool` (axe 8, hammer 12), `my_tools` |
| `20261218135503_remove_building.sql` | `remove_building`: remove your own hut, 15 coins back |
| `20261221140000_studio_developers.sql` | Island Studio sign-in: who may open the Studio (was made by hand, now recorded) |
| `20261221141000_island_edits.sql` | Studio edits in the database: `draft` (saved as you work), `live` (after Publish, everyone reads it), `publish_island` |
| `20261222010000_homes_five_levels.sql` | Homes with five levels: `level` on buildings, one home per player, `home_costs`, `upgrade_home`, half the coins back. Tested on a local Postgres. **Not on the live database yet: apply it when the pull request is merged** |

## Changing the database
1. Write the change as a new file `migrations/<yyyymmddhhmmss>_<name>.sql`.
2. Apply it with the Supabase `apply_migration` tool, using the same name.
3. Commit the file in the same pull request as the game change that needs it.

Never change the live database without a migration file. Checked on 2026-12-19: these files match the live database exactly.
