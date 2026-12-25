"""The castle, stage 1: the gate, Cog & Crown. Built from the shops' kit (tools/shops.py) by everyone on the island.

Nobody knows what it will be, or for whom (Tina, 2026-12-23): no name board and no crowns on the banners before the end.
A round tower with a tiled roof, a lower one with battlements, and the arch between them. The machine is the guard: a copper and
teal dragon on top of the gate, chin on the parapet, his tail round the right tower. In the end he wears a crown. His steam runs
through a pipe to the cog wheels on the left tower, and they lift the portcullis. The wall starts on both sides and stops in the
middle of a stone, because it is the next stage.

Front is -y. Nodes: dragon (breathes) and his head, gear and gear_b, portcullis, flag, stakes (stage 1). How they move, and how a stage grows: site/castle.js.
Five building stages (--stage 1 to 5): 1 foundations, 2 stone feet and arch, 3 scaffold and towers, 4 roof and banners, 5 he has
found his home. Two more files show him before that: --stage asleep, how he lies beside the building site in his nightcap, and
--stage flying (nodes wing_l and wing_r beat, legs drawn in, the middle of his body 3 m above the origin).
Run: python3 tools/castle.py [--stage 3] [--macro --export] [--shots clay|paint] [--views hero,front] [--icons]     (same flags as tools/shops.py)
Name board: python3 tools/shop_signs.py --only castlesign
"""
import os
import sys
from math import cos, pi, radians, sin

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shops as S
from farm import line, plate
from home_designs import along, bent, cogs, curve, hoop, studs
from homes import greens, still
from livestock import Hull, leaf, loft, patch, tube
from shops import Kit, T, Vector, bpy, main

STAGE = sys.argv.pop(sys.argv.index('--stage') + 1) if '--stage' in sys.argv else '5'             # how far the building is, 1 to 5, or the dragon alone: asleep, flying
HIM = STAGE if STAGE in ('asleep', 'flying') else ''; STAGE = 0 if HIM else int(STAGE)
if '--stage' in sys.argv: sys.argv.remove('--stage')
HALF, SPRING, RISE, Y0, Y1, DECK = 1.25, 1.80, 1.15, -1.35, 1.75, 4.15        # the arch: half width, where it starts to bend, how high; the gatehouse front to back; its roof
LEFT, RIGHT = (-2.95, .10, 1.62, 6.0), (2.85, .15, 1.42, 4.75)                # the towers: x, y, radius, height of the walls


def ring_frame(t, a, z=0.0, off=0.0):
    """A wall frame on the round tower t: -y looks outwards. a = 0 is the front, + turns to the right."""
    x, y, r, _ = t
    return T(x, y, z, rz=a) @ T(0, -r - off)


# ------------------------------------------------------------------ the arch
def arch(k):
    n = 12; X = [-1.75, -HALF] + [HALF * -cos(pi * i / n) for i in range(1, n)] + [HALF, 1.75]
    low = lambda x: SPRING + RISE * max(0, 1 - (x / HALF) ** 2) ** .5 if abs(x) < HALF else SPRING
    v = [(x, y, z) for y in (Y0, Y1) for x in X for z in (low(x), DECK)]; m = len(X); f, u = [], []
    for i in range(m - 1):
        a, b, c = 2 * i, 2 * i + 2, 2 * m
        for g in ((a, b, b + 1, a + 1), (a + c + 1, b + c + 1, b + c, a + c), (a, a + c, b + c, b), (a + 1, b + 1, b + c + 1, a + c + 1)):
            f.append(g); flat = abs(v[g[0]][1] - v[g[2]][1]) < .01
            u.append([(v[t][0] / 2, v[t][2] / 2) if flat else (v[t][1] / 2, i * .13 + (.0 if t in g[:2] else .12)) for t in g])
    for a in (0, 2 * m - 2): f.append((a, a + 1, a + 2 * m + 1, a + 2 * m)); u.append([(.1, .1), (.1, .9), (.9, .9), (.9, .1)])
    k.add('stone', v, f, u)
    for y, s in ((Y0, -1), (Y1, 1)):                                    # dressed stones round the opening
        c = 9
        for i in range(c):
            a = pi * (i + .5) / c; big = i == c // 2
            k.block((.42 if not big else .56, .40 if not big else .50, .43 if not big else .46), T((HALF + .13) * cos(a), y + s * .0, SPRING + (RISE + .13) * sin(a), ry=pi / 2 - a))
        for sx in (-1, 1):
            for i in range(4): k.block((.52 if i % 2 else .40, .44, .435), T(sx * (HALF + (.20 if i % 2 else .14)), y, .22 + i * .45))
    for sx in (-1, 1): k.box((.55, Y1 - Y0 - .1, SPRING + .1), T(sx * (HALF + .30), (Y0 + Y1) / 2, SPRING / 2), 'stone', .03)
    for i in range(4):                                                  # worn slabs through the gate
        for j in range(3): k.box((.80 + .06 * (i % 2), .86, .16), T(-.84 + j * .84 + .04 * (i % 2), -1.75 + i * .92, -.005, rz=.03 * sin(i * 5 + j * 3)), 'block', .04, .012)
    # a cornice on corbels carries the terrace
    for y, s in ((Y0, -1), (Y1, 1)):
        k.box((3.0, .52, .24), T(0, y + s * .06, DECK + .06), 'block', .05, .01)
        for x in (-1.12, 1.12): k.box((.26, .34, .28), T(x, y + s * .10, DECK - .16), 'block', .06)


def doors(k):
    for s in (-1, 1):
        M = T(s * (HALF - .06), .30, 0, rz=s * -.10)
        for i in range(3): k.box((.10, .36, 2.05 + .10 * i), M @ T(0, .22 + i * .37, 1.10 + .05 * i), 'door', .02)
        for z in (.50, 1.65): k.box((.03, 1.10, .11), M @ T(-s * .062, .58, z), 'iron', .008)
    # the portcullis hangs in its slot, half up
    k.moving('portcullis', (0, -.62, 2.2)); z0 = 2.02
    for i in range(5):
        x = -.96 + i * .48; k.box((.13, .11, 2.0), T(x, -.62, z0 + 1.0), 'timber', .02)
        k.lathe([(.082, 0), (.075, .08), (.0005, .30)], T(x, -.62, z0 + .04, rx=pi), 'iron', 6)
    for i in range(3): k.box((2.24, .09, .12), T(0, -.69, z0 + .22 + i * .50), 'timber', .02)
    studs(k, [(Vector((-.96 + i * .48, -.735, z0 + .22 + j * .5)), Vector((0, -1, 0))) for i in range(5) for j in range(2)], .035, 'iron')
    still(k)


# ------------------------------------------------------------------ the towers
def shaft(k, t, foot):
    """Field stone at the foot, plaster above, single stones showing through it."""
    x, y, r, h = t; M = T(x, y); n = 20
    if STAGE == 1:                                                       # the first course, with a hollow middle
        k.lathe([(r - .35, .1), (r - .35, -.35), (r + .26, -.35), (r + .22, .36), (r + .14, .42), (r - .35, .42), (r - .35, .1)], M, 'stone', n, False); k.lathe([(r - .3, .06), (.0005, .07)], M, 'soil', n, False); return
    k.lathe([(r + .26, -.35), (r + .20, .5), (r + .12, foot - .12), (r + .05, foot), (r - .05, foot + .02)] + ([(.0005, foot + .03)] if STAGE < 3 else []), M, 'stone', n, False)
    if STAGE < 3: return
    k.lathe([(r, foot - .2), (r - .03, (foot + h) / 2), (r, h)], M, 'plaster', n, False)
    rnd = k.rnd
    for i in range(9):
        a = -2.7 + i * .68 + rnd.uniform(-.15, .15); z = rnd.uniform(foot + .45, h - .5)
        if abs(a) < .62 or (a > .4 and a < 2.4 and t is LEFT) or (a < -.4 and a > -2.4 and t is RIGHT): continue
        for j in range(rnd.choice((1, 2))): k.block((.46 - .10 * j, .16, .24), ring_frame(t, a + .13 * j, z + .26 * j, -.04))


def merlons(k, t, z, r, n, skip=()):
    for i in range(n):
        if i in skip: continue
        a = 2 * pi * (i + .5) / n; k.block((2 * pi * r / n * .62, .34, .56), T(t[0], t[1], 0, rz=a) @ T(0, -r, z + .27))


def left_tower(k):
    t = LEFT; x, y, r, h = t; M = T(x, y); shaft(k, t, 1.75)
    if STAGE < 3: return
    k.window(ring_frame(t, -.42), 0, 4.55, .46, .86, 1, 2); k.window(ring_frame(t, -1.75, 0, -.05), 0, 3.2, .50, .90, 1, 2); k.window(ring_frame(t, 2.75), 0, 3.6, .50, .90, 1, 2)
    if STAGE < 4: k.lathe([(r + .02, h - .03), (.0005, h - .02)], M, 'boards', 20, False); return
    # a jettied room of timber on brackets
    n = 10; R = r + .34; top = h + 1.55
    for i in range(n):
        a = 2 * pi * (i + .5) / n; o = Vector((sin(a), -cos(a), 0)); c = Vector((x, y, 0))
        k.beam(c + o * (r - .06) + Vector((0, 0, h - .62)), c + o * (R - .02) + Vector((0, 0, h - .04)), .17, .16, out=(o.x, o.y, 1))
    k.lathe([(r - .2, h - .06), (R + .10, h - .04), (R + .10, h + .17), (r - .2, h + .18)], M, 'timber', n * 2, False)
    k.lathe([(R - .04, h + .1), (R - .04, top)], M, 'plaster', n * 2, False)
    k.lathe([(R - .15, top - .14), (R + .07, top - .12), (R + .07, top + .06), (R - .15, top + .08)], M, 'timber', n * 2, False)
    for i in range(n): k.box((.17, .15, top - h - .2), T(x, y, 0, rz=2 * pi * (i + .5) / n) @ T(0, -R + .01, (top + h) / 2), ch=.025)
    f = (x, y, R - .04, 0)
    for i in (0, 2, 4, 6, 8): k.window(ring_frame(f, 2 * pi * i / n), 0, h + .48, .52, .72, 1, 2)
    # the roof: a steep cone that swoops out over the eave
    E = R + .42; H = 3.0; z0 = top - .16; P = []
    for i in range(9): s = 1 - i / 8; P.append((max(.05, E * s ** 1.0 * (1 - .22 * sin(pi * s))), z0 + H * (1 - s) ** .92))
    k.lathe([(R - .2, z0 + .10), (E - .02, z0 - .07)] + P, M, 'roof', 20, False)
    for z, q in ((z0 + H - .16, .15),): k.lathe([(q, z), (q * .9, z + .16), (.06, z + .26), (.05, z + .5), (.13, z + .60), (.13, z + .68), (.0005, z + .86)], M, 'gold', 10)


def right_tower(k):
    t = RIGHT; x, y, r, h = t; M = T(x, y); shaft(k, t, 1.45)
    if STAGE < 3: return
    k.window(ring_frame(t, .55), 0, 2.45, .48, .86, 1, 2); k.window(ring_frame(t, 2.6), 0, 1.72, .50, .80, 1, 2)
    n = 12
    for i in range(n):
        a = 2 * pi * i / n; k.box((.22, .40, .34), T(x, y, 0, rz=a) @ T(0, -r - .06, h - .16), 'block', .06)
    k.lathe([(r - .3, h - .04), (r + .28, h - .02), (r + .30, h + .20), (r + .24, h + .26), (r - .3, h + .26)], M, 'block', 20, False)
    k.lathe([(r - .02, h + .272), (.0005, h + .276)], M, 'boards', 20, False)
    merlons(k, t, h + .22, r + .08, 9)
    if STAGE < 4: return
    # the flag, woven from the goats' wool
    px, py = x + .25, y + .3; k.lathe([(.10, h + .15), (.075, h + .3), (.05, h + 3.2)], T(px, py), 'timber', 8); k.lathe([(.05, 0), (.12, .08), (.12, .14), (.0005, .24)], T(px, py, h + 3.16), 'gold', 9)
    k.moving('flag', (px, py, h + 2.6)); rows = []
    for i in range(9):
        s = i / 8; w = .56 * (1 - s * .35); X = px + .05 + 1.55 * s; Y = py + .13 * sin(s * 7) * s
        rows.append([Vector((X, Y, h + 2.55 + w * q - .12 * s * s)) for q in (-1, -.33, .33, 1)])
    plate(k, 'tape', rows, .035, (px, py + 9, h + 2)); still(k)


def banner(k, t, a, z, L, mat):
    """A long banner on a brass rod, a cog with a crown on it."""
    W = ring_frame(t, a, 0, .14); w = .40
    k.lathe([(.035, -.58), (.035, .58)], W @ T(0, 0, z, ry=pi / 2), 'brass', 7)
    for s in (-1, 1): k.lathe([(.07, 0), (.07, .06), (.0005, .11)], W @ T(s * .56, 0, z, ry=s * pi / 2), 'brass', 7); k.box((.05, .30, .05), W @ T(s * .30, .13, z), 'iron', .01)
    rows = [[W @ Vector((w * q, -.045 - .035 * sin(i * 1.1), z + .03 - L * i / 6 - (.26 * (1 - abs(q)) if i == 6 else 0))) for q in (-1, -.5, 0, .5, 1)] for i in range(7)]
    plate(k, mat, rows, .03, W @ Vector((0, 9, z)))
    if STAGE < 5: return                                                 # whose banner? Nobody knows yet
    k.gear(.20, 9, .06, W @ T(0, -.105, z - L * .52), 'gold', .52)
    k.prism([(-.17, 0), (.17, 0), (.21, .20), (.09, .10), (0, .24), (-.09, .10), (-.21, .20)], .06, W @ T(0, -.105, z - L * .52 + .225), 'gold')


# ------------------------------------------------------------------ the dragon
HEAD = T(0, -.72, DECK + .86, rz=-pi / 2)                               # local x looks to the front
SKULL = [(-.86, .22, -.02, .42), (-.62, .60, -.34, .74), (-.18, .76, -.42, .90), (.22, .70, -.42, .74), (.56, .50, -.40, .40), (.95, .40, -.38, .27), (1.35, .38, -.36, .26), (1.66, .36, -.33, .27), (1.88, .25, -.26, .16), (1.96, .08, -.12, .02)]
JAW = [(-.42, .30, -.58, -.30), (0, .60, -.66, -.30), (.6, .46, -.64, -.32), (1.2, .36, -.60, -.30), (1.62, .28, -.54, -.32), (1.76, .10, -.46, -.36)]


AWAKE = STAGE == 5 or HIM == 'flying'


def steps(rings, n): a, b = rings[0][0], rings[-1][0]; return [a + (b - a) * i / n for i in range(n + 1)]


def scales(k, P, R, up, mat='softcopper', size=.34):
    """A crest: one blade after the other along the back, big ones in the middle."""
    n = len(P)
    for i in range(1, n - 1):
        d = (P[i + 1] - P[i - 1]).normalized(); u = up(i); u = (u - d * u.dot(d)).normalized(); s = size * (.55 + .45 * sin(pi * i / (n - 1))); c = P[i] + u * R[i] * .82; w = d.cross(u)
        v = [c - d * s * .5 - w * .05, c - d * s * .5 + w * .05, c + d * s * .5 + w * .05, c + d * s * .5 - w * .05, c - d * s * .55 + u * s]
        k.add(mat, v, [(3, 2, 1, 0), (0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], [[(.2 + .1 * j, .3 + .2 * (j % 2)) for j in range(len(f))] for f in ((0,) * 4, *((0,) * 3,) * 4)])


def body(k):
    # he lies curled on the terrace: chest to the front, haunches behind
    h = Hull([(-1.45, .30, .20, .95), (-1.15, .86, .02, 1.35), (-.5, 1.12, 0, 1.62), (.2, 1.05, 0, 1.50), (.8, .80, .02, 1.22), (1.15, .40, .10, .85)], T(0, .55, DECK + .10, rz=-pi / 2))
    loft(k, 'enamel', h, steps(h.rings, 12), 18)
    for x in (-.75, .05): line(k, [h.at(x, a, .02) for a in [2 * pi * i / 22 for i in range(22)]], .045, 'brass', 6, True)
    for s in (-1, 1): patch(k, 'softcopper', h, -.35, s * 1.0, .44, .46, .035, 12, .06, 6)
    # neck: up from the shoulders and down to the head
    P = curve([(0, .55, DECK + 1.15), (.10, .10, DECK + 1.72), (.06, -.18, DECK + 1.45), (0, -.42, DECK + 1.05)], 4); R = [.58 - .012 * i for i in range(len(P))]
    bent(k, P, R, 'enamel', 14)
    ridge = [h.at(-1.2 + i * .24, 0) for i in range(8)]; scales(k, ridge, [0] * 8, lambda i: Vector((0, .25, 1)), size=.46)


def tail(k):
    x, y, r, H = RIGHT; q = [(.0, 1.55, DECK + .60), (.45, 2.00, DECK + .42)]; n = 13
    for i in range(n):
        a = radians(118 - i * 17.5); rr = r + .26 - .06 * i / n + (.12 if i > n - 3 else 0); q.append((x + rr * cos(a), y + rr * sin(a), DECK - .15 - i * .205))
    P = curve(q, 3); m = len(P); R = [.42 * (1 - i / m) ** .75 + .07 for i in range(m)]
    bent(k, P, R, 'enamel', 10)
    c = Vector((x, y, 0)); out = lambda i: (Vector((P[i].x, P[i].y, 0)) - c).normalized() + Vector((0, 0, .55))
    idx = list(range(4, m - 2, 2)); scales(k, [P[i] for i in idx], [R[i] for i in idx], lambda j: out(idx[j]), size=.34)
    for i in range(6, m - 4, 6): M = along(P[i], P[i + 1] - P[i - 1]); k.lathe([(R[i] * .9, -.05), (R[i] + .035, -.05), (R[i] + .035, .05), (R[i] * .9, .05)], M, 'brass', 12, False)
    d = (P[-1] - P[-3]).normalized(); o = (Vector((P[-1].x, P[-1].y, 0)) - c).normalized(); w = d.cross(o).normalized()            # a spade at the end
    M = S.Matrix((w, -o, d)).transposed().to_4x4(); M.translation = P[-1] - d * .24
    k.prism([(-.06, 0), (.06, 0), (.16, .10), (.34, .06), (.20, .40), (0, .72), (-.20, .40), (-.34, .06), (-.16, .10)], .09, M @ T(0, -.045), 'softcopper')


def wings(k):
    """Folded, standing up behind him: brass bones, copper skin."""
    for s in (-1, 1):
        root = Vector((s * .62, 1.05, DECK + 1.30)); knee = Vector((s * 1.12, 1.95, DECK + 3.35 + .15 * s)); tips = [Vector((s * a, b, DECK + c)) for a, b, c in ((3.0, 2.35, 3.30), (2.55, 2.35, 2.05), (1.6, 2.20, 1.25))]
        tube(k, curve([root, root.lerp(knee, .5) + Vector((s * .10, .05, 0)), knee], 4), [.16 - .008 * i for i in range(9)], 'brass', 8)
        k.lathe([(.0005, -.14), (.13, -.06), (.13, .06), (.0005, .14)], T(*knee), 'brass', 8, False); tube(k, [knee, knee + Vector((-s * .04, -.10, .22)), knee + Vector((-s * .14, -.22, .36))], [.09, .06, .008], 'horn', 7)
        for t in tips: tube(k, curve([knee, knee.lerp(t, .5) + Vector((s * .10, .06, .14)), t], 3), [.075, .068, .06, .05, .042, .034, .02], 'brass', 6)
        ends = tips + [root + Vector((s * .25, .45, -.05))]; prev = None
        for a, b in zip(ends, ends[1:]):
            rows = []
            for i in range(5):
                f = i / 4; A, B = knee.lerp(a, f), knee.lerp(b, f); up = Vector((s * .10, .06, .14)) * 4 * f * (1 - f)
                rows.append([A.lerp(B, g) + up * (1 if a is not ends[-1] else .5) + (knee - A.lerp(B, .5)) * .16 * f * f * 4 * g * (1 - g) + Vector((0, .05, 0)) for g in (0, .25, .5, .75, 1)])
            plate(k, 'softcopper', rows, .035, (0, 9, DECK))


def paws(k):
    for s in (-1, 1):
        x = s * 1.02; k.lathe([(.0005, -.30), (.20, -.22), (.27, 0), (.24, .3), (.18, .55)], along((x, Y0 - .02, DECK + .38), (0, 1, .25)), 'enamel', 10, False)
        for i in range(3):
            X = x + (i - 1) * .18; a = Vector((X, Y0 - .20, DECK + .36)); b = Vector((X, Y0 - .44, DECK + .22)); c = Vector((X, Y0 - .43, DECK - .04))
            tube(k, [a, b, b + Vector((0, 0, -.06))], [.115, .105, .07], 'enamel', 7); tube(k, [b + Vector((0, -.02, .0)), b.lerp(c, .5) + Vector((0, -.05, 0)), c], [.075, .055, .006], 'horn', 6)


def head(k):
    k.moving('head', (0, -.35, DECK + .9))
    h = Hull(SKULL, HEAD); loft(k, 'enamel', h, steps(SKULL, 13), 18)
    j = Hull(JAW, HEAD); loft(k, 'softcopper', j, steps(JAW, 9), 14)
    patch(k, 'softcopper', h, .82, 0, .62, .34, .03, 14, .05, 8)                                     # a plate down his nose
    for s in (-1, 1):
        E = h.frame(1.70, s * .55, -.02); k.lathe([(.10, -.03), (.155, .02), (.15, .09), (.095, .09), (.085, .02)], E, 'brass', 12, False); k.lathe([(.10, .045), (.0005, .046)], E, 'dark', 10, False)
        k.hook('steam' if s > 0 else 'steam_b', E @ Vector((0, 0, .25)))
        # eyes: a brass ring, warm glass, the lid nearly down
        E = h.frame(.20, s * .93, -.05, .55); r = .27
        k.lathe([(r, -.12), (r * 1.26, -.10), (r * 1.26, .06), (r * 1.08, .12), (r * .98, .06)], E, 'brass', 16, False)
        ball = [(r * cos(a), .02 + r * .62 * sin(a)) for a in [pi / 2 * i / 5 for i in range(5)]] + [(.0005, .02 + r * .62)]
        k.lathe(ball, E, 'lit', 16, False)
        k.lathe([(.105, .115), (.09, .19), (.0005, .205)], E @ T(0, -.09, 0), 'dark', 10, False)
        rows = []
        for a in range(6):                                                  # the lid: the upper part of a slightly bigger ball
            y0 = .15 if AWAKE else -.13; y = y0 + (r + .035 - y0) * (a / 5) ** .85; w = max((r + .035) ** 2 - y * y, .0004) ** .5
            rows.append([E @ Vector((w * q, y, .02 + (r + .035) * .70 * max(0, 1 - ((w * q) ** 2 + y * y) / (r + .035) ** 2) ** .5 + .02)) for q in (-1, -.75, -.4, 0, .4, .75, 1)])
        plate(k, 'softcopper', rows, .03, E @ Vector((0, 0, -1)))
        # brow, horn, ear, tooth, whiskers
        p = h.at(-.50, s * -.82, -.06); tube(k, curve([p, p + Vector((s * .22, .06, .42)), p + Vector((s * .30, .30, 1.02)), p + Vector((s * .02, .34, 1.62))], 3), [.19, .185, .175, .16, .145, .125, .105, .08, .05, .008], 'horn', 9)
        k.lathe([(.16, -.05), (.215, -.02), (.215, .06), (.16, .09)], along(p + Vector((s * .02, .04, .05)), (s * .62, .25, .75)), 'brass', 12, False)
        p = h.at(-.50, s * -1.45, -.08); leaf(k, 'softcopper', p, (s * .9, .55, .22), (0, .35, -1), .74, .50, .035, .22, .10)
        for x, l in ((1.48, .24), (1.12, .16), (.78, .20)): e = j.at(x, s * .95); k.lathe([(.055, -.05), (.05, l * .4), (.0005, l + .03)], T(*(e + Vector((s * .035, 0, -.02)))), 'plaster', 7)
    p = h.at(1.42, 0, -.04); tube(k, curve([p, p + Vector((0, -.03, .20)), p + Vector((0, .10, .42))], 3), [.13, .12, .105, .09, .065, .035, .006], 'horn', 9)      # a horn on his nose
    for s in (-1, 1):
        for x, a, l in ((-.30, 1.75, .46), (-.02, 1.95, .34)): p = h.at(x, -s * a, -.05); tube(k, [p, p + Vector((s * l * .6, .10, -.02)), p + Vector((s * l, .26, .10))], [.10, .06, .006], 'horn', 7)      # spikes on the cheeks
    if HIM == 'flying': still(k); return
    if AWAKE:                                                            # he has earned his crown
        c = HEAD @ Vector((-.24, 0, .84)); M = along(c, (0, .12, 1)); k.lathe([(.40, -.14), (.44, -.12), (.46, .16), (.42, .18), (.40, -.14)], M, 'gold', 18, False)
        for i in range(6): a = 2 * pi * i / 6; k.lathe([(.12, 0), (.085, .16), (.02, .30), (.055, .33), (.055, .39), (.0005, .43)], M @ T(.43 * cos(a), .43 * sin(a), .14), 'gold', 7, False)
        still(k); return
    # the nightcap, knitted from blue wool, with a golden bobble
    c = HEAD @ Vector((-.26, 0, .80)); M = along(c, (.10, .16, 1))
    k.lathe([(.40, -.12), (.50, -.10), (.53, .02), (.49, .13), (.38, .14)], M, 'tape', 16, False)
    P = curve([c + Vector((.01, .02, .05)), c + Vector((.05, .10, .52)), c + Vector((.34, .16, .86)), c + Vector((.74, .10, .72)), c + Vector((.90, .02, .34))], 4); m = len(P)
    bent(k, P, [.44 * (1 - i / m) ** .8 + .035 for i in range(m)], 'nightcap', 14)
    e = P[-1] + Vector((.02, 0, -.12)); k.lathe([(max(.0005, .17 * sin(pi * i / 6)), -.17 * cos(pi * i / 6)) for i in range(7)], T(*e), 'tape', 10, False)
    still(k)


def works(k):
    """Steam from the dragon drives the cog wheels, a chain goes up over a wheel to the portcullis."""
    W = ring_frame(LEFT, .34, 0, -.02)
    x2, z2 = cogs(k, W, -.05, 2.95, .58, 4, y=-.42)
    p = W @ Vector((.05, -.10, 3.75))
    k.pipe([(-.95, .10, DECK + .62), (-1.50, -.55, DECK + .62), (-1.62, -1.48, DECK + .50), (-1.72, -1.62, 3.55), (-1.95, -1.52, 3.05)], .075, 'copper', 9)


# ------------------------------------------------------------------ the wall that is still to come
def stub(k, s, x0, steps_, y=.15):
    """Courses of dressed stone that stop in steps, as a wall does when the masons go home."""
    h = .46
    for c, L in enumerate(steps_):
        k.box((L + .3, .62, h + .06), T(s * (x0 + L / 2 - .2), y, c * h + h / 2), 'stone', .03)
        n = max(1, round(L / .8))
        for f in (-1, 1):
            for i in range(n):
                w = L / n; X = x0 + w * (i + .5) + (.12 if c % 2 else -.04)
                k.block((w - .03, .22, h - .03), T(s * X, y + f * .34, c * h + h / 2))
        k.block((.36, .84, h - .03), T(s * (x0 + L + .05), y, c * h + h / 2))


def site_things(k):
    stub(k, -1, 4.50, (2.5, 2.3, 1.7, 1.5, .8)); stub(k, 1, 4.15, (2.2, 1.6, 1.4, .7))
    # stones ready to be laid, and the builders' barrels
    for x, y, z, r in ((5.0, -1.35, .15, .1), (5.72, -1.28, .15, -.12), (5.35, -1.32, .50, .25)): k.block((.64, .50, .36), T(x, y, z, rz=r))
    k.barrel(-5.35, -1.25, 0, .30, .74); k.barrel(-6.0, -1.05, 0, .27, .62)
    for s in (-1, 1): k.lamp(ring_frame(LEFT if s < 0 else RIGHT, -s * .64), 0, 1.85 if s < 0 else 2.2)


def ground_tail(k):
    """In the grass: the tail lies round him."""
    P = curve([(0, 1.55, DECK + .55), (.35, 2.35, DECK + .40), (1.35, 2.35, DECK + .34), (1.95, 1.35, DECK + .30), (1.95, .1, DECK + .26), (1.75, -1.0, DECK + .22)], 4); m = len(P); R = [.42 * (1 - i / m) ** .75 + .09 for i in range(m)]
    bent(k, P, R, 'enamel', 10); idx = list(range(4, m - 2, 2)); scales(k, [P[i] for i in idx], [R[i] for i in idx], lambda j: Vector((0, 0, 1)), size=.34)


def dragon(k):
    n = len(k.parts); k.moving('dragon', (0, .55, DECK)); body(k); wings(k); paws(k); head(k)
    k.node = 'dragon'
    if STAGE: tail(k); still(k); return
    ground_tail(k); still(k); shift(k, n, T(0, 0, -DECK - .08), ('head', 'dragon'), ('steam', 'steam_b'))


def shift(k, n, D, nodes=(), hooks=()):
    """Move everything added since part n."""
    for i in range(n, len(k.parts)): a, b, v, f = k.parts[i]; k.parts[i] = (a, b, [D @ p for p in v], f)
    for q in nodes: k.pivots[q] = D @ k.pivots[q]
    for q in hooks: k.hooks[q] = D @ k.hooks[q]


def flying(k):
    """Stretched out in the air: neck to the front, tail behind, wings wide open."""
    z = DECK + .72; k.moving('dragon', (0, .55, z))
    h = Hull([(-1.45, .30, .20, .95), (-1.15, .86, .02, 1.35), (-.5, 1.12, 0, 1.62), (.2, 1.05, 0, 1.50), (.8, .80, .02, 1.22), (1.15, .40, .10, .85)], T(0, .55, DECK + .10, rz=-pi / 2))
    loft(k, 'enamel', h, steps(h.rings, 12), 18)
    for x in (-.75, .05): line(k, [h.at(x, a, .02) for a in [2 * pi * i / 22 for i in range(22)]], .045, 'brass', 6, True)
    for s in (-1, 1): patch(k, 'softcopper', h, -.35, s * 1.0, .44, .46, .035, 12, .06, 6)
    P = curve([(0, .1, z + .20), (0, -.75, z + .55), (0, -1.45, z + .72), (0, -2.0, z + .62)], 4); bent(k, P, [.60 - .012 * i for i in range(len(P))], 'enamel', 14)
    ridge = [h.at(-1.2 + i * .24, 0) for i in range(8)]; scales(k, ridge, [0] * 8, lambda i: Vector((0, .25, 1)), size=.46)
    P = curve([(0, 1.4, z), (0, 2.3, z - .05), (.12, 3.5, z - .22), (-.10, 4.8, z - .10), (.05, 6.0, z + .10)], 4); m = len(P); R = [.46 * (1 - i / m) ** .75 + .08 for i in range(m)]
    bent(k, P, R, 'enamel', 10); idx = list(range(4, m - 2, 2)); scales(k, [P[i] for i in idx], [R[i] for i in idx], lambda j: Vector((0, 0, 1)), size=.34)
    k.prism([(-.06, 0), (.06, 0), (.16, .10), (.34, .06), (.20, .40), (0, .72), (-.20, .40), (-.34, .06), (-.16, .10)], .09, along(P[-1], P[-1] - P[-3]) @ T(0, -.045, -.24), 'softcopper')
    for s in (-1, 1):                                                    # the legs, drawn in
        for y, l in ((-.35, .9), (1.15, 1.1)):
            a = Vector((s * .62, y, z - .35)); b = a + Vector((s * .14, .30, -.38)); c = b + Vector((0, l * .62, .02)); tube(k, curve([a, b, c], 3), [.25, .24, .22, .19, .17, .15, .14], 'enamel', 9)
            for i in range(3): e = c + Vector(((i - 1) * .10, .02, -.02)); tube(k, [e - Vector((0, .06, 0)), e + Vector(((i - 1) * .04, .16, -.05)), e + Vector(((i - 1) * .05, .30, -.13))], [.07, .05, .006], 'horn', 6)
    still(k)
    for s, name in ((-1, 'wing_l'), (1, 'wing_r')):
        root = Vector((s * .60, .25, z + .62)); k.moving(name, root); knee = Vector((s * 2.35, -.45, z + 1.10)); tips = [Vector((s * a, b, z + c)) for a, b, c in ((5.9, .75, .75), (4.7, 2.35, .55), (3.0, 3.0, .45))]
        tube(k, curve([root - Vector((s * .15, 0, .05)), root.lerp(knee, .5) + Vector((0, -.12, .14)), knee], 4), [.20 - .011 * i for i in range(9)], 'brass', 8)
        k.lathe([(.0005, -.16), (.15, -.07), (.15, .07), (.0005, .16)], T(*knee), 'brass', 8, False); tube(k, [knee, knee + Vector((s * .05, -.20, .10)), knee + Vector((s * .20, -.42, .12))], [.10, .07, .008], 'horn', 7)
        for t in tips: tube(k, curve([knee, knee.lerp(t, .5) + Vector((0, 0, .20)), t], 3), [.085, .078, .07, .06, .05, .04, .024], 'brass', 6)
        ends = tips + [root + Vector((s * .05, 1.55, -.18))]
        for a, b in zip(ends, ends[1:]):
            rows = []
            for i in range(5):
                f = i / 4; A, B = knee.lerp(a, f), knee.lerp(b, f); up = Vector((0, 0, .20)) * 4 * f * (1 - f)
                rows.append([A.lerp(B, g) + up * (1 if a is not ends[-1] else .6) + (knee - A.lerp(B, .5)) * .17 * f * f * 4 * g * (1 - g) + Vector((0, 0, -.03)) for g in (0, .25, .5, .75, 1)])
            plate(k, 'softcopper', rows, .035, (0, 0, DECK + 9))
        still(k)
    n = len(k.parts); head(k); shift(k, n, T(0, -1.72, z + .62 - DECK - .86), ('head',), ('steam', 'steam_b'))
    shift(k, 0, T(0, -.55, 3 - z), ('head', 'dragon', 'wing_l', 'wing_r'), ('steam', 'steam_b'))


def scaffold(k):
    """Poles, ledgers and planks round both towers, and a hoist."""
    for (x, y, r, h), top in ((LEFT, 5.2 if STAGE < 4 else 7.0), (RIGHT, 4.3)):
        R = r + .95; c = [(x + a * R, y + b * R) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        c = [(px, py - (.35 if py < 0 else 0)) for px, py in c]
        if x < 0: c[1], c[2] = (c[1][0] - .95, c[1][1]), (c[2][0] - .95, c[2][1] + .5)
        else: c[0], c[3] = (c[0][0] + .95, c[0][1]), (c[3][0] + .95, c[3][1] + .5)
        for px, py in c: k.box((.13, .13, top + .5), T(px, py, (top + .5) / 2 - .1), ch=.02)
        levels = [z for z in (1.75, 3.45, 5.15) if z < top]
        for z in levels:
            for a, b in zip(c, c[1:] + c[:1]): k.beam((*a, z), (*b, z), .11, .11, ch=.015, out=(0, 0, 1))
            (ax, ay), (bx, by) = c[0], c[1]
            for i in range(2): k.box((bx - ax + .5, .30, .06), T((ax + bx) / 2, ay + .12 + i * .32, z + .078, rz=.01 * i), 'boards', .012)
        k.beam((*c[0], .3), (*c[1], 1.65), .09, .08, ch=.01); k.beam((*c[3], 1.9), (*c[0], 3.35), .09, .08, ch=.01, out=(-1, 0, 0))


def stake_out(k):
    """Stakes and a cord: where the walls will go."""
    P = [(-7.0, -2.3), (4.9, -2.3), (4.9, 2.3), (-7.0, 2.3)]
    for x, y in P: k.box((.09, .09, .85), T(x, y, .32), ch=.015)
    for a, b in zip(P, P[1:] + P[:1]): line(k, [(*a, .62), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, .57), (*b, .62)], .014, 'rope', 4)


def gate():
    k = Kit(909, lean=0, ground=0); k.light = True
    if STAGE == 1:
        k.moving('stakes', (0, 0, 0)); stake_out(k); still(k)
        for i in range(4):
            for j in range(3): k.box((.80, .86, .16), T(-.84 + j * .84, -1.75 + i * .92, -.005, rz=.03 * sin(i * 5 + j * 3)), 'block', .04, .012)
    else: arch(k)
    left_tower(k); right_tower(k)
    if STAGE > 2: doors(k)
    if 3 <= STAGE <= 4: scaffold(k)
    if STAGE > 4: k.signboard(T(0, Y0 - .10, 3.74), 2.42, .416, 0, 'castlesign', 1)
    if STAGE > 3: banner(k, LEFT, -.42, 4.1, 1.9, 'plum'); banner(k, RIGHT, -.04, 4.15, 1.75, 'plum')
    if STAGE > 4: dragon(k); works(k)
    if STAGE > 1: site_things(k)
    k.hook('light', (0, -2.6, 2.6)); k.hook('serve', (0, -3.4, 0))
    if STAGE > 4:
        greens(k, ((-4.7, -1.1, .44, 1), (-3.4, -1.95, .36, 0), (-1.75, -1.95, .32, 0), (3.6, -1.75, .44, 1), (4.5, -.75, .36, 0), (1.85, -1.75, .30, 0), (-6.9, -.7, .40, 0), (6.4, -.6, .36, 0), (-3.6, 2.1, .44, 1), (3.4, 2.0, .42, 1), (-5.6, .9, .36, 0), (5.3, .9, .36, 0)), ((-4.4, -1.45), (3.9, -1.9), (-7.0, -.4), (6.6, -.3), (-3.2, 2.2)))
        for t, a, z in ((LEFT, -1.15, 4.4), (RIGHT, 1.15, 3.4), (LEFT, 2.2, 3.2)):
            k.ivy([ring_frame(t, a + .10 * sin(i * 2.1), .05 + (z - .05) * i / 5, .20 if .05 + (z - .05) * i / 5 < 1.6 else .03) @ Vector((0, 0, 0)) for i in range(6)], ring_frame(t, a).to_3x3() @ Vector((0, -1, 0)), .10, spread=.2)
    return k


def him():
    k = Kit(910, lean=0, ground=0)
    if HIM == 'flying': flying(k)
    else: dragon(k)
    k.parts = [('shell' if a == 'dragon' else a, b, v, f) for a, b, v, f in k.parts]; k.pivots.pop('dragon')          # alone, his body is the shell
    return k


VIEWS = {'hero': (-22, 9, 19.5), 'front': (0, 8, 23), 'right': (52, 16, 23), 'back': (160, 18, 24), 'left': (-75, 14, 23), 'top': (-15, 55, 24), 'game': (14, 24, 20), 'dragon': (-24, 8, 9), 'tail': (62, 10, 13), 'stage': (-14, 13, 25.5)}
LAMPS = {'castle': [((-2.0, -1.75, 1.7), 16), ((2.0, -1.6, 2.05), 16), ((0, .4, 2.2), 20)]}
AIM = {'castle': (0, 0, 4.1), 'dragon': (0, -.6, 5.2), 'tail': (2.4, .2, 3.4), 'stage': (.9, -1, 3.7)}

def icons():
    """Pictures for the lists: the castle, the five tools, and what the builders ask for."""
    from PIL import Image
    bpy.ops.wm.read_factory_settings(use_empty=True); mats = S.materials('library'); views = []
    def add(name, k, at, yaw, pitch, dist): x = 16 * len(views) - 80; S.to_blender(k, name, mats).location.x = x; views.append((name, (x + at[0], at[1], at[2]), yaw, pitch, dist * (.62 if views else .8)))
    add('castle', gate(), (.2, 0, 5.2), -16, 10, 25)
    k = Kit(3); M = T(-.1, 0, .06, ry=.35); k.box((.06, .06, .95), M @ T(0, 0, .72), 'boards', .02); k.box((.30, .07, .07), M @ T(0, 0, 1.22), 'boards', .02); k.lathe([(.05, 0), (.05, .16)], M @ T(0, 0, .30), 'iron', 8)
    k.prism([(-.17, .38), (.17, .38), (.18, .10), (.09, -.06), (0, -.11), (-.09, -.06), (-.18, .10)], .035, M, 'steel'); add('shovel', k, (0, 0, .62), -14, 10, 4.2)
    k = Kit(4); M = T(-.05, 0, .30, ry=.75); k.prism([(-.17, .02), (.17, .02), (0, -.46)], .03, M, 'steel'); k.pipe([M @ Vector(p) for p in ((0, 0, 0), (0, -.02, .10), (0, .10, .13))], .022, 'iron', 7); k.lathe([(.0005, 0), (.045, .02), (.05, .16), (.04, .30), (.0005, .33)], M @ T(0, .10, .10), 'boards', 9); add('trowel', k, (.02, 0, .32), -14, 24, 2.4)
    k = Kit(5); k.lathe([(.10, -.06), (.30, -.07), (.25, -.03), (.25, .03), (.30, .07), (.10, .06), (.10, -.06)], T(0, 0, .80, rx=pi / 2), 'boards', 20); k.lathe([(.0005, -.13), (.06, -.12), (.06, .12), (.0005, .13)], T(0, 0, .80, rx=pi / 2), 'brass', 10)
    for s in (-1, 1): k.box((.09, .035, .74), T(0, s * .10, .92), 'iron', .01)
    k.box((.10, .25, .08), T(0, 0, 1.28), 'iron', .02); line(k, [(-.26, 0, .82), (-.26, 0, .05)], .028, 'rope', 7); line(k, [(.26, 0, .82), (.26, 0, .32)], .028, 'rope', 7); k.pipe([(.26, 0, .34), (.26, 0, .22), (.36, 0, .14), (.28, 0, .06), (.18, 0, .12)], .028, 'iron', 7); add('pulley', k, (0, 0, .67), -24, 8, 4.3)
    k = Kit(6); M = T(0, 0, 0, ry=.12, rx=-.16)
    for s in (-1, 1): k.box((.07, .06, 1.5), M @ T(s * .22, 0, .75), 'boards', .02)
    for i in range(5): k.lathe([(.026, -.25), (.026, .25)], M @ T(0, 0, .18 + i * .28, ry=pi / 2), 'boards', 7)
    add('ladder', k, (.08, 0, .74), -24, 8, 4.8)
    k = Kit(7); k.lathe([(.0005, 0), (.27, 0), (.28, .05), (.27, .24), (.16, .42), (.07, .48), (.07, .54), (.0005, .56)], T(-.10, 0, 0), 'copper', 20, False); tube(k, [Vector(p) for p in ((.06, 0, .30), (.30, 0, .52), (.62, 0, .78))], [.05, .035, .014], 'brass', 9); k.pipe([(-.26, 0, .40), (-.46, 0, .44), (-.50, 0, .20), (-.36, 0, .10)], .025, 'brass', 7); add('oilcan', k, (.05, 0, .36), -14, 12, 3.1)
    k = Kit(8); n = 11; rim = [Vector((.46 * sin((i / n - .5) * 2.5) * (1 if i % 2 else .94), -.10 * (i % 2) - .02, .05 + .52 * cos((i / n - .5) * 2.5) * (1 if i % 2 else .94))) for i in range(n + 1)]
    plate(k, 'rosy', [[Vector((0, 0, 0)).lerp(p, f) + Vector((0, -.17 * sin(pi * min(1, f * .8)), 0)) for p in rim] for f in (.06, .3, .55, .8, 1)], .02, (0, 5, 0)); k.box((.24, .06, .09), T(0, 0, .03), 'rosy', .02); add('shell', k, (0, 0, .28), -14, 14, 2.7)
    k = Kit(9)
    for x, z in ((-.17, .15), (.17, .15), (0, .43)): k.lathe([(.0005, -.55), (.15, -.55), (.16, 0), (.15, .55), (.0005, .55)], T(x, 0, z, rx=pi / 2), 'timber', 12, False); k.lathe([(.0005, -.565), (.125, -.56)], T(x, 0, z, rx=pi / 2), 'boards', 12, False)
    add('logs', k, (0, 0, .28), -34, 18, 3.4)
    k = Kit(10); k.lathe([(.0005, 0), (.16, 0), (.20, .05), (.36, .24), (.38, .32), (.34, .32), (.30, .26)], T(), 'copper', 20, False); k.lathe([(.32, .27), (.0005, .285)], T(), 'straw', 20, False)
    for x, y in ((-.1, -.08), (.1, .02), (0, .14)): k.box((.09, .09, .07), T(x, y, .30, rz=x * 9), 'clover', .02)
    add('soup', k, (0, 0, .2), -14, 32, 2.5)
    k = Kit(11)
    for i, (x, y, z) in enumerate(((0, 0, 0), (.02, .01, .07), (-.02, 0, .14), (.4, -.1, 0), (.41, -.09, .07), (-.32, -.22, 0))): k.lathe([(.0005, 0), (.20, 0), (.21, .03), (.20, .06), (.15, .06), (.14, .045), (.0005, .045)], T(x, y, z), 'gold', 20, False)
    add('coins', k, (.03, 0, .1), -14, 34, 2.5)
    S.stage(False)
    for name, target, yaw, pitch, dist in views:
        S.shot('/tmp/icon.png', target, yaw, pitch, dist, (288, 288), 40)
        Image.open('/tmp/icon.png').convert('RGB').resize((144, 144), Image.LANCZOS).save(os.path.join(S.ROOT, 'site', 'assets', 'shops', name + '.webp'), quality=82, method=6)


if __name__ == '__main__' and '--icons' in sys.argv: icons()
elif __name__ == '__main__':
    if HIM: name = 'dragon_' + HIM; main({name: him}, name, {name: []}, {'hero': (-28, 14, 13), 'side': (90, 6, 15), 'top': (-10, 60, 16), 'under': (-30, -20, 15)}, {name: (0, 0, 1.4 if HIM == 'asleep' else 3.2)}); sys.exit()
    name = f'castle{STAGE}'
    main({name: gate}, name, {name: LAMPS['castle'] if STAGE > 1 else []}, VIEWS, {**AIM, name: AIM['castle']})
