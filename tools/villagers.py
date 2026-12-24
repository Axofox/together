"""Villagers rebuilt to match their picture in site/villagers.png: python3 tools/villagers.py (needs bpy, for the shade only).

So far: Pip. Replaces the villager of that name in site/islanders.json and keeps everybody else as they are; saved looks
keep working, because the order in the file stays. Run it after scenes/atelier/atelier.py (which writes the first
versions of all 16) and run tools/hats.py afterwards. Metres, y up, z to the front, feet at 0, the villager's right hand at -x.
Same format and shape helpers as the hats (tools/hats.py). 'cloth' is the colour the player can dye: seams and the darker
bib are the same cloth with less light, so they follow every dye.
"""
import json, math, random, sys
from math import cos, pi, sin
from pathlib import Path

import bpy  # noqa: F401 (mathutils comes with it)
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hats import Hat, SITE, cross, unit

BRASS = 'f2a92c'


class Villager(Hat):
    def __init__(self, name, base, seed):
        super().__init__(seed); self.parts = {}; self.name, self.base = name, base; self.buns = []; self.painted = set()                     # painted: colours that lie flat on the skin and take no shade of their own

    # shapes
    def block(self, rings, col, r=.03, seg=2, lip=.012, turn=None, shade=1, foot=True):
        """A box with worn edges through rings (height, half width, half depth, shift x, shift z). foot: its first end shows."""
        rings = [(*q, 0, 0)[:5] for q in rings]; s = 1 if rings[-1][0] > rings[0][0] else -1
        inset = lambda q, dy, d: (q[0] + dy, q[1] - d, q[2] - d, q[3], q[4])
        rings = [*([inset(rings[0], 0, lip), inset(rings[0], s * lip, 0)] if foot else rings[:1]), *rings[1:-1], inset(rings[-1], -s * lip, 0), inset(rings[-1], 0, lip)]
        vs, n = [], 4 * (seg + 1)
        for y, a, b, cx, cz in rings:
            k = min(r, a * .95, b * .95)
            for c in range(4):
                sx, sz = ((1, 1), (-1, 1), (-1, -1), (1, -1))[c]
                for i in range(seg + 1):
                    t = pi / 2 * (c + i / seg); vs.append((cx + sx * (a - k) + k * cos(t), y, cz + sz * (b - k) + k * sin(t)))
        self.skin(vs, n, col, turn, shade)

    def skin(self, vs, n, col, turn=None, shade=1, closed=False):
        """Rings of n points joined into one skin with flat ends, or into a ring (closed)."""
        m = len(vs) // n; fs = []
        for k in range(m if closed else m - 1):
            for i in range(n):
                a, b, c, d = k * n + i, k * n + (i + 1) % n, (k + 1) % m * n + (i + 1) % n, (k + 1) % m * n + i
                fs += [(a, d, c), (a, c, b)]
        if not closed:
            for i in range(1, n - 1): fs += [(0, i, i + 1), ((m - 1) * n, (m - 1) * n + i + 1, (m - 1) * n + i)]
        if turn: vs = [turn(v) for v in vs]
        self.add(vs, fs, col, [shade] * len(vs) if not callable(shade) else [shade(v) for v in vs])

    def plate(self, outline, h, col, lip=.01, turn=None, shade=1, back=0):
        """A flat piece with this outline (x, y), from z = back to z = h, its front edge worn."""
        mx, my = (sum(p[i] for p in outline) / len(outline) for i in (0, 1)); n = len(outline)
        def ring(z, d):
            out = []
            for x, y in outline:
                L = math.hypot(x - mx, y - my); out.append((x - (x - mx) / L * d, y - (y - my) / L * d, z))
            return out
        self.skin(ring(back, 0) + ring(h - lip, 0) + ring(h, lip), n, col, turn, shade)

    def dot(self, c, w, h, col, n=12):
        """A spot of colour on the skin."""
        vs = [(c[0] + x, c[1] + y, c[2]) for x, y in oval(w, h, n)] + [(c[0], c[1], c[2] + .0004), (c[0], c[1], c[2] - .01)]
        self.add(vs, [f for i in range(n) for f in ((n, i, (i + 1) % n), (n + 1, (i + 1) % n, i))], col)

    def surface(self):
        p = self.now; return BVHTree.FromPolygons([tuple(a + b for a, b in zip(v, p['pivot'])) for v in p['v']], [f[:3] for f in p['f']])

    def seam(self, pts, col='cloth', shade=.5, w=.0045, side=(0, 0, 1), lift=.004, step=.03):
        """A sewn line on what is there already: points (x, y) seen from `side`, laid onto the surface."""
        tree = self.surface(); s = Vector(side); path = []
        for a, b in zip(pts, pts[1:]):
            k = max(1, round(math.dist(a, b) / step)); path += [[p + (q - p) * i / k for p, q in zip(a, b)] for i in range(k)]
        path.append(pts[-1]); vs = []; hits = []
        for p in path:
            o = Vector((p[0], p[1], 0)) + s if side[0] == 0 else Vector((0, p[1], p[0])) + s
            hit, nor, *_ = tree.ray_cast(o, -s); hits.append((hit, nor if nor.dot(s) > 0 else -nor))
        for i, (p, nor) in enumerate(hits):
            d = (hits[min(i + 1, len(hits) - 1)][0] - hits[max(i - 1, 0)][0]).normalized(); u = d.cross(nor).normalized() * w
            vs += [tuple(p - u - nor * .001), tuple(p + nor * lift), tuple(p + u - nor * .001)]
        self.skin(vs, 3, col, shade=shade)

    def strap(self, path, w, h, col, shade=1):
        """A band of leather or cloth along (point, outward direction)."""
        vs = []
        for i, (p, nor) in enumerate(path):
            a, b = path[max(0, i - 1)][0], path[min(len(path) - 1, i + 1)][0]; d = unit([y - x for x, y in zip(a, b)]); nor = unit(nor); u = unit(cross(d, nor))
            for x, z in ((-w, -h), (-w, h * .4), (-w * .8, h), (w * .8, h), (w, h * .4), (w, -h)): vs.append(tuple(p[j] + u[j] * x + nor[j] * z for j in range(3)))
        self.skin(vs, 6, col, shade=shade)

    def frame(self, c, d, w, h, bar, deep, col, up=(0, 1, 0), r=.3):
        """A cast buckle: a ring with cut corners round a w by h opening."""
        d = unit(d); u = unit(cross(up, d)); v = cross(d, u); vs = []
        out = [(1, -1 + r), (1, 1 - r), (1 - r, 1), (-1 + r, 1), (-1, 1 - r), (-1, -1 + r), (-1 + r, -1), (1 - r, -1)]
        for x, y in out:
            for k, z in ((0, -deep), (.15, deep), (.8, deep), (1, deep * .4), (1, -deep)):
                a, b = x * (w + bar * k), y * (h + bar * k); vs.append(tuple(c[j] + a * u[j] + b * v[j] + z * d[j] for j in range(3)))
        self.skin(vs, 5, col, closed=True)

    # light
    def bake(self, rays=96, reach=.34, dark=.52):
        """Soft shade in the corners: how much of the sky each point sees, over all parts at rest."""
        rnd = random.Random(7); dirs = []
        while len(dirs) < rays:
            v = Vector([rnd.uniform(-1, 1) for _ in range(3)])
            if .1 < v.length < 1: dirs.append(v.normalized())
        vs, fs = [], []
        for n, p in self.parts.items():
            if n != 'prop': k = len(vs); vs += [tuple(a + b for a, b in zip(v, p['pivot'])) for v in p['v']]; fs += [tuple(k + i for i in f[:3]) for f in p['f']]
        tree = BVHTree.FromPolygons(vs, fs)
        for p in self.parts.values():
            bare = {i for f in p['f'] if self.palette[f[3]] in self.painted for i in f[:3]}
            pos = [Vector(v) + Vector(p['pivot']) for v in p['v']]; nor = [Vector() for _ in pos]
            for f in p['f']:
                a, b, c = (pos[i] for i in f[:3]); x = (b - a).cross(c - a)
                for i in f[:3]: nor[i] += x
            for i, (v, x) in enumerate(zip(pos, nor)):
                if i in bare: continue
                x = x.normalized(); o = v + x * .006; free = total = 0
                for d in dirs:
                    w = d.dot(x)
                    if w <= .05: continue
                    hit = tree.ray_cast(o, d, reach)[3]; total += w; free += w * (1 if hit is None else (hit / reach) ** .7)
                p['ao'][i] *= 1 - dark * (1 - free / total) ** 1.1 if total else 1

    # what the game reads
    def tailor(self, part, plain):
        """Weave and dust on cloth, laid out like scenes/atelier/fabric.py: [triangle, 3 x (u, v, wear)]."""
        p = self.parts[part]; out = []
        for j, (a, b, c, k) in enumerate(p['f']):
            if self.palette[k] not in plain: continue
            pts = [[(q + o) / .00545 for q, o in zip(p['v'][i], p['pivot'])] for i in (a, b, c)]
            n = [abs(q) for q in cross([y - x for x, y in zip(pts[0], pts[1])], [y - x for x, y in zip(pts[0], pts[2])])]
            out.append(j)
            for x, y, z in pts:
                u, v = (x, z) if n[1] > max(n[0], n[2]) else ((z, y) if n[0] > n[2] else (x, y))
                worn = .04 + .3 * max(0, min(1, (90 - y) / 45)) if part[:3] == 'leg' else .06
                out += [round((u + 146) / 320 * 4096), round((v + 112) / 320 * 4096), round(worn * 255)]
        return out

    def model(self, cloth):
        self.bake(); d = self.out(); order = ('leg_R', 'arm_R', 'leg_L', 'arm_L', 'body', 'head', 'prop')
        return dict(name=self.name, base=self.base, palette=d['palette'], angle=.38, parts={n: d['parts'][n] for n in order},
                    textiles={n: self.tailor(n, cloth) for n in order[:5]}, buns=self.buns)


def along(a, b, front=(0, 0, 1)):
    """Heights become the way from a to b: x across, z towards the front."""
    d = unit([q - p for p, q in zip(a, b)]); u = unit(cross(d, front)); w = cross(u, d)
    return lambda v: tuple(a[j] + v[0] * u[j] + v[1] * d[j] + v[2] * w[j] for j in range(3))


def lying(c, d, up=(0, 1, 0)):
    """A plate drawn in (x, y) set down at c, facing d."""
    d = unit(d); u = unit(cross(up, d)); v = cross(d, u)
    return lambda p: tuple(c[j] + p[0] * u[j] + p[1] * v[j] + p[2] * d[j] for j in range(3))


def oval(w, h, n=12, square=2.0):
    return [(w * math.copysign(abs(cos(t)) ** (2 / square), cos(t)), h * math.copysign(abs(sin(t)) ** (2 / square), sin(t))) for t in (2 * pi * i / n for i in range(n))]


def pip():
    """The tinkerer: two big hair puffs, goggles on a red bandana, rolled sleeves, short dungarees, a gear on the belt."""
    p = Villager('Pip', '56868f', 11)
    SKIN, BLUSH, HAIR, HAIR2, GLOVE = 'bd7145', 'bd683f', '55393a', '4c3134', '8a4c36'
    SHIRT, BELT, BOOT, TOE, SOLE, PIPING = 'f2d2a6', '74412f', '7d4c32', '8c5640', '6d402e', 'b5793f'
    STEEL, RED, STRAP, PAD, INK = '9c9a9f', 'a54c37', '80492f', 'd0805c', '2a1a1c'
    CUFF = 'f7dbb2'; BIB = .54                                                        # the bib and straps: the same cloth, darker

    for s, side in ((-1, 'R'), (1, 'L')):
        # legs: a wide short leg with a turned-up hem over a round boot
        p.part('leg_' + side, (s * .122, .42, 0)); q = lambda x: s * x
        p.block([(.265, .134, .142, q(.166), 0), (.40, .128, .158, q(.143), 0), (.455, .100, .130, q(.136), 0)], 'cloth', .05)
        p.block([(.243, .142, .152, q(.170), 0), (.318, .139, .153, q(.165), 0)], 'cloth', .05, lip=.010)
        p.block([(.10, .098, .108, q(.194), -.026), (.28, .098, .106, q(.182), -.020)], BOOT, .045)
        p.block([(0, .112, .168, q(.200), .025), (.052, .112, .168, q(.200), .025)], SOLE, .07, lip=.007)
        p.block([(.045, .100, .152, q(.200), .026), (.098, .098, .148, q(.200), .024), (.140, .084, .122, q(.200), .030), (.160, .052, .076, q(.200), .040)], TOE, .07, lip=.010)
        p.block([(.048, .099, .060, q(.200), -.082), (.115, .097, .056, q(.199), -.083)], BOOT, .035, lip=.008)                       # heel
        t = lying((q(.189), .200, .084), (0, .06, 1)); p.plate([(-.066, -.042), (.066, -.042), (.066, .040), (-.066, .040)], .009, PIPING, .003, t, .95); p.plate([(-.061, -.037), (.061, -.037), (.061, .035), (-.061, .035)], .013, BOOT, .004, t)      # tongue and its strap
        p.plate([(-.060, -.016), (.060, -.016), (.060, .004), (-.060, .004)], .019, TOE, .005, t)
        for x in (-.048, .048): p.seam([(q(.200) + x, .128), (q(.200) + x, .066)], PIPING, .85, .004)
        p.seam([(q(.172), .312), (q(.175), .25)]); p.seam([(q(.235), .40), (q(.255), .325)])

        # arms: they hang a little outwards; the sleeve is rolled up over the elbow
        S, H = (q(.235), .822, 0), (q(.428), .505, .045); p.part('arm_' + side, (q(.36), .816, 0)); t = along(S, H)
        p.block([(-.050, .038, .058), (.0, .070, .086), (.10, .086, .096), (.175, .092, .096)], SHIRT, .045, turn=t)
        p.block([(.142, .116, .118), (.226, .112, .114)], CUFF, .045, turn=t, lip=.013)
        p.block([(.19, .062, .062), (.30, .058, .060)], SKIN, .03, turn=t)
        p.block([(.268, .066, .070), (.300, .084, .088), (.375, .086, .090), (.418, .066, .072)], GLOVE, .042, turn=t, lip=.016)
        th = along((q(.375), .565, .085), (q(.372), .478, .118)); p.block([(0, .030, .030), (.045, .034, .034), (.09, .026, .026)], GLOVE, .02, turn=th, lip=.012)

    # body
    p.part('body', (0, .42, 0))
    p.block([(.52, .225, .150), (.70, .222, .150), (.80, .222, .142), (.862, .165, .112), (.885, .100, .085)], SHIRT, .08, lip=.014)
    p.block([(.855, .092, .082), (.893, .084, .076)], SHIRT, .05, lip=.008, shade=.93)                                          # collar
    p.block([(.84, .066, .062, 0, .004), (.97, .066, .062, 0, .004)], SKIN, .045)
    p.block([(.398, .275, .1615), (.47, .259, .164), (.56, .240, .160)], 'cloth', .055, lip=.003)                                  # seat of the shorts
    p.block([(.55, .240, .166), (.625, .236, .164), (.655, .230, .160)], 'cloth', .075, lip=.006, shade=BIB)                    # the bib goes round
    for z in (1, -1):
        flat = (lambda v: (v[0], v[1], v[2])) if z > 0 else (lambda v: (v[0], v[1], -v[2]))
        p.plate([(-.222, .60), (.222, .60), (.205, .66), (.176, .72), (.166, .795), (-.166, .795), (-.176, .72), (-.205, .66)], .184, 'cloth', .010, flat, BIB, .10)
    for s in (-1, 1):
        q = lambda x: s * x
        p.strap([((q(.122), .765, .188), (0, 0, 1)), ((q(.122), .815, .176), (0, .35, 1)), ((q(.120), .868, .128), (0, 1, .8)), ((q(.116), .897, .06), (0, 1, .2)), ((q(.108), .899, -.02), (0, 1, -.1)),
                 ((q(.100), .868, -.108), (0, 1, -.9)), ((q(.090), .80, -.166), (0, .3, -1)), ((q(.084), .755, -.186), (0, 0, -1))], .033, .012, 'cloth', BIB * 1.06)
        for z in (1, -1):
            x = q(.122 if z > 0 else .084); b = lying((x, .768, .196 * z), (0, 0, z)); p.plate(oval(.033, .029, 8, 5), .014, BRASS, .006, b)
            if z > 0: p.plate(oval(.013, .013, 8), .024, 'ffd36b', .006, b)
    p.plate([(-.082, .655), (.082, .655), (.082, .742), (-.082, .742)], .190, 'cloth', .003, None, BIB * 1.05, .18)                 # pocket on the bib
    p.seam([(-.080, .742), (-.082, .672), (-.068, .655), (.068, .655), (.082, .672), (.080, .742), (-.080, .742)], shade=.34); p.seam([(0, .742), (0, .655)], shade=.42, w=.003)
    p.seam([(-.084, .784), (.084, .784)], shade=.42, w=.003)
    p.seam([(0, .868), (0, .80)], 'c99a68', .8, .003); p.seam([(-.05, .862), (0, .852), (.05, .862)], 'c99a68', .8, .003)
    # shorts: fly, pockets
    p.seam([(-.035, .54), (-.035, .452), (-.012, .43), (0, .402)]); p.seam([(.035, .54), (.035, .455), (0, .43)], shade=.6); p.seam([(.02, .43), (.10, .448)], shade=.7)
    for s in (-1, 1): p.seam([(s * .125, .54), (s * .150, .482), (s * .215, .462)])
    p.plate([(.150, .405), (.236, .405), (.236, .485), (.150, .485)], .172, 'cloth', .004, None, .94, .14); p.seam([(.152, .480), (.154, .410), (.232, .410)], shade=.5)
    for s in (-1, 1): p.seam([(s * .07, .515), (s * .07, .42), (s * .12, .405), (s * .17, .42), (s * .17, .515), (s * .07, .515)], side=(0, 0, -1))
    p.seam([(0, .54), (0, .402)], side=(0, 0, -1))
    # belt with two buckles, loops, and a gear on a leather tab
    p.block([(.533, .258, .184), (.611, .254, .182)], BELT, .085, 3, lip=.008)
    for x, z in ((-.130, 1), (-.105, -1), (.105, -1)): p.plate([(-.018, -.052), (.018, -.052), (.018, .052), (-.018, .052)], .016, 'cloth', .006, lying((x, .572, .182 * z), (0, 0, z)), .96, -.03)
    p.frame((.0, .572, .190), (0, 0, 1), .032, .028, .016, .012, BRASS); p.plate([(-.030, -.005), (.012, -.005), (.012, .005), (-.030, .005)], .014, BRASS, .003, lying((0, .572, .186), (0, 0, 1)))
    d = (.22, 0, 1); c = (.122, .572, .200); b = lying((.120, .572, .186), d); p.plate(oval(.034, .038, 8, 4), .016, '4a2922', .004, b)
    p.frame(c, d, .030, .036, .024, .018, BRASS, r=.45); p.plate([(-.006, -.036), (.006, -.036), (.006, .036), (-.006, .036)], .026, BRASS, .003, b); p.plate([(-.032, -.006), (.032, -.006), (.032, .006), (-.032, .006)], .023, BRASS, .003, b)
    d = (-.5, 0, 1); p.plate([(-.030, -.075), (.030, -.075), (.036, .045), (-.036, .045)], .016, '5f3325', .006, lying((-.222, .572, .168), d), 1, -.02)
    c = Vector((-.248, .425, .212)); n = Vector(unit(d)); b = lying(c, d)
    p.disc(c, d, .112, .030, BRASS, 9, teeth=1, hole=.058)
    for i in range(3):
        a = 2 * pi * i / 3 + pi / 2; e, f = cos(a), sin(a); p.plate([(-.012 * f, .012 * e), (.012 * f, -.012 * e), (.066 * e + .012 * f, .066 * f - .012 * e), (.066 * e - .012 * f, .066 * f + .012 * e)], .010, BRASS, .004, b, .95, -.010)
    p.plate(oval(.026, .026, 8), .022, 'ffd36b', .007, b, 1, -.012)
    p.plate(oval(.013, .013, 6), .022, '5f3325', .004, lying(c + Vector((0, .088, 0)), d))

    head(p, SKIN, BLUSH, HAIR, HAIR2, RED, STRAP, PAD, INK)

    # the wrench: a cast jaw on a flat handle, one piece
    p.part('prop'); t = lying((-.445, .505, .052), (-.30, 0, 1), unit((-.36, 1, 0)))
    p.plate([(-.040, -.215), (.040, -.215), (.052, -.195), (.050, -.12), (.042, -.08), (.042, .20), (-.042, .20), (-.042, -.08), (-.050, -.12), (-.052, -.195)], .030, STEEL, .008, t, .95, -.030)
    p.plate([(-.017, .06), (.017, .06), (.017, .17), (-.017, .17)], .034, STEEL, .003, t, .72, .02); p.plate(oval(.018, .026, 8, 4), .034, STEEL, .003, lambda v: t((v[0], v[1] - .165, v[2])), .68, .02)
    vs = []; turn = -.10; put = lambda x, y, z: t((x * cos(turn) - y * sin(turn), .285 + x * sin(turn) + y * cos(turn), z))
    inner = [(-.046, .125), (-.056, .035), (-.032, -.034), (.032, -.034), (.056, .035), (.046, .125)]; outer = [(-.092, .140), (-.142, .045), (-.098, -.092), (.098, -.092), (.142, .045), (.092, .140)]
    for (a, b), (c, d) in zip(inner, outer):                                # from one tip of the jaw round to the other
        for k, z in ((0, -.036), (0, .034), (.12, .042), (.86, .042), (1, .028), (1, -.036)): vs.append(put(a + (c - a) * k, b + (d - b) * k, z))
    p.skin(vs, 6, STEEL)
    return p.model({'cloth', SHIRT, CUFF})


def head(p, SKIN, BLUSH, HAIR, HAIR2, RED, STRAP, PAD, INK):
    p.part('head', (0, .89, 0))
    p.painted |= {'bd6e43', 'bd6b41', BLUSH}
    p.block([(.935, .258, .215, 0, .115), (1.05, .272, .222, 0, .115), (1.42, .276, .222, 0, .115)], SKIN, .055, 3, lip=.022)
    for s in (-1, 1):
        p.block([(.975, .040, .062, s * .372, .0), (1.05, .046, .070, s * .376, .0), (1.128, .044, .066, s * .376, .0)], SKIN, .025, lip=.016)
        for r, c, z in ((.048, 'bd6e43', .3385), (.036, 'bd6b41', .3395), (.022, BLUSH, .3405)): p.dot((s * .185, 1.055, z), r, r * .72, c)
        p.plate(oval(.0225, .046, 12, 3), .345, INK, .003, lambda v, s=s: (v[0] + s * .128, v[1] + 1.135, v[2]), 1, .33)
        p.plate([(s * .100, 1.244), (s * .150, 1.247), (s * .182, 1.222), (s * .176, 1.205), (s * .148, 1.224), (s * .102, 1.221)][::s], .346, HAIR, .003, None, .8, .33)
    vs = []
    for i in range(9):
        a = -pi / 2 + (i / 8 - .5) * 2.1; w = .0055 if 0 < i < 8 else .004
        for r, z in ((.060 - w, .333), (.060, .342), (.060 + w, .333)): vs.append((r * cos(a), 1.095 + r * .85 * sin(a), z))
    p.skin(vs, 3, INK)

    # hair pressed to the head: open for the face at the front
    CAP = [(.925, .285, .175, -.115), (.955, .335, .215, -.115), (1.05, .366, .235, -.105), (1.25, .372, .245, -.095), (1.33, .368, .290, -.045), (1.40, .356, .328, -.004), (1.475, .325, .300, -.010), (1.535, .235, .215, -.02), (1.56, .10, .09, -.02)]
    p.loft([(y, a, b, 0, z) for y, a, b, z in CAP], HAIR, 18, 3.4)
    def cap(y):
        for a, b in zip(CAP, CAP[1:]):
            if a[0] <= y <= b[0]: u = (y - a[0]) / (b[0] - a[0]); return [i + (j - i) * u for i, j in zip(a[1:], b[1:])]
    def loop(t, y, off, square=3.4):
        a, b, z = cap(y); c, s = cos(t), sin(t); e = 2 / square; return ((a + off) * math.copysign(abs(c) ** e, c), y, z + (b + off) * math.copysign(abs(s) ** e, s))
    def band(low, high, off, col, square=3.4, n=18):
        vs = []
        for i in range(n):
            t = 2 * pi * (i + .5) / n
            for h, o in ((low(t), -.03), (low(t) + .004, off), (high(t) - .004, off), (high(t), -.03)): vs.append(loop(t, h, o, square))
        p.skin(vs, 4, col, closed=True)
    mid = lambda t: 1.262 + .150 * sin(t)
    band(lambda t: mid(t) - .035, lambda t: mid(t) + .058 + .062 * max(0, sin(t) + .25), .016, RED)
    band(lambda t: mid(t) - .050, lambda t: mid(t) + .044, .030, STRAP)
    for s in (-1, 1):                                                       # strap buckles
        t0 = pi / 2 - s * 1.06; a, b = (Vector(loop(t0 + k * .12, mid(t0 + k * .12), .032)) for k in (-1, 1)); c = (a + b) / 2; run = (b - a).normalized() * (1 if a.y < b.y else -1); out = Vector((c.x, 0, c.z * .55)); out = (out - run * out.dot(run)).normalized()
        p.frame(c, out, .036, .036, .019, .014, BRASS, up=run, r=.25); p.plate([(-.005, -.034), (.005, -.034), (.005, .012), (-.005, .012)], .012, BRASS, .003, lying(c, out, run))

    # parted fringe and the locks that frame the face
    for s in (-1, 1):
        f = lambda *pts: [(s * x, y) for x, y in pts][::s]
        p.plate(f((.0, 1.405), (.10, 1.44), (.20, 1.44), (.175, 1.268), (.095, 1.315), (.040, 1.352)), .372, HAIR, .016, None, .96, .28)
        p.plate(f((.125, 1.42), (.27, 1.41), (.305, 1.31), (.270, 1.232), (.205, 1.240), (.150, 1.285)), .390, HAIR, .020, None, 1, .27)
        p.block([(1.115, .043, .062, s * .296, .305), (1.25, .056, .078, s * .302, .285), (1.335, .046, .066, s * .300, .270)], HAIR, .026, 1, lip=.014)
        p.block([(.915, .030, .040, s * .300, .305), (.99, .042, .056, s * .298, .305), (1.125, .040, .054, s * .296, .303)], HAIR, .024, 1, lip=.014, shade=.95)
        p.block([(1.09, .026, .07, s * .335, .160), (1.18, .030, .10, s * .338, .13), (1.25, .024, .08, s * .334, .14)], HAIR2, .024, 1, lip=.014)                # over the ear
        p.block([(.915, .05, .075, s * .305, -.10), (1.0, .062, .095, s * .318, -.11), (1.10, .055, .09, s * .325, -.12)], HAIR2, .03, 1, lip=.018)              # behind the ear
    for x in (-.2, 0, .2): p.block([(.905 + abs(x) * .06, .075, .05, x, -.275), (.98, .098, .075, x, -.275), (1.10, .085, .06, x, -.275)], HAIR2 if x else HAIR, .03, 1, lip=.018)

    p.seam([(0, 1.54), (0, 1.40), (0, 1.17)], HAIR2, .8, .006, (0, 0, -1), .001)                                                         # the parting
    # goggles, pushed up on the bandana
    p.block([(1.440, .07, .035, 0, .338), (1.495, .07, .035, 0, .322)], '5f3325', .015)
    for s in (-1, 1):
        d = Vector((s * .14, .42, 1)).normalized(); c = Vector((s * .150, 1.470, .330)); a = tuple(d)
        n = 16; t = lying(c, a)
        def ring(prof, col, shade=1):
            vs = []
            for r, z in prof: vs += [t((r * cos(2 * pi * i / n), r * sin(2 * pi * i / n), z)) for i in range(n)]
            return vs
        p.skin(ring([(.122, -.07), (.136, -.012), (.132, .010), (.112, .016)], PAD), n, PAD)
        m = [(.080, .0), (.082, .066), (.106, .068), (.115, .058), (.114, .0)]; vs = []
        for i in range(n): vs += [t((r * cos(2 * pi * i / n), r * sin(2 * pi * i / n), z)) for r, z in m]
        p.skin(vs, 5, BRASS, closed=True)
        p.plate(oval(.084, .084, n), .046, '3f7f7b', .012, t, 1, .0)
        for pts, c2 in (([(.012, .030), (.050, .012), (.058, .036), (.026, .056)], 'a9cdc6'), ([(-.045, -.052), (.012, -.060), (-.012, -.018)], '5f9d92')): p.plate(pts, .0485, c2, .001, t, 1, .045)

    # the two puffs: chunky curls packed round a ball
    rnd = random.Random(5)
    for s in (-1, 1):
        first = len(p.now['v']); C = Vector((s * .497, 1.335, -.13)); R = Vector((.142, .205, .148))
        p.ball(tuple(C), .195, HAIR2, 0, (1.0, 1.28, 1.0))
        for row, (high, n, turned) in enumerate(((66, 4, .2), (24, 6, .0), (-20, 6, .5), (-64, 3, .1))):
            for i in range(n):
                a = 2 * pi * (i + turned) / n + rnd.uniform(-.09, .09); e = math.radians(high + rnd.uniform(-6, 6)); d = Vector((s * cos(e) * cos(a), sin(e), cos(e) * sin(a)))
                if d.x * s < -.75: continue                                 # that one would sit inside the head
                o = C + Vector((d.x * R.x, d.y * R.y, d.z * R.z)); spin = rnd.uniform(-.25, .25); k = rnd.uniform(.92, 1.12)
                t = lying(o, d, (sin(spin), cos(spin), 0) if row in (1, 2) else (.2, 0, 1)); w, h = .096 * k, .094 * k
                p.block([(-.055, w * .72, h * .72), (.010, w, h), (.112 * k, w * .60, h * .58)], HAIR if (i + row) % 3 else HAIR2, w * .28, 1, lip=.008, foot=False, turn=lambda v, t=t: t((v[0], v[2], v[1])))
        p.buns.append([first, len(p.now['v']) - 1])


VILLAGERS = {'Pip': pip}

if __name__ == '__main__':
    file = SITE / 'islanders.json'; models = json.loads(file.read_text())
    for i, m in enumerate(models):
        if m['name'] in VILLAGERS:
            models[i] = m = VILLAGERS[m['name']]()
            print(m['name'], {n: len(q[2]) // 4 for n, q in m['parts'].items()}, sum(len(q[2]) // 4 for q in m['parts'].values()), 'triangles')
    file.write_text(json.dumps(models, separators=(',', ':')))
