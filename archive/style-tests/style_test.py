"""Style lock test: one diorama tile with nature props and three villagers.
Run from the repo root:  python3 scenes/style_test.py
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import lowpoly as lp  # noqa: E402

lp.reset()
lp.ground_tile((0, 0, 0), w=5, d=5, h=0.9)
top = 0.9

# pond
p = lp.Prop("pond")
p.box((1.6, 1.1, 0.05), (0, 0, 0.0), col="water", jitter=0.02)
p.build((0.6, 0.45, top - 0.02))

lp.cliff((0.9, 1.6, top), w=2.6, d=1.5, h=2.6, seed=4)
for i, (x, y, h) in enumerate([(-1.9, 1.9, 2.6), (-1.3, 2.0, 2.0), (2.1, 0.2, 2.2), (-2.0, -0.6, 1.8)]):
    lp.pine((x, y, top), height=h, seed=i + 1)
lp.round_tree((-0.4, 1.6, top), height=2.3, seed=7)
lp.round_tree((0.6, -1.9, top), height=1.8, seed=9, col="leaf_olive")
lp.bush((-1.9, -1.9, top), 0.35, seed=2)
lp.rock((1.9, -1.3, top), 0.35, seed=5, moss="moss")
lp.rock((2.2, -1.9, top), 0.2, seed=6)
lp.mushroom((-0.9, -1.4, top), seed=1)
lp.mushroom((-0.8, -1.55, top), 0.1, seed=2)
lp.crate((1.0, -0.6, top), seed=3)
lp.barrel((1.55, -0.45, top))
lp.stump_with_axe((-1.3, 0.6, top))

lp.person("miner", (-0.6, -0.3, top), rot_z=15, hair="hair_black", beard="hair_black",
          shirt="mustard", hat="brim", hat_col="straw", overalls="cloth_grey", build=1.1)
lp.person("smith", (0.25, -0.65, top), rot_z=-10, hair="hair_ginger", beard="hair_ginger",
          shirt="cream", pants="cloth_brown", hat="cap", hat_col="terracotta", overalls="leather")
lp.person("elder", (-1.3, -0.9, top), rot_z=30, skin="skin_tan", hair="hair_grey",
          beard="hair_grey", shirt="terracotta", hat="hood", hat_col="cloth_green", build=0.95)

lp.studio()
lp.iso_camera((0, 0, 1.4), dist=11, elev=30, azim=-32, lens=50)
out = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "renders", "style_test.png"))
lp.render(out, res=(1000, 1000), samples=40)

import bpy  # noqa: E402
total = sum(lp.tris(o) for o in bpy.context.scene.objects if o.type == "MESH")
print("TRIS", total)
lp.export_glb(out.replace(".png", ".glb"))
