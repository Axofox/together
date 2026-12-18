"""Look test for the lighting and surface rework (look v2).
Run from the repo root:  python3 scenes/look_test.py [mood] [name]
Renders the props batch with villagers in the given mood (golden by default).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import lowpoly as lp  # noqa: E402

mood = sys.argv[1] if len(sys.argv) > 1 else "golden"
name = sys.argv[2] if len(sys.argv) > 2 else f"look_{mood}"
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

lp.reset()
lp.ground_tile((0, 0, -0.7), w=11, d=8, h=0.7, seed=3)
p = lp.Prop("path")  # a little dirt path across the tile
for i in range(9):  # stepping-stone style path, tiles never overlap
    p.box((0.95, 0.9, 0.04 + (i % 2) * 0.01), (-4.6 + i * 1.15, (i % 3) * 0.08, 0.0),
          rot=(0, 0, (i * 37) % 11 - 5), col="earth", jitter=0.08, bevel=0.01)
p.build((0, -1.6, 0.0), ground_shade=0)

lp.bar_counter((0.4, 1.6, 0), seed=14)
lp.tavern_table((2.6, -0.2, 0), seed=15)
lp.notice_board((-2.4, 2.4, 0), seed=13)
lp.log_pile((-4.0, 0.2, 0), seed=11)
lp.stone_pile((-2.2, -2.9, 0), seed=12)
lp.lantern_post((-1.4, 0.9, 0), seed=1)
lp.lantern_post((4.3, 1.7, 0), seed=2)
lp.pine((-4.6, 3.0, 0), height=4.2, seed=3)
lp.pine((4.7, 3.3, 0), height=3.6, seed=8)
lp.round_tree((-4.9, -1.2, 0), height=3.0, seed=4)
lp.bush((4.7, -3.2, 0), 0.4, seed=5)
lp.rock((3.2, -3.4, 0), 0.3, seed=6, moss="moss")
lp.person("a", (-0.3, 0.5, 0), rot_z=-160, seed=1, hair="hair_black", beard="hair_black",
          shirt="mustard", overalls="cloth_grey", hat="brim", hat_col="straw")
lp.person("b", (1.4, -0.4, 0), rot_z=70, seed=2, skin="skin_tan", hair="hair_ginger",
          shirt="cloth_green", pants="cloth_brown", hat="none")
lp.person("c", (2.5, -1.4, 0), rot_z=-10, seed=3, skin="skin_deep", hair="hair_black",
          shirt="terracotta", pants="cream", hat="cap", hat_col="cloth_blue")

lp.studio(mood)
lp.iso_camera((0.2, 0.2, 0.7), dist=17, elev=30, azim=-28, lens=55, dof=0.25)
lp.render(os.path.join(ROOT, "renders", f"{name}.png"), res=(int(os.environ.get("W", 1200)), int(os.environ.get("H", 900))), samples=int(os.environ.get("S", 48)))
