"""Wild flowers and the patches they grow in.

python3 tools/flowers.py --export                      writes site/assets/flowers/flowers.json for the game (site/flowers.js)
python3 tools/flowers.py --shots kinds,patches --out /tmp/flowers      check renders
python3 tools/flowers.py --blend --out /tmp/flowers    flowers.blend: every patch, marked as assets

A patch is never a circle: it follows a bent line, is wide in places and thin in others, breaks open, and loses
single flowers at its edge. Every kind grows in its own drifts inside it, tall ones in the thick of it.
The numbers here are the only source: the game turns, mirrors and drapes these same patches.
"""
import argparse
import json
import os
import random
import sys
from math import cos, exp, hypot, pi, sin

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
VARIANTS = 3                                              # different clumps of every kind
C = {                                                     # sRGB, from the palette in style/STYLE.md, a little deeper towards the heart
    'root': '#2f5a22', 'leaf': '#4f8a30', 'tip': '#8fb548', 'grass': '#6f9f3a', 'straw': '#b9bd62',
    'white': '#fbf5e6', 'cream': '#e6dcc0', 'yolk': '#eaa91f', 'yolk_dark': '#b8741a', 'butter': '#f7d23c', 'butter_deep': '#e09a1c',
    'red': '#e2543f', 'red_deep': '#a82a2a', 'soot': '#33222c', 'pink': '#efa6c4', 'pink_deep': '#c95f92', 'blush': '#fae0e6',
    'violet': '#9a63cc', 'violet_deep': '#5e3a9c', 'lilac': '#c7a3e6', 'blue': '#7d8fe0', 'blue_deep': '#4d54b4',
    'coral': '#f0785a', 'orange': '#f29a2e'}
C = {k: tuple(int(v[i:i + 2], 16) / 255 for i in (1, 3, 5)) for k, v in C.items()}
UP = Vector((0, 0, 1))


def mix(a, b, t): return tuple(x + (y - x) * t for x, y in zip(a, b))


class Clump:
    """One small plant: triangles with a colour and a bend (0 at the root, 1 at the top) at every corner."""
    def __init__(self, seed, far):
        self.r = random.Random(seed); self.far = far
        self.v, self.c, self.b, self.f = [], [], [], []

    def add(self, verts, faces):                          # verts: (point, colour, bend)
        o = len(self.v); tone = 1 + self.r.uniform(-.06, .06)
        for p, c, b in verts:
            self.v.append(Vector(p)); self.c.append(tuple(min(1, x * tone) for x in c)); self.b.append(b)
        self.f += [tuple(i + o for i in f) for f in faces]

    def blade(self, foot, d, length, width, lean, col, tip, top=1.0):
        """A leaf or blade: rises, then arches over. d is the direction it leans."""
        side = Vector((-d.y, d.x, 0)) * width; mid = foot + d * length * lean * .35 + UP * length * .62; end = foot + d * length * lean + UP * length * (1 - lean * .35)
        if self.far: return self.add([(foot - side, C['root'], 0), (foot + side, C['root'], 0), (end, tip, top)], [(0, 1, 2)])
        self.add([(foot - side * .5, C['root'], 0), (foot + side * .5, C['root'], 0), (mid + side, col, top * .45), (mid - side, col, top * .45), (end, tip, top)], [(0, 1, 2), (0, 2, 3), (3, 2, 4)])

    def leaves(self, n, size, width, lean, col='leaf', tip='tip', spread=.10):
        a0 = self.r.uniform(0, 6.28)
        for i in range(max(3, n // 2) if self.far else n):
            a = a0 + 2 * pi * i / n * (2 if self.far else 1) + self.r.uniform(-.4, .4); d = Vector((cos(a), sin(a), 0)); L = size * self.r.uniform(.65, 1.15)
            self.blade(d * self.r.uniform(.02, spread) - UP * .04, d, L, width * (1.6 if self.far else 1), lean * self.r.uniform(.6, 1.2), C[col], C[tip], min(1, L * 1.6))

    def stem(self, foot, top, w=.009):
        """A slightly bent stem; returns the way its end points."""
        bow = Vector((self.r.uniform(-1, 1), self.r.uniform(-1, 1), 0)) * .05 * (top - foot).length
        mid = (foot + top) / 2 + bow; a = self.r.uniform(0, pi); s = Vector((cos(a), sin(a), 0)) * w
        if self.far: self.add([(foot - s * 1.5, C['root'], 0), (foot + s * 1.5, C['root'], 0), (top, C['leaf'], 1)], [(0, 1, 2)])
        else: self.add([(foot - s, C['root'], 0), (foot + s, C['root'], 0), (mid + s, C['leaf'], .4), (mid - s, C['leaf'], .4), (top + s * .7, C['leaf'], 1), (top - s * .7, C['leaf'], 1)], [(0, 1, 2), (0, 2, 3), (3, 2, 4), (3, 4, 5)])
        return (top - mid).normalized()

    def face(self, at, d, tilt):
        """A frame for a bloom at the end of a stem, nodding a little."""
        n = (d + Vector((self.r.uniform(-1, 1), self.r.uniform(-1, 1), 0)) * tilt).normalized()
        return Matrix.Translation(at) @ n.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Rotation(self.r.uniform(0, 6.28), 4, 'Z')

    def bloom(self, M, n, r, width, cup, heart, edge, eye=None, eye_r=.3, blunt=False):
        """Petals round a small raised eye. cup lifts the petal tips, blunt petals end wide instead of in a point."""
        if self.far:                                      # a five-sided cup, the colour carries it
            k = 5; vs = [(M @ Vector((0, 0, 0)), C[eye] if eye else C[heart], 1)] + [(M @ Vector((r * .92 * cos(2 * pi * i / k), r * .92 * sin(2 * pi * i / k), r * cup)), C[edge], 1) for i in range(k)]
            return self.add(vs, [(0, 1 + i, 1 + (i + 1) % k) for i in range(k)])
        for i in range(n):
            a = 2 * pi * i / n + self.r.uniform(-.09, .09); L = r * self.r.uniform(.88, 1.08); w = width * r; z = cup * r * self.r.uniform(.8, 1.2)
            R = M @ Matrix.Rotation(a, 4, 'Z'); m = mix(C[heart], C[edge], .65)
            if blunt: self.add([(R @ Vector(p), c, 1) for p, c in (((.0, 0, 0), C[heart]), ((L * .55, -w * .8, z * .55), m), ((L * .94, -w * .62, z), C[edge]), ((L * 1.0, w * .1, z * .86), C[edge]), ((L * .92, w * .66, z), C[edge]), ((L * .55, w * .8, z * .55), m))], [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5)])
            else: self.add([(R @ Vector(p), c, 1) for p, c in (((.0, 0, 0), C[heart]), ((L * .60, -w, z * .55 + .004), m), ((L, 0, z), C[edge]), ((L * .60, w, z * .55 + .004), m))], [(0, 1, 2), (0, 2, 3)])
        if eye:
            e = r * eye_r; k = 6
            self.add([(M @ Vector((0, 0, e * .75)), C[eye], 1)] + [(M @ Vector((e * cos(2 * pi * i / k), e * sin(2 * pi * i / k), e * .12)), mix(C[eye], C['yolk_dark'] if eye == 'yolk' else C[eye], .7), 1) for i in range(k)], [(0, 1 + i, 1 + (i + 1) % k) for i in range(k)])

    def heads(self, n, spread, lo, hi):
        """n stems from the middle of the clump, fanning out; yields the top and direction of each."""
        a0 = self.r.uniform(0, 6.28)
        for i in range(n):
            a = a0 + i * 2.4 + self.r.uniform(-.4, .4); q = spread * ((i + .6) / n) ** .5; h = self.r.uniform(lo, hi) * (1 - .22 * q / spread)
            foot = Vector((cos(a) * q * .55, sin(a) * q * .55, -.04)); top = Vector((cos(a) * q, sin(a) * q, h))
            yield top, self.stem(foot, top), h


def daisy(k):
    k.leaves(8, .17, .024, .9)
    for top, d, h in k.heads(6, .27, .24, .42): k.bloom(k.face(top, d, .45), 10, k.r.uniform(.072, .092), .19, .10, 'cream', 'white', 'yolk', .34)


def buttercup(k):
    k.leaves(7, .20, .017, .6)
    for top, d, h in k.heads(8, .28, .20, .42): k.bloom(k.face(top, d, .5), 5, k.r.uniform(.044, .058), .46, .42, 'butter_deep', 'butter', None, blunt=True)


def poppy(k):
    k.leaves(8, .26, .020, .75, 'grass')
    for i, (top, d, h) in enumerate(k.heads(5, .27, .38, .66)):
        if i == 4 and not k.far:                          # one bud still hanging
            M = Matrix.Translation(top); k.add([(M @ Vector((0, 0, .02)), C['leaf'], 1)] + [(M @ Vector((.022 * cos(j * 1.57), .022 * sin(j * 1.57), -.02)), C['tip'], 1) for j in range(4)] + [(M @ Vector((0, 0, -.065)), C['red'], 1)], [f for j in range(4) for f in ((0, 1 + j, 1 + (j + 1) % 4), (5, 1 + (j + 1) % 4, 1 + j))]); continue
        k.bloom(k.face(top, d, .45), 5, k.r.uniform(.105, .135), .66, .52, 'red_deep', 'red', 'soot', .20, True)


def cosmos(k):
    k.leaves(9, .34, .010, .55)
    for i, (top, d, h) in enumerate(k.heads(5, .29, .46, .82)):
        a, b = (('pink_deep', 'pink'), ('pink', 'blush'), ('pink_deep', 'pink'))[(i + k.kind) % 3]
        k.bloom(k.face(top, d, .6), 8, k.r.uniform(.092, .115), .34, .12, a, b, 'yolk', .22, True)


def spike(k, foot, h, start, r0, colours, n):
    """Lupin: rings of small lipped flowers up a stem, open below, still closed and pale at the top."""
    top = foot + Vector((k.r.uniform(-.05, .05), k.r.uniform(-.05, .05), h)); k.stem(foot, foot.lerp(top, start + .03), .012)      # the flowers hide the rest
    deep, full, pale = (C[x] for x in colours)
    if k.far:
        lo = foot.lerp(top, start); s = [(lo + Vector((cos(j * 2.09), sin(j * 2.09), 0)) * r0, deep, .7) for j in range(3)]
        return k.add(s + [(top + UP * .03, pale, 1), (lo - UP * .01, deep, .7)], [(0, 1, 3), (1, 2, 3), (2, 0, 3)])
    for i in range(n):
        t = i / (n - 1); c = foot.lerp(top, start + (1 - start) * t); r = r0 * (1 - t) ** .7 + .012; m = 5 if t < .7 else 3
        for j in range(m):
            a = 2 * pi * j / m + i * .63 + k.r.uniform(-.15, .15); d = Vector((cos(a), sin(a), 0)); s = Vector((-d.y, d.x, 0)) * r * .55
            col = mix(full, pale, max(0, t * 1.3 - .3)); b = .5 + .5 * t
            k.add([(c + d * .006, deep, b), (c + d * r * .8 - s + UP * .012, col, b), (c + d * r * 1.12 + UP * .040, mix(col, C['white'], .22), b), (c + d * r * .8 + s + UP * .012, col, b)], [(0, 1, 2), (0, 2, 3)])


def lupin(k):
    cols = (('violet_deep', 'violet', 'lilac'), ('blue_deep', 'violet', 'lilac'), ('pink_deep', 'pink', 'blush'))[k.kind]
    k.leaves(9, .34, .040, .95)
    for i in range(3):
        a = k.r.uniform(0, 1) + i * 2.1; q = .10 + .05 * i
        spike(k, Vector((cos(a) * q, sin(a) * q, -.04)), k.r.uniform(.62, 1.02) * (1 - .12 * i), .42, .072, cols, 9)


def bluebell(k):
    k.leaves(9, .27, .016, .8, 'leaf', 'grass')
    for i in range(5):                                    # arching stems, the bells hang from the outside of the arch
        a = i * 1.26 + k.r.uniform(-.3, .3); d = Vector((cos(a), sin(a), 0)); h = k.r.uniform(.28, .46); foot = d * .04 - UP * .04; s = Vector((-d.y, d.x, 0)) * .007
        pts = [foot, foot + d * .05 + UP * h * .6, foot + d * .13 + UP * h * .95, foot + d * .23 + UP * h * .93]
        if k.far: k.add([(pts[0] - s, C['root'], 0), (pts[0] + s, C['root'], 0), (pts[2], C['leaf'], 1)], [(0, 1, 2)])
        else: k.add([(p + s * e, mix(C['root'], C['leaf'], j / 3), j / 3) for j, p in enumerate(pts) for e in (-1, 1)], [f for j in range(3) for f in ((2 * j, 2 * j + 1, 2 * j + 3), (2 * j, 2 * j + 3, 2 * j + 2))])
        for t in ((.55, 1) if k.far else (.1, .45, .8, 1.1)):
            p = pts[1].lerp(pts[2], t / .5) if t < .5 else pts[2].lerp(pts[3], (t - .5) / .6); p = p + s * k.r.uniform(-3, 3); r, L = (.042, .085) if k.far else (.027, .062); m = 3 if k.far else 4; tilt = d * .02
            k.add([(p, C['blue_deep'], 1)] + [(p + tilt * .5 + Vector((cos(j * 2 * pi / m) * r * .8, sin(j * 2 * pi / m) * r * .8, -L * .5)), C['blue'], 1) for j in range(m)] + ([] if k.far else [(p + tilt + Vector((cos(j * 2 * pi / m) * r * 1.35, sin(j * 2 * pi / m) * r * 1.35, -L)), mix(C['blue'], C['lilac'], .6), 1) for j in range(m)]),
                  [(0, 1 + j, 1 + (j + 1) % m) for j in range(m)] + ([] if k.far else [f for j in range(m) for f in ((1 + j, 1 + m + j, 1 + (j + 1) % m), (1 + (j + 1) % m, 1 + m + j, 1 + m + (j + 1) % m))]))


def grass(k):
    k.leaves(13, .40, .012, .55, 'grass', 'straw' if k.kind == 1 else 'tip', .16)


# ---- spring flowers: only there from March to May (site/spring.js)
def cup(k, M, r, h, heart, edge, rim, n=6, open_=.72):
    """An upright bloom of broad petals that close to a cup: three outside, three inside. open_: how wide the tips stand."""
    if k.far:
        vs = [(M @ Vector((0, 0, -.004)), C[heart], 1)] + [(M @ Vector((r * cos(j * pi / 2), r * sin(j * pi / 2), h * .42)), C[edge], 1) for j in range(4)] + [(M @ Vector((0, 0, h * .96)), C[rim], 1)]
        return k.add(vs, [f for j in range(4) for f in ((0, 1 + j, 1 + (j + 1) % 4), (5, 1 + (j + 1) % 4, 1 + j))])
    for i in range(n):
        inner = i % 2; a = 2 * pi * i / n; R = M @ Matrix.Rotation(a, 4, 'Z'); q = r * (.86 if inner else 1); H = h * k.r.uniform(.92, 1.06) * (.97 if inner else 1); w = r * .62
        pts = [((q * .16, 0, 0), C[heart]), ((q * .92, -w * .86, H * .34), mix(C[heart], C[edge], .7)), ((q * 1.04, 0, H * .36), C[edge]), ((q * .92, w * .86, H * .34), mix(C[heart], C[edge], .7)),
               ((q * .90, -w * .70, H * .72), C[edge]), ((q * .98, 0, H * .74), mix(C[edge], C[rim], .35)), ((q * .90, w * .70, H * .72), C[edge]), ((q * open_, 0, H), C[rim])]
        k.add([(R @ Vector(p), c, 1) for p, c in pts], [(0, 1, 2), (0, 2, 3), (1, 4, 5), (1, 5, 2), (2, 5, 6), (2, 6, 3), (4, 7, 5), (5, 7, 6)])


def tulip(k):
    cols = (('red_deep', 'red', 'coral'), ('butter_deep', 'butter', 'cream'), ('pink_deep', 'pink', 'blush'))[k.kind]
    k.leaves(6, .34, .036, .55, 'leaf', 'tip', .12)
    for top, d, h in k.heads(5, .22, .34, .54): cup(k, k.face(top, d, .14), k.r.uniform(.046, .054), k.r.uniform(.105, .125), *cols)


def daffodil(k):
    k.leaves(8, .36, .017, .38, 'leaf', 'tip', .12)
    pale = k.kind == 1; side = k.r.uniform(0, 6.28)
    for top, d, h in k.heads(5, .22, .34, .50):           # the trumpets look to the side, all roughly the same way, as they do towards the light
        a = side + k.r.uniform(-.8, .8); out = Vector((cos(a), sin(a), .30)).normalized(); M = k.face(top + out * .012, out, .12); r = k.r.uniform(.078, .092)
        k.bloom(M, 6, r, .30, .06, 'butter' if not pale else 'cream', 'butter' if not pale else 'white', None)
        m = 4 if k.far else 7; L = r * .74; a0, b0 = r * .24, r * .40; deep = 'orange' if pale or k.kind == 2 else 'yolk'
        ring = lambda q, z, c: [(M @ Vector((q * cos(2 * pi * j / m), q * sin(2 * pi * j / m), z)), C[c], 1) for j in range(m)]
        k.add(ring(a0, .004, 'butter_deep') + ring(b0, L, deep), [f for j in range(m) for f in ((j, (j + 1) % m, m + (j + 1) % m), (j, m + (j + 1) % m, m + j))])
        k.add(ring(b0 * .94, L * .96, 'orange') + [(M @ Vector((0, 0, L * .30)), C['yolk_dark'], 1)], [(j, (j + 1) % m, m) for j in range(m)])      # looking into it


def crocus(k):
    cols = (('violet_deep', 'violet', 'lilac'), ('cream', 'white', 'white'), ('butter_deep', 'yolk', 'butter'))[k.kind]
    k.leaves(9, .15, .008, .5, 'leaf', 'tip', .12)
    for top, d, h in k.heads(6, .20, .10, .17):
        M = k.face(top, d, .25); cup(k, M, k.r.uniform(.036, .044), k.r.uniform(.075, .092), *cols, open_=1.05)
        if not k.far: k.add([(M @ Vector((.006 * cos(j * 2.09), .006 * sin(j * 2.09), .01)), C['butter_deep'], 1) for j in range(3)] + [(M @ Vector((0, 0, .068)), C['orange'], 1)], [(j, (j + 1) % 3, 3) for j in range(3)])


SPRING = {'tulip': tulip, 'daffodil': daffodil, 'crocus': crocus}
KINDS = {'daisy': daisy, 'buttercup': buttercup, 'poppy': poppy, 'cosmos': cosmos, 'lupin': lupin, 'bluebell': bluebell, 'grass': grass, **SPRING}


def clump(kind, i, far=False):
    k = Clump(f'{kind}{i}', far); k.kind = i; KINDS[kind](k); return k


def posy():
    """The bouquet in your hand: one of each, stems held together at the bottom."""
    k = Clump('posy', False); k.kind = 0; hand = Vector((0, 0, -.16))
    looks = [(5, .075, .66, .52, 'red_deep', 'red', 'soot', .2, True), (10, .062, .19, .1, 'cream', 'white', 'yolk', .34), (8, .070, .34, .12, 'pink_deep', 'pink', 'yolk', .22, True),
             (5, .045, .46, .42, 'butter_deep', 'butter', None, .3, True), (10, .055, .19, .1, 'cream', 'white', 'yolk', .34), (8, .064, .34, .12, 'pink', 'blush', 'yolk', .22, True), (5, .042, .46, .42, 'butter_deep', 'butter', None, .3, True)]
    for i, look in enumerate(looks):
        a = i * 2.4; q = .035 + .035 * i ** .6; top = Vector((cos(a) * q, sin(a) * q, .13 - .012 * i)); d = k.stem(hand, top, .006); k.bloom(k.face(top, (d + Vector((cos(a), sin(a), 0)) * .4).normalized(), .15), *look)
    for i in range(6): a = i * 1.05; k.blade(hand + UP * .05, Vector((cos(a), sin(a), 0)), .22, .022, .5, C['leaf'], C['tip'])
    return k


# ---- patches. line: the way the drift runs, with its half width at each point. kinds: (what, share, where it likes to be: 1 thick of it, 0 edge)
PATCHES = {
    'daisy drift': dict(line=[(-6.5, -1.6, .7), (-3.6, .5, 1.9), (-.6, .3, 1.3), (2.2, -1.5, 2.0), (5.6, -.6, .8)], kinds=[('daisy', 1, .6), ('buttercup', .38, .2)], home='open'),
    'poppy bank': dict(line=[(-5.0, 1.8, .8), (-2.6, .2, 1.7), (.4, -.3, 2.2), (3.0, .9, 1.2), (4.4, 2.9, .6)], kinds=[('poppy', 1, .7), ('daisy', .36, .2)], home='open'),
    'lupin stand': dict(line=[(-3.4, -1.0, .8), (-1.0, .2, 1.9), (1.4, .1, 1.5), (3.2, 1.7, .7)], kinds=[('lupin', 1, .9), ('daisy', .42, .1)], home='open'),
    'bluebell wood': dict(line=[(-4.6, 2.2, .9), (-3.4, -.6, 1.6), (-.6, -2.2, 1.9), (2.6, -1.3, 1.7), (4.2, 1.0, 1.0), (3.4, 3.0, .6)], kinds=[('bluebell', 1, .5)], home='wood'),
    'cosmos corner': dict(line=[(-3.0, 1.6, .9), (-1.0, .1, 1.8), (1.8, -.6, 1.4), (3.9, -2.2, .7)], kinds=[('cosmos', 1, .7), ('buttercup', .36, .1)], home='open'),
    'buttercup trail': dict(line=[(-8.0, .9, .5), (-5.4, -.3, 1.2), (-2.4, .5, .7), (.6, 1.2, 1.4), (3.4, -.1, .6), (6.2, -.9, 1.1), (8.2, -.1, .4)], kinds=[('buttercup', 1, .5), ('daisy', .28, .5)], home='open'),
    'wild mix': dict(line=[(-4.2, -.9, .9), (-1.4, .5, 1.8), (1.2, -.4, 1.2), (3.6, .9, 1.7), (5.4, .1, .6)], kinds=[('poppy', .6, .6), ('daisy', .8, .4), ('cosmos', .55, .7), ('buttercup', .4, .1)], home='open'),
    'small spill': dict(line=[(-1.9, .5, .6), (-.3, -.2, 1.1), (1.7, .6, .6)], kinds=[('daisy', 1, .5), ('poppy', .30, .8)], home='open'),
    'violet spill': dict(line=[(-1.6, -.6, .6), (.1, .2, 1.1), (1.5, -.3, .6)], kinds=[('lupin', .8, .9), ('buttercup', .7, .2)], home='open'),
}

# These have places of their own in the game, so the summer patches (and the numbers friends send for a picked flower) stay as they are.
SPRING_PATCHES = {
    'tulip row': dict(line=[(-3.6, .8, .7), (-1.4, -.3, 1.4), (1.0, .2, 1.1), (3.0, -.7, .6)], kinds=[('tulip', 1, .8), ('crocus', .30, .1)], home='open'),
    'daffodil bank': dict(line=[(-4.6, -1.2, .8), (-2.0, .4, 1.6), (.8, .1, 1.2), (3.4, 1.4, 1.0)], kinds=[('daffodil', 1, .7), ('crocus', .26, .1)], home='open'),
    'crocus lawn': dict(line=[(-3.4, .3, .9), (-.8, -.5, 1.7), (1.8, .5, 1.3), (3.6, .2, .6)], kinds=[('crocus', 1, .5)], home='open'),
    'spring mix': dict(line=[(-3.0, -.8, .8), (-.6, .4, 1.6), (1.8, -.2, 1.3), (3.4, .8, .6)], kinds=[('tulip', .7, .8), ('daffodil', .7, .6), ('crocus', .7, .2)], home='open'),
    'daffodil wood': dict(line=[(-3.6, 1.6, .8), (-1.6, -.4, 1.5), (1.2, -.9, 1.3), (3.2, .8, .8)], kinds=[('daffodil', 1, .6), ('crocus', .5, .2)], home='wood'),
}


def hills(r, size):
    """Smooth random hills about size metres wide, -1 to 1."""
    w = [(r.uniform(0, 6.28), r.uniform(0, 6.28), r.uniform(.6, 1.5) / size * 3.1) for _ in range(6)]
    return lambda x, y: sum(sin((x * cos(a) + y * sin(a)) * f + p) for a, p, f in w) / 2.6


def patch(name):
    """[kind, variant, x, y, scale, turn] for every clump of a patch."""
    P = {**PATCHES, **SPRING_PATCHES}[name]; r = random.Random(name); wob, gaps = hills(r, 1.5), hills(r, 2.4); drift = {k: hills(r, 2.6) for k, _, _ in P['kinds']}
    path = [tuple(a[j] + (b[j] - a[j]) * i / 14 for j in range(3)) for a, b in zip(P['line'], P['line'][1:]) for i in range(15)]
    def depth(x, y):                                      # 1 on the line, 0 at the edge, below 0 outside
        return max(1 - hypot(x - a, y - b) / w for a, b, w in path) + .34 * wob(x, y) - .55 * max(0, gaps(x, y) - .45)
    xs, ys, out, W = [p[0] for p in path], [p[1] for p in path], [], 3
    for _ in range(6000):
        x, y = r.uniform(min(xs) - W, max(xs) + W), r.uniform(min(ys) - W, max(ys) + W); d = depth(x, y)
        if d < 0 and r.random() > .02 * exp(d * 1.3): continue           # a few strays outside
        near = min((hypot(x - o[2], y - o[3]) for o in out), default=9)
        if near < (.41 + .36 * (1 - min(1, max(0, d) * 1.6))) * r.uniform(.85, 1.3): continue
        if d < .16 and d > 0 and r.random() < .35 or r.random() < .17: kind = 'grass'
        else: kind = max(P['kinds'], key=lambda k: 1.1 * drift[k[0]](x, y) + 1.5 * k[1] - 1.1 * abs(k[2] - min(1, max(0, d))) + r.uniform(0, .5))[0]
        out.append([kind, r.randrange(VARIANTS), round(x, 2), round(y, 2), round(r.uniform(.82, 1.18) * (.80 + .26 * min(1, max(0, d) * 1.4)), 2), round(r.uniform(0, 6.28), 2)])
    return out


def export():
    where = os.path.join(HERE, '..', 'site', 'assets', 'flowers'); os.makedirs(where, exist_ok=True)
    def pack(k):                                          # millimetres, sRGB 0-255, bend in percent
        return dict(p=[round(q * 1000) for v in k.v for q in v], c=[round(q * 255) for c in k.c for q in c], b=[round(b * 100) for b in k.b], i=[i for f in k.f for i in f])
    data = dict(kinds={n: [[pack(clump(n, i)), pack(clump(n, i, True))] for i in range(VARIANTS)] for n in KINDS}, posy=pack(posy()),
                patches={n: dict(home=p['home'], clumps=patch(n)) for n, p in PATCHES.items()},
                spring={n: dict(home=p['home'], clumps=patch(n)) for n, p in SPRING_PATCHES.items()})
    f = os.path.join(where, 'flowers.json'); json.dump(data, open(f, 'w'), separators=(',', ':')); print('FLOWERS', os.path.getsize(f) // 1024, 'KB')


def report():
    for n in KINDS: print(f'{n:10} triangles near {[len(clump(n, i).f) for i in range(VARIANTS)]} far {[len(clump(n, i, True).f) for i in range(VARIANTS)]}')
    for n in [*PATCHES, *SPRING_PATCHES]:
        c = patch(n); print(f'{n:16} {len(c):4} clumps, near {sum(len(clump(k[0], k[1]).f) for k in c):6} far {sum(len(clump(k[0], k[1], True).f) for k in c):5} triangles')


# ---- Blender
def lin(c): return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)


def paint():
    m = bpy.data.materials.new('Wild flowers'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'
    nt.links.new(a.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .7; b.inputs['Subsurface Weight'].default_value = .0
    return m


def mesh(name, k, mat):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in k.v], [], k.f); col = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    for i, c in enumerate(k.c): col.data[i].color = (*lin(c), 1)
    me.materials.append(mat); return me


def show(name, at, meshes):
    """A patch as one object at a place."""
    root = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(root); root.location = (*at, 0); root.empty_display_size = .4
    for kind, i, x, y, s, a in patch(name):
        o = bpy.data.objects.new(kind, meshes[kind, i]); bpy.context.collection.objects.link(o); o.parent = root; o.location = (x, y, 0); o.scale = (s,) * 3; o.rotation_euler[2] = a
    return root


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--export', action='store_true'); ap.add_argument('--blend', action='store_true'); ap.add_argument('--shots', default=''); ap.add_argument('--size', type=int, default=900); ap.add_argument('--out', default='/tmp/flowers')
    a = ap.parse_args(); report()
    if a.export: export()
    if not (a.blend or a.shots): return
    sys.path.insert(0, HERE); import shops as S
    os.makedirs(a.out, exist_ok=True)
    def fresh():
        bpy.ops.wm.read_factory_settings(use_empty=True); S.stage(False); mat = paint()
        return {(n, i): mesh(f'{n} {i + 1}', clump(n, i), mat) for n in KINDS for i in range(VARIANTS)}
    if 'kinds' in a.shots:
        ms = fresh(); bpy.context.scene.cycles.samples = 16
        for j, n in enumerate(KINDS):
            for i in range(VARIANTS): o = bpy.data.objects.new(n, ms[n, i]); bpy.context.collection.objects.link(o); o.location = ((j % 4 - 1.5) * 1.5 + (i - 1) * .48 + (.7 if 3 < j < 8 else 0), -1.2 * (j // 4), 0)
        S.shot(os.path.join(a.out, 'kinds.png'), (0, -.6, .25), 0, 28, 7.6, (a.size * 3 // 2, a.size))
    spots = {'daisy drift': (-10, 8), 'poppy bank': (4, 8), 'lupin stand': (15, 8), 'bluebell wood': (-12, -1), 'cosmos corner': (-1, -1), 'wild mix': (10, -1), 'buttercup trail': (-8, -9), 'small spill': (5, -8), 'violet spill': (11, -8),
             'tulip row': (-10, -16), 'daffodil bank': (0, -16), 'crocus lawn': (10, -16), 'spring mix': (-5, -23), 'daffodil wood': (6, -23)}
    if 'patches' in a.shots or a.blend:
        ms = fresh(); bpy.context.scene.cycles.samples = 12
        for n, at in spots.items(): show(n, at, ms)
        if 'patches' in a.shots: S.shot(os.path.join(a.out, 'patches.png'), (1, -7, 0), 0, 42, 52, (a.size * 3 // 2, a.size))
        if a.blend:
            for (n, i), me in ms.items():                 # single clumps to place by hand, in a row in front
                o = bpy.data.objects.new(me.name, me); bpy.context.collection.objects.link(o); o.location = (list(KINDS).index(n) * 1.8 - 6 + i * .5, -30, 0); o.asset_mark(); o.asset_data.tags.new('flowers')
            bpy.context.scene.render.engine = 'BLENDER_EEVEE'
            bpy.ops.wm.save_as_mainfile(filepath=os.path.join(a.out, 'flowers.blend'), compress=True)


if __name__ == '__main__': main()
