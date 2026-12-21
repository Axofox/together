# Scenes

Blender scripts. Run from the repo root (`pip install --break-system-packages bpy`).

| Script | Does |
|---|---|
| `export_game_assets.py` | Exports the villagers and copies every model in `assets/` into `site/assets/` (glTF JSON). |
| `../tools/first_house.py` | Home level 1, the teapot cottage: writes `site/assets/buildings/hut.json` (no Blender needed). |
| `characters_test.py` | Villager lineup render. |
| `../tools/blender_export_island.py` | Run inside Tina's Blender: exports the island mesh and grown trees as JSON. |
| `../tools/island_from_blender.py` | Island layout (coast, start spot, scattered trees) from that export. |

The old building and prop scripts were removed in the 3D restart (2026-12-19). Buildings and props come back
through the new kit pipeline. Until then the game draws clay placeholders from `site/assets/placeholders.json`
(walls, footprint, door and size of the old models, so the game still plays).
