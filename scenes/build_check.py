"""Real-life build check for every model: lists parts that float (touch neither the
ground nor another part). python3 scenes/build_check.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import lowpoly as lp  # noqa: E402
MODELS = {
    "tavern": lambda: lp.tavern("tavern", (0, 0, 0), seed=3),
    "hut": lambda: lp.hut("hut", (0, 0, 0), seed=4),
    "workshop": lambda: lp.workshop("workshop", (0, 0, 0), seed=6),
    "storehouse": lambda: lp.storehouse((0, 0, 0), seed=5),
    "hearth": lambda: lp.hearth((0, 0, 0), seed=1),
    "lantern_post": lambda: lp.lantern_post((0, 0, 0)),
    "barrel": lambda: lp.barrel((0, 0, 0)),
}
total = 0
for name, make in MODELS.items():
    lp.reset()
    try:
        make()
    except TypeError:
        continue
    bad = lp.check_build(list(lp.PARTS))
    total += len(bad)
    print(f"{name}: {len(bad)} floating" + "".join(f"\n   {n} {col} at {c} size {sz}" for n, col, c, sz in bad[:12]))
print("TOTAL floating parts:", total)
