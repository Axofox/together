"""The tavern, Kettle & Keg, built from the shops' kit (tools/shops.py).

Two parts: a tall house with guest rooms upstairs, and a long low tap room with an open bar that looks out on a terrace.
The joke: a copper brewing kettle as big as a cart. Its own steam turns the gear that stirs the brew.

Run: python3 tools/tavern.py [--macro] [--export] [--shots clay|paint] [--views hero,bar] [--size 700]
Name board: python3 tools/shop_signs.py --only tavernsign
"""
from math import cos, pi, radians, sin

from homes import barrel_tap, flowerbox, greens, still
from shops import Kit, Swoop, T, Vector, gable, main, swoop_roof, vane, walls

MID = -1.5                                  # middle of the tall house
HX, Y0, Y1 = 2.7, -2.4, 2.4                 # its half width, front and back
BAR = (1.2, -1.8, 5.4, 1.8)                 # the tap room: x0, y0, x1, y1
HATCH = 3.35                                # middle of the open bar
KETTLE = (6.95, .05)


def bar(k, pts, r, mat, n=5):
    """A bent rod: like Kit.pipe, without the flanges."""
    for a, b in zip(pts, pts[1:]):
        a, b = Vector(a), Vector(b); d = (b - a).normalized() * r * .6
        k.cyl(r, (b - a).length + r * 1.2, rope(a - d, b), mat, n)


def mug(k, M, s=1.0, foam=True):
    """A wooden tankard: staves, iron hoops, a handle, foam on top."""
    k.lathe([(.075 * s, 0), (.068 * s, .17 * s)], M, 'boards', 8)
    for h in ((.03, .135) if foam else (.085,)): k.lathe([(.068 * s, h * s - .013 * s), (.081 * s, h * s - .012 * s), (.080 * s, h * s + .012 * s), (.066 * s, h * s + .013 * s)], M, 'iron', 8, False)
    bar(k, [M @ Vector((x * s, 0, z * s)) for x, z in ((.065, .035), (.125, .05), (.125, .12), (.065, .135))], .013 * s, 'door', 4)
    if foam: k.lathe([(.060 * s, .155 * s), (.082 * s, .175 * s), (.070 * s, .205 * s), (.0005, .225 * s)], M, 'plaster', 8, False)


def keg(k, M, r=.30, h=.74, hoops=(.08, .30, .70, .92)):
    """A barrel lying down: local z is its length."""
    k.lathe([(r * .80, 0), (r * .94, h * .22), (r, h * .5), (r * .94, h * .78), (r * .80, h)], M, 'boards', 11, False)
    for z in (.028, h - .028): k.lathe([(r * .815, 0), (.0005, .001)], M @ T(0, 0, z), 'endgrain', 11, False)
    for q in hoops:
        a = r * (.80 + .20 * sin(pi * q)) + .004
        k.lathe([(a - .02, h * q - .03), (a + .010, h * q - .03), (a + .010, h * q + .03), (a - .02, h * q + .03)], M, 'iron', 11, False)


def tap(k, x, y, z):
    """A brass tap with a wooden grip."""
    bar(k, [(x, y, z), (x, y - .13, z), (x, y - .15, z - .10)], .022, 'brass', 6)
    k.lathe([(.016, 0), (.030, .10), (.018, .17), (.0005, .18)], T(x, y - .06, z + .01), 'paint', 7)


def bench(k, x, y, L, rz=0):
    M = T(x, y, 0, rz=rz)
    k.box((L, .32, .08), M @ T(0, 0, .44), 'boards', .025)
    for s in (-1, 1): k.box((.09, .28, .46), M @ T(s * (L / 2 - .22), 0, .20), ch=.02)


def table(k, x, y, rz=0):
    """A long plank table with a bench on both sides."""
    M = T(x, y, 0, rz=rz)
    for i in range(3): k.box((1.70 + .04 * (i % 2), .265, .08), M @ T(0, (i - 1) * .272, .80), 'boards', .025)
    for s in (-1, 1):
        k.box((.13, .62, .12), M @ T(s * .58, 0, .715), ch=.025); k.box((.15, .15, .72), M @ T(s * .58, 0, .34), ch=.03); k.box((.14, .66, .11), M @ T(s * .58, 0, .06), ch=.025)
    k.box((1.10, .07, .12), M @ T(0, 0, .36), ch=.02)
    for s in (-1, 1): bench(k, *(M @ Vector((0, s * .74, 0))).to_2d(), 1.55, rz)
    return M


def lantern(k, x, y, z):
    """A small light on the rope."""
    k.lathe([(.05, -.02), (.085, -.06), (.02, .035)], T(x, y, z), 'brass', 5, False)
    k.lathe([(.05, -.20), (.078, -.13), (.058, -.02)], T(x, y, z), 'glow', 6)


def tall_house(k):
    """Plaster below, a jettied timber floor with guest rooms, one steep gable to the front."""
    base, mid, top = .5, 3.0, 4.85
    x0, x1 = MID - HX, MID + HX
    k.plinth(x0, Y0, x1, Y1, base)
    F = walls(x0, Y0, x1, Y1); front, left, back = (F[n][0] for n in ('front', 'left', 'back'))
    for W, L in F.values(): k.box((L, .20, mid - base), W @ T(0, .10, (mid + base) / 2), 'plaster', .06)
    for x, sx, y, sy in ((x0, -1, Y0, -1), (x0, -1, Y1, 1), (x1, 1, Y0, -1)): k.quoins(x, y, sx, sy, base, mid - .12)
    j0, j1 = Y0 - .38, Y1 + .02
    for i in range(6): k.box((.19, j1 - j0 + .22, .20), T(x0 + .2 + (2 * HX - .4) * i / 5, (j0 + j1) / 2, mid - .07), ch=.035)
    U = walls(x0 - .06, j0, x1 + .06, j1); R = Swoop(HX + .06, .70, top, 3.0)
    for side, (W, L) in U.items():
        if side in ('left', 'right'): W = W @ T(0, -.006, .006)
        h = L / 2; out = W.to_3x3() @ Vector((0, -1, 0))
        k.prism([(-h, mid + .04), (h, mid + .04), (h, top), (-h, top)], .12, W @ T(0, .02), 'plaster')
        k.box((L + .20, .26, .23), W @ T(0, .02, mid + .11)); k.box((L + .20, .24, .20), W @ T(0, .02, top - .13))
        for x in (-h + .04, h - .04): k.box((.25, .25, top - mid - .06), W @ T(x, .015, (top + mid) / 2 - .03), ch=.04)
        for s in (-1, 1): k.beam(W @ Vector((s * (h - .13), -.01, mid + .95)), W @ Vector((s * (h - .72), -.01, mid + .24)), .15, .14, out=out)
        if side in ('front', 'back'):
            gable(k, R, HX + .06, top - .02, W @ T(0, .02), 'boards')
            k.box((2 * R.at(top + .18), .22, .19), W @ T(0, -.02, top + .09))
            k.porthole(W @ T(0, .025), 0, top + 1.05, .40 if side == 'front' else .30)
            for x in (-1.15, 1.15): k.window(W, x, mid + .55, .86, .98)
        elif side == 'left':
            for x in (-1.05, 1.05): k.window(W, x, mid + .55, .80, .94)
    flowerbox(k, U['front'][0], -1.15, mid + .32, 1.05); flowerbox(k, U['front'][0], 1.15, mid + .32, 1.05)
    k.door(front, -1.35, base, 1.10, 2.10)
    k.lamp(front, -.32, 2.22)
    k.window(front, 1.18, 1.18, 1.36, 1.20, 3, 2)                          # the widest window in the village
    k.window(left, .95, 1.25, .90, .98, 2, 2, True)
    k.window(back, -1.2, 1.25, .90, .98); k.window(back, 1.2, 1.25, .90, .98)
    k.chimney(MID - 1.55, 1.15, 5.3, 7.95, .78)
    swoop_roof(k, R, -j1 - .44, -j0 + .50, T(MID, 0, 0, rz=-pi / 2))
    k.hook('door', (MID - 1.35, Y0, 0)); k.hook('lamp', (MID - .32, Y0 - .33, 2.13)); k.hook('light', (1.3, Y0 - 1.5, 2.5))
    return F, U, R, j0


def tap_room(k):
    """Boards on field stone, open to the terrace; the bar is lit from inside."""
    x0, y0, x1, y1 = BAR; base, top = .5, 2.75
    k.plinth(x0 - .3, y0, x1, y1, base, .10)
    F = walls(x0, y0, x1, y1); R = Swoop(y1, .74, top, 1.62); c = HATCH - (x0 + x1) / 2; half = 1.22
    front, right, back = (F[n][0] for n in ('front', 'right', 'back'))
    for side, (W, L) in F.items():
        if side == 'left': continue
        h = L / 2
        if side == 'right': W = W @ T(0, -.006, .006)
        for a, b in ([(-h, h)] if side != 'front' else [(-h, c - half), (c + half, h)]):
            k.prism([(a, base), (b, base), (b, top), (a, top)], .10, W @ T(0, -.02), 'boards', 'up')
        k.box((L + .16, .26, .22), W @ T(0, 0, base + .10)); k.box((L + .16, .24, .22), W @ T(0, .01, top - .14))
        for x in (-h + .02, h - .02):
            if W @ Vector((x, 0, 0)) and (side == 'right' or x * (1 if side == 'front' else -1) > 0): k.box((.27, .27, top - base - .06), W @ T(x, 0, (top + base) / 2 - .03), ch=.04)
        if side == 'right':
            gable(k, R, y1, top - .02, W, 'plaster'); k.box((2 * R.at(top + .18), .22, .19), W @ T(0, -.05, top + .09))
            k.window(W, -1.05, 1.28, .62, .86, 1, 2)
    k.window(back, 0, 1.28, .95, .92)
    # the bar: front boards, a thick counter, the lit room behind
    for s in (-1, 1): k.box((.20, .24, top - base - .25), front @ T(c + s * (half + .02), -.03, (top + base) / 2 - .02))
    k.prism([(-half, base), (half, base), (half, 1.06), (-half, 1.06)], .09, front @ T(c, -.015), 'boards', 'up')
    for x in (-.62, 0, .62): k.box((.10, .05, .34), front @ T(c + x, -.035, .86), ch=.015)
    k.box((2 * half + .34, .66, .12), front @ T(c, -.20, 1.12), 'boards', .035)
    for x in (-.92, .92): k.beam(front @ Vector((c + x, -.02, .72)), front @ Vector((c + x, -.40, 1.05)), .11, .11, out=(1, 0, 0))
    k.pipe([(HATCH - 1.12, y0 - .33, .70), (HATCH + 1.12, y0 - .33, .70)], .028, 'brass', 6)       # foot rail
    for x in (-1.0, 1.0): k.box((.05, .36, .05), T(HATCH + x, y0 - .17, .70), 'iron', .01)
    d = 1.15
    k.plain((2 * half + .3, .06, 1.75), T(HATCH, y0 + d, 1.72), 'lit')
    for s in (-1, 1): k.plain((.06, d, 1.75), T(HATCH + s * (half + .12), y0 + d / 2 + .06, 1.72), 'boards')
    k.plain((2 * half + .3, d, .06), T(HATCH, y0 + d / 2 + .06, 2.57), 'boards'); k.plain((2 * half + .3, d, .06), T(HATCH, y0 + d / 2 + .06, .92), 'boards')
    # two kegs on a rack, mugs on the shelf above
    k.box((1.9, .56, .10), T(HATCH - .15, y0 + d - .30, 1.13), 'timber', .02)
    for x in (-.62, .06):
        keg(k, T(HATCH + x, y0 + d - .64, 1.44, rx=-pi / 2), .275, .60, (.08, .30)); k.lathe([(.035, 0), (.035, .07), (.0005, .08)], T(HATCH + x, y0 + d - .575, 1.30, rx=pi / 2), 'brass', 7, False)
    k.box((2.2, .26, .055), T(HATCH, y0 + d - .15, 1.98), 'boards', .012)
    for x in (-.85, -.55, -.10, .20): mug(k, T(HATCH + x, y0 + d - .17, 1.995, rz=.6 - x), 1.15, False)
    for x, m in ((.62, 'copper'), (.86, 'paint')): k.lathe([(.075, 0), (.085, .03), (.085, .16), (.035, .24), (.028, .33), (.0005, .335)], T(HATCH + x, y0 + d - .16, 2.0), 'soft' + m if m == 'copper' else m, 9)
    # the taps: one copper pipe from the kettle, three brass taps
    ty, tz = y0 + .02, 1.17
    for x in (.35, .97): k.cyl(.035, .36, T(HATCH + x, ty, tz), 'softcopper', 8)
    k.pipe([(HATCH + .27, ty, tz + .36), (HATCH + 1.05, ty, tz + .36)], .045, 'softcopper', 8)
    for x in (.42, .66, .90): tap(k, HATCH + x, ty - .03, tz + .36)
    mug(k, T(HATCH + .66, ty - .20, 1.175, rz=-.5), 1.1); mug(k, T(HATCH - .78, ty - .26, 1.175, rz=2.4), 1.1)
    for x in (-1.32, 1.32): stool(k, HATCH + x * .72, y0 - .98)
    swoop_roof(k, R, x0 - .15, x1 + .44, T())
    # the company's name on posts over the bar
    k.signboard(T(3.62, y0 - .46, 3.42, rx=-.06), 3.2, .56, 0, 'tavernsign', 1)
    for dx in (-1.3, 0, 1.3):
        k.box((.10, .10, 1.02), T(3.62 + dx, y0 - .36, 3.08), ch=.02); k.beam((3.62 + dx, y0 - .34, 3.42), (3.62 + dx, y0 + .42, 3.20), .07, .07, out=(1, 0, 0))
    k.hook('serve', (HATCH - .1, y0 - 1.35, 0)); k.hook('window', (HATCH, y0 - .10, 1.85))
    return F, R


def stool(k, x, y):
    k.lathe([(.17, 0), (.19, .02), (.19, .07), (.17, .09)], T(x, y, .60), 'boards', 10)
    for i in range(3):
        a = 2 * pi * i / 3 + .5; k.beam((x + .20 * cos(a), y + .20 * sin(a), -.02), (x + .09 * cos(a), y + .09 * sin(a), .62), .06, .06, 'timber', .015, (-sin(a), cos(a), 0))


def kettle(k, R):
    """Fire in a ring of old brick, the copper pot on top, and the brew stirred by its own steam."""
    x, y = KETTLE; M = T(x, y)
    k.lathe([(1.12, -.35), (1.10, .10), (1.04, .16), (.0005, .17)], M, 'stone', 16, False)
    k.lathe([(.98, .10), (.95, .84), (1.03, .86), (1.03, 1.00), (.90, 1.02)], M, 'brick', 16, False)
    # the fire door looks to the front
    k.box((.62, .16, .56), M @ T(0, -.93, .48), 'block', .04)
    k.box((.42, .06, .36), M @ T(0, -1.01, .47), 'iron', .02)
    for i in range(3): k.plain((.26, .02, .045), M @ T(0, -1.048, .38 + i * .085), 'glow')
    k.lathe([(.022, 0), (.022, .05), (.0005, .06)], M @ T(.16, -1.03, .57, rx=pi / 2), 'brass', 6, False)
    # the pot, beaten from one sheet
    k.lathe([(.80, .92), (.93, 1.06), (.99, 1.34), (.97, 1.66), (.84, 1.96), (.58, 2.18), (.34, 2.28), (.30, 2.32)], M, 'softcopper', 18, False)
    k.lathe([(.90, 1.08), (1.02, 1.08), (1.035, 1.16), (.92, 1.18)], M, 'brass', 18, False)
    k.lathe([(.93, 1.70), (1.0, 1.68), (.975, 1.78), (.90, 1.80)], M, 'brass', 18, False)
    k.lathe([(.27, 2.26), (.38, 2.28), (.38, 2.38), (.30, 2.44), (.10, 2.46), (.10, 2.56), (.0005, 2.56)], M, 'brass', 14, False)
    for i in range(10):                                                # rivets round the shoulder band
        a = 2 * pi * i / 10; k.lathe([(.035, 0), (.025, .025), (.0005, .032)], M @ T(rz=a) @ T(.965, 0, 1.73, ry=pi / 2), 'brass', 5, False)
    k.lathe([(.13, 0), (.13, .05), (.10, .07), (.0005, .07)], M @ T(rz=-.62) @ T(0, -.95, 1.42, rx=pi / 2), 'brass', 12, False)      # gauge
    k.lathe([(.10, .071), (.0005, .074)], M @ T(rz=-.62) @ T(0, -.95, 1.42, rx=pi / 2), 'plaster', 12, False)
    k.plain((.018, .012, .08), M @ T(rz=-.62) @ T(.015, -1.022, 1.45, ry=.5), 'iron')
    # the stirring gear hangs from a beam out of the tap room's gable
    bz, gz = 3.62, 3.40
    k.beam((BAR[2] - .3, y, bz), (x + .52, y, bz), .20, .22, out=(0, 0, 1))
    k.beam((BAR[2] + .02, y, bz - .72), (BAR[2] + .68, y, bz - .08), .13, .13, out=(0, 1, 0))
    k.box((.26, .30, .34), T(x, y, bz - .16), 'iron', .03)
    k.cyl(.05, .52, T(x, y + .12, gz, rx=pi / 2), 'steel', 9)
    k.cyl(.045, .40, T(x, y, 2.50), 'steel', 8)                          # the paddle's shaft, with a pegged wheel on top
    k.lathe([(.06, 0), (.34, .0), (.36, .03), (.34, .06), (.06, .06)], T(x, y, 2.70), 'brass', 14)
    for i in range(10): a = 2 * pi * i / 10; k.cyl(.022, .10, T(x + .30 * cos(a), y + .30 * sin(a), 2.75), 'steel', 5)
    k.moving('gear', (x, y - .30, gz)); k.gear(.60, 14, .09, T(x, y - .345, gz), 'softcopper', .66); still(k)
    # steam: up from the shoulder to the little drum that turns the gear; the whistle beside it
    k.lathe([(.16, 0), (.18, .03), (.18, .20), (.16, .23)], T(x, y + .36, gz, rx=pi / 2), 'brass', 12)
    k.pipe([(x + .02, y + .62, 2.05), (x + .02, y + .62, gz), (x, y + .30, gz)], .045, 'softcopper', 8)
    k.pipe([(x + .58, y + .12, 1.98), (x + .58, y + .12, 2.62)], .045, 'brass', 8)
    k.lathe([(.05, 0), (.085, .02), (.085, .10), (.06, .12), (.085, .15), (.085, .34), (.03, .41), (.0005, .45)], T(x + .58, y + .12, 2.60), 'brass', 10, False)
    k.hook('steam', (x + .58, y + .12, 3.1))
    # the brew runs to the taps
    k.pipe([(x - .84, y - .42, 1.32), (x - 1.12, y - .42, 1.32), (x - 1.12, y - .42, 2.36), (BAR[2] - .05, y - .42, 2.36)], .06, 'softcopper', 8)
    k.lathe([(.10, 0), (.13, .015), (.10, .03)], T(x - 1.12, y - .53, 1.72, rx=pi / 2), 'iron', 9, False); k.cyl(.02, .12, T(x - 1.12, y - .43, 1.72, rx=pi / 2), 'brass', 6)
    k.plain((.22, .02, .03), T(x - 1.12, y - .545, 1.72), 'iron'); k.plain((.03, .021, .22), T(x - 1.12, y - .545, 1.72), 'iron')


def terrace(k):
    """Flat stones, two tables, and lanterns on a rope for the evening."""
    r = k.rnd
    for i, (x, y, w, d) in enumerate(((1.95, -2.75, .9, .7), (2.95, -2.85, .95, .8), (3.95, -2.78, .9, .75), (4.9, -2.9, .85, .7), (1.75, -3.6, .8, .75), (2.7, -3.75, .9, .8), (3.75, -3.65, 1.0, .75), (4.75, -3.75, .85, .8),
                                       (2.2, -4.55, .95, .75), (3.25, -4.6, .9, .8), (4.3, -4.6, .95, .8), (5.25, -4.65, .8, .7), (2.85, -5.45, .9, .7), (3.9, -5.5, .95, .75), (4.9, -5.45, .8, .7))):
        k.box((w - .05, d - .05, .09), T(x, y, .002 + .006 * (i % 3), rz=r.uniform(-.12, .12)), 'block', .04, .02)
    for i, (x, y) in enumerate(((-2.75, -3.45), (-2.95, -4.0), (-2.7, -4.6))): k.box((.72 - .06 * i, .42, .09), T(x, y, .005, rz=.2 * (i - 1)), 'block', .04, .02)
    A = table(k, 4.55, -4.55, .08)
    mug(k, A @ T(-.45, -.12, .832, rz=.8), 1.1); mug(k, A @ T(.38, .15, .832, rz=-2), 1.1)
    k.lathe([(.05, 0), (.03, .02), (.03, .12), (.0005, .13)], A @ T(-.02, .02, .84), 'plaster', 7, False); k.lathe([(.012, .12), (.026, .15), (.0005, .21)], A @ T(-.02, .02, .84), 'glow', 6, False); k.lathe([(.09, 0), (.10, .02), (.05, .025)], A @ T(-.02, .02, .838), 'brass', 8, False)
    bench(k, -.32, -2.80, 1.5)
    # lantern rope: house corner, two posts, tap-room corner
    k.plumb = 0
    P = [(1.40, -5.75, 3.05), (6.15, -5.75, 3.05)]
    for x, y, z in P: k.box((.14, .14, z + .12), T(x, y, z / 2 - .02), ch=.03); k.block((.36, .36, .20), T(x, y, .04)); k.lathe([(.06, 0), (.085, .05), (.05, .12), (.0005, .15)], T(x, y, z + .025), 'brass', 8, False)
    k.plumb = None
    lean = k.lean; ends = [(1.02, Y0 - .50, 3.02), P[0], P[1], (BAR[2] + .02, BAR[1] - .12, 2.50)]
    fix = [(k.sheared(Vector(p)) if i in (0, 3) else Vector(p)) for i, p in enumerate(ends)]
    k.lean = 0
    for a, b, n in zip(fix, fix[1:], (4, 5, 4)):
        pts = [a.lerp(b, t / (2 * n)) - Vector((0, 0, .28 * 4 * (t / (2 * n)) * (1 - t / (2 * n)))) for t in range(2 * n + 1)]
        for p, q in zip(pts, pts[1:]): k.cyl(.016, (q - p).length + .01, rope(p, q), 'rope', 4)
        for i in range(1, 2 * n, 2): lantern(k, *(pts[i] - Vector((0, 0, .03))))
    k.lean = lean


def rope(p, q):
    M = (q - p).to_track_quat('Z', 'Y').to_matrix().to_4x4(); M.translation = p
    return M


def tankard_sign(k, j0):
    """The tavern's sign needs no letters: a tankard as big as a barrel, hanging from the corner."""
    x, y, z = MID - HX - .06, j0 + .35, 3.95
    k.beam((x + .1, y, z), (x - 1.22, y, z), .17, .17, out=(0, 0, 1)); k.beam((x - .02, y, z - .70), (x - .66, y, z - .06), .12, .12, out=(0, 1, 0))
    k.plumb = z
    hx = x - .86
    k.moving('board', (hx, y, z - .08))
    for s in (-1, 1): k.cyl(.018, .42, T(hx + s * .16, y, z - .46), 'iron', 5)
    M = T(hx, y, z - 1.16) @ T(rz=.0)
    k.lathe([(.30, 0), (.32, .05), (.275, .62), (.29, .66)], M, 'boards', 12)
    for h, a in ((.10, .322), (.52, .290)): k.lathe([(a - .03, h - .04), (a + .012, h - .04), (a + .006, h + .04), (a - .03, h + .04)], M, 'iron', 12, False)
    k.lathe([(.26, .62), (.335, .68), (.345, .76), (.26, .84), (.10, .88), (.0005, .885)], M, 'plaster', 12, False)
    for a, r in ((.6, .13), (2.3, .11), (4.2, .12)): k.lathe([(.0005, -.09), (r * .8, -.05), (r, .02), (r * .6, .09), (.0005, .11)], M @ T(.18 * cos(a), .18 * sin(a), .84), 'plaster', 7, False)
    bar(k, [(hx - .26, y, z - 1.03), (hx - .50, y, z - 1.0), (hx - .52, y, z - .72), (hx - .24, y, z - .62)], .045, 'door', 7)
    still(k); k.plumb = None


def tavern():
    k = Kit(61, lean=1.8, ground=.5); k.light = True
    F, U, R, j0 = tall_house(k)
    _, S = tap_room(k)
    kettle(k, S)
    terrace(k)
    tankard_sign(k, j0)
    vane(k, MID, 1.9, R.z(0) + .16, lambda M: mug(k, M @ T(-.02, 0, -.13), 1.5))
    # kegs wait at the side of the house
    lx = MID - HX
    for y in (.55, 1.75): k.box((.62, .13, .16), T(lx - .55, y, .06), ch=.03)
    for y, z in ((.72, .40), (1.40, .40), (1.06, .93)): keg(k, T(lx - .94, y, z, ry=pi / 2), .32, .78)
    # green things where nobody walks
    k.ivy([(lx - .16, .22, .10), (lx - .10, .16, 1.0), (lx - .08, .34, 1.9), (lx - .08, .10, 2.7)], (-1, 0, 0), .085)
    k.ivy([(MID + HX - .25, Y0 - .16, .15), (MID + HX - .12, Y0 - .13, 1.0), (MID + HX - .30, Y0 - .13, 1.8), (MID + HX - .14, Y0 - .13, 2.6)], (0, -1, 0), .085)
    k.ivy([(-1.5, Y1 + .16, .05), (-1.4, Y1 + .08, 1.0), (-1.62, Y1 + .06, 1.9), (-1.45, Y1 + .06, 2.7)], (0, 1, 0), .085)
    greens(k, ((-4.35, -2.75, .50, 1), (-4.62, -2.2, .36, 0), (-1.72, -2.78, .40, 0), (.78, -2.80, .48, 1), (1.12, -3.2, .34, 0), (-4.68, -.35, .44, 1), (-5.4, 1.1, .36, 0), (-4.55, 2.5, .44, 0), (-1.5, 2.78, .46, 1),
               (.2, 2.80, .38, 0), (1.9, 2.30, .48, 1), (3.4, 2.22, .36, 0), (4.8, 2.25, .46, 1), (5.75, 1.45, .40, 0), (6.2, 1.25, .34, 0), (8.15, .55, .42, 1), (8.05, -.55, .34, 0), (5.72, -2.0, .46, 1),
               (6.35, -5.5, .38, 0), (6.0, -6.0, .32, 0), (1.18, -5.95, .42, 1), (1.68, -6.05, .32, 0), (1.35, -4.3, .32, 0)),
           ((-4.2, -2.95), (.62, -2.98), (.98, -2.95), (5.85, -2.2), (6.3, -5.75), (1.05, -5.7), (-1.6, 2.95), (5.0, 2.4), (8.2, .35)))
    return k


VIEWS = {'hero': (-26, 13, 21), 'front': (0, 8, 20), 'right': (40, 15, 21), 'back': (155, 18, 20), 'left': (-105, 15, 19), 'top': (-20, 52, 22), 'bar': (-12, 9, 9), 'kettle': (28, 9, 8.5), 'sign': (-40, 4, 8)}
LAMPS = {'tavern': [((-1.8, -2.95, 1.75), 24), ((HATCH, -2.2, 2.2), 26), ((HATCH, -1.2, 2.3), 10), ((4.4, -4.6, 2.3), 18), ((KETTLE[0], -1.5, .5), 5)]}
AIM = {'bar': (3.4, -2.2, 1.7), 'kettle': (6.4, 0, 2.0), 'sign': (-4.2, -2, 3.0)}

if __name__ == '__main__':
    main({'tavern': tavern}, 'tavern', LAMPS, VIEWS, {'tavern': (1.2, -.8, 3.0), **AIM})
