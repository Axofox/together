"""Tavern v4 style test. python3 scenes/tavern_v4.py [az]"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import lowpoly as lp  # noqa: E402
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
az = float(sys.argv[1]) if len(sys.argv) > 1 else -30
lp.reset()
lp.ground_tile((0, 0, -0.8), w=24, d=20, h=0.8, seed=2)
lp.tavern("tavern", (0, 0, 0), seed=3)
lp.studio("golden")
lp.iso_camera((0, 0, 4.0), dist=27, elev=18, azim=az, lens=50, dof=0.3)
lp.render(os.path.join(ROOT, "renders", f"tavern_v4_{int(az)}.png"), res=(1000, 760), samples=32)
