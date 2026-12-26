"""The villagers, rebuilt to match their picture in site/villagers.webp: python3 tools/villagers.py [names] (needs bpy, for the shade only).

Replaces them in site/islanders.json; saved looks keep working, because the order in the file stays. Run it after
scenes/atelier/atelier.py (which writes the first versions of all 16) and run tools/hats.py afterwards.
The shapes and the parts they share are in tools/villager_kit.py. pic() and px() take places straight from the picture:
pixels of the villager's part of it, 3.2 times enlarged, with the ground at 992.
"""
import json, math, random, sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from villager_box import Matrix, Sight, cube, hull, line, rows, slab, solid
from villager_kit import *
from hats import SITE


def pip():
    """The tinkerer: two big hair puffs, goggles on a red bandana, rolled sleeves, short dungarees, a gear on the belt."""
    p = Villager('Pip', '56868f', 11)
    SKIN, BLUSH, HAIR, HAIR2, GLOVE = 'bd7145', 'bd683f', '55393a', '4c3134', '8a4c36'
    SHIRT, BELT, BOOT, TOE, SOLE, PIPING = 'f2d2a6', '74412f', '7d4c32', '8c5640', '6d402e', 'b5793f'
    STEEL, RED, STRAP, PAD, INK = '9c9a9f', 'a54c37', '80492f', 'd0805c', '2a1a1c'
    CUFF = 'f7dbb2'; BIB = .54                                                        # the bib and straps: the same cloth, darker

    for s, side in ((-1, 'R'), (1, 'L')):
        # legs: a wide short leg with a turned-up hem over a round boot
        p.part('leg_' + side, (s * .122, .42, 0)); q = lambda x: s * x
        p.block([(.265, .134, .142, q(.166), 0), (.40, .128, .158, q(.143), 0), (.455, .100, .130, q(.136), 0)], 'cloth', .05)
        p.block([(.243, .142, .152, q(.170), 0), (.318, .139, .153, q(.165), 0)], 'cloth', .05, lip=.010)
        p.block([(.10, .098, .108, q(.194), -.026), (.28, .098, .106, q(.182), -.020)], BOOT, .045)
        boot(p, q, SOLE, TOE, BOOT)
        t = lying((q(.189), .200, .084), (0, .06, 1)); p.plate([(-.066, -.042), (.066, -.042), (.066, .040), (-.066, .040)], .009, PIPING, .003, t, .95); p.plate([(-.061, -.037), (.061, -.037), (.061, .035), (-.061, .035)], .013, BOOT, .004, t)      # tongue and its strap
        p.plate([(-.060, -.016), (.060, -.016), (.060, .004), (-.060, .004)], .019, TOE, .005, t)
        for x in (-.048, .048): p.seam([(q(.200) + x, .128), (q(.200) + x, .066)], PIPING, .85, .004)
        p.seam([(q(.172), .312), (q(.175), .25)]); p.seam([(q(.235), .40), (q(.255), .325)])

        # arms: they hang a little outwards; the sleeve is rolled up over the elbow
        S, H = (q(.235), .822, 0), (q(.428), .505, .045); p.part('arm_' + side, (q(.36), .816, 0)); t = along(S, H)
        p.block([(-.050, .038, .058), (.0, .070, .086), (.10, .086, .096), (.175, .092, .096)], SHIRT, .045, turn=t)
        p.block([(.142, .116, .118), (.226, .112, .114)], CUFF, .045, turn=t, lip=.013)
        p.block([(.19, .062, .062), (.30, .058, .060)], SKIN, .03, turn=t)
        p.block([(.268, .066, .070), (.300, .084, .088), (.375, .086, .090), (.418, .066, .072)], GLOVE, .042, turn=t, lip=.016)
        th = along((q(.375), .565, .085), (q(.372), .478, .118)); p.block([(0, .030, .030), (.045, .034, .034), (.09, .026, .026)], GLOVE, .02, turn=th, lip=.012)

    # body
    p.part('body', (0, .42, 0))
    p.block([(.52, .225, .150), (.70, .222, .150), (.80, .222, .142), (.862, .165, .112), (.885, .100, .085)], SHIRT, .08, lip=.014)
    p.block([(.855, .092, .082), (.893, .084, .076)], SHIRT, .05, lip=.008, shade=.93)                                          # collar
    p.block([(.84, .066, .062, 0, .004), (.97, .066, .062, 0, .004)], SKIN, .045)
    p.block([(.398, .275, .1615), (.47, .259, .164), (.56, .240, .160)], 'cloth', .055, lip=.003)                                  # seat of the shorts
    bib(p, 'cloth', BIB)
    p.plate([(-.082, .655), (.082, .655), (.082, .742), (-.082, .742)], .190, 'cloth', .003, None, BIB * 1.05, .18)                 # pocket on the bib
    p.seam([(-.080, .742), (-.082, .672), (-.068, .655), (.068, .655), (.082, .672), (.080, .742), (-.080, .742)], shade=.34); p.seam([(0, .742), (0, .655)], shade=.42, w=.003)
    p.seam([(-.084, .784), (.084, .784)], shade=.42, w=.003)
    p.seam([(0, .868), (0, .80)], 'c99a68', .8, .003); p.seam([(-.05, .862), (0, .852), (.05, .862)], 'c99a68', .8, .003)
    # shorts: fly, pockets
    p.seam([(-.035, .54), (-.035, .452), (-.012, .43), (0, .402)]); p.seam([(.035, .54), (.035, .455), (0, .43)], shade=.6); p.seam([(.02, .43), (.10, .448)], shade=.7)
    for s in (-1, 1): p.seam([(s * .125, .54), (s * .150, .482), (s * .215, .462)])
    p.plate([(.150, .405), (.236, .405), (.236, .485), (.150, .485)], .172, 'cloth', .004, None, .94, .14); p.seam([(.152, .480), (.154, .410), (.232, .410)], shade=.5)
    for s in (-1, 1): p.seam([(s * .07, .515), (s * .07, .42), (s * .12, .405), (s * .17, .42), (s * .17, .515), (s * .07, .515)], side=(0, 0, -1))
    p.seam([(0, .54), (0, .402)], side=(0, 0, -1))
    # belt with two buckles, loops, and a gear on a leather tab
    p.block([(.533, .258, .184), (.611, .254, .182)], BELT, .085, 3, lip=.008)
    for x, z in ((-.130, 1), (-.105, -1), (.105, -1)): p.plate([(-.018, -.052), (.018, -.052), (.018, .052), (-.018, .052)], .016, 'cloth', .006, lying((x, .572, .182 * z), (0, 0, z)), .96, -.03)
    p.frame((.0, .572, .190), (0, 0, 1), .032, .028, .016, .012, BRASS); p.plate([(-.030, -.005), (.012, -.005), (.012, .005), (-.030, .005)], .014, BRASS, .003, lying((0, .572, .186), (0, 0, 1)))
    d = (.22, 0, 1); c = (.122, .572, .200); b = lying((.120, .572, .186), d); p.plate(oval(.034, .038, 8, 4), .016, '4a2922', .004, b)
    p.frame(c, d, .030, .036, .024, .018, BRASS, r=.45); p.plate([(-.006, -.036), (.006, -.036), (.006, .036), (-.006, .036)], .026, BRASS, .003, b); p.plate([(-.032, -.006), (.032, -.006), (.032, .006), (-.032, .006)], .023, BRASS, .003, b)
    d = (-.5, 0, 1); p.plate([(-.030, -.075), (.030, -.075), (.036, .045), (-.036, .045)], .016, '5f3325', .006, lying((-.222, .572, .168), d), 1, -.02)
    c = Vector((-.248, .425, .212)); n = Vector(unit(d)); b = lying(c, d)
    p.disc(c, d, .112, .054, BRASS, 9, teeth=1, hole=.058)
    for i in range(3):
        a = 2 * pi * i / 3 + pi / 2; e, f = cos(a), sin(a); p.plate([(-.012 * f, .012 * e), (.012 * f, -.012 * e), (.066 * e + .012 * f, .066 * f - .012 * e), (.066 * e - .012 * f, .066 * f + .012 * e)], .018, BRASS, .006, b, .95, -.016)
    p.plate(oval(.026, .026, 8), .038, 'ffd36b', .007, b, 1, -.012)
    p.plate(oval(.013, .013, 6), .022, '5f3325', .004, lying(c + Vector((0, .088, 0)), d))

    head(p, SKIN, BLUSH, HAIR, HAIR2, RED, STRAP, PAD, INK)

    # the wrench: a cast jaw on a flat handle, one piece
    p.part('prop'); t = lying((-.445, .505, .052), (-.30, 0, 1), unit((-.36, 1, 0)))
    p.plate([(-.040, -.215), (.040, -.215), (.052, -.195), (.050, -.12), (.042, -.08), (.042, .20), (-.042, .20), (-.042, -.08), (-.050, -.12), (-.052, -.195)], .040, STEEL, .014, t, .95, -.040)
    p.plate([(-.017, .06), (.017, .06), (.017, .17), (-.017, .17)], .043, STEEL, .003, t, .72, .02); p.plate(oval(.018, .026, 8, 4), .043, STEEL, .003, lambda v: t((v[0], v[1] - .165, v[2])), .68, .02)
    vs = []; turn = -.10; put = lambda x, y, z: t((x * cos(turn) - y * sin(turn), .285 + x * sin(turn) + y * cos(turn), z))
    inner = [(-.046, .125), (-.056, .035), (-.032, -.034), (.032, -.034), (.056, .035), (.046, .125)]; outer = [(-.092, .140), (-.142, .045), (-.098, -.092), (.098, -.092), (.142, .045), (.092, .140)]
    for (a, b), (c, d) in zip(inner, outer):                                # from one tip of the jaw round to the other
        for k, z in ((0, -.050), (0, .040), (.16, .056), (.80, .056), (1, .034), (1, -.050)): vs.append(put(a + (c - a) * k, b + (d - b) * k, z))
    p.skin(vs, 6, STEEL)
    return p.model({'cloth', SHIRT, CUFF})


def head(p, SKIN, BLUSH, HAIR, HAIR2, RED, STRAP, PAD, INK):
    p.part('head', (0, .89, 0))
    face(p, SKIN, ('bd6e43', 'bd6b41', BLUSH), INK, INK, HAIR)

    # hair pressed to the head: open for the face at the front
    CAP = [(.925, .285, .175, -.115), (.955, .335, .215, -.115), (1.05, .366, .235, -.105), (1.25, .372, .245, -.095), (1.33, .368, .290, -.045), (1.40, .356, .328, -.004), (1.475, .325, .300, -.010), (1.535, .235, .215, -.02), (1.56, .10, .09, -.02)]
    p.loft([(y, a, b, 0, z) for y, a, b, z in CAP], HAIR, 18, 3.4)
    def cap(y):
        y = min(y, CAP[-1][0])
        for a, b in zip(CAP, CAP[1:]):
            if a[0] <= y <= b[0]: u = (y - a[0]) / (b[0] - a[0]); return [i + (j - i) * u for i, j in zip(a[1:], b[1:])]
    def loop(t, y, off, square=3.4):
        a, b, z = cap(y); c, s = cos(t), sin(t); e = 2 / square; return ((a + off) * math.copysign(abs(c) ** e, c), y, z + (b + off) * math.copysign(abs(s) ** e, s))
    def band(low, high, off, col, square=3.4, n=18):
        vs = []
        for i in range(n):
            t = 2 * pi * (i + .5) / n
            for h, o in ((low(t), -.03), (low(t) + .004, off), (high(t) - .004, off), (high(t), -.03)): vs.append(loop(t, h, o, square))
        p.skin(vs, 4, col, closed=True)
    mid = lambda t: 1.262 + .150 * sin(t)
    band(lambda t: mid(t) - .035, lambda t: mid(t) + .058 + .092 * max(0, sin(t) + .25), .016, RED)
    band(lambda t: mid(t) - .050, lambda t: mid(t) + .044, .030, STRAP)
    for s in (-1, 1):                                                       # strap buckles
        t0 = pi / 2 - s * 1.06; a, b = (Vector(loop(t0 + k * .12, mid(t0 + k * .12), .032)) for k in (-1, 1)); c = (a + b) / 2; run = (b - a).normalized() * (1 if a.y < b.y else -1); out = Vector((c.x, 0, c.z * .55)); out = (out - run * out.dot(run)).normalized()
        p.frame(c, out, .036, .036, .019, .014, BRASS, up=run, r=.25); p.plate([(-.005, -.034), (.005, -.034), (.005, .012), (-.005, .012)], .012, BRASS, .003, lying(c, out, run))

    # parted fringe and the locks that frame the face
    for s in (-1, 1):
        f = lambda *pts: [(s * x, y) for x, y in pts][::s]
        p.plate(f((.0, 1.405), (.10, 1.44), (.20, 1.44), (.175, 1.268), (.095, 1.315), (.040, 1.352)), .372, HAIR, .016, None, .96, .28)
        p.plate(f((.125, 1.42), (.27, 1.41), (.305, 1.31), (.270, 1.232), (.205, 1.240), (.150, 1.285)), .390, HAIR, .020, None, 1, .27)
        p.block([(1.115, .043, .062, s * .296, .305), (1.25, .056, .078, s * .302, .285), (1.335, .046, .066, s * .300, .270)], HAIR, .026, 1, lip=.014)
        p.block([(.915, .030, .040, s * .300, .305), (.99, .042, .056, s * .298, .305), (1.125, .040, .054, s * .296, .303)], HAIR, .024, 1, lip=.014, shade=.95)
        p.block([(1.09, .026, .07, s * .335, .160), (1.18, .030, .10, s * .338, .13), (1.25, .024, .08, s * .334, .14)], HAIR2, .024, 1, lip=.014)                # over the ear
        p.block([(.915, .05, .075, s * .305, -.10), (1.0, .062, .095, s * .318, -.11), (1.10, .055, .09, s * .325, -.12)], HAIR2, .03, 1, lip=.018)              # behind the ear
    for x in (-.2, 0, .2): p.block([(.905 + abs(x) * .06, .075, .05, x, -.275), (.98, .098, .075, x, -.275), (1.10, .085, .06, x, -.275)], HAIR2 if x else HAIR, .03, 1, lip=.018)

    p.seam([(0, 1.54), (0, 1.40), (0, 1.17)], HAIR2, .8, .006, (0, 0, -1), .001)                                                         # the parting
    # goggles, pushed up on the bandana
    p.block([(1.440, .07, .035, 0, .338), (1.495, .07, .035, 0, .322)], '5f3325', .015)
    for s in (-1, 1):
        d = Vector((s * .14, .42, 1)).normalized(); c = Vector((s * .150, 1.470, .330)); a = tuple(d)
        n = 16; t = lying(c, a)
        def ring(prof, col, shade=1):
            vs = []
            for r, z in prof: vs += [t((r * cos(2 * pi * i / n), r * sin(2 * pi * i / n), z)) for i in range(n)]
            return vs
        p.skin(ring([(.122, -.07), (.136, -.012), (.132, .010), (.112, .016)], PAD), n, PAD)
        m = [(.080, .0), (.082, .066), (.106, .068), (.115, .058), (.114, .0)]; vs = []
        for i in range(n): vs += [t((r * cos(2 * pi * i / n), r * sin(2 * pi * i / n), z)) for r, z in m]
        p.skin(vs, 5, BRASS, closed=True)
        p.plate(oval(.084, .084, n), .046, '3f7f7b', .012, t, 1, .0)
        for pts, c2 in (([(.012, .030), (.050, .012), (.058, .036), (.026, .056)], 'a9cdc6'), ([(-.045, -.052), (.012, -.060), (-.012, -.018)], '5f9d92')): p.plate(pts, .0485, c2, .001, t, 1, .045)

    # the two puffs: chunky curls packed round a ball
    rnd = random.Random(5)
    for s in (-1, 1):
        first = len(p.now['v']); C = Vector((s * .497, 1.335, -.13)); R = Vector((.142, .205, .148))
        p.ball(tuple(C), .195, HAIR2, 0, (1.0, 1.28, 1.0))
        for row, (high, n, turned) in enumerate(((66, 4, .2), (24, 6, .0), (-20, 6, .5), (-64, 3, .1))):
            for i in range(n):
                a = 2 * pi * (i + turned) / n + rnd.uniform(-.09, .09); e = math.radians(high + rnd.uniform(-6, 6)); d = Vector((s * cos(e) * cos(a), sin(e), cos(e) * sin(a)))
                if d.x * s < -.75: continue                                 # that one would sit inside the head
                o = C + Vector((d.x * R.x, d.y * R.y, d.z * R.z)); spin = rnd.uniform(-.25, .25); k = rnd.uniform(.92, 1.12)
                t = lying(o, d, (sin(spin), cos(spin), 0) if row in (1, 2) else (.2, 0, 1)); w, h = .096 * k, .094 * k
                p.block([(-.055, w * .72, h * .72), (.010, w, h), (.112 * k, w * .60, h * .58)], HAIR if (i + row) % 3 else HAIR2, w * .28, 1, lip=.008, foot=False, turn=lambda v, t=t: t((v[0], v[2], v[1])))
        p.buns.append([first, len(p.now['v']) - 1])


def finn():
    """The fisher: a yellow rain hat, ginger curls, a rope over the shoulder, a pouch with an anchor, a bucket with today's catch."""
    p = Villager('Finn', 'f2ae2e', 31); S = Sight(396); H, B = S.head, S.at
    h = lambda x, y, z: H(40 + x / 2, y / 2, z); g3 = lambda x, y, z: H(50 + x / 3, y / 3, z); b = lambda x, y, z: B(130 + x / 2, 430 + y / 2, z)      # pixels of the two enlarged halves of the picture
    SKIN, HAIR, INK, NAVY, CREAM, BELT, BAG, GOLD, ROPE = 'f6bd98', 'cf6a41', '2a1a1c', '4a4f78', 'e3d5c4', '7d4b32', '514b5a', 'f4b32f', 'e3a850'
    BOOT, TOE, SOLE = '7d5442', '8f6350', '6f4a3a'

    for s in (-1, 1):
        q = lambda x: s * x; p.part('leg_R' if s < 0 else 'leg_L', (q(.122), .42, 0))
        hull(p, [(.246, .148, .168, q(.158), .004), (.300, .142, .162, q(.153), .002), (.400, .128, .152, q(.134), 0), (.470, .112, .140, q(.114), 0)], 'cloth', .030, edge=.012)
        ring = lambda y, a, c, cx: [(cx + x, y, z) for x, z in ((-a, c - .03), (-a + .03, c), (a - .03, c), (a, c - .03), (a, -c + .03), (a - .03, -c), (-a + .03, -c), (-a, -c + .03), (-a, c - .03))]
        line(p, ring(.300, .1445, .1645, q(.1535)), shade=.70)
        for y in (1,): line(p, [(q(.155), .300, .1665), (q(.158), .250, .1725)], shade=.70)
        # the boot: long, low at the toe, turned out from the ankle
        ankle = len(p.now['v']); X = q(.182); hull(p, [(.05, .108, .108, X, -.050), (.16, .102, .102, X, -.044), (.300, .090, .100, q(.176), -.020)], BOOT, .018, edge=.012)
        hull(p, [(.0, .129, .204, X, .038), (.050, .129, .204, X, .038)], SOLE, .055, edge=.009)
        cap = [(.046, .122, .130, X, .102), (.092, .122, .129, X, .101), (.126, .112, .115, X, .094), (.150, .088, .090, X, .084), (.160, .050, .060, X, .080)]; hull(p, cap, TOE, .050, edge=.012, seg=2, sharp=15)
        hull(p, [(.046, .110, .050, X, -.112), (.112, .105, .046, X, -.108)], BOOT, .02, edge=.010)
        x = X + q(.040); line(p, [(x, y, z + b_ + .0015) for y, a, b_, _, z in cap[:4]] + [(x, .1625, .100), (x, .160, .030)], '5f3d2e', .9, .0035)
        slab(p, [(X + x, y, .080 - .10 * (y - .17)) for x, y in ((-.062, .140), (.062, .140), (.056, .262), (-.056, .262))], .026, BOOT, edge=.008)
        for y in (.182, .208): slab(p, [(X + x, y + dy, .098 - .10 * (y - .17)) for x, dy in ((-.044, -.008), (.044, -.008), (.044, .008), (-.044, .008))], .014, TOE, edge=.004)
        line(p, [(X + x, y, .100 - .10 * (y - .17)) for x, y in ((-.056, .15), (-.050, .254), (.050, .254), (.056, .15))], 'b98246', .8, .0035)
        t = Matrix.Rotation(q(.31), 3, 'Y'); o = Vector((X - q(.122), 0, -.040))
        for i in range(ankle, len(p.now['v'])): p.now['v'][i] = tuple(t @ (Vector(p.now['v'][i]) - o) + o)

    def limb(part, s, elbow, hand, lean=0):
        """Sleeve, two rolls of cuff, forearm and a mitten, each one cube."""
        A = Vector((s * .190, .835, 0)); E, G = Vector(elbow), Vector(hand); d = (E - A).normalized(); f = (G - E).normalized(); u = (0, 0, 1); p.part(part, (s * .36, .816, 0))
        cube(p, [(A - d * .02, .078, .060), (A + d * .06, .086, .076), (E - d * .035, .096, .090)], NAVY, u, edge=.020)
        cube(p, [(E - d * .070, .108, .104), (E - d * .010, .110, .106)], NAVY, u, edge=.012)
        cube(p, [(E - d * .024, .120, .116), (E + d * .056, .117, .113)], CREAM, u, edge=.014)
        cube(p, [(E, .066, .066), (G - f * .04, .068, .066)], SKIN, u, edge=.018)
        cube(p, [(G - f * .072, .084, .078), (G + f * .010, .092, .086), (G + f * .088, .076, .072)], SKIN, u, edge=.026, seg=3)
        t = G + Vector((-s * .055, .012, .070)); cube(p, [(t - f * .035, .030, .032), (t + f * .035, .034, .034), (t + f * .066, .026, .026)], SKIN, (1, 0, 0), edge=.012)
    E, G = Vector((-.287, .685, .0)), Vector((-.360, .500, .040))
    limb('arm_R', -1, E, G); limb('arm_L', 1, (-E.x, E.y, E.z), (-G.x, G.y, G.z)); limb('hold_L', 1, b(885, 330, .03), b(985, 490, .09))

    p.part('body', (0, .42, 0))
    hull(p, [(.500, .205, .140), (.640, .198, .138), (.780, .192, .128), (.850, .150, .105), (.878, .090, .078)], NAVY, .045, edge=.016)
    hull(p, [(.400, .228, .146), (.470, .226, .150), (.570, .206, .143)], 'cloth', .035, edge=.012)
    hull(p, [(.840, .066, .062, 0, .004), (.985, .066, .062, 0, .004)], SKIN, .022, edge=.010)
    hull(p, [(.542, .218, .154), (.614, .214, .151)], BELT, .040, edge=.009)
    p.frame(b(668, 420, .160), (0, .02, 1), .036, .030, .018, .016, GOLD, r=.18); slab(p, [Vector(b(668, 420, .165)) + Vector(v) for v in ((-.036, -.005, 0), (-.006, -.005, 0), (-.006, .005, 0), (-.036, .005, 0))], .014, GOLD, edge=.002)
    # collar, folded over
    for s in (-1, 1):
        g = lambda *o: [Vector((s * x, y, z)) for x, y, z in o][::s]
        slab(p, g((.030, .905, .080), (.010, .850, .118), (.070, .770, .158), (.150, .835, .132), (.120, .920, .060)), .022, CREAM, edge=.008); slab(p, g((.120, .920, .070), (.155, .850, .100), (.165, .860, -.070), (.125, .925, -.060)), .024, CREAM, edge=.008)
    slab(p, [(-.130, .920, -.055), (.130, .920, -.055), (.150, .820, -.128), (-.150, .820, -.128)], .022, CREAM, edge=.008)
    line(p, [(0, .845, .118), (.004, .79, .1320), (.006, .62, .1395)], '343a5c', 1, .004)
    for y in (.735, .660): p.plate(oval(.012, .012, 8), .150, GOLD, .003, lambda v, y=y: (v[0] + .022, v[1] + y, v[2]), 1, .13)
    # fly, pockets, loops
    line(p, [(-.034, .535, .1475), (-.034, .455, .1515), (-.010, .425, .151), (.0, .402, .148)]); line(p, [(.034, .535, .1475), (.034, .450, .1515), (.0, .425, .150)])
    c = b(812, 590, .165); P = lambda w, l, k, z: [c + Vector((x * w, y, z)) for x, y in ((-1, l), (1, l), (1, k), (-1, k))]
    slab(p, P(.040, -.075, .052, 0), .030, 'cloth', edge=.008); slab(p, P(.043, .030, .068, .010), .030, 'cloth', edge=.008, shade=1); p.ball(tuple(c + Vector((0, .038, .034))), .010, GOLD, 0, fine=False)
    for x, z in ((.150, 1), (-.060, 1), (-.110, -1), (.110, -1)): cube(p, [((x, .515, .158 * z), .015, .010), ((x, .645, .158 * z), .015, .010)], 'cloth', edge=.005)
    # strap, rope and pouch
    for z in (1, -1): cube(p, [((-.118, .880, .065 * z), .024, .010), ((-.128, .800, .136 * z), .024, .010), ((-.128, .600, .150 * z), .024, .010)], BELT, edge=.004)
    p.frame((-.128, .752, .154), (0, 0, 1), .013, .012, .007, .008, GOLD); p.frame((-.128, .700, .156), (0, 0, 1), .010, .009, .006, .008, GOLD)
    def cord(pts, r):
        L = [Vector(v) for v in pts]; way = []
        for i in range(len(L) - 1):
            a, b_, c_, d = L[max(0, i - 1)], L[i], L[i + 1], L[min(i + 2, len(L) - 1)]; way += [.5 * (2 * b_ + (c_ - a) * t + (2 * a - 5 * b_ + 4 * c_ - d) * t * t + (3 * b_ - a - 3 * c_ + d) * t ** 3) for t in (k / 8 for k in range(8))]
        way.append(L[-1]); run = [0]
        for a, b_ in zip(way, way[1:]): run.append(run[-1] + (b_ - a).length)
        n = round(run[-1] / (r * 1.55)); at = lambda u: next(way[k].lerp(way[k + 1], (u - run[k]) / max(1e-6, run[k + 1] - run[k])) for k in range(len(way) - 1) if u <= run[k + 1] + 1e-6)
        for i in range(n):
            a, b_ = at(run[-1] * i / n), at(run[-1] * (i + 1) / n); f = (b_ - a).normalized(); rod(p, tuple(a - f * r * .10), tuple(b_ + f * r * .10), ((0, r * .84), (.16, r * 1.0), (.80, r * 1.06), (1, r * .84)), ROPE, 8, .97 + .05 * (i % 2))
    # the pouch hangs aslant and gives: narrow where the rope pulls it up, full and heavy at the bottom
    TL, TR, BR, BL = b(351, 443, .140), b(500, 449, .285), b(460, 702, .290), b(279, 682, .140); out = (TR - TL).cross(TL - BL).normalized(); out = out if out.z > 0 else -out; deep = .070
    def t(u, v, z=0):
        """A point on the front of the pouch: u, v from -1 to 1, z off the cloth."""
        k, m = (u + 1) / 2, (v + 1) / 2; full = max(0, 1 - u * u) * max(0, 1 - abs(v) ** 3)
        o = BL.lerp(BR, k).lerp(TL.lerp(TR, k), m); o += (TR - TL) * .045 * u * (1 - v * v) - Vector((0, .013 * (1 - u * u) * (1 if v < 0 else -.55) * abs(v) ** 3, 0))
        return o + out * (.016 * full * (1 - .35 * v) + z)
    way = [(-1, -.93), (-.92, -1), (-.45, -1), (0, -1), (.45, -1), (.92, -1), (1, -.93), (1, -.45), (1, 0), (1, .45), (1, .95), (.94, 1), (.4, 1), (0, 1), (-.4, 1), (-.94, 1), (-1, .95), (-1, .45), (-1, 0), (-1, -.45)]
    side = [[t(u * k, v * k, z) for u, v in way] for k, z in ((.93, -deep), (1.0, -deep + .010), (1.03, -deep * .5), (1.0, -.010), (.95, 0))]
    n = len(way); vs = [v for q in side for v in q]; fs = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(4) for i in range(n)]
    for k in (.62, .30): vs += [t(u * k, v * k) for u, v in way]
    fs += [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in (4, 5) for i in range(n)]; vs.append(t(0, 0)); fs += [[6 * n + i, 6 * n + (i + 1) % n, 7 * n] for i in range(n)] + [list(range(n))[::-1]]
    solid(p, vs, fs, BAG, edge=0, shade=lambda v: .90 + .10 * min(1, max(0, (v - TL).dot(out) / .03 + 1)))
    line(p, [t(u * .985, v * .985, -.004) for u, v in way + way[:1]], BAG, 1.22, .0042, 5)                  # piping round the front
    for u0, v0, u1, v1 in ((-.10, .93, -.42, .62), (.22, .93, .50, .66)): line(p, [t(u0, v0, .0005), t((u0 + u1) / 2 + .03, (v0 + v1) / 2, .0008), t(u1, v1, .0002)], BAG, .72, .0026)      # folds under the pull
    f = lambda *o: slab(p, [t(u, v, .004) for u, v in o], .013, GOLD, edge=.0025)
    p.tube([tuple(t(.02 + .125 * cos(a), .56 + .115 * sin(a), .010)) for a in (2 * pi * i / 12 for i in range(13))], .0085, GOLD, 6)
    f((-.10, -.60), (.13, -.60), (.085, .46), (-.045, .46)); f((-.36, .12), (.42, .12), (.42, .28), (-.36, .28))
    for q in (-1, 1): f(*[(.015 + q * u, v) for u, v in ((0, -.84), (.44, -.52), (.36, -.32), (0, -.55))][::q]); f(*[(.015 + q * u, v) for u, v in ((.26, -.30), (.58, -.60), (.66, -.10))][::q])
    k = t(0, 1.0, -.03); cube(p, [(k - Vector((0, .02, 0)), .032, .010), (k + Vector((.002, .030, -.004)), .026, .010)], BELT, edge=.004); rod(p, tuple(k + Vector((-.004, -.004, .014))), tuple(k + Vector((.004, .055, .006))), ((0, .015), (.3, .021), (1, .019)), ROPE, 9, 1.12)
    cord(((.130, .925, -.03), (.125, .905, .070), (.075, .805, .165), (-.030, .700, .186), k + Vector((.085, .060, .035)), k + Vector((.045, .010, .010))), .031); cord([k + Vector(v) for v in ((.052, .030, .020), (.020, .066, .030), (-.024, .056, .016), (-.030, .020, -.004))], .021); cord(((.130, .925, -.03), (.10, .84, -.140), (-.04, .70, -.172), (-.19, .58, -.150)), .026)

    p.part('head', (0, .89, 0))
    hull(p, [(.930, .240, .205, 0, .125), (h(730, 425, .345).y + .020, .243, .205, 0, .125)], SKIN, edge=.034, seg=3)
    for s in (-1, 1):
        hull(p, [(.975, .080, .046, s * .275, .010), (1.128, .084, .050, s * .278, .010)], SKIN, edge=.022, seg=3)
        p.plate(oval(.027, .052, 14, 3), .3365, INK, .003, lambda v, s=s: (v[0] + s * .139, v[1] + 1.133, v[2]), 1, .32)
    for o in (((888, 806), (960, 786), (1036, 774)), ((1356, 748), (1420, 746), (1484, 760))): cube(p, [(g3(x, y, .334), w, .012) for (x, y), w in zip(o, (.014, .017, .015))], HAIR, (0, 1, 0), edge=.006, shade=.95)
    vs = []
    for i in range(11): a = -pi / 2 + (i / 10 - .5) * 2.2; w = .0095 if 0 < i < 10 else .004; vs += [(r * cos(a), 1.076 + r * .82 * sin(a), z) for r, z in ((.058 - w, .326), (.058, .335), (.058 + w, .326))]
    p.skin(vs, 3, '7a3226'); p.painted |= {'e58a5e'}; rnd = random.Random(3)
    for s in (-1, 1):
        for x, y in ((.105, .012), (.135, .030), (.150, .000), (.178, .016), (.190, -.020), (.165, -.034), (.205, .034), (.120, -.022), (.070, .022)): p.dot((s * x + rnd.uniform(-.008, .008), 1.050 + y + rnd.uniform(-.006, .006), .3306), .0062, .0056, 'e58a5e', 6)

    # hair: one cube a lock, from under the hat to the front and down
    hull(p, [(.960, .250, .150, 0, -.105), (1.10, .285, .180, 0, -.10), (1.300, .290, .200, 0, -.08), (1.430, .270, .225, 0, -.05), (1.500, .190, .170, 0, -.04)], HAIR, .06, edge=.02, shade=.86)
    tuft = len(p.now['v']); p.hair = HAIR
    # the hair on top fills the hat: the brim rests on it all the way round, no skin between the two
    F = h(730, 425, .345).y; rows(p, [[(x, y, z) for x, z in ((.262 + g, .10), (.262 + g, .305 + g * .3), (.225 + g, .334 + g * .3), (-.225 - g, .334 + g * .3), (-.262 - g, .305 + g * .3), (-.262 - g, .10))] for y, g in ((F, 0), (F + .05, .020), (F + .12, .010), (F + .20, -.05))], HAIR, edge=.012, shade=.88)
    for q in (-1, 1): hull(p, [(F - .070, .022, .075, q * .252, .225), (F + .02, .034, .100, q * .258, .215), (F + .10, .030, .110, q * .258, .20)], HAIR, .012, edge=.009, shade=.90)
    def lock(*path, across=(1, 0, 0), k=1): cube(p, path, HAIR, across, edge=.008, shade=k, pull=(rnd.uniform(.18, .34), rnd.uniform(-.25, .25), rnd.uniform(-.12, .12)))
    # each lies on the skin: out from under the brim, a crease, then in again until the tip touches the face
    for o, a, k in ((((1215, 440, .300, .074, .050), (1240, 628, .372, .072, .040), (1182, 785, .345, .066, .028)), 0, 1), (((910, 500, .300, .072, .050), (935, 618, .370, .066, .038), (895, 772, .344, .054, .026)), 0, .97),
                    (((1455, 460, .300, .070, .050), (1495, 598, .366, .066, .038), (1518, 704, .343, .042, .026)), 0, 1.02), (((690, 600, .190, .080, .056), (680, 830, .312, .078, .044), (722, 1078, .300, .030, .026)), .45, 1),
                    (((1570, 540, .220, .056, .048), (1645, 728, .296, .054, .040), (1652, 860, .280, .036, .028)), -.5, .98), (((1590, 820, .200, .040, .038), (1622, 900, .238, .040, .034), (1618, 990, .228, .032, .026)), -.7, .93)):
        lock(*[(g3(x, y, z), w, e) for x, y, z, w, e in o], across=(1, 0, a), k=k)
    for o, k in ((((400, 440, .10, .070), (350, 540, .16, .074), (375, 650, .15, .048)), .97), (((330, 520, -.02, .064), (262, 600, .02, .070), (285, 700, .02, .046)), .92), (((320, 640, -.08, .058), (265, 730, -.05, .064), (300, 830, -.06, .044)), 1.0), (((370, 790, -.12, .054), (330, 840, -.10, .058), (375, 905, -.11, .040)), .92), (((470, 830, -.14, .05), (450, 880, -.12, .056), (470, 935, -.13, .040)), .97)):
        lock(*[(h(x, y, z), w, w * .8) for x, y, z, w in o], across=(.45, 0, 1), k=k)
    for x, y, z, w, L, k in ((-.300, 1.190, -.050, .062, .105, 1), (-.305, 1.110, -.120, .058, .110, .93), (-.295, 1.030, -.150, .054, .100, 1.02), (-.255, .985, -.175, .056, .085, .95), (.300, 1.190, -.060, .060, .110, .97), (.300, 1.080, -.130, .058, .115, 1.03), (.265, 1.000, -.170, .056, .09, .94)):
        lock(((x * .82, y + .035, z * .9), w * .9, w * .75), ((x * 1.10, y + .020, z), w, w * .8), ((x * 1.12, y - L * .8, z - .01), w * .72, w * .6), across=(0, 0, 1), k=k)
    for i, x in enumerate((-.20, -.07, .07, .20)):
        for y, k in ((1.140, 1.0), (1.010, .94)): lock(((x, y + .04, -.20), .060, .045), ((x, y + .015, -.315), .066, .050), ((x * 1.05, y - .095, -.310), .048, .038), k=k + .04 * (i % 2))

    # the hat: twelve panels, a crown and a brim in one shell, worn far back on the head
    turn = Matrix.Rotation(-.529, 3, 'X'); n = 12
    def ring(r, y, k=1.017): return [turn @ Vector((r * cos(a), y, r * k * sin(a))) + Vector((0, 1.131, -.034)) for a in (-.168 + i * pi / 6 for i in range(n))]
    out = [ring(.592, .004), ring(.434, .210, 1), ring(.378, .358, 1), ring(.276, .486, 1), ring(.115, .530, 1)]; inner = [ring(.566, -.014), ring(.405, .200, 1), ring(.345, .325, 1), ring(.245, .435, 1), ring(.10, .470, 1)]
    # soft cloth: no line runs even. What the picture shows is pulled to its place there, the rest a little out of line
    seen = {(0, 0): (1810, 1060), (0, 1): (1925, 778), (0, 2): (1735, 515), (0, 3): (1345, 400), (0, 4): (918, 480), (0, 5): (515, 735), (0, 6): (145, 965), (0, 7): (60, 1250), (0, 8): (262, 1415), (0, 9): (545, 1455), (0, 11): (1560, 1265),
            (1, 2): (1452, 335), (1, 3): (1170, 270), (1, 4): (838, 333), (1, 5): (545, 525), (1, 6): (300, 750), (2, 2): (1300, 195), (2, 3): (1068, 160), (2, 4): (795, 238), (2, 5): (540, 320), (2, 6): (355, 480), (3, 2): (1130, 100), (3, 3): (905, 52), (3, 4): (757, 120), (3, 5): (590, 165), (3, 6): (440, 310)}
    for j in range(4):
        for i in range(n):
            v = out[j][i]; d = g3(*seen[j, i], v.z) - v if (j, i) in seen else Vector([rnd.uniform(-.014, .014) for _ in range(3)]); d *= min(1, .075 / max(d.length, 1e-6)); out[j][i] = v + d; inner[j][i] = inner[j][i] + d
    # the hat presses on the hair: whatever would stick out is pushed in until it lies against the cloth
    walls = [[turn.inverted() @ (q - Vector((0, 1.131, -.034))) for q in w] for w in inner]
    for i in range(tuft, len(p.now['v'])):
        v = turn.inverted() @ (Vector(p.now['v'][i]) - Vector((0, .241, -.034))); a = math.hypot(v.x, v.z); lim = []
        for w in walls:                                                                # how far it is to the cloth in this direction, ring by ring
            for q0, q1 in zip(w, w[1:] + w[:1]):
                k = q0.x * v.z - q0.z * v.x; m = k - (q1.x * v.z - q1.z * v.x)
                if abs(m) > 1e-9 and 0 <= k / m <= 1 and (q0.lerp(q1, k / m)).x * v.x + (q0.lerp(q1, k / m)).z * v.z > 0: q = q0.lerp(q1, k / m); lim.append((q.y, math.hypot(q.x, q.z))); break
        if len(lim) < 5 or v.y < lim[0][0]: continue
        y = min(v.y, lim[3][0] - .01); R = next(r0 + (r1 - r0) * (y - y0) / (y1 - y0) for (y0, r0), (y1, r1) in zip(lim, lim[1:]) if y <= y1) - .006
        near = min(1, max(0, (a - R + .05) / .05)); g = min(1, R / max(a, 1e-6)); p.now['v'][i] = tuple(turn @ Vector((v.x * g, y, v.z * g)) + Vector((0, .241, -.034))); p.now['ao'][i] *= 1 - .28 * near
    rows(p, [*inner[::-1], *out], 'cloth', edge=.009, sharp=9, glint=1.16)
    up = lambda v, e=.0015: v + (v - turn @ Vector((0, .15, 0)) - Vector((0, 1.131, -.034))).normalized() * e
    line(p, [up(v) for v in out[1] + out[1][:1]], shade=.60, r=.0045)
    for i in range(n): line(p, [up(o[i], .000) for o in out[1:4]], shade=.74, r=.0028)
    m = [(a + b_) / 2 for a, b_ in zip(out[2], out[2][1:] + out[2][:1])]; line(p, [up(v) for v in out[2] + out[2][:1]], shade=.80, r=.0025)
    i = 5; a, b_, c_, d = out[1][i], out[1][i + 1], out[2][i + 1], out[2][i]; q = lambda u, v, e=0: up((a.lerp(b_, u)).lerp(d.lerp(c_, u), v), e)
    slab(p, [q(1.02, .12, .004), q(.06, .12, .004), q(.06, 1.10, .004), q(1.02, 1.10, .004)][::-1], .016, 'f0d9a0', edge=.004); slab(p, [q(.97, .18, .012), q(.11, .18, .012), q(.11, 1.04, .012), q(.97, 1.04, .012)][::-1], .014, '4c78a6', edge=.003)
    for u0, v0, u1, v1 in ((.80, .50, .62, .72), (.62, .72, .46, .52), (.42, .62, .24, .80), (.78, .34, .30, .42)): p.tube([tuple(q(u0, v0, .024)), tuple(q(u1, v1, .024))], .008, 'f4c65a', 5)

    # bucket and fish
    p.part('prop'); F = pic(.075); mid = S.look(b(1050, 660, .1), False); D = .10; T = b(1052, 668, D); L = b(1036, 935, D); up3 = (T - L); STEEL = '9d958f'
    rod(p, tuple(L), tuple(T), ((0, .130), (.01, .138), (.16, .146), (.17, .138), (.60, .155), (.61, .162), (.66, .163), (.67, .157), (.86, .164), (.87, .176), (1.0, .178), (1.001, .160), (.80, .150)), STEEL, 16)
    p.tube([tuple(b(x, y, z)) for x, y, z in ((895, 740, D + .13), (893, 640, D + .10), (905, 540, D + .04), (955, 500, D), (1030, 505, D), (1085, 555, D - .02), (1105, 640, D - .05))], .019, '6b5a55', 8); slab(p, [b(x, y, D + .150) for x, y in ((872, 750), (925, 750), (915, 650), (872, 650))], .02, 'b3aaa2', edge=.005)
    FISH = '8fa9bd'; a, c_ = b(1130, 660, D + .02), b(1188, 490, D); cube(p, [(a, .088, .070), (a.lerp(c_, .45), .074, .058), (c_, .022, .020)], FISH, edge=.022, seg=3); slab(p, [b(x, y, z) for x, y, z in ((1100, 655, D + .098), (1165, 655, D + .098), (1200, 520, D + .035), (1180, 500, D + .030))], .008, 'e9e4dc', edge=.003); p.ball(tuple(b(1155, 610, D + .100)), .009, INK, 0, fine=False)
    slab(p, [b(x, y, D) for x, y in ((1200, 545), (1130, 520), (1095, 455), (1090, 402), (1150, 430), (1192, 475))], .024, FISH, edge=.008); slab(p, [b(x, y, D) for x, y in ((1185, 545), (1190, 475), (1230, 445), (1312, 442), (1285, 500), (1225, 550))], .024, FISH, edge=.008, shade=.94)
    return p.model({'cloth', NAVY, CREAM})


def jun():
    """The courier: a black bob with a red ribbon and an envelope pin, a short red cape over a long one, a satchel, a letter."""
    p = Villager('Jun', 'd0605a', 23); cx = 448
    SKIN, HAIR, INK = 'f5b88c', '43363b', '241a1c'
    SHIRT, SHORTS, SLEEVE, BELT = 'ecd2ab', '62463b', '6d4b3d', '7a4a30'
    BAG, FLAP, STRAP, WAX = '74483a', '8d6358', '7c5236', 'c43f31'
    for s in (-1, 1): leg(p, s, SHORTS, SKIN, .335)
    H = spot(cx, 672, 602, .06)
    for part, s, h in (('arm_R', -1, None), ('arm_L', 1, None), ('hold_L', 1, H)):
        arm(p, part, s, SLEEVE, None, SKIN, SKIN, H=h); S = Vector((s * .235, .822, 0)); E = S.lerp(Vector(h or (s * .412, .533, .041)), .62); t = along(S, E)      # the shoulder of the cape goes with the arm
        a = (E - S).length; p.block([(-.055, .040, .062), (.0, .084, .096), (a * .5, .108, .116), (a, .122, .130)], 'cloth', .06, 3, turn=t, lip=.008); p.block([(a + .02, .080, .082), (a + .055, .078, .080)], SLEEVE, .036, turn=t, lip=.010)

    # body: long shirt over dark shorts
    p.part('body', (0, .42, 0)); torso(p, SHIRT, SKIN); seat(p, SHORTS, False); belt(p, BELT, .586, .026, -.014); buckle(p, .060, .586, .022, .018, .010, .172)
    p.plate([(-.125, .425), (.012, .418), (.018, .60), (.012, .74), (-.125, .74)], .190, SHIRT, .008, None, 1, .13)
    p.plate([(.122, .450), (.176, .436), (.180, .60), (.172, .70), (.110, .70)], .186, SHIRT, .008, None, 1, .13)
    p.seam([(-.030, .735), (-.030, .428)], 'b08a5f', .8, .003); p.plate(oval(.007, .007, 6), .194, '8a6a48', .002, lambda v: (v[0] - .010, v[1] + .52, v[2]), 1, .18)

    # the long cape at the back, the short one over it, a rolled collar
    def long(k, t):
        a = pi * (1.0 + t) + .34 * (1 - 2 * t); u = k / 4; n = round(t * 14); f = 1 + .045 * u * (1 if n % 2 else -1)
        w, d = .20 + .300 * u ** .85, .15 + .235 * u ** .9; y = .84 - .435 * u - (.016 * (n % 2) if k == 4 else 0)
        return (w * f * cos(a), y, d * f * sin(a) - .035 * u)
    p.drape((5, 14), long, 'cloth', .014, .80)
    cape(p, (.905, .130, .120), (.625, .372, .262), .10, 1.15, 'cloth', dip=.085)
    p.block([(.862, .176, .152, 0, .004), (.900, .182, .156, 0, .0), (.935, .130, .114, 0, -.006)], 'cloth', .09, 3, lip=.012, shade=.94)
    b = brooch(p, (.012, .800, .222), (0, .16, 1)); p.plate(oval(.056, .056, 14), .021, '8a5a22', .001, b, 1, .01)
    for x, y in ((.011, .042), (.040, .011)): p.plate([(-x, -y), (x, -y), (x, y), (-x, y)], .030, LIGHT, .004, b, 1, .01)
    # the satchel on its strap
    d = Vector((-.62, 0, .78)).normalized(); c = Vector((-.335, .400, .235)); side = Vector((d.z, 0, -d.x))
    p.strap([(tuple(c + side * .170 + Vector((0, .110, 0))), (.5, .1, .9)), ((-.120, .610, .250), (.1, .1, 1)), ((-.050, .710, .245), (0, .1, 1)), ((.0, .790, .215), (0, .3, 1))], .032, .010, STRAP)
    p.strap([(tuple(c - side * .160 + Vector((0, .110, 0))), (-1, 0, .1)), ((-.44, .60, .03), (-1, .3, 0)), ((-.30, .74, -.04), (-.6, .8, 0))], .028, .010, STRAP)
    pouch(p, c, d, .172, .145, .068, BAG, FLAP, None, .55); p.letter(lying(c + d * .088 + Vector((0, -.030, 0)), d, (.05, 1, 0)), .092, .060, .010, BRASS, 'e6a94e', '8a5a22', 'd8683c', .019)
    t = lying(c + side * .170 + Vector((0, .060, 0)) + d * .012, (side + d * .35), (0, 1, 0)); p.plate([(-.032, -.042), (.032, -.042), (.032, .042), (-.032, .042)], .016, BRASS, .006, t, 1, -.02); p.plate(oval(.013, .015, 8), .026, LIGHT, .005, t)

    p.part('head', (0, .89, 0)); face(p, SKIN, ('f3ac82', 'f2a67c', 'f19f75'), INK, '7a3328', INK, .012, .050)
    on = scalp(p, [(.875, .360, .205, -.145), (1.0, .374, .225, -.120), (1.15, .374, .240, -.100), (1.27, .374, .262, -.078), (1.345, .372, .330, -.010), (1.445, .350, .328, -.006), (1.530, .275, .262, -.01), (1.590, .170, .160, -.01), (1.615, .05, .045, -.01)], HAIR, 18, 2.9, [.7, .8, .9, 1, 1, 1, 1, 1, 1])
    # strands from the crown down, longer at the back, tips turned out
    rnd = random.Random(3); n = 11
    for i in range(n):
        t = pi + .16 + (pi - .32) * i / (n - 1); o = Vector((cos(t), 0, sin(t))); w = .064 + rnd.uniform(0, .010); low = .885 + .05 * abs(cos(t)) ** 2 + rnd.uniform(-.012, .030); out = rnd.uniform(.085, .135); up = o + Vector((0, .5, 0))
        p.lock([(tuple(on(t, 1.50, -.006)), up, w * .60, .014), (tuple(on(t, 1.36, .008)), o, w * .92, .020), (tuple(on(t, 1.16, .024)), o, w, .026), (tuple(on(t, low + .11, .050)), o, w * 1.04, .030), (tuple(on(t, low, out)), o, w * .84, .024)], HAIR, rnd.uniform(.88, 1.06))
    for s in (-1, 1):
        q = lambda x: s * x
        p.lock([((q(.290), 1.470, .150), (s, .5, .6), .05, .016), ((q(.348), 1.340, .200), (s, .1, .7), .064, .026), ((q(.354), 1.130, .228), (s, 0, .7), .064, .030), ((q(.350), .935, .240), (s, 0, .7), .058, .028)], HAIR, .97)                  # frames the face
        p.lock([((q(.270), 1.40, .318), (0, 0, 1), .054, .024), ((q(.290), 1.13, .326), (0, 0, 1), .044, .026), ((q(.294), .935, .322), (0, 0, 1), .040, .024)], HAIR, .92)
        p.lock([((q(.330), 1.440, .040), (s, .5, 0), .05, .014), ((q(.380), 1.300, .060), (s, .1, 0), .062, .020), ((q(.392), 1.150, .075), (s, 0, 0), .054, .018)], HAIR, .9)                                                      # ends above the ear
        p.lock([((q(.372), 1.330, -.030), (s, .2, -.1), .054, .020), ((q(.404), 1.150, -.095), (s, 0, -.2), .060, .028), ((q(.470), .940, -.120), (s, 0, -.3), .052, .026)], HAIR, 1.04)                                              # tucked behind it
        p.lock([((q(.195), 1.520, .200), (s, .8, .8), .060, .020), ((q(.262), 1.430, .305), (s * .6, .4, .9), .078, .026), ((q(.292), 1.265, .335), (s * .5, 0, 1), .078, .026)], HAIR, 1.02)                                                   # corner of the fringe
    for x0, x1, x2, w, low, k in ((-.120, -.205, -.212, .078, 1.262, 1), (-.045, -.068, -.070, .076, 1.276, 1.07), (.055, .122, .168, .088, 1.282, .96)):
        p.lock([((x0 * .7, 1.590, .110), (0, 1, .5), w * .5, .014), ((x0, 1.525, .245), (x0, .8, 1), w * .8, .022), (((x0 + x1) / 2, 1.445, .325), (x0, .35, 1), w * .96, .026), ((x1, 1.360, .355), (0, .08, 1), w, .027), ((x2, low, .362), (0, 0, 1), w * .96, .024)], HAIR, k)
    # ribbon: a glimpse on the crown, then from under the pin round the back
    p.strap([((x, 1.619 - 1.05 * x * x, .035), (1.6 * x, 1, 0)) for x in (-.13, -.065, 0, .065, .13)], .036, .008, 'cloth')
    p.strap([(tuple(on(t, 1.235 + .13 * sin(t), .074)), (cos(t), .1, sin(t))) for t in (pi - .42 + (pi + .84) * i / 16 for i in range(17))], .044, .010, 'cloth')
    p.letter(lying((-.372, 1.400, .195), (-.62, .22, .80), (-.22, 1, 0)), .108, .078, .018, BRASS, 'e0a05c', '6d3c22', 'd8563c', .020)

    p.part('prop'); x, y = px(cx, (695, 492))[0]; P = pic(.17); c, k = cos(.41), sin(.41); p.letter(lambda v: P((x + v[0] * c - v[1] * k, y + v[0] * k + v[1] * c, v[2])), .128, .096, .008, 'f3d6a6', 'f3d6a6', 'a87448', WAX, .038)
    return p.model({'cloth', SHIRT, SHORTS, SLEEVE})


def moss():
    """The forager: a green hood with a sprout, dark curls, a torn cape, and a basket of toadstools on the back."""
    p = Villager('Moss', '7f8f45', 41); cx = 1358
    SKIN, HAIR, INK, SHIRT, VEST, SHORTS, BELT, GLOVE = 'b06d42', '56403f', '2a1a1c', 'ead0a6', '87903f', '7c5e48', '74432f', '7f4a37'
    for s in (-1, 1): leg(p, s, SHORTS, 'c98658', .262)
    for s, side in ((-1, 'R'), (1, 'L')): arm(p, 'arm_' + side, s, SHIRT, 'e9d3b4', SKIN, GLOVE)
    p.part('body', (0, .42, 0)); torso(p, VEST, SKIN); seat(p, SHORTS); belt(p, BELT); buckle(p, .085, .568, .040, .040, .018)
    p.plate([(-.028, .61), (.050, .61), (.045, .82), (-.022, .82)], .165, SHIRT, .006, None, 1, .13)
    for y in (.76, .70, .645): p.plate(oval(.008, .008, 6), .172, '9a6a3c', .002, lambda v, y=y: (v[0] + .014, v[1] + y, v[2]), 1, .15)
    p.strap([((-.140, .86, .11), (0, .5, 1)), ((-.165, .74, .160), (0, 0, 1)), ((-.175, .60, .172), (0, 0, 1))], .026, .010, BELT); p.strap([((.06, .80, .168), (0, .2, 1)), ((.15, .70, .172), (0, 0, 1)), ((.215, .60, .160), (.4, 0, 1))], .026, .010, BELT)
    for s in (-1, 1): p.plate([(s * .13, .40), (s * .245, .40), (s * .245, .50), (s * .13, .50)][::s], .178, SHORTS, .008, None, .94, .13)
    pouch(p, (-.165, .445, .215), (-.2, 0, 1), .056, .080, .020, '7a4a38', '86543f', None, .4); t = lying((-.172, .440, .245), (-.2, 0, 1)); hoop(p, t((0, .028, 0)), (-.2, 0, 1), .017, .005, m=4); bar(p, t, (0, .014), (.004, -.036), .007, .006, BRASS, -.01); bar(p, t, (-.014, -.018), (.022, -.034), .006, .006, BRASS, -.01)
    # cape with a torn hem, basket behind it
    rnd = random.Random(2); torn = [rnd.uniform(-.05, .05) for _ in range(17)]
    def long(k, t):
        a = pi * (1.0 + t) + .40 * (1 - 2 * t); u = k / 4; n = round(t * 16); f = 1 + .05 * u * (1 if n % 2 else -1); w, d = .20 + .240 * u ** .85, .15 + .165 * u ** .9
        return (w * f * cos(a), .84 - .53 * u + (torn[n] if k == 4 else 0), d * f * sin(a) - .02 * u)
    p.drape((5, 16), long, 'cloth', .014, .84)
    cape(p, (.900, .150, .120), (.640, .430, .245), .30, 1.95, 'cloth', ragged=.035, z=.0)
    for s in (-1, 1): p.strap([((s * .235, .945, .10), (s, .9, .5)), ((s * .160, .880, .185), (s * .4, .8, 1)), ((s * .04, .795, .205), (0, .5, 1))], .052, .016, 'cloth')
    b = brooch(p, (.0, .800, .222), (0, .14, 1), .062); p.plate(oval(.047, .047, 12), .018, 'e8b04a', .004, b, 1, .01); p.plate(star(.030, .5), .026, LIGHT, .003, b, 1, .01)
    c = Vector((-.340, .50, -.405)); W, D = '8a5a3a', '6f452c'
    ring = lambda y, r: [(c.x + r * cos(2 * pi * i / 14), c.y + y, c.z + r * .86 * sin(2 * pi * i / 14)) for i in range(14)]
    p.skin(ring(-.170, .100) + ring(-.165, .115) + ring(.17, .165) + ring(.17, .140) + ring(.11, .135), 14, D)
    for j in range(6):
        y = -.140 + .058 * j; r = .118 + .050 * (y + .17) / .34; m = 10
        for i in range(m): a = 2 * pi * (i + .5 * (j % 2)) / m; t = lying((c.x + r * cos(a), c.y + y, c.z + r * .86 * sin(a)), (cos(a), -.12, sin(a))); w = pi * r / m * .95; p.plate([(-w, -.026), (w, -.026), (w, .026), (-w, .026)], .014, W, .006, t, rnd.uniform(.85, 1.08), -.01)
    for x, z, y, r, h, tilt in ((-.02, .03, .13, .155, .34, -.12), (-.105, .02, .13, .088, .16, -.25), (.085, .07, .13, .092, .20, .12)):            # toadstools
        o = Vector((c.x + x, c.y + y, c.z + z)); top = o + Vector((tilt * h, h, 0)); p.tube([tuple(o), tuple(o.lerp(top, .5) + Vector((-tilt * .03, 0, 0))), tuple(top)], r * .34, 'eadcc4', 8, (1.25, .85)); m = lambda v, k=top: (k.x + v[0] + v[1] * tilt, k.y + v[1], k.z + v[2])
        dome = [(-.18, .80), (-.22, 1.0), (.10, .98), (.45, .74), (.72, .40), (.82, .10)]; p.loft([(q * r, w * r, w * r) for q, w in dome], 'c8413a', 10, 2, m, shade=[.7, .9, 1, 1, 1, 1])
        for a, q, w in ((.3, .22, .90), (1.4, .28, .86), (2.5, .18, .92), (3.7, .25, .88), (4.9, .22, .9), (.9, .56, .60), (2.9, .58, .58), (5.2, .55, .62)): p.ball(m((w * r * cos(a), q * r, w * r * sin(a))), r * .19, 'f6e6d0', 0, (1 - .6 * abs(cos(a)) * w, .8 - .5 * q, 1 - .6 * abs(sin(a)) * w), False)

    p.part('head', (0, .89, 0)); face(p, SKIN, ('b0693f', 'b0653c', 'b06139'), INK, '4a211c', '3b2526', .018, .046, SLIM, 1.35)
    on = scalp(p, SHORT, HAIR); rnd = random.Random(6)
    for x, y, z, d, w in ((-.29, 1.38, .23, (-.5, -.35, .8), .075), (-.14, 1.41, .29, (-.15, -.3, 1), .088), (.03, 1.43, .30, (.05, -.2, 1), .080), (.17, 1.41, .28, (.3, -.25, 1), .078), (.29, 1.36, .20, (.8, -.4, .6), .072), (.335, 1.24, .18, (.9, -.7, .5), .060), (-.335, 1.25, .18, (-.7, -1, .4), .060), (-.07, 1.52, .22, (-.1, .25, 1), .075), (.10, 1.52, .22, (.2, .3, 1), .070), (.23, 1.49, .19, (.6, .3, .9), .060)):
        chunk(p, (x, y, z), d, w, w * .9, .115, HAIR, rnd.uniform(.9, 1.08), .74, sink=.06)
    # hood: a shell from the rim round the back, pointed at the top
    vs = []; n = 19
    def shell(k, i):
        z, r, up = ((.275, 1.0, 0), (.180, 1.03, .012), (-.02, 1.04, .040), (-.20, .97, .075), (-.34, .75, .095), (-.425, .06, .06))[k]; a = (i / (n - 1) - .5) * 2 * 2.52; e = 2 / 2.25; s, c = sin(a), cos(a)
        x = .435 * r * math.copysign(abs(s) ** e, s); y = 1.225 + (.318 if c > 0 else .335) * r * math.copysign(abs(c) ** e, c) + up * max(0, c) + .035 * max(0, c) ** 6; low = max(0, abs(a) - 1.9) / .62; return Vector((x * (1 - .16 * low), y, z - (.05 * low if k < 3 else 0) + (.03 * max(0, c) if k == 0 else 0)))
    rows = [[shell(k, i) for i in range(n)] for k in range(6)]; mid = Vector((0, 1.225, -.05))
    for i in range(n): vs += [tuple(r[i]) for r in rows] + [tuple(v + Vector((mid.x - v.x, mid.y - v.y, (mid.z - v.z) * (k < 3))).normalized() * .030) for k, v in reversed(list(enumerate(r[i] for r in rows)))]
    p.skin(vs, 12, 'cloth'); p.block([(.90, .24, .13, 0, -.16), (1.00, .34, .20, 0, -.19), (1.22, .33, .225, 0, -.175), (1.36, .24, .18, 0, -.18)], 'cloth', .1, 3, lip=.02)
    p.tube([(-.05, 1.54, -.06), (-.070, 1.63, -.05), (-.085, 1.675, -.04)], .021, '8fae3c', 6, (1.2, .8)); p.leaf((-.085, 1.665, -.04), (-.300, 1.655, .02), .062, 'a3c044'); p.leaf((-.085, 1.665, -.04), (.065, 1.765, .01), .054, 'a3c044')
    return p.model({'cloth', SHIRT, VEST, SHORTS})


def bea():
    """The aviator: a purple cap with fur flaps and goggles, a long braid, a cream scarf, and a wing to try out."""
    p = Villager('Bea', '80527f', 51); cx = 415
    SKIN, HAIR, INK, COAT, CUFF, TROUSERS, BELT, FUR, SCARF = 'c17a50', '54393f', '2a1a1c', '70493a', 'd9c0a2', '745f75', '8a5535', 'e6d0ae', 'f8e2b8'
    for s in (-1, 1): leg(p, s, TROUSERS, '3f3d50', .225, puff=1)
    arm(p, 'arm_R', -1, COAT, CUFF, SKIN, 'cf8a58'); arm(p, 'arm_L', 1, COAT, CUFF, SKIN, 'cf8a58'); arm(p, 'hold_L', 1, COAT, CUFF, SKIN, 'cf8a58', H=spot(cx, 675, 665, .10))
    p.part('body', (0, .42, 0)); torso(p, COAT, SKIN); p.block([(.40, .262, .1555), (.47, .254, .162), (.56, .240, .160)], TROUSERS, .055, lip=.003); p.block([(.50, .262, .176), (.555, .250, .172), (.66, .236, .162)], COAT, .07, lip=.008); belt(p, BELT, .577, .030, .004); buckle(p, .095, .577, .026, .026, .013, .194)
    p.seam([(.03, .83), (.03, .62)], '4a2d25', .9, .003)
    for y in (.75, .69): p.plate(oval(.010, .010, 7), .172, BRASS, .002, lambda v, y=y: (v[0] + .065, v[1] + y, v[2]), 1, .14)
    cape(p, (.60, .235, .165), (.40, .285, .235), 3.0, 2.9, COAT, cols=12, z=-.01, shade=.9)
    pouch(p, (-.195, .470, .235), (-.32, 0, 1), .078, .088, .036, '8a5535', '7a4a34'); tab(p, -.20, .585, '7a4a34', .19, .030, .05)
    # scarf: two thick rounds and two tails
    scarf(p, SCARF, ((.850, .222, .188, .052, 1), (.922, .190, .168, .048, .96)), .024)
    p.strap([((.115, .87, .205), (0, .3, 1)), ((.125, .75, .222), (0, 0, 1)), ((.135, .60, .222), (0, 0, 1)), ((.150, .475, .232), (0, 0, 1))], .060, .016, SCARF); p.strap([((-.085, .85, .205), (0, .3, 1)), ((-.090, .77, .190), (0, 0, 1)), ((-.090, .695, .194), (0, 0, 1))], .040, .013, SCARF, .95)
    for i in range(5): x = .106 + .022 * i; p.block([(.435, .009, .010, x, .234), (.485, .010, .012, x, .232)], SCARF, .003, 1, lip=.002, shade=.92)

    p.part('head', (0, .89, 0)); face(p, SKIN, ('c4744b', 'c57047', 'c76b43'), INK, '4a211c', HAIR, .010, .030, .96)
    scalp(p, SHORT, HAIR)
    for s in (-1, 1):
        q = lambda x: s * x; f = lambda *pts: [(q(x), y) for x, y in pts][::s]
        p.plate(f((.0, 1.415), (.10, 1.44), (.22, 1.44), (.200, 1.262), (.115, 1.305), (.045, 1.360)), .376, HAIR, .016, None, .96, .28)
        for j, (x, y, z, w) in enumerate(((.285, 1.32, .30, .062), (.315, 1.20, .29, .066), (.290, 1.09, .30, .064), (.320, .985, .27, .058))): chunk(p, (q(x), y + .05, z), (q(.18 if j % 2 else -.08), -1, .18), w, w * .85, .125, HAIR, .92 + .05 * j, .72)
        # flap with fur round it
        t = lying((q(.430), 1.105, .010), (q(1), .30, .50), (q(-.34), 1, 0)); g = lambda v, t=t: t((v[0] * s * 1.20, v[1], v[2]))
        o = [(-.100, .26), (.110, .26), (.125, .05), (.115, -.090), (.070, -.135), (-.090, -.135), (-.120, -.09), (-.115, .05)]; p.plate([(x * .86, y * .9 + .02) for x, y in o][::s], .040, 'cloth', .012, g, .97, -.05); p.plate(o[::s], .022, FUR, .008, g, .85, -.05)
        for (x, y), m in zip(((.118, .165), (.125, .085), (.124, .0), (.110, -.080), (.055, -.128), (-.02, -.135), (-.090, -.118), (-.118, -.04), (-.116, .05), (-.11, .135)), range(10)): p.block([(y - .046, .036, .046), (y + .046, .036, .046)], FUR, .014, 1, lip=.010, turn=lambda v, g=g, x=x: g((v[0] + x, v[1], v[2] + .014)), shade=.95 + .05 * (m % 2))
    # cap over the crown
    top = [(1.335, .392, .352, -.008), (1.42, .395, .358, -.006), (1.505, .350, .325, -.01), (1.575, .245, .235, -.01), (1.612, .10, .095, -.01)]
    on = scalp(p, top, 'cloth', 14, 2.7, [.9, 1, 1, 1, 1]); around(p, on, lambda t: 1.338, lambda t: 1.372, .014, 'cloth', 14, shade=.8)
    for a in (.0, pi / 2, pi, 1.5 * pi): p.tube([tuple(on(a, y, .002)) for y in (1.36, 1.42, 1.505, 1.575, 1.61)], .006, 'cloth', 4); p.now['ao'][-22:] = [.62] * 22
    around(p, on, lambda t: 1.395 + .035 * sin(t), lambda t: 1.455 + .035 * sin(t), .020, '5f3f35', 14)
    for s in (-1, 1): p.strap([(tuple(on(pi / 2 - s * a, 1.425 + .035 * sin(pi / 2 - s * a), .014)), (s * cos(a - pi / 2), 0, sin(pi / 2 - a))) for a in (1.35, 1.6, 1.85)], .036, .010, 'a8703c')
    goggles(p, (0, 1.476, .352), (.16, .40, 1), lens='6f6478', pad=None, shine=('b5abc0', '8b7f96'), bridge='5f3f35', r=.94)
    # the braid, tied with a purple band
    for i, (x, y, z, r) in enumerate(((-.250, .985, -.250, .098), (-.335, .925, -.275, .092), (-.420, .880, -.290, .086), (-.495, .850, -.295, .072))): p.ball((x, y, z), r, HAIR, .08, (1.05, .92, 1), True)
    p.block([(-.028, .046, .046), (.028, .046, .046)], 'a77bb0', .02, turn=along((-.553, .822, -.300), (-.60, .80, -.305)), lip=.008)
    for d in ((-.8, .75, .1), (-1, .05, .3), (-.75, -.75, .2), (-.3, -1, -.1)): chunk(p, (-.590, .808, -.303), d, .040, .040, .115, HAIR, 1, .85)

    # the wing: three ribs, two skins, a handle
    P = pic(.19); p.part('prop'); X = lambda *a: px(cx, *a); W = 'a8693a'; D = '7d4a2c'
    p.plate(X((735, 460), (560, 580), (690, 606), (795, 612)), .010, 'eed7ab', .003, P, 1, -.004)
    p.plate(X((738, 458), (795, 612), (835, 560), (862, 572), (905, 545), (932, 552), (990, 530)), .008, 'f3dfb6', .003, P, 1, -.004)
    for a, b, r in (((735, 452), (545, 580), .015), ((735, 452), (993, 533), .015), ((735, 455), (668, 610), .014), ((735, 455), (795, 615), .014), ((545, 580), (795, 616), .014)): u, v = X(a, b); p.tube([P((*u, .012)), P((*v, .012))], r, W, 6)
    for a in ((735, 452), (700, 612)): u = X(a)[0]; t = lambda v, u=u: P((u[0] + v[0], u[1] + v[1], v[2] + .012)); p.block([(-.028, .030, .026), (.028, .030, .026)], D, .012, 1, lip=.008, turn=t)
    u, v = X((700, 600), (628, 722)); p.tube([P((*u, -.03)), P((*v, -.09))], .021, D, 7)
    return p.model({'cloth', COAT, CUFF, TROUSERS})


def sol():
    """The blacksmith: a cloud of pale curls, a red leather apron with an anvil, long gloves, a riveted hammer."""
    p = Villager('Sol', 'b74a33', 61); cx = 1298
    SKIN, HAIR, INK, SHIRT, CUFF, DARK, GLOVE = '7e4a35', 'e9cfb2', '1f1416', '504c57', 'dbc8ac', '57403a', '684a3d'
    for s in (-1, 1): leg(p, s, DARK, DARK, .245)
    arm(p, 'arm_R', -1, SHIRT, CUFF, SKIN, GLOVE); arm(p, 'arm_L', 1, SHIRT, CUFF, SKIN, GLOVE); arm(p, 'hold_L', 1, SHIRT, CUFF, SKIN, '7a4b39', H=spot(cx, 1535, 598, .13), E=spot(cx, 1458, 610, -.02))
    p.part('body', (0, .42, 0)); torso(p, SHIRT, SKIN, 0, 'f2d3a4'); seat(p, DARK, False)
    bib(p, 'cloth', .93); apron(p, ((.62, .262, .190), (.45, .292, .212), (.252, .330, .236)), 'cloth', 2.75, 12)
    p.block([(.575, .268, .196), (.632, .264, .193)], 'cloth', .085, 3, lip=.008, shade=.74)
    p.plate([(-.072, .665), (.072, .665), (.072, .745), (-.072, .745)], .190, 'cloth', .003, None, .95, .18); p.seam([(-.070, .745), (-.072, .680), (-.060, .665), (.060, .665), (.072, .680), (.070, .745), (-.070, .745)], shade=.42)
    P = lambda x, y, up=(0, 1, 0): cling(p, cx, x, y, up)
    t = P(1367, 735); p.plate([(-.128, -.088), (.128, -.088), (.132, .080), (-.132, .080)], .014, 'cloth', .006, t, .86, -.02)
    for o in ([(-30, -34), (30, -34), (26, -22), (-26, -22)], [(-13, -24), (13, -24), (17, 8), (-17, 8)], [(-26, 4), (30, 4), (46, 34), (-32, 34)], [(-34, 22), (-30, 10), (-30, 34), (-56, 34)]): p.plate([(x * .0017, y * .0017) for x, y in o], .026, BRASS, .005, t, 1, .01)
    for x, y in ((-.112, -.070), (.112, -.070), (-.112, .062), (.112, .062)): p.ball(t((x, y, .016)), .008, 'd98f3a', 0, fine=False)
    t = P(1357, 668); bar(p, t, (-.115, 0), (.115, .004), .010, .030, BRASS, .012); [p.plate([(x + u, v) for u, v in oval(.016, .024, 6)], .032, BRASS, .006, t, 1, -.01) for x in (-.115, .115)]
    c = Vector((-.215, .588, .205)); d = (-.30, 0, 1); p.frame(tuple(c), d, .026, .032, .021, .016, BRASS, r=.5)
    for a, b, w in (((-.250, .550, .240), (-.330, .305, .250), .024), ((-.225, .545, .252), (-.262, .290, .268), .024)): ribbon(p, [a, tuple(Vector(a).lerp(Vector(b), .5)), b], w, 'cdb595', .010, out=(-.35, 0, 1))

    p.part('head', (0, .89, 0)); face(p, SKIN, ('7f4934', '804833', '814732'), INK, '2c1412', '3a2420', .030, .040, SLIM, 1.5)
    on = scalp(p, SHORT, HAIR); rnd = random.Random(8); crop(p, on, HAIR, rnd, ((.985, 11), (1.10, 11), (1.215, 11), (1.32, 11), (1.425, 11), (1.51, 7), (1.56, 3)), size=.080, out=.112, droop=.10, tip=.84, wild=.28)
    for x, y in ((-.235, 1.375), (-.14, 1.43), (.02, 1.45), (.15, 1.43), (.24, 1.36)): chunk(p, (x, y + .03, .295), (x * .8, -.05, .9), .070, .066, .085, HAIR, rnd.uniform(.94, 1.06), .82, sink=.07)

    p.part('prop'); X = pic(.17); (hx, hy), = px(cx, (1608, 385)); c, k = cos(-.33), sin(-.33); t = lambda v: X((hx + v[0] * c - v[1] * k, hy + v[0] * k + v[1] * c, v[2]))
    a, b = px(cx, (1588, 433), (1506, 688)); p.block([(0, .030, .028), (.10, .034, .032), (.42, .030, .028)], '7a4d38', .012, 1, turn=along(X((*a, 0)), X((*b, -.03)))); p.block([(0, .046, .042), (.065, .044, .040)], '6a4231', .014, 1, turn=along(X((*a, 0)), X((*b, -.03))))
    side = lambda v: t((v[1], v[0], v[2])); p.block([(-.165, .082, .078), (.165, .082, .078)], '8a6c52', .022, 2, lip=.018, turn=side); p.plate([(-.055, -.055), (.055, -.055), (.055, .055), (-.055, .055)], .012, BRASS, .005, lambda v: t((.165 + v[2], v[1], v[0])), 1, -.01)
    p.block([(.0, .055, .016), (.018, .048, .012)], '6a4231', .006, 1, turn=lambda v: t((v[0], v[1] + .082, v[2])))
    for x, y in ((-.115, .045), (-.115, -.045), (.075, .045), (.075, -.045)): p.ball(t((x, y, .080)), .014, LIGHT, 0, fine=False)
    return p.model({'cloth', SHIRT, CUFF, DARK})


def wren():
    """The gardener: copper waves and a long braid under a wide straw hat with daisies, a green dress, a brass watering can."""
    p = Villager('Wren', '8ea06c', 71); cx = 421
    SKIN, HAIR, INK, SHIRT, BELT, STRAW, EDGE, LEAF = 'f3b58e', 'c4623a', '2a1a1c', 'f0dcb8', '7a4c34', 'e0b466', 'cf9f52', '5f7a3f'
    for s in (-1, 1): leg(p, s, None, 'e9d6b6', boots=('low', '7a4a38', '8a5645', '69402f', 'b5793f'))
    arm(p, 'arm_R', -1, SHIRT, SHIRT, SKIN, SKIN, puff=1); arm(p, 'arm_L', 1, SHIRT, SHIRT, SKIN, SKIN, puff=1); arm(p, 'hold_L', 1, SHIRT, SHIRT, SKIN, SKIN, H=spot(cx, 642, 605, .06), puff=1)
    p.part('body', (0, .42, 0)); torso(p, SHIRT, SKIN, 0, SHIRT)
    skirt(p, ((.60, .238, .172), (.48, .285, .212), (.30, .352, .270), (.135, .402, .318)), 'cloth', 15, .035)
    p.block([(.55, .240, .168), (.65, .232, .164), (.70, .220, .156)], 'cloth', .075, 3, lip=.006); p.plate([(-.150, .60), (.150, .60), (.128, .775), (-.128, .775)], .178, 'cloth', .010, None, 1, .10); p.seam([(0, .775), (0, .62)], shade=.6)
    p.plate([(-.150, .60), (.150, .60), (.128, .775), (-.128, .775)], .178, 'cloth', .010, lambda v: (v[0], v[1], -v[2]), 1, .10)
    for y in (.74, .69): p.plate(oval(.008, .010, 6), .186, BRASS, .002, lambda v, y=y: (v[0] + .012, v[1] + y, v[2]), 1, .17)
    for s in (-1, 1):
        q = lambda x: s * x; p.strap([((q(.108), .600, .182), (0, 0, 1)), ((q(.110), .760, .188), (0, 0, 1)), ((q(.112), .815, .178), (0, .35, 1)), ((q(.112), .868, .128), (0, 1, .8)), ((q(.110), .897, .06), (0, 1, .2)), ((q(.105), .899, -.02), (0, 1, -.1)), ((q(.095), .868, -.108), (0, 1, -.9)), ((q(.085), .80, -.166), (0, .3, -1)), ((q(.08), .62, -.182), (0, 0, -1))], .025, .010, '7d5a3c')
        p.plate(oval(.021, .021, 8), .014, BRASS, .005, lying((q(.110), .752, .196), (0, 0, 1)))
    belt(p, BELT, .590, .030, -.010); p.frame((-.108, .590, .186), (0, 0, 1), .018, .026, .010, .010, '9a6238')
    P = lambda x, y, up=(0, 1, 0): cling(p, cx, x, y, up)
    F = pic(.262); g = lambda *a: px(cx, *a); G = tuple(Vector(F((0, 0, 1))) - Vector(F((0, 0, 0))))          # scissors on a hook
    for a in ((430, 682), (483, 682)): hoop(p, F((*g(a)[0], 0)), G, .038, .011, m=5)
    bar(p, F, *g((440, 708), (462, 752)), .010, .012, BRASS, -.010); bar(p, F, *g((474, 708), (446, 752)), .010, .016, BRASS, -.006); bar(p, F, *g((458, 612), (458, 668)), .010, .010, BRASS, -.012); p.plate(g((432, 752), (468, 746), (466, 800), (442, 818), (420, 800)), .018, '6a3f30', .006, F, 1, -.014)
    for x, y in ((290, 838), (476, 866), (600, 854)): blossom(p, P(x, y), (0, 0), .050, .012, back=-.01)
    for (x0, y0), (x1, y1) in (((325, 852), (362, 858)), ((362, 858), (425, 868)), ((515, 872), (560, 868)), ((222, 812), (238, 845)), ((208, 836), (246, 822))): t = P((x0 + x1) / 2, (y0 + y1) / 2); w = math.dist((x0, y0), (x1, y1)) * .00085; k = math.atan2(y0 - y1, x1 - x0); bar(p, t, (-w * cos(k), -w * sin(k)), (w * cos(k), w * sin(k)), .006, .007, 'c9a544', -.01)
    for x, y in ((384, 838), (376, 884), (548, 846), (540, 888)): p.plate(oval(.014, .017, 6), .009, 'd9b04a', .003, P(x, y), 1, -.01)

    p.part('head', (0, .89, 0)); face(p, SKIN, ('f1aa82', 'efa47b', 'ee9e74'), INK, '7a2f28', 'b4532f', .016, .040, .97); freckles(p, 'cf8458', .016)
    on = scalp(p, [(.900, .340, .200, -.140), *SHORT[2:5], (1.41, .318, .318, -.006), (1.46, .24, .25, -.01)], HAIR)
    for i in range(7): t = pi + .25 + (pi - .5) * i / 6; curl(p, [tuple(on(t, 1.30, .0)), tuple(on(t, 1.12, .035)), tuple(on(t + .06, .98, .045)), tuple(on(t - .04, .87, .060))], .078, HAIR, .05, (1.02, .92) if i % 2 else (.94, 1.03))
    for s in (-1, 1):
        q = lambda x: s * x; f = lambda *pts: [(q(x), y) for x, y in pts][::s]
        p.plate(f((.0, 1.425), (.10, 1.455), (.24, 1.44), (.235, 1.270), (.150, 1.300), (.060, 1.365)), .378, HAIR, .018, None, 1, .27)
        curl(p, [(q(.235), 1.40, .315), (q(.300), 1.270, .315), (q(.285), 1.130, .325), (q(.330), 1.010, .315), (q(.300), .925, .320), (q(.262), .905, .325)], .070, HAIR, .050)
        curl(p, [(q(.300), 1.36, .18), (q(.365), 1.24, .19), (q(.350), 1.10, .20)], .070, HAIR, .055, (.92, 1)); curl(p, [(q(.340), 1.32, .0), (q(.385), 1.20, -.06), (q(.400), 1.05, -.09), (q(.380), .92, -.10)], .074, HAIR, .06, (1.03, .92))
    B = lambda x, y, d=-.11: spot(cx, x - 26, y, d)
    for x, y, r, d in ((250, 440, .096, -.05), (190, 468, .092, -.08), (236, 525, .092, -.06), (158, 580, .092, -.08), (208, 618, .084, -.06)): p.ball(B(x, y, d), r, HAIR, .07, (1.08, .98, .95), True); p.now['ao'][-42:] = [1.04 if x > 200 else .92] * 42
    p.block([(-.004, .044, .044), (.050, .046, .046)], 'e0a53c', .02, turn=along(B(165, 655), B(142, 695)), lip=.008)
    for x, y, k in ((60, 655, 1), (45, 735, .9), (100, 780, 1.03), (185, 745, .92)): o = Vector(B(140, 700)); chunk(p, o, Vector(B(x, y)) - o, .044, .044, math.dist(o, B(x, y)), HAIR, k, .95)
    lean = lambda v: (v[0], v[1] + .22 * v[0] + .34 * v[2] + .015, v[2] - .02); chip = lambda k, t, i: (0, 1.025 if i % 3 else .97)
    crown = [(1.375, .385, .370), (1.50, .372, .358), (1.595, .320, .308), (1.640, .22, .21), (1.650, .07, .07)]; p.loft(crown, STRAW, 18, 2.1, lean, shade=[.8, 1, 1, 1, 1]); p.loft([(1.382, .398, .383), (1.462, .388, .373)], BELT, 18, 2.1, lean)
    p.loft([(1.352, .36, .345), (1.335, .640, .610), (1.372, .650, .620), (1.392, .38, .365)], STRAW, 36, 2.0, lean, lambda k, t, i: ((.0, 1) if k in (0, 3) else (.006 * (i % 2), 1.02 if i % 4 else .955)), shade=[.62, .80, 1, 1])
    for r, y in ((.47, 1.3895), (.56, 1.382)): p.skin([lean(((r + e) * cos(a), y + h, (r + e) * .955 * sin(a))) for a in (2 * pi * i / 36 for i in range(36)) for e, h in ((-.005, -.004), (0, .003), (.005, -.004))], 3, EDGE, closed=True, shade=.8)
    for r, y in ((.45, 1.342), (.54, 1.337)): p.skin([lean(((r + e) * cos(a), y + h, (r + e) * .955 * sin(a))) for a in (2 * pi * i / 36 for i in range(36)) for e, h in ((-.005, .004), (0, -.005), (.005, .004))], 3, EDGE, closed=True, shade=.6)
    F = pic(.40)
    for a, b, w in (((215, 140), (105, 80), .055), ((230, 120), (208, 45), .040), ((290, 115), (375, 78), .042), ((200, 190), (105, 198), .042), ((290, 130), (350, 140), .036), ((262, 140), (268, 188), .034)): u, v = g(a, b); p.leaf(F((*u, -.02)), F((*v, .0)), w, LEAF)
    blossom(p, F, g((265, 95))[0], .092, .035, back=-.05); blossom(p, F, g((205, 165))[0], .070, .050, back=-.05)

    p.part('prop'); D = .13; F = pic(D); M = '9f7c42'; (mx, _), = g((712, 0)); at = lambda y: g((0, y))[0][1]; T = lambda v: F((mx + v[0], v[1], v[2]))
    rod(p, T((0, at(842), 0)), T((0, at(638), 0)), ((0, .160), (.02, .168), (.10, .168), (.12, .160), (.90, .146), (.91, .156), (1.0, .156), (1.001, .138), (.93, .134)), M, 16)
    pts = [F((*u, 0)) for u in g((632, 655), (640, 600), (668, 556), (710, 540), (752, 560), (776, 600), (780, 640))]; p.tube(pts, .021, 'b08a48', 8); p.tube([F((*u, 0)) for u in g((628, 660), (606, 690), (608, 750), (632, 780))], .016, 'b08a48', 7)
    a, b, c = (F((*u, 0)) for u in g((786, 780), (868, 668), (896, 632))); rod(p, a, b, ((0, .050), (1, .030)), M, 10); rod(p, b, c, ((0, .034), (.3, .036), (.8, .066), (1, .066)), 'b08a48', 10)
    blossom(p, lambda v: F((v[0], v[1], v[2])), g((714, 742))[0], .068, .176, back=.14)
    return p.model({'cloth', SHIRT})


def kit():
    """The sailor: a blue beret with an anchor badge, black hair, a striped shirt and neckerchief, a coil of rope, a spyglass."""
    p = Villager('Kit', '4660ab', 81); cx = 1254
    SKIN, HAIR, INK, NAVY, CREAM, SHORTS, LEATHER = 'efb287', '3f383d', '241a1c', '424d7d', 'eed9b2', '47455f', '55423f'
    for s in (-1, 1): leg(p, s, SHORTS, '4a4048', .222)
    H = spot(cx, 1492, 592, .13)
    for part, s, h in (('arm_R', -1, None), ('arm_L', 1, None), ('hold_L', 1, H)): arm(p, part, s, NAVY, 'e9d5b6', SKIN, SKIN, H=h, stripes=(NAVY, CREAM))
    p.part('body', (0, .42, 0)); torso(p, NAVY, SKIN); seat(p, SHORTS)
    for i in range(3): y = .800 - .098 * i; p.block([(y - .046, .2265, .1525 - .001 * i), (y, .2265, .1515)], CREAM, .08, lip=.002)
    p.block([(.505, .262, .184), (.560, .252, .176)], CREAM, .08, 3, lip=.007); p.block([(.555, .246, .170), (.60, .236, .162)], NAVY, .08, 3, lip=.003)
    # neckerchief
    neckerchief(p)
    p.strap([((-.150, .860, .100), (0, .8, 1)), ((-.176, .760, .160), (0, 0, 1)), ((-.190, .590, .190), (0, 0, 1))], .025, .010, LEATHER); p.strap([((-.150, .860, -.100), (0, .8, -1)), ((-.176, .700, -.160), (0, 0, -1)), ((-.23, .55, -.12), (-.6, 0, -1))], .025, .010, LEATHER)
    d = Vector((-.25, 0, 1)).normalized(); c = Vector((-.205, .455, .225)); pouch(p, c, d, .088, .115, .042, LEATHER, '62504c', None)
    t = lying(c + d * .045, d); bar(p, t, (-.075, .02), (.020, .038), .012, .026, BRASS); bar(p, t, (.030, .010), (.042, .125), .014, .028, BRASS); hoop(p, t((-.078, .015, .018)), d, .022, .008, m=5)

    p.part('head', (0, .89, 0)); face(p, SKIN, ('eda87d', 'eba277', 'ea9c71'), INK, '5e2a22', HAIR, .022, .026, SLIM, 1.1)
    p.plate([(-.262, 1.350), (.262, 1.350), (.262, 1.450), (-.262, 1.450)], .352, HAIR, .010, None, .95, .20); on = scalp(p, SHORT, HAIR); rnd = random.Random(12); crop(p, on, HAIR, rnd, ((.985, 12), (1.09, 12), (1.19, 11), (1.28, 11)), size=.080, out=.070, droop=.85, tip=.45, wild=.2)
    for (x, y, z), d, w, L in (((-.215, 1.395, .285), (-.10, -1, .22), .070, .20), ((-.085, 1.415, .305), (-.25, -.9, .35), .058, .12), ((.045, 1.42, .305), (.05, -1, .22), .076, .235), ((-.02, 1.43, .30), (0, -.7, .6), .06, .075), ((.165, 1.41, .290), (.55, -.8, .35), .070, .17), ((.255, 1.38, .24), (.9, -.55, .3), .062, .20), ((-.290, 1.36, .20), (-.35, -1, .15), .066, .22), ((.300, 1.33, .17), (.55, -.9, .1), .060, .19), ((-.10, 1.33, -.31), (-.1, -.8, -.4), .07, .14)): chunk(p, (x, y, z), d, w, w * .72, L, HAIR, rnd.uniform(.92, 1.08), .42)
    lean = lambda v: (v[0], v[1] + .13 * v[0] + .15 * v[2], v[2]); p.loft([(1.350, .372, .352), (1.360, .388, .366), (1.415, .392, .370), (1.425, .372, .352)], '333c66', 18, 2.3, lean)
    p.loft([(1.405, .372, .352), (1.430, .450, .430, -.02, -.02), (1.500, .478, .455, -.03, -.03), (1.565, .420, .400, -.03, -.02), (1.612, .255, .245, -.02, -.01), (1.622, .07, .07, -.02, 0)], 'cloth', 12, 2.1, lean, shade=[.7, .85, 1, 1, 1, 1])
    b = lying((.225, 1.500, .400), (.42, .20, 1), (-.12, 1, 0)); p.plate(oval(.088, .098, 14), .022, '3a3038', .008, b, 1, -.07); hoop(p, b((0, 0, .018)), Vector(b((0, 0, 1))) - Vector(b((0, 0, 0))), .083, .009, '51444c', 14, 5); anchor(p, b, (0, 0), .066, .036, BRASS, .015)
    for (x, y), (u, v), w in (((1025, 285), (922, 318), .026), ((1025, 290), (935, 415), .030), ((1030, 295), (985, 440), .028)): a, e = Vector(spot(cx, x, y, -.20)), Vector(spot(cx, u, v, -.26)); p.strap([(tuple(a), (-.4, 0, 1)), (tuple(a.lerp(e, .5) + Vector((0, .018, .02))), (-.3, 0, 1)), (tuple(e), (-.5, 0, 1))], w, .008, 'cloth', .95)
    p.ball(spot(cx, 1024, 285, -.19), .034, 'cloth', 0, fine=False)

    p.part('prop'); a, e = Vector(spot(cx, 1418, 432, .20)), Vector(spot(cx, 1645, 642, .30)); L = (e - a).length; W = '6d4840'
    rod(p, a, a.lerp(e, .16), ((0, .036), (.05, .046), (.9, .046), (1, .040)), BRASS); rod(p, a.lerp(e, .12), a.lerp(e, .28), ((0, .040), (1, .042)), W); rod(p, a.lerp(e, .24), a.lerp(e, .34), ((0, .046), (.1, .058), (.9, .058), (1, .05)), BRASS)
    rod(p, a.lerp(e, .32), a.lerp(e, .50), ((0, .052), (1, .054)), W); rod(p, a.lerp(e, .46), a.lerp(e, .57), ((0, .058), (.1, .072), (.9, .072), (1, .062)), BRASS); rod(p, a.lerp(e, .54), a.lerp(e, .90), ((0, .066), (1, .078)), W); rod(p, a.lerp(e, .84), e, ((0, .080), (.08, .100), (.92, .100), (1, .094), (1.001, .078), (.80, .076)), BRASS, 16); rod(p, a.lerp(e, .90), a.lerp(e, .975), ((0, .070), (1, .077)), '6f7480', 16)
    C = pic(.22); (x, y), = px(cx, (1072, 752)); rope(p, [C((x + .112 * sin(i * pi / 8) * (1 + .05 * (i // 16)), y + .118 * cos(i * pi / 8), .022 * (i / 16 - .8))) for i in range(33)], .022, 'c79a5e')
    return p.model({'cloth', CREAM, NAVY, SHORTS})


def zuri():
    """The lantern keeper: pale locks tied up high, a night-blue cape full of stars, a cream skirt, a lantern with a moon."""
    p = Villager('Zuri', '4b4570', 91); cx = 415
    SKIN, HAIR, INK, CREAM, NIGHT, BELT, GOLD = '7c4735', 'ece0d0', '1f1416', 'ecd8b0', '4b4570', '74432f', 'edb13e'
    for s in (-1, 1): leg(p, s, None, 'e6d3b0')
    arm(p, 'arm_R', -1, CREAM, CREAM, SKIN, SKIN); arm(p, 'arm_L', 1, CREAM, CREAM, SKIN, SKIN); arm(p, 'hold_L', 1, CREAM, CREAM, SKIN, SKIN, H=spot(cx, 712, 488, .06), E=spot(cx, 618, 572, .02))
    p.part('body', (0, .42, 0)); torso(p, 'cloth', SKIN)
    skirt(p, ((.60, .238, .172), (.48, .270, .205), (.245, .335, .268)), CREAM, 18, .035, panel=lambda i, k: 'cloth' if i in (3, 4, 7, 8) else None)
    belt(p, BELT, .590, .036, -.004); buckle(p, .060, .590, .040, .040, .018, .188)
    p.seam([(0, .84), (0, .64)], shade=.6); [p.plate(oval(.008, .008, 6), .168, 'd9a04a', .002, lambda v, y=y: (v[0] + .012, v[1] + y, v[2]), 1, .14) for y in (.78, .72, .66)]
    pouch(p, (-.165, .535, .222), (-.3, 0, 1), .075, .070, .030, '7d4a34', '6d3f2d'); tab(p, .175, .575, '7d4a34', .17, .032, .055)
    for x, y in ((502, 795), (590, 790)): t = cling(p, cx, x, y); bar(p, t, (0, -.045), (0, .045), .006, .008, GOLD, -.01); bar(p, t, (-.03, 0), (.03, 0), .006, .008, GOLD, -.01)
    # the cape blows out on the right
    def at(k, t):
        u = k / 5; a0 = .5 * pi + .12 + .72 * u; a1 = 2.5 * pi - .12 - 1.50 * u ** .7; a = a0 + (a1 - a0) * t; n = round(t * 20); right = max(0, -cos(a)); left = max(0, cos(a)); f = 1 + .035 * u * (1 if n % 2 else -1)
        w = .135 + (.300 + .245 * right) * u ** .85; d = .115 + .275 * u ** .85
        return (w * f * cos(a), .900 - (.62 - .10 * right ** 2) * u ** 1.1, d * f * sin(a) + .010 - .03 * u)
    first = len(p.now['v']); p.drape((6, 20), at, 'cloth', .016)
    for e in (.030, .970):
        pts = [Vector(at(k, e)) for k in (0, 1, 2, 3, 4, 4.93)]; mid = [Vector((0, v.y, -.02)) for v in pts]; pts = [v + (v - m).normalized() * .010 for v, m in zip(pts, mid)]
        for a, b in zip(pts, pts[1:]): [p.tube([tuple(a.lerp(b, u)), tuple(a.lerp(b, u + .32))], .0065, GOLD, 4) for u in (.08, .58)]
    for i in range(36):
        a, b = (Vector(at(4.72, .03 + .94 * (i + e) / 36)) for e in (.15, .72)); p.tube([tuple(v + Vector((v.x, 0, v.z + .02)).normalized() * .010) for v in (a, b)], .0065, GOLD, 4)
    for x, y, r in ((396, 478, .026), (368, 530, .028), (298, 562, .032), (236, 616, .030), (180, 680, .055), (452, 466, .016)): t = cling(p, cx, x, y, (.2, 1, 0)); p.plate(star(r), .009, GOLD, .003, t, 1, -.012)
    for a, k, r in ((.36, 2.2, .030), (.44, 3.4, .040), (.52, 2.0, .026), (.60, 3.6, .044), (.68, 2.6, .030), (.78, 3.5, .034), (.40, 4.2, .024), (.70, 4.3, .024)):
        v = Vector(at(k, a)); o = Vector((v.x, 0, v.z + .02)).normalized(); p.plate(star(r), .012, GOLD, .003, lying(v + o * .002, o + Vector((0, .35, 0))), 1, -.012)
    p.block([(.868, .168, .142, 0, .004), (.905, .165, .138), (.935, .118, .104, 0, -.006)], 'cloth', .08, 3, lip=.012, shade=.94); b = brooch(p, (.035, .862, .175), (.05, .35, 1), .046); p.plate(oval(.033, .033, 10), .024, LIGHT, .006, b, 1, .01)

    p.part('head', (0, .89, 0)); face(p, SKIN, ('80432f', '82412c', '844029'), INK, '2c1412', '3a2420', .024, .030, .95)
    on = scalp(p, SHORT, HAIR); L = lambda *a: [spot(cx, x, y + 34, d) for x, y, d in a]
    knot = Vector((-.165, 1.520, -.150))
    for i in range(12):                                                     # combed up from all round to the knot
        t = 2 * pi * (i + .5) / 12; y = 1.40 if sin(t) > .5 else 1.12 if abs(cos(t)) < .8 else 1.24; a, b = on(t, y, .012), on(t, (y + 1.50) / 2, .040); e = knot.lerp(Vector((a.x, 1.50, a.z)), .30); pts = [a, b, on(t, 1.500, .030), Vector((e.x, 1.575, e.z)), knot]; beads(p, [tuple(v) for v in pts], .060, HAIR, (1, .94) if i % 2 else (.95, 1.03))
    for s in (-1, 1):
        q = lambda x: s * x; beads(p, [(q(.03), 1.50, .285), (q(.150), 1.455, .335), (q(.255), 1.365, .335), (q(.300), 1.235, .330), (q(.306), 1.105, .328), (q(.306), .985 if s < 0 else 1.02, .326)], .050, HAIR); beads(p, [(q(.200), 1.46, .24), (q(.310), 1.36, .245), (q(.355), 1.23, .235), (q(.365), 1.12, .230)], .048, HAIR, (.94, 1.02))
    beads(p, [(.335, 1.13, .28), (.345, 1.02, .29), (.345, .935, .29)], .036, HAIR); hoop(p, (.345, 1.035, .29), (0, 1, 0), .034, .008, GOLD, 10, 4); hoop(p, (-.322, 1.35, .245), (-.55, .9, 0), .050, .011, GOLD, 10, 4)
    p.block([(-.030, .098, .098), (.030, .092, .092)], '8a5236', .05, 3, turn=along(knot, knot + Vector((-.55, .75, -.25))), lip=.012)
    for pts in (((300, 70, -.2), (240, 28, -.2), (170, 30, -.22), (112, 72, -.24)), ((290, 85, -.15), (200, 65, -.14), (110, 100, -.15), (75, 160, -.16)), ((285, 105, -.10), (195, 110, -.08), (130, 165, -.08), (108, 235, -.08), (103, 300, -.08)), ((290, 115, -.12), (230, 150, -.06), (195, 225, -.05), (183, 312, -.05)), ((290, 110, -.22), (235, 190, -.20), (212, 300, -.20), (200, 420, -.20), (182, 540, -.20)), ((300, 115, -.26), (262, 230, -.26), (255, 380, -.26), (246, 515, -.26)), ((310, 60, -.30), (300, 14, -.34), (350, 20, -.40), (380, 90, -.46)), ((320, 90, -.34), (330, 150, -.44), (320, 270, -.45), (312, 430, -.44)), ((320, 80, -.32), (380, 90, -.44), (420, 190, -.48), (430, 330, -.47), (432, 450, -.46))): beads(p, L(*pts), .050, HAIR)
    p.tube(L((150, 285, -.06), (140, 340, -.05)), .008, GOLD, 5); p.frame(tuple(Vector(spot(cx, 130, 394, -.05))), pic(1)((0, 0, 0)), .016, .016, .014, .012, GOLD); p.tube(L((125, 380, -.05), (122, 405, -.05)), .008, GOLD, 5); F = pic(-.05); (x, y), = px(cx, (115, 479)); p.plate([(x + a, y + b) for a, b in star(.078, .5)], .016, GOLD, .008, F, 1, -.012)
    F = pic(.15); (x, y), = px(cx, (333, 434)); p.plate([(x + a, y + b) for a, b in star(.036, .45, .3)], .010, GOLD, .003, F, 1, -.008); p.tube(L((330, 360, .15), (332, 385, .15)), .005, GOLD, 4)

    p.part('prop'); D = .10; F = pic(D); (x, y), = px(cx, (728, 692)); T = lambda v: F((x + v[0], y + v[1], v[2])); W = '7a4a3a'
    rod(p, T((0, -.165, 0)), T((0, .165, 0)), ((0, .085), (.10, .128), (.27, .168), (.5, .180), (.73, .168), (.90, .128), (1, .085)), 'ffe08c', 14); rod(p, T((0, .145, 0)), T((0, .215, 0)), ((0, .100), (.35, .104), (.5, .085), (.85, .050), (1, .030)), W); rod(p, T((0, -.205, 0)), T((0, -.140, 0)), ((0, .060), (.25, .064), (.4, .098), (.9, .104), (1, .09)), W)
    hoop(p, T((-.002, .262, 0)), Vector(F((0, 0, 1))) - Vector(F((0, 0, 0))), .070, .014, '8a5a48', 14, 6)
    out = [(.092 * sin(a) + .005, .092 * cos(a)) for a in (.55 + (2 * pi - 1.1) * i / 12 for i in range(13))]; inn = [(.070 * sin(a) + .038, .076 * cos(a)) for a in (.50 + (2 * pi - 1.0) * i / 12 for i in range(13))]
    vs = []
    for (a, b), (c, d) in zip(out, inn):
        for u, v, w in ((a, b, 0), (a, b, .008), (c, d, .008), (c, d, 0)): r = math.hypot(u, v); vs.append(T((u, v, math.sqrt(max(0, .180 ** 2 - r * r)) + w)))
    p.skin(vs, 4, 'fff8dc')
    for u, v, r in ((-.105, .070, .024), (.110, .075, .028), (.112, -.080, .020), (-.110, -.078, .024)): z = math.sqrt(.178 ** 2 - u * u - v * v); p.plate(star(r, .45, n=4), .010, 'fff8dc', .002, lying(T((u, v, z)), Vector(T((u * 2, v * 2, z * 2))) - Vector(T((u, v, z)))), 1, -.01)
    return p.model({'cloth', CREAM, 'e6d3b0'})


def ash():
    """The chimney sweep: a slouched cap over wild dark hair, soot on the cheek, an orange scarf in the wind, a round brush."""
    p = Villager('Ash', 'e27f2f', 101); cx = 1282
    SKIN, HAIR, INK, COAT, SHIRT, TROUSERS, GLOVE, BELT = 'efb78e', '564d50', '241a1c', '655a5b', '554c50', '574e50', '6b6163', '7a4a37'
    for s in (-1, 1): leg(p, s, TROUSERS, '40383b', .212)
    arm(p, 'arm_R', -1, COAT, '71666a', SKIN, GLOVE); arm(p, 'arm_L', 1, COAT, '71666a', SKIN, GLOVE); arm(p, 'hold_L', 1, COAT, '71666a', '7a4a37', GLOVE, H=spot(cx, 1572, 620, .12), E=spot(cx, 1462, 600, .0))
    p.part('body', (0, .42, 0)); torso(p, SHIRT, SKIN); seat(p, TROUSERS); p.seam([(.02, .84), (.02, .62)], shade=.8, col='3e373a')
    cape(p, (.855, .205, .148), (.385, .312, .232), 1.55, 1.75, COAT, rows=4, cols=14, z=0, fold=.018, ragged=0)
    belt(p, BELT, .575, .034, .004); buckle(p, .06, .575, .040, .030, .016, .200); p.plate([(-.022, -.014), (.022, -.014), (.022, .014), (-.022, .014)], .012, '5d4a35', .003, lying((.06, .575, .196), (.1, 0, 1)))
    pouch(p, (-.165, .500, .228), (-.30, 0, 1), .078, .092, .036, '7d4c38', '6d4231'); tab(p, -.085, .580, '7a4a37', .200, .030, .045); p.ball((-.085, .588, .222), .013, LIGHT, 0, fine=False)
    for x, y in ((.205, .66), (.222, .52), (.234, .42)): p.ball((x, y, .19 + .18 * (.66 - y)), .009, 'c08a3c', 0, fine=False)
    scarf(p, 'cloth', ((.850, .222, .185, .052, 1), (.925, .190, .165, .048, .97)), .030)
    a = [Vector(spot(cx, x, y, d)) for x, y, d in ((1165, 470, -.10), (1085, 545, -.17), (1045, 620, -.20), (1010, 672, -.22))]; p.strap([(tuple(v), (-.35, .15, 1)) for v in a], .078, .020, 'cloth', .97)
    e = (a[3] - a[2]).normalized(); u = Vector(unit(cross(tuple(e), (-.35, .15, 1))))
    for i in range(5): v = a[3] + u * (.032 * (i - 2)) - e * .01; p.block([(0, .013, .013), (.085 + .012 * (i % 2), .010, .011)], 'cloth', .004, 1, lip=.002, turn=along(tuple(v), tuple(v + e + Vector((-.10 * (i - 2) * u.x, -.2, 0)))), shade=.9 + .06 * (i % 2))

    p.part('head', (0, .89, 0)); p.painted |= {'c79b80', 'a68272', '8a6d64'}; face(p, SKIN, ('eda87d', 'eca277', 'ea9c71'), INK, '5e2a22', '40383a', .020, .034, SLIM, 1.4)
    for x, y, w, h, c in ((-.172, 1.040, .040, .032, 'c79b80'), (-.158, 1.052, .028, .024, 'a68272'), (-.196, 1.028, .015, .012, 'a68272'), (-.150, 1.040, .015, .012, '8a6d64'), (-.140, 1.074, .010, .009, 'a68272')): p.dot((x, y, .3412 + (.0006 if c != 'c79b80' else 0)), w, h, c, 9)
    on = scalp(p, SHORT, HAIR); rnd = random.Random(21); crop(p, on, HAIR, rnd, ((.985, 12), (1.08, 11), (1.18, 11), (1.27, 11)), size=.084, out=.105, droop=.55, tip=.42, wild=.3)
    for (x, y, z), d, w, L in (((-.225, 1.400, .285), (-.25, -1, .25), .080, .25), ((-.075, 1.420, .305), (-.15, -1, .30), .074, .20), ((.060, 1.420, .305), (.10, -1, .28), .080, .255), ((.185, 1.40, .290), (.55, -.8, .35), .074, .20), ((.265, 1.39, .22), (1, -.10, .25), .070, .22), ((.290, 1.33, .20), (.9, -.75, .2), .068, .21), ((-.300, 1.34, .20), (-.55, -1, .15), .076, .26), ((-.330, 1.22, -.05), (-1, -.25, .0), .080, .20), ((.33, 1.2, -.08), (1, -.4, 0), .074, .17)): chunk(p, (x, y, z), d, w, w * .72, L, HAIR, rnd.uniform(.92, 1.08), .36)
    cap_flat(p, '5c5355', .21)

    p.part('prop'); D = .16; a, b = spot(cx, 1594, 470, D), spot(cx, 1530, 918, D - .02); rod(p, a, b, ((0, .036), (.02, .038), (.98, .034), (1, .032)), '7d4f3c', 8); rod(p, spot(cx, 1604, 425, D), spot(cx, 1589, 500, D), ((0, .050), (.4, .050), (.45, .044), (1, .044)), '5b4a48', 10)
    c = Vector(spot(cx, 1622, 400, D)); F = pic(D); v = Vector(F((0, 0, 1))) - Vector(F((0, 0, 0))); q = random.Random(5)
    for n, tilt, L, w in ((30, 0, 1, .0105), (24, .42, .92, .010), (24, -.42, .92, .010), (14, .85, .62, .010)):
        for i in range(n):
            t = 2 * pi * (i + q.uniform(-.25, .25)) / n; R = L * math.hypot(.225 * cos(t), .165 * sin(t)) * q.uniform(.93, 1.05); d = Vector(F((cos(t), sin(t), 0))) - Vector(F((0, 0, 0))) + v * tilt; o = c + d * .02
            p.block([(0, w * .8, w * .8), (R, w, w)], '5a5152', .003, 1, lip=.002, turn=along(tuple(o), tuple(o + d)), shade=q.uniform(.72, 1.08))
    p.block([(-.034, .020, .016), (.034, .020, .016)], '4a4042', .006, 1, turn=lambda k: tuple(c + Vector(F((k[1], k[0], 0))) - Vector(F((0, 0, 0))) + v * (.145 + k[2])))
    return p.model({'cloth', COAT, SHIRT, TROUSERS, '71666a'})


def mina():
    """The potion maker: a plum kerchief with coins, long dark waves, gold hoops, a zigzag skirt and a flask that bubbles."""
    p = Villager('Mina', '974062', 111); cx = 404
    SKIN, HAIR, INK, SHIRT, OLIVE, BELT, GOLD, WRAP = 'e2995f', '41363a', '1f1416', 'ecd7b8', '757045', '74432f', 'edb13e', '7b513c'
    for s in (-1, 1): leg(p, s, None, '7b4d38', boots=('low', '6b4537', '7d5344', '5f3f33', 'c08a3c'))
    arm(p, 'arm_R', -1, SHIRT, SHIRT, SKIN, SKIN); arm(p, 'arm_L', 1, SHIRT, SHIRT, SKIN, SKIN); arm(p, 'hold_L', 1, SHIRT, SHIRT, SKIN, SKIN, H=spot(cx, 706, 622, .15), E=spot(cx, 610, 580, .06))
    p.part('body', (0, .42, 0)); torso(p, SHIRT, SKIN, 0, SHIRT)
    p.block([(.555, .240, .164), (.66, .234, .162), (.735, .229, .157)], OLIVE, .08, 3, lip=.008); p.plate([(-.150, .60), (.150, .60), (.165, .765), (.03, .745), (-.03, .745), (-.165, .765)], .176, OLIVE, .008, None, 1, .10)
    for s in (-1, 1):
        q = lambda x: s * x; p.strap([((q(.128), .72, .178), (0, 0, 1)), ((q(.126), .815, .172), (0, .35, 1)), ((q(.122), .868, .128), (0, 1, .8)), ((q(.116), .897, .06), (0, 1, .2)), ((q(.108), .899, -.02), (0, 1, -.1)), ((q(.100), .868, -.108), (0, 1, -.9)), ((q(.090), .80, -.162), (0, .3, -1)), ((q(.088), .70, -.166), (0, 0, -1))], .030, .012, OLIVE, 1.03)
        p.plate(oval(.027, .027, 9), .014, GOLD, .006, lying((q(.128), .752, .186), (0, 0, 1)))
    for y in (.72, .665): p.plate(oval(.013, .013, 7), .186, GOLD, .003, lambda v, y=y: (v[0], v[1] + y, v[2]), 1, .16)
    skirt(p, ((.60, .238, .172), (.48, .285, .212), (.30, .362, .278), (.125, .422, .330)), 'cloth', 14, .032)
    belt(p, BELT, .585, .036, -.004); P = lambda x, y, up=(0, 1, 0): cling(p, cx, x, y, up)
    pts = [P(x, y)((0, 0, .004)) for x, y in ((556, 655), (562, 720), (568, 785), (570, 845))]; p.strap([(v, (-.10, .05, 1)) for v in pts], .082, .012, WRAP); t = lying(tuple(Vector(pts[3]) + Vector((0, .035, .018))), (-.1, .1, 1)); p.plate([(x + .02, y + .02) for x, y in star(.048, .32, .2)], .010, GOLD, .003, t)
    t = lying((.055, .588, .200), (.05, .05, 1)); p.plate(oval(.078, .078, 14), .014, GOLD, .006, t, 1, -.03); p.plate(oval(.052, .054, 14), .018, '7fa5b0', .004, t); bar(p, t, (-.02, -.015), (.03, .03), .005, .021, 'c9dfe2', .01); bar(p, t, (.076, 0), (.02, .0), .007, .024, GOLD, .01)
    trace(p, cx, [(172, 868), (215, 822), (255, 818), (295, 886), (345, 832), (396, 896), (440, 842), (484, 842), (486, 912), (395, 912), (295, 900), (180, 884)], .0075, GOLD)
    for x, y in ((252, 852), (345, 876), (442, 878)): p.plate(oval(.013, .013, 6), .010, GOLD, .003, P(x, y), 1, -.01)
    pouch(p, (-.335, .455, .035), (-1, 0, .35), .080, .098, .040, '6d4436', '7a4d3d')
    p.frame(spot(cx, 452, 600, .262), (-.35, 0, 1), .014, .026, .009, .007, '7a4a37'); flask(p, spot(cx, 420, 735, .30), .080, (.10, 1, -.12))
    p.tube([spot(cx, *q) for q in ((612, 625, .22), (634, 660, .24), (640, 690, .25))], .008, GOLD, 5); t = lying(spot(cx, 645, 722, .245), (.25, .1, 1)); p.plate(oval(.044, .058, 10, 2.6), .022, 'c98a3e', .008, t, 1, -.018); p.plate(oval(.013, .018, 6), .025, '5a3626', .002, t, 1, .01)

    p.part('head', (0, .89, 0)); face(p, SKIN, ('de8d55', 'dc874f', 'da8049'), INK, '5e2420', HAIR, .022, .034, SLIM, 1.5)
    on = scalp(p, SHORT, HAIR); rnd = random.Random(9)
    for i in range(9):                                                     # long waves down the back
        t = pi - .10 + (pi + .20) * i / 8; k = 1 - .25 * abs(i / 4 - 1); y0 = .60 + .10 * abs(i / 4 - 1); a = on(t, 1.22, .01); L = lambda y, off: Vector((a.x * (1 + off), y, a.z * (1 + off) - .02)); z = .06 * (-1) ** i
        curl(p, [tuple(L(1.26, 0)), tuple(L(1.08, .16 + z)), tuple(L(.94, .10 - z)), tuple(L(.80, .20 + z)), tuple(L(y0, .12 - z))], .112 * k, HAIR, .085, (1.04, .90) if i % 2 else (.93, 1.05))
    spike(p, spot(cx, 190, 560, -.22), spot(cx, 80, 590, -.24), .048, HAIR)
    for pts, w in (([(-.03, 1.470, .315), (-.150, 1.395, .345), (-.255, 1.255, .330), (-.285, 1.120, .320), (-.262, 1.075, .325)], .082), ([(.0, 1.470, .315), (.150, 1.410, .345), (.285, 1.300, .325), (.320, 1.170, .315), (.360, 1.060, .310)], .082), ([(-.29, 1.37, .16), (-.355, 1.24, .19), (-.355, 1.14, .17)], .070), ([(.30, 1.36, .15), (.365, 1.22, .17), (.375, 1.10, .15), (.40, .98, .13)], .074)): curl(p, pts, w, HAIR, .055)
    lean = lambda v: (v[0], v[1] + .12 * v[0] + .34 * v[2], v[2]); K = [(1.300, .372, .345, 0, -.02), (1.315, .392, .366, 0, -.02), (1.375, .396, .372, 0, -.02), (1.390, .386, .362, 0, -.02), (1.510, .372, .352, -.005, -.03), (1.605, .285, .275, -.01, -.03), (1.650, .150, .140, -.01, -.02), (1.657, .04, .04, -.01, -.01)]
    p.loft(K, 'cloth', 14, 2.3, lean, shade=[.7, .92, 1, .72, 1, 1, 1, 1])
    spike(p, (-.17, 1.40, -.22), spot(cx, 45, 240, -.24), .165, 'cloth', .98, .12, .15); chunk(p, spot(cx, 165, 360, -.20), (-.4, -.5, -.1), .046, .046, .05, 'cloth', .9, .9)
    for q, w in (((82, 505), .060), ((190, 470), .045)): a, b = Vector(spot(cx, 160, 365, -.20)), Vector(spot(cx, *q, -.22)); p.strap([(tuple(a), (-.4, 0, 1)), (tuple(a.lerp(b, .55) + Vector((-.012, .0, .02))), (-.4, 0, 1)), (tuple(b), (-.4, 0, 1))], w, .012, 'cloth', .95)
    for x, y in ((172, 282), (232, 240), (298, 190)): t = P(x, y); p.plate(oval(.049, .049, 11), .016, GOLD, .006, t, 1, -.02); p.plate(oval(.030, .030, 9), .019, LIGHT, .003, t)
    for s in (-1, 1): hoop(p, (s * .375, .930, .035), (-.37 * (s < 0) + .3 * (s > 0), 0, .93), .056, .0145, GOLD, 14)

    p.part('prop'); flask(p, spot(cx, 722, 520, .19), .135)
    return p.model({'cloth', SHIRT, OLIVE})


def rio():
    """The musician: pink hair in all directions, a gold hoop, a sage jacket, a satchel and an accordion that needs both hands."""
    p = Villager('Rio', '6fa283', 121); cx = 1328
    SKIN, HAIR, INK, SHIRT, SHORTS, BAG, GOLD, PLUM = 'e8a066', 'd9808a', '1f1416', 'ecdabc', '7d5644', '70473a', 'e9ab3c', '8c4155'
    for s in (-1, 1): leg(p, s, SHORTS, SKIN, .235)
    arm(p, 'arm_R', -1, 'cloth', SHIRT, SKIN, SKIN); arm(p, 'arm_L', 1, 'cloth', SHIRT, SKIN, SKIN); arm(p, 'hold_R', -1, 'cloth', SHIRT, SKIN, SKIN, H=spot(cx, 1242, 598, .27), E=spot(cx, 1115, 570, .08)); arm(p, 'hold_L', 1, 'cloth', SHIRT, SKIN, SKIN, H=spot(cx, 1622, 606, .24), E=spot(cx, 1530, 560, .06))
    p.part('body', (0, .42, 0)); torso(p, SHIRT, SKIN); seat(p, SHORTS, False); p.block([(.430, .264, .178), (.56, .245, .168), (.62, .23, .158)], SHIRT, .07, 3, lip=.006); p.seam([(0, .84), (0, .45)], 'c9b28e', .9, .003)
    for y in (.77, .69, .61, .53): p.plate(oval(.009, .009, 6), .186, 'c9a06a', .002, lambda v, y=y: (v[0] + .016, v[1] + y, v[2]), 1, .14)
    cape(p, (.868, .200, .140), (.345, .335, .250), 1.05, 1.25, 'cloth', rows=4, cols=14, z=0, fold=.016, ragged=0)
    for s in (-1, 1):
        f = lambda *o: [(s * x, y) for x, y in o][::s]; p.plate(f((.060, .885), (.150, .885), (.185, .800), (.140, .775), (.155, .750), (.085, .660)), .196, 'cloth', .008, None, 1.05, .12)
        p.strap([((s * .110, .870, .130), (0, .8, 1)), ((s * .105, .902, .04), (0, 1, .2)), ((s * .090, .900, -.06), (0, 1, -.3)), ((s * .05, .870, -.125), (0, .6, -1))], .045, .012, 'cloth', 1.03)
    t = cling(p, cx, 1280, 750); bar(p, t, (0, -.03), (0, .03), .005, .008, GOLD)
    p.strap([((.150, .880, .115), (.2, 1, .8)), ((.120, .800, .200), (0, .2, 1)), ((-.02, .660, .215), (0, 0, 1)), ((-.190, .545, .235), (-.3, 0, 1)), ((-.300, .500, .160), (-1, 0, .6))], .026, .009, '87533b'); p.strap([((.150, .885, -.06), (.2, 1, -.5)), ((.08, .78, -.185), (0, .2, -1)), ((-.16, .58, -.225), (0, 0, -1)), ((-.325, .50, -.02), (-1, 0, -.3))], .026, .009, '87533b')
    pouch(p, (-.355, .425, .090), (-.62, 0, .8), .110, .120, .052, BAG, '7d5143'); t = lying(spot(cx, 1163, 745, .20), (-.35, 0, 1)); p.plate([(-.040, -.036), (.034, -.046), (.042, .040), (-.030, .048)], .016, GOLD, .006, t, 1, -.02); p.plate([(-.016, .010), (-.006, -.018), (.014, .012), (.002, .004)][::-1], .019, 'a86b2c', .002, t)

    p.part('head', (0, .89, 0)); face(p, SKIN, ('e5955c', 'e38e56', 'e08750'), INK, '5e2420', 'c8606c', .026, .040, SLIM, 1.6)
    on = scalp(p, SHORT, HAIR); rnd = random.Random(31); crop(p, on, HAIR, rnd, ((.985, 9), (1.11, 8), (1.245, 8), (1.38, 8), (1.50, 5)), face=.35, size=.115, out=.140, droop=.12, tip=.42, wild=.34)
    for (x, y, z), d, w, L in (((-.22, 1.45, .27), (-.75, -.25, .6), .092, .17), ((-.13, 1.45, .29), (-.15, -.55, .85), .092, .16), ((.045, 1.50, .29), (.10, -.10, 1), .088, .10), ((.055, 1.48, .37), (.10, -1, .22), .084, .20), ((.17, 1.48, .27), (.75, .35, .5), .088, .16), ((.27, 1.42, .22), (1, .1, .4), .084, .17), ((.30, 1.32, .18), (1, -.1, .35), .080, .18), ((-.28, 1.33, .22), (-.6, -.9, .4), .078, .18), ((0, 1.56, .10), (.0, 1, .15), .10, .13), ((-.17, 1.55, .08), (-.5, 1, .1), .095, .13), ((.19, 1.54, .08), (.6, .9, .1), .09, .13)): chunk(p, (x, y, z), d, w, w * .82, L, HAIR, rnd.uniform(.93, 1.07), .55)
    hoop(p, (-.385, .945, .035), (-.37, 0, .93), .040, .012, GOLD, 14)

    p.part('prop'); D = .36; F = pic(D)
    def panel(mx, my, tilt, s):
        (x, y), = px(cx, (mx, my)); c, k = cos(tilt), sin(tilt); t = lambda v: F((x + v[0] * c - v[1] * k, y + v[0] * k + v[1] * c, v[2]))
        side = lambda v: t((v[1], v[0], v[2]))
        p.block([(-.055 * s, .196, .110), (.040 * s, .200, .114)], '6d463b', .020, 2, lip=.014, turn=side); p.block([(.030 * s, .206, .120), (.085 * s, .206, .120)], GOLD, .020, 2, lip=.008, turn=side)
        for v in (-.15, 0, .15): p.ball(t((.058 * s, v, .120)), .015, LIGHT, 0, fine=False); p.ball(t((.085 * s * .7, v, .12)), .008, 'a86b2c', 0, fine=False)
        for v in (-.16, .16): p.plate([(-.030, -.028), (.026, -.028), (.026, .028), (-.030, .028)], .120, GOLD, .005, lambda q, v=v: t((q[0] - .040 * s, q[1] + v, q[2])), 1, .10)
        return t
    a, b = panel(1312, 612, .06, 1), panel(1572, 602, -.14, -1); A, B = Vector(a((.075, 0, 0))), Vector(b((-.075, 0, 0))); ua, ub = Vector(a((0, 1, 0))) - Vector(a((0, 0, 0))), Vector(b((0, 1, 0))) - Vector(b((0, 0, 0))); n = Vector(F((0, 0, 1))) - Vector(F((0, 0, 0))); vs = []
    for i in range(13):
        k = i / 12; o = A.lerp(B, k) + Vector((0, .020 * sin(pi * k), 0)); u = ua.lerp(ub, k); h, d = (.200, .112) if i % 2 else (.158, .078)
        for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)): vs.append(tuple(o + u * h * y + n * d * x))
    p.skin(vs, 4, PLUM, shade=lambda v: 1); m = len(vs); p.now['ao'][-m:] = [1.08 if (i // 4) % 2 else .62 for i in range(m)]
    return p.model({'cloth', SHIRT, SHORTS})


def nell():
    """The seamstress: a big copper bun with ribbons, freckles, a coat of patches, a bag full of thread."""
    p = Villager('Nell', '8aa2bf', 131); cx = 389
    SKIN, HAIR, INK, CREAM, PINK, PURPLE, BAG, STRAP, GOLD = 'f4ba95', 'cc7c40', '2a1a1c', 'f0dcb6', 'dd8a8a', '8d84ad', '7f4c37', '8a5338', 'edb13e'
    for s in (-1, 1): leg(p, s, None, 'e9d6b0', boots=('low', '6b4537', '7d5344', '5f3f33', '8a5a45'))
    for part, s, H, E in (('arm_R', -1, None, None), ('arm_L', 1, None, None), ('hold_R', -1, spot(cx, 548, 652, .27), spot(cx, 420, 590, .12)), ('hold_L', 1, spot(cx, 700, 680, .22), spot(cx, 640, 590, .10))):
        arm(p, part, s, 'cloth', None, SKIN, SKIN, H=H, E=E); a = Vector((s * .235, .822, 0)); h = Vector(H or (s * .412, .533, .041)); e = Vector(E) if E else a.lerp(h, .55); L = (h - e).length; t = along(a, e); n = (e - a).length
        p.block([(-.040, .058, .072), (.0, .076, .092), (n * .42, .088, .100)], CREAM, .045, turn=t, lip=.006)
        if part != 'hold_L': q = Vector((-.37 if s < 0 else .45, .1, .93)).normalized(); f = lying(tuple(a.lerp(e, .85) + q * .096), tuple(q), tuple((a - e).normalized())); p.plate([(-.050, -.050), (.050, -.050), (.050, .050), (-.050, .050)], .006, PINK if s < 0 else PURPLE, .003, f, 1, -.03)
        w = along(e, h); p.block([(L * .30, .082, .084), (L * .42, .102, .104), (L * .72, .100, .102), (L * .80, .080, .082)], CREAM, .045, 2, turn=w, lip=.010)
    p.part('body', (0, .42, 0)); torso(p, 'cloth', SKIN); p.plate([(-.205, .72), (-.03, .74), (-.03, .86), (-.150, .86)], .158, CREAM, .005, None, 1, .10); p.plate([(.03, .72), (.205, .72), (.150, .86), (.03, .86)], .158, CREAM, .005, None, 1, .10)
    PATCH = {}; rnd = random.Random(17)
    def patch(i, k):
        c = (i + (k % 2)) // 3, k
        if c not in PATCH: PATCH[c] = rnd.choice((None, None, None, None, CREAM, PINK, PURPLE)) if c not in ((2, 1), (3, 2)) else PINK if c == (2, 1) else CREAM
        return PATCH[c]
    skirt(p, ((.61, .236, .170), (.47, .295, .222), (.31, .358, .278), (.155, .408, .328)), 'cloth', 14, .012, panel=patch)
    for x0, y0, x1, y1 in ((300, 690, 480, 700), (290, 790, 560, 795), (400, 700, 395, 880), (505, 700, 500, 880), (315, 700, 300, 860)):
        for i in range(6): u, v = i / 6, (i + .55) / 6; trace(p, cx, [(x0 + (x1 - x0) * u, y0 + (y1 - y0) * u), (x0 + (x1 - x0) * v, y0 + (y1 - y0) * v)], .0042, 'dcb25c', 4)
    p.block([(.585, .246, .178), (.632, .242, .176)], CREAM, .085, 3, lip=.008); p.strap([((.075, .610, .186), (0, 0, 1)), ((.085, .480, .238), (0, .1, 1)), ((.095, .330, .300), (0, .1, 1))], .042, .014, CREAM); p.strap([((.045, .610, .186), (0, 0, 1)), ((.040, .50, .232), (0, .1, 1)), ((.036, .40, .272), (0, .1, 1))], .030, .012, CREAM, .92)
    for y in (.80, .74, .68): p.plate(oval(.015, .015, 8), .170, GOLD, .004, lambda v, y=y: (v[0] + .01, v[1] + y, v[2]), 1, .14)
    p.block([(.842, .182, .150, 0, .004), (.885, .172, .142), (.935, .118, .104, 0, -.006)], 'cloth', .08, 3, lip=.012, shade=.90); p.plate([(-.07, .885), (0, .800), (.07, .885)], .180, 'cloth', .006, None, .95, .10)
    p.strap([((.185, .845, .085), (.5, .8, .6)), ((.125, .790, .178), (.1, .3, 1)), ((-.03, .690, .196), (0, 0, 1)), ((-.190, .570, .220), (-.3, 0, 1)), ((-.325, .470, .160), (-1, 0, .5))], .031, .011, STRAP); p.strap([((.185, .845, -.055), (.5, .8, -.6)), ((.08, .74, -.180), (0, .2, -1)), ((-.16, .56, -.215), (0, 0, -1)), ((-.37, .43, -.05), (-1, 0, -.4))], .031, .011, STRAP)
    p.plate(oval(.024, .024, 9), .014, GOLD, .006, lying((.098, .772, .194), (.1, .3, 1)))
    c = Vector((-.420, .345, .130)); d = Vector((-.72, 0, .72)).normalized(); t = lying(tuple(c), tuple(d)); p.block([(-.095, .150, .078), (.0, .160, .082), (.090, .152, .076)], BAG, .030, turn=t, lip=.014); p.block([(.070, .160, .086), (.110, .158, .084)], CREAM, .030, 2, turn=t, lip=.008); p.plate(star(.054, .46, .1), .094, GOLD, .005, lambda v: t((v[0] + .02, v[1] - .03, v[2])), 1, .07)
    for x, col, y in ((-.068, 'c88bb0', .0), (.062, '7fb0c0', -.012)):
        a, b = t((x, .085, .010)), t((x, .275 + y, .010)); rod(p, a, b, ((0, .060), (.12, .062), (.13, .048), (.87, .048), (.88, .062), (1, .060)), CREAM, 12); rod(p, tuple(Vector(a).lerp(Vector(b), .14)), tuple(Vector(a).lerp(Vector(b), .86)), ((0, .054), (.5, .057), (1, .054)), col, 12); hoop(p, tuple(Vector(b) + Vector((0, .012, 0))), (.2, .8, .5), .026, .009, 'b9833a', 9, 4)

    p.part('head', (0, .89, 0)); face(p, SKIN, ('f3a98a', 'f2a282', 'f19b7b'), INK, '7a2f28', 'b0622c', .026, .036, .97); freckles(p, 'd98a68', .022)
    on = scalp(p, SHORT, HAIR); rnd = random.Random(14); crop(p, on, HAIR, rnd, ((.975, 13), (1.08, 12)), size=.080, out=.052, droop=.75, tip=.6)
    for i in range(13):                                                    # swept up to the bun
        t = 2 * pi * (i + .5) / 13
        if sin(t) > .70: continue
        pts = [(on(t + .06 * k, y, o), Vector(on(t, y, .2)) - Vector(on(t, y, 0)), w, .024) for k, (y, o, w) in enumerate(((1.10, .012, .070), (1.26, .030, .080), (1.41, .030, .076), (1.53, .022, .058)))]; p.lock([(tuple(a), tuple(b), w, h) for a, b, w, h in pts], HAIR, .93 if i % 2 else 1.05)
    for pts, w in (([(.030, 1.520, .270), (-.110, 1.475, .350), (-.235, 1.350, .355), (-.315, 1.200, .320)], .090), ([(.030, 1.520, .270), (.165, 1.475, .350), (.285, 1.330, .345), (.335, 1.190, .315)], .088), ([(-.285, 1.32, .285), (-.300, 1.16, .315), (-.285, 1.02, .322), (-.300, .885, .315)], .066), ([(.300, 1.30, .295), (.365, 1.17, .300), (.400, 1.03, .305), (.350, .925, .318)], .064)): curl(p, pts, w, HAIR, .050, (1.05, .95))
    first = len(p.now['v']); c = Vector((-.275, 1.415, -.190)); f = Vector((-.70, .22, -.20)).normalized()
    p.block([(-.045, .098, .098), (.045, .098, .098)], CREAM, .05, 3, turn=along(tuple(c), tuple(c + f)), lip=.016); o = c + f * .165; p.ball(tuple(o), .150, HAIR, .03)
    u = Vector((0, 1, 0)).cross(f).normalized(); v = f.cross(u)
    for i in range(8): a = 2 * pi * i / 8; e = u * cos(a) + v * sin(a); p.lock([(tuple(c + f * .045 + e * .070), tuple(e), .044, .040), (tuple(c + f * .115 + e * .165), tuple(e), .066, .045), (tuple(c + f * .215 + e * .160), tuple(e + f * .6), .062, .045), (tuple(c + f * .300 + e * .055), tuple(f + e * .3), .036, .040)], HAIR, 1.05 if i % 2 else .92)
    for q, w, col, k in (((70, 435), .040, 'cloth', 1), ((95, 295), .034, 'cloth', .9), ((158, 475), .038, CREAM, .93)): a, b = Vector(spot(cx, 182, 205, -.10)), Vector(spot(cx, *q, -.16)); p.strap([(tuple(a), (-.4, 0, 1)), (tuple(a.lerp(b, .5) + Vector((-.01, .02, .03))), (-.4, 0, 1)), (tuple(b), (-.4, 0, 1))], w, .009, col, k)
    p.ball(spot(cx, 184, 205, -.08), .040, 'cloth', 0, fine=False); p.buns.append([first, len(p.now['v']) - 1])
    return p.model({'cloth', CREAM, PINK, PURPLE})


def oak():
    """The carpenter: a rust cap, black curls, square gold glasses, a pencil behind the ear, green dungarees, a mallet."""
    p = Villager('Oak', '66734d', 141); cx = 1265
    SKIN, HAIR, INK, SHIRT, GLOVE, BELT, BAG, GOLD = '96603f', '473a3e', '1f1416', 'ecd9ba', '8a543c', '6b4230', '7b4c38', 'e9ab3c'
    for s in (-1, 1): leg(p, s, 'cloth', '473b3c', .235)
    arm(p, 'arm_R', -1, SHIRT, SHIRT, SKIN, GLOVE); arm(p, 'arm_L', 1, SHIRT, SHIRT, SKIN, GLOVE); arm(p, 'hold_L', 1, SHIRT, SHIRT, SKIN, GLOVE, H=spot(cx, 1535, 628, .13), E=spot(cx, 1435, 610, .0))
    p.part('body', (0, .42, 0)); torso(p, SHIRT, SKIN, 0, SHIRT); seat(p, 'cloth'); bib(p, 'cloth'); p.plate([(-.092, .675), (.092, .675), (.092, .770), (-.092, .770)], .191, 'cloth', .004, None, .97, .18); p.seam([(-.090, .770), (-.092, .69), (-.075, .675), (.075, .675), (.092, .69), (.090, .770), (-.090, .770)], shade=.45)
    belt(p, BELT, .580, .036, .004); buckle(p, .055, .580, .040, .034, .016, .200)
    for x in (-.075, .165): tab(p, x, .580, 'cloth', .200, .020, .052)
    pouch(p, (-.245, .468, .190), (-.65, 0, 1), .085, .092, .038, BAG, '6d4231'); pouch(p, (.205, .470, .228), (.15, 0, 1), .085, .092, .040, BAG, '6d4231'); p.tube([(.215, .55, .235), (.218, .635, .235)], .017, 'a8753c', 7)
    t = lying(spot(cx, 1250, 725, .290), (-.30, 0, 1)); A, B, C = (-.080, -.105), (.115, -.105), (-.045, .115)
    for a, b in ((A, B), (B, C), (C, A)): bar(p, t, a, b, .020, .014, GOLD, -.008)
    for q in (A, B, C): p.plate([(q[0] + x, q[1] + y) for x, y in oval(.020, .020, 7)], .015, GOLD, .004, t, 1, -.008)
    p.tube([t((-.045, .115, 0)), t((-.030, .165, -.02))], .008, GOLD, 5)

    p.part('head', (0, .89, 0)); face(p, SKIN, ('9d5c3f', '9f5a3e', 'a1583d'), INK, '3a1814', '2f2427', .018, .040, SLIM, 1.5)
    on = scalp(p, SHORT, HAIR); rnd = random.Random(23); crop(p, on, HAIR, rnd, ((.985, 13), (1.08, 12), (1.18, 12), (1.27, 12)), size=.076, out=.075, droop=.35, tip=.74, wild=.22)
    for i in range(6): x = -.27 + .108 * i; chunk(p, (x, 1.415, .275), (x * .9, -.55, .75), .062, .058, .105, HAIR, rnd.uniform(.92, 1.08), .74)
    for s in (-1, 1): chunk(p, (s * .305, 1.33 + .02 * s, .17), (s, -.6, .3), .062, .062, .12, HAIR, 1, .74); chunk(p, (s * .32, 1.26, .20), (s * .6, -1, .3), .058, .058, .10, HAIR, .94, .74)
    for s in (-1, 1):
        p.frame((s * .130, 1.148, .386), (0, 0, 1), .068, .064, .014, .009, GOLD, r=.18); p.tube([(s * .208, 1.165, .384), (s * .285, 1.165, .330), (s * .325, 1.155, .10)], .009, GOLD, 5)
    p.tube([(-.055, 1.160, .388), (0, 1.172, .392), (.055, 1.160, .388)], .009, GOLD, 5)
    a, b = Vector((-.352, 1.150, .180)), Vector((-.435, 1.345, .040)); rod(p, a, a.lerp(b, .74), ((0, .024), (1, .024)), 'f0ab28', 6); rod(p, a.lerp(b, .74), a.lerp(b, .92), ((0, .024), (1, .009)), 'eecb9a', 6); rod(p, a.lerp(b, .91), b, ((0, .010), (1, .002)), INK, 6)
    cap_flat(p, 'a24a38', .21)

    p.part('prop'); X = pic(.17); (hx, hy), = px(cx, (1602, 440)); c, k = cos(-.42), sin(-.42); t = lambda v: X((hx + v[0] * c - v[1] * k, hy + v[0] * k + v[1] * c, v[2])); W = 'b57a4c'
    a, b = px(cx, (1575, 494), (1502, 712)); p.block([(0, .036, .032), (.38, .032, .030)], '7d4f3a', .012, 1, turn=along(X((*a, 0)), X((*b, -.03))))
    side = lambda v: t((v[1], v[0], v[2])); p.block([(-.165, .100, .092), (.165, .112, .102)], W, .020, 2, lip=.014, turn=side)
    for x in (-.055, .055): p.block([(x - .004, .1085, .0995), (x + .004, .1090, .1000)], 'a06a40', .018, 2, lip=.002, turn=side)
    p.block([(.0, .055, .020), (.022, .048, .014)], '7d4f3a', .006, 1, turn=lambda v: t((v[0], v[1] + .100, v[2])))
    return p.model({'cloth', SHIRT})


def lumi():
    """The baker: two violet buns with a gold ring, a tiny chef's hat, a stitched apron, a whisk, a warm loaf in paper."""
    p = Villager('Lumi', 'b387bd', 151); cx = 382
    SKIN, HAIR, INK, CREAM, APRON, GOLD = 'f4b893', '976c95', '2a1a1c', 'eedac2', 'f1dcc2', 'e5a83a'
    for s in (-1, 1): leg(p, s, None, '6d4a48', boots=('low', '6b4537', '7d5344', '5f3f33', 'c08a3c'))
    arm(p, 'arm_R', -1, CREAM, CREAM, SKIN, SKIN); arm(p, 'arm_L', 1, CREAM, CREAM, SKIN, SKIN); arm(p, 'hold_L', 1, CREAM, CREAM, SKIN, SKIN, H=spot(cx, 676, 622, .24), E=spot(cx, 590, 600, .12))
    p.part('body', (0, .42, 0)); torso(p, CREAM, SKIN); p.seam([(-.075, .84), (-.080, .64)], 'b9a07c', .9, .003); p.plate(oval(.014, .014, 7), .160, '6d4a3c', .003, lambda v: (v[0] - .105, v[1] + .80, v[2]), 1, .13)
    skirt(p, ((.60, .232, .166), (.47, .285, .210), (.31, .355, .275), (.150, .412, .330)), 'cloth', 15, .035, .62)
    p.drape((4, 18), lambda k, t: (lambda a, w, d, y, f: (w * f * cos(a), y, d * f * sin(a)))(pi / 2 - 2.05 + 4.1 * t, (.242, .302, .378, .428)[k], (.176, .228, .295, .345)[k], (.60, .47, .33, .195)[k], 1 + .022 * k / 3 * (-1) ** round(t * 18)), APRON, .012)
    p.block([(.565, .250, .184), (.622, .244, .180)], CREAM, .085, 3, lip=.008); p.plate(oval(.007, .007, 6), .190, 'b9a07c', .002, lambda v: (v[0] + .02, v[1] + .594, v[2]), 1, .17)
    neckerchief(p, (.020, .790, .200), tails=((-.070, -.135), (.100, -.120)))
    for x, y, r, a in ((540, 772, 0, 90), (527, 795, 0, 125), (553, 793, 0, 55), (507, 800, 0, 150), (495, 778, 0, 110), (480, 806, 0, 165), (466, 780, 0, 120), (447, 798, 0, 170), (445, 774, 0, 130), (573, 798, 0, 30), (572, 774, 0, 70), (592, 790, 0, 20), (590, 763, 0, 65), (607, 768, 0, 30), (603, 750, 0, 80)):
        t = cling(p, cx, 505 + (x - 540) * .8, y); w = a * pi / 180; p.plate([(u * cos(w) - v * sin(w), u * sin(w) + v * cos(w)) for u, v in ((-.020, 0), (-.004, -.009), (.020, 0), (-.004, .009))], .007, GOLD, .002, t, 1, -.012)
    trace(p, cx, [(430, 806), (465, 820), (505, 828), (542, 812), (560, 780)], .0045, GOLD); trace(p, cx, [(505, 828), (505, 785)], .0045, GOLD)
    W = lambda x, y, d=.30: spot(cx, x, y, d); f = (-.37, 0, .93); hoop(p, W(402, 606, .262), f, .034, .013, GOLD, 10); rod(p, W(396, 630, .285), W(382, 668, .30), ((0, .016), (.3, .026), (.7, .026), (1, .018)), GOLD, 8); m = W(340, 772)
    for x, d in ((290, .30), (318, .345), (342, .355), (372, .345), (398, .30), (345, .25)): p.tube([W(382, 660), W((382 + x) / 2 + (x - 342) * .42, 705, d), W(x, 768, d)], .0065, 'd99a34' if d != .30 else GOLD, 5)
    e = Vector(W(398, 782)) - Vector(W(290, 762)); u = e.normalized(); g = Vector(f).normalized(); v = g.cross(u); vs = []
    for i in range(16):
        a = 2 * pi * i / 16; o = Vector(m) + u * .100 * cos(a) + (g + Vector((0, -.25, 0))) * .070 * sin(a); n = (u * cos(a) + g * sin(a)).normalized(); vs += [tuple(o + n * q + v * h) for q, h in ((-.006, -.022), (.008, -.022), (.008, .022), (-.006, .022))]
    p.skin(vs, 4, GOLD, closed=True)

    p.part('head', (0, .89, 0)); face(p, SKIN, ('f3a78a', 'f2a083', 'f1997c'), INK, '7a2f38', '6b4a68', .022, .026, .97)
    on = scalp(p, [(.915, .300, .190, -.12), *SHORT[1:]], HAIR); rnd = random.Random(6)
    for i in range(17):
        t = 2 * pi * (i + .5) / 17
        if sin(t) > .62: continue
        d = lambda y, o: tuple(on(t, y, o)); n = Vector(on(t, 1.2, .2)) - Vector(on(t, 1.2, 0)); low = .905 if sin(t) < .2 and abs(cos(t)) < .9 else 1.12 if abs(cos(t)) > .9 else .92
        p.lock([(d(1.50, .012), tuple(n + Vector((0, .15, 0))), .060, .020), (d(1.38, .026), tuple(n), .070, .022), (d(1.20, .028), tuple(n), .070, .022), (d(max(low, .94), .024), tuple(n), .056, .018)], HAIR, 1.05 if i % 2 else .94)
    for x, w, low in ((-.225, .062, 1.285), (-.115, .058, 1.325), (.005, .064, 1.322), (.125, .060, 1.318), (.235, .056, 1.300)): p.lock([((x * .55, 1.560, .215), (0, .7, 1), w * .8, .026), ((x * .86, 1.475, .335), (0, .3, 1), w, .028), ((x, 1.39, .362), (0, .05, 1), w * 1.02, .026), ((x * 1.03, low, .372), (0, 0, 1), w * .90, .020)], HAIR, rnd.uniform(.94, 1.07))
    for s in (-1, 1): q = s * .292; p.lock([((q * .90, 1.45, .270), (s * .3, .2, 1), .052, .030), ((q, 1.30, .322), (s * .2, 0, 1), .058, .032), ((q * 1.02, 1.08, .330), (s * .2, 0, 1), .058, .032), ((q, .915, .322), (s * .2, 0, 1), .046, .026)], HAIR, 1.02); p.lock([((s * .335, 1.40, .19), (s, .1, .4), .060, .028), ((s * .368, 1.24, .20), (s, 0, .3), .064, .028), ((s * .372, 1.13, .20), (s, 0, .3), .050, .022)], HAIR, .95)
    first = len(p.now['v'])
    for s, c in ((-1, (-.290, 1.385, -.100)), (1, (.290, 1.390, -.090))):
        c = Vector(c); f = Vector((s * .80, .42, -.10)).normalized(); p.block([(-.02, .092, .092), (.090, .092, .092)], GOLD if s < 0 else HAIR, .04, 3, turn=along(tuple(c), tuple(c + f)), lip=.012); c = c + f * .045; o = c + f * .170; p.ball(tuple(o), .140, HAIR, .02); u = Vector((0, 1, 0)).cross(f).normalized(); v = f.cross(u)
        for i in range(7): a = 2 * pi * i / 7; e = u * cos(a) + v * sin(a); p.lock([(tuple(c + f * .050 + e * .055), tuple(e), .034, .036), (tuple(c + f * .110 + e * .145), tuple(e), .066, .044), (tuple(c + f * .215 + e * .145), tuple(e + f * .6), .062, .044), (tuple(c + f * .295 + e * .050), tuple(f + e * .3), .034, .040)], HAIR, 1.05 if i % 2 else .94)
        if s < 0:
            p.ball(tuple(c + Vector((-.06, -.085, .06))), .036, 'cloth', 0, fine=False)
            for q, w, k in (((78, 395), .036, 1), ((160, 465), .040, .95), ((120, 330), .026, .88)): a, b = c + Vector((-.06, -.085, .06)), Vector(spot(cx, *q, -.13)); p.strap([(tuple(a), (-.4, 0, 1)), (tuple(a.lerp(b, .5) + Vector((-.01, .015, .025))), (-.4, 0, 1)), (tuple(b), (-.4, 0, 1))], w, .009, 'cloth', k)
    p.buns.append([first, len(p.now['v']) - 1])
    t = along((-.005, 1.545, .05), (-.02, 1.72, .035)); p.loft([(-.02, .150, .150), (.060, .150, .150)], CREAM, 16, 2, t); p.loft([(.050, .145, .145), (.085, .195, .195), (.135, .205, .205), (.165, .165, .165), (.172, .05, .05)], 'f8e8c8', 16, 2, t, lambda k, a, i: (0, 1.03 if i % 2 else .94))

    p.part('prop'); D = .30; F = pic(D); X = lambda *q: px(cx, *q)
    a, b = (F((*u, 0)) for u in X((632, 680), (690, 440))); L = math.dist(a, b); rod(p, a, b, ((0, .030), (.12, .062), (.5, .092), (.98, .135), (1, .132), (1.001, .122), (.90, .118)), 'ecd9ba', 8); rod(p, F((*X((624, 700))[0], 0)), F((*X((640, 655))[0], 0)), ((0, .060), (.6, .034), (1, .045)), 'd9c2a0', 8)
    a, b = (F((*u, .0)) for u in X((668, 520), (735, 262))); rod(p, a, b, ((0, .086), (.55, .092), (.80, .084), (.93, .060), (1, .022)), 'd9924a', 12)
    n = Vector(F((0, 0, 1))) - Vector(F((0, 0, 0))); ax = (Vector(b) - Vector(a)).normalized()
    for k in (.36, .56, .76): o = Vector(a).lerp(Vector(b), k) + n * (.082 if k < .7 else .070); p.plate(oval(.058, .017, 8), .014, 'f4cf92', .005, lying(tuple(o), tuple(n), tuple(ax + Vector((.4, 0, .1)))), 1, -.02)
    n2 = Vector(F((0, 0, .110)))
    for x, y, w in ((655, 520, 60), (672, 512, 100), (640, 525, 130), (662, 542, 30), (640, 548, 140), (630, 552, 70), (690, 500, 45), (682, 525, 10)): u = X((x, y))[0]; w *= pi / 180; p.plate([(u[0] + i * cos(w) - j * sin(w), u[1] + i * sin(w) + j * cos(w)) for i, j in ((-.020, 0), (-.004, -.009), (.020, 0), (-.004, .009))], .114, GOLD, .002, F, 1, .08)
    return p.model({'cloth', CREAM, APRON})


def theo():
    """The inventor: hair like an explosion, goggles, a red waistcoat with a pocket watch, a backpack wound up with a big key."""
    p = Villager('Theo', 'b14a3c', 161); cx = 1252
    SKIN, HAIR, INK, SHIRT, TROUSERS, PACK, GOLD = 'e9a469', '5f4540', '1f1416', 'eedcc0', '735046', '70493a', 'e6ab3a'
    for s in (-1, 1): leg(p, s, TROUSERS, '40343a', .240)
    arm(p, 'arm_R', -1, SHIRT, SHIRT, SKIN, SKIN); arm(p, 'arm_L', 1, SHIRT, SHIRT, SKIN, SKIN)
    p.part('body', (0, .42, 0)); torso(p, SHIRT, SKIN); seat(p, TROUSERS); p.block([(.545, .254, .176), (.65, .240, .166), (.75, .232, .160), (.835, .205, .148)], 'cloth', .08, 3, lip=.008)
    p.plate([(-.075, .83), (0, .715), (.075, .83), (.06, .89), (-.06, .89)], .166, SHIRT, .004, None, 1, .10)
    for s in (-1, 1):
        f = lambda *o: [(s * x, y) for x, y in o][::s]; p.plate(f((.0, .570), (.0, .705), (.085, .835), (.165, .835), (.205, .72), (.215, .565), (.10, .485)), .188, 'cloth', .007, None, 1, .10)
        p.plate(f((.005, .860), (.055, .925), (.135, .895), (.105, .805)), .186, SHIRT, .008, None, 1.03, .09); p.strap([((s * .095, .885, .10), (0, 1, .8)), ((s * .100, .915, .0), (0, 1, 0)), ((s * .07, .905, -.08), (0, 1, -.6))], .035, .012, SHIRT)
        p.strap([((s * .198, .60, .196), (s * .2, 0, 1)), ((s * .190, .74, .196), (s * .2, 0, 1)), ((s * .180, .850, .140), (s * .2, .7, 1)), ((s * .172, .895, .02), (0, 1, 0)), ((s * .165, .850, -.110), (0, .6, -1))], .034, .012, '7d4f3d')
    p.plate([(-.020, .845), (.020, .845), (.026, .815), (-.026, .815)], .200, 'e0902f', .006, None, 1, .12); p.plate([(-.022, .815), (.022, .815), (.036, .745), (0, .715), (-.036, .745)], .196, 'edb13e', .006, None, 1, .12)
    for y in (.665, .590):
        p.tube([(-.055, y, .194), (.055, y, .194)], .007, GOLD, 5)
        for x in (-.062, .062): p.plate(oval(.020, .020, 8), .208, GOLD, .006, lambda v, x=x, y=y: (v[0] + x, v[1] + y, v[2]), 1, .18)
    p.seam([(.120, .620), (.185, .620)], shade=.5)
    t = lying(spot(cx, 1128, 735, .235), (-.42, .05, 1)); p.plate(oval(.072, .072, 16), .016, GOLD, .008, t, 1, -.020); p.plate(oval(.054, .054, 14), .019, 'f3e6cc', .003, t); bar(p, t, (0, -.004), (0, .038), .004, .022, INK, .015); bar(p, t, (0, 0), (.024, .010), .004, .022, INK, .015)
    for a in range(4): q = a * pi / 2; p.plate([(x + .044 * cos(q), y + .044 * sin(q)) for x, y in oval(.005, .005, 5)], .021, '7a4a34', .001, t, 1, .015)
    hoop(p, t((0, .090, 0)), (-.42, .05, 1), .018, .007, GOLD, 9, 5); w = [Vector(spot(cx, *q)) for q in ((1166, 752, .245), (1190, 745, .24), (1206, 715, .235), (1204, 680, .23), (1190, 655, .22))]
    for a, b in zip(w, w[1:]):
        for k in (.15, .65): hoop(p, tuple(a.lerp(b, k)), (.5, .4, .8) if k < .5 else (-.6, .3, .7), .0105, .0045, GOLD, 7, 4)
    p.tube([spot(cx, 1130, 690, .235), spot(cx, 1150, 635, .215)], .006, GOLD, 5)
    # backpack, wound up with a key
    p.block([(.440, .250, .115, .15, -.285), (.62, .262, .125, .15, -.288), (.800, .254, .118, .15, -.285)], PACK, .05, 3, lip=.016); p.block([(.760, .264, .130, .15, -.286), (.850, .244, .115, .15, -.282)], '5f3d32', .05, 3, lip=.014); p.block([(.500, .268, .131, .15, -.287), (.535, .268, .131, .15, -.287)], '5f3d32', .05, 3, lip=.006); p.plate([(-.13, .56), (.13, .56), (.13, .71), (-.13, .71)], .424, '7d5344', .010, lambda v: (.15 - v[0], v[1], -v[2]), 1, .32)
    p.disc((.470, .690, -.235), (.55, .05, .85), .128, .050, GOLD, 12, 12, .066); p.disc((.470, .690, -.235), (.55, .05, .85), .024, .050, GOLD, 8)
    for a in range(3): q = a * 2 * pi / 3 + .5; t = lying((.470, .690, -.235), (.55, .05, .85)); bar(p, t, (0, 0), (.074 * cos(q), .074 * sin(q)), .012, .012, GOLD, -.012)
    S = lambda x, y, d=-.22: Vector(spot(cx, x, y, d)); rod(p, tuple(S(1462, 505)), tuple(S(1512, 440)), ((0, .050), (.6, .046), (1, .042)), '5f3d32', 10); rod(p, tuple(S(1505, 450)), tuple(S(1532, 415)), ((0, .056), (.15, .062), (.85, .062), (1, .056)), GOLD, 12); rod(p, tuple(S(1525, 425)), tuple(S(1582, 352)), ((0, .034), (1, .030)), GOLD, 8)
    g = Vector((-.10, -.12, 1)).normalized()
    for x, y in ((1520, 308), (1632, 412)): p.disc(tuple(S(x, y)), tuple(g), .126, .070, GOLD, 16, hole=.056)
    t = lying(tuple(S(1577, 360)), tuple(g)); p.plate([(-.085, .02), (-.02, -.085), (.085, -.02), (.02, .085)], .034, GOLD, .008, t, 1, -.034); hoop(p, tuple(S(1405, 425, -.24)), (-.1, .1, 1), .050, .016, GOLD, 12, 6)

    p.part('head', (0, .89, 0)); face(p, SKIN, ('e6965d', 'e48f57', 'e28850'), INK, '5e2420', '4a332f', .022, .040, SLIM, 1.6)
    on = scalp(p, SHORT, HAIR); rnd = random.Random(44); crop(p, on, HAIR, rnd, ((.985, 9), (1.11, 8), (1.245, 8), (1.38, 8), (1.50, 6), (1.56, 2)), face=.45, size=.122, out=.135, droop=.10, tip=.42, wild=.30)
    for (x, y, z), d, w, L in (((-.235, 1.40, .28), (-.30, -1, .30), .070, .20), ((.040, 1.41, .300), (.10, -1, .35), .082, .13), ((.150, 1.41, .290), (.5, -.8, .35), .066, .13), ((.265, 1.38, .22), (1, -.35, .3), .074, .17), ((-.300, 1.31, .20), (-.4, -1, .2), .070, .20), ((-.17, 1.57, -.02), (-.6, .8, -.1), .13, .13), ((.06, 1.57, .02), (.1, 1, -.05), .11, .10)): chunk(p, (x, y, z), d, w, w * .8, L, HAIR, rnd.uniform(.93, 1.07), .55)
    for s in (-1, 1): p.strap([((s * .235, 1.475, .335), (s * .5, .3, 1)), ((s * .345, 1.425, .235), (s, .3, .5)), ((s * .405, 1.34, .10), (s, .2, .1)), ((s * .40, 1.27, -.05), (s, .1, -.2))], .034, .012, 'a8703c' if s < 0 else '5f3f35')
    goggles(p, (0, 1.500, .352), (.12, .55, 1), lens='7f93a3', pad='4a3430', shine=('c3d0d8', '9db0bc'), bridge='4a3430', r=.98, spread=.140)
    return p.model({'cloth', SHIRT, TROUSERS})


VILLAGERS = {f.__name__.capitalize(): f for f in (pip, finn, jun, moss, bea, sol, wren, kit, zuri, ash, mina, rio, nell, oak, lumi, theo)}

if __name__ == '__main__':
    file = SITE / 'islanders.json'; models = json.loads(file.read_text())
    for i, m in enumerate(models):
        if m['name'] in (sys.argv[1:] or VILLAGERS):
            models[i] = m = VILLAGERS[m['name']]()
            print(m['name'], {n: len(q[2]) // 4 for n, q in m['parts'].items()}, sum(len(q[2]) // 4 for q in m['parts'].values()), 'triangles')
    file.write_text(json.dumps(models, separators=(',', ':')))
