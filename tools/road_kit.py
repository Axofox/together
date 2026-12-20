"""Together road kit (v5, 2026-12-20): wobbly dirt road tiles on a 4 m grid.

Pure Python (no Blender needed). One source for the game and for Blender:
  python3 tools/road_kit.py            -> site/assets/roads/road_kit.json
In Blender: exec this file, then blender_build(kind, variant, location, rotation).

Pieces (rotation 0, connectors as N E S W, layout coords: x east, y north, z up):
  straight  N S        end       S          tee    N E S
  cross     N E S W    curve_s   S W        curve_l (2 x 2 tiles, manual placement)
Every piece has VARIANTS versions with different wobble. All wobble, width breathing,
height noise and colour noise fade out to nothing at the tile borders, so every border
has the same cross-section: any piece joins any other in any rotation, seamlessly.
Rules: style/STYLE.md, section Roads.
"""
import json
import math
import os
import random

TILE = 4.0        # grid size (m)
W = 2.0           # road width (m)
B = 0.45          # worn grass edge outside the road (m)
LIFT = 0.04       # road surface above the ground at its edge (m)
G = 1 / 3         # surface grid (m)
FADE = 0.9        # wobble fades to zero this close to a tile border (m)
VARIANTS = 3
LIM = W / 2 + B

# colours: sRGB hex, converted to linear for the game's vertex colours
COL = dict(dirt_light='#b48c60', dirt_dark='#977049', rut='#765537', edge='#8f8f58',
           rock='#b3aea6', rock_dark='#8b867e', grass='#7fae4a', grass_dark='#5f8f3e')


def lin(hexs, k=1.0):
    def c(v):
        v = v / 255
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    h = hexs.lstrip('#')
    return [min(1.0, c(int(h[i:i + 2], 16)) * k) for i in (0, 2, 4)]


def mix(a, b, t):
    return [a[i] + (b[i] - a[i]) * t for i in range(3)]


def ss(e):
    e = max(0.0, min(1.0, e))
    return e * e * (3 - 2 * e)


def border_fade(u, v):
    """1 inside the tile, 0 on any 4 m grid line (also the inner lines of 2x2 pieces)."""
    fu = ss(min(u % TILE, TILE - u % TILE) / FADE)
    fv = ss(min(v % TILE, TILE - v % TILE) / FADE)
    return fu * fv


def smin(a, b, k=0.5):
    h = max(k - abs(a - b), 0) / k
    return min(a, b) - h * h * k * 0.25


# distance to the road centre line, in tile coords (u, v from the piece's SW corner)
SDF = {
    'straight': (lambda u, v: abs(u - 2), 1),
    'end': (lambda u, v: abs(u - 2) if v < 2 else math.hypot(u - 2, v - 2), 1),
    'tee': (lambda u, v: smin(abs(u - 2), abs(v - 2) if u > 2 else math.hypot(u - 2, v - 2)), 1),
    'cross': (lambda u, v: smin(abs(u - 2), abs(v - 2)), 1),
    'curve_s': (lambda u, v: abs(math.hypot(u, v) - 2), 1),
    'curve_l': (lambda u, v: abs(math.hypot(u, v) - 6), 2),
}
CONNECT = {'straight': 'NS', 'end': 'S', 'tee': 'NES', 'cross': 'NESW', 'curve_s': 'SW'}


def wobble(u, v, ph):
    return (.30 * math.sin(.55 * v + .7 * math.sin(.31 * u + ph) + 1.3 + ph) + .13 * math.sin(1.3 * v + .4 * u + 2.1 + ph),
            .30 * math.sin(.55 * u + .7 * math.sin(.29 * v + ph) + .4 + ph) + .13 * math.sin(1.25 * u + .5 * v + .9 + ph))


def width_var(u, v, ph):
    return .14 * math.sin(.8 * u + 1.9 + ph) * math.cos(.7 * v + .6 + ph) + .07 * math.sin(2.1 * u - 1.7 * v + ph)


def noise(u, v, ph):
    return .5 * (math.sin(1.7 * u + .3 + ph) * math.cos(1.3 * v + 1.1 + ph) + .6 * math.sin(3.1 * u + 2.0 * v + ph))


def dist(kind, u, v, ph):
    f, _ = SDF[kind]
    F = border_fade(u, v)
    du, dv = wobble(u, v, ph)
    return f(u + du * F, v + dv * F) - width_var(u, v, ph) * F


def height(d, n):
    if d <= W / 2:
        t = d / (W / 2)
        return LIFT + .03 * (1 - t * t) - .035 * math.exp(-((d - .45) / .13) ** 2) + .012 * n
    t = min(1.0, (d - W / 2) / B)
    return LIFT * (1 - t) - .06 * t          # the outer rim dips under the grass


def colour(d, n, rnd_n):
    c = mix(lin(COL['dirt_dark']), lin(COL['dirt_light']), .5 + .5 * rnd_n)
    if d < W / 2:
        rut = math.exp(-((d - .45) / .13) ** 2)
        c = mix(c, lin(COL['rut']), .65 * rut)
    e = ss((d - (W / 2 - .25)) / (B + .25))
    return mix(c, lin(COL['edge']), e)


# ---- small meshes: rocks (faceted icosphere) and grass tufts
def _icosphere(sub):
    t = (1 + 5 ** .5) / 2
    vs = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t),
          (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]
    vs = [tuple(c / math.sqrt(sum(x * x for x in p)) for c in p) for p in vs]
    fs = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6),
          (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10),
          (8, 6, 7), (9, 8, 1)]
    for _ in range(sub):
        cache, nf = {}, []

        def mid(a, b):
            k = (min(a, b), max(a, b))
            if k not in cache:
                p = [(vs[a][i] + vs[b][i]) / 2 for i in range(3)]
                ln = math.sqrt(sum(x * x for x in p))
                vs.append(tuple(x / ln for x in p))
                cache[k] = len(vs) - 1
            return cache[k]
        for a, b, c in fs:
            ab, bc, ca = mid(a, b), mid(b, c), mid(c, a)
            nf += [(a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)]
        fs = nf
    return vs, fs


ICO = {0: _icosphere(0), 1: _icosphere(1)}


def rock_tris(rnd, x, y, z, r, flat=1.0, sub=1):
    vs, fs = ICO[sub]
    sx, sy, sz = rnd.uniform(.8, 1.2), rnd.uniform(.7, 1.1), rnd.uniform(.45, .7) * flat
    a = rnd.uniform(0, 6.28)
    ca, sa = math.cos(a), math.sin(a)
    pts = []
    for (px, py, pz) in vs:
        jx = px * r * sx * (1 + rnd.uniform(-.08, .08))
        jy = py * r * sy * (1 + rnd.uniform(-.08, .08))
        pts.append((x + jx * ca - jy * sa, y + jx * sa + jy * ca, z + pz * r * sz))
    base = lin(COL['rock']) if rnd.random() < .6 else lin(COL['rock_dark'])
    out = []
    for f in fs:
        tri = [pts[i] for i in f]
        up = sum(p[2] for p in tri) / 3 - z
        c = [min(1.0, ch * (0.85 + 0.3 * max(0, up / (r * sz + 1e-6))) * rnd.uniform(.94, 1.06)) for ch in base]
        out.append((tri, c))
    return out


def tuft_tris(rnd, x, y, z):
    out = []
    for _ in range(rnd.randint(4, 6)):
        h = rnd.uniform(.16, .32)
        bx, by = x + rnd.uniform(-.09, .09), y + rnd.uniform(-.09, .09)
        lx, ly = rnd.uniform(-.08, .08), rnd.uniform(-.08, .08)
        apex = (bx + lx, by + ly, z + h)
        base = [(bx + .035 * math.cos(a), by + .035 * math.sin(a), z - .01) for a in (0, 2.09, 4.19)]
        c = mix(lin(COL['grass_dark']), lin(COL['grass']), rnd.random())
        for i in range(3):
            out.append(([base[i], base[(i + 1) % 3], apex], c))
    return out


# ---- one piece
def build_piece(kind, variant):
    f, size = SDF[kind]
    ext = TILE * size
    ph = 1.7 * variant + 0.3
    n = int(round(ext / G))

    def d_at(u, v):
        return dist(kind, u, v, ph)

    verts = {}

    def vert(i, j):
        if (i, j) in verts:
            return verts[(i, j)]
        u, v = i * G, j * G
        d = d_at(u, v)
        on_border = i in (0, n) or j in (0, n)
        if d > LIM - G and not on_border:            # pull the outline onto the soft edge
            e = 1e-3
            gx = (d_at(u + e, v) - d_at(u - e, v)) / (2 * e)
            gy = (d_at(u, v + e) - d_at(u, v - e)) / (2 * e)
            gl = math.hypot(gx, gy) or 1
            st = (LIM - d) / gl
            u2, v2 = u + gx / gl * st, v + gy / gl * st
            if 0 < u2 < ext and 0 < v2 < ext:
                u, v, d = u2, v2, LIM
        F = border_fade(u, v)
        nz = noise(u, v, ph) * F
        verts[(i, j)] = ((u, v, height(d, nz)), colour(d, nz, noise(u * 1.9, v * 1.9, ph + 2) * F))
        return verts[(i, j)]

    surface = []
    for i in range(n):
        for j in range(n):
            cs = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            ds = [d_at(a * G, b * G) for a, b in cs]
            if all(dd < LIM + G * .71 for dd in ds) and any(dd < LIM for dd in ds):
                q = [vert(a, b) for a, b in cs]
                surface.append(([q[0][0], q[1][0], q[2][0]], [q[0][1], q[1][1], q[2][1]]))
                surface.append(([q[0][0], q[2][0], q[3][0]], [q[0][1], q[2][1], q[3][1]]))

    # decoration: boulder clusters beside the road, pebbles and tufts on the worn edge, flat stones in the dirt
    rnd = random.Random(sum(map(ord, kind)) * 101 + variant)
    deco, rocks = [], []
    m = .45                                          # stay clear of the joins
    tries = placed = 0
    want = 11 * size * size
    while tries < 60 * size * size and placed < want:
        tries += 1
        u, v = rnd.uniform(m, ext - m), rnd.uniform(m, ext - m)
        d = d_at(u, v)
        if W / 2 + .05 < d < W / 2 + .55 and rnd.random() < .45:
            r = rnd.uniform(.16, .3)
            for tri, c in rock_tris(rnd, u, v, r * .15, r):
                deco.append((tri, c))
            rocks.append((u, v, r * 1.05))
            for _ in range(rnd.randint(1, 2)):
                a = rnd.uniform(0, 6.28)
                rr = rnd.uniform(.07, .14)
                cx, cy = u + math.cos(a) * (r + rr) * .9, v + math.sin(a) * (r + rr) * .9
                deco += rock_tris(rnd, cx, cy, rr * .2, rr, sub=0)
            placed += 1
        elif W / 2 - .3 < d < W / 2 + .15:
            F = border_fade(u, v)
            z = height(d, noise(u, v, ph) * F)
            if rnd.random() < .6:
                deco += rock_tris(rnd, u, v, z + .01, rnd.uniform(.05, .1), sub=0)
            else:
                deco += tuft_tris(rnd, u, v, z)
            placed += 1
        elif d < W / 2 - .6 and rnd.random() < .12:
            F = border_fade(u, v)
            deco += rock_tris(rnd, u, v, height(d, noise(u, v, ph) * F) - .01, rnd.uniform(.12, .18), flat=.4, sub=0)
            placed += 1

    c0 = ext / 2                                     # origin at the piece's centre
    def pack(tris):
        pos, col = [], []
        for tri, c in tris:
            cs = c if isinstance(c[0], list) else [c, c, c]
            for (x, y, z), cc in zip(tri, cs):
                pos += [round((x - c0) * 1000), round((y - c0) * 1000), round(z * 1000)]   # millimetres
                col += [round(ch * 255) for ch in cc]                                    # linear 0..255
        return pos, col
    sp, sc = pack(surface)
    dp, dc = pack(deco)
    return dict(size=size, s=sp, sc=sc, d=dp, dc=dc,
                rocks=[[round(x - c0, 3), round(y - c0, 3), round(r, 3)] for x, y, r in rocks],
                tris=len(surface) + len(deco))


def build_kit():
    kit = dict(version=1, units='pos mm, colour linear 0-255', tile=TILE, width=W, connect=CONNECT, pieces={})
    for kind in SDF:
        kit['pieces'][kind] = [build_piece(kind, v) for v in range(VARIANTS)]
    return kit


def blender_build(piece, name, location=(0, 0, 0), rotation=0.0, collection=None):
    """Make one piece in Blender from build_piece() data (surface and decoration as one mesh)."""
    import bpy
    pos = piece['s'] + piece['d']
    col = piece['sc'] + piece['dc']
    vs = [tuple(c / 1000 for c in pos[i:i + 3]) for i in range(0, len(pos), 3)]
    fs = [(i, i + 1, i + 2) for i in range(0, len(vs), 3)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.update()
    attr = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
    for k in range(len(vs)):
        attr.data[k].color = (*[c / 255 for c in col[k * 3:k * 3 + 3]], 1)
    o = bpy.data.objects.new(name, me)
    o.location = location
    o.rotation_euler = (0, 0, rotation)
    (collection or bpy.context.scene.collection).objects.link(o)
    return o


if __name__ == '__main__':
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    kit = build_kit()
    out = os.path.join(root, 'site', 'assets', 'roads', 'road_kit.json')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'w') as fh:
        json.dump(kit, fh, separators=(',', ':'))
    for k, vs in kit['pieces'].items():
        print(k, [p['tris'] for p in vs], 'tris,', [len(p['rocks']) for p in vs], 'blocking rocks')
    print('wrote', out, round(os.path.getsize(out) / 1024), 'KB')
