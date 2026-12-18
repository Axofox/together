"""Character style check: lineup of villagers from poor to rich.
Run from the repo root:  python3 scenes/characters_test.py
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import lowpoly as lp  # noqa: E402

lp.reset()
p = lp.Prop("floor")
p.box((6, 3, 0.1), (0, 0, -0.05), col="cloth_grey", jitter=0.0)
p.build((0, 0, -0.1))
looks = [
    dict(hair="hair_brown", shirt="cloth_brown", pants="cloth_brown", hat="hood", hat_col="cloth_brown", belt=None, build=0.9),
    dict(hair="hair_black", beard="hair_black", shirt="mustard", overalls="cloth_grey", hat="brim", hat_col="straw", build=1.15),
    dict(skin="skin_deep", hair="hair_black", shirt="cloth_blue", pants="cream", hat="none"),
    dict(hair="hair_ginger", beard="hair_ginger", shirt="cream", pants="cloth_brown", overalls="leather", hat="cap", hat_col="terracotta"),
    dict(skin="skin_tan", hair="hair_grey", beard="hair_grey", shirt="purple", pants="cloth_red", hat="cap", hat_col="cloth_red", belt="gold", build=1.2),
]
for i, lk in enumerate(looks):
    lp.person(f"v{i}", (-2.2 + i * 1.1, 0, 0), rot_z=-12, seed=i, **lk)
lp.studio()
lp.iso_camera((0, 0, 0.7), dist=8, elev=14, azim=-18, lens=50)
lp.render(os.path.abspath("renders/characters_test.png"), res=(1200, 600), samples=32)
