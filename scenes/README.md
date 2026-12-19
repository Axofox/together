# Scenes

Blender scripts. Run from the repo root (`pip install --break-system-packages bpy`).

## Pipeline (run these)
| Script | Does |
|---|---|
| `export_game_assets.py` | Exports villagers and copies every model in `assets/` into `site/assets/`. Run after changing any model. |
| `build_check.py` | Lists floating parts in every model. Must say 0; exits with an error otherwise (GitHub check). |
| `eave_check.py` | Corner renders of every building (`renders/eave_*`) to catch parts through roofs. |

## Style and look tests (renders to `renders/`)
| Script | Shows |
|---|---|
| `tavern_v4.py` | Tavern in the current style (v4) |
| `look_test.py` | Lighting moods (W, H, S env vars set size and samples) |
| `buildings_test.py` | Tavern and hut: golden, night, inside |
| `workshop_test.py` | Workshop next to the tavern |
| `characters_test.py` | Villager lineup, poor to rich |
| `props_batch1.py` | Log pile, stone pile, notice board, bar counter, tavern table |

Older style tests are in `archive/style-tests/`.
