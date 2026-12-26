"""The wood workshop and the tool shop, built in Blender from one shared kit (same stone, timber, roof, metal).

Real construction order: stone plinth, sill beam, posts, boards or plaster between, top plate, rafters, roof on the
measured wall top. Every part gets UVs in metres, so one texture set (tools/shop_textures.py) fits everything.

Run: python3 tools/shops.py [--export] [--blend] [--shots clay|paint] [--only workshop,toolshop] [--size 700]
Export: site/assets/shops/<name>.glb (materials by name, moving parts and hook points as nodes).
"""
import argparse
import math
import os
import random
import sys
from math import cos, pi, radians, sin

import bpy
import bmesh
from mathutils import Matrix, Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEX = os.path.join(ROOT, 'assets', 'textures', 'shops')

# name: (texture, tint). Tints are linear multipliers on the painted texture.
MATS = {
    'boards': ('wood', (1.0, 1.0, 1.0)), 'timber': ('wood', (.62, .53, .49)), 'door': ('wood', (.80, .60, .47)),
    'stone': ('stone', (1, 1, 1)), 'block': ('block', (1, 1, 1)), 'brick': ('brick', (1, 1, 1)), 'plaster': ('plaster', (1, 1, 1)),
    'roof': ('roof', (1, 1, 1)), 'clay': ('block', (1.12, .47, .30)), 'paint': ('paint', (1, 1, 1)),
    'copper': ('copper', (1, 1, 1)), 'softcopper': ('softcopper', (1, 1, 1)), 'iron': ('iron', (1, 1, 1)), 'brass': ('metal', (.80, .50, .17)), 'steel': ('metal', (.52, .53, .55)),
    'endgrain': (None, (.52, .31, .14)), 'glow': (None, (1.0, .62, .22)), 'dark': (None, (.030, .018, .013)), 'rope': (None, (.42, .30, .15)), 'leather': (None, (.30, .085, .040)),
    'sign': ('sign', (1, 1, 1)), 'tavernsign': ('tavernsign', (1, 1, 1)), 'greensign': ('greensign', (1, 1, 1)), 'robotsign': ('robotsign', (1, 1, 1)), 'fishsign': ('fishsign', (1, 1, 1)), 'farmsign': ('farmsign', (1, 1, 1)), 'tailorsign': ('tailorsign', (1, 1, 1)), 'glass': (None, (.62, .86, .84)), 'lit': ('plaster', (1.0, .84, .60)), 'gold': ('metal', (1.0, .50, .045)),
    'leaf': (None, (.13, .27, .045)), 'sprout': (None, (.36, .50, .075)), 'petal': (None, (.56, .24, .74)),
    'apple': (None, (.62, .075, .035)),
    'straw': ('straw', (1, 1, 1)), 'comb': ('metal', (.62, .045, .030)),                                    # the farm (tools/farm.py)
    'cowsign': ('cowsign', (1, 1, 1)), 'pigsign': ('pigsign', (1, 1, 1)), 'goatsign': ('goatsign', (1, 1, 1)),               # the animal farms (tools/farms.py)
    'rosy': ('plaster', (1.0, .50, .44)), 'fleece': (None, (.80, .75, .64)), 'pink': (None, (.80, .36, .29)), 'tan': (None, (.38, .17, .075)), 'mud': (None, (.115, .058, .028)), 'turf': (None, (.15, .28, .05)), 'horn': (None, (.60, .42, .17)),
    'wool_teal': (None, (.050, .29, .29)), 'wool_red': (None, (.56, .070, .045)), 'wool_cream': (None, (.80, .68, .48)), 'wool_gold': (None, (.78, .42, .06)),
    'linen': ('cloth', (1.0, .90, .72)), 'plum': ('cloth', (.34, .095, .27)), 'tape': ('cloth', (.95, .56, .10)), 'enamel': ('plaster', (.085, .30, .30)),      # the tailor (tools/tailor.py)
    'paving': ('block', (.60, .68, .71)), 'kerb': ('block', (.86, .96, 1.0)), 'joint': (None, (.060, .056, .050)),       # stone paths (tools/paving.py)
    'cliff': ('block', (1.06, .93, .77)), 'grit': ('block', (.78, .62, .44)), 'mole': ('metal', (.17, .125, .15)), 'turf': (None, (.135, .25, .045)), 'quarrysign': ('quarrysign', (1, 1, 1)),       # the quarry (tools/quarry.py)
    'marketsign': ('marketsign', (1, 1, 1)), 'sky': ('cloth', (.42, .74, .86)), 'meadow': ('plaster', (.34, .55, .15)),       # the farmers market (tools/market.py)
    'castlesign': ('castlesign', (1, 1, 1)), 'nightcap': ('cloth', (.13, .20, .52)),       # the castle (tools/castle.py)
    'toad': ('metal', (.17, .36, .085)), 'ember': (None, (.95, .13, .015)), 'blaze': (None, (1.0, .33, .025)), 'flare': (None, (1.0, .70, .12)), 'puff': (None, (.90, .85, .78)), 'toast': (None, (.80, .50, .20)), 'char': (None, (.045, .028, .022)),       # the bonfire (tools/bonfire.py): fire and marshmallows
    # the garden (tools/garden.py); 'tomato' and 'grape' glow in the evening
    'clover': ('plaster', (.30, .66, .13)), 'sprig': ('plaster', (.70, .96, .20)), 'dew': (None, (.035, .30, .40)),       # the forester (tools/forester.py): green enamel, water
    'soil': (None, (.090, .048, .024)), 'frond': (None, (.115, .30, .17)), 'carrot': (None, (.82, .20, .015)), 'beet': (None, (.33, .018, .10)), 'corn': (None, (.86, .50, .035)),
    'pumpkin': (None, (.80, .22, .015)), 'berry': (None, (.70, .020, .025)), 'tomato': (None, (.80, .060, .015)), 'grape': (None, (.30, .085, .56)),
    'bun': (None, (.74, .36, .095)), 'patty': (None, (.115, .042, .020)), 'cheese': (None, (.95, .52, .045)), 'sesame': (None, (.92, .80, .55)),
}
PLANTS = ('leaf', 'sprout', 'petal', 'frond')                          # uv.y is how far a point sways: 0 at the root, 1 at the tip
SIZE = {'wood': 2, 'paint': 2, 'stone': 2, 'roof': 2, 'plaster': 2}              # metres per texture, 1 for the rest


def metres(mat): return SIZE.get(MATS[mat][0], 1.0)


# how the macro map is used, the same numbers as in site/shops.js: shade colour in deep corners, dirt colour and strength
# DUST settles on everything that faces up
SHADE, DIRT, DIRT_AMOUNT = (.30, .23, .24), (.105, .075, .045), .68
DUST, DUST_AMOUNT = (.43, .35, .24), .30


def T(x=0, y=0, z=0, rx=0, ry=0, rz=0):
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(ry, 4, 'Y') @ Matrix.Rotation(rx, 4, 'X')


class Kit:
    """Collects parts. Each part is a closed mesh with its own UVs."""

    def __init__(self, seed, lean=0.0, ground=.45):
        self.rnd = random.Random(seed)
        self.lean, self.ground = math.tan(radians(lean)), ground
        self.light = False                # fewer triangles: timbers keep their worn edges but get flat ends and no bow
        self.plumb = None                 # set to a height: things hanging from there stay vertical
        self.node = 'shell'
        self.pivots, self.hooks = {'shell': Vector()}, {}
        self.parts = []                   # (node, material, [verts], [(face, uvs)])

    def sheared(self, p):
        z = self.plumb if self.plumb is not None else p.z
        return Vector((p.x + self.lean * max(0, z - self.ground), p.y, p.z))

    def add(self, mat, verts, faces, uvs, M=None):
        i = len(self.parts)                # a few mm of play per part, so no two faces ever share a plane (flicker)
        M = Matrix.Translation([((i * g) % 1 - .5) * .010 for g in (.6180, .4142, .7321)]) @ (M or Matrix())
        self.parts.append((self.node, mat, [self.sheared(M @ Vector(v)) for v in verts], list(zip(faces, uvs))))

    def moving(self, name, pivot):
        self.node = name
        self.pivots[name] = self.sheared(Vector(pivot))

    def hook(self, name, p):
        self.hooks[name] = self.sheared(Vector(p))

    # ---- uv: u along the grain, v across, one board of the wood texture per timber
    def grain(self, mat, along, across, width, slot):
        if MATS[mat][0] in ('wood', 'paint') and mat != 'boards':
            return (along / 2 + slot * .37, (int(slot * 8) + .5) / 8 + across / max(width, .02) * .085)
        k = metres(mat)
        return (along / k + slot, across / k + slot * 3)

    def box(self, dim, M, mat='timber', ch=.03, wob=.004):
        """A squared timber or dressed stone. Every edge is worn round, nothing is ruler straight: long timbers bow a little."""
        ax = max(range(3), key=lambda i: dim[i])
        b, c = [(1, 2), (2, 0), (0, 1)][ax]
        L, w, d = dim[ax] / 2, dim[b] / 2, dim[c] / 2
        ch = min(ch, w * .45, d * .45)
        if min(w, d) < (.029 if self.light else .026): return self.plain(dim, M, mat)
        r = self.rnd
        thin = min(w, d) < .046 or (self.light and mat != 'block')
        ring = [(-w + ch, -d), (w - ch, -d), (w, -d + ch), (w, d - ch), (w - ch, d), (-w + ch, d), (-w, d - ch), (-w, -d + ch)]
        ends = [(-L, 0), (L, 0)] if thin else [(-L, ch), (-L + ch, 0), (L - ch, 0), (L, ch)]
        bow = (0, 0)
        if not thin and L > .55 and mat != 'plaster':
            ends.insert(2, (r.uniform(-.2, .2) * L, 0)); bow = (r.uniform(-.011, .011) * min(L, 1.6), r.uniform(-.008, .008) * min(L, 1.6))
        verts, along = [], []
        for n, (s, inset) in enumerate(ends):
            m = 1 if len(ends) == 5 and n == 2 else 0
            for p, q in ring:
                v = [0, 0, 0]
                v[ax] = s + r.uniform(-wob, wob)
                v[b] = p * (1 - inset / w) + bow[0] * m + r.uniform(-wob, wob); v[c] = q * (1 - inset / d) + bow[1] * m + r.uniform(-wob, wob)
                verts.append(v); along.append(s)
        slot = r.random()
        faces, uvs = [], []
        for e in range(len(ends) - 1):
            for i in range(8):
                j = (i + 1) % 8
                f = (e * 8 + i, e * 8 + j, e * 8 + 8 + j, e * 8 + 8 + i)
                k, W = (1, d * 2) if i in (2, 6) else (0, w * 2)
                faces.append(f); uvs.append([self.grain(mat, along[t], ring[t % 8][k], W, slot) for t in f])
        n = len(verts)
        for idx in (range(8), range(n - 8, n)):
            faces.append(tuple(idx))
            uvs.append([self.grain(mat, ring[t % 8][0] * .3, ring[t % 8][1], d * 2, slot) for t in idx])
        self.add(mat, verts, faces, uvs, M)

    def plain(self, dim, M, mat):
        x, y, z = (d / 2 for d in dim)
        v = [(a * x, b * y, c * z) for c in (-1, 1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        faces = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        ax = max(range(3), key=lambda i: dim[i]); slot = self.rnd.random(); uvs = []
        for f in faces:
            o = [i for i in range(3) if i != ax and max(v[t][i] for t in f) != min(v[t][i] for t in f)]
            uvs.append([self.grain(mat, v[t][ax], v[t][o[0]], dim[o[0]], slot) if o else (.3, .3) for t in f])
        self.add(mat, v, faces, uvs, M)

    def beam(self, p, q, w, d, mat='timber', ch=.03, out=(0, -1, 0)):
        """A timber from p to q; w across, d towards `out`."""
        p, q = Vector(p), Vector(q)
        x = (q - p).normalized(); y = Vector(out); y = (y - x * y.dot(x)).normalized(); z = x.cross(y)
        M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = (p + q) / 2
        L = (q - p).length
        if L < max(w, d): return
        self.box((L, d, w), M, mat, ch)

    def prism(self, poly, depth, M, mat, uv='flat'):
        """A flat outline (x, z) pushed back by depth along +y. uv 'up': wood grain runs up."""
        n = len(poly)
        verts = [(x, 0, z) for x, z in poly] + [(x, depth, z) for x, z in poly]
        k = metres(mat)
        f = (lambda x, z: (z / k, x / k)) if uv == 'up' else (lambda x, z: (x / k, z / k))
        faces = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]
        uvs = [[f(*poly[i]) for i in range(n)], [f(*poly[i]) for i in range(n - 1, -1, -1)]]
        run = 0
        for i in range(n):
            j = (i + 1) % n
            e = math.dist(poly[i], poly[j])
            faces.append((i, j, j + n, i + n))
            uvs.append([(run / k, 0), ((run + e) / k, 0), ((run + e) / k, depth / k), (run / k, depth / k)])
            run += e
        self.add(mat, verts, faces, uvs, M)

    def lathe(self, prof, M, mat, n=12, caps=True):
        """Turned part: profile [(radius, z)] spun round local z."""
        verts = [(r * cos(2 * pi * i / n), r * sin(2 * pi * i / n), z) for r, z in prof for i in range(n)]
        faces, uvs, run = [], [], 0
        slot = self.rnd.random()
        k = metres(mat)
        big = max(r for r, _ in prof)
        reps = max(1, round(2 * pi * big / k * 8)) / 8
        for a in range(len(prof) - 1):
            e = math.dist(prof[a], prof[a + 1])
            for i in range(n):
                j = (i + 1) % n
                faces.append((a * n + i, a * n + j, a * n + n + j, a * n + n + i))
                q = [(i / n * reps, run / k), ((i + 1) / n * reps, run / k), ((i + 1) / n * reps, (run + e) / k), (i / n * reps, (run + e) / k)]
                if MATS[mat][0] == 'wood': q = [(v + slot, (int(slot * 8) + .5 + (.7 * abs((u * n / reps) % 2 - 1) - .35)) / 8) for u, v in q]
                uvs.append([(u, v + slot) for u, v in q] if metres(mat) == 1 else q)
            run += e
        if caps:
            for a in (0, len(prof) - 1):
                if prof[a][0] > .001:
                    r = [a * n + i for i in range(n)]
                    faces.append(tuple(r)); uvs.append([(verts[i][0] / k + .5, verts[i][1] / k + .3) for i in r])
        self.add(mat, verts, faces, uvs, M)

    def cyl(self, r, h, M, mat, n=10, r2=None):
        self.lathe([(r, 0), (r if r2 is None else r2, h)], M, mat, n)

    def pipe(self, pts, r, mat='copper', n=8):
        """A pipe through points, with a flange on every joint."""
        pts = [Vector(p) for p in pts]
        for a, b in zip(pts, pts[1:]):
            q = (b - a).to_track_quat('Z', 'Y').to_matrix().to_4x4(); q.translation = a
            self.cyl(r, (b - a).length, q, mat, n)
        for i, p in enumerate(pts[1:-1], 1):
            self.lathe([(r * .3, -r * 1.45), (r * 1.1, -r * 1.1), (r * 1.45, 0), (r * 1.1, r * 1.1), (r * .3, r * 1.45)], Matrix.Translation(p), 'brass', n)

    def gear(self, r, teeth, th, M, mat='copper', hole=.55):
        """One cast wheel: rim with teeth, spokes, hub."""
        poly, inner = [], []
        for i in range(teeth):
            a = 2 * pi * i / teeth; s = 2 * pi / teeth
            for t, q in ((-.30, r * .87), (-.17, r), (.17, r), (.30, r * .87)):
                poly.append((q * sin(a + t * s), q * cos(a + t * s)))
        n = len(poly)
        inner = [(r * hole * sin(math.atan2(x, z)), r * hole * cos(math.atan2(x, z))) for x, z in poly]
        verts = [(x, y, z) for y in (0, th) for ring in (poly, inner) for x, z in ring]
        faces, uvs = [], []
        for i in range(n):
            j = (i + 1) % n
            for f in ((i, j, n + j, n + i), (2 * n + i, 3 * n + i, 3 * n + j, 2 * n + j), (i, 2 * n + i, 2 * n + j, j), (n + i, n + j, 3 * n + j, 3 * n + i)):
                faces.append(f); uvs.append([(verts[k][0] + verts[k][1] + .5, verts[k][2] * .3 + .32) for k in f])
        self.add(mat, verts, faces, uvs, M)
        for k in range(3):
            self.box((r * hole * 2.05, th * .6, r * .16), M @ T(0, th / 2, 0) @ Matrix.Rotation(k * pi / 3, 4, 'Y'), mat, .01)
        self.lathe([(r * .2, -.02), (r * .2, th + .02)], M @ T(rx=-pi / 2), 'brass', 10)

    def wheel(self, r, th, M):
        """Flywheel: a heavy plain rim on four spokes, turning round local y."""
        X = M @ T(rx=-pi / 2)
        self.lathe([(r * .80, 0), (r, 0), (r, th), (r * .80, th), (r * .80, 0)], X, 'copper', 16, False)
        for a in (0, pi / 2): self.box((r * 1.65, th * .5, r * .13), M @ T(0, th / 2, 0) @ T(ry=a), 'brass', 0)
        self.lathe([(r * .18, -.03), (r * .18, th + .03)], X, 'brass', 8)

    # ---- plants: single leaves, each uv.y grows from root to tip so the wind can bend them
    def tuft(self, x, y, z=0, size=.42, n=7, kind='grass'):
        """A clump of grass blades, or of broad leaves, sometimes with a few flowers."""
        r = self.rnd
        sets = {}
        turn = r.uniform(0, 6)
        n += 0 if kind == 'broad' else 3
        for i in range(n):
            a = turn + 2 * pi * i / n + r.uniform(-.35, .35); L = size * r.uniform(.65, 1.15)
            d = Vector((cos(a), sin(a), 0)); side = Vector((-d.y, d.x, 0)); foot = Vector((x, y, z - .05)) + d * .04
            wide = kind == 'broad'
            lean = r.uniform(.55, .95) if wide else r.uniform(.18, .55)
            w = L * (.23 if wide else .088) + (0 if wide else .008)
            mid, tip = foot + d * L * lean * .42 + Vector((0, 0, L * .66)), foot + d * L * lean + Vector((0, 0, L * (.80 if wide else .98)))
            v, f, u = sets.setdefault('sprout' if r.random() < (.35 if wide else .55) else 'leaf', ([], [], []))
            b = len(v)
            if wide:                                          # stem, then two folded halves
                low = foot + (mid - foot) * .45; up = Vector((0, 0, w * .30))
                v += [foot, low, mid - side * w + up, mid, mid + side * w + up, tip]
                f += [(b, b + 2, b + 1), (b, b + 1, b + 4), (b + 1, b + 2, b + 3), (b + 1, b + 3, b + 4), (b + 2, b + 5, b + 3), (b + 3, b + 5, b + 4)]
                h = (0, .2, .6, .6, .6, 1)
                u += [[(.5, h[t - b]) for t in q] for q in f[-6:]]
            else:
                v += [foot - side * w * .8, foot + side * w * .8, mid + side * w * .75, mid - side * w * .75, tip]
                f += [(b, b + 1, b + 2, b + 3), (b + 3, b + 2, b + 4)]
                h = (0, 0, .45, .45, 1)
                u += [[(.5, h[t - b]) for t in q] for q in f[-2:]]
        for mat, (v, f, u) in sets.items(): self.add(mat, v, f, u)

    def flower(self, x, y, z, h, r=.075):
        """A stem and five petals round a golden middle."""
        q = self.rnd; top = Vector((x + q.uniform(-.06, .06), y + q.uniform(-.06, .06), z + h)); w = .010
        self.add('leaf', [Vector((x - w, y, z - .05)), Vector((x + w, y, z - .05)), top + Vector((w, 0, .025)), top + Vector((-w, 0, .025))], [(0, 1, 2, 3)], [[(.5, 0), (.5, 0), (.5, .8), (.5, .8)]])
        tilt = T(rx=q.uniform(.3, .8), rz=q.uniform(-.8, .8)); v, f = [Vector((0, 0, 0))], []
        for i in range(5):
            a = 2 * pi * i / 5
            v += [Vector((r * .8 * cos(a - .42), r * .8 * sin(a - .42), .02)), Vector((r * 1.15 * cos(a), r * 1.15 * sin(a), .012)), Vector((r * .8 * cos(a + .42), r * .8 * sin(a + .42), .02))]
            f += [(0, 1 + i * 3, 2 + i * 3, 3 + i * 3)]
        self.add('petal', v, f, [[(.5, .8)] * 4] * 5, Matrix.Translation(top) @ tilt)
        self.lathe([(r * .36, 0), (r * .22, .025), (.0005, .032)], Matrix.Translation(top) @ tilt, 'gold', 5, False)

    def ivy(self, pts, out, step=.10, size=.15, spread=.13):
        """A stem climbing over a wall through pts; leaves on both sides, hanging a little, away from the wall."""
        r = self.rnd; out = Vector(out).normalized(); pts = [Vector(p) for p in pts]
        sets = {'leaf': ([], [], []), 'sprout': ([], [], [])}
        total = sum((b - a).length for a, b in zip(pts, pts[1:])); run = 0
        for a, b in zip(pts, pts[1:]):
            d = b - a; q = d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); q.translation = a
            self.cyl(.016, d.length + .01, q, 'timber', 4, .012)
            n = max(1, round(d.length / step)); across = d.normalized().cross(out)
            for i in range(n):
                for sgn in (-1, 1):
                    k = 1 - .45 * (run + d.length * i / n) / total                 # smaller and sparser to the tip
                    if r.random() > .62 + .3 * k: continue
                    c = a + d * ((i + r.random()) / n) + across * sgn * r.uniform(.02, spread) * k + out * r.uniform(.012, .075)
                    s = size * r.uniform(.7, 1.2) * (.55 + .45 * k)
                    down = (Vector((0, 0, -1)) + across * sgn * r.uniform(.1, .8) + out * r.uniform(.15, .55)).normalized()
                    w = down.cross(out).normalized() * s * .46; lift = out * s * .10
                    v, f, u = sets['sprout' if r.random() < .30 + .35 * (1 - k) else 'leaf']; o = len(v)
                    v += [c, c + down * s * .32 + w + lift * .2, c + down * s * .45 + lift, c + down * s * .32 - w + lift * .2, c + down * s]
                    f += [(o, o + 2, o + 1), (o, o + 3, o + 2), (o + 1, o + 2, o + 4), (o + 2, o + 3, o + 4)]
                    h = (0, .3, .3, .3, .6); u += [[(.5, h[t - o]) for t in g] for g in f[-4:]]
            run += d.length
        stem = len(self.parts) - 1
        for mat, (v, f, u) in sets.items():
            if f: self.add(mat, v, f, u)

    def signboard(self, M, w, h, row, mat='sign', rows=2):
        """A company's name on a framed board (tools/shop_signs.py), facing -y."""
        self.box((w + .06, .07, h + .06), M @ T(0, .05, 0), 'timber', .02)
        x, z = w / 2, h / 2
        self.add(mat, [(-x, -.010, -z), (x, -.010, -z), (x, -.010, z), (-x, -.010, z), (0, .04, 0)], [(0, 1, 2, 3)], [[(0, 1 - (row + 1) / rows), (1, 1 - (row + 1) / rows), (1, 1 - row / rows), (0, 1 - row / rows)]], M)
        for s in (-1, 1):
            self.box((w + .20, .13, .09), M @ T(0, .02, s * (z + .025)), 'timber', .025)
            self.box((.09, .12, h), M @ T(s * (x + .025), .022, 0), 'timber', .025)

    # ---- masonry
    def plinth(self, x0, y0, x1, y1, h, out=.12):
        """Mortared field stone, corners and top edge worn round."""
        def ring(o, c, z):
            a, b, e, d = x0 - o, y0 - o, x1 + o, y1 + o
            return [(a + c, b, z), (e - c, b, z), (e, b + c, z), (e, d - c, z), (e - c, d, z), (a + c, d, z), (a, d - c, z), (a, b + c, z)]
        s = min(.07, h * .3)
        verts = ring(out + .03, .10, -.35) + ring(out, .10, h - s) + ring(out - s * .3, .09, h - s * .3) + ring(out - s, .07, h)
        faces, uvs = [tuple(range(24, 32))], [[(verts[i][0] / 2, verts[i][1] / 2) for i in range(24, 32)]]
        up = [(-.35) / 2, (h - s) / 2, (h - s * .3) / 2 + .01, h / 2 + .03]
        for e in range(3):
            run = 0
            for i in range(8):
                j = (i + 1) % 8
                n = math.dist(verts[i][:2], verts[j][:2]) / 2
                faces.append((e * 8 + i, e * 8 + j, e * 8 + 8 + j, e * 8 + 8 + i))
                uvs.append([(run, up[e]), (run + n, up[e]), (run + n, up[e + 1]), (run, up[e + 1])]); run += n
        self.add('stone', verts, faces, uvs)

    def block(self, dim, M):
        """One dressed stone, a little uneven."""
        r = self.rnd
        self.box([d * r.uniform(.94, 1.03) for d in dim], M @ T(rz=r.uniform(-.04, .04), ry=r.uniform(-.03, .03)), 'block', .05, .012)

    def quoins(self, x, y, sx, sy, z0, z1):
        n = max(1, round((z1 - z0) / .42)); h = (z1 - z0) / n
        for i in range(n):
            a, b = (.56, .38) if i % 2 else (.38, .56)
            self.block((a, b, h - .015), T(x - sx * (a / 2 - .07), y - sy * (b / 2 - .07), z0 + h * (i + .5)))

    def chimney(self, x, y, z0, z1, w=.66, pot=True):
        """Old brick, two corbelled courses at the top, one clay pot."""
        def stack(a, b, wa, wb):
            c = .03
            R = lambda z, t: [(x + p * t, y + q * t * .92, z) for p, q in ((-.5 + c, -.5), (.5 - c, -.5), (.5, -.5 + c), (.5, .5 - c), (.5 - c, .5), (-.5 + c, .5), (-.5, .5 - c), (-.5, -.5 + c))]
            v = R(a, wa) + R(b, wb); fs, us, run = [tuple(range(8)), tuple(range(8, 16))], [], 0
            us = [[(v[i][0], v[i][1]) for i in f] for f in fs]
            for i in range(8):
                j = (i + 1) % 8; n = math.dist(v[i], v[j])
                fs.append((i, j, j + 8, i + 8)); us.append([(run, a), (run + n, a), (run + n, b), (run, b)]); run += n
            self.add('brick', v, fs, us)
        stack(z0, z1 - .28, w * 1.05, w * .94); stack(z1 - .30, z1 - .19, w * 1.08, w * 1.08); stack(z1 - .20, z1 - .06, w * 1.22, w * 1.22)
        if not pot: return
        self.lathe([(.20, 0), (.17, .06), (.145, .34), (.18, .37), (.18, .43), (.12, .43), (.12, .30)], T(x, y, z1 - .08), 'clay', 10, False)
        self.lathe([(.13, 0), (.0005, .001)], T(x, y, z1 + .23), 'dark', 8, False)
        self.hook('smoke', (x, y, z1 + .45))

    # ---- openings, placed on a wall frame W (x along the wall, -y out of the wall, z up)
    def window(self, W, x, z, w, h, nx=2, nz=2, shutters=False):
        M = W @ T(x, 0, z)
        self.plain((w, .04, h), M @ T(0, -.02, h / 2), 'glow')
        for s in (-1, 1): self.box((.11, .16, h + .10), M @ T(s * (w / 2 + .03), -.05, h / 2))
        self.box((w + .34, .20, .13), M @ T(0, -.07, h + .05))
        self.box((w + .40, .26, .11), M @ T(0, -.10, -.05))
        for i in range(1, nx): self.box((.055, .055, h), M @ T(-w / 2 + w * i / nx, -.05, h / 2), ch=.012)
        for i in range(1, nz): self.box((w, .054, .055), M @ T(0, -.048, h * i / nz), ch=.012)
        if shutters:
            for s in (-1, 1):
                X = M @ T(s * (w / 2 + .09 + w * .27), -.055, h / 2)
                self.box((w * .50, .05, h + .02), X, 'paint', .015)
                for k in (-1, 1): self.box((w * .46, .03, .07), X @ T(0, -.031, k * h * .3), 'paint', .01)

    def porthole(self, W, x, z, r):
        M = W @ T(x, 0, z) @ T(rx=pi / 2)
        self.cyl(r, .05, M @ T(0, 0, -.02), 'glow', 14)
        self.lathe([(r * .92, .02), (r * 1.28, .02), (r * 1.28, .09), (r * 1.10, .13), (r * .92, .09), (r * .92, .02)], M, 'copper', 14, False)
        self.box((r * 1.9, .05, .05), W @ T(x, -.04, z), ch=.01); self.box((.05, .046, r * 1.9), W @ T(x, -.04, z), ch=.01)

    def door(self, W, x, z, w=.98, h=2.0, arch=True):
        M = W @ T(x, 0, z)
        r, s = w / 2, h - w * .36
        poly = [(-r, 0), (r, 0), (r, s)] + [(r * cos(a * pi / 8), s + w * .36 * sin(a * pi / 8)) for a in range(1, 8)] + [(-r, s)]
        self.prism(poly, .12, M @ T(0, -.07), 'door', 'up')
        for zz in (.42, 1.38):
            self.box((w * .78, .03, .09), M @ T(-w * .06, -.077, zz), 'iron', .01)
        self.lathe([(.05, 0), (.05, .03), (.03, .05), (.045, .09), (.0005, .11)], M @ T(w * .33, -.07, .98, rx=pi / 2), 'brass', 8, False)
        n = 5
        for sgn in (-1, 1):
            for i in range(3): self.block((.32 if i % 2 else .24, .30, s / 3 - .015), M @ T(sgn * (r + (.14 if i % 2 else .10)), -.04, s / 3 * (i + .5)))
        for i in range(n):
            a = pi * (i + .5) / n
            self.block((.33, .32, .25 if i != n // 2 else .34), M @ T((r + .10) * cos(a), -.05, s + (w * .36 + .10) * sin(a)) @ T(ry=pi / 2 - a))
        for i in range(2):
            self.box((w + .70 - i * .34, .80 - i * .38, .20), M @ T(0, -.36 + i * .18, -z + .07 + i * .19), 'block', .05, .012)

    def lamp(self, W, x, z):
        M = W @ T(x, -.012, z)
        self.box((.05, .05, .34), M @ T(0, 0, .10), 'iron', .01)
        self.box((.045, .36, .045), M @ T(0, -.17, .22), 'iron', .01)
        p = M @ T(0, -.32, 0)
        self.box((.03, .03, .10), p @ T(0, 0, .16), 'iron', .005)
        self.lathe([(.15, .0), (.05, .10), (.0005, .12)], p, 'brass', 6, False)
        self.lathe([(.085, -.24), (.11, .06)], p, 'glow', 6)
        self.lathe([(.11, -.26), (.11, -.21)], p, 'brass', 6)

    # ---- props
    def log(self, p, q, r):
        p, q = Vector(p), Vector(q)
        M = (q - p).to_track_quat('Z', 'Y').to_matrix().to_4x4(); M.translation = p
        L = (q - p).length
        n = 7
        self.lathe([(r, 0), (r * .96, L)], M, 'timber', n)
        for z, f in ((-.004, 1), (L + .004, .96)):
            self.add('endgrain', [(r * f * .82 * cos(2 * pi * i / n), r * f * .82 * sin(2 * pi * i / n), z) for i in range(n)] + [(0, 0, L / 2)],
                     [tuple(range(n))], [[(0, 0)] * n], M)

    def barrel(self, x, y, z=0, r=.30, h=.75):
        M = T(x, y, z)
        self.lathe([(r * .82, 0), (r, h * .3), (r, h * .7), (r * .82, h)], M, 'boards', 12)
        for k in (.16, .84): self.lathe([(r * .88, h * k - .035), (r * .97, h * k - .035), (r * .97, h * k + .035), (r * .88, h * k + .035)], M, 'iron', 12, False)


# ------------------------------------------------------------------ roof: one swooping shell that sits on the measured wall top
class Swoop:
    """Two slopes, steep at the ridge and flat at the eave. d = distance from the ridge."""

    def __init__(self, half, over, top, rise, th=.13):
        self.S, self.R, self.th = half + over, rise, th
        self.z0 = 0
        self.z0 = top - self.z(half)

    def z(self, d):
        t = min(1, abs(d) / self.S)
        return self.z0 + self.R * (.72 * (1 - t) ** 1.9 + .28 * (1 - t))

    def at(self, z):
        """Half width of the roof space at height z: how long a tie beam may be."""
        a, b = 0, self.S
        for _ in range(30):
            m = (a + b) / 2
            a, b = (m, b) if self.z(m) > z else (a, m)
        return a

    def slope(self, d, e=.01):
        return (self.z(d + e) - self.z(max(0, d - e))) / (d + e - max(0, d - e))

    def above(self, d, h):
        s = self.slope(d); k = math.hypot(1, s)
        return d - s / k * h if d > .001 else 0, self.z(d) + (h / k if d > .001 else h * 1.35)


def swoop_roof(k, R, a, b, M, sides=(1, -1), sag=.075, caps=True, mat='roof'):
    """Roof from a to b along local x; slopes fall along +y and -y."""
    nd, nx = 7, 8
    ds = [R.S * (i / nd) ** 1.12 for i in range(nd + 1)]
    dip = lambda i, d: -sag * sin(pi * i / nx) * (1 - .35 * d / R.S)
    for s in sides:
        verts, faces, uvs = [], [], []
        arc = [0]
        for p, q in zip(ds, ds[1:]): arc.append(arc[-1] + math.dist((p, R.z(p)), (q, R.z(q))))
        inner = lambda i: 0 < i < nx
        for i in range(nx + 1):
            x = a + (b - a) * i / nx
            q = [k.rnd.uniform(-.014, .014) if inner(i) and j else 0 for j in range(nd + 1)]             # old roofs ripple
            q[-1] *= 2; out = k.rnd.uniform(-.035, .035) if inner(i) else 0
            for j, d in enumerate(ds):
                verts.append((x, s * (d + out * (j == nd)), R.z(d) + dip(i, d) + q[j]))
            for j, d in enumerate(ds):
                y, z = R.above(d, R.th); verts.append((x, s * (y + out * (j == nd)), z + dip(i, d) + q[j]))
        w, m = nd + 1, 2 * (nd + 1)
        for i in range(nx):
            u0, u1 = (a + (b - a) * i / nx) / 2, (a + (b - a) * (i + 1) / nx) / 2
            for j in range(nd):
                v0, v1 = (arc[-1] - arc[j]) / 2, (arc[-1] - arc[j + 1]) / 2
                p = i * m + w + j
                faces.append((p, p + 1, p + m + 1, p + m)); uvs.append([(u0 * s, v0), (u0 * s, v1), (u1 * s, v1), (u1 * s, v0)])
                q = i * m + j
                faces.append((q, q + m, q + m + 1, q + 1)); uvs.append([(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
            e = i * m + nd
            faces.append((e, e + m, e + m + w, e + w)); uvs.append([(u0, .005), (u1, .005), (u1, .05), (u0, .05)])
            faces.append((i * m, i * m + w, i * m + w + m, i * m + m)); uvs.append([(u0, .3), (u0, .35), (u1, .35), (u1, .3)])
        for i in (0, nx):
            for j in range(nd):
                q = i * m + j
                faces.append((q, q + 1, q + 1 + w, q + w)); uvs.append([(.3, 0), (.36, 0), (.36, .05), (.3, .05)])
        k.add(mat, verts, faces, uvs, M)
        for x, o in ((a, -1), (b, 1)):                                 # curved bargeboards, one plank each
            vs, fs, us = [], [], []
            c, bend = .035, [k.rnd.uniform(-.012, .012) for _ in ds]
            for j, d in enumerate(ds):
                y1, z1 = R.above(d, R.th + .06); y0, z0 = R.above(d, -.19)
                if j == nd: y1 += .06; y0 += .06
                y0, L = max(0, y0), max(.1, math.hypot(y1 - y0, z1 - z0)); ey, ez = (y1 - y0) / L * c, (z1 - z0) / L * c
                for dx, t in ((-.03, 0), (-.03, 1), (.10 - c, 1), (.10, 2), (.10, 3), (.10 - c, 0)):
                    y, z = {0: (y0, z0), 1: (y1, z1), 2: (y1 - ey, z1 - ez), 3: (y0 + ey, z0 + ez)}[t]
                    vs.append((x + o * dx, s * y, z + bend[j]))
            v = (.41, .47, .472, .465, .41, .405)
            for j in range(nd):
                for t in range(6):
                    f = (j * 6 + t, j * 6 + (t + 1) % 6, j * 6 + 6 + (t + 1) % 6, j * 6 + 6 + t)
                    fs.append(f); us.append([(arc[i // 6] / 2, v[i % 6]) for i in f])
            fs += [tuple(range(6)), tuple(range(nd * 6, nd * 6 + 6))]; us += [[(.02 * i, v[i]) for i in range(6)]] * 2
            k.add('timber', vs, fs, us, M)
    if caps:
        n = max(3, round((b - a) / .42)); L = (b - a) / n
        top = R.z(0) + R.th * 1.35
        for i in range(n):
            f = (i + .5) / n
            sec = [(-.19, -.17), (-.12, .03), (0, .09), (.12, .03), (.19, -.17), (0, -.06)]
            A = L * .508
            vs = [(sx * A, y * g, z * g + (.02 if sx > 0 else 0)) for sx, g in ((-1, 1.0), (1, 1.12)) for y, z in sec]
            fs = [(j, (j + 1) % 6, 6 + (j + 1) % 6, 6 + j) for j in range(6)] + [tuple(range(6)), tuple(range(11, 5, -1))]
            us = [[(i * .37 + vs[t][0], i * .23 + vs[t][1] - vs[t][2]) for t in fc] for fc in fs]
            k.add('clay' if mat == 'roof' else 'timber', vs, fs, us, M @ T(a + (b - a) * f, 0, top - sag * sin(pi * f)))


def gable(k, R, half, z0, M, mat, th=.14, inset=.02):
    """The wall under the roof, cut to the curve."""
    ds = [half * i / 6 for i in range(7)]
    pts = [(-half, z0), (half, z0)] + [(d, R.z(d) - inset) for d in reversed(ds)] + [(-d, R.z(d) - inset) for d in ds[1:]]
    k.prism(pts, th, M, mat, 'up' if mat == 'boards' else 'flat')


def walls(x0, y0, x1, y1):
    """Frames for front, right, back, left: x runs along the wall from its middle, -y points out."""
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    return {'front': (T(cx, y0), x1 - x0), 'right': (T(x1, cy, rz=pi / 2), y1 - y0),
            'back': (T(cx, y1, rz=pi), x1 - x0), 'left': (T(x0, cy, rz=-pi / 2), y1 - y0)}


def boiler(k, x, y, z, L, r, along='y'):
    """Copper boiler lying on two stone saddles, with firebox door, gauge and valve wheel. Returns the steam outlet."""
    B = T(x, y, z, rz=0 if along == 'y' else -pi / 2)
    H = B @ T(rx=pi / 2)
    k.lathe([(.02, -L / 2 - .12), (r * .6, -L / 2 - .09), (r, -L / 2), (r, L / 2), (r * .6, L / 2 + .09), (.02, L / 2 + .12)], H, 'copper', 14, False)
    for t in (-.42, 0, .42):
        k.lathe([(r * .9, L * t - .035), (r + .025, L * t - .035), (r + .025, L * t + .035), (r * .9, L * t + .035)], H, 'brass', 14, False)
    for t in (-.27, .27):
        k.box((r * 1.7, .24, z), B @ T(0, L * t, -z / 2 - r * .45), 'block', .05, .01)
    k.lathe([(.13, 0), (.13, .05), (.10, .07), (.0005, .07)], B @ T(0, -L / 2 - .08, .02, rx=pi / 2), 'iron', 10, False)
    return B @ Vector((0, 0, r))


# ------------------------------------------------------------------ 1. the wood workshop
def workshop():
    """Bring your logs: a long low timber hall, a log tray under an open hatch, and a steam saw in the lean-to."""
    k = Kit(21, lean=1.75)
    x0, x1, y0, y1, base, top = -3.4, 1.6, -1.95, 1.95, .50, 2.98
    k.plinth(x0, y0, x1, y1, base)
    k.plinth(x1 + .16, -1.75, 4.05, 1.55, .15, .06)
    F = walls(x0, y0, x1, y1)
    R = Swoop(1.95, .72, top, 2.55)
    hatch, door = -1.05, 1.42                                           # along the front wall, from its middle
    for side, (W, L) in F.items():
        h = L / 2
        if side in ('left', 'right'): W = W @ T(0, -.006, .006)
        k.plain((L - .2, .10, top - base - .1), W @ T(0, .15, (top + base) / 2), 'dark')
        for a, b in ([(-h, h)] if side != 'front' else [(-h, hatch - 1.0), (hatch + 1.0, h)]):       # boards, standing up
            k.prism([(a, base), (b, base), (b, top), (a, top)], .10, W @ T(0, -.02), 'boards', 'up')
        k.box((L + .18, .26, .22), W @ T(0, .0, base + .10))            # sill beam and top plate
        k.box((L + .18, .24, .22), W @ T(0, .01, top - .14))
        for x in (-h + .02, h - .02): k.box((.27, .27, top - base - .06), W @ T(x, .0, (top + base) / 2 - .03), ch=.04)
        if side in ('left', 'right'):
            gable(k, R, 1.95, top - .02, W, 'plaster')
            k.box((2 * R.at(top + .18), .22, .19), W @ T(0, -.05, top + .09))
            if side == 'right': k.box((.20, .15, R.z(0) - top - .15), W @ T(0, -.045, (R.z(0) + top) / 2 + .05))
    front, back, left = (F[n][0] for n in ('front', 'back', 'left'))
    mid = (x0 + x1) / 2
    # the open hatch: counter, dark room behind, a few cut boards
    for s in (-1, 1): k.box((.20, .22, top - base - .25), front @ T(hatch + s * 1.03, -.03, (top + base) / 2 - .02))
    k.prism([(-.95, base), (.95, base), (.95, 1.08), (-.95, 1.08)], .09, front @ T(hatch, -.015), 'boards', 'up')
    k.box((2.0, .34, .13), front @ T(hatch, -.08, 1.14), 'boards', .035)
    for i in range(2): k.box((1.45 - i * .3, .10, .17), front @ T(hatch + .1, .02, 1.285 + i * .165), 'boards', .025)
    tx = hatch + mid
    for s in (-1, 1):
        k.box((.13, .98, .17), T(tx + s * .80, y0 - .66, .66), ch=.03); k.box((.15, .15, .64), T(tx + s * .80, y0 - 1.02, .30), ch=.03)
    for i in range(3): k.cyl(.085, 1.54, T(tx - .77, y0 - .36 - i * .27, .66, ry=pi / 2), 'steel', 9)
    k.box((1.76, .13, .14), T(tx, y0 - 1.17, .69), ch=.03)
    k.hook('drop', (tx, y0 - .64, .76))
    k.door(front, door, base, 1.0, 1.92)
    k.lamp(front, door - .98, 2.12)
    # the company's name stands on the roof over the hatch, on three posts, as timber yards do
    k.signboard(T(tx + .10, y0 - .52, 3.72, rx=-.06), 3.5, .60, 0)
    for dx in (-1.45, 0, 1.45):
        k.box((.10, .10, 1.10), T(tx + .10 + dx, y0 - .42, 3.36), ch=.02)
        k.beam((tx + .10 + dx, y0 - .40, 3.72), (tx + .10 + dx, y0 + .42, 3.50), .07, .07, out=(1, 0, 0))
    # a small sign hangs on its own post, away from the wall
    sx, sy = x0 - .55, y0 - .95
    k.plumb = 0
    k.box((.17, .17, 2.45), T(sx, sy, 1.12), ch=.035); k.block((.42, .42, .22), T(sx, sy, .06))
    k.box((1.12, .12, .12), T(sx + .42, sy, 2.18), ch=.025); k.beam((sx + .03, sy, 1.78), (sx + .42, sy, 2.14), .09, .09)
    k.moving('board', (sx + .56, sy, 2.12))
    k.box((.78, .08, .60), T(sx + .56, sy, 1.66), 'paint', .03)
    for dx, dz in ((-.14, -.10), (.14, -.10), (0, .14)):
        for o in (0, pi): k.lathe([(.135, 0), (.135, .07), (.11, .085), (.0005, .085)], T(sx + .56 + dx, sy, 1.65 + dz, rz=o) @ T(rx=pi / 2), 'endgrain', 9, False)
    for s in (-1, 1): k.plain((.03, .03, .24), T(sx + .56 + s * .27, sy, 2.05), 'iron')
    k.moving('shell', (0, 0, 0)); k.pivots['shell'] = Vector()
    k.plumb = None
    k.window(back, -1.25, 1.30, .90, .95); k.window(back, 1.25, 1.30, .90, .95)
    k.window(left, 0, 1.30, 1.0, .95)
    k.porthole(left, 0, top + .92, .30)
    # crane under the ridge on the left gable, a log on the hook
    rz = R.z(0) - .24
    k.beam((x0 + .3, 0, rz), (x0 - 1.30, 0, rz), .22, .22, out=(0, 0, 1))
    k.beam((x0 - .02, 0, rz - .66), (x0 - .72, 0, rz - .08), .14, .14, out=(0, 1, 0))
    k.plumb = rz
    hx = x0 - 1.08
    for s in (-1, 1): k.plain((.16, .035, .30), T(hx, s * .06, rz - .22), 'iron')
    k.cyl(.12, .10, T(hx, .05, rz - .26, rx=pi / 2), 'brass', 9)
    k.moving('swing', (hx, 0, rz - .24))
    k.cyl(.024, .88, T(hx, 0, rz - 1.13), 'rope', 5)
    for s in (-1, 1): k.pipe([(hx, 0, rz - 1.11), (hx, s * .42, rz - 1.47)], .022, 'rope', 5)
    for s in (-1, 1): k.lathe([(.15, -.03), (.19, -.03), (.19, .03), (.15, .03)], T(hx, s * .42, rz - 1.63, rx=pi / 2), 'rope', 8, False)
    k.log((hx, -.75, rz - 1.63), (hx, .75, rz - 1.63), .165)
    k.moving('shell', (0, 0, 0)); k.pivots['shell'] = Vector()
    k.plumb = None
    # a low stack of logs against the back half of the left wall
    for y in (.02, 1.70): k.box((.13, .13, .80), T(x0 - .52, y, .32), ch=.03)
    for row, n in enumerate((5, 4)):
        for i in range(n):
            y = .86 + (i - (n - 1) / 2) * .284
            k.log((x0 - .80 + k.rnd.uniform(-.05, .05), y, .14 + row * .238), (x0 - .13, y, .14 + row * .238), .148 + k.rnd.uniform(-.006, .008))
    # lean-to with the steam saw
    lx, ty0, ty1 = 3.72, -1.45, 1.25
    for y in (ty0, ty1):
        k.box((.22, .22, 1.62), T(lx, y, .96), ch=.04); k.block((.42, .42, .24), T(lx, y, .22))
        k.beam((lx, y, 1.34), (lx - .50, y, 1.86), .13, .13)
    k.box((.22, ty1 - ty0 + .60, .20), T(lx, (ty0 + ty1) / 2, 1.84))
    for i in range(3):
        y = ty0 - .05 + (ty1 - ty0 + .1) * i / 2
        k.beam((x1 - .02, y, 2.52), (lx + .30, y, 1.91), .14, .15, out=(0, 0, 1))
    lean_roof(k, x1 + .02, lx + .50, ty0 - .30, ty1 + .34, 2.72, 1.94)
    c = 2.75
    k.box((.92, 1.5, .11), T(c, -.35, .92), 'boards', .03)               # saw table
    for a in (-1, 1):
        for y in (-.95, .25): k.box((.13, .13, .76), T(c + a * .36, y, .50), ch=.03)
    k.moving('saw', (c + .16, -.35, 1.0))
    blade(k, T(c + .16, -.35, 1.0, rz=pi / 2), .46)
    k.moving('shell', (0, 0, 0)); k.pivots['shell'] = Vector()
    k.log((c - .18, -.95, 1.115), (c - .18, .22, 1.115), .15)
    k.cyl(.04, 1.12, T(x1 + .30, -.35, 1.0, ry=pi / 2), 'steel', 8)
    k.box((.16, .22, 1.02), T(x1 + .62, -.35, .52), ch=.03)
    k.moving('flywheel', (x1 + .42, -.35, 1.0))
    k.wheel(.42, .09, T(x1 + .46, -.35, 1.0, rz=pi / 2))
    k.moving('shell', (0, 0, 0)); k.pivots['shell'] = Vector()
    # the boiler stands behind the lean-to; one pipe carries the steam in to the engine
    boiler(k, 2.95, 2.45, .74, 1.15, .36, 'x')
    k.pipe([(3.30, 2.45, 1.02), (3.30, 2.45, 3.0)], .115, 'iron', 9)
    k.lathe([(.13, 0), (.13, .05), (.21, .20), (.21, .27), (.13, .27)], T(3.30, 2.45, 2.97), 'copper', 10)
    k.hook('steam', (3.30, 2.45, 3.3))
    k.pipe([(2.62, 2.45, 1.05), (2.62, 2.45, 1.40), (2.62, .95, 1.40), (2.62, .95, .98)], .055)
    k.cyl(.14, .36, T(2.62, .95, .68), 'brass', 10)
    k.block((.40, .40, .56), T(2.62, .95, .41))
    k.chimney(.55, .85, 3.5, 5.75)
    swoop_roof(k, R, x0 - .50, x1 + .42, Matrix())
    k.hook('serve', (tx, y0 - 1.9, 0)); k.hook('door', (door + mid, y0, 0))
    k.hook('lamp', (door + mid - .98, y0 - .33, 2.03)); k.hook('light', (tx + .5, y0 - 1.5, 2.55))
    vane(k, x1 - .55, 0, R.z(0) + .16)
    # green things: ivy on the corner post and the lean-to, clumps where nobody walks
    k.ivy([(x1 + .08, y0 - .14, .30), (x1 + .08, y0 - .135, 1.0), (x1 + .01, y0 - .135, 1.7), (x1 + .07, y0 - .135, 2.35)], (0, -1, 0), .085)
    k.ivy([(x0 - .16, 1.62, .10), (x0 - .13, 1.55, .95), (x0 - .13, 1.72, 1.8), (x0 - .13, 1.45, 2.6)], (-1, 0, 0), .085)
    k.ivy([(-2.2, y1 + .17, .05), (-2.25, y1 + .14, .9), (-2.6, y1 + .14, 1.7), (-2.45, y1 + .14, 2.4)], (0, 1, 0), .085, spread=.18)
    for x, y, z_, n, kind in ((-3.62, -2.30, .46, 7, 'broad'), (-3.95, -2.55, .34, 7, 'grass'), (-4.12, -3.10, .30, 6, 'grass'), (-2.95, -2.38, .34, 6, 'grass'), (-.92, -2.34, .40, 7, 'grass'), (1.72, -2.32, .50, 8, 'broad'),
                             (2.02, -2.12, .36, 7, 'grass'), (4.28, -1.75, .42, 7, 'grass'), (4.32, .55, .46, 7, 'broad'), (4.30, 1.72, .36, 7, 'grass'), (3.62, 2.98, .38, 6, 'grass'), (1.95, 2.30, .50, 7, 'broad'),
                             (-.6, 2.25, .36, 7, 'grass'), (-1.65, 2.28, .46, 7, 'broad'), (-3.62, 2.22, .42, 8, 'grass'), (-3.74, -.55, .38, 7, 'grass'), (-4.42, 1.05, .30, 6, 'grass')): k.tuft(x, y, 0, z_, n, kind)
    for x, y, h in ((-3.72, -2.48, .40), (-3.50, -2.52, .32), (1.86, -2.42, .40), (2.10, -2.28, .30), (4.40, -1.60, .36), (-1.45, 2.42, .38), (-3.90, 2.30, .36)): k.flower(x, y, 0, h)
    return k


def vane(k, x, y, z, emblem=None):
    """A weathervane on the ridge: a copper arrow with a little saw blade, turning with the wind."""
    k.lathe([(.09, -.10), (.07, .06), (.028, .10), (.022, .62)], T(x, y, z), 'iron', 7)
    k.moving('vane', (x, y, z + .62))
    k.lathe([(.05, 0), (.06, .05), (.0005, .10)], T(x, y, z + .60), 'brass', 7)
    k.plain((.95, .028, .034), T(x, y, z + .66), 'copper')
    k.prism([(.44, .55), (.72, .66), (.44, .77)], .03, T(x, y - .015, z), 'copper')
    k.prism([(-.62, .52), (-.36, .60), (-.36, .72), (-.62, .80), (-.52, .66)], .03, T(x, y - .015, z), 'copper')
    (emblem or (lambda M: blade(k, M, .17)))(T(x, y, z + .90))
    k.plain((.03, .03, .22), T(x, y, z + .76), 'iron')
    k.moving('shell', (0, 0, 0)); k.pivots['shell'] = Vector()


def blade(k, M, r):
    pts = []
    for i in range(16):
        a = 2 * pi * i / 16
        pts += [(r * sin(a), r * cos(a)), (r * .86 * sin(a + .07), r * .86 * cos(a + .07))]
    k.prism(pts, .03, M @ T(0, -.015), 'steel')
    k.cyl(.12, .08, M @ T(0, .04, 0, rx=pi / 2), 'brass', 9)


def lean_roof(k, xa, xb, ya, yb, za, zb):
    """One gentle swoop from the wall down to the posts."""
    n = 5; th = .12
    P = [(xa + (xb - xa) * i / n, za - (za - zb) * (1 - (1 - i / n) ** 1.35)) for i in range(n + 1)]
    arc = [0]
    for p, q in zip(P, P[1:]): arc.append(arc[-1] + math.dist(p, q))
    vs = [(x, y, z + o) for y in (ya, yb) for o in (0, th) for x, z in P]
    m = n + 1; fs, us = [], []
    for i in range(n):
        v0, v1 = (arc[-1] - arc[i]) / 2, (arc[-1] - arc[i + 1]) / 2
        fs.append((m + i, m + i + 1, 3 * m + i + 1, 3 * m + i)); us.append([(ya / 2, v0), (ya / 2, v1), (yb / 2, v1), (yb / 2, v0)])
        fs.append((i, 2 * m + i, 2 * m + i + 1, i + 1)); us.append([(ya / 2, v0), (yb / 2, v0), (yb / 2, v1), (ya / 2, v1)])
        for o in (0, 2 * m): fs.append((o + i, o + i + 1, o + m + i + 1, o + m + i)); us.append([(v0, .01), (v1, .01), (v1, .06), (v0, .06)])
    for e in (0, n): fs.append((e, m + e, 3 * m + e, 2 * m + e)); us.append([(ya / 2, .005), (ya / 2, .05), (yb / 2, .05), (yb / 2, .005)])
    k.add('roof', vs, fs, us)
    for y in (ya, yb):
        for i in range(n):
            k.beam((P[i][0], y, P[i][1] + .03), (P[i + 1][0], y, P[i + 1][1] + .03), .26, .09, ch=0, out=(0, -1, 0))


# ------------------------------------------------------------------ 2. the tool shop
def toolshop():
    """Plaster below, a jettied timber floor above. The joke: a clockwork sign, turned by a steam engine at the side."""
    k = Kit(34, lean=2.0, ground=.45)
    X, y0, y1, base, mid = 2.65, -2.05, 2.05, .46, 3.0
    jy0, jy1, top = y0 - .36, y1 + .02, 4.02
    k.plinth(-X, y0, X, y1, base)
    F = walls(-X, y0, X, y1)
    for side, (W, L) in F.items(): k.box((L, .20, mid - base), W @ T(0, .10, (mid + base) / 2), 'plaster', .06)
    for sx in (-1, 1):
        for y, sy in ((y0, -1), (y1, 1)): k.quoins(sx * X, y, sx, sy, base, mid - .12)
    front, right, back, left = (F[n][0] for n in ('front', 'right', 'back', 'left'))
    for i in range(6):                                                 # joists carry the upper floor, front and back
        x = -X + .2 + (2 * X - .4) * i / 5
        k.box((.19, jy1 - jy0 + .22, .20), T(x, (jy0 + jy1) / 2, mid - .07), ch=.035)
    U = walls(-X - .06, jy0, X + .06, jy1)
    R = Swoop(X + .06, .66, top, 2.75)
    for side, (W, L) in U.items():                                     # upper floor: timber frame
        if side in ('left', 'right'): W = W @ T(0, -.006, .006)
        h = L / 2
        k.prism([(-h, mid + .04), (h, mid + .04), (h, top), (-h, top)], .12, W @ T(0, .02), 'boards', 'up')
        k.box((L + .20, .26, .23), W @ T(0, .02, mid + .11)); k.box((L + .20, .24, .20), W @ T(0, .02, top - .13))
        for x in (-h + .04, h - .04): k.box((.25, .25, top - mid - .06), W @ T(x, .015, (top + mid) / 2 - .03), ch=.04)
        if side in ('front', 'back'):
            gable(k, R, X + .06, top - .02, W @ T(0, .02), 'plaster')
            k.box((2 * R.at(top + .18), .22, .19), W @ T(0, -.02, top + .09))
            if side == 'back': k.window(W, 0, top + .55, .78, .92)
    # front: door left, shop window right with an empty sill to trade over and a little tiled awning
    k.door(front, -1.42, base, 1.06, 2.06)
    display(k, front, 1.02, 1.10, 1.70, 1.22)
    awning(k, front, 1.02, 2.76, 2.30, .84)
    k.lamp(front, -.36, 2.18)
    k.window(left, 0, 1.22, 1.0, 1.0, 2, 2, True)
    k.box((1.24, .26, .24), left @ T(0, -.27, 1.00), 'boards', .03)                         # flower box under the sill
    for s in (-1, 1): k.box((.08, .24, .10), left @ T(s * .42, -.18, .84), ch=.02)
    for i in range(5):
        q = left @ Vector((-.46 + i * .23, -.30, 1.10)); k.tuft(q.x, q.y, q.z, .24, 5, 'broad' if i % 2 else 'grass')
    for i in range(4):
        q = left @ Vector((-.36 + i * .24, -.32, 1.10)); k.flower(q.x, q.y, q.z, .24 + .05 * (i % 2), .07)
    k.window(back, 0, 1.22, 1.0, 1.0, 2, 2, True)
    k.porthole(right, -.35, 1.95, .34)
    # the company's name runs across the timber floor
    k.signboard(front @ T(0, -.36 - .15, 3.505), 4.1, .56, 1)
    # clockwork sign on the gable: crossed hammer and wrench in front of a turning gear
    sy, sz = jy0, top + 1.0
    k.cyl(.09, .66, T(0, sy + .05, sz, rx=pi / 2), 'iron', 9)
    k.box((.20, .60, .17), T(0, sy - .25, sz - .02), 'timber', .03)
    sy -= .48
    k.moving('gear', (0, sy - .12, sz)); k.gear(.80, 12, .10, T(0, sy - .17, sz), 'copper', .76)
    k.moving('shell', (0, 0, 0)); k.pivots['shell'] = Vector()
    k.lathe([(.0005, .0), (.60, 0), (.60, .04), (.0005, .04)], T(0, sy - .17, sz, rx=pi / 2), 'paint', 16, False)
    hammer(k, T(0, sy - .30, sz) @ T(ry=radians(42)) @ T(0, 0, -.74), 1.50)
    wrench(k, T(0, sy - .42, sz) @ T(ry=radians(-42)) @ T(0, 0, -.74), 1.50, 'steel')
    k.lathe([(.11, 0), (.11, .30), (.07, .34), (.0005, .34)], T(0, sy - .16, sz, rx=pi / 2), 'brass', 9, False)
    # steam engine on the right, clear of the wall; the pipe goes in to the clockwork
    ex = X + .92
    boiler(k, ex, .70, .74, 1.20, .36)
    k.pipe([(ex, 1.02, 1.0), (ex, 1.02, 2.30), (X + .02, 1.02, 2.30)], .06)
    k.pipe([(ex, .36, 1.0), (ex, .36, 1.80)], .10, 'iron', 9)
    k.lathe([(.11, 0), (.11, .04), (.18, .16), (.18, .22), (.11, .22)], T(ex, .36, 1.78), 'copper', 10)
    k.hook('steam', (ex, .36, 2.1))
    k.block((.44, .50, .60), T(ex, -.52, .28))
    k.cyl(.14, .36, T(ex, -.34, .74, rx=pi / 2), 'brass', 10)
    k.pipe([(ex, .12, .80), (ex, -.36, .80)], .045)
    k.moving('piston', (ex, -.94, .78)); k.box((.09, .60, .06), T(ex, -.94, .78), 'steel', .01)
    k.moving('shell', (0, 0, 0)); k.pivots['shell'] = Vector()
    k.block((.30, .26, .66), T(ex - .42, -1.05, .32))
    k.cyl(.04, .52, T(ex - .50, -1.05, .80, ry=pi / 2), 'steel', 8)
    k.moving('flywheel', (ex - .10, -1.05, .80)); k.wheel(.46, .09, T(ex - .10, -1.05, .80, rz=pi / 2))
    k.moving('shell', (0, 0, 0)); k.pivots['shell'] = Vector()
    # goods outside: one barrel of handles, away from the door
    bx, by = -X - .78, -1.55
    k.barrel(bx, by, 0, .32, .78)
    for a, t, l in ((.3, .16, .62), (2.4, .14, .74)):
        k.box((.055, .055, l + .35), T(bx + .12 * cos(a), by + .12 * sin(a), .76 + l / 2 - .12, rx=-t * sin(a), ry=t * cos(a)), 'boards', .01)
    shovel(k, T(bx - .02, by + .05, .52, ry=-.10), 1.05)
    k.chimney(-1.45, 1.05, 4.6, 6.55)
    swoop_roof(k, R, -jy1 - .42, -jy0 + .46, T(rz=-pi / 2))
    k.hook('serve', (1.02, y0 - 1.5, 0)); k.hook('door', (-1.42, y0, 0))
    k.hook('lamp', (-.36, y0 - .33, 2.09)); k.hook('light', (.2, y0 - 1.5, 2.5)); k.hook('window', (1.02, y0 - .30, 1.80))
    # green things: ivy up the front corner and the side, clumps where nobody walks
    k.ivy([(X - .12, y0 - .16, .20), (X - .02, y0 - .12, .95), (X - .18, y0 - .12, 1.7), (X - .04, y0 - .12, 2.4), (X - .30, y0 - .12, 2.78)], (0, -1, 0), .08, .16, .17)
    k.ivy([(X + .12, y0 + .35, .10), (X + .09, y0 + .30, 1.0), (X + .06, y0 + .62, 1.7), (X + .06, y0 + .50, 2.5)], (1, 0, 0), .08, .15, .16)
    k.ivy([(-X - .14, y1 - .22, .10), (-X - .10, y1 - .30, 1.0), (-X - .09, y1 - .16, 1.9), (-X - .09, y1 - .52, 2.6)], (-1, 0, 0), .08, .15, .16)
    k.ivy([(1.9, y1 + .15, .05), (1.8, y1 + .06, 1.0), (1.5, y1 + .05, 1.9), (1.72, y1 + .05, 2.7)], (0, 1, 0), .08, .15, .18)
    for x, y, z_, n, kind in ((2.35, -2.42, .50, 8, 'broad'), (2.78, -2.36, .38, 7, 'grass'), (1.75, -2.40, .34, 7, 'grass'), (.35, -2.40, .36, 7, 'grass'), (-.35, -2.42, .44, 7, 'broad'), (-2.62, -2.42, .40, 7, 'grass'),
                             (-3.05, -1.92, .34, 6, 'grass'), (-3.98, -1.35, .36, 6, 'grass'), (-3.02, -.62, .46, 7, 'broad'), (-2.98, .85, .38, 7, 'grass'), (-3.02, 1.92, .48, 8, 'broad'), (-1.6, 2.38, .38, 7, 'grass'),
                             (.3, 2.40, .46, 7, 'broad'), (2.45, 2.42, .42, 8, 'grass'), (3.12, 1.85, .46, 7, 'broad'), (4.12, 1.30, .36, 7, 'grass'), (4.02, -.55, .34, 6, 'grass'), (3.02, -1.72, .40, 7, 'grass')): k.tuft(x, y, 0, z_, n, kind)
    for x, y, h in ((2.55, -2.55, .38), (2.20, -2.60, .30), (-.52, -2.55, .36), (-3.15, -.45, .36), (-3.12, 2.08, .40), (.5, 2.52, .36), (4.20, 1.15, .34)): k.flower(x, y, 0, h)
    return k


def display(k, W, x, z, w, h, d=.46):
    """A shop window that stands out from the wall: goods on its floor, on the back board and on one shelf, open below."""
    M = W @ T(x, 0, z)
    k.plain((w, .05, h), M @ T(0, -.02, h / 2), 'lit')
    k.box((w + .34, d + .16, .12), M @ T(0, -(d + .06) / 2, -.06), 'boards', .035)
    for s in (-1, 1):
        k.box((.11, .11, h + .06), M @ T(s * w / 2, -d + .02, h / 2)); k.box((.10, .10, h + .06), M @ T(s * w / 2, -.05, h / 2))
        k.box((.08, d, .10), M @ T(s * w / 2, -d / 2, h + .01), ch=.02)
        k.beam(M @ Vector((s * .68, -.03, -.52)), M @ Vector((s * .68, -d + .02, -.12)), .12, .12, out=(1, 0, 0))
    k.box((w + .16, .13, .13), M @ T(0, -d + .02, h + .03)); 
    # goods: hanging on the back board, standing on the floor, two small things on the shelf
    k.box((w - .10, .20, .05), M @ T(0, -.14, h * .74), 'boards', .012)
    f = -.012
    axe(k, M @ T(-.60, -.24, f, rx=.17, ry=-.10), .84)
    hammer(k, M @ T(-.18, -.26, f, rx=.22, ry=.10), .74)
    saw_tool(k, M @ T(.36, -.052, .62), .78)
    for dx in (.14, .44): k.plain((.025, .07, .03), M @ T(dx, -.06, .705), 'iron')
    wrench(k, M @ T(.30, -.26, f, rx=.24, ry=-.16), .56, 'steel')
    k.lathe([(.085, 0), (.095, .03), (.095, .13), (.04, .20), (.016, .30), (.0005, .305)], M @ T(.63, -.26, -.012), 'copper', 9)       # oil can
    z = h * .74 + .015
    k.gear(.10, 8, .035, M @ T(-.42, -.14, z + .08, rx=-.14), 'brass', .5)
    k.lathe([(.07, 0), (.07, .15), (.0005, .15)], M @ T(.30, -.13, z), 'paint', 9); k.lathe([(.075, 0), (.075, .03), (.0005, .035)], M @ T(.30, -.13, z + .135), 'brass', 9)


def awning(k, W, x, z, w, d):
    M = W @ T(x, .015, z)
    vs = [(-w / 2, 0, .0), (w / 2, 0, .0), (w / 2, -d, -.24), (-w / 2, -d, -.24)]
    vs += [(a, b - .01, c + .10) for a, b, c in vs]
    fs = [(4, 7, 6, 5), (0, 1, 2, 3), (3, 2, 6, 7), (0, 3, 7, 4), (1, 5, 6, 2), (0, 4, 5, 1)]
    uv = lambda t: (vs[t][0] / 2, (vs[t][1] + d) / 2 * 1.08)
    k.add('roof', vs, fs, [[uv(t) if n < 2 else (vs[t][0] / 2, .03 + (t > 3) * .04) for t in f] for n, f in enumerate(fs)], M)
    for s in (-1, 1):
        k.beam(M @ Vector((s * (w / 2 - .05), 0, -.52)), M @ Vector((s * (w / 2 - .05), -d + .12, -.24)), .09, .09, out=(1, 0, 0))
    k.box((w - .02, .09, .09), M @ T(0, -d + .08, -.25)); k.box((w, .08, .12), M @ T(0, -.02, -.05))


# ---- tools: handle foot at the origin, handle along +z, flat in x/z
def hammer(k, M, L):
    k.box((L * .075, L * .075, L * .92), M @ T(0, 0, L * .46), 'boards', L * .02)
    k.box((L * .42, L * .17, L * .17), M @ T(0, 0, L * .88), 'steel', L * .03)
    k.box((L * .05, L * .20, L * .20), M @ T(L * .20, 0, L * .88), 'brass', L * .02)


def wrench(k, M, L, mat):
    a = L * .13
    head = [(-.5, 0), (.5, 0), (1.15, .9), (1.0, 1.9), (.45, 2.2), (.45, 1.2), (-.45, 1.2), (-.45, 2.2), (-1.0, 1.9), (-1.15, .9)]
    poly = [(x * a, L * .70 + z * a) for x, z in head]
    foot = [(-.5 * a, L * .10), (-.8 * a, L * .02), (0, -L * .02), (.8 * a, L * .02), (.5 * a, L * .10)]
    k.prism(foot + poly[1:] + [poly[0]], L * .07, M @ T(0, -L * .035), mat)


def axe(k, M, L):
    k.box((L * .06, L * .06, L), M @ T(0, 0, L * .02), 'boards', .01)
    k.prism([(-.04 * L, .28 * L), (.10 * L, .26 * L), (.27 * L, .18 * L), (.27 * L, .52 * L), (.10 * L, .43 * L), (-.04 * L, .42 * L)], L * .06, M @ T(0, -L * .03), 'steel')


def saw_tool(k, M, L):
    k.prism([(-L * .5, -.02), (L * .30, -.10), (L * .30, .10), (-L * .5, .05)], .02, M @ T(0, -.01), 'steel')
    k.box((L * .26, .05, .17), M @ T(L * .40, 0, 0), 'door', .02)


def shovel(k, M, L):
    k.box((.05, .05, L * .8), M @ T(0, 0, L * .35), 'boards', .01)
    k.prism([(-.12, L * .72), (.12, L * .72), (.13, L * .95), (0, L * 1.08), (-.13, L * .95)], .035, M @ T(0, -.02), 'steel')


def fence(k, runs, h=.62):
    """Painted pickets on two rails."""
    for (xa, ya), (xb, yb) in runs:
        L = math.hypot(xb - xa, yb - ya); a = math.atan2(yb - ya, xb - xa); M = T(xa, ya, 0, rz=a)
        for z in (.20, .46): k.plain((L, .035, .06), M @ T(L / 2, .035, z), 'paint')
        n = max(2, round(L / .30))
        for i in range(n + 1):
            post = i in (0, n)
            k.plain((.10 if post else .085, .08 if post else .03, h + (.16 if post else k.rnd.uniform(-.03, .03))), M @ T(L * i / n, 0, h / 2), 'timber' if post else 'paint')


def rail_fence(k, M=None, L=2.0):
    """A country fence: two posts and two worn rails, set end to end. The left post is a little thicker, so it swallows
    the right post of the next piece and a row of them reads as one fence."""
    M = M or T(); r = k.rnd
    for s, w, h in ((-1, .20, 1.16), (1, .17, 1.12)):
        k.box((w, w, h + .30), M @ T(s * L / 2, 0, h / 2 - .15, ry=r.uniform(-.012, .012)), ch=.04)
        k.lathe([(w * .60, 0), (w * .60, .035), (w * .16, .11), (.0005, .115)], M @ T(s * L / 2, 0, h - .012, rz=pi / 4), 'timber', 8)
    for z, t in ((.42, .014), (.86, -.018)):
        k.box((L + .06, .085, .17), M @ T(0, -.105, z, ry=t), 'boards', .035, .008)
        for s in (-1, 1): k.lathe([(.024, 0), (.024, .014), (.0005, .026)], M @ T(s * (L / 2 - .03), -.134, z - s * L / 2 * t, rx=pi / 2), 'iron', 6, False)


def gate(k, M=None, L=1.5):
    """A gate for the rail fence, standing open, on two iron hinges."""
    M = M or T()
    for s, w, h in ((-1, .21, 1.34), (1, .20, 1.30)):
        k.box((w, w, h + .30), M @ T(s * L / 2, 0, h / 2 - .15), ch=.04)
        k.lathe([(w * .60, 0), (w * .60, .035), (w * .16, .11), (.0005, .115)], M @ T(s * L / 2, 0, h - .012, rz=pi / 4), 'timber', 8)
    G = M @ T(-L / 2 + .10, -.10, 0, rz=-1.15); w = L - .26                              # the leaf, hinged on the left post
    for x in (.06, w): k.box((.11, .08, .98), G @ T(x, 0, .66), 'boards', .025)
    for z in (.32, .96): k.box((w, .07, .13), G @ T(w / 2, -.012, z), 'boards', .025)
    k.beam(G @ Vector((.12, -.03, .36)), G @ Vector((w - .06, -.03, .94)), .11, .06, 'boards', .02, G.to_3x3() @ Vector((0, -1, 0)))
    for z in (.32, .96):
        k.box((.34, .022, .055), G @ T(.13, -.055, z), 'iron', .008); k.cyl(.028, .13, G @ T(-.02, -.01, z - .065), 'iron', 7)


def solo(seed, make):
    """One kit part as a model of its own, for the game and the Studio."""
    def build(): k = Kit(seed); make(k); return k
    return build


def coin():
    """One gold coin, 32 cm so it reads from the game camera: a raised rim, a sunk field and a four-point star on both sides."""
    k = Kit(3)
    k.moving('gold_coin', (0, 0, 5)); del k.pivots['shell']
    M = T(0, 0, 5, rx=pi / 2)
    k.lathe([(.0005, -.013), (.122, -.013), (.130, -.026), (.150, -.026), (.160, -.016), (.160, .016), (.150, .026), (.130, .026), (.122, .013), (.0005, .013)], M, 'gold', 28, False)
    for s in (-1, 1):
        v = [(0, 0, s * .042)] + [((.100 if i % 2 == 0 else .036) * sin(pi * i / 4), (.100 if i % 2 == 0 else .036) * cos(pi * i / 4), s * .018) for i in range(8)]
        f = [(0, 1 + i, 1 + (i + 1) % 8) for i in range(8)]
        k.add('gold', v, f, [[(v[t][0] + .5, v[t][1] + .3) for t in q] for q in f], M)
    flat = lambda p: (p.x * .5 + .5, p.z * .5 - 2.2)                        # one smooth patch of the metal, clear of its rivets
    k.parts = [(n, m, v, [(f, [flat(v[t]) for t in f]) for f, _ in fs]) for n, m, v, fs in k.parts]
    return k


def hang_lantern(k, M):
    """A lantern hanging from the zero point of M: a swooping copper cap, six iron ribs around the glass. 87 cm long."""
    k.lathe([(.022, .01), (.05, -.02), (.05, -.06), (.022, -.09)], M, 'brass', 6)
    k.lathe([(.030, -.066), (.085, -.13), (.15, -.19), (.315, -.29), (.325, -.33), (.20, -.33)], M, 'softcopper', 8, False)
    k.lathe([(.19, -.32), (.225, -.42), (.225, -.58), (.165, -.71)], M, 'glow', 6)
    k.lathe([(.14, -.69), (.21, -.71), (.20, -.76), (.07, -.80), (.0005, -.865)], M, 'brass', 8, False)
    k.lathe([(.228, -.485), (.252, -.51), (.228, -.535)], M, 'brass', 8, False)
    for i in range(6):
        a = i * pi / 3; p = lambda r, z: Vector((cos(a) * r, sin(a) * r, z))
        for (r0, z0), (r1, z1) in (((.205, -.31), (.236, -.42)), ((.236, -.41), (.236, -.59)), ((.236, -.58), (.178, -.71))):
            A, B = p(r0, z0), p(r1, z1); Q = (B - A).to_track_quat('Z', 'X').to_matrix().to_4x4(); Q.translation = (A + B) / 2
            k.plain((.034, .034, (B - A).length + .01), M @ Q, 'iron')


def lantern():
    """The lantern of the giant tree. It hangs from its own zero point."""
    k = Kit(8); Z = 5
    k.moving('lantern', (0, 0, Z)); del k.pivots['shell']
    hang_lantern(k, T(0, 0, Z))
    return k


BUILD = {'workshop': workshop, 'toolshop': toolshop, 'coin': coin, 'lantern': lantern, 'fence': solo(71, rail_fence), 'gate': solo(72, gate)}


# ------------------------------------------------------------------ into Blender
def materials(mode, name=''):
    """clay: grey. paint: all maps. plain: name and tint only, the game adds the shared maps.
    library: like paint, but shade and dirt are worked out live, so a loose part looks right before any bake."""
    out, clay = {}, mode == 'clay'
    macro = bpy.data.images.load(os.path.join(TEX, name + '_macro.png')) if mode == 'paint' else None
    paint = mode in ('paint', 'library')
    if macro: macro.name, macro.colorspace_settings.name = name + '_macro', 'Non-Color'
    for mat, (tex, tint) in MATS.items():
        m = bpy.data.materials.new(mat + ('_full' if mode == 'paint' else '')); m.use_nodes = True
        nt = m.node_tree; b = nt.nodes['Principled BSDF']; L = nt.links
        b.inputs['Base Color'].default_value = (*tint, 1); b.inputs['Roughness'].default_value = .8
        out[mat] = m
        if mat == 'glass':                                               # clear panes: what stands behind them shows (site/shops.js does the same)
            b.inputs['Alpha'].default_value, b.inputs['Roughness'].default_value = .20, .12
            continue
        if clay: b.inputs['Base Color'].default_value = (.12, .12, .12, 1) if mat == 'dark' else (.55, .53, .50, 1)
        if not paint: continue
        def node(kind, **kw):
            n = nt.nodes.new('ShaderNode' + kind)
            for k, v in kw.items(): setattr(n, k, v)
            return n
        def mix(fac, x, y, blend='MIX'):
            n = node('Mix', data_type='RGBA', blend_type=blend); c = [s for s in n.inputs if s.type == 'RGBA']
            for sock, v in ((n.inputs['Factor'], fac), (c[0], x), (c[1], y)):
                if hasattr(v, 'is_output'): L.new(v, sock)
                else: sock.default_value = v
            return [s for s in n.outputs if s.type == 'RGBA'][0]
        def times(x, y): n = node('Math', operation='MULTIPLY'); L.new(x, n.inputs[0]); n.inputs[1].default_value = y; return n.outputs[0]
        if macro:
            uv = node('UVMap', uv_map='Macro'); t = node('TexImage', image=macro); L.new(uv.outputs[0], t.inputs[0]); source = t.outputs[0]
        else:
            def ramp(x, *lim):
                n = node('MapRange', interpolation_type='SMOOTHSTEP'); L.new(x, n.inputs[0])
                for i, v in enumerate(lim, 1): n.inputs[i].default_value = v
                return n.outputs[0]
            wide, near = node('AmbientOcclusion', samples=8), node('AmbientOcclusion', samples=8)
            wide.inputs['Distance'].default_value = .8; near.inputs['Distance'].default_value = .20
            place = node('NewGeometry'); tone, spots = node('TexNoise'), node('TexNoise')
            for n, scale in ((tone, .8), (spots, 2.3)): L.new(place.outputs['Position'], n.inputs['Vector']); n.inputs['Scale'].default_value = scale
            grime = node('Math', operation='MULTIPLY'); L.new(ramp(near.outputs['AO'], .85, .30, 0, 1), grime.inputs[0]); L.new(ramp(spots.outputs[0], .3, .65, .3, 1), grime.inputs[1])
            mask = node('CombineColor'); L.new(wide.outputs['AO'], mask.inputs[0]); L.new(grime.outputs[0], mask.inputs[1]); L.new(ramp(tone.outputs[0], .3, .7, 0, 1), mask.inputs[2])
            source = mask.outputs[0]
        rgb = node('SeparateColor'); L.new(source, rgb.inputs[0])
        col = (*tint, 1)
        if tex:
            uv0 = node('UVMap', uv_map='UVMap'); maps = {}
            for kind in ('color', 'orm', 'normal'):
                i = node('TexImage', image=bpy.data.images.load(os.path.join(TEX, f'{tex}_{kind}.png'), check_existing=True)); maps[kind] = i
                L.new(uv0.outputs[0], i.inputs[0])
                if kind != 'color': i.image.colorspace_settings.name = 'Non-Color'
            col = mix(1.0, maps['color'].outputs[0], col, 'MULTIPLY')
            orm = node('SeparateColor'); L.new(maps['orm'].outputs[0], orm.inputs[0])
            L.new(orm.outputs[1], b.inputs['Roughness']); L.new(orm.outputs[2], b.inputs['Metallic'])
            nm = node('NormalMap', uv_map='UVMap'); nm.inputs['Strength'].default_value = 1.3
            L.new(maps['normal'].outputs[0], nm.inputs['Color']); L.new(nm.outputs[0], b.inputs['Normal'])
        shade = mix(rgb.outputs[0], (*SHADE, 1), (1, 1, 1, 1))
        if mat in ('ember', 'blaze', 'flare'):                           # fire
            b.inputs['Emission Color'].default_value, b.inputs['Emission Strength'].default_value = (*tint, 1), .45
            continue
        if mat == 'glow':
            b.inputs['Base Color'].default_value = (.12, .06, .02, 1); b.inputs['Emission Strength'].default_value = 2.0
            L.new(mix(1.0, shade, (1, .50, .14, 1), 'MULTIPLY'), b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 2.0
            continue
        if mat in PLANTS: shade = mix(.5, shade, (1, 1, 1, 1))                # leaves let light through and stay clean
        else: col = mix(times(rgb.outputs[1], DIRT_AMOUNT), col, (*DIRT, 1))
        if mat not in PLANTS + ('gold', 'lit', 'paving', 'kerb'):
            up = node('SeparateXYZ'); L.new(node('NewGeometry').outputs['Normal'], up.inputs[0])
            lie = node('MapRange', interpolation_type='SMOOTHSTEP')
            for i, x in enumerate((up.outputs[2], .55, .98, 0, DUST_AMOUNT)):
                if i: lie.inputs[i].default_value = x
                else: L.new(x, lie.inputs[0])
            fac = node('Math', operation='MULTIPLY'); L.new(lie.outputs[0], fac.inputs[0]); L.new(rgb.outputs[2], fac.inputs[1])
            col = mix(fac.outputs[0], col, (*DUST, 1))
        col = mix(1.0, col, mix(rgb.outputs[2], (.84, .84, .87, 1), (1.12, 1.10, 1.06, 1)), 'MULTIPLY')
        col = mix(1.0, col, shade, 'MULTIPLY'); L.new(col, b.inputs['Base Color'])
        if mat == 'lit':                                                 # the lamp-lit back board of the shop window
            L.new(mix(1.0, col, (1, .62, .28, 1), 'MULTIPLY'), b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.1
        if mat in PLANTS: b.inputs['Roughness'].default_value = .6; b.inputs['Transmission Weight'].default_value = 0
    return out


def to_blender(k, name, mats):
    """One object per node; each part keeps its own faces, normals pointed outwards part by part."""
    root = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(root)
    for node, piv in k.pivots.items():
        bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap')
        used = []
        for nd, mat, verts, faces in k.parts:
            if nd != node: continue
            if mat not in used: used.append(mat)
            vs = [bm.verts.new(v - piv) for v in verts]
            new = []
            for f, uv in faces:
                try: fc = bm.faces.new([vs[i] for i in f])
                except ValueError: continue
                fc.material_index = used.index(mat); new.append(fc)
                for lp, q in zip(fc.loops, uv): lp[uvl].uv = q
            if 'sign' not in mat: bmesh.ops.recalc_face_normals(bm, faces=new)       # a single face has no inside to measure
            if new and all(len(e.link_faces) == 2 for f in new for e in f.edges):     # Blender sometimes turns a thin slab inside out: its volume tells
                c = new[0].calc_center_median()
                if sum((lp.vert.co - c).cross(lp.link_loop_next.vert.co - c).dot(f.verts[0].co - c) for f in new for lp in f.loops) < 0:
                    bmesh.ops.reverse_faces(bm, faces=new); print('turned right side out:', mat, tuple(round(t, 2) for t in c))
        me = bpy.data.meshes.new(f'{name}_{node}'); bm.to_mesh(me); bm.free()
        for m in used: me.materials.append(mats[m])
        o = bpy.data.objects.new(node if node != 'shell' else name + '_shell', me); o.location = piv
        bpy.context.collection.objects.link(o); o.parent = root
        bpy.context.view_layer.objects.active = o
        me.shade_smooth() if hasattr(me, 'shade_smooth') else None
        me.set_sharp_from_angle(angle=radians(62))                    # worn edges shade round, real corners stay
        wn = o.modifiers.new('Soft edges', 'WEIGHTED_NORMAL'); wn.keep_sharp = True; wn.weight = 60
    for h, p in k.hooks.items():
        e = bpy.data.objects.new('hook_' + h, None); e.location = p; e.parent = root; bpy.context.collection.objects.link(e)
    return root


def macro_uv(root):
    """A second, unique unwrap of the whole building for the shade and dirt map."""
    obs = [o for o in root.children if o.type == 'MESH']
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:
        o.data.uv_layers.active = o.data.uv_layers.new(name='Macro'); o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=radians(66), island_margin=.0015, area_weight=0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    for o in obs: o.data.uv_layers['UVMap'].active_render = True
    return obs


def bake_macro(root, name, size=2048):
    """R: ambient occlusion of the real building. G: dirt (splashed up from the ground, washed down in streaks, caught in corners). B: broad tone."""
    obs = macro_uv(root)
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 8
    bpy.ops.mesh.primitive_plane_add(size=60); floor = bpy.context.object
    m = bpy.data.materials.new('macro_bake'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    def add(kind, **kw):
        n = nt.nodes.new('ShaderNode' + kind)
        for a, b in kw.items(): setattr(n, a, b)
        return n
    def put(s, v): nt.links.new(v, s) if hasattr(v, 'is_output') else setattr(s, 'default_value', v)
    def math_(op, a, b): n = add('Math', operation=op, use_clamp=True); put(n.inputs[0], a); put(n.inputs[1], b); return n.outputs[0]
    def span(v, a, b, c=0.0, d=1.0):
        n = add('MapRange', interpolation_type='SMOOTHSTEP')
        for i, x in enumerate((v, a, b, c, d)): put(n.inputs[i], x)
        return n.outputs[0]
    def noise(scale, detail=5):
        mp = add('Mapping'); put(mp.inputs['Vector'], geo.outputs['Position']); mp.inputs['Scale'].default_value = scale
        n = add('TexNoise'); put(n.inputs['Vector'], mp.outputs[0]); n.inputs['Scale'].default_value = 1; n.inputs['Detail'].default_value = detail
        return n.outputs[0]
    geo = add('NewGeometry')
    wide, near = add('AmbientOcclusion', samples=16), add('AmbientOcclusion', samples=16)
    wide.inputs['Distance'].default_value = 1.1; near.inputs['Distance'].default_value = .22
    ao = math_('MULTIPLY', math_('POWER', wide.outputs['AO'], .9), span(near.outputs['AO'], 0, 1, .35, 1))
    pos, nor = add('SeparateXYZ'), add('SeparateXYZ'); put(pos.inputs[0], geo.outputs['Position']); put(nor.inputs[0], geo.outputs['Normal'])
    n1 = noise((2.3, 2.3, 2.3))
    splash = math_('MULTIPLY', span(pos.outputs[2], 1.15, -.05), span(n1, .25, .7, .25, 1))
    corner = math_('MULTIPLY', span(near.outputs['AO'], .85, .30), span(n1, .3, .65, .3, 1))
    wall = span(math_('ABSOLUTE', nor.outputs[2], 0), .7, .2)
    rain = math_('MULTIPLY', math_('MULTIPLY', span(noise((5.5, 5.5, .45)), .54, .74), wall), .55)
    dirt = math_('ADD', math_('MAXIMUM', splash, corner), rain)
    rgb = add('CombineColor'); put(rgb.inputs[0], ao); put(rgb.inputs[1], dirt); put(rgb.inputs[2], span(noise((.8, .8, .8), 3), .3, .7))
    em, out = add('Emission'), add('OutputMaterial'); put(em.inputs[0], rgb.outputs[0]); nt.links.new(em.outputs[0], out.inputs[0])
    img = bpy.data.images.new(name + '_macro', size, size); img.colorspace_settings.name = 'Non-Color'
    tex = add('TexImage'); tex.image = img; nt.nodes.active = tex
    panes = [o for o in obs if o.name.startswith(('glass', 'turntable', 'eyes', 'wagon', 'axle', 'bucket', 'load', 'stock', 'drill'))]    # light passes through glass, and what moves about must not keep (or leave) the shade of one spot: these are baked on their own
    for o in panes: o.location.z += 500
    keep = [[s.material for s in o.material_slots] for o in obs]
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:
        o.select_set(True)
        for s in o.material_slots: s.material = m
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.bake(type='EMIT', margin=6, margin_type='EXTEND')
    for o in panes: o.location.z -= 500
    for o, ms in zip(obs, keep):
        for s, mm in zip(o.material_slots, ms): s.material = mm
        o.data.uv_layers.active = o.data.uv_layers['UVMap']
    bpy.data.objects.remove(floor); bpy.data.materials.remove(m)
    img.filepath_raw = os.path.join(TEX, name + '_macro.png'); img.file_format = 'PNG'; img.save()
    return img


def tris(root):
    return sum(len(p.vertices) - 2 for o in root.children if o.type == 'MESH' for p in o.data.polygons)


def flicker(k, area=.0012):
    """Faces of different parts lying in the same plane (within 1.5 mm), facing the same way and overlapping."""
    from mathutils.bvhtree import BVHTree
    vv, ff = [], []
    for _, _, vs, faces in k.parts:
        ff += [[i + len(vv) for i in f] for f, _ in faces]; vv += vs
    everything = BVHTree.FromPolygons(vv, ff)
    def seen(p, n):                        # can anyone look at this spot, or is it buried in the building?
        u = n.orthogonal().normalized(); v = n.cross(u); p = p + n * .004
        return any(everything.ray_cast(p, d.normalized(), .5)[0] is None for d in (n, n + u, n - u, n + v, n - v))
    planes = {}
    for pi_, (node, mat, vs, faces) in enumerate(k.parts):
        if node != 'shell': continue
        c0 = sum(vs, Vector()) / len(vs)
        for f, _ in faces:
            p = [vs[i] for i in f]
            n = Vector()
            for a, b in zip(p, p[1:] + p[:1]): n += a.cross(b)
            if n.length < 2 * area: continue
            n.normalize(); c = sum(p, Vector()) / len(p)
            if n.dot(c - c0) < 0: n = -n
            planes.setdefault(tuple(round(t * 40) for t in n), []).append((n, n.dot(c), pi_, mat, p))
    bad = []
    for fs in planes.values():
        fs.sort(key=lambda t: t[1])
        for i, (n, d, a, ma, p) in enumerate(fs):
            for n2, d2, b, mb, q in fs[i + 1:]:
                if d2 - d > .0015: break
                if a == b: continue
                u = n.orthogonal().normalized(); v = n.cross(u)
                P, Q = ([(t.dot(u), t.dot(v)) for t in w] for w in (p, q))
                mid = sum(p, Vector()) / len(p)
                if clip_area(P, Q) > area and seen(mid, n): bad.append((ma, mb, tuple(round(t, 2) for t in mid), b, n))
    return bad


def settle(k):
    """Nudge the second part of every visible flush pair a few mm, until none are left."""
    for i in range(30):
        bad = flicker(k)
        if not bad: return bad
        moved = set()
        for *_, b, n in bad:
            if b in moved: continue
            moved.add(b)
            for v in k.parts[b][2]: v += n * (.002 + .001 * (i % 4)) * (1 if i % 3 else -1)
    return flicker(k)


def clip_area(P, Q):
    area = lambda R: sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(R, R[1:] + R[:1])) / 2
    if area(P) < 0: P = P[::-1]
    if area(Q) < 0: Q = Q[::-1]
    for a, b in zip(Q, Q[1:] + Q[:1]):
        side = lambda t: (b[0] - a[0]) * (t[1] - a[1]) - (b[1] - a[1]) * (t[0] - a[0])
        out = []
        for s, e in zip(P, P[1:] + P[:1]):
            i, j = side(s), side(e)
            if i >= 0: out.append(s)
            if i * j < 0: out.append((s[0] + (e[0] - s[0]) * i / (i - j), s[1] + (e[1] - s[1]) * i / (i - j)))
        P = out
        if len(P) < 3: return 0
    return area(P)


def floating(k, gap=.02):
    """Parts that touch nothing, by growing from the ground through the parts' surfaces."""
    from mathutils.bvhtree import BVHTree
    trees = [BVHTree.FromPolygons([tuple(v) for v in vs], [f for f, _ in fs], epsilon=gap) for _, _, vs, fs in k.parts]
    boxes = [([min(v[i] for v in vs) - gap for i in range(3)], [max(v[i] for v in vs) + gap for i in range(3)]) for _, _, vs, _ in k.parts]
    seen = {i for i, (lo, hi) in enumerate(boxes) if lo[2] <= 0}
    if not seen: seen = {min((i for i in range(len(boxes)) if i not in getattr(k, 'grown', ())), key=lambda i: boxes[i][0][2])}       # it flies: grow from its lowest part
    todo = list(seen)
    while todo:
        i = todo.pop()
        for j in range(len(trees)):
            if j in seen or any(boxes[i][0][t] > boxes[j][1][t] or boxes[j][0][t] > boxes[i][1][t] for t in range(3)): continue
            inside = all(boxes[i][0][t] <= boxes[j][0][t] and boxes[j][1][t] <= boxes[i][1][t] for t in range(3)) and k.parts[j][1] == 'endgrain'
            if inside or trees[i].overlap(trees[j]): seen.add(j); todo.append(j)
    return [(k.parts[i][1], tuple(round(t, 2) for t in (sum(k.parts[i][2], Vector()) / len(k.parts[i][2])))) for i in range(len(trees)) if i not in seen and k.parts[i][1] != 'endgrain' and i not in getattr(k, 'grown', ())]


LAMPS = {'workshop': [((1.0, -2.35, 1.75), 22), ((-1.7, -1.2, 1.9), 14), ((-1.2, -3.6, 3.2), 26)], 'toolshop': [((-.30, -2.35, 1.65), 22), ((1.0, -2.95, 1.75), 14), ((.0, -3.7, 3.0), 26)]}


def stage(clay, lamps=()):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    w = bpy.data.worlds.new('Sky'); sc.world = w; w.use_nodes = True
    nt = w.node_tree; bg = nt.nodes['Background']; bg.inputs[1].default_value = .55
    # a soft evening sky: warm at the horizon, lavender blue above (STYLE.md, golden)
    geo, sep, ramp = (nt.nodes.new('ShaderNode' + n) for n in ('TexCoord', 'SeparateXYZ', 'ValToRGB'))
    nt.links.new(geo.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs[2], ramp.inputs[0]); nt.links.new(ramp.outputs[0], bg.inputs[0])
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0, (.92, .62, .43, 1); e[1].position, e[1].color = .75, (.27, .39, .60, 1)
    m = e.new(.22); m.color = (.64, .47, .63, 1)
    for name, rot, power, c, ang in (('Sun_golden', (62, 0, -48), 5.0, (1, .70, .42), 3), ('Fill_lavender', (50, 0, 125), .7, (.66, .70, 1), 25)):
        l = bpy.data.lights.new(name, 'SUN'); l.energy, l.color, l.angle = power, c, radians(ang)
        o = bpy.data.objects.new(name, l); o.rotation_euler = [radians(a) for a in rot]; sc.collection.objects.link(o)
    for i, (p, power) in enumerate(lamps):                             # warm pools of light by the lamp and the window
        l = bpy.data.lights.new(f'Lamp_{i}', 'POINT'); l.energy, l.color, l.shadow_soft_size = power, (1, .58, .24), .15
        o = bpy.data.objects.new(f'Lamp_{i}', l); o.location = p; sc.collection.objects.link(o)
    bpy.ops.mesh.primitive_plane_add(size=200)
    g = bpy.data.materials.new('ground'); g.use_nodes = True
    g.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.42, .41, .40, 1) if clay else (.13, .20, .055, 1)
    g.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 1
    bpy.context.object.data.materials.append(g)


def shot(path, target, yaw, pitch, dist, res, lens=50):
    sc = bpy.context.scene
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam)
    cam.data.lens = lens
    y, p = radians(yaw), radians(pitch)
    d = Vector((sin(y) * cos(p), -cos(y) * cos(p), sin(p)))
    cam.location = Vector(target) + d * dist
    cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


VIEWS = {'hero': (-30, 14, 13.5), 'right': (42, 16, 13.5), 'back': (150, 18, 13.5), 'left': (-125, 18, 13.5), 'top': (-25, 58, 14), 'front': (0, 8, 13.5), 'corner': (-20, 6, 4.5), 'saw': (55, 10, 6.5), 'part': (-28, 16, 4.2)}

def main(build, only, lamps=LAMPS, views=VIEWS, target={'workshop': (0, 0, 2.3)}, small=('fence', 'gate')):
    ap = argparse.ArgumentParser()
    ap.add_argument('--macro', action='store_true', help='bake shade and dirt again (after any change to the model)')
    ap.add_argument('--export', action='store_true'); ap.add_argument('--blend', action='store_true')
    ap.add_argument('--shots', choices=['clay', 'paint']); ap.add_argument('--views', default=','.join(v for v in views if v != 'part'))
    ap.add_argument('--only', default=only); ap.add_argument('--size', type=int, default=560); ap.add_argument('--out', default='/tmp/shops')
    a = ap.parse_args(sys.argv[1:])
    os.makedirs(a.out, exist_ok=True)
    for name in a.only.split(','):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        k = build[name](); bad = settle(k)
        root = to_blender(k, name, materials('clay' if a.shots == 'clay' else 'plain'))
        if a.shots != 'clay':
            size = 512 if name in small else 2048               # a small part needs few pixels
            if a.macro: bake_macro(root, name, size)
            else: macro_uv(root)
        loose = floating(k)
        by = {}
        for _, m, _, fs in k.parts: by[m] = by.get(m, 0) + sum(len(f) - 2 for f, _ in fs)
        print(sorted(by.items(), key=lambda t: -t[1]))
        print(name, 'triangles', tris(root), 'flicker', len(bad), [b[:3] for b in bad[:14]], 'floating', len(loose), loose[:14], flush=True)
        if a.export:
            out = os.path.join(ROOT, 'site', 'assets', 'shops'); os.makedirs(out, exist_ok=True)
            bpy.ops.export_scene.gltf(filepath=os.path.join(out, name + '.glb'), export_format='GLB', export_yup=True,
                                      export_image_format='NONE', export_apply=True)
            from PIL import Image                                         # the shade and dirt map, next to the model
            Image.open(os.path.join(TEX, name + '_macro.png')).convert('RGB').resize((min(1024, size),) * 2, Image.LANCZOS).save(os.path.join(out, name + '_macro.webp'), quality=70, method=6)
        if a.shots == 'paint':
            full = materials('paint', name)
            for o in root.children:
                for s in o.material_slots if o.type == 'MESH' else ():
                    s.material = full[s.material.name]
        if a.shots:
            stage(a.shots == 'clay', lamps.get(name, []))
            for v in a.views.split(','):
                shot(f'{a.out}/{name}_{a.shots}_{v}.png', (-2, -1.8, .9) if v == 'corner' else (2, -.6, 1.1) if v == 'saw' else (-1.7, 0, 6.2) if v == 'joint' else (0, 0, .6) if v == 'part' else target.get(v) or target.get(name, (0, 0, 2.6)), *views[v], (a.size, a.size))
        if a.blend:
            for im in bpy.data.images:
                if im.filepath: im.pack()
            bpy.context.scene.render.engine = 'BLENDER_EEVEE'             # quick to look around in
            for m in list(bpy.data.materials):
                if m.name.endswith('_full'):
                    old = bpy.data.materials.get(m.name[:-5])
                    if old: bpy.data.materials.remove(old)
                    m.name = m.name[:-5]
            spaces = [s for sc in bpy.data.screens for ar in sc.areas for s in ar.spaces if s.type == 'VIEW_3D']
            for v in spaces: v.shading.type = 'RENDERED'; v.overlay.show_relationship_lines = False
            print('3D views set to Rendered:', len(spaces))
            bpy.ops.wm.save_as_mainfile(filepath=os.path.join(a.out, name + '.blend'), compress=True)


if __name__ == '__main__':
    main(BUILD, 'workshop,toolshop')
