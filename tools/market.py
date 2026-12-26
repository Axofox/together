"""The farmers market, Pumpkin & Piston: four stalls, the kissing booth, the photo booth, the Ferris wheel and what decorates the square.

Built from the shops' kit (tools/shops.py) and the animals' shapes (tools/farms.py). Every stall sells what one farm makes and carries one big
funny machine on its roof. The Ferris wheel's gondolas are pumpkins. The style is a medieval fair run by steam (Tina, 2026-12-26: steampunk and
medieval): shields, long banners, steam knights at the gate. Nothing here shows a castle or a dragon: those are a secret (tools/castle.py).

Run: python3 tools/market.py [--macro --export] [--shots clay|paint] [--only market_eggs,market_wheel]     (same flags as tools/shops.py)
     python3 tools/market.py --sheet /tmp/market.png [hero|front|top]                                        the whole market as it stands (site/marketplan.js)
After --macro: python3 tools/market.py --pack     (all baked sheets into site/assets/shops/market_macro.webp)
Name boards: python3 tools/shop_signs.py --only marketsign
Places and solid parts: site/marketplan.js, the same sizes as here, change both. Moved by site/shops.js: gear, handwheel, spool, swing, board.
Moved by site/market.js: wheel, gondola_1 to gondola_8. The node camera is the photographer's camera.
"""
import json
import math
import os
import re
import subprocess
import sys
from math import cos, pi, sin

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shops as S
from farm import bale, egg, pitchfork
from farms import milk_can, truffle
from garden import ball, cog, rosette
from livestock import tube
from robotstore import torus
from shops import Kit, T, Vector, boiler, main
from tailor import cast, strip
from homes import still
from street import bar


# ------------------------------------------------------------------ small things
def stone_foot(k, x, y, w=.40): k.block((w, w, .26), T(x, y, .03))


def pumpkin(k, M, r, mat='pumpkin', stem=True):
    """A ribbed pumpkin standing on the zero point of M."""
    n = 16; h = r * .72
    k.lathe([(r * .25, 0), (r * .74, r * .10), (r, h), (r * .76, r * 1.30), (r * .26, r * 1.40), (r * .10, r * 1.32)], M, mat, n)
    pull_ribs(k, M, n)
    if stem: tube(k, [M @ Vector(p) for p in ((0, 0, r * 1.28), (.01 * r, 0, r * 1.55), (.16 * r, .04 * r, r * 1.78))], [r * .13, r * .09, r * .10], 'frond', 6)


def pull_ribs(k, M, n, deep=.13):
    node, mat, vs, fs = k.parts.pop(); I = M.inverted(); out = []
    for i, v in enumerate(vs):
        q = I @ v
        if i % 2: q.x *= 1 - deep; q.y *= 1 - deep
        out.append(M @ q)
    k.parts.append((node, mat, out, fs))


def pulled(k, a, b, sag, r=.018, mat='rope', n=8):
    """A rope between two points with a gentle sag. Returns a function: point at t (0 to 1)."""
    a, b = Vector(a), Vector(b); at = lambda t: a.lerp(b, t) - Vector((0, 0, sag * 4 * t * (1 - t)))
    tube(k, [at(i / n) for i in range(n + 1)], [r] * (n + 1), mat, 4)
    return at


FLAGS = ('plum', 'tape', 'linen', 'comb', 'enamel')


def bunting(k, a, b, sag, flags, bulbs=0, size=.30, first=0):
    """Pennants on a rope, small lamps between them."""
    at = pulled(k, a, b, sag); d = Vector(b) - Vector(a); turn = math.atan2(d.y, d.x); w = size * .42
    for i in range(flags):
        p = at((i + .5) / flags)
        k.prism([(-w, .01), (0, -size), (w, .01)], .016, T(p.x, p.y, p.z, rz=turn, rx=k.rnd.uniform(-.10, .10)) @ T(0, -.008, 0), FLAGS[(i + first) % len(FLAGS)])
    for i in range(bulbs):
        p = at((i + 1) / (bulbs + 1)); bulb(k, T(p.x, p.y, p.z, rx=pi), .055)


def bulb(k, M, r=.05):
    """A lamp in a brass socket, growing along local z."""
    k.lathe([(r * .62, -r * .2), (r * .62, r * 1.15)], M, 'brass', 6, False); k.lathe([(r * .5, r * .7), (r, r * 1.7), (r * .75, r * 2.6), (.0005, r * 2.9)], M, 'glow', 6, False)


def yarn(k, M, r, mat):
    """A small ball of yarn, few triangles."""
    k.lathe([(.0005, -r), (r * .75, -r * .66), (r, 0), (r * .75, r * .66), (.0005, r)], M, mat, 8, False)
    for i in range(2): torus(k, r * .96, r * .13, M @ T(rx=.9 * i + .35, ry=1.2 * i), mat, 9, 3)


def shield(k, M, s, a, b, emblem=None):
    """A knight's shield, s wide, looking to -y: two colours side by side, a brass rim, an emblem in the middle."""
    half = [(0, .52), (.50, .60), (.50, .08), (.40, -.28), (.20, -.55), (0, -.70)]
    k.prism([(x * s * 1.10, z * s * 1.08) for x, z in half] + [(-x * s * 1.10, z * s * 1.08) for x, z in half[::-1][1:-1]], .05, M, 'brass')
    for t, m in ((-1, a), (1, b)): o = [(t * x * s * .96, z * s * .95) for x, z in half]; k.prism(o if t > 0 else o[::-1], .03, M @ T(0, -.022, 0), m)
    if emblem: emblem(M @ T(0, -.03, 0))


def banner(k, x, y, z, w, L, a, b, rz=0.0, emblem=None):
    """A long swallow-tailed banner on a rod; it hangs from (x, y, z)."""
    M = T(x, y, z, rz=rz); k.cyl(.022, w + .16, M @ T(-w / 2 - .08, 0, 0, ry=pi / 2), 'brass', 6)
    for t in (-1, 1): k.lathe([(.0005, -.04), (.036, -.01), (.036, .02), (.0005, .045)], M @ T(t * (w / 2 + .09), 0, 0, ry=pi / 2), 'brass', 6, False)
    n = 5; bend = lambda u: -.035 * sin(u * 5.2)
    for t, m in ((-1, a), (1, b)):
        vs = []
        for d in (0, .022):
            for i in range(n + 1):
                u = i / n; low = L * (1.0 if i == n else u)
                vs += [(0, bend(u) + d - .011, -(L * .80 if i == n else L * u)), (t * w / 2, bend(u) + d - .011, -low)]
        m2 = 2 * (n + 1); fs = []
        for i in range(n): a0 = 2 * i; fs += [(a0, a0 + 1, a0 + 3, a0 + 2), (m2 + a0, m2 + a0 + 2, m2 + a0 + 3, m2 + a0 + 1), (a0, a0 + 2, m2 + a0 + 2, m2 + a0), (a0 + 1, m2 + a0 + 1, m2 + a0 + 3, a0 + 3)]
        fs += [(0, m2, m2 + 1, 1), (2 * n, 2 * n + 1, m2 + 2 * n + 1, m2 + 2 * n)]
        k.add(m, vs, fs, [[(vs[q][0] * 1.3, vs[q][2] * 1.3) for q in f] for f in fs], M)
    if emblem: emblem(M @ T(0, -.02, -L * .36))


def gauge(k, M, r=.12, a=.6):
    """A dial, looking to -y."""
    X = M @ T(rx=pi / 2)
    k.lathe([(r * 1.02, -.03), (r * 1.08, .035), (r * .88, .055), (.0005, .05)], X, 'brass', 14, False); k.lathe([(r * .84, .030), (r * .84, .062), (.0005, .063)], X, 'plaster', 14, False)
    k.beam(X @ Vector((-.1 * r * sin(a), -.1 * r * cos(a), .060)), X @ Vector((r * .72 * sin(a), r * .72 * cos(a), .060)), .018, .012, 'dark', 0, (0, -1, 0))


def stud(k, M, r=.022): k.lathe([(r, 0), (r * .8, r * .6), (.0005, r * .8)], M, 'brass', 6, False)


# ------------------------------------------------------------------ the stall they all share
TOPZ = 2.72                                # the deck the machine stands on


def stall(k, dye, crest=None):
    """Two high posts at the back carry a small deck, the striped cloth runs from there over the front posts. Counter in front."""
    w, f, b = 1.48, -.72, .72
    for s in (-1, 1):
        for y, h in ((f, 2.18), (b, TOPZ - .10)): stone_foot(k, s * w, y); k.box((.17, .17, h - .10), T(s * w, y, .10 + (h - .10) / 2), ch=.035)
        k.beam((s * w, b, 2.52), (s * w, f, 2.10), .13, .13, out=(0, 0, 1)); k.beam((s * w, b - .02, 1.95), (s * w, b - .55, TOPZ - .16), .09, .09, out=(1, 0, 0)); k.box((.07, 2 * b - .10, .60), T(s * w, 0, .52), 'boards', .015)
        k.box((.10, 2 * b - .1, .10), T(s * w, 0, .86), ch=.02)
        k.beam((s * .96, f, 2.12), (s * (w - .04), f, 1.70), .085, .085, out=(0, -1, 0))
    for y, z in ((b, TOPZ - .14), (.10, TOPZ - .14)): k.box((2 * w + .30, .15, .15), T(0, y, z), ch=.03)
    for s in (-1, 1): k.box((.12, .80, .11), T(s * (w - .02), .42, TOPZ - .16), ch=.02)
    for i in range(3): k.box((2 * w + .36, .29, .06), T(0, .13 + i * .30, TOPZ - .045), 'boards', .015)
    k.box((2 * w + .12, .13, .13), T(0, f, 2.18), ch=.03)
    # back wall of boards to shoulder height, one shelf
    k.prism([(-w, .10), (w, .10), (w, 1.36), (-w, 1.36)], .07, T(0, b - .02), 'boards', 'up'); k.box((2 * w - .02, .12, .10), T(0, b, 1.39), ch=.02)
    k.box((2 * w - .16, .34, .055), T(0, b - .20, 1.30), 'boards', .014)
    # counter
    k.prism([(-w, .06), (w, .06), (w, .90), (-w, .90)], .06, T(0, f - .05), 'boards', 'up')
    for z in (.16, .82): k.box((2 * w - .16, .05, .11), T(0, f - .085, z), ch=.015)
    k.box((2 * w + .30, .64, .085), T(0, f - .02, .955), 'boards', .028, .006)
    shield(k, T(0, f - .125, .53), .42, dye, 'linen', crest)
    # cloth
    x0, x1, n = -1.72, 1.72, 9; q = (x1 - x0) / n
    path = [(.30, TOPZ - .025), (.12, TOPZ - .02), (-.02, TOPZ - .03), (-.36, 2.52), (-.72, 2.325), (-1.02, 2.20), (-1.34, 2.09)]
    for i in range(n): strip(k, x0 + i * q, x0 + (i + 1) * q, path, .035, (dye, 'linen')[i % 2])
    ye, ze = path[-1]
    for i in range(n):
        a = [(q * .5 * cos(t), -.08 - q * .40 * sin(t)) for t in (pi * j / 6 for j in range(7))]
        k.prism([(-q * .5, .035), *a[::-1], (q * .5, .035)], .032, T(x0 + (i + .5) * q, ye - .02, ze), (dye, 'linen')[i % 2])
    k.cyl(.032, x1 - x0 + .16, T(x0 - .08, ye + .05, ze - .03, ry=pi / 2), 'brass', 8)
    for s in (-1, 1):
        bar(k, [(s * 1.62, ye + .05, ze - .03), (s * 1.50, f - .06, 1.86)], .024); k.lathe([(.0005, -.05), (.05, -.02), (.05, .03), (.0005, .06)], T(s * 1.80, ye + .05, ze - .03, ry=pi / 2), 'brass', 7, False)
    # a lantern under the cloth, beside the middle
    k.plain((.02, .02, .16), T(-1.06, f, 2.05), 'iron'); S.hang_lantern(k, T(-1.06, f, 1.99) @ S.Matrix.Scale(.46, 4)); k.hook('bulb_a', (-1.06, f, 1.75))
    k.hook('serve', (0, -2.0, 0)); k.hook('light', (0, -1.7, 1.9))


def green(k, more=()):
    for x, y, s, b in ((-1.78, -.62, .34, 0), (1.80, -.50, .36, 1), (1.72, .92, .38, 0), (-1.74, .84, .36, 1), (.4, .98, .32, 0), *more): k.tuft(x, y, 0, s, 6, 'broad' if b else 'grass')
    k.flower(1.92, -.70, 0, .28, .06); k.flower(-1.90, .66, 0, .30, .06)


def tray(k, x, y, w, d, z=.98, tilt=.16):
    """A shallow box on the counter, leaning to the customer."""
    M = T(x, y, z + .05, rx=tilt); k.box((w, d, .03), M, 'boards', .008)
    for s in (-1, 1): k.box((w, .03, .09), M @ T(0, s * d / 2, .035), 'door', .008); k.box((.03, d, .09), M @ T(s * w / 2, 0, .035), 'door', .008)
    return M @ T(0, 0, .015)


# ------------------------------------------------------------------ the four stalls
def eggs():
    """An egg as big as a barrel in a brass egg cup; a clockwork spoon wheel taps it every now and then."""
    k = Kit(311, lean=0); k.light = True; stall(k, 'tape', lambda M: egg(k, M @ T(0, .02, -.13), .30, 'gold'))
    X = T(0, .46, TOPZ); k.lathe([(.36, 0), (.36, .05), (.16, .12), (.12, .22), (.20, .32), (.46, .48), (.52, .66), (.47, .66), (.40, .52), (.0005, .42)], X, 'brass', 16)
    k.lathe([(.50, .60), (.56, .64), (.46, .68)], X, 'softcopper', 16, False)
    E = X @ T(0, 0, .42, ry=.10); k.lathe([(r * 1.32, z * 1.32) for r, z in ((.0005, 0), (.24, .06), (.36, .22), (.385, .40), (.31, .66), (.17, .90), (.0005, 1.0))], E, 'plaster', 18, False)
    for i in range(10):                                                 # the crack, mended with a copper strap
        a, b = 2 * pi * i / 10, 2 * pi * (i + 1) / 10; h = lambda j: .80 + .07 * (j % 2); k.beam(E @ Vector((.422 * cos(a), .422 * sin(a), h(i))), E @ Vector((.422 * cos(b), .422 * sin(b), h(i + 1))), .06, .05, 'softcopper', 0, (cos(a), sin(a), 0))
    k.block((.22, .24, .30), T(-1.02, .46, TOPZ + .12)); k.box((.11, .11, .50), T(-1.02, .46, TOPZ + .42), 'timber', .02)
    k.moving('gear', (-1.02, .30, TOPZ + .62)); k.gear(.36, 11, .08, T(-1.02, .26, TOPZ + .62), 'softcopper'); still(k); k.cyl(.05, .30, T(-1.02, .46, TOPZ + .62, rx=pi / 2), 'steel', 8)
    k.pipe([(.44, .60, TOPZ), (.92, .60, TOPZ + .02), (.92, .60, TOPZ + .72)], .055, 'copper'); k.lathe([(.07, 0), (.13, .12), (.13, .16), (.07, .16)], T(.92, .60, TOPZ + .70), 'brass', 10); k.hook('steam', (.92, .60, TOPZ + .95)); gauge(k, T(.92, .545, TOPZ + .36), .12)
    for x in (-.74, .10):
        C = tray(k, x, -.74, .70, .44)
        k.box((.62, .36, .05), C @ T(0, 0, .012), 'straw', .015, .004)
        for i in range(4):
            for j in range(2): egg(k, C @ T(-.225 + i * .15, -.08 + j * .16, .03, rx=.10 * (i - 1), ry=.14 * (j * 2 - 1)), .17, 'gold' if (i, j, x) == (2, 0, .10) else 'plaster' if (i + j) % 3 else 'rosy')
    k.lathe([(.20, 0), (.24, .04), (.27, .16), (.29, .17), (.27, .20), (.0005, .15)], T(.94, -.74, .985), 'straw', 12)
    for i in range(5): a = i * 2 * pi / 5; egg(k, T(.94 + .12 * cos(a), -.74 + .12 * sin(a), 1.13, rx=.2 * sin(a), ry=.2 * cos(a)), .18, 'plaster')
    egg(k, T(.94, -.74, 1.20), .19, 'rosy')
    for x in (-.9, -.3, .35, 1.0): egg(k, T(x, .50, 1.318), .20, 'plaster' if x != .35 else 'rosy')
    green(k); return k


def milk():
    """A copper churn feeds the taps on the counter; the crank keeps the cream moving."""
    k = Kit(312, lean=0); k.light = True; stall(k, 'enamel', lambda M: milk_can(k, *(M @ Vector((0, .02, -.17))), .46))
    M = T(.12, .46, TOPZ)
    k.lathe([(.46, 0), (.50, .05), (.50, .74), (.43, .86), (.27, .98), (.25, 1.10), (.34, 1.16), (.34, 1.22), (.0005, 1.24)], M, 'steel', 18); k.lathe([(.14, 0), (.15, .04), (.06, .09), (.05, .15), (.0005, .19)], M @ T(0, 0, 1.22), 'brass', 12)
    for z in (.10, .40, .70): k.lathe([(.50, z - .035), (.525, z - .02), (.525, z + .02), (.50, z + .035)], M, 'softcopper', 18, False)
    for s in (-1, 1): bar(k, [M @ Vector((s * .27, 0, 1.06)), M @ Vector((s * .60, 0, .98)), M @ Vector((s * .62, 0, .72)), M @ Vector((s * .49, 0, .60))], .034, 'brass', 7)
    gauge(k, T(.12, -.055, TOPZ + .55), .15, -.7)
    k.block((.26, .28, .26), T(1.16, .46, TOPZ + .11)); k.cyl(.045, .62, T(.60, .46, TOPZ + .40, ry=pi / 2), 'steel', 8); k.box((.13, .15, .40), T(1.04, .46, TOPZ + .30), 'timber', .02)
    k.moving('handwheel', (1.22, .46, TOPZ + .40)); W = T(1.22, .46, TOPZ + .40, rz=pi / 2); k.wheel(.34, .07, W); k.lathe([(.03, 0), (.04, .16), (.0005, .17)], T(1.20, .46, TOPZ + .66, ry=pi / 2), 'door', 7); still(k)
    # pipe down behind the cloth, along the counter, three taps
    k.pipe([(-.38, .60, TOPZ + .22), (-1.24, .60, TOPZ + .22), (-1.24, .60, 1.60), (-1.24, -.46, 1.60), (-1.24, -.46, 1.30), (.30, -.46, 1.30)], .045, 'softcopper')
    k.box((.08, .08, .34), T(.32, -.46, 1.16), 'iron', .01)
    for x in (-.95, -.45, .05):
        k.pipe([(x, -.46, 1.30), (x, -.66, 1.30), (x, -.66, 1.21)], .026, 'brass', 7); k.lathe([(.055, 0), (.055, .02), (.0005, .025)], T(x, -.56, 1.36), 'comb', 8); k.cyl(.012, .06, T(x, -.56, 1.31), 'brass', 5)
        k.lathe([(.055, 0), (.075, .13), (.068, .13), (.050, .02), (.0005, .02)], T(x, -.68, .985), 'steel', 10); k.lathe([(.066, .105), (.0005, .107)], T(x, -.68, .985), 'fleece', 10, False)
    # cheese: a wheel with a slice out, and a small one on top of a cake stand
    C = T(.88, -.72, .985); k.lathe([(.27, 0), (.27, .03), (.0005, .035)], C, 'boards', 14)
    pie = [(0, 0)] + [(.215 * sin(a), .215 * cos(a)) for a in (-.35 + (2 * pi - .85) * i / 12 for i in range(13))]
    k.prism(pie, .15, C @ T(0, 0, .035, rx=pi / 2, rz=pi) @ T(0, -.15, 0), 'cheese'); k.lathe([(.12, 0), (.13, .03), (.13, .07), (.12, .10), (.0005, .10)], C @ T(-.02, .06, .135), 'comb', 12)
    for x in (-1.15, -.72, .92): milk_can(k, x, .52, 1.325, .52, x)
    k.lathe([(.16, 0), (.17, .02), (.17, .10), (.16, .12), (.0005, .12)], T(.10, .52, 1.325), 'cheese', 12); k.lathe([(.14, 0), (.15, .02), (.15, .08), (.0005, .09)], T(.10, .52, 1.445), 'cheese', 12)
    milk_can(k, 1.92, -.95, 0, .92, .5); milk_can(k, 2.18, -.45, 0, .74, 1.2)
    green(k); return k


def truffles():
    """The sniffer: a copper snout with ears that finds every truffle for miles, and tells by its bellows."""
    k = Kit(313, lean=0); k.light = True; stall(k, 'plum', lambda M: ([k.lathe([(.12, -.02), (.13, .04), (.11, .06), (.0005, .055)], M @ T(rx=pi / 2), 'pink', 14, False)], [k.lathe([(.024, .04), (.024, .065), (.0005, .066)], M @ T(t * .045, 0, 0, rx=pi / 2), 'dark', 7, False) for t in (-1, 1)]))
    c = Vector((0, .50, TOPZ + .64)); B = T(*c, rx=pi / 2)              # local z looks to the customer
    for s in (-1, 1): k.box((.13, .52, .34), T(s * .30, .52, TOPZ + .13), 'timber', .03)
    k.lathe([(.0005, -.44), (.30, -.40), (.52, -.24), (.58, .0), (.52, .20), (.36, .34), (.0005, .36)], B, 'rosy', 20, False)
    for z in (-.12, .12): k.lathe([(.565, z - .03), (.60, z - .02), (.60, z + .02), (.565, z + .03)], B, 'softcopper', 20, False)
    k.lathe([(.30, .30), (.27, .52), (.31, .56), (.35, .66), (.33, .72), (.0005, .73)], B @ T(0, -.06, 0) @ S.Matrix.Diagonal((1.12, .92, 1, 1)), 'softcopper', 18, False)
    for s in (-1, 1):
        k.lathe([(.075, .70), (.080, .745), (.055, .75), (.0005, .735)], B @ T(s * .125, -.06, 0) @ S.Matrix.Diagonal((1, 1.35, 1, 1)), 'dark', 10, False)
        E = B @ T(s * .30, .24, .27, ry=s * .55, rx=-.42); k.lathe([(.13, -.04), (.145, .04), (.11, .07), (.0005, .07)], E, 'brass', 14, False); k.lathe([(.100, .066), (.095, .082), (.0005, .088)], E, 'lit', 12, False); k.lathe([(.045, .084), (.0005, .100)], E @ T(0, -.015, 0), 'dark', 9, False)
        r = Vector((s * .34, .46, TOPZ + 1.08)); tip = r + Vector((s * .34, -.18, .16)); side = Vector((.0, .16, .05))
        from livestock import leaf
        leaf(k, 'rosy', r, tip - r, (s * .25, 1, .1), .48, .36, .035, .35, .14)
    tube(k, [c + Vector((0, .30, .05)) + Vector((.11 * cos(t), .05 + .035 * t, .11 * sin(t))) for t in (i * .75 for i in range(12))], [.036] * 11 + [.012], 'rosy', 7)
    k.moving('gear', (1.12, .32, TOPZ + .42)); k.gear(.30, 10, .07, T(1.12, .28, TOPZ + .42), 'brass'); still(k); k.box((.12, .12, .42), T(1.12, .50, TOPZ + .21), 'timber', .02); k.cyl(.04, .30, T(1.12, .52, TOPZ + .42, rx=pi / 2), 'steel', 8)
    k.pipe([(.50, .56, TOPZ + .42), (1.12, .56, TOPZ + .42)], .05, 'copper')
    k.lathe([(.17, 0), (.20, .04), (.13, .10), (.20, .16), (.13, .22), (.20, .28), (.17, .32), (.05, .35), (.05, .46)], T(-1.08, .48, TOPZ - .005), 'leather', 12); k.pipe([(-1.08, .48, TOPZ + .42), (-1.08, .48, TOPZ + .62), (-.52, .48, TOPZ + .62)], .045, 'brass'); k.hook('steam', (-1.08, .48, TOPZ + .85))
    # truffles in trays, brass scales in the middle, mushrooms
    for x in (-.86, .88):
        C = tray(k, x, -.74, .66, .44); k.box((.58, .36, .05), C @ T(0, 0, .012), 'soil', .015, .004)
        for i, (a, b, r) in enumerate(((-.19, -.07, .085), (.0, -.09, .070), (.18, -.06, .090), (-.10, .09, .080), (.10, .10, .090), (.0, .01, .075))): truffle(k, C @ T(a, b, .022 + .05 * (i == 5), rz=i), r)
    s = T(0, -.72, .985); k.lathe([(.16, 0), (.16, .03), (.05, .06), (.03, .10), (.03, .42), (.05, .44), (.0005, .50)], s, 'brass', 12); k.beam(s @ Vector((-.27, 0, .37)), s @ Vector((.27, 0, .43)), .035, .03, 'brass', .005)
    for t, h in ((-.26, .37), (.26, .43)):
        for a in (0, 2.1, 4.2): k.beam(s @ Vector((t, 0, h)), s @ Vector((t + .10 * cos(a), .10 * sin(a), h - .21)), .010, .010, 'iron', 0, (sin(a), -cos(a), .01))
        k.lathe([(.04, 0), (.12, .025), (.125, .035), (.0005, .012)], s @ T(t, 0, h - .235), 'brass', 12)
    truffle(k, s @ T(-.26, 0, .145), .07); k.lathe([(.035, 0), (.035, .06), (.0005, .07)], s @ T(.26, 0, .205), 'iron', 8)
    for x, h, r in ((-1.0, .16, .10), (-.80, .11, .07), (.62, .13, .09), (.98, .18, .12)): k.lathe([(r * .42, 0), (r * .34, h * .8)], T(x, .52, 1.318), 'linen', 8); k.lathe([(r * .34, -.005), (r, 0), (r * .92, r * .42), (r * .5, r * .75), (.0005, r * .84)], T(x, .52, 1.318 + h * .72), 'mud' if r > .08 else 'comb', 11)
    for x in (-.36, .16): k.lathe([(.075, 0), (.08, .02), (.08, .15), (.055, .19), (.055, .22), (.0005, .22)], T(x, .52, 1.318), 'softcopper', 10); k.lathe([(.062, 0), (.062, .04), (.0005, .045)], T(x, .52, 1.535), 'boards', 10)
    green(k); return k


def wool():
    """A ball of yarn with needles as long as spears; below it the reel that winds what you buy."""
    k = Kit(314, lean=0); k.light = True; stall(k, 'wool_teal', lambda M: yarn(k, M @ T(0, .0, .0), .12, 'wool_red'))
    r = .58; c = Vector((-.14, .50, TOPZ + .58)); X = T(*c)
    for a in (-.9, .9): k.box((.14, .62, .30), T(c.x + .42 * a, .50, TOPZ + .10, ry=-a * .35), 'timber', .03)
    k.lathe([(r * sin(pi * i / 9) + .0005, -r * cos(pi * i / 9)) for i in range(10)], X, 'wool_cream', 18, False)
    for i, (a, b, R) in enumerate(((.3, .1, .0), (.3, .1, .16), (.3, .1, -.16), (1.25, .7, .0), (1.25, .7, .17), (1.25, .7, -.17), (-.9, 1.1, .0), (-.9, 1.1, .16))): torus(k, math.sqrt(r * r - R * R) * 1.0, .040, X @ T(rx=a, ry=b) @ T(0, 0, R), 'wool_cream', 20, 5)
    for s, y in ((-1, -.18), (1, .10)):
        N = T(c.x, .50 + y, c.z + .05, ry=s * .74); k.lathe([(.0005, -1.02), (.026, -.80), (.032, .92)], N, 'brass', 8, False); ball(k, 'comb', N @ T(0, 0, .97), .085, 9)
    tube(k, [c + Vector(p) for p in ((.42, -.30, -.30), (.62, -.40, -.44), (.82, -.28, -.46), (.94, -.06, -.30), (1.14, -.02, -.10))], [.024] * 5, 'wool_cream', 5)
    q = T(1.12, .48, TOPZ - .005); k.lathe([(.22, 0), (.22, .05), (.05, .09), (.04, .14)], q, 'softcopper', 12); k.moving('spool', (1.12, .48, TOPZ + .12))
    k.lathe([(.05, .12), (.21, .12), (.22, .17), (.14, .20)], q, 'boards', 12, False); k.lathe([(.14, .19), (.17, .30), (.18, .42), (.17, .54), (.14, .64)], q, 'wool_cream', 12); k.lathe([(.14, .63), (.22, .66), (.21, .71), (.05, .72), (.045, .84), (.0005, .86)], q, 'boards', 12); still(k)
    # yarn by colour, folded blankets, a half finished sock on the rope
    W = ('wool_red', 'wool_teal', 'wool_gold', 'wool_cream')
    for t, x in enumerate((-.84, .06)):
        C = tray(k, x, -.74, .74, .46)
        for i in range(4):
            for j in range(2): yarn(k, C @ T(-.26 + i * .172, -.095 + j * .18, .085), .088, W[(i + j + t) % 4])
        if t == 0: yarn(k, C @ T(.0, .0, .195), .09, 'wool_gold')
    for i, m in enumerate(('wool_teal', 'linen', 'wool_red', 'wool_gold')): k.box((.48 - .02 * i, .40, .072), T(.92, -.73, 1.018 + i * .062, rz=.06 * (i % 2 * 2 - 1)), m, .025, .006)
    for i, x in enumerate((-1.14, -.86, -.58, -.02, .28, .86, 1.12)): yarn(k, T(x, .52, 1.425), .105, W[i % 4])
    at = pulled(k, (1.44, -.65, 1.98), (-1.44, -.65, 1.98), .05, .012, 'rope', 5)
    for t, m in ((.13, 'wool_red'), (.23, 'wool_gold'), (.33, 'wool_teal')):
        p = at(t); k.prism([(-.07, .02), (.07, .02), (.07, -.22), (.17, -.28), (.17, -.36), (-.02, -.37), (-.075, -.28)], .055, T(p.x, p.y - .027, p.z), m); k.box((.17, .075, .05), T(p.x, p.y, p.z), 'linen', .012)
    green(k); return k


# ------------------------------------------------------------------ Heart & Hinge, the kissing booth
def heart(s, n=28):
    out = []
    for i in range(n):
        t = 2 * pi * i / n; out.append((s * sin(t) ** 3, s * (13 * cos(t) - 5 * cos(2 * t) - 2 * cos(3 * t) - cos(4 * t)) / 16))
    return out


def curtain(k, x, s, z0, z1, y, mat='plum', w=.44):
    """Hanging in folds, gathered at two thirds by a golden cord. s: the side it is tied to."""
    rows, n = 7, 9; vs, fs, us = [], [], []; tie = z0 + (z1 - z0) * .40
    for j in range(rows):
        t = j / (rows - 1); z = z1 + (z0 - z1) * t; d = abs(z - tie) / (z1 - z0); wide = w * min(1, .42 + 1.35 * d)
        for i in range(n):
            u = i / (n - 1); vs.append((x + s * (.02 + wide * u) * -1, y - .045 * (i % 2) * (1 - .3 * t) - .02, z))
    m = len(vs); vs += [(a, b + .035, c) for a, b, c in vs]
    for j in range(rows - 1):
        for i in range(n - 1):
            a = j * n + i; q = (a, a + 1, a + n + 1, a + n); uv = [(vs[v][0] * 1.6, vs[v][2]) for v in q]
            fs += [q, tuple(v + m for v in q[::-1])]; us += [uv, uv[::-1]]
    rim = [i for i in range(n)] + [j * n + n - 1 for j in range(1, rows)] + [(rows - 1) * n + i for i in range(n - 2, -1, -1)] + [j * n for j in range(rows - 2, 0, -1)]
    for a, b in zip(rim, rim[1:] + rim[:1]): fs.append((a, b, b + m, a + m)); us.append([(vs[a][0], vs[a][2]), (vs[b][0], vs[b][2]), (vs[b][0] + .03, vs[b][2]), (vs[a][0] + .03, vs[a][2])])
    k.add(mat, vs, fs, us)
    cx = x - s * (.02 + w * .21); k.lathe([(w * .24, -.03), (w * .29, -.02), (w * .29, .02), (w * .24, .03), (w * .24, -.03)], T(cx, y - .02, tie) @ S.Matrix.Diagonal((1, .55, 1, 1)), 'tape', 12, False)


def kiss():
    """A big red heart, wound up like a clock. The needle shows how warm the kiss was."""
    k = Kit(321, lean=0); k.light = True; w, b = 1.62, .62
    k.box((3.5, 1.10, .14), T(0, .20, .05), 'block', .04, .01); k.box((3.36, .98, .06), T(0, .20, .145), 'boards', .015)
    for s in (-1, 1):
        for y, h in ((-.18, 2.62), (b, 2.62)): k.box((.18, .18, h), T(s * w, y, h / 2 + .06), ch=.04)
        k.box((.09, .70, 2.30), T(s * w, .22, 1.32), 'boards', .015); k.lathe([(.15, 0), (.15, .04), (.05, .10), (.09, .16), (.0005, .26)], T(s * w, -.18, 2.70), 'brass', 10)
        k.box((.14, .96, .14), T(s * w, .22, 2.60), ch=.03); curtain(k, s * (w - .08), s, .20, 2.44, -.20)
        for z in (.75, 1.55): stud(k, T(s * w, -.255, z, rx=pi / 2), .035)
    k.prism([(-w, .16), (w, .16), (w, 2.60), (-w, 2.60)], .08, T(0, b - .02), 'rosy')
    k.box((2 * w + .30, .17, .17), T(0, -.18, 2.60), ch=.035); k.box((2 * w + .20, .15, .15), T(0, b, 2.60), ch=.03)
    k.cyl(.028, 2 * w - .1, T(-w + .05, -.235, 2.44, ry=pi / 2), 'brass', 7)
    for s in (-1, 1): k.cyl(.025, .95, T(s * w, b, 2.62), 'brass', 6); k.lathe([(.04, 0), (.055, .04), (.0005, .10)], T(s * w, b, 3.55), 'gold', 7); k.prism([(0, 0), (s * .52, -.05), (s * .36, .10), (s * .52, .25), (0, .30)][::s], .022, T(s * w, b - .01, 3.24), 'plum')
    for s in (-1, 1): shield(k, T(s * (w + .0), -.31, 2.02), .26, 'comb', 'linen')
    # tiled coat over the box, open where the heart stands
    for t, z0 in ((-1, 0), (1, 0)): k.box((2 * w + .50, .74, .07), T(0, .22 + t * .29, 2.80, rx=-t * .42), 'roof', .02, .008)
    k.cyl(.05, 2 * w + .56, T(-w - .28, .22, 2.985, ry=pi / 2), 'softcopper', 8)
    # the counter in the shade: roses in a pot, a jar of peppermints
    k.box((1.9, .06, .66), T(0, .06, .50), 'boards', .015); k.box((2.10, .40, .07), T(0, .14, .87), 'boards', .02)
    for x in (-.93, .93): k.box((.10, .30, .72), T(x, .14, .50), ch=.02)
    k.prism([(a * .30, c * .30) for a, c in heart(1, 20)], .05, T(0, .005, .50), 'comb')
    v = T(-.55, .14, .89); k.lathe([(.07, 0), (.11, .06), (.10, .16), (.06, .22), (.08, .25), (.0005, .22)], v, 'softcopper', 12)
    for i in range(7): a = i * .9; q = v @ Vector((.11 * cos(a) * (i > 0), .11 * sin(a) * (i > 0), .42 + .07 * (i % 3))); bar(k, [v @ Vector((0, 0, .20)), q], .010, 'leaf', 4); k.lathe([(.0005, -.045), (.045, -.02), (.058, .02), (.036, .05), (.0005, .035)], T(*q), 'comb' if i % 3 else 'pink', 8, False)
    j = T(.52, .14, .89); k.lathe([(.10, 0), (.13, .03), (.13, .17), (.09, .22)], j, 'linen', 12); k.lathe([(.10, 0), (.10, .03), (.03, .05), (.0005, .08)], j @ T(0, 0, .205), 'brass', 10)
    for i in range(5): ball(k, 'comb' if i % 2 else 'fleece', T(.74 + .05 * (i % 3), .06 + .06 * (i // 3), .925), .038, 7)
    k.signboard(T(0, -.50, 2.64), 2.46, .42, 1, 'marketsign', 3)
    for s in (-1, 1): k.box((.09, .34, .09), T(s * 1.12, -.30, 2.47), 'timber', .02)
    # the heart on its pivot: brass rim, red coat, a dial in the middle and a row of lamps
    z, y = 3.92, .22; H = T(0, y, z)
    k.block((.40, .44, .22), T(0, y, 3.03)); k.cyl(.10, .30, T(0, y, 3.02), 'brass', 10)
    cast(k, [(a, c + z + .02) for a, c in heart(1.16)], y - .15, y + .19, 'brass', .04)
    cast(k, [(a, c + z + .04) for a, c in heart(1.00)], y - .23, y + .26, 'comb', .06)
    for i, (a, c) in enumerate(heart(1.085, 20)):
        if i != 10: bulb(k, T(a, y - .14, c + z + .025, rx=pi / 2), .040)
    M = T(0, y - .25, z + .10, rx=pi / 2); k.lathe([(.37, -.04), (.40, .02), (.36, .06), (.33, .03), (.0005, .03)], M, 'brass', 22, False); k.lathe([(.325, .025), (.0005, .036)], M, 'plaster', 22, False)
    for i in range(7): a = -1.2 + i * .4; k.beam(M @ Vector((.24 * sin(a), .24 * cos(a), .030)), M @ Vector((.30 * sin(a), .30 * cos(a), .030)), .022, .014, 'comb' if i > 4 else 'dark', 0, (0, -1, 0))
    k.prism([(-.025, -.05), (.025, -.05), (.008, .25), (-.008, .25)], .018, T(0, y - .310, z + .10, ry=.62), 'dark'); k.lathe([(.05, .03), (.05, .075), (.0005, .085)], M, 'brass', 10, False)
    k.moving('gear', (0, y + .36, z + .05)); k.gear(.46, 13, .07, T(0, y + .32, z + .05), 'softcopper'); still(k); k.cyl(.05, .20, T(0, y + .42, z + .05, rx=pi / 2), 'steel', 8)
    for s in (-1, 1):                                                   # two horns blow the news over the market
        bar(k, [(s * .72, .22, 2.94), (s * 1.16, .20, 3.10), (s * 1.34, .10, 3.36)], .045, 'brass', 8); d = Vector((s * .35, -.50, .55)).normalized(); q = d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); q.translation = Vector((s * 1.33, .11, 3.33))
        k.lathe([(.05, 0), (.07, .16), (.13, .30), (.25, .40), (.26, .42), (.23, .41), (.10, .28), (.0005, .12)], q, 'brass', 14, False)
    k.lathe([(.30, 0), (.42, .012), (.0005, .022)], T(0, -1.75, .004) @ S.Matrix.Diagonal((2.3, 1.15, 1, 1)), 'plum', 24)              # a round rug for two
    for s in (-1, 1):
        k.box((.30, .34, .30), T(s * 2.02, -.10, .16), 'boards', .02)
        for i in range(3): k.tuft(s * 2.02 + (i - 1) * .08, -.10, .30, .24, 5, 'broad'); k.flower(s * 2.02 + (i - 1) * .10, -.12 + .04 * i, .28, .24 + .05 * i, .055)
        k.hook('bulb_' + 'ab'[s > 0], (s * .85, y - .22, z + .45))
    for x, yy, h, bb in ((-1.98, .75, .36, 1), (1.95, .80, .34, 0), (-.5, .88, .30, 0), (.7, .90, .36, 1)): k.tuft(x, yy, 0, h, 6, 'broad' if bb else 'grass')
    k.hook('serve', (0, -2.3, 0)); k.hook('light', (0, -1.4, 2.3)); return k


# ------------------------------------------------------------------ Flash & Flywheel, the photo booth
def photo():
    """A painted island in a theatre frame, cloud and balloon on strings, a sun that is a gear; the camera stands opposite."""
    k = Kit(331, lean=0); k.light = True; w, h, y = 2.95, 2.92, .42
    for s in (-1, 1):
        stone_foot(k, s * w, y, .46); k.box((.22, .22, h), T(s * w, y, h / 2 + .06), ch=.045); k.beam((s * w, y + .08, 1.55), (s * w, y + .82, .02), .12, .12, out=(1, 0, 0)); k.block((.30, .30, .16), T(s * w, y + .84, .02))
        curtain(k, s * (w - .10), s, .12, h - .10, y - .12, 'comb', .62)
        k.lathe([(.17, 0), (.17, .04), (.06, .10), (.11, .18), (.0005, .30)], T(s * w, y, h + .05), 'brass', 10)
    k.box((2 * w + .44, .20, .20), T(0, y, h - .02), ch=.04); k.box((2 * w, .16, .16), T(0, y, .14), ch=.03)
    k.prism([(-w, .10), (w, .10), (w, h - .06), (-w, h - .06)], .06, T(0, y + .02), 'sky')
    top = lambda x, a, f, p, c: c + a * sin(f * x + p) + a * .4 * sin(2.3 * f * x + 1)
    def hill(c, a, f, p, yy, mat, x0=-w + .1, x1=w - .1, n=22):
        xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]; k.prism([(x0, .12), (x1, .12)] + [(x, top(x, a, f, p, c)) for x in xs[::-1]], .035, T(0, y + yy), mat)
    k.prism([(-1.9, .5), (.9, .5), (.35, 1.45), (.02, 1.86), (-.18, 2.10), (-.42, 2.02), (-.72, 1.62), (-1.25, 1.10)], .03, T(0, y - .04), 'cliff')          # the mountain, snow on top
    k.prism([(.02, 1.86), (-.18, 2.10), (-.42, 2.02), (-.56, 1.83), (-.36, 1.76), (-.24, 1.86), (-.12, 1.74)], .02, T(0, y - .062), 'fleece')
    hill(1.02, .15, 1.5, .4, -.075, 'frond'); hill(.70, .13, 1.9, 2.0, -.125, 'meadow'); hill(.36, .05, 5.2, 0, -.175, 'enamel'); hill(.24, .04, 6.1, 1.0, -.215, 'wool_teal')
    # painted tents of a tournament on the hill, pennants on top
    for px, pz, q, m in ((1.36, .84, 1.0, 'comb'), (.78, .80, .66, 'enamel'), (1.86, .74, .60, 'tape')):
        C = T(px, y - .136, pz) @ S.Matrix.Scale(q, 4)
        for i in range(5): u = -.25 + i * .10; k.prism([(u, -.22), (u + .10, -.22), ((u + .10) * .92, .14), (u * .92, .14)], .032, C, (m, 'linen')[i % 2])
        k.prism([(-.32, .13), (.32, .13), (.12, .32), (0, .52), (-.12, .32)], .036, C @ T(0, -.012), m); k.prism([(-.06, -.22), (.06, -.22), (0, .08)], .02, C @ T(0, -.014), 'dark')
        k.prism([(-.012, .48), (.012, .48), (.012, .70), (-.012, .70)], .02, C, 'brass'); k.prism([(-.01, .60), (.16, .65), (-.01, .70)], .02, C @ T(0, -.008), 'tape' if m != 'tape' else 'comb')
    # sun: a gear that turns; it hangs on the frame's beam
    k.moving('gear', (1.52, y - .10, 2.20)); k.gear(.40, 14, .05, T(1.52, y - .12, 2.20), 'gold', .60); k.lathe([(.26, -.05), (.26, -.012), (.0005, -.0)], T(1.52, y - .10, 2.20, rx=pi / 2) @ T(0, 0, .055), 'tape', 18, False); still(k); k.cyl(.04, .16, T(1.52, y + .03, 2.20, rx=pi / 2), 'brass', 8)
    # two clouds and a balloon on strings
    for cx, cz, s in ((-1.62, 2.28, 1.0), (.62, 2.46, .72)):
        o = [(-.42, 0), (.42, 0), (.46, .09), (.36, .19), (.24, .19), (.16, .32), (-.02, .36), (-.16, .26), (-.27, .27), (-.40, .18), (-.48, .08)]; k.prism([(a * s, c * s) for a, c in o], .04, T(cx, y - .20, cz), 'fleece')
        for t in (-.2, .2): k.beam((cx + t * s, y - .18, cz + .20 * s), (cx + t * s, y - .05, h - .05), .014, .014, 'rope', 0, (1, 0, 0))
    B = T(-.62, y - .24, 2.32); k.lathe([(.05, -.30), (.15, -.18), (.24, .0), (.22, .14), (.12, .23), (.0005, .26)], B @ S.Matrix.Diagonal((1, .45, 1, 1)), 'pumpkin', 14); pull_ribs(k, B, 14, .10); k.box((.13, .08, .10), B @ T(0, 0, -.43), 'boards', .01)
    for t in (-1, 1): k.beam(B @ Vector((t * .055, 0, -.40)), B @ Vector((t * .055, 0, -.27)), .012, .012, 'rope', 0, (1, 0, 0))
    k.beam((-.62, y - .24, 2.56), (-.62, y - .05, h - .05), .014, .014, 'rope', 0, (1, 0, 0))
    for s, m in ((-1, 'enamel'), (1, 'plum')): banner(k, s * (w + .46), y - .02, h - .25, .50, 1.55, m, 'tape', 0, lambda M: k.lathe([(.11, -.01), (.11, .02), (.0005, .025)], M @ T(rx=pi / 2), 'gold', 10, False)); k.box((.62, .09, .09), T(s * (w + .38), y + .06, h - .23), ch=.015)
    # name, lamps over the stage, a rug to stand on
    for s in (-1, 1): k.box((.12, .12, .62), T(s * 1.15, y, h + .30), ch=.02)
    k.signboard(T(0, y - .12, h + .42, rx=-.05), 3.0, .52, 2, 'marketsign', 3)
    for i in range(9): bulb(k, T(-2.4 + i * .6, y - .11, h - .02, rx=pi / 2 + .5), .055)
    k.hook('bulb_a', (-1.2, y - .3, h)); k.hook('bulb_b', (1.2, y - .3, h))
    k.box((5.0, 1.55, .022), T(0, -.88, .010), 'plum', .008, 0); k.box((4.7, 1.27, .012), T(0, -.88, .022), 'linen', .004, 0); k.box((4.5, 1.09, .012), T(0, -.88, .029), 'plum', .004, 0)
    for x, yy, s, b in ((-3.3, .2, .38, 1), (3.32, .25, .36, 0), (3.2, .8, .40, 1), (-3.25, .9, .34, 0), (.4, .85, .34, 0)): k.tuft(x, yy, 0, s, 6, 'broad' if b else 'grass')
    # the camera
    c = Vector((0, -5.30, 1.50)); k.moving('camera', (0, -5.30, 0)); O = T(*c)
    for a in (-2.35, -.79, pi / 2): k.beam(c + Vector((.08 * cos(a), .08 * sin(a) - .05, -.24)), (.46 * cos(a), -5.35 + .46 * sin(a), 0), .075, .06, 'boards', .012, (-sin(a), cos(a), 0))
    k.lathe([(.14, 0), (.17, .03), (.12, .07)], O @ T(0, -.05, -.29), 'brass', 12); k.box((.44, .80, .07), O @ T(0, 0, -.205), 'door', .012)
    k.box((.50, .24, .46), O @ T(0, -.26, .02), 'door', .025); k.box((.34, .10, .34), O @ T(0, .30, .02), 'door', .02)
    for i in range(6): t = i / 5; q = .42 - .13 * t; k.box((q, .085, q), O @ T(0, -.12 + .36 * t, .02), 'leather', .012, 0)
    L = O @ T(0, .34, .02, rx=-pi / 2); k.lathe([(.115, 0), (.115, .10), (.14, .11), (.14, .20), (.115, .20), (.10, .12), (.0005, .12)], L, 'brass', 16, False); k.lathe([(.098, .10), (.06, .155), (.0005, .17)], L, 'dark', 14, False)
    for s in (-1, 1): k.box((.03, .03, .50), O @ T(s * .235, -.14, .02), 'brass', .004); k.lathe([(.05, 0), (.05, .03), (.0005, .035)], O @ T(s * .24, -.26, .02, ry=s * pi / 2), 'brass', 8)
    curtain(k, .25, 1, 1.02, 1.79, -5.70, 'plum', .50); k.box((.56, .10, .05), O @ T(0, -.40, .275), 'plum', .015)
    bar(k, [O @ Vector((.25, -.26, .10)), O @ Vector((.42, -.26, .20)), O @ Vector((.42, -.26, .72))], .018, 'iron', 6); k.lathe([(.05, 0), (.09, .04), (.24, .12), (.25, .15), (.10, .10), (.0005, .09)], O @ T(.42, -.26, .70, rx=-.8), 'steel', 14); k.lathe([(.07, .08), (.08, .15), (.0005, .19)], O @ T(.42, -.26, .70, rx=-.8), 'glow', 9)
    still(k); k.hook('serve', (0, -2.6, 0)); k.hook('light', (0, -2.4, 2.8)); return k


# ------------------------------------------------------------------ the Ferris wheel
AXLE, REACH, COUNT = 6.0, 4.2, 8


def gondola(k, name, p, dye):
    """A pumpkin with its lid lifted on four brass bars; it hangs from its stem. Two sit side by side and look to the front."""
    k.moving(name, p); M = T(*p); n = 16; O = M @ S.Matrix.Diagonal((1, .72, 1, 1))
    k.lathe([(.18, -1.47), (.52, -1.42), (.76, -1.16), (.78, -.94), (.70, -.76), (.64, -.77), (.70, -.94), (.66, -1.14), (.50, -1.28), (.0005, -1.29)], O, 'pumpkin', n); pull_ribs(k, M, n, .07)
    k.lathe([(.655, -.80), (.70, -.77), (.70, -.72), (.655, -.70), (.62, -.76)], O, 'brass', n, False)
    k.box((1.16, .30, .055), M @ T(0, .16, -1.04), dye, .02, 0); k.box((1.10, .06, .26), M @ T(0, .33, -.92), dye, .025, 0)
    for s in (-1, 1):
        for t in (-1, 1): k.cyl(.020, .68, M @ T(s * .56, t * .29, -.74), 'brass', 5)
    k.lathe([(.68, -.10), (.72, -.06), (.62, .06), (.36, .16), (.12, .17)], O, 'pumpkin', n); pull_ribs(k, M, n, .07)
    tube(k, [M @ Vector(q) for q in ((0, 0, .14), (.01, 0, .25), (.09, .0, .37))], [.085, .055, .06], 'frond', 6)
    k.cyl(.045, 1.36, M @ T(0, .68, 0, rx=pi / 2), 'steel', 7)
    for s in (-1, 1): k.lathe([(.09, 0), (.09, .04), (.0005, .05)], M @ T(0, s * .60, 0, rx=-s * pi / 2), 'brass', 8)
    bulb(k, M @ T(0, 0, -.07, rx=pi), .042); shield(k, M @ T(0, -.575, -1.03), .30, dye, 'linen'); still(k)


def wheel():
    """Two spoked rims with lamps, a sunflower of brass on the hub, two trestles, and a boiler that pulls the belt."""
    k = Kit(341, lean=0); k.light = True; r = k.rnd; C = Vector((0, 0, AXLE)); at = lambda a, q, y: Vector((q * sin(a), y, AXLE - q * cos(a)))
    k.moving('wheel', C); X = T(0, 0, AXLE, rx=pi / 2)
    for s in (-1, 1):
        y = s * .66
        k.lathe([(REACH - .10, -.045), (REACH + .07, -.045), (REACH + .07, .045), (REACH - .10, .045), (REACH - .10, -.045)], T(0, y, AXLE, rx=pi / 2), 'paint', 40, False)
        k.lathe([(2.02, -.035), (2.14, -.035), (2.14, .035), (2.02, .035), (2.02, -.035)], T(0, y, AXLE, rx=pi / 2), 'softcopper', 32, False)
        for i in range(COUNT):
            a = 2 * pi * i / COUNT; b = a + pi / COUNT
            k.beam(at(a, .34, y), at(a, REACH - .03, y), .125, .085, 'timber', .02, (0, -1, 0)); k.lathe([(.17, -.055), (.17, .055)], T(*at(a, REACH, y), rx=pi / 2), 'softcopper', 10); stud(k, T(*at(a, REACH, y + s * .045), rx=-s * pi / 2), .05)
            for t in (-1, 1): k.beam(at(a, 2.08, y), at(a + t * pi / COUNT, REACH - .06, y), .055, .045, 'boards', 0, (0, -1, 0))
            if s < 0:
                for t in (0, .25, .5, .75): bulb(k, T(*at(a + (t + .125) * 2 * pi / COUNT, REACH - .01, y - .030), rx=pi / 2), .062)
        k.lathe([(.42, -.06), (.46, -.03), (.46, .03), (.42, .06)], T(0, y, AXLE, rx=pi / 2), 'brass', 18)
    for i in range(COUNT): k.cyl(.040, 1.46, T(*at(2 * pi * (i + .5) / COUNT, REACH - .02, .73), rx=pi / 2), 'brass', 6)
    # sunflower on the front of the hub
    F = T(0, -.98, AXLE, rx=pi / 2)
    for q, n, L, off, m in ((.33, 12, .52, 0, 'tape'), (.30, 12, .42, .5, 'gold')):
        for i in range(n):
            a = 2 * pi * (i + off) / n; P = F @ T(rz=a) @ T(q, 0, .02 + .03 * (off > 0), ry=-.22); w = .105
            k.add(m, [P @ Vector(v) for v in ((0, -w * .6, 0), (L * .5, -w, .03), (L, 0, 0), (L * .5, w, .03), (0, w * .6, 0), (0, -w * .6, .03), (L * .5, -w, .06), (L * .97, 0, .03), (L * .5, w, .06), (0, w * .6, .03))],
                  [(0, 4, 3, 2, 1), (5, 6, 7, 8, 9), (0, 1, 6, 5), (1, 2, 7, 6), (2, 3, 8, 7), (3, 4, 9, 8), (4, 0, 5, 9)], [[(.3 + .1 * t, .4) for t in range(5)]] * 2 + [[(.3, .3), (.5, .3), (.5, .33), (.3, .33)]] * 5)
    k.lathe([(.36, -.05), (.38, .06), (.30, .13), (.0005, .17)], F, 'mud', 18, False); k.lathe([(.37, .03), (.41, .05), (.39, .10), (.34, .10)], F, 'softcopper', 18, False)
    for i in range(9): q = .10 + .022 * i; k.lathe([(.028, 0), (.020, .03), (.0005, .035)], F @ T(q * cos(i * 2.4), q * sin(i * 2.4), .135 - .22 * q * q), 'brass', 5, False)
    k.cyl(.15, 2.70, T(0, 1.55, AXLE, rx=pi / 2), 'steel', 12)
    M = T(0, 1.52, AXLE, rx=pi / 2); k.lathe([(.50, -.02), (.56, 0), (.50, .04), (.50, .10), (.56, .14), (.50, .16)], M, 'softcopper', 18)                       # pulley
    still(k)
    # trestles, inside of each leg pair the wheel turns free
    for s in (-1, 1):
        y = s * 1.12
        for t in (-1, 1):
            foot = Vector((t * 2.75, s * 1.36, .22)); head = Vector((t * .13, y, AXLE + .05)); k.beam(foot, head, .26, .22, 'timber', .045, (0, -1, 0)); k.block((.86, .80, .36), T(foot.x, foot.y, .06)); k.block((.64, .58, .34), T(foot.x - t * .03, foot.y, .38)); p = foot.lerp(head, .095); k.box((.36, .32, .16), T(p.x, p.y, p.z, ry=-t * .42), 'iron', .02)
        on = lambda u, t: Vector((t * 2.75, s * 1.36, .22)).lerp(Vector((t * .13, y, AXLE + .05)), u)
        for u in (.30, .66): k.beam(on(u, -1), on(u, 1), .15, .13, 'timber', .03, (0, -1, 0)) if s > 0 or u > .5 else None
        k.box((.62, .26, .52), T(0, y, AXLE + .02), 'timber', .06); k.lathe([(.24, -.17), (.27, -.15), (.27, .15), (.24, .17)], T(0, y, AXLE, rx=pi / 2), 'brass', 14)
    for t in (-1, 1): k.beam((t * 2.36, -1.30, .95), (t * 2.36, 1.30, .95), .13, .13, 'timber', .03, (0, 0, 1))
    for t, a, b in ((-1, 'plum', 'tape'), (1, 'comb', 'linen')): banner(k, t * 1.14, -1.335, 3.72, .56, 1.75, a, b, 0, lambda M: k.gear(.13, 8, .03, M @ T(0, -.03, 0), 'gold'))
    shield(k, T(0, -1.285, 4.02), .62, 'enamel', 'tape', lambda M: pumpkin(k, M @ T(0, .02, -.16), .19))
    # engine behind: boiler, pulley and belt
    k.moving('gear', (0, 1.70, .86)); k.lathe([(.36, -.05), (.46, -.05), (.42, 0), (.42, .06), (.46, .11), (.36, .11), (.36, -.05)], T(0, 1.73, .86, rx=pi / 2), 'softcopper', 18, False)
    for a in (0, pi / 2): k.box((.80, .05, .08), T(0, 1.70, .86, ry=a), 'brass', .01)
    still(k); k.cyl(.05, .62, T(0, 2.02, .86, rx=pi / 2), 'steel', 8); k.block((.36, .30, .78), T(0, 1.98, .36))
    for s in (-1, 1): k.beam((s * .43, 1.70, .90), (s * .515, 1.47, AXLE - .02), .085, .030, 'leather', 0, (1, 0, 0))
    boiler(k, 1.35, 2.05, .72, 1.25, .38, 'x'); k.pipe([(.98, 2.05, 1.05), (.98, 2.05, 1.36), (.30, 2.05, 1.36), (.30, 2.05, .95)], .05, 'copper'); k.box((.34, .30, .26), T(.30, 2.05, .86), 'brass', .03)
    k.pipe([(1.62, 2.05, 1.05), (1.62, 2.05, 2.20)], .10, 'iron', 9); k.lathe([(.11, 0), (.11, .04), (.20, .18), (.20, .24), (.11, .24)], T(1.62, 2.05, 2.17), 'softcopper', 10); k.hook('steam', (1.62, 2.05, 2.55)); gauge(k, T(1.28, 1.70, .80), .11, -.5)
    # the deck you step on from, two steps, a lever with a red knob, a lantern on each corner post
    for i in range(5): k.box((2.3, .235, .06), T(0, -1.88 + i * .245, .272), 'boards', .016)
    for x in (-1.0, 0, 1.0): k.box((.14, 1.15, .24), T(x, -1.40, .13), ch=.02)
    k.box((1.5, .34, .15), T(0, -2.20, .07), 'block', .04, .01)
    for s in (-1, 1):
        k.box((.13, .13, 1.25), T(s * 1.12, -1.92, .62), ch=.03); k.lathe([(.09, 0), (.09, .03), (.03, .07), (.05, .11), (.0005, .15)], T(s * 1.12, -1.92, 1.23), 'brass', 8); k.box((.11, .11, 1.05), T(s * 1.12, -.90, .52), ch=.025); k.beam((s * 1.12, -1.92, 1.02), (s * 1.12, -.90, .94), .075, .06, 'boards', .012, (1, 0, 0))
    k.box((.30, .26, .62), T(1.62, -1.72, .31), 'iron', .03); k.lathe([(.022, 0), (.022, .60)], T(1.62, -1.72, .60, ry=.35), 'steel', 6); ball(k, 'comb', T(1.62, -1.72, .60, ry=.35) @ T(0, 0, .62), .075, 9); gauge(k, T(1.62, -1.86, .42), .09, .3)
    for x, y, s, b in ((-3.2, -1.7, .42, 1), (3.25, -1.62, .38, 0), (-2.3, -1.85, .32, 0), (3.2, 1.75, .42, 1), (-3.1, 1.8, .40, 0), (-1.2, 1.6, .36, 1), (2.35, 2.2, .36, 0)): k.tuft(x, y, 0, s, 7, 'broad' if b else 'grass')
    for i in range(COUNT): gondola(k, f'gondola_{i + 1}', at(2 * pi * i / COUNT, REACH, 0), ('plum', 'enamel', 'tape', 'comb')[i % 4])
    k.hook('serve', (0, -2.7, 0)); k.hook('light', (0, -2.6, 3.0)); k.hook('bulb_a', (0, -1.1, AXLE)); return k


# ------------------------------------------------------------------ around the square
def arch():
    """The way in. On top sits the pumpkin that keeps the steam for the whole market."""
    k = Kit(351, lean=0); k.light = True; w, h = 2.45, 2.92
    for s in (-1, 1):
        k.box((.56, .56, 3.0), T(s * w, 0, 1.4), 'stone', .03); z = -.12       # two small towers of dressed stone with battlements
        for i in range(7): c = .74 - .02 * i; d = .43; [k.block((c * q, c * (1 - .0 * q), d - .015), T(s * w + o * c / 2, 0, z + d / 2, rz=0)) for q, o in (((.58, -.42), (.42, .58)) if i % 2 else ((.42, -.58), (.58, .42)))]; z += d
        k.box((.84, .84, .13), T(s * w, 0, z + .05), 'block', .035); z += .11
        for a in (-1, 1):
            for b in (-1, 1): k.block((.25, .25, .26), T(s * w + a * .28, b * .28, z + .12))
        k.lathe([(.05, 0), (.045, .95), (.08, 1.0), (.0005, 1.12)], T(s * w, 0, z), 'brass', 8); k.prism([(0, 0), (s * .72, -.04), (s * .50, .15), (s * .72, .34), (0, .38)][::s], .024, T(s * (w + .03), -.012, z + .56), 'comb')
        banner(k, s * w, -.46, 2.60, .50, 1.40, 'plum', 'tape', 0, lambda M: k.gear(.13, 8, .03, M @ T(0, -.03, 0), 'gold')); k.box((.09, .20, .09), T(s * w, -.38, 2.60), 'iron', .015)
        k.beam((s * (w - .30), 0, h - .85), (s * (w - 1.0), 0, h - .02), .15, .15, out=(0, -1, 0))
        k.box((.62, .11, .11), T(s * (w + .50), 0, h - .42), ch=.02); k.beam((s * (w + .28), 0, h - .92), (s * (w + .68), 0, h - .46), .08, .08, out=(0, -1, 0)); k.plain((.02, .02, .14), T(s * (w + .74), 0, h - .53), 'iron')
        S.hang_lantern(k, T(s * (w + .74), 0, h - .58) @ S.Matrix.Scale(.72, 4)); k.hook('bulb_' + 'ab'[s > 0], (s * (w + .74), 0, h - .94))
        k.ivy([(s * (w + .39), -.16, .05), (s * (w + .37), -.10, .85), (s * (w + .37), -.18, 1.5), (s * (w + .35), -.08, 2.1)], (s, 0, 0), .10, .15, .14)
        pumpkin(k, T(s * (w + .70), -.30, 0, rz=s), .27); pumpkin(k, T(s * (w + .38), -.62, 0, rz=2 * s), .19)
        k.tuft(s * (w + .92), .10, 0, .36, 6, 'broad'); k.tuft(s * (w + .10), .42, 0, .32, 6, 'grass')
    k.box((2 * w - .10, .24, .24), T(0, 0, h - .02), ch=.05); k.box((2 * w - .10, .20, .16), T(0, .02, h + .16), ch=.03); k.signboard(T(0, -.13, h + .53, rx=-.04), 3.7, .64, 0, 'marketsign', 3)
    for x in (-1.5, 1.5): k.box((.13, .13, .80), T(x, .02, h + .50), ch=.02)
    z = h + .90; k.box((1.5, .42, .10), T(0, .10, z), 'boards', .02); P = T(0, .12, z + .05); pumpkin(k, P, .46, stem=False)
    k.lathe([(.462, .285), (.485, .30), (.485, .36), (.462, .375)], P, 'iron', 16, False); k.lathe([(.12, .60), (.12, .72), (.20, .84), (.20, .90), (.12, .90), (.09, .84), (.0005, .74)], P, 'softcopper', 10, False); k.hook('steam', P @ Vector((0, 0, 1.0)))
    gauge(k, P @ T(0, -.47, .36), .15, .6)
    for s, name, r, n in ((-1, 'gear', .34, 11), (1, 'gear_b', .24, 8)):
        q = Vector((s * (.62 if s < 0 else .56), .0, z + (.40 if s < 0 else .32))); k.moving(name, q); k.gear(r, n, .07, T(q.x, -.035, q.z), 'brass' if s > 0 else 'softcopper'); still(k); k.cyl(.04, .20, T(q.x, .16, q.z, rx=pi / 2), 'steel', 7); k.box((.09, .10, q.z - z), T(q.x, .13, (q.z + z) / 2), 'iron', .01)
    bunting(k, (-w + .34, -.115, h - .11), (w - .34, -.115, h - .11), .34, 9, 0, .26)
    k.hook('serve', (0, -1.5, 0)); k.hook('light', (0, -1.2, 2.6)); return k


def lights():
    """The mast in the middle and six posts; flags and lamps on every rope."""
    k = Kit(352, lean=0); k.light = True; H = 4.55; P = 2.95
    k.block((.70, .70, .40), T(0, 0, .12)); k.block((.52, .52, .26), T(0, 0, .42)); k.lathe([(.15, .5), (.14, 1.2), (.12, 3.0), (.10, H)], T(), 'boards', 12)
    for i in range(16):                                                # a ribbon wound round the mast
        a, b = i * .75, (i + 1) * .75; q = lambda t, i: Vector((.142 * cos(t) * (1 - .018 * i), .142 * sin(t) * (1 - .018 * i), .75 + i * .215)); k.beam(q(a, i), q(b, i + 1), .085, .02, 'plum', 0, (cos((a + b) / 2), sin((a + b) / 2), 0))
    k.lathe([(.12, 0), (.24, .04), (.24, .12), (.12, .16)], T(0, 0, H - .16), 'softcopper', 14)
    for i in range(6): a = i * pi / 3 + pi / 6; stud(k, T(.23 * cos(a), .23 * sin(a), H - .08, rz=a, ry=pi / 2), .04)
    k.lathe([(.05, 0), (.05, .22), (.16, .28), (.20, .42), (.14, .55), (.0005, .60)], T(0, 0, H), 'brass', 12); k.moving('vane', (0, 0, H + .60)); k.cyl(.020, .62, T(0, 0, H + .56), 'iron', 6)
    k.prism([(.0, 0), (.62, .13), (.44, .20), (.62, .30), (0, .38)], .02, T(.01, -.01, H + .76), 'comb'); still(k)
    ends = [(s * 5, y) for s in (-1, 1) for y in (-6, 0, 6)]
    for i, (x, y) in enumerate(ends):
        stone_foot(k, x, y, .36); k.box((.15, .15, P - .1), T(x, y, P / 2 + .05), ch=.03); k.lathe([(.11, 0), (.12, .03), (.05, .08), (.075, .14), (.0005, .22)], T(x, y, P - .012), 'brass', 8)
        n = 8 if abs(y) > 1 else 6; bunting(k, (x * .02, y * .02, H - .10), (x, y, P - .10), .62 if abs(y) > 1 else .42, n, n - 1, .30, i)
        k.lathe([(.09, 0), (.105, .02), (.105, .09), (.09, .11)], T(x, y, P - .17), 'softcopper', 8); banner(k, x, y - .085, P - .42, .42, 1.15, FLAGS[i % 5], 'linen' if i % 5 != 2 else 'comb'); k.tuft(x + .25 * (1 if x > 0 else -1), y + .14, 0, .30, 6, 'grass')
    for s in (-1, 1):
        for a, b in ((-6, 0), (0, 6)): bunting(k, (s * 5, a, P - .12), (s * 5, b, P - .12), .40, 8, 0, .27, 2)
    k.hook('serve', (0, -1.4, 0)); k.hook('light', (0, -1, 3)); k.hook('bulb_a', (-2.5, -3, 3.2)); k.hook('bulb_b', (2.5, 3, 3.2)); k.hook('bulb_c', (-2.5, 3, 3.2)); k.hook('bulb_d', (2.5, -3, 3.2)); return k


def cart():
    """A steam barrow full of vegetables."""
    k = Kit(353, lean=0); k.light = True; z = .66
    k.box((1.9, .10, .12), T(0, -.34, z - .07), ch=.02); k.box((1.9, .10, .12), T(0, .34, z - .07), ch=.02)
    for i in range(5): k.box((.36, .92, .05), T(-.74 + i * .37, 0, z), 'boards', .014)
    for s in (-1, 1): k.box((1.86, .05, .24), T(0, s * .45, z + .13), 'paint', .016); k.box((.05, .86, .24), T(s * .92, 0, z + .13), 'paint', .016)
    for s in (-1, 1): M = T(.10, s * .56, .44, rz=pi / 2); k.lathe([(.35, -.04), (.43, -.04), (.43, .04), (.35, .04), (.35, -.04)], M @ T(ry=pi / 2), 'timber', 18, False); k.lathe([(.42, -.045), (.445, -.045), (.445, .045), (.42, .045)], M @ T(ry=pi / 2), 'iron', 18, False); [k.box((.05, .76, .06), M @ T(rx=i * pi / 4), 'boards', .01) for i in range(4)]; k.lathe([(.08, -.07), (.08, .07), (.0005, .09)], M @ T(ry=pi / 2), 'softcopper', 10)
    k.cyl(.04, 1.10, T(.10, .55, .44, rx=pi / 2), 'iron', 7); k.box((.12, .70, .20), T(.10, 0, .54), ch=.02)
    for s in (-1, 1): k.beam((-.90, s * .34, z - .06), (-1.62, s * .30, z + .16), .075, .07, 'boards', .015, (0, 0, 1)); k.box((.09, .09, .62), T(-.80, s * .34, .31), ch=.02)
    k.cyl(.035, .74, T(-1.60, .37, z + .155, rx=pi / 2), 'leather', 7)
    k.box((1.76, .82, .16), T(0, 0, z + .10), 'straw', .03, .02)
    pumpkin(k, T(-.60, -.12, z + .14, rz=1), .27); pumpkin(k, T(-.30, .24, z + .14, rz=2), .20)
    for x, y in ((-.05, -.20), (.20, .14), (.28, -.24)):
        for n, L, w, c, d in ((7, .21, .20, .20, .5), (6, .17, .17, .35, .2), (5, .12, .13, .5, .0)): rosette(k, x, y, z + .19 + (.21 - L) * .6, n, L, w, ('sprout', 'frond'), c, d, x * 9 + n)
        ball(k, 'sprout', T(x, y, z + .27), .085, 8)
    for i in range(9): ball(k, 'apple', T(.52 + .13 * (i % 3), -.26 + .17 * (i // 3), z + .22 + .03 * ((i * 5) % 3)), .075, 8)
    for i in range(5):
        c = T(.60 + .07 * i - .1, .30 + .02 * (i % 2), z + .22, rx=-1.2, rz=.2 * i); k.lathe([(.0005, -.20), (.02, -.12), (.045, .06), (.03, .10), (.0005, .11)], c, 'carrot', 7, False); k.tuft(*(c @ Vector((0, 0, .08))), .16, 1, 'grass')
    # parasol on a brass pole
    k.cyl(.028, 2.04, T(-.12, .05, z), 'brass', 7); n, R = 10, 1.12; A = T(-.12, .05, z + 1.72, ry=.10)
    for i in range(n):
        a, b = 2 * pi * i / n, 2 * pi * (i + 1) / n; p = lambda q, t, zz: (q * cos(t), q * sin(t), zz); m = ('pumpkin', 'linen')[i % 2]; up = [(0, 0, .30), p(.55, a, .20), p(.55, b, .20), p(R, a, -.06), p(R, b, -.06), p(R * .96, (a + b) / 2, -.17)]; lo = [(x, y, q - .025) for x, y, q in up]
        fs = [(0, 1, 2), (1, 3, 4, 2), (3, 5, 4), (6, 8, 7), (7, 8, 10, 9), (9, 10, 11), (0, 6, 7, 1), (1, 7, 9, 3), (3, 9, 11, 5), (5, 11, 10, 4), (4, 10, 8, 2), (2, 8, 6, 0)]
        k.add('linen' if m == 'linen' else 'tape', up + lo, fs, [[((up + lo)[t][0], (up + lo)[t][1]) for t in f] for f in fs], A)
    k.lathe([(.04, .28), (.07, .31), (.04, .36), (.0005, .42)], A, 'brass', 8)
    k.tuft(1.15, .42, 0, .32, 6, 'grass'); k.hook('serve', (0, -1.6, 0)); k.hook('light', (0, -1, 2)); return k


def harvest():
    """Straw bales to sit on, pumpkins, and a scarecrow that was a robot once."""
    k = Kit(354, lean=0); k.light = True
    bale(k, -.62, .10, 0, .10); bale(k, .52, .14, 0, -.08); bale(k, -.08, .24, .50, .05)
    pumpkin(k, T(-1.12, -.42, 0, rz=1), .30); pumpkin(k, T(-.70, -.52, 0, rz=3), .20); pumpkin(k, T(1.24, -.28, 0, rz=2), .34); pumpkin(k, T(.52, .12, .50, rz=2), .20); pumpkin(k, T(.86, -.55, 0, rz=.3), .17)
    x, y = 0, .62; k.box((.11, .11, 2.05), T(x, y, 1.02), ch=.025); k.beam((x - .84, y, 1.52), (x + .84, y, 1.58), .085, .085, 'boards', .02)
    k.lathe([(.18, .98), (.29, 1.04), (.27, 1.36), (.20, 1.66), (.08, 1.72)], T(x, y, 0) @ S.Matrix.Diagonal((1.15, .75, 1, 1)), 'plum', 12); k.lathe([(.27, 1.10), (.30, 1.13), (.30, 1.19), (.27, 1.22)], T(x, y, 0) @ S.Matrix.Diagonal((1.15, .75, 1, 1)), 'leather', 12, False); k.box((.13, .04, .12), T(x, y - .235, 1.16), 'brass', .01)
    for s in (-1, 1):
        k.lathe([(.12, 0), (.095, .50), (.11, .52)], T(x + s * .22, y, 1.545, ry=s * pi / 2), 'plum', 9); [k.beam((x + s * .72, y, 1.55), (x + s * (.90 + .03 * (i % 2)), y + .07 * cos(i * 1.3), 1.55 + .08 * sin(i * 1.3)), .028, .022, 'straw', 0, (0, 0, 1)) for i in range(5)]
    N = T(x, y, 1.90, rx=.0); k.lathe([(.12, -.19), (.23, -.14), (.24, .12), (.18, .22), (.0005, .24)], N, 'softcopper', 14); k.lathe([(.243, -.02), (.255, 0), (.243, .02)], N, 'brass', 14, False)
    for s in (-1, 1): E = N @ T(s * .095, -.205, .05, rx=pi / 2); k.lathe([(.068, -.03), (.072, .035), (.0005, .03)], E, 'brass', 10, False); k.lathe([(.050, .03), (.045, .045), (.0005, .05)], E, 'lit', 9, False)
    for i in range(5): k.box((.028, .02, .06), N @ T(-.10 + .05 * i, -math.sqrt(.242 ** 2 - (.05 * i - .10) ** 2) + .002, -.085 + .012 * abs(i - 2)), 'dark', 0)
    k.lathe([(.40, .13), (.42, .15), (.24, .19), (.21, .33), (.12, .40), (.0005, .41)], N @ T(ry=.09), 'straw', 16); k.lathe([(.243, .185), (.250, .20), (.232, .255), (.222, .26)], N @ T(ry=.09), 'comb', 14, False)
    pitchfork(k, (.95, .46, 0), (.80, .56, 1.75))
    for a, b, h, q in ((-1.5, .1, .36, 1), (1.6, .12, .34, 0), (-.2, .78, .36, 0), (.0, -.42, .26, 0)): k.tuft(a, b, 0, h, 6, 'broad' if q else 'grass')
    k.flower(-1.42, -.25, 0, .28, .06); k.hook('serve', (0, -1.6, 0)); k.hook('light', (0, -1, 2)); return k


def table():
    """A barrel to lean on, three milking stools, a jug and cheese."""
    k = Kit(355, lean=0); k.light = True
    k.barrel(0, 0, 0, .36, .74); k.lathe([(.56, 0), (.58, .02), (.58, .06), (.56, .075), (.0005, .076)], T(0, 0, .735), 'boards', 16)
    for i, a in enumerate((-.5, 1.7, 3.7)):
        x, y = 1.02 * cos(a), 1.02 * sin(a); k.lathe([(.21, 0), (.22, .02), (.22, .06), (.20, .075), (.0005, .076)], T(x, y, .38), ('boards', 'plum', 'boards')[i], 12)
        for j in range(3): b = a + j * 2 * pi / 3; k.beam((x + .11 * cos(b), y + .11 * sin(b), .39), (x + .19 * cos(b), y + .19 * sin(b), 0), .055, .055, 'timber', .01, (-sin(b), cos(b), 0))
    t = .796; k.lathe([(.075, 0), (.10, .06), (.085, .16), (.06, .20), (.07, .25), (.055, .25), (.0005, .20)], T(.10, .14, t), 'softcopper', 12); bar(k, [(.16, .14, t + .20), (.25, .14, t + .18), (.24, .14, t + .09), (.19, .14, t + .06)], .013, 'brass', 5)
    k.lathe([(.17, 0), (.17, .02), (.0005, .025)], T(-.18, -.14, t), 'door', 12); k.prism([(0, 0), (.13, .03), (.13, .10), (0, .10)][::-1], .10, T(-.25, -.19, t + .02, rz=.4), 'cheese'); [ball(k, 'grape', T(-.10 + .035 * (i % 3), -.10 + .032 * (i // 3), t + .045 + .02 * (i % 2)), .026, 6) for i in range(7)]
    for x, y in ((.24, -.20), (-.06, .30)): k.lathe([(.05, 0), (.06, .12), (.052, .12), (.04, .02), (.0005, .02)], T(x, y, t), 'steel', 9)
    k.tuft(-.34, .42, 0, .26, 6, 'grass'); k.hook('serve', (0, -1.3, 0)); k.hook('light', (0, 0, 2)); return k


def knight():
    """A suit of armour that runs on steam. It guards the gate, never sleeps and leaks a little."""
    k = Kit(356, lean=0); k.light = True; k.block((.92, .84, .20), T(0, 0, .05)); z = .14
    for s in (-1, 1):
        k.lathe([(.12, 0), (.13, .05), (.10, .10), (.095, .34), (.115, .40), (.085, .46), (.12, .72), (.10, .80)], T(s * .15, .02, z), 'steel', 10); k.box((.17, .32, .11), T(s * .15, -.06, z + .05), 'steel', .035); k.lathe([(.02, .06), (.075, .06), (.05, .10), (.0005, .12)], T(s * .15, .0, z + .42, rx=pi / 2), 'brass', 8)
    k.lathe([(.30, 0), (.27, .10), (.20, .22)], T(0, .0, z + .62) @ S.Matrix.Diagonal((1, .78, 1, 1)), 'plum', 12); k.lathe([(.21, 0), (.215, .05), (.21, .07)], T(0, 0, z + .80) @ S.Matrix.Diagonal((1.05, .85, 1, 1)), 'leather', 12)
    k.lathe([(.20, 0), (.30, .16), (.33, .34), (.27, .50), (.12, .56)], T(0, 0, z + .84) @ S.Matrix.Diagonal((1.05, .86, 1, 1)), 'steel', 14)
    gauge(k, T(0, -.255, z + 1.10), .11, .7)
    for i in range(4): stud(k, T((-.17, .17, -.13, .13)[i], -.205 + .02 * (i > 1), z + (1.24, 1.24, .97, .97)[i], rx=pi / 2), .022)
    for s in (-1, 1): k.lathe([(.0005, .11), (.13, .07), (.19, -.02), (.175, -.07)], T(s * .36, 0, z + 1.30, ry=s * .35), 'softcopper', 12, False)
    # left hand on the shield, right hand on the lance
    tube(k, [(-.38, .0, z + 1.24), (-.50, -.06, z + .98), (-.42, -.24, z + .88)], [.085, .08, .07], 'steel', 8); shield(k, T(-.40, -.325, z + .92, rz=-.10), .50, 'plum', 'tape', lambda M: k.gear(.12, 8, .035, M @ T(0, -.03, 0), 'gold'))
    tube(k, [(.38, .0, z + 1.24), (.56, -.04, z + 1.02), (.58, -.16, z + 1.10)], [.085, .08, .07], 'steel', 8); ball(k, 'steel', T(.59, -.19, z + 1.12), .085, 9)
    k.lathe([(.030, 0), (.032, 2.69), (.026, 2.86)], T(.60, -.20, 0), 'boards', 8); k.lathe([(.024, 0), (.05, .01), (.075, .06), (.02, .35), (.0005, .41)], T(.60, -.20, 2.79), 'steel', 7, False)
    k.prism([(0, 0), (.66, -.03), (.46, .14), (.66, .31), (0, .36)], .022, T(.62, -.21, 2.42), 'comb')
    # helmet with a visor, lamp light behind the slits, a plume of steam
    H = T(0, -.01, z + 1.40); k.lathe([(.12, -.06), (.20, .0), (.215, .20), (.17, .34), (.0005, .40)], H, 'steel', 14); k.lathe([(.207, .125), (.222, .135), (.222, .215), (.207, .225)], H, 'lit', 14, False)
    k.prism([(-.21, .23), (.21, .23), (.13, .29), (-.13, .29)], .05, H @ T(0, -.225), 'brass')
    V = [(-.20, .13), (.20, .13), (.12, .0), (0, -.06), (-.12, .0)]; v = [(x, -.145 - .10 * (1 - abs(x) / .22), q) for x, q in V] + [(0, -.27, .13)] + [(x, -.05, q) for x, q in V]
    f = [(0, 4, 3, 5), (5, 3, 2, 1), (0, 6, 10, 4), (4, 10, 9, 3), (3, 9, 8, 2), (2, 8, 7, 1), (1, 7, 6, 0, 5), (6, 7, 8, 9, 10)]; k.add('steel', v, f, [[(v[t][0] + .5, v[t][2] + .5) for t in q] for q in f], H)
    for x in (-.14, -.07, .07, .14): k.box((.022, .05, .11), H @ T(x, -.205, .17), 'steel', .004)
    for x in (-.06, .06): k.box((.018, .02, .06), H @ T(x, -.232 + abs(x) * .4, .055, rz=x * 6), 'dark', 0)
    for s in (-1, 1): k.lathe([(.05, 0), (.05, .03), (.02, .05), (.0005, .055)], H @ T(s * .205, 0, .15, ry=s * pi / 2), 'brass', 9)
    for i in range(6): a = -.2 + i * .33; q = H @ Vector((0, .20 * sin(a) + .01, .23 + .20 * cos(a))); k.lathe([(.0005, -.05), (.055, .0), (.05, .10), (.0005, .17)], T(q.x, q.y, q.z, rx=-a - .1) @ S.Matrix.Diagonal((.62, 1, 1, 1)), 'comb', 7, False)
    # boiler on his back, key and chimney
    k.lathe([(.12, 0), (.17, .04), (.17, .42), (.12, .47), (.0005, .48)], T(0, .34, z + .84), 'softcopper', 12); k.lathe([(.17, .20), (.185, .215), (.185, .255), (.17, .27)], T(0, .34, z + .84), 'brass', 12, False); k.pipe([(.08, .40, z + 1.26), (.08, .40, z + 1.78)], .045, 'iron', 7); k.lathe([(.05, 0), (.09, .07), (.09, .10), (.05, .10)], T(.08, .40, z + 1.76), 'brass', 9); k.hook('steam', (.08, .40, z + 1.95))
    k.tuft(-.52, .34, 0, .28, 6, 'grass'); k.tuft(.55, .30, 0, .30, 6, 'broad'); k.hook('serve', (0, -1.3, 0)); k.hook('light', (0, -1, 2)); return k


def spit():
    """Soup for everyone: a cauldron over the fire, and a clockwork that turns the sausages."""
    k = Kit(357, lean=0); k.light = True
    for i in range(9): a = 2 * pi * i / 9; k.block((.30, .24, .24), T(.62 * cos(a), .62 * sin(a), .06, rz=a))
    k.lathe([(.55, 0), (.55, .03), (.0005, .05)], T(), 'soil', 14)
    for i in range(5): a = i * 1.26; k.log((.40 * cos(a), .40 * sin(a), .07), (.05 * cos(a), .05 * sin(a), .30), .06)
    for i, (x, y, h) in enumerate(((0, 0, .46), (.15, .08, .32), (-.14, .06, .34), (.02, -.15, .30), (-.05, .16, .26))): k.lathe([(.05, .06), (.10, .16), (.06, h * .75), (.0005, h)], T(x, y, .02, rz=i), 'glow', 5, False)
    for i in range(3): a = i * 2 * pi / 3 + pi / 2; k.beam((.84 * cos(a), .84 * sin(a), 0), (-.06 * cos(a), -.06 * sin(a), 2.02), .075, .075, 'timber', .015, (-sin(a), cos(a), 0))
    k.lathe([(.12, -.05), (.12, .05)], T(0, 0, 1.92), 'rope', 9); k.moving('swing', (0, 0, 1.88))
    for i in range(4): torus(k, .045, .013, T(0, 0, 1.82 - i * .075, rx=pi / 2, rz=(i % 2) * pi / 2), 'iron', 8, 4)
    bar(k, [(-.33, 0, 1.03), (-.28, 0, 1.30), (0, 0, 1.55), (.28, 0, 1.30), (.33, 0, 1.03)], .018)
    k.lathe([(.0005, .60), (.22, .63), (.37, .78), (.36, .94), (.30, 1.02), (.36, 1.06), (.36, 1.09), (.29, 1.08), (.29, .99), (.0005, .985)], T(), 'iron', 16, False); k.lathe([(.29, .99), (.29, 1.0), (.0005, 1.01)], T(), 'pumpkin', 14, False)
    for x, y, m in ((.10, .05, 'carrot'), (-.12, .08, 'sprout'), (.02, -.14, 'carrot'), (-.09, -.08, 'mud')): ball(k, m, T(x, y, 1.012), .045, 7)
    k.lathe([(.016, 0), (.016, .55), (.0005, .56)], T(.10, .10, .95, ry=.50, rx=-.3), 'boards', 6); still(k)
    # the sausage turner beside it
    k.box((.13, .13, 1.05), T(1.12, -.20, .50), ch=.02); k.block((.30, .30, .16), T(1.12, -.20, .03)); k.box((.24, .22, .26), T(1.12, -.20, 1.08), 'brass', .03); k.lathe([(.10, 0), (.10, .06), (.03, .09), (.03, .16), (.06, .17), (.0005, .21)], T(1.12, -.20, 1.20), 'softcopper', 10)
    k.moving('gear', (1.12, -.36, 1.08)); k.gear(.19, 9, .05, T(1.12, -.362, 1.08), 'softcopper'); still(k)
    k.cyl(.014, .74, T(.40, -.20, 1.09, ry=pi / 2) @ T(0, 0, 0), 'steel', 6)
    k.lathe([(.24, 0), (.26, .02), (.26, .30), (.24, .32), (.0005, .32)], T(-1.12, .10, 0), 'boards', 12); k.lathe([(.262, .10), (.272, .12), (.272, .17), (.262, .19)], T(-1.12, .10, 0), 'iron', 12, False)
    for i in range(3): k.lathe([(.09, 0), (.13, .055), (.12, .055), (.0005, .015)], T(-1.12, .10, .315 + i * .028), 'boards', 10)
    k.tuft(-.80, .55, 0, .28, 6, 'grass'); k.tuft(.92, .42, 0, .30, 6, 'broad'); k.hook('serve', (0, -1.6, 0)); k.hook('light', (0, 0, .7)); k.hook('bulb_a', (0, 0, .35)); k.hook('steam', (0, 0, 1.25)); return k


BUILD = {'market_eggs': eggs, 'market_milk': milk, 'market_truffles': truffles, 'market_wool': wool, 'market_kiss': kiss, 'market_photo': photo, 'market_wheel': wheel,
         'market_arch': arch, 'market_lights': lights, 'market_cart': cart, 'market_harvest': harvest, 'market_table': table, 'market_knight': knight, 'market_spit': spit}
VIEWS = {'hero': (-28, 14, 10), 'front': (0, 8, 10), 'back': (155, 18, 10), 'top': (-20, 50, 11)}
FAR = {'market_wheel': 2.1, 'market_lights': 2.3, 'market_photo': 1.35, 'market_arch': 1.2, 'market_kiss': 1.05, 'market_table': .42, 'market_cart': .72, 'market_harvest': .62, 'market_knight': .62, 'market_spit': .60}
AIM = {'market_wheel': (0, 0, 5.2), 'market_lights': (0, 0, 2.2), 'market_photo': (0, -1.6, 1.6), 'market_kiss': (0, 0, 2.4), 'market_arch': (0, 0, 2.3), 'market_table': (0, 0, .5), 'market_cart': (0, 0, 1.2), 'market_harvest': (0, 0, 1.0), 'market_knight': (0, 0, 1.6), 'market_spit': (0, 0, .9)}


def plan():
    """The layout of site/marketplan.js, read with node so both always agree."""
    js = "import('./site/marketplan.js').then(m => console.log(JSON.stringify(m.THINGS)))"
    src = open(os.path.join(S.ROOT, 'site', 'marketplan.js')).read(); body = src[src.index('export const MARKET ='):].replace('export const', 'const'); body = body[:body.index('// A point in a thing')]
    return json.loads(subprocess.run(['node', '-e', body + '\nconsole.log(JSON.stringify(THINGS))'], capture_output=True, text=True, check=True).stdout)


def pack():
    """One sheet of baked shade and dirt for the whole market, in the order of SHEETS in site/shops.js. Run it after every --macro."""
    from PIL import Image
    src = open(os.path.join(S.ROOT, 'site', 'shops.js')).read(); names = re.findall(r"'(market_\w+)'", src[src.index('const SHEETS ='):].split('\n')[0]); out = Image.new('RGB', (2048, 2048), (255, 0, 128))
    for i, n in enumerate(names): out.paste(Image.open(os.path.join(S.TEX, n + '_macro.png')).convert('RGB').resize((512, 512), Image.LANCZOS), (i % 4 * 512, i // 4 * 512))
    out.save(os.path.join(S.ROOT, 'site', 'assets', 'shops', 'market_macro.webp'), quality=82, method=6)
    for n in names:
        f = os.path.join(S.ROOT, 'site', 'assets', 'shops', n + '_macro.webp')          # the single sheets are not used in the game
        if os.path.exists(f): os.remove(f)


def sheet(path, view='hero', mode='library', size=(1600, 1000)):
    bpy = S.bpy; bpy.ops.wm.read_factory_settings(use_empty=True); mats = S.materials(mode)
    for t in plan():
        k = BUILD[t['model']](); S.settle(k); root = S.to_blender(k, t['model'], mats); root.location = (t['x'], t['y'], 0); root.rotation_euler.z = t['yaw']
    S.stage(mode == 'clay')
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -3, 0)); o = bpy.context.object; o.scale = (9, 15, .12); o.data.materials.append(mats['paving'])
    yaw, pitch, dist = {'hero': (-24, 24, 44), 'front': (0, 12, 44), 'top': (0, 75, 52), 'eye': (-12, 9, 24)}[view]
    S.shot(path, (0, 0, 2.0) if view != 'eye' else (0, -4, 1.8), yaw, pitch, dist, size, 46)


if __name__ == '__main__':
    if '--pack' in sys.argv: pack()
    elif '--sheet' in sys.argv: i = sys.argv.index('--sheet'); rest = sys.argv[i + 2:]; sheet(sys.argv[i + 1], next((r for r in rest if r in ('hero', 'front', 'top', 'eye')), 'hero'), 'clay' if 'clay' in rest else 'library')
    else:
        names = sys.argv[sys.argv.index('--only') + 1].split(',') if '--only' in sys.argv else list(BUILD)
        for n in names:                    # each from its own distance
            if '--only' in sys.argv: sys.argv[sys.argv.index('--only') + 1] = n
            else: sys.argv += ['--only', n]
            f = FAR.get(n, .80); main({n: BUILD[n]}, n, {}, {v: (a, b, d * f) for v, (a, b, d) in VIEWS.items()}, {n: AIM.get(n, (0, 0, 1.9))}, small=('market_table', 'market_knight', 'market_spit', 'market_cart', 'market_harvest'))
