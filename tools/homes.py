"""Five homes, from the poorest to the richest, built from the shops' kit (tools/shops.py).

One house that grows on one plot: the door, the front window and the teapot on the chimney keep their place, so friends
recognise your home after every upgrade. 1 plank shack, 2 cottage, 3 two floors, 4 stone wing with a steam engine,
5 observatory tower and winter garden.

Run: python3 tools/homes.py [--macro] [--export] [--shots clay|paint] [--only home1,home2] [--size 700]
The plot, the solid parts and the costs are in site/homes.js.
"""
import math
from math import cos, pi, radians, sin

from shops import Kit, Swoop, T, Vector, boiler, gable, lean_roof, main, swoop_roof, vane, walls

X, Y = 2.1, 1.7                       # half size of the first room; every level keeps it
DOOR, WINDOW = -1.0, .88              # along the front wall


def still(k):
    k.moving('shell', (0, 0, 0)); k.pivots['shell'] = Vector()


def teapot(k, x, y, z, s=1.0, mat='copper'):
    """The family's joke: the chimney ends in a teapot, and the smoke comes out of its spout."""
    P = lambda *p: [(x + a * s, y, z + c * s) for a, c in p]
    k.lathe([(r * s, h * s) for r, h in ((.13, 0), (.24, .05), (.29, .17), (.25, .29), (.13, .36))], T(x, y, z), mat, 12)
    k.lathe([(r * s, h * s) for r, h in ((.11, .345), (.16, .355), (.15, .38), (.05, .42), (.045, .45), (.065, .48), (.0005, .52))], T(x, y, z), 'brass', 10, False)
    k.pipe(P((-.22, .12), (-.38, .20), (-.46, .38)), .050 * s, mat, 7)
    k.pipe(P((.22, .29), (.42, .30), (.44, .12), (.24, .08)), .028 * s, 'iron', 6)
    k.hook('smoke', (x - .48 * s, y, z + .48 * s))


def laundry(k, x0, x1, y, z):
    """Two shirts' worth of cloth on a line between two poles; the wind moves them."""
    k.plumb = 0
    for x in (x0, x1): k.box((.09, .09, z + .25), T(x, y, (z + .05) / 2), ch=.02)
    k.pipe([(x0, y, z), ((x0 + x1) / 2, y, z - .05), (x1, y, z)], .012, 'rope', 4)
    k.moving('board', ((x0 + x1) / 2, y, z - .04))
    w = x1 - x0
    for a, b, h, m in ((.12, .44, .62, 'lit'), (.54, .74, .42, 'paint'), (.80, .92, .34, 'lit')):
        k.box((w * (b - a), .026, h), T(x0 + w * (a + b) / 2, y, z - .05 - h / 2), 'plaster' if m == 'lit' else m, 0)
        for t in (a + .03, b - .03): k.plain((.025, .04, .08), T(x0 + w * t, y, z - .05), 'boards')
    still(k); k.plumb = None


def path(k, n=4, seed=0):
    """Stepping stones from the gate to the door."""
    for i in range(n):
        k.box((.62 + .10 * ((i * 7 + seed) % 3), .40, .12), T(DOOR + .10 * sin(i * 2.1 + seed), -Y - 1.02 - i * .47, .0, rz=.25 * sin(i * 3 + seed)), 'block', .04, .02)


def fence(k, runs, h=.62):
    """Painted pickets on two rails."""
    for (xa, ya), (xb, yb) in runs:
        L = math.hypot(xb - xa, yb - ya); a = math.atan2(yb - ya, xb - xa); M = T(xa, ya, 0, rz=a)
        for z in (.20, .46): k.plain((L, .035, .06), M @ T(L / 2, .035, z), 'paint')
        n = max(2, round(L / .30))
        for i in range(n + 1):
            post = i in (0, n)
            k.plain((.10 if post else .085, .08 if post else .03, h + (.16 if post else k.rnd.uniform(-.03, .03))), M @ T(L * i / n, 0, h / 2), 'timber' if post else 'paint')


def barrel_tap(k, x, y, z1):
    """Rain from the roof runs down a copper pipe into the barrel."""
    k.barrel(x, y, 0, .30, .78)
    k.lathe([(.25, 0), (.0005, .001)], T(x, y, .74), 'dark', 10, False)
    k.pipe([(x, y + .02, .70), (x, y + .02, z1)], .045)
    k.lathe([(.05, 0), (.11, .12), (.11, .16), (.05, .16)], T(x, y + .02, z1 - .02), 'copper', 8)


def flowerbox(k, W, x, z, w):
    k.box((w, .24, .20), W @ T(x, -.24, z), 'boards', .03)
    for s in (-1, 1): k.box((.08, .22, .10), W @ T(x + s * w * .34, -.16, z - .13), ch=.02)
    n = max(2, round(w / .28))
    for i in range(n):
        q = W @ Vector((x - w / 2 + w * (i + .5) / n, -.26, z + .08))
        k.tuft(q.x, q.y, q.z, .22, 4, 'broad' if i % 2 else 'grass'); k.flower(q.x + .05, q.y - .03, q.z, .22 + .05 * (i % 2), .065)


def greens(k, spots, flowers=()):
    for x, y, s, kind in spots: k.tuft(x, y, 0, s, 7 if s > .4 else 6, 'broad' if kind else 'grass')
    for x, y in flowers: k.flower(x, y, 0, k.rnd.uniform(.28, .40))


# ------------------------------------------------------------------ 1. the plank shack
def home1():
    """One room of old boards on a few field stones, patched wherever the wind got in."""
    k = Kit(51, lean=3.4, ground=.2); k.light = True
    base, top = .22, 2.12
    k.plinth(-X, -Y, X, Y, base, .05)
    F = walls(-X, -Y, X, Y); R = Swoop(Y, .42, top, 1.55, .11)
    for side, (W, L) in F.items():
        h = L / 2
        if side in ('left', 'right'): W = W @ T(0, -.006, .006)
        k.prism([(-h, base - .02), (h, base - .02), (h, top), (-h, top)], .10, W @ T(0, -.02), 'boards', 'up')
        k.box((L + .10, .17, .16), W @ T(0, -.02, base + .07)); k.box((L + .10, .16, .15), W @ T(0, -.01, top - .10))
        for x in (-h + .02, h - .02): k.box((.18, .18, top - base), W @ T(x, 0, (top + base) / 2), ch=.035)
        if side in ('left', 'right'): gable(k, R, Y, top - .02, W, 'boards')
    front, right, back, left = (F[n][0] for n in ('front', 'right', 'back', 'left'))
    # boards nailed over the draughts, never quite straight
    for W, x, z, w, t in ((front, -.10, 1.52, .82, .10), (front, 1.52, .62, .70, -.07), (front, 1.45, .84, .80, .05), (right, .55, 1.30, 1.1, .09), (right, .45, 1.06, .9, -.06),
                          (back, -.9, 1.0, 1.2, .08), (back, .6, 1.5, 1.0, -.07), (left, -.7, .85, .9, .07), (left, -.62, 1.08, .8, -.05)):
        k.box((w, .060, .17), W @ T(x, -.046, z, ry=t), 'door', .012)
        for s in (-1, 1): k.lathe([(.018, 0), (.018, .014), (.0005, .024)], W @ T(x + s * (w / 2 - .07), -.066, z - s * (w / 2 - .07) * t, rx=pi / 2), 'iron', 5, False)
    # a door of three planks, with a heart cut by hand
    M = front @ T(DOOR, 0, base)
    for i in range(3): k.box((.285, .07, 1.62 - .03 * (i % 2)), M @ T(-.29 + i * .29, -.055, .82), 'door', .015)
    for z in (.36, 1.26): k.box((.82, .045, .13), M @ T(0, -.105, z), 'timber', .015)
    k.beam(M @ Vector((-.34, -.105, .44)), M @ Vector((.34, -.105, 1.18)), .11, .040, 'timber', .012)
    for s in (-1, 1): k.box((.12, .16, 1.76), M @ T(s * .50, -.05, .86))
    k.box((1.26, .18, .14), M @ T(0, -.06, 1.72, ry=.025))
    k.lathe([(.035, 0), (.035, .05), (.0005, .06)], M @ T(.31, -.085, .82, rx=pi / 2), 'iron', 7, False)
    k.box((1.05, .52, .20), T(DOOR, -Y - .28, .04), 'block', .05, .014)
    # the window: one shutter left, hanging by one hinge
    k.window(front, WINDOW, 1.02, .72, .64, 2, 1)
    X_ = front @ T(WINDOW + .60, -.075, 1.28, ry=.16); k.box((.36, .05, .66), X_, 'paint', .015)
    for z in (-1, 1): k.box((.33, .03, .07), X_ @ T(0, -.031, z * .2), 'paint', .01)
    k.window(back, .1, 1.05, .6, .55, 2, 1)
    swoop_roof(k, R, -X - .36, X + .40, T(), sag=.15, mat='boards')
    # the plank roof is patched with whatever turned up: a few real tiles, boards, sheets of tin
    for s, d, x, w, L, m, t in ((-1, 1.12, .95, .66, .62, 'roof', .07), (-1, 1.36, 1.38, .24, .74, 'door', -.09), (-1, .72, -.85, .66, .50, 'iron', .06), (-1, 1.42, -.30, .9, .22, 'door', .05), (1, 1.05, -.6, .7, .6, 'roof', -.06), (1, 1.25, .9, .5, .5, 'iron', .08)):
        y, z = R.above(d, R.th + .005); k.box((w, L, .060), T(x, s * y, z - .10, rx=-s * math.atan(R.slope(d)) * -1, rz=t), m, .01)
    # stovepipe with the teapot
    k.pipe([(1.05, .55, 2.2), (1.05, .55, 4.02)], .10, 'iron', 9); k.lathe([(.22, 0), (.11, .16)], T(1.05, .55, 2.98), 'iron', 9)
    k.pipe([(1.05, .55, 3.7), (1.05, .55, 3.76), (1.05, .55, 3.82)], .10, 'iron', 9)
    teapot(k, 1.05, .55, 4.0, 1.12)
    # a barrel for the rain, a few logs, the washing
    k.barrel(X + .42, -1.15, 0, .28, .70); k.lathe([(.24, 0), (.0005, .001)], T(X + .42, -1.15, .665), 'dark', 10, False)
    for row, n in enumerate((3, 2)):
        for i in range(n): k.log((-X - .14, .55 + (i - (n - 1) / 2) * .27, .13 + row * .225), (-X - .72, .55 + (i - (n - 1) / 2) * .27, .13 + row * .225), .142)
    laundry(k, 2.95, 4.75, .6, 1.55)
    path(k, 2, 1)
    k.hook('door', (DOOR, -Y, 0)); k.hook('light', (.2, -Y - 1.3, 2.0)); k.hook('lamp', (WINDOW, -Y - .1, 1.33))
    greens(k, ((-1.95, -2.0, .46, 1), (-2.35, -1.75, .36, 0), (-.18, -1.98, .34, 0), (.45, -2.02, .40, 0), (1.55, -2.05, .48, 1), (2.05, -1.98, .36, 0), (2.42, .1, .40, 0), (2.45, 1.4, .46, 1),
               (1.2, 2.0, .40, 0), (-.4, 2.02, .46, 1), (-1.7, 2.0, .38, 0), (-2.45, 1.35, .44, 0), (-2.42, -.55, .36, 0), (3.0, .75, .34, 0), (4.7, .45, .36, 0), (-3.4, -1.9, .32, 0), (3.6, -1.9, .34, 0)), ((1.75, -2.2), (-2.2, -2.05), (2.6, 1.5)))
    return k


# ------------------------------------------------------------------ shared by levels 2 to 5
def ground_floor(k, base, mid):
    """Plaster on field stone, dressed corners, the door in its stone arch and the shuttered window."""
    k.plinth(-X, -Y, X, Y, base)
    F = walls(-X, -Y, X, Y)
    for W, L in F.values(): k.box((L, .20, mid - base), W @ T(0, .10, (mid + base) / 2), 'plaster', .05)
    front, back = F['front'][0], F['back'][0]
    for sx in (-1, 1):
        for y, sy in ((-Y, -1), (Y, 1)): k.quoins(sx * X, y, sx, sy, base, mid - .10)
    k.door(front, DOOR, base, .96, 1.90)
    k.window(front, WINDOW, 1.12, .84, .90, 2, 2, True)
    k.window(back, 0, 1.15, .84, .90)
    k.lamp(front, DOOR + .98, 2.04)
    k.hook('door', (DOOR, -Y, 0)); k.hook('lamp', (DOOR + .98, -Y - .33, 1.95)); k.hook('light', (.2, -Y - 1.4, 2.3)); k.hook('window', (WINDOW, -Y - .15, 1.55))
    return F


def upper_floor(k, mid, top, rise, half=.98, jetty=.32):
    """A timber floor that juts out over the front, under one long roof with a gable above the door."""
    y0, y1 = -Y - jetty, Y + .03
    for i in range(5):
        x = -X + .2 + (2 * X - .4) * i / 4
        k.box((.18, y1 - y0 + .20, .19), T(x, (y0 + y1) / 2, mid - .07), ch=.035)
    yc, hy = (y0 + y1) / 2, (y1 - y0) / 2
    U = walls(-X - .05, y0, X + .05, y1); R = Swoop(hy, .58, top, rise); S = Swoop(half, .34, top + .12, rise * .60)
    for side, (W, L) in U.items():
        if side in ('left', 'right'): W = W @ T(0, -.006, .006)
        h = L / 2
        k.prism([(-h, mid + .04), (h, mid + .04), (h, top), (-h, top)], .12, W @ T(0, .02), 'plaster')
        k.box((L + .18, .25, .22), W @ T(0, .02, mid + .11)); k.box((L + .18, .23, .19), W @ T(0, .02, top - .12))
        for x in (-h + .04, h - .04): k.box((.23, .23, top - mid - .06), W @ T(x, .015, (top + mid) / 2 - .03), ch=.04)
        if side in ('left', 'right'):
            gable(k, R, hy, top - .02, W @ T(0, .02), 'boards')
            k.box((2 * R.at(top + .18), .22, .18), W @ T(0, -.02, top + .09))
            k.window(W, 0, mid + .42, .66, .72)
        for s in (-1, 1):                                             # braces in the corners
            k.beam(W @ Vector((s * (h - .12), -.01, mid + .78)), W @ Vector((s * (h - .62), -.01, mid + .24)), .13, .13, out=(W.to_3x3() @ Vector((0, -1, 0))))
    front, back = U['front'][0], U['back'][0]
    # the gable over the door, a hand's width in front of the wall
    G = front @ T(DOOR, -.10)
    k.prism([(-half + .06, mid + .20), (half - .06, mid + .20), (half - .06, top + .14), (-half + .06, top + .14)], .12, G, 'plaster')
    gable(k, S, half - .05, top + .10, G, 'plaster')
    k.box((2 * half + .02, .22, .17), G @ T(0, .0, top + .12))
    for s in (-1, 1): k.box((.17, .20, top - mid - .1), G @ T(s * (half - .06), .0, (top + mid) / 2 + .04))
    k.window(G, 0, mid + .44, .74, .82)
    k.window(front, WINDOW + .12, mid + .44, .70, .76)
    k.window(back, -1.0, mid + .42, .70, .72); k.window(back, 1.0, mid + .42, .70, .72)
    swoop_roof(k, R, -X - .42, X + .44, T(0, yc))
    swoop_roof(k, S, -yc + .35, -y0 + .46, T(DOOR, 0, 0, rz=-pi / 2))
    return U, R, S, y0, yc


def small_gear(k, r=.17): return lambda M: k.gear(r, 8, .035, M @ T(0, -.017), 'brass', .55)


# ------------------------------------------------------------------ 2. the cottage
def home2():
    """The same room in stone and plaster, a real roof, a real chimney. The teapot moved up in the world."""
    k = Kit(52, lean=2.4, ground=.42); k.light = True
    base, top = .42, 2.62
    F = ground_floor(k, base, top)
    R = Swoop(Y, .58, top, 2.05)
    front, right, back, left = (F[n][0] for n in ('front', 'right', 'back', 'left'))
    for side, (W, L) in F.items():
        if side in ('left', 'right'):
            W = W @ T(0, -.006, .006)
            gable(k, R, Y, top - .04, W, 'boards'); k.box((2 * R.at(top + .16) , .22, .18), W @ T(0, -.03, top + .06))
        else: k.box((L + .22, .24, .19), W @ T(0, .02, top - .08))
    k.window(left, 0, 1.15, .80, .86); k.porthole(left, 0, top + .72, .24); k.porthole(right, 0, top + .72, .24)
    swoop_roof(k, R, -X - .42, X + .44, T())
    k.chimney(1.05, .62, 3.0, 5.10, .60, pot=False); teapot(k, 1.05, .62, 5.03, 1.10)
    flowerbox(k, front, WINDOW, .86, 1.0)
    barrel_tap(k, X + .46, -1.30, 2.36)
    k.pipe([(X + .46, -1.28, 2.44), (X + .20, -1.60, 2.50)], .045)
    laundry(k, 3.05, 4.85, .7, 1.6)
    path(k, 3, 2)
    k.ivy([(-X - .10, -1.35, .10), (-X - .07, -1.25, .95), (-X - .07, -1.42, 1.75), (-X - .07, -1.15, 2.45)], (-1, 0, 0), .085)
    greens(k, ((-1.95, -2.12, .48, 1), (-2.42, -1.95, .36, 0), (.42, -2.08, .36, 0), (1.35, -2.12, .46, 1), (2.0, -2.10, .38, 0), (2.50, .3, .44, 1), (2.42, 1.5, .38, 0), (1.3, 2.08, .44, 1), (-.9, 2.08, .40, 0),
               (-1.9, 2.1, .46, 1), (-2.45, .9, .38, 0), (-2.5, -.35, .44, 1), (3.1, .85, .34, 0), (4.8, .55, .36, 0), (-3.5, -1.9, .32, 0)), ((1.55, -2.28), (1.2, -2.30), (-2.2, -2.2), (.5, -2.24), (2.62, .45)))
    return k


# ------------------------------------------------------------------ 3. two floors
def tank(k, x, y, z):
    """A warm-water tank on a timber stand; one pipe feeds the bath upstairs, one fills a can."""
    for a in (-1, 1):
        for b in (-1, 1): k.box((.12, .12, z), T(x + a * .30, y + b * .30, z / 2 - .02), ch=.025)
    k.box((.90, .90, .10), T(x, y, z + .02), 'boards', .025)
    for a in (-1, 1): k.beam((x - .28, y + a * .30, .35), (x + .28, y + a * .30, z - .15), .08, .08)
    k.lathe([(.36, .0), (.38, .04), (.38, .82), (.30, .98), (.06, 1.06), (.06, 1.14), (.0005, 1.15)], T(x, y, z + .07), 'copper', 14)
    for h in (.12, .76): k.lathe([(.36, h - .03), (.41, h - .03), (.41, h + .03), (.36, h + .03)], T(x, y, z + .07), 'brass', 14, False)
    k.lathe([(.10, 0), (.10, .05), (.075, .065), (.0005, .065)], T(x, y - .36, z + .52, rx=pi / 2), 'brass', 10, False)      # gauge


def home3():
    """A timbered floor on top, a gable over the door, warm water from the tank outside."""
    k = Kit(53, lean=2.0, ground=.42); k.light = True
    base, mid, top = .42, 2.62, 4.10
    F = ground_floor(k, base, mid); left = F['left'][0]
    U, R, S, y0, yc = upper_floor(k, mid, top, 2.15)
    k.window(left, 0, 1.15, .80, .86)
    k.chimney(1.15, .72, 4.5, 6.62, .60, pot=False); teapot(k, 1.15, .72, 6.55, 1.12)
    vane(k, -X + .1, yc, R.z(0) + .16, small_gear(k))
    flowerbox(k, F['front'][0], WINDOW, .86, 1.0); flowerbox(k, U['front'][0], WINDOW + .12, mid + .22, .84)
    tank(k, X + .62, -.45, 1.55)
    k.pipe([(X + .62, -.10, 2.30), (X + .62, .25, 2.30), (X + .62, .25, 3.0), (X + .0, .25, 3.0)], .05)
    k.pipe([(X + .62, -.84, 1.75), (X + .62, -.98, 1.75), (X + .62, -.98, 1.05)], .035); k.lathe([(.10, 0), (.13, .26), (.12, .27), (.0005, .20)], T(X + .62, -.98, 0), 'steel', 9)
    path(k, 3, 3); fence(k, (((-4.1, -3.0), (-1.75, -3.0)), ((-.25, -3.0), (4.6, -3.0))))
    k.ivy([(-X - .10, 1.25, .10), (-X - .07, 1.15, .95), (-X - .07, 1.36, 1.75), (-X - .07, 1.1, 2.45)], (-1, 0, 0), .085)
    k.ivy([(X - .10, -Y - .12, .15), (X - .02, -Y - .10, .95), (X - .16, -Y - .10, 1.6), (X - .05, -Y - .10, 2.3)], (0, -1, 0), .085)
    greens(k, ((-1.95, -2.14, .50, 1), (-2.45, -1.9, .38, 0), (.40, -2.10, .36, 0), (1.35, -2.14, .46, 1), (2.45, -1.95, .42, 0), (2.5, 1.3, .46, 1), (1.3, 2.08, .44, 1), (-.9, 2.08, .40, 0), (-1.9, 2.1, .46, 1),
               (-2.5, .4, .42, 0), (-2.5, -.75, .46, 1), (-3.7, -2.75, .42, 1), (-2.7, -2.76, .36, 0), (.6, -2.76, .36, 0), (2.2, -2.75, .44, 1), (3.9, -2.75, .40, 0)),
           ((1.55, -2.30), (1.15, -2.32), (-2.2, -2.2), (-3.4, -2.7), (-3.0, -2.72), (2.5, -2.7), (3.3, -2.72), (1.0, -2.72)))
    return k


# ------------------------------------------------------------------ 4. the stone wing
WING = (X + .02, -1.15, 4.02, 1.55)


def wing(k, h):
    """One stone room at the side, with a wide window and an engine that runs the house."""
    x0, y0, x1, y1 = WING
    k.plinth(x0 - .3, y0, x1, y1, h, .02)
    W = walls(x0, y0, x1, y1); front, right, back = W['front'][0], W['right'][0], W['back'][0]
    k.window(front @ T(0, -.02), .02, .92, 1.10, .92, 3, 2); k.window(back @ T(0, -.02), 0, .95, .8, .8)
    return front, right


def engine(k, x, y):
    """A small copper boiler, its chimney, and the flywheel it turns."""
    boiler(k, x, y, .62, .95, .30)
    k.pipe([(x, y + .26, .85), (x, y + .26, 2.62)], .085, 'iron', 9); k.lathe([(.09, 0), (.09, .04), (.16, .15), (.16, .21), (.09, .21)], T(x, y + .26, 2.60), 'copper', 9)
    k.hook('steam', (x, y + .26, 2.95))
    k.pipe([(x, y - .22, .85), (x, y - .22, 1.42), (WING[2] - .04, y - .22, 1.42)], .045)
    k.block((.34, .34, .56), T(x - .02, y - 1.10, .26)); k.cyl(.04, .52, T(WING[2] - .02, y - 1.10, .66, ry=pi / 2), 'steel', 8)
    k.pipe([(x, y - .52, .66), (x, y - .86, .66)], .05, 'brass')
    k.moving('flywheel', (x + .17, y - 1.10, .66)); k.wheel(.38, .08, T(x + .15, y - 1.10, .66, rz=pi / 2)); still(k)


def home4():
    """A stone wing with a steam engine, a tiled porch over the door, the garden in order."""
    k = Kit(54, lean=1.8, ground=.45); k.light = True
    base, mid, top = .45, 2.70, 4.24
    F = ground_floor(k, base, mid); left = F['left'][0]
    U, R, S, y0, yc = upper_floor(k, mid, top, 2.35)
    k.window(left, 0, 1.18, .84, .90, 2, 2, True)
    front, right = wing(k, 2.10)
    x0, wy0, x1, wy1 = WING
    k.box((x1 - x0 + .1, .20, .18), T((x0 + x1) / 2, wy0 - .02, 2.12)); k.box((x1 - x0 + .1, .20, .18), T((x0 + x1) / 2, wy1 + .02, 2.12))
    k.prism([(x0, 2.0), (x1, 2.0), (x1, 2.16), (x0, 2.86)], .12, T(0, wy0 + .01), 'plaster'); k.prism([(x0, 2.0), (x1, 2.0), (x1, 2.16), (x0, 2.86)], .12, T(0, wy1 - .13), 'plaster')
    lean_roof(k, x0 - .02, x1 + .34, wy0 - .28, wy1 + .28, 3.02, 2.14)
    engine(k, x1 + .56, .55)
    k.porthole(right, -.95, 1.45, .22)
    k.chimney(1.15, .72, 4.7, 6.92, .64, pot=False); teapot(k, 1.15, .72, 6.85, 1.18)
    vane(k, -X + .1, yc, R.z(0) + .16, small_gear(k))
    porch(k, F['front'][0], 2.62)
    flowerbox(k, F['front'][0], WINDOW, .88, 1.0); flowerbox(k, U['front'][0], WINDOW + .12, mid + .22, .84); flowerbox(k, front, .02, .68, 1.2)
    path(k, 3, 4); fence(k, (((-4.1, -3.0), (-1.75, -3.0)), ((-.25, -3.0), (5.0, -3.0)), ((-4.1, 1.6), (-4.1, -3.0))))
    k.ivy([(-X - .10, 1.25, .10), (-X - .07, 1.15, .95), (-X - .07, 1.36, 1.75), (-X - .07, 1.1, 2.5)], (-1, 0, 0), .085)
    k.ivy([(x1 - .10, wy0 - .05, .10), (x1 - .08, wy0 - .015, .8), (x1 - .16, wy0 - .015, 1.4), (x1 - .05, wy0 - .015, 1.95)], (0, -1, 0), .085)
    greens(k, ((-1.98, -2.14, .50, 1), (-2.45, -1.9, .38, 0), (1.35, -2.14, .46, 1), (2.35, -1.55, .44, 1), (3.0, -1.5, .36, 0), (4.3, -1.35, .40, 0), (1.3, 2.08, .44, 1), (-.9, 2.08, .40, 0), (-1.9, 2.1, .46, 1), (3.3, 1.9, .42, 1),
               (-2.5, .4, .42, 0), (-2.5, -.75, .46, 1), (-3.8, -2.72, .46, 1), (-2.7, -2.76, .36, 0), (.6, -2.76, .36, 0), (2.2, -2.75, .46, 1), (3.9, -2.75, .40, 0), (-3.85, -1.2, .44, 1), (-3.85, .3, .38, 0)),
           ((1.55, -2.30), (1.15, -2.32), (-2.2, -2.2), (-3.4, -2.7), (-3.0, -2.72), (2.6, -2.7), (3.3, -2.72), (1.0, -2.72), (-3.75, -.8), (-3.8, -.1), (2.6, -1.7)))
    return k


def porch(k, W, z):
    """A little roof over the steps on two turned posts."""
    M = W @ T(DOOR, 0, 0)
    for s in (-1, 1):
        k.block((.30, .30, .26), M @ T(s * .92, -.98, .08)); k.lathe([(.075, 0), (.085, .10), (.055, .22), (.075, .9), (.055, 1.66), (.09, 1.80), (.09, 1.95)], M @ T(s * .92, -.98, .20), 'timber', 8)
    k.box((2.12, .15, .16), M @ T(0, -.98, 2.16), ch=.03)
    for s in (-1, 1): k.beam(M @ Vector((s * .92, -.98, 2.20)), M @ Vector((s * .92, .02, 2.42)), .13, .13, out=(1, 0, 0))
    vs = [(-1.22, .02, z - .14), (1.22, .02, z - .14), (1.22, -1.28, z - .48), (-1.22, -1.28, z - .48)]
    vs += [(a, b, c + .11) for a, b, c in vs]
    fs = [(4, 7, 6, 5), (0, 1, 2, 3), (3, 2, 6, 7), (0, 3, 7, 4), (1, 5, 6, 2), (0, 4, 5, 1)]
    k.add('roof', vs, fs, [[(vs[t][0] / 2, (vs[t][1] + 1.28) / 2 * 1.04) if n < 2 else (vs[t][0] / 2, .03 + (t > 3) * .04) for t in f] for n, f in enumerate(fs)], M)


# ------------------------------------------------------------------ 5. the observatory
def tower(k, x, y, r, z1):
    """A round tower: field stone, plaster, a timber ring, and a copper dome with a telescope."""
    M = T(x, y)
    k.lathe([(r + .16, -.35), (r + .13, .50), (r + .08, .62), (r - .02, .64)], M, 'stone', 16, False)
    k.lathe([(r, .5), (r - .02, z1 * .55), (r, z1)], M, 'plaster', 16, False)
    for z in (2.62, 4.78): k.lathe([(r - .1, z), (r + .07, z), (r + .07, z + .20), (r - .1, z + .20)], M, 'timber', 16, False)
    k.lathe([(r - .1, z1 - .12), (r + .20, z1 - .06), (r + .24, z1 + .10), (r - .1, z1 + .14)], M, 'timber', 16, False)
    k.lathe([(r + .06, z1 + .06), (r + .12, z1 + .16), (r + .06, z1 + .24)], M, 'brass', 16, False)
    D = r + .02
    k.lathe([(D, z1 + .2)] + [(max(.0005, D * cos(a)), z1 + .22 + D * 1.05 * sin(a)) for a in [pi / 2 * i / 7 for i in range(1, 8)]], M, 'copper', 16, False)
    for i in range(4):                                                  # ribs over the dome
        a = pi / 4 * i + .2
        pts = [(x + (D + .015) * cos(t) * cos(a), y + (D + .015) * cos(t) * sin(a), z1 + .22 + (D + .015) * 1.05 * sin(t)) for t in [pi * j / 10 for j in range(11)]]
        for p, q in zip(pts, pts[1:]): k.beam(p, q, .07, .05, 'brass', 0, (Vector(p) - Vector((x, y, z1))))
    k.lathe([(.12, 0), (.12, .06), (.05, .10), (.05, .24), (.09, .32), (.0005, .42)], T(x, y, z1 + .22 + D * 1.05), 'gold', 9, False)
    # a big telescope looks out over the garden: it sits in a dark hatch, with a brass collar where it leaves the dome
    look = Vector((-.34, -1, .62)).normalized(); c = Vector((x, y, z1 + .30))
    q = aim(look); q.translation = c
    k.box((.94, .94, .16), q @ T(0, 0, D - .10), 'dark', .05)
    k.lathe([(.36, D - .14), (.50, D - .10), (.50, D + .06), (.42, D + .14), (.36, D + .14)], q, 'brass', 14, False)
    k.lathe([(.35, .5), (.35, 1.86), (.40, 1.88), (.40, 2.00), (.33, 2.02)], q, 'copper', 14, False)
    k.lathe([(.29, 1.6), (.29, 2.78), (.42, 2.86), (.42, 3.12), (.33, 3.12)], q, 'brass', 14, False)
    k.lathe([(.425, 2.98), (.0005, 2.99)], q, 'glow', 14, False)
    k.pipe([q @ Vector((0, .52, D + .30)), q @ Vector((0, .52, 2.45))], .055, 'brass', 7)                         # the finder, a little spyglass on top
    for z in (D + .42, 2.30): k.box((.07, .30, .07), q @ T(0, .40, z), 'iron', .01)
    n = max(2, round((z1 - 1.0) / 2.1))
    for i in range(n):                                                  # one window per floor to the front, others climb round the side like the stairs inside
        z = 1.25 + i * 2.12
        k.window(T(x, y, 0, rz=-.12) @ T(0, -r + .02), 0, z, .56, .86, 2, 2)
        k.window(T(x, y, 0, rz=(-1.9, -1.25)[i % 2]) @ T(0, -r + .02), 0, z + (0, .35)[i % 2], .50, .80, 2, 2)


def flashing(k, x, y, r, R, yc, edge):
    """Copper sheets, each lapping over the next, that seal the joint between a roof (ridge along x at yc, ending at x = edge) and a round tower."""
    def roof(py):
        d = abs(py - yc); lo, hi = 0, R.S
        for _ in range(30):                                             # the tiles' top above this point
            m = (lo + hi) / 2; lo, hi = (m, hi) if R.above(m, R.th)[0] < d else (lo, m)
        return max(R.above(hi, R.th)[1], R.z(0) + R.th * 1.35 + .09 - max(0, d - .06) * 1.6)     # and over the ridge tiles
    end = math.acos((edge - x) / r) - .04; n = 7
    for i in range(n):
        a0, a1 = -end + 2 * end * i / n - .035, -end + 2 * end * (i + 1) / n + .035
        lap = .012 * (i % 2); vs, fs, us = [], [], []
        high = max(roof(y + r * sin(a)) for a in (a0, a1)) + .20
        for j in range(4):
            a = a0 + (a1 - a0) * j / 3; o = r + .26
            z, zo = roof(y + r * sin(a)), roof(y + o * sin(a))
            for q, h in ((r - .04, high), (r + .030 + lap, high), (r + .050 + lap, z + .07), (o + lap, zo + .050 + lap), (o + lap, zo - .05), (r - .04, z - .08)):
                vs.append((x + q * cos(a), y + q * sin(a), h))
        v = (0, .05, .22, .45, .52, .80)
        for j in range(3):
            for t in range(6):
                f = (j * 6 + t, j * 6 + (t + 1) % 6, j * 6 + 6 + (t + 1) % 6, j * 6 + 6 + t)
                fs.append(f); us.append([(i * .37 + (q // 6) * .14, v[q % 6] + (.2 if t == 5 and q % 6 == 0 else 0)) for q in f])
        fs += [tuple(range(6)), tuple(range(23, 17, -1))]; us += [[(i * .37 + .05 * c, v[c]) for c in range(6)]] * 2
        k.add('copper', vs, fs, us)


def aim(d): return d.to_track_quat('Z', 'Y').to_matrix().to_4x4()


def winter_garden(k, z):
    """Glass and painted iron on top of the wing: warm light and green leaves."""
    x0, y0, x1, y1 = WING; x0 += .05; y0 += .10; y1 -= .10; x1 -= .08; h = 1.12
    k.box((x1 - x0 + .5, y1 - y0 + .55, .16), T((x0 + x1) / 2 - .04, (y0 + y1) / 2, z + .02), 'block', .04)
    F = walls(x0, y0, x1, y1)
    for side in ('front', 'right', 'back'):
        W, L = F[side]; n = 4
        k.plain((L - .06, .03, h), W @ T(0, .03, z + .08 + h / 2), 'glow')
        for i in range(n + 1): k.box((.08, .08, h + .06), W @ T(-L / 2 + L * i / n, .01, z + .08 + h / 2), 'paint', .012)
        k.box((L + .12, .10, .10), W @ T(0, 0, z + .14), 'paint', .015); k.box((L + .16, .12, .11), W @ T(0, 0, z + h + .12), 'paint', .015); k.box((L, .06, .05), W @ T(0, .0, z + .82), 'paint', .01)
    top = z + h + .16
    P = [(x0 - .1, top + .82), (x0 + .55, top + .74), (x0 + 1.15, top + .46), (x1 + .12, top)]       # a curved glass roof leaning on the house
    for (xa, za), (xb, zb) in zip(P, P[1:]):
        a = math.atan2(za - zb, xb - xa); L = math.hypot(xb - xa, zb - za); M = T((xa + xb) / 2, (y0 + y1) / 2, (za + zb) / 2, ry=a)
        k.plain((L + .02, y1 - y0 + .10, .03), M, 'glow')
        for i in range(5): k.box((L + .06, .07, .08), M @ T(0, (y1 - y0) * (i / 4 - .5), .02), 'paint', .01)
    for xx, zz in P[1:3]: k.box((.07, y1 - y0 + .2, .07), T(xx, (y0 + y1) / 2, zz + .03), 'copper', .01)
    for y, o in ((y0, 0), (y1 - .03, 0)): k.prism([(x0 - .1, top - .03), (x1, top - .03)] + [(a, c - .02) for a, c in reversed(P)], .03, T(0, y), 'glow')
    return top


def home5():
    """The grandest house on the lane: an observatory, a winter garden, a balcony, and the same old teapot, now in gold."""
    k = Kit(55, lean=1.4, ground=.45); k.light = True
    base, mid, top = .45, 2.74, 4.46
    F = ground_floor(k, base, mid)
    U, R, S, y0, yc = upper_floor(k, mid, top, 2.75, 1.0)
    front, right = wing(k, 2.42)
    winter_garden(k, 2.46)
    engine(k, WING[2] + .56, .55); k.porthole(right, -.95, 1.45, .22)
    tower(k, -3.02, .05, 1.18, 7.50); flashing(k, -3.02, .05, 1.17, R, yc, -X - .42)
    k.chimney(1.15, .72, 5.0, 7.62, .68, pot=False); teapot(k, 1.15, .72, 7.55, 1.30, 'gold')
    vane(k, X - .15, yc, R.z(0) + .16, small_gear(k))
    # a clock of gears on the gable over the door
    gy, gz = y0 - .10, top + .74
    k.cyl(.05, .34, T(DOOR, gy + .10, gz, rx=pi / 2), 'iron', 8)
    k.moving('gear', (DOOR, gy - .14, gz)); k.gear(.36, 12, .06, T(DOOR, gy - .15, gz), 'brass', .74); still(k)
    k.lathe([(.0005, .19), (.27, .19), (.27, .22), (.0005, .22)], T(DOOR, gy + .02, gz, rx=pi / 2), 'plaster', 14, False)
    for a, L in ((.5, .20), (-1.0, .15)): k.plain((.030, .02, L), T(DOOR, gy - .215, gz, ry=a) @ T(0, 0, L / 2), 'iron')
    porch(k, F['front'][0], 2.66)
    flowerbox(k, F['front'][0], WINDOW, .88, 1.0); flowerbox(k, U['front'][0], WINDOW + .12, mid + .22, .84); flowerbox(k, front, .02, .68, 1.2)
    for x in (DOOR - .92, DOOR + .92):                                   # two lamps at the gate
        k.box((.11, .11, 1.30), T(x * 1.0, -2.98, .62), ch=.02); k.lathe([(.085, .0), (.11, .26)], T(x, -2.98, 1.25), 'glow', 6); k.lathe([(.09, .24), (.15, .26), (.05, .36), (.0005, .40)], T(x, -2.98, 1.25), 'brass', 6, False)
    path(k, 3, 5); fence(k, (((-4.3, -3.0), (-2.05, -3.0)), ((.05, -3.0), (5.0, -3.0))))
    k.ivy([(-1.92, Y + .12, .10), (-1.9, Y + .08, .95), (-1.7, Y + .08, 1.75), (-1.95, Y + .08, 2.5)], (0, 1, 0), .085)
    x1, wy0 = WING[2], WING[1]
    k.ivy([(x1 - .10, wy0 - .05, .10), (x1 - .08, wy0 - .015, .8), (x1 - .16, wy0 - .015, 1.5), (x1 - .05, wy0 - .015, 2.2)], (0, -1, 0), .075)
    greens(k, ((-2.05, -2.14, .46, 1), (1.35, -2.14, .46, 1), (2.35, -1.55, .44, 1), (3.0, -1.5, .36, 0), (4.3, -1.35, .40, 0), (1.3, 2.08, .44, 1), (-.9, 2.08, .40, 0), (3.3, 1.9, .42, 1), (-3.4, -1.55, .48, 1), (-4.1, -1.05, .40, 0),
               (-2.7, -1.5, .38, 0), (-4.35, .5, .42, 0), (-3.8, -2.72, .46, 1), (-2.7, -2.76, .36, 0), (.6, -2.76, .36, 0), (2.2, -2.75, .46, 1), (3.9, -2.75, .40, 0)),
           ((1.55, -2.30), (1.15, -2.32), (-3.2, -1.75), (-3.6, -1.7), (-3.4, -2.7), (-3.0, -2.72), (2.6, -2.7), (3.3, -2.72), (1.0, -2.72), (2.6, -1.7), (4.4, -2.72)))
    return k


def kept(build):
    """People look after their homes: copper with a hint of green instead of the shops' heavy patina."""
    def made():
        k = build()
        k.parts = [(n, 'softcopper' if m == 'copper' else m, v, f) for n, m, v, f in k.parts]
        return k
    return made


HOMES = {f.__name__: kept(f) for f in (home1, home2, home3, home4, home5)}
LAMPS = {n: [((0, -2.35, 1.6), 18), ((.9, -2.7, 1.6), 10)] for n in HOMES}
VIEWS = {'hero': (-28, 14, 15), 'right': (45, 16, 15), 'back': (150, 18, 15), 'left': (-115, 18, 15), 'top': (-25, 58, 15), 'front': (0, 8, 15), 'far': (-28, 11, 20), 'joint': (-6, 30, 7), 'near': (-20, 8, 7)}

if __name__ == '__main__':
    main(HOMES, ','.join(HOMES), LAMPS, VIEWS, {n: (.3, 0, h) for n, h in zip(HOMES, (1.8, 2.2, 3.0, 3.1, 4.4))})
