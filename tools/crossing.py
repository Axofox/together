"""What takes you over the river and up the mountain: the bridge, the stones of the steps, and the lookout at the crater. Shop kit (tools/shops.py).

The bridge: an arch of old timber on tarred piles. The river turns a paddle wheel at its side, and the wheel sends gas through copper pipes
to the four lanterns. Front is -y (the southern bank), z = 0 is the ground at both ends, the water is WATER below it.
The lookout: a deck on stones with a brass telescope that somebody built far too big. You come in from -y.
The stones: three slabs, nodes stone_a to stone_c, laid by site/steps.js.
Same sizes in site/bridge.js (LENGTH, HALF, RISE) and site/steps.js (LOOKOUT).

Run: python3 tools/crossing.py [--macro --export] [--shots clay|paint] [--only bridge,lookout,stonestep]     (same flags as tools/shops.py)
"""
import os
import sys
from math import atan, cos, pi, radians, sin

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shops as S
from fishhut import line, rope, small_lantern
from quarry import chunk
from shops import Kit, T, Vector
from street import still

HALF, LENGTH, RISE = 1.35, 19.0, 1.05                          # half the width of the walkway, end to end, how much higher the middle is
WATER, BED = -1.85, -4.3
E = LENGTH / 2


def arch(y): return RISE * cos(pi * y / LENGTH) ** 1.2 if abs(y) < E else 0


def pile(k, x, y, top, w=.24, cap=True, foot=BED):
    k.box((w, w, top - foot), T(x, y, (top + foot) / 2, rz=k.rnd.uniform(-.1, .1)), ch=.05)
    k.box((w + .035, w + .035, .11), T(x, y, WATER + .55), 'iron', .04)
    if cap: k.lathe([(w * .60, 0), (w * .60, .09), (w * .30, .18), (.0005, .20)], T(x, y, top - .06, rz=pi / 8), 'softcopper', 8, False)


def wheel(k):
    """The paddle wheel: it turns round y, so the river pushes it."""
    x, y, z, r = HALF + 1.55, 1.2, WATER + .55, 1.15
    for s in (-1, 1):                                                                      # its two bearings hang on the piles
        k.beam((HALF - .1, y + s * .62, z), (x + .35, y + s * .62, z), .17, .20, out=(0, 0, 1)); k.beam((HALF - .05, y + s * .62, z - 1.05), (x - .1, y + s * .62, z - .10), .12, .12, out=(0, 1, 0))
        k.lathe([(.13, -.05), (.17, 0), (.13, .05)], T(x, y + s * .62, z, rx=pi / 2), 'brass', 10)
    k.moving('gear', (x, y, z))
    M = T(x, y, z)
    k.cyl(.06, 1.50, M @ T(0, .75, 0, rx=pi / 2), 'iron', 8)
    for s in (-1, 1):
        k.lathe([(r * .80, -.03), (r * .90, -.03), (r * .90, .03), (r * .80, .03), (r * .80, -.03)], M @ T(0, s * .36, 0, rx=pi / 2), 'softcopper', 20, False)
        for i in range(4): k.box((r * 1.72, .05, .08), M @ T(0, s * .36, 0, ry=i * pi / 4), ch=.012)
    for i in range(8): k.box((.34, .84, .045), M @ T(ry=i * pi / 4) @ T(r * .93, 0, 0), 'boards', .012)
    k.gear(.34, 11, .09, M @ T(0, -.62 + .02, 0), 'copper')
    still(k)
    k.gear(.22, 8, .09, T(x - .50, y - .60, z + .16), 'brass')                                                   # the pump it drives
    k.cyl(.05, .30, T(x - .50, y - .50, z + .16, rx=pi / 2), 'iron', 6)
    k.lathe([(.16, 0), (.18, .03), (.18, .52), (.10, .64), (.05, .66)], T(x - .50, y - .20, z + .10), 'softcopper', 10)


def bridge():
    k = Kit(417); k.light = True
    n = 46; d = LENGTH / n
    for i in range(n):                                                                          # planks, none quite like the next
        y = -E + d * (i + .5); t = (arch(y + d / 2) - arch(y - d / 2)) / d
        k.box((2 * HALF + .16 + k.rnd.uniform(-.10, .08), d - .03, .085), T(k.rnd.uniform(-.03, .03), y, arch(y) - .0425, rx=atan(t), rz=k.rnd.uniform(-.012, .012)), 'boards', .016, .004)
    ys = [-E + LENGTH * i / 12 for i in range(13)]
    for x in (-.98, 0, .98):
        for p, q in zip(ys, ys[1:]): k.beam((x, p - .02, arch(p) - .20), (x, q + .02, arch(q) - .20), .17, .25, out=(0, 0, 1))
    rows = (-5.0, 0.0, 5.0)
    for y in rows:                                                                              # three rows of piles, braced
        for s in (-1, 1): pile(k, s * (HALF + .10), y, arch(y) + .92)
        k.box((2 * HALF + .75, .22, .24), T(0, y, arch(y) - .44), ch=.04)
        a, b = WATER + .30, arch(y) - .60
        k.beam((-HALF, y - .15, a), (HALF, y - .15, b), .13, .10); k.beam((HALF, y + .15, a), (-HALF, y + .15, b), .13, .10)
    for s in (-1, 1):                                                                           # posts between them stand on the outer beams
        for y in (-7.4, -2.5, 2.5, 7.4):
            k.box((.17, .17, 1.45), T(s * (HALF + .08), y, arch(y) + .15), ch=.035); k.box((.20, .30, .12), T(s * (HALF - .10), y, arch(y) - .30), 'iron', .02)
            k.lathe([(.10, 0), (.10, .06), (.05, .12), (.0005, .13)], T(s * (HALF + .08), y, arch(y) + .85, rz=pi / 8), 'softcopper', 8, False)
        stops = [(s * (HALF + .09), y, arch(y)) for y in (-E, -7.4, -5.0, -2.5, 0.0, 2.5, 5.0, 7.4, E)]
        for z, sag in ((.74, .10), (.42, .07)):
            for p, q in zip(stops, stops[1:]): rope(k, Vector(p) + Vector((0, 0, z)), Vector(q) + Vector((0, 0, z)), sag)
    for e in (-1, 1):                                                                           # both banks: dressed stone, and two lanterns
        for i in range(4): k.block((.80, .66, 1.30), T((i - 1.5) * .82, e * (E + .26), -.68))
        for i in range(4): k.block((.80, .60, 1.10), T((i - 1.5) * .82, e * (E - .40), -1.02))
        for s in (-1, 1):
            x, y = s * (HALF + .12), e * E
            k.block((.60, .60, 1.35), T(x, y, -.42)); k.box((.23, .23, 1.30), T(x, y, .80), ch=.045)
            k.box((.27, .27, .10), T(x, y, .52), 'iron', .04)
            small_lantern(k, x, y, 1.50, .66, 'ab'[s > 0] if e < 0 else 'cd'[s > 0])
    # copper pipes from the pump along the right side to the lanterns
    x = HALF + .24; px, py, pz = HALF + 1.05, 1.0, WATER + 1.30
    k.pipe([(px, py, pz), (px, py, arch(1) - .10), (x, py, arch(1) - .10)], .045, 'copper', 7)
    for e in (-1, 1):
        line(k, [(x, py + (e * (E - .1) - py) * t, arch(py + (e * (E - .1) - py) * t) - .10) for t in [i / 10 for i in range(11)]], .040, 'copper', 6)
        k.pipe([(x, e * (E - .12), -.12), (x, e * (E - .12), 1.30)], .034, 'copper', 6)
    k.lathe([(.05, -.05), (.10, 0), (.05, .05)], T(x, py, arch(1) - .10, rx=pi / 2), 'brass', 8)
    wheel(k)
    k.hook('light', (HALF, -E, 1.75)); k.hook('serve', (0, -E - 1.5, 0))
    return k


def stonestep():
    """Three worn slabs, each its own node, .36 high (THICK in site/steps.js)."""
    k = Kit(52); k.pivots.pop('shell', None)
    for i, (n, w, d, h) in enumerate((('stone_a', 1.95, .72, .36), ('stone_b', 1.82, .78, .36), ('stone_c', 2.05, .70, .36))):
        k.moving(n, (i * 3 - 3, 0, 0)); chunk(k, i * 3 - 3, 0, 0, w, d, h, 'kerb', 0, .022)
    return k


def lookout():
    k = Kit(88); k.light = True
    W, D = 2.3, .32                                                                             # half the deck, its height
    for x in (-1.75, 0, 1.75):
        for y in (-1.75, 0, 1.75): k.block((.62, .62, 2.6), T(x, y, D - 1.55))
    for x in (-1.8, 0, 1.8): k.box((.20, 2 * W - .1, .20), T(x, 0, D - .18), ch=.03)
    n = 15; w = 2 * W / n
    for i in range(n): k.box((2 * W + k.rnd.uniform(-.06, .10), w - .025, .085), T(k.rnd.uniform(-.02, .02), -W + w * (i + .5), D - .0425), 'boards', .016, .004)
    for x, y in ((-.5, -W - .42), (.42, -W - .50)): chunk(k, x, y, -.25, .95, .60, .40, 'block', .1 * x, .03)       # one step up
    P = [(-W + .1, -W + .1), (-W + .1, 0), (-W + .1, W - .1), (0, W - .1), (W - .1, W - .1), (W - .1, 0), (W - .1, -W + .1)]
    for x, y in P:
        k.box((.20, .20, 1.45), T(x, y, D + .30), ch=.045); k.lathe([(.12, 0), (.12, .07), (.06, .14), (.0005, .15)], T(x, y, D + 1.00, rz=pi / 8), 'softcopper', 8, False)
    for z, sag in ((.86, .12), (.50, .09)):
        for p, q in zip(P, P[1:]): rope(k, (*p, D + z), (*q, D + z), sag)
    for s, n_ in ((-1, 'a'), (1, 'b')): small_lantern(k, s * (W - .1), -W + .1, D + 1.18, .56, n_)
    # the telescope looks over the crater, far too big for its stand
    c = Vector((.35, .55, D + 1.32)); up = radians(-16); A = T(*c, rx=up)
    for a in (90, 210, 330): k.beam((c.x + .62 * cos(radians(a)), c.y + .62 * sin(radians(a)), D - .01), (c.x + .06 * cos(radians(a)), c.y + .06 * sin(radians(a)), c.z - .20), .10, .10, out=(cos(radians(a)), sin(radians(a)), 0))
    k.lathe([(.14, -.30), (.17, -.26), (.17, -.12), (.10, -.06)], T(*c), 'brass', 10)
    X = A @ T(rx=-pi / 2)                                                                     # its own z looks to +y
    k.lathe([(.0005, -1.02), (.10, -1.02), (.11, -.98), (.075, -.94), (.075, -.62)], X, 'brass', 10, False)
    k.lathe([(.12, -.70), (.135, -.66), (.135, -.10), (.12, -.06)], X, 'softcopper', 12)
    k.lathe([(.16, -.14), (.185, -.10), (.185, .74), (.21, .78), (.21, .98), (.17, .98), (.17, .90), (.0005, .90)], X, 'softcopper', 12, False)
    for z in (-.05, .42, .70): k.lathe([(.18, z - .03), (.205, z), (.18, z + .03)], X, 'brass', 12, False)
    k.gear(.20, 10, .05, T(c.x + .19, c.y, c.z - .02, rz=pi / 2), 'brass'); k.cyl(.03, .20, T(c.x + .10, c.y, c.z - .02, ry=pi / 2), 'iron', 6)
    k.barrel(-1.65, 1.60, D, .27, .60)
    k.hook('light', (0, -W, 2.2)); k.hook('serve', (0, -W - 1.4, 0))
    return k


BUILD = {'bridge': bridge, 'lookout': lookout, 'stonestep': stonestep}
VIEWS = {'hero': (-38, 14, 25), 'side': (88, 8, 25), 'wheel': (62, 10, 9), 'walk': (-6, 9, 17), 'near': (-32, 16, 9.5), 'behind': (150, 18, 9.5)}
AIM = {'wheel': (2.2, 1, -1.0), 'bridge': (0, 0, -.2), 'lookout': (0, 0, .9), 'stonestep': (0, 0, 0)}

if __name__ == '__main__':
    stage = S.stage

    def wet(*a):                                               # under the bridge's check renders the ground is the river
        stage(*a)
        if 'lookout' not in sys.argv: S.bpy.context.object.location.z = WATER
    S.stage = wet
    S.main(BUILD, 'bridge', {}, VIEWS, AIM, small=('stonestep',))
