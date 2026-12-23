"""The tailor, Bobbin & Brass, built from the shops' kit (tools/shops.py).

A tall narrow house, and beside it a shop that is one big sewing table with drawers. The joke: on the table stands a sewing machine as
long as a cart. A steam engine turns its hand wheel with a belt, and the cloth it sews runs over the edge of the table and is the awning.

Run: python3 tools/tailor.py [--macro --export] [--shots clay|paint] [--views hero,machine]   (flags as tools/shops.py)
Name board: python3 tools/shop_signs.py --only tailorsign      Cloth: python3 tools/shop_textures.py --only cloth
Moved by site/shops.js: needle, spool, handwheel, flywheel, piston, board. Solid parts and place: TAILOR in site/plots.js.
"""
import math
from math import cos, pi, sin

import shops as S
from homes import flowerbox, greens, still, teapot
from robotstore import torus
from shops import Kit, Swoop, T, Vector, boiler, gable, main, swoop_roof, walls
from tavern import bar

HX0, HX1, Y0, Y1, BASE = -3.05, -.05, -1.75, 1.75, .46           # the house
MID, TOP, JET = 2.74, 4.56, .30                                 # its upper floor, wall top, how far that floor juts out
WX, WY = 3.85, 1.45                                             # the shop: right end, half depth
DECK = 2.96                                                     # the table top it carries
SHOP, WIDE, SILL, HIGH = 1.85, 2.06, 1.06, 1.24                  # shop window: middle, width, bottom, height
NEEDLE = 1.28


def cast(k, poly, y0, y1, mat, ch=.07):
    """A cast body: the outline (x, z, clockwise from the front or not) with all its edges worn round."""
    n = len(poly)
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1])) < 0: poly = poly[::-1]
    def inset(d):
        out = []
        for p, q, r in zip(poly[-1:] + poly[:-1], poly, poly[1:] + poly[:1]):
            a, b = (Vector((q[0] - p[0], q[1] - p[1])).normalized(), Vector((r[0] - q[0], r[1] - q[1])).normalized())
            m = Vector((-a.y - b.y, a.x + b.x)); m = m / max(.6, m.length_squared) * 2; out.append((q[0] + m.x * d, q[1] + m.y * d))
        return out
    rings = [(y0, inset(ch)), (y0 + ch * .3, inset(ch * .3)), (y0 + ch, poly), (y1 - ch, poly), (y1 - ch * .3, inset(ch * .3)), (y1, inset(ch))]
    vs = [(x, y, z) for y, r in rings for x, z in r]; m = S.metres(mat); fs, us = [tuple(range(n)), tuple(range(6 * n - 1, 5 * n - 1, -1))], []
    us = [[(vs[i][0] / m, vs[i][2] / m) for i in f] for f in fs]; run = 0
    for i in range(n):
        j = (i + 1) % n; e = math.dist(poly[i], poly[j])
        for t in range(5):
            fs.append((t * n + i, t * n + j, t * n + n + j, t * n + n + i)); a, b = rings[t][0] / m, rings[t + 1][0] / m
            us.append([(run / m, a), ((run + e) / m, a), ((run + e) / m, b), (run / m, b)])
        run += e
    k.add(mat, vs, fs, us)


def spool(k, M, r, h, mat='plum', n=14):
    """A wooden reel full of thread."""
    k.lathe([(r * .30, 0), (r, 0), (r * 1.04, h * .05), (r * .98, h * .12), (r * .62, h * .17)], M, 'boards', n)
    k.lathe([(r * .62, h * .83), (r * .98, h * .88), (r * 1.04, h * .95), (r, h), (r * .30, h)], M, 'boards', n)
    ridge = [(r * (.80 + .05 * (i % 2)), h * (.13 + .74 * i / 10)) for i in range(11)]
    k.lathe(ridge, M, mat, n)


def cloth_roll(k, M, r, L, mat):
    """A roll of cloth on its tube, local z along the roll."""
    k.lathe([(r * .97, 0), (r, .02), (r, L - .02), (r * .97, L)], M, mat, 12); k.lathe([(r * .30, -.05), (r * .30, L + .05)], M, 'boards', 8)
    for z in (.012, L - .012): k.lathe([(r * .60, -.022), (r * .66, -.022), (r * .66, .022), (r * .60, .022)], M @ T(0, 0, z), 'dark', 12, False)


# ------------------------------------------------------------------ goods: the hats of tools/hats.py, standing on turned stands
def stand(k, M, h):
    k.lathe([(.12, 0), (.12, .025), (.03, .05), (.022, h - .05), (.06, h), (.0005, h + .03)], M, 'timber', 9, False)


def hat_inventor(k, M, s=.5):
    P = lambda prof: [(r * s, z * s) for r, z in prof]
    k.lathe(P([(.40, .02), (.66, .06), (.68, .09), (.42, .07)]), M, 'plum', 16); X = M @ T(ry=.07)
    k.lathe(P([(.42, .03), (.38, .30), (.42, .62), (.40, .64), (.34, .61), (.0005, .60)]), X, 'plum', 14, False)
    k.lathe(P([(.425, .05), (.425, .17), (.39, .17)]), X, 'leather', 14, False)
    for t in (-1, 1): torus(k, .105 * s, .035 * s, X @ T(t * .15 * s, -.42 * s, .13 * s, rx=pi / 2), 'brass', 10, 5); k.cyl(.10 * s, .02 * s, X @ T(t * .15 * s, -.41 * s, .13 * s, rx=pi / 2), 'lit', 10)


def hat_mushroom(k, M, s=.5):
    dome = [(.44, .0), (.44, .06), (.62, .08), (.68, .13), (.64, .24), (.50, .36), (.30, .44), (.0005, .47)]
    X = M @ T(ry=-.06); k.lathe([(r * s, z * s) for r, z in dome[:3]], X, 'linen', 14); k.lathe([(r * s, z * s) for r, z in dome[2:]], X, 'comb', 14, False)
    for a, r, z, q in ((-1.6, .62, .22, .085), (-.9, .52, .345, .06), (-2.3, .50, .355, .07), (-1.5, .33, .425, .06), (-.35, .66, .17, .07), (-2.8, .655, .18, .06), (1.2, .56, .30, .08)):
        k.lathe([(q * s, -.03 * s), (q * .8 * s, .012), (.0005, .020)], X @ T(r * cos(a) * s, r * sin(a) * s, z * s) @ S.Matrix.Rotation(1.0 - (z - .15) * 2.2, 4, Vector((-sin(a), cos(a), 0))), 'plaster', 7, False)


def shop_window(k, W):
    """A window box as wide as the awning: three hats, and reels of thread on the shelf above them."""
    x = SHOP - (HX1 + WX) / 2; d = .48; M = W @ T(x, 0, SILL); w, h = WIDE, HIGH
    k.plain((w, .05, h), M @ T(0, -.02, h / 2), 'lit')
    k.box((w + .34, d + .16, .12), M @ T(0, -(d + .06) / 2, -.06), 'boards', .035)
    for s in (-1, 1):
        k.box((.11, .11, h + .06), M @ T(s * w / 2, -d + .02, h / 2)); k.box((.10, .10, h + .06), M @ T(s * w / 2, -.05, h / 2)); k.box((.08, d, .10), M @ T(s * w / 2, -d / 2, h + .01), ch=.02)
        k.beam(M @ Vector((s * .80, -.03, -.50)), M @ Vector((s * .80, -d + .02, -.12)), .12, .12, out=(1, 0, 0))
    k.box((w + .16, .13, .13), M @ T(0, -d + .02, h + .03)); k.box((w + .1, .3, .05), M @ T(0, -.18, h + .03), 'boards', .01)
    k.box((w - .10, .20, .05), M @ T(0, -.14, .84), 'boards', .012)
    f = -.012
    for t, hz, hat in ((-.64, .16, hat_mushroom), (0, .24, hat_inventor)): X = M @ T(t, -.29, f); stand(k, X, hz); hat(k, X @ T(0, 0, hz - .005), .50)
    X = M @ T(.64, -.29, f); stand(k, X, .16); k.lathe([(.17, 0), (.205, .012), (.205, .035), (.16, .05)], X @ T(0, 0, .145), 'brass', 12); q = X @ Vector((0, 0, .175)); teapot(k, q.x, q.y, q.z, .64, 'softcopper')
    for t, m, r in ((-.80, 'plum', .075), (-.60, 'tape', .065), (-.42, 'enamel', .075), (.36, 'comb', .065), (.55, 'linen', .075), (.78, 'plum', .065)): spool(k, M @ T(t, -.14, .856), r, r * 2.4, m, 9)


# ------------------------------------------------------------------ the machine on the roof
def strip(k, x0, x1, path, th, mat):
    """One stripe of the cloth, laid along path [(y, z)]."""
    n = len(path); nor = []
    for i in range(n):
        a, b = Vector(path[max(0, i - 1)]), Vector(path[min(n - 1, i + 1)]); d = (b - a).normalized(); nor.append(Vector((d.y, -d.x)))
    top = [Vector(p) + q * th for p, q in zip(path, nor)]; run = [0]
    for a, b in zip(path, path[1:]): run.append(run[-1] + math.dist(a, b))
    vs = [(x, *p) for x in (x0, x1) for p in list(map(tuple, path)) + list(map(tuple, top))]; fs, us = [], []
    for i in range(n - 1):
        q = [(run[i], x0), (run[i + 1], x0), (run[i + 1], x1), (run[i], x1)]
        fs += [(n + i, n + i + 1, 3 * n + i + 1, 3 * n + i), (i, i + 1, 2 * n + i + 1, 2 * n + i), (i, i + 1, n + i + 1, n + i), (2 * n + i, 2 * n + i + 1, 3 * n + i + 1, 3 * n + i)]
        us += [q, q, [(run[i], 0), (run[i + 1], 0), (run[i + 1], th), (run[i], th)]] + [[(run[i], 0), (run[i + 1], 0), (run[i + 1], th), (run[i], th)]]
    for i in (0, n - 1): fs.append((i, n + i, 3 * n + i, 2 * n + i)); us.append([(0, x0), (th, x0), (th, x1), (0, x1)])
    k.add(mat, vs, fs, us)


def awning(k):
    """The cloth: from the roll at the back, under the needle, down over the edge of the table. Seven stripes and one fresh seam."""
    z = DECK; x0, x1, n = .62, 3.08, 7; w = (x1 - x0) / n
    path = [(1.28, z + .36), (1.18, z + .30), (1.02, z + .14), (.80, z + .07), (.62, z + .13), (.46, z + .175), (0, z + .175), (-.46, z + .175), (-.62, z + .12), (-.84, z + .035), (-1.30, z + .03),
            (-1.74, z + .035), (-1.90, z - .01), (-2.10, z - .13), (-2.34, z - .24), (-2.58, z - .31)]
    for i in range(n): strip(k, x0 + i * w, x0 + (i + 1) * w, path, .035, ('plum', 'linen')[i % 2])
    ye, ze = path[-1]
    for i in range(n):                                              # the hem: one round flap on every stripe
        a = [(w * .5 * cos(t), -.10 - w * .42 * sin(t)) for t in (pi * j / 6 for j in range(7))]
        k.prism([(-w * .5, .035), *[(p, q) for p, q in a[::-1]], (w * .5, .035)], .035, T(x0 + (i + .5) * w, ye - .02, ze), ('plum', 'linen')[i % 2])
    k.cyl(.035, x1 - x0 + .24, T(x0 - .12, ye + .05, ze - .035, ry=pi / 2), 'brass', 8)
    for x in (x0 - .07, x1 + .07):                                    # two arms carry the rod
        k.lathe([(.0005, -.07), (.055, -.04), (.055, .02), (.0005, .05)], T(x + (-.06 if x < 1 else .06), ye + .05, ze - .035, ry=pi / 2), 'brass', 8, False)
        bar(k, [(x, ye + .05, ze - .035), (x, -WY - .02, 2.36)], .030, 'iron', 6); k.box((.10, .05, .22), T(x, -WY - .035, 2.36), 'iron', .01)
    # the seam, sewn from the needle on: a cream stitch every hand's width
    pts, left = [Vector((NEEDLE + .02, y, z_ + .036)) for y, z_ in path[6:]], .06
    for a, b in zip(pts, pts[1:]):
        L = (b - a).length; d = (b - a) / L
        while left < L - .06: k.beam(a + d * (left - .055), a + d * (left + .055), .030, .022, 'tape', 0, (0, 0, 1)); left += .185
        left = max(.06, left - L)
    # the roll it comes from, on two cradles
    cloth_roll(k, T(x0 - .06, 1.27, z + .235, ry=pi / 2), .185, x1 - x0 + .12, 'plum')
    for x in (x0 - .10, x1 + .10): k.box((.07, .42, .26), T(x, 1.27, z + .11), 'timber', .02)


def machine(k):
    """Cast iron under green enamel, brass where hands touch it."""
    p = DECK - .004; g = p + .15; X = .45
    cast(k, [(x, z) for x, z in ((.92, p), (4.02, p), (4.06, p + .10), (3.98, g), (.96, g), (.88, p + .10))], -.50, .50, 'enamel', .05)
    k.box((3.06, 1.06, .045), T(2.47, 0, p + .012), 'brass', .01)
    out = [(3.63, -.03), (3.55, .45), (3.58, 1.08), (3.50, 1.36), (3.30, 1.52), (3.0, 1.57), (2.3, 1.50), (1.35, 1.50), (.90, 1.58), (.66, 1.50), (.57, 1.28), (.57, .74), (1.06, .74), (1.10, .94), (1.24, 1.04),
           (2.45, 1.02), (2.74, .92), (2.88, .68), (2.88, .32), (2.78, -.03)]
    cast(k, [(x + X, z + g) for x, z in out], -.29, .29, 'enamel', .085)
    a = lambda x, z, y=-.29: T(x + X, y, z + g, rx=pi / 2)              # on the front of the machine, local z towards you
    # gold lines along the arm and a flower of brass, as the old ones have
    for z in (1.12, 1.41): k.box((1.55, .02, .025), T(1.95 + X, -.292, g + z), 'gold', 0)
    k.lathe([(.17, -.02), (.17, .02), (.13, .035), (.0005, .035)], a(3.20, 1.10), 'brass', 14, False)
    for i in range(6): k.lathe([(.040, 0), (.030, .025), (.0005, .03)], a(3.20, 1.10) @ T(rz=i * pi / 3) @ T(.085, 0, .022), 'gold', 6, False)
    b = a(1.95, 1.265); k.lathe([(.10, -.02), (.10, .015), (.0005, .02)], b, 'brass', 12, False)
    for i in range(5): k.lathe([(.045, 0), (.035, .02), (.0005, .025)], b @ T(rz=i * 2 * pi / 5 + .3) @ T(.115, 0, 0), 'gold', 6, False)
    # head: brass face plate, thread tension, presser foot
    k.box((.36, .05, .62), T(.81 + X, -.30, g + 1.12), 'brass', .02)
    for z in (1.34, .90): k.lathe([(.035, 0), (.030, .02), (.0005, .025)], a(.81, z, -.312), 'steel', 6, False)
    q = a(.81, 1.13, -.32); k.lathe([(.095, 0), (.10, .02), (.055, .035), (.10, .05), (.095, .07), (.04, .075), (.04, .12), (.0005, .125)], q, 'steel', 12, False)
    k.cyl(.038, .66, T(.92 + X, 0, g + .12), 'steel', 8); k.box((.20, .34, .035), T(.86 + X, -.05, g + .085), 'steel', .01); k.box((.10, .16, .10), T(.92 + X, 0, g + .14), 'steel', .015)
    # needle bar: goes up and down
    k.moving('needle', (NEEDLE, 0, g + .74)); n = T(NEEDLE, 0, g)
    k.cyl(.050, .56, n @ T(0, 0, .46), 'steel', 9); k.lathe([(.075, .40), (.080, .42), (.080, .52), (.055, .55)], n, 'brass', 9); k.lathe([(.0005, .09), (.014, .18), (.024, .30), (.024, .42)], n, 'steel', 7)
    bar(k, [n @ Vector((.0, -.028, .27)), n @ Vector((-.03, -.085, .47)), n @ Vector((-.02, -.10, .68))], .011, 'tape', 4); still(k)
    # the reel of thread on top, and the thread to the head
    s = T(2.45 + X, 0, g + 1.46); k.cyl(.035, .82, s, 'brass', 7); k.moving('spool', s @ Vector((0, 0, .06))); spool(k, s @ T(0, 0, .06), .255, .60, 'tape', 14); still(k)
    k.lathe([(.02, 0), (.06, .02), (.05, .05), (.0005, .08)], s @ T(0, 0, .79), 'brass', 7, False)
    for x in (1.45, .86): k.cyl(.022, .22, T(x + X, -.02, g + 1.48), 'brass', 6); torus(k, .045, .016, T(x + X, -.02, g + 1.73, ry=pi / 2), 'brass', 9, 4)
    c = Vector((.78 + X, -.33, g + 1.40)); bar(k, [Vector((2.26 + X, -.03, g + 1.83)), Vector((1.45 + X, -.02, g + 1.73)), Vector((.86 + X, -.02, g + 1.73)), Vector((.74 + X, -.32, g + 1.52)), Vector((.72 + X, -.385, g + 1.14))], .011, 'tape', 4)
    # hand wheel at the end, a belt down to the engine
    w = Vector((4.20, 0, g + 1.12)); k.cyl(.07, .30, T(3.98, 0, w.z, ry=pi / 2), 'steel', 9)
    k.moving('handwheel', w); wheel(k, w, .46, .11); still(k)
    return w


def wheel(k, c, r, th):
    """A spoked wheel round local x with a groove for the belt."""
    M = S.Matrix.Translation(c) @ T(-th / 2, ry=pi / 2)
    k.lathe([(r * .80, 0), (r, 0), (r * 1.02, th * .15), (r * .93, th * .35), (r * .93, th * .65), (r * 1.02, th * .85), (r, th), (r * .80, th), (r * .80, 0)], M, 'softcopper', 18, False)
    for a in (0, pi / 3, 2 * pi / 3): k.box((th * .45, r * 1.70, r * .13), S.Matrix.Translation(c) @ S.Matrix.Rotation(a, 4, 'X'), 'brass', .01)
    k.lathe([(r * .20, -.03), (r * .20, th + .03)], M, 'brass', 9)


def engine(k, hand):
    """Boiler, cylinder and flywheel beside the shop; the belt runs straight up to the hand wheel."""
    f = Vector((hand.x, -.10, .80)); R, r = .56, .46
    k.moving('flywheel', f); wheel(k, f, R, .13); still(k)
    for s in (-1, 1): k.beam((f.x, f.y + s * R * .965, f.z), (hand.x, hand.y + s * r * .965, hand.z), .055, .035, 'leather', 0, (0, 1, 0))
    k.cyl(.045, .74, T(f.x - .26, f.y, f.z, ry=pi / 2), 'steel', 8); k.block((.26, .34, .66), T(f.x + .40, f.y, .32)); k.block((.10, .30, .66), T(f.x - .22, f.y, .32))
    bx, by = f.x + 1.10, .55
    boiler(k, bx, by, .78, 1.25, .38)
    k.block((.44, .46, .56), T(f.x + .28, 1.06, .26)); k.cyl(.14, .38, T(f.x + .28, 1.22, .72, rx=pi / 2), 'brass', 10)
    k.moving('piston', (f.x + .28, .55, .74)); k.box((.075, .86, .06), T(f.x + .28, .52, .74), 'steel', .01); still(k)
    k.pipe([(bx, 1.05, 1.0), (bx, 1.05, 1.34), (f.x + .28, 1.05, 1.34), (f.x + .28, 1.05, .82)], .050, 'softcopper')
    k.pipe([(bx, .30, 1.04), (bx, .30, 2.10)], .10, 'iron', 9); k.lathe([(.11, 0), (.11, .04), (.18, .16), (.18, .22), (.11, .22)], T(bx, .30, 2.08), 'softcopper', 10)
    k.hook('steam', (bx, .30, 2.42))
    m = T(bx - .20, -.02, 1.10, rx=pi / 2 - .5) ; k.cyl(.02, .22, T(bx - .02, .02, 1.10), 'brass', 6); k.lathe([(.11, -.03), (.11, .04), (.09, .055), (.0005, .055)], T(bx - .02, .0, 1.36, rx=pi / 2 - .15), 'brass', 11, False)
    k.lathe([(.082, .045), (.082, .062), (.0005, .063)], T(bx - .02, .0, 1.36, rx=pi / 2 - .15), 'plaster', 11, False)


# ------------------------------------------------------------------ the buildings
def house(k):
    cx, X = (HX0 + HX1) / 2, (HX1 - HX0) / 2
    k.plinth(HX0, Y0, HX1, Y1, BASE); F = walls(HX0, Y0, HX1, Y1)
    for side, (W, L) in F.items(): k.box((L, .20, MID - BASE), W @ T(0, .10, (MID + BASE) / 2), 'plaster', .06)
    for sx, x in ((-1, HX0), (1, HX1)):
        for y, sy in ((Y0, -1), (Y1, 1)): k.quoins(x, y, sx, sy, BASE, MID - .12)
    y0, y1 = Y0 - JET, Y1 + .02
    for i in range(5): k.box((.19, y1 - y0 + .22, .20), T(HX0 + .2 + (2 * X - .4) * i / 4, (y0 + y1) / 2, MID - .07), ch=.035)
    U = walls(HX0 - .05, y0, HX1 + .05, y1); R = Swoop(X + .05, .44, TOP, 2.35)
    for side, (W, L) in U.items():
        if side in ('left', 'right'): W = W @ T(0, -.006, .006)
        h = L / 2; k.prism([(-h, MID + .04), (h, MID + .04), (h, TOP), (-h, TOP)], .12, W @ T(0, .02), 'plaster')
        k.box((L + .20, .26, .23), W @ T(0, .02, MID + .11)); k.box((L + .20, .24, .20), W @ T(0, .02, TOP - .13))
        for x in (-h + .04, h - .04): k.box((.25, .25, TOP - MID - .06), W @ T(x, .015, (TOP + MID) / 2 - .03), ch=.04)
        if side in ('front', 'back'):
            gable(k, R, X + .05, TOP - .02, W @ T(0, .02), 'boards'); k.box((2 * R.at(TOP + .18), .22, .19), W @ T(0, -.02, TOP + .09))
    front, left, back = F['front'][0], F['left'][0], F['back'][0]; up = U['front'][0]
    k.door(front, -.52, BASE, 1.02, 2.0); k.lamp(front, .52, 2.10)
    k.signboard(up @ T(0, -.135, 3.21), 2.62, .45, 0, 'tailorsign', 1)
    k.window(up, 0, 3.66, .92, .66, 2, 1, True)
    button(k, up @ T(0, .03, TOP + .94), .40)
    k.window(left, 0, 1.25, .95, 1.0, 2, 2, True); flowerbox(k, left, 0, 1.08, 1.16); k.window(U['left'][0], .1, 3.34, .85, .72, 2, 1); k.window(back, 0, 1.25, .95, 1.0, 2, 2, True); k.window(U['back'][0], 0, 3.42, .85, .72, 2, 1); k.porthole(U['back'][0] @ T(0, .03), 0, TOP + .85, .26)
    hanging_sign(k, U['left'][0])
    k.chimney(cx - .72, .95, 5.0, 7.05, .60)
    swoop_roof(k, R, -y1 - .40, -y0 + .44, T(cx, 0, 0, rz=-pi / 2))


def button(k, W, r):
    """The round window in the gable is a button: lamp light in its four holes, sewn on with a cross of thread."""
    M = W @ T(rx=pi / 2)
    k.lathe([(r * 1.0, -.02), (r * 1.08, .03), (r * 1.08, .10), (r * .98, .15), (r * .80, .13), (r * .74, .075), (.0005, .07)], M, 'enamel', 20, False)
    h = r * .30
    for sx in (-1, 1):
        for sy in (-1, 1): k.lathe([(r * .165, .055), (r * .165, .088), (.0005, .09)], M @ T(sx * h, sy * h, 0), 'glow', 9, False); torus(k, r * .175, .016, M @ T(sx * h, sy * h, .080), 'brass', 10, 4)
    for s in (-1, 1): k.box((h * 2.9, .055, .035 + .012 * s), W @ T(0, -.105 - .012 * s, 0, ry=s * pi / 4), 'tape', .008)


def hanging_sign(k, W):
    """No letters needed: a reel as big as a bucket with a brass needle through it."""
    x, y, z = HX0 - .92, Y0 + .30, 3.62; k.plumb = z
    k.box((1.16, .13, .13), T(HX0 - .52, y, z), ch=.025); k.beam((HX0 - .06, y, z - .62), (HX0 - .66, y, z - .05), .10, .10, out=(0, 1, 0))
    k.moving('board', (x, y, z - .06))
    k.cyl(.018, .24, T(x, y, z - .28), 'iron', 5); torus(k, .055, .018, T(x, y, z - .10, rx=pi / 2), 'iron', 9, 4)
    s = T(x, y, z - .92); spool(k, s, .30, .66, 'plum', 14)
    N = T(x, y - .27, z - .60, ry=.62); k.lathe([(.0005, -.68), (.030, -.44), (.036, .34), (.050, .42)], N, 'brass', 8); torus(k, .085, .030, N @ T(0, 0, .50, rx=pi / 2) @ S.Matrix.Diagonal((.75, 1.25, 1, 1)), 'brass', 12, 5)
    bar(k, [N @ Vector((0, 0, .47)), Vector((x + .40, y - .20, z - .44)), Vector((x + .27, y - .05, z - .56))], .014, 'plum', 4); still(k); k.plumb = None


def shop(k):
    """The sewing table: posts at the corners, boards between them, a thick top, three drawers beside the window."""
    k.plinth(HX1 + .12, -WY, WX, WY, BASE); F = walls(HX1, -WY, WX, WY); top = DECK - .22
    for side in ('front', 'right', 'back'):
        W, L = F[side]; h = L / 2
        k.prism([(-h, BASE), (h, BASE), (h, top), (-h, top)], .12, W @ T(0, .0), 'boards', 'up'); k.box((L - .02, .24, .20), W @ T(0, .02, BASE + .09)); k.box((L + .02, .24, .20), W @ T(0, .02, top - .09))
    for y in (-WY, WY): k.box((.28, .28, top - BASE), T(WX - .02, y, (top + BASE) / 2), ch=.045)
    x0, x1, y0, y1 = HX1 + .02, 4.06, -1.76, 1.62; n = 6                    # the table top: planks, an edge all round
    for i in range(n): k.box((x1 - x0, (y1 - y0) / n - .008, .15), T((x0 + x1) / 2, y0 + (y1 - y0) * (i + .5) / n, DECK - .075), 'boards', .02)
    k.box((x1 - x0 + .06, .12, .25), T((x0 + x1) / 2 + .02, y0 - .01, DECK - .125), ch=.035); k.box((x1 - x0 + .06, .12, .25), T((x0 + x1) / 2 + .02, y1 + .01, DECK - .125), ch=.035); k.box((.12, y1 - y0, .25), T(x1 + .0, (y0 + y1) / 2, DECK - .125), ch=.035)
    front, back, right = F['front'][0], F['back'][0], F['right'][0]
    shop_window(k, front)
    cx = 3.42 - (HX1 + WX) / 2                                            # drawers, one left open with cloth hanging out
    k.box((.78, .10, 1.86), front @ T(cx, -.03, 1.62), 'timber', .02)
    for i, pull in enumerate((.02, .20, .02)):
        z = 1.02 + i * .60; k.box((.66, .12 + pull, .50), front @ T(cx, -.09 - pull / 2, z), 'door', .025)
        k.lathe([(.03, 0), (.03, .03), (.058, .05), (.058, .08), (.0005, .10)], front @ T(cx, -.142 - pull, z + .02, rx=pi / 2), 'brass', 9, False)
    y = -WY - .24; path = [(y + .02, 1.90), (y - .02, 1.93), (y - .08, 1.89), (y - .105, 1.72), (y - .10, 1.50)]
    strip(k, 3.47, 3.68, [(a, b) for a, b in path], .03, 'plum')
    k.window(back, 0, 1.22, 1.1, 1.0, 2, 2, True); k.window(right, .93, 1.55, .56, .70, 1, 2)
    hand = machine(k); awning(k); engine(k, hand)


def dress_form(k, x, y, rz=.3):
    """A tailor's dummy in a half finished waistcoat, a measuring tape round its neck."""
    M = T(x, y, 0, rz=rz); k.cyl(.035, .72, M @ T(0, 0, .16), 'timber', 8)
    for i in range(3): a = i * 2 * pi / 3 + .5; k.beam(M @ Vector((0, 0, .24)), M @ Vector((.33 * cos(a), .33 * sin(a), .03)), .07, .07, ch=.015, out=(-sin(a), cos(a), 0))
    B = M @ S.Matrix.Diagonal((1.12, .86, 1, 1))
    k.lathe([(.09, .80), (.215, .84), (.235, .95), (.190, 1.12), (.225, 1.32), (.205, 1.46), (.095, 1.54), (.080, 1.62), (.0005, 1.63)], B, 'linen', 14)
    k.lathe([(.225, .88), (.252, .95), (.207, 1.12), (.242, 1.32), (.215, 1.45), (.205, 1.45)], B, 'plum', 14, False)
    k.lathe([(.075, 1.615), (.085, 1.63), (.05, 1.66), (.03, 1.70), (.045, 1.74), (.0005, 1.77)], M, 'brass', 9, False)
    for z in (1.02, 1.14, 1.26): k.lathe([(.024, -.02), (.020, .012), (.0005, .015)], M @ T(0, -.86 * (.247 if z < 1.1 else .212 if z < 1.2 else .232) - .003, z, rx=pi / 2), 'brass', 6, False)
    for s in (-1, 1): k.beam(M @ Vector((s * .10, -.125, 1.53)), M @ Vector((s * .125, -.228, 1.30)), .055, .02, 'tape', 0, (0, -1, 0)); k.beam(M @ Vector((s * .125, -.222, 1.31)), M @ Vector((s * .13, -.200, 1.10 - .06 * s)), .055, .02, 'tape', 0, (0, -1, 0))
    k.lathe([(.098, 1.515), (.125, 1.53), (.112, 1.56), (.085, 1.555)], B, 'tape', 12)


def tailor():
    k = Kit(131, lean=1.8, ground=BASE); k.light = True
    house(k); shop(k)
    dress_form(k, -3.62, -2.52)
    for i, (x, y) in enumerate(((-2.02, -2.95), (-1.90, -3.42))): k.box((.76 - .08 * i, .40, .09), T(x, y, .005, rz=.16 * (1 - 2 * i)), 'block', .04, .02)
    k.hook('serve', (SHOP, -WY - 1.75, 0)); k.hook('door', (-2.07, Y0, 0)); k.hook('window', (SHOP, -WY - .30, 1.75))
    k.hook('lamp', (-1.03, Y0 - .33, 2.01)); k.hook('light', (.6, Y0 - 1.7, 2.4))
    k.ivy([(HX1 - .12, Y0 - .13, .15), (HX1 - .06, Y0 - .10, .95), (HX1 - .22, Y0 - .10, 1.7), (HX1 - .10, Y0 - .10, 2.45)], (0, -1, 0), .09, .15, .14)
    k.ivy([(HX0 - .14, 1.45, .10), (HX0 - .10, 1.35, 1.0), (HX0 - .09, 1.52, 1.9), (HX0 - .10, 1.30, 2.6)], (-1, 0, 0), .09, .15, .16)
    k.ivy([(1.0, WY + .15, .05), (.9, WY + .05, .9), (.6, WY + .05, 1.7), (.75, WY + .05, 2.5)], (0, 1, 0), .09, .15, .16)
    greens(k, ((-.30, -2.18, .42, 1), (.42, -1.86, .36, 0), (3.10, -1.88, .36, 0), (3.95, -1.80, .46, 1), (5.62, -.35, .36, 0), (5.92, .90, .42, 1), (4.35, 1.75, .40, 0), (2.9, 1.85, .44, 1), (1.6, 1.88, .38, 0),
               (-.4, 2.12, .44, 1), (-2.0, 2.14, .40, 0), (-3.40, 1.95, .44, 1), (-3.44, .1, .36, 0), (-3.42, -1.15, .44, 1), (-4.05, -2.35, .34, 0)),
           ((3.80, -2.02), (4.08, -1.98), (-.18, -2.34), (-3.52, -1.35), (-3.55, 2.05), (1.2, 2.05), (5.98, .72)))
    return k


BUILD = {'tailor': tailor}
VIEWS = {'hero': (-24, 14, 18.5), 'front': (0, 8, 17.5), 'right': (48, 14, 18), 'back': (155, 18, 18), 'left': (-78, 14, 17), 'top': (-18, 52, 19), 'machine': (-20, 14, 8), 'window': (-10, 4, 6), 'engine': (52, 12, 8)}
LAMPS = {'tailor': [((-1.03, -2.25, 1.65), 16), ((SHOP, -1.95, 2.1), 9), ((.6, -3.8, 2.6), 24)]}
AIM = {'machine': (2.4, 0, 3.7), 'window': (SHOP + .1, -1.5, 1.75), 'engine': (4.4, 0, 1.9)}

if __name__ == '__main__': main(BUILD, 'tailor', LAMPS, VIEWS, {'tailor': (.9, 0, 3.0), **AIM})
