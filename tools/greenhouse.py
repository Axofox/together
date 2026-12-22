"""The garden shop, Sprout & Sprocket, built from the shops' kit (tools/shops.py).

Two parts: a small potting shed with an open seed counter, and a glasshouse where the crops of tools/garden.py grow.
The joke: a steam boiler keeps the plants warm, and its flywheel turns the shaft that opens the roof windows.

Run: python3 tools/greenhouse.py [--macro] [--export] [--shots clay|paint] [--views hero,counter] [--size 700]
Name board: python3 tools/shop_signs.py --only greensign
Glass is its own node (`glass`): see-through in the game, and left out when shade is baked.
"""
from math import cos, pi, sin

import garden
from homes import greens, still
from shops import Kit, Swoop, T, Vector, gable, hang_lantern, main, swoop_roof, vane, walls
from tavern import bar, rope

SHED = (.95, -1.75, 3.95, 1.75)                               # x0, y0, x1, y1
GLASS = (-3.70, -1.55, .95, 1.55)
BASE, EAVE = .5, 2.25                                         # top of the stone, top of the glass walls
ARC = [(1.62, EAVE), (1.38, 2.85), (.85, 3.35), (0, 3.68)]     # the curved roof: distance from the ridge, height
HATCH, HALF = 2.45, .98                                       # the counter: middle, half width


def grow(k, name, x, y, z, s=1.0, rz=0.0, seed=5):
    """A ripe crop from the players' gardens."""
    g = Kit(seed); g.light = True; getattr(garden, name)(g, lambda part: None)
    k.grown = getattr(k, 'grown', set()) | set(range(len(k.parts), len(k.parts) + len(g.parts)))      # their fruit hangs free, checked in tools/garden.py
    M = T(x, y, z, rz=rz) @ garden.S.Matrix.Scale(s, 4)
    for _, mat, vs, fs in g.parts: k.parts.append((k.node, mat, [k.sheared(M @ v) for v in vs], fs))


def pane(k, a, b, c, d):
    """One sheet of glass through four corners."""
    k.add('glass', [Vector(p) for p in (a, b, c, d)], [(0, 1, 2, 3)], [[(0, 0), (1, 0), (1, 1), (0, 1)]])


def pot(k, x, y, z, s=1.0, kind='broad', flower=False):
    k.lathe([(.075 * s, 0), (.105 * s, .15 * s), (.125 * s, .15 * s), (.125 * s, .20 * s), (.095 * s, .20 * s), (.0005, .17 * s)], T(x, y, z), 'clay', 9, False)
    k.tuft(x, y, z + .18 * s, .26 * s, 5, kind)
    if flower: k.flower(x + .02, y - .02, z + .16 * s, .26 * s, .065)


def shed(k):
    """Plaster on field stone, one tiled roof, and a wide hatch you buy your seeds through."""
    x0, y0, x1, y1 = SHED; top = 2.75
    k.plinth(x0, y0, x1, y1, BASE)
    F = walls(x0, y0, x1, y1); R = Swoop(y1, .68, top, 2.40); c = HATCH - (x0 + x1) / 2
    front, right, back = (F[n][0] for n in ('front', 'right', 'back'))
    for side, (W, L) in F.items():
        h = L / 2
        if side in ('left', 'right'): W = W @ T(0, -.006, .006)
        for a, b in ([(-h, h)] if side != 'front' else [(-h, c - HALF), (c + HALF, h)]):
            k.box((b - a, .20, top - BASE), W @ T((a + b) / 2, .10, (top + BASE) / 2), 'plaster', .05)
        k.box((L + .18, .24, .22), W @ T(0, .01, top - .12))
        if side in ('left', 'right'):
            gable(k, R, y1, top - .02, W, 'boards'); k.box((2 * R.at(top + .18), .22, .19), W @ T(0, -.05, top + .10))
    for x, sx, y, sy in ((x1, 1, y0, -1), (x1, 1, y1, 1), (x0, -1, y1, 1)): k.quoins(x, y, sx, sy, BASE, top - .26)
    k.door(right, .30, BASE, .98, 2.0); k.window(back, 0, 1.25, .95, .92, 2, 2, True)
    k.porthole(right, 0, top + .95, .28)
    # the counter: posts, lintel, boards below, a thick worn plank, the lit room behind
    for s in (-1, 1): k.box((.18, .26, top - BASE - .2), front @ T(c + s * (HALF + .02), -.03, (top + BASE) / 2 - .05))
    k.box((2 * HALF + .4, .26, .20), front @ T(c, -.035, 2.42))
    k.prism([(-HALF, BASE), (HALF, BASE), (HALF, 1.06), (-HALF, 1.06)], .09, front @ T(c, -.015), 'boards', 'up')
    k.box((2 * HALF + .34, .66, .12), front @ T(c, -.20, 1.12), 'boards', .035)
    for x in (-.72, .72): k.beam(front @ Vector((c + x, -.02, .72)), front @ Vector((c + x, -.40, 1.05)), .11, .11, out=(1, 0, 0))
    d = 1.05; mid = y0 + d / 2 + .06
    k.plain((2 * HALF + .3, .06, 1.70), T(HATCH, y0 + d, 1.72), 'lit')
    for s in (-1, 1): k.plain((.06, d, 1.70), T(HATCH + s * (HALF + .12), mid, 1.72), 'boards')
    k.plain((2 * HALF + .3, d, .06), T(HATCH, mid, 2.54), 'boards'); k.plain((2 * HALF + .3, d, .06), T(HATCH, mid, .92), 'boards')
    # a wall of seed drawers, jars on top
    by = y0 + d - .13
    k.box((1.72, .24, .98), T(HATCH, by, 1.40), 'timber', .02)
    for i in range(5):
        for j in range(3):
            q = T(HATCH + (i - 2) * .325, by - .130, 1.27 + j * .235)
            k.box((.285, .04, .195), q, 'boards', .01, .002); k.lathe([(.012, -.02), (.026, .022), (.0005, .035)], q @ T(0, -.02, 0, rx=pi / 2), 'brass', 6, False)
    for x, m in ((-.66, 'corn'), (-.42, 'berry'), (.40, 'beet'), (.66, 'carrot')):
        k.lathe([(.075, 0), (.085, .02), (.085, .15), (.06, .18), (.0005, .18)], T(HATCH + x, by, 1.875), m, 9, False); k.lathe([(.050, .16), (.07, .175), (.07, .21), (.0005, .22)], T(HATCH + x, by, 1.875), 'brass', 8, False)
    # on the counter: brass scales, a pot, three seed bags; goods stay clear of the middle
    cx, cy, cz = HATCH - .62, y0 - .16, 1.165
    k.lathe([(.10, 0), (.09, .03), (.02, .05), (.016, .36), (.0005, .38)], T(cx, cy, cz), 'brass', 9, False); k.plain((.42, .02, .025), T(cx, cy, cz + .34, ry=.10), 'brass')
    for s in (-1, 1):
        z = cz + .345 - s * .02
        for t in (-1, 1): k.beam((cx + s * .19, cy, z), (cx + s * .19 + t * .075, cy, z - .19), .012, .012, 'iron', 0, (0, 1, 0))
        k.lathe([(.03, 0), (.095, .035), (.0005, .012)], T(cx + s * .19, cy, z - .20), 'brass', 9, False)
    pot(k, HATCH + .76, y0 - .10, 1.165, .95, 'broad', True)
    # the name on posts over the counter
    k.signboard(T(HATCH, y0 - .46, 3.36, rx=-.06), 3.2, .56, 0, 'greensign', 1)
    for dx in (-1.25, 0, 1.25):
        k.box((.10, .10, 1.02), T(HATCH + dx, y0 - .36, 3.02), ch=.02); k.beam((HATCH + dx, y0 - .34, 3.36), (HATCH + dx, y0 + .42, 3.24), .07, .07, out=(1, 0, 0))
    k.lamp(front, c + HALF + .32, 2.12)
    k.chimney(3.05, .82, 3.3, 5.75, .62)
    swoop_roof(k, R, x0 - .30, x1 + .46, T())
    k.hook('serve', (HATCH, y0 - 1.5, 0)); k.hook('window', (HATCH, y0 - .10, 1.75))
    k.hook('lamp', (HATCH + HALF + .32, y0 - .33, 2.03)); k.hook('light', (1.9, y0 - 1.5, 2.4))
    return F, R


def glasshouse(k):
    """Teal ribs on a stone foot, bent glass, a copper ridge."""
    x0, y0, x1, y1 = GLASS; n = 5; L = x1 - x0; bay = L / n
    k.plinth(x0, y0, x1 - .1, y1, BASE)
    xs = [x0 + bay * i for i in range(n + 1)]; door = 2; r = .085
    for y in (y0, y1):
        o = -1 if y < 0 else 1
        k.box((L, .20, .16), T((x0 + x1) / 2, y, BASE + .05)); k.box((L + .06, .16, .13), T((x0 + x1) / 2 - .03, y + o * .03, EAVE), 'paint', .02)
        for i, x in enumerate(xs[:-1]): k.box((r + .03 * (i == 0), r + .02, EAVE - BASE - .05), T(x, y, (EAVE + BASE) / 2 + .04), 'paint', .015)
        for i in range(n):
            if not (o < 0 and i == door): k.box((bay, .055, .055), T((xs[i] + xs[i + 1]) / 2, y, 1.50), 'paint', .01)
        for i in range(n - 1 if False else n):
            for (d0, z0), (d1, z1) in zip(ARC, ARC[1:]):
                a, b = (xs[i], o * d0, z0), (xs[i], o * d1, z1); up = (0, o * (z1 - z0), d0 - d1)
                k.beam(a, b, r, r + .01, 'paint', .015, up)
        for d, z in ARC[1:3]: k.box((L, .05, .05), T((x0 + x1) / 2, o * d, z), 'paint', .01)
    # the end wall: posts up to the curve
    W = T(x0, 0, 0)
    k.box((.20, y1 - y0 + .1, .16), T(x0, 0, BASE + .05)); k.box((.13, y1 - y0, .13), T(x0 + .01, 0, EAVE), 'paint', .02)
    for y, z in ((-.62, 3.44), (.62, 3.44)): k.box((r, r, z - BASE - .05), T(x0, y, (z + BASE) / 2 + .04), 'paint', .015)
    k.box((.055, y1 - y0, .055), T(x0, 0, 1.50), 'paint', .01)
    # copper ridge with a ball at the end
    k.box((L + .16, .20, .09), T((x0 + x1) / 2 - .05, 0, ARC[-1][1] + .05), 'softcopper', .025)
    k.lathe([(.07, 0), (.05, .06), (.09, .14), (.07, .22), (.02, .28), (.0005, .42)], T(x0 - .02, 0, ARC[-1][1] + .08), 'brass', 9, False)
    # the way in: half boards, half glass, one step of stone
    dx = (xs[door] + xs[door + 1]) / 2; w = bay - r
    k.box((w, .07, .72), T(dx, y0 - .02, 1.00), 'paint', .015); k.box((w, .07, .10), T(dx, y0 - .02, 2.12), 'paint', .015)
    for s in (-1, 1): k.box((.09, .075, 1.55), T(dx + s * (w / 2 - .045), y0 - .02, 1.42), 'paint', .015)
    k.box((.05, .05, .74), T(dx, y0 - .02, 1.72), 'paint', .01); k.lathe([(.03, 0), (.045, .05), (.0005, .08)], T(dx + w / 2 - .10, y0 - .055, 1.32, rx=pi / 2), 'brass', 7, False)
    for i in range(2): k.box((bay + .30 - i * .2, .72 - i * .34, .20), T(dx, y0 - .42 + i * .17, .07 + i * .19), 'block', .05, .012)
    # glass
    k.moving('glass', (0, 0, 0))
    for o, y in ((-1, y0), (1, y1)):
        for i in range(n):
            a, b = xs[i], xs[i + 1]; lo = 1.34 if (o < 0 and i == door) else BASE + .1
            pane(k, (a, y, lo), (b, y, lo), (b, y, EAVE), (a, y, EAVE))
            for j, ((d0, z0), (d1, z1)) in enumerate(zip(ARC, ARC[1:])):
                if j == 2 and o < 0 and i in VENTS: continue
                pane(k, (a, o * d0, z0), (b, o * d0, z0), (b, o * d1, z1), (a, o * d1, z1))
    pts = [(-ARC[0][0] + .07, BASE + .1)] + [(-d, z) for d, z in ARC] + [(d, z) for d, z in ARC[-2::-1]] + [(ARC[0][0] - .07, BASE + .1)]
    k.add('glass', [Vector((x0, y, z)) for y, z in pts], [tuple(range(len(pts)))], [[(0, 0)] * len(pts)])
    still(k)
    windows(k, xs)
    for x in (-2.31, -.45): k.plain((.03, .03, .30), T(x, 0, ARC[-1][1] - .12), 'iron'); hang_lantern(k, T(x, 0, ARC[-1][1] - .24) @ garden.S.Matrix.Scale(.55, 4))
    # inside: a long bed at the back, two at the front, everything ripe
    def bed(xa, xb, ya, yb, h):
        k.box((xb - xa, yb - ya, h), T((xa + xb) / 2, (ya + yb) / 2, BASE + h / 2 - .01), 'boards', .025); k.box((xb - xa - .12, yb - ya - .12, .10), T((xa + xb) / 2, (ya + yb) / 2, BASE + h - .01), 'soil', .03, .012)
    bed(-3.45, .75, .42, 1.32, .34); bed(-3.45, -2.10, -1.30, -.52, .30); bed(-.62, .72, -1.30, -.52, .30)
    for name, x in (('corn', -2.75), ('tomato', -1.35), ('carrot', .05)): grow(k, name, x, .87, BASE + .36, .92)
    grow(k, 'burger', -2.78, -.90, BASE + .32, .95, .1); grow(k, 'cabbage', .02, -.90, BASE + .32, .95)


VENTS = (1, 3)


def windows(k, xs):
    """Two roof windows stand open. A brass shaft along the roof lifts them; the flywheel at its end turns it, driven by a belt."""
    (d0, z0), (d1, z1) = ARC[2], ARC[3]; sy, sz = -1.02, 3.44; hinge = (-.10, z1 + .04); low = (-.90, 3.86)
    for i in VENTS:
        a, b = xs[i] + .06, xs[i + 1] - .06; m = (a + b) / 2
        for x in (a + .03, b - .03): k.beam((x, *hinge), (x, *low), .06, .06, 'paint', .01, (0, 0, 1))
        for y, z in (hinge, low): k.box((b - a, .06, .06), T(m, y, z), 'paint', .01)
        k.moving('glass', (0, 0, 0)); pane(k, (a, low[0], low[1]), (b, low[0], low[1]), (b, *hinge), (a, *hinge)); still(k)
        k.beam((m, sy, sz), (m, low[0], low[1] - .01), .05, .035, 'brass', .008, (1, 0, 0)); k.lathe([(.06, -.05), (.06, .05)], T(m, sy, sz, ry=pi / 2), 'brass', 8)
    wx = xs[0] - .52
    k.cyl(.028, xs[-1] - .12 - wx, T(wx, sy, sz, ry=pi / 2), 'brass', 7)
    for i in range(0, 5): k.box((.07, .10, .26), T(xs[i], sy + .03, sz - .10), 'iron', .01)
    k.moving('flywheel', (wx - .02, sy, sz)); k.wheel(.40, .08, T(wx + .02, sy, sz, rz=pi / 2)); still(k)
    # the belt runs down to the engine's pulley
    ex, ey, ez = wx - .02, -1.02, 1.22
    for s in (-1, 1): p, q = Vector((ex, ey + s * .13, ez)), Vector((ex, sy + s * .37, sz)); k.cyl(.016, (q - p).length, rope(p, q), 'rope', 5)
    k.lathe([(.15, -.05), (.12, -.02), (.12, .02), (.15, .05)], T(ex, ey, ez, ry=pi / 2), 'iron', 12); k.cyl(.035, .40, T(ex - .22, ey, ez, ry=pi / 2), 'steel', 7)
    for s in (-1, 1): k.box((.08, .24, .34), T(ex + s * .15, ey, ez - .12), 'iron', .015)
    engine(k, ex, ey, ez)


def engine(k, x, y, z):
    """The boiler stands outside, its warm pipe goes in through the end wall."""
    k.block((.62, .50, 1.0), T(x, y, z - .74))
    by = .05; B = T(x - .02, by, 0)
    k.lathe([(.56, -.3), (.55, .10), (.48, .16), (.0005, .17)], B, 'stone', 12, False)
    k.lathe([(.43, .12), (.42, .52), (.47, .54), (.47, .64), (.38, .66)], B, 'brick', 14, False)
    k.box((.34, .06, .28), B @ T(-.02, -.44, .36), 'iron', .02)
    for i in range(3): k.plain((.20, .02, .035), B @ T(-.02, -.470, .29 + i * .065), 'glow')
    k.lathe([(.36, .60), (.42, .70), (.42, 1.50), (.36, 1.68), (.20, 1.80), (.0005, 1.82)], B, 'softcopper', 16, False)
    for h in (.78, 1.42): k.lathe([(.40, h - .035), (.445, h - .03), (.445, h + .03), (.40, h + .035)], B, 'brass', 16, False)
    k.lathe([(.10, 0), (.10, .05), (.08, .065), (.0005, .065)], B @ T(rz=-.5) @ T(0, -.40, 1.10, rx=pi / 2), 'brass', 11, False); k.lathe([(.075, .050), (.075, .068), (.0005, .069)], B @ T(rz=-.5) @ T(0, -.40, 1.10, rx=pi / 2), 'plaster', 11, False)
    k.pipe([B @ Vector((0, .10, 1.70)), B @ Vector((0, .10, 3.05))], .085, 'iron', 9); k.lathe([(.09, 0), (.17, .10), (.17, .15), (.05, .24), (.0005, .25)], B @ T(0, .10, 3.02), 'iron', 9, False)
    k.hook('steam', (x - .02, by + .10, 3.35))
    k.pipe([B @ Vector((.10, .12, 1.30)), B @ Vector((.60, .12, 1.30))], .06, 'softcopper', 8)                          # warmth for the plants
    k.pipe([B @ Vector((-.02, -.20, 1.62)), (x - .02, y + .02, 1.62), (x - .02, y + .02, z + .12)], .045, 'softcopper', 8)      # steam for the engine
    k.lathe([(.0005, 0), (.09, 0), (.10, .012), (.09, .024), (.0005, .024)], B @ T(-.02, -.62, 1.70), 'iron', 9, False); k.cyl(.016, .12, B @ T(-.02, -.62, 1.60), 'brass', 5)


def carrot_sign(k):
    """No letters needed: a wooden carrot as long as your arm hangs from the corner."""
    x, y, z = SHED[2], SHED[1] + .22, 2.62
    k.beam((x - .1, y, z), (x + 1.12, y, z), .15, .15, out=(0, 0, 1)); k.beam((x + .02, y, z - .66), (x + .60, y, z - .06), .11, .11, out=(0, 1, 0))
    hx = x + .80; k.plumb = z
    k.moving('board', (hx, y, z - .07))
    k.cyl(.016, .30, T(hx, y, z - .36), 'iron', 5)
    k.lathe([(.0005, -.98), (.035, -.90), (.075, -.70), (.13, -.42), (.175, -.16), (.165, -.06), (.08, 0), (.0005, .01)], T(hx, y, z - .32), 'carrot', 12, False)
    for i in range(7): a = i * 2 * pi / 7; bar(k, [(hx, y, z - .33), (hx + .10 * cos(a), y + .10 * sin(a), z - .22), (hx + .21 * cos(a), y + .21 * sin(a), z - .20 + .05 * (i % 2))], .018, 'frond' if i % 2 else 'leaf', 4)
    still(k); k.plumb = None


def sack(k, x, y, h=.52, r=.21, rz=0.0):
    M = T(x, y, 0, rz=rz, rx=.05)
    k.lathe([(r * .85, -.03), (r * 1.05, .10), (r, h * .55), (r * .72, h * .80), (r * .34, h * .88), (r * .55, h), (r * .30, h * .97), (.0005, h * .92)], M, 'rope', 10, False)
    k.lathe([(r * .36, h * .855), (r * .43, h * .88), (r * .36, h * .905)], M, 'timber', 8, False)


def greenhouse():
    k = Kit(83, lean=1.6, ground=.5); k.light = True
    F, R = shed(k); glasshouse(k); carrot_sign(k)
    vane(k, SHED[2] - .15, 0, R.z(0) + .16, lambda M: k.lathe([(.0005, -.12), (.10, -.08), (.15, 0), (.10, .09), (.0005, .11)], M, 'pumpkin', 9, False))
    # a flower stand by the glass door, two seed sacks at the corner
    for i, (y, z) in enumerate(((-2.16, .46), (-2.46, .20))):
        k.box((1.30, .28, .06), T(.10, y, z), 'boards', .02)
        for s in (-1, 1): k.box((.08, .24, z + .04), T(.10 + s * .54, y, z / 2 - .02), ch=.015)
        for j in range(3): pot(k, -.32 + j * .42 + .08 * i, y, z + .015, 1.05, 'broad' if (i + j) % 2 else 'grass', (i + j) % 2 == 0)
    sack(k, 3.86, -2.30); sack(k, 4.24, -2.02, .44, .19, 1.0)
    grow(k, 'pumpkin', -3.05, -2.32, -.03, .85, .2)
    for i, (x, y) in enumerate(((-1.35, -2.62), (-1.22, -3.10), (-1.42, -3.58))): k.box((.72 - .06 * i, .40, .09), T(x, y, .005, rz=.2 * (i - 1)), 'block', .04, .02)
    x0, x1 = GLASS[0], SHED[2]
    k.ivy([(x1 - .30, -1.90, .10), (x1 - .20, -1.82, .9), (x1 - .28, -1.82, 1.6), (x1 - .14, -1.83, 2.3)], (0, -1, 0), .09)
    k.ivy([(1.35, 1.92, .05), (1.25, 1.82, 1.0), (1.44, 1.82, 1.8), (1.20, 1.84, 2.5)], (0, 1, 0), .085)
    greens(k, ((-3.95, -1.95, .42, 1), (-2.10, -2.05, .34, 0), (-3.4, 1.98, .44, 0), (-2.0, 1.95, .40, 1), (-.4, 2.0, .44, 0), (.7, 2.08, .36, 1), (2.6, 2.22, .46, 1), (3.6, 2.15, .38, 0), (4.35, 1.6, .44, 1), (4.42, -.95, .38, 0),
               (-4.95, -.85, .38, 1), (-4.85, .62, .40, 0), (.98, -2.30, .30, 0), (4.62, -2.30, .30, 0)),
           ((-3.75, -2.15), (-2.25, -2.2), (-3.0, 2.05), (2.3, 2.35), (4.5, 1.4), (-5.0, -.6), (4.5, -.75)))
    return k


VIEWS = {'hero': (-28, 13, 16), 'front': (0, 8, 15), 'right': (45, 14, 16), 'back': (155, 18, 16), 'left': (-80, 14, 16), 'top': (-20, 52, 17), 'counter': (-14, 8, 6), 'glass': (-20, 10, 7), 'engine': (-60, 10, 6)}
LAMPS = {'greenhouse': [((HATCH, -2.9, 2.2), 22), ((HATCH, -1.2, 2.3), 10), ((-1.4, 0, 2.4), 30)]}
AIM = {'counter': (2.4, -1.6, 1.8), 'glass': (-1.6, -.8, 1.7), 'engine': (-4.1, -.4, 1.8)}

if __name__ == '__main__':
    main({'greenhouse': greenhouse}, 'greenhouse', LAMPS, VIEWS, {'greenhouse': (0, -.2, 2.3), **AIM})
