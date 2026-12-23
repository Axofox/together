# Together • Island Studio

Open Island Studio.html directly in a modern WebGL 2 browser. It contains the original island, tree kit, a villager and the new depot. It makes no network requests. Keep a JSON export of edits before moving the HTML file or clearing storage.

## Source build

This is a working copy of the Together site from the downloaded main archive. Run python -m http.server 8742 --bind 127.0.0.1 inside site, then visit http://127.0.0.1:8742/?edit for the studio. The plain root runs the original game with its existing network configuration. The hosted studio requires a confirmed Supabase Auth account listed in public.studio_developers. It checks access at login and periodically. Drafts remain local. The standalone HTML is an offline sandbox without server access. The editor runs separately from the live game. Its local JSON does not change player saves, the upstream Blender mesh or the server.

Use the menu at top left to collapse controls. Explore pans by dragging, orbits on right drag, zooms with the wheel and moves via WASD plus R/F. Two fingers orbit and pinch. Click the minimap on wide screens to jump. Whole island frames the coast. Start returns to the freight yard.

Press I or choose Inventory. Search or choose a category, select a thumbnail, then tap dry land. Choose Dusk to see the nearest five light sources illuminate their surroundings. Sets place together. Select last selects the newest group. Street holds the street lights, fences, benches and boxes; fences and walls are 2 m long, set them end to end every 2 m (Snap helps). A stone wall starts with its left piece, takes any number of middle pieces and ends with the right piece. Paving holds the stone path tiles (3 m, they snap to 1 m): straight, corner, T, crossing, end, entrance, opening for a building, and three pieces for squares. Turn them by 90 degrees. New utility props are decorative. Choose Trees to place, scatter, erase or change the island season. Select by clicking. Drag to move. Q/E rotate, Delete removes and Ctrl+D duplicates. Shift-click or box-select for sets, then Save set and choose it under Inventory → Saved. Edit shape dimensions, orientation, colour and material presets under Select. Use the Land brushes on the terrain, including underwater. Beach creates dry ground. Flatten samples the first point. Undo and redo cover edits. Walk uses WASD or press and hold on the ground. E returns to the studio.

## The same island as the game

The Studio also draws what the game itself builds (`scenery.js`): the stone paths, street lights and wild bushes of the landing, the shops, the fishing hut, the farm, the lantern tree, the dirt roads, the bridge, the stone steps and the lookout (`dirtroads.js`, `bridge.js`, `steps.js`; the roads are always on top of your own paint, and the ground under them is levelled without changing your own heights), and the homes and gardens of friends with their name signs (read once, when the Studio opens). They stay in place here and are not part of the draft. Plots, level ground and the rules for what has to make room are in `plots.js`, which the game reads too, so a new building there shows up in both. Objects and trees that the game leaves out because a building or path is there are not drawn in the Studio either; they stay in the draft. An object can't be placed on or moved to such a spot. Light, sky and sea are the game's (`sky.js`, `waterlook.js`): Daylight is the mood Day, Dusk is Dusk.

The ground under buildings is shown level as in the game; the draft keeps your own heights.

Trees always stand here, also where friends have cut one. Only in the game: stumps and seedlings, wild flowers, grass along the paths, pigeons, lily pads, fireflies and mist. They grow or come by themselves.

Reset island returns to the original tree placements on the sampled terrain.

## Saving and publishing

No files. The Studio saves your draft to the database (`island_edits`, slot `draft`) a moment after each change; the status at the top says Saving…, Saved or Not saved. A copy also stays in this browser as a backup, and on start the Studio opens whichever is newer. Ctrl+S saves at once.

Publish copies the draft to slot `live` (database function `publish_island`, Studio developers only). Everyone can read `live`; nobody else can write either slot. The game draws the live island (`loadLiveIsland` in `net.js`, `STUDIO` in `main.js`): the Studio terrain with your land edits is the ground, its trees replace the layout's trees (with your scale and turn), and its objects are drawn from the same models (`world.js`, shared with the Studio). Tall objects block walking; pebbles, lily pads and fish don't. `?classic` shows the old Blender island. Friends see a new publish when they reload the game.

Street lights, path lights and the older lamps light up in the game at dusk and night, and trees keep their season, tint, lean and elevation. Not in the game yet: the turquoise light of the blue lamps and the see-through fade on Studio objects.

## Verification

Run /?edit&demo=editor and /?edit&demo=land on the source server. The first checks placing, transforming, deleting and restoring objects and JSON round trip. The second checks height changes and walking on reclaimed seabed. Each logs one result and restores the draft. studio.html?demo=mirror opens the published island and logs what is drawn; the test `mirror` compares it with the game.

## Scope

Standalone creator preview. Walk uses local slope and footprint checks, not the live game navigation mesh. The original island has no roads or lake tiles in its layout. The studio does not update the game road and water systems. Trees use instance tint. Surface and shape colours are previews. The login gates the hosted interface. Client assets are public. No account privileges are granted by the URL. Do not use a query parameter for access control. Live publication, server-enforced player plots and resource payments are separate work.

