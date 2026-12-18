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
