"""Island layout from Tina's Blender island (2026-12-20).

Reads site/assets/island/island.json (exported from Blender: Island_v1 / Island_terrain,
recentred, centimetres, one colour per triangle) and writes site/island_layout.json:
the coastline (contour at sea level), and trees: a forest on the side away from the start, rare trees near it.
Nothing else: no roads, buildings, rocks, streams or spots (those come later from Blender).

    python3 tools/island_from_blender.py
"""
import json, math, random
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'site/assets/island/island.json'
TREES = ROOT / 'site/assets/island/trees.json'
OUT = ROOT / 'site/island_layout.json'
SEED = 20261220
CELL = 1.0              # height grid, metres
SEA = 0.55              # below this the game counts it as water (blocked())

d = json.loads(SRC.read_text())
V = np.array(d['verts'], dtype=np.float64).reshape(-1, 3) / 100.0
T = np.array(d['tris'], dtype=np.int64).reshape(-1, 3)
C = np.array(d['cols'], dtype=np.float64).reshape(-1, 3) / 255.0
x0, y0 = V[:, 0].min() - 2, V[:, 1].min() - 2
nx, ny = int((V[:, 0].max() + 2 - x0) / CELL) + 1, int((V[:, 1].max() + 2 - y0) / CELL) + 1
H = np.full((ny, nx), -10.0)
K = np.zeros((ny, nx, 3))
slope = np.zeros((ny, nx))
for ti, (a, b, c) in enumerate(T):
    A, B, Cc = V[a], V[b], V[c]
    n = np.cross(B - A, Cc - A)
    nz = abs(n[2]) / (np.linalg.norm(n) + 1e-12)
    i0, i1 = int((min(A[0], B[0], Cc[0]) - x0) / CELL), int((max(A[0], B[0], Cc[0]) - x0) / CELL) + 1
    j0, j1 = int((min(A[1], B[1], Cc[1]) - y0) / CELL), int((max(A[1], B[1], Cc[1]) - y0) / CELL) + 1
    gx, gy = np.meshgrid(x0 + (np.arange(i0, i1 + 1) + 0.5) * CELL, y0 + (np.arange(j0, j1 + 1) + 0.5) * CELL)
    den = (B[1] - Cc[1]) * (A[0] - Cc[0]) + (Cc[0] - B[0]) * (A[1] - Cc[1])
    if abs(den) < 1e-12:
        continue
    w1 = ((B[1] - Cc[1]) * (gx - Cc[0]) + (Cc[0] - B[0]) * (gy - Cc[1])) / den
    w2 = ((Cc[1] - A[1]) * (gx - Cc[0]) + (A[0] - Cc[0]) * (gy - Cc[1])) / den
    w3 = 1 - w1 - w2
    m = (w1 >= -1e-6) & (w2 >= -1e-6) & (w3 >= -1e-6)
    if not m.any():
        continue
    z = w1 * A[2] + w2 * B[2] + w3 * Cc[2]
    jj, ii = np.nonzero(m)
    H[j0 + jj, i0 + ii] = z[m]
    K[j0 + jj, i0 + ii] = C[ti]
    slope[j0 + jj, i0 + ii] = nz

# coastline: marching squares on the sea-level contour, keep the longest loop
def contour(level):
    segs = []
    for j in range(ny - 1):
        for i in range(nx - 1):
            q = [H[j, i], H[j, i + 1], H[j + 1, i + 1], H[j + 1, i]]
            p = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            pts = []
            for k in range(4):
                a, b = q[k], q[(k + 1) % 4]
                if (a >= level) != (b >= level):
                    t = (level - a) / (b - a)
                    pa, pb = p[k], p[(k + 1) % 4]
                    pts.append((round(x0 + (pa[0] + (pb[0] - pa[0]) * t + 0.5) * CELL, 2),
                                round(y0 + (pa[1] + (pb[1] - pa[1]) * t + 0.5) * CELL, 2)))
            if len(pts) == 2:
                segs.append(tuple(pts))
            elif len(pts) == 4:
                segs += [(pts[0], pts[1]), (pts[2], pts[3])]
    nb = {}
    for a, b in segs:
        nb.setdefault(a, []).append(b)
        nb.setdefault(b, []).append(a)
    seen, loops = set(), []
    for s in nb:
        if s in seen:
            continue
        loop, cur, prev = [s], s, None
        seen.add(s)
        while True:
            nxt = [q for q in nb[cur] if q != prev and q not in seen]
            if not nxt:
                break
            prev, cur = cur, nxt[0]
            seen.add(cur)
            loop.append(cur)
        loops.append(loop)
    return max(loops, key=len)

coast = contour(SEA)
coast = coast[::3]                                   # about every 3 m is plenty for the game
shore = contour(SEA - 0.5)[::3]

# start spot: the flattest open grass, not far from the beach (where new players arrive)
def is_grass(j, i):
    r, g, b = K[j, i]
    return g > r * 1.05 and g > b * 1.4 and g > 0.12
best = None
for j in range(14, ny - 14, 3):
    for i in range(14, nx - 14, 3):
        if not (1.6 < H[j, i] < 8) or not is_grass(j, i):
            continue
        win = H[j - 12:j + 13, i - 12:i + 13]
        if win.min() < 1.4:
            continue
        g = sum(is_grass(jj, ii) for jj in range(j - 12, j + 13, 4) for ii in range(i - 12, i + 13, 4))
        score = (win.max() - win.min()) - 0.05 * g
        if best is None or score < best[0]:
            best = (score, round(x0 + (i + 0.5) * CELL, 1), round(y0 + (j + 0.5) * CELL, 1))
start = [float(best[1]), float(best[2])]

# scattered trees: on grass (green wins over red and blue), gentle slopes, above the beach
rng = random.Random(SEED)
kinds = list(json.loads(TREES.read_text())['trees'].keys())
weights = {k: (3 if k.startswith('oak') else 2 if k.startswith(('beech', 'birch')) else 1) for k in kinds}
pool = [k for k in kinds for _ in range(weights[k])]
cand = []
for j in range(1, ny - 1):
    for i in range(1, nx - 1):
        h = H[j, i]
        r, g, b = K[j, i]
        if math.hypot(x0 + (i + 0.5) * CELL - start[0], y0 + (j + 0.5) * CELL - start[1]) < 14:
            continue
        if h < 1.6 or h > 45 or slope[j, i] < 0.85 or not (g > r * 1.05 and g > b * 1.4 and g > 0.12):
            continue
        cand.append((x0 + (i + 0.5) * CELL, y0 + (j + 0.5) * CELL))
rng.shuffle(cand)

# Forest on the side away from the start spot, rare trees on the start side (Tina, 2026-12-20).
# The forest edge wanders, the forest has thick patches and thin bits, species come in stands.
def ss(e):
    e = max(0.0, min(1.0, e))
    return e * e * (3 - 2 * e)

def wave(x, y, k, ph):
    return (math.sin(x * .021 * k + 1.3 + ph) * math.cos(y * .027 * k - .7 + ph) + .6 * math.sin(x * .05 * k + y * .043 * k + 2.1 + ph)) / 1.6

gxs, gys = [c[0] for c in cand], [c[1] for c in cand]
cx, cy = sum(gxs) / len(gxs), sum(gys) / len(gys)
ax, ay = start[0] - cx, start[1] - cy
al = math.hypot(ax, ay) or 1
ax, ay = ax / al, ay / al
span = max(max(gxs) - min(gxs), max(gys) - min(gys))

def forest(x, y):
    edge = -((x - cx) * ax + (y - cy) * ay) / span + .12 * wave(x, y, 1, 0)
    return ss((edge + .05) / .25)

def stand(x, y):
    fam = ('pine', 'beech') if wave(x, y, 2.6, 4) > 0 else ('oak', 'birch')
    if rng.random() < .15:
        fam = ('oak', 'birch', 'beech', 'pine')
    return rng.choice([k for k in kinds if k.startswith(fam)])

MAX_FOREST, MAX_OPEN = 170, 35                    # fewer trees than before (307)
cell = 4.0
taken, trees, nf, no = {}, [], 0, 0
for x, y in cand:
    f = forest(x, y)
    thick = .5 + .5 * ss((wave(x - 40, y + 70, 3.3, 1) + .6) / 1.2)
    if f > .1:
        if nf >= MAX_FOREST or rng.random() > f * thick:
            continue
        gap = 5.5 + 6 * (1 - f)
    else:
        if no >= MAX_OPEN or rng.random() > .25:
            continue
        gap = 22
    gx, gy = int(x // cell), int(y // cell)
    r = int(gap // cell) + 1
    if any(math.hypot(x - tx, y - ty) < gap for ix in range(gx - r, gx + r + 1) for iy in range(gy - r, gy + r + 1) for tx, ty in taken.get((ix, iy), [])):
        continue
    taken.setdefault((gx, gy), []).append((x, y))
    trees.append([round(x + rng.uniform(-0.4, 0.4), 2), round(y + rng.uniform(-0.4, 0.4), 2), stand(x, y) if f > .1 else rng.choice(pool)])
    if f > .1:
        nf += 1
    else:
        no += 1

xs, ys = [p[0] for p in coast], [p[1] for p in coast]
layout = {
    'seed': 8,
    'source': 'Blender Island_v1 / Island_terrain, tools/island_from_blender.py',
    'terrain': 'assets/island/island.json',
    'treeKit': 'assets/island/trees.json',
    'config': {'land_w': round(max(xs) - min(xs)), 'land_h': round(max(ys) - min(ys)), 'beach': 10, 'trees': len(trees), 'walk_speed': 3.0},
    'start': start,
    'coast': coast, 'shore': shore,
    'roads': [], 'mountains': [], 'trees': trees, 'rocks': [], 'meadows': [], 'streams': [],
    'islets': [], 'clumps': [], 'spots': [],
}
OUT.write_text(json.dumps(layout, separators=(',', ':')))
print(f'start {start}, coast {len(coast)} pts, {layout["config"]["land_w"]} x {layout["config"]["land_h"]} m, trees {len(trees)} (forest {nf}, open side {no}) from {len(cand)} grass cells')
