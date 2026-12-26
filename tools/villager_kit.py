"""The parts the villagers are built from (see tools/villagers.py): shapes, soft shade, and what most of them share,
such as the face, boots, shorts, arms with rolled sleeves, belts, dungarees, skirts and capes.

Metres, y up, z to the front, feet at 0, the villager's right hand at -x. Same format and shape helpers as the hats
(tools/hats.py). 'cloth' is the colour the player can dye: seams and darker parts are the same cloth with less light, so
they follow every dye. Boots (`boot`) and everything worn on the head are pieces of their own, so they can be swapped.
"""
import math, random, sys
from math import cos, pi, sin
from pathlib import Path

import bpy  # noqa: F401 (mathutils comes with it)
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hats import Hat, cross, unit

BRASS, LIGHT = 'f2a92c', 'ffd36b'
TURN = .38                                                          # how far the villagers in the picture are turned


class Villager(Hat):
    def __init__(self, name, base, seed):
        super().__init__(seed); self.parts = {}; self.name, self.base = name, base; self.buns = []; self.painted = set(); self.soft = set(); self.hair = None                     # painted: colours that lie flat on the skin and take no shade of their own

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
        vs = ring(back, 0) + ring(h - lip, 0) + ring(h, lip); turns = [(b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]) for a, b, c in zip(outline, outline[1:] + outline[:1], outline[2:] + outline[:2])]
        if min(turns) >= -1e-9 or max(turns) <= 1e-9: self.skin(vs, n, col, turn, shade); return
        self.skin(vs + [(mx, my, h)] * n, n, col, turn, shade)                                  # a star: closed from its middle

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

    def lock(self, path, col, shade=1):
        """A strand of hair along (point, outward direction, half width, half thickness)."""
        vs = []
        for i, (c, nor, w, h) in enumerate(path):
            a, b = path[max(0, i - 1)][0], path[min(len(path) - 1, i + 1)][0]; d = unit([y - x for x, y in zip(a, b)]); u = unit(cross(d, unit(nor))); n = cross(u, d)
            for x, z in ((-w, -h), (-w, h * .3), (-w * .66, h), (w * .66, h), (w, h * .3), (w, -h)): vs.append(tuple(c[j] + u[j] * x + n[j] * z for j in range(3)))
        self.skin(vs, 6, col, shade=shade)

    def drape(self, rows, at, col, thick=.014, shade=1):
        """Hanging cloth with two sides: at(k, t) is the point on row k at t from 0 to 1, from one front edge round the back to the other."""
        cols = rows[1]; vs = []
        for i in range(cols + 1):
            pts = [Vector(at(k, i / cols)) for k in range(rows[0])]; mid = [Vector((0, v.y, -.02)) for v in pts]
            vs += [tuple(v) for v in pts] + [tuple(v - (v - m).normalized() * thick) for v, m in zip(reversed(pts), reversed(mid))]
        self.skin(vs, 2 * rows[0], col, shade=shade)

    def letter(self, t, w, h, thick, rim, paper, ink, seal, r):
        """An envelope: folded flap and a wax seal, drawn in the (x, y) of t, half as wide as w and half as high as h."""
        z = thick; self.plate([(-w, -h), (w, -h), (w, h), (-w, h)], z, rim, min(.006, thick * .4), t, 1, -thick)
        if paper != rim: self.plate([(-w * .93, -h * .91), (w * .93, -h * .91), (w * .93, h * .91), (-w * .93, h * .91)], z + .003, paper, .002, t); z += .003
        def fold(a, b, k):
            d = unit((b[0] - a[0], b[1] - a[1])); n = (-d[1] * k, d[0] * k); self.plate([(a[0] - n[0], a[1] - n[1]), (b[0] - n[0], b[1] - n[1]), (b[0] + n[0], b[1] + n[1]), (a[0] + n[0], a[1] + n[1])], z + .002, ink, .0008, t, 1, z - .002)
        for s in (-1, 1): fold((s * w * .90, h * .86), (0, -h * .05), w * .018); fold((s * w * .90, -h * .86), (s * w * .24, -h * .10), w * .010)
        c = lambda v: t((v[0], v[1] - h * .02, v[2])); self.plate(oval(r, r, 10), z + r * .32, seal, r * .15, c); self.plate(oval(r * .62, r * .62, 10), z + r * .46, seal, r * .12, c, .8)

    def frame(self, c, d, w, h, bar, deep, col, up=(0, 1, 0), r=.3):
        """A cast buckle: a ring with cut corners round a w by h opening."""
        d = unit(d); u = unit(cross(up, d)); v = cross(d, u); vs = []
        out = [(1, -1 + r), (1, 1 - r), (1 - r, 1), (-1 + r, 1), (-1, 1 - r), (-1, -1 + r), (-1 + r, -1), (1 - r, -1)]
        for x, y in out:
            for k, z in ((0, -deep), (.15, deep), (.8, deep), (1, deep * .4), (1, -deep)):
                a, b = x * (w + bar * k), y * (h + bar * k); vs.append(tuple(c[j] + a * u[j] + b * v[j] + z * d[j] for j in range(3)))
        self.skin(vs, 5, col, closed=True)

    # light
    def bake(self, rays=96, reach=.42, dark=.62):
        """Soft shade in the corners: how much of the sky each point sees, over all parts at rest."""
        rnd = random.Random(7); dirs = []
        while len(dirs) < rays:
            v = Vector([rnd.uniform(-1, 1) for _ in range(3)])
            if .1 < v.length < 1: dirs.append(v.normalized())
        vs, fs = [], []
        for n, p in self.parts.items():
            if n != 'prop' and n[:4] != 'hold': k = len(vs); vs += [tuple(a + b for a, b in zip(v, p['pivot'])) for v in p['v']]; fs += [tuple(k + i for i in f[:3]) for f in p['f']]
        tree = BVHTree.FromPolygons(vs, fs)
        for p in self.parts.values():
            bare = {i for f in p['f'] if self.palette[f[3]] in self.painted for i in f[:3]}
            pos = [Vector(v) + Vector(p['pivot']) for v in p['v']]; nor = [Vector() for _ in pos]
            for f in p['f']:
                a, b, c = (pos[i] for i in f[:3]); x = (b - a).cross(c - a)
                for i in f[:3]: nor[i] += x
            faint = {i for f in p['f'] if self.palette[f[3]] in self.soft for i in f[:3]}
            for i, (v, x) in enumerate(zip(pos, nor)):
                if i in faint: p['ao'][i] *= .955
                if i in bare or i in faint: continue
                x = x.normalized(); o = v + x * .006; free = total = 0
                for d in dirs:
                    w = d.dot(x)
                    if w <= .05: continue
                    hit = tree.ray_cast(o, d, reach)[3]; total += w; free += w * (1 if hit is None else (hit / reach) ** .7)
                p['ao'][i] *= 1 - dark * (1 - free / total) ** 1.1 if total else 1

    def thin(self, rays=72):
        """Leaves out what nobody can ever see: triangles that other pieces of the same part cover from every side. Parts move against
        each other and hats come off, so only pieces that always stay together count."""
        gold = pi * (3 - math.sqrt(5)); dirs = [Vector((math.sqrt(1 - y * y) * cos(gold * i), y, math.sqrt(1 - y * y) * sin(gold * i))) for i in range(rays) for y in (1 - 2 * (i + .5) / rays,)]; gone = 0
        for name, p in self.parts.items():
            pos = [Vector(v) for v in p['v']]; fs = p['f']; up = list(range(len(pos))); seen = {}
            def root(a):
                while up[a] != a: up[a] = up[up[a]]; a = up[a]
                return a
            for i, v in enumerate(p['v']): up[root(i)] = root(seen.setdefault(tuple(round(a, 4) for a in v), i))
            for f in fs: up[root(f[0])] = root(f[1]); up[root(f[1])] = root(f[2])
            high, low = {}, {}
            for i, v in enumerate(pos): high[root(i)] = max(high.get(root(i), -9), v.y); low[root(i)] = min(low.get(root(i), 9), v.y)
            skin = self.palette[fs[0][3]] if fs else None
            off = lambda f: name == 'head' and (low[root(f[0])] > .46 or any(a <= f[0] <= b for a, b in self.buns) or high[root(f[0])] > .465 and self.palette[f[3]] not in (self.hair, skin))     # comes off or slides down under a hat (tools/hats.py)
            stays = [f for f in fs if not off(f)]; trees = [BVHTree.FromPolygons(pos, [f[:3] for f in o]) if o else None for o in (stays, fs)]; keep = []
            for f in fs:
                a, b, c = (pos[i] for i in f[:3]); n = (b - a).cross(c - a)
                if n.length < 1e-9: gone += 1; continue
                n.normalize(); m = max(2, min(9, math.ceil(max((b - a).length, (c - b).length, (a - c).length) / .016))); tree = trees[1 if off(f) else 0]
                spots = [a.lerp(b, u).lerp(c, w) for u, w in (((i + .5) / m, (j + .5) / m) for i in range(m) for j in range(m))] + [a.lerp(b.lerp(c, .5), .06), b.lerp(c.lerp(a, .5), .06), c.lerp(a.lerp(b, .5), .06)]
                if any(d.dot(n) > .03 and tree.ray_cast(o + n * .0006, d)[0] is None for o in spots for d in dirs): keep.append(f)
            gone += len(fs) - len(keep); used = sorted({i for f in keep for i in f[:3]}); to = {i: k for k, i in enumerate(used)}
            p['f'] = [(to[f[0]], to[f[1]], to[f[2]], f[3]) for f in keep]; p['v'] = [p['v'][i] for i in used]; p['ao'] = [p['ao'][i] for i in used]
            if name == 'head': self.buns = [[next((to[i] for i in range(a, b + 1) if i in to), 0), next((to[i] for i in range(b, a - 1, -1) if i in to), 0)] for a, b in self.buns]
        print(self.name, gone, 'covered triangles left out')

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
        """hold_R, hold_L: arms that carry something, shown instead of arm_R, arm_L where the prop is shown too."""
        self.bake(); self.thin(); d = self.out(); order = [n for n in ('leg_R', 'arm_R', 'leg_L', 'arm_L', 'body', 'head', 'hold_R', 'hold_L', 'prop') if n in d['parts']]
        return dict(name=self.name, base=self.base, palette=d['palette'], angle=TURN, parts={n: d['parts'][n] for n in order},
                    textiles={n: self.tailor(n, cloth) for n in order if n not in ('head', 'prop')}, buns=self.buns, **({'hair': self.hair} if self.hair else {}))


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


def boot(p, q, SOLE, TOE, BOOT):
    """Sole, round toe and heel of a boot; q(x) puts x on the left or the right."""
    p.block([(0, .112, .168, q(.200), .025), (.052, .112, .168, q(.200), .025)], SOLE, .07, lip=.007)
    p.block([(.045, .100, .152, q(.200), .026), (.098, .098, .148, q(.200), .024), (.140, .084, .122, q(.200), .030), (.160, .052, .076, q(.200), .040)], TOE, .07, lip=.010)
    p.block([(.048, .099, .060, q(.200), -.082), (.115, .097, .056, q(.199), -.083)], BOOT, .035, lip=.008)                       # heel


def face(p, SKIN, blush, INK, LIPS, BROW, up=0, brow=0, slim=1, thick=1):
    """The block of the head with ears, eyes, brows, cheeks and a smile. up: eyes and smile higher, brow: the brows too, slim: narrower where no hair frames the face, thick: heavy brows."""
    p.painted |= set(blush)
    p.block([(.935, .258 * slim, .215, 0, .115), (1.05, .272 * slim, .222, 0, .115), (1.42, .276 * slim, .222, 0, .115)], SKIN, .055, 3, lip=.022)
    for s in (-1, 1):
        p.block([(.975, .040, .062, s * .372 * slim, .0), (1.05, .046, .070, s * .376 * slim, .0), (1.128, .044, .066, s * .376 * slim, .0)], SKIN, .025, lip=.016)
        for r, c, z in zip((.048, .036, .022), blush, (.3385, .3395, .3405)): p.dot((s * .185 * slim, 1.055 + up, z), r, r * .72, c)
        p.plate(oval(.0225, .046, 12, 3), .345, INK, .003, lambda v, s=s: (v[0] + s * .128, v[1] + 1.135 + up, v[2]), 1, .33)
        p.plate([(s * x, y + brow) for x, y in ((.100, 1.221 + .023 * thick), (.150, 1.224 + .023 * thick), (.182, 1.205 + .017 * thick), (.176, 1.205), (.148, 1.224), (.102, 1.221))][::s], .346, BROW, .003, None, .8, .33)
    vs = []
    for i in range(9):
        a = -pi / 2 + (i / 8 - .5) * 2.1; w = .0055 if 0 < i < 8 else .004
        for r, z in ((.060 - w, .333), (.060, .342), (.060 + w, .333)): vs.append((r * cos(a), 1.095 + up + r * .85 * sin(a), z))
    p.skin(vs, 3, LIPS)


def bib(p, col, shade=1, metal=BRASS):
    """The top of a pair of dungarees: it goes round, front and back panel, straps with buttons."""
    p.block([(.55, .240, .166), (.625, .236, .164), (.655, .230, .160)], col, .075, lip=.006, shade=shade)                    # the bib goes round
    for z in (1, -1):
        flat = (lambda v: (v[0], v[1], v[2])) if z > 0 else (lambda v: (v[0], v[1], -v[2]))
        p.plate([(-.222, .60), (.222, .60), (.205, .66), (.176, .72), (.166, .795), (-.166, .795), (-.176, .72), (-.205, .66)], .184, col, .010, flat, shade, .10)
    for s in (-1, 1):
        q = lambda x: s * x
        p.strap([((q(.122), .765, .188), (0, 0, 1)), ((q(.122), .815, .176), (0, .35, 1)), ((q(.120), .868, .128), (0, 1, .8)), ((q(.116), .897, .06), (0, 1, .2)), ((q(.108), .899, -.02), (0, 1, -.1)),
                 ((q(.100), .868, -.108), (0, 1, -.9)), ((q(.090), .80, -.166), (0, .3, -1)), ((q(.084), .755, -.186), (0, 0, -1))], .033, .012, col, shade * 1.06)
        for z in (1, -1):
            x = q(.122 if z > 0 else .084); b = lying((x, .768, .196 * z), (0, 0, z)); p.plate(oval(.033, .029, 8, 5), .014, BRASS, .006, b)
            if z > 0: p.plate(oval(.013, .013, 8), .024, 'ffd36b', .006, b)



# places taken from the picture
def pic(depth):
    """The plane of the picture, this far in front of the villager's middle: x, y in metres as seen, z towards the viewer."""
    c, s = cos(TURN), sin(TURN)
    return lambda v: (v[0] * c - (depth + v[2]) * s, v[1], v[0] * s + (depth + v[2]) * c)


def px(cx, *pts):
    """Pixels to metres; cx is the pixel of the villager's middle."""
    return [((x - cx) * .0017075, (992 - y) * .0017075) for x, y in pts]


def spot(cx, x, y, depth): return pic(depth)((*px(cx, (x, y))[0], 0))


# what most of them share
def leg(p, s, short, bare, hem=.243, boots=('strap', '6b4537', '7d5344', '5f3f33', 'c08a3c'), sock=None, puff=0):
    """Short trousers with a turned-up hem (puff: bloomers), a bare knee or sock, and a boot: tall, strap or low."""
    side = 'R' if s < 0 else 'L'; q = lambda x: s * x; kind, BOOT, TOE, SOLE, PIPING = boots
    p.part('leg_' + side, (s * .122, .42, 0))
    if puff:
        p.block([(hem, .098, .106, q(.165), 0), (hem + .05, .140, .152, q(.166), 0), (hem + .12, .150, .164, q(.160), 0), (.455, .100, .130, q(.136), 0)], short, .06, 3, lip=.012)
    elif short:
        p.block([(hem + .022, .134, .142, q(.166), 0), (.40, .128, .158, q(.143), 0), (.455, .100, .130, q(.136), 0)], short, .05)
        p.block([(hem, .142, .152, q(.170), 0), (hem + .075, .139, .153, q(.165), 0)], short, .05, lip=.010)
        p.seam([(q(.172), hem + .069), (q(.175), hem + .007)], short, .5)
    p.block([(.16, .084, .092, q(.178), -.014), (.41 if not short else hem + .06, .084, .092, q(.160), -.006)], bare, .036)
    boot(p, q, SOLE, TOE, BOOT)
    x = q(.200)
    p.seam([(x - .046, .128), (x - .046, .066)], PIPING, .85, .004)
    if kind == 'low': p.block([(.10, .096, .104, q(.194), -.026), (.185, .092, .100, q(.186), -.022)], BOOT, .045, lip=.014)
    if kind == 'strap':
        p.block([(.10, .092, .100, q(.192), -.024), (.17, .090, .098, q(.188), -.022)], BOOT, .045)
        p.block([(.152, .102, .110, q(.186), -.020), (.222, .099, .106, q(.182), -.018)], SOLE, .045, lip=.010)
        t = lying((q(.186), .192, .090), (0, .05, 1)); p.plate([(-.050, -.024), (.050, -.024), (.050, .022), (-.050, .022)], .010, PIPING, .004, t); p.plate([(-.041, -.016), (.041, -.016), (.041, .014), (-.041, .014)], .014, SOLE, .003, t)


def arm(p, part, s, sleeve, cuff, fore, hand, H=None, E=None, shade=1, puff=0, stripes=None):
    """Sleeve, cuff, forearm and mitten from the shoulder over the elbow E to the hand H; hanging down if they are not given."""
    q = lambda x: s * x; S = Vector((q(.235), .822, 0)); hang = H is None
    if hang: H = (q(.412), .533, .041)
    H = Vector(H); E = Vector(E) if E else S.lerp(H, .55)
    p.part(part, (q(.36), .816, 0)); a, b = (E - S).length, (H - E).length; t, u = along(S, E), along(E, H)
    if stripes:
        w = [(-.050, .038, .058), (0, .070, .086), (a * .55, .088, .096), (a, .092, .098)]
        def at(y):
            for m, n in zip(w, w[1:]):
                if m[0] <= y <= n[0]: k = (y - m[0]) / (n[0] - m[0]); return (y, *(i + (j - i) * k for i, j in zip(m[1:], n[1:])))
        cuts = [-.05 + (a + .05) * i / 5 for i in range(6)]
        for i in range(5): p.block([at(cuts[i]), *[r for r in w if cuts[i] < r[0] < cuts[i + 1]], at(min(cuts[i + 1], a))], stripes[i % 2], .045, turn=t, lip=.002)
    elif puff: p.block([(-.050, .040, .060), (.0, .088, .098), (a * .5, .122, .124), (a - .03, .108, .110), (a, .080, .082)], sleeve, .05, 3, turn=t, lip=.010, shade=shade)
    else: p.block([(-.050, .038, .058), (.0, .070, .086), (a * .55, .086, .096), (a, .092, .096)], sleeve, .045, turn=t, shade=shade)
    if cuff:
        k = .092 if puff else .114
        p.block([(a - .046, k + .002, k + .004), (a + .036, k - .002, k)], cuff, .045, turn=t, lip=.013)
    p.block([(-.02, .062, .062), (b - .03, .058, .060)], fore, .03, turn=u)
    p.block([(b - .078, .066, .070), (b - .046, .084, .088), (b + .030, .086, .090), (b + .073, .066, .072)], hand, .042, turn=u, lip=.016)
    d = (H - E).normalized(); n = Vector((-s * .45, 0, 1)); n = (n - d * n.dot(d)).normalized(); o = H + n * .062 - d * .045
    p.block([(0, .028, .030), (.045, .033, .034), (.088, .025, .026)], hand, .02, turn=along(o, o + (d + n * .30).normalized()), lip=.012)


def torso(p, shirt, skin, wide=0, collar=None):
    p.block([(.52, .225 + wide, .150), (.70, .222 + wide, .150), (.80, .220, .142), (.862, .165, .112), (.885, .100, .085)], shirt, .08, lip=.014)
    if collar: p.block([(.855, .092, .082), (.893, .084, .076)], collar, .05, lip=.008)
    p.block([(.84, .066, .062, 0, .004), (.97, .066, .062, 0, .004)], skin, .045)


def seat(p, col, fly=True):
    p.block([(.398, .275, .1615), (.47, .259, .164), (.56, .240, .160)], col, .055, lip=.003)
    if fly:
        p.seam([(-.035, .54), (-.035, .452), (-.012, .43), (0, .402)], col); p.seam([(.035, .54), (.035, .455), (0, .43)], col, .6)
        for s in (-1, 1): p.seam([(s * .125, .54), (s * .150, .482), (s * .215, .462)], col)


def belt(p, col, y=.572, h=.039, w=0):
    p.block([(y - h, .258 + w, .184 + w), (y + h, .254 + w, .182 + w)], col, .085, 3, lip=.008)


def buckle(p, x, y=.572, w=.034, h=.030, bar=.017, z=.190, col=BRASS, turn=.15):
    d = (turn if x > 0 else -turn if x < 0 else 0, 0, 1); c = (x, y, z); p.frame(c, d, w, h, bar, .013, col)
    p.plate([(-w - .002, -.005), (w * .5, -.005), (w * .5, .005), (-w - .002, .005)], .016, col, .003, lying((x, y, z - .004), d))


def tab(p, x, y, col, z=.182, w=.018, h=.052, face=1): p.plate([(-w, -h), (w, -h), (w, h), (-w, h)], .016, col, .006, lying((x, y, z * face), (0, 0, face)), .96, -.03)


def pouch(p, c, d, w, h, deep, body, flap, clasp=BRASS, part=.45):
    """A leather bag, middle c, facing d, half as wide as w: rounded box, flap over the top, clasp."""
    d = Vector(unit(d)); b = lying(c, d); t = lambda v: b(v)
    p.block([(-h, w, deep), (0, w * .98, deep * 1.03), (h * .92, w * .93, deep * .93)], body, min(.022, deep * .6), turn=t, lip=.012)
    low = h * (1 - 2 * part)
    p.block([(low, w * .99, .008, 0, deep + .003), (h * .9, w * .97, .008, 0, deep + .001)], flap, .006, turn=t, lip=.005)
    p.block([(h * .84, w * .98, deep + .009), (h * 1.08, w * .92, deep * .92)], flap, min(.022, deep * .6), turn=t, lip=.010)
    if clasp:
        k = lambda v: b((v[0], v[1] + low, v[2])); r = min(w, h) * .20
        p.plate([(-r, -r * 1.5), (r, -r * 1.5), (r, r * 1.2), (-r, r * 1.2)], deep + .020, clasp, .005, k, 1, deep); p.plate(oval(r * .45, r * .55, 8), deep + .026, LIGHT, .003, k, 1, deep)


def skirt(p, rows, col, folds=18, deep=.03, shade=1, panel=None, front=0, back=0):
    """Pleated cloth all the way round through rows (height, half width, half depth). panel(i, k) can name another colour."""
    vs, n = [], folds * 2; m = len(rows); cz = lambda k: back * k / (m - 1)
    def ring(k, inside):
        y, a, b = rows[k]; u = k / (m - 1); out = []
        for i in range(n):
            t = 2 * pi * (i + .5) / n; f = (1 + deep * u * (1 if i % 2 else -1)) * (1 - inside); e = 2 / 2.3; c, s = cos(t), sin(t)
            out.append((a * f * math.copysign(abs(c) ** e, c), y + front * u * max(0, s) ** 2 + (.006 if inside else 0), cz(k) + b * f * math.copysign(abs(s) ** e, s)))
        return out
    for k in range(m): vs += ring(k, 0)
    vs += ring(m - 1, .05); vs += ring(max(0, m - 2), .10)
    if not panel: p.skin(vs, n, col, shade=shade); return
    first = len(p.now['f']); p.skin(vs, n, col, shade=shade)
    for k in range(m - 1):                                                  # colour by colour, two triangles a patch
        for i in range(n):
            c = panel(i, k)
            if c:
                if c not in p.palette: p.palette.append(c)
                for j in (0, 1): f = first + 2 * (k * n + i) + j; p.now['f'][f] = (*p.now['f'][f][:3], p.palette.index(c))


def cape(p, top, hem, open_top, open_hem, col, thick=.016, rows=4, cols=20, shade=1, fold=.035, ragged=.012, dip=0, z=.012, mirror=0):
    """A cape round the shoulders: top and hem are (height, half width, half depth), open at the front by these angles."""
    def at(k, t):
        u = k / rows; n = round(t * cols); gap = open_top + (open_hem - open_top) * u ** .7; a = 1.5 * pi + (t - .5) * (2 * pi - gap); f = 1 + fold * u * (1 if n % 2 else -1)
        w, d = (top[i] + (hem[i] - top[i]) * u ** .68 for i in (1, 2)); y = top[0] + (hem[0] - top[0]) * u ** 1.15 - (ragged * (n % 2) if k == rows else 0) - dip * u ** 3 * max(0, sin(a)) ** 3
        return (w * f * cos(a), y, d * f * sin(a) + z)
    p.drape((rows + 1, cols), at, col, thick, shade)


def brooch(p, c, d, r=.074):
    """A round brass clasp; gives back how to draw on it."""
    b = lying(c, d); p.plate(oval(r, r, 14), .018, BRASS, .006, b, 1, -.05); p.disc(tuple(Vector(c) + Vector(unit(d)) * .020), d, r * .98, .020, BRASS, 14, hole=r * .74)
    return b


def scalp(p, rings, col, n=18, square=3.0, shade=None):
    """Hair pressed to the head through rings (height, half width, half depth, shift z). Gives back on(angle, height, off): a place on it."""
    p.loft([(y, a, b, 0, z) for y, a, b, z in rings], col, n, square, shade=shade)
    def on(t, y, off=0):
        y = min(max(y, rings[0][0]), rings[-1][0])
        for a, b in zip(rings, rings[1:]):
            if a[0] <= y <= b[0]: u = (y - a[0]) / (b[0] - a[0]); w, d, z = (i + (j - i) * u for i, j in zip(a[1:], b[1:])); break
        e = 2 / square; c, s = cos(t), sin(t); return Vector(((w + off) * math.copysign(abs(c) ** e, c), y, z + (d + off) * math.copysign(abs(s) ** e, s)))
    return on


SLIM = .91
SHORT = [(0.935, 0.282, 0.18, -0.11), (0.975, 0.324, 0.215, -0.11), (1.08, 0.344, 0.235, -0.1), (1.27, 0.35, 0.255, -0.08), (1.35, 0.346, 0.315, -0.02), (1.43, 0.324, 0.325, -0.004), (1.51, 0.263, 0.268, -0.01), (1.565, 0.169, 0.17, -0.01), (1.585, 0.056, 0.05, -0.01)]


def chunk(p, o, d, w, h, out, col, shade=1, tip=.62, up=(0, 1, 0), sink=.05, bend=0):
    """One chunky piece of hair: a block with worn edges that grows from o towards d and gets narrower."""
    d = Vector(d).normalized(); up = Vector(up); up = up if abs(up.normalized().dot(d)) < .93 else Vector((0, .2, 1)); t = lying(o, d, tuple(up))
    p.block([(-sink, w * .82, h * .82), (out * .25, w, h), (out, w * tip, h * tip, 0, bend)], col, w * .28, 1, lip=.008, foot=False, turn=lambda v: t((v[0], v[2], v[1])), shade=shade)


def crop(p, on, col, rnd, rows, face=.62, size=.085, out=.075, droop=.35, tip=.62, wild=.10):
    """Chunks in rows (height, how many) round the head; none over the face below the hair line at 1.40."""
    for j, (y, n) in enumerate(rows):
        for i in range(n):
            t = 2 * pi * (i + .5 * (j % 2) + rnd.uniform(-.12, .12)) / n; c, s = cos(t), sin(t)
            if s > face and y < 1.40: continue
            if abs(c) > .75 and -.35 < s < .55 and y < 1.17: continue                                                       # the ear stays free
            o = on(t, y); top = max(0, (y - 1.42) / .16); d = Vector((c, .1 - droop + top * 1.5, s)); k = rnd.uniform(.88, 1.14)
            chunk(p, o, d + Vector([rnd.uniform(-wild, wild) for _ in range(3)]), size * k, size * k * .95, out * rnd.uniform(.85, 1.2), col, rnd.uniform(.88, 1.06), tip)


def around(p, on, low, high, off, col, n=18, a=0, b=2 * pi, shade=1):
    """A band laid round the hair between two heights (functions of the angle)."""
    vs, full = [], b - a > 6.2; m = n if full else n + 1
    for i in range(m):
        t = a + (b - a) * (i + (.5 if full else 0)) / n
        for h, o in ((low(t), -.03), (low(t) + .004, off), (high(t) - .004, off), (high(t), -.03)): vs.append(tuple(on(t, h, o)))
    p.skin(vs, 4, col, closed=full, shade=shade)


def goggles(p, c, d, brass=BRASS, lens='3f7f7b', pad='d0805c', r=1.0, n=16, shine=('a9cdc6', '5f9d92'), bridge='5f3325', spread=.150):
    p.block([(c[1] - .030, .07, .035, 0, c[2] + .008), (c[1] + .025, .07, .035, 0, c[2] - .008)], bridge, .015)
    for s in (-1, 1):
        o = Vector((s * spread, c[1], c[2])); t = lying(o, Vector((s * d[0], d[1], d[2])).normalized()); ring = lambda R, z: [t((R * r * cos(2 * pi * i / n), R * r * sin(2 * pi * i / n), z)) for i in range(n)]
        if pad: p.skin(ring(.122, -.07) + ring(.136, -.012) + ring(.132, .010) + ring(.112, .016), n, pad)
        vs = []
        for i in range(n): vs += [t((R * r * cos(2 * pi * i / n), R * r * sin(2 * pi * i / n), z)) for R, z in ((.080, -.05), (.082, .066), (.106, .068), (.115, .058), (.114, -.05))]
        p.skin(vs, 5, brass, closed=True); p.plate(oval(.084 * r, .084 * r, n), .046, lens, .012, t)
        for pts, c2 in (([(.012, .030), (.050, .012), (.058, .036), (.026, .056)], shine[0]), ([(-.045, -.052), (.012, -.060), (-.012, -.018)], shine[1])): p.plate([(x * r, y * r) for x, y in pts], .0485, c2, .001, t, 1, .045)


def star(r, k=.45, turn=0, n=5): return [((r if i % 2 == 0 else r * k) * -sin(pi * i / n + turn), (r if i % 2 == 0 else r * k) * cos(pi * i / n + turn)) for i in range(2 * n)][::-1][::-1]


def shape(p, t, outline, h, col, back=0, shade=1):
    """A flat piece of any outline that a point in its middle can see (stars, leaves): plate with a sharp edge."""
    p.plate(outline, h, col, .002, t, shade, back)


def bar(p, t, a, b, w, h, col, back=0, shade=1):
    """A straight flat strip from a to b in the plane of t."""
    d = unit((b[0] - a[0], b[1] - a[1])); n = (-d[1] * w, d[0] * w)
    p.plate([(a[0] - n[0], a[1] - n[1]), (b[0] - n[0], b[1] - n[1]), (b[0] + n[0], b[1] + n[1]), (a[0] + n[0], a[1] + n[1])], h, col, min(.004, w * .5), t, shade, back)


def blossom(p, t, c, r, h, petal='fdf0d5', heart='f0a832', n=5, back=0):
    for i in range(n):
        a = 2 * pi * i / n + .3; m = (c[0] + r * .60 * cos(a), c[1] + r * .60 * sin(a))
        p.plate([(m[0] + x * cos(a) - y * sin(a), m[1] + x * sin(a) + y * cos(a)) for x, y in oval(r * .44, r * .34, 6)], h, petal, r * .08, t, 1, back)
    p.plate([(c[0] + x, c[1] + y) for x, y in oval(r * .28, r * .28, 7)], h + r * .10, heart, r * .06, t, 1, back)


def anchor(p, t, c, r, h, col=BRASS, back=0):
    x, y = c; bar(p, t, (x, y - r * .82), (x, y + r * .55), r * .11, h, col, back); bar(p, t, (x - r * .42, y + r * .36), (x + r * .42, y + r * .36), r * .10, h * 1.05, col, back)
    p.disc(t((x, y + r * .76, h * .6)), Vector(t((0, 0, 1))) - Vector(t((0, 0, 0))), r * .24, h * .8, col, 8, hole=r * .11)
    pts = [(x + r * .82 * sin(a), y - r * .05 - r * .82 * cos(a)) for a in (-1.35, -.9, -.45, 0, .45, .9, 1.35)]
    for a, b in zip(pts, pts[1:]): bar(p, t, a, b, r * .11, h, col, back)
    for s in (-1, 1): e = pts[0 if s < 0 else -1]; p.plate([(e[0] - .20 * r, e[1] - .04 * r), (e[0] + .20 * r, e[1] - .04 * r), (e[0] + s * .06 * r, e[1] + .30 * r)], h, col, .002, t, 1, back)


def rope(p, pts, r, col, twist=1.0):
    """Rope as a row of leaning beads."""
    L = [0]
    for a, b in zip(pts, pts[1:]): L.append(L[-1] + math.dist(a, b))
    n = max(2, round(L[-1] / (r * 1.25)))
    for i in range(n + 1):
        w = L[-1] * i / n; k = next(j for j in range(len(pts) - 1) if w <= L[j + 1] + 1e-9); u = (w - L[k]) / (L[k + 1] - L[k]); a, b = Vector(pts[k]), Vector(pts[k + 1]); c = a.lerp(b, u); d = (b - a).normalized()
        side = d.cross(Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((1, 0, 0))).normalized(); lean = (d + side * .6 * twist).normalized()
        t = along(c - lean * r * .85, c + lean * r * .85); p.block([(0, r * .72, r * .72), (r * .85, r, r), (r * 1.7, r * .72, r * .72)], col, r * .5, 1, lip=r * .1, turn=t, shade=1 if i % 2 else .92)


def ribbon(p, pts, w, col, h=.008, shade=1, out=(0, 0, 1)): p.strap([(a, out) for a in pts], w, h, col, shade)


def hoop(p, c, d, r, thick, col=BRASS, n=12, m=6):
    """A ring of round bar."""
    d = Vector(unit(d)); u = Vector(unit(cross((0, 1, 0) if abs(d.y) < .9 else (1, 0, 0), d))); v = d.cross(u); vs = []
    for i in range(n):
        a = 2 * pi * i / n; e = u * cos(a) + v * sin(a)
        vs += [tuple(Vector(c) + e * (r + thick * cos(2 * pi * j / m)) + d * thick * sin(2 * pi * j / m)) for j in range(m)]
    p.skin(vs, m, col, closed=True)


def freckles(p, col, up=0, seed=1):
    rnd = random.Random(seed); p.painted.add(col)
    for s in (-1, 1):
        for x, y in ((.138, .008), (.163, .024), (.188, .006), (.152, -.017), (.180, -.021), (.204, .028), (.118, .022)): p.dot((s * x + rnd.uniform(-.006, .006), 1.075 + up + y + rnd.uniform(-.005, .005), .3412), .0058, .0052, col, 5)



def cap_flat(p, col, tilt=0, shade=1, brim=True):
    """A flat cap: a wide low crown that hangs over at the back and one side, and a short peak."""
    lean = lambda v: (v[0], v[1] + v[0] * tilt + .10 * v[2], v[2])
    rows = [(1.375, .375, .350, 0, -.01), (1.375, .420, .400, -.02, -.04), (1.455, .455, .440, -.04, -.06), (1.555, .400, .385, -.03, -.05), (1.615, .250, .245, -.02, -.02), (1.632, .06, .06, -.01, 0)]
    p.loft(rows, col, 14, 2.2, lean, shade=[.8 * shade, .92 * shade, shade, shade, shade, shade])
    if brim:
        vs = []
        for i in range(9):
            a = pi / 2 + (i / 8 - .5) * 2.0; c, s = cos(a), sin(a); k = 1 - .35 * abs(i / 4 - 1) ** 3
            for r, y in ((.30, 1.480), (.375 + .115 * k, 1.432), (.392 + .115 * k, 1.412), (.375 + .10 * k, 1.402), (.30, 1.425)): vs.append(lean((r * 1.0 * c, y + .010 - .03 * abs(c), r * s)))
        p.skin(vs, 5, col, shade=.9 * shade)


def cling(p, cx, x, y, up=(0, 1, 0)):
    """The spot on what is there already that the picture shows at this pixel: a plane to draw on."""
    t = pic(0); (u, v), = px(cx, (x, y)); o = Vector(t((u, v, 2))); d = (Vector(t((u, v, 0))) - o).normalized()
    hit, n, *_ = p.surface().ray_cast(o, d)
    if hit is None: raise ValueError(f'{p.name}: nothing at {x}, {y}')
    return lying(hit, -n if n.dot(d) > 0 else n, up)


def apron(p, rows, col, span=2.6, folds=10, turn=0, shade=1, thick=.012, fold=.02):
    """Cloth that hangs over the front only, through rows (height, half width, half depth)."""
    m = len(rows)
    def at(k, t):
        y, w, d = rows[k]; n = round(t * folds); a = pi / 2 + turn + (.5 - t) * span; f = 1 + fold * k / (m - 1) * (1 if n % 2 else -1); e = 2 / 2.3; c, s = cos(a), sin(a)
        return (w * f * math.copysign(abs(c) ** e, c), y, d * f * math.copysign(abs(s) ** e, s))
    p.drape((m, folds), at, col, thick, shade)


def rod(p, a, b, rings, col, n=12, shade=1):
    """Something turned on a lathe from a to b: rings (how far along, radius)."""
    t = along(a, b); L = math.dist(a, b)
    p.skin([t((r * cos(2 * pi * i / n), u * L, r * sin(2 * pi * i / n))) for u, r in rings for i in range(n)], n, col, shade=shade)


def beads(p, pts, r, col, shades=(1, .93), seg=1):
    """A thick strand of rounded pieces through the points (dreadlocks, braids)."""
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        q = r if not isinstance(r, (list, tuple)) else r[i]; L = math.dist(a, b)
        p.block([(-.01, q * .92, q * .92), (L * .5, q, q), (L + .004, q * .92, q * .92)], col, q * .62, seg, lip=q * .16, turn=along(a, b), shade=shades[i % len(shades)])


def curl(p, pts, w, col, h=None, shades=(1, .94)):
    """A lock of wavy hair: chunks from point to point, narrower towards the tip."""
    m = len(pts) - 1
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        k = 1 - .45 * i / m; q = 1 - .45 * (i + 1) / m; L = math.dist(a, b); g = (h or w * .8)
        p.block([(-.018, w * k, g * k), (L * .55, w * k * 1.06, g * k * 1.06), (L + .012, w * q, g * q)], col, w * k * .4, 1, lip=.006, turn=along(a, b), shade=shades[i % 2])


def disk_hat(p, rings, col, lean, n=16, square=2.0, shade=None, wave=None): p.loft(rings, col, n, square, lean, wave, shade=shade)


def trace(p, cx, pts, r, col, n=4, step=26, lift=.6):
    """A line of embroidery or trim on what is there already, along pixels of the picture."""
    out = []
    for a, b in zip(pts, pts[1:]):
        k = max(1, round(math.dist(a, b) / step)); out += [cling(p, cx, a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k)((0, 0, r * lift)) for i in range(k)]
    p.tube([*out, cling(p, cx, *pts[-1])((0, 0, r * lift))], r, col, n)


def spike(p, a, b, w, col, shade=1, tip=.40, h=None): chunk(p, a, Vector(b) - Vector(a), w, h or w * .85, math.dist(a, b), col, shade, tip, sink=.03)


def scarf(p, col, rounds=((.862, .195, .165, .046, 1), (.925, .170, .150, .042, .96)), tilt=.018):
    """Thick rounds of wool about the neck: (height, half width, half depth, how thick, shade)."""
    for y, a, b, r, k in rounds:
        vs = []
        for i in range(16):
            t = 2 * pi * i / 16; c, s = cos(t), sin(t); o = Vector((a * c, y + tilt * sin(t + 2.2) + .004 * (-1) ** i, b * s + .01)); e = Vector((c, 0, s)); vs += [tuple(o + e * r * .75 * m + Vector((0, r * l, 0))) for m, l in ((-1, -.6), (.3, -1), (1, -.35), (1, .45), (.3, 1), (-1, .7))]
        p.skin(vs, 6, col, closed=True, shade=k)


def neckerchief(p, K=(.020, .775, .205), col='cloth', tails=((-.075, -.150), (.090, -.130))):
    """A cloth round the neck, tied in front with two short tails."""
    p.block([(.850, .172, .142, 0, .004), (.888, .160, .134), (.925, .112, .100, 0, -.006)], col, .08, 3, lip=.012, shade=.95)
    for s in (-1, 1): p.strap([((s * .150, .880, .075), (s, .8, .6)), ((s * .085, .845, .165), (s * .3, .5, 1)), ((s * .015, .785, .195), (0, .3, 1))], .042, .014, col)
    K = Vector(K); p.block([(-.030, .034, .026), (.030, .034, .026)], col, .014, 1, lip=.010, turn=lying(tuple(K), (0, 0, 1)))
    for x, y in tails: p.plate([(-.018, 0), (x - .040, y * .55), (x, y), (x + .042, y * .55), (.018, 0)], .022, col, .008, lambda v: (K.x + v[0], K.y - .015 + v[1], K.z - .035 + v[2]), .97 if x < 0 else 1.0, 0)


def flask(p, c, r, up=(0, 1, 0), glass='bfd6d2', liquid='3fc7ab', cork='b9763c', neck=1.55):
    """A round bottle, half full; c is the middle of the glass ball."""
    up = Vector(up).normalized(); c = Vector(c); q = lambda *ys: [(math.sqrt(max(0, 1 - y * y)) * r) for y in ys]; at = lambda y: tuple(c + up * r * y); L = 1.92
    lo = (-.96, -.75, -.4, 0, .16); rod(p, at(-.96), at(.16), [((y + .96) / 1.12, w) for y, w in zip(lo, q(*lo))], liquid, 14)
    hi = (.16, .45, .75, .90); rod(p, at(.16), at(neck), [*(((y - .16) / (neck - .16), w) for y, w in zip(hi, q(*hi))), (1, r * .33)], glass, 14); rod(p, at(neck - .10), at(neck + .10), ((0, r * .46), (.5, r * .52), (1, r * .46)), 'dbe6e0', 12); rod(p, at(neck + .06), at(neck + .50), ((0, r * .36), (1, r * .42)), cork, 10)
    f = Vector((-sin(TURN), 0, cos(TURN)))
    for x, y, k in ((-.45, -.05, .09), (.2, -.35, .07), (.5, .02, .10), (-.15, -.62, .06), (.55, -.5, .06)): u = Vector((cos(TURN), 0, sin(TURN))); z = math.sqrt(1 - x * x - y * y); p.ball(tuple(c + (u * x + up * y + f * z) * r * .985), r * k, 'e6fff4', 0, fine=False)
