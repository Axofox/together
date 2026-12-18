# Together

Cosy medieval life sim for 1 to 10 friends, in the browser. One shared island: work, earn, dress up, hang out at the tavern, build a castle together.

- Rules: `rules.md` (Decided vs Proposal, keep that marking)
- Style lock: `style/STYLE.md` (read before making any asset)
- Props to build: `props.md` (tick items when the GLB exists)
- Blender toolkit: `tools/lowpoly.py` (`pip install --break-system-packages bpy`, runs headless)
- Island layout: `tools/island_layout.py [seed]` writes `layout/island_layout.json` (all positions in metres) and `renders/island_layout.png`. The 3D island is built from that JSON.
- Web preview: `site/` (Three.js, vendored, no build step). `site/main.js` builds the 3D island from `site/island_layout.json` (the layout script writes it). Netlify publishes `site/`.
- Skills: `.claude/skills/` (modeling, texturing, lighting)

Working rules:
- References set the style only. Never copy the reference art: every asset and layout is an original, seeded, randomised design in that style.
- The island is big. Small dioramas are only for style tests.
- Tina works from her phone. Show renders, keep replies short, no em dashes.
- Look at every render before calling an asset done.
- Work on `claude/` branches. Merge only when Tina says so.
