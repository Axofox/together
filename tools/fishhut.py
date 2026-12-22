"""The fishing hut, Gill & Gear: a mechanical fish on a deck in the lake, built from the shops' kit (tools/shops.py).

The hut is the fish. Its open mouth is the front, with the fishing tackle inside; the deck runs around it, with a fishing spot on
the left and on the right, and a bridge leads to the shore. The joke: the fish carries its own lamp on a rod, like an angler fish, and its
steam turns a paddle wheel that stirs the lake, so the real fish come to look.

z = 0 is the water, not the ground. Front is -y, where the bridge leaves. Deck, spots and bridge have the same sizes in site/fishhut.js.

Run: python3 tools/fishhut.py [--macro --export] [--shots clay|paint] [--views hero,mouth]     (same flags as tools/shops.py)
Name board: python3 tools/shop_signs.py --only fishsign
"""
import os
import sys
from math import cos, hypot, pi, radians, sin

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shops as S
from homes import still
from shops import Kit, T, Vector, bpy, main
from tavern import bar, keg

DECK = 1.05                                                    # top of the planks above the water
OUT = [(-2.9, -5.9), (2.9, -5.9), (4.2, -4.6), (4.2, 2.3), (3.1, 3.4), (-3.1, 3.4), (-4.2, 2.3), (-4.2, -4.6)]      # the deck
SPOT = (4.1, 5.5, -4.5, -2.7)                                  # a fishing spot: from, to (to both sides), y from, to
BRIDGE = (1.15, -15.6, -5.9, .42)                              # half width, shore end, deck end, rise in the middle
LEAF, WIRE = .012, .010

# the body, from the lips to the tail: y, half width, lowest, highest
RINGS = [(-3.05, 1.62, .86, 3.62), (-2.45, 1.86, .62, 3.86), (-1.5, 2.04, .40, 4.06), (-.4, 2.06, .30, 4.10), (.7, 1.84, .36, 3.90), (1.7, 1.42, .62, 3.50), (2.6, .90, 1.10, 3.04), (3.3, .48, 1.56, 2.72), (3.8, .30, 1.78, 2.56)]


def ring(y):
    """Half width, lowest and highest point of the body at y, a smooth curve through RINGS."""
    y = min(max(y, RINGS[0][0]), RINGS[-1][0])
    i = next(i for i in range(len(RINGS) - 1) if y <= RINGS[i + 1][0])
    P = [RINGS[max(0, min(len(RINGS) - 1, i + d))] for d in (-1, 0, 1, 2)]; h = P[2][0] - P[1][0]; t = (y - P[1][0]) / h; out = []
    for c in (1, 2, 3):
        m0, m1 = ((P[b][c] - P[a][c]) / max(P[b][0] - P[a][0], .01) * h for a, b in ((0, 2), (1, 3)))
        out.append((2 * t ** 3 - 3 * t * t + 1) * P[1][c] + (t ** 3 - 2 * t * t + t) * m0 + (3 * t * t - 2 * t ** 3) * P[2][c] + (t ** 3 - t * t) * m1)
    return out


def skin(y, a, off=0.0):
    """A point on the body: a = 0 on the back, + to the right. The mouth end is tilted, so the lower jaw reaches further out."""
    w, lo, hi = ring(y); q = lambda v: abs(v) ** .86 * (1 if v > 0 else -1)
    z = (lo + hi) / 2 + (hi - lo) / 2 * q(cos(a)); lean = max(0, 1 - (y + 3.05) / 1.8)
    p = Vector((w * q(sin(a)), y + lean * (.42 * (z - lo) / (hi - lo) - .22), z))
    return p + normal(y, a) * off if off else p


def normal(y, a):
    y = min(max(y, -3.03), 3.78); e = .02
    return (skin(y, a + e) - skin(y, a - e)).cross(skin(y + e, a) - skin(y - e, a)).normalized()


def sheet(k, mat, ys, angles, off, th, close=True):
    """A bent plate on the body between two sets of lines, th thick, its texture in metres."""
    n, m = len(ys), len(angles); top = [skin(y, a, off) for y in ys for a in angles]; low = [skin(y, a, off - th) for y in ys for a in angles]
    q, v = S.metres(mat), top + low; around = lambda i, j: angles[j] * ring(ys[i])[0]
    uv = lambda t: ((ys[(t % (n * m)) // m]) / q, around((t % (n * m)) // m, t % m) / q)
    f = [(i * m + j, i * m + j + 1, i * m + m + j + 1, i * m + m + j) for i in range(n - 1) for j in range(m - 1)]
    f += [tuple(t + n * m for t in s[::-1]) for s in f]
    edge = [j for j in range(m)] + [i * m + m - 1 for i in range(1, n)] + [(n - 1) * m + j for j in range(m - 2, -1, -1)] + [i * m for i in range(n - 2, 0, -1)]
    f += [(a, a + n * m, b + n * m, b) for a, b in zip(edge, edge[1:] + edge[:1])]
    k.add(mat, v, f, [[uv(t) for t in s] for s in f])


def line(k, pts, r, mat, n=6, shut=False):
    """A round bar through many points, one skin, no joints. shut: a ring."""
    pts = [Vector(p) for p in pts]; c = len(pts); v = []
    for i, p in enumerate(pts):
        a, b = (pts[i - 1], pts[(i + 1) % c]) if shut else (pts[max(0, i - 1)], pts[min(c - 1, i + 1)])
        d = (b - a).normalized(); u = d.cross(Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((0, 1, 0))).normalized(); w = d.cross(u)
        v += [p + u * r * cos(2 * pi * j / n) + w * r * sin(2 * pi * j / n) for j in range(n)]
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) % c * n + (j + 1) % n, (i + 1) % c * n + j) for i in range(c if shut else c - 1) for j in range(n)]
    u = [[([0, .1, .1, 0][j] + (s % n) * .03, [0, 0, .25, .25][j] + (s // n) * .25) for j, s in enumerate(t)] for t in f]
    if not shut: f += [tuple(range(n)), tuple(range((c - 1) * n, c * n))]; u += [[(.3, .3)] * n] * 2
    k.add(mat, v, f, u)


def rivets(k, pts, r=.034, mat='brass'):
    for p, n in pts:
        M = n.to_track_quat('Z', 'Y').to_matrix().to_4x4(); M.translation = p - n * .026
        k.lathe([(r, 0), (r, .018), (r * .75, .018 + r * .7), (.0005, .018 + r)], M, mat, 5, False)


def around(k, y, r, mat, off=.0, a0=0, a1=2 * pi, n=26, seg=6):
    """A band round the whole body."""
    whole = a1 - a0 > 6.2; c = n if whole else n + 1
    line(k, [skin(y, a0 + (a1 - a0) * i / n, off) for i in range(c)], r, mat, seg, whole)


# ------------------------------------------------------------------ the fish
def scale_(k, y, a, L, W, mat, lift=.10):
    """One round scale: flush at the front, standing a little off at the back where the next row slips under."""
    th = .045; shape = [(0, -.50), (.45, -.52), (.78, -.40), (1.0, 0), (.78, .40), (.45, .52), (0, .50)]
    r = max(ring(min(y + L * .4, 3.7))[0], .35); j = k.rnd.uniform(-.012, .012); at = lambda u, v, o: skin(min(y + u * L, 3.78), a + v * W / r, .02 + lift * u + j + o)
    v = [at(u, w, 0) for u, w in shape] + [at(.5, 0, .025)] + [at(u, w, -th) for u, w in shape]
    n = len(shape); q = S.metres(mat); s = k.rnd.random(); row = (int(s * 8) + .5) / 8
    f = [(i, (i + 1) % n, n) for i in range(n)] + [((i + 1) % n, i, n + 1 + i, n + 1 + (i + 1) % n) for i in range(n)]
    p = shape + [(.5, 0)] + shape
    k.add(mat, v, f, [[(s + p[t][0] * L / q, (row + p[t][1] * .11 if mat == 'paint' else s * 3 + p[t][1] * W / q) + (t > n) * .01) for t in g] for g in f])


def body(k):
    r = k.rnd; full = [radians(d) for d in range(0, 361, 15)]
    # the hull below, clinker planks like a boat, and a dark core so nothing shines through between the scales
    sheet(k, 'dark', [-1.3, -.4, .7, 1.7, 2.6, 3.3, 3.8], full, -.06, .05)
    for i in range(5):
        for s in (-1, 1):
            a = [s * radians(d) for d in (107 + i * 15, 115 + i * 15, min(124 + i * 15, 179))]
            sheet(k, 'boards', [-1.25, -.6, .1, .8, 1.5, 2.2, 2.9, 3.5], a if s > 0 else a[::-1], .035 - i * .006, .05)
    # scales in rows from the gills to the tail, chipped teal, a copper one wherever the fish was mended
    y, row = -1.18, 0
    while y < 3.35:
        w = ring(y)[0]; W = .60 if y < 1.6 else .50; reach = radians(112); n = max(3, round(2 * reach * w / W * .98)) + (row % 2)
        if row % 2 != n % 2: n += 1
        for i in range(n):
            a = (i - (n - 1) / 2) * 2 * reach / n
            scale_(k, y, a, .80, 2 * reach / n * max(ring(min(y + .3, 3.7))[0], .35) * 1.10, 'softcopper' if r.random() < .13 else 'paint')
        y += .50 if y < 1.6 else .43; row += 1
    line(k, [skin(3.72, 2 * pi * i / 12, .03) for i in range(12)],   .075, 'brass', 6, True)
    k.lathe([(.32, 0), (.32, .05), (.0005, .09)], T(0, 3.70, 2.17, rx=-pi / 2), 'softcopper', 12, False)                             # closed at the end, the hinge sits on it
    # the head: copper plates, riveted along the seams, lined with boards
    ys = [-3.05, -2.75, -2.45, -2.0, -1.5, -1.05]
    for a0, a1 in ((-60, 60), (60, 180), (180, 300)): sheet(k, 'softcopper', ys, [radians(a0 + (a1 - a0) * i / 8) for i in range(9)], .06, .05)
    for a in (60, 180, 300): line(k, [skin(y, radians(a), .055) for y in ys], .040, 'softcopper', 5)
    rivets(k, [(skin(y, radians(a + d), .05), normal(y, radians(a + d))) for a in (60, 300) for d in (-5, 5) for y in (-2.6, -2.2, -1.8, -1.4)])
    around(k, -3.05, .125, 'brass', .02, n=30, seg=8)                                       # the lips
    rivets(k, [(skin(-2.82, radians(a), .06), normal(-2.82, radians(a))) for a in range(15, 360, 30) if abs(a - 180) > 50])
    # gill covers with three slits that glow, the fire is behind them
    around(k, -1.10, .085, 'brass', .07, radians(-128), radians(128), 22)
    for s in (-1, 1):
        for i in range(3):
            y = -1.86 + i * .24; a = [s * radians(d) for d in (84, 92, 100, 108, 116)]
            line(k, [skin(y + .05 * sin(j * pi / 4), t, .055) for j, t in enumerate(a)], .052, 'glow', 5); line(k, [skin(y - .085 + .05 * sin(j * pi / 4), t, .075) for j, t in enumerate(a)], .042, 'brass', 5)


def eye(k, s):
    """A round window with a pupil, brass rim and a teal lid: a little sleepy, never cross."""
    a = s * radians(56); y = -2.02; n = (normal(y, a) + Vector((s * .10, -.55, -.10))).normalized(); p = skin(y, a, .02)
    E = n.to_track_quat('Z', 'Y').to_matrix().to_4x4(); x = Vector((0, 0, 1)).cross(n).normalized(); up = n.cross(x)
    for i, c in enumerate((x, up, n)):
        for j in range(3): E[j][i] = c[j]
    E.translation = p
    k.lathe([(.50, -.30), (.52, .05), (.60, .07), (.60, .16), (.50, .22), (.43, .16)], E, 'brass', 18, False)
    k.lathe([(.46, .10), (.40, .22), (.24, .31), (.0005, .345)], E, 'glow', 16, False)
    q = E @ T(-s * .05, -.04, 0)
    k.lathe([(.235, .235), (.21, .335), (.11, .376), (.0005, .382)], q, 'dark', 14, False); k.lathe([(.068, .340), (.055, .388), (.0005, .396)], q @ T(-.080, .085, -.004), 'plaster', 7, False)
    dome = lambda d: next(z0 + (z1 - z0) * (d - d0) / (d1 - d0) for (d0, z0), (d1, z1) in (((0, .405), (.12, .398)), ((.12, .398), (.27, .368)), ((.27, .368), (.44, .275)), ((.44, .275), (.50, .13))) if d <= d1)
    L = E @ T(rz=-s * radians(9)); n0, m = 9, 5; v = []                                     # the lid: a cap cut off level, hanging a little to the outside
    for i in range(m):
        h = .15 + .325 * (i / (m - 1)) ** .8; w = (max(.4775 ** 2 - h * h, 0)) ** .5
        for j in range(n0): x_ = w * (2 * j / (n0 - 1) - 1); y_ = h - .05 * (1 - i / (m - 1)) * (1 - (2 * j / (n0 - 1) - 1) ** 2); v.append((x_, y_, dome(min(hypot(x_, y_), .499))))
    c = len(v); f = [(i * n0 + j, i * n0 + j + 1, i * n0 + n0 + j + 1, i * n0 + n0 + j) for i in range(m - 1) for j in range(n0 - 1)]; v += [(a_, b_, z - .045) for a_, b_, z in v]
    edge = list(range(n0)) + [i * n0 + n0 - 1 for i in range(1, m)] + [(m - 1) * n0 + j for j in range(n0 - 2, -1, -1)] + [i * n0 for i in range(m - 2, 0, -1)]
    f += [tuple(t + c for t in g[::-1]) for g in f] + [(b_, a_, a_ + c, b_ + c) for a_, b_ in zip(edge, edge[1:] + edge[:1])]
    k.add('paint', v, f, [[(v[t][0] * .5 + .4, .44 + v[t][1] * .12) for t in g] for g in f], L)
    rivets(k, [(E @ Vector((.55 * cos(i * pi / 4 + .2), .55 * sin(i * pi / 4 + .2), .200)), n) for i in range(8)], .036, 'softcopper')


def web(k, M, tips, foot, ribs='brass', mat='softcopper', th=.035):
    """A fin in the x/z plane of M: thin plates between ribs that fan out from the foot points; the edge is scooped between the ribs."""
    for (a, b), (p, q) in zip(zip(tips, tips[1:]), zip(foot, foot[1:])):
        a, b, p, q = (Vector((c[0], 0, c[1])) for c in (a, b, p, q)); m = (a + b) / 2 * .90 + (p + q) / 2 * .10
        k.prism([(t.x, t.z) for t in ((p, q, b, m, a) if (q - p).length > .02 else (p, b, m, a))], th, M @ T(0, -th / 2), mat)
    for (x, z), (u, w) in zip(tips, foot):
        d = Vector((x - u, 0, z - w)); e = Vector((u, 0, w)) + d * 1.03
        line(k, [M @ Vector((u, 0, w)), M @ (Vector((u, 0, w)) + d * .5), M @ e], .042, ribs, 5); rivets(k, [(M @ e, (M.to_3x3() @ d).normalized())], .036)


def fins(k):
    # the sail on the back follows the curve of the body
    M = T(0, 0, 0, rz=pi / 2); f = [(y, ring(y)[2] - .02) for y in (-.75, -.25, .25, .75, 1.25, 1.70)]
    web(k, M, [(y + .18 + .10 * i, z + h) for i, ((y, z), h) in enumerate(zip(f, (.50, .92, 1.02, .90, .66, .38)))], f)
    line(k, [(0, y, z + .05) for y, z in f], .065, 'brass', 6)
    # side fins, slowly flapping
    for s, n in ((-1, 'fin_a'), (1, 'fin_b')):
        p = skin(-.35, s * radians(98), .02); k.moving(n, p)
        F = T(*p, rz=0 if s > 0 else pi) @ T(ry=.30) @ T(rx=-.5 * s)
        web(k, F, [(.62, .42), (.95, .16), (1.0, -.18), (.74, -.46)], [(.06, .10), (.06, .04), (.06, -.04), (.06, -.10)])
        k.lathe([(.0005, -.17), (.12, -.13), (.15, 0), (.12, .13), (.0005, .17)], T(*p), 'brass', 9, False)
    # the tail on its hinge
    k.moving('tail', (0, 3.86, 2.17)); q = T(0, 0, 0, rz=pi / 2)
    k.cyl(.13, .78, T(0, 3.88, 1.78), 'brass', 10)
    for z in (1.86, 2.40): k.lathe([(.12, 0), (.17, .02), (.17, .09), (.12, .11)], T(0, 3.88, z), 'softcopper', 10, False)
    web(k, q, [(4.85, 3.72), (5.30, 3.30), (5.02, 2.72), (4.80, 2.17), (4.98, 1.62), (5.18, 1.12), (4.76, .80)], [(3.94, 2.42), (3.96, 2.36), (3.98, 2.26), (3.98, 2.17), (3.98, 2.08), (3.96, 1.98), (3.94, 1.92)])
    still(k)


def lure(k):
    """The fish's own lamp, on a spring rod, right over the way in."""
    p = skin(-1.75, 0, .02)
    k.lathe([(.24, -.06), (.24, .05), (.17, .10), (.10, .22), (.075, .24)], T(*p, rx=.10), 'brass', 12, False)
    c = [p + Vector((0, y, z)) for y, z in ((0, .10), (-.10, .55), (-.42, .96), (-.95, 1.20), (-1.55, 1.18), (-2.05, .92), (-2.26, .60))]
    line(k, c, .052, 'softcopper', 7)
    for i in range(5): k.lathe([(.055, -.022), (.088, 0), (.055, .022)], T(*(c[0] + (c[1] - c[0]) * (.30 + i * .15)), rx=.2), 'brass', 8, False)
    e = c[-1]; k.moving('swing', e); S.hang_lantern(k, T(*e, 0) @ S.Matrix.Scale(.92, 4)); still(k)
    k.hook('lamp', e + Vector((0, 0, -.46)))


# ------------------------------------------------------------------ in the mouth
def little_fish(k, M, L, mat='steel'):
    """A caught fish, nose along +x."""
    k.lathe([(.0005, 0), (L * .10, L * .08), (L * .15, L * .28), (L * .11, L * .55), (L * .035, L * .80)], M @ T(L * .5, 0, 0, ry=-pi / 2) @ S.Matrix.Diagonal((1, .55, 1, 1)), mat, 7, False)
    k.prism([(-L * .24, 0), (-L * .50, L * .16), (-L * .44, 0), (-L * .50, -L * .16)], L * .03, M @ T(0, -L * .015), mat)
    first = len(k.parts)
    for s in (-1, 1): k.lathe([(L * .025, 0), (.0005, L * .012)], M @ T(L * .38, s * L * .046, L * .03, rx=-s * pi / 2), 'dark', 5, False)
    afloat(k, first)


def rod(k, a, b, mat='boards'):
    """A fishing rod: cork grip, brass reel, thin tip."""
    a, b = Vector(a), Vector(b); d = b - a; M = d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); M.translation = a; L = d.length
    k.lathe([(.034, 0), (.034, L * .20), (.022, L * .22), (.012, L)], M, mat, 6)
    k.lathe([(.040, 0), (.040, L * .16)], M, 'clay', 6); k.lathe([(.060, -.03), (.060, .03)], M @ T(.075, 0, L * .22, rx=pi / 2), 'brass', 9)


def net(k, M, w, h, cord='rope', n=7, m=5):
    """A net hanging in swags, with cork floats along the top."""
    at = lambda i, j: M @ Vector(((i / n - .5) * w * (1 - .10 * j / m), -.02 - .05 * sin(i * 1.7 + j), -h * j / m - .16 * sin(pi * i / n)))
    for i in range(n + 1): line(k, [at(i, j) for j in range(m + 1)], WIRE, cord, 3)
    for j in range(m + 1): line(k, [at(i, j) for i in range(n + 1)], WIRE if j else .02, cord, 3)
    for i in range(1, n, 2): k.lathe([(.03, -.07), (.065, -.04), (.065, .04), (.03, .07)], M @ T((i / n - .5) * w, -.05, -.16 * sin(pi * i / n), ry=pi / 2), 'clay' if i % 4 == 1 else 'plaster', 7)


def tackle_room(k):
    """The mouth: a warm boarded room, rods to the left, the net to the right, today's catch in the middle."""
    y1 = -.62; f = DECK + .03
    for a0, a1 in ((-104, -52), (-52, 0), (0, 52), (52, 104)):                               # lining, dark at the edges by its own shade
        sheet(k, 'boards', [-3.05, -2.3, -1.5, y1], [radians(a0 + (a1 - a0) * i / 4) for i in range(5)], -.02, .06)
    for y in (-2.35, -1.45): line(k, [skin(y, radians(a), -.11) for a in range(-104, 105, 16)], .075, 'timber', 6)                     # ribs
    back = [skin(y1, radians(a), -.05) for a in range(-105, 106, 14)]
    k.prism([(back[-1].x, DECK - .05)] + [(p.x, p.z) for p in back[::-1]] + [(back[0].x, DECK - .05)], .06, T(0, y1), 'lit')
    for i in range(-1, 8):                                                                           # floor boards, front to back
        x = -1.47 + i * .49; e = -3.14 + .30 * (abs(x) / 1.6) ** 3; k.box((.47, y1 - e, .07), T(x, (y1 + e) / 2, f - .035), 'boards', .012)
    # a trophy on the back wall: the one that did not get away
    k.lathe([(.48, 0), (.48, .05), (.42, .08), (.0005, .08)], T(0, y1 - .01, 2.72, rx=pi / 2) @ T(0, 0, -.02) @ S.Matrix.Diagonal((1.25, .72, 1, 1)), 'timber', 16, False); little_fish(k, T(0, y1 - .14, 2.72), .92, 'gold')
    # shelf below: jars, a box of flies, a lamp
    k.box((2.3, .30, .07), T(0, y1 - .16, 2.05), 'boards', .015)
    for x in (-.85, .85): k.beam((x, y1 - .02, 1.78), (x, y1 - .26, 2.0), .07, .07, out=(1, 0, 0))
    for x, r, h, m in ((-.92, .085, .20, 'softcopper'), (-.70, .07, .15, 'brass'), (.95, .09, .17, 'paint')): k.lathe([(r, 0), (r, h), (r * .7, h + .02), (r * .8, h + .06), (.0005, h + .07)], T(x, y1 - .17, 2.085), m, 8)
    k.box((.40, .20, .13), T(.52, y1 - .17, 2.143), 'door', .015); k.box((.41, .21, .03), T(.52, y1 - .16, 2.24, rx=-.25), 'brass', .008)
    k.lathe([(.10, 0), (.11, .03), (.05, .05)], T(-.30, y1 - .17, 2.085), 'brass', 8, False); k.lathe([(.06, .045), (.085, .10), (.05, .22)], T(-.30, y1 - .17, 2.085), 'glow', 8); k.lathe([(.045, .21), (.07, .215), (.03, .27), (.0005, .28)], T(-.30, y1 - .17, 2.085), 'brass', 8, False)
    # rods in a rack on the left
    
    for z in (1.42, 2.45):
        k.box((.08, 1.35, .10), T(-1.432, -1.55, z), ch=.02)
        for y in (-2.0, -1.1): k.box((.60, .07, .07), T(-1.68, y, z), ch=.015)
    for i, m in enumerate(('boards', 'door', 'boards', 'paint')): rod(k, (-1.36, -2.02 + i * .33, f), (-1.40, -1.98 + i * .33, 3.0 + .10 * (i % 2)), m)
    # barrel with the catch, crate of fish on ice
    k.barrel(.98, -1.12, f, .34, .80)
    k.lathe([(.29, 0), (.0005, .01)], T(.98, -1.12, f + .73), 'dark', 10, False)
    for i, (t, m) in enumerate(((.2, 'steel'), (2.2, 'softcopper'), (4.2, 'steel'))): little_fish(k, T(.98 + .13 * cos(t), -1.12 + .13 * sin(t), f + .84, rz=t) @ T(ry=1.25), .62, m)
    c = T(-.38, -1.10, f - .032, rz=.10); k.plain((.90, .52, .20), c @ T(0, 0, .13), 'plaster')
    for z in (.09, .222):
        for s in (-1, 1): k.box((1.0, .04, .14), c @ T(0, s * .29, z), 'boards', .012); k.box((.04, .56, .14), c @ T(s * .48, 0, z), 'boards', .012)
    for i in range(4): little_fish(k, c @ T(-.30 + i * .20, .02 * (i % 2), .245, rz=pi / 2 + .25 * (i % 2)) @ T(rx=pi / 2 - .15), .50, 'steel' if i % 2 else 'softcopper')
    # the net over the right wall, a float and a pair of boots below
    k.cyl(.035, 1.55, T(1.44, -2.72, 2.80, rx=-pi / 2), 'timber', 7)
    for y in (-2.45, -1.40): k.box((.62, .06, .06), T(1.62, y, 2.83), ch=.012)
    net(k, T(1.43, -1.95, 2.79, rz=-pi / 2) @ T(rx=.05), 1.25, 1.30)
    for i, y in enumerate((-2.12, -1.88)):
        k.lathe([(.085, 0), (.085, .30), (.095, .34), (.075, .34)], T(1.30, y, f), 'door', 8); k.box((.24, .15, .11), T(1.23, y, f + .045), 'door', .03)
    k.lathe([(.0005, -.17), (.12, -.13), (.17, 0), (.12, .13), (.0005, .17)], T(-1.28, -2.52, f + .16), 'berry', 10, False); k.lathe([(.172, -.03), (.176, 0), (.172, .03)], T(-1.28, -2.52, f + .16), 'plaster', 10, False)
    k.hook('window', (0, -2.35, 2.2))


# ------------------------------------------------------------------ deck, bridge, posts
def span(y):
    """How far the deck reaches to the left and right at y."""
    x = []
    for (a, b), (c, d) in zip(OUT, OUT[1:] + OUT[:1]):
        if b != d and min(b, d) <= y <= max(b, d): x.append(a + (c - a) * (y - b) / (d - b))
    return min(x), max(x)


def post(k, x, y, top, foot=-1.6, w=.24, cap=True):
    """A pile: tarred foot, iron band above the water, a rounded head."""
    k.box((w, w, top - foot), T(x, y, (top + foot) / 2, rz=k.rnd.uniform(-.12, .12)), ch=.05)
    k.box((w + .035, w + .035, .10), T(x, y, .42), 'iron', .04)
    if cap: k.lathe([(w * .60, 0), (w * .60, .09), (w * .30, .18), (.0005, .20)], T(x, y, top - .06, rz=pi / 8), 'softcopper', 8, False)


def rope(k, a, b, sag=.16, r=.030):
    a, b = Vector(a), Vector(b); line(k, [a + (b - a) * t + Vector((0, 0, -4 * sag * t * (1 - t))) for t in (0, .2, .4, .6, .8, 1)], r, 'rope', 4)


def small_lantern(k, x, y, z, s, n):
    """On top of a post: the family of the street lights."""
    z -= .09
    k.box((.09, .09, .16), T(x, y, z + .06), 'iron', .015)
    S.hang_lantern(k, T(x, y, z + .865 * s + .10) @ S.Matrix.Scale(s, 4)); k.hook('bulb_' + n, (x, y, z + .10 + .36 * s))


def deck(k):
    n = 23; y0, y1 = OUT[0][1], OUT[4][1]; w = (y1 - y0) / n
    for i in range(n):                                                                            # planks across, cut where the fish sits
        y = y0 + w * (i + .5); a = max(span(y - w * .45)[0], span(y + w * .45)[0]); b = -a; j = k.rnd.uniform(-.05, .05)
        hole = max((abs(skin(t, radians(d)).x) for t in (y - w / 2, y + w / 2) for d in range(90, 160, 5) if abs(skin(t, radians(d)).z - DECK) < .30), default=0) if y > -2.9 else 0
        parts = [(a, -hole + .12), (hole - .12, b)] if hole > .35 else [(a, .55 + j), (.55 + j, b)] if i % 2 else [(a, -.55 + j), (-.55 + j, b)]
        for p, q in parts:
            p, q = p - (k.rnd.uniform(0, .05) if p < -2 else 0), q + (k.rnd.uniform(0, .05) if q > 2 else 0)
            k.box((q - p - .012, w - .022, .085), T((p + q) / 2, y, DECK - .0425 + k.rnd.uniform(-.006, .006)), 'boards', .016, .003)
    for s in (-1, 1):                                                                             # the two fishing spots
        x0, x1, a, b = SPOT; m = 4; w2 = (b - a) / m
        for i in range(m): k.box((x1 - x0 + .30, w2 - .022, .085), T(s * ((x0 + x1) / 2 - .14), a + w2 * (i + .5), DECK + .045), 'boards', .016, .003)
        k.box((.16, b - a + .06, .19), T(s * (x1 - .03), (a + b) / 2, DECK - .08), ch=.03)
        for y in (a + .14, b - .14): k.box((x1 - 3.2, .15, .17), T(s * (x1 + 3.2) / 2, y, DECK - .17), ch=.03)
    for x in (-3.55, -2.45, 2.45, 3.55): k.box((.17, 7.0 if abs(x) > 3 else 8.7, .20), T(x, -1.2, DECK - .19), ch=.03)      # bearers
    for y in (-5.45, -3.3, .5, 2.75):
        h = 2.85 if y < -5 or y > 2.6 else 4.02; k.box((2 * h, .19, .21), T(0, y, DECK - .385), ch=.03)
    for (a, b), (c, d) in zip(OUT, OUT[1:] + OUT[:1]):                                    # a rim board all round
        if (a, b) == OUT[0] or abs(a - c) < .01:
            for p, q in (((a, b), (-1.2, b)), ((1.2, b), (c, d))) if b == d else (((a, b), (c, d)),): k.beam((*p, DECK - .13), (*q, DECK - .13), .20, .08, out=(a + c, b + d, 0) if b != d else (0, -1, 0))
        else: k.beam((a, b, DECK - .13), (c, d, DECK - .13), .20, .08, out=(a + c, b + d, 0))


def rail(k):
    """Piles all round; most of them grow into the railing, with a rope from one to the next."""
    h = DECK + .82; P = {}
    for s in (-1, 1):
        for n, x, y, top in (('gate', 1.42, -5.82, DECK + 1.12), ('front', 2.88, -5.76, h), ('corner', 4.06, -4.62, h), ('side', 4.10, -2.55, h), ('mid', 4.10, .10, h), ('back', 4.08, 2.24, h), ('rear', 3.04, 3.28, h), ('last', 1.15, 3.30, h)):
            post(k, s * x, y, top, w=.26 if n == 'gate' else .21); P[n, s] = (s * x, y)
        for a, b in (('gate', 'front'), ('front', 'corner'), ('side', 'mid'), ('mid', 'back'), ('back', 'rear'), ('rear', 'last')):
            if s < 0 and a in ('mid',): continue                                                     # the paddle wheel works here
            for z, sag in ((h - .14, .14), (h - .48, .10)): rope(k, (*P[a, s], z), (*P[b, s], z), sag)
        small_lantern(k, *P['gate', s], DECK + 1.20, .62, 'ab'[s > 0])
        x1, a, b = SPOT[1], SPOT[2], SPOT[3]                                              # the corners of a fishing spot: one with a lantern
        post(k, s * (x1 - .10), a + .08, DECK + .95, w=.20); post(k, s * (x1 - .10), b - .08, DECK + .34, w=.20)
        small_lantern(k, s * (x1 - .10), a + .08, DECK + 1.03, .54, 'cd'[s > 0])
    for x in (-1.6, 1.6):
        for y in (-2.0, 1.0): post(k, x, y, DECK - .28, w=.26, cap=False)                      # under the belly
    for y in (-2.0, 1.0): k.box((3.7, .24, .26), T(0, y, .30 if y > 0 else .33), ch=.04)


def arch(y): t = (y - BRIDGE[1]) / (BRIDGE[2] - BRIDGE[1]); return DECK + BRIDGE[3] * sin(pi * t) ** 1.2 if 0 < t < 1 else DECK


def bridge(k):
    w, a, b, _ = BRIDGE; n = 27; d = (b - a) / n
    for i in range(n):
        y = a + d * (i + .5); t = (arch(y + d / 2) - arch(y - d / 2)) / d
        k.box((2 * w + .10 + k.rnd.uniform(-.08, .05), d - .03, .08), T(k.rnd.uniform(-.02, .02), y, arch(y) - .040, rx=t, rz=k.rnd.uniform(-.012, .012)), 'boards', .016, .004)
    ys = [a + (b - a) * i / 8 for i in range(9)]
    for s in (-1, 1):
        for p, q in zip(ys, ys[1:]): k.beam((s * .86, p - .02, arch(p) - .17), (s * .86, q + .02, arch(q) - .17), .15, .22, out=(0, 0, 1))
        P = [(s * (w + .05), y, arch(y) + .80) for y in (-8.1, -10.75, -13.4)]
        for x, y, z in P: post(k, x, y, z, w=.20)
        g = (s * 1.42, -5.82, DECK + .82); e = (s * 1.36, a - .10, DECK + .82)
        for z, sag in ((-.14, .16), (-.46, .12)):
            for p, q in zip([e] + P[::-1], P[::-1] + [g]): rope(k, Vector(p) + Vector((0, 0, z)), Vector(q) + Vector((0, 0, z)), sag)
    for y in (-8.1, -10.75, -13.4): k.box((2.75, .17, .19), T(0, y, arch(y) - .39), ch=.03)
    # the shore end: dressed stones, two steps of slabs, and the gate with the name
    for i in range(3): k.block((.90, .62, 1.05), T((i - 1) * .92, a - .16, DECK - .565))
    first = len(k.parts)
    for x, y in ((-.42, a - .98), (.40, a - 1.10), (-.10, a - 1.80)): k.box((.80, .62, .10), T(x, y, DECK - .015, rz=.25 * x), 'block', .04, .015)
    afloat(k, first)
    for s in (-1, 1):
        k.block((.52, .52, 1.10), T(s * 1.42, a - .10, DECK - .40)); k.box((.22, .22, 2.75), T(s * 1.42, a - .10, DECK + 1.42), ch=.045)
        k.lathe([(.14, 0), (.14, .04), (.07, .13), (.0005, .15)], T(s * 1.42, a - .10, DECK + 2.78, rz=pi / 8), 'softcopper', 8, False)
        k.beam((s * 1.40, a - .10, DECK + 1.98), (s * .96, a - .10, DECK + 2.42), .11, .11, out=(0, -1, 0))
    k.box((3.45, .19, .20), T(0, a - .10, DECK + 2.50), ch=.04)
    k.moving('board', (0, a - .10, DECK + 2.40))
    for s in (-1, 1): k.box((.03, .03, .26), T(s * .82, a - .10, DECK + 2.31), 'iron', .005)
    k.signboard(T(0, a - .15, DECK + 1.96), 2.30, .40, 0, 'fishsign', 1); still(k)
    for s, n in ((-1, 'e'), (1, 'f')):                                                         # a lamp on each side of the gate
        x = s * 1.42; line(k, [(x, a - .10, DECK + 2.15), (x + s * .30, a - .10, DECK + 2.22), (x + s * .42, a - .10, DECK + 2.10)], .030, 'iron', 5)
        S.hang_lantern(k, T(x + s * .42, a - .10, DECK + 2.12) @ S.Matrix.Scale(.60, 4)); k.hook('bulb_' + n, (x + s * .42, a - .10, DECK + 1.78))


# ------------------------------------------------------------------ the machine
def paddle(k):
    """Steam from the fish turns a paddle wheel beside the deck. It stirs the lake, and the fish come to see who is there."""
    x, y, z = -4.92, 1.15, DECK + .30; R = 1.42
    p = skin(1.35, radians(-80), 0)
    k.lathe([(.17, -.03), (.17, .04), (.10, .06)], T(*p, ry=-pi / 2), 'brass', 10)
    k.pipe([p, (-2.05, 1.35, p.z), (-2.05, 1.35, DECK + 1.62), (-3.55, 1.35, DECK + 1.62), (-3.55, 1.35, DECK + .72)], .075, 'softcopper', 8)
    k.block((.62, .86, .30), T(-3.55, 1.15, DECK + .14)); k.lathe([(.05, 0), (.24, .02), (.26, .06), (.26, .44), (.24, .48), (.05, .50)], T(-3.55, 1.35, DECK + .28), 'softcopper', 12, False)
    for h in (.12, .38): k.lathe([(.25, h - .03), (.285, h - .03), (.285, h + .03), (.25, h + .03)], T(-3.55, 1.35, DECK + .28), 'brass', 12, False)
    k.lathe([(.085, -.03), (.085, .03), (.07, .045), (.0005, .045)], T(-3.55, 1.08, DECK + .60, rx=pi / 2), 'brass', 10, False); k.lathe([(.062, .038), (.062, .052), (.0005, .053)], T(-3.55, 1.08, DECK + .60, rx=pi / 2), 'plaster', 10, False)
    k.box((.26, .30, .34), T(-3.98, y, z - .14), 'iron', .03); k.beam((-4.05, y, .72), (-5.42, y, .72), .20, .22, out=(0, 0, 1))
    post(k, -5.42, y, z + .18, w=.24)
    k.moving('paddle', (x, y, z)); k.cyl(.055, 1.66, T(-5.55, y, z, ry=pi / 2), 'steel', 8)
    for s in (-1, 1):
        c = T(x + s * .27, y, z)
        line(k, [c @ Vector((0, (R - .22) * cos(2 * pi * i / 16), (R - .22) * sin(2 * pi * i / 16))) for i in range(16)], .042, 'iron', 5, True)
        k.lathe([(.16, -.05), (.16, .05)], c @ T(ry=pi / 2), 'brass', 10)
        for i in range(4): k.box((.055, 2 * R - .40, .085), c @ T(rx=i * pi / 4), 'timber', .012)
    for i in range(8): k.box((.74, .045, .36), T(x, y, z) @ T(rx=i * pi / 4) @ T(0, 0, R - .17), 'paint' if i % 4 else 'boards', .014)
    still(k)
    # the chimney on the back: two copper elbows and a hat
    q = skin(1.05, radians(24), -.05)
    k.lathe([(.24, -.10), (.24, .05), (.15, .10)], T(*q, ry=.25), 'brass', 10); k.pipe([q, q + Vector((.06, .02, .62)), q + Vector((.34, .02, .92)), q + Vector((.34, .02, 1.42))], .115, 'softcopper', 9)
    k.lathe([(.11, 0), (.19, .14), (.19, .20), (.11, .20)], T(*(q + Vector((.34, .02, 1.40)))), 'iron', 10); k.hook('steam', q + Vector((.34, .02, 1.72)))


# ------------------------------------------------------------------ green things
def reeds(k, x, y, n=5, h=1.0):
    """Cattails standing in the water: thin blades and two brown heads."""
    k.tuft(x, y, -.06, h, n, 'grass'); r = k.rnd
    for i in range(2):
        a = r.uniform(0, 6); q = Vector((x + .13 * cos(a), y + .13 * sin(a), 0)); t = q + Vector((r.uniform(-.08, .08), r.uniform(-.08, .08), h * r.uniform(.95, 1.2)))
        bar(k, [q - Vector((0, 0, .2)), t], .012, 'sprout', 4); k.lathe([(.012, 0), (.040, .02), (.040, .20), (.012, .22), (.006, .30)], T(*(t - Vector((0, 0, .04)))), 'door', 6)


def afloat(k, first): k.grown = getattr(k, 'grown', set()) | set(range(first, len(k.parts)))      # lies on the water or on the shore: not hanging in the air


def pad(k, x, y, r, bloom=False):
    """A lily pad, floating still: uv.y = 0, so the wind leaves it alone."""
    first = len(k.parts)
    a0 = k.rnd.uniform(0, 6); z = .035 + k.rnd.uniform(0, .02); n = 9
    v = [Vector((x, y, z - .012))] + [Vector((x + r * cos(a0 + .22 + i * (2 * pi - .44) / n), y + r * sin(a0 + .22 + i * (2 * pi - .44) / n), z + .016)) for i in range(n + 1)]
    k.add('leaf' if k.rnd.random() < .6 else 'frond', v, [(0, i + 1, i + 2) for i in range(n)], [[(.5, 0)] * 3] * n)
    if bloom:
        for q, m, t in ((7, 1.0, .75), (5, .66, .35)):
            for i in range(q):
                c = 2 * pi * i / q + t; d = Vector((cos(c), sin(c), 0)); e = Vector((-d.y, d.x, 0)); o = Vector((x, y, z + .03)); L = .20 * m; up = Vector((0, 0, L * (1.4 - t)))
                k.add('petal', [o, o + d * L * .6 + e * L * .38 + up * .45, o + d * L * (.6 + t * .7) + up, o + d * L * .6 - e * L * .38 + up * .45], [(0, 1, 2, 3)], [[(.5, 0)] * 4])
        k.lathe([(.05, 0), (.04, .05), (.0005, .06)], T(x, y, z + .03), 'gold', 6, False)
    afloat(k, first)


def climb(k, pts, out, *a):
    """Ivy; its leaves hang on the stem, so only the stem is checked."""
    first = len(k.parts); k.ivy(pts, out, *a); k.grown = getattr(k, 'grown', set()) | {i for i in range(first, len(k.parts)) if k.parts[i][1] != 'timber'}


def green(k):
    for x, y, h in ((-3.55, -5.55, 1.0), (3.85, -5.20, .92), (-4.62, -2.10, .95), (4.55, -1.70, 1.02), (4.62, .85, .90), (3.75, 3.35, 1.05), (-2.35, 3.85, .95), (1.9, 3.80, .86), (-1.75, -8.0, .90), (1.70, -10.6, .98), (-1.72, -13.2, 1.0), (1.8, -13.7, .85)): reeds(k, x, y, 6, h)
    for x, y in ((-3.0, -4.6), (3.0, -4.9), (-2.7, -1.5), (2.9, -.6), (-2.8, 2.6), (2.6, 2.6), (.2, -5.2), (-.5, 3.0)): k.tuft(x, y, -.02, .62, 7, 'broad')          # in the shade below the deck
    for x, y, r, b in ((-3.0, -6.55, .40, 1), (-2.35, -6.95, .30, 0), (-3.75, -6.35, .28, 0), (3.3, -6.55, .36, 0), (2.62, -7.0, .42, 1), (5.15, -1.9, .40, 0), (5.72, -1.35, .32, 1), (5.05, -1.05, .28, 0), (4.95, 2.5, .42, 1), (4.35, 3.15, .30, 0),
                       (-3.3, 4.2, .38, 1), (-4.0, 3.75, .30, 0), (-2.1, -10.1, .36, 0), (-2.6, -9.4, .30, 1), (2.2, -12.2, .38, 1), (2.6, -11.5, .28, 0), (-2.0, -3.6, .34, 0), (1.9, -3.9, .38, 1), (.6, -4.5, .30, 0), (2.4, 1.3, .32, 0), (-2.3, .4, .34, 0)): pad(k, x, y, r, b)
    # ivy hangs from the rim of the deck down to the water, and one stem found its way up the fish
    for x, y, o, h in ((-2.2, -5.945, (0, -1, 0), .85), (2.35, -5.945, (0, -1, 0), .75), (-3.58, -5.27, (-1, -1, 0), .80), (4.23, -.75, (1, 0, 0), .88), (4.245, 1.35, (1, 0, 0), .70), (-4.245, -1.75, (-1, 0, 0), .85), (-4.245, -.65, (-1, 0, 0), .60), (3.69, 2.87, (1, 1, 0), .85), (-1.9, 3.445, (0, 1, 0), .80), (.9, 3.43, (0, 1, 0), .62)):
        q = Vector(o).normalized() * .03; climb(k, [(x, y, DECK + .02), Vector((x + .05, y, DECK - h * .5)) + q, Vector((x - .03, y, DECK - h)) + q], o, .07, .16, .20)
    climb(k, [skin(y, radians(a), .10) for y, a in ((2.55, 96), (2.2, 80), (1.75, 66), (1.55, 44), (1.15, 32))], normal(1.8, radians(66)), .10, .15, .14)
    # two flower tubs beside the mouth
    for s in (-1, 1):
        x, y = s * 2.42, -4.92; k.barrel(x, y, DECK, .27, .42); k.lathe([(.23, 0), (.0005, .02)], T(x, y, DECK + .38), 'soil', 9, False)
        k.tuft(x, y, DECK + .42, .36, 7, 'broad'); k.tuft(x + .06, y + .05, DECK + .42, .30, 5, 'grass')
        for i in range(3): k.flower(x + .14 * cos(i * 2.1 + s), y + .14 * sin(i * 2.1 + s), DECK + .40, .30 + .05 * i, .075)


def spots(k):
    """What belongs to a fishing spot: a stool, a bucket, the rod waiting in its holder (site/fishhut.js takes it away while someone fishes)."""
    for s, n in ((-1, 'rod_a'), (1, 'rod_b')):
        b = SPOT[3]; z = DECK + .078
        k.lathe([(.15, 0), (.19, .26), (.20, .28), (.18, .28)], T(s * 4.62, b - .22, z), 'softcopper', 10); k.lathe([(.175, 0), (.0005, .005)], T(s * 4.62, b - .22, z + .23), 'steel', 9, False)
        little_fish(k, T(s * 4.62, b - .22, z + .27) @ T(ry=1.2, rz=.6), .34, 'steel')
        k.lathe([(.055, 0), (.055, .26), (.07, .28)], T(s * (SPOT[1] - .16), SPOT[2] + .42, z), 'brass', 8)
        k.moving(n, (s * (SPOT[1] - .16), SPOT[2] + .42, z)); rod(k, (s * (SPOT[1] - .19), SPOT[2] + .42, z + .02), (s * (SPOT[1] + 1.15), SPOT[2] + .20, DECK + 2.15), 'door' if s > 0 else 'boards'); still(k)


def fishhut():
    k = Kit(613); k.light = True
    body(k); eye(k, -1); eye(k, 1); fins(k); lure(k); tackle_room(k)
    deck(k); rail(k); bridge(k); paddle(k); spots(k); green(k)
    k.hook('light', (0, -3.9, 2.9)); k.hook('serve', (0, -4.6, DECK)); k.hook('spot_a', (-4.80, -3.62, DECK)); k.hook('spot_b', (4.80, -3.62, DECK))
    return k


BUILD = {'fishhut': fishhut}
VIEWS = {'hero': (-28, 16, 21), 'front': (0, 9, 19), 'right': (58, 15, 21), 'back': (152, 20, 21), 'left': (-78, 15, 21), 'top': (-20, 55, 24), 'mouth': (-10, 6, 6.6), 'under': (38, 3, 10), 'wheel': (-70, 14, 9), 'bridge': (-24, 12, 14)}
LAMPS = {'fishhut': [((0, -3.9, 2.9), 26), ((0, -2.2, 2.9), 20)]}
AIM = {'mouth': (0, -2.8, 2.0), 'under': (0, -3, .9), 'wheel': (-4.6, 1.2, 1.5), 'bridge': (0, -12, 1.8)}


def lake():
    """Under the check renders the ground is the lake."""
    m = bpy.data.materials['ground'].node_tree.nodes['Principled BSDF']; m.inputs['Base Color'].default_value = (.045, .20, .21, 1); m.inputs['Roughness'].default_value = .18


def icons():
    """Pictures for the hut's list, like the ones of the robot store: the hut, and the three nets on their poles."""
    from PIL import Image
    bpy.ops.wm.read_factory_settings(use_empty=True); mats = S.materials('library')
    S.to_blender(fishhut(), 'fishhut', mats); views = [('fishhut', (0, -1.4, 2.0), -28, 12, 17)]
    small = [(-.42 + .28 * (i % 4) + .10 * (i // 4 % 2), .50 + .21 * (i // 4), 'steel' if i % 3 else 'softcopper', .42) for i in range(12)]
    for i, (name, cord, n, m, catch) in enumerate((('fishnet', 'rope', 7, 5, [(-.28, .92, 'softcopper', .80), (.26, .66, 'steel', .80)]), ('fishshoalnet', 'paint', 12, 9, small),
                                                   ('fishgoldnet', 'gold', 7, 5, [(-.22, .94, 'gold', .85), (.24, .64, 'softcopper', .95)]))):
        k = S.Kit(1)
        for x in (-.78, .78): k.box((.12, .12, 1.75), T(x, 0, .875), ch=.02)
        k.cyl(.04, 1.9, T(-.95, 0, 1.62, ry=pi / 2), 'timber', 7)
        net(k, T(0, -.06, 1.60), 1.40, 1.15, cord, n, m)
        for x, z, c, r in catch: little_fish(k, T(x, -.13, z, ry=.25 if x < 0 else -.2), r, c)
        S.to_blender(k, name, mats).location.x = 14 + 8 * i; views.append((name, (14 + 8 * i, 0, .95), -16, 8, 3.6))
    S.stage(False)
    for name, target, yaw, pitch, dist in views:
        S.shot('/tmp/icon.png', target, yaw, pitch, dist, (288, 288), 50)
        Image.open('/tmp/icon.png').convert('RGB').resize((144, 144), Image.LANCZOS).save(os.path.join(S.ROOT, 'site', 'assets', 'shops', name + '.webp'), quality=82, method=6)


if __name__ == '__main__' and '--icons' in sys.argv: icons()
elif __name__ == '__main__':
    stage = S.stage
    S.stage = lambda *a: (stage(*a), a[0] or lake())
    main(BUILD, 'fishhut', LAMPS, VIEWS, {'fishhut': (0, -1.2, 2.0), **AIM})
