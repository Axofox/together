---
name: together-lighting
description: Use when lighting, rendering, framing or checking a render of Together game assets or scenes (repo Axofox/together-), in Blender or in the Three.js game: warm soft studio light, 3/4 diorama camera.
---

# Together: lighting and rendering

One lighting setup for every check render, mirrored in the game so assets look the same in both places.

## Blender check renders

```python
lp.studio()                                   # warm key, cool fill, backdrop, low ambient
lp.iso_camera(target, dist, elev=30, azim=-35, lens=50)
lp.render("renders/<name>.png", res=(1000, 1000), samples=40)
```

- **Key:** sun, 50 degrees down from upper left front, warm #fff0dc, energy 4, angle 8 degrees (soft shadow edges).
- **Fill:** sun from the opposite side, cool #cfdcff, 25 percent of the key.
- **Ambient:** world colour `backdrop` at strength 0.55. More ambient flattens the facets, so keep it low.
- **Colour management:** AgX, look Medium High Contrast.
- **Engine:** Cycles CPU, 32 to 48 samples, denoise on. Two cores take about 20 to 40 seconds per 1000 px render.
- **Character lineups:** lower camera (elev about 14), wider image (1200x600).
- **Single props:** put them on a small `ground_tile` so you judge them on grass, not on a void.

## Always check

After rendering, Read the PNG and check it against `style/references/`:

1. Facets are visible (not smooth, not flat-lit).
2. Colours stay muted and warm, with no blown-out greens.
3. Shadows are soft and fall to the lower right.
4. The silhouette reads at small size. Squint, or downscale to 200 px.
5. Nothing pokes through where it shouldn't.

Fix the asset and render again before showing Tina. Send her the render with one line saying what changed.

## Game (Three.js)

```js
renderer.toneMapping = THREE.AgXToneMapping;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const key = new THREE.DirectionalLight(0xfff0dc, 2.6);   // same direction as Blender key
key.castShadow = true;
const hemi = new THREE.HemisphereLight(0xcfdcff, 0x5b8540, 0.6);
scene.background = new THREE.Color(0x7a7378);
```

These intensities are a starting point. When the game and the Blender render differ, tune the game until it matches the render, not the other way round.

## Day, night and weather (later)

Keep the same setup and only change key colour and intensity plus the background: dawn #ffc9a0, night #6f7fb0 at 20 percent. Weather is fog plus a grey key.
