# Asset workflow (how every new or reworked asset is made)

Act as a senior stylized 3D environment artist working in Blender (tools/lowpoly.py, headless bpy in the cloud workspace).
Read first: style/QUALITY.md, style/STYLE.md, the references in style/references/ (style only, never copied).

## Steps, with Tina's OK between them
1. Kit parts first, in neutral grey clay: sculpted beams, irregular stones, curved overlapping shingles, a recessed window, a board door, a curved roof section (3 variations each where it makes sense). Render a component showcase.
2. Compare the render side by side with the references; write down what still differs; fix that; show Tina.
3. Only when the parts are approved: assemble an original building from them (rough massing first, then details). Show Tina.
4. Then colour and texture (painted with a bit of dirt). Show Tina.
5. Reuse the same kit for every other building and prop, so the whole island looks like one artist made it.

## Every step
- Look at every render before calling it done; never claim it meets the standard without looking.
- Run the kit gate (0 floating, 0 flicker, normals, UVs, budget) and look at the review sheet from every side.
- If the modeling approach can't reach the standard, say so and propose a better approach rather than lowering the bar.

## Kit functions to build in tools/lowpoly.py (custom meshes, not plain primitives)
sculpted_beam, irregular_stone, curved_shingle, recessed_window, board_door, curved_roof, weathered_plank, timber_frame.
Each has parameters for proportions, curvature, bevel, thickness and controlled variation.
