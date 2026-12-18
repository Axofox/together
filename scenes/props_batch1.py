"""Props batch 1: log pile, stone pile, notice board, bar counter, tavern table.
Run from the repo root:  python3 scenes/props_batch1.py
Exports one GLB per prop to assets/props/ and renders a lineup plus close-ups.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import lowpoly as lp  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BUILDERS = [
    ("log_pile", lp.log_pile, dict(seed=11)),
    ("stone_pile", lp.stone_pile, dict(seed=12)),
    ("notice_board", lp.notice_board, dict(seed=13)),
    ("bar_counter", lp.bar_counter, dict(seed=14)),
    ("tavern_table", lp.tavern_table, dict(seed=15)),
]

# 1) export each prop on its own
for name, fn, kw in BUILDERS:
    lp.reset()
    obj = fn((0, 0, 0), **kw)
    print(name, "tris", lp.tris(obj))
    lp.export_glb(os.path.join(ROOT, "assets", "props", f"{name}.glb"), [obj])

# 2) lineup render on a ground slab, with a villager for scale
lp.reset()
lp.ground_tile((0, 0, -0.6), w=12, d=5, h=0.6, seed=3)
xs = [-4.6, -2.4, 0.0, 2.6, 5.0]
for (name, fn, kw), x in zip(BUILDERS, xs):
    fn((x, 0.3 if name != "notice_board" else 1.0, 0), **kw)
lp.person("for_scale", (1.2, -1.3, 0), rot_z=20, seed=2, shirt="cloth_blue", hat="cap", hat_col="cloth_brown")
lp.studio()
lp.iso_camera((0.2, 0, 0.7), dist=16.5, elev=24, azim=-14, lens=50)
lp.render(os.path.join(ROOT, "renders", "props_batch1.png"), res=(1400, 800), samples=40)
