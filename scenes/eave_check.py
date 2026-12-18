"""Close renders of every building's corners, to catch parts poking through the curved roofs.
python3 scenes/eave_check.py   -> renders/eave_<building>_<n>.png"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import lowpoly as lp  # noqa: E402
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
for name, fn, seed, at, dist in [b for b in (("tavern", lp.tavern, 3, (0, 0, 3.0), 15), ("hut", lp.hut, 4, (0, 0, 2.2), 9)) if b[0] in os.environ.get("ONLY", "tavern hut")]:
    for n, az in enumerate((-40, 40, 140, 220)):
        lp.reset()
        lp.ground_tile((0, 0, -0.8), w=20, d=16, h=0.8, seed=2)
        fn(name, (0, 0, 0), seed=seed)
        lp.studio("golden")
        lp.iso_camera(at, dist=dist, elev=14, azim=az, lens=50, dof=0.0)
        lp.render(os.path.join(ROOT, "renders", f"eave_{name}_{n}.png"), res=(600, 420), samples=12)
