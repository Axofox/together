---
name: "together-characters"
description: "Use when making or changing a villager, hat or other character part in Together, or a prop that must match a reference picture: box modelling through the picture's own camera, laid over the picture to check."
---

# Model from a picture

The picture is right, the model changes. Read `docs/notes/villagers.md` in the repo first. Tools: `tools/villager_box.py`, `tools/villager_kit.py`; patterns to copy: the functions in `tools/villagers.py`.

## Steps
1. **Match the camera.** Turn, tilt and scale a plain figure until its feet, chin and eyes lie on the picture. Put these numbers into `Sight(cx, hx, hy)`. From then on every place is a pixel plus a depth.
2. **Read the picture part by part** on an enlarged copy with a grid: outline pixels, colours, which part lies in front. Write the list down before modelling.
3. **One cube per form.** Extrude it along a path (`cube`), or build a closed form through rows (`hull`, `slab`). Wear the edges with a bevel.
4. **Split the faces and pull the points** until the outline and the inner edges match (`pull`). Move lines a little unevenly, otherwise cloth looks stiff.
5. **Lay it over the picture** half transparent, beside a plain comparison and views from four sides. Correct the biggest difference first. Expect two or three rounds.
6. **Leave out what is always covered** (`thin`). Parts that show when a hat is swapped or a limb moves stay.
7. **Try it in use:** other hats, other colours, walking, sitting, from behind, then in the game itself.

## Look for on every character
- The hat rests on the hair, no gap, no hair through the crown.
- Hair lies close to the face, in chunky locks with sharp planes.
- Bags and cloth are soft, hat lines run a little unevenly.
- Feet are long enough.
- No flattened shapes: enough thickness, one strong lamp and little fill light in the preview.
- Nothing floats: straps lie on the shoulders, gears sit on something, no gap under a belt.
- Cheeks are only slightly redder than the skin, without a dark ring.

## Lessons
- Mark buns by name (`p.buns`). Guessing them from their size once moved a fringe into a face.
- A piece that vanishes under a hat must not count as cover when hidden triangles are removed, or there are holes later.
- A line painted on a low brim must vanish together with the hat.
- Seams go slightly into the surface (3 mm), otherwise they stick out at worn edges.

## Show
Try one character first and wait for Tina's yes, then do the rest. Show one picture with original and model side by side.