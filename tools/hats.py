"""Hats for the 16 villagers: python3 tools/hats.py writes site/hats.json. The six models are in tools/hat_shop.py (needs bpy);
this file holds the simplest shapes and what a hat does to each villager's hair.

Same format and faceted look as the villagers in site/islanders.json (metres times 10000, y up, z to the front, in the
space of the head), so site/islanders.js draws them with the same material. 'cloth' is the colour of the player's outfit.
Names and prices: RULES.hats in site/net.js. `heads` says what gives way under a hat: a villager's own hat comes off,
hair is pressed flat below LINE (in site/islanders.js) and high buns slide down beside the ears.
"""
import json, math, random
from math import cos, pi, sin
from pathlib import Path

SITE = Path(__file__).resolve().parents[1] / 'site'
RX, RZ, BASE = .435, .405, .43        # half width, half depth and height of the opening: a finger wider than the widest hair


class Hat:
    def __init__(self, seed):
        self.rnd = random.Random(seed); self.palette = []; self.parts = {}; self.part('hat')

    def part(self, name, pivot=(0, 0, 0)):
        """What follows belongs to this mesh; it turns around its pivot."""
        self.now = self.parts.setdefault(name, dict(pivot=pivot, v=[], f=[], ao=[]))

    def add(self, verts, faces, col, shade=None):
        p = self.now; n = len(p['v']); m = [sum(c) / len(verts) for c in zip(*verts)]
        rel = [[a - b for a, b in zip(v, m)] for v in verts]
        if sum(sum(a * b for a, b in zip(rel[f[0]], cross(rel[f[1]], rel[f[2]]))) for f in faces) < 0: faces = [f[::-1] for f in faces]      # every piece looks outwards
        if col not in self.palette: self.palette.append(col)
        p['v'] += [tuple(a - b for a, b in zip(v, p['pivot'])) for v in verts]
        p['ao'] += shade or [1] * len(verts)
        p['f'] += [(*(n + i for i in f), self.palette.index(col)) for f in faces]

    def loft(self, rings, col, n=16, square=2.5, turn=None, wave=None, cap=(True, True), shade=None):
        """Rings (height, half width, half depth, shift x, shift z) joined into one skin. square 2: round, more: a rounded box."""
        vs, fs, sh = [], [], []
        for k, r in enumerate(rings):
            y, a, b, cx, cz = (*r, 0, 0)[:5]
            for i in range(n):
                t = 2 * pi * (i + .5) / n; c, s = cos(t), sin(t); e = 2 / square
                dy, dr = wave(k, t, i) if wave else (0, 1)
                vs.append((cx + dr * a * math.copysign(abs(c) ** e, c), y + dy, cz + dr * b * math.copysign(abs(s) ** e, s)))
                sh.append(shade[k] if shade else 1)
        for k in range(len(rings) - 1):
            for i in range(n):
                a, b, c, d = k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i
                fs += [(a, d, c), (a, c, b)]
        for k, on in ((0, cap[0]), (len(rings) - 1, cap[1])):
            if on:
                ring = [k * n + i for i in range(n)]; m = len(vs)
                vs.append(tuple(sum(vs[i][q] for i in ring) / n for q in range(3))); sh.append(sh[k * n])
                fs += [(m, ring[i], ring[(i + 1) % n]) if k == 0 else (m, ring[(i + 1) % n], ring[i]) for i in range(n)]
        if turn: vs = [turn(v) for v in vs]
        self.add(vs, fs, col, sh)

    def ball(self, c, r, col, rough=0, squash=(1, 1, 1), fine=True):
        """A faceted ball: 80 triangles like the villagers' curls, 20 when it is small."""
        g = (1 + 5 ** .5) / 2
        vs = [(-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1)]
        fs = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
        mid = {}
        def half(a, b):
            k = (min(a, b), max(a, b))
            if k not in mid: mid[k] = len(vs); vs.append(tuple((p + q) / 2 for p, q in zip(vs[a], vs[b])))
            return mid[k]
        if fine and r > .045: fs = [t for a, b, d in fs for x, y, z in [(half(a, b), half(b, d), half(d, a))] for t in ((a, x, z), (b, y, x), (d, z, y), (x, y, z))]
        out = []
        for v in vs:
            L = math.hypot(*v); k = r * (1 + self.rnd.uniform(-rough, rough))
            out.append(tuple(o + q / L * k * s for o, q, s in zip(c, v, squash)))
        self.add(out, fs, col)

    def tube(self, pts, r, col, n=7, ends=(1, 1)):
        """A pipe through points; ends: how wide it is at both ends."""
        vs, fs = [], []
        for k, p in enumerate(pts):
            a, b = pts[max(0, k - 1)], pts[min(len(pts) - 1, k + 1)]; d = unit([q - o for o, q in zip(a, b)])
            u = unit(cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0))); w = cross(d, u)
            q = r * (ends[0] + (ends[1] - ends[0]) * k / (len(pts) - 1))
            vs += [tuple(p[j] + q * (cos(t) * u[j] + sin(t) * w[j]) for j in range(3)) for t in (2 * pi * i / n for i in range(n))]
        for k in range(len(pts) - 1):
            for i in range(n):
                a, b, c, d = k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i
                fs += [(a, b, c), (a, c, d)]
        for k, s in ((0, -1), (len(pts) - 1, 1)):
            m = len(vs); vs.append(pts[k]); ring = [k * n + i for i in range(n)]
            fs += [(m, ring[i], ring[(i + 1) % n])[::s] for i in range(n)]
        self.add(vs, fs, col)

    def disc(self, c, d, r, h, col, n=12, teeth=0, hole=0):
        """A coin, lens or gear: middle c, facing d, radius r, thickness h."""
        d = unit(d); u = unit(cross((0, 1, 0), d)); w = cross(d, u); m = n * (4 if teeth else 1)
        rad = [r * (1 if not teeth or i % 4 in (0, 1) else .76) for i in range(m)]
        at = lambda q, i, z: tuple(c[j] + d[j] * z + q * (cos(2 * pi * i / m) * u[j] + sin(2 * pi * i / m) * w[j]) for j in range(3))
        vs = [at(q, i, z) for z in (-h / 2, h / 2) for q_ in (0, 1) for i in range(m) for q in [rad[i] if q_ else hole]]
        fs = []
        for i in range(m):
            j = (i + 1) % m; B = lambda k, i: k * m + i                       # 0 back hole, 1 back rim, 2 front hole, 3 front rim
            for a, b, e, f in ((B(1, i), B(1, j), B(3, j), B(3, i)), (B(2, i), B(3, i), B(3, j), B(2, j)), (B(0, i), B(0, j), B(1, j), B(1, i))) + (((B(0, j), B(0, i), B(2, i), B(2, j)),) if hole else ()):
                fs += [(a, b, e), (a, e, f)]
        self.add(vs, fs, col)

    def leaf(self, root, tip, w, col):
        """A folded leaf or feather, thick enough to be seen from both sides."""
        d = [b - a for a, b in zip(root, tip)]; s = unit(cross(d, (0, 0, 1))); n = unit(cross(s, d)); m = [a + .5 * b for a, b in zip(root, d)]
        L, R = ([m[j] + k * w * s[j] for j in range(3)] for k in (-1, 1)); U, D = ([m[j] + k * n[j] for j in range(3)] for k in (.035 * w / .06, .012))
        vs = [tuple(p) for p in (root, L, tip, R, U, D)]
        self.add(vs, [(0, 3, 4), (3, 2, 4), (2, 1, 4), (1, 0, 4), (3, 0, 5), (2, 3, 5), (1, 2, 5), (0, 1, 5)], col)

    def out(self):
        return dict(palette=self.palette, parts={n: [q(p['pivot']), [i for v in p['v'] for i in q(v)], [i for f in p['f'] for i in f], [round(255 * a) for a in p['ao']]] for n, p in self.parts.items()})


def q(v): return [round(a * 10000) for a in v]
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def unit(a): L = math.hypot(*a); return tuple(p / L for p in a)
def lean(deg, x=0, y=BASE):
    """The upper part tips to the side, the opening stays level."""
    t = math.tan(math.radians(deg)); return lambda v: (v[0] + max(0, v[1] - y) * t + x, v[1], v[2])


def runs(ids):
    """[3, 4, 5, 9] -> [[3, 5], [9, 9]]"""
    out = []
    for i in sorted(ids):
        if out and out[-1][1] == i - 1: out[-1][1] = i
        else: out.append([i, i])
    return out


def heads():
    """For every villager the vertices of the head that vanish under a hat, and the buns that slide down."""
    out = {}
    for m in json.loads((SITE / 'islanders.json').read_text()):
        _, vs, fs = m['parts']['head'][:3]
        pts = [tuple(vs[i:i + 3]) for i in range(0, len(vs), 3)]; up = list(range(len(pts))); seen = {}
        def root(a):
            while up[a] != a: up[a] = up[up[a]]; a = up[a]
            return a
        for i, p in enumerate(pts): up[root(i)] = root(seen.setdefault(p, i))
        colour = {}
        for i in range(0, len(fs), 4):
            a, b, c, k = fs[i:i + 4]; up[root(a)] = root(b); up[root(b)] = root(c); colour[a] = m['palette'][k]
        groups = {}
        for i in range(len(pts)): groups.setdefault(root(i), []).append(i)
        G = [dict(v=g, c={colour[i] for i in g if i in colour}, lo=[min(pts[i][j] for i in g) / 10000 for j in range(3)], hi=[max(pts[i][j] for i in g) / 10000 for j in range(3)]) for g in groups.values()]
        hair = {m['hair']} if 'hair' in m else next((g['c'] for g in G if g['lo'][2] < -.32 and g['lo'][1] < .07 and g['hi'][0] - g['lo'][0] > .6 and g['c'] != {'cloth'}), None)
        skin = G[0]['c']
        for a, b in m.get('buns', []):                                    # tools/villagers.py says which points are a bun: it slides down in one piece
            own = [g for g in G if a <= g['v'][0] <= b]; G = [g for g in G if g not in own]
            G.append(dict(bun=True, v=sorted(i for g in own for i in g['v']), c=hair, lo=[min(g['lo'][j] for g in own) for j in range(3)], hi=[max(g['hi'][j] for g in own) for j in range(3)]))
        buns = [g for g in G if g['c'] == hair and g['hi'][1] > .55 and (g['hi'][0] > .55 or g['lo'][0] < -.55 or g['lo'][2] < -.5)]
        if 'hair' in m: buns = [g for g in buns if g.get('bun')]              # these say themselves what is a bun; only that slides
        hide, drop = [], []
        for g in G:
            inside = next((b for b in buns if b is g or 'hair' not in m and all(g['lo'][j] > b['lo'][j] - .02 and g['hi'][j] < b['hi'][j] + .02 for j in range(3))), None)
            if inside and m['name'] == 'Nell': hide.append(g)                        # no bun and no ribbon under a hat (Tina, 2026-12-26)
            elif inside and g['c'] == hair: drop += [[*r, round((inside['hi'][1] - .46) * 10000)] for r in runs(g['v'])]
            elif m['name'] == 'Moss': hide += [g] if g['lo'][1] > .6 else []                         # the hood stays, the hat goes over it
            elif m['name'] == 'Bea' and g['c'] != hair and g['c'] != skin and g['lo'][1] > -.1 and max(abs(g['lo'][0]), abs(g['hi'][0])) > .33: hide.append(g)     # the flaps go with the cap
            elif m['name'] == 'Wren' and g['c'] != hair and g['c'] != skin and g['lo'][1] > -.1 and max(abs(v) for v in (g['lo'][0], g['hi'][0], g['lo'][2], g['hi'][2])) > .34: hide.append(g)     # the straw lines of the brim, which hangs low
            elif (g['c'] != hair and g['c'] != skin and g['hi'][1] > .465) or g['lo'][1] > .46: hide.append(g)
        out[m['name']] = dict(hide=runs([i for g in hide for i in g['v']]), drop=drop)
        print(m['name'], len(G), 'pieces,', len(hide), 'off,', len(buns), 'lower')
    return out


if __name__ == '__main__':
    from hat_shop import HATS
    for n, h in HATS.items(): print(n, sum(len(p[2]) // 4 for p in h['parts'].values()), 'triangles')
    (SITE / 'hats.json').write_text(json.dumps(dict(hats=HATS, heads=heads()), separators=(',', ':')))
