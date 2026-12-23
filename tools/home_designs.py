"""More designs for the homes of level 3, 4 and 5: four each, next to the first one in tools/homes.py.

Same kit, same locked style (style/SHOPS_STYLE.md), same plot and the same front door, but bigger houses, and each one is built
round one big machine that you recognise from far away. The teapot sits on every chimney. A home gets one of the five designs of
its level at random: `designOf` in site/homes.js, which also holds the solid parts of every design.

Level 3, two floors: b the big cog, c the boiler house, d the diver, e the great wheel.
Level 4, stone and steam: b the organ house, c the flying machine, d the rocket, e the locomotive.
Level 5, a golden teapot: b the clockwork tower, c the airship, d the planets, e the great teapot.

What turns has a name that site/shops.js knows (SPIN): gear and gear_b mesh, 18 teeth against 9, so keep their speeds at 1 : 2.

Run: python3 tools/home_designs.py [--macro] [--export] [--shots clay|paint] [--only home3b,home5c] [--size 700]
"""
import math
from math import cos, pi, sin

from homes import DOOR, VIEWS, Y, flowerbox, greens, kept, path, porch, small_gear, still, teapot
from shops import Kit, Swoop, T, Vector, fence, gable, main, swoop_roof, vane, walls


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


def railing(k, pts, z, h=.78, mat='timber'):
    """A handrail on posts with thin bars."""
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        L = math.hypot(xb - xa, yb - ya); M = T(xa, ya, z, rz=math.atan2(yb - ya, xb - xa)); n = max(1, round(L / .27))
        for zz, t in ((h, .09), (.14, .06)): k.box((L, .08, t), M @ T(L / 2, 0, zz), mat, .015)
        for i in range(1, n): k.plain((.05, .035, h - .12), M @ T(L * i / n, 0, h / 2 + .06), mat)
    for x, y in pts: k.box((.12, .12, h + .16), T(x, y, z + h / 2 + .04), ch=.02)


def flue(k, x, y, z0, z1, w=.60, s=1.12, mat='copper'):
    k.chimney(x, y, z0, z1, w, pot=False); teapot(k, x, y, z1 - .07, s, mat)


def climb(k, x, y, out, top, seed=0):
    """Ivy up a wall."""
    o = Vector(out); a = Vector((-o.y, o.x, 0)); p = Vector((x, y, 0))
    k.ivy([p + o * d + a * s + Vector((0, 0, z * top)) for d, s, z in ((.10, 0, .04), (.07, -.10 + .05 * seed, .40), (.07, .10, .72), (.07, -.06, 1.0))], out, .085)



# ------------------------------------------------------------------ big machines
def along(p, d):
    """A frame at p whose z looks along d."""
    M = Vector(d).normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4(); M.translation = Vector(p); return M


def studs(k, pts, r=.042, mat='brass'):
    """Rivets, one mesh for the lot: pts are (place, direction)."""
    v, f, u = [], [], []
    for p, n in pts:
        M = along(p, n); o = len(v)
        for q, h in ((1, -.02), (1, r * .35), (.55, r * .85)): v += [M @ Vector((r * q * cos(a), r * q * sin(a), h)) for a in (0, pi * .4, pi * .8, pi * 1.2, pi * 1.6)]
        g = [(o + a * 5 + i, o + a * 5 + (i + 1) % 5, o + a * 5 + 5 + (i + 1) % 5, o + a * 5 + 5 + i) for a in (0, 1) for i in range(5)] + [tuple(range(o + 10, o + 15)), tuple(range(o + 4, o - 1, -1))]
        f += g; u += [[(.3 + .01 * i, .3 + .01 * (i % 2)) for i in range(len(t))] for t in g]
    if v: k.add(mat, v, f, u)


def hoop(k, M, r, z, h=.09, out=.05, mat='brass', n=20, rivets=0, turn=0):
    """A riveted band round a boiler or a tower."""
    k.lathe([(r - .07, z - h), (r + out, z - h), (r + out, z + h), (r - .07, z + h)], M, mat, n, False)
    if rivets:
        R = M.to_3x3(); k_ = [turn + 2 * pi * i / rivets for i in range(rivets)]
        studs(k, [(M @ Vector(((r + out - .012) * cos(a), (r + out - .012) * sin(a), z)), R @ Vector((cos(a), sin(a), 0))) for a in k_], .046, 'softcopper' if mat == 'brass' else 'brass')


def seams(k, M, r, z0, z1, n, turn=0, step=.34):
    """Upright seams on a copper barrel: a strap with rivets on it."""
    R = M.to_3x3()
    for i in range(n):
        a = turn + 2 * pi * i / n; o = Vector((cos(a), sin(a), 0)); m = max(2, round((z1 - z0) / step))
        k.beam(M @ (o * (r - .01) + Vector((0, 0, z0))), M @ (o * (r - .01) + Vector((0, 0, z1))), .15, .07, 'softcopper', 0, R @ o)
        studs(k, [(M @ (o * (r + .02) + Vector((0, 0, z0 + (z1 - z0) * (j + .5) / m))), R @ o) for j in range(m)], .036)


def bull(k, W, x, z, r, bolts=8, bars=True, deep=.26):
    """A big round ship's window: a deep brass ring with bolts, warm glass bulging out. It bites into a bent wall as well as a flat one."""
    M = W @ T(x, 0, z) @ T(rx=pi / 2)
    k.lathe([(r * 1.02, -deep), (r * 1.30, -deep), (r * 1.30, .08), (r * 1.22, .15), (r * 1.04, .15), (r * .96, .07), (r * .96, -.06)], M, 'brass', 18, False)
    k.lathe([(r * 1.0, -.05), (r * 1.0, .02), (r * .62, .085), (.0005, .11)], M, 'glow', 18, False)
    if bars:
        k.box((r * 1.96, .06, .07), W @ T(x, -.12, z), 'softcopper', .012); k.box((.07, .056, r * 1.96), W @ T(x, -.12, z), 'softcopper', .012)
    R = M.to_3x3(); studs(k, [(M @ Vector((r * 1.13 * cos(a), r * 1.13 * sin(a), .14)), R @ Vector((0, 0, 1))) for a in (2 * pi * (i + .5) / bolts for i in range(bolts))], max(.034, r * .085), 'softcopper')


def bent(k, pts, r, mat='softcopper', n=10, shut=False):
    """A tube through many points, drawn smooth; r is one radius or one for every point."""
    P = [Vector(p) for p in pts]; c = len(P); r = r if isinstance(r, (list, tuple)) else [r] * c; v = []; ref = None; arc = [0]
    for a, b in zip(P, P[1:]): arc.append(arc[-1] + (b - a).length)
    for i, p in enumerate(P):
        a, b = (P[i - 1], P[(i + 1) % c]) if shut else (P[max(0, i - 1)], P[min(c - 1, i + 1)]); d = (b - a).normalized()
        ref = (ref - d * ref.dot(d)).normalized() if ref else d.orthogonal().normalized(); w = d.cross(ref)
        v += [p + (ref * cos(2 * pi * j / n) + w * sin(2 * pi * j / n)) * r[i] for j in range(n)]
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) % c * n + (j + 1) % n, (i + 1) % c * n + j) for i in range(c if shut else c - 1) for j in range(n)]
    at = lambda i, j: (arc[min(i, c - 1)] / 2, j / n * .5)
    u = [[at(i, j), at(i, j + 1), at(i + 1, j + 1), at(i + 1, j)] for i in range(c if shut else c - 1) for j in range(n)]
    if not shut: f += [tuple(range(n - 1, -1, -1)), tuple(range((c - 1) * n, c * n))]; u += [[(.3, .3 + .01 * j) for j in range(n)]] * 2
    k.add(mat, v, f, u)


def curve(pts, m=5):
    """Points on a smooth line through pts (a Catmull-Rom spline)."""
    P = [Vector(p) for p in pts]; out = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for j in range(m): t = j / m; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [P[-1]]


def stack(k, x, y, z0, z1, r=.22, mat='iron', steam=False):
    """A tall smokestack with brass rings and a flared copper crown."""
    M = T(x, y); k.lathe([(r * 1.08, z0), (r, z1 - .1)], M, mat, 14)
    for t in (.12, .55, .90): hoop(k, M, r, z0 + (z1 - z0) * t, .05, .04, n=14)
    k.lathe([(r * .9, z1 - .34), (r * 1.15, z1 - .26), (r * 1.75, z1 + .10), (r * 1.85, z1 + .14), (r * 1.85, z1 + .24), (r * 1.4, z1 + .24), (r * 1.1, z1)], M, 'softcopper', 14, False)
    k.lathe([(r * 1.35, z1 + .06), (.0005, z1 + .061)], M, 'dark', 12, False)
    if steam: k.hook('steam', (x, y, z1 + .4))


def gauge(k, W, x, z, r=.24):
    """A pressure gauge: brass rim, white face, a needle in the green."""
    M = W @ T(x, 0, z) @ T(rx=pi / 2)
    k.lathe([(r * .9, -.12), (r * 1.18, -.12), (r * 1.18, .10), (r * .96, .13), (r * .94, .06)], M, 'brass', 14, False); k.lathe([(r, -.05), (r, .06), (.0005, .062)], M, 'plaster', 14, False)
    for i in range(7): a = -2.1 + i * .7; k.plain((.028, .04, r * .24), W @ T(x, -.060, z, ry=a) @ T(0, 0, r * .72), 'iron')
    k.plain((.036, .02, r * .85), W @ T(x, -.085, z, ry=.6) @ T(0, 0, r * .26), 'berry'); k.lathe([(r * .16, .04), (r * .16, .11), (.0005, .12)], M, 'brass', 8, False)


def cogs(k, W, x, z, r, turn=3, mats=('brass', 'softcopper'), names=('gear', 'gear_b'), y=-.55, start=0):
    """A big wheel with 18 teeth that drives a small one with 9, in front of a wall. turn: which tooth of the big one they meet at.
    The game turns them against each other at 1 : 2, so the teeth stay in step."""
    a = turn * pi / 9; q = r * .5; d = (r + q) * .938; x2, z2 = x + d * sin(a), z + d * cos(a); th = .15
    for X, Z, R, teeth, spin, m, n in ((x, z, r, 18, start, mats[0], names[0]), (x2, z2, q, 9, a + pi + pi / 9, mats[1], names[1])):
        if not n: continue
        k.cyl(R * .13, -y + .16, W @ T(X, .12, Z) @ T(rx=pi / 2), 'iron', 9)                 # the axle, held by a brass flange on the wall
        k.lathe([(R * .30, -.08), (R * .30, .07), (R * .2, .12)], W @ T(X, 0, Z) @ T(rx=pi / 2), 'brass', 12)
        k.moving(n, W @ Vector((X, y, Z))); k.gear(R, teeth, th, W @ T(X, y - th / 2, Z, ry=spin), m, .70 if R > .5 else .60)
        k.lathe([(R * .20, 0), (R * .20, .07), (R * .10, .13), (.0005, .14)], W @ T(X, y - th / 2, Z) @ T(rx=pi / 2), 'softcopper', 10, False)
        if R > .8: studs(k, [(W @ Vector((X + R * .80 * sin(t), y - th / 2, Z + R * .80 * cos(t))), W.to_3x3() @ Vector((0, -1, 0))) for t in (spin + pi / 9 * (2 * i + 1) for i in range(9))], .05, 'softcopper')
        still(k)
    return x2, z2


def gearhouse(k, f, x, top, r=.98, turn=13, ridge=.05):
    """A gable on the front wall that carries a pair of cogs and a round window behind the big one. f: the front of the timber floor."""
    half = r + .36; z = top + r * .98; G = f @ T(x, -.10); S = Swoop(half, .30, top + .12, r * 2.35)
    k.prism([(-half + .06, top - .30), (half - .06, top - .30), (half - .06, top + .14), (-half + .06, top + .14)], .12, G, 'plaster'); gable(k, S, half - .05, top + .10, G, 'plaster')
    k.box((2 * half + .10, .24, .19), G @ T(0, .0, top - .10)); y = f @ Vector((0, 0, 0))
    for s in (-1, 1): k.beam(G @ Vector((s * (half - .22), .05, top - .72)), G @ Vector((s * (half - .22), -.16, top - .16)), .14, .14, out=(1, 0, 0))
    swoop_roof(k, S, -ridge, -y.y + .10 + .40, T(x, 0, 0, rz=-pi / 2))
    k.lathe([(r * .70, -.10), (r * .80, -.10), (r * .80, .09), (r * .66, .09), (r * .66, .02)], G @ T(0, 0, z) @ T(rx=pi / 2), 'softcopper', 18, False); k.lathe([(r * .69, -.02), (r * .69, .05), (.0005, .08)], G @ T(0, 0, z) @ T(rx=pi / 2), 'glow', 18, False)
    cogs(k, G, 0, z, r, turn, y=-.62)


def driver(k, x, y, z, r, th=.16, name='flywheel', spokes=5, mat='iron'):
    """A heavy wheel that turns round x: iron rim, brass tyre, spokes and a counterweight."""
    k.moving(name, (x, y, z)); M = T(x - th / 2, y, z, ry=pi / 2)
    k.lathe([(r * .82, 0), (r * .97, 0), (r * .97, th), (r * .82, th), (r * .82, 0)], M, mat, 24, False)
    k.lathe([(r * .95, th * .2), (r, th * .2), (r, th * .8), (r * .95, th * .8)], M, 'brass', 24, False)
    for i in range(spokes): a = 2 * pi * i / spokes; k.beam((x, y, z), (x, y + r * .88 * cos(a), z + r * .88 * sin(a)), r * .13, th * .55, mat, .01, (1, 0, 0))
    k.lathe([(r * .20, -.06), (r * .20, th + .06), (r * .10, th + .12)], M, 'brass', 12); still(k)


def copper(k, x, y, r, z0, z1, hoops=(), seam=0, turn=0, mat='softcopper', n=20):
    """A round copper room: plates, straps and bands, all riveted."""
    M = T(x, y); k.lathe([(r, z0), (r, (z0 + z1) / 2), (r, z1)], M, mat, n)
    if seam: seams(k, M, r, z0, z1, seam, turn)
    for z in hoops: hoop(k, M, r, z, .10, .06, n=n, rivets=round(r * 13))
    return M


def cupola(k, x, y, r, z, h, ribs=8, turn=0, mat='softcopper', knob='brass', n=20):
    """A copper dome on a brass ring, with ribs up to a knob."""
    M = T(x, y); at = [(r * cos(t), z + h * sin(t)) for t in (pi / 2 * i / 7 for i in range(7))]
    hoop(k, M, r, z, .12, .12, n=n, rivets=round(r * 12)); k.lathe(at + [(.0005, z + h)], M, mat, n)
    for i in range(ribs):
        a = turn + 2 * pi * i / ribs
        for (p, zp), (q, zq) in zip(at, at[1:]): k.beam((x + p * cos(a), y + p * sin(a), zp), (x + q * cos(a), y + q * sin(a), zq), .11, .09, 'brass', 0, (cos(a), sin(a), .6))
    s = max(.7, min(1.3, r * .7))
    k.lathe([(.26 * s, z + h - .16), (.30 * s, z + h - .02), (.12 * s, z + h + .10), (.10 * s, z + h + .26), (.19 * s, z + h + .40), (.15 * s, z + h + .54), (.05 * s, z + h + .62), (.03 * s, z + h + .92), (.0005, z + h + .95)], M, knob, 10)
    return z + h + .95


def steamer(k, x, y, r, h, top, wall, wheel=True):
    """The engine of the house: an upright copper boiler with a glowing fire door, its stack, a pipe into the wall at x = wall, a flywheel in front."""
    s = 1 if x > wall else -1; F = T(x, y)
    k.lathe([(r + .20, -.35), (r + .18, .26), (r + .10, .34), (r * .5, .35)], F, 'block', 16, False)
    copper(k, x, y, r, .30, h, (.55, h * .55, h - .10), n=18)
    k.lathe([(r * .97, h - .12)] + [(r * cos(t), h + r * .62 * sin(t)) for t in (pi / 2 * i / 4 for i in range(4))] + [(.0005, h + r * .62)], F, 'softcopper', 18)
    stack(k, x, y, h + r * .45, top, r * .34, steam=True)
    W = F @ T(0, -r)                                                               # fire door and gauge look at the street
    k.lathe([(.22, -.16), (.27, -.16), (.27, .08), (.19, .08), (.19, .02)], W @ T(0, 0, .98) @ T(rx=pi / 2), 'iron', 12, False); k.lathe([(.21, -.02), (.21, .03), (.0005, .05)], W @ T(0, 0, .98) @ T(rx=pi / 2), 'glow', 12, False)
    for i in (-1, 0, 1): k.plain((.03, .07, .42), W @ T(i * .10, -.05, .98), 'iron')
    gauge(k, W, 0, h * .55 + .38, .17)
    z = h - .42; k.pipe([(x - s * r * .8, y + .15, z), (wall - s * .10, y + .15, z)], .10); k.lathe([(.18, -.05), (.18, .06)], along((wall, y + .15, z), (s, 0, 0)), 'brass', 10)
    k.pipe([(x, y + r * .8, 1.2), (x, y + r + .22, 1.2), (x, y + r + .22, 2.45), (wall - s * .10, y + r + .22, 2.45)], .06)
    if wheel:
        yw = y - r - .62; k.block((.46, .50, .62), T(x, yw, .24)); k.cyl(.06, abs(x - wall) + .3, along((x + s * .16, yw, .98), (-s, 0, 0)), 'steel', 8)
        k.box((.20, .22, .50), T(x, yw, .72), 'iron', .03); driver(k, x + s * .24, yw, .98, .74, .13)


def hall(k, box, base, mid, top, rise, seed_front=.34, ridge='x', over=.55, skip=(), mat='plaster', low='plaster', left=.42, right=.44, tie=True):
    """The body of a home: stone and plaster below, a timber floor that juts out, a tall tiled roof. Frames run along world x, so a window at x stands at x."""
    x0, y0, x1, y1 = box; F = stone_floor(k, box, base, mid, low, skip); up = (x0 - .05, y0 - seed_front, x1 + .05, y1 + .03); U = timber_floor(k, up, mid, top, mat)
    R = roof_x(k, up, top, rise, over, left, right) if ridge == 'x' else roof_y(k, up, top, rise, over, tie=tie)
    F['front'] = T(0, y0); U['front'] = T(0, up[1])
    return F, U, R, up


def yard(k, seed, side=False, right=5.0, extra=(), blooms=()):
    """Fence, path, and green things round the house: along the fence, never on the way to the door."""
    runs = (((-4.35, -3.0), (-1.75, -3.0)), ((-.25, -3.0), (right, -3.0))) + ((((-4.35, 1.7), (-4.35, -3.0)),) if side else ())
    path(k, 3, seed); fence(k, runs)
    greens(k, ((-3.9, -2.72, .44, 1), (-2.4, -2.70, .36, 0), (.2, -2.40, .36, 0), (1.7, -2.70, .46, 1)) + tuple(extra), ((-3.3, -2.68), (-2.9, -2.72), (1.3, -2.70), (2.1, -2.66)) + tuple(blooms))


HOUSE = (-2.6, -Y, 2.6, 2.1)                         # most of them: a metre wider and half a metre deeper than the first room


# ------------------------------------------------------------------ level 3
def home3b():
    """The big cog: a steep house with a wheel as big as a cart on its gable. It drives the kitchen, the lift and the doorbell."""
    k = Kit(61, lean=1.4, ground=.42); k.light = True
    F, U, R, up = hall(k, HOUSE, .42, 2.95, 4.62, 4.05, ridge='y', over=.50); f = U['front']
    entrance(k, F['front'], .42, 1.05); flowerbox(k, F['front'], 1.05, .86, 1.0)
    k.window(F['left'], .5, 1.15, .80, .90); k.window(F['back'], 0, 1.15, .84, .90); k.window(F['right'], 0, 1.15, .84, .90, 2, 2, True)
    for x in (-1.55, 1.55): k.window(f, x, 3.40, .86, .86)
    for n in ('left', 'right', 'back'): k.window(U[n], 0, 3.42, .80, .80)
    k.window(U['back'], 0, 5.3, .80, .90)
    # the wheel turns in front of a round window
    cogs(k, f @ T(0, -.12), 0, 6.02, 1.38, 6, y=-.62)
    k.lathe([(.98, -.10), (1.08, -.10), (1.08, .09), (.92, .09), (.92, .02)], f @ T(0, 0, 6.02) @ T(rx=pi / 2), 'softcopper', 20, False); k.lathe([(.96, -.02), (.96, .05), (.0005, .08)], f @ T(0, 0, 6.02) @ T(rx=pi / 2), 'glow', 20, False)
    # a driving pipe from the small wheel down to the door
    k.pipe([(2.42, up[1] - .14, 4.75), (2.42, up[1] - .14, 3.05), (2.42, -Y - .12, 2.75), (2.42, -Y - .12, .55)], .075)
    gauge(k, F['front'], 2.02, 2.38, .20)
    steamer(k, -3.55, .75, .60, 2.55, 6.3, -2.6)
    flue(k, 1.35, 1.0, 5.2, R.z(0) + .62, .66, 1.25)
    vane(k, 0, 1.5, R.z(0) + .16, small_gear(k))
    climb(k, 2.6, 1.3, (1, 0, 0), 2.7); climb(k, -1.7, 2.1, (0, 1, 0), 2.6, 1)
    yard(k, 3, extra=((2.95, -1.2, .46, 1), (3.0, .3, .38, 0), (1.5, 2.35, .44, 1), (-3.0, 2.0, .42, 0)), blooms=((3.2, -.9), (1.0, 2.35)))
    return k


def home3c():
    """The boiler house: somebody laid a whole ship's boiler on four stone walls and moved in. The windows are its portholes."""
    k = Kit(62, lean=1.2, ground=.42); k.light = True
    base, top = .42, 3.02; x0, y0, x1, y1 = HOUSE; cy = (y0 + y1) / 2; r, zc, L = 2.22, 4.18, 3.0
    F = stone_floor(k, HOUSE, base, top); F['front'] = T(0, y0); entrance(k, F['front'], base, 1.05); flowerbox(k, F['front'], 1.05, .86, 1.0)
    for n in ('left', 'right', 'back'): k.window(F[n], 0, 1.15, .84, .90, 2, 2, n == 'right')
    for n, (W, w) in walls(*HOUSE).items(): k.box((w + .26, .30, .26), W @ T(0, .02, top - .06))
    # cradles of thick timber carry it
    for x in (-2.35, 0, 2.35):
        k.box((.34, y1 - y0 + .50, .30), T(x, cy, top + .16), ch=.05)
        for s in (-1, 1): k.beam((x, cy + s * 2.02, top + .15), (x, cy + s * 2.20, top + 1.05), .30, .20, out=(0, s, 0))
    M = T(0, cy, zc) @ T(ry=pi / 2)
    k.lathe([(r, -L), (r, -1), (r, 1), (r, L)], M, 'softcopper', 26)
    for z in (-L + .10, -1.18, 1.18, L - .10): hoop(k, M, r, z, .12, .07, n=26, rivets=26)
    for a in (2.2, 3.5, 4.4): seams(k, M, r, -L + .3, L - .3, 1, a, .42)
    for s in (-1, 1):                                                                        # the two ends bulge, each with one big window
        E = T(s * L, cy, zc) @ T(ry=s * pi / 2); k.lathe([(r - .02, -.04), (r * .90, .16), (r * .66, .33), (r * .4, .41), (.0005, .43)], E, 'softcopper', 26, False)
        W = T(s * (L + .36), cy, zc, rz=s * pi / 2); bull(k, W, 0, .10, .80, 12)
        studs(k, [((s * (L + .15), cy + r * .90 * cos(t), zc + r * .90 * sin(t)), (s, .35 * cos(t), .35 * sin(t))) for t in (2 * pi * i / 18 for i in range(18))], .055)
    for x in (-1.85, 0, 1.85):                                                           # portholes along the front, looking a little up; two behind
        W = T(x, cy, zc) @ T(rx=-.30) @ T(0, -r); bull(k, W, 0, 0, .50 if x else .60, 8)
        if x: bull(k, T(x, cy, zc, rz=pi) @ T(rx=-.30) @ T(0, -r), 0, 0, .44, 8)
    # on top: a steam dome with a whistle, the stack, and the chimney with the teapot
    q = T(0, cy, zc + r); hoop(k, q, .62, .02, .16, .14, 'softcopper', 16); k.lathe([(.62, -.25), (.62, .55), (.56, .78), (.36, .96), (.0005, 1.02)], q, 'brass', 16)
    k.pipe([(0, cy, zc + r + .9), (0, cy, zc + r + 1.45)], .07, 'brass'); k.lathe([(.05, 0), (.13, .06), (.13, .34), (.05, .40)], T(0, cy, zc + r + 1.40), 'gold', 10)
    k.pipe([(.5, cy, zc + r + .35), (1.05, cy, zc + r + .35), (1.05, cy, zc + r - .2)], .09)
    stack(k, -1.75, cy, zc + r - .25, 8.15, .32, steam=True)
    flue(k, 1.85, cy + .1, 5.7, 7.35, .72, 1.35)
    # the wheel at the side, driven through the wall
    for s in (-.0,): k.block((.80, 1.0, .62), T(3.55, -.2, .24))
    k.box((.30, .30, .80), T(3.55, -.2, .86), 'iron', .03); k.cyl(.08, 1.2, T(2.55, -.2, 1.30, ry=pi / 2), 'steel', 9); driver(k, 3.78, -.2, 1.30, 1.12, .18)
    k.pipe([(-3.0, 1.55, 3.6), (-3.25, 1.55, 3.6), (-3.25, 1.55, .5), (-2.55, 1.55, .5)], .10); gauge(k, F['front'], 2.02, 2.36, .20)
    porch(k, F['front'], 2.62)
    climb(k, -2.6, .95, (-1, 0, 0), 2.6); climb(k, 1.4, 2.1, (0, 1, 0), 2.6)
    yard(k, 5, extra=((-3.0, -1.3, .48, 1), (-3.05, -.2, .38, 0), (3.1, -1.6, .44, 1), (3.4, 1.4, .42, 0), (-1.0, 2.35, .44, 1)), blooms=((-3.2, -1.0), (3.4, -1.7)))
    return k


def home3d():
    """The diver: an old deep-sea helmet, three metres across, sits on the corner tower and looks down the lane."""
    k = Kit(63, lean=1.3, ground=.42); k.light = True
    box = (-2.6, -Y, 2.2, 2.1); F, U, R, up = hall(k, box, .42, 2.95, 4.62, 2.95, skip=((1, -1),)); f = U['front']
    entrance(k, F['front'], .42, .50); flowerbox(k, F['front'], .50, .86, 1.0)
    k.window(F['left'], 0, 1.15, .84, .90, 2, 2, True); k.window(F['back'], 0, 1.15, .84, .90)
    for x in (-1.6, 0.05): k.window(f, x, 3.42, .82, .82)
    for x in (-1.1, 1.0): k.window(U['back'], x, 3.42, .74, .78)
    k.window(U['left'], 0, 3.42, .74, .80); k.porthole(U['left'], 0, 5.75, .30); flowerbox(k, f, -1.6, 3.20, 1.0)
    # the tower: stone foot, copper plates
    x, y, r = 2.95, -.75, 1.28; M = T(x, y); face = -.42
    k.lathe([(r + .20, -.35), (r + .16, .62), (r + .08, .74), (r - .3, .76)], M, 'stone', 18, False)
    copper(k, x, y, r, .60, 5.35, (.90, 2.85, 5.0), 8, .2)
    for a, z, q in ((face, 1.85, .46), (.75, 1.85, .40), (face, 3.95, .46), (.75, 3.95, .40)): bull(k, M @ T(rz=a) @ T(0, -r - .02), 0, z, q, 8)
    # the helmet: a bolted collar, a copper ball, one big window with a grille and two at the sides
    zc, q = 6.65, 1.62
    k.lathe([(r - .1, 5.20), (1.50, 5.30), (1.66, 5.42), (1.66, 5.56), (1.40, 5.66), (1.25, 5.9)], M, 'brass', 22, False)
    studs(k, [((x + 1.62 * cos(t), y + 1.62 * sin(t), 5.49), (cos(t), sin(t), 0)) for t in (2 * pi * i / 14 for i in range(14))], .085, 'softcopper')
    k.lathe([(q * cos(t), zc + q * .98 * sin(t)) for t in (-1.0 + (pi / 2 + 1.0) * i / 10 for i in range(10))] + [(.0005, zc + q * .98)], M, 'softcopper', 24)
    for a, s in ((face, .86), (face - 1.45, .52), (face + 1.45, .52)):
        W = M @ T(rz=a) @ T(0, -q + (.10 if s > .6 else .02)); bull(k, W, 0, zc + .05, s, 12 if s > .6 else 8, s < .6, .55)
        if s > .6:
            for i in (-1, 0, 1): k.beam(W @ Vector((i * .42, -.24, zc + .05 - .92)), W @ Vector((i * .42, -.24, zc + .05 + .92)), .075, .07, 'softcopper', .01, W.to_3x3() @ Vector((0, -1, 0)))
            for z in (-.32, .32): k.beam(W @ Vector((-.96, -.20, zc + .05 + z)), W @ Vector((.96, -.20, zc + .05 + z)), .075, .07, 'softcopper', .01, W.to_3x3() @ Vector((0, -1, 0)))
            k.lathe([(1.02, .12), (1.14, .12), (1.14, .28), (1.02, .28), (1.02, .12)], W @ T(0, 0, zc + .05) @ T(rx=pi / 2), 'softcopper', 18, False)
    k.lathe([(.34, zc + q - .16), (.34, zc + q + .06), (.16, zc + q + .12), (.12, zc + q + .36), (.22, zc + q + .44), (.22, zc + q + .58), (.0005, zc + q + .62)], M, 'brass', 12)
    # its air hose loops back over the roof to the pump
    hose = curve([(x - .75, y + .85, 7.75), (x - 1.15, y + 1.55, 8.35), (x - 2.0, y + 1.9, 8.25), (x - 2.45, y + 1.75, 7.4), (x - 2.5, y + 1.7, 6.7)], 5); bent(k, hose, .15, 'leather', 9)
    for i in (0, len(hose) - 1): d = (hose[1] - hose[0]) if i == 0 else hose[-1] - hose[-2]; k.lathe([(.10, -.14), (.22, -.12), (.22, .12), (.10, .14)], along(hose[i], d), 'brass', 10)
    steamer(k, -3.55, .75, .58, 2.45, 5.9, -2.6)
    flue(k, -1.2, 1.0, 5.2, R.z(0) + .62, .66, 1.25)
    vane(k, -2.3, .05, R.z(0) + .16, small_gear(k))
    climb(k, -1.7, 2.1, (0, 1, 0), 2.7, 1)
    yard(k, 2, extra=((1.4, -2.2, .42, 1), (4.5, -1.2, .46, 1), (4.4, .3, .38, 0), (3.0, 1.3, .44, 1), (-3.0, 2.0, .42, 0)), blooms=((4.55, -.8), (3.4, 1.2)))
    return k


def home3e():
    """The great wheel: it stands taller than the door, turns in its stone pit, and a belt runs up to the attic."""
    k = Kit(64, lean=1.3, ground=.42); k.light = True
    box = (-1.95, -Y, 3.1, 2.1); F, U, R, up = hall(k, box, .42, 2.95, 4.62, 3.2); f = U['front']
    entrance(k, F['front'], .42, .85); flowerbox(k, F['front'], .85, .86, 1.0); k.window(F['front'], 2.35, 1.12, .84, .90, 2, 2, True)
    k.window(F['back'], 0, 1.15, .84, .90); k.window(F['right'], 0, 1.15, .84, .90, 2, 2, True); k.window(U['right'], 0, 3.42, .74, .80); k.porthole(U['right'], 0, 5.8, .30)
    for x in (-1.1, 1.1): k.window(U['back'], x, 3.42, .74, .78)
    k.window(f, DOOR, 3.42, .82, .82); flowerbox(k, f, DOOR, 3.20, 1.0)
    # upstairs a copper room hangs out of the wall, with three round windows
    x, y, r = 1.45, up[1] + .10, 1.12; M = T(x, y)
    k.lathe([(.12, 2.45), (.55, 2.72), (r, 3.18)], M, 'brass', 20); copper(k, x, y, r, 3.12, 5.10, (3.24, 4.98)); cupola(k, x, y, r + .02, 5.16, 1.02, 8, .2)
    for a, q in ((-1.05, .38), (0, .50), (1.05, .38)): bull(k, M @ T(rz=a) @ T(0, -r - .02), 0, 4.08, q, 8)
    # the wheel, its pit, the engine that turns it and the belt
    wx, wy, wz, wr = -3.35, .10, 2.05, 1.82
    k.plinth(-3.95, -1.55, -2.75, 1.75, .46, .02); k.box((.52, 2.9, .06), T(wx, .1, .46), 'dark', .0)
    for s in (-1, 1): k.beam((wx + s * .46, wy - .75, .40), (wx + s * .30, wy, wz + .12), .22, .20, out=(s, 0, 0)); k.beam((wx + s * .46, wy + .75, .40), (wx + s * .30, wy, wz + .12), .22, .20, out=(s, 0, 0)); k.box((.24, .44, .40), T(wx + s * .32, wy, wz), 'iron', .05)
    k.cyl(.10, 1.95, T(wx - .50, wy, wz, ry=pi / 2), 'steel', 10); driver(k, wx, wy, wz, wr, .26, spokes=8)
    k.lathe([(.62, 0), (.62, .16)], T(-2.70, wy, wz, ry=pi / 2), 'brass', 16); px, pz = -2.62, 5.45                # belt pulley, and the one under the gable
    k.lathe([(.36, 0), (.36, .16)], T(px - .08, wy, pz, ry=pi / 2), 'brass', 14); k.cyl(.07, .9, T(px - .12, wy, pz, ry=pi / 2), 'steel', 8)
    for s in (-1, 1): k.beam((px, wy + s * .61, wz), (px, wy + s * .355, pz), .12, .05, 'leather', 0, (0, s, 0))
    flue(k, 0, 1.0, 5.2, R.z(0) + .62, .66, 1.25)
    vane(k, 2.7, .05, R.z(0) + .16, small_gear(k))
    steamer(k, 4.05, .95, .56, 2.35, 5.6, 3.1, False)
    climb(k, -.9, 2.1, (0, 1, 0), 2.7, 1)
    yard(k, 4, extra=((3.4, -1.5, .46, 1), (3.5, -.4, .38, 0), (1.9, 2.35, .44, 1), (-2.55, 2.1, .42, 0)), blooms=((3.7, -1.2), (2.3, 2.4)))
    return k


# ------------------------------------------------------------------ level 4
def home4b():
    """The organ house: the wind of its boiler plays nine brass pipes, taller than the roof. Quiet hours are from nine."""
    k = Kit(65, lean=1.0, ground=.45); k.light = True
    base, mid, top = .45, 3.0, 4.72
    box = (-2.6, -Y, 1.75, 2.1); F, U, R, up = hall(k, box, base, mid, top, 3.0, skip=((1, -1), (1, 1))); f = U['front']
    entrance(k, F['front'], base, .72, False); flowerbox(k, F['front'], .72, .86, .9); porch(k, F['front'], 2.66)
    k.window(F['left'], -.6, 1.18, .80, .90); k.window(F['back'], 0, 1.15, .84, .90); k.window(U['left'], 0, mid + .46, .74, .82); k.porthole(U['left'], 0, 5.85, .30)
    k.window(f, -1.75, mid + .46, .78, .82); k.window(f, .95, mid + .46, .74, .82); flowerbox(k, f, -1.75, mid + .24, .9)
    for x in (-1, 1): k.window(U['back'], x, mid + .46, .72, .78)
    # the organ stands on a stone hall with its own tall roof behind it
    side = (1.65, -1.55, 4.95, 2.0); cx = (side[0] + side[2]) / 2; S = stone_floor(k, side, base, mid, 'stone', ((-1, 1),))
    k.window(S['right'], 0, 1.15, .84, .90, 2, 2, True); k.window(S['back'], .2, 1.12, .8, .8)
    tall = (1.60, -1.55, 5.0, 2.03); V = timber_floor(k, tall, mid, 5.3); Q = roof_y(k, tall, 5.3, 2.7, .42, .30); k.window(V['right'], 0, mid + .6, .80, .90); k.window(V['back'], 0, mid + .6, .80, .90); k.window(V['back'], 0, 5.7, .7, .8)
    # its case: a stone foot with the bellows window, a shelf of thick timber, posts between the groups of pipes
    yo = side[1] - .42
    k.plinth(1.85, -2.30, 4.80, -1.45, 1.02, .02); k.box((3.20, 1.02, .30), T(cx, -1.92, 1.16), 'timber', .05)
    gauge(k, T(cx, -2.32), -1.12, .62, .22); gauge(k, T(cx, -2.32), 1.12, .62, .22)
    for x in (-.55, 0, .55): k.box((.36, .10, .34), T(cx + x, -2.34, .62), 'iron', .02); k.plain((.28, .06, .06), T(cx + x, -2.40, .70), 'glow'); k.plain((.28, .06, .06), T(cx + x, -2.40, .56), 'glow')
    tops = (5.0, 5.9, 6.9, 7.9, 9.0, 7.9, 6.9, 5.9, 5.0); rr = (.145, .155, .165, .175, .21, .175, .165, .155, .145)
    x = cx - sum(rr) - .045 * 4
    for i, (z1, r) in enumerate(zip(tops, rr)):
        x += r; m = 'brass' if i % 2 else 'softcopper'; P = T(x, yo - .16 * (i == 4) - .06 * (i in (3, 5)))
        k.lathe([(.045, 1.24), (.06, 1.34), (r, 2.05), (r, 2.4), (r, z1)], P, m, 14); k.lathe([(r * 1.0, z1 + .004), (.0005, z1 + .006)], P, 'dark', 14, False)
        k.lathe([(r + .03, z1 - .09), (r + .045, z1 - .05), (r + .045, z1 + .02), (r - .02, z1 + .03), (r - .02, z1 - .12)], P, 'brass' if m != 'brass' else 'softcopper', 14, False)
        k.box((r * 1.15, .10, .17), P @ T(0, -r + .015, 2.22), 'dark', .0); k.box((r * 1.45, .13, .05), P @ T(0, -r - .0, 2.33), 'brass', .01)
        x += r + .045
    for z, w, d in ((3.35, 3.20, .24), (4.75, 3.05, .20)):                                         # two rails hold them, with a bracket at each end
        k.box((w, .16, d), T(cx, yo + .20, z), 'timber', .04); k.box((w, .10, .12), T(cx, yo - .235, z), 'door', .02)
    k.box((1.62, .10, .12), T(cx, yo - .27, 6.35), 'door', .02); k.box((1.55, .14, .16), T(cx, yo + .22, 6.35), 'timber', .03); k.beam((cx, yo + .2, 6.30), (cx, yo + .75, 6.30), .14, .14, out=(1, 0, 0))
    for s in (-1, 1): k.box((.22, .30, 4.0), T(cx + s * 1.55, yo, 3.2), ch=.04); k.lathe([(.10, 0), (.17, .10), (.17, .22), (.06, .34), (.0005, .46)], T(cx + s * 1.55, yo, 5.18), 'gold', 10); k.box((.12, .50, .12), T(cx + s * 1.55, yo + .22, 4.75), ch=.02)
    k.hook('steam', (cx, yo - .16, 9.3))
    # the air comes from a boiler at the other side, through one thick pipe
    steamer(k, -3.55, .75, .62, 2.6, 6.2, -2.6); k.hook('steam', (cx, yo - .16, 9.3))
    gearhouse(k, f, -.75, top, .98, 13)
    flue(k, .2, 1.05, 5.3, R.z(0) + .60, .68, 1.3); vane(k, cx, 1.2, Q.z(0) + .16, small_gear(k))
    climb(k, 4.95, 1.2, (1, 0, 0), 2.8); climb(k, -1.6, 2.1, (0, 1, 0), 2.7, 1)
    yard(k, 4, True, extra=((1.4, -2.2, .40, 1), (5.2, -1.9, .44, 1), (3.0, 2.35, .44, 1), (-3.8, -1.6, .42, 1)), blooms=((-3.9, -1.2), (5.2, -1.6)))
    return k


def home4c():
    """The flying machine: a copper gyrocopter waits on the roof of the workshop, warm and ready, for whoever forgot the milk."""
    k = Kit(66, lean=1.0, ground=.45); k.light = True
    base, mid, top = .45, 3.0, 4.72; box = (-2.6, -Y, 1.45, 2.1)
    F, U, R, up = hall(k, box, base, mid, top, 3.75, ridge='y', over=.46, skip=((1, -1), (1, 1))); c = -.575; f = U['front']
    entrance(k, F['front'], base, .62, False); flowerbox(k, F['front'], .62, .86, .9); porch(k, F['front'], 2.66)
    k.window(F['left'], .5, 1.18, .84, .90); k.window(F['back'], 0, 1.15, .84, .90)
    for x in (-1.75, .60): k.window(f, x, mid + .46, .80, .82)
    k.window(U['back'], 0, mid + .46, .8, .78); k.window(U['left'], 0, mid + .46, .74, .82); k.window(U['back'], 0, 5.4, .7, .8)
    bull(k, f @ T(0, -.03), c, 5.75, .62, 12); flowerbox(k, f, c, mid + .24, .9); k.box((.19, .20, top - mid), f @ T(c, .0, (top + mid) / 2 + .05))
    # the workshop, a copper band round its flat roof, and a big round gate where the engine hangs
    x0, y0, x1, y1 = side = (1.35, -1.95, 5.05, 2.1); z = 3.05; cx, cy = 3.35, .05; S = stone_floor(k, side, .42, z, 'stone', ((-1, -1), (-1, 1)))
    bull(k, S['front'] @ T(0, -.03), .15, 1.72, .82, 14); k.window(S['back'], 0, 1.1, .9, .9); bull(k, S['right'] @ T(0, -.03), 0, 1.72, .56, 10)
    k.box((x1 - x0 + .40, y1 - y0 + .40, .24), T((x0 + x1) / 2, (y0 + y1) / 2, z + .04), 'softcopper', .05); k.box((x1 - x0 + .24, y1 - y0 + .24, .08), T((x0 + x1) / 2, (y0 + y1) / 2, z + .18), 'boards', .02)
    studs(k, [((x0 + .1 + (x1 - x0 + .1) * i / 11, y0 - .20, z + .04), (0, -1, 0)) for i in range(12)] + [((x1 + .20, y0 + .05 + (y1 - y0 - .1) * i / 11, z + .04), (1, 0, 0)) for i in range(12)], .05)
    zd = z + .22; a, b, d, e = 1.75, y0 - .02, x1 + .02, y1 + .02
    railing(k, ((a, b), (cx, b), (d, b), (d, cy), (d, e), (cx, e), (a, e)), zd, .74, 'softcopper')
    # the machine: skids, a round copper body with a glass nose, a boom with a little propeller, two stub wings
    B = T(cx, cy, 0, rz=.42); zb = zd + 1.02
    for s in (-1, 1):
        k.pipe([B @ Vector((s * .55, -1.05, zd + .16)), B @ Vector((s * .55, -.85, zd + .05)), B @ Vector((s * .55, .75, zd + .05))], .05, 'iron')
        for q in (-.5, .4): k.beam(B @ Vector((s * .55, q, zd + .04)), B @ Vector((s * .38, q * .8, zb - .35)), .09, .09, 'iron', .01, (1, 0, 0))
    H = B @ T(0, 0, zb) @ T(rx=-pi / 2)
    k.lathe([(.60, -.62), (.70, -.30), (.74, .05), (.68, .45), (.48, .85), (.24, 1.15), (.15, 1.45), (.10, 2.15), (.0005, 2.18)], H, 'softcopper', 18, False)
    k.lathe([(.0005, -1.08), (.26, -1.03), (.45, -.90), (.57, -.72), (.61, -.58)], H, 'glow', 18, False)
    hoop(k, H, .62, -.60, .06, .05, n=18, rivets=12); hoop(k, H, .735, .05, .05, .04, n=18, rivets=12); hoop(k, H, .47, .86, .05, .05, n=16)
    for i in range(6): k_ = i * pi / 3; bent(k, [H @ Vector((q * cos(k_), q * sin(k_), z)) for q, z in ((.62, -.60), (.585, -.73), (.46, -.92), (.27, -1.05), (.05, -1.10))], .032, 'brass', 5)      # the frame of the glass nose
    k.lathe([(.0005, -1.17), (.10, -1.14), (.12, -1.04)], H, 'brass', 10, False)
    for s in (-1, 1): bull(k, B @ T(rz=s * pi / 2) @ T(0, -.71), 0, zb + .08, .25, 6, False, .16); k.prism([(0, -.30), (.85, -.18), (.95, .12), (0, .28)], .06, B @ T(s * .62, .18, zb - .10) @ T(rx=pi / 2) @ T(rz=0 if s > 0 else 0) @ (T() if s > 0 else T(ry=pi)), 'paint')
    k.prism([(1.55, .02), (2.02, .02), (2.16, .72), (1.86, .78)], .06, B @ T(-.03, 0, zb, rz=pi / 2) @ T(0, -.0), 'paint'); k.prism([(1.62, 0), (2.02, 0), (1.95, -.40), (1.75, -.42)], .06, B @ T(-.03, 0, zb, rz=pi / 2), 'paint')
    m = B @ Vector((0, 0, zb + .55)); k.lathe([(.30, -.02), (.26, .16), (.09, .24), (.075, .74)], T(*m), 'brass', 12)
    hub = m + Vector((0, 0, .74)); k.moving('rotor', hub); k.lathe([(.15, -.04), (.17, .04), (.17, .16), (.08, .24), (.0005, .30)], T(*hub), 'softcopper', 10)
    for i in range(3): G = T(*hub, rz=.5 + i * 2 * pi / 3) @ T(0, 0, .08, rx=.12); k.box((.50, .08, .07), G @ T(.30, 0, 0), 'brass', .01); k.box((1.05, .26, .045), G @ T(1.02, 0, 0), 'boards', .012); k.box((.10, .28, .06), G @ T(1.54, 0, 0), 'brass', .01)
    still(k)
    k.pipe([(1.95, 1.75, zd - .05), (1.95, 1.75, zd + 1.0), (2.35, 1.75, zd + 1.0)], .08); k.barrel(4.65, 1.7, zd - .02, .24, .62); k.barrel(4.62, -1.55, zd - .02, .22, .50)
    steamer(k, -3.55, .75, .62, 2.6, 6.2, -2.6)
    flue(k, -1.75, 1.2, 5.0, R.z(0) + .50, .66, 1.3); vane(k, c, 1.5, R.z(0) + .16, small_gear(k))
    climb(k, -1.6, 2.1, (0, 1, 0), 2.7, 1); climb(k, x0 + .35, y0, (0, -1, 0), 2.5)
    yard(k, 1, True, extra=((2.6, -2.3, .42, 0), (4.6, -2.35, .46, 1), (3.0, 2.4, .42, 1), (-3.8, -1.6, .42, 1)), blooms=((-3.9, -1.2), (4.9, -2.3)))
    return k


def home4d():
    """The rocket: three round rooms on top of each other, with fins. It has never flown, but the kettle is always on."""
    k = Kit(67, lean=.9, ground=.45); k.light = True
    base, mid, top = .45, 3.0, 4.72; box = (-2.6, -Y, 1.75, 2.1)
    F, U, R, up = hall(k, box, base, mid, top, 3.0, skip=((1, -1),)); f = U['front']
    entrance(k, F['front'], base, .72, False); flowerbox(k, F['front'], .72, .86, .9); porch(k, F['front'], 2.66)
    k.window(F['left'], -.6, 1.18, .80, .90); k.window(F['back'], 0, 1.15, .84, .90); k.window(U['left'], 0, mid + .46, .74, .82); k.porthole(U['left'], 0, 5.85, .30)
    for x in (-1.75, -.3): k.window(f, x, mid + .46, .80, .82)
    flowerbox(k, f, -1.75, mid + .24, .9)
    for x in (-1, 1): k.window(U['back'], x, mid + .46, .72, .78)
    # launch ring, nozzle, body, nose
    x, y = 3.45, -.05; M = T(x, y); face = -.36
    k.lathe([(1.62, -.35), (1.60, .34), (1.50, .44), (1.05, .46), (.98, .30), (.0005, .28)], M, 'stone', 20, False); k.lathe([(.80, .25), (.0005, .32)], M, 'glow', 14, False)
    k.lathe([(.92, .42), (.86, .60), (.62, .98), (.60, 1.20), (.40, 1.25)], M, 'iron', 18, False); hoop(k, M, .72, .84, .05, .10, n=18)
    prof = [(.55, 1.08), (1.00, 1.32), (1.22, 1.9), (1.38, 3.0), (1.42, 4.2), (1.36, 5.4), (1.20, 6.5), (.96, 7.4)]
    at = lambda z: next(a + (b - a) * (z - p) / (q - p) for (a, p), (b, q) in zip(prof, prof[1:]) if z <= q + 1e-6)
    k.lathe(prof, M, 'softcopper', 24, False); k.lathe([(.80, 7.30), (1.0, 7.34), (.94, 7.46), (.76, 7.95), (.50, 8.55), (.24, 9.02), (.0005, 9.25)], M, 'paint', 24, False)
    k.lathe([(.20, 8.88), (.34, 8.94), (.17, 9.12), (.06, 9.26), (.04, 9.75), (.11, 9.83), (.11, 9.93), (.0005, 10.02)], M, 'gold', 10, False)
    for z, h in ((1.55, .09), (2.75, .08), (4.45, .08), (6.15, .08), (7.38, .12)): hoop(k, M, at(min(z, 7.39)), z, h, .07, n=24, rivets=20)
    for i in range(8):
        a = .25 + 2 * pi * i / 8; o = Vector((cos(a), sin(a), 0)); zs = [1.6, 2.7, 3.8, 5.0, 6.2, 7.3]
        for p, q in zip(zs, zs[1:]): k.beam(M @ (o * (at(p) - .01) + Vector((0, 0, p))), M @ (o * (at(q) - .01) + Vector((0, 0, q))), .13, .07, 'softcopper', 0, o)
    for a, z, q in ((face, 3.6, .58), (face, 5.3, .50), (1.0, 3.6, .42), (1.0, 5.3, .40), (2.5, 3.6, .42), (face, 6.75, .30)): bull(k, M @ T(rz=a) @ T(0, -at(z) - .0), 0, z, q, 10 if q > .45 else 8)
    for i in range(4):                                                                      # fins, standing on the ring
        a = face + pi / 4 + i * pi / 2; G = M @ T(rz=a - pi / 2) @ T(0, 0, 0)
        k.prism([(1.10, 1.50), (1.30, 2.9), (1.62, 2.35), (1.90, 1.35), (1.92, .42), (1.56, .42), (1.42, 1.02)], .13, G @ T(0, -.065), 'paint'); k.beam(G @ Vector((1.33, 0, 2.95)), G @ Vector((1.68, 0, 2.38)), .17, .09, 'brass', .02, G.to_3x3() @ Vector((1, 0, 1)))
        k.beam(G @ Vector((1.64, 0, 2.42)), G @ Vector((1.95, 0, 1.36)), .17, .09, 'brass', .02, G.to_3x3() @ Vector((1, 0, 0))); k.beam(G @ Vector((1.94, 0, 1.42)), G @ Vector((1.96, 0, .40)), .17, .09, 'brass', .02, G.to_3x3() @ Vector((1, 0, 0)))
    # the way over from upstairs, and the fuel pipes
    k.box((1.10, 1.15, 1.75), T(1.95, .35, mid + .95), 'boards', .03); k.box((1.05, 1.34, .16), T(1.95, .35, mid + .08)); k.box((1.05, 1.34, .16), T(1.95, .35, mid + 1.82)); k.window(T(1.95, .35 - .58), -.05, mid + .55, .48, .74)
    for q, zz in ((-.42, 5.6), (-.70, 5.9)): k.pipe([(1.1, y + q - .55, zz), (2.45, y + q - .15, zz)], .0 + .075)
    steamer(k, -3.55, .75, .62, 2.6, 6.2, -2.6)
    gearhouse(k, f, -.45, top, .98, 13)
    flue(k, -.9, 1.05, 5.3, R.z(0) + .60, .68, 1.3); vane(k, -2.3, .05, R.z(0) + .16, small_gear(k))
    climb(k, -1.62, 2.07, (0, 1, 0), 2.6)
    yard(k, 2, True, extra=((1.6, -2.2, .42, 1), (4.95, -1.9, .44, 1), (3.0, 2.2, .44, 1), (-3.8, -1.6, .42, 1), (4.9, 1.7, .4, 0)), blooms=((-3.9, -1.2), (4.7, -2.1)))
    return k


def home4e():
    """The locomotive: Engine No. 9 came through the wall one winter and was so warm that nobody sent it back."""
    k = Kit(68, lean=.8, ground=.45); k.light = True
    base, mid, top = .45, 3.0, 4.72; box = (-2.6, -Y, 1.85, 2.1)
    F, U, R, up = hall(k, box, base, mid, top, 3.0, skip=((1, 1),)); f = U['front']
    entrance(k, F['front'], base, .75); flowerbox(k, F['front'], .75, .86, 1.0); porch(k, F['front'], 2.66)
    k.window(F['left'], 0, 1.18, .84, .90, 2, 2, True); k.window(F['back'], 0, 1.15, .84, .90); k.window(U['left'], 0, mid + .46, .74, .82); k.porthole(U['left'], 0, 5.85, .30)
    for x in (-1.75, -.35, 1.05): k.window(f, x, mid + .46, .80, .82)
    flowerbox(k, f, -.35, mid + .24, .9)
    for x in (-1, 1): k.window(U['back'], x, mid + .46, .72, .78)
    # rails on sleepers
    cx = 3.62
    for i in range(7): k.box((2.75, .26, .16), T(cx, -2.62 + i * .74, .05), ch=.03)
    for s in (-1, 1): k.box((.12, 5.0, .16), T(cx + s * .92, -.35, .20), 'iron', .02)
    # frame, boiler, smokebox with its round door
    r, zc = 1.12, 2.62; k.box((1.55, 4.3, .34), T(cx, -.35, 1.20), 'iron', .05); k.box((2.30, .28, .46), T(cx, -2.55, 1.16), 'comb', .04)
    for s in (-1, 1): k.lathe([(.17, 0), (.17, .16), (.24, .18), (.24, .26), (.0005, .28)], T(cx + s * .72, -2.68, 1.18, rx=pi / 2), 'brass', 12)
    M = T(cx, 0, zc) @ T(rx=pi / 2)                                      # z of M runs to the street
    k.lathe([(r, -1.0), (r, .3), (r, 1.55)], M, 'softcopper', 24); k.lathe([(r + .06, 1.45), (r + .06, 2.35), (r - .02, 2.45)], M, 'iron', 24)
    for z in (-.35, .55, 1.45): hoop(k, M, r, z, .08, .08, n=24, rivets=18)
    hoop(k, M, r + .04, 2.38, .09, .06, n=24, rivets=18); k.lathe([(.90, 2.40), (.88, 2.54), (.55, 2.66), (.0005, 2.70)], M, 'iron', 22, False)
    D = T(cx, -2.62, zc); k.lathe([(.80, -.10), (.92, -.10), (.92, .05), (.80, .06)], D @ T(rx=pi / 2), 'brass', 22, False)
    for z in (-.38, .38): k.box((1.05, .06, .11), D @ T(-.35, -.04, z), 'brass', .015)
    k.lathe([(.10, -.05), (.10, .12), (.0005, .14)], D @ T(rx=pi / 2), 'brass', 10); k.box((.52, .05, .06), D @ T(0, -.13, 0, ry=.6), 'brass', .01)
    # the lamp, the stack, a brass dome, the bell, the cow catcher
    k.box((.30, .40, .12), D @ T(0, .16, r + .08), 'iron', .02); k.lathe([(.26, -.10), (.29, .30), (.31, .36), (.24, .36)], D @ T(0, .10, r + .38) @ T(rx=pi / 2), 'brass', 14); k.lathe([(.25, .30), (.25, .365), (.0005, .40)], D @ T(0, .10, r + .38) @ T(rx=pi / 2), 'glow', 14, False); k.box((.16, .34, .34), D @ T(0, .16, r + .24), 'iron', .02)
    stack(k, cx, -1.72, zc + r - .15, 6.55, .34, steam=True); k.lathe([(.66, -.24), (.54, .06), (.40, .16)], T(cx, -1.72, zc + r), 'softcopper', 16, False)
    k.lathe([(.60, -.24), (.50, .06), (.48, .50), (.40, .72), (.22, .86), (.0005, .90)], T(cx, -.30, zc + r), 'brass', 18, False); k.lathe([(.08, .82), (.06, 1.02), (.12, 1.10), (.0005, 1.18)], T(cx, -.30, zc + r), 'gold', 8)
    for s in (-1, 1): k.beam((cx + s * .28, -1.02, zc + r - .1), (cx + s * .22, -1.02, zc + r + .52), .07, .07, 'brass', .01, (0, 1, 0))
    k.cyl(.03, .5, T(cx - .25, -1.02, zc + r + .48, ry=pi / 2), 'iron', 6); k.moving('swing', (cx, -1.02, zc + r + .48)); k.lathe([(.05, 0), (.13, -.08), (.16, -.24), (.22, -.34), (.18, -.34), (.0005, -.26)], T(cx, -1.02, zc + r + .50), 'gold', 12, False); still(k)
    for i in range(7): q = (i - 3) / 3; k.beam((cx + q * 1.02, -2.62, .98), (cx + q * .92, -3.10 + .28 * abs(q), .20), .10, .09, 'comb', .015, (0, -1, 0))
    k.beam((cx - 1.0, -2.84, .24), (cx, -3.12, .24), .12, .12, 'iron', .02, (0, -1, 0)); k.beam((cx, -3.12, .24), (cx + 1.0, -2.84, .24), .12, .12, 'iron', .02, (0, -1, 0))
    # wheels that turn all day
    for n, y, q in (('wheel_b', -1.72, .52), ('flywheel', -.42, .86), ('wheel_c', 1.18, .60)):
        for s in (1,): driver(k, cx + 1.02, y, .27 + q, q, .16, n, 6, 'comb')
        k.cyl(.09, 2.0, T(cx - .98, y, .27 + q, ry=pi / 2), 'steel', 8); W = T(cx - 1.02, y, .27 + q, ry=pi / 2); k.lathe([(q * .74, -.06), (q, -.06), (q, .06), (q * .74, .06), (q * .74, -.06)], W, 'comb', 18, False); k.box((.08, q * 1.6, .12), T(cx - 1.02, y, .27 + q), 'comb', .01); k.box((.075, .12, q * 1.6), T(cx - 1.02, y, .27 + q), 'comb', .01)
    k.pipe([(cx + 1.02, -2.3, 2.0), (cx + 1.30, -1.9, 2.0), (cx + 1.30, .9, 2.0)], .05, 'brass'); k.box((.30, 3.3, .10), T(cx + 1.18, -.65, 1.86), 'boards', .02)
    k.lathe([(.22, -.35), (.24, -.3), (.24, .3), (.22, .35)], T(cx + 1.14, -1.75, 1.25, rx=pi / 2), 'brass', 14)
    # the cab grew into a room of its own
    cab = (2.10, .55, 5.12, 2.12); k.plinth(2.2, .75, 5.0, 2.05, 1.05, .02); C = timber_floor(k, cab, 1.02, 4.55, 'door', False, False); roof_x(k, cab, 4.55, 1.55, .50, .30, .34)
    k.window(C['right'], 0, 2.75, .82, .95, 2, 2); k.window(C['back'], 0, 2.35, 1.1, .95, 3, 2)
    for s in (-1, 1): k.window(C['front'], s * 1.28, 3.35, .32, .62, 1, 2)
    steamer(k, -3.55, .75, .55, 2.3, 5.6, -2.6); k.hook('steam', (cx, -1.72, 6.95)); gauge(k, F['front'], 1.62, 2.40, .17)
    flue(k, .2, 1.05, 5.3, R.z(0) + .60, .68, 1.3); vane(k, -2.3, .05, R.z(0) + .16, small_gear(k))
    climb(k, -1.62, 2.05, (0, 1, 0), 2.6)
    yard(k, 3, True, 2.25, extra=((2.15, -2.3, .40, 1), (5.25, -2.3, .44, 1), (3.0, 2.4, .44, 1), (-3.8, -1.6, .42, 1)), blooms=((-3.9, -1.2), (5.2, -2.6)))
    return k


# ------------------------------------------------------------------ level 5
def gates(k):
    for x in (DOOR - .92, DOOR + .92):                                   # two lamps at the gate
        k.box((.11, .11, 1.30), T(x, -2.98, .62), ch=.02); k.lathe([(.085, .0), (.11, .26)], T(x, -2.98, 1.25), 'glow', 6); k.lathe([(.09, .24), (.15, .26), (.05, .36), (.0005, .40)], T(x, -2.98, 1.25), 'brass', 6, False)


def dial(k, M, r):
    """A clock face: white, twelve marks, two hands, a deep brass rim. M: its middle, facing -y."""
    F = M @ T(rx=pi / 2)
    k.lathe([(.0005, .05), (r * .92, .05), (r * .92, -.10)], F, 'plaster', 24, False); k.lathe([(r * .88, -.10), (r * 1.10, -.10), (r * 1.10, .10), (r * 1.0, .16), (r * .88, .12), (r * .88, -.10)], F, 'softcopper', 24, False)
    for i in range(12): a = i * pi / 6; k.plain((.07 if i % 3 else .11, .05, r * (.12 if i % 3 else .20)), M @ T(0, -.065, 0, ry=a) @ T(0, 0, r * .72), 'iron')
    for a, L, w in ((.85, r * .66, .075), (-1.05, r * .46, .11)): k.plain((w, .04, L), M @ T(0, -.10 - w * .4, 0, ry=a) @ T(0, 0, L * .42), 'iron')
    k.lathe([(.10, 0), (.10, .20), (.0005, .23)], F, 'brass', 10, False)


def home5b():
    """The clockwork tower: the island reads the time here, and the wheels that make it run all the way down the front."""
    k = Kit(69, lean=.8, ground=.45); k.light = True
    base, mid, top = .45, 3.05, 4.95; box = (-1.72, -Y, 2.75, 2.1)
    F, U, R, up = hall(k, box, base, mid, top, 3.35, left=-.22, skip=((-1, -1), (-1, 1), (1, 1))); f = U['front']
    flowerbox(k, F['front'], .88, .86, 1.0); entrance(k, F['front'], base); porch(k, F['front'], 2.70); k.window(F['back'], 0, 1.15, .84, .90); k.window(F['front'], 2.12, 1.12, .62, .90)
    for x in (-.95, .55, 2.0): k.window(f, x, mid + .52, .80, .90)
    flowerbox(k, f, .55, mid + .30, .9); k.window(U['right'], 0, mid + .52, .74, .84); k.porthole(U['right'], 0, 6.2, .32)
    for x in (-1, 1): k.window(U['back'], x, mid + .52, .74, .82)
    # the tower
    x0, y0, x1, y1 = -4.55, -1.45, -1.70, 1.40; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    S = stone_floor(k, (x0, y0, x1, y1), .55, 3.05, 'stone', ((1, 1),)); inner = (x0 + .06, y0 + .06, x1 - .06, y1 - .06); W = walls(*inner)
    for M, L in W.values(): k.box((L, .20, 5.0), M @ T(0, .10, 5.4), 'plaster', .04)
    k.box((x1 - x0 + .24, y1 - y0 + .24, .26), T(cx, cy, 3.10))
    for sx, x in ((-1, inner[0]), (1, inner[2])):
        for sy, y in ((-1, inner[1]), (1, inner[3])): k.box((.34, .34, 4.6), T(x - sx * .12, y - sy * .12, 5.45), 'softcopper', .05); studs(k, [((x + sx * .045 if d else x - sx * .12, y - sy * .12 if d else y + sy * .045, 3.5 + i * .46), (sx * d, sy * (1 - d), 0)) for d in (0, 1) for i in range(9)], .045)
    k.window(S['left'], 0, 1.25, .80, .95); bull(k, S['front'] @ T(0, -.02), 0, 1.70, .52, 10)
    k.window(W['left'][0], 0, 4.2, .76, .95); k.window(W['left'][0], 0, 6.2, .76, .95); k.window(W['back'][0], 0, 4.2, .76, .95); k.window(W['back'][0], 0, 6.2, .76, .95)
    z0, z1 = 7.75, 10.15; q = .26; room = (x0 - q, y0 - q, x1 + q, y1 + q); V = timber_floor(k, room, z0, z1, 'plaster', False)
    for n, M in V.items():
        for s in (-1, 1): k.beam(M @ Vector((s * 1.12, .32, z0 - .75)), M @ Vector((s * 1.12, -.02, z0 - .02)), .18, .18, out=M.to_3x3() @ Vector((1, 0, 0)))
    # the train of wheels: behind the dial, a small one below it, and a big one over the lower tower
    zc = 8.95; R1 = 1.40; w = T(cx - .18, y0 - q - .02)
    dial(k, w @ T(0, -.78, zc), .98); k.cyl(.16, 1.0, w @ T(0, .1, zc, rx=pi / 2), 'iron', 10)
    cogs(k, w, 0, zc, R1, 9, y=-.52); z3 = zc - 2 * 1.5 * R1 * .938
    cogs(k, w, 0, z3, R1, 0, ('softcopper', 'brass'), ('gear_c', None), y=-.52, start=pi / 18); k.cyl(.20, .8, T(cx - .18, y0 + .2, z3, rx=pi / 2), 'iron', 10); k.cyl(.12, .8, T(cx - .18, y0 + .2, zc - 1.5 * R1 * .938, rx=pi / 2), 'iron', 10)
    dial(k, V['left'] @ T(0, -.12, zc), .92); k.window(V['back'], 0, z0 + .62, .80, .95); k.window(V['right'], 0, z0 + .62, .80, .95)
    # a copper dome with a lantern room instead of a hat
    k.box((x1 - x0 + 1.0, y1 - y0 + 1.0, .24), T(cx, cy, z1 + .04), 'timber', .05); k.box((x1 - x0 + .78, y1 - y0 + .78, .16), T(cx, cy, z1 + .20), 'softcopper', .04)
    cupola(k, cx, cy, 1.52, z1 + .32, 1.35, 8, pi / 8, knob='brass', n=20); t = z1 + 1.55
    k.lathe([(.46, t), (.46, t + .62)], T(cx, cy), 'glow', 8); k.lathe([(.56, t - .06), (.56, t + .06), (.40, t + .08)], T(cx, cy), 'brass', 12, False)
    for i in range(6): a = pi / 6 + i * pi / 3; k.box((.08, .08, .66), T(cx + .47 * cos(a), cy + .47 * sin(a), t + .32), 'brass', .01)
    k.lathe([(.64, t + .60), (.66, t + .68), (.46, t + .92), (.16, t + 1.12), (.08, t + 1.30), (.13, t + 1.42), (.04, t + 1.54), (.03, t + 1.95), (.0005, t + 1.98)], T(cx, cy), 'softcopper', 14)
    # engine house at the other side: a copper boiler half in the wall, its stack above the roof
    steamer(k, 3.62, .30, .78, 3.3, 8.3, 2.75); gauge(k, f, 1.28, mid + 1.0, .20)
    flue(k, .4, 1.15, 5.5, R.z(0) + .62, .70, 1.45, 'gold'); vane(k, 2.4, .05, R.z(0) + .16, small_gear(k))
    gates(k); climb(k, 1.8, 2.1, (0, 1, 0), 2.8, 1); climb(k, x0, .9, (-1, 0, 0), 2.8)
    yard(k, 5, extra=((-3.9, -1.85, .48, 1), (-2.4, -1.9, .40, 0), (4.8, -1.4, .44, 1), (4.7, .9, .40, 0), (1.5, 2.4, .42, 1)), blooms=((-3.5, -2.0), (4.9, -1.0)))
    return k


def home5c():
    """The airship: as long as the house, moored over the roof with steam up. The stairs in the round tower lead on board."""
    k = Kit(70, lean=.6, ground=.45); k.light = True
    base, mid, top = .45, 3.05, 4.95; box = (-1.9, -Y, 3.1, 2.1)
    F, U, R, up = hall(k, box, base, mid, top, 2.75, skip=((-1, -1), (-1, 1))); f = U['front']
    entrance(k, F['front'], base); flowerbox(k, F['front'], .88, .86, 1.0); porch(k, F['front'], 2.70); k.window(F['front'], 2.4, 1.12, .74, .90); k.window(F['back'], 0, 1.15, .84, .90); k.window(F['right'], 0, 1.15, .84, .90, 2, 2, True)
    for x in (-.95, .60, 2.15): k.window(f, x, mid + .52, .80, .90)
    flowerbox(k, f, .60, mid + .30, .9); k.window(U['right'], 0, mid + .52, .74, .84); k.porthole(U['right'], 0, 5.95, .32)
    for x in (-1.2, 1.2): k.window(U['back'], x, mid + .52, .74, .82)
    # the mooring tower: stone, then copper, with a landing on top
    x, y, r = -3.05, -.10, 1.22; M = T(x, y); a0 = -.30
    k.lathe([(r + .20, -.35), (r + .16, .62), (r + .06, .74), (r + .05, 2.9), (r - .2, 3.0)], M, 'stone', 18, False)
    copper(k, x, y, r, 2.85, 8.05, (3.0, 5.1, 7.9), 8, .1); k.lathe([(r, 7.7), (r + .52, 8.12), (r + .52, 8.28), (.0005, 8.30)], M, 'boards', 20, False); hoop(k, M, r + .48, 8.2, .11, .08, n=20, rivets=18)
    k.window(M @ T(rz=a0) @ T(0, -r - .02), 0, 1.35, .66, .95); k.window(M @ T(rz=-1.45) @ T(0, -r - .02), 0, 1.35, .66, .95)
    for a, z, q in ((a0, 4.05, .50), (-1.45, 4.05, .42), (a0, 6.45, .50), (-1.45, 6.45, .42), (1.2, 6.9, .36), (pi, 6.45, .42)): bull(k, M @ T(rz=a) @ T(0, -r - .02), 0, z, q, 8)
    ring = [(x + (r + .40) * cos(t), y + (r + .40) * sin(t)) for t in (.55 + (2 * pi - 1.1) * i / 9 for i in range(10))]; railing(k, ring, 8.28, .72, 'brass')
    # the ship
    k.plumb = 8; az, L, rr = 11.0, 3.75, 1.62; sx, sy = 1.05, .10; n, N = 20, 14
    H = T(sx, sy, az, ry=pi / 2); at = lambda t: (max(.0005, rr * (1 - abs(t) ** 2.4) ** .62), t * L); ts = [-1 + 2 * i / N for i in range(N + 1)]
    for i in range(N): k.lathe([at(ts[i]), at((ts[i] + ts[i + 1]) / 2), at(ts[i + 1])], H, 'door' if i in (3, 10) else 'plaster', n, False)
    for i, t in enumerate(ts[1:-1]): a, b = at(t); o, h = (.05, .07) if i % 3 == 0 else (.02, .028); k.lathe([(a - .10, b - h), (a + o, b - h), (a + o, b + h), (a - .10, b + h)], H, 'softcopper', n, False)
    for i in range(6):                                                                 # ribs from nose to tail
        t = pi / 6 + i * pi / 3; pts = [Vector((sx + b, sy + (a + .02) * cos(t), az + (a + .02) * sin(t))) for a, b in (at(u) for u in ts[1:-1])]; bent(k, pts, .045, 'softcopper', 5)
    k.lathe([(.10, -L * .93), (.72, -L * .92), (.60, -L * .965), (.30, -L - .05), (.16, -L - .10), (.12, -L - .42), (.20, -L - .48), (.0005, -L - .62)], H, 'brass', 14, False)
    for a in (0, pi / 2, pi, -pi / 2): k.prism([(L * .58, rr * .60), (L * 1.10, rr * .22), (L * 1.20, rr * .95), (L * .92, rr * 1.12)], .08, T(sx, sy, az, rx=a) @ T(0, -.04), 'paint'); k.beam(T(sx, sy, az, rx=a) @ Vector((L * 1.10, 0, rr * .20)), T(sx, sy, az, rx=a) @ Vector((L * 1.21, 0, rr * .97)), .15, .10, 'brass', .02, (1, 0, 0))
    # the gondola: a copper hull like a boat's, glass at the bow, portholes along the side
    gz = az - rr - .95; G = T(sx - .1, sy, gz, ry=pi / 2)
    k.lathe([(.0005, -1.95), (.30, -1.85), (.50, -1.60), (.58, -1.20), (.60, 0), (.58, 1.1), (.40, 1.60), (.0005, 1.75)], G, 'softcopper', 16, False)
    for z in (-1.2, 0, 1.1): hoop(k, G, .60, z, .05, .05, n=16, rivets=10)
    k.box((2.5, .95, .16), T(sx - .1, sy, gz + .55), 'timber', .03)
    for px in (-.85, 0, .75):
        for s in (-1, 1): bull(k, T(sx + px, sy + s * .57, gz + .05, rz=0 if s < 0 else pi), 0, 0, .23, 6, False, .16)
    for px in (-1.1, -.1, .9):
        for s in (-1, 1): k.beam((sx + px, sy + s * .36, gz + .5), (sx + px * 1.12, sy + s * .55, az - rr * .78), .08, .08, 'brass', .01, (1, 0, 0))
    bull(k, T(sx - 1.86, sy, gz, rz=-pi / 2), 0, 0, .30, 8, True, .20)
    for s, nme in ((-1, 'prop'), (1, 'prop_b')):                                # an engine at each side of the gondola
        k.beam((sx + .45, sy + s * .5, gz + .1), (sx + .45, sy + s * 1.20, gz + .25), .14, .14, 'brass', .02, (0, 0, 1)); E = T(sx + .45, sy + s * 1.28, gz + .28, ry=pi / 2)
        k.lathe([(.0005, -.62), (.16, -.55), (.24, -.35), (.26, .2), (.20, .48), (.08, .56)], E, 'softcopper', 12); hoop(k, E, .25, -.05, .05, .04, n=12); p = Vector((sx + 1.08, sy + s * 1.28, gz + .28)); k.pipe([(sx + .4, sy + s * 1.28, gz + .45), (sx + .4, sy + s * 1.28, gz + .85)], .06, 'iron')
        k.moving(nme, p); k.lathe([(.12, -.10), (.12, .06), (.0005, .20)], T(*p, ry=pi / 2), 'brass', 10)
        for i in range(3): a = 2 * pi * i / 3; k.box((.05, .20, .72), T(*p, rx=a) @ T(0, 0, .42, rz=.35), 'boards', .01)
        still(k)
    k.plumb = None
    # moored: a gangway from the tower, a post at the nose, ropes to the roof
    k.box((.22, .22, 2.45), T(x, y, 9.45), 'iron', .03); hoop(k, M, .11, 10.55, .08, .10, n=10); k.box((1.15, .60, .10), T(-1.55, sy, 8.32), 'boards', .02)
    for s in (-1, 1): k.box((1.15, .06, .06), T(-1.55, sy + s * .28, 8.75), 'brass', .01); [k.box((.06, .06, .5), T(-1.55 + u * .5, sy + s * .28, 8.52), 'brass', .01) for u in (-1, 1)]
    for px, py, rx_ in ((-.6, 0, -1.0), (2.75, 0, 2.6)): bent(k, [(rx_, .05, R.z(0) + .05), (rx_ + (sx + px - rx_) * .5, sy, 8.4 if px < 0 else 8.9), (sx + px, sy, gz - .50 if px < 0 else az - rr * .72)], .035, 'rope', 5)
    steamer(k, 4.05, .30, .74, 3.1, 7.4, 3.1)
    gearhouse(k, f, .85, top, .98, 5)
    flue(k, 2.2, 1.25, 5.4, R.z(0) + .30, .66, 1.3, 'gold')
    gates(k); climb(k, -.7, 2.1, (0, 1, 0), 2.8)
    yard(k, 1, extra=((-3.6, -1.75, .48, 1), (-2.3, -1.9, .40, 0), (4.9, -1.5, .44, 1), (1.5, 2.4, .42, 1), (3.5, -1.6, .40, 0)), blooms=((-3.2, -2.0), (5.0, -1.1)))
    return k


def home5d():
    """The planets: a great copper clockwork of the sky turns on top of the glass room, and at night the sun in it is the brightest lamp on the hill."""
    k = Kit(71, lean=.6, ground=.45); k.light = True
    base, mid, top = .45, 3.05, 4.95; box = (-2.6, -Y, 1.75, 2.1)
    F, U, R, up = hall(k, box, base, mid, top, 3.1, skip=((1, -1), (1, 1))); f = U['front']
    entrance(k, F['front'], base, .72, False); flowerbox(k, F['front'], .72, .86, .9); porch(k, F['front'], 2.70)
    k.window(F['left'], -.6, 1.18, .80, .90); k.window(F['back'], 0, 1.15, .84, .90); k.window(U['left'], 0, mid + .52, .74, .84); k.porthole(U['left'], 0, 6.1, .32)
    for x in (-1.75, -.35, .9): k.window(f, x, mid + .52, .78, .90)
    flowerbox(k, f, -1.75, mid + .30, .9)
    for x in (-1, 1): k.window(U['back'], x, mid + .52, .74, .82)
    # the round house: stone, copper, glass
    x, y, r = 3.25, -.05, 1.82; M = T(x, y); a0 = -.30
    k.lathe([(r + .20, -.35), (r + .16, .60), (r + .06, .72), (r + .05, 2.95), (r - .2, 3.0)], M, 'stone', 22, False)
    for a in (a0, .85, 2.0): k.window(M @ T(rz=a) @ T(0, -r - .03), 0, 1.15, .90, 1.15, 2, 3)
    flowerbox(k, M @ T(rz=a0) @ T(0, -r - .03), 0, .92, 1.1)
    copper(k, x, y, r, 2.90, 5.15, (3.05, 5.0), 10, .1, n=22)
    for a in (a0, .85, 2.0, -1.2): bull(k, M @ T(rz=a) @ T(0, -r - .0), 0, 4.02, .56, 10)
    q, n = 1.66, 12; H = 1.70; z1 = 5.75; dome = [(q * cos(t), z1 + H * sin(t)) for t in (pi / 2 * i / 7 for i in range(6))]
    k.lathe([(r + .22, 5.05), (r + .22, 5.24), (q - .1, 5.30)], M, 'brass', 22, False); k.lathe([(q - .02, 5.2), (q - .02, z1)] + [(a - .02, b) for a, b in dome[1:]], M, 'glow', n, False)
    for i in range(n):
        a = 2 * pi * i / n; o = (cos(a), sin(a), 0); P = lambda d, z: (x + d * cos(a), y + d * sin(a), z); k.beam(P(q, 5.2), P(q, z1 + .05), .09, .10, 'softcopper', .012, o)
        for (r0, h0), (r1, h1) in zip(dome, dome[1:]): k.beam(P(r0, h0), P(r1, h1), .08, .09, 'softcopper', 0, (cos(a), sin(a), .8))
    for i in (0, 2, 4): a, b = dome[i]; k.lathe([(a - .08, b - .05), (a + .06, b - .05), (a + .04, b + .05), (a - .10, b + .07)], M, 'brass', n, False)
    # the column and the clockwork: rings that stand still, a sun, four planets on their arms
    a, b = dome[-1]; k.lathe([(a + .08, b - .06), (a + .10, b + .10), (.42, b + .24), (.20, b + .50), (.16, 8.55), (.30, 8.66), (.30, 8.80), (.12, 8.9), (.04, 8.91)], M, 'softcopper', 14, False); sz = 9.75
    for i in range(3):
        t = a0 + .5 + i * 2 * pi / 3; bent(k, curve([(x + .10 * cos(t), y + .10 * sin(t), 7.98), (x + 1.2 * cos(t), y + 1.2 * sin(t), 8.15), (x + 1.95 * cos(t), y + 1.95 * sin(t), 8.62)], 4), .06, 'brass', 7)
    k.lathe([(1.93, 8.56), (2.07, 8.56), (2.07, 8.70), (1.93, 8.70), (1.93, 8.56)], M, 'brass', 30, False); studs(k, [((x + 2.06 * cos(t), y + 2.06 * sin(t), 8.63), (cos(t), sin(t), 0)) for t in (2 * pi * i / 18 for i in range(18))], .055, 'softcopper')
    k.moving('turntable', (x, y, sz)); k.lathe([(.10, 8.75), (.10, sz - .4)], M, 'steel', 10); k.gear(.50, 14, .10, M @ T(0, 0, 9.0, rx=pi / 2) @ T(0, -.05), 'softcopper', .6)
    k.lathe([(.0005, sz - .56)] + [(.56 * cos(t), sz + .56 * sin(t)) for t in (-pi / 2 + pi * i / 8 for i in range(1, 8))] + [(.0005, sz + .56)], M, 'glow', 16, False); k.lathe([(.60, sz - .05), (.66, sz - .05), (.66, sz + .05), (.60, sz + .05), (.54, sz - .0)], M, 'gold', 18, False)
    for i in range(8): t = 2 * pi * i / 8; k.lathe([(.09, 0), (.0005, .36)], along((x + .60 * cos(t), y + .60 * sin(t), sz), (cos(t), sin(t), 0)), 'gold', 5)
    for t, d, za, zp, s, m in ((.4, 1.15, 8.98, 9.55, .17, 'softcopper'), (2.2, 1.55, 9.10, 9.95, .25, 'paint'), (3.9, 1.98, 9.0, 9.60, .22, 'comb'), (5.3, 1.75, 9.18, 10.25, .34, 'plaster')):
        o = Vector((cos(t), sin(t), 0)); c = Vector((x, y, 0)); k.beam(c + Vector((0, 0, za)), c + o * d + Vector((0, 0, za)), .07, .06, 'brass', .01, (0, 0, 1)); k.cyl(.032, zp - za, T(*(c + o * d + Vector((0, 0, za)))), 'brass', 7)
        P = T(*(c + o * d + Vector((0, 0, zp)))); k.lathe([(.0005, -s)] + [(s * cos(u), s * sin(u)) for u in (-pi / 2 + pi * i / 7 for i in range(1, 7))] + [(.0005, s)], P, m, 12, False)
        if s > .3: k.lathe([(s * .92, -.02), (s * 1.75, -.02), (s * 1.75, .02), (s * .92, .02)], P @ T(rx=.4), 'gold', 18, False)
    still(k)
    steamer(k, -3.62, .72, .66, 2.8, 7.0, -2.6); gearhouse(k, f, -.70, top, 1.02, 13)
    flue(k, -.5, 1.1, 5.4, R.z(0) + .60, .70, 1.45, 'gold'); vane(k, -2.3, .05, R.z(0) + .16, small_gear(k))
    gates(k); climb(k, -1.7, 2.1, (0, 1, 0), 2.8, 1)
    yard(k, 3, extra=((1.4, -2.3, .42, 1), (4.9, -1.9, .46, 1), (2.0, -2.2, .38, 0), (3.0, 2.3, .42, 1), (-3.2, 2.1, .4, 0)), blooms=((4.7, -2.2), (1.7, -2.5)))
    return k


def home5e():
    """The great teapot: what every home here has on its chimney, this one is. The stove is on the ground floor, the bedroom under the lid."""
    k = Kit(72, lean=.5, ground=.45); k.light = True
    base, mid = .45, 3.05; box = (-2.6, -Y, 3.2, 2.2); x0, y0, x1, y1 = box; cx, cy = .30, .25
    F = stone_floor(k, box, base, mid, 'stone'); F['front'] = T(0, y0); entrance(k, F['front'], base, 1.05); flowerbox(k, F['front'], 1.05, .86, 1.0); k.window(F['front'], 2.45, 1.12, .74, .90); porch(k, F['front'], 2.62)
    k.window(F['left'], 0, 1.18, .84, .90, 2, 2, True); k.window(F['back'], 0, 1.15, .84, .90); k.window(F['right'], 0, 1.15, .84, .90, 2, 2, True)
    for n, (W, w) in walls(*box).items(): k.box((w + .30, .34, .28), W @ T(0, .04, mid - .06))
    # a tiled roof runs round the stove room, the pot stands in the middle of it
    ex, ey = (x0 + x1) / 2, (y0 + y1) / 2; hx, hy = (x1 - x0) / 2, (y1 - y0) / 2; hip = [(.62, .40, 2.80), (.30, .18, 2.98), (-.10, -.12, 3.20), (-.75, -.50, 3.58), (-1.5, -1.1, 3.76)]
    Q = [[Vector((ex + sx * (hx + a), ey + sy * (hy + b), z)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for a, b, z in hip]
    for i in range(4):
        j = (i + 1) % 4; v = [t for q in Q for t in (q[i], q[j])]; e = (Q[0][j] - Q[0][i]).normalized(); c = (Q[0][i] + Q[0][j]) / 2; run = [0]
        for a, b in zip(Q, Q[1:]): run.append(run[-1] + (((b[i] + b[j]) - (a[i] + a[j])) / 2).length)
        v += [t - Vector((0, 0, .13)) for t in v]; n = len(Q); at_ = lambda t: ((v[t] - c).dot(e) / 2, run[(t % (2 * n)) // 2] / 2)
        fs = [(2 * t, 2 * t + 1, 2 * t + 3, 2 * t + 2) for t in range(n - 1)]; fs += [tuple(t + 2 * n for t in g[::-1]) for g in fs] + [(1, 0, 2 * n, 2 * n + 1), (2 * n - 2, 2 * n - 1, 4 * n - 1, 4 * n - 2)] + [g for t in range(n - 1) for g in ((2 * t, 2 * t + 2, 2 * n + 2 * t + 2, 2 * n + 2 * t), (2 * t + 3, 2 * t + 1, 2 * n + 2 * t + 1, 2 * n + 2 * t + 3))]
        k.add('roof', v, fs, [[at_(t) for t in g] for g in fs])
        k.beam(Q[0][i] - Vector((0, 0, .08)), Q[0][j] - Vector((0, 0, .08)), .20, .12, 'timber', .03, (e.y, -e.x, 0))
        for a, b in zip(Q, Q[1:]): k.beam(a[i] + Vector((0, 0, .02)), b[i] + (b[i] - a[i]) * .06 + Vector((0, 0, .02)), .20, .13, 'clay', .03, ((-1, 1, 1, -1)[i], (-1, -1, 1, 1)[i], 2))
    first = len(k.parts)
    # the burner: an iron ring that glows, four brass feet
    M = T(cx, cy); k.lathe([(2.02, mid - .5), (2.02, mid + .50), (1.80, mid + .56)], M, 'iron', 26, False); hoop(k, M, 2.02, mid + .16, .07, .06, n=26)
    for i in range(16): a = 2 * pi * (i + .5) / 16; k.box((.10, .34, .20), T(cx + 1.99 * cos(a), cy + 1.99 * sin(a), mid + .36, rz=a), 'glow', .0)
    # the pot
    prof = [(1.75, 3.50), (2.10, 3.66), (2.46, 4.10), (2.66, 4.70), (2.70, 5.30), (2.56, 5.95), (2.22, 6.50), (1.78, 6.88), (1.55, 7.02)]
    at = lambda z: next(a + (b - a) * (z - p) / (q - p) for (a, p), (b, q) in zip(prof, prof[1:]) if z <= q + 1e-6)
    k.lathe(prof, M, 'softcopper', 30, False)
    for z, h in ((3.72, .09), (4.55, .07), (6.10, .07)): hoop(k, M, at(z) + .01, z, h, .07, n=30, rivets=30)
    for i in range(10):
        a = .16 + 2 * pi * i / 10; o = Vector((cos(a), sin(a), 0)); zs = [3.8, 4.45, 5.1, 5.7, 6.25, 6.8]
        for p, q in zip(zs, zs[1:]): k.beam(M @ (o * (at(p) - .02) + Vector((0, 0, p))), M @ (o * (at(q) - .02) + Vector((0, 0, q))), .14, .07, 'softcopper', 0, o)
        studs(k, [(M @ (o * (at(z) + .02) + Vector((0, 0, z))), o) for z in (4.1, 4.8, 5.1, 5.4, 5.7, 6.4)], .042)
    # windows: one like a rose in the middle, two beside it, smaller ones round the back
    bull(k, M @ T(rz=-.12) @ T(0, -at(5.35) + .03), 0, 5.35, .92, 14, True, .5)
    for a, q in ((-.86, .50), (.64, .50), (pi - .5, .46), (pi + .5, .46)): bull(k, M @ T(rz=a) @ T(0, -at(5.35)), 0, 5.35, q, 8)
    for i in (2, 4): k.box((.075, .056, 1.80), M @ T(rz=-.12) @ T(0, -at(5.35) - .09, 5.35, ry=i * pi / 6), 'softcopper', .01)
    # lid, with a garland of rivets and a golden knob that lets the steam out
    k.lathe([(1.40, 6.92), (1.80, 7.00), (1.86, 7.10), (1.80, 7.20), (1.62, 7.27), (1.46, 7.24)], M, 'brass', 28, False); studs(k, [((cx + 1.84 * cos(t), cy + 1.84 * sin(t), 7.10), (cos(t), sin(t), 0)) for t in (2 * pi * i / 20 for i in range(20))], .06, 'softcopper')
    k.lathe([(1.64, 7.18), (1.52, 7.55), (1.20, 7.95), (.72, 8.25), (.28, 8.36), (.0005, 8.38)], M, 'softcopper', 28, False)
    for a in (-.35, 1.2, 2.8, -1.7): bull(k, M @ T(rz=a) @ T(0, -1.42, 7.66, rx=-.62), 0, 0, .26, 8, False, .3)
    k.lathe([(.40, 8.26), (.44, 8.40), (.20, 8.50), (.18, 8.64), (.42, 8.84), (.50, 9.06), (.42, 9.28), (.20, 9.42), (.0005, 9.46)], M, 'gold', 16, False)
    # spout to the left, handle to the right
    sp = curve([(cx - 2.30, cy, 4.25), (cx - 3.05, cy, 4.65), (cx - 3.45, cy, 5.55), (cx - 3.85, cy, 6.45), (cx - 4.45, cy, 6.95)], 4); n = len(sp); rad = [.78 - .46 * (i / (n - 1)) ** .75 for i in range(n)]
    bent(k, sp, rad, 'softcopper', 16); d = sp[-1] - sp[-2]; k.lathe([(.26, -.10), (.40, -.08), (.44, .04), (.38, .10), (.24, .10)], along(sp[-1], d), 'brass', 16, False); k.lathe([(.415, .068), (.0005, .07)], along(sp[-1], d), 'dark', 12, False)
    for i in (3, 9): k.lathe([(rad[i] - .05, -.07), (rad[i] + .06, -.07), (rad[i] + .05, .07), (rad[i] - .07, .07)], along(sp[i], sp[i + 1] - sp[i - 1]), 'brass', 16, False)
    ha = curve([(cx + 2.35, cy, 6.15), (cx + 3.10, cy, 6.55), (cx + 3.85, cy, 6.15), (cx + 3.98, cy, 5.2), (cx + 3.40, cy, 4.35), (cx + 2.45, cy, 4.15)], 4); bent(k, ha, .21, 'softcopper', 12)
    for i in (2, len(ha) - 3): k.lathe([(.16, -.16), (.31, -.14), (.31, .14), (.16, .16)], along(ha[i], ha[i + 1] - ha[i - 1]), 'brass', 12)
    k.lathe([(.27, -.55), (.29, -.5), (.29, .5), (.27, .55)], along(ha[11], ha[12] - ha[10]), 'door', 12)
    for i in range(first, len(k.parts)): n_, m_, v_, f_ = k.parts[i]; k.parts[i] = (n_, m_, [t + Vector((0, 0, .42)) for t in v_], f_)
    k.hook('steam', (cx - 4.6, cy, 7.67))
    # the engine that keeps the kettle warm; the old family teapot still sits on the chimney, small beside this one
    steamer(k, 4.05, .35, .60, 2.45, 3.9, 3.2, False);
    k.block((.80, .9, .5), T(-3.45, .2, .2)); k.box((.26, .30, .9), T(-3.45, .2, .75), 'iron', .03); k.cyl(.08, 1.0, T(-3.55, .2, 1.25, ry=pi / 2), 'steel', 9); driver(k, -3.62, .2, 1.25, 1.02, .16)
    k.chimney(2.62, 1.75, 2.9, 7.3, .62, pot=False); teapot(k, 2.62, 1.75, 7.23, 1.25, 'gold')
    gates(k);
    yard(k, 4, extra=((-3.2, -1.7, .48, 1), (-4.2, 1.5, .40, 0), (3.6, -1.7, .46, 1), (4.8, -1.4, .40, 0), (1.0, 2.5, .42, 1)), blooms=((-3.6, -1.5), (4.0, -1.9)))
    return k


DESIGNS = {n: kept(f) for n, f in list(globals().items()) if n[:4] == 'home' and n[4:5] in '345' and n[5:6] in 'bcde' and callable(f)}
LAMPS = {n: [((0, -2.35, 1.6), 18), ((.9, -2.7, 1.6), 10)] for n in DESIGNS}
VIEWS = {**VIEWS, 'hero': (-28, 14, 21), 'far': (-28, 13, 25.5), 'other': (32, 14, 21), 'back': (150, 18, 21), 'left': (-115, 18, 18), 'right': (70, 16, 18)}

if __name__ == '__main__':
    main(DESIGNS, ','.join(DESIGNS), LAMPS, VIEWS, {n: (.3, 0, {'3': 4.0, '4': 4.6, '5': 6.0}[n[4]]) for n in DESIGNS})
