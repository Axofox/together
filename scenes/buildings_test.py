"""Buildings check: tavern and hut outside (golden), tavern cutaway inside, night.
Run from the repo root:  python3 scenes/buildings_test.py [golden|night|inside]
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import bpy  # noqa: E402
import lowpoly as lp  # noqa: E402

mode = sys.argv[1] if len(sys.argv) > 1 else "golden"
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
lp.reset()
lp.ground_tile((0, 0, -0.8), w=24, d=16, h=0.8, seed=2)
t = lp.tavern("tavern", (-2.5, 1.5, 0), seed=3)
lp.hut("hut", (8.0, -1.0, 0), seed=4, rot_z=-15)
# furniture inside the tavern (local coords, tavern at (-2.5, 1.5))
ox, oy = -2.5, 1.5
lp.bar_counter((ox - 1.5, oy + 2.4, 0.06), seed=14)
lp.tavern_table((ox + 1.6, oy - 0.6, 0.06), seed=15)
lp.tavern_table((ox - 2.6, oy + 0.2, 0.06), seed=16)
lp.hearth((ox + 3.95, oy + 0.6, 0.06), rot_z=-90, seed=1)
lp.barrel((ox - 3.9, oy + 2.8, 0.06))
lp.barrel((ox - 3.3, oy + 2.9, 0.06))
lp.lantern_post((ox - 1.2 + 1.6, oy - 4.6, 0), seed=2)
lp.notice_board((ox - 4.0, oy - 4.9, 0), seed=13)
lp.pine((-11, 6, 0), height=5.5, seed=1)
lp.pine((11.5, 5.5, 0), height=4.8, seed=2)
lp.round_tree((10.5, -6.0, 0), height=3.6, seed=3)
lp.person("a", (ox - 1.0, oy - 4.4, 0), rot_z=200, seed=1, hair="hair_black", beard="hair_black",
          shirt="mustard", overalls="cloth_grey", hat="brim", hat_col="straw")
lp.person("b", (6.6, -3.4, 0), rot_z=20, seed=2, skin="skin_tan", hair="hair_ginger", shirt="cloth_green",
          pants="cloth_brown", hat="none")
if mode == "inside":
    bpy.data.objects["roof"].hide_render = True
    lp.person("c", (ox - 1.0, oy + 1.4, 0.06), rot_z=180, seed=3, skin="skin_deep", hair="hair_black",
              shirt="terracotta", pants="cream", hat="cap", hat_col="cloth_blue")
mood = "night" if mode == "night" else "golden"
lp.studio(mood)
if mode == "inside":
    lp.iso_camera((ox, oy, 0.8), dist=17, elev=52, azim=-25, lens=50, dof=0.6)
else:
    lp.iso_camera((1.5, 0.5, 1.6), dist=30, elev=26, azim=-24, lens=50, dof=0.4)
lp.render(os.path.join(ROOT, "renders", f"buildings_{mode}.png"),
          res=(int(os.environ.get("W", 1200)), int(os.environ.get("H", 800))), samples=int(os.environ.get("S", 40)))
for o in bpy.context.scene.objects:
    if o.type == "MESH" and o.parent and o.parent.name in ("tavern", "hut"):
        print("TRIS", o.parent.name, o.name, lp.tris(o))
