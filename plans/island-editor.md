# Island editor (idea, not started)

Status: idea. Listed in `ideas.md`. Nothing here is decided until Tina picks it.

## The goal

An edit mode inside the game, for Tina first, to shape the island without going back to Blender for every small change:

- delete, move, rotate and resize anything (trees, rocks, props, buildings)
- add rocks, trees and props from a palette
- change how trees look (species, colour, size, lean)
- raise, lower, smooth and flatten the land, paint it, and grow the island out into the sea
- later: simple shapes (box, cylinder, wedge...) like Second Life prims

The feeling to aim for is Second Life's "sim": one big region you can walk around and explore, where the owner can terraform the land and surround it with water. For scale: a Second Life region is 256 x 256 m. Our island is already bigger, about 425 x 323 m (heights -8 m to 85 m).

Later the same system becomes the players' build mode, Sims style (see Phase 6). So everything here is built so players can use a smaller version of it.

## How it works for Tina

- Open the game with `?edit` (or press `E` once edit mode is unlocked). Normal players never see it.
- The camera switches to a free fly camera: arrows or WASD to move, mouse wheel or pinch to zoom, right drag or two fingers to orbit.
- A toolbar at the bottom: **Select**, **Add**, **Trees**, **Land**, **Shapes**, **Undo**, **Redo**, **Save**, **Walk**.
- **Walk** drops your villager where the camera looks, so you can test a change on foot right away, then press it again to go back to editing.
- It must work on the phone too: tap to select, drag to move, two-finger twist to rotate, a slider for size. On the desktop there are also handles (arrows and rings) and keys.

## Phases

Each phase works on its own and is useful before the next one starts. Effort is in focused sessions with Claude (one session = one evening or so).

### Phase 0: editor shell (about half a session)
- `?edit` mode, free fly camera, toolbar, the Walk toggle.
- Edits saved as a separate file on top of the island layout (see Saving). Autosave in the browser so nothing gets lost while working.
- Undo and redo for every action.

### Phase 1: select, move, rotate, resize, delete (about 1 session)
- Tap or click any tree, rock, prop or building: it gets an outline and a small info panel (type, size, position).
- **Move:** drag it across the ground. It always sits on the ground (uses `groundAt`), so nothing floats or sinks.
- **Rotate:** ring handle, two-finger twist, or `Q` / `E`.
- **Resize:** slider or handle, from 50% to 200%.
- **Delete:** button or `Delete` key. Trees planted from Blender can be deleted too (stored as "removed" by their id).
- **Duplicate:** `Ctrl+D` or a button, drops a copy next to it with a random small turn so copies don't look stamped.
- **Box select** (drag a rectangle) to move or delete many things at once.
- Toggle **snap to 1 m grid** (matches the build rule) and **snap rotation to 15 degrees**.

### Phase 2: add things, scatter brush (about 1 session)
- **Palette** with thumbnails: rocks, trees by species, props, building placeholders.
- Rocks: there is no rock kit yet (`rocks` in the layout is empty). Start with the boulders from the road and water kits, then make a small rock kit in Blender (pebbles, boulders, rock clusters, a cliff piece) in the v5 style.
- **Scatter brush:** paint trees or rocks with a round brush. Settings: size, density, species mix, random turn, random size. Good for the dense forest side.
- **Eraser brush:** removes everything of the chosen kind under the brush.
- Ideas: "Randomise" button that re-rolls the look of the selected things; a "keep away from roads and water" option for the brush.

### Phase 3: tree looks (about half a session)
- Per tree: swap species (oak, beech, birch, pine...), tint the leaves (greener, yellow, autumn red, blossom pink), size, lean.
- Lean uses the tilt ladder Tina picked: calm 2 degrees or characterful 7 degrees.
- Whole island: a season palette (spring, summer, autumn, winter) that tints all trees at once. Prepares for seasons and the giant later.
- Technically: trees are drawn as instances per species with a colour per instance, so thousands of trees stay fast.

### Phase 4: terraform the land (about 2 to 3 sessions, the big one)

**The problem:** the land is Tina's Blender mesh, about 15,000 points spread unevenly, coloured per triangle. You can push those points up and down, but you can't easily grow new land past the coast, and smoothing on uneven triangles looks patchy.

**The plan:** turn the land into a height grid, the way Second Life does it.
- Bake the Blender island once into a grid of heights, 1 m per cell (about 425 x 323 cells, plus a sea floor border of about 150 m on every side to grow into).
- Keep the storybook low-poly look: flat shaded facets, with every grid point nudged a little by a fixed seed so it doesn't look like a chessboard.
- Split it into chunks of 64 x 64 m, so a change only rebuilds the chunk you touch.

**Land tools** (round brush, size and strength sliders):
- **Raise / Lower**
- **Smooth**
- **Flatten:** to the height you tap first (great for building spots and paths)
- **Roughen:** adds small bumps so slopes don't look too clean
- **Paint:** grass, meadow, dirt, sand, rock, path. Each cell remembers its ground type, so it gets the right painted texture later.
- **Stamps:** hill, mound, crater, cliff edge, small bay, all randomised so no two look the same
- **Grow the island:** raise the sea floor above sea level and it becomes new beach. Lower land below sea level and the sea comes in. This is the "surround it with water" part.

**What must update after a land change** (all already exist, they just need to rerun for the changed area): walking grid (`buildNav`), ground height (`groundAt`), roads draped on the ground, lake levels and banks, building pads, things standing on the ground (they move up or down with it).

**Decision for Tina:** once the land is a grid, the game editor becomes where the land is shaped. Blender can still be used: a script would send the grid to Blender and back. But one of the two has to be the main copy, or they drift apart.

### Phase 5: shapes, Second Life style (about 1 to 2 sessions)
- Basic shapes: box, cylinder, sphere, cone, wedge (ramp), half pipe, ring.
- Size on each axis, move, rotate, like the objects above.
- Material picker from the v5 textures (plaster, stone, wood, roof tiles, brass, glass) plus a colour tint.
- **Group** shapes into one thing, and **save a group to the palette** (for example a picnic set, a fence piece, a hidden ruin) so it can be placed again.
- For Tina only at first: shapes are for quick mockups, hidden spots and fixing scenes. Players get the kit parts instead (keeps the look consistent and not boxy).

### Phase 6: players' build mode, Sims style (later, own plan)
- The same tools, cut down: players place their hut and furniture from a palette, on their own plot or spot, paying coins and wood as in `rules.md`.
- Only Tina gets land tools, shapes, deleting other people's things and the full palette.
- Needs: who owns what, saving to the database (Supabase) so friends see it live, and a check on the server that a player only edits their own stuff.

## Saving

- **Phase 0 to 3:** edits go into `site/island_edits.json`, layered on top of `island_layout.json`. Kept in the repo, so every change is in git and can be undone. Save button downloads the file (or copies it), then Claude commits it. Autosave in the browser keeps work between sessions.
- **Phase 4:** the height grid and paint layer are saved as compact files next to it (`site/assets/island/heights.bin`, `paint.bin`).
- **Phase 6:** move to a database table (`world_objects`) so edits show live for everyone. Tina's edits can then save straight from the game, no file step.

Shape of the edits file:

```json
{
  "version": 1,
  "removed": ["tree:oak_A:12"],
  "objects": [
    { "id": "e1", "kind": "rock", "type": "boulder_B", "x": 12.4, "y": -30.1, "rot": 85, "scale": 1.3 },
    { "id": "e2", "kind": "tree", "type": "birch_B", "x": 40.0, "y": 8.5, "rot": 20, "scale": 0.9, "tint": "autumn", "lean": 7 },
    { "id": "e3", "kind": "shape", "type": "wedge", "x": 5, "y": 5, "z": 0.5, "rot": 0, "size": [2, 1, 0.5], "material": "stone" }
  ]
}
```

## Code layout

- New folder `site/editor/`: `editor.js` (mode, camera, toolbar, undo), `objects.js` (select, move, rotate, palette, brush), `land.js` (height grid, brushes, chunks), `shapes.js`.
- Uses Three.js `TransformControls` for the desktop handles. It is not vendored yet: copy it from the same Three.js version into `site/vendor/addons/`.
- Best done after, or together with, the roadmap item "split `site/main.js` into modules", since the editor needs to call the terrain, walking and placement code from outside.

## Tests

- `?edit&demo=editor`: place a rock, move it, rotate it, delete a tree, undo, save, reload; check the counts and positions. Logs `EDIT ...`.
- `?edit&demo=land`: raise a hill, check `groundAt` changed and a villager can walk onto it; grow land into the sea, check it's walkable and not water.
- Keep it to these two smoke tests, as the repo rules say.

## Decisions for Tina

1. Start with Phases 0 to 2 (objects), and do the land later? (suggested)
2. After Phase 4, should the game editor be the main copy of the land, with Blender only for big changes?
3. Grid size: 1 m (finer hills, suggested) or 2 m (lighter, chunkier)?
4. Should friends see your edits live from the start (database), or is the file in the repo fine until players can build?

## More ideas

- A photo camera in edit mode: hide the UI, pick the time of day, save a picture.
- Place markers for hidden spots and named places (they show up as clues in the game).
- Paths as a land paint that also makes villagers walk faster on them.
- "Heat map" toggle showing where friends walk most, to place things where people actually go.
