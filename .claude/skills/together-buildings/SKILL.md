---
name: "together-buildings"
description: "Use for any building or prop in Together: modeling, colours and materials, light and check renders, in Blender or in the game. The locked cosy storybook style with one steampunk machine, built from the shared kit in tools/shops.py."
---

# Together: Blender modeling (v5, from 2026-12-20)

The style changed on 2026-12-20. Older notes about a faceted vertex-colour world, crooked-on-purpose cottages, `wonk()` or medieval style are OUT OF DATE. `style/STYLE.md` in the repo is the source of truth; this skill is how to apply it.

One building goes through three steps. Read the file for the step you are on:
1. **Shape:** this file.
2. **Colours and materials:** `texturing.md`, next to this file.
3. **Light and check renders:** `lighting.md`, next to this file.

## Locked on 2026-12-21: start here
Tina locked the style of the two shops. Read `style/SHOPS_STYLE.md` first; where the notes below disagree, it wins.
- **Build with the kit:** class `Kit` in `tools/shops.py` (box, beam, plinth, quoins, chimney, window, door, lamp, roof, boiler, gear, signboard, tuft, ivy). A new building is one function added to `BUILD`. The same parts are in Blender as an asset library: `together-kit.blend` (project files `kit/`, made by `tools/kit_library.py`).
- **Breathable:** few, large parts with space between them, some empty wall, props in small groups away from doors.
- **Nothing ruler straight:** all edges worn round, long beams bow a little, stones slightly turned, ridge sags.
- **Chimneys are old brick**, never stone. Stone only at base, corners, door arch, steps.
- **Names** on framed teal boards. **Goods** on a shelf inside a window box, never on the sill.
- **Plants** as accent at the foot of walls and as ivy. **Something always moves**: parts that move are their own node (`k.moving`), and lamps glow at night.
- **Order:** clay render, painted render of all sides, `--macro --export`, then the game (`loadShop`), then `tools/shops_scene.py` for one Blender file with day and night.
- **Checks:** 0 flicker and 0 floating, printed by the script.
- **Lessons:** parts of a single face can turn inside out (the name board vanished in the game); thin panels in front of a bowed board need 2 cm of room; keep line endings when editing `site/main.js`.

## Read first (repo Axofox/together)
1. `style/STYLE.md`: the v5 section at the top, the tilt rule, section 10 (Built like in real life), section 17 (Roads). Where v5 and older sections disagree, v5 wins.
2. `style/KIT_V5.md`: buildings (tavern, workshop, tailor, tool shop, bakery, homes level 1 to 3) and the reusable kit.
3. `style/QUALITY.md` and `style/WORKFLOW.md`.
4. Target look: `style/references/ours-v5-test-painted-house.png` (Tina: "very close to what I want"). Mood: `style/references/v5-*` (other artists, mood only, never copy).

## The look in one line
Cosy white storybook houses, chunky and low poly, with painted-look textures, and one steampunk gadget joke per house.

## Shapes
- White or cream plaster walls; stone only where it does a job (base, corner quoins long/short alternating, door arch, sills, lintels).
- Timber-framed upper floor that can jut out over the ground floor, carried by joist ends.
- Big roofs with character: concave swoop (steep at the ridge, flatter at the eave), curved bargeboards, chunky uneven tiles (texture), ridge caps. The roof underside sits exactly on the wall top: measure it.
- Chunky, exaggerated proportions; nothing thinner than about 3 cm; soft chamfers on wood and stone.
- Warm glowing windows, round attic windows, lamps on brackets, flower boxes, steps.
- Cartoon steampunk flavour: stacked mismatched blocks (narrow tower, coloured add-on, each with its own small roof), pipes and stovepipes on the outside walls, outside stairs, round windows.
- One steampunk joke per house with a real job: telescope dome, steam engine with flywheel, boiler, clock, teapot chimney. Pipes go somewhere, gauges sit on pipes, engines drive something. No job, no part.

## Tilt rule (Decided)
Calm houses: tallest part leans 2 degrees. Characterful houses: 7 degrees. Add-ons counter-lean at 0.7, the main house at 0.25. Shear, not rotate: ground, base and steps stay level, the lean grows with height. Hanging things stay plumb. Every lean has a reason. Never more than 7.

## Not liked by Tina (avoid)
Pastel crooked houses (too childish), leaning without a reason, tall white serious townhouses (too serious), plain boxes with things stuck on (too straight), a timber cross on a gable (reads as a church).

## Setup and tools
- Live: Tina's Blender through the MCP for Blender add-on (see the blender-3d skill in her account). Cloud: `pip install --break-system-packages bpy` (headless; Eevee needs a GPU, use Cycles on CPU).
- `tools/lowpoly.py` is the old approach: don't build on it. Buildings use `tools/shops.py`, villagers use `tools/villagers.py`.
- Keep reusable helper scripts as text blocks in the .blend and in the repo, so a new chat can reuse them.
- Use a seed per asset so it rebuilds the same; variants use different seeds. Every design is original.

## Work as a kit (WORKFLOW.md)
- Kit parts once (stones, quoins, beams, braces, windows, doors, swoop roof, chimney, steampunk parts), in grey clay on one sheet, Tina OK; then buildings in KIT_V5.md order, Tina OK after each.
- Place parts through one per-wall loop (all 4 walls), so whatever is on one side is on the opposite side too.
- A building is an empty with `shell` and `roof` and custom properties `walls`, `footprint`, `door`, so the game gets collisions, a floor and a lifting roof.

## Built like in real life
1. Ground first: footing wider than the wall, sunk a little into the ground. Nothing hovers.
2. Stone: interlocking quoins, wall below every sill, lintels over openings.
3. Overhangs are carried: joist ends under a jetty, rafter tails under eaves.
4. Roofs rest on the walls; nothing pokes through.
5. Hanging things hang from something visible; heavy things sit in shaped seats (a boiler on stone saddles); tall things are braced.
6. Real sizes: doors about 2 m, sills about 0.9 m, steps 0.2 m, a person about 1.8 m (villagers 1.35 m).
7. One piece (cast, carved, turned) = one mesh (gear, boiler with bands, teapot chimney); assembled by people = separate touching parts.
8. Every joint is designed (mitre, finial, elbow fitting, flange, flashing round a chimney). Meshing gears: same tooth size, centre distance = sum of pitch radii.
9. 2 mm rule: no two outside surfaces in the same plane overlapping (flicker).
10. Measure, don't guess: place on real surfaces (vertices, ray casts), after `bpy.context.view_layer.update()`.

## Characters
The 16 villagers are box modelled after their pictures: `tools/villagers.py`, with `tools/villager_box.py` and `tools/villager_kit.py`. Use the together-characters skill and read the villager notes in the repo (`docs/notes/villagers.md`, or CLAUDE.md if that file is not there). After a change run `python3 tools/hats.py`. Don't redesign villagers without Tina.

## Budgets
The two locked shops have about 13,000 triangles each (rounded edges and plants). Proposal, not decided: up to 14,000 for a main shop, 6,000 for homes. Small prop under 300; villager 400 to 700. Reuse meshes. Bevels on small parts are the usual budget leak.

## Gotchas
- `bpy` before `bmesh`. After `bmesh.from_mesh`, `ensure_lookup_table()` before indexing.
- Absolute vs relative coordinates: a helper that adds an offset must not get world coordinates (details once landed 40 m away).
- `to_track_quat('Z', up)`: up must differ from the track axis.
- Power of a negative number gives a complex number: clamp shape parameters.
- Mirrored parts are inside out: recalc normals before bevel.
- Build roofs as one closed shell; booleans only on one clean closed shape.
- In Tina's live Blender: Ctrl+Z on her side can roll back your work; ask her to save before big changes; one collection per building.

## Review before showing Tina
All 4 sides, top, low game camera, rendered close-ups of joints (solid view hides inside-out bevels). 0 floating parts, 0 flicker pairs. Check quietly at small size and show Tina ONE combined picture (she watches her token budget). Commit on a `claude/` branch, one PR per session, merge only on her yes.