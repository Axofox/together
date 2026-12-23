"""Three animal farms from the shops' kit (tools/shops.py), the family of the mechanical hen (tools/farm.py): the building is the animal.

cowfarm   Moo & Motor: a cow built like a locomotive, on four legs. You climb to her door; the milk is tapped under her belly.
pigfarm   Snout & Steam: a pig like a barrel, a piggy bank with a coin stuck in the slot. The curly tail heats the mud bath.
goatfarm  Wool & Whistle: a shaggy goat on top of a stone crag that is the house. The horns are steam whistles, a great wheel spins the wool.

All three look to the left (-x), so the front (-y) shows the whole outline. Animals in the yard: tools/livestock.py.

Run: python3 tools/farms.py --only cowfarm [--macro --export] [--shots clay|paint] [--views hero,front] [--size 700]     (same flags as tools/shops.py)
Name boards: python3 tools/shop_signs.py --only cowsign,pigsign,goatsign
"""
import os
import sys
from math import cos, pi, radians, sin

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import livestock as L
import shops as S
from farm import feather, lid, line, plate
from fishhut import rivets
from homes import greens, still
from livestock import Hull, flat, leaf, loft, patch, tube
from pigeon import ball
from robotstore import lens, put, torus, winding_key
from shops import Kit, Matrix, Swoop, T, Vector, boiler, gable, main, swoop_roof

D = radians


def band(k, h, x, r=.055, mat='brass', off=.02, n=24, a0=0, a1=2 * pi):
    """A hoop around a hull, with a rivet here and there."""
    whole = a1 - a0 > 6.2
    line(k, [h.at(x, a0 + (a1 - a0) * i / n, off) for i in range(n if whole else n + 1)], r, mat, 6, whole)


def big_eye(k, h, x, a, s, forward=.35, low=.20):
    E = h.frame(x, a, -.09, forward); lens(k, E, s); q = s / 3.0
    lid(k, E @ T(rz=(-1 if a > 0 else 1) * .16, z=-.02 * s / 3) @ S.Matrix.Scale(q, 4), low=low)


def hub(k, name, M, r, teeth=16, th=.12):
    """A gear on a joint of the animal that turns (site/shops.js, SPIN), its flat side to the front (-y)."""
    k.lathe([(r * .60, -.62), (r * .60, .20)], M @ T(rx=pi / 2), 'softcopper', 14)
    k.moving(name, M.translation); k.gear(r, teeth, th, M @ T(0, -.28, 0), 'brass'); still(k)


def name_board(k, x, y, sheet, w=2.72):
    k.plumb = 0
    for s in (-1, 1): k.box((.14, .14, 1.72), T(x + s * (w / 2 - .08), y + .10, .80), ch=.03); k.lathe([(.10, 0), (.10, .03), (.03, .10), (.0005, .105)], T(x + s * (w / 2 - .08), y + .10, 1.645, rz=pi / 4), 'timber', 8)
    k.signboard(T(x, y, 1.16, rx=-.05), w, .47, 0, sheet, 1); k.plumb = None


def tiled_porch(k, x, y0, y1, top, half=.86, rise=.95):
    """A small tiled gable over a door; the ridge runs from y0 (outside) to y1 (in the body)."""
    R = Swoop(half, .26, top, rise, .11); M = T(x, 0, 0, rz=pi / 2)
    swoop_roof(k, R, y0 - .20, y1, M, sag=.03)
    gable(k, R, half, top - .04, T(x, y0), 'boards', .10)
    return R


def upper_door(k, W, x, z, w=.98, h=1.9):
    """The kit's door without the two steps on the ground."""
    k.door(W, x, z, w, h); del k.parts[-2:]


def milk_can(k, x, y, z=0, s=1.0, rz=0.0):
    M = T(x, y, z, rz=rz) @ S.Matrix.Scale(s, 4)
    k.lathe([(.17, 0), (.19, .05), (.19, .42), (.11, .54), (.11, .62), (.15, .65), (.13, .68), (.0005, .68)], M, 'steel', 12, False)
    k.lathe([(.193, .10), (.205, .12), (.193, .14)], M, 'brass', 12, False)
    for t in (-1, 1): line(k, [M @ Vector((t * .08, 0, .59)), M @ Vector((t * .22, 0, .57)), M @ Vector((t * .175, 0, .38))], .018 * s, 'steel', 5)


def crate(k, x, y, z=0, rz=0.0, w=.86, d=.60, h=.48, fill='straw'):
    C = T(x, y, z, rz=rz)
    for i in range(3):
        for s in (-1, 1): k.box((w, .04, h / 3 - .03), C @ T(0, s * d / 2, h * (i + .5) / 3), 'boards', .010, .004); k.box((.04, d, h / 3 - .03), C @ T(s * (w / 2 - .02), 0, h * (i + .5) / 3), 'boards', .010, .004)
    for a in (-1, 1):
        for b in (-1, 1): k.box((.07, .07, h + .03), C @ T(a * (w / 2 - .045), b * (d / 2 - .035), h / 2), 'timber', .014)
    k.box((w - .08, d - .05, h * .62), C @ T(0, 0, h * .36), fill, .04, .02)
    return C


def fence(k, pts):
    """Rail fence through points, one piece every two metres or so."""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        a, b = Vector((x0, y0, 0)), Vector((x1, y1, 0)); n = max(1, round((b - a).length / 2)); turn = S.math.atan2(y1 - y0, x1 - x0)
        for i in range(n): c = a + (b - a) * ((i + .5) / n); S.rail_fence(k, T(c.x, c.y, 0, rz=turn), (b - a).length / n)


def feet_block(k, x, y, w=.95): k.block((w, w, .30), T(x, y, .06))


def stack(k, p, r, h, hook='steam'):
    """A locomotive's chimney: iron with brass rings and a wide mouth."""
    M = T(*p)
    k.lathe([(r, 0), (r, h * .70), (r * 1.75, h * .92), (r * 1.80, h), (r * 1.35, h), (r * .8, h * .75)], M, 'iron', 12, False); k.lathe([(r * 1.2, h * .80), (.0005, h * .81)], M, 'dark', 10, False)
    for z in (.10, .62): k.lathe([(r * .9, h * z), (r * 1.25, h * z + .02), (r * 1.25, h * z + .10), (r * .9, h * z + .12)], M, 'brass', 12, False)
    k.hook(hook, M @ Vector((0, 0, h + .2)))


# ------------------------------------------------------------------ 1. Moo & Motor
def cowfarm():
    k = Kit(211, lean=0, ground=0); k.light = True; r = k.rnd
    B = Hull([(-2.95, .95, 2.55, 4.55), (-2.5, 1.50, 2.10, 4.95), (-1.6, 1.80, 1.82, 5.04), (-.4, 1.90, 1.68, 4.96), (.9, 1.94, 1.66, 4.95), (2.0, 1.80, 1.78, 5.04), (2.7, 1.38, 2.18, 4.92), (3.08, .80, 2.80, 4.45)])
    loft(k, 'plaster', B, [-2.95, -2.75, -2.4, -1.8, -1.1, -.4, .3, 1.0, 1.7, 2.3, 2.75, 3.08], 22)
    for x in (-1.25, .28, 2.52): band(k, B, x)
    for x, a, rx, ry, m in ((-1.95, 62, .56, .60, 'softcopper'), (1.55, 28, .74, .66, 'softcopper'), (-.45, -66, .66, .80, 'softcopper'), (1.35, -100, .72, .62, 'softcopper'), (-2.1, -48, .44, .52, 'softcopper'), (-.55, 8, .52, .50, 'softcopper')):
        patch(k, m, B, x, D(a), rx, ry, .04, 14, .15, 7)
    # four stout legs in copper boots, a gear at every hip that faces the visitor
    for x in (-1.98, 1.98):
        for s in (-1, 1):
            y = s * 1.02; feet_block(k, x, y); k.lathe([(.50, 1.05), (.44, 1.30), (.46, 1.9), (.58, 2.45), (.52, 2.85), (.2, 3.15)], T(x, y), 'plaster', 14, False)
            k.lathe([(.60, .18), (.62, .26), (.54, .62), (.48, 1.02), (.50, 1.10), (.46, 1.12)], T(x, y), 'softcopper', 14, False); k.lathe([(.40, 1.02), (.56, 1.05), (.56, 1.15), (.40, 1.18)], T(x, y), 'brass', 14, False); k.lathe([(.52, .20), (.66, .22), (.66, .32), (.52, .36)], T(x, y), 'iron', 14, False)
    g0 = B.at(2.0, D(88), .02); hub(k, 'gear', T(g0.x, g0.y, g0.z), .66); hub(k, 'gear_b', T(g0.x - .86, g0.y, g0.z - .40), .33, 8)
    k.pipe([B.at(2.62, D(58), .06), B.at(2.62, D(58), .06) + Vector((.0, -.30, .10)), B.at(-1.02, D(52), .30), B.at(-1.02, D(52), -.05)], .06, 'softcopper')
    # neck, collar, bell
    N = Hull([(-.7, 1.02, -1.05, .95), (0, .84, -.88, .80), (.6, .72, -.78, .72), (1.15, .66, -.70, .66)], T(-2.75, 0, 3.95, rz=pi, ry=-.62)); loft(k, 'plaster', N, [-.7, -.3, 0, .35, .7, 1.15], 18)
    band(k, N, .42, .13, 'leather', .03); band(k, N, .42, .03, 'brass', .16)
    c = N.at(.42, pi, .10); k.moving('swing', c); k.lathe([(.05, .02), (.05, -.12)], T(c.x, 0, c.z), 'iron', 7)
    k.lathe([(.0005, -.08), (.16, -.10), (.27, -.22), (.33, -.62), (.45, -.80), (.42, -.84), (.30, -.66)], T(c.x, 0, c.z), 'brass', 16, False); k.lathe([(.29, -.60), (.0005, -.55)], T(c.x, 0, c.z), 'dark', 12, False); ball(k, .11, T(c.x, 0, c.z - .84), 'iron', 9, 5); k.lathe([(.03, -.80), (.03, -.08)], T(c.x, 0, c.z), 'iron', 6); still(k)
    # the head: plaster brow, copper mask, rosy muzzle
    HM = T(-3.72, 0, 5.22, rz=pi + .34, ry=.13); q = HM.to_3x3()
    H = Hull([(-.72, .62, -.62, .72), (-.35, .90, -.86, .98), (.20, .94, -.90, 1.0), (.75, .78, -.80, .68), (1.10, .68, -.74, .40)], HM); loft(k, 'plaster', H, [-.72, -.6, -.35, 0, .3, .6, .85, 1.10], 20)
    patch(k, 'softcopper', H, .10, D(-62), .50, .62, .03, 13, .12, 0); patch(k, 'softcopper', H, -.05, D(58), .52, .60, .03, 13, .12, 0)
    X = Hull([(.92, .66, -.80, .34), (1.12, .88, -.94, .46), (1.50, .92, -.94, .42), (1.80, .74, -.78, .24), (1.90, .55, -.60, .08)], HM); loft(k, 'rosy', X, [.92, 1.0, 1.15, 1.4, 1.65, 1.82, 1.90], 20); band(k, X, .97, .06, 'brass', .02)
    line(k, [X.at(1.74 - .30 * abs(i / 7 - 1) ** 2.4, D(118 + 124 * i / 14), .012) for i in range(15)], .028, 'dark', 5)                          # the mouth
    for s in (-1, 1):
        F = X.frame(1.66, s * D(44), .0, .9); torus(k, .15, .045, F @ flat(.85, 1.15, 1), 'brass', 14, 5); k.lathe([(.14, .01), (.0005, .015)], F @ flat(.85, 1.15, 1), 'dark', 12, False)
        big_eye(k, H, .46, s * D(58), 3.2)
        e = H.at(-.22, s * D(66)); leaf(k, 'plaster', e, q @ Vector((-.10, -s, .16)), q @ Vector((s, 0, 0)), 1.05, .66, .07, .34); leaf(k, 'rosy', e + q @ Vector((.05, -s * .10, .02)), q @ Vector((-.06, -s, .16)), q @ Vector((s, 0, 0)), .80, .40, .05, .32)
        p = H.at(-.22, s * D(30), -.08); pts = [p + q @ Vector((.04 * t, -s * .62 * sin(t * 1.35), .16 * t + .62 * t * t * .8)) for t in [i / 7 * 1.25 for i in range(8)]]
        tube(k, pts, [.20, .195, .185, .165, .14, .11, .07, .02], 'straw', 9); d = (pts[1] - pts[0]).normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4(); d.translation = pts[0]; k.lathe([(.20, .02), (.25, .05), (.25, .14), (.19, .18)], d, 'brass', 12, False)
    for i in range(7): leaf(k, 'straw', H.at(-.30, D(-26 + 9 * i), .02), q @ Vector((1, (i - 3) * -.12, .10 + .06 * (i % 2))), q @ Vector((0, 1, 0)), .62 + .10 * (i % 2), .20, .04, .42)
    p = X.at(1.72, D(140), -.06); t = p + q @ Vector((.50, .30, .16)); line(k, [p, p + q @ Vector((.26, .12, .02)), t], .022, 'leaf', 5)                    # a daisy for later
    F = (q @ Vector((.55, .7, .45))).to_track_quat('Z', 'Y').to_matrix().to_4x4(); F.translation = t
    for i in range(8): a = 2 * pi * i / 8; k.lathe([(.0005, -.02), (.085, .0), (.0005, .035)], F @ T(.12 * cos(a), .13 * sin(a), 0, rz=a) @ flat(1.3, .75, 1), 'wool_cream', 7, False)
    k.lathe([(.075, 0), (.06, .05), (.0005, .065)], F, 'gold', 9, False)
    # the porch in her side, with stairs
    x, z = -.42, 1.72; f = -2.42
    k.prism([(-.72, z - .04), (.72, z - .04), (.72, 3.62), (-.72, 3.62)], .95, T(x, f), 'plaster'); upper_door(k, T(x, f), 0, z, .98, 1.72)
    tiled_porch(k, x, f - .50, -1.15, 3.60, .84, .98)
    for s in (-1, 1): k.box((.13, .13, 1.98), T(x + s * .80, f - .52, z + .92), ch=.025); k.box((.14, .14, z + .2), T(x + s * .80, f - .52, z / 2 - .12), ch=.03); k.beam((x + s * .80, f - .44, 3.62), (x + s * .80, -1.6, 3.62), .13, .13, out=(0, 0, 1))
    k.box((1.80, .14, .15), T(x, f - .52, 3.60)); k.box((1.82, .13, .16), T(x, f - .52, z - .14)); k.lamp(T(x, f), .98 - .22, 2.10 + z)
    for i in range(5): k.box((1.86, .20, .07), T(x, f - .02 - .205 * i + .08, z - .02), 'boards', .015)
    for s in (-1, 1): k.beam((x + s * .62, f - .78, z - .08), (x + s * .62, f - 1.98, -.06), .10, .20, out=(0, -1, 1)); k.beam((x + s * .72, f - .60, z + .82), (x + s * .72, f - 1.92, .95), .08, .08, 'timber', .02, (0, -1, 1)); k.box((.11, .11, 1.12), T(x + s * .72, f - 1.90, .46), ch=.02)
    for i in range(6): k.box((1.30, .24, .06), T(x, f - .83 - .20 * i, z - .26 - .262 * i), 'boards', .015)
    # portholes
    for px, a in ((.98, 72), (-1.75, -88), (.55, -78)):
        W = B.frame(px, D(a), .02); k.lathe([(.34, -.12), (.34, .06)], W, 'glow', 16); k.lathe([(.32, .03), (.46, .02), (.46, .10), (.39, .15), (.32, .10)], W, 'brass', 16, False)
        for t in (0, pi / 2): k.box((.66, .05, .05), W @ T(0, 0, .09, rz=t), 'timber', .01)
    # the udder is the milk tank: four taps, cans on a roller table, and one of them is filling up
    U = T(.55, 0, 0); k.lathe([(.0005, 1.02), (.34, 1.05), (.62, 1.22), (.72, 1.50), (.72, 1.85)], U, 'rosy', 18, False); k.lathe([(.71, 1.58), (.78, 1.60), (.78, 1.70), (.71, 1.72)], U, 'brass', 18, False)
    for i, a in enumerate((D(-60), D(-120), D(60), D(120))):
        V = U @ T(.36 * cos(a), .36 * sin(a), 0); k.lathe([(.05, .86), (.075, .90), (.075, 1.12)], V, 'brass', 8, False); k.box((.20, .035, .035), V @ T(0, -.08, 1.0), 'brass', .005)
        if i < 2: k.lathe([(.035, .62), (.035, .84), (.085, .98)], V, 'wool_cream', 6)
    for s in (-1, 1): k.box((2.3, .09, .10), T(1.02, -.32 + s * .30, .20), ch=.02)
    for i in range(6): k.cyl(.05, .52, T(.05 + .38 * i, -.06, .23, rx=pi / 2), 'steel', 7)
    for lx in (.0, 2.0):
        for s in (-1, 1): k.box((.09, .09, .34), T(lx, -.32 + s * .30, .05), ch=.015)
    for cx in (.37, .73): k.lathe([(.14, .27), (.155, .30), (.155, .60), (.14, .62), (.13, .56), (.0005, .555)], T(cx, -.32), 'steel', 11, False)
    milk_can(k, 1.25, -.32, .27, .85); milk_can(k, 1.72, -.32, .27, .85, .5)
    milk_can(k, .95, -2.75, 0, 1.15); milk_can(k, 1.42, -2.95, 0, 1.0, .8)
    # locomotive back: chimney, steam dome with whistle, safety valve
    stack(k, (-1.55, 0, 4.92), .26, 1.45); dm = T(.35, 0, 4.86); k.lathe([(.56, 0), (.50, .10), (.46, .42), (.34, .62), (.12, .72), (.0005, .74)], dm, 'softcopper', 16, False); k.lathe([(.60, .02), (.60, .10), (.50, .13)], dm, 'brass', 16, False); k.lathe([(.05, .70), (.05, .92), (.10, .96), (.10, 1.18), (.0005, 1.24)], dm, 'brass', 9, False)
    k.chimney(2.05, .55, 4.55, 6.15, .56)
    # the tail is the pump handle
    t0 = B.at(2.98, D(8)); k.lathe([(.0005, -.22), (.17, -.20), (.17, .20), (.0005, .22)], T(t0.x, 0, t0.z, rx=pi / 2), 'brass', 12, False); k.moving('tail', t0)
    pts = [t0 + Vector(p) for p in ((0, 0, 0), (.40, 0, .22), (.78, 0, .10), (.98, 0, -.35), (1.02, 0, -.95), (1.00, 0, -1.55))]; tube(k, pts, [.10, .095, .085, .075, .07, .065], 'softcopper', 9)
    for i in range(6): a = 2 * pi * i / 6; leaf(k, 'straw', pts[-1] + Vector((.03 * cos(a), .03 * sin(a), .12)), (cos(a) * .30, sin(a) * .30, -1), (-sin(a), cos(a), 0), .74, .26, .04, 0, .1, .10, 4)
    still(k); k.lathe([(.09, 0), (.12, .02), (.12, .10), (.09, .12)], T(*(pts[-1] - Vector((0, 0, .02)))), 'brass', 10, False)
    # yard
    name_board(k, -3.15, -3.55, 'cowsign'); C = crate(k, 2.35, -2.95, 0, -.12, .90, .62, .40)
    for i in range(6): V = C @ T(-.28 + .28 * (i % 3), -.13 + .27 * (i // 3), .24); k.lathe([(.075, 0), (.085, .03), (.085, .22), (.04, .31), (.04, .37), (.05, .38), (.0005, .39)], V, 'wool_cream', 8, False); k.lathe([(.046, .36), (.052, .375), (.052, .41), (.0005, .415)], V, 'wool_red' if i % 2 else 'wool_teal', 8, False)
    fence(k, [(3.5, -5.0), (9.5, -5.0), (9.5, 2.4), (3.9, 2.4)])
    yard(k, L.made(L.cow), T(5.3, -2.7, 0, rz=.35)); yard(k, L.made(L.cow, 'tan', 'fleece'), T(5.9, -.4, 0, rz=pi - .3)); hay(k, 4.9, 1.75); hay(k, 6.0, 1.8, 0, .2)
    k.hook('door', (x, f - 2.3, 0)); k.hook('serve', (1.3, -4.5, 0)); k.hook('lamp', (x + .76, f - .33, 3.72)); k.hook('window', (.98, -2.2, 3.55)); k.hook('light', (.5, -3.6, 2.6))
    greens(k, ((-2.7, -1.75, .42, 1), (-2.75, 1.7, .40, 0), (2.75, 1.6, .44, 1), (2.8, -1.7, .36, 0), (-4.75, -3.4, .38, 1), (9.1, -4.6, .42, 1), (3.9, -4.65, .34, 0), (9.2, 2.0, .40, 0)), ((-2.95, -1.9), (3.0, 1.75), (8.8, -4.7), (-4.6, -3.7)))
    return k


def yard(k, model, M):
    """The animals live in the game (site/livestock.js); --animals puts them into the picture."""
    if '--animals' in sys.argv: put(k, model, M)


def hay(k, x, y, z=0, rz=0.0):
    from farm import bale
    bale(k, x, y, z, rz)


# ------------------------------------------------------------------ 2. Snout & Steam
def pigfarm():
    k = Kit(223, lean=0, ground=0); k.light = True; r = k.rnd
    B = Hull([(-2.35, 1.80, .55, 4.15), (-1.7, 2.36, .16, 4.62), (-.5, 2.66, -.05, 4.82), (.9, 2.66, -.05, 4.78), (1.95, 2.24, .12, 4.42), (2.65, 1.50, .66, 3.80), (3.0, .85, 1.25, 3.20)], q=.94)
    k.lathe([(3.10, -.35), (3.04, .26), (2.94, .36), (2.2, .38)], T(.10, 0) @ flat(1, .93, 1), 'stone', 26, False)
    k.lathe([(2.98, .30), (2.90, .52), (2.45, .74), (1.6, .80), (.0005, .80)], T(.10, 0) @ flat(1, .93, 1), 'straw', 24, False)
    for i in range(46):
        a = 2 * pi * (i + r.random()) / 46; p = Vector((.10 + 2.68 * cos(a), 2.48 * sin(a), .63)); d = Vector((cos(a) * r.uniform(-.3, .7) - sin(a), sin(a) * r.uniform(-.3, .7) + cos(a), r.uniform(-.38, -.22))).normalized(); k.beam(p, p + d * r.uniform(.4, .7), .034, .022, 'straw', 0, (cos(a), sin(a), .01))
    loft(k, 'rosy', B, [-2.35, -2.15, -1.8, -1.2, -.5, .2, .9, 1.5, 2.1, 2.6, 2.85, 3.0], 24)
    for x in (-1.45, 1.55): band(k, B, x, .075, 'iron', .02)
    for x, a, rx, ry in ((2.05, 58, .46, .62), (.35, -58, .86, .74), (-1.95, 50, .30, .56), (-.75, 22, .46, .52), (1.05, -95, .50, .55)): patch(k, 'softcopper', B, x, D(a), rx, ry, .04, 13, .13, 8)
    # stubby legs, stretched out in the straw
    for x, y, rz in ((-3.05, -1.45, -.55), (-3.15, 1.30, .45), (2.30, -2.05, 2.15)):
        M = T(x, y, .52, rz=rz) @ T(ry=-pi / 2); k.lathe([(.50, -1.1), (.46, -.3), (.42, .32), (.0005, .34)], M, 'rosy', 12, False); k.lathe([(.34, .22), (.50, .26), (.50, .36), (.34, .40)], M, 'brass', 12, False)
        for s in (-1, 1): k.box((.46, .34, .50), M @ T(-.02, s * .20, .58), 'iron', .10, .01)
    # the head
    HM = T(-2.55, 0, 2.92, rz=pi + .30, ry=.04); q = HM.to_3x3()
    H = Hull([(-.75, 1.50, -1.55, 1.55), (-.2, 1.86, -1.85, 1.88), (.45, 1.80, -1.78, 1.76), (.95, 1.46, -1.45, 1.26), (1.25, 1.05, -1.12, .78)], HM, .94); loft(k, 'rosy', H, [-.75, -.5, -.2, .15, .5, .8, 1.05, 1.25], 24)
    X = HM @ T(1.08, 0, -.22, ry=pi / 2)
    k.lathe([(.92, -.10), (.90, .38), (.96, .62), (1.02, .70), (1.02, .84), (.94, .90), (.0005, .92)], X, 'rosy', 24, False)
    k.lathe([(.90, .06), (.98, .08), (.98, .20), (.90, .22)], X, 'brass', 24, False); k.lathe([(1.0, .64), (1.10, .68), (1.10, .82), (1.0, .90), (.93, .885)], X, 'softcopper', 24, False)
    rivets(k, [(X @ Vector((1.095 * cos(a), 1.095 * sin(a), .75)), X.to_3x3() @ Vector((cos(a), sin(a), 0))) for a in [2 * pi * i / 14 for i in range(14)]])
    for s in (-1, 1):                                                                         # the nostrils are lit windows, and steam comes out of them
        F = X @ T(-.05, s * .38, .90) @ flat(1.35, 1, 1); k.lathe([(.21, .02), (.0005, .03)], F, 'glow', 14, False); k.lathe([(.20, .0), (.20, .07), (.28, .07), (.29, .0)], F, 'brass', 14, False)
        k.box((.03, .42, .03), F @ T(0, 0, .045), 'timber', .005); k.box((.44, .03, .03), F @ T(0, 0, .045), 'timber', .005)
        big_eye(k, H, .74, s * D(56), 3.5, .55)
        e = H.at(-.10, s * D(38), -.05); d = q @ Vector((.62, -s * .62, .80)); fw = q @ Vector((1, 0, .25)); w = d.cross(fw); leaf(k, 'rosy', e, d, w, 1.55, 1.30, .09, .55, .16, .08); leaf(k, 'softcopper', e + (fw - d * fw.dot(d) / d.dot(d)).normalized() * .02 - d * .06, d, w, 1.18, .80, .05, .54, .14, .08)
        G = H.frame(.42, s * D(15), .10, .25); torus(k, .25, .075, G @ T(0, 0, .10), 'brass', 18, 7); k.lathe([(.27, -.34), (.27, .10)], G, 'leather', 16, False); k.lathe([(.24, .08), (.14, .13), (.0005, .14)], G, 'wool_teal', 14, False)
    line(k, [H.at(.42, D(a), .03) for a in range(24, 156, 12)], .055, 'leather', 5); line(k, [H.at(.42, D(-a), .03) for a in range(24, 156, 12)], .055, 'leather', 5)
    line(k, [H.at(1.12 - .10 * abs(i / 6 - 1) ** 2, D(132 + 96 * i / 12), .015) for i in range(13)], .04, 'dark', 5)                                    # a smile
    k.hook('steam', X @ Vector((0, .38, 1.1)))
    # the piggy bank: a brass slot, and the coin that got stuck
    s0 = T(.45, 0, 4.76); k.box((1.95, .62, .26), s0 @ T(0, 0, .02), 'brass', .06); k.box((1.65, .24, .05), s0 @ T(0, 0, .14), 'dark', .01)
    k.moving('coin', s0 @ Vector((.02, 0, .55))); c = s0 @ T(.02, 0, .55, rx=pi / 2 + .05)
    k.lathe([(.0005, -.06), (.62, -.06), (.64, -.09), (.76, -.09), (.78, 0), (.76, .09), (.64, .09), (.62, .06), (.0005, .06)], c, 'gold', 28, False)
    for s in (-1, 1): k.gear(.40, 8, .05, c @ T(0, 0, s * .075, rx=-pi / 2) @ T(0, -.025, 0), 'gold', .50)
    still(k)
    # door and window in the side
    x, f, z = -.62, -3.06, .40; k.prism([(-.74, .1), (.74, .1), (.74, 2.46), (-.74, 2.46)], 1.0, T(x, f), 'plaster'); k.door(T(x, f), 0, z, .98, 1.78); k.lamp(T(x, f), .80, 2.05)
    tiled_porch(k, x, f - .42, -1.7, 2.46, .86, .96)
    for s in (-1, 1): k.beam((x + s * .80, f - .02, 1.72), (x + s * .80, f - .44, 2.36), .11, .11, out=(1, 0, 0)); k.beam((x + s * .80, f - .52, 2.44), (x + s * .80, -2.2, 2.44), .13, .13, out=(0, 0, 1))
    k.box((1.78, .13, .13), T(x, f - .42, 2.44))
    wx, wy = 1.10, -2.78; W = T(wx, wy); k.box((1.50, .80, 1.42), T(wx, wy + .41, 1.74), 'plaster', .05); k.window(W, 0, 1.30, 1.0, .92, 3, 2); k.box((1.84, .24, .16), W @ T(0, .02, 2.48)); k.box((1.74, .44, .11), W @ T(0, -.14, 1.18), 'boards', .03)
    for s in (-1, 1): k.beam(W @ Vector((s * .60, .10, .86)), W @ Vector((s * .60, -.24, 1.16)), .11, .11, out=(1, 0, 0))
    for i, (tx, tr) in enumerate(((-.60, .13), (-.28, .10), (.50, .14), (.72, .09))): truffle(k, W @ T(tx, -.22, 1.23), tr)
    k.box((1.60, .58, .10), W @ T(0, -.14, 2.60, rx=.35), 'paint', .02)
    for px, a in ((-.3, -86), (1.9, -80)):
        P = B.frame(px, D(a), .02); k.lathe([(.32, -.12), (.32, .06)], P, 'glow', 14); k.lathe([(.30, .03), (.44, .02), (.44, .10), (.37, .15), (.30, .10)], P, 'brass', 14, False)
        for t in (0, pi / 2): k.box((.62, .05, .05), P @ T(0, 0, .09, rz=t), 'timber', .01)
    # the curly tail is the heating coil: from the boiler, once around itself, and out through the trumpet
    k.lathe([(.62, -.05), (.62, .06), (.42, .12), (.20, .14)], T(2.96, 0, 2.25, ry=pi / 2), 'brass', 16, False)
    n = 40; pts = [Vector((3.05 + 1.10 * i / n, .50 * sin(2 * pi * 2.25 * i / n), 2.30 + .50 * (1 - cos(2 * pi * 2.25 * i / n)) + .30 * i / n)) for i in range(n + 1)]; e = pts[-1]
    pts += [e + Vector(v) for v in ((.16, -.04, .30), (.18, -.06, .75), (.18, -.06, 1.25))]; tube(k, pts, [.17 - .0012 * i for i in range(len(pts))], 'softcopper', 10); e = pts[-1]
    k.lathe([(.12, -.08), (.13, .10), (.28, .42), (.30, .46), (.24, .46), (.10, .15)], T(*e), 'brass', 12, False); k.lathe([(.18, .30), (.0005, .31)], T(*e), 'dark', 10, False); k.hook('smoke', e + Vector((0, 0, .7)))
    b = boiler(k, 4.25, 1.75, .74, 1.25, .40); k.pipe([b + Vector((0, -.1, -.06)), (4.25, 1.65, 3.10), (4.17, .52, 3.10)], .08, 'softcopper')
    k.block((.40, .40, .66), T(4.95, 1.65, .28)); k.moving('millwheel', (4.95, 1.40, .78)); k.wheel(.46, .10, T(4.95, 1.35, .78)); still(k); k.cyl(.045, .50, T(4.95, 1.30, .78, rx=-pi / 2), 'steel', 8); k.beam((4.60, 1.55, .80), (4.97, 1.55, .80), .06, .06, 'brass', .01)
    # the warm mud bath
    cx, cy = 4.55, -2.05; ring = 17
    for i in range(ring):
        a = 2 * pi * i / ring; R = 1 + .05 * sin(a * 3 + .6); k.block((.62, .44, .36), T(cx + 1.78 * R * cos(a), cy + 1.42 * R * sin(a), .10, rz=S.math.atan2(1.42 * cos(a), -1.78 * sin(a))))
    k.lathe([(1.72, -.1), (1.72, .17), (1.2, .20), (.6, .185), (.0005, .20)], T(cx, cy) @ flat(1, .80, 1), 'mud', 24, False)
    for bx, by, br in ((-.9, .35, .13), (-.55, .62, .09), (.95, .48, .12), (1.15, -.10, .08), (-.98, -.32, .10), (.30, .80, .07)): ball(k, br, T(cx + bx, cy + by, .20) @ flat(1, 1, .8), 'mud', 10, 6)
    k.pipe([(4.25, 1.10, .60), (4.25, .42, .60), (4.25, .42, 1.15), (4.25, -.35, 1.15), (4.25, -.62, .92)], .10, 'softcopper', 9); k.lathe([(.075, .20), (.09, .85)], T(4.25, -.62, 0), 'mud', 8)
    k.block((.34, .34, .3), T(4.25, .42, .05)); k.lathe([(.05, .1), (.05, .55)], T(4.25, .42), 'iron', 7)
    p = L.made(L.pig); yard(k, p, T(cx - .15, cy - .15, -.08, rz=.25)); yard(k, L.made(L.pig), T(2.5, -4.35, 0, rz=-.35)); yard(k, L.made(L.pig), T(-2.0, -4.55, 0, rz=pi + .25) @ S.Matrix.Scale(.72, 4))
    fence(k, [(2.9, -5.6), (9.1, -5.6), (9.1, 2.6), (5.7, 2.6)])
    # yard
    name_board(k, -4.85, -3.35, 'pigsign'); C = crate(k, 2.35, -3.25, 0, .10, .84, .60, .44, 'soil')
    for i, (tx, ty, tr) in enumerate(((-.22, -.12, .13), (.06, -.10, .15), (.26, .08, .12), (-.10, .14, .13), (.05, .03, .11))): truffle(k, C @ T(tx, ty, .36 + .05 * (i == 4)), tr)
    k.barrel(-2.0, -3.05, 0, .30, .74); k.lathe([(.25, .70), (.0005, .72)], T(-2.0, -3.05), 'apple', 10, False)
    for i in range(6): ball(k, .085, T(-2.0 + .14 * cos(i * 1.2), -3.05 + .14 * sin(i * 1.2), .76 + .03 * (i % 2)), 'apple', 8, 5)
    k.hook('door', (x, f - 1.0, 0)); k.hook('serve', (wx, -3.8, 0)); k.hook('lamp', (x + .80, f - .33, 1.95)); k.hook('window', (wx, -3.0, 1.76)); k.hook('light', (.2, -4.2, 2.2))
    greens(k, ((-2.75, -2.7, .42, 1), (-2.6, 2.6, .44, 1), (.4, 2.95, .42, 0), (2.4, 2.35, .44, 1), (5.4, 2.4, .38, 0), (8.7, -5.2, .42, 1), (-6.35, -3.2, .38, 1), (8.7, 2.2, .36, 0), (3.1, -3.7, .34, 0)), ((-2.9, -2.95), (2.6, 2.6), (8.4, -5.25), (-6.2, -3.5), (.1, 3.1)))
    return k


def truffle(k, M, r):
    """What the pigs dig up: a dark knobbly lump."""
    q = k.rnd; n = 8; prof = [(.0005, 0), (.75, .12), (1.0, .62), (.80, 1.15), (.0005, 1.42)]
    k.lathe([(a * r, b * r) for a, b in prof], M @ flat(1.1, .92, 1), 'mud', n, False)
    for i in range(4): a = i * 1.7; ball(k, r * .36, M @ T(.72 * r * cos(a), .66 * r * sin(a), (.45 + .22 * i) * r), 'mud', 6, 4)


# ------------------------------------------------------------------ 3. Wool & Whistle
def goatfarm():
    k = Kit(237, lean=0, ground=0); k.light = True; r = k.rnd
    # the crag: one tall block with the rooms inside, and ledges for the goats
    top = 2.72; k.plinth(-1.95, -1.62, 1.95, 1.62, top, .06); k.plinth(1.95, -1.05, 3.35, 1.55, 1.72, .05); k.plinth(3.35, -.80, 4.70, 1.35, .82, .05); k.plinth(-2.75, -.55, -1.95, 1.45, 1.15, .05)
    for sx in (-1, 1):
        for sy in (-1, 1): k.quoins(sx * 2.03, sy * 1.70, sx, sy, .02, top - .02)
    for x0, y0, x1, y1, z in ((1.98, -1.0, 3.32, 1.50, 1.72), (3.40, -.76, 4.66, 1.31, .82), (-2.72, -.50, -1.98, 1.40, 1.15)): k.box((x1 - x0, y1 - y0, .14), T((x0 + x1) / 2, (y0 + y1) / 2, z + .03), 'turf', .06, .015)      # grass on the ledges
    # joists and the deck she stands on
    for i in range(6): k.box((.18, 3.95, .20), T(-1.85 + .74 * i, 0, top + .08), ch=.03)
    for i in range(13): k.box((4.45, .285, .09), T(0, -1.83 + .305 * i, top + .22), 'boards', .018)
    dz = top + .265
    # legs close together, as goats stand on a peak
    for x in (-.98, .98):
        for s in (-1, 1):
            y = s * .72; k.lathe([(.27, dz + .30), (.22, dz + .55), (.25, dz + .95), (.40, dz + 1.75)], T(x, y), 'plaster', 12, False); k.lathe([(.36, dz - .02), (.32, dz + .30), (.26, dz + .36)], T(x, y), 'iron', 12, False); k.lathe([(.27, dz + .30), (.33, dz + .33), (.33, dz + .42), (.25, dz + .45)], T(x, y), 'brass', 12, False)
            K = T(x, y + s * .20, dz + .82, rx=-s * pi / 2); k.lathe([(.20, 0), (.20, .08), (.0005, .10)], K, 'softcopper', 11, False)
    # the body, and the fleece in rows of locks
    up = dz + 1.05
    B = Hull([(-1.75, .70, up + .30, up + 2.10), (-1.35, 1.08, up + .04, up + 2.24), (-.4, 1.30, up - .10, up + 2.06), (.6, 1.34, up - .08, up + 2.02), (1.45, 1.10, up + .10, up + 2.16), (1.85, .62, up + .55, up + 1.98)])
    loft(k, 'plaster', B, [-1.75, -1.55, -1.2, -.6, 0, .6, 1.2, 1.6, 1.85], 18); inside = B.mid; R = 1.22
    def fleece(s):
        def f(u, v):
            a = u / R; e = 1.72
            if a <= e: return B.at(v, s * a)
            p = B.at(v, s * e); return p + Vector((0, 0, -(a - e) * R))
        return f
    for row, (u, Ln, n, w) in enumerate(((2.00, .92, 8, .52), (1.52, .88, 9, .48), (1.04, .84, 8, .52), (.56, .84, 9, .48), (.10, .84, 8, .52))):
        for s in (-1, 1):
            for i in range(n):
                v = -1.62 + 3.30 * (i + r.uniform(-.12, .12)) / (n - 1); feather(k, fleece(s), u, v, Ln * r.uniform(.94, 1.08), w * 1.08, 'softcopper' if r.random() < .05 else 'plaster', inside, 1, 1, .08, .03, .26)
    for row, (z, n) in enumerate(((.62, 5), (1.05, 4), (1.48, 4))):                      # locks over her back end
        for i in range(n): y = (i - (n - 1) / 2) * .46; p = Vector((1.86 - .12 * abs(y), y, up + z + .42)); leaf(k, 'plaster', p, (.22, y * .1, -1), (0, 1, 0), .84, .54, .045, -.02, .10, .20, 4, .85)
    # the biggest winding key on the island
    kp = B.at(.55, 0) + Vector((0, 0, -.06)); k.moving('spool', kp); winding_key(k, Matrix.Translation(kp), 2.5); still(k)
    # neck and scarf
    N = Hull([(-.5, .92, -.98, .86), (.1, .72, -.78, .66), (.8, .54, -.58, .50), (1.6, .46, -.48, .46)], T(-1.45, 0, up + 1.45, rz=pi, ry=-1.02)); loft(k, 'plaster', N, [-.5, -.1, .3, .8, 1.2, 1.6], 16)
    for u, n in ((.98, 9), (.42, 11)):
        for i in range(n):
            a = 2 * pi * (i + .5 * (n % 2)) / n; g = lambda p, v: N.at(p, v); W = N.rings[1][1] if u < .7 else .56
            feather(k, g, u, a, .80, 2 * pi * W / n * 1.15, 'plaster', N.mid, 1 / W, -1, .10, .03, .26)
    sc = N.M @ T(1.08, 0, 0, ry=pi / 2)
    for z, m in ((-.02, 'wool_teal'), (.17, 'wool_cream'), (.34, 'wool_teal')): torus(k, .56, .125, sc @ T(0, 0, z) @ flat(1, .95, 1), m, 20, 7)
    e = N.at(1.02, D(100), .10); k.moving('board', e)
    for i in range(6): p = e + Vector((.05 * i, -.10 - .03 * i, -.02 - .235 * i)); k.box((.36, .10, .25), T(p.x, p.y, p.z, rx=-.12), 'wool_cream' if i % 3 == 1 else 'wool_teal', .03, .01)
    for t in range(4): k.lathe([(.012, -.22), (.030, 0)], T(p.x - .13 + .087 * t, p.y - .02, p.z - .10), 'wool_teal', 5)
    still(k)
    # the head
    hz = up + 2.98; HM = T(-2.42, 0, hz, rz=pi + .32, ry=.26); q = HM.to_3x3()
    H = Hull([(-.58, .42, -.46, .56), (-.2, .60, -.60, .70), (.35, .56, -.60, .56), (.85, .40, -.54, .26), (1.30, .34, -.48, .08), (1.52, .24, -.38, .0)], HM); loft(k, 'plaster', H, [-.58, -.45, -.2, .1, .4, .7, 1.0, 1.3, 1.46, 1.52], 18)
    patch(k, 'softcopper', H, .78, 0, .52, .27, .03, 14, .05, 9)                       # a copper plate down her nose
    line(k, [H.at(1.40 - .30 * abs(i / 5 - 1) ** 2, D(116 + 128 * i / 10), .008) for i in range(11)], .022, 'dark', 5)
    for s in (-1, 1):
        F = H.frame(1.40, s * D(60), .0, .8); k.lathe([(.075, .0), (.06, .02), (.0005, .022)], F @ flat(.8, 1.4, 1), 'dark', 9, False)
        big_eye(k, H, .40, s * D(62), 2.5, .30)
        ear = H.at(-.16, s * D(76), -.07); leaf(k, 'plaster', ear, q @ Vector((-.12, -s, -.02)), q @ Vector((s, 0, 0)), .95, .40, .06, .42); leaf(k, 'rosy', ear + q @ Vector((.05, -s * .10, .03)), q @ Vector((-.08, -s, -.02)), q @ Vector((s, 0, 0)), .72, .22, .04, .40)
        c0 = q @ Vector((0, 0, 1)); c = HM @ Vector((-.08, -s * .30, .50)); m = 22; pts = []                       # horns: a ribbed curl that ends in a whistle
        for i in range(m + 1): t = i / m * 4.35; rr = .74 - .055 * t; pts.append(c + q @ Vector((-.74 + rr * cos(t), -s * (.10 * t + .035 * t * t), rr * sin(t) * 1.05)))
        tube(k, pts, [.215 - .0055 * i for i in range(m + 1)], 'brass', 10)
        for i in range(2, m, 3): d = (pts[i + 1] - pts[i - 1]).normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4(); d.translation = pts[i]; torus(k, .205 - .0055 * i, .040, d, 'softcopper', 12, 5)
        d = (pts[-1] - pts[-2]).normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4(); d.translation = pts[-1]; k.lathe([(.09, -.03), (.10, .08), (.24, .34), (.27, .37), (.22, .37), (.08, .10)], d, 'softcopper', 12, False); k.lathe([(.15, .24), (.0005, .25)], d, 'dark', 10, False)
        if s > 0: k.hook('steam', d @ Vector((0, 0, .5)))
    for i in range(5): a = 2 * pi * i / 5; leaf(k, 'straw', HM @ Vector((.62 + .06 * cos(a), .07 * sin(a), -.50)), (cos(a) * .10, sin(a) * .10, -1), (-sin(a), cos(a), 0), .74 - .06 * (i % 2), .22, .04, 0, .1, .08, 4)
    for i in range(5): leaf(k, 'plaster', H.at(-.12, D(-24 + 12 * i), .02), q @ Vector((1, (i - 2) * -.14, .16)), q @ Vector((0, 1, 0)), .46, .20, .035, .35)
    leaf(k, 'plaster', B.at(1.72, 0), (.55, 0, .9), (0, 1, 0), .85, .55, .06, 0, .15, .15)
    # porthole in the fleece, lit
    P = B.frame(.35, D(62), .20); k.lathe([(.50, -.25), (.50, .02), (.36, .06), (.36, -.05)], P, 'softcopper', 16, False); k.lathe([(.37, -.04), (.0005, -.01)], P, 'glow', 16, False); k.lathe([(.32, .0), (.32, .07), (.40, .10), (.42, .02)], P, 'brass', 16, False)
    for t in (0, pi / 2): k.box((.64, .05, .05), P @ T(0, 0, .03, rz=t), 'timber', .01)
    # the door in the crag, window, name
    f = -1.70; k.door(T(-.72, f), 0, .38, 1.0, 1.72); k.lamp(T(-.72, f), .92, 1.90); k.window(T(1.02, f), 0, 1.02, .92, .80, 3, 2, False)
    k.signboard(T(0, -2.02, top - .08), 3.55, .50, 0, 'goatsign', 1)
    for s in (-1, 1): k.beam((s * 1.55, -1.60, top - .60), (s * 1.55, -2.0, top - .12), .11, .11, out=(1, 0, 0))
    B2 = T(.2, 1.70, 0, rz=pi); k.window(B2, 0, 1.02, .86, .80)
    # a ladder from the ledge, a rail at the back
    for y in (-.30, .10): k.beam((2.92, y, 1.70), (2.12, y, 3.30), .08, .10, out=(1, 0, 1))
    for i in range(5): t = (i + .7) / 5.6; k.box((.06, .46, .06), T(2.92 - .80 * t, -.10, 1.70 + 1.60 * t), ch=.012)
    k.chimney(2.62, 1.05, 1.6, 4.55, .58)
    # the great wheel spins the wool, a small boiler turns it
    wx, wy, wz, wr = -3.55, -2.05, 1.62, 1.32
    for s in (-1, 1):
        y = wy + s * .30
        for t in (-1, 1): k.beam((wx + t * .72, y, -.05), (wx + t * .05, y, wz + .18), .13, .13, out=(0, 1, 0))
        k.box((.30, .13, .30), T(wx, y, wz + .04), ch=.04); k.box((1.10, .11, .11), T(wx, y, .52), ch=.02)
    k.box((2.60, .20, .16), T(wx + .62, wy, .30), ch=.03); k.cyl(.055, .86, T(wx, wy + .43, wz, rx=pi / 2), 'steel', 9)
    k.moving('millwheel', (wx, wy, wz)); X = T(wx, wy, wz, rx=pi / 2)
    k.lathe([(wr - .15, -.07), (wr, -.07), (wr - .03, 0), (wr, .07), (wr - .15, .07), (wr - .15, -.07)], X, 'boards', 30, False); torus(k, wr - .005, .022, X, 'wool_teal', 30, 4); k.lathe([(.17, -.16), (.20, -.10), (.20, .10), (.17, .16)], X, 'brass', 12)
    for i in range(10): a = 2 * pi * i / 10; k.lathe([(.035, .16), (.050, .40), (.030, .62), (.050, .85), (.035, wr - .10)], X @ T(rz=a) @ T(ry=pi / 2), 'timber', 6)
    still(k)
    bx = wx + 1.78; k.box((.20, .30, 1.30), T(bx, wy, .60), ch=.04); k.box((.16, .62, .14), T(bx, wy, 1.28), ch=.03); k.lathe([(.05, -.30), (.05, -.22), (.17, -.20), (.17, -.17), (.09, -.14), (.13, 0), (.09, .14), (.17, .17), (.17, .20), (.05, .22), (.05, .30)], T(bx, wy, 1.50, ry=0, rx=pi / 2), 'wool_red', 12, False)      # the bobbin
    for s in (-1, 1): k.box((.08, .07, .34), T(bx, wy + s * .26, 1.46), ch=.012)
    for s in (-1, 1): a = 1.62 if s > 0 else 1.72; line(k, [(wx + s * .05 + wr * cos(a), wy, wz + s * wr * .985), (bx - .02, wy, 1.50 + s * .10)], .016, 'wool_teal', 4)
    ey = Vector((-1.95, -1.92, 3.42)); line(k, [(bx, wy, 1.60), (-1.90, wy + .04, 2.6), ey, (-1.45, -1.10, up + .20)], .020, 'wool_cream', 5); torus(k, .09, .025, T(ey.x, ey.y, ey.z, ry=pi / 2), 'brass', 10, 5); k.beam((-1.95, -1.80, top + .15), (-1.95, -1.86, ey.z - .07), .06, .06, 'iron', .01)
    boiler(k, wx + .15, -.55, .62, 1.0, .32); k.pipe([(wx + .15, -.40, .90), (wx + .15, -.40, 1.95)], .085, 'iron', 9); k.lathe([(.09, 0), (.17, .14), (.17, .20), (.09, .20)], T(wx + .15, -.40, 1.92), 'softcopper', 10, False); k.pipe([(wx + .15, -1.12, .62), (wx + .15, -1.70, .62), (wx + .15, -1.70, wz)], .05, 'softcopper')
    # yarn, ready to sell
    for cx, cy, s0 in ((1.10, -2.45, 1.0), (1.95, -2.25, .82)):
        k.lathe([(.26 * s0, 0), (.38 * s0, .36 * s0), (.42 * s0, .38 * s0), (.36 * s0, .34 * s0), (.0005, .22 * s0)], T(cx, cy), 'straw', 14, False); torus(k, .39 * s0, .035, T(cx, cy, .37 * s0), 'straw', 14, 5)
        for i, m in enumerate(('wool_teal', 'wool_red', 'wool_cream', 'wool_gold')): a = i * pi / 2 + .5; yarn(k, T(cx + .17 * s0 * cos(a), cy + .17 * s0 * sin(a), .42 * s0 + .03 * (i % 2)), .165 * s0, m)
    yarn(k, T(.46, -2.75, .15), .16, 'wool_red'); line(k, [(.46 - .05 * i, -2.90 - .02 * i + .13 * sin(i * .75), .012) for i in range(16)], .014, 'wool_red', 4)
    # goats, everywhere but in the paddock
    yard(k, L.made(L.goat), T(2.62, -.62, 1.82, rz=.5) @ S.Matrix.Scale(.92, 4)); yard(k, L.made(L.goat), T(4.05, .20, .92, rz=pi - .4)); yard(k, L.made(L.goat, 'tan'), T(3.35, -2.55, 0, rz=-.35)); yard(k, L.made(L.goat), T(4.6, -3.4, 0, rz=.9) @ S.Matrix.Scale(.68, 4))
    fence(k, [(2.7, -5.4), (8.7, -5.4), (8.7, 2.2), (4.9, 2.2)])
    k.hook('door', (-.72, f - 1.0, 0)); k.hook('serve', (1.02, f - 1.3, 0)); k.hook('lamp', (.20, f - .33, 1.8)); k.hook('window', (1.02, f - .2, 1.42)); k.hook('light', (.2, -3.2, 2.2))
    greens(k, ((-2.25, -1.75, .42, 1), (2.25, -1.35, .40, 0), (-2.9, 1.65, .44, 1), (.9, 1.95, .40, 0), (3.6, 1.75, .44, 1), (4.95, 1.0, .36, 0), (8.3, -5.0, .42, 1), (-4.9, -2.4, .38, 1), (3.1, -5.05, .34, 0)), ((-2.5, -1.8), (3.9, 1.9), (8.0, -5.1), (-4.8, -2.7), (1.2, 2.1)))
    k.ivy([(1.86, -1.74, .0), (1.80, -1.76, .9), (1.72, -1.76, 1.6), (1.82, -1.76, 2.3)], (0, -1, 0))
    return k


def yarn(k, M, r, mat):
    """A ball of yarn with a few turns you can see."""
    ball(k, r, M, mat, 12, 7)
    for i in range(3): torus(k, r * .985, r * .10, M @ T(rx=.9 * i + .3, ry=1.1 * i), mat, 14, 4)


def goods(k):
    """What the animals give, one node each, lying on the ground: waits beside the counter in the game (layGoods in site/livestock.js)."""
    k.moving('milk', (0, 0, 0)); milk_can(k, 0, 0, 0, .82)
    k.moving('truffle', (0, 0, 0)); truffle(k, T(), .17)
    k.moving('wool', (0, 0, 0)); yarn(k, T(0, 0, .19), .19, 'wool_cream')
    still(k)


def export_goods():
    k = S.Kit(5); k.light = True; goods(k); root = S.to_blender(k, 'farmgoods', S.materials('plain'))
    for o in list(root.children):
        if o.type == 'MESH' and not o.data.polygons: S.bpy.data.objects.remove(o)
    print({o.name: S.tris(o) if o.children else sum(len(p.vertices) - 2 for p in o.data.polygons) for o in root.children})
    S.bpy.ops.export_scene.gltf(filepath=os.path.join(S.ROOT, 'site', 'assets', 'shops', 'farmgoods.glb'), export_format='GLB', export_yup=True, export_image_format='NONE', export_apply=True)


def icons():
    from PIL import Image
    S.MATS = {m: v for m, v in S.MATS.items() if not v[0] or os.path.exists(os.path.join(S.TEX, v[0] + '_color.png'))}      # the other shops' boards may not be baked here
    def take(name, at, yaw, pitch, dist, build):
        S.bpy.ops.wm.read_factory_settings(use_empty=True); S.to_blender(build, name, S.materials('library')); S.stage(False)
        S.shot('/tmp/icon.png', at, yaw, pitch, dist, (288, 288), 50)
        Image.open('/tmp/icon.png').convert('RGB').resize((144, 144), Image.LANCZOS).save(os.path.join(S.ROOT, 'site', 'assets', 'shops', name + '.webp'), quality=82, method=6)
    def one(f): k = S.Kit(5); f(k); return k
    take('milk', (0, 0, .30), -20, 14, 1.5, one(lambda k: milk_can(k, 0, 0)))
    take('truffle', (0, 0, .13), -20, 24, .85, one(lambda k: (truffle(k, T(-.08, 0, 0), .16), truffle(k, T(.16, -.10, 0), .11))))
    take('wool', (0, 0, .16), -20, 22, 1.0, one(lambda k: (yarn(k, T(-.09, 0, .17), .17, 'wool_cream'), yarn(k, T(.16, -.12, .11), .11, 'wool_teal'))))
    for name in BUILD: yaw, pitch, dist = VIEWS['hero']; take(name, AIM[name], yaw, pitch, dist * .86, BUILD[name]())


BUILD = {'cowfarm': cowfarm, 'pigfarm': pigfarm, 'goatfarm': goatfarm}
VIEWS = {'hero': (-28, 12, 19.5), 'front': (0, 8, 21), 'right': (55, 16, 21), 'back': (160, 18, 21), 'left': (-80, 12, 21), 'top': (-20, 52, 23), 'face': (-46, 8, 9), 'work': (-6, 10, 9), 'game': (-24, 30, 22)}
AIM = {'cowfarm': (.2, -.8, 2.9), 'pigfarm': (.3, -.8, 2.2), 'goatfarm': (.8, -.8, 3.9)}
LAMPS = {'cowfarm': [((.4, -3.4, 3.3), 26), ((.6, -1.6, 1.3), 14), ((-1.6, -4.8, 2.4), 24)], 'pigfarm': [((.2, -3.9, 1.9), 22), ((1.2, -3.7, 2.0), 14), ((-3.6, -4.4, 2.6), 24)], 'goatfarm': [((.2, -2.5, 1.8), 22), ((-1.9, -3.2, 2.0), 16), ((1.2, -3.4, 1.9), 14)]}

if __name__ == '__main__' and '--goods' in sys.argv: export_goods()
elif __name__ == '__main__' and '--icons' in sys.argv: icons()
elif __name__ == '__main__':
    AIM['work'] = {'cowfarm': (1.7, -1.2, 1.5), 'pigfarm': (3.7, -1.8, 1.9), 'goatfarm': (-1.6, -1.6, 1.7)}.get(sys.argv[sys.argv.index('--only') + 1]) if '--only' in sys.argv else (0, 0, 2)
    AIM['face'] = {'cowfarm': (-3.2, -.7, 4.6), 'pigfarm': (-2.6, -.6, 3.0), 'goatfarm': (-1.8, -.7, 6.7)}[sys.argv[sys.argv.index('--only') + 1]] if '--only' in sys.argv else (0, 0, 3)
    main(BUILD, ','.join(BUILD), LAMPS, VIEWS, AIM)
