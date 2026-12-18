"""Cottage style check (style lock v3): tavern, hut and storehouse together.
Run from the repo root:  python3 scenes/cottage_test.py [golden|night] [W H S]
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import lowpoly as lp  # noqa: E402

mood = sys.argv[1] if len(sys.argv) > 1 else "golden"
W, H, S = (int(v) for v in (sys.argv[2:5] if len(sys.argv) > 4 else (1200, 800, 40)))
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
lp.reset()
lp.ground_tile((0, 0, -0.8), w=30, d=20, h=0.8, seed=2)
lp.tavern("tavern", (-3, 2, 0), seed=3)
lp.hut("hut", (9.5, -1.5, 0), seed=4, rot_z=-18)
lp.storehouse((-12.5, -2.5, 0), seed=5, rot_z=12)
for i, (x, y, h) in enumerate([(-13, 7, 9), (13.5, 6, 10), (5.5, 8, 8.5), (-8, 8.5, 11)]):
    lp.pine((x, y, 0), height=h, tiers=4, seed=i)
for i, (x, y, h) in enumerate([(13, -7, 7.5), (-6, -7.5, 6.5), (2.5, -8, 7)]):
    lp.round_tree((x, y, 0), height=h, seed=10 + i, col=("leaf_sage", "leaf_gold", "leaf")[i % 3])
lp.person("a", (-4.5, -2.6, 0), rot_z=200, seed=1, hair="hair_black", beard="hair_black", shirt="mustard",
          overalls="cloth_grey", hat="brim", hat_col="straw")
lp.person("b", (7.0, -4.5, 0), rot_z=20, seed=2, skin="skin_tan", hair="hair_ginger", shirt="cloth_green",
          pants="cloth_brown", hat="none")
lp.studio(mood)
lp.iso_camera((0.5, 0.5, 2.5), dist=36, elev=24, azim=-20, lens=50, dof=0.5)
lp.render(os.path.join(ROOT, "renders", f"cottage_{mood}.png"), res=(W, H), samples=S)
