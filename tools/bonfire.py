"""The bonfire, Toast & Toad: a fire to sit round, on the lawn behind the wood workshop, and what you hold there.

A copper toad squats behind the fire. Its throat is a bellows: it puffs air through a pipe in the ground into the embers. Its warts are rivets.
Four logs to sit on, a round stage with a brass horn for whoever sings, a barrel full of marshmallows, two banner poles at the way in.

Run: python3 tools/bonfire.py [--macro --export] [--shots clay|paint] [--only bonfire,bonfire_stick,bonfire_guitar]     (same flags as tools/shops.py)
     python3 tools/bonfire.py --close /tmp/bonfire [toad,stage]   details;   --held /tmp/held.png   what you hold
Places and solid parts: site/bonfireplan.js, the same sizes as here, change both. Front (the way in) is -y, the fire is at 0, 0.
Nodes: flames, flames_b, flames_c (tongues, pivot on the ground), throat (the bellows), log_1 to log_4, sway and sway_b (lanterns), gear.
bonfire_stick: your hand is at the zero point, the stick points to -y; nodes raw, golden and burnt, one marshmallow each, show one.
bonfire_guitar: zero point in the middle of the back of the body, strings to -y, neck to +x.
"""
import os
import sys
from math import cos, pi, radians, sin

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shops as S
from garden import ball, cog
from homes import still
from livestock import tube
from robotstore import torus
from shops import Kit, T, Vector, main
from street import bar
from tailor import cast

LOGS, LOG_R, LOG_L = (325, 22, 158, 215), 4.3, 2.0
SEAT = .40


def at(deg, r, z=0): return Vector((r * cos(radians(deg)), r * sin(radians(deg)), z))
def facing(deg, r): p = at(deg, r); return T(p.x, p.y, 0, rz=radians(deg - 90))          # own metres of a thing that looks at the fire (-y)
def egg(k, mat, M, x, y, z, n=14):
    """An ellipsoid, for bodies."""
    k.lathe([(max(.0005, sin(pi * i / 8)), -cos(pi * i / 8)) for i in range(9)], M @ S.Matrix.Diagonal((x, y, z, 1)), mat, n, False)


# ------------------------------------------------------------------ the fire
def tongue(k, x, y, h, r, mat, turn):
    """A flame: fat at the bottom, bent over at the tip."""
    out = Vector((cos(turn), sin(turn), 0)); side = Vector((-out.y, out.x, 0)); p, w = [], []
    for i in range(9):
        t = i / 8
        p.append(Vector((x, y, .12 + h * t)) + out * r * (.75 * sin(pi * min(1, t * 1.25)) * (1 - t) - .30 * t) + side * r * (.55 * sin(2 * pi * t) * t + .75 * max(0, t - .7)))
        w.append(max(.004, r * (.60 + 1.30 * t) if t < .3 else r * (1 - ((t - .3) / .7) ** 1.1)))
    tube(k, p, w, mat, 8)


def fire(k):
    for i in range(15):
        a = 2 * pi * i / 15; r = k.rnd
        k.block((.43, .32, r.uniform(.27, .36)), T(1.13 * cos(a), 1.13 * sin(a), .10, rz=a + pi / 2 + r.uniform(-.08, .08), rx=r.uniform(-.06, .06)))
    k.lathe([(1.02, 0), (1.02, .06), (.55, .11), (.0005, .13)], T(), 'soil', 18)
    for i in range(7):                                             # logs lean against each other like a tent
        a = 2 * pi * i / 7 + .2; b = a + 2.5
        k.log((.80 * cos(a), .80 * sin(a), .10), (.13 * cos(b), .13 * sin(b), 1.18 + .07 * (i % 3)), .085 + .012 * (i % 2))
    for i in range(6): a = i * 1.05 + .5; ball(k, 'ember', T(.52 * cos(a), .52 * sin(a), .13), .12, 7, .6)
    ring = lambda n, r, h, q, mat, a0, j: [tongue(k, r * cos(a), r * sin(a), h * (1 + j * (-1) ** i), q, mat, a) for i, a in enumerate(a0 + 2 * pi * i / n for i in range(n))]
    k.moving('flames', (0, 0, .1)); tongue(k, 0, 0, 2.05, .30, 'ember', .4); ring(4, .26, 1.55, .21, 'ember', .9, .08)
    k.moving('flames_b', (0, 0, .1)); ring(5, .45, 1.12, .19, 'blaze', .3, .10)
    k.moving('flames_c', (0, 0, .1)); ring(6, .62, .66, .135, 'flare', .75, .14)
    still(k)


# ------------------------------------------------------------------ the toad
def toad(k):
    M = T(0, 4.82, 0); P = lambda x, y, z: M @ Vector((x, y, z))
    egg(k, 'toad', M @ T(0, .12, .50, rx=-.42), .60, .62, .46, 18)                                                    # body, sits up
    egg(k, 'toad', M @ T(0, -.20, .84, rx=.06), .56, .43, .30, 18)                                                    # broad flat head
    lip = [P(.555 * sin(a), -.20 - .432 * cos(a), .825 + .10 * abs(sin(a)) ** 3) for a in [radians(d) for d in range(-84, 85, 14)]]
    tube(k, lip, [.012] + [.034] * 11 + [.012], 'brass', 6)                                                              # a very wide smile
    for s in (-1, 1):
        E = M @ T(s * .30, -.28, 1.10, rx=pi / 2 - .22, ry=s * .22)
        egg(k, 'toad', M @ T(s * .30, -.20, 1.08), .19, .19, .19, 12)
        k.lathe([(.150, .06), (.165, .09), (.165, .15), (.140, .17), (.130, .12)], E, 'brass', 14, False)                # goggles
        k.lathe([(.138, .10), (.10, .165), (.0005, .185)], E, 'lit', 12)
        k.lathe([(.062, .15), (.055, .195), (.0005, .205)], E @ T(-s * .02, .0, 0) @ S.Matrix.Diagonal((1.35, .72, 1, 1)), 'dark', 10)
        k.lathe([(.022, .0), (.0005, .012)], M @ T(s * .09, -.592, .905, rx=pi / 2 - .3) @ S.Matrix.Diagonal((1, 1, 1.6, 1)), 'dark', 6)                   # nostrils
        # hind leg: a folded thigh and a long foot; front leg with a hand on the ground
        egg(k, 'toad', M @ T(s * .58, .26, .34, rx=-.35, rz=s * .22), .20, .42, .27, 12)
        egg(k, 'toad', M @ T(s * .66, -.08, .10, rz=s * .15), .13, .34, .10, 10)
        for j in (-1, 0, 1): tube(k, [P(s * .66 + j * .05, -.30, .07), P(s * .70 + j * .13, -.52 - .04 * (j == 0), .045)], [.055, .045], 'toad', 6); ball(k, 'brass', T(*P(s * .70 + j * .13, -.53 - .04 * (j == 0), .05)), .062, 7, .8)
        k.lathe([(.10, -.03), (.125, 0), (.10, .03)], M @ T(s * .785, .23, .40, ry=pi / 2), 'brass', 10)                 # hip joint
    tube(k, [P(-.40, -.22, .60), P(-.50, -.42, .36), P(-.40, -.50, .08)], [.12, .095, .075], 'toad', 8)
    for j in (-1, 0, 1): ball(k, 'brass', T(*P(-.40 + j * .09, -.60 + .03 * abs(j), .05)), .055, 7, .8)
    # the right hand holds a toasting fork with its own marshmallow
    tube(k, [P(.40, -.22, .60), P(.62, -.42, .50), P(.66, -.60, .66)], [.12, .09, .07], 'toad', 8); ball(k, 'toad', T(*P(.66, -.64, .69)), .095, 8)
    a, b = P(.70, -.42, .52), P(.52, -1.24, 1.14); d = (b - a).normalized(); tube(k, [a, b], [.020, .016], 'iron', 6)
    side = d.cross(Vector((0, 0, 1))).normalized()
    for t in (-1, 1): tube(k, [b - d * .01, b + side * t * .06 + d * .05, b + side * t * .06 + d * .20], [.014, .012, .008], 'iron', 5)
    Q = d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); Q.translation = b + d * .08; marshmallow(k, Q, 'golden', 1.25)
    # warts are rivets
    for x, y, z in ((-.22, .28, .93), (.10, .40, .86), (.30, .20, .92), (-.05, .56, .72), (-.38, .46, .66), (.30, .54, .62), (.02, .16, 1.035), (-.42, .10, .82)):
        n = Vector((x * .9, y - .05, (z - .42))).normalized(); q = n.to_track_quat('Z', 'Y').to_matrix().to_4x4(); q.translation = P(x, y, z) - n * .05
        k.lathe([(.075, 0), (.070, .035), (.035, .065), (.0005, .070)], q, 'brass', 8)
    # the bellows: a pleated leather throat, hung under the chin, that swells and falls
    k.moving('throat', P(0, -.36, .60))
    B = M @ T(0, -.30, .56, rx=pi / 2 + .25); prof = [(.10, .0)]
    for i in range(5): prof += [(.31 - .035 * abs(i - 1), .03 + i * .062), (.245 - .030 * abs(i - 1), .06 + i * .062)]
    k.lathe(prof + [(.15, .35)], B, 'leather', 14); k.lathe([(.17, .32), (.18, .345), (.17, .385), (.10, .40)], B, 'brass', 12)
    still(k)
    # the pipe from the bellows goes into the ground and comes up in the fire
    k.pipe([B @ Vector((0, 0, .36)), P(0, -.86, .42), P(0, -.86, -.10)], .062, 'softcopper', 8); k.lathe([(.12, -.03), (.12, .03), (.075, .06)], T(*P(0, -.86, .0)), 'brass', 10)
    k.pipe([(0, 1.44, -.10), (0, 1.44, .44), (0, 1.02, .40)], .062, 'softcopper', 8); k.lathe([(.12, -.03), (.12, .03), (.075, .06)], T(0, 1.44, 0), 'brass', 10)
    k.lathe([(.064, -.04), (.075, .06), (.13, .20), (.14, .21), (.12, .19), (.05, .02)], T(0, 1.02, .40, rx=pi / 2 + .12), 'brass', 12, False)
    # a little boiler chimney on the back, and the clockwork at the side
    k.lathe([(.12, 0), (.125, .05), (.07, .08), (.065, .42), (.10, .47), (.10, .51), (.06, .51), (.055, .44)], M @ T(.12, .46, .82, rx=-.12), 'iron', 10, False); k.hook('steam', P(.12, .53, 1.40))
    k.moving('gear', P(-.02, .72, .52)); k.gear(.22, 10, .055, M @ T(-.02, .745, .52, rx=-.10) @ T(rz=pi), 'softcopper'); still(k)
    k.cyl(.05, .20, M @ T(-.02, .82, .51, rx=pi / 2 - .1), 'brass', 8)


# ------------------------------------------------------------------ seats
def blanket(k, M, x, w, mat, trim):
    """A woollen blanket folded over the log."""
    r = LOG_H; arc = [radians(d) for d in range(-10, 191, 20)]
    for x0, x1, m, e in ((x - w / 2, x + w / 2, mat, 0), (x - w / 2 - .035, x - w / 2 + .03, trim, .004), (x + w / 2 - .03, x + w / 2 + .035, trim, .004)):
        o, i = r + .022 + e, r - .012; v, f = [], []
        for a in arc: v += [(xx, q * cos(a), SEAT - r + q * sin(a)) for xx in (x0, x1) for q in (o, i)]
        for j in range(len(arc) - 1): b = j * 4; f += [(b, b + 2, b + 6, b + 4), (b + 1, b + 5, b + 7, b + 3), (b, b + 4, b + 5, b + 1), (b + 2, b + 3, b + 7, b + 6)]
        b = len(v) - 4; f += [(0, 1, 3, 2), (b, b + 2, b + 3, b + 1)]
        k.add(m, v, f, [[(v[t][0] + .5, v[t][1] + v[t][2]) for t in q] for q in f], M)


LOG_H = .205


def log_seat(k, i, deg):
    M = facing(deg, LOG_R); k.moving(f'log_{i + 1}', at(deg, LOG_R)); L = LOG_L / 2; r = LOG_H
    k.lathe([(r * .95, 0), (r, .05), (r * 1.01, L), (r * .97, LOG_L - .05), (r * .92, LOG_L)], M @ T(-L, 0, SEAT - r, ry=pi / 2), 'timber', 12)
    for s in (-1, 1): k.lathe([(r * .80, 0), (r * .80, .010), (r * .42, .012), (r * .42, .018), (.0005, .020)], M @ T(s * (L - .004), 0, SEAT - r, ry=s * pi / 2), 'endgrain', 12)
    for s in (-1, 1): k.lathe([(.10, 0), (.10, .52)], M @ T(s * .62, -.26, .06, rx=-pi / 2), 'timber', 8); k.lathe([(.082, 0), (.0005, .008)], M @ T(s * .62, -.262, .06, rx=pi / 2), 'endgrain', 8)
    for s in (-1, 1): k.lathe([(r * 1.01, 0), (r * 1.06, .01), (r * 1.06, .06), (r * 1.01, .07)], M @ T(s * .86 - .035, 0, SEAT - r, ry=pi / 2), 'iron', 12, False)
    x, w, a, b = ((-.42, .56, 'plum', 'tape'), (.40, .56, 'wool_teal', 'linen'), (-.40, .56, 'tape', 'plum'), (.42, .56, 'wool_red', 'linen'))[i]
    blanket(k, M, x, w, a, b); still(k)


# ------------------------------------------------------------------ stage, treats, poles
def stage(k):
    p = at(123, 4.3)
    k.lathe([(.80, 0), (.84, .05), (.84, .17), (.80, .215)], T(p.x, p.y, 0), 'timber', 20); k.lathe([(.85, .07), (.872, .08), (.872, .14), (.85, .15)], T(p.x, p.y, 0), 'iron', 20, False)
    n, R = 7, .87                                                  # floor boards cut round
    for i in range(n):
        y0, y1 = -R + 2 * R * i / n + .008, -R + 2 * R * (i + 1) / n - .008; h = lambda y: max(.12, (R * R - y * y) ** .5)
        ym = (y0 + y1) / 2; poly = [(-h(y0), y0), (h(y0), y0), (h(ym), ym), (h(y1), y1), (-h(y1), y1), (-h(ym), ym)]
        k.prism(poly, .05, T(p.x, p.y, .24, rz=radians(33) + pi / 2) @ T(rx=-pi / 2) @ T(rz=0), 'boards')
    # a brass horn that carries the song over the island
    M = facing(123, 5.30); k.block((.46, .46, .20), M @ T(0, 0, .05)); k.lathe([(.12, .1), (.13, .16), (.075, .22), (.07, .95), (.10, 1.0), (.10, 1.06), (.05, 1.08)], M, 'softcopper', 10)
    c = [M @ Vector(q) for q in ((0, .0, 1.02), (0, .12, 1.18), (0, .20, 1.42), (0, .10, 1.66), (0, -.06, 1.76))]; tube(k, c, [.045, .055, .065, .08, .10], 'brass', 10)
    H = M @ T(0, -.02, 1.75, rx=pi / 2 - .16); n = 16; rows = [(.095, 0), (.13, .14), (.20, .28), (.33, .40), (.50, .48), (.515, .47), (.33, .38), (.19, .26), (.11, .13), (.0005, .08)]
    k.lathe(rows, H, 'brass', n); k.lathe([(.0005, .10), (.11, .155), (.19, .285), (.33, .402), (.485, .486), (.485, .470), (.33, .365), (.19, .24), (.0005, .06)], H, 'wool_red', n)      # red enamel inside
    k.lathe([(.062, 0), (.095, 0), (.095, .03), (.062, .03), (.062, 0)], M @ T(.17, 0, .78, ry=pi / 2), 'iron', 10, False); k.cyl(.02, .20, M @ T(.0, 0, .78, ry=pi / 2), 'brass', 6); k.plain((.02, .17, .02), M @ T(.185, 0, .78), 'iron')


def marshmallow(k, M, state='raw', s=1.0):
    r, h = .062 * s, .105 * s; mat = {'raw': 'puff', 'golden': 'toast', 'burnt': 'char'}[state]
    k.lathe([(r * .70, 0), (r, h * .16), (r * 1.03, h * .5), (r, h * .84), (r * .70, h), (.0005, h * 1.02)], M, mat, 10)
    if state == 'golden': k.lathe([(r * .90, h * .52), (r * 1.13, h * .60), (r * 1.11, h * .88), (r * .76, h * 1.10), (.0005, h * 1.13)], M, 'bun', 10)
    if state == 'burnt':
        for i in range(5): a = i * 2.4; ball(k, 'ember', M @ T(r * .86 * cos(a), r * .86 * sin(a), h * (.2 + .15 * i)), .017 * s, 5)


def treats(k):
    p = at(57, 4.4); M = facing(57, 4.4); k.barrel(p.x, p.y, 0, .35, .72)
    k.lathe([(.44, 0), (.46, .02), (.46, .05), (.44, .065), (.0005, .066)], M @ T(0, 0, .715), 'boards', 16); z = .78
    k.lathe([(.20, 0), (.27, .07), (.255, .075), (.18, .02), (.0005, .02)], M @ T(-.13, -.06, z), 'softcopper', 14)                 # a dish of marshmallows
    for i, (x, y, h) in enumerate([(.13 * cos(j * 1.05), .13 * sin(j * 1.05), .02) for j in range(6)] + [(0, 0, .03)] + [(.07 * cos(j * 2.1 + .5), .07 * sin(j * 2.1 + .5), .115) for j in range(3)]):
        marshmallow(k, M @ T(-.13 + x, -.06 + y, z + h, rz=i, rx=.12 * (i % 3 - 1)), 'raw')
    J = M @ T(.24, .08, z); k.lathe([(.09, 0), (.115, .10), (.10, .24), (.12, .27), (.10, .27), (.0005, .06)], J, 'clay', 12)           # a jar of sticks
    for i in range(5):
        a = i * 1.3; tube(k, [J @ Vector((-.04 * cos(a), -.04 * sin(a), .07)), J @ Vector((.10 * cos(a), .10 * sin(a), .45)), J @ Vector((.17 * cos(a), .17 * sin(a), .80 + .05 * (i % 2)))], [.014, .013, .008], 'boards', 5)
    # firewood, ready to burn
    q = at(44, 5.25); W = T(q.x, q.y, 0, rz=radians(44 + 90))
    for x, z in ((-.30, .10), (-.10, .10), (.10, .10), (.30, .10), (-.20, .262), (.0, .262), (.20, .262), (-.10, .424), (.10, .424)): k.log(W @ Vector((x, -.40, z)), W @ Vector((x + .01, .40, z)), .110)


def pole(k, deg, n):
    """A tall pole with a long banner and a lantern."""
    M = facing(deg, 4.7) if False else T(at(deg, 4.7).x, at(deg, 4.7).y, 0); s = 1 if cos(radians(deg)) > 0 else -1; h = 2.95
    k.block((.46, .46, .44), M @ T(0, 0, .02)); k.box((.15, .15, h), M @ T(0, 0, h / 2), ch=.035)
    k.lathe([(.12, 0), (.13, .03), (.07, .08), (.05, .13), (.10, .19), (.115, .26), (.06, .35), (.0005, .42)], M @ T(0, 0, h - .02), 'brass', 10)
    k.box((.66, .08, .09), M @ T(s * .27, 0, 2.62), ch=.02)                                                                         # the arm outwards holds the banner
    cast(k, [(s * .13, 2.60), (s * .55, 2.60), (s * .55, 1.42), (s * .34, 1.20), (s * .13, 1.42)][::-s], -.018, .018, 'plum' if s > 0 else 'wool_teal', .006)
    cast(k, [(s * .34 + a, 1.80 + b) for a, b in ((-.02, -.17), (.09, -.13), (.125, -.02), (.06, .10), (.05, .03), (.0, .22), (-.05, .06), (-.09, .10), (-.125, -.03), (-.09, -.13))], -.034, .034, 'gold', .006)
    k.parts[-2:] = [(a, b, [M @ v for v in c], d) for a, b, c, d in k.parts[-2:]]
    bar(k, [M @ Vector(v) for v in ((-s * .05, 0, 2.05), (-s * .20, 0, 2.30), (-s * .46, 0, 2.36))], .024); x = -s * .44
    k.moving('sway' + n, M @ Vector((x, 0, 2.35))); S.hang_lantern(k, M @ T(x, 0, 2.355) @ S.Matrix.Scale(.72, 4)); still(k)
    k.tuft(at(deg, 4.7).x + s * .30, at(deg, 4.7).y - .10, 0, .32, 6, 'broad'); k.tuft(at(deg, 4.7).x - s * .10, at(deg, 4.7).y + .32, 0, .28, 6, 'grass')
    return M @ Vector((0, -.02, 2.80))


def pennants(k, a, b, n=9):
    at_ = lambda t: a.lerp(b, t) - Vector((0, 0, .34 * 4 * t * (1 - t))); tube(k, [at_(i / 10) for i in range(11)], [.014] * 11, 'rope', 5); w = (b - a).length / n
    for i in range(n):
        c = at_((i + .5) / n); u = (at_((i + .9) / n) - at_((i + .1) / n)).normalized(); q = [c - u * w * .36, c + u * w * .36, c - Vector((0, 0, .30))]; y = Vector((0, .008, 0))
        v = [p - y for p in q] + [p + y for p in q]; f = [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]
        k.add(('tape', 'plum', 'linen', 'wool_teal')[i % 4], v, f, [[(v[t].x, v[t].z) for t in g] for g in f])


def bonfire():
    k = Kit(371, lean=0); k.light = True
    fire(k); toad(k); stage(k); treats(k)
    for i, d in enumerate(LOGS): log_seat(k, i, d)
    pennants(k, pole(k, 247, ''), pole(k, 293, '_b'))
    for d, r, h, q in ((0, 4.9, .34, 'grass'), (6, 5.0, .30, 'broad'), (188, 4.95, .34, 'broad'), (180, 5.1, .30, 'grass'), (75, 5.3, .36, 'broad'), (106, 5.3, .34, 'grass'), (236, 5.0, .30, 'grass'), (305, 5.0, .30, 'broad'), (34, 4.9, .28, 'grass'), (145, 4.9, .30, 'grass')):
        p = at(d, r); k.tuft(p.x, p.y, 0, h, 6, q)
    for d, r in ((3, 5.15), (184, 5.2), (240, 5.15)): p = at(d, r); k.flower(p.x, p.y, 0, .27, .06)
    k.hook('light', (0, 0, 1.4)); k.hook('serve', (0, -1.95, 0)); return k


# ------------------------------------------------------------------ what you hold
def stick():
    k = Kit(372, lean=0); k.light = True
    tube(k, [(0, .20, -.01), (0, 0, 0), (.012, -.35, .015), (-.008, -.72, .0), (0, -1.10, .012)], [.022, .021, .018, .015, .009], 'boards', 7)
    tube(k, [(.006, -.46, .012), (.05, -.53, .035), (.06, -.60, .055)], [.012, .010, .006], 'boards', 5)                              # a twig
    k.lathe([(.0005, -.035), (.024, -.025), (.030, 0), (.030, .12), (.025, .125)], T(0, .21, -.01, rx=pi / 2), 'leather', 9, False); torus(k, .029, .007, T(0, .085, -.004, rx=pi / 2), 'brass', 9, 4)
    for n in ('raw', 'golden', 'burnt'): k.moving(n, (0, -.98, .008)); marshmallow(k, T(0, -.96, .008, rx=pi / 2), n, 1.25)
    still(k); k.hook('serve', (0, 0, 0)); k.hook('light', (0, 0, 0)); return k


def guitar():
    k = Kit(373, lean=0); k.light = True; D = .105
    # figure of eight: a big lower bout to -x, a smaller one to the neck
    half = [(-.225, .0), (-.215, .080), (-.175, .145), (-.110, .172), (-.045, .155), (.010, .118), (.060, .108), (.110, .125), (.155, .122), (.190, .085), (.200, .035)]
    poly = [(x, -z) for x, z in half] + [(x, z) for x, z in half[:0:-1]]
    cast(k, poly, -D, 0, 'door', .012); cast(k, [(x * .93 - .001, z * .91) for x, z in poly], -D - .007, -D + .01, 'boards', .003)
    k.lathe([(.058, 0), (.058, .006), (.0005, .007)], T(.045, -D - .013, 0, rx=pi / 2), 'dark', 14); cog(k, .078, .014, T(.045, -D - .010, 0, rx=pi / 2), 'brass', 12, .74)
    k.box((.42, .034, .052), T(.375, -D + .002, 0), 'timber', .008); f = -D - .016
    for i in range(6): k.plain((.006, .008, .050), T(.225 + .056 * i - .002 * i * i, f, 0), 'brass')
    k.box((.13, .030, .080), T(.635, -D + .008, 0, rz=.14), 'door', .008); k.box((.028, .016, .125), T(-.105, -D - .012, 0), 'timber', .004)
    for i in range(4):
        z = -.017 + i * .0113; k.plain((.70, .0045, .0045), T(.245, f - .010, z), 'steel')
    for s in (-1, 1):
        for i in range(2): x = .610 + .055 * i; k.cyl(.009, .055, T(x, -D + .010, s * .030, rx=0 if s > 0 else pi), 'brass', 5); cog(k, .026, .012, T(x, -D + .010, s * .072, rx=0 if s > 0 else pi), 'gold', 6, .3)
    # a dial and a tiny pipe: it is a steam guitar, after all
    k.lathe([(.034, -.012), (.036, .012), (.028, .016), (.0005, .017)], T(-.150, -D - .004, .085, rx=pi / 2), 'brass', 12, False); k.lathe([(.027, .005), (.027, .024), (.0005, .025)], T(-.150, -D - .004, .085, rx=pi / 2), 'plaster', 12)
    k.plain((.005, .005, .022), T(-.147, -D - .024, .091, ry=.7), 'dark')
    tube(k, [(-.215, -.05, -.02), (-.262, -.05, -.02), (-.275, -.05, .03), (-.275, -.05, .10)], [.012, .012, .012, .016], 'softcopper', 7)
    k.hook('serve', (0, 0, 0)); k.hook('light', (0, 0, 0)); return k


BUILD = {'bonfire': bonfire, 'bonfire_stick': stick, 'bonfire_guitar': guitar}
VIEWS = {'hero': (-30, 24, 15), 'front': (0, 10, 15), 'back': (155, 22, 15), 'top': (-20, 62, 16)}
CLOSE = {'toad': ((0, 4.6, .7), -32, 14, 4.6), 'toadside': ((0, 4.7, .7), 100, 12, 4.6), 'fire': ((0, .3, .9), 0, 20, 5), 'stage': ((-2.6, 4.0, .8), 5, 16, 5.5), 'treats': ((2.7, 4.0, .6), -35, 24, 4.2), 'seat': ((-3.6, -2.4, .4), -300, 22, 4.2), 'pole': ((1.8, -4.3, 1.7), -10, 6, 6)}


def held(path, size=(900, 700)):
    """Stick and guitar upright, on one picture."""
    S.bpy.ops.wm.read_factory_settings(use_empty=True); mats = S.materials('library')
    for make, name, M in ((stick, 'stick', T(-.55, 0, .05, rx=-pi / 2)), (guitar, 'guitar', T(.25, 0, .55, ry=-.5))):
        k = make(); S.settle(k); r = S.to_blender(k, name, mats); r.matrix_world = M
        if name == 'stick':
            for o in r.children: o.hide_render = o.name.split('.')[0] in ('raw', 'burnt')
    for i, state in enumerate(('raw', 'golden', 'burnt')):
        k = Kit(1, lean=0); marshmallow(k, T(), state, 2.2); r = S.to_blender(k, 'm' + state, mats); r.location = (-.30 + i * .30, -.35, 0)
    S.stage(False); S.shot(path, (.05, 0, .55), 12, 10, 3.0, size, 55)


def closeups(names, out, mode='library', size=(700, 560)):
    """Details of the bonfire, one picture each."""
    S.bpy.ops.wm.read_factory_settings(use_empty=True); k = bonfire(); S.settle(k); S.to_blender(k, 'bonfire', S.materials(mode)); S.stage(mode == 'clay')
    for n in names: S.shot(os.path.join(out, f'close_{n}.png'), *CLOSE[n], size, 46)


if __name__ == '__main__':
    if '--held' in sys.argv: held(sys.argv[sys.argv.index('--held') + 1])
    elif '--close' in sys.argv: i = sys.argv.index('--close'); closeups(sys.argv[i + 2].split(',') if len(sys.argv) > i + 2 and sys.argv[i + 2] != 'clay' else list(CLOSE), sys.argv[i + 1], 'clay' if 'clay' in sys.argv else 'library')
    else:
        names = sys.argv[sys.argv.index('--only') + 1].split(',') if '--only' in sys.argv else list(BUILD)
        if '--only' not in sys.argv: sys.argv += ['--only', '']
        for n in names:
            sys.argv[sys.argv.index('--only') + 1] = n; f = 1 if n == 'bonfire' else .12 if n == 'bonfire_stick' else .09
            main({n: BUILD[n]}, n, {}, {v: (a, b, d * f) for v, (a, b, d) in VIEWS.items()}, {n: (0, .2, .9) if n == 'bonfire' else (0, -.45, 0) if n == 'bonfire_stick' else (.18, -.05, 0)}, small=('bonfire_stick', 'bonfire_guitar'))
