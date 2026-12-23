"""The quarry, Mole & Mallet: a mechanical mole that digs its way out of the hill, built from the shops' kit (tools/shops.py).

The mole is the machine: its drill nose turns, its claws hold the timber frame of the tunnel under its chin. A wagon runs on rails out
of the tunnel, tips its rough rock onto the heap on the left and goes back in; the steam engine on the right hauls it on a rope.
On the heap three people can break stone, and the dressed blocks are stacked on the right (nodes stock_1 to stock_6, shown by how
much stone the village has). The joke: a mole needs no goggles, it can't see anyway.

Front is -y. The back sinks into the hill, so nobody sees it. What moves, the places to stand and what blocks: site/quarry.js, the same
metres (TRACK, HEAP, SPOTS).

Run: python3 tools/quarry.py [--macro --export] [--shots clay|paint] [--views hero,front] [--icons]     (same flags as tools/shops.py)
Name board: python3 tools/shop_signs.py --only quarrysign
"""
import os
import sys
from math import cos, pi, radians, sin

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shops as S
from farm import line
from fishhut import rivets
from homes import greens, still
from shops import Kit, T, Vector, boiler, bpy, main

GAUGE = .42                                                    # half the distance between the rails
TRACK = (2.4, -5.35)                                           # the rails: from inside the tunnel to the buffer
WAGON = -4.30                                                  # where the wagon stops to tip
HEAP = (-3.05, -4.30)                                          # middle of the heap of rough rock
RAIL = .17                                                     # top of the rails
HEAD = Vector((0, 1.55, 4.55))                                 # middle of the mole


def chunk(k, x, y, z, w, d, h, mat='cliff', rz=0.0, rough=.055, rx=0.0, M=None):
    """One rough block of rock, standing on z: a cube with knocked-off corners, no two alike. 48 triangles."""
    r = k.rnd; q = S.metres(mat); P, V, F, U = {}, [], [], []
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for c in (-1, 0, 1):
                n = abs(a) + abs(b) + abs(c)
                if not n: continue
                s = {1: 1.0, 2: .965, 3: .86}[n]; j = lambda t: r.uniform(-rough, rough) * t
                P[a, b, c] = len(V); V.append(Vector((a * w / 2 * s + j(w), b * d / 2 * s + j(d), h / 2 + c * h / 2 * s + j(h))))
    o = (r.random(), r.random())
    for ax in range(3):
        u, v = [i for i in range(3) if i != ax]
        for side in (-1, 1):
            for i in (-1, 0):
                for g in (-1, 0):
                    f = []
                    for di, dg in ((0, 0), (1, 0), (1, 1), (0, 1)):
                        t = [0, 0, 0]; t[ax], t[u], t[v] = side, i + di, g + dg; f.append(P[tuple(t)])
                    F.append(tuple(f)); U.append([(V[t][u] / q + o[0], V[t][v] / q + o[1]) for t in f])
    k.add(mat, V, F, U, (M or T()) @ T(x, y, z, rz=rz, rx=rx))


def ball(k, c, r, mat, squash=(1, 1, 1), n=14, rings=8, lo=0.0, hi=pi, M=None):
    """Part of a round body, spun round the y axis: lo = 0 is the front (-y)."""
    prof = [(max(.0005, sin(lo + (hi - lo) * i / rings)), -cos(lo + (hi - lo) * i / rings)) for i in range(rings + 1)]
    k.lathe([(a * r, b * r) for a, b in prof], (M or T()) @ T(*c) @ S.Matrix.Diagonal((*squash, 1)) @ T(rx=-pi / 2), mat, n, False)


# ------------------------------------------------------------------ the hill
front = lambda x: 1.35 - 3.0 * min(1, abs(x) / 8.4) ** 2.1     # how far the rock face comes out, a bowl around the yard


def rock(k):
    """Three ledges, cut in blocks as quarries are, each a step further back."""
    r = k.rnd
    for x0, x1, y0, z0, z1 in ((-9.0, -1.55, 2.5, -.4, 2.3), (1.55, 9.0, 2.5, -.4, 2.3), (-9.0, 9.0, 3.3, 2.2, 4.1), (-9.0, 9.0, 4.2, 4.0, 5.5), (-1.9, 1.9, 2.5, 2.85, 5.0)):            # the hill behind the blocks, so no gap shows through
        k.box((x1 - x0, 5.5 - y0, z1 - z0), T((x0 + x1) / 2, (y0 + 5.5) / 2, (z0 + z1) / 2), 'cliff', .2, .05)
    for s in (-1, 1): k.box((1.2, 4.6, 4.2), T(s * 8.55, 1.9, 1.7), 'cliff', .25, .06)
    for tier, (z, h, back, free) in enumerate(((-.25, 2.55, 0, 1.75), (2.25, 1.85, .85, 1.95), (4.0, 1.75, 1.85, 1.75))):
        for s in (-1, 1):
            x = free
            while x < 8.6 - tier * .5:
                w = r.uniform(1.15, 2.05); m = x + w / 2; f = front(m) + back; slope = (front(m + .3) - front(m - .3)) / .6
                hh = h * r.uniform(.86, 1.12) * (1 - .20 * tier * (m / 8.6)); d = 1.9; low = .55 if tier == 2 and m > 5 else 0        # the lower ledge drops at the ends: this one reaches down to it
                chunk(k, s * m, f + d / 2 + r.uniform(-.16, .16), z - low, w * 1.06, d, hh + low, rz=s * slope * .8 + r.uniform(-.05, .05))
                if r.random() < .42 and tier < 2: chunk(k, s * (m + r.uniform(-.3, .3)), f + .12, z + hh - .10 - .16 * (m > 6), w * .5, .62, r.uniform(.25, .5), rz=r.uniform(-.4, .4), rough=.09)
                x += w
    for x, w, z in ((-6.9, 2.6, 5.42), (-4.2, 3.3, 5.60), (-1.3, 3.0, 5.44), (1.6, 3.2, 5.58), (4.5, 3.2, 5.45), (7.0, 2.3, 5.52)):
        y = front(x) + 2.25; chunk(k, x, (y + 5.5) / 2, z, w, 5.5 - y, .46, 'turf', r.uniform(-.06, .06), .05)
    for x, w in ((-6.6, 1.5), (-4.0, 1.2), (4.3, 1.4), (7.0, 1.3)): chunk(k, x, front(x) + 1.28, 2.18, w, .8, .22, 'turf', 0, .07)                              # and on the ledges
    for x, y, w in ((-8.0, -2.6, .8), (-7.3, -3.2, .45), (8.1, -2.5, .9), (7.5, -3.1, .4), (-2.35, .25, .5), (2.3, .35, .55), (-5.2, -.95, .55), (3.6, -.1, .4)): chunk(k, x, y, -.12, w, w * .85, w * .8, rz=r.uniform(0, 3), rough=.09)


def yard(k):
    """The trodden floor of the quarry, with chips of stone in it."""
    r = k.rnd; n = 22; pts = []
    for i in range(n):
        a = 2 * pi * i / n; pts.append((7.6 * cos(a) * r.uniform(.96, 1.03), -3.0 + (5.3 if sin(a) > 0 else 4.1) * sin(a) * r.uniform(.95, 1.03)))            # at the back it runs in under the rock
    v = [Vector((x, y, -.10)) for x, y in pts] + [Vector((x * .985, y * .985, .030)) for x, y in pts]
    k.add('grit', v, [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], [[(p[0] / 1, p[1] / 1) for p in pts]] * 2 + [[(0, 0), (.3, 0), (.3, .1), (0, .1)]] * n)
    for i in range(20):
        a = r.uniform(0, 2 * pi); d = r.uniform(.55, 1.0); w = r.uniform(.10, .24); chunk(k, 7.2 * d * cos(a), -3.1 + 4.0 * d * sin(a), -.02, w, w * .8, w * .6, 'cliff', a, .1)


# ------------------------------------------------------------------ the tunnel, the rails and the wagon
def tunnel(k):
    k.plain((2.9, .10, 3.1), T(0, 2.05, 1.45), 'dark')                                                      # the dark: the wagon comes out of it
    for s in (-1, 1): k.box((.30, 1.5, 2.9), T(s * 1.62, 1.35, 1.35), 'cliff', .08, .03)
    for y in (.42, 1.45):
        for s in (-1, 1): k.box((.32, .32, 2.85), T(s * 1.30, y, 1.22, ry=-s * .035), ch=.05); k.block((.50, .50, .34), T(s * 1.36, y, .07))
        k.box((3.35, .34, .36), T(0, y - .01, 2.62), ch=.05)
    for i in range(6): k.box((.44, 1.55, .08), T(-1.15 + i * .46, .95, 2.83, ry=k.rnd.uniform(-.02, .02)), 'boards', .015)
    for s in (-1, 1): k.beam((s * 1.22, .40, 1.75), (s * .55, .40, 2.48), .17, .16, out=(0, -1, 0)); rivets(k, [(Vector((s * 1.33, .23, 2.62)), Vector((0, -1, 0))), (Vector((s * 1.50, .23, 2.56)), Vector((0, -1, 0)))], .045, 'iron')
    for s in (-1, 1): k.lamp(T(0, .27, 0), s * 1.30, 1.62)


def rails(k):
    a, b = TRACK; r = k.rnd; n = 13
    for i in range(n): k.box((1.36 + r.uniform(-.08, .08), .19, .11), T(r.uniform(-.03, .03), a - .25 + (b - a + .4) * i / (n - 1), .055, rz=r.uniform(-.05, .05)), 'timber', .025)
    for s in (-1, 1): k.box((.075, a - b, .085), T(s * GAUGE, (a + b) / 2, RAIL - .045), 'iron', .015); k.box((.15, a - b, .022), T(s * GAUGE, (a + b) / 2, .115), 'iron', 0)
    for s in (-1, 1): k.box((.22, .26, .95), T(s * .52, b - .22, .40), ch=.04); k.beam((s * .52, b - .95, .02), (s * .52, b - .30, .62), .15, .14, out=(1, 0, 0))
    k.box((1.55, .20, .24), T(0, b - .06, .62), ch=.04)
    for s in (-1, 1): k.lathe([(.11, 0), (.11, .06), (.05, .07), (.05, .14), (.12, .15), (.12, .19), (.0005, .20)], T(s * .40, b + .03, .62, rx=-pi / 2), 'iron', 9, False)


def wagon(k):
    y = WAGON
    k.moving('wagon', (0, y, 0))
    for s in (-1, 1): k.box((.13, 1.42, .15), T(s * .29, y, .47), ch=.03)
    for s in (-1, 1): k.box((.86, .13, .16), T(0, y + s * .66, .48), ch=.03); k.lathe([(.09, 0), (.09, .05), (.0005, .06)], T(0, y + s * .72, .48, rx=-s * pi / 2), 'iron', 8, False)
    for s in (-1, 1): k.box((.12, .10, .28), T(-.52, y + s * .44, .58), 'iron', .02); k.box((.10, .10, .17), T(.33, y + s * .44, .60), 'iron', .015)      # hinges on the left, rests on the right
    k.box((.62, .10, .08), T(-.24, y + .44, .50), 'iron', .015); k.box((.62, .10, .08), T(-.24, y - .44, .50), 'iron', .015)
    for n, o in (('axle_a', -.42), ('axle_b', .42)):
        k.moving(n, (0, y + o, RAIL + .21))
        k.cyl(.04, .98, T(-.49, y + o, RAIL + .21, ry=pi / 2), 'iron', 7)
        for s in (-1, 1):
            M = T(s * GAUGE, y + o, RAIL + .21, ry=s * pi / 2); k.lathe([(.05, -.05), (.25, -.045), (.25, -.015), (.205, -.01), (.205, .05), (.15, .055), (.14, .03), (.07, .03), (.06, .08), (.0005, .085)], M, 'iron', 14, False)
            for i in range(4): a = i * pi / 2; k.plain((.10, .045, .03), M @ T(cos(a) * .10, sin(a) * .10, .035, rz=a), 'brass')
    hinge = (-.52, y, .72); k.moving('bucket', hinge)
    # a tub of riveted plates, wider at the top
    low, top, Z0, Z1 = (.40, .52), (.66, .74), .66, 1.32
    ring = lambda w, d, z, e=0: [Vector((sx * (w - e), y + sy * (d - e), z)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    V = ring(*low, Z0) + ring(*top, Z1) + ring(*top, Z1, .05) + ring(*low, Z0 + .05, .05)
    F = [(3, 2, 1, 0)] + [(a + i, a + (i + 1) % 4, a + 4 + (i + 1) % 4, a + 4 + i) for a in (0, 4, 8) for i in range(4)] + [(12, 13, 14, 15)]
    k.add('softcopper', V, F, [[(V[t].x * .8 + V[t].z * .3 + .5, V[t].y * .8 + V[t].z * .6) for t in f] for f in F])
    R = ring(top[0] + .01, top[1] + .01, Z1)
    line(k, R, .040, 'brass', 6, True)
    for a in (-.34, .34):
        for s in (-1, 1): k.beam((s * (low[0] + .02), y + a, Z0 - .01), (s * (top[0] + .02), y + a, Z1 - .01), .09, .035, 'iron', .008, (s, 0, -.3))
        k.box((.86, .09, .04), T(0, y + a, Z0 - .015), 'iron', .008)
    for s in (-1, 1): rivets(k, [(Vector((x, y + s * (low[1] + (top[1] - low[1]) * .75 + .01), Z0 + (Z1 - Z0) * .75)), Vector((0, s, -.3)).normalized()) for x in (-.42, 0, .42)], .032)
    k.moving('load', hinge)
    for x, dy, z, w in ((-.26, -.32, 1.00, .56), (.28, -.22, .98, .60), (-.02, .32, 1.00, .66), (.34, .38, 1.02, .42), (-.36, .36, 1.05, .40), (.02, -.02, 1.24, .46)): chunk(k, x, y + dy, z, w, w * .9, w * .75, rz=x * 5, rough=.08)
    still(k)


def heap(k):
    """Rough rock from the wagon; the three big blocks on its edge are the ones people work on."""
    X, Y = HEAP; r = k.rnd
    for x, y, z, w, h in ((0, 0, -.1, 1.45, .85), (.75, .35, -.1, .95, .62), (.65, -.65, -.1, .90, .55), (-.55, .70, -.1, .80, .50), (-.5, -.6, -.1, .8, .5), (.12, .12, .62, .82, .50), (.70, -.10, .42, .6, .42), (-.2, -.5, .36, .55, .4)): chunk(k, X + x, Y + y, z, w, w * .9, h, rz=r.uniform(0, 3), rough=.075)
    for x, y in ((-1.42, .05), (-.35, -1.42), (-.28, 1.40)): chunk(k, X + x, Y + y, -.06, .78, .66, .60, rz=r.uniform(-.4, .4), rough=.05)


# ------------------------------------------------------------------ the mole
def mole(k):
    c = HEAD; k.plumb = None; r = 1.62; sq = (1.06, 1.0, .98)
    ball(k, c, r, 'mole', sq, 18, 9, radians(38), radians(150))
    ball(k, c, r * 1.012, 'softcopper', sq, 18, 3, radians(14), radians(41))                                 # the face, warm copper
    band = lambda a, w, mat: line(k, [Vector((c.x + r * 1.01 * sq[0] * sin(a) * cos(t), c.y - r * 1.01 * cos(a), c.z + r * 1.01 * sq[2] * sin(a) * sin(t))) for t in [2 * pi * i / 22 for i in range(22)]], w, mat, 6, True)
    band(radians(41), .060, 'brass'); band(radians(88), .055, 'brass')
    out = lambda a, t: Vector((sin(a) * cos(t), -cos(a), sin(a) * sin(t)))
    at = lambda a, t, o=1.0: Vector((c.x + r * o * sq[0] * sin(a) * cos(t), c.y - r * o * cos(a), c.z + r * o * sq[2] * sin(a) * sin(t)))
    rivets(k, [(at(radians(a), radians(t), .992), out(radians(a), radians(t))) for a in (49, 80) for t in range(-60, 250, 24) if not 25 < t < 155 or a == 80 and not 60 < t < 120], .042)
    # the muzzle, a cone of copper rings, and the drill that is its nose
    y = c.y - r * .90; z = c.z - .28
    k.lathe([(.96, -.12), (.90, .10), (.80, .30), (.62, .52), (.52, .58), (.0005, .58)], T(0, y, z, rx=pi / 2), 'softcopper', 16, False)
    for rr, o in ((.92, .10), (.665, .50)): k.lathe([(rr - .06, o - .05), (rr + .03, o - .05), (rr + .05, o), (rr + .02, o + .05), (rr - .06, o + .05)], T(0, y, z, rx=pi / 2), 'brass', 16, False)
    for s in (-1, 1): k.box((.21, .10, .34), T(s * .115, y - .34, z - .84, rx=-.12), 'plaster', .03, .004)          # two teeth
    for s in (-1, 1):
        for i, a in enumerate((.10, -.12, -.34)): k.beam((s * .70, y - .26, z - .06 - .12 * i), (s * 1.42, y - .46 + .04 * i, z + a), .026, .022, 'iron', 0)
    tip = y - .60; k.moving('drill', (0, tip, z)); D = T(0, tip, z, rx=pi / 2); L = 1.30
    k.lathe([(.50, -.02), (.50, .10), (.44, .16), (.0005, L)], D, 'steel', 14, False); k.lathe([(.44, -.03), (.555, -.02), (.555, .07), (.44, .09)], D, 'brass', 14, False)
    P = []
    for i in range(40): u = i / 39; a = u * 2 * pi * 3.2; rr = .46 * (1 - u) + .015; P.append(D @ Vector((rr * cos(a), rr * sin(a), .16 + (L - .20) * u)))
    line(k, P, .050, 'brass', 5)
    still(k)
    # goggles on a leather strap: two thick lenses, one tiny pupil in each
    for s in (-1, 1):
        a, t = radians(47), radians(90 - s * 34); p = at(a, t, .97); n = (out(a, t) + Vector((0, -.9, 0))).normalized(); M = n.to_track_quat('Z', 'Y').to_matrix().to_4x4(); M.translation = p
        k.lathe([(.36, -.18), (.46, -.02), (.46, .14), (.40, .21), (.33, .20), (.33, .10)], M, 'brass', 16, False)
        k.lathe([(.35, .10), (.30, .145), (.0005, .17)], M, 'lit', 14, False); k.lathe([(.13, .14), (.12, .19), (.0005, .20)], M @ T(-s * .07, -.06, 0), 'dark', 10, False)
        for i in range(6): b = i * pi / 3; k.lathe([(.032, 0), (.032, .02), (.0005, .035)], M @ T(.43 * cos(b), .43 * sin(b), .155), 'iron', 5, False)
    line(k, [at(radians(a), radians(90 - s * t), 1.02) for s, a, t in ((1, 60, 50), (1, 75, 62), (1, 95, 66), (1, 120, 60))], .06, 'leather', 5); line(k, [at(radians(a), radians(90 + t), 1.02) for a, t in ((60, 50), (75, 62), (95, 66), (120, 60))], .06, 'leather', 5)
    # a miner's helmet with a lamp
    H = T(c.x, c.y + .10, c.z + .92, rx=.10); k.lathe([(1.42, -.05), (1.46, 0), (1.40, .05), (1.20, .07), (1.17, .30), (1.02, .60), (.72, .84), (.36, .96), (.0005, .99)], H, 'gold', 20, False)
    k.lathe([(1.15, -.06), (1.42, -.05)], H, 'leather', 20, False)
    line(k, [H @ Vector((0, 1.21 * -cos(a), .04 + .99 * sin(a))) for a in [pi * i / 12 for i in range(7, 13)]], .060, 'brass', 6)
    M = H @ T(0, -.86, .74, rx=pi / 2 - .42) @ S.Matrix.Scale(.86, 4); k.lathe([(.20, -.10), (.22, .08), (.31, .18), (.31, .24), (.26, .24), (.24, .16)], M, 'brass', 14, False); k.lathe([(.285, .165), (.0005, .19)], M, 'glow', 14, False)
    k.hook('bulb_a', M @ Vector((0, 0, .30)))
    for s in (-1, 1): ball(k, (s * 1.60, c.y + .12, c.z + .52), .27, 'softcopper', (.45, .9, 1), 10, 6)                                                              # small round ears
    # arms, and claws over the frame of the tunnel
    for s in (-1, 1):
        A, B = Vector((s * 1.42, .95, 3.95)), Vector((s * 1.92, .42, 3.12)); q = (B - A).to_track_quat('Z', 'Y').to_matrix().to_4x4(); q.translation = A
        k.lathe([(.40, -.25), (.48, 0), (.46, (B - A).length * .6), (.40, (B - A).length + .05)], q, 'mole', 12); k.lathe([(.40, .72), (.50, .74), (.50, .86), (.40, .88)], q, 'brass', 12, False)
        ball(k, (s * 1.72, .20, 3.02), .62, 'softcopper', (1.02, .78, .50), 14, 8)
        for i in range(4):
            x = s * (1.26 + i * .31); y0 = -.16 + .05 * abs(i - 1.5)
            pts = [(x, y0 + .10, 3.06), (x - s * .02, y0 - .16, 3.00), (x - s * .03, y0 - .27, 2.80), (x - s * .03, y0 - .22, 2.56)]
            for (p0, r0), (p1, r1) in zip(zip(pts, (.115, .105, .075)), zip(pts[1:], (.105, .075, .012))):
                a, b = Vector(p0), Vector(p1); w = (b - a).to_track_quat('Z', 'Y').to_matrix().to_4x4(); w.translation = a; k.lathe([(r0, -.02), (r1, (b - a).length)], w, 'steel', 7)


# ------------------------------------------------------------------ the engine that hauls the wagon, tools, the stacked stone
def engine(k):
    x, y = 5.35, -1.95
    steam = boiler(k, x, y, .82, 1.55, .46, 'x')
    k.hook('steam', steam + Vector((-.45, 0, .42))); k.pipe([steam + Vector((-.45, 0, -.06)), steam + Vector((-.45, 0, .40))], .06, 'brass', 7)
    sx = x + .50; k.lathe([(.15, 1.12), (.15, 2.75), (.20, 2.80), (.24, 3.02), (.17, 3.02), (.15, 2.9)], T(sx, y, 0), 'iron', 10, False); k.lathe([(.20, 1.90), (.20, 1.98)], T(sx, y, 0), 'brass', 10); k.hook('smoke', (sx, y, 3.15))
    # the winch between engine and rails
    wx = 2.45
    for s in (-1, 1): k.box((.16, 1.0, .16), T(wx + s * .46, y, .08), ch=.03); k.beam((wx + s * .46, y - .42, .12), (wx + s * .46, y, .86), .13, .12, out=(1, 0, 0)); k.beam((wx + s * .46, y + .42, .12), (wx + s * .46, y, .86), .13, .12, out=(1, 0, 0))
    k.moving('drum', (wx, y, .80))
    k.cyl(.06, 1.36, T(wx - .60, y, .80, ry=pi / 2), 'iron', 8)
    k.cyl(.205, .72, T(wx - .36, y, .80, ry=pi / 2), 'boards', 10)
    for i in range(9): k.lathe([(.20, -.04), (.245, 0), (.20, .04)], T(wx - .30 + i * .075, y, .80, ry=pi / 2), 'rope', 10, False)
    for s in (-1, 1): k.lathe([(.05, -.03), (.36, -.03), (.36, .03), (.05, .03)], T(wx + s * .36, y, .80, ry=pi / 2), 'boards', 14, False); k.box((.03, .50, .07), T(wx + s * .395, y, .80), 'iron', .008)
    k.moving('flywheel', (3.62, y, .92)); k.wheel(.62, .12, T(3.56, y, .92, rz=-pi / 2)); still(k)
    k.cyl(.055, 1.55, T(3.02, y, .92, ry=pi / 2), 'iron', 8); k.box((.18, .30, .86), T(3.98, y, .43), 'block', .05, .012)
    # rope: over the pulley beside the frame, then into the dark
    k.box((.12, .12, .55), T(.98, .10, .25), ch=.02); k.lathe([(.07, -.05), (.17, -.045), (.13, 0), (.17, .045), (.07, .05)], T(.98, -.02, .46, rx=pi / 2), 'brass', 12, False)
    line(k, [(wx - .10, y + .14, 1.00), (1.12, -.02, .585)], .022, 'rope', 5); line(k, [(.98, -.02, .325), (.72, 1.1, .32), (.60, 2.1, .34)], .022, 'rope', 5)
    for i, (a, b, z) in enumerate(((6.75, -1.55, 0), (7.02, -1.98, 0), (6.82, -1.78, .26))): chunk(k, a, b, z - .04, .36, .32, .30, 'dark', i, .10)      # coal
    k.barrel(4.30, -.95, 0, .28, .66)


def tools(k):
    k.barrel(-5.55, -1.55, 0, .30, .70); r = k.rnd
    for dx, dy, a in ((-.10, .05, .22), (.12, -.04, -.18)): pick(k, T(-5.55 + dx, -1.55 + dy, .30, ry=a, rx=.10), 1.20)
    S.shovel(k, T(-6.55, -1.72, .02, rx=.22, rz=.2), 1.35)
    C = T(-6.72, -2.62, 0, rz=.3)                                                                          # a powder box nobody is allowed to touch
    for z in (.12, .33): k.box((.76, .52, .19), C @ T(0, 0, z), 'boards', .02)
    for a in (-1, 1): k.box((.07, .56, .46), C @ T(a * .26, 0, .22), 'iron', .01)
    x, y = -5.9, -6.62
    for s in (-1, 1): k.box((.15, .15, 1.80), T(x + s * 1.30, y + .10, .82), ch=.03); k.lathe([(.11, 0), (.11, .03), (.03, .10), (.0005, .105)], T(x + s * 1.30, y + .10, 1.705, rz=pi / 4), 'timber', 8)
    k.signboard(T(x, y, 1.20, rx=-.05), 2.76, .475, 0, 'quarrysign', 1)
    k.box((.13, .13, 2.5), T(3.05, -6.35, 1.15), ch=.03); k.lamp(T(3.05, -6.42, 0), 0, 2.02)


def pick(k, M, L=.95, mat='steel'):
    """A pickaxe standing on its handle."""
    k.box((.055, .045, L), M @ T(0, 0, L / 2), 'boards', .012)
    k.box((.13, .09, .13), M @ T(0, 0, L - .03), 'iron', .02)
    for s in (-1, 1):
        a, b, c = Vector((s * .05, 0, L - .02)), Vector((s * .24, 0, L - .035)), Vector((s * .42, 0, L - .13))
        k.beam(M @ a, M @ b, .085, .06, mat, .01, M.to_3x3() @ Vector((0, 1, 0))); q = (c - b).to_track_quat('Z', 'Y').to_matrix().to_4x4(); q.translation = b; k.lathe([(.048, -.03), (.010, (c - b).length)], M @ q, mat, 6)


STOCK = ((4.75, -5.15), (6.30, -4.75))                          # two pallets, three layers each


def stock(k):
    for n, (x, y) in enumerate(STOCK):
        M = T(x, y, 0, rz=.08 - .2 * n)
        for s in (-1, 0, 1): k.box((1.36, .15, .13), M @ T(0, s * .46, .065), ch=.02)
        for i in range(4): k.box((.27, 1.16, .05), M @ T(-.51 + i * .34, 0, .155), 'boards', .012)
        for layer in range(3):
            k.moving(f'stock_{layer * 2 + n + 1}', M @ Vector((0, 0, .18 + .36 * layer)))
            two = layer % 2
            for a in (-1, 1):
                for b in (-1, 1): k.block(((.62, .52, .375), (.56, .54, .375))[two], M @ T(a * (.315 - .02 * layer), b * (.27 - .01 * layer), .18 + .36 * layer + .175))
    still(k)


def quarry():
    k = Kit(808, lean=0, ground=0); k.light = True
    rock(k); yard(k); tunnel(k); rails(k); wagon(k); heap(k); mole(k); engine(k); tools(k); stock(k)
    k.hook('light', (0, -1.9, 2.5)); k.hook('serve', (-1.6, -7.0, 0)); k.hook('lamp', (1.30, -.06, 1.55)); k.hook('bulb_b', (-1.30, -.06, 1.55)); k.hook('bulb_c', (3.05, -6.75, 1.95))
    greens(k, ((-7.9, -4.2, .42, 1), (-7.2, -6.2, .36, 0), (-4.2, -7.0, .34, 0), (7.6, -3.6, .44, 1), (7.4, -5.9, .36, 0), (2.7, -6.6, .32, 0), (-8.3, -1.5, .40, 0), (8.5, -1.7, .4, 0)), ((-7.6, -4.6), (7.8, -4.1), (-7.4, -6.0), (3.3, -6.7)))
    for x, y, z, s, kind in ((-6.9, front(6.9) + .75, 2.36, .40, 'grass'), (-4.2, front(4.2) + 1.0, 2.36, .36, 'broad'), (4.6, front(4.6) + 1.0, 2.36, .38, 'grass'), (6.8, front(6.8) + 1.05, 2.36, .42, 'broad'), (-5.5, 3.6, 5.95, .5, 'grass'), (-2.9, 4.0, 5.95, .5, 'grass'), (3.4, 4.0, 5.93, .5, 'grass'), (6.3, 3.2, 5.93, .5, 'broad')): k.tuft(x, y, z, s, 7, kind)
    for x, z in ((-6.5, 5.6), (5.6, 5.6), (-3.1, 2.3)):
        y = front(x) + ((1.98 if x > 0 else 1.86) if z > 3 else .10); k.ivy([(x, y, z), (x + .15, y - .10, z - .6), (x - .05, y - .06, z - 1.25)], (0, -1, 0))
    return k


VIEWS = {'hero': (-24, 16, 23), 'front': (0, 9, 21), 'right': (42, 16, 23), 'left': (-62, 14, 22), 'top': (-12, 55, 24), 'game': (14, 28, 22), 'mole': (-22, 4, 9), 'wagon': (-38, 16, 8), 'engine': (30, 14, 9), 'heap': (-30, 26, 8)}
LAMPS = {'quarry': [((1.2, -.4, 1.5), 16), ((-1.2, -.4, 1.5), 16), ((3.05, -6.9, 1.9), 14)]}
AIM = {'quarry': (0, -1.8, 2.4), 'mole': (0, .2, 3.9), 'wagon': (-.3, -4.0, .9), 'engine': (4.6, -2.2, 1.1), 'heap': (-3.2, -4.3, .6)}


def icons():
    """Pictures for the lists: the quarry, one dressed stone, the pickaxe."""
    from PIL import Image
    bpy.ops.wm.read_factory_settings(use_empty=True); mats = S.materials('library')
    S.to_blender(quarry(), 'quarry', mats); views = [('quarry', (0, -1.0, 2.9), -20, 12, 21)]
    k = Kit(3); k.block((.62, .50, .36), T(-.10, 0, .18)); k.block((.56, .46, .34), T(.42, .42, .17, rz=.5)); k.block((.52, .44, .32), T(.06, .10, .52, rz=.35)); S.to_blender(k, 'stone', mats).location.x = 20; views.append(('stone', (20.1, .1, .33), -28, 24, 3.3))
    k = Kit(4); chunk(k, .15, 0, -.03, .8, .7, .55); pick(k, T(-.30, -.42, 0, ry=.42, rx=-.15), 1.05); S.to_blender(k, 'pickaxe', mats).location.x = 27; views.append(('pickaxe', (27.05, 0, .48), -14, 14, 3.7))
    S.stage(False)
    for name, target, yaw, pitch, dist in views:
        S.shot('/tmp/icon.png', target, yaw, pitch, dist, (288, 288), 50)
        Image.open('/tmp/icon.png').convert('RGB').resize((144, 144), Image.LANCZOS).save(os.path.join(S.ROOT, 'site', 'assets', 'shops', name + '.webp'), quality=82, method=6)


if __name__ == '__main__' and '--icons' in sys.argv: icons()
elif __name__ == '__main__':
    main({'quarry': quarry}, 'quarry', LAMPS, VIEWS, AIM)
