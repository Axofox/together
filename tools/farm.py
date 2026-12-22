"""The farmer's house, Cluck & Cog: a mechanical hen in a straw hat, sitting on her nest, built from the shops' kit (tools/shops.py).

The hen is the house. Clay feathers are the roof, the plastered belly is the wall, the nest stands on a stone footing. She looks to
the left (-x), so the front (-y) shows her whole outline; her lifted wing is the canopy over the door and the farm stand.
The joke: a boiler, a flywheel and a chute under the tail. She lays boiled eggs.

Run: python3 tools/farm.py [--macro --export] [--shots clay|paint] [--views hero,front] [--size 700]     (same flags as tools/shops.py)
Name board: python3 tools/shop_signs.py --only farmsign
"""
import os
import sys
from math import cos, pi, radians, sin

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shops as S
import fishhut
from fishhut import rivets
from greenhouse import grow, sack
from homes import greens, still
from robotstore import lens
from shops import Kit, T, Vector, boiler, main

BASE = .46                                                     # top of the stone footing
DOOR, SHOP, FACE = -.45, 1.42, -2.98                           # the door, the window beside it, how far the porch comes out
HEAD = (-2.42, 5.42)                                           # middle of the head: x, z

# the body from chest to tail: x, half width, lowest, highest
RINGS = [(-3.10, .42, 1.62, 2.62), (-2.85, .98, 1.05, 3.28), (-2.3, 1.62, .60, 3.95), (-1.4, 2.08, .32, 4.24), (-.3, 2.26, .22, 4.16), (.8, 2.16, .30, 4.02), (1.7, 1.78, .62, 4.06), (2.5, 1.16, 1.22, 4.28), (3.05, .58, 2.10, 4.36)]
# the neck, from the shoulders to under the head: z, middle x, half length, half width
NECK = [(2.50, -1.52, 1.68, 1.94), (3.05, -1.62, 1.50, 1.62), (3.60, -1.86, 1.24, 1.32), (4.15, -2.10, 1.02, 1.04), (4.70, -2.30, .88, .86), (5.20, -2.40, .82, .80)]


def smooth(rows, u):
    """A smooth curve through the rows, by their first number."""
    u = min(max(u, rows[0][0]), rows[-1][0])
    i = next(i for i in range(len(rows) - 1) if u <= rows[i + 1][0])
    P = [rows[max(0, min(len(rows) - 1, i + d))] for d in (-1, 0, 1, 2)]; h = P[2][0] - P[1][0]; t = (u - P[1][0]) / h; out = []
    for c in range(1, len(rows[0])):
        m0, m1 = ((P[b][c] - P[a][c]) / max(P[b][0] - P[a][0], .01) * h for a, b in ((0, 2), (1, 3)))
        out.append((2 * t ** 3 - 3 * t * t + 1) * P[1][c] + (t ** 3 - 2 * t * t + t) * m0 + (3 * t * t - 2 * t ** 3) * P[2][c] + (t ** 3 - t * t) * m1)
    return out


def line(k, pts, r, mat, n=6, shut=False):
    """The fishing hut's round bar; on wood and straw the grain runs along it."""
    fishhut.line(k, pts, r, mat, n, shut)
    if mat not in ('timber', 'straw'): return
    pts = [Vector(p) for p in pts]; run = [0]; s, q = k.rnd.random(), S.metres(mat)
    for a, b in zip(pts, pts[1:] + pts[:1]): run.append(run[-1] + (b - a).length)
    node, m, vs, fs = k.parts[-1]; c = len(pts) if shut else len(pts) - 1; out = []
    for i, (f, uv) in enumerate(fs):
        if i < c * n:
            j = i % n; a, b = ((j, j + 1) if mat == 'straw' else (abs(j - n / 2), abs(j + 1 - n / 2))); w = (lambda t: t * 2 * pi * r / n / q + s) if mat == 'straw' else (lambda t: (int(s * 8) + .5) / 8 + (t / n - .25) * .16)
            x0, x1 = run[i // n] / q + s, run[i // n + 1] / q + s; uv = [(x0, w(a)), (x0, w(b)), (x1, w(b)), (x1, w(a))]
        out.append((f, uv))
    k.parts[-1] = (node, m, vs, out)


# Three surfaces to lay feathers on. Each takes (u, v) in metres: u runs to the feather's tip, v across.
def body_at(x, a):
    """a = 0 on the back, + towards the front of the house (-y)."""
    w, lo, hi = smooth(RINGS, x); q = lambda t: abs(t) ** .88 * (1 if t > 0 else -1)
    return Vector((min(max(x, RINGS[0][0]), RINGS[-1][0]), -w * q(sin(a)), (lo + hi) / 2 + (hi - lo) / 2 * q(cos(a))))


def neck_at(z, a):
    """a = 0 faces the way she looks (-x)."""
    cx, rx, ry = smooth(NECK, z)
    return Vector((cx - rx * cos(a), -ry * sin(a), min(max(z, NECK[0][0]), NECK[-1][0])))


def wing_at(d, x):
    """The lifted wing: d metres down from the shoulder, bent like a hand; it trails a little to the tail."""
    s = (x + 1.75) / 4.1; root = body_at(min(x, 2.3), radians(44))
    return Vector((x + .34 * d, root.y + .10 - d * .86, root.z + .12 - .30 * d - .13 * d * d + .10 * sin(pi * min(1, max(0, s)))))


def out_of(f, u, v, inside):
    """Which way is out of a surface at (u, v)."""
    e = .02; n = (f(u + e, v) - f(u - e, v)).cross(f(u, v + e) - f(u, v - e))
    if n.length < 1e-9: return Vector((0, 0, 1))
    n.normalize()
    return n if n.dot(f(u, v) - Vector(inside)) > 0 else -n


def feather(k, f, u, v, L, W, mat, inside, across=1.0, down=1, lift=.10, off=.03, tip=.40):
    """One feather on the surface f: flush at the root, standing a little off at the round tip. across: v per metre. down: does u grow to the tip?"""
    th = .045; shape = [(0, -.46), (.55, -.54), (.82, -tip), (1.0, 0), (.82, tip), (.55, .54), (0, .46)]; j = k.rnd.uniform(-.012, .012); turn = k.rnd.uniform(-.05, .05)
    def at(a, b, o):
        p, q = u + down * a * L, v + (b * W + turn * a * L) * across
        return f(p, q) + out_of(f, p, q, inside) * (off + lift * a + j + o)
    v_ = [at(a, b, 0) for a, b in shape] + [at(.5, 0, .030)] + [at(a, b, -th) for a, b in shape]
    n = len(shape); q = S.metres(mat); s = k.rnd.random(); row = (int(s * 8) + .5) / 8; wood = S.MATS[mat][0] in ('wood', 'paint')
    fs = [(i, (i + 1) % n, n) for i in range(n)] + [((i + 1) % n, i, n + 1 + i, n + 1 + (i + 1) % n) for i in range(n)]
    P = shape + [(.5, 0)] + shape
    k.add(mat, v_, fs, [[(s + P[t][0] * L / q, (row + P[t][1] * .11 if wood else s * 3 + P[t][1] * W / q) + (t > n) * .01) for t in g] for g in fs])


def plate(k, mat, rows, th, inside):
    """A bent plate through a grid of points, th thick, its texture in metres."""
    n, m = len(rows), len(rows[0]); P = [p for r in rows for p in r]; q = S.metres(mat); N = []
    for i in range(n):
        for j in range(m):
            a, b = rows[min(i + 1, n - 1)][j] - rows[max(i - 1, 0)][j], rows[i][min(j + 1, m - 1)] - rows[i][max(j - 1, 0)]
            c = a.cross(b); c = c.normalized() if c.length > 1e-9 else Vector((0, 0, 1)); N.append(c if c.dot(rows[i][j] - Vector(inside)) > 0 else -c)
    v = P + [p - c * th for p, c in zip(P, N)]
    U = [sum((rows[t][m // 2] - rows[t - 1][m // 2]).length for t in range(1, i + 1)) for i in range(n)]; mid = max(range(n), key=lambda i: sum((rows[i][j] - rows[i][j - 1]).length for j in range(1, m)))
    A = [sum((rows[mid][t] - rows[mid][t - 1]).length for t in range(1, j + 1)) for j in range(m)]
    f = [(i * m + j, i * m + j + 1, i * m + m + j + 1, i * m + m + j) for i in range(n - 1) for j in range(m - 1)]
    f += [tuple(t + n * m for t in s[::-1]) for s in f]
    edge = list(range(m)) + [i * m + m - 1 for i in range(1, n)] + [(n - 1) * m + j for j in range(m - 2, -1, -1)] + [i * m for i in range(n - 2, 0, -1)]
    f += [(a, a + n * m, b + n * m, b) for a, b in zip(edge, edge[1:] + edge[:1])]
    k.add(mat, v, f, [[(U[(t % (n * m)) // m] / q, A[t % m] / q) for t in s] for s in f])


# ------------------------------------------------------------------ the hen
IN = (0, 0, 2.2)                                               # a point inside the body


def nest(k):
    """A round footing of field stone, and on it a thick ring of straw, tied with rope. It opens at the door."""
    M = T(-.05, 0) @ S.Matrix.Diagonal((1, .87, 1, 1))
    k.lathe([(3.20, -.35), (3.14, BASE - .10), (3.05, BASE - .01), (2.2, BASE)], M, 'stone', 26, False)
    k.lathe([(2.75, .60), (2.60, .84), (1.6, .90), (.0005, .92)], M, 'straw', 20, False)                       # she sits on it, so there is no gap below her
    ring = lambda t, R, z: Vector((-.05 + R * cos(t), .87 * R * sin(t), z))
    a0, a1 = radians(-90 + 9), radians(270 - 23); r = k.rnd                          # from the right of the door all the way round to its left
    for R, z, w in ((2.78, .68, .25), (2.55, .92, .24), (2.86, .56, .17)):
        n = 30; line(k, [ring(a0 + (a1 - a0) * i / n, R + r.uniform(-.045, .045), z + r.uniform(-.035, .035)) for i in range(n + 1)], w, 'straw', 7)
    for i in range(64):                                                                # loose straws
        t = a0 + (a1 - a0) * (i + r.random()) / 64; R, z = r.choice(((3.02, .72), (2.92, .92), (2.72, 1.12), (2.98, .66)))
        p = ring(t, R - .23, z - .06); d = (ring(t + .1, R, z) - p).normalized() * r.choice((-1, 1)) + Vector((cos(t) * r.uniform(0, .5), sin(t) * r.uniform(0, .5), r.uniform(-.25, .45)))
        k.beam(p, p + d.normalized() * r.uniform(.35, .75), .034, .022, 'straw', 0, (cos(t), sin(t), .01))
    for i in range(9):
        t = a0 + (a1 - a0) * (i + .5) / 9; c = ring(t, 2.72, .77); o = (c - ring(t, 0, .77)).normalized()
        line(k, [c + o * .40 * cos(s) + Vector((0, 0, .46 * sin(s))) for s in [pi * j / 7 - .7 for j in range(8)]], .030, 'rope', 4)


def body(k):
    r = k.rnd; xs = [-3.10, -2.95, -2.7, -2.3, -1.8, -1.1, -.3, .5, 1.2, 1.8, 2.4, 2.8, 3.05]
    for s in (-1, 1): plate(k, 'plaster', [[body_at(x, s * radians(d)) for d in (52, 66, 80, 94, 108, 122, 136, 152, 180)] for x in xs], .08, IN)          # the wall
    plate(k, 'boards', [[body_at(x, radians(d)) * .995 for d in range(-54, 55, 18)] for x in xs], .06, IN)                                                 # boards under the feathers
    for x in (-2.35, -1.45, .55, 2.25):                                                                                                       # the timber frame: bent ribs and a rail under the eaves
        for s in (-1, 1): line(k, [body_at(x, s * radians(d)) for d in range(56, 141, 12)], .095, 'timber', 6)
    for s in (-1, 1): line(k, [body_at(x, s * radians(64)) for x in xs[5:-1]], .105, 'timber', 6)
    x, row = -1.95, 0                                                                  # the roof: rows of clay feathers from the shoulders to the tail, a copper one wherever she was mended
    while x < 2.75:
        w, lo, hi = smooth(RINGS, x + .3); R = (w + (hi - lo) / 2) / 2; reach = radians(70); W = .60; n = max(4, round(2 * reach * R / W)) + 1
        if n % 2 == row % 2: n += 1
        for i in range(n):
            a = (i - (n - 1) / 2) * 2 * reach / (n - 1)
            feather(k, body_at, x, a, .82, 2 * reach * R / (n - 1) * 1.14, 'softcopper' if r.random() < .09 else 'clay', IN, 1 / R)
        x += .47; row += 1
    k.lathe([(.44, 0), (.52, .03), (.50, .10), (.0005, .16)], T(3.0, 0, 3.23, ry=pi / 2) @ S.Matrix.Diagonal((2.0, 1.1, 1, 1)), 'softcopper', 14, False)     # closed below the tail
    W = T(-3.06, 0, 0, rz=-pi / 2); k.lathe([(.60, -.10), (.60, .02), (.48, .06), (.0005, .06)], W @ T(0, 0, 2.12, rx=pi / 2), 'timber', 16, False); k.porthole(W @ T(0, -.06), 0, 2.12, .33)


def head(k):
    """Cream hackles, a riveted copper head, a brass beak, a straw hat with a hole for the comb."""
    hx, hz = HEAD; r = k.rnd; core = lambda z: (smooth(NECK, z)[0], 0, z - .3)
    plate(k, 'boards', [[neck_at(z, 2 * pi * i / 16) for i in range(17)] for z in (3.1, 3.6, 4.15, 4.7, 5.2)], .04, (-2.0, 0, 4.2))
    for row, (z, n) in enumerate(((3.26, 17), (3.66, 15), (4.06, 14), (4.46, 12), (4.84, 11), (5.16, 10))):                             # hackles hang down, upper rows over the lower ones
        for i in range(n):
            a = 2 * pi * (i + .5 * (row % 2)) / n; _, rx, ry = smooth(NECK, z - .3); R = (rx + ry) / 2
            if abs(a - pi) < (1.55, .9)[row] if row < 2 else False: continue                                                                    # the back is already covered
            feather(k, neck_at, z, a, .74, 2 * pi * R / n * 1.16, 'softcopper' if r.random() < .10 else 'plaster', core(z), 1 / R, -1, .13, .03, .34)
    H = T(hx, 0, hz)
    k.lathe([(.80, -.42), (.90, -.38), (.92, -.28), (.84, -.22)], H, 'brass', 18, False)                                   # the collar
    k.lathe([(.80, -.42)] + [(.90 * cos(a), .84 * sin(a)) for a in (-.30, -.05, .2, .45, .75, 1.05, 1.3)] + [(.0005, .84)], H @ S.Matrix.Diagonal((1.04, .94, 1, 1)), 'softcopper', 18, False)
    skin = lambda a, e, o=0: Vector((hx - (.936 + o) * cos(e) * cos(a), -(.846 + o) * cos(e) * sin(a), hz + (.84 + o) * sin(e)))
    for a in (pi * .52, -pi * .52):                                                                                        # riveted seams behind the eyes
        line(k, [skin(a, e, .004) for e in (-.25, 0, .25, .5, .75)], .034, 'softcopper', 5)
        rivets(k, [(skin(a + d, e), (skin(a + d, e) - Vector((hx, 0, hz))).normalized()) for d in (-.11, .11) for e in (-.10, .15, .40)])
    # beak: two shells of brass, a little open, as if she were about to say something
    B = T(hx - .82, 0, hz - .06, ry=-pi / 2 - .22)
    k.lathe([(.40, -.10), (.38, .06), (.29, .30), (.15, .54), (.0005, .70)], B @ S.Matrix.Diagonal((.86, .92, 1, 1)), 'brass', 12, False)
    k.lathe([(.29, -.10), (.27, .08), (.17, .30), (.0005, .46)], T(hx - .78, 0, hz - .30, ry=-pi / 2 - .55) @ S.Matrix.Diagonal((.60, .90, 1, 1)), 'brass', 10, False)
    k.lathe([(.40, -.10), (.46, -.02), (.40, .06)], B @ S.Matrix.Diagonal((.86, .92, 1, 1)), 'softcopper', 12, False)
    for s in (-1, 1):                                                                                                      # round eyes, half awake
        n = Vector((-.50, s * 1.0, .06)).normalized(); x = Vector((0, 0, 1)).cross(n).normalized(); up = n.cross(x)
        E = S.Matrix((x, up, n)).transposed().to_4x4(); E.translation = Vector((hx, 0, hz + .10)) + Vector((n.x * .90, n.y * .82, 0))
        lens(k, E, 3.0); lid(k, E @ T(rz=s * .14))
    k.moving('board', (hx - .88, 0, hz - .44))                                                                             # wattles
    for s in (-1, 1): k.lathe([(.0005, .06), (.09, 0), (.16, -.24), (.20, -.44), (.14, -.60), (.0005, -.66)], T(hx - .86, s * .15, hz - .42, rx=s * .16) @ S.Matrix.Diagonal((.55, 1, 1, 1)), 'comb', 10, False)
    still(k); hat(k, hx, hz)


def lid(k, E, R=.405, low=.16):
    """A teal lid, one smooth cap over the upper part of the eye, cut off level."""
    n, m = 13, 5; v = []
    for i in range(m):
        y = low + (R * .985 - low) * (i / (m - 1)) ** .8; w = max(R * R - y * y, 0) ** .5
        for j in range(n): x = w * (2 * j / (n - 1) - 1); v.append(E @ Vector((x, y, .09 + .30 * max(0, 1 - (x * x + y * y) / (R * R)) ** .5)))
    plate(k, 'paint', [v[i * n:i * n + n] for i in range(m)], .035, E @ Vector((0, 0, -.5)))


def hat(k, hx, hz):
    """Woven straw, a red band, and a hole in the crown: the comb is the steam whistle and needs the room."""
    M = T(hx + .06, 0, hz + .56, ry=.10); n = 22; r = k.rnd
    k.lathe([(.60, .02), (.60, .36), (.52, .52), (.36, .58), (.0005, .59)], M, 'straw', 16, False)
    wave = [.05 * sin(2 * 2 * pi * i / n + .6) + r.uniform(-.018, .018) for i in range(n)]; prof = [(.56, .06, 0), (.92, .03, .5), (1.26, .02, 1), (1.27, -.04, 1), (.92, -.04, .5), (.56, -.02, 0)]
    v = [(q * cos(2 * pi * i / n), q * .94 * sin(2 * pi * i / n), z + wave[i % n] * h) for q, z, h in prof for i in range(n)]
    f = [(a * n + i, a * n + (i + 1) % n, (a + 1) % 6 * n + (i + 1) % n, (a + 1) % 6 * n + i) for a in range(6) for i in range(n)]
    k.add('straw', v, f, [[((i + (t % n != i)) * .17, (.06, .30, .52, .55, .30, .06)[t // n] / 1.2) for t in g] for g, i in zip(f, [i for _ in range(6) for i in range(n)])], M)
    line(k, [M @ Vector((1.27 * cos(2 * pi * i / n), 1.27 * .94 * sin(2 * pi * i / n), -.01 + wave[i])) for i in range(n)], .045, 'straw', 5, True)
    k.lathe([(.60, .06), (.635, .07), (.635, .20), (.60, .21)], M, 'comb', 16, False)
    k.lathe([(.05, 0), (.05, .30)], M @ T(-.38, 0, .44, ry=-.2), 'brass', 6)
    for i, (x, h, w) in enumerate(((-.34, .46, .17), (-.08, .60, .19), (.19, .52, .18), (.42, .30, .14))):                 # the comb, four lobes
        k.lathe([(w * .62, 0), (w * .70, h * .35), (w, h * .72), (w * .80, h * .94), (.0005, h * 1.04)], M @ T(x, 0, .42, ry=.10 * (i - 1)) @ S.Matrix.Diagonal((1, .62, 1, 1)), 'comb', 9, False)
    k.hook('steam', M @ Vector((-.06, 0, 1.12)))


def wing(k):
    """Her left wing is lifted: four bent rafters, a rail on two posts, and three rows of feathers."""
    inside = lambda u, x: wing_at(u, x) - Vector((0, 0, 1))
    for x in (-1.55, -.35, .85, 2.0): line(k, [wing_at(d, x) - Vector((0, 0, .06)) for d in (-.30, 0, .4, .8, 1.2, 1.5)], .070, 'timber', 6)
    line(k, [wing_at(1.28, x) - Vector((0, 0, .17)) for x in (-1.75, -1.0, 0, 1.0, 1.9, 2.3)], .080, 'timber', 6)
    for x in (-1.50, 2.12):
        p = wing_at(1.28, x) - Vector((0, 0, .18)); k.block((.34, .34, .30), T(p.x, p.y, .08))
        k.lathe([(.085, 0), (.10, .10), (.065, .24), (.085, 1.0), (.065, p.z - .55), (.10, p.z - .38), (.10, p.z - .20)], T(p.x, p.y, .20), 'timber', 8)
        k.lathe([(.075, 0), (.105, .02), (.105, .09), (.075, .11)], T(p.x, p.y, 1.0), 'brass', 9, False)
    r = k.rnd
    for d, L, W, n, m in ((.98, .86, .50, 10, 'paint'), (.52, .80, .50, 10, 'plaster'), (.02, .84, .54, 9, 'clay')):          # long teal ones at the edge, cream, then clay
        for i in range(n):
            x = -1.62 + (3.75 if m != 'clay' else 3.6) * i / (n - 1); far = max(0, (x - .6) / 1.6)
            feather(k, wing_at, d, x, L * (1 + .30 * far * (m == 'paint')), 3.75 / (n - 1) * 1.18, 'softcopper' if r.random() < .08 else m, inside(d, x), 1, 1, .07, .05, .36)
    # the other wing is folded against her side
    for (a, x0, n, L), m in zip(((88, -1.05, 6, 1.25), (74, -1.30, 7, 1.0), (60, -1.45, 7, .86)), ('paint', 'plaster', 'clay')):
        for i in range(n): feather(k, body_at, x0 + i * .52, -radians(a), L, .62, m, IN, 1 / 1.9, 1, .10, .10 + .05 * (m != 'paint') + .01 * (m == 'clay'), .36)


def tail(k):
    """A fan of seven tall feathers on a brass hinge: teal, with copper between them."""
    c = Vector((2.86, 0, 3.72)); k.lathe([(.0005, -.62), (.20, -.56), (.24, 0), (.20, .56), (.0005, .62)], T(c.x, 0, c.z + .10, ry=.30), 'brass', 10, False)
    k.moving('tail', c)
    for i, (el, L, sp) in enumerate(((100, 1.75, 0), (84, 2.15, -.16), (70, 2.30, .16), (56, 2.25, -.22), (42, 2.05, .22), (28, 1.75, -.14), (14, 1.40, .14))):
        e = radians(el); d = Vector((cos(e), sp, sin(e))).normalized(); up = Vector((-sin(e), 0, cos(e))); y = Vector((0, 1, 0)); w = .37; rows, rib = [], []
        for t, q in ((.06, .30), (.25, .62), (.45, .90), (.65, 1.0), (.82, .86), (.94, .52), (1.0, .10)):
            m = c + d * L * t - up * (.34 * t * t * L / 2) + y * (sp * .5 * t); rib.append(m)
            rows.append([m + up * w * q * s + y * (-.10 * (1 - abs(s)) * (1 if sp <= 0 else -1)) for s in (-1, -.5, 0, .5, 1)])
        plate(k, 'softcopper' if i % 2 == 0 else 'paint', rows, .045, m + y * (9 if sp <= 0 else -9))
        off = y * (-.115 if sp <= 0 else .115); line(k, [p + off for p in rib[:-1]], .034, 'brass', 5); line(k, [p - off * -.10 for p in rib[:-1]], .055, 'brass', 5)
    still(k)


# ------------------------------------------------------------------ the house
def porch(k):
    """The door in its stone arch, and the window of the farm stand beside it."""
    w, z1 = 1.42, 2.62; pts = [(-w / 2, .1), (w / 2, .1), (w / 2, 2.0)] + [(w / 2 * cos(a), 2.0 + (z1 - 2.0) * sin(a)) for a in [pi * i / 8 for i in range(1, 8)]] + [(-w / 2, 2.0)]
    k.prism(pts, 1.35, T(DOOR, FACE), 'plaster')
    k.door(T(DOOR, FACE), 0, BASE, .98, 1.88); k.lamp(T(DOOR, FACE), .98, 1.98)
    k.box((.20, .5, 1.3), T(DOOR + .98, FACE + .24, 1.65), 'timber', .03)
    y = -2.52; W = T(SHOP, y)
    k.box((1.60, .90, 1.50), T(SHOP, y + .455, 1.80), 'plaster', .05); k.window(W, 0, 1.36, 1.06, .92, 3, 2)
    for s in (-1, 1): k.box((.17, .20, 1.60), W @ T(s * .80, .02, 1.80)); k.beam(W @ Vector((s * .62, .10, .92)), W @ Vector((s * .62, -.26, 1.22)), .12, .12, out=(1, 0, 0))
    k.box((1.84, .24, .17), W @ T(0, .02, 2.56)); k.box((1.90, .46, .11), W @ T(0, -.15, 1.24), 'boards', .03)
    for x, s in ((-.62, .26), (.10, .20), (.66, .24)):                       # eggs in straw cups on the counter
        k.lathe([(.07 , 0), (.12, .06), (.10, .09)], W @ T(x, -.24, 1.29), 'straw', 8); egg(k, W @ T(x, -.24, 1.33), s)
    for x in (.55, -.9):                                                     # two small windows at the back, under the folded wing
        B = T(x, body_at(x, -radians(86)).y + .02, 0, rz=pi)
        k.box((1.16, .60, 1.20), B @ T(0, .27, 1.44), 'plaster', .05); k.window(B, 0, 1.0, .72, .74)


def egg(k, M, h, mat='plaster'):
    k.lathe([(.0005, 0), (.24 * h, .06 * h), (.36 * h, .22 * h), (.385 * h, .40 * h), (.31 * h, .66 * h), (.17 * h, .90 * h), (.0005, h)], M, mat, 12, False)


def egg_machine(k):
    """Boiler, engine and flywheel; the finished egg rolls down the chute into the straw."""
    bx, by = 3.95, 1.95
    boiler(k, bx, by, .72, 1.15, .36)
    k.pipe([(bx, by + .32, .98), (bx, by + .32, 2.45)], .10, 'iron', 9); k.lathe([(.11, 0), (.11, .04), (.19, .16), (.19, .22), (.11, .22)], T(bx, by + .32, 2.42), 'softcopper', 10)
    k.pipe([(bx, by - .20, 1.02), (bx, by - .20, 1.72), (2.75, by - .20, 1.72), (2.0, .95, 1.72)], .065, 'softcopper', 8)
    fy = by - 1.18; k.block((.36, .36, .60), T(bx - .02, fy, .27)); k.cyl(.042, .56, T(bx - .24, fy, .70, ry=pi / 2), 'steel', 8); k.pipe([(bx, by - .62, .70), (bx, fy + .12, .70)], .05, 'brass')
    k.moving('flywheel', (bx + .24, fy, .70)); k.wheel(.44, .09, T(bx + .22, fy, .70, rz=pi / 2)); still(k)
    # the chute: half a copper pipe on two trestles
    h = body_at(2.72, radians(112)); out = out_of(body_at, 2.72, radians(112), IN)
    P = [Vector(p) for p in ((h.x - .12, h.y + .10, h.z - .34), (3.02, h.y - .02, h.z - .52), (3.48, -.94, 1.24), (3.98, -.97, .92), (4.38, -1.0, .84))]; r = .30; rows = []
    for i, p in enumerate(P):
        d = (P[min(i + 1, 4)] - P[max(i - 1, 0)]).normalized(); s = Vector((0, 0, 1)).cross(d).normalized(); up = d.cross(s)
        rows.append([p + s * r * cos(a) + up * (r * sin(a) + r) for a in [pi + pi * j / 8 for j in range(9)]])
    plate(k, 'softcopper', rows, .05, (3.4, -.7, 9))
    for j in (0, 8): line(k, [q[j] for q in rows], .038, 'brass', 5)
    for i in (2, 3):
        p = P[i]
        for s in (-1, 1): k.beam((p.x, p.y + s * .30, -.05), (p.x, p.y + s * .16, p.z + .06), .09, .09, out=(1, 0, 0))
        k.box((.10, .62, .10), T(p.x, p.y, p.z - .02), ch=.02)
    p = P[2]; egg(k, T(p.x - .16, p.y + .02, p.z + .10, ry=1.95), .46)
    # the hatch she drops them from, and the box of straw at the end
    H = out.to_track_quat('Z', 'Y').to_matrix().to_4x4(); H.translation = h
    k.lathe([(.36, -.12), (.46, -.08), (.46, .08), (.36, .12), (.36, -.12)], H, 'brass', 16, False); k.lathe([(.37, .03), (.0005, .04)], H, 'dark', 12, False)
    C = T(4.82, -1.0, 0, rz=-.18)
    for z in (.10, .27, .44):
        for s in (-1, 1): k.box((1.04, .045, .15), C @ T(0, s * .45, z), 'boards', .012, .004); k.box((.045, .90, .15), C @ T(s * .50, 0, z), 'boards', .012, .004)
    for a in (-1, 1):
        for b in (-1, 1): k.box((.09, .09, .60), C @ T(a * .47, b * .42, .27), ch=.018)
    k.box((.96, .86, .34), C @ T(0, 0, .22), 'straw', .06, .02)
    for i, (x, y, a) in enumerate(((-.20, -.14, .5), (.22, .02, -.6), (-.05, .24, .2))): egg(k, C @ T(x, y, .34, rx=a, ry=.25 * a), .46, 'gold' if i == 1 else 'plaster')
    for i in range(12):
        t = k.rnd.uniform(0, 6.28); q = C @ Vector((.36 * cos(t), .32 * sin(t), .37)); k.beam(q, q + Vector((cos(t * 3) * .3, sin(t * 3) * .3, k.rnd.uniform(.02, .16))), .03, .02, 'straw', 0, (0, 0, 1))


def bale(k, x, y, z=0, rz=0.0):
    """A straw bale, tied twice."""
    M = T(x, y, z, rz=rz); k.box((1.02, .58, .50), M @ T(0, 0, .25), 'straw', .07, .02)
    for s in (-1, 1):
        for a, b, c, d in ((0, .515, .60, .03), (0, -.01, .60, .03)): k.plain((.04, c, d), M @ T(s * .26, 0, b), 'rope')
        for t in (-1, 1): k.plain((.04, .03, .52), M @ T(s * .26, t * .295, .25), 'rope')


def pitchfork(k, a, b):
    a, b = Vector(a), Vector(b); M = (b - a).to_track_quat('Z', 'X').to_matrix().to_4x4(); M.translation = a; L = (b - a).length
    k.lathe([(.028, 0), (.026, L - .40)], M, 'boards', 6); k.plain((.34, .04, .04), M @ T(0, 0, L - .40), 'iron')
    for s in (-1, 0, 1): k.plain((.026, .026, .42), M @ T(s * .155, 0, L - .20), 'iron')


def yard(k):
    bale(k, -4.55, -.62, 0, 1.35); bale(k, -4.50, .55, 0, 1.75); bale(k, -4.50, .0, .50, 1.5)
    pitchfork(k, (-4.35, -1.55, -.03), (-4.22, -1.02, 1.62))
    # the name, on two posts by the path
    x, y = -3.35, -3.30; k.plumb = 0
    for s in (-1, 1): k.box((.14, .14, 1.72), T(x + s * 1.28, y + .10, .80), ch=.03); k.lathe([(.10, 0), (.10, .03), (.03, .10), (.0005, .105)], T(x + s * 1.28, y + .10, 1.645, rz=pi / 4), 'timber', 8)
    k.signboard(T(x, y, 1.16, rx=-.05), 2.72, .47, 0, 'farmsign', 1); k.plumb = None
    # today's harvest under the wing
    for cx, cy, rz, crop in ((.86, -3.18, .10, 'carrot'), (1.90, -3.12, -.12, 'cabbage')):
        C = T(cx, cy, 0, rz=rz)
        for z in (.09, .24, .39):
            for s in (-1, 1): k.box((.86, .04, .13), C @ T(0, s * .30, z), 'boards', .010, .004); k.box((.04, .60, .13), C @ T(s * .41, 0, z), 'boards', .010, .004)
        for a in (-1, 1):
            for b in (-1, 1): k.box((.07, .07, .50), C @ T(a * .385, b * .27, .24), 'timber', .014)
        k.plain((.78, .56, .26), C @ T(0, 0, .16), 'soil')
        grow(k, crop, cx, cy, .22, .62, rz)
    grow(k, 'pumpkin', -1.98, -3.62, -.03, .82, .3)
    k.lathe([(.17, 0), (.19, .05), (.19, .42), (.11, .54), (.11, .62), (.15, .65), (.13, .68), (.0005, .68)], T(-1.55, -3.12, -.02), 'steel', 12, False)               # a milk can
    k.lathe([(.193, .10), (.205, .12), (.193, .14)], T(-1.55, -3.12, -.02), 'brass', 12, False)
    for i, (x, y) in enumerate(((DOOR + .04, -4.12), (DOOR - .12, -4.60), (DOOR + .06, -5.08))): k.box((.74 - .06 * i, .40, .09), T(x, y, .005, rz=.2 * (i - 1)), 'block', .04, .02)


def farm():
    k = Kit(119, lean=0, ground=BASE); k.light = True
    nest(k); body(k); head(k); wing(k); tail(k); porch(k); egg_machine(k); yard(k)
    k.chimney(.95, .95, 3.2, 5.55, .62)
    k.hook('door', (DOOR, FACE, 0)); k.hook('serve', (SHOP, -4.3, 0)); k.hook('lamp', (DOOR + .98, FACE - .33, 1.89)); k.hook('window', (SHOP, -2.7, 1.85)); k.hook('light', (.5, -4.2, 2.3))
    greens(k, ((-3.0, -2.55, .42, 1), (-2.2, -3.05, .34, 0), (-4.75, -3.15, .40, 1), (-4.95, 1.25, .40, 0), (-3.35, 2.05, .46, 1), (-1.6, 2.98, .40, 0), (-.2, 3.08, .46, 1), (1.6, 2.92, .40, 0), (3.0, 2.25, .44, 1), (4.75, 2.45, .36, 0),
               (4.75, .35, .36, 0), (3.05, -2.05, .46, 1), (3.5, -1.75, .34, 0), (2.55, -3.4, .32, 0), (5.55, -1.45, .34, 0)),
           ((-3.2, -2.75), (-4.6, -3.35), (-3.1, 2.3), (.1, 3.2), (3.2, -2.25), (2.9, 2.45), (4.95, .55)))
    return k


VIEWS = {'hero': (-28, 14, 18), 'front': (0, 8, 18), 'right': (50, 14, 18), 'back': (160, 18, 18), 'left': (-85, 14, 18), 'top': (-20, 52, 19), 'face': (-38, 8, 7), 'door': (-8, 8, 8), 'eggs': (48, 16, 8), 'game': (-20, 32, 19)}
LAMPS = {'farm': [((.55, -3.4, 1.8), 18), ((1.5, -3.3, 2.0), 12), ((-1.5, -4.6, 2.6), 22)]}
AIM = {'farm': (0, 0, 2.9), 'face': (-2.6, 0, 5.2), 'door': (.4, -2.6, 1.7), 'eggs': (3.6, -.2, 1.4)}

if __name__ == '__main__':
    main({'farm': farm}, 'farm', LAMPS, VIEWS, AIM)
