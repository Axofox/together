---
name: together-lighting
description: Use when lighting, rendering, framing or checking a render of Together game assets or scenes (repo Axofox/together-), in Blender or in the Three.js game: golden-hour moods, gradient sky, miniature depth of field.
---

# Together: lighting and rendering

One set of light moods for every render, mirrored in the game so assets look the same in both places. Read the Light section of `style/STYLE.md`. The light references are `style/references/light-*.jpg` (style only, never copy them).

## Blender renders

```python
lp.studio("golden")            # golden (default), day, dusk, night
lp.iso_camera(target, dist, elev=30, azim=-28, lens=55, dof=0.25)
lp.render("renders/<name>.png", res=(1200, 900), samples=40)
```

- **Moods** live in `MOODS` in `tools/lowpoly.py`: gradient sky (horizon, middle, top), how much the sky lights the scene, the sun (colour, energy, elevation, direction), the fill, the exposure and the glow strength.
- **Golden is the default.** A low warm sun from behind the scene gives long soft shadows toward the camera, warm rims on top edges and lavender shade.
- **Sky:** the camera sees a soft vertical gradient. The scene is lit by the same colours by direction, so shadows take the sky's tint.
- **Glow:** `studio()` turns up `TogetherGlow` as the light drops, and at dusk and night it puts a warm point light in every glowing part (`glow_lights`). Night scenes need lanterns or windows, or they go flat.
- **Depth of field:** `dof` is the f-stop. Use 0.2 to 0.3 for the miniature look at diorama distance, or None for technical checks.
- **Engine:** Cycles CPU, AgX Base Contrast, denoise on. At 1200x900 with 40 samples a scene takes about 2 to 3 minutes on two cores. Iterate at 800x600 with about 28 samples (`W`, `H`, `S` env vars in `scenes/look_test.py`).
- **Character lineups:** a lower camera (elev about 14) and a wider image.
- **Single props:** put them on a small `ground_tile`, so you judge them on grass, not on a void.

## Always check

After rendering, Read the PNG and compare it with the references:

1. The light has a direction and a colour: warm sun, cool or lavender shade. Never flat grey.
2. Facets and the hand-made surface show (paint unevenness, lighter edges).
3. No black patches. Those come from overlapping faces at the same height: move or resize the parts.
4. Glowing parts glow, and at night they light the ground around them.
5. The silhouette reads at small size (downscale to 200 px).

Fix the scene and render again before showing Tina. Send her the render with one line saying what changed.

## Game (Three.js)

`site/main.js` has the same `MOODS` table and `setMood(name)`:

- Gradient sky texture as the background, fog in the horizon colour.
- `DirectionalLight` sun from the mood's elevation and direction, with soft shadows. In the game the elevation is kept at 14 degrees or more, so shadows don't stretch forever.
- `HemisphereLight` in the sky's middle colour, a fill light from the opposite side.
- Sea tinted toward turquoise (night: toward the sky).
- `AgXToneMapping`, exposure per mood.
- The light button cycles the moods, and `#golden`, `#day`, `#dusk` or `#night` in the URL picks one.

When the game and a Blender render differ, tune the game until it matches the render, not the other way round. Check with a headless Chrome screenshot (`--use-angle=swiftshader --enable-unsafe-swiftshader`) before updating the preview.
