"""The robot store, Bolt & Buddy, and the three robots that follow you, built from the shops' kit (tools/shops.py).

The house has a face: two round windows with teal lids that blink, and the shop window is its mouth. In it the robots stand on a
turntable. The joke: the house itself is a wind-up toy. A small steam boiler turns the giant key on its side, the key winds the spring
that turns the table.

Run: python3 tools/robotstore.py [--macro --export] [--shots clay|paint] [--only robotstore,glim,lug,gust] [--views hero,window]   (flags as tools/shops.py)
     python3 tools/robotstore.py --icons        small pictures for the shop's list: site/assets/shops/glim.webp, lug.webp, gust.webp, robotstore.webp
Name board: python3 tools/shop_signs.py --only robotsign
The robots: Pip works in gardens (tools/garden.py), Glim lights your way, Lug carries a second log, Gust blows you along. Moved by site/buddies.js, front is -y.
"""
import math
import os
import sys
from math import cos, pi, radians, sin

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import garden
import shops as S
from homes import greens, still
from shops import Kit, Swoop, T, Vector, boiler, bpy, gable, lean_roof, main, swoop_roof, walls
from tavern import bar

X, Y0, Y1, BASE, TOP = 2.35, -1.9, 1.9, .46, 3.86               # the main house
WX, WY0, WY1 = 5.05, -1.35, 1.45                               # the side wing with the doors ends here
HALF, SILL, HEAD, DEEP = 1.28, 1.10, 2.44, 1.55                 # the shop window: half width, bottom, top, depth of the room


def torus(k, R, r, M, mat, n=14, m=6):
    k.lathe([(R + r * cos(2 * pi * i / m), r * sin(2 * pi * i / m)) for i in range(m + 1)], M, mat, n, False)


def put(k, model, M):
    """A finished robot as part of this model: all its parts join the node that is open now."""
    first = len(k.parts)
    for _, mat, vs, fs in model.parts: k.parts.append((k.node, mat, [k.sheared(M @ v) for v in vs], fs))
    k.grown = getattr(k, 'grown', set()) | set(range(first, len(k.parts)))      # checked as models of their own


def winding_key(k, M, s=1.0):
    """The key of a tin toy: a stem along local z and two big loops."""
    k.lathe([(.055 * s, 0), (.055 * s, .16 * s), (.10 * s, .19 * s), (.10 * s, .27 * s), (.06 * s, .30 * s), (.0005, .31 * s)], M, 'brass', 9, False)
    for t in (-1, 1): torus(k, .245 * s, .062 * s, M @ T(t * .315 * s, 0, .30 * s, rx=pi / 2), 'brass')


def lens(k, E, s=1.0):
    """A robot's eye, the same family as Pip's: brass rim, dark ring, glowing glass, pupil with a spark. Looks along local z."""
    P = lambda prof: [(r * s, z * s) for r, z in prof]
    k.lathe(P([(.090, -.05), (.118, 0), (.118, .050), (.098, .070), (.088, .050)]), E, 'brass', 12, False)
    k.lathe(P([(.098, .054), (.060, .050)]), E, 'dark', 10, False); k.lathe(P([(.070, .043), (.050, .066), (.0005, .076)]), E, 'glow', 10, False)
    k.lathe(P([(.030, .060), (.027, .080), (.0005, .084)]), E, 'dark', 8, False); k.lathe(P([(.011, .074), (.009, .088), (.0005, .090)]), E @ T(-.010 * s, .011 * s, 0), 'plaster', 5, False)


def lid(k, E, s=1.0, a0=28, a1=152):
    """A teal lid over the upper part of a lens."""
    v = [E @ Vector((.124 * cos(a) * q * s, .124 * sin(a) * q * s, z * s)) for q, z in ((1, .030), (1.02, .092), (.70, .100)) for a in [radians(a0 + i * (a1 - a0) / 4) for i in range(5)]]
    f = [(r * 5 + i, r * 5 + i + 1, r * 5 + i + 6, r * 5 + i + 5) for r in range(2) for i in range(4)]; m = len(v); c = E.translation
    v += [c + (p - c) * .90 for p in v]; f += [tuple(i + m for i in q[::-1]) for q in f]; rim = [0, 1, 2, 3, 4, 9, 14, 13, 12, 11, 10, 5]; f += [(a, b, b + m, a + m) for a, b in zip(rim, rim[1:] + rim[:1])]
    k.add('paint', v, f, [[(v[t].x + .4, v[t].z * .5 + .12) for t in q] for q in f])


# ------------------------------------------------------------------ the robots
def glim():
    """Glim, a clockwork firefly: copper head with two goggles, four tin wings, and a lantern for a tail. 45 cm long."""
    k = Kit(410); Z = 1.0; k.moving('glim', (0, 0, Z)); del k.pivots['shell']
    H = T(0, -.105, Z + .055)
    k.lathe([(.0005, -.105), (.070, -.085), (.112, -.020), (.112, .025), (.075, .085), (.0005, .108)], H, 'softcopper', 12, False)
    k.lathe([(.108, -.012), (.120, -.008), (.120, .012), (.108, .016)], H, 'brass', 12, False)
    for s in (-1, 1):
        E = H @ T(s * .054, -.082, .022, rx=pi / 2 - .06, ry=0) @ T(ry=s * .22); lens(k, E, .56); lid(k, E, .57, 40, 140)
        a = H @ Vector((s * .035, -.02, .09)); b = a + Vector((s * .035, -.02, .085)); c = b + Vector((s * .045, -.055, .025))
        bar(k, [tuple(a), tuple(b), tuple(c)], .0075, 'iron', 5); garden.ball(k, 'brass', S.Matrix.Translation(c), .020, 6)
    B = T(0, -.015, Z + .015)
    k.lathe([(.0005, -.075), (.070, -.055), (.088, 0), (.070, .055), (.0005, .075)], B, 'brass', 10, False)
    L = T(0, .035, Z - .005, rx=-2.30)                                              # the lantern, hanging back and down
    k.lathe([(.040, -.02), (.085, .02), (.118, .055), (.118, .075), (.090, .078)], L, 'softcopper', 10, False)
    k.lathe([(.088, .070), (.112, .120), (.112, .205), (.078, .270)], L, 'glow', 10)
    k.lathe([(.070, .255), (.092, .262), (.088, .290), (.040, .312), (.0005, .335)], L, 'brass', 10, False)
    for i in range(5):
        M = L @ T(rz=i * 2 * pi / 5 + .3); bar(k, [tuple(M @ Vector(p)) for p in ((.100, 0, .066), (.121, 0, .118), (.121, 0, .206), (.084, 0, .272))], .0085, 'iron', 4)
    for s in (-1, 1):
        for y in (-.045, .005): p = Vector((s * .045, y, Z - .035)); bar(k, [tuple(p), tuple(p + Vector((s * .030, -.012, -.055))), tuple(p + Vector((s * .012, -.034, -.090)))], .0075, 'iron', 4)
    k.hook('light', (0, .135, Z - .125))
    for s, n in ((-1, 'wing_a'), (1, 'wing_b')):                                    # a long and a short wing on each side, one hinge
        p = Vector((s * .045, .005, Z + .070)); k.moving(n, p); garden.ball(k, 'brass', S.Matrix.Translation(p), .022, 6)
        for w, d, turn in ((.31, .085, .30), (.22, .066, .98)):
            out = [(0, -.012), (w * .35, -d * .75), (w * .75, -d), (w, -d * .35), (w * .97, d * .45), (w * .6, d * .80), (w * .25, d * .5), (0, .012)]
            M = S.Matrix.Translation(p) @ T(0, 0, .010 + .006 * (turn > .5), rz=(turn if s > 0 else pi - turn)) @ T(ry=-.30)
            k.prism([(a, b * s) for a, b in out], .012, M @ T(rx=pi / 2), 'paint'); bar(k, [tuple(M @ Vector((0, 0, .0))), tuple(M @ Vector((w * .86, 0, 0)))], .009, 'brass', 4)
    return k


def lug():
    """Lug, a barrel on four legs: a copper head with one big eye, a cradle for a log on the back, a key that never stops. 95 cm long."""
    k = Kit(420); C = .53; k.moving('lug', (0, 0, 0)); del k.pivots['shell']
    B = T(0, 0, C, rx=pi / 2)                                                       # local z runs to the front
    k.lathe([(.185, -.34), (.235, -.20), (.250, 0), (.235, .20), (.185, .34)], B, 'boards', 12, True)
    for z, r in ((-.27, .216), (-.10, .249), (.10, .249), (.27, .216)): k.lathe([(r - .02, z - .022), (r + .010, z - .022), (r + .010, z + .022), (r - .02, z + .022)], B, 'iron', 12, False)
    k.lathe([(.170, .33), (.170, .355), (.095, .375), (.095, .42)], B, 'softcopper', 12, False)
    H = T(0, -.50, C + .10)                                                         # the head: a copper kettle, a jaw, two funnel ears
    k.lathe([(.0005, -.155), (.095, -.145), (.155, -.085), (.170, .010), (.145, .095), (.080, .150), (.0005, .165)], H, 'softcopper', 14, False)
    k.lathe([(.163, -.020), (.182, -.015), (.182, .015), (.163, .020)], H, 'brass', 14, False)
    k.lathe([(.034, .150), (.034, .175), (.050, .185), (.030, .205), (.0005, .210)], H, 'brass', 8, False)
    E = H @ T(0, -.125, .028, rx=pi / 2 - .10); lens(k, E, 1.0); lid(k, E)
    for s in (-1, 1): k.lathe([(.020, 0), (.026, .035), (.060, .095), (.054, .100), (.016, .045)], H @ T(s * .135, .02, .070, ry=s * .85), 'brass', 9, False)
    k.lathe([(.075, -.13), (.105, -.165), (.075, -.195), (.0005, -.20)], H @ T(0, -.035, 0), 'iron', 10, False)
    for y in (-.17, .19):                                                           # the cradle
        k.box((.40, .065, .085), T(0, y, C + .262), 'timber', .015, .003)
        for s in (-1, 1): k.box((.060, .060, .20), T(s * .190, y, C + .345, ry=s * .32), 'timber', .014, .003)
    k.hook('log', (0, 0, C + .435))
    k.pipe([(.125, .27, C + .13), (.125, .27, C + .34)], .028, 'iron', 7); k.lathe([(.026, 0), (.046, .014), (.046, .040), (.024, .040)], T(.125, .27, C + .33), 'brass', 7, False)
    k.hook('puff', (.125, .27, C + .43))
    for s, y, n in ((-1, -.20, 'leg_a'), (1, -.20, 'leg_b'), (-1, .20, 'leg_c'), (1, .20, 'leg_d')):
        p = Vector((s * .195, y, C - .105)); k.moving(n, p)
        garden.ball(k, 'brass', S.Matrix.Translation(p), .062, 8)
        q = p + Vector((s * .028, .035, -.19)); f = Vector((q.x, y - .005, .055))
        bar(k, [tuple(p), tuple(q), tuple(f)], .027, 'iron', 6); garden.ball(k, 'brass', S.Matrix.Translation(q), .037, 6)
        k.lathe([(.078, 0), (.082, .022), (.050, .055), (.024, .075)], T(f.x, y - .020, 0), 'softcopper', 9)
    k.moving('key', (0, .36, C)); k.cyl(.024, .10, T(0, .33, C, rx=-pi / 2), 'steel', 7); winding_key(k, T(0, .40, C, rx=-pi / 2), .42)
    return k


def gust():
    """Gust, a flying bellows: two boards with leather folds that breathe, a copper head with a long brass nose, two small rotors. It blows
    you along from behind. 75 cm long. The boards turn round the hinge, the folds are stretched in height by the same amount (site/buddies.js)."""
    k = Kit(430); Z = 1.0; A = radians(17); HY = -.09; k.moving('gust', (0, 0, Z)); del k.pivots['shell']
    H = T(0, HY, Z, rx=pi / 2)                                                      # local z runs to the front, zero at the hinge
    k.lathe([(.0005, -.060), (.070, -.050), (.108, .005), (.112, .065), (.088, .130), (.056, .175), (.040, .185)], H, 'softcopper', 14, False)
    k.lathe([(.106, .018), (.122, .022), (.122, .050), (.106, .054)], H, 'brass', 14, False)
    k.lathe([(.040, .165), (.052, .172), (.052, .192), (.036, .200), (.030, .285), (.052, .318), (.058, .322), (.052, .328), (.026, .300), (.0005, .296)], H, 'brass', 12, False)
    for s in (-1, 1):                                                               # two goggles on top of the head
        E = T(s * .058, HY - .092, Z + .088, rx=pi / 2 - .10) @ T(ry=s * .16); lens(k, E, .58); lid(k, E, .59, 36, 144)
        k.lathe([(.050, -.075), (.056, -.02), (.052, .0)], E, 'softcopper', 9)
    for s in (-1, 1):                                                               # an arm with a rotor on each side
        p, q = Vector((s * .095, HY + .005, Z + .010)), Vector((s * .290, HY - .010, Z + .045))
        garden.ball(k, 'brass', S.Matrix.Translation(p), .030, 7); bar(k, [tuple(p), tuple(q)], .013, 'iron', 6)
        k.lathe([(.020, -.045), (.036, -.030), (.036, .030), (.022, .042), (.010, .044), (.010, .124), (.0005, .126)], S.Matrix.Translation(q), 'softcopper', 9)
    edge = [(.050, .015), (.105, .070), (.160, .150), (.196, .240), (.190, .325), (.140, .385), (.062, .412)]        # half of a pear: half width, distance from the hinge
    ring = edge + [(-x, y) for x, y in reversed(edge)]; n = len(ring)
    board = edge + [(.034, .425), (.030, .490), (.044, .525), (.030, .555)]; board = board + [(-x, y) for x, y in reversed(board)]
    k.moving('folds', (0, HY, Z)); v, f, u, m = [], [], [], 8                         # leather, four folds
    for i in range(m + 1):
        q, t = (.985 if i % 2 == 0 else .80), math.tan(A * .97) * (2 * i / m - 1)
        v += [(x * q, HY + .02 + (y - .02) * (1 - (1 - q) * .55), Z + t * y) for x, y in ring]
    for i in range(m):
        for j in range(n): f.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j)); u.append([(j / n, i / m)] * 4)
    f += [tuple(range(n))[::-1], tuple(range(m * n, m * n + n))]; u += [[(.5, .5)] * n] * 2
    k.add('leather', v, f, u)
    for name, s in (('board_b', -1), ('board_a', 1)):
        k.moving(name, (0, HY, Z)); M = T(0, HY, Z, rx=s * A) @ T(0, 0, .013 * s)
        k.prism([(x * 1.07, -y) for x, y in board], .026, M @ T(0, 0, -.013, rx=pi / 2), 'boards', 'up')
        up = M @ T(0, 0, .013 * s, rx=0 if s > 0 else pi)                           # on the outside: a painted rim, nails, a valve
        side = (lambda y: y) if s > 0 else (lambda y: -y)
        k.lathe([(.086, -.014), (.086, .012), (.066, .018), (.062, .010)], up @ T(0, side(.245), 0), 'brass', 14, False); k.lathe([(.066, -.014), (.066, .009), (.0005, .014)], up @ T(0, side(.245), 0), 'paint', 12, False)
        for x, y in [(sx * a, b) for a, b in ((.092, .080), (.148, .160), (.176, .245), (.166, .325), (.115, .372)) for sx in (-1, 1)]:
            k.lathe([(.013, -.012), (.010, .007), (.0005, .010)], up @ T(x, side(y), 0), 'brass', 5, False)
        k.box((.13, .030, .012), up @ T(0, side(.040), .004), 'iron', 0)
    for s, name in ((-1, 'rotor_a'), (1, 'rotor_b')):
        c = Vector((s * .290, HY - .010, Z + .128)); k.moving(name, c)
        k.lathe([(.026, -.046), (.030, 0), (.022, .018), (.0005, .032)], S.Matrix.Translation(c), 'brass', 8, False)
        for i in range(3): k.box((.110, .052, .011), S.Matrix.Translation(c) @ T(rz=i * 2 * pi / 3 + .4) @ T(.070, 0, 0, rx=.30 * s), 'paint', 0)
    return k


# ------------------------------------------------------------------ the store
def face(k, W):
    """Two round windows: brass rims, lamp light behind, a pupil that looks down at the customers. Pupils and lids are moving parts."""
    ez, ex, r = 3.10, .92, .36
    for s in (-1, 1):
        M = W @ T(s * ex, 0, ez) @ T(rx=pi / 2)
        k.cyl(r, .05, M @ T(0, 0, -.02), 'glow', 16)
        k.lathe([(r * .92, .02), (r * 1.30, .02), (r * 1.30, .12), (r * 1.12, .18), (r * .94, .12), (r * .92, .02)], M, 'softcopper', 18, False)
        for i in range(8): k.lathe([(.030, 0), (.024, .022), (.0005, .030)], M @ T(rz=i * pi / 4 + .39) @ T(r * 1.22, 0, .135), 'brass', 6, False)
    k.moving('eyes', W @ Vector((0, 0, ez)))                                         # both pupils: the game slides them towards whoever stands in front
    for s in (-1, 1):
        M = W @ T(s * ex, 0, ez) @ T(rx=pi / 2)
        k.cyl(r * .40, .03, M @ T(-s * .055, -.095, .025), 'dark', 14); k.cyl(r * .11, .012, M @ T(-s * .055 - .055, -.045, .044), 'plaster', 8)
    k.moving('lids', W @ Vector((0, -.09, ez + r * .96)))
    for s in (-1, 1):
        n = 9; a = [radians(17 + i * 146 / n) for i in range(n + 1)]
        k.prism([(r * .97 * cos(t), r * .97 * sin(t)) for t in a], .035, W @ T(s * ex, -.115, ez, ry=s * .10), 'paint')
        k.box((r * 1.86, .055, .045), W @ T(s * ex, -.10, ez + r * .30, ry=s * .10), 'brass', .012)
    still(k)


def show_window(k, W):
    """The mouth: a deep lit room behind a thick counter, with the turntable."""
    for s in (-1, 1): k.box((.19, .26, HEAD - BASE), W @ T(s * (HALF + .04), -.035, (HEAD + BASE) / 2))
    k.box((2 * X + .20, .28, .22), W @ T(0, -.045, HEAD + .09))
    k.prism([(-HALF, BASE), (HALF, BASE), (HALF, SILL - .04), (-HALF, SILL - .04)], .09, W @ T(0, -.015), 'boards', 'up')
    k.box((2 * HALF + .44, .60, .12), W @ T(0, -.17, SILL), 'boards', .04)
    for x in (-.86, .86): k.beam(W @ Vector((x, -.02, .66)), W @ Vector((x, -.38, SILL - .07)), .12, .12, out=(1, 0, 0))
    y = Y0 + DEEP / 2 + .06; zc, h = (SILL + HEAD) / 2 + .06, HEAD - SILL + .30
    k.plain((2 * HALF + .3, .06, h), T(0, Y0 + DEEP, zc), 'lit')
    for s in (-1, 1): k.plain((.06, DEEP, h), T(s * (HALF + .13), y, zc), 'boards')
    k.plain((2 * HALF + .3, DEEP, .06), T(0, y, HEAD + .16), 'boards'); k.plain((2 * HALF + .3, DEEP, .06), T(0, y, SILL - .02), 'boards')
    # on the back wall: a shelf with spare heads and gears, well above the robots' feet
    k.box((2.1, .20, .05), T(0, Y0 + DEEP - .12, 2.06), 'boards', .012)
    for x, r, m in ((-.86, .12, 'brass'), (-.56, .085, 'copper'), (.62, .10, 'brass')): k.gear(r, 9, .035, T(x, Y0 + DEEP - .13, 2.062 + r, rx=-.10), m, .5)
    for x in (-.22, .24): k.lathe([(.05, 0), (.085, .02), (.105, .09), (.075, .165), (.0005, .19)], T(x, Y0 + DEEP - .13, 2.065), 'softcopper', 10, False); k.lathe([(.040, 0), (.034, .02), (.0005, .022)], T(x, Y0 + DEEP - .225, 2.175, rx=pi / 2), 'dark', 8, False)
    # the turntable
    ty = Y0 + .78
    k.lathe([(.46, 0), (.46, .045), (.40, .06)], T(0, ty, SILL - .02), 'iron', 16)
    k.moving('turntable', (0, ty, SILL + .025))
    k.lathe([(.67, 0), (.69, .015), (.69, .055), (.67, .070)], T(0, ty, SILL + .025), 'timber', 20); k.lathe([(.685, .012), (.710, .018), (.710, .052), (.685, .058)], T(0, ty, SILL + .025), 'brass', 20, False)
    z = SILL + .085
    for name, a, s, up in (('pip', 0, .86, .44), ('glim', 125, 1.0, .46), ('lug', 245, .68, 0)):
        t = radians(a) - pi / 2; p = Vector((.41 * cos(t), .41 * sin(t), 0)); q = T(p.x, ty + p.y, 0, rz=t + pi / 2)
        if name == 'lug': put(k, lug(), q @ T(0, .06, z) @ S.Matrix.Scale(s, 4)); continue
        k.cyl(.10, .02, q @ T(0, 0, z), 'brass', 10); k.cyl(.013, up - .10, q @ T(0, .02, z), 'brass', 6)
        put(k, garden.robot() if name == 'pip' else glim(), q @ T(0, 0, z + up - (0 if name == 'pip' else .02)) @ S.Matrix.Scale(s, 4) @ T(0, 0, -1.0))
    still(k)
    # on the counter: a bell to ring and an oil can
    b = W @ T(.98, -.24, SILL + .045)
    k.lathe([(.11, 0), (.11, .02), (.03, .03)], b, 'timber', 10); k.lathe([(.090, .012), (.082, .075), (.045, .110), (.012, .118), (.012, .140), (.0005, .145)], b, 'brass', 11, False)
    k.lathe([(.075, 0), (.085, .03), (.085, .10), (.035, .17), (.014, .28), (.0005, .285)], W @ T(-1.05, -.22, SILL + .045), 'softcopper', 9)


def wing(k):
    """A low boarded wing: the door for people, and next to it the door for robots."""
    k.plinth(X + .16, WY0, WX, WY1, BASE)
    za, zb, end = 3.18, 2.42, WX + .46
    roof = lambda x: za - (za - zb) * (1 - (1 - (x - X) / (end - X)) ** 1.35)
    xs = [X + (WX - X) * i / 5 for i in range(6)]
    for y, d in ((WY0, 1), (WY1, -1)):
        pts = [(X, BASE), (WX, BASE)] + [(x, roof(x) + .02) for x in reversed(xs)]
        if d > 0: k.prism(pts, .12, T(0, y), 'boards', 'up')
        else: k.prism([(-x, z) for x, z in pts][::-1], .12, T(0, y, rz=pi), 'boards', 'up')
        k.box((WX - X - .1, .24, .20), T((X + WX) / 2, y + .02 * d, BASE + .09))
        k.box((.25, .25, roof(WX) - BASE), T(WX - .02, y, (roof(WX) + BASE) / 2), ch=.04)
    k.box((.12, WY1 - WY0 - .1, roof(WX) - BASE), T(WX - .06, (WY0 + WY1) / 2, (roof(WX) + BASE) / 2), 'boards', .02)
    k.box((.22, WY1 - WY0 + .30, .19), T(WX, (WY0 + WY1) / 2, roof(WX) - .10)); k.box((.24, WY1 - WY0, .20), T(WX, (WY0 + WY1) / 2, BASE + .09))
    lean_roof(k, X + .02, end, WY0 - .34, WY1 + .30, za, zb)
    for y in (WY0 - .30, WY1 + .26):
        for a, b in zip(xs, xs[1:] + [end]): k.beam((a - .01, y, roof(a) - .05), (b + .01, y, roof(b) - .05), .17, .09, out=(0, 1, 0))
    front, right, back = (walls(X, WY0, WX, WY1)[n][0] for n in ('front', 'right', 'back'))
    k.door(front, 3.34 - (X + WX) / 2, BASE, .92, 1.72)
    m = Kit(77); m.light = True; m.door(T(), 0, .0, 1.02, 1.9); x = 4.50                     # 72 cm high, with its own step
    k.box((.46, .24, .66), T(x, WY0 - .06, .36), 'timber', .02)
    first = len(k.parts); put(k, m, T(x, WY0 - .20, .03) @ S.Matrix.Scale(.38, 4))
    k.grown -= set(range(first, len(k.parts)))
    k.window(right, 0, 1.18, .90, .80, 2, 2, True); k.window(back, 0, 1.18, .90, .80, 2, 2)


def clockwork(k):
    """The boiler's steam spins a small turbine on the wall, the turbine turns the key."""
    y, z = -.30, 2.36; W = T(-X, y, z, ry=-pi / 2)                                   # local z points out of the wall
    k.lathe([(.50, -.02), (.50, .05), (.44, .08), (.0005, .08)], W, 'timber', 16, False)
    k.lathe([(.36, .06), (.40, .10), (.40, .24), (.34, .30), (.16, .33), (.0005, .33)], W, 'softcopper', 16, False)
    k.lathe([(.39, .14), (.43, .145), (.43, .195), (.39, .20)], W, 'brass', 16, False)
    for i in range(8): k.lathe([(.026, 0), (.020, .02), (.0005, .028)], W @ T(rz=i * pi / 4 + .2) @ T(.30, 0, .292, ry=.35), 'iron', 6, False)
    k.cyl(.070, .42, W @ T(0, 0, .28), 'steel', 9)
    k.moving('key', W @ Vector((0, 0, .60))); winding_key(k, W @ T(0, 0, .60, rz=.5), 1.35); still(k)
    ex, ey = -X - .86, 1.02
    boiler(k, ex, ey, .72, 1.05, .34)
    k.pipe([(ex, ey + .32, .95), (ex, ey + .32, 2.02)], .10, 'iron', 9); k.lathe([(.11, 0), (.11, .04), (.18, .16), (.18, .22), (.11, .22)], T(ex, ey + .32, 2.0), 'softcopper', 10)
    k.hook('steam', (ex, ey + .32, 2.35))
    k.pipe([(ex, ey - .22, .98), (ex, ey - .22, 1.46), (-X - .20, ey - .22, 1.46), (-X - .20, ey - .22, z), (-X - .20, y + .34, z)], .055, 'softcopper', 8)
    g = T(ex - .33, ey - .05, .92, rz=-pi / 2, rx=0) @ T(rx=pi / 2 - .35)
    k.lathe([(.10, -.04), (.10, .03), (.08, .045), (.0005, .045)], g, 'brass', 11, False); k.lathe([(.075, .038), (.075, .052), (.0005, .053)], g, 'plaster', 11, False)


def robot_sign(k):
    """No letters needed: a robot's head as big as a pumpkin hangs from its own post by the path."""
    x, y, z = 5.72, -2.62, 2.36; k.plumb = 0
    k.box((.18, .18, 2.75), T(x, y, 1.24), ch=.035); k.block((.44, .44, .24), T(x, y, .06))
    k.lathe([(.13, 0), (.13, .035), (.03, .12), (.0005, .125)], T(x, y, 2.60, rz=pi / 4), 'timber', 8)
    k.box((1.02, .13, .13), T(x - .40, y, z), ch=.025); k.beam((x - .03, y, z - .46), (x - .44, y, z - .05), .10, .10, out=(0, 1, 0))
    hx = x - .68
    k.moving('board', (hx, y, z - .06))
    k.cyl(.018, .16, T(hx, y, z - .21), 'iron', 5)
    M = T(hx, y, z - .47)
    k.lathe([(.0005, -.27), (.16, -.255), (.27, -.15), (.30, .02), (.25, .17), (.13, .27), (.05, .30), (.0005, .305)], M, 'softcopper', 14, False)
    k.lathe([(.29, -.035), (.322, -.028), (.322, .022), (.29, .030)], M, 'brass', 14, False)
    E = M @ T(0, -.215, .05, rx=pi / 2 - .08); lens(k, E, 1.55); lid(k, E, 1.55)
    for s in (-1, 1): k.lathe([(.07, 0), (.08, .02), (.08, .05), (.03, .07), (.03, .13), (.0005, .14)], M @ T(s * .285, 0, -.005, ry=s * pi / 2), 'iron', 8, False)
    still(k); k.plumb = None


def antenna(k, y, z):
    """Copper coil and a lamp: the shop hears when one of its robots is lost."""
    k.lathe([(.12, -.12), (.10, .06), (.045, .11), (.035, 1.02)], T(0, y, z), 'iron', 8)
    for i in range(3): torus(k, .135 - .024 * i, .024, T(0, y, z + .30 + i * .17), 'copper', 12, 5); k.plain((.26 - .048 * i, .03, .03), T(0, y, z + .30 + i * .17), 'iron')
    k.lathe([(.05, -.03), (.075, 0), (.06, .03)], T(0, y, z + 1.0), 'brass', 9); k.lathe([(.05, .02), (.105, .08), (.105, .14), (.05, .20), (.0005, .21)], T(0, y, z + 1.0), 'glow', 10, False)


def parts_crate(k, x, y):
    """Spare parts: gears, a spring, an arm that still waves."""
    M = T(x, y, 0, rz=.25); w, d = .84, .60
    k.plain((w - .08, d - .08, .30), M @ T(0, 0, .16), 'dark')
    for z in (.10, .26, .42):
        for s in (-1, 1): k.box((w, .038, .135), M @ T(0, s * d / 2, z), 'boards', .012, .004); k.box((.038, d - .04, .135), M @ T(s * (w / 2 - .015), 0, z), 'boards', .012, .004)
    for sx in (-1, 1):
        for sy in (-1, 1): k.box((.075, .075, .54), M @ T(sx * (w / 2 - .045), sy * (d / 2 - .045), .25), 'timber', .014)
    k.gear(.24, 10, .06, M @ T(-.17, .02, .42, rx=-.30, ry=.3), 'copper', .5); k.gear(.17, 9, .05, M @ T(.10, -.13, .40, rx=.25), 'brass', .5)
    p = M @ Vector((.23, .10, .28)); a = [p, p + Vector((.05, 0, .34)), p + Vector((-.05, -.05, .60))]
    bar(k, [tuple(q) for q in a], .030, 'iron', 6); garden.ball(k, 'brass', S.Matrix.Translation(a[1]), .050, 7); garden.ball(k, 'brass', S.Matrix.Translation(a[2]), .045, 7)
    for t in (-.5, .1, .7): bar(k, [tuple(a[2]), tuple(a[2] + Vector((sin(t) * .10, 0, cos(t) * .10))), tuple(a[2] + Vector((sin(t) * .13, -.03, cos(t) * .16)))], .016, 'brass', 5)


def robotstore():
    k = Kit(97, lean=1.8, ground=BASE); k.light = True
    k.plinth(-X, Y0, X, Y1, BASE)
    F = walls(-X, Y0, X, Y1); front, right, back, left = (F[n][0] for n in ('front', 'right', 'back', 'left'))
    for side, (W, L) in F.items():
        h = L / 2
        for a, b, z0, z1 in ([(-h, h, BASE, TOP)] if side != 'front' else [(-h, -HALF, BASE, HEAD + .1), (HALF, h, BASE, HEAD + .1), (-h, h, HEAD + .1, TOP)]):
            k.box((b - a, .20, z1 - z0), W @ T((a + b) / 2, .10, (z0 + z1) / 2), 'plaster', .05)
    for sx in (-1, 1):
        for y, sy in ((Y0, -1), (Y1, 1)): k.quoins(sx * X, y, sx, sy, BASE, TOP - .30)
    R = Swoop(X, .60, TOP, 2.30)
    for side, (W, L) in F.items():
        k.box((L + .20, .25, .22), W @ T(0, .005, TOP - .13))
        if side in ('front', 'back'):
            gable(k, R, X, TOP - .02, W, 'boards'); k.box((2 * R.at(TOP + .18), .22, .19), W @ T(0, -.05, TOP + .09))
    show_window(k, front); face(k, front)
    k.signboard(T(0, Y0 - .24, TOP + .10), 3.0, .50, 0, 'robotsign', 1)
    # its heart: a lamp in the gable
    hz = TOP + .88; M = front @ T(0, .015, hz)
    k.lathe([(.25, 0), (.31, 0), (.31, .09), (.27, .13), (.25, .09), (.25, 0)], M @ T(rx=pi / 2), 'softcopper', 16, False); k.lathe([(.26, 0), (.26, .03), (.0005, .03)], M @ T(rx=pi / 2), 'paint', 16, False)
    heart = [(0, -.17), (.09, -.085), (.155, 0), (.160, .070), (.115, .115), (.050, .110), (0, .060), (-.050, .110), (-.115, .115), (-.160, .070), (-.155, 0), (-.09, -.085)]
    k.prism(heart, .08, M @ T(0, -.075), 'glow')
    k.lamp(front, 1.70, 2.20)
    k.window(back, 0, 1.25, 1.0, 1.0, 2, 2, True); k.window(back, 0, TOP + .42, .66, .74)

    wing(k); clockwork(k); robot_sign(k)
    k.chimney(1.30, .95, 4.1, 6.35, .62)
    swoop_roof(k, R, -Y1 - .40, -Y0 + .46, T(rz=-pi / 2))
    antenna(k, Y0 + .55, R.z(0) + .15)
    parts_crate(k, -2.72, -2.62)
    for i, (x, y) in enumerate(((3.30, -2.72), (3.18, -3.22), (3.34, -3.72))): k.box((.78 - .06 * i, .42, .09), T(x, y, .005, rz=.18 * (i - 1)), 'block', .04, .02)
    k.box((.30, .22, .07), T(4.50, -2.02, .005, rz=.2), 'block', .03, .01)
    k.hook('serve', (0, Y0 - 1.6, 0)); k.hook('door', (3.34, WY0, 0)); k.hook('window', (0, Y0 - .10, 1.80))
    k.hook('lamp', (1.70, Y0 - .33, 2.11)); k.hook('light', (.4, Y0 - 1.6, 2.5))
    k.ivy([(X - .10, Y0 - .16, .10), (X - .02, Y0 - .13, .9), (X - .16, Y0 - .13, 1.7), (X - .05, Y0 - .13, 2.5), (X - .20, Y0 - .13, 3.1)], (0, -1, 0), .09, .15, .13)
    k.ivy([(-1.5, Y1 + .13, .05), (-1.6, Y1 + .02, 1.0), (-1.35, Y1 + .02, 1.9), (-1.55, Y1 + .02, 2.8)], (0, 1, 0), .09, .15, .16)
    k.ivy([(WX + .10, 1.20, .05), (WX + .06, 1.12, .9), (WX + .06, 1.26, 1.6), (WX + .06, 1.05, 2.1)], (1, 0, 0), .09, .14, .13)
    greens(k, ((1.98, -2.32, .46, 1), (2.42, -2.10, .36, 0), (-1.72, -2.24, .36, 0), (-3.32, -2.30, .38, 0), (5.30, -1.75, .44, 1), (5.42, -.30, .38, 0), (5.36, 1.60, .44, 1), (4.0, 1.80, .38, 0), (2.7, 2.20, .44, 1),
               (.9, 2.26, .40, 0), (-.7, 2.26, .42, 1), (-2.55, 2.20, .42, 0), (-3.75, 1.75, .40, 1), (-3.85, .35, .36, 0), (-2.62, -.75, .40, 1)),
           ((2.12, -2.48), (2.55, -2.25), (5.45, -1.60), (-3.90, 1.6), (-2.72, -.60), (1.1, 2.38), (5.5, 1.45)))
    return k


BUILD = {'robotstore': robotstore, 'glim': glim, 'lug': lug, 'gust': gust}
VIEWS = {'hero': (-30, 13, 17), 'front': (0, 8, 16), 'right': (45, 14, 17), 'back': (155, 18, 17), 'left': (-80, 14, 17), 'top': (-20, 52, 18), 'window': (-12, 6, 6.2), 'key': (-62, 10, 7), 'doors': (12, 8, 6.5)}
LAMPS = {'robotstore': [((1.70, -2.3, 1.75), 16), ((0, Y0 + .25, 2.35), 12), ((.4, -3.6, 2.5), 24)]}
AIM = {'window': (0, Y0, 2.0), 'key': (-X - .6, 0, 1.8), 'doors': (3.8, WY0, 1.2)}


def icons():
    """Pictures for the shop's list, like the ones of the garden."""
    from PIL import Image
    bpy.ops.wm.read_factory_settings(use_empty=True); mats = S.materials('library')
    for i, n in enumerate(BUILD):
        r = S.to_blender(BUILD[n](), n, mats); r.location.x = i * 30
    S.stage(False)
    for name, target, yaw, pitch, dist in (('robotstore', (.6, 0, 2.7), -26, 12, 19), ('glim', (30, .02, .99), -34, 10, 1.55), ('lug', (60, -.06, .56), -38, 14, 2.75), ('gust', (90, .03, 1.01), -36, 16, 1.55)):
        S.shot('/tmp/icon.png', target, yaw, pitch, dist, (288, 288), 50)
        Image.open('/tmp/icon.png').convert('RGB').resize((144, 144), Image.LANCZOS).save(os.path.join(S.ROOT, 'site', 'assets', 'shops', name + '.webp'), quality=82, method=6)


if __name__ == '__main__':
    if '--icons' in sys.argv: icons()
    else: main(BUILD, 'robotstore,glim,lug,gust', LAMPS, VIEWS, {'robotstore': (.7, -.2, 2.7), 'glim': (0, .02, 1.0), 'lug': (0, 0, .55), 'gust': (0, .03, 1.02), **AIM}, small=('glim', 'lug', 'gust'))
