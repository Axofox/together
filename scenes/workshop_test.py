"""Workshop style check next to the tavern. python3 scenes/workshop_test.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import lowpoly as lp  # noqa: E402
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
lp.reset()
lp.ground_tile((0, 0, -0.8), w=26, d=18, h=0.8, seed=2)
lp.workshop("workshop", (3.5, -1, 0), seed=6, rot_z=-10)
lp.tavern("tavern", (-7, 3, 0), seed=3, rot_z=8)
lp.studio("golden")
lp.iso_camera(tuple(float(v) for v in os.environ.get("AT", "0,0,3").split(",")), dist=float(os.environ.get("DIST", "24")), elev=float(os.environ.get("EL", "30")), azim=float(os.environ.get("AZ", "-25")), lens=50, dof=0.3)
lp.render(os.path.join(ROOT, "renders", "workshop_golden.png"), res=(1000, 680), samples=32)
