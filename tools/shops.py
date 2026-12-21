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

# name: (texture, tint, metallic allowed). Tints are linear multipliers on the painted texture.
# middles of the biggest stones in the stone texture (uv), each has 20 cm of clean stone around it
STONES = [(.644, .726), (.436, .639), (.486, .086), (.001, .464), (.701, .154), (.564, .474), (.451, .291), (.106, .281)]
MATS = {
    'boards': ('wood', (1.0, 1.0, 1.0)), 'timber': ('wood', (.60, .50, .46)), 'door': ('wood', (.78, .56, .42)),
    'stone': ('stone', (1, 1, 1)), 'plaster': ('plaster', (1, 1, 1)), 'roof': ('roof', (1, 1, 1)),
    'copper': ('metal', (.86, .36, .16)), 'brass': ('metal', (.88, .55, .17)), 'iron': ('metal', (.10, .11, .13)),
    'steel': ('metal', (.55, .58, .62)), 'teal': (None, (.075, .20, .22)), 'endgrain': (None, (.62, .36, .15)),
    'glow': (None, (1.0, .62, .22)), 'dark': (None, (.030, .018, .013)), 'rope': (None, (.50, .36, .18)),
}


def T(x=0, y=0, z=0, rx=0, ry=0, rz=0):
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(ry, 4, 'Y') @ Matrix.Rotation(rx, 4, 'X')


class Kit:
    """Collects parts. Each part is a closed mesh with its own UVs."""

    def __init__(self, seed, lean=0.0, ground=.45):
        self.rnd = random.Random(seed)
        self.lean, self.ground = math.tan(radians(lean)), ground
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
        if MATS[mat][0] == 'wood' and mat != 'boards':
            return (along / 2 + slot * .37, (int(slot * 8) + .5) / 8 + across / max(width, .02) * .085)
        k = 1.0 if MATS[mat][0] == 'metal' else 2.0
        return (along / k + slot, across / k + slot * 3)

    def box(self, dim, M, mat='timber', ch=.025, taper=0.0, one=False):
        """A squared timber or dressed stone: the long edges are chamfered, the ends are cut square."""
        ax = max(range(3), key=lambda i: dim[i])
        b, c = [(1, 2), (2, 0), (0, 1)][ax]
        L, w, d = dim[ax] / 2, dim[b] / 2, dim[c] / 2
        ch = min(ch, w * .45, d * .45)
        if ch < .012 or min(w, d) < .0605: return self.plain(dim, M, mat)
        ring = [(-w + ch, -d), (w - ch, -d), (w, -d + ch), (w, d - ch), (w - ch, d), (-w + ch, d), (-w, d - ch), (-w, -d + ch)]
        verts = []
        for s in (-1, 1):
            k = 1 - (taper if s > 0 else 0)
            for p, q in ring:
                v = [0, 0, 0]; v[ax], v[b], v[c] = s * L, p * k, q * k
                verts.append(v)
        slot = self.rnd.random()
        faces, uvs = [], []
        for i in range(8):
            j = (i + 1) % 8
            faces.append((i, j, j + 8, i + 8))
            side = i in (1, 2, 3, 5, 6, 7) and i not in (1, 3, 5, 7)
            k, W = (1, d * 2) if side else (0, w * 2)
            f = lambda n, s: self.grain(mat, s * L, ring[n][k], W, slot)
            uvs.append([f(i, -1), f(j, -1), f(j, 1), f(i, 1)])
        for s, idx in ((0, range(8)), (8, range(8, 16))):
            faces.append(tuple(idx))
            uvs.append([self.grain(mat, ring[n][0] * .3, ring[n][1], d * 2, slot) for n in range(8)])
        if one:
            cu, cv = self.rnd.choice(STONES); k = .28 / max(dim)
            uvs = [[(cu + (verts[i][ax] * k) / 2, cv + (verts[i][c if abs(verts[f[0]][b]) == w and abs(verts[f[1]][b]) == w else b] * k) / 2) for i in f] for f in faces]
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

    def beam(self, p, q, w, d, mat='timber', ch=.025, out=(0, -1, 0)):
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
        k = 1.0 if MATS[mat][0] == 'metal' else 2.0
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
        slot = self.rnd.random() if mat != 'copper' else .25
        k = 1.0 if MATS[mat][0] == 'metal' else 2.0
        big = max(r for r, _ in prof)
        reps = max(1, round(2 * pi * big / k * 8)) / 8
        for a in range(len(prof) - 1):
            e = math.dist(prof[a], prof[a + 1])
            for i in range(n):
                j = (i + 1) % n
                faces.append((a * n + i, a * n + j, a * n + n + j, a * n + n + i))
                q = [(i / n * reps, run / k), ((i + 1) / n * reps, run / k), ((i + 1) / n * reps, (run + e) / k), (i / n * reps, (run + e) / k)]
                if MATS[mat][0] == 'wood': q = [(v + slot, (int(slot * 8) + .5 + (.7 * abs((u * n / reps) % 2 - 1) - .35)) / 8) for u, v in q]
                uvs.append([(u, v + slot) for u, v in q] if MATS[mat][0] == 'metal' else q)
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

    # ---- masonry
    def plinth(self, x0, y0, x1, y1, h, out=.10):
        a, b, c, d = x0 - out, y0 - out, x1 + out, y1 + out
        s = .05
        verts = [(a, b, -.35), (c, b, -.35), (c, d, -.35), (a, d, -.35), (a, b, h - s), (c, b, h - s), (c, d, h - s), (a, d, h - s),
                 (a + s, b + s, h), (c - s, b + s, h), (c - s, d - s, h), (a + s, d - s, h)]
        faces, uvs = [(8, 9, 10, 11), (3, 2, 1, 0)], [[(verts[i][0] / 2, verts[i][1] / 2) for i in f] for f in ((8, 9, 10, 11), (3, 2, 1, 0))]
        for lo in (0, 4):
            for i in range(4):
                j = (i + 1) % 4; f = (lo + i, lo + j, lo + j + 4, lo + i + 4)
                k = i % 2
                faces.append(f); uvs.append([(verts[v][k] / 2 + i * .31, verts[v][2] / 2) for v in f])
        self.add('stone', verts, faces, uvs)

    def block(self, dim, M):
        """One dressed stone: chamfered, a little uneven, one stone of the texture."""
        r = self.rnd
        self.box([d * r.uniform(.95, 1.03) for d in dim], M @ T(rz=r.uniform(-.03, .03), ry=r.uniform(-.03, .03)), 'stone', .045, one=True)

    def quoins(self, x, y, sx, sy, z0, z1):
        n = max(1, round((z1 - z0) / .30)); h = (z1 - z0) / n
        for i in range(n):
            a, b = (.46, .30) if i % 2 else (.30, .46)
            self.block((a, b, h - .02), T(x - sx * (a / 2 - .06), y - sy * (b / 2 - .06), z0 + h * (i + .5)))

    def chimney(self, x, y, z0, z1, w=.62):
        self.prism([(-w / 2, z0), (w / 2, z0), (w * .44, z1), (-w * .44, z1)], w * .92, T(x, y - w * .46), 'plaster')
        self.box((w * 1.06, w * .98, .13), T(x, y, z1 - .42), 'stone', .03)
        self.box((w * 1.25, w * 1.17, .17), T(x, y, z1 + .06), 'stone', .05)
        self.cyl(.15, .34, T(x, y, z1 + .12), 'copper', 10, .13)
        self.lathe([(.24, 0), (.20, .06), (.03, .20)], T(x, y, z1 + .50), 'brass', 10)
        for i in range(3):
            a = i * 2.1; self.box((.03, .03, .16), T(x + .13 * cos(a), y + .13 * sin(a), z1 + .47), 'iron', .005)
        self.hook('smoke', (x, y, z1 + .75))

    # ---- openings, placed on a wall frame W (x along the wall, -y out of the wall, z up)
    def window(self, W, x, z, w, h, nx=2, nz=2, shutters=False):
        M = W @ T(x, 0, z)
        self.box((w, .04, h), M @ T(0, -.035, h / 2), 'glow', .0)
        for s in (-1, 1): self.box((.11, .16, h + .10), M @ T(s * (w / 2 + .03), -.05, h / 2))
        self.box((w + .34, .20, .13), M @ T(0, -.07, h + .05))
        self.box((w + .40, .26, .11), M @ T(0, -.10, -.05))
        for i in range(1, nx): self.box((.045, .05, h), M @ T(-w / 2 + w * i / nx, -.062, h / 2), ch=.008)
        for i in range(1, nz): self.box((w, .046, .045), M @ T(0, -.060, h * i / nz), ch=.008)
        if shutters:
            for s in (-1, 1):
                X = M @ T(s * (w / 2 + .09 + w * .27), -.055, h / 2)
                self.box((w * .50, .05, h + .02), X, 'teal', .012)
                for k in (-1, 1): self.box((w * .46, .03, .07), X @ T(0, -.031, k * h * .3), 'teal', .008)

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
        n = 7
        for sgn in (-1, 1):
            for i in range(4): self.block((.30 if i % 2 else .23, .30, s / 4 - .015), M @ T(sgn * (r + (.13 if i % 2 else .10)), -.04, s / 4 * (i + .5)))
        for i in range(n):
            a = pi * (i + .5) / n
            self.block((.235, .32, .25 if i != n // 2 else .32), M @ T((r + .10) * cos(a), -.05, s + (w * .36 + .10) * sin(a)) @ T(ry=pi / 2 - a))
        for i in range(2):
            self.box((w + .62 - i * .3, .72 - i * .34, .17), M @ T(0, -.32 + i * .16, -z + .07 + i * .17), 'stone', .04)

    def lamp(self, W, x, z):
        M = W @ T(x, -.03, z)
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


def swoop_roof(k, R, a, b, M, sides=(1, -1), sag=.045, caps=True):
    """Roof from a to b along local x; slopes fall along +y and -y."""
    nd, nx = 8, 6
    ds = [R.S * (i / nd) ** 1.12 for i in range(nd + 1)]
    dip = lambda i, d: -sag * sin(pi * i / nx) * (1 - .35 * d / R.S)
    for s in sides:
        verts, faces, uvs = [], [], []
        arc = [0]
        for p, q in zip(ds, ds[1:]): arc.append(arc[-1] + math.dist((p, R.z(p)), (q, R.z(q))))
        for i in range(nx + 1):
            x = a + (b - a) * i / nx
            for d in ds:
                verts.append((x, s * d, R.z(d) + dip(i, d)))
            for d in ds:
                y, z = R.above(d, R.th); verts.append((x, s * y, z + dip(i, d)))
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
        k.add('roof', verts, faces, uvs, M)
        for x, o in ((a, -1), (b, 1)):                                 # curved bargeboards, one plank each
            vs, fs, us = [], [], []
            for j, d in enumerate(ds):
                y1, z1 = R.above(d, R.th + .05); y0, z0 = R.above(d, -.17)
                if j == nd: y1 += .05; y0 += .05
                for dx in (-.03, .09): vs += [(x + o * dx, s * max(0, y0), z0), (x + o * dx, s * y1, z1)]
            for j in range(nd):
                p = j * 4; u = arc[j] / 2; v = arc[j + 1] / 2; c = 3.5 / 8; e = .085 / 1
                for f in ((0, 1, 5, 4), (2, 6, 7, 3), (1, 3, 7, 5), (0, 4, 6, 2)):
                    fs.append(tuple(p + t for t in f))
                    us.append([((v if t > 3 else u), c + (e * .5 if t % 2 else -e * .5)) for t in f])
            fs += [(0, 2, 3, 1), (nd * 4, nd * 4 + 1, nd * 4 + 3, nd * 4 + 2)]; us += [[(0, .4), (.05, .4), (.05, .47), (0, .47)]] * 2
            k.add('timber', vs, fs, us, M)
    if caps:
        n = max(3, round((b - a) / .42)); L = (b - a) / n
        top = R.z(0) + R.th * 1.35
        for i in range(n):
            f = (i + .5) / n
            sec = [(-.19, -.17), (-.12, .03), (0, .09), (.12, .03), (.19, -.17), (0, -.06)]
            A = L * .54
            vs = [(sx * A, y * g, z * g + (.02 if sx > 0 else 0)) for sx, g in ((-1, 1.0), (1, 1.12)) for y, z in sec]
            fs = [(j, (j + 1) % 6, 6 + (j + 1) % 6, 6 + j) for j in range(6)] + [tuple(range(6)), tuple(range(11, 5, -1))]
            tile = ((i * 3) % 8 / 8 + .06, (i * 5) % 8 / 8 + .065)
            us = [[(tile[0] + vs[t][0] * .10, tile[1] + vs[t][1] * .18) for t in fc] for fc in fs]
            k.add('roof', vs, fs, us, M @ T(a + (b - a) * f, 0, top - sag * sin(pi * f)))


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
        k.box((r * 1.7, .24, z), B @ T(0, L * t, -z / 2 - r * .45), 'stone', .04)
    k.lathe([(.13, 0), (.13, .05), (.10, .07), (.0005, .07)], B @ T(0, -L / 2 - .08, .02, rx=pi / 2), 'iron', 10, False)
    return B @ Vector((0, 0, r))


# ------------------------------------------------------------------ 1. the wood workshop
def workshop():
    """Bring your logs: a long low timber hall, a log tray under the hatch, and a steam saw in the lean-to."""
    k = Kit(21, lean=1.75)
    x0, x1, y0, y1, base, top = -3.0, 1.15, -1.75, 1.75, .45, 2.55
    k.plinth(x0, y0, x1, y1, base)
    k.plinth(x1 + .10, -1.55, 3.0, 1.35, .16, .06)
    F = walls(x0, y0, x1, y1)
    R = Swoop(1.75, .62, top, 2.35)
    for side, (W, L) in F.items():
        h = L / 2
        if side in ('left', 'right'): W = W @ T(0, -.006, .006)
        k.box((L - .2, .10, top - base - .1), W @ T(0, .15, (top + base) / 2), 'dark', 0)
        front = side == 'front'
        spans = [(-h, h)] if not front else [(-h, -h + .28), (-h + 2.28, h)]
        for a, b in spans:                                             # boards, standing up
            k.prism([(a, base), (b, base), (b, top), (a, top)], .10, W @ T(0, -.02), 'boards', 'up')
        k.box((L + .16, .24, .20), W @ T(0, .0, base + .09))            # sill beam and top plate
        k.box((L + .16, .22, .20), W @ T(0, .01, top - .13))
        for x in (-h + .02, h - .02): k.box((.24, .24, top - base - .06), W @ T(x, .0, (top + base) / 2 - .03))
        if side in ('left', 'right'):
            gable(k, R, 1.75, top - .02, W @ T(0, -.0), 'plaster')
            k.box((2 * R.at(top + .17), .20, .17), W @ T(0, -.05, top + .08))
            for s in (-1, 1): k.beam(W @ Vector((s * .95, -.06, top + .16)), W @ Vector((s * .10, -.06, R.z(.55) - .02)), .15, .12, out=W.to_3x3() @ Vector((0, -1, 0)))
            k.box((.17, .13, R.z(0) - top - .15), W @ T(0, -.045, (R.z(0) + top) / 2 + .05)) if side == 'right' else None
    front, back, left, right = (F[n][0] for n in ('front', 'back', 'left', 'right'))
    # hatch where the wood goes in: open bay, counter, roller tray
    cx = -h_front(F) + 1.28
    for s in (-1, 1): k.box((.20, .22, top - base - .2), front @ T(cx + s * 1.05, -.03, (top + base) / 2))
    k.box((1.95, .30, .13), front @ T(cx, -.08, 1.02), 'boards', .03)
    k.box((1.95, .08, .56), front @ T(cx, -.0, .72), 'boards', .0)
    for s in (-1, 1): k.beam(front @ Vector((cx + s * .95, -.06, top - .62)), front @ Vector((cx + s * .52, -.06, top - .20)), .13, .12)
    for i, z in enumerate((1.45, 1.45, 1.75)):                           # cut boards waiting inside
        k.box((1.5 - i * .2, .10, .16), front @ T(cx + (i - 1) * .1, .0, 1.155 + i * .155), 'boards', .02)
    tx = cx + F['front'][0].translation.x
    for s in (-1, 1):
        k.box((.13, 1.0, .18), T(tx + s * .90, y0 - .72, .66)); k.box((.15, .15, .62), T(tx + s * .90, y0 - 1.08, .29))
    for i in range(4):
        k.cyl(.085, 1.72, T(tx - .86, y0 - .38 - i * .24, .66, ry=pi / 2), 'steel', 10)
    k.box((1.95, .12, .13), T(tx, y0 - 1.24, .69))
    k.hook('drop', (tx, y0 - .74, .76))
    # sign: a sawn round with three log ends
    k.plumb = 2.6
    sx, sy = tx, y0 - .60
    for s in (-1, 1): k.box((.07, .60, .07), T(sx + s * .52, y0 - .34, 2.23), 'iron', .015)
    for s in (-1, 1): k.box((.035, .035, .12), T(sx + s * .52, sy, 2.18), 'iron', .005)
    k.box((1.55, .09, .56), T(sx, sy, 1.84), 'teal', .03)
    for z in (1.56, 2.12): k.box((1.66, .12, .08), T(sx, sy, z), 'brass', .015)
    for dx, dz in ((-.15, -.10), (.15, -.10), (0, .14)):
        for o in (0, pi): k.lathe([(.145, 0), (.145, .10), (.115, .10), (.115, .085), (.0005, .085)], T(sx + dx, sy, 1.83 + dz, rz=o) @ T(rx=pi / 2), 'endgrain', 10, False)
    k.plumb = None
    k.door(front, F['front'][1] / 2 - .92, base, .94, 1.74)
    k.lamp(front, F['front'][1] / 2 - .20, 2.02)
    k.window(back, -1.05, 1.15, .80, .85); k.window(back, 1.05, 1.15, .80, .85)
    k.window(left, 0, 1.15, 1.0, .85, 3, 2)
    k.porthole(left, 0, top + .78, .27)
    # crane under the ridge on the left gable, a log on the hook
    rz = R.z(0) - .22
    k.beam((x0 + .3, 0, rz), (x0 - 1.12, 0, rz), .20, .20, out=(0, 0, 1))
    k.beam((x0 - .02, 0, rz - .62), (x0 - .68, 0, rz - .08), .13, .13, out=(0, 1, 0))
    k.plumb = rz
    hx = x0 - .92
    for s in (-1, 1): k.box((.16, .035, .30), T(hx, s * .06, rz - .22), 'iron', .01)
    k.cyl(.12, .10, T(hx, .05, rz - .26, rx=pi / 2), 'brass', 10)
    k.cyl(.022, .95, T(hx, 0, rz - 1.28), 'rope', 6)
    for s in (-1, 1): k.pipe([(hx, 0, rz - 1.26), (hx, s * .42, rz - 1.62)], .02, 'rope', 6)
    for s in (-1, 1): k.lathe([(.15, -.03), (.185, -.03), (.185, .03), (.15, .03)], T(hx, s * .42, rz - 1.78, rx=pi / 2), 'rope', 9, False)
    k.log((hx, -.75, rz - 1.78), (hx, .75, rz - 1.78), .165)
    k.plumb = None
    # wood stacked against the left wall between two posts
    for y in (-1.45, 1.45):
        k.box((.12, .12, 1.0), T(x0 - .50, y, .42))
    for row, n in enumerate((9, 8, 7)):
        for i in range(n):
            r = .138 + k.rnd.uniform(-.006, .008)
            y = (i - (n - 1) / 2) * .264
            k.log((x0 - .72 + k.rnd.uniform(-.04, .04), y, .13 + row * .222), (x0 - .13, y, .13 + row * .222), r)
    # lean-to with the steam saw
    lx, ty0, ty1 = 2.88, -1.45, 1.25
    for y in (ty0, ty1):
        k.box((.20, .20, 1.50), T(lx, y, .90)); k.block((.36, .36, .22), T(lx, y, .22))
        k.beam((lx, y, 1.26), (lx - .46, y, 1.76), .12, .12)
    k.box((.20, ty1 - ty0 + .60, .18), T(lx, (ty0 + ty1) / 2, 1.72))
    for i in range(5):
        y = ty0 - .05 + (ty1 - ty0 + .1) * i / 4
        k.beam((x1 - .02, y, 2.24), (lx + .30, y, 1.78), .11, .13, out=(0, 0, 1))
    lean_roof(k, x1 + .02, lx + .46, ty0 - .22, ty1 + .30, 2.42, 1.80)
    k.box((.95, 1.9, .10), T(1.98, -.35, .92), 'boards', .02)            # saw table
    for sx_ in (-1, 1):
        for y in (-1.18, .48): k.box((.13, .13, .74), T(1.98 + sx_ * .38, y, .52))
    k.box((.80, 1.7, .10), T(1.98, -.35, .42))
    k.moving('saw', (2.22, -.45, 1.0))
    blade(k, T(2.22, -.45, 1.0, rz=pi / 2), .50)
    k.moving('shell', (0, 0, 0)); k.pivots['shell'] = Vector()
    k.log((1.90, -1.15, 1.12), (1.90, .30, 1.12), .16)
    # steam engine: boiler, stack through the lean-to roof edge, pipe to the cylinder, flywheel on the saw shaft
    top_ = boiler(k, 2.12, 1.86, .74, 1.15, .36, 'x')
    k.pipe([(2.45, 1.86, 1.02), (2.45, 1.86, 3.05)], .115, 'iron', 10)
    k.lathe([(.13, 0), (.13, .05), (.21, .20), (.21, .27), (.13, .27)], T(2.45, 1.86, 3.02), 'copper', 10)
    k.hook('steam', (2.45, 1.86, 3.35))
    k.pipe([(1.85, 1.86, 1.05), (1.85, 1.86, 1.42), (1.85, 1.02, 1.42), (1.85, 1.02, .98)], .055)
    k.cyl(.13, .34, T(1.85, 1.02, .70), 'brass', 10)
    k.box((.36, .36, .56), T(1.85, 1.02, .42), 'stone', .04)
    k.lathe([(.12, 0), (.12, .05), (.09, .06), (.0005, .06)], T(1.85, 1.80, 1.44, rx=pi / 2) @ T(0, .16, -.09), 'brass', 10, False)
    k.cyl(.04, .90, T(1.36, -.45, 1.0, ry=pi / 2), 'steel', 8)
    k.moving('flywheel', (1.45, -.45, 1.0))
    k.wheel(.40, .09, T(1.50, -.45, 1.0, rz=pi / 2))
    k.moving('shell', (0, 0, 0)); k.pivots['shell'] = Vector()
    k.chimney(.35, .75, 3.0, 5.15)
    swoop_roof(k, R, x0 - .42, x1 + .34, Matrix())
    k.hook('serve', (tx, y0 - 1.9, 0)); k.hook('door', (F['front'][1] / 2 - .92 + (x0 + x1) / 2, y0, 0))
    return k


def h_front(F): return F['front'][1] / 2


def blade(k, M, r):
    pts = []
    for i in range(20):
        a = 2 * pi * i / 20
        pts += [(r * sin(a), r * cos(a)), (r * .86 * sin(a + .06), r * .86 * cos(a + .06))]
    k.prism(pts, .03, M @ T(0, -.015), 'steel')
    k.cyl(.12, .08, M @ T(0, .04, 0, rx=pi / 2), 'brass', 10)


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
    """Tall and narrow with a jettied upper floor. The joke: a clockwork sign, turned by a steam engine on the side wall."""
    k = Kit(34, lean=2.0, ground=.4)
    X, y0, y1, base, mid = 2.05, -1.75, 1.75, .40, 2.62
    jy0, jy1, top = y0 - .32, y1 + .02, 3.62
    k.plinth(-X, y0, X, y1, base)
    F = walls(-X, y0, X, y1)
    for side, (W, L) in F.items():                                     # ground floor: plaster between stone corners
        k.box((L, .16, mid - base), W @ T(0, .08, (mid + base) / 2), 'plaster', 0)
    for sx in (-1, 1):
        for y, sy in ((y0, -1), (y1, 1)): k.quoins(sx * X, y, sx, sy, base, mid - .10)
    front, right, back, left = (F[n][0] for n in ('front', 'right', 'back', 'left'))
    for i in range(8):                                                 # joists carry the upper floor, front and back
        x = -X + .12 + (2 * X - .24) * i / 7
        k.box((.15, jy1 - jy0 + .20, .17), T(x, (jy0 + jy1) / 2, mid - .06))
    U = walls(-X - .06, jy0, X + .06, jy1)
    R = Swoop(X + .06, .55, top, 2.45)
    for side, (W, L) in U.items():                                     # upper floor: timber frame
        if side in ('left', 'right'): W = W @ T(0, -.006, .006)
        h = L / 2; out = W.to_3x3() @ Vector((0, -1, 0))
        k.prism([(-h, mid + .04), (h, mid + .04), (h, top), (-h, top)], .12, W @ T(0, .02), 'boards' , 'up')
        k.box((L + .19, .24, .20), W @ T(0, .02, mid + .10)); k.box((L + .19, .22, .18), W @ T(0, .02, top - .12))
        for x in (-h + .04, h - .04): k.box((.22, .22, top - mid - .06), W @ T(x, .015, (top + mid) / 2 - .03))
        if side in ('front', 'back'):
            gable(k, R, X + .06, top - .02, W @ T(0, .02), 'plaster')
            k.box((2 * R.at(top + .16), .20, .16), W @ T(0, -.02, top + .07))
            for s in (-1, 1):
                k.beam(W @ Vector((s * 1.35, -.03, top + .15)), W @ Vector((s * .95, -.03, R.z(1.0) - .03)), .14, .12, out=out)
            if side == 'back': k.window(W, 0, top + .42, .70, .85)
        else:
            for s in (-1, 1): k.beam(W @ Vector((s * (h - .15), -.02, mid + .2)), W @ Vector((s * (h - .72), -.02, top - .18)), .14, .12, out=out)
            k.box((.16, .16, top - mid - .3), W @ T(0, .0, (top + mid) / 2))
            for x in (-.62, .62): k.window(W, x, mid + .30, .52, .50, 2, 2)
    # front: door left, wide shop window right with a counter and a little tiled awning
    k.door(front, -1.12, base, .96, 1.98)
    k.window(front, .72, 1.05, 1.62, 1.05, 4, 2)
    k.box((1.95, .46, .10), front @ T(.72, -.30, .98), 'boards', .025)
    for s in (-1, 1): k.beam(front @ Vector((.72 + s * .78, -.03, .55)), front @ Vector((.72 + s * .78, -.44, .92)), .11, .11, out=(1, 0, 0))
    # tools for sale on the counter and in the window
    c = front @ T(.72, 0, 1.03)
    hammer(k, c @ T(-.62, -.36, .04, rz=.5) @ T(ry=pi / 2), .40)
    axe(k, c @ T(-.42, -.045, .42), .62); saw_tool(k, c @ T(.02, -.075, .62), .5); wrench(k, c @ T(.50, -.075, .22), .60, 'steel')
    k.lathe([(.0005, 0), (.12, 0), (.13, .15), (.115, .15), (.11, .03), (.0005, .03)], c @ T(.45, -.36, -.008), 'copper', 10, False)
    k.box((.26, .18, .14), c @ T(.05, -.38, .07), 'teal', .02)
    awning(k, front, .72, 2.36, 2.15, .62)
    k.lamp(front, -.32, 1.98)
    k.window(left, 0, 1.0, .95, .90, 3, 2, True)
    k.window(back, -.90, 1.0, .66, .90, 2, 2, True); k.window(back, .90, 1.0, .66, .90, 2, 2, True)
    # clockwork sign on the gable: crossed hammer and wrench in front of a turning gear
    sy, sz = jy0, top + .92
    k.cyl(.09, .62, T(0, sy + .05, sz, rx=pi / 2), 'iron', 10)
    k.beam((0, sy - .02, sz - .70), (0, sy - .46, sz - .10), .12, .12, out=(1, 0, 0))
    k.box((.20, .56, .16), T(0, sy - .25, sz - .02), 'timber', .03)
    sy -= .44
    k.moving('gear', (0, sy - .12, sz)); k.gear(.80, 12, .10, T(0, sy - .17, sz), 'copper', .74)
    k.lathe([(.0005, .0), (.60, 0), (.60, .04), (.0005, .04)], T(0, sy - .17, sz, rx=pi / 2), 'teal', 16, False)
    k.moving('pinion', (0, 0, 0))
    d = .80 * .935 + .40 * .935; an = radians(-24)
    px, pz = d * cos(an), sz + d * sin(an)
    k.pivots['pinion'] = k.sheared(Vector((px, sy - .12, pz)))
    k.gear(.40, 6, .10, T(px, sy - .17, pz), 'brass', .5)
    k.moving('shell', (0, 0, 0)); k.pivots['shell'] = Vector()
    k.cyl(.05, .62, T(px, sy + .46, pz, rx=pi / 2), 'iron', 8)
    hammer(k, T(0, sy - .30, sz) @ T(ry=radians(42)) @ T(0, 0, -.80), 1.62)
    wrench(k, T(0, sy - .42, sz) @ T(ry=radians(-42)) @ T(0, 0, -.80), 1.62, 'steel')
    k.lathe([(.12, 0), (.12, .30), (.08, .34), (.0005, .34)], T(0, sy - .16, sz, rx=pi / 2), 'brass', 10, False)
    # steam engine on the right wall; its shaft runs up into the attic and turns the pinion
    ex = X + .62
    boiler(k, ex, .55, .72, 1.25, .35)
    k.pipe([(ex, .92, 1.0), (ex, .92, 2.15), (X + .02, .92, 2.15)], .06)
    k.pipe([(ex, .20, 1.0), (ex, .20, 1.62)], .10, 'iron', 10)
    k.lathe([(.11, 0), (.11, .04), (.18, .16), (.18, .22), (.11, .22)], T(ex, .20, 1.60), 'copper', 10)
    k.hook('steam', (ex, .20, 1.9))
    k.lathe([(.13, 0), (.13, .05), (.10, .06), (.0005, .06)], T(ex, .92, 1.55, rx=pi / 2) @ T(0, 0, .05), 'brass', 10, False)
    k.box((.40, .46, .62), T(ex, -.62, .30), 'stone', .04)
    k.cyl(.14, .36, T(ex, -.44, .74, rx=pi / 2), 'brass', 10)
    k.pipe([(ex, -.02, .80), (ex, -.44, .80)], .045)
    k.cyl(.04, .62, T(X - .05, -.95, .80, ry=pi / 2), 'steel', 8)
    k.box((.10, .55, .05), T(ex + .0, -.98, .80), 'steel', .01)
    k.box((.32, .22, .66), T(X + .24, -.95, .33), 'stone', .04)
    k.moving('flywheel', (ex - .10, -.95, .80)); k.wheel(.46, .08, T(ex - .06, -.95, .80, rz=pi / 2))
    k.moving('shell', (0, 0, 0)); k.pivots['shell'] = Vector()
    # goods outside: a barrel of handles by the corner, a crate
    bx, by = -X - .50, -1.35
    k.barrel(bx, by, 0, .30, .72)
    for a, t, l in ((.3, .16, .62), (2.4, .14, .70), (4.4, .18, .58)):
        k.box((.05, .05, l + .35), T(bx + .12 * cos(a), by + .12 * sin(a), .72 + l / 2 - .12, rx=-t * sin(a), ry=t * cos(a)), 'boards', .01)
    shovel(k, T(bx - .02, by + .05, .5, ry=-.10), 1.05)
    k.box((.52, .52, .46), T(-X - .48, -.55, .23, rz=.12), 'boards', .02)
    for s in (-1, 1):
        for zz in (.07, .39): k.box((.58, .05, .08), T(-X - .48, -.55, zz, rz=.12) @ T(0, s * .265), ch=.01)
    k.chimney(-1.15, .95, 3.9, 5.75)
    swoop_roof(k, R, -jy1 - .36, -jy0 + .42, T(rz=-pi / 2))
    k.hook('serve', (.72, y0 - 1.25, 0)); k.hook('door', (-1.12, y0, 0))
    return k


def awning(k, W, x, z, w, d):
    M = W @ T(x, -.02, z)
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


BUILD = {'workshop': workshop, 'toolshop': toolshop}


# ------------------------------------------------------------------ into Blender
def materials(mode):
    """clay: grey. paint: the full maps. plain: name and tint only, the game adds the shared maps."""
    out, clay = {}, mode == 'clay'
    for name, (tex, tint) in MATS.items():
        m = bpy.data.materials.new(name); m.use_nodes = True
        nt = m.node_tree; b = nt.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = (*tint, 1); b.inputs['Roughness'].default_value = .8
        if name == 'glow':
            b.inputs['Emission Color'].default_value = (1, .50, .14, 1); b.inputs['Emission Strength'].default_value = .4 if clay else 2.0
        if clay:
            b.inputs['Base Color'].default_value = (.55, .53, .50, 1) if name not in ('dark',) else (.12, .12, .12, 1)
            b.inputs['Emission Strength'].default_value = 0
        elif tex and mode == 'paint':
            img = lambda kind: nt.nodes.new('ShaderNodeTexImage')
            c, o, n = img(0), img(1), img(2)
            for node, kind in ((c, 'color'), (o, 'orm'), (n, 'normal')):
                node.image = bpy.data.images.load(os.path.join(TEX, f'{tex}_{kind}.png'), check_existing=True)
                if kind != 'color': node.image.colorspace_settings.name = 'Non-Color'
            mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
            mix.inputs['Factor'].default_value = 1
            rgba = [s for s in mix.inputs if s.type == 'RGBA']
            nt.links.new(c.outputs[0], rgba[0]); rgba[1].default_value = (*tint, 1)
            nt.links.new([s for s in mix.outputs if s.type == 'RGBA'][0], b.inputs['Base Color'])
            sep = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(o.outputs[0], sep.inputs[0])
            nt.links.new(sep.outputs[1], b.inputs['Roughness']); nt.links.new(sep.outputs[2], b.inputs['Metallic'])
            nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(n.outputs[0], nm.inputs['Color']); nt.links.new(nm.outputs[0], b.inputs['Normal'])
        out[name] = m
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
            bmesh.ops.recalc_face_normals(bm, faces=new)
        me = bpy.data.meshes.new(f'{name}_{node}'); bm.to_mesh(me); bm.free()
        for m in used: me.materials.append(mats[m])
        o = bpy.data.objects.new(node if node != 'shell' else name + '_shell', me); o.location = piv
        bpy.context.collection.objects.link(o); o.parent = root
        bpy.context.view_layer.objects.active = o
        me.shade_smooth() if hasattr(me, 'shade_smooth') else None
        me.set_sharp_from_angle(angle=radians(35))
    for h, p in k.hooks.items():
        e = bpy.data.objects.new('hook_' + h, None); e.location = p; e.parent = root; bpy.context.collection.objects.link(e)
    return root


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
    todo = list(seen)
    while todo:
        i = todo.pop()
        for j in range(len(trees)):
            if j in seen or any(boxes[i][0][t] > boxes[j][1][t] or boxes[j][0][t] > boxes[i][1][t] for t in range(3)): continue
            inside = all(boxes[i][0][t] <= boxes[j][0][t] and boxes[j][1][t] <= boxes[i][1][t] for t in range(3)) and k.parts[j][1] == 'endgrain'
            if inside or trees[i].overlap(trees[j]): seen.add(j); todo.append(j)
    return [(k.parts[i][1], tuple(round(t, 2) for t in (sum(k.parts[i][2], Vector()) / len(k.parts[i][2])))) for i in range(len(trees)) if i not in seen and k.parts[i][1] != 'endgrain']


LAMPS = {'workshop': [((1.0, -2.35, 1.75), 22), ((-1.7, -1.2, 1.9), 14)], 'toolshop': [((-.30, -2.35, 1.65), 22), ((.8, -2.5, 1.7), 14)]}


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


VIEWS = {'hero': (-30, 14, 13.5), 'right': (42, 16, 13.5), 'back': (150, 18, 13.5), 'left': (-125, 18, 13.5), 'top': (-25, 58, 14), 'front': (0, 8, 13.5), 'corner': (-20, 6, 4.5), 'saw': (55, 10, 6.5)}

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--export', action='store_true'); ap.add_argument('--blend', action='store_true')
    ap.add_argument('--shots', choices=['clay', 'paint']); ap.add_argument('--views', default=','.join(VIEWS))
    ap.add_argument('--only', default=','.join(BUILD)); ap.add_argument('--size', type=int, default=560); ap.add_argument('--out', default='/tmp/shops')
    a = ap.parse_args(sys.argv[1:])
    os.makedirs(a.out, exist_ok=True)
    for name in a.only.split(','):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        k = BUILD[name](); bad = settle(k)
        root = to_blender(k, name, materials('clay' if a.shots == 'clay' else 'plain' if a.export else 'paint'))
        loose = floating(k)
        by = {}
        for _, m, _, fs in k.parts: by[m] = by.get(m, 0) + sum(len(f) - 2 for f, _ in fs)
        print(sorted(by.items(), key=lambda t: -t[1]))
        print(name, 'triangles', tris(root), 'flicker', len(bad), [b[:3] for b in bad[:14]], 'floating', len(loose), loose[:14], flush=True)
        if a.export:
            out = os.path.join(ROOT, 'site', 'assets', 'shops'); os.makedirs(out, exist_ok=True)
            bpy.ops.export_scene.gltf(filepath=os.path.join(out, name + '.glb'), export_format='GLB', export_yup=True,
                                      export_image_format='NONE', export_apply=True)
        if a.shots:
            stage(a.shots == 'clay', LAMPS[name])
            for v in a.views.split(','):
                shot(f'{a.out}/{name}_{a.shots}_{v}.png', (-2, -1.8, .9) if v == 'corner' else (2, -.6, 1.1) if v == 'saw' else (0, 0, 2.3 if name == 'workshop' else 2.6), *VIEWS[v], (a.size, a.size))
        if a.blend:
            for im in bpy.data.images:
                if im.filepath: im.pack()
            bpy.context.scene.render.engine = 'BLENDER_EEVEE'             # quick to look around in
            views = [s for sc in bpy.data.screens for ar in sc.areas for s in ar.spaces if s.type == 'VIEW_3D']
            for v in views: v.shading.type = 'RENDERED'; v.overlay.show_relationship_lines = False
            print('3D views set to Rendered:', len(views))
            bpy.ops.wm.save_as_mainfile(filepath=os.path.join(a.out, name + '.blend'), compress=True)
