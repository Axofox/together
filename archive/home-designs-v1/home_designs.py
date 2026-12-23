"""More designs for the homes of level 3, 4 and 5: four each, next to the first one in tools/homes.py.

Same kit, same locked style (style/SHOPS_STYLE.md) and the same plot. In every design the front door keeps its place and
the teapot sits on the chimney, so a home is still the same home after an upgrade. A home gets one of the five designs of
its level at random: `designOf` in site/homes.js, which also holds the solid parts of every design.

Level 3, two floors and a warm-water tank: b tall gable, c dormers, d turret, e balcony.
Level 4, stone and a steam engine: b two gables, c roof terrace, d round tower, e long house.
Level 5, a golden teapot and one grand machine: b clock tower, c airship, d glass dome, e windmill.

Run: python3 tools/home_designs.py [--macro] [--export] [--shots clay|paint] [--only home3b,home5c] [--size 700]
"""
import math
from math import cos, pi, sin

from homes import DOOR, VIEWS, X, Y, barrel_tap, flowerbox, greens, kept, path, porch, small_gear, still, tank, teapot
from shops import Kit, Swoop, T, Vector, boiler, fence, gable, lean_roof, main, swoop_roof, vane, walls

FRONT_FENCE = (((-4.1, -3.0), (-1.75, -3.0)), ((-.25, -3.0), (5.0, -3.0)))


# ------------------------------------------------------------------ parts the designs share
def stone_floor(k, box, base, mid, mat='plaster', skip=()):
    """The ground floor: field stone below, plaster or stone walls, dressed corners. skip: corners another part covers, as (sx, sy)."""
    x0, y0, x1, y1 = box
    k.plinth(x0, y0, x1, y1, base)
    F = walls(*box)
    for W, L in F.values(): k.box((L, .20, mid - base), W @ T(0, .10, (mid + base) / 2), mat, .05)
    for sx, x in ((-1, x0), (1, x1)):
        for sy, y in ((-1, y0), (1, y1)):
            if (sx, sy) not in skip: k.quoins(x, y, sx, sy, base, mid - .10)
    return {n: F[n][0] for n in F}


def entrance(k, front, base, window=.88, shutters=True):
    """The door everybody knows, its lamp, and the window beside it. x on the front wall of the first room."""
    k.door(front, DOOR, base, .96, 1.90)
    k.lamp(front, DOOR + .98, 2.04)
    k.hook('door', (DOOR, -Y, 0)); k.hook('lamp', (DOOR + .98, -Y - .33, 1.95)); k.hook('light', (.2, -Y - 1.4, 2.3))
    if window is not None:
        k.window(front, window, 1.12, .84, .90, 2, 2, shutters); k.hook('window', (window, -Y - .15, 1.55))


def timber_floor(k, box, mid, top, mat='plaster', braces=True, joists=True):
    """A timber-framed floor: sill, plate, posts, and braces in the corners."""
    x0, y0, x1, y1 = box; U = walls(*box)
    if joists:
        n = max(3, round((x1 - x0) / .95))
        for i in range(n):
            x = x0 + .22 + (x1 - x0 - .44) * i / (n - 1); k.box((.18, y1 - y0 + .20, .19), T(x, (y0 + y1) / 2, mid - .07), ch=.035)
    for side, (W, L) in U.items():
        if side in ('left', 'right'): W = W @ T(0, -.006, .006)
        h = L / 2
        k.prism([(-h, mid + .04), (h, mid + .04), (h, top), (-h, top)], .12, W @ T(0, .02), mat, 'up' if mat == 'boards' else 'flat')
        k.box((L + .18, .25, .22), W @ T(0, .02, mid + .11)); k.box((L + .18, .23, .19), W @ T(0, .02, top - .12))
        for x in (-h + .04, h - .04): k.box((.23, .23, top - mid - .06), W @ T(x, .015, (top + mid) / 2 - .03), ch=.04)
        if braces:
            for s in (-1, 1): k.beam(W @ Vector((s * (h - .12), -.01, mid + .78)), W @ Vector((s * (h - .62), -.01, mid + .24)), .13, .13, out=(W.to_3x3() @ Vector((0, -1, 0))))
    return {n: U[n][0] for n in U}


def roof_x(k, box, top, rise, over=.58, left=.42, right=.44, mat='boards', tie=True):
    """A roof with its ridge along the front, gables to the left and right."""
    x0, y0, x1, y1 = box; hy = (y1 - y0) / 2; R = Swoop(hy, over, top, rise); F = walls(*box)
    for side in ('left', 'right'):
        W = F[side][0] @ T(0, .014, .006); gable(k, R, hy, top - .02, W, mat)
        if tie: k.box((2 * R.at(top + .18), .22, .18), W @ T(0, -.04, top + .09))
    swoop_roof(k, R, x0 - left, x1 + right, T(0, (y0 + y1) / 2))
    return R


def roof_y(k, box, top, rise, over=.58, front=.46, back=.42, mat='plaster', tie=True):
    """A roof with its gable to the front."""
    x0, y0, x1, y1 = box; hx = (x1 - x0) / 2; R = Swoop(hx, over, top, rise); F = walls(*box)
    for side in ('front', 'back'):
        W = F[side][0] @ T(0, .02); gable(k, R, hx, top - .02, W, mat)
        if tie: k.box((2 * R.at(top + .18), .22, .18), W @ T(0, -.04, top + .09))
    swoop_roof(k, R, -y1 - back, -y0 + front, T((x0 + x1) / 2, 0, 0, rz=-pi / 2))
    return R


def dormer(k, x, y0, z0, z1, half, rise, back):
    """A little house on the roof, with one window and its own gable."""
    G = T(x, y0); S = Swoop(half, .30, z1, rise)
    k.prism([(-half, z0), (half, z0), (half, z1 + .02), (-half, z1 + .02)], back - y0, G, 'plaster')
    gable(k, S, half - .02, z1 - .02, G @ T(0, -.008), 'plaster')
    for s in (-1, 1): k.box((.15, .18, z1 - z0), G @ T(s * (half - .03), .0, (z1 + z0) / 2))
    k.box((2 * half + .10, .20, .15), G @ T(0, -.01, z1 + .0)); k.box((2 * half + .10, .20, .14), G @ T(0, -.01, z0 + .06))
    k.window(G, 0, z0 + .30, half * 1.0, z1 - z0 - .52)
    swoop_roof(k, S, -back + .1, -y0 + .34, T(x, 0, 0, rz=-pi / 2))
    return S


def cone(k, x, y, r, z, h, n=14, over=.34, tip='brass'):
    """A pointed tiled roof that swings out at the eave. n=4: a square one, r is half its side."""
    turn, f = (pi / 4, math.sqrt(2)) if n == 4 else (0, 1)
    R = (r + over) * f; M = T(x, y, 0, rz=turn)
    at = lambda u: z + h * (.72 * (1 - u) ** 1.9 + .28 * (1 - u))
    k.lathe([(r * f * .90, z + .16), (R - .03, z - .05), (R + .02, z + .03), (R, z + .07)], M, 'timber', n, False)
    low, high = [1, .84, .68, .52], [.52, .36, .20, .08, .02]
    k.lathe([(R * u, at(u) + .06) for u in low], M, 'roof', n, False)              # two rings of tiles, so they stay about the same size up to the tip
    k.lathe([(R * u, at(u) + .06) for u in high], M, 'roof', n, False)
    if n == 4:
        for i in range(4):
            a = turn + i * pi / 2; us = low + high[1:]
            pts = [Vector((x + R * u * cos(a), y + R * u * sin(a), at(u) + .07)) for u in us]
            for p, q in zip(pts, pts[1:]): k.beam(p, q, .16, .10, 'clay', .02, (cos(a), sin(a), 1))
    else: k.lathe([(R * .54, at(.54) + .03), (R * .55 + .02, at(.54) + .07), (R * .50 + .02, at(.50) + .11), (R * .49, at(.50) + .07)], M, 'softcopper', n, False)
    t = at(.02)
    k.lathe([(.01, t - .34), (.20, t - .34), (.10, t - .02), (.05, t + .06), (.10, t + .16), (.10, t + .22), (.03, t + .30), (.025, t + .62), (.0005, t + .68)], T(x, y), 'softcopper' if tip == 'brass' else tip, 9, False)
    return t + .68


def round_tower(k, x, y, r, z1, wall='plaster', rings=(), windows=(), taper=0):
    """A round tower: field stone at the foot, timber rings, windows at (angle from the front, height)."""
    M = T(x, y); at = lambda z: r - taper * z / z1
    k.lathe([(r + .16, -.35), (r + .13, .50), (r + .08, .62), (r - .02, .64)], M, 'stone', 16, False)
    k.lathe([(at(.5), .5), (at(z1 * .5) - .01, z1 * .5), (at(z1), z1)], M, wall, 16, False)
    for z in rings: k.lathe([(at(z) - .1, z), (at(z) + .07, z), (at(z) + .07, z + .20), (at(z) - .1, z + .20)], M, 'timber', 16, False)
    k.lathe([(at(z1) - .1, z1 - .14), (at(z1) + .12, z1 - .08), (at(z1) + .14, z1 + .08), (at(z1) - .1, z1 + .12)], M, 'timber', 16, False)
    for a, z in windows: k.window(T(x, y, 0, rz=a) @ T(0, -at(z + .4) + .03), 0, z, min(.56, r * .56), .80)


def pent(k, M, w, d, za, zb):
    """A tiled roof leaning on a wall: M's x runs along the wall, -y away from it; from za at the wall down to zb."""
    n, th = 4, .11
    P = [(-d * i / n, zb + (za - zb) * (1 - i / n) ** 1.3) for i in range(n + 1)]
    arc = [0]
    for p, q in zip(P, P[1:]): arc.append(arc[-1] + math.dist(p, q))
    m = n + 1; vs = [(x, y, z + o) for x in (-w / 2, w / 2) for o in (0, th) for y, z in P]; fs, us = [], []
    for i in range(n):
        v0, v1 = (arc[-1] - arc[i]) / 2, (arc[-1] - arc[i + 1]) / 2
        fs.append((m + i, m + i + 1, 3 * m + i + 1, 3 * m + i)); us.append([(0, v0), (0, v1), (w / 2, v1), (w / 2, v0)])
        fs.append((i, 2 * m + i, 2 * m + i + 1, i + 1)); us.append([(0, v0), (w / 2, v0), (w / 2, v1), (0, v1)])
        for o in (0, 2 * m): fs.append((o + i, o + i + 1, o + m + i + 1, o + m + i)); us.append([(v0, .01), (v1, .01), (v1, .06), (v0, .06)])
    for e in (0, n): fs.append((e, m + e, 3 * m + e, 2 * m + e)); us.append([(0, .005), (0, .05), (w / 2, .05), (w / 2, .005)])
    k.add('roof', vs, fs, us, M)
    for s in (-1, 1):
        for i in range(n): k.beam(M @ Vector((s * w / 2, *P[i])) + Vector((0, 0, .03)), M @ Vector((s * w / 2, *P[i + 1])) + Vector((0, 0, .03)), .22, .09, ch=0, out=M.to_3x3() @ Vector((1, 0, 0)))


def post(k, x, y, z0, z1, w=.17, stone=True):
    k.box((w, w, z1 - z0), T(x, y, (z0 + z1) / 2), ch=.035)
    if stone: k.block((w + .17, w + .17, .30), T(x, y, z0 + .08))


def railing(k, pts, z, h=.78, mat='timber'):
    """A handrail on posts with thin bars."""
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        L = math.hypot(xb - xa, yb - ya); M = T(xa, ya, z, rz=math.atan2(yb - ya, xb - xa)); n = max(1, round(L / .27))
        for zz, t in ((h, .09), (.14, .06)): k.box((L, .08, t), M @ T(L / 2, 0, zz), mat, .015)
        for i in range(1, n): k.plain((.05, .035, h - .12), M @ T(L * i / n, 0, h / 2 + .06), mat)
    for x, y in pts: k.box((.12, .12, h + .16), T(x, y, z + h / 2 + .04), ch=.02)


def engine(k, x, y, wall, height=2.6):
    """A small copper boiler beside the wall at x = wall, its chimney, and the flywheel it turns."""
    s = 1 if x > wall else -1
    boiler(k, x, y, .62, .95, .30)
    k.pipe([(x, y + .26, .85), (x, y + .26, height)], .085, 'iron', 9); k.lathe([(.09, 0), (.09, .04), (.16, .15), (.16, .21), (.09, .21)], T(x, y + .26, height - .02), 'copper', 9)
    k.hook('steam', (x, y + .26, height + .33))
    k.pipe([(x, y - .22, .85), (x, y - .22, 1.42), (wall - s * .04, y - .22, 1.42)], .045)
    k.block((.34, .34, .56), T(x - s * .02, y - 1.10, .26))
    k.pipe([(wall - s * .06, y - 1.10, .66), (x + s * .24, y - 1.10, .66)], .04, 'steel')
    k.pipe([(x, y - .52, .66), (x, y - .86, .66)], .05, 'brass')
    k.moving('flywheel', (x + s * .17, y - 1.10, .66)); k.wheel(.38, .08, T(x + s * .19 + .04, y - 1.10, .66, rz=pi / 2)); still(k)


def flue(k, x, y, z0, z1, w=.60, s=1.12, mat='copper'):
    k.chimney(x, y, z0, z1, w, pot=False); teapot(k, x, y, z1 - .07, s, mat)


def climb(k, x, y, out, top, seed=0):
    """Ivy up a wall."""
    o = Vector(out); a = Vector((-o.y, o.x, 0)); p = Vector((x, y, 0))
    k.ivy([p + o * d + a * s + Vector((0, 0, z * top)) for d, s, z in ((.10, 0, .04), (.07, -.10 + .05 * seed, .40), (.07, .10, .72), (.07, -.06, 1.0))], out, .085)


def garden(k, extra=(), flowers=(), skip=()):
    """Clumps along the fence and at the foot of the house, away from the door. skip: x ranges behind the house that are taken."""
    row = ((-3.7, -2.75, .44, 1), (-2.7, -2.76, .36, 0), (.6, -2.76, .36, 0), (2.2, -2.75, .46, 1), (3.9, -2.75, .40, 0), (1.3, 2.08, .44, 1), (-.9, 2.08, .40, 0), (-1.9, 2.1, .46, 1))
    greens(k, row + tuple(extra), ((-3.4, -2.7), (-3.0, -2.72), (2.6, -2.7), (3.3, -2.72), (1.0, -2.72)) + tuple(flowers))


BOX = (-X, -Y, X, Y)


# ------------------------------------------------------------------ level 3
def home3b():
    """Tall gable: narrow and steep, its face to the street, with a window under the very top."""
    k = Kit(61, lean=1.8, ground=.42); k.light = True
    base, mid, top = .42, 2.62, 3.86
    F = stone_floor(k, BOX, base, mid); entrance(k, F['front'], base); k.window(F['back'], 0, 1.15, .84, .90); k.window(F['left'], 0, 1.15, .80, .86)
    up = (-X - .05, -Y - .34, X + .05, Y + .03)
    U = timber_floor(k, up, mid, top); R = roof_y(k, up, top, 3.35, .50)
    f, b = U['front'], U['back']
    k.window(f, -.98, mid + .34, .74, .72); k.window(f, .98, mid + .34, .74, .72); k.window(b, 0, mid + .34, .80, .72)
    for s in (-1, 1): k.window(U['left' if s < 0 else 'right'], 0, mid + .34, .66, .72)
    k.box((.19, .20, top + .20 - mid - .2), f @ T(0, .0, (top + mid) / 2 + .05))
    # the attic: a big window between two raking braces, and a collar beam above it
    k.window(f, 0, top + .56, .82, .86); flowerbox(k, f, 0, top + .34, 1.0)
    for s in (-1, 1): k.beam(f @ Vector((s * 1.45, .0, top + .16)), f @ Vector((s * .78, .0, top + 1.24)), .15, .16, out=(0, -1, 0))
    k.box((2 * R.at(top + 1.72), .20, .17), f @ T(0, .0, top + 1.66)); k.porthole(f @ T(0, .03), 0, top + 2.05, .15)
    k.window(b, 0, top + .52, .70, .76)
    flue(k, 1.12, .75, 4.4, R.z(0) + .48)
    vane(k, 0, 1.15, R.z(0) + .16, small_gear(k))
    flowerbox(k, F['front'], .88, .86, 1.0)
    tank(k, -X - .66, .35, 1.45); k.pipe([(-X - .66, .70, 2.20), (-X - .66, .95, 2.20), (-X - .66, .95, 2.95), (-X, .95, 2.95)], .05)
    barrel_tap(k, X + .46, -1.15, 2.30); k.pipe([(X + .46, -1.13, 2.36), (X + .46, -1.13, 3.52)], .045)
    path(k, 3, 3); fence(k, FRONT_FENCE)
    climb(k, X, .7, (1, 0, 0), 2.45); climb(k, X - .12, -Y, (0, -1, 0), 2.2, 1)
    garden(k, ((-1.95, -2.14, .50, 1), (-2.5, -1.7, .42, 0), (.40, -2.10, .36, 0), (1.35, -2.14, .46, 1), (2.5, 1.4, .46, 1), (2.5, -.2, .38, 0), (-3.4, -.3, .40, 0), (-2.5, 1.6, .44, 1)), ((1.55, -2.30), (-2.2, -2.2), (2.62, 1.15)))
    return k


def home3c():
    """Dormers: a low house under one huge roof, two little windows looking out of the tiles, a wood shelter at the side."""
    k = Kit(62, lean=2.0, ground=.42); k.light = True
    base, top = .42, 2.66
    F = stone_floor(k, BOX, base, top); entrance(k, F['front'], base); k.window(F['back'], 0, 1.15, .84, .90); k.window(F['left'], 0, 1.15, .80, .86)
    for n, L in (('front', 2 * X), ('back', 2 * X)): k.box((L + .22, .24, .19), F[n] @ T(0, .02, top - .08))
    R = roof_x(k, BOX, top, 3.55, .66, .46, .46)
    for n in ('left', 'right'): k.window(F[n] @ T(0, .01), 0, top + .52, .76, .84); k.porthole(F[n] @ T(0, .01), 0, top + 2.08, .17)
    for x in (DOOR, 1.0): dormer(k, x, -Y + .02, top + .30, top + 1.52, .60, .92, .2)
    flue(k, .0, .55, 4.2, R.z(0) + .55)
    vane(k, -X + .1, 0, R.z(0) + .16, small_gear(k))
    flowerbox(k, F['front'], .88, .86, 1.0)
    # the shelter: dry logs for the winter behind, the water tank in front of its post
    lean_roof(k, X - .02, X + 1.62, -.72, 1.86, 2.46, 1.86)
    for y in (-.45, 1.58): post(k, X + 1.36, y, 0, 1.92)
    k.box((.15, 2.36, .15), T(X + 1.36, .57, 1.80))
    for y in (.30, 1.50): k.box((.12, .12, 1.10), T(X + .92, y, .52), ch=.02)
    for row, n in enumerate((4, 4, 3)):
        for i in range(n): y = .90 + (i - (n - 1) / 2) * .27; k.log((X + .14, y, .15 + row * .235), (X + .84, y, .15 + row * .235), .142)
    tank(k, X + .78, -1.22, .95); k.pipe([(X + .78, -.88, 1.70), (X + .78, -.70, 1.70), (X - .05, -.70, 1.70)], .05)
    path(k, 3, 5); fence(k, FRONT_FENCE)
    climb(k, -X, 1.2, (-1, 0, 0), 2.4); climb(k, -1.3, Y, (0, 1, 0), 2.3, 1)
    garden(k, ((-1.95, -2.14, .50, 1), (-2.45, -1.9, .38, 0), (.40, -2.10, .36, 0), (1.35, -2.14, .46, 1), (3.55, -.95, .40, 0), (3.75, 1.1, .44, 1), (-2.5, .4, .42, 0), (-2.5, -.75, .46, 1)), ((1.55, -2.30), (1.15, -2.32), (-2.2, -2.2)))
    return k


def home3d():
    """Turret: a round corner room with a pointed hat, the reading chair is upstairs."""
    k = Kit(63, lean=1.8, ground=.42); k.light = True
    base, mid, top = .42, 2.62, 4.02
    F = stone_floor(k, BOX, base, mid, skip=((1, -1),)); entrance(k, F['front'], base, .48); k.window(F['back'], 0, 1.15, .84, .90); k.window(F['left'], 0, 1.15, .80, .86)
    up = (-X - .05, -Y - .26, X + .05, Y + .03)
    U = timber_floor(k, up, mid, top); R = roof_x(k, up, top, 2.25)
    k.window(U['front'], DOOR, mid + .40, .78, .80); k.window(U['front'], .42, mid + .40, .74, .80); k.window(U['back'], -1.0, mid + .42, .70, .72); k.window(U['back'], 1.0, mid + .42, .70, .72); k.window(U['left'], 0, mid + .42, .66, .72)
    k.window(U['right'], .75, mid + .42, .60, .72); k.porthole(U['left'], 0, top + .85, .22)
    x, y, r = X + .42, -Y + .22, .98
    round_tower(k, x, y, r, 5.05, 'plaster', (2.58, 3.86), ((-.35, 1.15), (.95, 1.15), (-.30, 2.98), (.95, 2.98), (-.30, 4.13)))
    cone(k, x, y, r + .04, 5.08, 2.35)
    flue(k, -.55, .62, 4.4, R.z(0) + .52)
    vane(k, -X + .1, -.12, R.z(0) + .16, small_gear(k))
    flowerbox(k, F['front'], .48, .86, 1.0); flowerbox(k, U['front'], DOOR, mid + .18, .92)
    tank(k, X + .66, .95, 1.55); k.pipe([(X + .66, 1.30, 2.30), (X + .66, 1.45, 2.30), (X + .66, 1.45, 3.0), (X, 1.45, 3.0)], .05)
    path(k, 3, 2); fence(k, FRONT_FENCE)
    climb(k, -X, 1.2, (-1, 0, 0), 2.45); climb(k, -.6, Y, (0, 1, 0), 2.4, 1)
    garden(k, ((-1.95, -2.14, .50, 1), (-2.45, -1.9, .38, 0), (.30, -2.10, .36, 0), (1.15, -2.14, .46, 1), (3.75, -1.6, .46, 1), (3.72, -.6, .38, 0), (3.4, 1.5, .40, 0), (-2.5, .4, .42, 0), (-2.5, -.75, .46, 1)), ((.95, -2.30), (-2.2, -2.2), (3.85, -1.35)))
    return k


def home3e():
    """Balcony: boards upstairs, a wide roof over a wooden balcony, breakfast in the sun."""
    k = Kit(64, lean=1.8, ground=.42); k.light = True
    base, mid, top = .42, 2.62, 4.02
    F = stone_floor(k, BOX, base, mid); entrance(k, F['front'], base); k.window(F['back'], 0, 1.15, .84, .90); k.window(F['left'], 0, 1.15, .80, .86)
    up = (-X - .03, -Y - .02, X + .03, Y + .03)
    U = timber_floor(k, up, mid, top, 'boards', False); R = roof_y(k, up, top, 2.05, .78, 1.30, .46, 'boards')
    f = U['front']
    # the balcony: boards on long joists, posts beside the path, flowers on the rail
    out = 1.02; yb = -Y - out
    for i in range(5): k.box((.15, out + .30, .16), T(-X + .15 + (2 * X - .3) * i / 4, -Y - out / 2 + .06, mid - .06), ch=.02)
    for i in range(4): k.box((2 * X + .30, .245, .07), T(0, -Y - .16 - i * .255, mid + .055), 'boards', .012)
    for x in (-X + .02, .10, X - .02): post(k, x, yb + .04, 0, mid - .02)
    k.box((2 * X + .34, .18, .20), T(0, yb + .04, mid - .16))
    railing(k, ((-X - .06, -Y - .06), (-X - .06, yb), (0, yb), (X + .06, yb), (X + .06, -Y - .06)), mid + .07)
    for s in (-1, 1): k.box((.15, .15, top - mid - .04), T(s * (X - .02), yb, (top + mid) / 2)); k.beam((s * (X - .02), yb, top - .50), (s * (X - .50), yb, top + .0), .12, .12)
    k.box((2 * X + .10, .16, .18), T(0, yb, top - .05))
    k.window(f, DOOR, mid + .14, .78, 1.12, 2, 3); k.window(f, .72, mid + .44, .78, .78, 2, 2, True)
    k.window(f, 0, top + .34, .66, .58); k.window(U['back'], 0, mid + .42, .84, .72); k.window(U['left'], 0, mid + .42, .66, .72); k.window(U['right'], 0, mid + .42, .66, .72)
    for x in (-1.05, 1.05): flowerbox(k, T(0, yb + .10), x, mid + .60, 1.0)
    flue(k, 1.15, .85, 4.2, R.z(0) + .75)
    vane(k, 0, 1.0, R.z(0) + .16, small_gear(k))
    tank(k, X + .68, .10, 1.55); k.pipe([(X + .68, .45, 2.30), (X + .68, .85, 2.30), (X + .68, .85, 3.0), (X, .85, 3.0)], .05)
    k.box((1.05, .34, .07), T(1.02, -Y - .36, .47), 'boards', .015)                                            # a bench under the window
    for s in (-1, 1): k.box((.09, .28, .46), T(1.02 + s * .40, -Y - .36, .23), ch=.015)
    path(k, 3, 4); fence(k, FRONT_FENCE)
    climb(k, -X, 1.2, (-1, 0, 0), 2.45); climb(k, -1.2, Y, (0, 1, 0), 2.4, 1)
    garden(k, ((-2.5, -2.3, .46, 1), (-2.45, -1.6, .38, 0), (2.5, -2.2, .46, 1), (2.45, -1.4, .38, 0), (2.5, 1.5, .46, 1), (-2.5, .4, .42, 0), (-2.5, -.75, .46, 1), (3.5, .6, .36, 0)), ((-2.65, -2.1), (2.65, -2.0)))
    return k


# ------------------------------------------------------------------ level 4
def home4b():
    """Two gables: a stone house with a timber floor stands beside the first one, both look at the street."""
    k = Kit(65, lean=1.6, ground=.45); k.light = True
    base, mid, top = .45, 2.70, 4.16
    F = stone_floor(k, BOX, base, mid, skip=((1, -1),)); entrance(k, F['front'], base, .72, False); k.window(F['left'], -.9, 1.18, .70, .86); k.window(F['back'], 0, 1.15, .84, .90)
    up = (-X - .05, -Y - .10, X + .05, Y + .03)
    U = timber_floor(k, up, mid, top); R = roof_x(k, up, top, 2.40)
    k.window(U['front'], DOOR, mid + .42, .82, .82); k.window(U['front'], .58, mid + .42, .74, .82); k.window(U['left'], 0, mid + .42, .66, .72)
    for x in (-1, 1): k.window(U['back'], x, mid + .42, .70, .72)
    k.porthole(U['left'] @ T(0, .03), 0, top + .9, .22)
    side = (1.92, -2.18, 4.30, 1.30); S = stone_floor(k, side, base, mid, 'stone', ((-1, 1),))
    k.window(S['front'], 0, 1.05, 1.16, 1.04, 3, 2); k.window(S['right'], -.6, 1.12, .84, .90, 2, 2, True); k.window(S['back'], .2, 1.12, .8, .8)
    tall = (1.87, -2.44, 4.35, 1.33)
    V = timber_floor(k, tall, mid, top + .10); Q = roof_y(k, tall, top + .10, 2.75, .46)
    k.window(V['front'], 0, mid + .42, 1.06, .86, 3, 2); k.window(V['front'], 0, top + .62, .60, .72); k.window(V['right'], 0, mid + .42, .74, .76); k.window(V['back'], .3, mid + .42, .70, .72)
    flowerbox(k, S['front'], 0, .80, 1.3); flowerbox(k, V['front'], 0, mid + .20, 1.2)
    porch(k, F['front'], 2.62)
    engine(k, -X - .66, .85, -X)
    flue(k, -.6, .70, 4.6, R.z(0) + .50, .64, 1.18)
    vane(k, 3.11, .85, Q.z(0) + .16, small_gear(k))
    path(k, 3, 4); fence(k, FRONT_FENCE + (((-4.1, 1.6), (-4.1, -3.0)),))
    climb(k, 4.30, .75, (1, 0, 0), 2.5); climb(k, -.9, Y, (0, 1, 0), 2.5, 1)
    garden(k, ((-1.98, -2.14, .50, 1), (-2.45, -1.9, .38, 0), (1.35, -2.10, .42, 1), (4.6, -2.3, .46, 1), (4.75, -.9, .40, 0), (4.7, 1.2, .44, 1), (-3.8, -1.2, .44, 1), (-3.8, .4, .38, 0), (3.2, 1.7, .42, 1)), ((1.1, -2.28), (-2.2, -2.2), (-3.75, -.8), (4.75, -2.1)))
    return k


def home4c():
    """Roof terrace: a stone hall with a garden on its roof, and a door upstairs to walk out."""
    k = Kit(66, lean=1.6, ground=.45); k.light = True
    base, mid, top = .45, 2.70, 3.98
    F = stone_floor(k, BOX, base, mid, skip=((1, -1), (1, 1))); entrance(k, F['front'], base); k.window(F['left'], 0, 1.18, .84, .90, 2, 2, True); k.window(F['back'], -.3, 1.15, .84, .90)
    up = (-X - .05, -Y - .32, X + .05, Y + .03)
    U = timber_floor(k, up, mid, top); R = roof_y(k, up, top, 3.05, .46); f = U['front']
    k.window(f, -1.0, mid + .36, .76, .76); k.window(f, 1.0, mid + .36, .76, .76); k.window(f, 0, top + .46, .92, .86, 3, 2); k.window(U['back'], 0, mid + .36, .8, .72); k.window(U['left'], 0, mid + .36, .66, .72)
    k.box((.19, .20, top - mid), f @ T(0, .0, (top + mid) / 2 + .05)); flowerbox(k, f, 0, top + .24, 1.1)
    for s in (-1, 1): k.beam(f @ Vector((s * 1.45, .0, top + .16)), f @ Vector((s * .84, .0, top + 1.10)), .15, .16, out=(0, -1, 0))
    k.box((2 * R.at(top + 1.62), .20, .17), f @ T(0, .0, top + 1.56))
    # the stone hall and its flat roof
    x0, y0, x1, y1 = side = (X - .08, -1.45, 4.42, 1.55); z = 2.52
    S = stone_floor(k, side, .40, z, 'stone', ((-1, -1), (-1, 1)))
    k.window(S['front'], .05, 1.02, 1.20, .96, 3, 2, False); k.window(S['back'], 0, 1.02, .9, .84); flowerbox(k, S['front'], .05, .78, 1.3)
    k.box((x1 - x0 + .34, y1 - y0 + .36, .18), T((x0 + x1) / 2, (y0 + y1) / 2, z + .05), 'block', .05)
    a, b, c, d = X + .10, y0 - .02, x1 - .0, y1 + .02
    railing(k, ((a, b), (3.25, b), (c, b), (c, .05), (c, d), (3.25, d), (a, d)), z + .13)
    k.window(U['right'], -.35, z + .18, .74, .96, 2, 2)
    # a pergola with ivy, a small table, two tubs
    for x, y in ((2.72, .28), (4.28, .28), (2.72, 1.42), (4.28, 1.42)): post(k, x, y, z + .10, z + 2.02, .12, False)
    for y in (.28, 1.42): k.box((2.06, .10, .13), T(3.50, y, z + 2.02), ch=.02)
    for i in range(5): k.box((.09, 1.62, .10), T(2.70 + i * .40, .85, z + 2.12), ch=.02)
    k.ivy([(4.30, .20, z + .15), (4.32, .20, z + 1.0), (4.24, .20, z + 1.75), (3.6, .22, z + 2.15), (2.9, .22, z + 2.15)], (0, -1, 0), .08, .16, .15)
    k.cyl(.05, .55, T(3.45, .82, z + .12), 'iron', 7); k.lathe([(.36, 0), (.38, .03), (.36, .06), (.0005, .061)], T(3.45, .82, z + .66), 'boards', 12, True)
    for x, y in ((2.95, -1.02), (3.92, -1.04)):
        k.barrel(x, y, z + .10, .22, .38)
        k.tuft(x, y, z + .46, .46, 7, 'broad'); k.flower(x - .06, y - .08, z + .44, .40); k.flower(x + .10, y, z + .44, .34)
    engine(k, x1 + .56, .55, x1)
    porch(k, F['front'], 2.60)
    flue(k, -1.10, .75, 4.4, R.z(0) + .42, .64, 1.18)
    vane(k, 0, 1.15, R.z(0) + .16, small_gear(k)); flowerbox(k, F['front'], .88, .86, 1.0)
    path(k, 3, 1); fence(k, FRONT_FENCE + (((-4.1, 1.6), (-4.1, -3.0)),))
    climb(k, -X, 1.2, (-1, 0, 0), 2.5); climb(k, x1 - .12, y0, (0, -1, 0), 2.1, 1)
    garden(k, ((-1.98, -2.14, .50, 1), (-2.45, -1.9, .38, 0), (1.35, -2.14, .46, 1), (2.45, -1.9, .42, 0), (3.9, -1.9, .44, 1), (-2.5, .4, .42, 0), (-2.5, -.75, .46, 1), (-3.85, -1.2, .44, 1), (-3.85, .3, .38, 0), (3.3, 1.95, .42, 1)), ((1.55, -2.30), (-2.2, -2.2), (-3.75, -.8), (3.6, -2.0)))
    return k


def home4d():
    """Round tower: three rooms of field stone on top of each other, under the tallest hat on the lane."""
    k = Kit(67, lean=1.5, ground=.45); k.light = True
    base, mid, top = .45, 2.70, 4.12
    F = stone_floor(k, BOX, base, mid, skip=((1, -1),)); entrance(k, F['front'], base, .78, False); k.window(F['left'], -.9, 1.18, .70, .86); k.window(F['back'], 0, 1.15, .84, .90)
    up = (-X - .05, -Y - .32, X + .05, Y + .03)
    U = timber_floor(k, up, mid, top); R = roof_x(k, up, top, 2.30); half = .98
    # the gable over the door
    G = U['front'] @ T(DOOR, -.10); S = Swoop(half, .34, top + .12, 1.42)
    k.prism([(-half + .06, mid + .20), (half - .06, mid + .20), (half - .06, top + .14), (-half + .06, top + .14)], .12, G, 'plaster'); gable(k, S, half - .05, top + .10, G, 'plaster')
    k.box((2 * half + .02, .22, .17), G @ T(0, .0, top + .12))
    for s in (-1, 1): k.box((.17, .20, top - mid - .1), G @ T(s * (half - .06), .0, (top + mid) / 2 + .04))
    k.window(G, 0, mid + .44, .74, .82); swoop_roof(k, S, .20, Y + .32 + .46, T(DOOR, 0, 0, rz=-pi / 2))
    k.window(U['front'], .80, mid + .42, .70, .80); k.window(U['left'], 0, mid + .42, .66, .72)
    for x in (-1, 1): k.window(U['back'], x, mid + .42, .70, .72)
    x, y, r = 3.12, -.55, 1.30
    round_tower(k, x, y, r, 6.05, 'stone', (2.62, 4.42), ((-.15, 1.10), (1.05, 1.10), (2.2, 1.10), (-.15, 3.05), (1.05, 3.05), (2.2, 3.05), (-.15, 4.90), (1.05, 4.90)))
    cone(k, x, y, r + .04, 6.08, 3.0, 16, .40)
    flowerbox(k, T(x, y, 0, rz=-.15) @ T(0, -r), 0, .84, .84); flowerbox(k, T(x, y, 0, rz=-.15) @ T(0, -r), 0, 2.80, .84)
    porch(k, F['front'], 2.62)
    engine(k, -X - .66, .85, -X)
    flue(k, .75, .78, 4.6, R.z(0) + .55, .64, 1.18)
    vane(k, -X + .1, -.14, R.z(0) + .16, small_gear(k)); flowerbox(k, F['front'], .78, .86, 1.0); flowerbox(k, U['front'], .80, mid + .20, .84)
    path(k, 3, 2); fence(k, FRONT_FENCE + (((-4.1, 1.6), (-4.1, -3.0)),))
    k.ivy([(x + 1.05, y - .98, .10), (x + .98, y - .92, .95), (x + 1.08, y - .82, 1.8), (x + .95, y - .94, 2.55)], (.7, -.7, 0), .085)
    climb(k, -.9, Y, (0, 1, 0), 2.5, 1)
    garden(k, ((-1.98, -2.14, .50, 1), (-2.45, -1.9, .38, 0), (1.35, -2.14, .46, 1), (2.3, -2.12, .40, 0), (4.5, -1.6, .46, 1), (4.75, -.6, .40, 0), (4.3, .9, .44, 1), (-3.8, -1.2, .44, 1), (-3.8, .4, .38, 0), (2.9, 1.3, .42, 1)), ((1.55, -2.30), (-2.2, -2.2), (-3.75, -.8), (4.65, -1.4)))
    return k


def home4e():
    """Long house: stone all along the ground, one long roof with three gables, and a covered walk in front."""
    k = Kit(68, lean=1.5, ground=.45); k.light = True
    base, mid, top = .45, 2.70, 3.98
    box = (-X, -Y + .25, 4.05, Y); x0, y0, x1, y1 = box; c = (x0 + x1) / 2
    F = stone_floor(k, box, base, mid, 'stone')
    front = T(0, y0)                                                    # x from the middle of the first room, like the other homes
    k.door(front, DOOR, base, .96, 1.90); k.lamp(front, DOOR + .98, 2.0)
    k.hook('door', (DOOR, y0, 0)); k.hook('lamp', (DOOR + .98, y0 - .33, 1.91)); k.hook('light', (.6, y0 - 1.65, 2.3)); k.hook('window', (1.15, y0 - .15, 1.55))
    for x in (1.15, 2.85): k.window(front, x, 1.10, .90, .90, 2, 2, True)
    for x in (-1.6, 1.6): k.window(F['back'], x, 1.15, .84, .90)
    k.window(F['left'], 0, 1.15, .80, .86); k.window(F['right'], .55, 1.15, .70, .80)
    up = (x0 - .05, y0 - .06, x1 + .05, y1 + .03)
    U = timber_floor(k, up, mid, top); R = roof_x(k, up, top, 2.55, .56)
    for x in (-2.1, 0, 2.1): k.window(U['back'], x, mid + .36, .74, .72)
    for n in ('left', 'right'): k.window(U[n], 0, mid + .36, .66, .72); k.porthole(U[n], 0, top + .95, .22)
    f = T(0, up[1])
    for x, half, rise in ((DOOR, .74, 1.15), (c, .92, 1.55), (2.96, .74, 1.15)):      # three gables, the middle one a little prouder
        S = Swoop(half, .30, top + .14, rise); G = f @ T(x, -.10)
        k.prism([(-half + .05, mid + .20), (half - .05, mid + .20), (half - .05, top + .16), (-half + .05, top + .16)], .12, G, 'plaster'); gable(k, S, half - .04, top + .12, G, 'plaster')
        k.box((2 * half + .02, .22, .16), G @ T(0, .0, top + .14))
        for s in (-1, 1): k.box((.15, .20, top - mid - .1), G @ T(s * (half - .05), .0, (top + mid) / 2 + .04))
        k.window(G, 0, mid + .42, half * .92, .80); swoop_roof(k, S, .20, -up[1] + .46, T(x, 0, 0, rz=-pi / 2))
    k.porthole(f @ T(c, -.10), 0, top + .66, .19)
    # the covered walk
    yw = y0 - 1.10
    for x in (-1.96, -.10, 1.90, 3.92): post(k, x, yw, 0, 2.04)
    k.box((x1 - x0 + .1, .16, .18), T(c, yw, 2.08))
    for x in (-.10, 1.90):
        for s in (-1, 1): k.beam((x + s * .06, yw, 1.62), (x + s * .46, yw, 2.04), .11, .11)
    pent(k, T(c, y0 - .02), x1 - x0 + .30, 1.36, 2.66, 2.10)
    k.box((1.15, .36, .07), T(2.0, y0 - .34, .47), 'boards', .015)
    for s in (-1, 1): k.box((.09, .30, .46), T(2.0 + s * .44, y0 - .34, .23), ch=.015)
    engine(k, x1 + .60, .72, x1)
    flue(k, .30, .80, 4.6, R.z(0) + .52, .64, 1.18); flue2 = (3.1, .80); k.chimney(*flue2, 4.4, R.z(0) + .30, .56, pot=False)
    k.lathe([(.17, 0), (.14, .05), (.125, .28), (.155, .31), (.155, .36), (.10, .36), (.10, .26)], T(*flue2, R.z(0) + .22), 'clay', 10, False)
    vane(k, -X + .1, (up[1] + up[3]) / 2, R.z(0) + .16, small_gear(k))
    path(k, 3, 3); fence(k, FRONT_FENCE + (((-4.1, 1.6), (-4.1, -3.0)),))
    climb(k, x0, 1.1, (-1, 0, 0), 2.5); climb(k, 1.0, y1, (0, 1, 0), 2.5, 1)
    garden(k, ((-2.55, -2.35, .46, 1), (-2.5, -1.6, .38, 0), (.9, -2.9 + .1, .30, 0), (4.4, -2.3, .46, 1), (4.4, -1.4, .38, 0), (3.4, 2.1, .44, 1), (-2.5, .4, .42, 0), (-2.5, -.75, .46, 1), (-3.85, -1.2, .44, 1), (-3.85, .3, .38, 0)), ((-2.65, -2.1), (-3.75, -.8), (4.5, -2.0)))
    return k


# ------------------------------------------------------------------ level 5
def grand(k, base, mid, top, rise, skip=(), left=True):
    """The manor's middle: the first room, a timber floor that juts out, one tall roof and a gable over the porch."""
    F = stone_floor(k, BOX, base, mid, skip=skip); entrance(k, F['front'], base)
    up = (-X - .05, -Y - .32, X + .05, Y + .03)
    U = timber_floor(k, up, mid, top); R = roof_x(k, up, top, rise); half = 1.0
    G = U['front'] @ T(DOOR, -.10); S = Swoop(half, .34, top + .12, rise * .60)
    k.prism([(-half + .06, mid + .20), (half - .06, mid + .20), (half - .06, top + .14), (-half + .06, top + .14)], .12, G, 'plaster'); gable(k, S, half - .05, top + .10, G, 'plaster')
    k.box((2 * half + .02, .22, .17), G @ T(0, .0, top + .12))
    for s in (-1, 1): k.box((.17, .20, top - mid - .1), G @ T(s * (half - .06), .0, (top + mid) / 2 + .04))
    k.window(G, 0, mid + .46, .74, .86); k.window(U['front'], 1.0, mid + .46, .70, .80); swoop_roof(k, S, .20, Y + .32 + .46, T(DOOR, 0, 0, rz=-pi / 2))
    k.window(F['back'], 0, 1.15, .84, .90)
    for x in (-1, 1): k.window(U['back'], x, mid + .42, .70, .76)
    porch(k, F['front'], 2.66); flowerbox(k, F['front'], .88, .86, 1.0); flowerbox(k, U['front'], 1.0, mid + .24, .84)
    return F, U, R, G


def lamps(k):
    for x in (DOOR - .92, DOOR + .92):                                   # two lamps at the gate
        k.box((.11, .11, 1.30), T(x, -2.98, .62), ch=.02); k.lathe([(.085, .0), (.11, .26)], T(x, -2.98, 1.25), 'glow', 6); k.lathe([(.09, .24), (.15, .26), (.05, .36), (.0005, .40)], T(x, -2.98, 1.25), 'brass', 6, False)
    fence(k, (((-4.3, -3.0), (-2.05, -3.0)), ((.05, -3.0), (5.0, -3.0))))


def clock(k, M, r):
    """A round plaster face, twelve marks, two hands, and a big brass gear turning behind them. M: the middle, facing -y."""
    p = M @ Vector((0, 0, 0))
    k.cyl(.07, .40, M @ T(0, .14, 0, rx=pi / 2), 'iron', 8)
    k.moving('gear', p + Vector((0, -.05, 0))); k.gear(r * 1.18, 16, .07, M @ T(0, -.10), 'brass', .80); still(k)
    F = M @ T(0, -.12, 0, rx=pi / 2)
    k.lathe([(.0005, 0), (r * .86, 0), (r * .86, .06), (.0005, .06)], F, 'plaster', 18, False)
    k.lathe([(r * .82, .03), (r * .94, .03), (r * .94, .10), (r * .82, .10), (r * .82, .03)], F, 'softcopper', 18, False)
    for i in range(12): a = i * pi / 6; k.plain((.05 if i % 3 else .07, .03, r * (.10 if i % 3 else .18)), M @ T(0, -.185, 0, ry=a) @ T(0, 0, r * .68), 'iron')
    for a, L, w in ((.85, r * .62, .055), (-1.05, r * .44, .075)): k.plain((w, .03, L), M @ T(0, -.215 - w * .3, 0, ry=a) @ T(0, 0, L * .42), 'iron')
    k.lathe([(.06, 0), (.06, .13), (.0005, .15)], F @ T(0, 0, .02), 'brass', 8, False)


def home5b():
    """Clock tower: the whole island can read the time here. The gears turn behind the dial."""
    k = Kit(69, lean=1.2, ground=.45); k.light = True
    base, mid, top = .45, 2.74, 4.40
    F, U, R, G = grand(k, base, mid, top, 2.65, ((1, -1), (-1, -1), (-1, 1)))
    # the tower: stone, plaster, then a timber room that juts out and carries the dial
    x0, y0, x1, y1 = -4.10, -1.15, -1.98, .97; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    S = stone_floor(k, (x0, y0, x1, y1), .52, 2.80, 'stone', ((1, -1), (1, 1)))
    W = walls(x0 + .04, y0 + .04, x1 - .04, y1 - .04)
    for M, L in W.values(): k.box((L, .20, 3.40), M @ T(0, .10, 4.48), 'plaster', .04)
    k.box((x1 - x0 + .18, y1 - y0 + .18, .22), T(cx, cy, 2.84))
    for sx, x in ((-1, x0 + .04), (1, x1 - .04)):
        for sy, y in ((-1, y0 + .04), (1, y1 - .04)): k.quoins(x, y, sx, sy, 2.95, 6.10)
    k.window(S['front'], -.1, 1.20, .66, .92); k.window(S['left'], 0, 1.20, .66, .92)
    k.window(W['front'][0], -.05, 3.62, .66, 1.00, 2, 3); k.window(W['left'][0], 0, 4.40, .60, .90); k.window(W['back'][0], 0, 3.62, .60, .90)
    room = (x0 - .16, y0 - .16, x1 + .16, y1 + .16); z0, z1 = 6.20, 8.10
    V = timber_floor(k, room, z0, z1, 'plaster', False)
    for M in V.values():
        for s in (-1, 1): k.beam(M @ Vector((s * .80, .22, z0 - .62)), M @ Vector((s * .80, -.02, z0 - .02)), .14, .14, out=M.to_3x3() @ Vector((1, 0, 0)))
    clock(k, V['front'] @ T(0, -.12, 7.18), .76)
    k.window(V['left'], 0, z0 + .52, .62, .86); k.window(V['back'], 0, z0 + .52, .62, .86); k.window(V['right'], 0, z0 + .52, .62, .86)
    cone(k, cx, cy, (x1 - x0) / 2 + .18, z1 - .14, 2.45, 4, .34)
    # the stone hall at the other side, with a glass room looking out of it
    side = (X - .08, -1.25, 4.20, 1.50); H = stone_floor(k, side, base, 2.60, 'stone', ((-1, -1), (-1, 1)))
    timber = (X - .08, -1.27, 4.22, 1.52); Q = roof_y(k, timber, 2.62, 1.75, .42)
    k.window(H['front'], .10, 1.0, 1.24, 1.10, 3, 2); flowerbox(k, H['front'], .10, .76, 1.4); k.porthole(walls(*timber)['front'][0] @ T(0, .02), 0, 3.12, .20); k.window(H['back'], 0, 1.05, .9, .84)
    engine(k, side[2] + .60, .62, side[2])
    flue(k, 1.15, .74, 4.9, R.z(0) + .55, .68, 1.30, 'gold')
    vane(k, X - .15, -.14, R.z(0) + .16, small_gear(k))
    lamps(k); path(k, 3, 5)
    climb(k, .9, Y, (0, 1, 0), 2.5, 1); climb(k, x0, .75, (-1, 0, 0), 2.6); climb(k, 4.08, -1.25, (0, -1, 0), 2.2, 1)
    garden(k, ((-2.05, -2.14, .46, 1), (1.35, -2.14, .46, 1), (2.35, -1.7, .44, 1), (3.9, -1.65, .38, 0), (-3.4, -1.6, .48, 1), (-4.35, -1.1, .40, 0), (-2.7, -1.6, .38, 0), (-4.4, .4, .42, 0), (3.2, 1.9, .42, 1)), ((1.55, -2.30), (-3.2, -1.8), (-3.65, -1.75), (2.6, -1.85)))
    return k


def airship(k, x, y, z, L=1.95, r=.92):
    """A small airship on its mooring: striped cloth on copper hoops, a basket with a boiler, a propeller and a tail. Its nose points to the left."""
    n = 14; N = 10
    M = T(x, y, z, ry=pi / 2)
    at = lambda t: (max(.0005, r * (1 - abs(t) ** 2.3) ** .62), t * L)
    ts = [-1 + 2 * i / N for i in range(N + 1)]
    for i in range(N): k.lathe([at(ts[i]), at((ts[i] + ts[i + 1]) / 2), at(ts[i + 1])], M, 'lit' if i % 2 else 'plaster', n, False)
    for i, t in enumerate(ts[1:-1]): a, b = at(t); o, h = (.035, .05) if i % 4 == 0 else (.016, .022); k.lathe([(a - .08, b - h), (a + o, b - h), (a + o, b + h), (a - .08, b + h)], M, 'softcopper', n, False)
    k.lathe([(.05, -L * .955), (.30, -L * .955), (.16, -L - .02), (.0005, -L - .12)], M, 'brass', 9, False)
    for a in (0, pi / 2, pi, -pi / 2):                                    # tail
        k.prism([(L * .60, r * .62), (L * 1.12, r * .30), (L * 1.20, r * .98), (L * .92, r * 1.02)], .05, T(x, y, z, rx=a) @ T(0, -.025), 'paint')
    b = z - r - .62                                                       # the basket
    k.box((1.30, .62, .10), T(x, y, b), 'boards', .02)
    for s in (-1, 1):
        k.box((1.30, .06, .34), T(x, y + s * .30, b + .20), 'door', .015); k.box((.06, .60, .34), T(x + s * .63, y, b + .20), 'door', .015); k.box((1.40, .10, .08), T(x, y + s * .30, b + .40), ch=.02)
        for t in (-.55, .55): k.pipe([(x + t, y + s * .30, b + .38), (x + t * 1.15, y + s * .34, z - r * .80)], .022, 'rope', 5)
    k.lathe([(.17, 0), (.19, .05), (.19, .36), (.08, .46), (.07, .62), (.10, .66)], T(x + .30, y, b + .04), 'copper', 10)
    k.pipe([(x + .62, y, b + .20), (x + .92, y, b + .20)], .05, 'brass')
    k.lathe([(.01, 0), (.07, 0), (.07, .08), (.0005, .14)], T(x + .90, y, b + .20, ry=pi / 2), 'brass', 8, False)
    for a in (.5, .5 + pi / 2): k.box((.035, .92, .13), T(x + .94, y, b + .20, rx=a), 'boards', .01)
    return b


def home5c():
    """Airship: a roof with a mooring mast, and your own little airship waiting above it."""
    k = Kit(70, lean=1.1, ground=.45); k.light = True
    base, mid, top = .45, 2.74, 4.06
    F = stone_floor(k, BOX, base, mid, skip=((1, -1), (1, 1))); entrance(k, F['front'], base); k.window(F['back'], -.3, 1.15, .84, .90)
    up = (-X - .05, -Y - .34, X + .05, Y + .03)
    U = timber_floor(k, up, mid, top); R = roof_y(k, up, top, 3.55, .48); f = U['front']
    k.window(f, -1.0, mid + .38, .76, .80); k.window(f, 1.0, mid + .38, .76, .80); k.window(U['back'], 0, mid + .38, .8, .76); k.window(U['back'], 0, top + .5, .7, .8)
    k.box((.19, .20, top - mid), f @ T(0, .0, (top + mid) / 2 + .05))
    k.window(f, 0, top + .52, 1.02, .98, 3, 2); flowerbox(k, f, 0, top + .30, 1.2)
    for s in (-1, 1): k.beam(f @ Vector((s * 1.50, .0, top + .16)), f @ Vector((s * .88, .0, top + 1.26)), .15, .16, out=(0, -1, 0))
    k.box((2 * R.at(top + 1.86), .20, .17), f @ T(0, .0, top + 1.80)); k.porthole(f @ T(0, .03), 0, top + 2.24, .17)
    porch(k, F['front'], 2.64); flowerbox(k, F['front'], .88, .86, 1.0)
    # a round stair tower at the left, with a tiled hat
    round_tower(k, -2.72, .05, .92, 5.55, 'plaster', (2.66, 4.10), ((-.25, 1.2), (-1.3, 1.9), (-.25, 3.2), (-1.3, 3.0), (-.25, 4.55), (-1.45, 4.6)))
    cone(k, -2.72, .05, .96, 5.58, 2.35)
    # the dock: a tall stone hall with a railed roof, a mast, and stairs of crates
    x0, y0, x1, y1 = side = (X - .08, -1.45, 4.42, 1.55); z = 3.02
    S = stone_floor(k, side, .40, z, 'stone', ((-1, -1), (-1, 1)))
    k.window(S['front'], .05, 1.02, 1.24, 1.30, 3, 3); flowerbox(k, S['front'], .05, .78, 1.4); k.window(S['back'], 0, 1.10, .9, 1.0)
    k.box((x1 - x0 + .36, y1 - y0 + .38, .20), T((x0 + x1) / 2, (y0 + y1) / 2, z + .05), 'block', .05)
    a, b, c, d = X + .10, y0 - .02, x1, y1 + .02
    railing(k, ((a, b), (3.25, b), (c, b), (c, .05), (c, d), (3.25, d), (a, d)), z + .14); k.window(U['right'], -.35, z + .22, .74, .52, 2, 1)
    mx, my, mz = 4.02, 1.05, 7.10
    k.block((.62, .62, .26), T(mx, my, z + .24))
    for sx in (-1, 1):
        for sy in (-1, 1): k.beam((mx + sx * .24, my + sy * .24, z + .30), (mx + sx * .07, my + sy * .07, mz), .075, .075, 'iron', 0, (sx, sy, 0))
    for i in range(4): q = .22 - i * .035; k.plain((2 * q, 2 * q, .05), T(mx, my, z + .95 + i * .85), 'brass')
    k.lathe([(.16, -.02), (.18, .05), (.18, .12), (.06, .18), (.05, .36)], T(mx, my, mz), 'brass', 9)
    # it rides behind the mast's head, nose to the left, over hall and garden
    k.plumb = mz
    az = 7.95
    k.moving('swing', (mx, my, mz + .3))
    b = airship(k, 3.55, -.05, az)
    k.pipe([(mx, my, mz + .30), (mx - .10, my - .45, az - .55)], .035, 'rope', 5)
    still(k)
    k.pipe([(3.05, -1.0, z + .10), (3.05, -.36, b - .02)], .02, 'rope', 5); k.plumb = None
    k.box((.46, .46, .44), T(2.72, -1.0, z + .36), 'boards', .02); k.barrel(3.5, -1.05, z + .12, .20, .50)
    engine(k, x1 + .56, .55, x1)
    flue(k, 1.18, .80, 4.6, R.z(0) + .10, .66, 1.30, 'gold')
    lamps(k); path(k, 3, 1)
    climb(k, -1.2, Y, (0, 1, 0), 2.5, 1); climb(k, x1 - .12, y0, (0, -1, 0), 2.5, 1)
    garden(k, ((-1.98, -2.14, .46, 1), (1.35, -2.14, .46, 1), (2.45, -1.9, .42, 0), (3.9, -1.9, .44, 1), (-3.2, -1.2, .48, 1), (-3.9, -.5, .40, 0), (-3.9, .7, .42, 1), (3.3, 1.95, .42, 1)), ((1.55, -2.30), (-3.0, -1.4), (-3.5, -1.2), (3.6, -2.0)))
    return k


def home5d():
    """Glass dome: palms under glass, warm all winter, and a slim turret for the best bedroom."""
    k = Kit(71, lean=1.2, ground=.45); k.light = True
    base, mid, top = .45, 2.74, 4.40
    F, U, R, G = grand(k, base, mid, top, 2.70, ((-1, -1), (1, -1), (1, 1)))
    k.porthole(G, 0, top + .72, .22)
    # turret
    x, y, r = -2.55, -.75, 1.02
    round_tower(k, x, y, r, 6.70, 'plaster', (2.66, 4.62), ((-.35, 1.15), (-1.35, 1.15), (-.25, 3.15), (-1.30, 3.15), (-.25, 5.35), (-1.30, 5.35), (.95, 5.35)))
    cone(k, x, y, r + .04, 6.73, 2.70, 16, .30)
    for a in (-.25,): flowerbox(k, T(x, y, 0, rz=a) @ T(0, -r), 0, 2.92, .74)
    # the dome: a low stone ring, tall panes between painted ribs, a second small dome on top
    cx, cy, q, n = 3.48, .12, 1.62, 12; z0, z1 = .95, 2.75
    M = T(cx, cy)
    k.lathe([(q + .18, -.35), (q + .16, .62), (q + .12, z0 - .06), (q - .1, z0 - .02)], M, 'stone', n * 2, False)
    k.lathe([(q - .12, z0 - .10), (q + .17, z0 - .08), (q + .17, z0 + .06), (q - .12, z0 + .08)], M, 'block', n * 2, False)
    k.lathe([(q - .02, z0), (q - .02, z1)], M, 'glow', n, False)
    H = 1.62; dome = [(q * cos(t), z1 + H * sin(t)) for t in [pi / 2 * i / 6 for i in range(6)]]
    k.lathe([(a - .02 if i else a - .02, b) for i, (a, b) in enumerate(dome)], M, 'glow', n, False)
    for zz, h in ((z0 + .08, .12), (z0 + 1.02, .08), (z1 - .04, .16)): k.lathe([(q - .06, zz), (q + .055, zz), (q + .055, zz + h), (q - .06, zz + h)], M, 'paint', n, False)
    for i in range(n):
        a = 2 * pi * i / n; o = (cos(a), sin(a), 0); P = lambda d, z: (cx + d * cos(a), cy + d * sin(a), z)
        k.beam(P(q, z0), P(q, z1 + .05), .085, .10, 'paint', .012, o)
        for (r0, h0), (r1, h1) in zip(dome, dome[1:]): k.beam(P(r0, h0), P(r1, h1), .075, .09, 'paint', 0, (cos(a), sin(a), .8))
    a, b = dome[3]; k.lathe([(a - .06, b - .03), (a + .05, b - .05), (a + .03, b + .05), (a - .08, b + .07)], M, 'softcopper', n, False)
    a, b = dome[-1]
    k.lathe([(a - .04, b - .03), (a + .09, b - .02), (a + .08, b + .10), (a - .06, b + .14)], M, 'softcopper', n, False)
    k.lathe([(a - .05, b + .08), (a - .05, b + .50)], M, 'glow', 8, False)
    k.lathe([(a - .10, b + .46), (a + .04, b + .46), (a + .02, b + .54), (a * .72, b + .74), (a * .30, b + .92), (.07, b + 1.0), (.05, b + 1.16), (.09, b + 1.24), (.0005, b + 1.34)], M, 'softcopper', 12, False)
    # a glazed door towards the garden, and what grows inside pokes out at the foot
    D = T(cx, cy, 0, rz=-.26) @ T(0, -q - .02)
    for s in (-1, 1): k.box((.13, .20, 2.05), D @ T(s * .50, -.03, 1.08))
    k.box((1.26, .24, .16), D @ T(0, -.04, 2.14)); k.plain((.88, .08, 1.95), D @ T(0, -.05, 1.04), 'glow')
    for xx in (-.40, 0, .40): k.box((.09, .07, 1.95), D @ T(xx, -.09, 1.04), 'paint', .012)
    for zz in (.16, .74, 1.38, 1.98): k.box((.88, .066, .11), D @ T(0, -.092, zz), 'paint', .012)
    k.box((1.35, .60, .20), D @ T(0, -.30, .04), 'block', .05)
    # its heating
    boiler(k, 1.55, 2.12, .56, .80, .26, 'x'); k.pipe([(1.80, 2.12, .75), (1.80, 2.12, 2.3)], .08, 'iron', 9); k.lathe([(.09, 0), (.09, .04), (.15, .14), (.15, .20), (.09, .20)], T(1.80, 2.12, 2.28), 'copper', 9)
    k.pipe([(1.35, 2.12, .78), (1.35, 2.12, 1.15), (1.35, 1.66, 1.15)], .045); k.hook('steam', (1.80, 2.12, 2.6))
    flue(k, .75, .78, 4.9, R.z(0) + .60, .68, 1.30, 'gold')
    vane(k, X - .15, -.14, R.z(0) + .16, small_gear(k))
    lamps(k); path(k, 3, 2)
    climb(k, -1.0, Y, (0, 1, 0), 2.45, 1); climb(k, -X, 1.15, (-1, 0, 0), 2.5)
    garden(k, ((-1.55, -2.30, .40, 1), (1.35, -2.14, .46, 1), (2.15, -1.75, .44, 1), (4.55, -1.45, .44, 1), (-3.4, -1.65, .48, 1), (-3.85, -.9, .40, 0), (-3.7, .35, .42, 1), (5.2, .5, .38, 0)), ((1.55, -2.30), (-3.2, -1.85), (-3.7, -1.35), (4.75, -1.25)))
    return k


def sail(k, M, L):
    """One windmill sail: a spar, a frame, and cloth on half of it. It points up local z and turns round local y."""
    k.box((.12, .12, L), M @ T(0, 0, L / 2), 'timber', .02)
    a, w = .52, .52
    for z in (a, a + (L - a - .06) / 2, L - .06): k.box((w + .08, .06, .07), M @ T(w / 2, -.02, z), 'timber', .01)
    k.box((.06, .06, L - a), M @ T(w, -.02, (L + a) / 2 - .02), 'timber', .01)
    k.plain((w - .02, .03, L - a - .08), M @ T(w / 2 + .01, .012, (L + a) / 2 - .03), 'lit')


def home5e():
    """Windmill: four sails turn over the roofs and grind the flour for the whole lane."""
    k = Kit(72, lean=1.1, ground=.45); k.light = True
    base, mid, top = .45, 2.74, 4.32
    F, U, R, G = grand(k, base, mid, top, 2.45, ((1, -1), (-1, -1), (-1, 1)))
    k.porthole(G, 0, top + .68, .20)
    x, y, r, z1 = -3.02, .22, 1.36, 7.55; t = .34
    round_tower(k, x, y, r, z1, 'plaster', (2.66, 5.10), ((-.12, 1.20), (-1.45, 1.20), (-.12, 3.25), (-1.45, 3.70), (-.12, 5.70), (-1.5, 6.0), (2.8, 5.8)), t)
    # a walk round the mill on struts
    at = lambda z: r - t * z / z1; zz = 5.02; w = at(zz)
    k.lathe([(w - .05, zz), (w + .62, zz), (w + .62, zz + .09), (w - .05, zz + .09)], T(x, y), 'boards', 16, False)
    ring = [(-pi * 1.02 + i * (pi * 1.02) / 6) for i in range(7)]
    pts = [(x + (w + .54) * cos(a), y + (w + .54) * sin(a)) for a in ring if x + (w + .54) * cos(a) < -2.2 or sin(a) < -.5]
    railing(k, pts, zz + .08, .66)
    for a in ring:
        k.beam((x + (w - .02) * cos(a), y + (w - .02) * sin(a), zz - .62), (x + (w + .50) * cos(a), y + (w + .50) * sin(a), zz + .02), .11, .11, out=(-sin(a), cos(a), 0))
    # the cap: a copper hood that turns into the wind
    D = at(z1) + .10
    k.lathe([(D, z1 + .02), (D + .10, z1 + .08), (D + .06, z1 + .20)] + [(max(.0005, D * cos(a)), z1 + .20 + D * 1.15 * sin(a)) for a in [pi / 2 * i / 6 for i in range(1, 7)]], T(x, y), 'softcopper', 16, False)
    k.lathe([(.12, 0), (.12, .06), (.05, .10), (.05, .24), (.09, .32), (.0005, .42)], T(x, y, z1 + .18 + D * 1.15), 'gold', 9, False)
    hz, hy = z1 + .58, y - D - .52
    k.cyl(.13, 1.5, T(x, hy + 1.45, hz, rx=pi / 2), 'timber', 10); k.lathe([(.34, 0), (.34, .12), (.20, .20)], T(x, y - D * .80, hz, rx=pi / 2), 'brass', 12)
    k.moving('gear', (x, hy, hz))
    k.lathe([(.24, 0), (.26, .05), (.26, .24), (.16, .32), (.0005, .36)], T(x, hy + .14, hz, rx=pi / 2), 'softcopper', 12)
    for i in range(4): sail(k, T(x, hy, hz, ry=.35 + i * pi / 2), 2.05)
    still(k)
    # sacks and a millstone by the mill's own door, a gabled hall at the other side
    side = (X - .08, -1.25, 4.20, 1.50); H = stone_floor(k, side, base, 2.60, 'stone', ((-1, -1), (-1, 1)))
    timber = (X - .08, -1.27, 4.22, 1.52); roof_y(k, timber, 2.62, 1.75, .42)
    k.window(H['front'], .10, 1.0, 1.24, 1.10, 3, 2); flowerbox(k, H['front'], .10, .76, 1.4); k.porthole(walls(*timber)['front'][0] @ T(0, .02), 0, 3.12, .20); k.window(H['back'], 0, 1.05, .9, .84)
    engine(k, side[2] + .60, .62, side[2])
    k.lathe([(.12, 0), (.46, 0), (.50, .04), (.50, .16), (.46, .20), (.12, .20), (.12, 0)], T(-3.95, -1.62, .42, rx=pi / 2 - .22, rz=.0), 'block', 14, False)
    flue(k, 1.15, .74, 4.8, R.z(0) + .55, .68, 1.30, 'gold')
    vane(k, X - .15, -.14, R.z(0) + .16, small_gear(k))
    lamps(k); path(k, 3, 4)
    climb(k, .9, Y, (0, 1, 0), 2.5, 1); climb(k, 4.08, -1.25, (0, -1, 0), 2.2, 1)
    garden(k, ((-2.05, -2.14, .46, 1), (1.35, -2.14, .46, 1), (2.35, -1.7, .44, 1), (3.9, -1.65, .38, 0), (-3.2, -1.75, .46, 1), (-4.45, -.9, .40, 0), (-2.6, -1.75, .38, 0), (-4.5, .7, .42, 1), (3.2, 1.9, .42, 1)), ((1.55, -2.30), (-3.0, -1.95), (2.6, -1.85)))
    return k


DESIGNS = {f.__name__: kept(f) for f in (home3b, home3c, home3d, home3e, home4b, home4c, home4d, home4e, home5b, home5c, home5d, home5e)}
LAMPS = {n: [((0, -2.35, 1.6), 18), ((.9, -2.7, 1.6), 10)] for n in DESIGNS}
VIEWS = {**VIEWS, 'hero': (-28, 14, 17), 'other': (32, 14, 17), 'back': (150, 18, 18), 'left': (-115, 18, 18), 'right': (70, 16, 18)}

if __name__ == '__main__':
    main(DESIGNS, ','.join(DESIGNS), LAMPS, VIEWS, {n: (.3, 0, {'3': 3.0, '4': 3.6, '5': 4.6}[n[4]]) for n in DESIGNS})
