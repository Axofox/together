# Together in Godot (test)

Open this folder in Godot 4.8 (Project Manager > Import > pick `project.godot`), then press Play (F5).

- Click or tap to walk. Drag to turn the camera, scroll or pinch to zoom.
- The island comes from the web version: `node tools/export_island.js` (with `site/` served on port 8765) writes `island/`.
- `sh tools/build.sh` (GODOT=path to the Godot binary) imports, bakes the walking mesh (`island/nav.res`) and exports the web build to `site/godot/`.
- Tests: run with `-- --demo=collide` (24 random walks, reports reached and feet height), `--demo=view-bridge`, `view-tavern`, `view-platform`, `overview`, `closeup`. On the web: `site/godot/index.html?demo=...`.

Collisions are real: ground, bridge, platform and props use their actual shapes; building walls come from the model data with the door left open; trees and rocks are trunks; water is closed off by invisible walls along the shores and streams, except under the bridge and platform; ramps lead up onto both.
