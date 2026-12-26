# Scenes

Blender scripts. Run from the repo root (`pip install --break-system-packages bpy`).

| Script | Does |
|---|---|
| `export_game_assets.py` | Copies non-character models in `assets/` into `site/assets/` (glTF JSON). |
| `atelier/atelier.py` | Run in Blender 5.3 to generate the 16 villagers, fabric, game data and lineup render. |
| `../tools/villagers.py` | After `atelier.py`: puts the villagers rebuilt after their pictures (all 16) into the game data; shared parts in `../tools/villager_kit.py` and `../tools/villager_box.py`. Then run `../tools/hats.py`. |
| `../tools/blender_export_island.py` | Run inside Tina's Blender: exports the island mesh and grown trees as JSON. |
| `../tools/island_from_blender.py` | Island layout (coast, start spot, scattered trees) from that export. |

For villager mesh edits, open `atelier/Islanders.blend`, the original Islanders-lineup source. Keep the collection and part names intact. The order in `atelier/palettes.json` determines saved character IDs. The export script applies linen and dust and writes the staged `atelier/Atelier.blend`, render, and web data.

The old building and prop scripts were removed in the 3D restart (2026-12-19). Buildings and props come back
through the new kit pipeline. Until then the game draws clay placeholders from `site/assets/placeholders.json`
(walls, footprint, door and size of the old models, so the game still plays).
