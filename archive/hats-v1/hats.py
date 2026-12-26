"""Hats for the 16 villagers: python3 tools/hats.py writes site/hats.json (plain Python, no Blender).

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


BRASS, DARK = 'ffb538', '4a2922'


def beanie():
    h = Hat(1)
    rib = lambda k, t, i: (0, 1.05 if i % 2 else .985)
    h.loft([(.62, RX + .005, RZ + .005), (.72, RX - .03, RZ - .03), (.81, .31, .29), (.865, .18, .17), (.885, .05, .05)], 'cloth', 24, 2.4, wave=lambda k, t, i: (0, 1.02 if i % 2 else .985), cap=(False, True), shade=[.8, 1, 1, 1, .85])
    h.loft([(BASE, RX + .015, RZ + .015), (BASE + .02, RX + .04, RZ + .04), (.60, RX + .045, RZ + .045), (.63, RX + .005, RZ + .005)], 'ffe3b0', 24, 2.5, wave=rib, shade=[.75, .95, 1, .8])
    h.ball((0, .955, 0), .115, 'ffe3b0', .10)
    return h


def straw():
    h = Hat(2)
    droop = lambda k, t, i: ((-.035 * sin(t) ** 2 + .025 * sin(3 * t + .6) + h.rnd.uniform(-.006, .006)) if k in (1, 2) else 0, 1)
    h.loft([(BASE + .02, RX, RZ), (BASE + .01, .66, .62), (BASE + .045, .67, .63), (BASE + .065, RX, RZ)], 'e6ae56', 18, 2.1, wave=droop, shade=[.6, .8, 1, .85])
    h.loft([(BASE, RX, RZ), (.60, RX - .02, RZ - .02), (.70, RX - .06, RZ - .06), (.745, .27, .25)], 'ecb95c', 18, 2.4, shade=[.8, 1, 1, 1])
    h.loft([(BASE + .05, RX + .014, RZ + .014), (BASE + .145, RX + .006, RZ + .006)], 'cloth', 18, 2.4)
    for x, y, r in ((.10, .535, .068), (.255, .515, .056)):          # two daisies stuck in the band
        z = .405 * (1 - (abs(x) / .44) ** 2.4) ** (1 / 2.4) + .03
        for i in range(6): a = 2 * pi * i / 6; h.ball((x + r * cos(a), y + r * sin(a), z), r * .56, 'fff4dc', 0, (1, 1, .5))
        h.ball((x, y, z + .016), r * .5, BRASS)
    h.leaf((.03, .50, .43), (-.12, .57, .44), .05, '679241'); h.leaf((.31, .50, .37), (.42, .58, .33), .05, '679241')
    return h


def acorn():
    h = Hat(3); tip = lean(5)
    h.loft([(BASE, RX, RZ), (BASE + .03, RX + .05, RZ + .05), (.56, RX + .05, RZ + .05), (.70, .40, .375), (.81, .26, .245), (.865, .10, .10)], '7a4a26', 16, 2.2, tip, shade=[.6, .8, .8, .8, .8, 1])
    for row, (y, a, n) in enumerate(((.475, RX + .045, 15), (.56, RX + .050, 15), (.645, .435, 13), (.725, .36, 11), (.795, .26, 8), (.845, .15, 5))):      # scales, each row between those below
        for i in range(n):
            t = 2 * pi * (i + row % 2 / 2) / n; c, s = cos(t), sin(t)
            h.ball(tip((a * c, y, a * .94 * s)), .098, ('b0733a', 'bd8246', 'a5682f')[h.rnd.randrange(3)], .05, (.55 + .45 * abs(s), .62, .55 + .45 * abs(c)), fine=False)
    h.tube([tip(p) for p in ((0, .85, 0), (.01, .94, 0), (.06, 1.02, .01))], .042, '663821', 7, (1.2, .9))
    h.leaf(tip((.02, .92, .02)), (.34, 1.04, .10), .085, '98bd27'); h.leaf(tip((.0, .91, .02)), (-.20, 1.0, .12), .06, '679241')
    return h


def mushroom():
    h = Hat(4); tip = lean(4)
    h.loft([(BASE, RX, RZ), (.50, RX + .01, RZ + .01), (.505, .60, .57)], 'ffe3b0', 20, 2.2, tip, lambda k, t, i: (0, 1.0 if i % 2 else .965), cap=(True, False), shade=[.8, .55, .85])
    dome = [(.50, .60, .57), (.535, .655, .62), (.60, .64, .605), (.70, .55, .52), (.79, .40, .38), (.85, .22, .21), (.87, .06, .06)]
    h.loft(dome, 'd8402f', 20, 2.1, tip, cap=(False, True), shade=[.7, .95, 1, 1, 1, 1, 1])
    def skin(y):
        for (y0, a0, b0), (y1, a1, b1) in zip(dome, dome[1:]):
            if y0 <= y <= y1: u = (y - y0) / (y1 - y0); return a0 + (a1 - a0) * u, b0 + (b1 - b0) * u
    for t, y, r in ((1.25, .62, .085), (.35, .70, .07), (2.25, .69, .075), (1.7, .79, .055), (3.1, .61, .08), (4.0, .70, .075), (4.9, .62, .085), (5.7, .61, .07), (5.2, .78, .06), (.75, .60, .05), (3.6, .80, .05)):
        a, b = skin(y); h.ball(tip((.985 * a * cos(t), y, .985 * b * sin(t))), r, 'fff4dc', .05, (1 - .5 * abs(cos(t)), .75, 1 - .5 * abs(sin(t))))
    return h


def teapot():
    h = Hat(5); tip = lean(5); pot, trim = 'cf7a45', BRASS
    h.loft([(BASE, RX + .01, RZ + .01), (BASE + .015, RX + .05, RZ + .05), (.50, RX + .05, RZ + .05), (.515, RX, RZ)], trim, 18, 2.4, shade=[.75, .95, 1, .7])
    h.loft([(.505, RX - .01, RZ - .01), (.58, .475, .445), (.70, .485, .455), (.80, .42, .395), (.875, .27, .255)], pot, 18, 2.15, tip, cap=(False, False), shade=[.65, .95, 1, 1, .9])
    h.loft([(.862, .30, .285), (.885, .31, .295), (.90, .285, .27), (.94, .17, .16), (.955, .05, .05)], trim, 18, 2.1, tip, shade=[.7, 1, 1, 1, .8])
    h.ball(tip((0, .995, 0)), .055, 'fff4dc')
    h.tube([tip(p) for p in ((.40, .60, .06), (.56, .64, .08), (.63, .75, .09), (.72, .84, .10))], .085, pot, 8, (1.15, .55)); h.tube([tip(p) for p in ((.705, .825, .098), (.735, .858, .102))], .062, trim, 8)
    a = [(-.42, .78, 0), (-.58, .83, 0), (-.68, .74, 0), (-.64, .61, 0), (-.44, .56, 0)]
    h.tube([tip(p) for p in a], .045, DARK, 7)
    for t in (.9, 1.57, 2.24): h.ball(tip((.47 * cos(t), .66, .455 * sin(t) + .005)), .045, 'fff4dc', 0, (1, 1, .5)); h.ball(tip((.47 * cos(t), .66, .455 * sin(t) + .028)), .02, trim)
    return h


def inventor():
    h = Hat(6); tip = lean(6); felt = '4b3150'
    curl = lambda k, t, i: ((.06 * cos(t) ** 2) if k in (1, 2) else 0, 1)
    h.loft([(BASE + .01, RX, RZ), (BASE, .60, .55), (BASE + .045, .615, .565), (BASE + .06, RX, RZ)], felt, 20, 2.15, wave=curl, shade=[.55, .8, 1, .75])
    h.loft([(BASE, RX, RZ), (.60, RX - .025, RZ - .025), (.82, RX - .03, RZ - .03), (.98, RX + .03, RZ + .03), (1.0, RX + .01, RZ + .01), (.985, RX - .06, RZ - .06)], felt, 20, 2.4, tip, shade=[.7, 1, 1, 1, 1, .7])
    h.loft([(BASE + .045, RX + .015, RZ + .015), (.575, RX - .002, RZ - .002)], '8c4825', 20, 2.4, tip)
    for y in (BASE + .055, .565): h.loft([(y - .012, RX + .018 - (y - .47) * .12, RZ + .018 - (y - .47) * .12), (y + .012, RX + .016 - (y - .47) * .12, RZ + .016 - (y - .47) * .12)], BRASS, 20, 2.4, tip)
    for s in (-1, 1):                                                     # goggles on the band
        c = (s * .135 + .02, .545, .425); d = (s * .16, .12, 1)
        h.disc(c, d, .128, .09, '8c4825', 12); h.disc([p + q * .05 for p, q in zip(c, unit(d))], d, .118, .05, BRASS, 12, hole=.08); h.disc([p + q * .05 for p, q in zip(c, unit(d))], d, .085, .03, '59c9c4', 12)
        h.ball((c[0] - .03, c[1] + .032, c[2] + .072), .018, 'e9fffb', 0, (1, 1, .4))
    h.tube([(-.01, .55, .47), (.05, .55, .47)], .022, BRASS, 6)
    pipe = [(-.40, .56, .02), (-.50, .60, .02), (-.50, .80, .02), (-.50, 1.10, .02)]    # a little chimney at the side
    h.tube([tip(p) for p in pipe], .042, 'cf7a45', 8); h.tube([tip(p) for p in ((-.50, 1.07, .02), (-.50, 1.13, .02), (-.50, 1.15, .02))], .062, BRASS, 8)
    h.disc(tip((.21, .72, .355)), (.33, 0, 1), .03, .16, DARK, 8)
    h.part('gear', tip((.225, .72, .40))); h.disc(tip((.225, .72, .40)), (0, 0, 1), .135, .045, BRASS, 9, teeth=1, hole=.045)
    h.part('gear2', tip((.045, .82, .41))); h.disc(tip((.045, .82, .41)), (0, 0, 1), .088, .04, 'cf7a45', 6, teeth=1, hole=.03)
    return h


HATS = {f.__name__: f().out() for f in (beanie, straw, acorn, mushroom, teapot, inventor)}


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
            if inside and g['c'] == hair: drop += [[*r, round((inside['hi'][1] - .46) * 10000)] for r in runs(g['v'])]
            elif m['name'] == 'Moss': hide += [g] if g['lo'][1] > .6 else []                         # the hood stays, the hat goes over it
            elif m['name'] == 'Bea' and g['c'] != hair and g['c'] != skin and g['lo'][1] > -.1 and max(abs(g['lo'][0]), abs(g['hi'][0])) > .33: hide.append(g)     # the flaps go with the cap
            elif m['name'] == 'Wren' and g['c'] != hair and g['c'] != skin and g['lo'][1] > -.1 and max(abs(v) for v in (g['lo'][0], g['hi'][0], g['lo'][2], g['hi'][2])) > .34: hide.append(g)     # the straw lines of the brim, which hangs low
            elif (g['c'] != hair and g['c'] != skin and g['hi'][1] > .465) or g['lo'][1] > .46: hide.append(g)
        out[m['name']] = dict(hide=runs([i for g in hide for i in g['v']]), drop=drop)
        print(m['name'], len(G), 'pieces,', len(hide), 'off,', len(buns), 'lower')
    return out


if __name__ == '__main__':
    for n, h in HATS.items(): print(n, sum(len(p[2]) // 4 for p in h['parts'].values()), 'triangles')
    (SITE / 'hats.json').write_text(json.dumps(dict(hats=HATS, heads=heads()), separators=(',', ':')))
