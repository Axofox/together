---
name: together-blender-modeling
description: Use when building any 3D model, prop, building, tree or character for Tina's Together game (repo Axofox/together-): faceted low poly plus blocky villagers, made with Blender Python in the cloud.
---

# Together: Blender modeling

Builds assets for the Together game in the locked style: faceted low poly world, chunky blocky people. Read `style/STYLE.md` in the repo first. It is the source of truth. This skill is how to apply it.

## Setup (every session)

1. Clone `Axofox/together-` (note the trailing dash) if it isn't in the session.
2. `pip install --break-system-packages bpy` (Blender as a Python module, runs headless, no GPU needed).
3. In scripts: `sys.path.insert(0, "tools")` then `import lowpoly as lp`. `import bpy` must come before `bmesh` and `mathutils`, and `lowpoly` already does this.
4. Scenes live in `scenes/`, renders in `renders/`, finished GLBs in `assets/<category>/`.

## Originality

- `style/references/` shows the style only. Never copy a reference image's composition, characters or props.
- Generate original designs: randomise shapes, proportions, colour picks and placement with seeds, inside the style rules.
- The game world is a big island. Small diorama tiles are only for check renders.

## How to build

- Use `lp.Prop(name, seed)` and add parts: `box`, `cyl`, `cone`, `blob`. Then call `.build(loc)`. Every part gets its colour as it is added. See the together-texturing skill.
- Origin is the bottom centre by default, so props sit on the ground at `loc`. For moving parts, pass `pivot=` the joint position.
- Build like the real thing, simplified: a crate is a box plus frame boards, a house has a beam frame, wall boards, rafters and roof planks as separate boxes. No single slabs pretending to be detail.
- Boxes get a small chamfer (`bevel=0.01` to `0.03`). Nature gets `wobble` and random tilt so nothing is perfectly regular.
- Faceted only: icosphere subdiv 1 (max 2), 5 to 8 sided cylinders and cones. Never smooth shading or subdivision surfaces.
- Parts must not poke through each other in visible places, unless the overlap is the style (stacked boards, beard over chin).
- Use a seed per asset so it rebuilds the same every time. Variants use different seeds.

## Buildings (cottage style, v3)

- Use the parts in `tools/lowpoly.py`: `plaster_wall`, `stone_base`, `arch_window`, `arch_door`, `swoop_roof`, `gable_ends`, `chimney`, `wall_lantern`, then `wonk()` on both the shell and the roof with the same values.
- A building is an empty with `shell` and `roof` and the custom properties `walls`, `footprint`, `door` (see `tavern()` and `hut()`), so the game gets collisions, a floor and a lifting roof.
- The roof dominates: steep (rise about 0.9 to 1.1 of half the depth), big overhang, chunky tiles 6 to 8 per row (thatch: 1 thick rounded bolster per row). Check from above that no gable or wall pokes through the tiles.
- Windows go through the wall (visible inside and out); doors are real openings, and the wall data leaves them out.
- Every building is an original design inspired by the references, never a copy of one.

## Characters

- `lp.person(name, loc, rot_z, seed, **look)` builds an empty with `body`, `head`, `arm_L`, `arm_R`, `leg_L`, `leg_R`. Pivots sit at the hips, shoulders and neck, and the character faces -Y.
- New clothes or hair: add options inside `person()` in `tools/lowpoly.py` instead of one-off scripts, so every villager can use them.
- Keep proportions: about 1.35 m tall, head about a third of the height, mitten hands, square nose, rectangle eyes, thick brows.

## Budgets

Person 400 to 700 tris. Small prop under 300. Tree or rock under 400. House exterior 1,500 to 4,000. Check with `lp.tris(obj)`.

## Finish every asset

1. Render a check image with the together-lighting skill and look at it (Read the PNG) before saying it's done. Compare it with `style/references/`.
2. Export with `lp.export_glb("assets/<category>/<name>.glb", [obj])`.
3. Tick the item in `props.md`.
4. Send Tina the render. Commit to a `claude/` branch, and only merge when she says so.

## Gotchas

- `bpy` must be imported before `bmesh`, or you get `ModuleNotFoundError: bmesh`.
- After `bmesh.from_mesh`, call `ensure_lookup_table()` before indexing faces.
- Eevee needs a GPU. Use Cycles on CPU (`lp.render` already does).

## Roof check (every building)
- Run `python3 scenes/eave_check.py` and look at all corners: nothing (beams, post tops, wall tops, signs) may poke through a curved roof.
- Beams and posts stay below the eave; the roof's sag only bends the ridge, never the eaves.

## Built like in real life (every model)
Build in the order a carpenter would, and every part must be held by something:
1. Ground first: a footing or stone base that sits on (or slightly into) the ground. Nothing hovers.
2. Posts and walls stand on the base. Beams rest on posts or walls, never float between them.
3. Roofs rest on the walls; the eave is the lowest roof line, and nothing (beams, post tops, wall tops, signs, chimneys) pokes through tiles. A roof's sag only bends the ridge.
4. Things that hang (signs, lanterns, buckets) hang from something: a bracket set into the wall, a chain or a rope you can see.
5. Things that lean or sit (sacks, barrels, tools) rest on the ground, a shelf or a hook.
6. Parts may meet and sink a little into each other (a post into its footing), but visible faces must not cut through other visible faces.
7. Sizes are real: doors about 2 m, benches 0.45 m seats, steps 0.2 m, a person about 1.8 m.

Checks before calling a model done:
- `python3 scenes/build_check.py`: must say TOTAL floating parts: 0 (every part touches the ground or another part).
- `python3 scenes/eave_check.py` for buildings: look at every corner; nothing through the roof.
- Look at a close render from a low angle, not just the overview.

## Current approach (read first)
Follow style/WORKFLOW.md and style/QUALITY.md: kit parts as sculpted custom meshes in grey clay first, Tina's OK between steps, compare with the references, never lower the bar.
