"""Stone paths as a set, built from the shop kit (tools/shops.py): dark grey flagstones between a raised kerb.

Run: python3 tools/paving.py --macro --export            writes site/assets/shops/paving.glb and paving_macro.webp
     python3 tools/paving.py --sheet /tmp/paving.png [clay|paint]     a square, a road, an opening and an entrance on one lawn

Everything sits on a 3 m grid. The file holds loose parts, each round the middle of its tile:
  floor_a, floor_b, floor_c   3 x 3 m of flagstones, turned at random so no two tiles look alike
  kerb_a, kerb_b              the raised border along the front (-y) side
  gate                        the same side with an opening of 1.7 m between two taller stones, and a doorstep outside
  corner                      the kerb stone in the front left corner
site/paving.js puts them together: it finds the borders by itself. Same rules here in `tile`.
"""
import os
import sys
from math import cos, pi, sin

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shops as S
from shops import Kit, T, Vector

TILE, KERB = 3.0, .30                     # metres: one tile, the width of the border (same in site/paving.js)
FLOOR, TOP = .065, .175                   # height of the flagstones and of the kerb
GATE = 1.7                                # width of an opening


def slab(k, x0, y0, x1, y1, z, mat='paving', ch=.030, cut=.075, low=.015, play=.010):
    """One stone seen from above: worn corners, a worn edge all round, no underside (nobody sees it)."""
    r = k.rnd
    cx, cy, a, b = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    c = [min(a, b) * .5 if cut > min(a, b) * .5 else cut * r.uniform(.6, 1.35) for _ in range(4)]
    ring = [(-a + c[0], -b), (a - c[1], -b), (a, -b + c[1]), (a, b - c[2]), (a - c[2], b), (-a + c[3], b), (-a, b - c[3]), (-a, -b + c[0])]
    ring = [(p + r.uniform(-play, play) * .6, q + r.uniform(-play, play) * .6) for p, q in ring]
    tilt = (r.uniform(-1, 1) * play / a, r.uniform(-1, 1) * play / b)
    at = lambda p, q, f: (cx + p * f[0], cy + q * f[1])
    inner = (1 - ch / a, 1 - ch / b)
    verts = [(*at(p, q, (1, 1)), low) for p, q in ring] + [(*at(p, q, (1, 1)), z - ch * .75 + p * tilt[0] + q * tilt[1]) for p, q in ring] + [(*at(p, q, inner), z + p * tilt[0] + q * tilt[1]) for p, q in ring]
    u, v = r.random(), r.random()
    side = lambda i: (verts[i][0] + u, verts[i][1] + v + (z - verts[i][2]))
    faces = [tuple(range(16, 24))]
    if mat == 'paving':                                                # its foot is buried in the joints: the worn edge runs straight down into them
        verts[8:16] = [(*v[:2], low) for v in verts[:8]]
    for lo in ((8,) if mat == 'paving' else (0, 8)): faces += [(lo + i, lo + (i + 1) % 8, lo + 8 + (i + 1) % 8, lo + 8 + i) for i in range(8)]
    k.add(mat, verts, faces, [[side(i) for i in f] for f in faces])


def split(r, total, n):
    """n widths that differ but add up."""
    w = [r.uniform(.78, 1.28) for _ in range(n)]
    return [x * total / sum(w) for x in w]


def floor(k):
    """Five courses of flagstones on dark joints. The joints end at the tile's edge, so tiles meet like any two stones."""
    r, h, g = k.rnd, TILE / 2, .017
    n = 6
    p = [(-h + TILE * i / n) * 1.012 for i in range(n + 1)]               # the bed has points inside, so it can follow the ground
    k.add('joint', [(x, y, .030) for y in p for x in p], [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)], [[(0, 0)] * 4] * (n * n))
    y = -h
    for row, d in enumerate(split(r, TILE, 5)):
        x = -h
        for w in split(r, TILE, 4 if row % 2 else 5):
            slab(k, x + g, y + g, x + w - g, y + d - g, FLOOR + r.uniform(-.008, .010)); x += w
        y += d


def kerb_stones(k, x0, x1, n):
    r, y = k.rnd, -TILE / 2
    for w in split(r, x1 - x0, n):
        slab(k, x0 + .008, y + .012, x0 + w - .008, y + KERB - .012, TOP + r.uniform(-.010, .010), 'kerb', .045, .05, -.12, .008); x0 += w


def kerb(k, plants=()):
    e = TILE / 2 - KERB
    kerb_stones(k, -e, e, 4 if plants else 3)
    for x, size, kind in plants: k.tuft(x, -TILE / 2 - .06, 0, size, 5, kind)


def gate(k):
    r, y, e, g = k.rnd, -TILE / 2, TILE / 2 - KERB, GATE / 2
    for s in (-1, 1):
        a, b = sorted((s * (g + .01), s * (e - .008)))
        slab(k, a, y - .03, b, y + KERB + .03, .34 + r.uniform(-.01, .01), 'kerb', .07, .09, -.12, .010)
    x = -g - .06                                                      # the doorstep: three flagstones outside the border
    slab(k, x, y - .56, -x, y + .01, .030, 'joint', .012, .05, -.12, 0)
    for w in split(r, -2 * x, 3): slab(k, x + .02, y - .54, x + w - .02, y - .02, FLOOR + r.uniform(-.006, .006), low=-.05); x += w
    k.tuft(g + .42, y - .10, 0, .24, 5, 'grass')


def corner(k):
    h = TILE / 2
    slab(k, -h + .010, -h + .010, -h + KERB - .010, -h + KERB - .010, TOP + .022, 'kerb', .05, .07, -.12, .006)


PARTS = {'floor_a': floor, 'floor_b': floor, 'floor_c': floor, 'kerb_a': kerb,
         'kerb_b': lambda k: kerb(k, ((-.75, .22, 'grass'), (.62, .20, 'broad'))), 'gate': gate, 'corner': corner}


def paving():
    k = Kit(311)
    for i, (name, make) in enumerate(PARTS.items()):
        k.moving(name, ((i % 3) * 5, (i // 3) * 5, 0)); n = len(k.parts)
        make(k)
        for p in k.parts[n:]:
            for v in p[2]: v += k.pivots[name]                         # laid out apart, so none shades another in the bake
    return k


def check(k):
    """Flush faces: the kit looks at the node 'shell' only, so every part is looked at as if it were one."""
    names = [p[0] for p in k.parts]
    k.parts = [('shell', *p[1:]) for p in k.parts]
    bad = S.settle(k)
    k.parts = [(n, *p[1:]) for n, p in zip(names, k.parts)]
    return bad


def to_scene(mode):
    k = paving(); bad = check(k)
    used = {p[1] for p in k.parts}
    for m in [m for m in S.MATS if m not in used]: del S.MATS[m]       # only our own textures are needed
    root = S.to_blender(k, 'paving', S.materials(mode))
    for o in list(root.children):                                      # the kit's empty 'shell'
        if o.type == 'MESH' and not o.data.polygons: S.bpy.data.objects.remove(o)
    return k, root, bad


def export():
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument('--macro', action='store_true'); ap.add_argument('--export', action='store_true'); a = ap.parse_args()
    bpy = S.bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    k, root, bad = to_scene('plain')
    if a.macro:
        for o in root.children: o.location.z += .80                    # a path is not splashed like the foot of a wall
        S.bake_macro(root, 'paving', 1024)
        for o in root.children: o.location.z -= .80
    else: S.macro_uv(root)
    print('paving', {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in root.children}, 'flicker', len(bad), bad[:5], 'floating', len(S.floating(k)))
    if a.export:
        from PIL import Image
        out = os.path.join(S.ROOT, 'site', 'assets', 'shops')
        bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'paving.glb'), export_format='GLB', export_yup=True, export_image_format='NONE', export_apply=True)
        Image.open(os.path.join(S.TEX, 'paving_macro.png')).convert('RGB').save(os.path.join(out, 'paving_macro.webp'), quality=70, method=6)


SIDES = ((0, -1), (1, 0), (0, 1), (-1, 0))                             # front, right, back, left: a quarter turn each


def tile(cells, gates, i, j):
    """The parts of one tile: (name, quarter turns). A border where no tile follows, a corner stone where two borders meet or a path turns."""
    has = lambda d, e=(0, 0): (i + d[0] + e[0], j + d[1] + e[1]) in cells
    out = [('floor_' + 'abc'[(i * 7 + j * 5) % 3], (i * 3 + j) % 4)]
    for t, d in enumerate(SIDES):
        left = SIDES[(t + 3) % 4]                                     # the side before it: they share the corner
        if not has(d): out.append(('gate' if (i, j, t) in gates else 'kerb_' + 'ab'[(i + j + t) % 2], t))
        if not (has(d) and has(left) and has(d, left)): out.append(('corner', t))
    return out


def sheet(path, mode):
    bpy = S.bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    k, root, _ = to_scene('clay' if mode == 'clay' else 'library')
    parts = {o.name: o for o in root.children}
    cells = {(x, y) for x in range(3) for y in range(3)} | {(3, 1), (4, 1), (5, 1), (6, 1), (5, 2), (5, 0), (5, -1), (-1, 1), (-2, 1)}
    gates = {(4, 1, 0), (6, 1, 1), (-2, 1, 3), (5, -1, 0), (1, 2, 2)}
    for i, j in sorted(cells):
        for name, t in tile(cells, gates, i, j):
            o = parts[name].copy(); bpy.context.collection.objects.link(o); o.parent = None
            o.location = (i * TILE, j * TILE, 0); o.rotation_euler.z = t * pi / 2
    for o in parts.values(): bpy.data.objects.remove(o)
    S.stage(mode == 'clay')
    S.shot(path, (6, 2.6, 0), -12, 42, 27, (1500, 900), 46)
    S.shot(path.replace('.png', '_near.png'), (12, 1.6, 0), -30, 28, 9, (1300, 800), 46)


if __name__ == '__main__':
    if '--sheet' in sys.argv:
        i = sys.argv.index('--sheet'); sheet(sys.argv[i + 1], 'clay' if 'clay' in sys.argv[i + 2:] else 'paint')
    else: export()
