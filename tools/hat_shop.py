"""The six hats the tailor sells, box modelled like the villagers (tools/villager_box.py): cubes and rings with worn edges,
panels that run a little unevenly, soft shade baked in. tools/hats.py writes them to site/hats.json.

Space of the head: metres, y up, chin at 0, z to the front. Every hat fits all 16 villagers, because the opening is
always the same (RX, RZ, BASE in tools/hats.py). 'cloth' is the colour of the player's outfit.
"""
import math, random
from math import cos, pi, sin

from villager_kit import Villager, blossom, lying, oval, rod
from villager_box import cube, goggle, line, nugget, rows
from mathutils import Vector
from hats import BASE, RX, RZ, lean

CREAM, BRASS, GLOW, WOOD, LEATHER = 'f3dcb4', 'eeab36', 'ffcf62', '5f3a28', '7d4a33'


def ring(a, b, y, n, square=2.3, wild=0, rnd=None, tip=None, dx=0, dz=0, half=.5, wave=None):
    """n points round a head: half widths a and b. wild: how far each one may stray; wave(angle): height added."""
    out = []
    for i in range(n):
        t = 2 * pi * (i + half) / n; j = [rnd.uniform(-wild, wild) for _ in range(3)] if wild else (0, 0, 0); c, s = cos(t), sin(t); e = 2 / square
        v = ((a + j[0]) * math.copysign(abs(c) ** e, c) + dx, y + j[1] + (wave(t) if wave else 0), (b + j[2]) * math.copysign(abs(s) ** e, s) + dz); out.append(Vector(tip(v) if tip else v))
    return out


def evenly(a, b, n, square=2.3):
    """n places round a head at equal distances: (point, outwards, sideways)."""
    P = ring(a, b, 0, 720, square, half=0); far = [0]
    for u, v in zip(P, P[1:] + P[:1]): far.append(far[-1] + (v - u).length)
    out, k = [], 0
    for i in range(n):
        while far[k + 1] < far[-1] * (i + .5) / n: k += 1
        side = (P[(k + 1) % 720] - P[k]).normalized(); out.append((P[k], Vector((side.z, 0, -side.x)), side))
    return out


def seams(p, R, col='cloth', shade=.70, r=.003, skip=1, sink=.002, among=None):
    """Sewn lines up through the same point of every ring."""
    mid = sum((sum(q, Vector()) for q in R), Vector()) / sum(len(q) for q in R)
    for i in range(0, len(R[0]), skip):
        if among is None or i in among: line(p, [q[i] - (q[i] - mid).normalized() * sink for q in R], col, shade, r)


def round_(p, q, col, shade=.72, r=.003, sink=.002):
    mid = sum(q, Vector()) / len(q); w = [v - (v - mid).normalized() * sink for v in q]; line(p, w + w[:1], col, shade, r)


def make(seed): p = Villager('hat', 'cloth', seed); p.part('hat'); return p, random.Random(seed)


def done(p): p.bake(); p.thin(); return p


def beanie():
    """Knitted: fat ribs that run together at the top, a cuff of thick stitches, a bobble of wool."""
    p, rnd = make(1); n = 16; o = Vector((.02, .905, -.03))
    rows(p, [ring(RX - .01, RZ - .01, .52, 16), ring(.37, .345, .70, 16), ring(.24, .22, .82, 16), ring(.06, .06, .875, 16)], 'cloth', edge=0, shade=.55)
    for v, _, s in evenly(1, .934, n):
        j = rnd.uniform(-.008, .008); at = lambda a, b, y: Vector((a * v.x, y + j, a * v.z))
        way = [(at(.425, .398, .53), .086, .034), (at(.430 + j, .402 + j, .635), .087, .040), (at(.352, .328, .765), .070, .040), (at(.200, .185, .862), .043, .034), (at(.05, .05, .895), .015, .020)]
        cube(p, way, 'cloth', s, edge=.012, pull=(.34, rnd.uniform(-.1, .1), 0), shade=rnd.uniform(.94, 1.05))
    n = 18
    for q, u, s in evenly(RX * 1.055, RZ * 1.055, n):
        k = rnd.uniform(-.008, .008)
        way = [(q + Vector((0, .418 + k, 0)) - u * .012, .072, .036), (q + Vector((0, .455 + k, 0)) + u * .010, .081, .046), (q + Vector((0, .565 + k, 0)) + u * (.016 + k), .082, .050), (q + Vector((0, .612 + k, 0)) - u * .004, .070, .036)]
        cube(p, way, CREAM, s, edge=.013, pull=(.24, rnd.uniform(-.1, .1), 0), shade=rnd.uniform(.94, 1.04))
    m = 26; p.ball(tuple(o + Vector((0, .065, 0))), .085, CREAM, 0)
    for i in range(m):
        y = 1 - 2 * (i + .5) / m; h = i * 2.39996; e = Vector((math.sqrt(1 - y * y) * cos(h), y, math.sqrt(1 - y * y) * sin(h)))
        nugget(p, o + Vector((0, .070, 0)) + e * .078, e + Vector((0, .15, 0)), .044, .042, .050, CREAM, rnd.uniform(.93, 1.05), rnd, tip=.62, edge=.008)
    return done(p)


def straw():
    """Woven in blocks round a wide brim that hangs a little, a ribbon with a knot, two daisies and leaves."""
    p, rnd = make(2); STRAW, DARK, PALE = 'e9b65f', 'a8743a', 'c08a48'; n = 36
    J = [(rnd.uniform(-.018, .012), rnd.uniform(-.008, .008)) for _ in range(n // 2)]; sag = lambda a: -.040 * sin(a) ** 2 + .020 * sin(3 * a + .6)
    def brim(r, y, k=0):
        out = []
        for i in range(n):
            a = 2 * pi * (i // 2 + (.05 if i % 2 == 0 else .95)) / (n // 2); q = r + (J[i // 2][0] + (-.012 if i % 2 else 0)) * k; out.append(Vector((q * cos(a), y + (J[i // 2][1] + sag(a)) * k, q * .94 * sin(a))))
        return out
    rows(p, [brim(.40, BASE), brim(.54, BASE - .006, .3), brim(.672, BASE - .018, 1), brim(.690, BASE + .020, 1), brim(.54, BASE + .036, .3), brim(.40, BASE + .040)], STRAW, edge=.007, sharp=16)
    for r, y, k in ((.54, BASE - .008, .3), (.605, BASE - .012, .6)): round_(p, brim(r, y, k)[::2], DARK, .85, .0035, 0)
    round_(p, brim(.545, BASE + .036, .3)[::2], PALE, .85, .003, 0)
    for i in range(n // 2):
        for r0, r1, y0, y1, k0, k1, w in ((.46, .54, -.004, -.007, .1, .3, .5), (.54, .605, -.007, -.013, .3, .6, 0), (.605, .665, -.012, -.018, .6, 1, .5), (.45, .54, .038, .036, .1, .3, .5), (.54, .67, .036, .024, .3, 1, 0)):
            a = 2 * pi * (i + w) / (n // 2); line(p, [(r0 * cos(a), BASE + y0 + sag(a) * k0, r0 * .94 * sin(a)), (r1 * cos(a), BASE + y1 + sag(a) * k1, r1 * .94 * sin(a))], DARK if y0 < 0 else PALE, .85, .003)
    m = 16; tip = lean(3); C = [ring(a, b, y, m, 2.4, .006, rnd, tip) for a, b, y in ((RX, RZ, BASE + .01), (RX - .012, RZ - .012, .575), (.392, .365, .680), (.315, .292, .765), (.12, .11, .790))]; rows(p, C, STRAW, edge=.013, sharp=9)
    for q in C[1:4]: round_(p, q, PALE, .85, .0032, -.0005)
    for i in range(m): line(p, [C[2][i], C[3][i]], PALE, .85, .003); a, b = ((C[k][i] + C[k][i - 1]) / 2 for k in (1, 2)); line(p, [a, b], PALE, .85, .003); a, b = ((C[k][i] + C[k][i - 1]) / 2 for k in (3, 4)); line(p, [a, b], PALE, .85, .003)
    rows(p, [ring(RX + .020, RZ + .020, BASE + .035, m, 2.4, .003, rnd), ring(RX + .017, RZ + .017, BASE + .080, m, 2.4, .005, rnd), ring(RX + .010, RZ + .010, BASE + .135, m, 2.4, .003, rnd, tip)], 'cloth', edge=.010, sharp=9)
    # the ribbon's knot at the side, its ends over the brim
    k = Vector((-.165, .520, -.418)); e = Vector((-.25, 0, -1)).normalized(); s = Vector((1, 0, -.25)).normalized()
    for d, z in ((-1, 0), (1, 0)): cube(p, [(k + e * .02, .024, .020), (k + s * d * .070 + e * .050 + Vector((0, .040, 0)), .052, .030), (k + s * d * .125 + e * .030 + Vector((0, .020, 0)), .040, .022)], 'cloth', (0, 1, 0), edge=.010, pull=(.4, .1, 0), shade=1 - .05 * d)
    nugget(p, k + e * .030, e, .032, .034, .026, 'cloth', 1, rnd, tip=.8)
    for d in (-1, 1): cube(p, [(k + e * .03, .022, .010), (k + e * .13 + s * d * .05 + Vector((0, -.035, 0)), .036, .012), (k + e * (.27 + .03 * d) + s * d * .10 + Vector((0, -.080 - .02 * d, 0)), .042, .010)], 'cloth', s, edge=.005, pull=(.4, .2, .1), shade=.96 + .05 * d)
    d = Vector((.42, .20, 1)); leafy = '6b8a3c'
    for a, b, w in (((.13, .52, .43), (-.02, .60, .46), .055), ((.18, .56, .42), (.16, .69, .42), .046), ((.33, .50, .36), (.47, .57, .31), .052), ((.25, .49, .42), (.27, .45, .56), .042), ((.12, .49, .44), (.02, .46, .55), .042)): p.leaf(a, b, w, leafy)
    blossom(p, lying((.155, .530, .455), d), (0, 0), .100, .034, 'fbeed8', back=-.03); blossom(p, lying((.300, .515, .395), d + Vector((.4, 0, 0))), (0, 0), .078, .030, 'fbeed8', back=-.03)
    return done(p)


def acorn():
    """Woody scales laid like roof tiles, a bent stem, two leaves of the oak."""
    p, rnd = make(3); tip = lean(5)
    rows(p, [ring(a, b, y, 16, 2.2, 0, None, tip) for a, b, y in ((RX, RZ, BASE), (RX + .025, RZ + .025, BASE + .02), (RX + .020, RZ + .020, .57), (.385, .36, .70), (.25, .235, .81), (.08, .08, .865))], '6a3f24', edge=0, shade=.8)
    wood = ('b97d45', 'ab6e3a', 'c48a50', 'a1652f')
    for row, (y, a, n, w) in enumerate(((.470, RX + .022, 15, 1), (.555, RX + .030, 15, 1), (.640, .428, 13, 1), (.720, .355, 11, .98), (.788, .262, 8, .98), (.840, .155, 5, .95))):
        for i in range(n):
            t = 2 * pi * (i + row % 2 / 2 + rnd.uniform(-.05, .05)) / n; c, s = cos(t), sin(t); o = Vector((a * c, y + rnd.uniform(-.006, .006), a * .94 * s)); u = Vector((c, 0, s)); up = (Vector((0, 1, 0)) * max(.25, (.93 - y) * 1.9) - u * (y - .36) * 1.25).normalized(); out = (u + Vector((0, (y - .43) * 2.2, 0))).normalized()
            h = .066 * w; g = .092 * w
            pts = [(-g * .80, h * .95), (-g, h * .10), (-g * .55, -h * .85), (0, -h * 1.25), (g * .55, -h * .85), (g, h * .10), (g * .80, h * .95)]; side = up.cross(out).normalized(); j = [rnd.uniform(-.006, .006) for _ in pts]
            f = lambda x, v, z: Vector(tip(o + side * x + up * v + out * z)); low = lambda v: .040 - .024 * v / h
            rows(p, [[f(x, v, -.030) for x, v in pts], [f(x + q, v, low(v) * .62) for (x, v), q in zip(pts, j)], [f(x * .55 + q, v * .50 - h * .12, low(v * .5) + .012) for (x, v), q in zip(pts, j)]], wood[rnd.randrange(4)], edge=.007, sharp=32, shade=rnd.uniform(.95, 1.05))
    st = [Vector(tip(v)) for v in ((0, .84, 0), (.005, .93, .0), (.045, 1.01, .01), (.115, 1.065, .015))]; cube(p, list(zip(st, (.050, .038, .036, .046), (.050, .038, .036, .046))), WOOD, (0, 0, 1), edge=.014, pull=(.2, .1, .1))
    def oak(a, b, w, col, side):
        a, b = Vector(tip(a)), Vector(b); d = b - a; L = d.length; d.normalize(); u = d.cross(Vector((.15, .2, 1))).normalized(); q = u.cross(d); half = [(0, .10), (.14, .55), (.24, .34), (.40, .92), (.52, .52), (.68, .95), (.80, .55), (.92, .42)]
        for sg, k in ((1, 1.05), (-1, .90)):
            z = lambda x, v: a + d * L * x + u * sg * w * v + q * (-.45 * w * v - .05 * L * (2 * x - 1) ** 2)
            P = [z(0, 0)] + [z(x, v) for x, v in half] + [z(1, 0)]; mid = z(.5, .28); n = len(P); T = q * .012
            vs = [tuple(v + T) for v in P] + [tuple(v - T) for v in P] + [tuple(mid + T * 1.5), tuple(mid - T * 1.5)]; fs = []
            for i in range(n): e = (i + 1) % n; fs += [(2 * n, i, e), (2 * n + 1, n + e, n + i), (i, n + i, n + e), (i, n + e, e)]
            p.add(vs, fs, col, [k] * len(vs))
        line(p, [a + q * .012, a + d * L * .5 + q * .024, b + q * .004], '5d7a2c', .9, .006)
    oak((.03, .90, .03), (.400, 1.030, .16), .115, '9ab83c', 1); oak((-.01, .90, .03), (-.265, 1.035, .17), .095, '7a9a38', -1)
    return done(p)


def mushroom():
    """A toadstool: a cap with a wavy rim, gills under it, a ruffled skirt, spots that lie on it like buttons."""
    p, rnd = make(4); tip = lean(4); RED = 'd5432f'; n = 18; sag = lambda a: .020 * sin(2 * a + .5) + .014 * sin(5 * a)
    prof = [(.50, .465, .515, 0), (.655, .620, .485, 1), (.680, .645, .520, 1), (.660, .625, .590, .7), (.570, .540, .705, .3), (.420, .395, .800, .1), (.215, .205, .862, 0), (.05, .05, .880, 0)]
    D = [ring(a, b, y, n, 2.1, .009 if 0 < i < 7 else 0, rnd, tip, wave=lambda t, k=k: sag(t) * k) for i, (a, b, y, k) in enumerate(prof)]; rows(p, D, RED, edge=.016, sharp=10)
    for i in range(0, n, 2): line(p, [D[k][i] for k in (3, 4, 5, 6)], RED, .80, .003)
    # gills: thin leaves of flesh under the cap, between the skirt and the rim
    rows(p, [ring(RX - .02, RZ - .02, .470, n, 2.2, 0, None, tip), ring(.640, .605, .492, n, 2.1, 0, None, tip, wave=sag), ring(.640, .605, .500, n, 2.1, 0, None, tip, wave=sag), ring(RX - .02, RZ - .02, .515, n, 2.2, 0, None, tip)], 'e3c49a', edge=0, shade=.78)
    for i in range(44):
        t = 2 * pi * (i + .5) / 44; c, s = cos(t), sin(t); cube(p, [(tip((.425 * c, .468, .398 * s)), .007, .016), (tip((.630 * c, .487 + sag(t), .596 * s)), .007, .010)], CREAM, (-s, 0, c), edge=.002, shade=rnd.uniform(.9, 1.02))
    m = 20; rows(p, [ring(RX - .01, RZ - .01, BASE + .045, m, 2.3), ring(RX + .055, RZ + .055, BASE - .008, m, 2.3, .006, rnd, wave=lambda t: .020 * sin(7 * t)), ring(RX + .060, RZ + .060, BASE + .014, m, 2.3, .004, rnd, wave=lambda t: .020 * sin(7 * t)), ring(RX + .005, RZ + .005, BASE + .070, m, 2.3)], CREAM, edge=.007, sharp=20)
    tree = p.surface()
    for t, y, r in ((1.30, .625, .098), (.42, .700, .078), (2.20, .690, .088), (1.62, .800, .066), (3.05, .620, .090), (3.95, .690, .086), (4.85, .615, .098), (5.65, .640, .080), (5.15, .790, .070), (.80, .585, .050), (3.50, .800, .056), (1.88, .580, .044), (2.62, .575, .052), (5.95, .575, .046), (4.35, .580, .046), (.0, .800, .050)):
        o = Vector((cos(t), 0, sin(t))); hit, nn, *_ = tree.ray_cast(Vector(tip((0, y, 0))) + o * 1.2 + Vector((0, .30 * (y - .50) * 4, 0)), (-o - Vector((0, .25 * (y - .50) * 4, 0))).normalized())
        if hit is None: continue
        f = lying(tuple(hit), tuple(nn)); q = 7; a0 = rnd.uniform(0, 1); O = [(r * k * cos(a0 + 2 * pi * i / q), r * k * .92 * sin(a0 + 2 * pi * i / q)) for i in range(q) for k in (rnd.uniform(.86, 1.08),)]
        rows(p, [[f((x * k, v * k, z)) for x, v in O] for k, z in ((1.0, -.035), (1.0, .012), (.62, .030))], 'fbecd2', edge=.008, sharp=15)
    return done(p)


def teapot():
    """Beaten copper, a brass foot and lid, a spout that curls, a dark handle, rivets."""
    p, rnd = make(5); tip = lean(5); POT, DEEP = 'cc7646', '9a5232'; n = 14
    R = lambda a, b, y, w=.005, q=2.15: ring(a, b, y, n, q, w, rnd, tip)
    rows(p, [ring(RX + .015, RZ + .015, BASE - .005, n, 2.4), ring(RX + .062, RZ + .062, BASE + .012, n, 2.4, .003, rnd), ring(RX + .060, RZ + .060, .500, n, 2.4, .003, rnd), ring(RX + .010, RZ + .010, .525, n, 2.4)], BRASS, edge=.012, sharp=15)
    B = [R(RX - .005, RZ - .005, .510), R(.484, .455, .575), R(.506, .476, .665), R(.488, .460, .750), R(.405, .382, .832), R(.275, .260, .880)]; rows(p, B, POT, edge=.018, sharp=8)
    for i in range(0, n, 2): line(p, [q[i] - Vector((q[i].x, 0, q[i].z)).normalized() * .004 for q in B[1:5]], POT, .74, .0035)
    for q, k in ((B[1], 1), (B[4], 1)):
        for i in range(n): c = (q[i] + q[i - 1]) / 2; u = Vector((c.x, .1 if q is B[1] else .30, c.z)).normalized(); p.disc(tuple(c + u * .004), tuple(u), .016, .022, BRASS, 7)
    rows(p, [R(.285, .270, .866), R(.330, .312, .876), R(.325, .307, .905), R(.250, .236, .935), R(.120, .114, .962), R(.05, .05, .966)], BRASS, edge=.012, sharp=12)
    rod(p, tip((0, .955, 0)), tip((0, 1.045, 0)), ((0, .034), (.25, .030), (.35, .056), (.75, .060), (1, .034)), CREAM, 9)
    S = [Vector(tip(v)) for v in ((.40, .620, .07), (.545, .615, .09), (.640, .700, .105), (.690, .810, .110), (.775, .880, .115))]; cube(p, list(zip(S, (.105, .092, .066, .052, .046), (.120, .098, .068, .054, .048))), POT, (0, 0, 1), edge=.020, pull=(.18, 0, 0))
    e = (S[4] - S[3]).normalized(); cube(p, [(S[4] - e * .030, .062, .064), (S[4] + e * .012, .064, .066)], BRASS, (0, 0, 1), edge=.012, pull=(.15, 0, 0)); cube(p, [(S[4] + e * .008, .034, .036), (S[4] + e * .020, .034, .036)], '3a221d', (0, 0, 1), edge=.004)
    o = (S[1] - S[0]).normalized(); cube(p, [(S[0] + o * .045, .118, .128), (S[0] + o * .085, .112, .122)], BRASS, (0, 0, 1), edge=.012, pull=(.18, 0, 0))
    H = [Vector(tip(v)) for v in ((-.42, .785, 0), (-.565, .850, 0), (-.700, .800, 0), (-.735, .690, 0), (-.655, .590, 0), (-.46, .575, 0))]; cube(p, list(zip(H, (.038, .040, .048, .050, .042, .036), (.032, .036, .042, .042, .036, .032))), '51302a', (0, 0, 1), edge=.014, pull=(.18, .1, .1))
    for a, b in ((H[0], H[1]), (H[5], H[4])): d = (b - a).normalized(); cube(p, [(a + d * .015, .054, .050), (a + d * .075, .052, .048)], BRASS, (0, 0, 1), edge=.010)
    # a small gauge in front, because the water should not boil while you wear it
    t = lying(tip((.02, .672, .478)), (.02, .05, 1)); f = (.02, .05, 1); p.disc(t((0, 0, .010)), f, .092, .045, BRASS, 14, hole=.066); p.plate(oval(.070, .070, 14), .012, 'f8ead0', .002, t, 1, -.01)
    for a in range(-2, 3): c, s = sin(a * .6), cos(a * .6); p.plate([(c * r + x, s * r + v) for r in (.052,) for x, v in oval(.007, .007, 5)], .016, 'b5442f' if a == 2 else '4a2f28', .001, t, 1, .006)
    c, s = sin(.62), cos(.62); p.plate([(-s * .008 - c * .012, c * .008 - s * .012), (s * .008 - c * .012, -c * .008 - s * .012), (c * .048, s * .048)], .020, 'b5442f', .001, t, 1, .008)
    return done(p)


def inventor():
    """A tall felt hat with dents, a leather band with goggles, a chimney with an elbow, two gears that turn."""
    p, rnd = make(6); tip = lean(6); FELT = '523658'; n = 16; curl = lambda a: .070 * cos(a) ** 2 - .012 * sin(a) + .008 * sin(3 * a)
    rows(p, [ring(RX - .01, RZ - .01, BASE, n), ring(.605, .560, BASE - .010, n, 2.15, .006, rnd, wave=curl), ring(.632, .585, BASE + .022, n, 2.15, .006, rnd, wave=curl), ring(.610, .565, BASE + .046, n, 2.15, .006, rnd, wave=curl), ring(RX - .01, RZ - .01, BASE + .050, n)], FELT, edge=.010, sharp=15)
    C = [ring(a, b, y, n, 2.35, w, rnd, tip, dx=x) for a, b, y, w, x in ((RX, RZ, BASE + .02, 0, 0), (RX - .018, RZ - .018, .600, .005, 0), (.392, .366, .740, .010, -.012), (.402, .376, .880, .010, .006), (.448, .420, 1.000, .008, .012), (.425, .398, 1.030, .006, .012), (.330, .308, 1.012, .008, .012))]; rows(p, C, FELT, edge=.016, sharp=9)
    seams(p, C[1:5], FELT, .74, .0035, among=(2, 10)); round_(p, ring(.612, .567, BASE + .040, n, 2.15, 0, None, wave=curl), 'b58a4a', .9, .0035, 0)
    # the band, stitched, with a buckle at the side
    G = [ring(RX + .022, RZ + .022, BASE + .040, n, 2.35, .003, rnd, tip), ring(RX + .014, RZ + .014, BASE + .100, n, 2.35, .004, rnd, tip), ring(RX + .004, RZ + .004, BASE + .160, n, 2.35, .003, rnd, tip)]; rows(p, G, LEATHER, edge=.009, sharp=9)
    for y, a in ((BASE + .058, .024), (BASE + .142, .011)):
        q = ring(RX + a, RZ + a, y, 48, 2.35, 0, None, tip)
        for i in range(0, 48, 2): line(p, [q[i] * .75 + q[(i + 1) % 48] * .25, q[i] * .25 + q[(i + 1) % 48] * .75], 'd9a45c', 1, .0038)
    k = (RX + .035, .530, .02); p.frame(tip(k), (1, .1, .05), .052, .056, .014, .022, BRASS, r=.12); cube(p, [(tip((RX + .046, .530, .015)), .008, .008), (tip((RX + .046, .530, .070)), .008, .008)], GLOW, (0, 1, 0), edge=.002)
    for s in (-1, 1): goggle(p, (s * .140 + .015, .550, .520), (s * .16, .16, 1), BRASS, '3fa79f', '6a3d2b', 1.02, ('d9fff6', '8fe0d6'))
    cube(p, [((-.035, .562, .525), .020, .014), ((.065, .562, .525), .020, .014)], BRASS, (0, 1, 0), edge=.006)
    # the chimney: an elbow out of the band, rings with rivets, soot on its rim
    P = [Vector(tip(v)) for v in ((-.40, .575, .03), (-.525, .600, .03), (-.560, .700, .03), (-.560, .900, .03), (-.560, 1.105, .03))]; COP = 'c4703f'; cube(p, list(zip(P, (.052,) * 5, (.052,) * 5)), COP, (0, 0, 1), edge=.020, pull=(.2, 0, 0))
    up = (P[4] - P[3]).normalized()
    for u, w in ((.30, .066), (.72, .066)): o = P[2].lerp(P[4], u); cube(p, [(o - up * .022, w, w), (o + up * .022, w, w)], BRASS, (0, 0, 1), edge=.012, pull=(.18, 0, 0)); [p.disc(tuple(o + Vector(d) * .070), d, .010, .020, GLOW, 6) for d in ((0, 0, 1), (-1, 0, 0))]
    o = P[4]; cube(p, [(o - up * .050, .058, .058), (o - up * .005, .086, .086), (o + up * .045, .078, .078)], BRASS, (0, 0, 1), edge=.012, pull=(.18, 0, 0)); cube(p, [(o + up * .038, .050, .050), (o + up * .050, .050, .050)], '2f2024', (0, 0, 1), edge=.004, pull=(.2, 0, 0))
    # the axles of the two gears
    a, b = Vector(tip((.225, .745, .43))), Vector(tip((.040, .855, .43)))
    for o, r in ((a, .028), (b, .022)): p.disc(tuple(o - Vector((0, 0, .035))), (0, 0, 1), r, .150, WOOD, 8)
    for name, o, r, col, t, h in (('gear', a, .140, BRASS, 9, .078), ('gear2', b, .092, COP, 6, .044)):
        p.part(name, tuple(o)); p.disc(tuple(o), (0, 0, 1), r, .046, col, t, teeth=1, hole=h); p.disc(tuple(o), (0, 0, 1), .038 if r > .1 else .030, .056, GLOW if r > .1 else BRASS, 9, hole=.016)
        if r > .1:
            for i in range(3): e = Vector((cos(2.0944 * i + .5), sin(2.0944 * i + .5), 0)); cube(p, [(o + e * .030, .013, .014), (o + e * .088, .015, .014)], col, (-e.y, e.x, 0), edge=.004)
    return done(p)


HATS = {f.__name__: f().out() for f in (beanie, straw, acorn, mushroom, teapot, inventor)}
