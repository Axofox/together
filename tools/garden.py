"""The garden, built from the shop kit (tools/shops.py): fence, arch, six vegetable beds, three fruit beds, a rain tank and a harvest crate;
ten crops; and the little steam robot that does the picking.

Run: python3 tools/garden.py [--macro --export] [--shots clay|paint] [--only garden,crops,robot]   (same flags as tools/shops.py)
     python3 tools/garden.py --icons            small pictures for the seed list: site/assets/shops/crop_<name>.webp, robot.webp, garden.webp
     python3 tools/garden.py --sheet out.png    a full garden with everything ripe, one picture
Export: site/assets/shops/garden.glb, crops.glb, robot.glb and their _macro.webp. Placed and moved by site/garden.js.

Front is -y. BEDS must match BEDS in site/garden.js. Every crop is up to three nodes: <crop>_base (stands from the first day),
<crop>_plant (grows) and <crop>_fruit (comes last). Their zero point is the middle of the bed, on the soil.
"""
import os
import sys
from math import cos, pi, radians, sin

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shops as S
import street
from shops import Kit, T, Vector, bpy

X, ROWS, SOIL = (-3.0, 0.0, 3.0), (-1.9, .6, 3.1), .30
BEDS = [(x, y) for y in ROWS for x in X]                       # 0 to 5 vegetables, 6 to 8 fruit
W, D = 1.6, 1.1                                               # one bed
FENCE = (-4.6, -4.1, 4.6, 4.1)
SHOW = ('burger', 'beet', 'cabbage', 'tomato', 'corn', 'pumpkin', 'strawberry', 'apple', 'grape')    # the picture: carrots make room
CROPS = ('carrot', 'beet', 'cabbage', 'tomato', 'corn', 'pumpkin', 'strawberry', 'apple', 'grape', 'burger')


# ------------------------------------------------------------------ the garden
def bed(k, x, y, fruit):
    """Two planks high, pegged corner posts, soil heaped up a little. The fruit beds carry a copper band."""
    M = T(x, y, 0); r = k.rnd
    for s in (-1, 1):
        k.box((W, .075, .52), M @ T(0, s * (D / 2 - .04), .08), 'boards', .02, .006)
        k.box((.075, D - .14, .50), M @ T(s * (W / 2 - .05), 0, .08), 'boards', .02, .006)
        for t in (-1, 1): k.box((.13, .13, .62), M @ T(s * (W / 2 - .03), t * (D / 2 - .03), .12), 'timber', .03)
        if fruit: k.box((W - .16, .02, .06), M @ T(0, s * (D / 2 + .004), .22), 'softcopper', .006)
    k.box((W - .14, D - .14, .40), M @ T(0, 0, SOIL - .20), 'soil', .07, .012)
    for i in range(5):
        a = r.uniform(.05, .08); k.lathe([(a, -.03), (a * .8, a * .45), (.0005, a * .7)], M @ T(r.uniform(-.6, .6), r.uniform(-.36, .36), SOIL, rz=r.uniform(0, 3)), 'soil', 5, False)


def picket_run(k, xa, xb, y):
    L = xb - xa; n = round(L / .25)
    for z in (.24, .58): k.box((L, .05, .085), T((xa + xb) / 2, y + .045, z), 'timber', .015, .004)
    for i in range(n): street.picket(k, T(xa + L * (i + .5) / n, y - .012, .06, ry=k.rnd.uniform(-.025, .025)), .15, .78 + k.rnd.uniform(-.03, .03))


def rail_run(k, p, q):
    """Posts and two rails, along x or y."""
    p, q = Vector(p), Vector(q); L = (q - p).length; n = round(L / 2.3); d = (q - p) / n
    out = Vector((d.y, -d.x, 0)).normalized()
    for i in range(n):
        a, b = p + d * i, p + d * (i + 1)
        for z, t in ((.38, .014), (.78, -.018)): k.beam(a + Vector((0, 0, z - t)) + out * .06, b + Vector((0, 0, z + t)) + out * .06, .15, .07, 'boards', .03, out)
        if i: post(k, a.x, a.y, 1.02, .15)


def post(k, x, y, h, w=.17):
    k.box((w, w, h + .40), T(x, y, h / 2 - .20), ch=.035)
    k.lathe([(w * .60, 0), (w * .60, .03), (w * .16, .10), (.0005, .105)], T(x, y, h - .012, rz=pi / 4), 'timber', 8)


def arch(k):
    """The way in: two tall posts, a copper pipe bent over them, a cog in the middle and a lantern below it."""
    y, s0, h = FENCE[1], 1.18, 1.70
    for s in (-1, 1):
        k.block((.36, .36, .34), T(s * s0, y, .02)); k.box((.17, .17, h), T(s * s0, y, h / 2 + .05), ch=.035)
        k.lathe([(.06, 0), (.13, 0), (.15, .03), (.11, .10), (.045, .13)], T(s * s0, y, h), 'brass', 8, False)
    a = [(s0 * cos(pi * i / 8), y, h + .10 + .78 * sin(pi * i / 8)) for i in range(9)]
    street.bar(k, a, .052, 'softcopper', 7)
    for i in (2, 6):
        p = Vector(a[i]); k.lathe([(.05, -.05), (.078, -.02), (.078, .02), (.05, .05)], S.Matrix.Translation(p) @ T(ry=(1 if i == 2 else -1) * -pi / 4 + pi / 2), 'brass', 7, False)
    k.gear(.24, 10, .07, T(0, y - .035, h + .90), 'copper')
    k.plain((.036, .036, .24), T(0, y, h + .61), 'iron')
    k.moving('sway', (0, y, h + .52)); S.hang_lantern(k, T(0, y, h + .52) @ S.Matrix.Scale(.62, 4)); k.node = 'garden'
    k.hook('light', (0, y, h + .52 - .32))
    k.ivy([(-s0 - .10, y - .09, .05), (-s0 - .08, y - .10, .9), (-s0 - .05, y - .09, 1.6), (-s0 * .86, y - .07, 2.12), (-s0 * .55, y - .07, 2.42)], (0, -1, 0), .11, .15, .12)
    k.ivy([(s0 + .10, y - .09, .05), (s0 + .06, y - .10, .8), (s0 + .02, y - .10, 1.35)], (0, -1, 0), .11, .14, .11)


def rain_tank(k):
    """A little boiler that warms the rain water: copper tank on stones, a gauge, a chimney, and a pipe that runs to the beds."""
    x, y = 3.72, -3.42
    k.block((.92, .74, .30), T(x, y, .04))
    k.lathe([(.27, .18), (.31, .24), (.31, .95), (.24, 1.10), (.10, 1.17), (.0005, 1.18)], T(x, y), 'softcopper', 14, False)
    for z in (.34, .86): k.lathe([(.30, z - .035), (.330, z - .025), (.330, z + .025), (.30, z + .035)], T(x, y), 'brass', 14, False)
    k.pipe([(x + .16, y + .10, 1.0), (x + .16, y + .10, 1.62)], .060, 'iron', 8); k.lathe([(.03, 0), (.12, .02), (.0005, .12)], T(x + .16, y + .10, 1.60), 'iron', 8, False)
    k.hook('smoke', (x + .16, y + .10, 1.80))
    k.lathe([(.0005, 0), (.105, 0), (.110, .045), (.085, .06), (.0005, .06)], T(x - .05, y - .29, .64, rx=pi / 2), 'brass', 12, False)
    k.lathe([(.080, .05), (.080, .064), (.0005, .066)], T(x - .05, y - .29, .64, rx=pi / 2), 'plaster', 12, False)
    k.plain((.014, .014, .07), T(x - .035, y - .362, .66, ry=.6), 'dark')
    # the water pipe: down, along the right fence, a tap with a wheel at the first bed
    k.pipe([(x + .20, y + .16, .50), (x + .50, y + .16, .50), (x + .50, y + .60, .50), (x + .50, y + .60, .10), (x + .50, 2.9, .10)], .040, 'softcopper', 6)
    for yy in ROWS[:2]:
        k.pipe([(x + .50, yy, .10), (x + .02, yy, .10), (x + .02, yy, .42), (x - .22, yy, .42)], .030, 'softcopper', 6)
        k.lathe([(.055, 0), (.080, 0), (.080, .025), (.055, .025), (.055, 0)], T(x + .02, yy, .47), 'iron', 9, False); k.plain((.13, .02, .02), T(x + .02, yy, .482), 'iron'); k.cyl(.012, .06, T(x + .02, yy, .43), 'brass', 5)


def harvest_crate(k):
    """The robot drops what it picks in here. Next to it stands its charging post."""
    x, y = -3.62, -3.40; w, d = .92, .66
    k.box((w - .06, d - .06, .05), T(x, y, .06), 'boards', .01); k.plain((w - .10, d - .10, .30), T(x, y, -.12), 'timber'); k.box((w - .08, d - .08, .06), T(x, y, .13), 'dark', .01)
    for z in (.11, .27, .43):
        for s in (-1, 1):
            k.box((w, .035, .125), T(x, y + s * d / 2, z), 'boards', .012, .004); k.box((.035, d - .04, .125), T(x + s * w / 2 - s * .014, y, z), 'boards', .012, .004)
    for sx in (-1, 1):
        for sy in (-1, 1): k.box((.07, .07, .54), T(x + sx * (w / 2 - .042), y + sy * (d / 2 - .042), .27), 'timber', .014)
    k.hook('crate', (x, y, .17))
    px, py = x - .02, y + .86
    k.box((.12, .12, .98), T(px, py, .35), ch=.025)
    k.lathe([(.03, 0), (.10, 0), (.13, .03), (.20, .06), (.20, .09), (.14, .10), (.0005, .10)], T(px, py, .82), 'brass', 12, False)
    k.lathe([(.12, .092), (.12, .115), (.0005, .118)], T(px, py, .82), 'iron', 10, False)
    k.hook('dock', (px, py, .94))


def garden():
    k = Kit(301); k.moving('garden', (0, 0, 0)); del k.pivots['shell']; k.light = True
    for i, (x, y) in enumerate(BEDS): bed(k, x, y, i > 5)
    x0, y0, x1, y1 = FENCE
    for x in (x0, x1): post(k, x, y0, 1.12); post(k, x, y1, 1.12)
    rail_run(k, (x1, y0, 0), (x1, y1, 0)); rail_run(k, (x1, y1, 0), (x0, y1, 0)); rail_run(k, (x0, y1, 0), (x0, y0, 0))
    picket_run(k, x0 + .09, -1.28, y0); picket_run(k, 1.28, x1 - .09, y0)
    arch(k); rain_tank(k); harvest_crate(k)
    for x, y, n, kind in ((-4.35, 1.9, 6, 'grass'), (4.3, 3.8, 6, 'broad'), (-4.3, 3.8, 7, 'grass'), (1.5, 3.85, 6, 'grass'), (-1.6, 3.85, 6, 'broad'), (-2.2, -4.35, 6, 'grass'), (2.6, -4.36, 6, 'broad'), (-4.86, -1.0, 6, 'broad')): k.tuft(x, y, 0, .32, n, kind)
    for x, y in ((2.35, -4.34), (2.85, -4.30), (-2.5, -4.32), (-4.82, -.75), (4.15, 3.6)): k.flower(x, y, 0, .32, .07)
    return k


# ------------------------------------------------------------------ crops
def leafy(k, mat, c, d, L, w, cup=.25, drop=.3, z0=0.0):
    """One broad cupped leaf from c towards d (flat direction), rising then falling. uv.y: root 0, tip 1."""
    d = Vector(d).normalized(); side = Vector((-d.y, d.x, 0)).normalized(); c = Vector(c); up = Vector((0, 0, 1))
    at = lambda t, s: c + d * (L * t) + up * (L * (1.1 * t * (1 - t) * 1.6 - drop * t * t) + cup * abs(s) * w) + side * (s * w)
    v, h = [c], [0]
    for t, q in ((.35, .85), (.68, 1.0)):
        v += [at(t, -q), at(t, 0), at(t, q)]; h += [t] * 3
    v.append(at(1.0, 0)); h.append(1)
    f = [(0, 2, 1), (0, 3, 2), (1, 2, 5, 4), (2, 3, 6, 5), (4, 5, 7), (5, 6, 7)]
    k.add(mat, v, f, [[(.5, h[i] * .7) for i in q] for q in f])


def rosette(k, x, y, z, n, L, w, mats, cup=.25, drop=.3, turn=0.0):
    for i in range(n):
        a = turn + 2 * pi * i / n + k.rnd.uniform(-.15, .15); q = k.rnd.uniform(.85, 1.1)
        leafy(k, mats[i % len(mats)], (x + cos(a) * .02, y + sin(a) * .02, z), (cos(a), sin(a), 0), L * q, w * q, cup, drop)


def ball(k, mat, M, r, n=8, sq=1.0):
    k.lathe([(.0005, -r * sq), (r * .72, -r * .68 * sq), (r, 0), (r * .72, r * .68 * sq), (.0005, r * sq)], M, mat, n, False)


def cog(k, r, th, M, mat='brass', teeth=8, hole=.5):
    """A flat little cog, few triangles."""
    out = [(r * (1 if i % 4 in (1, 2) else .78) * cos(2 * pi * i / (teeth * 4)), r * (1 if i % 4 in (1, 2) else .78) * sin(2 * pi * i / (teeth * 4))) for i in range(teeth * 4)]
    out = [p for i, p in enumerate(out)]; n = len(out)
    inn = [(p[0] / max(1e-6, (p[0] ** 2 + p[1] ** 2) ** .5) * r * hole, p[1] / max(1e-6, (p[0] ** 2 + p[1] ** 2) ** .5) * r * hole) for p in out]
    v = [(x, y, z) for z in (0, th) for x, y in out] + [(x, y, th) for x, y in inn]
    f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [(n + i, n + (i + 1) % n, 2 * n + (i + 1) % n, 2 * n + i) for i in range(n)]
    k.add(mat, v, f, [[(v[t][0] + .5, v[t][1] + v[t][2] + .3) for t in q] for q in f], M)


def spots(k, nx, ny, w=1.16, d=.62, j=.03):
    return [((i / max(1, nx - 1) - .5) * w * (nx > 1) + k.rnd.uniform(-j, j), (q / max(1, ny - 1) - .5) * d * (ny > 1) + k.rnd.uniform(-j, j)) for q in range(ny) for i in range(nx)]


def carrot(k, node):
    p = spots(k, 4, 2)
    node('plant')
    for x, y in p: k.tuft(x, y, .17, .40, 5, 'grass')
    node('fruit')
    for x, y in p: k.lathe([(.060, -.10), (.092, .06), (.100, .13), (.080, .175), (.030, .19), (.0005, .185)], T(x, y, 0, rx=k.rnd.uniform(-.15, .15)), 'carrot', 8, False)


def beet(k, node):
    """Gear beet: every root wears a brass cog."""
    p = spots(k, 3, 2)
    node('plant')
    for x, y in p: rosette(k, x, y, .12, 6, .30, .055, ('leaf', 'frond'), .3, -1.0, k.rnd.uniform(0, 3))
    node('fruit')
    for x, y in p:
        M = T(x, y, .03, rx=k.rnd.uniform(-.2, .2), ry=k.rnd.uniform(-.2, .2)); ball(k, 'beet', M, .135, 9, .85); cog(k, .172, .035, M @ T(0, 0, .048), 'brass', 9, .55)


def cabbage(k, node):
    """Copper cabbage: the inner leaves come out as beaten copper."""
    p = spots(k, 3, 2, 1.06, .52, .02)
    node('plant')
    for i, (x, y) in enumerate(p): rosette(k, x, y, .02, 6, .30, .13, ('frond', 'frond', 'leaf'), .5, -.10, i * .7)
    node('fruit')
    for i, (x, y) in enumerate(p):
        ball(k, 'sprout', T(x, y, .12), .125, 8, .95)
        for j in range(4):                                                  # shells of copper round the heart
            a = j * pi / 2 + i * .7; M = T(x, y, .12, rz=a)
            v, f = [], []
            for t in range(4):
                e = -1.0 + t * .72
                for s in (-1, 0, 1): b = s * .62 * cos(e * .8); v.append((.150 * cos(e) * cos(b), .150 * cos(e) * sin(b), .150 * sin(e) + .012))
            for t in range(3):
                for s in range(2): f.append((t * 3 + s, t * 3 + s + 1, t * 3 + s + 4, t * 3 + s + 3))
            m = len(v); v += [(q[0] * .90, q[1] * .90, q[2] * .90) for q in v]
            f += [tuple(i_ + m for i_ in q[::-1]) for q in f]
            rim = [0, 1, 2, 5, 8, 11, 10, 9, 6, 3]; f += [(a_, b_, b_ + m, a_ + m) for a_, b_ in zip(rim, rim[1:] + rim[:1])]
            k.add('softcopper', v, f, [[(v[t][0] + .4, v[t][1] + v[t][2] + .4) for t in q] for q in f], M)


def tomato(k, node):
    """Lantern tomatoes: they glow in the evening."""
    p = [(-.48, .02), (0, -.03), (.48, .03)]
    node('base')
    for x, y in p:
        for a in range(3): k.beam((x + .20 * cos(a * 2.1 + .5), y + .20 * sin(a * 2.1 + .5), -.10), (x + .02 * cos(a * 2.1 + .5), y + .02 * sin(a * 2.1 + .5), 1.02), .030, .030, 'timber', .005, (1, .3, 0))
        k.lathe([(.05, .90), (.062, .93), (.05, .96)], T(x, y), 'brass', 7, False)
    node('plant')
    for x, y in p:
        street.bar(k, [(x + .03, y, -.05), (x + .05, y - .02, .4), (x, y + .02, .82)], .016, 'leaf', 4)
        for i in range(9):
            a = i * 2.4; z = .16 + i * .075; leafy(k, ('leaf', 'sprout', 'leaf')[i % 3], (x, y, z), (cos(a), sin(a), 0), .25 - i * .008, .075, .1, .35)
    node('fruit')
    for x, y in p:
        for i in range(5):
            a = i * 2.2 + x * 3 + .4; z = .27 + i * .125; r = .078 - i * .004; q = .165 - i * .008; M = T(x + q * cos(a), y + q * sin(a), z)
            ball(k, 'tomato', M, r, 8, .88); k.lathe([(.040, .052), (.030, .074), (.0005, .085)], M, 'brass', 5, False)


def corn(k, node):
    """Whistle corn: a brass whistle on every cob."""
    p = [(-.55, .16), (-.28, -.16), (0, .17), (.28, -.16), (.55, .15)]
    node('plant')
    for n, (x, y) in enumerate(p):
        h = 1.18 + k.rnd.uniform(-.1, .1); k.lathe([(.032, -.05), (.026, h * .6), (.012, h)], T(x, y, 0, rx=k.rnd.uniform(-.05, .05)), 'sprout', 5, False)
        for i in range(6):
            a = n * 1.3 + i * pi + (i // 2) * .5; leafy(k, ('leaf', 'sprout')[i % 2], (x, y, .14 + i * .15), (cos(a), sin(a), 0), .42 - .02 * i, .042, .35, .55)
        for i in range(4): a = i * pi / 2 + n; k.beam((x, y, h - .03), (x + .07 * cos(a), y + .07 * sin(a), h + .15), .014, .014, 'corn', 0, (cos(a + 1.5), sin(a + 1.5), 0))
    node('fruit')
    for n, (x, y) in enumerate(p):
        for j in range(2):
            a = n * 1.3 + .8 + j * 2.8; M = T(x + .035 * cos(a), y + .035 * sin(a), .46 + j * .20, rz=a) @ T(ry=.42)
            k.lathe([(.040, 0), (.084, .07), (.078, .20), (.036, .28)], M, 'corn', 8, False)
            k.lathe([(.034, .265), (.042, .28), (.042, .34), (.022, .355), (.0005, .355)], M, 'brass', 7, False)
            for s in (-1, 1): leafy(k, 'sprout', M @ Vector((0, 0, -.01)), (cos(a + s * .9), sin(a + s * .9), 0), .17, .045, .4, -1.0)


def pumpkin(k, node):
    """Boiler pumpkins: an iron belt and a pressure valve."""
    p = [(-.42, .04, .27), (.36, -.06, .31)]
    node('plant')
    street.bar(k, [(-.70, .30, .02), (-.35, .34, .05), (.05, .22, .03), (.40, .34, .05), (.70, .22, .02)], .020, 'leaf', 5)
    for i, (x, y) in enumerate(((-.70, .28), (-.66, -.30), (-.10, .32), (.02, -.30), (.02, .02), (.68, .32), (.70, -.32), (.30, .36))):
        a = i * 1.9; street.bar(k, [(x, y, -.03), (x + .03 * cos(a), y + .03 * sin(a), .15)], .012, 'leaf', 4)
        rosette(k, x + .03 * cos(a), y + .03 * sin(a), .15, 3, .17, .085, ('leaf', 'frond'), .15, .15, a)
    node('fruit')
    for x, y, r in p:
        M = T(x, y, r * .70, rz=x); n = 16
        k.lathe([(r * .25, -r * .72), (r * .72, -r * .62), (r, 0), (r * .74, r * .60), (r * .25, r * .70), (r * .10, r * .60)], M, 'pumpkin', n, False)
        node_, mat, vs, fs = k.parts.pop(); c = M.translation                                                   # ribs
        for i, v in enumerate(vs):
            if i % 2: v.x += (c.x - v.x) * .17; v.y += (c.y - v.y) * .17
        k.parts.append((node_, mat, vs, fs))
        k.lathe([(r * .97, -.030), (r * 1.025, -.026), (r * 1.025, .026), (r * .97, .030), (r * .97, -.030)], M, 'iron', n, False)
        for i in range(8): k.lathe([(.016, 0), (.010, .012), (.0005, .015)], M @ T(rz=i * pi / 4 + pi / 8) @ T(r * 1.018, 0, 0, ry=pi / 2), 'brass', 5, False)
        k.pipe([(0, 0, 0), (0, 0, r * .30)], .030, 'brass', 6) if False else k.lathe([(.034, 0), (.034, .10), (.050, .105), (.050, .135), (.026, .15)], M @ T(0, 0, r * .60), 'brass', 7, False)
        k.lathe([(.062, 0), (.088, 0), (.088, .022), (.062, .022), (.062, 0)], M @ T(0, 0, r * .60 + .155), 'iron', 9, False); k.plain((.15, .020, .018), M @ T(0, 0, r * .60 + .166), 'iron'); k.plain((.020, .15, .017), M @ T(0, 0, r * .60 + .166), 'iron')


def burger(k, node):
    """The burger bush (Tina's idea): whole burgers on thick stalks, each held together by a brass pin with a cog."""
    p = [(-.46, -.08, .20, .30), (.02, .12, .235, .42), (.48, -.10, .20, .28)]
    node('plant')
    for i, (x, y, r, h) in enumerate(p):
        street.bar(k, [(x + .03, y + .02, -.05), (x - .02, y, h * .55), (x, y, h + .02)], .030, 'leaf', 6)
        rosette(k, x, y, .03, 6, .30, .105, ('leaf', 'frond', 'sprout'), .3, .15, i * .9); rosette(k, x, y, h * .62, 5, .24, .080, ('sprout', 'leaf'), .3, .05, i * 1.7)
    node('fruit')
    for i, (x, y, r, h) in enumerate(p):
        M = T(x, y, h, rx=.10 * (1 - i), ry=.09 * (i - 1), rz=i * 1.3)
        k.lathe([(.0005, 0), (r * .80, .005), (r * .97, .035), (r * .95, .070), (.0005, .072)], M, 'bun', 14, False)
        k.lathe([(.0005, .070), (r * 1.00, .070), (r * 1.06, .092), (r * 1.00, .118), (.0005, .118)], M, 'patty', 14, False)
        q = r * 1.13; k.add('cheese', [(q, 0, .092), (0, q, .092), (-q, 0, .092), (0, -q, .092)] + [(q * .70 * cos(a * pi / 4), q * .70 * sin(a * pi / 4), .128) for a in range(8)],
                            [(4, 5, 6, 7, 8, 9, 10, 11), (0, 5, 4), (0, 4, 11), (1, 7, 6), (1, 6, 5), (2, 9, 8), (2, 8, 7), (3, 11, 10), (3, 10, 9), (0, 11, 3), (3, 9, 2), (2, 7, 1), (1, 5, 0), (0, 3, 2, 1)], [[(.5, .5)] * n for n in (8, *[3] * 12, 4)], M)
        k.lathe([(.0005, .124), (r * .90, .124), (r * .93, .140), (r * .88, .155), (.0005, .155)], M, 'berry', 12, False)
        n = 18; v = [(r * (.80 if j % 2 == 0 else .82) * cos(2 * pi * j / n), r * .80 * sin(2 * pi * j / n), .160) for j in range(n)] + [(r * (1.17 if j % 2 else 1.04) * cos(2 * pi * j / n), r * (1.17 if j % 2 else 1.04) * sin(2 * pi * j / n), .176 if j % 2 else .140) for j in range(n)]
        k.add('sprout', v, [(j, (j + 1) % n, n + (j + 1) % n, n + j) for j in range(n)], [[(.5, 0)] * 4] * n, M)            # a frill of lettuce
        k.lathe([(.0005, .160), (r * .96, .162), (r * 1.02, .195), (r * .93, .255), (r * .66, .312), (r * .32, .338), (.0005, .343)], M, 'bun', 16, False)
        for j in range(11):
            a, u = j * 2.4, .16 + .68 * (j / 11) ** .6; z = .341 - .098 * u ** 2.6
            k.lathe([(.0005, -.004), (.012, .003), (.0005, .011)], M @ T(r * u * cos(a), r * u * sin(a), z) @ S.Matrix.Diagonal((1.6, .9, 1, 1)), 'sesame', 5, False)
        k.cyl(.010, .15, M @ T(0, 0, .32), 'brass', 5); cog(k, .058, .016, M @ T(0, .008, .500, rx=pi / 2), 'brass', 6, .45)


def strawberry(k, node):
    """Strawberries in a stack of three half barrels."""
    tiers = [(.44, 0, .26), (.31, .25, .24), (.19, .48, .20)]
    node('base')
    for r, z, h in tiers:
        k.lathe([(r * .88, z - .06), (r, z + h * .55), (r * .97, z + h), (r * .88, z + h), (r * .86, z + h - .045), (.0005, z + h - .03)], T(), 'boards', 14, False)
        k.lathe([(r * .985, z + h * .52), (r * 1.025, z + h * .52), (r * 1.025, z + h * .72), (r * .985, z + h * .72)], T(), 'softcopper', 14, False)
        k.lathe([(r * .84, z + h - .06), (r * .80, z + h - .012), (.0005, z + h + .004)], T(), 'soil', 10, False)
    node('plant')
    edge = [(r, z + h, n, t) for (r, z, h), n, t in zip(tiers, (11, 8, 5), (0, .3, .1))]
    for r, z, n, t in edge:
        for i in range(n):
            a = t + 2 * pi * i / n; rosette(k, r * .82 * cos(a), r * .82 * sin(a), z, 3, .15, .062, ('leaf', 'sprout', 'leaf'), .2, .30, a - 1.0 + pi / 3 * 0)
    rosette(k, 0, 0, .68, 5, .16, .06, ('leaf', 'sprout'), .2, -.3)
    node('fruit')
    for r, z, n, t in edge:
        for i in range(n):
            a = t + 2 * pi * (i + .5) / n; q = r * 1.10; dz = k.rnd.uniform(-.07, -.02); M = T(q * cos(a), q * sin(a), z + dz)
            k.lathe([(.0005, -.062), (.032, -.030), (.046, .012), (.028, .040), (.0005, .042)], M, 'berry', 7, False)
            k.lathe([(.034, .034), (.0005, .056)], M, 'sprout', 5, False)


def apple(k, node):
    """Clockwork apple: a small tree, every apple has a brass winding key for a stalk."""
    node('plant')
    r = k.rnd
    k.lathe([(.14, -.06), (.085, .10), (.066, .42), (.055, .74)], T(ry=.04), 'timber', 7, False)
    tips = []
    for i in range(5):
        a = i * 2 * pi / 5 + .3; b = Vector((.30 * cos(a), .26 * sin(a), 1.02 + .10 * (i % 2))); street.bar(k, [(.03, 0, .66), tuple(b)], .030, 'timber', 5); tips.append(b)
    tips.append(Vector((0, 0, 1.36))); street.bar(k, [(.03, 0, .66), (0, 0, 1.30)], .034, 'timber', 5)
    for c in tips:
        for i in range(30):                                               # leaves lie on a ball and point out of it
            u, t = r.uniform(-.75, 1), r.uniform(0, 2 * pi); q = (1 - u * u) ** .5; o = Vector((q * cos(t), q * sin(t), u)); s = c + o * r.uniform(.16, .27)
            d = (o + Vector((r.uniform(-.7, .7), r.uniform(-.7, .7), -.55))).normalized(); w = d.cross(o).normalized() * .068; L = r.uniform(.17, .23)
            v = [s, s + d * L * .5 + w - o * .015, s + d * L * .5 + o * .022, s + d * L * .5 - w - o * .015, s + d * L]
            f = [(0, 1, 2), (0, 2, 3), (1, 4, 2), (2, 4, 3)]; h = (.1, .4, .4, .4, .7)
            k.add('sprout' if r.random() < .38 else 'leaf', v, f, [[(.5, h[j]) for j in q_] for q_ in f])
        ball(k, 'leaf', S.Matrix.Translation(c), .165, 6, .92)
    node('fruit')
    for i, (a, q, z) in enumerate(((.2, .50, .96), (1.3, .47, 1.10), (2.4, .50, .92), (3.4, .52, 1.08), (4.4, .47, .95), (5.4, .50, 1.12), (.8, .40, 1.38), (2.9, .38, 1.42), (5.0, .40, 1.36))):
        M = T(q * cos(a), q * .92 * sin(a), z, rx=r.uniform(-.2, .2)); ball(k, 'apple', M, .084, 8, .92)
        k.cyl(.010, .06, M @ T(0, 0, .062), 'brass', 4); cog(k, .038, .012, M @ T(0, -.006, .142, rx=pi / 2), 'brass', 3, .45)


def grape(k, node):
    """Glow grapes on a trellis of copper pipe."""
    node('base')
    for s in (-1, 1): k.pipe([(s * .60, 0, -.10), (s * .60, 0, 1.30), (s * .60, 0, 1.42)], .034, 'softcopper', 7); k.lathe([(.05, 0), (.062, .03), (.0005, .09)], T(s * .60, 0, 1.40), 'brass', 7, False)
    for z in (.50, .92, 1.30): k.pipe([(-.60, 0, z), (.60, 0, z)], .024, 'softcopper', 6)
    for s in (-1, 1):
        for z in (.50, .92): k.lathe([(.045, -.04), (.060, 0), (.045, .04)], T(s * .60, 0, z), 'brass', 7, False)
    node('plant')
    k.ivy([(-.08, -.03, -.04), (-.10, -.05, .50), (-.40, -.05, .90), (-.50, -.04, 1.30), (-.05, -.04, 1.33)], (0, -1, 0), .105, .20, .16)
    k.ivy([(.10, -.03, -.04), (.12, -.05, .48), (.42, -.05, .88), (.46, -.04, 1.32), (.05, -.04, 1.29)], (0, -1, 0), .105, .20, .16)
    k.ivy([(0, .05, .10), (0, .05, .90), (-.45, .05, 1.22)], (0, 1, 0), .11, .20, .16); k.ivy([(.03, .05, .45), (.45, .05, 1.0), (.2, .05, 1.30)], (0, 1, 0), .11, .20, .16)
    node('fruit')
    for i, (x, z) in enumerate(((-.40, 1.14), (.02, 1.18), (.42, 1.12), (-.24, .78), (.26, .76))):
        for s in ((-1, 1) if i < 3 else (-1,)):
            M = T(x + .03 * s, s * .125, z) @ S.Matrix.Scale(1.3, 4); k.cyl(.009, .10, M @ T(0, 0, .02), 'timber', 4)
            for a, q, zz, r in ((0, .055, 0, .050), (2.1, .055, -.01, .050), (4.2, .055, .005, .050), (1.0, .046, -.075, .046), (3.1, .046, -.08, .046), (5.2, .046, -.07, .046), (0, .0, -.145, .044)):
                k.lathe([(.0005, -r), (r * .87, -r * .5), (r * .87, r * .5), (.0005, r)], M @ T(q * cos(a), q * sin(a), zz), 'grape', 6, False)


def crops():
    """All ten in a row, 4 m apart, so the baked shade of one never falls on the next."""
    k = Kit(310); del k.pivots['shell']; k.light = True
    for i, name in enumerate(CROPS):
        def node(part, name=name, i=i): k.moving(f'{name}_{part}', (i * 4, 0, 0))
        start = len(k.parts); globals()[name](k, node)
        for _, _, vs, _ in k.parts[start:]:
            for v in vs: v.x += i * 4
    return k


# ------------------------------------------------------------------ the robot
def robot():
    """Pip, the garden robot: a copper kettle with one big eye. A propeller holds it up, two arms pick, a basket hangs below. 60 cm tall."""
    k = Kit(320); Z = 1.0; k.moving('pip', (0, 0, Z)); del k.pivots['shell']
    M = T(0, 0, Z)
    k.lathe([(.0005, -.19), (.11, -.175), (.185, -.10), (.205, 0), (.180, .10), (.115, .165), (.05, .185)], M, 'softcopper', 16, False)
    k.lathe([(.198, -.035), (.222, -.028), (.222, .012), (.198, .020), (.198, -.035)], M, 'brass', 16, False)
    for i in range(10):
        a = 2 * pi * i / 10 + .3
        if abs(((a / pi - 1.5 + 1) % 2) - 1) > .22: k.lathe([(.014, 0), (.009, .010), (.0005, .013)], M @ T(rz=a) @ T(.218, 0, -.008, ry=pi / 2), 'iron', 5, False)
    E = M @ T(0, -.150, .035, rx=pi / 2 - .12)                                       # the eye: brass rim, dark ring, glowing glass, a heavy lid
    k.lathe([(.090, -.05), (.118, 0), (.118, .050), (.098, .070), (.088, .050)], E, 'brass', 14, False)
    k.lathe([(.092, .030), (.060, .052)], E, 'dark', 12, False); k.lathe([(.064, .045), (.050, .066), (.0005, .076)], E, 'glow', 10, False)
    k.lathe([(.030, .068), (.027, .080), (.0005, .084)], E, 'dark', 9, False); k.lathe([(.010, .080), (.009, .088), (.0005, .090)], E @ T(-.010, .011, 0), 'plaster', 5, False)
    v = [E @ Vector((.124 * cos(a) * q, .124 * sin(a) * q, z)) for q, z in ((1, .030), (1.02, .092), (.70, .100)) for a in [radians(28 + i * 31) for i in range(5)]]
    f = [(r * 5 + i, r * 5 + i + 1, r * 5 + i + 6, r * 5 + i + 5) for r in range(2) for i in range(4)]; m = len(v); c = E.translation
    v += [c + (p - c) * .90 for p in v]; f += [tuple(i + m for i in q[::-1]) for q in f]; rim = [0, 1, 2, 3, 4, 9, 14, 13, 12, 11, 10, 5]; f += [(a, b, b + m, a + m) for a, b in zip(rim, rim[1:] + rim[:1])]
    k.add('paint', v, f, [[(v[t].x + .4, v[t].z * .5 + .12) for t in q] for q in f])
    # a spout for watering, a handle at the back, a stovepipe
    k.pipe([(.17, 0, Z - .04), (.27, 0, Z - .02), (.32, 0, Z + .06)], .026, 'softcopper', 7); k.lathe([(.022, 0), (.052, .035), (.052, .048), (.0005, .052)], T(.318, 0, Z + .055, ry=.45), 'brass', 9, False)
    street.bar(k, [(-.17, 0, Z + .09), (-.27, 0, Z + .11), (-.30, 0, Z + .02), (-.27, 0, Z - .07), (-.18, 0, Z - .08)], .018, 'iron', 6)
    k.pipe([(.05, .13, Z + .08), (.05, .20, Z + .12), (.05, .20, Z + .27)], .026, 'iron', 7); k.lathe([(.024, 0), (.040, .01), (.040, .035), (.022, .035)], T(.05, .20, Z + .25), 'brass', 7, False)
    k.hook('puff', (.05, .20, Z + .33))
    k.cyl(.020, .17, M @ T(0, 0, .17), 'brass', 7); k.lathe([(.055, .165), (.060, .185), (.030, .205)], M, 'brass', 9, False)
    # the basket on two straps
    for s in (-1, 1): k.plain((.022, .012, .16), T(s * .105, 0, Z - .215), 'iron')
    k.lathe([(.090, -.375), (.130, -.265), (.142, -.265), (.142, -.245), (.120, -.245), (.082, -.355), (.0005, -.355)], M, 'rope', 12, False); k.lathe([(.108, -.330), (.122, -.327), (.127, -.310), (.114, -.308)], M, 'timber', 12, False)
    k.moving('rotor', (0, 0, Z + .345))
    k.lathe([(.034, -.02), (.040, 0), (.034, .025), (.0005, .045)], T(0, 0, Z + .345), 'brass', 8, False)
    for i in range(3): k.box((.27, .075, .014), T(0, 0, Z + .350, rz=i * 2 * pi / 3) @ T(.155, 0, 0, rx=.28), 'boards', 0)
    for s, n in ((-1, 'arm_a'), (1, 'arm_b')):                              # shoulders at the belt, both arms reach forward and down
        p = Vector((s * .185, -.075, Z - .075)); k.moving(n, p)
        ball(k, 'brass', S.Matrix.Translation(p), .036, 7)
        e, h = p + Vector((s * .055, -.07, -.10)), p + Vector((s * .015, -.17, -.155))
        street.bar(k, [tuple(p), tuple(e), tuple(h)], .015, 'iron', 6); ball(k, 'brass', S.Matrix.Translation(e), .024, 6)
        for t in (-1, 1): street.bar(k, [tuple(h), tuple(h + Vector((t * .030, -.030, -.012))), tuple(h + Vector((t * .012, -.068, -.026)))], .010, 'brass', 5)
    return k


BUILD = {'garden': garden, 'crops': crops, 'robot': robot}
VIEWS = {'hero': (-30, 24, 15), 'front': (0, 14, 14), 'back': (150, 24, 15), 'top': (-25, 60, 16), 'corner': (-25, 14, 5), 'tank': (25, 14, 5)}


def load(mode, names=('garden', 'crops', 'robot')):
    """The models in one empty scene, crops as loose nodes that can be copied into beds."""
    bpy.ops.wm.read_factory_settings(use_empty=True); mats = S.materials(mode); out = {}
    for n in names:
        k = BUILD[n](); out[n] = S.to_blender(k, n, mats)
    return out


def plant(roots, name, x, y, z=SOIL):
    for o in list(roots['crops'].children):
        if o.name.split('.')[0].rsplit('_', 1)[0] == name and not o.get('copy'):
            c = o.copy(); c['copy'] = 1; c.hide_render = False; bpy.context.collection.objects.link(c); c.parent = None; c.location = (x, y, z)


def hide_crops(roots):
    for o in roots['crops'].children: o.hide_render = True


def sheet(path, mode='library', size=(1500, 1000)):
    roots = load(mode)
    for (x, y), name in zip(BEDS, SHOW): plant(roots, name, x, y)
    hide_crops(roots); roots['robot'].location = (-1.5, -1.9, .35); roots['robot'].rotation_euler.z = -.5
    S.stage(mode == 'clay', [((0, -4.1, 1.9), 25)]); S.shot(path, (0, .1, .5), -24, 30, 15.5, size, 46)


def icons():
    """Pictures for the seed list, 144 px, on the lawn colour of the other lists."""
    from PIL import Image
    out = os.path.join(S.ROOT, 'site', 'assets', 'shops')
    roots = load('library')
    hide_crops(roots); roots['garden'].hide_render = True
    for o in roots['garden'].children: o.location.x += 60
    for o in roots['robot'].children: o.location.x += 90
    S.stage(False)
    def take(name, target, yaw, pitch, dist):
        S.shot('/tmp/icon.png', target, yaw, pitch, dist, (288, 288), 50); Image.open('/tmp/icon.png').convert('RGB').resize((144, 144), Image.LANCZOS).save(os.path.join(out, name + '.webp'), quality=82, method=6)
    near = {'carrot': (.12, 1.9), 'beet': (.14, 2.0), 'cabbage': (.12, 1.9), 'tomato': (.5, 2.4), 'corn': (.62, 2.9), 'pumpkin': (.22, 2.3), 'strawberry': (.36, 1.9), 'apple': (.88, 3.0), 'grape': (.75, 2.9), 'burger': (.36, 2.3)}
    for i, (name, (h, d)) in enumerate(near.items()):
        plant(roots, name, i * 12, 40, 0); take('crop_' + name, (i * 12, 40, h), -28, 28, d)
    take('robot', (90, 0, 1.02), -26, 10, 1.9); take('garden', (60, 0, .3), -26, 32, 17)


if __name__ == '__main__':
    if '--sheet' in sys.argv:
        i = sys.argv.index('--sheet'); sheet(sys.argv[i + 1], 'clay' if 'clay' in sys.argv else 'library')
    elif '--icons' in sys.argv: icons()
    else: S.main(BUILD, 'garden,crops,robot', {}, VIEWS, {'garden': (0, 0, .6), 'crops': (16, 0, .6), 'robot': (0, 0, 1), 'corner': (-3.6, -3.4, .5), 'tank': (3.7, -3.3, .7)}, small=('robot',))
