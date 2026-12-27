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
from villager_box import *
from villager_kit import *
from hats import SITE


def pip():
    """The tinkerer: two big hair puffs, goggles on a red bandana, rolled sleeves, short dungarees, a gear on the belt."""
    p = Villager('Pip', '5b8088', 11); S = Sight(501); g, b, rnd = S.head, S.at, random.Random(5)
    SKIN, HAIR, HAIR2, GLOVE = 'bd6f45', '55393a', '4c3134', '8a4c36'
    SHIRT, CUFF, BIB, BELT = 'f0cda2', 'f3d3a9', '3d6460', '74412f'
    STEEL, RED, STRAP, PAD, INK = '9c9a9f', 'a54c37', '80492f', 'd0805c', '2a1a1c'
    for s in (-1, 1): trousers(p, s, 'cloth', cuff=.075); boots(p, s, '7d4c32', '8c5640', '6d402e', STITCH='c08a3c')
    limb(p, 'arm_R', -1, SHIRT, CUFF, SKIN, GLOVE, cuff=(.105, .124)); limb(p, 'arm_L', 1, SHIRT, CUFF, SKIN, GLOVE, cuff=(.105, .124))
    limb(p, 'hold_R', -1, SHIRT, CUFF, SKIN, GLOVE, E=b(352, 600, .03), G=b(262, 695, .10), cuff=(.105, .124))

    trunk(p, SHIRT, SKIN, 'cloth'); hull(p, [(.850, .098, .082, 0, .002), (.884, .088, .076, 0, .002)], SHIRT, .03, edge=.008, shade=.94)
    line(p, [(0, .860, .092), (.002, .80, .134)], 'c99a68', .8); line(p, [(-.05, .850, .100), (0, .842, .108), (.05, .850, .100)], 'c99a68', .8)
    hull(p, [(.570, .215, .152), (.690, .204, .150)], BIB, .045, edge=.012); cut(p, S, [(452, 532), (640, 528), (642, 620), (440, 632)], .150, .026, BIB, edge=.010); cut(p, S, [(515, 560), (605, 557), (608, 606), (596, 616), (528, 620), (516, 608)], .170, .012, BIB, edge=.004, shade=1.06); line(p, [b(515, 572, .182), b(605, 568, .182)], BIB, .7, .003)
    for q in (((420, 470, .07), (450, 480, .125), (478, 505, .148), (494, 545, .166)), ((557, 462, .07), (585, 472, .125), (605, 500, .148), (617, 540, .166))): cube(p, [(b(*v), .026, .012) for v in q], BIB, edge=.005)
    for x in (-.115, .115): cube(p, [((x, .885, .06), .026, .012), ((x, .895, -.04), .026, .012), ((x * .8, .800, -.135), .026, .012), ((x * .35, .680, -.150), .026, .012)], BIB, edge=.005)
    for x, y in ((492, 540), (617, 535)): cut(p, S, [(x - 19, y - 17), (x + 19, y - 18), (x + 19, y + 16), (x - 19, y + 17)], .176, .020, BRASS, edge=.007); p.ball(tuple(b(x, y, .192)), .012, 'ffd36b', 0, (1, 1, .6), fine=False)
    # fly, pockets, belt
    line(p, [b(548, 680, .1525), b(548, 730, .154), b(565, 745, .154)], shade=.66); line(p, [b(578, 680, .1525), b(576, 728, .154), b(548, 752, .152)], shade=.66); line(p, [b(500, 690, .152), b(492, 712, .154), b(468, 722, .154)], shade=.66)
    cut(p, S, [(630, 690), (668, 690), (672, 748), (640, 752), (630, 735)], .150, .016, 'cloth', edge=.005)
    girdle(p, BELT, .538, .618); cube(p, [(b(495, 625, .160), .017, .011), (b(494, 678, .163), .017, .011)], 'cloth', edge=.004); cut(p, S, [(416, 628), (446, 628), (440, 682), (408, 682)], .160, .016, '5f3325', edge=.005)
    for x in (-.11, .11): cube(p, [((x, .515, -.158), .015, .010), ((x, .645, -.158), .015, .010)], 'cloth', edge=.004)
    p.frame(b(562, 650, .166), (0, .02, 1), .036, .028, .018, .015, BRASS, r=.18); cube(p, [(b(540, 650, .168), .005, .006), (b(556, 650, .172), .005, .006)], BRASS, (0, 1, 0), edge=.002)
    c = b(632, 648, .172); hull(p, [(c.y - .045, .034, .010, c.x, c.z), (c.y + .045, .034, .010, c.x, c.z)], '4a2922', .012, edge=.004); p.frame(c, (.12, .02, 1), .030, .042, .026, .020, BRASS, r=.35)
    for w, h in ((.030, .006), (.006, .042)): hull(p, [(c.y - h, w, .008, c.x, c.z + .010), (c.y + h, w, .008, c.x, c.z + .010)], BRASS, edge=.003)
    d = Vector((-.45, 0, 1)); c = b(417, 745, .215); t = lying(c, d); p.disc(c, d, .112, .050, BRASS, 9, teeth=1, hole=.056); p.disc(tuple(c + Vector((0, .105, 0))), d, .036, .036, BRASS, 10, hole=.012)
    for i in range(3): a = 2 * pi * i / 3 + pi / 2; e, f = cos(a), sin(a); slab(p, [t(v) for v in ((-.012 * f, .012 * e, 0), (.012 * f, -.012 * e, 0), (.066 * e + .012 * f, .066 * f - .012 * e, 0), (.066 * e - .012 * f, .066 * f + .012 * e, 0))], .024, BRASS, edge=.004)
    p.plate(oval(.026, .026, 8), .036, 'ffd36b', .007, t, 1, -.012)

    p.part('head', (0, .89, 0)); p.hair = HAIR; F = g(550, 200, .33).y
    visage(p, S, SKIN, INK, HAIR, INK, (((455, 278), (478, 266), (502, 268)), ((607, 254), (626, 252), (645, 264))), F + .01, 7, ('bd6e43', 'bd6b41', 'bd683f'))
    T = g(520, 88, -.02).y; Q = lambda k: F + (T - F) * k
    hull(p, [(.950, .265, .150, 0, -.130), (1.08, .308, .190, 0, -.125), (1.26, .328, .235, 0, -.100), (F - .02, .332, .275, 0, -.060)], HAIR, .10, edge=.022, seg=2)
    hull(p, [(F - .03, .330, .312, 0, .030), (Q(.35), .326, .306, 0, .025), (Q(.72), .280, .262, 0, .010), (T, .165, .155, 0, -.01)], HAIR, .12, edge=.024, seg=2)
    hull(p, [(F + .015, .334, .318, 0, .030), (Q(.36), .331, .312, 0, .025), (Q(.62), .300, .284, 0, .014)], RED, .12, edge=.012)
    # fringe, parted; locks that frame the face
    for o, a, k in ((((520, 180, .310, .070, .036), (478, 222, .350, .062, .034), (420, 266, .330, .046, .028)), .0, 1), (((385, 232, .285, .060, .044), (386, 285, .318, .058, .044), (398, 350, .312, .042, .040)), .5, .95), (((397, 340, .300, .036, .036), (400, 400, .310, .036, .036), (402, 452, .306, .026, .028)), .4, 1.03),
                    (((590, 182, .310, .060, .036), (628, 220, .350, .052, .034), (668, 262, .335, .026, .026)), .0, 1), (((680, 215, .270, .048, .042), (694, 275, .300, .044, .040), (693, 350, .292, .032, .034)), -.5, .97), (((693, 340, .280, .032, .032), (692, 400, .290, .032, .032), (690, 438, .286, .024, .026)), -.4, 1.03)):
        lock(p, [(g(x, y, z), w, e) for x, y, z, w, e in o], HAIR, (1, 0, a), k, rnd)
    for s in (-1, 1):
        lock(p, [((s * .285, 1.24, .13), .10, .035), ((s * .315, 1.17, .12), .10, .036), ((s * .305, 1.14, .11), .08, .030)], HAIR2, (0, 0, 1), 1, rnd); lock(p, [((s * .27, 1.12, -.10), .09, .045), ((s * .30, 1.02, -.09), .085, .045), ((s * .285, .93, -.08), .06, .035)], HAIR2, (0, 0, 1), 1, rnd)
    for x in (-.19, 0, .19): lock(p, [((x, 1.12, -.29), .09, .04), ((x, 1.00, -.31), .088, .045), ((x * .95, .915 + abs(x) * .1, -.285), .065, .035)], HAIR2 if x else HAIR, k=1, rnd=rnd)
    # strap round the head, buckles, goggles
    way = [(.235, F + .055, .338), (.312, F + .030, .260), (.342, F - .025, .10), (.345, F - .105, -.09), (.305, F - .150, -.270), (.13, F - .165, -.345), (0, F - .165, -.347)]; way = [(-x, y, z) for x, y, z in way] + way[-2::-1]
    p.strap([(v, (v[0] * 1.0, .12, v[2] + .02)) for v in way], .042, .012, STRAP)
    for s in (-1, 1): c = Vector((s * .342, F + .010, .195)); o = Vector((s * .95, .20, .45)); p.frame(c, tuple(o), .036, .038, .018, .016, BRASS, up=(0, .55, .85), r=.2); p.plate([(-.005, -.034), (.005, -.034), (.005, .012), (-.005, .012)], .016, BRASS, .003, lying(c, tuple(o), (0, .55, .85)))
    M = [g(462, 113, .375), g(635, 113, .375)]; hull(p, [(M[0].y - .030, .06, .030, 0, .335), (M[0].y + .030, .06, .030, 0, .325)], '5f3325', edge=.008)
    for s, c in zip((-1, 1), M):
        n = 16; t = lying(tuple(c), unit((s * .14, .40, 1))); ring = lambda prof: [t((r * cos(2 * pi * i / n), r * sin(2 * pi * i / n), z)) for r, z in prof for i in range(n)]
        p.skin(ring([(.118, -.105), (.136, -.052), (.132, -.030), (.112, -.022)]), n, PAD); vs = []
        for i in range(n): vs += [t((r * cos(2 * pi * i / n), r * sin(2 * pi * i / n), z)) for r, z in ((.082, -.04), (.084, .024), (.108, .028), (.119, .016), (.116, -.04))]
        p.skin(vs, 5, BRASS, closed=True); p.plate(oval(.086, .086, n), .004, '3f7f7b', .010, t, 1, -.04)
        for q, col in (([(.012, .030), (.050, .012), (.058, .036), (.026, .056)], 'a9cdc6'), ([(-.045, -.052), (.012, -.060), (-.012, -.018)], '5f9d92')): p.plate(q, .0065, col, .001, t, 1, .002)
    # the two puffs: chunky curls packed round a ball, where the picture has them, then the same behind
    for s, C, own in ((-1, (208, 215), ((325, 88, 44, 52), (240, 66, 66, 50), (122, 147, 50, 58), (88, 250, 36, 48), (128, 338, 42, 44), (198, 382, 42, 28), (285, 130, 46, 56), (226, 342, 50, 46), (213, 160, 66, 60), (203, 262, 72, 60))),
                      (1, (722, 190), ((612, 76, 46, 42), (682, 48, 52, 34), (758, 92, 44, 48), (800, 182, 40, 50), (795, 268, 34, 42), (738, 335, 44, 36), (690, 215, 34, 46), (708, 112, 48, 50), (738, 268, 40, 42), (740, 178, 48, 50)))):
        first = len(p.now['v']); c = g(*C, -.13); p.ball(tuple(c), .140, HAIR2, 0, (1.0, 1.28, 1.0))
        curls(p, S, c, (.165, .235, .165), own, (HAIR, HAIR, HAIR2), rnd)
        for i in range(9):
            a = i * 2.4; e = Vector((cos(a) * .85, 1 - 2 * (i + .5) / 9, -.55 - .25 * abs(sin(a)))).normalized()
            if e.x * s < -.6: continue
            nugget(p, c + Vector((e.x * .125, e.y * .185, e.z * .125)), e, .112, .112, .085, HAIR if i % 3 else HAIR2, rnd.uniform(.94, 1.06), rnd)
        p.buns.append([first, len(p.now['v']) - 1])

    # the wrench: one flat piece with a jaw
    p.part('prop'); cut(p, S, [(208, 598), (268, 578), (345, 760), (322, 782), (288, 790), (268, 770)], .115, .046, STEEL, edge=.010); cut(p, S, [(228, 612), (262, 600), (284, 655), (250, 668)], .148, .012, STEEL, edge=.004, shade=.84); cut(p, S, [(280, 735), (310, 722), (326, 762), (300, 772)], .148, .012, STEEL, edge=.004, shade=.84)
    cut(p, S, [(163, 493), (186, 493), (196, 535), (212, 552), (234, 548), (253, 530), (244, 510), (213, 478), (222, 470), (240, 471), (276, 490), (290, 535), (276, 572), (240, 594), (200, 600), (160, 588), (139, 550), (144, 515)], .110, .075, STEEL, edge=.012)
    return p.model({'cloth', SHIRT, CUFF, BIB})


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
    cord = lambda pts, r: twine(p, pts, r, ROPE)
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
    p = Villager('Jun', 'd0605a', 23); S = Sight(447); g, b, rnd = S.head, S.at, random.Random(3)
    SKIN, HAIR, INK = 'f5b88c', '43363b', '241a1c'
    SHIRT, SHORTS, SLEEVE, BELT = 'ecd2ab', '62463b', '6d4b3d', '7a4a30'
    BAG, FLAP, STRAP, WAX = '74483a', '8d6358', '7c5236', 'c43f31'
    for s in (-1, 1): trousers(p, s, SHORTS, hem=.335, cuff=.055, wide=.94); ankles(p, s, 'ffcda4', '6a4335', '80543f', '5d3a2e', '5a392f')
    E1, G1 = b(655, 690, .02), b(690, 640, .14)
    for part, s, E, G in (('arm_R', -1, None, None), ('arm_L', 1, None, None), ('hold_L', 1, E1, G1)):
        limb(p, part, s, SLEEVE, None, SKIN, E=E, G=G, long=True, fat=.86, top=False); A = Vector((s * .215, .850, 0)); E = E or Vector((s * .287, .685, 0)); d = E - A      # the shoulder of the cape goes with the arm
        cube(p, [(A - d * .10, .060, .085), (A + d * .45, .102, .118), (A + d * 1.12, .128, .140)], 'cloth', (0, 0, 1), edge=.012, pull=(.10, .15, .1))

    trunk(p, SHIRT, SKIN, SHORTS); girdle(p, BELT); p.frame(b(519, 648, .160), (0, 0, 1), .018, .020, .012, .012, BRASS)
    cut(p, S, [(440, 560), (500, 560), (508, 660), (507, 748), (468, 750), (428, 748), (432, 660)], .165, .018, SHIRT, edge=.007); cut(p, S, [(555, 640), (580, 640), (603, 728), (572, 738)], .160, .018, SHIRT, edge=.007)
    line(p, [b(478, 600, .180), b(474, 745, .180)], 'b08a5f', .8, .003); p.ball(tuple(b(490, 678, .180)), .007, '8a6a48', 0, fine=False)
    # the long cape at the back, the short one over it in broad panels, hems cut uneven
    wob = [rnd.uniform(-1, 1) for _ in range(40)]
    def long(k, t):
        a = pi * (1.0 + t) + .34 * (1 - 2 * t); u = k / 4; n = round(t * 10); f = 1 + .075 * u * (1 if n % 2 else -1)
        w, d = .20 + .310 * u ** .85, .15 + .245 * u ** .9; y = .84 - .435 * u - (.022 * wob[n] if k == 4 else 0); return (w * f * cos(a), y, d * f * sin(a) - .035 * u)
    p.drape((5, 10), long, 'cloth', .016, .80)
    def short(k, t):
        u = k / 3; a = pi / 2 + .16 + .16 * u + (2 * pi - .56 - .70 * u) * t; n = round(t * 12); f = 1 + .085 * u * (1 if n % 2 else -1); q = max(0, sin(a))
        return ((.150 + .235 * u ** .8) * f * cos(a), .895 - .300 * u - 0.028 * u * q - (.022 * wob[n + 12] if k == 3 else 0), (.125 + .155 * u ** .8) * f * sin(a))
    p.drape((4, 12), short, 'cloth', .020)
    for q in (((548, 475, .130), (556, 560, .185), (588, 640, .215), (586, 694, .205)),): cube(p, [(b(*v), w, .012) for v, w in zip(q, (.030, .055, .060, .035))], 'cloth', edge=.006)
    # rolled collar
    for q in (((318, 478, .02), (352, 462, .100), (410, 476, .135), (462, 508, .160)), ((562, 478, .02), (540, 470, .085), (520, 482, .125), (512, 505, .155))): cube(p, [(b(*v), w, .024) for v, w in zip(q, (.036, .044, .042, .026))], 'cloth', (0, 1, 0), edge=.010, shade=1.04)
    cube(p, [((-.150, .895, -.02), .040, .026), ((-.09, .905, -.115), .044, .026), ((.09, .905, -.115), .044, .026), ((.150, .895, -.02), .040, .026)], 'cloth', (0, 1, 0), edge=.010)
    B = b(505, 525, .200); t = lying(tuple(B), (0, .16, 1)); p.disc(tuple(B), (0, .16, 1), .073, .040, BRASS, 16); p.plate(oval(.054, .054, 14), .023, '8a5a22', .001, t, 1, .01)
    for x, y in ((.011, .042), (.040, .011)): p.plate([(-x, -y), (x, -y), (x, y), (-x, y)], .031, LIGHT, .004, t, 1, .01)
    # the satchel: soft, heavy at the bottom, its flap over the front
    cube(p, [(b(492, 572, .225), .026, .009), (b(448, 640, .262), .027, .009), (b(388, 715, .300), .027, .009)], STRAP, edge=.004); cube(p, [(b(200, 672, .10), .026, .009), ((-.40, .62, .02), .026, .009), ((-.30, .80, -.06), .026, .009)], STRAP, (0, 0, 1), edge=.004)
    t = purse(p, S, ((198, 668, .170), (352, 698, .330), (328, 852, .345), (162, 812, .180)), .105, BAG, belly=.022, folds=False)
    f = [t(u, v, .008) for u, v in ((-1.03, -.02), (-.4, -.16), (.5, -.16), (.93, -.04), (1.02, .4), (1.02, 1.05), (-1.02, 1.05))]; slab(p, f, .024, FLAP, edge=.008); slab(p, [t(-1.02, 1.06, .02), t(1.02, 1.06, .02), t(1.02, 1.06, -.105), t(-1.02, 1.06, -.105)], .020, FLAP, edge=.008)
    p.letter(lambda v: t(v[0] / .135 - .05, v[1] / .135 - .02, v[2] + .046), .096, .064, .012, BRASS, 'e6a94e', '8a5a22', 'd8683c', .019)
    cut(p, S, [(374, 720), (396, 711), (412, 726), (404, 766), (364, 750)], .315, .022, BRASS, edge=.006); p.ball(tuple(b(392, 735, .340)), .014, LIGHT, 0, (1, 1, .5), fine=False)

    p.part('head', (0, .89, 0)); p.hair = HAIR; F = g(500, 190, .33).y; T = g(380, 48, -.06).y
    visage(p, S, SKIN, INK, INK, '7a3328', (((402, 253), (424, 246), (446, 248)), ((550, 236), (570, 234), (590, 242))), F + .01, -9, ('f4b387', 'f4ae81', 'f3a87b'))
    rows(p, [[Vector((w * cos(a), y, z + d * sin(a))) for a in (2 * pi * (i + .5) / 14 for i in range(14))] for y, w, d, z in ((.93, .34, .33, -.175), (1.12, .385, .36, -.155), (F - .04, .390, .375, -.120), (F - .03, .390, .455, -.085), (F + .10, .362, .425, -.085), (F + .21, .255, .310, -.100), (T, .08, .10, -.11))], HAIR, edge=.012, sharp=9)
    temples(p, HAIR, F, (-1, 1), n=3)
    # panels from the crown down: the fringe
    drop(p, HAIR, [([(g(438, 84, .16), .060, .020), (g(412, 118, .285), .076, .026), (g(398, 165, .355), .080, .030), (g(392, 243, .358), .076, .028)], -.12, 1), ([(g(470, 84, .17), .050, .020), (g(484, 112, .290), .068, .026), (g(485, 160, .365), .072, .030), (g(480, 233, .362), .064, .028)], 0, 1.06),
                   ([(g(505, 84, .17), .046, .020), (g(548, 112, .270), .066, .026), (g(574, 160, .340), .070, .030), (g(596, 230, .342), .068, .028)], .1, .97), ([(g(560, 92, .10), .050, .020), (g(610, 140, .215), .060, .026), (g(640, 190, .270), .056, .030), (g(654, 246, .270), .044, .026)], -.8, 1.02)], rnd)
    # the locks that frame the face, then all round to the neck, tips turned out
    drop(p, HAIR, [([(g(338, 190, .24), .060, .030), (g(342, 225, .300), .076, .040), (g(350, 320, .308), .078, .044), (g(354, 446, .300), .074, .038)], .25, .98), ([(g(640, 190, .20), .050, .036), (g(648, 320, .255), .050, .042), (g(650, 440, .260), .046, .036)], -.4, .95), ([(g(290, 110, .10), .060, .026), (g(262, 190, .165), .070, .034), (g(268, 262, .17), .054, .032)], .8, .94)], rnd)
    fall = [(-1.02, 8, .60, .885), (-.80, 9, 1.0, .905), (-.56, 9, .35, .870), (-.30, 9, .6, .860), (-.04, 9, .2, .872), (.22, 9, .5, .858), (.48, 9, .3, .875), (.74, 9, .8, .900), (.98, 8, .6, .925)]
    for t, w, out, low in fall:                                                          # t: 0 straight back, +-1 beside the ear
        a = -pi / 2 + t * 1.62; o = Vector((cos(a), 0, sin(a))); R = lambda y, k: Vector((o.x * (.370 + k), y, o.z * (.370 + k * 1.4) - .135)); w = w / 100
        lock(p, [(R(F + .02, -.02), w * .8, .022), (R(1.24, .018), w, .032), (R(1.06, .030 + .02 * out), w, .036), (R(low, .050 + .075 * out), w * .82, .028)], HAIR, (-o.z, 0, o.x), rnd.uniform(.92, 1.06), rnd)
    # the ribbon: from under the pin round the back
    h = lambda y, t: Vector((.465 * cos(t), y, .485 * sin(t) - .135))
    cube(p, [(h(1.330, 2.75), .040, .012), (h(1.255, 3.05), .042, .012), (h(1.185, 3.45), .046, .012), (h(1.160, 4.0), .046, .012), (h(1.150, 4.71), .046, .012), (h(1.160, 5.4), .046, .012), (h(1.185, 5.97), .046, .012), (h(1.255, 6.37), .042, .012)], 'cloth', (0, 1, 0), edge=.005)
    p.letter(lying(tuple(g(276, 182, .275)), (-.55, .24, .80), (-.24, 1, 0)), .108, .078, .024, BRASS, 'e0a05c', '6d3c22', 'd8563c', .020)

    p.part('prop'); o = (b(601, 508, .19), b(746, 450, .17), b(790, 568, .17), b(650, 632, .19)); c = sum(o, Vector()) / 4; X = ((o[1] + o[2]) - (o[0] + o[3])) / 4; Y = ((o[0] + o[1]) - (o[2] + o[3])) / 4; N = X.cross(Y).normalized()
    p.letter(lambda v: tuple(c + X * (v[0] / .128) + Y * (v[1] / .096) + N * v[2]), .128, .096, .010, 'f3d6a6', 'f3d6a6', 'a87448', WAX, .038)
    return p.model({'cloth', SHIRT, SHORTS, SLEEVE})


def moss():
    """The forager: a green hood with a sprout, dark curls, a torn cape, and a basket of toadstools on the back."""
    p = Villager('Moss', '7f8f45', 41); S = Sight(484); g, b, rnd = S.head, S.at, random.Random(6)
    SKIN, HAIR, INK, SHIRT, VEST, SHORTS, BELT, GLOVE = 'bd7044', '56403f', '2a1a1c', 'ecd3ac', '87903f', '7c5e48', '74432f', '7f4a37'
    for s in (-1, 1): trousers(p, s, SHORTS, hem=.296, wide=1.0); ankles(p, s, 'dc9464', '7a4a38', '8a5643', '6b4032', '5a392f'); p.tube([(s * .182 + x, y, z) for x, y, z in ((-.075, .165, .072), (-.05, .195, .078), (.05, .195, .078), (.075, .165, .072))], .007, 'e0a030', 6)
    limb(p, 'arm_R', -1, SHIRT, 'f0dcbd', SKIN, GLOVE, E=b(362, 628, .02), G=b(338, 722, .09), cuff=(.115, .132), big=1.12); limb(p, 'arm_L', 1, SHIRT, None, SKIN, GLOVE, G=b(702, 712, .07), big=1.12, top=False); A, E = Vector((.215, .860, 0)), Vector((.300, .680, .005)); d = E - A
    cube(p, [(A - d * .12, .060, .090), (A + d * .45, .106, .120), (A + d * 1.15, .128, .138)], 'cloth', (0, 0, 1), edge=.010, pull=(.12, .2, .1))
    trunk(p, VEST, SKIN, SHORTS); girdle(p, BELT, .528, .618); p.frame(b(567, 662, .166), (0, .02, 1), .040, .036, .020, .018, BRASS, r=.18); cube(p, [(b(548, 662, .168), .006, .006), (b(565, 662, .172), .006, .006)], BRASS, (0, 1, 0), edge=.002)
    cut(p, S, [(530, 575), (562, 575), (562, 628), (530, 628)], .134, .016, SHIRT); p.ball(tuple(b(548, 605, .150)), .007, '9a6a3c', 0, fine=False); line(p, [b(495, 565, .137), b(495, 598, .140), b(508, 602, .140)], VEST, .6)
    for q in (((445, 505, .100), (462, 550, .146), (442, 625, .158)), ((548, 560, .160), (590, 595, .158), (636, 640, .150)), ((585, 515, .100), (612, 560, .140), (628, 625, .150))): cube(p, [(b(*v), .026, .010) for v in q], BELT, edge=.004)
    for q in ([(484, 694), (530, 690), (505, 803), (470, 797)], [(601, 692), (638, 690), (652, 788), (607, 793)]): cut(p, S, q, .152, .024, '7d6a3c', edge=.006)
    cut(p, S, [(440, 635), (484, 633), (482, 700), (440, 705)], .160, .016, '6a3d2c', edge=.005); t = purse(p, S, ((420, 692, .190), (478, 700, .225), (468, 798, .235), (404, 786, .195)), .030, '86543f', belly=.008, folds=False)
    p.tube([tuple(t(.25 * cos(a), .55 + .22 * sin(a), .008)) for a in (2 * pi * i / 10 for i in range(11))], .0055, BRASS, 5); p.tube([tuple(t(*v, .008)) for v in ((0, .33), (.10, -.25), (.02, -.55), (-.30, -.52), (-.36, -.30))], .007, BRASS, 5)
    # cape with a torn hem, basket behind it
    torn = [rnd.uniform(-.055, .055) for _ in range(17)]
    def long(k, t):
        a = pi * (1.0 + t) + .30 * (1 - 2 * t); u = k / 4; n = round(t * 14); f = 1 + .06 * u * (1 if n % 2 else -1); w, d = .20 + .225 * u ** .85, .15 + .165 * u ** .9
        return (w * f * cos(a), .86 - .56 * u + (torn[n] if k == 4 else 0), d * f * sin(a) - .02 * u)
    p.drape((5, 14), long, 'cloth', .016, .84)
    for q, w in ((((375, 480, .02), (330, 530, -.01), (285, 640, -.02), (232, 790, -.03)), (.060, .075, .070, .050)), (((590, 500, .08), (640, 570, .125), (690, 672, .130)), (.045, .062, .060))): cube(p, [(b(*v), e, .012) for v, e in zip(q, w)], 'cloth', (1, 0, .5) if len(w) > 3 else (1, 0, 0), edge=.006, pull=(.6, .2, .1))
    for q in (((330, 505, -.02), (385, 488, .080), (460, 495, .140), (522, 520, .170)), ((655, 520, .0), (630, 508, .080), (590, 505, .130), (550, 522, .165))): cube(p, [(b(*v), w, .028) for v, w in zip(q, (.050, .060, .044, .020))], 'cloth', (0, 1, 0), edge=.012, pull=(.3, .2, 0))
    B = b(535, 535, .195); q = lying(tuple(B), (0, .14, 1)); p.disc(tuple(B), (0, .14, 1), .060, .040, BRASS, 14); p.plate(oval(.046, .046, 12), .023, 'e8b04a', .003, q, 1, .01); p.plate(star(.030, .5), .029, LIGHT, .003, q, 1, .01)
    c = Vector((-.385, .50, -.400)); W, D = '8a5a3a', '6f452c'
    ring = lambda y, r: [(c.x + r * cos(2 * pi * i / 14), c.y + y, c.z + r * .86 * sin(2 * pi * i / 14)) for i in range(14)]
    p.skin(ring(-.170, .100) + ring(-.165, .115) + ring(.17, .165) + ring(.17, .140) + ring(.11, .135), 14, D)
    for j in range(6):
        y = -.140 + .058 * j; r = .118 + .050 * (y + .17) / .34; m = 10
        for i in range(m): a = 2 * pi * (i + .5 * (j % 2)) / m; t = lying((c.x + r * cos(a), c.y + y, c.z + r * .86 * sin(a)), (cos(a), -.12, sin(a))); w = pi * r / m * .95; p.plate([(-w, -.026), (w, -.026), (w, .026), (-w, .026)], .014, W, .006, t, rnd.uniform(.85, 1.08), -.01)
    for x, z, y, r, h, tilt in ((-.02, .03, .13, .155, .34, -.12), (-.105, .02, .13, .088, .16, -.25), (.085, .07, .13, .092, .20, .12)):            # toadstools
        o = Vector((c.x + x, c.y + y, c.z + z)); top = o + Vector((tilt * h, h, 0)); p.tube([tuple(o), tuple(o.lerp(top, .5) + Vector((-tilt * .03, 0, 0))), tuple(top)], r * .34, 'eadcc4', 8, (1.25, .85)); m = lambda v, k=top: (k.x + v[0] + v[1] * tilt, k.y + v[1], k.z + v[2])
        dome = [(-.18, .80), (-.22, 1.0), (.10, .98), (.45, .74), (.72, .40), (.82, .10)]; p.loft([(q * r, w * r, w * r) for q, w in dome], 'c8413a', 10, 2, m, shade=[.7, .9, 1, 1, 1, 1])
        for a, q, w in ((.3, .22, .90), (1.4, .28, .86), (2.5, .18, .92), (3.7, .25, .88), (4.9, .22, .9), (.9, .56, .60), (2.9, .58, .58), (5.2, .55, .62)): p.ball(m((w * r * cos(a), q * r, w * r * sin(a))), r * .19, 'f6e6d0', 0, (1 - .6 * abs(cos(a)) * w, .8 - .5 * q, 1 - .6 * abs(sin(a)) * w), False)

    p.part('head', (0, .89, 0)); p.hair = HAIR; F = g(540, 225, .33).y
    visage(p, S, SKIN, INK, '4a3030', '4a211c', (((434, 276), (458, 266), (484, 262)), ((590, 252), (612, 249), (632, 256))), F + .01, 4, ('bd6e43', 'bd6c41', 'be6a3f'), wide=.011)
    hull(p, [(F - .04, .250, .235, 0, .092), (F + .07, .240, .225, 0, .090), (F + .15, .17, .17, 0, .05)], HAIR, .08, edge=.02, shade=.86); hull(p, [(1.05, .262, .11, 0, .04), (F, .268, .14, 0, .06)], HAIR, .05, edge=.02, shade=.8)
    tufts(p, S, HAIR, [(545, 100, .058, 545, 122, .068, 548, 160, .056, .001), (606, 118, .038, 612, 132, .046, 612, 165, .038, .001), (445, 168, .056, 452, 205, .080, 448, 258, .054), (545, 158, .078, 553, 192, .088, 552, 252, .066), (625, 160, .054, 640, 190, .062, 648, 246, .046), (670, 150, .044, 694, 185, .046, 690, 232, .036, -.5), (690, 225, .050, 712, 275, .056, 700, 320, .040, -.7),
                         (375, 205, .056, 385, 262, .060, 385, 292, .036, .7), (362, 280, .044, 368, 322, .046, 380, 357, .028, .7), (675, 300, .036, 678, 325, .036, 672, 350, .024, -.7)], rnd)
    # the hood: a shell from the rim round the back, the rim where the picture has it
    rim = [g(*v) for v in ((562, 70, .270), (640, 122, .265), (668, 172, .250), (692, 320, .235), (712, 425, .195), (660, 480, .150), (550, 508, .160), (430, 458, .200), (335, 416, .185), (316, 350, .170), (352, 300, .200), (405, 205, .240), (458, 128, .262))]; m = sum(rim, Vector()) / len(rim)
    def back(k, z, drop=0, up=.95): return [Vector((m.x * 0 + (v.x - 0) * k, m.y + (v.y - m.y) * k * (up if v.y > m.y else 1) - drop, z + (v.z - m.z) * .5)) for v in rim]
    inner = [m + (v - m) * .93 + Vector((0, 0, -.012)) for v in rim]; deep = [m + (v - m) * .95 + Vector((0, 0, -.26)) for v in rim]
    rows(p, [deep, inner, rim, back(1.08, .09), back(1.19, -.18, -.01), back(1.15, -.42, .0), back(.80, -.60, .03), back(.25, -.66, .04)], 'cloth', edge=.010, sharp=14)
    line(p, [v + (v - m).normalized() * .004 for v in back(1.09, .035)] + [back(1.09, .035)[0]], shade=.6, r=.004)
    a = g(328, 148, -.20); q = g(312, 88, -.20); p.tube([tuple(a), tuple(a.lerp(q, .5) + Vector((.012, 0, 0))), tuple(q), tuple(g(290, 72, -.20))], .022, '9db83a', 7, (1.2, .8))
    for o, c in ((((300, 78), (270, 52), (235, 40), (200, 60), (172, 100), (215, 102), (262, 96)), 'b9c93f'), (((312, 88), (310, 50), (330, 22), (365, 12), (412, 20), (395, 48), (355, 70)), 'b3c53b')): cut(p, S, o, -.19, .030, c, head=True, edge=.010)
    line(p, [g(295, 80, -.165), g(262, 58, -.165), g(232, 58, -.165)], 'b9c93f', .6, .003); line(p, [g(318, 72, -.165), g(350, 36, -.165), g(382, 26, -.165)], 'b3c53b', .6, .003)
    return p.model({'cloth', SHIRT, VEST, SHORTS})


def bea():
    """The aviator: a purple cap with fur flaps and goggles, a long braid, a cream scarf, and a wing to try out."""
    p = Villager('Bea', '80527f', 51); S = Sight(417); g, b, rnd = S.head, S.at, random.Random(9)
    SKIN, HAIR, INK, COAT, CUFF, TROUSERS, BELT, FUR, SCARF, HAND = 'c17a50', '54393f', '2a1a1c', '70493a', 'd9c0a2', '745f75', '8a5535', 'e6d0ae', 'f3dcb0', 'd08c5a'
    for s in (-1, 1):
        q = lambda x: s * x; p.part('leg_R' if s < 0 else 'leg_L', (q(.122), .42, 0))
        hull(p, [(.225, .108, .118, q(.166), -.004), (.262, .140, .152, q(.166), .0), (.325, .152, .172, q(.164), .004), (.400, .136, .160, q(.140), 0), (.470, .112, .140, q(.114), 0)], TROUSERS, .045, edge=.014); line(p, [(q(.176), .42, .163), (q(.196), .325, .180), (q(.186), .262, .158), (q(.180), .23, .122)], TROUSERS, .72)
        hull(p, [(.12, .086, .090, q(.180), -.034), (.250, .086, .090, q(.172), -.022)], '3f3d50', .02, edge=.010); boots(p, s, '7f4c36', '8d5740', '5c3a2f', top=.185, straps=False, flap=False)
        cube(p, [((q(.182) - .070, .176, .058), .020, .010), ((q(.182) - .052, .176, .080), .022, .012), ((q(.182) + .052, .176, .080), .022, .012), ((q(.182) + .070, .176, .058), .020, .010)], 'd3922f', (0, 1, 0), edge=.004)
    R = dict(E=b(262, 612, .01), G=b(203, 700, .07)); limb(p, 'arm_R', -1, COAT, CUFF, SKIN, HAND, cuff=(.100, .122), **R); L = lambda v: (-v.x, v.y, v.z); limb(p, 'arm_L', 1, COAT, CUFF, SKIN, HAND, cuff=(.100, .122), E=L(R['E']), G=L(R['G']))
    limb(p, 'hold_L', 1, COAT, CUFF, SKIN, HAND, cuff=(.090, .112), E=b(612, 640, .0), G=b(680, 652, .13))
    trunk(p, COAT, SKIN, TROUSERS); girdle(p, BELT, .540, .618); p.frame(b(473, 645, .162), (0, 0, 1), .030, .030, .014, .012, 'c07c38', r=.2)
    for y in (556, 588): p.ball(tuple(b(470, y, .145)), .012, BRASS, 0, (1, 1, .7), fine=False)
    line(p, [b(418, 552, .142), b(440, 555, .142), b(444, 595, .144), b(470, 605, .144)], COAT, .6); cube(p, [((-.13, .60, -.14), .10, .012), ((-.17, .48, -.18), .11, .012), ((-.22, .32, -.20), .08, .012)], COAT, edge=.006); cube(p, [((.13, .60, -.14), .10, .012), ((.15, .48, -.18), .11, .012), ((.17, .34, -.20), .08, .012)], COAT, edge=.006)
    line(p, [b(462, 672, .152), b(462, 720, .153), b(485, 735, .153)], TROUSERS, .66); line(p, [b(424, 672, .152), b(414, 700, .153), b(400, 712, .153)], TROUSERS, .66)
    # scarf: two rolls and two tails, the long one with a fringe
    coil(p, b(430, 505, .20).y, .238, .205, .046, .036, SCARF, z=.004, dip=.018, rnd=rnd); coil(p, b(430, 452, .18).y, .198, .178, .044, .036, SCARF, z=.004, dip=.008, rnd=rnd, shade=1.03)
    cube(p, [(b(385, 520, .185), .050, .016), (b(382, 588, .180), .052, .016)], SCARF, edge=.007); cube(p, [(b(522, 535, .195), .046, .018), (b(532, 610, .195), .066, .018), (b(548, 678, .192), .078, .018)], SCARF, edge=.007, pull=(.4, -.2, 0))
    for i in range(5): a, c = b(512 + 18 * i, 674, .194), b(516 + 21 * i, 733 - 2 * (i % 2), .196); cube(p, [(a, .0145, .015), (c, .0165, .015)], SCARF, edge=.005, shade=1 - .05 * (i % 2))
    # pouch
    t = purse(p, S, ((305, 668, .180), (382, 684, .265), (362, 785, .275), (276, 764, .190)), .050, '8a5636', belly=.012, folds=False)
    slab(p, [t(u, v, .006) for u, v in ((-1.03, .10), (-.7, -.08), (.7, -.08), (1.03, .10), (1.03, 1.04), (-1.03, 1.04))], .016, '74452f', edge=.006); p.frame(tuple(t(-.05, .0, .026)), tuple(t(0, 0, 1) - t(0, 0, 0)), .010, .022, .013, .010, BRASS, r=.6); cut(p, S, [(338, 625), (390, 622), (380, 672), (340, 668)], .162, .014, '74452f', edge=.004); p.tube([tuple(b(*v)) for v in ((345, 668, .225), (347, 648, .200), (360, 637, .190), (362, 655, .195))], .010, BRASS, 6)

    p.part('head', (0, .89, 0)); p.hair = HAIR; F = g(480, 190, .33).y; T = g(370, 38, -.08).y
    visage(p, S, SKIN, INK, HAIR, INK, (((376, 271), (398, 261), (424, 256)), ((516, 249), (534, 244), (554, 250))), F + .01, -6, ('c17848', 'c2764a', 'c37449'))
    hull(p, [(.94, .262, .150, 0, -.130), (1.10, .300, .200, 0, -.125), (F - .02, .312, .27, 0, -.05)], HAIR, .09, edge=.02); hull(p, [(F - .01, .275, .10, 0, .245), (F + .08, .27, .10, 0, .235)], HAIR, .05, edge=.02, shade=.9)
    # parted hair, long waves in front of the ears
    drop(p, HAIR, [([(g(468, 180, .315), .066, .036), (g(432, 212, .352), .066, .034), (g(388, 256, .335), .040, .026)], 0, 1), ([(g(420, 190, .30), .070, .040), (g(385, 215, .345), .060, .036), (g(350, 262, .330), .044, .028)], .2, .97), ([(g(505, 182, .315), .046, .034), (g(545, 212, .345), .050, .034), (g(584, 254, .322), .030, .026)], 0, 1),
                   ([(g(345, 200, .27), .070, .046), (g(325, 268, .315), .068, .046), (g(318, 340, .315), .058, .044)], .35, 1.02), ([(g(318, 300, .29), .056, .046), (g(312, 370, .325), .070, .050), (g(290, 452, .30), .042, .040)], .35, .96), ([(g(268, 330, .20), .050, .040), (g(262, 400, .23), .058, .044), (g(262, 468, .22), .042, .036)], .6, .92),
                   ([(g(590, 215, .26), .046, .040), (g(606, 268, .285), .046, .042), (g(606, 320, .27), .036, .036)], -.5, 1), ([(g(606, 300, .24), .038, .040), (g(622, 362, .265), .046, .044), (g(606, 414, .25), .030, .034)], -.6, 1.04), ([(g(584, 370, .22), .036, .036), (g(588, 415, .23), .036, .036), (g(580, 448, .22), .024, .030)], -.5, .92)], rnd)
    for x, y, z, rx, ry in ((190, 470, -.06, 46, 36), (228, 500, -.02, 44, 40), (145, 522, -.06, 42, 42)): nugget(p, g(x, y, z), (-.55, -.35, .6), rx / 500, ry / 500, .06, HAIR, 1, rnd)
    p.ball(tuple(g(103, 552, -.05)), .040, 'a86ba8', 1, (.8, 1, 1), fine=False)
    for x, y, d in ((78, 512, (-.5, .8, .3)), (50, 556, (-1, 0, .3)), (82, 600, (-.4, -.9, .3))): nugget(p, g(x, y, -.05), d, .058, .058, .055, HAIR, 1, rnd)
    # cap of soft panels, strap, flaps edged with fur
    P = [[Vector((w * cos(a), y + (rnd.uniform(-.008, .008) if 0 < k < 6 else 0), z + d * sin(a))) for a in (2 * pi * (i + .5) / 12 for i in range(12))] for k, (y, w, d, z) in enumerate(((1.08, .31, .21, -.175), (F - .10, .362, .335, -.130), (F - .02, .368, .418, -.062), (F + .08, .368, .420, -.068), (F + .18, .315, .365, -.078), (F + .25, .205, .245, -.09), (T, .07, .08, -.10)))]
    rows(p, P, 'cloth', edge=.010, sharp=9)
    for i in (1, 4, 7, 10): line(p, [r[i] + (r[i] - Vector((0, 1.2, -.06))).normalized() * .001 for r in P[2:6]], shade=.70, r=.003)
    Y = lambda k: F + k; way = [(.20, Y(.085), .350), (.318, Y(.055), .240), (.377, Y(-.010), .04), (.374, Y(-.075), -.15), (.300, Y(-.115), -.345), (.13, Y(-.130), -.456), (0, Y(-.130), -.470)]; way = [(-x, y, z) for x, y, z in way] + way[-2::-1]; p.strap([(v, (v[0], .10, v[2] + .05)) for v in way], .040, .014, '5a3a30')
    for s in (-1, 1):
        cube(p, [(Vector((s * .388, Y(-.020), .055)), .044, .012), (Vector((s * .400, Y(-.052), -.05)), .045, .013), (Vector((s * .396, Y(-.085), -.160)), .046, .012)], 'b06f32', (0, 1, 0), edge=.005); cube(p, [(Vector((s * .396, Y(-.018), .062)), .048, .012), (Vector((s * .398, Y(-.024), .040)), .048, .013)], BRASS, (0, 1, 0), edge=.004)
        m = lambda x, y, X: Vector((s * -1, 1, 1)) * S.ear(x, y, X)
        slab(p, [m(x, y, X) for x, y, X in ((250, 235, -.355), (232, 330, -.395), (204, 420, -.475), (92, 420, -.560), (80, 385, -.560), (112, 300, -.490), (150, 235, -.400))][::-s], .040, 'cloth', edge=.012)
        for i, (x, y, X) in enumerate(((282, 250, -.350), (264, 295, -.375), (248, 340, -.400), (232, 385, -.425), (206, 432, -.485), (160, 442, -.525), (118, 432, -.560), (86, 408, -.585), (82, 366, -.575), (102, 322, -.525))):
            nugget(p, m(x, y, X + .035), (s * .8, 0, .5), .062, .062, .058, FUR, rnd.uniform(.95, 1.05), rnd, tip=.72)
    M = [g(365, 116, .385), g(533, 112, .385)]; hull(p, [(M[0].y - .030, .06, .030, 0, .350), (M[0].y + .030, .06, .030, 0, .340)], '5a3a30', edge=.008)
    for s, c in zip((-1, 1), M): goggle(p, c, (s * .14, .36, 1), BRASS, '6f5f72', '6b4433', 1.06, ('b9a9bd', '85748a'))

    # the wing: wooden rods and sails between them
    p.part('prop'); W, SAIL = 'b5713a', 'f3dcb4'; z = .20; cut(p, S, [(560, 574), (725, 478), (668, 592)], z, .010, SAIL, edge=.002); cut(p, S, [(668, 592), (728, 478), (790, 604)], z, .010, SAIL, edge=.002, shade=.96); cut(p, S, [(745, 478), (905, 522), (898, 548), (862, 565), (800, 600)], z, .010, SAIL, edge=.002)
    for x0, y0, x1, y1, r in ((735, 458, 545, 580, .017), (740, 455, 912, 528, .017), (545, 578, 795, 614, .014), (722, 480, 666, 592, .013), (733, 470, 792, 612, .016)): rod(p, tuple(b(x0, y0, z)), tuple(b(x1, y1, z)), ((0, r), (1, r)), W, 7)
    cut(p, S, [(712, 440), (735, 434), (755, 442), (755, 468), (735, 478), (712, 468)], z - .02, .050, W, edge=.008); rod(p, tuple(b(702, 596, z)), tuple(b(634, 722, .13)), ((0, .026), (1, .028)), '8a4f33', 8); cut(p, S, [(662, 604), (728, 604), (720, 628), (668, 630)], z - .03, .05, '8a4f33', edge=.008)
    return p.model({'cloth', COAT, CUFF, TROUSERS, SCARF})


def sol():
    """The blacksmith: a cloud of pale curls, a red leather apron with an anvil, long gloves, a riveted hammer."""
    p = Villager('Sol', 'b74a33', 61); S = Sight(414, -29, -45); g, b, rnd = S.head, S.at, random.Random(12)
    SKIN, HAIR, HAIR2, INK, SHIRT, CUFF, DARK, GLOVE, STEEL = '8b4c35', 'ecd3b2', 'e3c7a6', '1f1416', '504c57', 'e0cba9', '57403a', '684a3d', '8a7158'
    for s in (-1, 1): trousers(p, s, DARK, hem=.262, cuff=.05); boots(p, s, '6a4638', '7d5546', '5d3e33', top=.32)
    R = dict(E=b(272, 578, .01), G=b(203, 700, .07)); limb(p, 'arm_R', -1, SHIRT, CUFF, SKIN, GLOVE, cuff=(.105, .124), big=1.08, **R); L = lambda v: (-v.x, v.y, v.z); limb(p, 'arm_L', 1, SHIRT, CUFF, SKIN, GLOVE, cuff=(.105, .124), big=1.08, E=L(R['E']), G=L(R['G']))
    for s, k in ((-1, 'arm_R'), (1, 'arm_L')): p.part(k, (s * .36, .816, 0)); G = Vector((s * -R['G'].x, *R['G'][1:])); f = (G - Vector((s * -R['E'].x, *R['E'][1:]))).normalized(); cube(p, [(G - f * .125, .092, .086), (G - f * .02, .090, .086)], GLOVE, (0, 0, 1), edge=.014)
    limb(p, 'hold_L', 1, SHIRT, CUFF, SKIN, '7a4b39', cuff=(.090, .112), E=b(566, 600, -.02), G=b(630, 592, .13), big=1.1)
    trunk(p, SHIRT, SKIN, DARK); coil(p, b(425, 452, .10).y, .098, .092, .018, .012, CUFF, n=10); cube(p, [(b(442, 455, .125), .008, .006), (b(442, 478, .138), .004, .005)], CUFF, edge=.002)
    # the apron: bib, belt, a skirt that wraps round the front
    cut(p, S, [(358, 500), (535, 494), (548, 560), (564, 650), (343, 660), (352, 560)], .142, .032, 'cloth', edge=.010); a, c = b(350, 850, .19).x, b(612, 838, .14).x; d, e = b(352, 670, .16).x, b(568, 660, .13).x; hull(p, [(b(480, 848, .2).y, (c - a) / 2, .115, (a + c) / 2, .085), (b(480, 660, .17).y, (e - d) / 2, .090, (d + e) / 2, .078)], 'cloth', .05, edge=.012)
    line(p, [b(482, 620, .176), b(480, 536, .176)], shade=.7); line(p, [(b(486, 790, .2).x, b(486, 790, .2).y, .1975), (b(488, 848, .2).x, b(488, 848, .2).y, .2015)], shade=.66)
    girdle(p, '8f3a2b', .536, .612, .010); cut(p, S, [(412, 540), (508, 535), (512, 592), (500, 605), (430, 610), (415, 596)], .172, .014, 'cloth', edge=.005, shade=.96)
    for q in (((315, 418, .03), (352, 440, .115), (372, 470, .145), (390, 512, .168)), ((462, 408, .03), (492, 430, .110), (506, 465, .142), (514, 508, .168))): cube(p, [(b(*v), .030, .012) for v in q], 'cloth', edge=.005)
    for x in (-.12, .12): cube(p, [((x, .885, .04), .030, .012), ((x, .893, -.05), .030, .012), ((x * .7, .790, -.138), .030, .012), ((x * .3, .60, -.155), .030, .012)], 'cloth', edge=.005)
    for x, y in ((392, 514), (514, 508)): cut(p, S, [(x - 17, y - 17), (x + 17, y - 18), (x + 18, y + 8), (x + 8, y + 22), (x - 8, y + 22), (x - 18, y + 8)], .178, .020, BRASS, edge=.007); p.ball(tuple(b(x, y, .194)), .013, 'ffd36b', 0, (1, 1, .6), fine=False)
    z = .196; cut(p, S, [(404, 682), (562, 676), (564, 768), (550, 781), (424, 789), (406, 772)], z, .020, 'cloth', edge=.007, shade=.95); cut(p, S, [(402, 640), (552, 634), (554, 672), (404, 682)], .178, .030, 'a8432f', edge=.007); rod(p, tuple(b(406, 672, .220)), tuple(b(552, 662, .220)), ((0, .012), (.03, .015), (.97, .015), (1, .012)), BRASS, 7)
    cut(p, S, [(432, 708), (456, 706), (458, 703), (540, 700), (522, 724), (511, 740), (524, 764), (464, 768), (477, 746), (470, 729), (446, 724)], z + .018, .016, BRASS, edge=.004)
    for x, y in ((412, 776), (552, 770)): p.ball(tuple(b(x, y, z + .018)), .005, '6a2a20', 0, fine=False)
    c = b(340, 656, .200); p.disc(tuple(c), (-.25, 0, 1), .068, .044, BRASS, 12, hole=.040)
    cube(p, [(b(322, 685, .205), .022, .010), (b(272, 805, .225), .040, .010)], 'dcc3a4', edge=.004, pull=(.4, .1, 0)); cube(p, [(b(334, 685, .215), .020, .010), (b(312, 830, .238), .036, .010)], 'dcc3a4', edge=.004, shade=1.04, pull=(.4, -.1, 0))

    p.part('head', (0, .89, 0)); p.hair = HAIR; F = g(440, 135, .33).y; C = g(366, 172, -.01)
    visage(p, S, SKIN, INK, '3a2622', INK, (((334, 228), (360, 226), (386, 222)), ((488, 215), (512, 213), (534, 210))), F + .02, -3, wide=.011, bold=1.45)
    temples(p, HAIR2, F, k=.9)
    hull(p, [(1.0, .27, .17, 0, -.13), (1.2, .31, .22, 0, -.12), (F, .31, .27, 0, -.05)], HAIR2, .09, edge=.02, shade=.8); hull(p, [(F - .01, .29, .30, 0, .02), (F + .10, .27, .28, 0, .01), (F + .18, .15, .16, 0, 0)], HAIR2, .09, edge=.02, shade=.85)
    mop(p, S, C, (.385, .315, .385), ((335, 40, 40, 26), (430, 40, 44, 36), (270, 68, 48, 40), (515, 78, 48, 40), (212, 112, 40, 38), (360, 84, 44, 38), (588, 142, 40, 44), (145, 168, 36, 38), (440, 104, 46, 42), (285, 126, 44, 40), (145, 232, 32, 34), (520, 142, 44, 36), (596, 218, 30, 34), (205, 182, 46, 44), (362, 150, 42, 38), (282, 192, 38, 40), (155, 285, 30, 32), (200, 256, 38, 36), (250, 254, 32, 36), (574, 268, 18, 22), (188, 340, 22, 34), (236, 372, 40, 22)), (HAIR, HAIR2), rnd, 24, .105, .075, low=-.85)

    # hammer: a riveted iron head on a wooden handle
    p.part('prop'); H = '6e4032'; rod(p, tuple(b(658, 440, .13)), tuple(b(588, 688, .12)), ((0, .034), (.5, .034), (1, .026)), H, 8); cut(p, S, [(628, 436), (686, 458), (676, 482), (618, 462)], .09, .085, '5a372c', edge=.010)
    o = [(600, 316), (626, 308), (782, 370), (792, 394), (752, 478), (726, 482), (580, 412), (566, 390)]; cut(p, S, o, .045, .170, '7a5a4c', edge=.016); cut(p, S, [(612, 334), (745, 388), (716, 466), (582, 402)], .160, .014, STEEL, edge=.005)
    for x, y in ((628, 346), (610, 384), (720, 382), (698, 424)): p.ball(tuple(b(x, y, .176)), .013, BRASS, 0, (1, 1, .7), fine=False)
    cut(p, S, [(764, 396), (776, 394), (780, 402), (755, 458), (744, 458), (742, 450)], .160, .012, BRASS, edge=.003); rod(p, tuple(b(674, 325, .10)), tuple(b(734, 350, .10)), ((0, .016), (1, .016)), H, 7)
    return p.model({'cloth', SHIRT, CUFF, DARK})


def wren():
    """The gardener: copper waves and a long braid under a wide straw hat with daisies, a green dress, a brass watering can."""
    p = Villager('Wren', '8ea06c', 71); S = Sight(436, 0, -18); g, b, rnd = S.head, S.at, random.Random(4)
    SKIN, HAIR, INK, SHIRT, BELT, STRAW, EDGE, LEAF = 'f3b58e', 'c8653b', '2a1a1c', 'f0d5b0', '7a4c34', 'e8b45e', 'cf9f52', '6b7f38'
    for s in (-1, 1): p.part('leg_R' if s < 0 else 'leg_L', (s * .122, .42, 0)); ankles(p, s, 'e9d6b6', '7a4a38', '8a5645', '69402f')
    R = dict(E=b(328, 596, .02), G=b(282, 712, .06)); L = dict(E=(-R['E'].x, *R['E'][1:]), G=(-R['G'].x, *R['G'][1:])); H = dict(E=b(585, 560, -.02), G=b(642, 606, .12))
    for part, s, o in (('arm_R', -1, R), ('arm_L', 1, L), ('hold_L', 1, H)):
        limb(p, part, s, SHIRT, SHIRT, SKIN, cuff=(.070, .108), top=False, big=1.06, **o); A = Vector((s * .170, .850, 0)); E = Vector(o['E']); d = E - A; cube(p, [(A - d * .05, .070, .060), (A + d * .30, .112, .104), (A + d * .72, .142, .132), (A + d * .98, .092, .088)], SHIRT, (0, 0, 1), edge=.018, pull=(.16, .1, .1))
    trunk(p, SHIRT, SKIN); skirt(p, ((.670, .200, .146), (.54, .245, .188), (.32, .335, .275), (.140, .405, .330)), 'cloth', 10, .050)
    hull(p, [(.58, .205, .148), (.78, .192, .140)], 'cloth', .045, edge=.010); cut(p, S, [(428, 512), (556, 505), (568, 596), (418, 606)], .148, .022, 'cloth', edge=.007); line(p, [b(503, 507, .172), b(503, 592, .172)], shade=.7)
    for y in (515, 553): p.ball(tuple(b(503, y, .170)), .012, BRASS, 0, (1, 1, .6), fine=False)
    line(p, [b(455, 480, .118), b(480, 492, .134), b(503, 478, .128), b(512, 490, .134)], 'c99a68', .85); line(p, [b(498, 486, .132), b(498, 506, .138)], 'c99a68', .85)
    girdle(p, BELT, b(490, 626, .15).y, b(490, 588, .15).y, .002); p.ball(tuple(b(517, 600, .155)), .008, 'b9763c', 0, (1, 1, .6), fine=False)
    for q in (((375, 452, .05), (418, 478, .125), (445, 520, .165), (455, 588, .172)), ((512, 448, .06), (536, 472, .125), (547, 515, .165), (552, 588, .170))): cube(p, [(b(*v), .026, .011) for v in q], '7d5a3c', edge=.005)
    for x in (-.11, .11): cube(p, [((x, .885, .06), .026, .011), ((x, .895, -.04), .026, .011), ((x * .8, .800, -.150), .026, .011), ((x * .5, .62, -.160), .026, .011)], '7d5a3c', edge=.005)
    for x, y in ((450, 522), (545, 518)): cut(p, S, [(x - 15, y - 15), (x + 15, y - 15), (x + 16, y + 8), (x + 6, y + 18), (x - 6, y + 18), (x - 16, y + 8)], .176, .016, 'b9742c', edge=.005); p.ball(tuple(b(x, y, .190)), .015, BRASS, 0, (1, 1, .6), fine=False)
    cube(p, [(b(457, 582, .178), .026, .011), (b(460, 636, .205), .023, .011)], '8a5838', edge=.005); p.frame(b(458, 600, .188), (0, .2, 1), .021, .026, .008, .010, 'c8823c', r=.2)
    for o in (((375, 690), (324, 905)), ((512, 640), (520, 925)), ((556, 660), (584, 915))): stitch(p, S, o, 'cloth', .003, 60, 1, off=.001, shade=.72)
    # scissors on a hook, in a sheath
    z = .262; K = [(446, 625, .235), (444, 648, .250), (458, 662, z), (474, 650, .250), (472, 625, .235)]; p.tube([tuple(b(*v)) for v in K], .009, BRASS, 6); o = Vector((-.05, .30, 1))
    for x, y in ((427, 687), (487, 684)): p.disc(tuple(b(x, y, z)), o, .050, .020, BRASS, 14, hole=.031)
    cut(p, S, [(440, 706), (452, 700), (478, 742), (470, 750), (436, 750)], z - .004, .022, BRASS, edge=.005); cut(p, S, [(474, 702), (464, 698), (436, 740), (440, 750), (468, 748)], z + .006, .020, BRASS, edge=.005); cut(p, S, [(432, 742), (468, 740), (466, 798), (440, 815), (416, 800)], z, .040, '6a3f30', edge=.010); cut(p, S, [(438, 762), (446, 758), (446, 796), (436, 802)], z + .030, .008, '4a2920', edge=.003)
    P = lambda x, y, up=(0, 1, 0): patch(p, S, x, y, up=up)
    for x, y, r in ((290, 838, .052), (476, 868, .056), (598, 860, .050)): blossom(p, P(x, y), (0, 0), r, .013, back=-.01)
    stitch(p, S, [(322, 852), (358, 856), (388, 868), (408, 885)], 'c9a544', .005, 60, 1); stitch(p, S, [(515, 872), (570, 868)], 'c9a544', .005, 60, 1); stitch(p, S, [(224, 806), (228, 848)], 'b58a4c', .005, 60, 1); stitch(p, S, [(206, 828), (244, 838)], 'b58a4c', .005, 60, 1)
    for x, y, w, h, a in ((386, 842, .013, .020, .3), (376, 882, .014, .020, -.2), (412, 868, .026, .011, 0), (548, 848, .014, .018, .3), (550, 886, .014, .018, -.3), (528, 871, .020, .009, 0)): p.plate([(u * cos(a) - v * sin(a), u * sin(a) + v * cos(a)) for u, v in oval(w, h, 6)], .010, 'dcbc52', .003, P(x, y), 1, -.01)

    p.part('head', (0, .89, 0)); p.hair = HAIR; F = g(500, 128, .33).y
    visage(p, S, SKIN, INK, 'b4532f', '7a2f28', (((397, 250), (415, 243), (436, 243)), ((543, 230), (560, 227), (577, 236))), F, -18)
    p.painted.add('dd8a5c')
    for s in (-1, 1):
        for x, y in ((.090, .012), (.118, .040), (.150, .000), (.178, .016), (.190, -.020), (.155, -.030), (.120, -.012), (.060, .030)): p.dot((s * x + rnd.uniform(-.008, .008), 1.086 + y + rnd.uniform(-.006, .006), .3306), .0062, .0056, 'dd8a5c', 6)
    tuft = len(p.now['v']); dome(p, S, HAIR, F, F + .09, .30, .300, .02, shade=.9); hull(p, [(.92, .27, .13, 0, -.17), (1.10, .335, .20, 0, -.17), (1.30, .345, .26, 0, -.13), (F, .32, .28, 0, -.08)], HAIR, .10, edge=.02, shade=.92)
    temples(p, HAIR, F, (-1, 1), n=3)
    drop(p, HAIR, [([(g(486, 118, .335), .070, .034), (g(445, 158, .366), .074, .036), (g(402, 218, .345), .040, .026)], 0, 1.04), ([(g(425, 150, .315), .060, .040), (g(395, 190, .350), .060, .038), (g(372, 252, .330), .044, .032)], .2, .97), ([(g(362, 180, .28), .066, .046), (g(345, 252, .335), .066, .044), (g(326, 330, .325), .054, .038)], .4, 1.05),
                   ([(g(330, 318, .29), .050, .036), (g(300, 392, .335), .056, .038), (g(322, 436, .34), .034, .026)], .4, 1), ([(g(306, 418, .325), .034, .026), (g(340, 448, .345), .026, .022), (g(332, 480, .335), .020, .018), (g(312, 482, .33), .014, .014)], .3, 1.06),
                   ([(g(295, 205, .19), .070, .044), (g(268, 280, .245), .070, .046), (g(262, 342, .24), .050, .038)], .7, .92), ([(g(258, 330, .20), .054, .040), (g(250, 390, .22), .054, .040), (g(262, 446, .20), .040, .030)], .7, 1), ([(g(216, 250, .06), .070, .046), (g(180, 345, .10), .072, .050), (g(218, 430, .08), .052, .040)], .9, .95),
                   ([(g(512, 122, .330), .052, .032), (g(560, 160, .356), .054, .034), (g(602, 212, .325), .026, .024)], 0, 1), ([(g(596, 150, .285), .048, .036), (g(644, 212, .290), .046, .038), (g(636, 302, .285), .030, .030)], -.4, 1.05), ([(g(632, 290, .27), .030, .028), (g(684, 366, .280), .036, .032), (g(682, 420, .275), .026, .026)], -.4, .97), ([(g(684, 412, .27), .024, .022), (g(642, 446, .28), .024, .022), (g(668, 478, .275), .014, .014)], -.3, 1.03),
                   ([(g(606, 330, .16), .054, .04), (g(606, 385, .16), .054, .04), (g(590, 432, .15), .040, .034)], -.6, .9), ([(g(570, 380, .02), .054, .04), (g(562, 425, .02), .050, .04), (g(550, 446, .02), .036, .034)], -.4, .86)], rnd)
    for i, x in enumerate((-.25, -.09, .08, .24)): lock(p, [((x, 1.28, -.33), .090, .05), ((x * 1.05, 1.08, -.375), .092, .055), ((x, .93 - .02 * (i % 2), -.35), .066, .04)], HAIR, k=.92 + .1 * (i % 2), rnd=rnd)
    for x, y, z, rx, ry, k in ((262, 440, -.06, 52, 44, .9), (196, 468, -.02, 58, 54, 1.03), (262, 508, .02, 56, 58, .97), (152, 588, -.02, 52, 54, 1.04), (208, 616, .03, 52, 56, .97)): nugget(p, b(x, y, z - .05), (-.2, -.1, 1), rx / 520, ry / 520, .105, HAIR, k, rnd, tip=.6, edge=.012)
    o, e = b(136, 690, .0), b(158, 654, .0); rod(p, tuple(o), tuple(e), ((0, .050), (.2, .056), (.8, .056), (1, .050)), 'e0a53c', 9); cube(p, [(b(112, 696, .03), .012, .02), (b(146, 712, .03), .014, .02)], 'f4e2c8', (0, 1, 0), edge=.004)
    for x, y, w, k in ((60, 660, .042, .95), (34, 726, .050, 1.03), (92, 778, .054, 1), (184, 748, .046, .9)): e = b(x, y, 0); cube(p, [(o.lerp(e, .12), w * .5, .036), (o.lerp(e, .62), w, .046), (e, w * .82, .036)], HAIR, (0, 0, 1) if y > 900 else (e - o).cross(Vector((0, 0, 1))), edge=.012, shade=k, pull=(.2, .1, 0))

    # the hat: straw laid in blocks round a wide brim, a crown, a band, daisies
    t = brimmed(S, 405, 262, -.05, .50, .115); tuck(p, 0, t, .29, -.020, into=False)             # before the hat itself; the head too: nothing may come up through the brim
    n = 42; J = [(rnd.uniform(-.016, .012), rnd.uniform(-.010, .010)) for _ in range(n // 2)]
    def ring(r, y, k=0): return [t(((r + (J[i // 2][0] + (-.010 if i % 2 else 0)) * k) * cos(a), y + J[i // 2][1] * k, (r + J[i // 2][0] * k) * .97 * sin(a))) for i in range(n) for a in (2 * pi * (i // 2 + (.06 if i % 2 == 0 else .94)) / (n // 2),)]
    rows(p, [ring(.29, -.004), ring(.48, -.012, .3), ring(.690, -.040, 1), ring(.712, .000, 1), ring(.49, .034, .3), ring(.29, .034)], STRAW, edge=.007, sharp=16)
    N = Vector(t((0, 1, 0))) - Vector(t((0, 0, 0)))
    for r, y, k in ((.39, -.013, 0), (.49, -.017, .3), (.59, -.031, .6)): line(p, (lambda q: q + q[:1])(ring(r, y, k)[::2]), 'a8743a', .75, .004)
    for i in range(n // 2):
        a = 2 * pi * i / (n // 2)
        for r0, r1, y0, y1, q in ((.39, .49, -.012, -.016, .5), (.49, .59, -.016, -.030, 0), (.59, .672, -.031, -.041, .5)): c, s = cos(a + q * .15), sin(a + q * .15); line(p, [t((r0 * c, y0, r0 * .97 * s)), t((r1 * c, y1, r1 * .97 * s))], 'a8743a', .75, .0035)
        for r0, r1, y0, y1, q in ((.36, .50, .036, .034, .5), (.50, .67, .035, .013, 0)): c, s = cos(a + q * .15), sin(a + q * .15); line(p, [t((r0 * c, y0, r0 * .97 * s)), t((r1 * c, y1, r1 * .97 * s))], 'b98246', .85, .003)
    line(p, (lambda q: q + q[:1])(ring(.50, .036, .3)[::2]), 'b98246', .85, .003)
    m = 14
    crown = [[t(((r + rnd.uniform(-.006, .006)) * cos(a), y + rnd.uniform(-.005, .005), r * .97 * sin(a))) for a in (2 * pi * (i + .5) / m for i in range(m))] for r, y in ((.318, .02), (.312, .16), (.295, .31), (.228, .415), (.10, .455))]; rows(p, crown, STRAW, edge=.010, sharp=9)
    rows(p, [[t((r * cos(a), y, r * .97 * sin(a))) for a in (2 * pi * (i + .5) / m for i in range(m))] for r, y in ((.329, .03), (.325, .135))], '7d4f3c', edge=.008, sharp=15); up = lambda v: v + (v - Vector(t((0, .1, 0)))).normalized() * .001
    for k in (2, 3): line(p, [up(v) for v in crown[k] + crown[k][:1]], 'b98246', .85, .0035)
    for i in range(m): line(p, [up(crown[2][i]), up(crown[3][i])], 'b98246', .85, .003); line(p, [up((crown[1][i] + crown[1][i - 1]) / 2), up((crown[2][i] + crown[2][i - 1]) / 2)], 'b98246', .85, .003)
    for a, e, w in (((205, 150, .27), (98, 78, .22), .075), ((228, 120, .26), (208, 48, .24), .050), ((300, 118, .30), (376, 74, .30), .052), ((198, 185, .30), (100, 200, .27), .055), ((290, 138, .33), (356, 130, .35), .045), ((250, 135, .33), (268, 190, .37), .045)): p.leaf(tuple(g(*a)), tuple(g(*e)), w, LEAF)
    d = (-.15, .30, 1); blossom(p, lying(tuple(g(265, 96, .335)), d), (0, 0), .105, .034, 'fbe9d4', back=-.02); blossom(p, lying(tuple(g(205, 164, .345)), d), (0, 0), .078, .030, 'fbe9d4', back=-.02)

    p.part('prop'); D = .13; T = lambda x, y, z=0: tuple(b(x, y, D + z)); M = 'ab8240'; rod(p, T(714, 838), T(714, 640), ((0, .156), (.02, .166), (.10, .166), (.12, .158), (.90, .138), (.91, .150), (1.0, .150), (1.001, .130), (.93, .125)), M, 18)
    p.tube([T(*v) for v in ((640, 640), (644, 590), (668, 556), (704, 540), (740, 550), (768, 584), (778, 645))], .024, 'b98f4a', 9); p.tube([T(*v) for v in ((640, 652), (612, 676), (604, 720), (612, 762), (636, 790))], .019, '5e3b2a', 8)
    rod(p, T(784, 772), T(862, 668), ((0, .054), (1, .034)), M, 11); rod(p, T(858, 674), T(894, 628), ((0, .036), (.25, .038), (.8, .070), (1, .070)), 'b98f4a', 11); blossom(p, patch(p, S, 714, 742), (0, 0), .078, .012, 'fbe9d4', back=-.012)
    return p.model({'cloth', SHIRT})


def kit():
    """The sailor: a blue beret with an anchor badge, black hair, a striped shirt and neckerchief, a coil of rope, a spyglass."""
    p = Villager('Kit', '4660ab', 81); S = Sight(370, 0, -14); g, b, rnd = S.head, S.at, random.Random(8)
    SKIN, HAIR, INK, NAVY, CREAM, SHORTS, LEATHER = 'f5b482', '43393a', '241a1c', '454d78', 'f2d8ae', '554a5c', '513d3e'
    for s in (-1, 1): trousers(p, s, SHORTS, hem=.246); boots(p, s, '6d4a3b', '835845', '5d3e33', STITCH='c98a35', top=.31)
    R = dict(E=b(212, 614, .01), G=b(182, 705, .07)); L = {k: Vector((-v.x, v.y, v.z)) for k, v in R.items()}; H = dict(E=b(545, 625, .02), G=b(628, 594, .16))
    for part, s, o in (('arm_R', -1, R), ('arm_L', 1, L), ('hold_L', 1, H)): limb(p, part, s, NAVY, CREAM, SKIN, cuff=(.095, .118), top=False, big=1.05, **o); stripes(p, part, s, Vector(o['E']), (CREAM, NAVY, CREAM, NAVY, CREAM, NAVY), 1.02)
    trunk(p, NAVY, SKIN, SHORTS); Y = lambda y: b(445, y, .15).y
    for y0, y1, o in ((516, 553, .003), (590, 621, .005), (654, 690, .012)): w = .196 + .010 * (y0 > 600) + .004 * (y0 > 580); hull(p, [(Y(y1), w + o + .006, .140 + o + .006), (Y(y0), w + o, .136 + o + .005)], CREAM, .045, edge=.006)
    hull(p, [(Y(655), .206, .146), (Y(620), .204, .144)], NAVY, .045, edge=.006); line(p, [b(490, 657, .162), b(490, 688, .164)], 'b99a70', .8)
    line(p, [b(438, 692, .152), b(438, 726, .154), b(420, 742, .154)], SHORTS, .66); line(p, [b(405, 746, .152), b(450, 742, .154)], SHORTS, .66)
    cube(p, [(b(322, 470, .09), .030, .010), (b(334, 540, .165), .030, .010), (b(330, 650, .185), .030, .010)], LEATHER, edge=.004); cube(p, [((-.12, .86, -.10), .030, .010), ((-.15, .70, -.158), .030, .010), ((-.22, .55, -.13), .030, .010)], LEATHER, edge=.004)
    # neckerchief: a soft roll round the neck, a knot, two tails
    for q in (((268, 470, -.02), (300, 456, .080), (360, 468, .145), (414, 494, .172)), ((490, 466, -.02), (478, 466, .070), (456, 472, .130), (438, 492, .170))): cube(p, [(b(*v), w, e) for v, w, e in zip(q, (.040, .048, .044, .026), (.022, .030, .028, .022))], 'cloth', (0, 1, .5), edge=.010, pull=(.2, .2, .1))
    cube(p, [((-.175, .880, -.01), .040, .024), ((-.11, .895, -.125), .050, .026), ((.11, .895, -.125), .050, .026), ((.175, .880, -.01), .040, .024)], 'cloth', (0, 1, 0), edge=.010); K = b(429, 506, .185); nugget(p, K, (0, .1, 1), .036, .036, .026, 'cloth', 1.05, rnd, tip=.8)
    for q in (((424, 520, .178), (403, 556, .196), (392, 604, .184)), ((436, 520, .178), (462, 552, .196), (488, 592, .184))): cube(p, [(b(*v), w, .014) for v, w in zip(q, (.018, .044, .006))], 'cloth', edge=.005, pull=(.5, .1, 0))
    t = purse(p, S, ((280, 662, .175), (376, 668, .265), (354, 796, .275), (264, 788, .185)), .055, '5d4340', belly=.012, folds=False); slab(p, [t(u, v, .006) for u, v in ((-1.03, .14), (-.7, -.02), (.7, -.02), (1.03, .14), (1.03, 1.04), (-1.03, 1.04))], .016, '463537', edge=.006)
    for o in ((((272, 705, .235), .026), ((284, 722, .240), .026), ((290, 736, .243), .014)), (((300, 722, .262), .012), ((328, 716, .280), .022), ((346, 690, .290), .024), ((352, 642, .275), .018), ((372, 640, .280), .010))): cube(p, [(b(*v), w, .011) for v, w in o], BRASS, (1, .4, 0), edge=.004)

    p.part('head', (0, .89, 0)); p.hair = HAIR; F = g(420, 165, .33).y
    visage(p, S, SKIN, INK, '4c4040', '5e2a22', (((324, 250), (343, 244), (366, 245)), ((478, 233), (497, 230), (517, 240))), F, -14, ('f4b07e', 'f4ac7a', 'f3a876'))
    tuft = len(p.now['v']); dome(p, S, HAIR, F, F + .09, .315, .300, .02, shade=.95)
    temples(p, HAIR, F, n=3)
    drop(p, HAIR, [([(g(300, 178, .30), .080, .038), (g(296, 222, .350), .080, .036), (g(288, 270, .336), .054, .026)], .15, 1), ([(g(425, 158, .315), .098, .040), (g(424, 212, .372), .094, .042), (g(412, 270, .344), .046, .028)], 0, 1.04), ([(g(505, 172, .305), .058, .038), (g(536, 206, .356), .056, .034), (g(556, 236, .334), .024, .024)], 0, .97),
                   ([(g(246, 210, .22), .074, .044), (g(244, 272, .285), .072, .044), (g(252, 350, .300), .032, .030)], .45, 1.03), ([(g(200, 235, .12), .066, .046), (g(192, 285, .15), .064, .046), (g(204, 322, .15), .050, .036)], .8, .95),
                   ([(g(568, 178, .270), .046, .036), (g(580, 236, .315), .044, .036), (g(596, 288, .300), .026, .028)], -.4, 1.03), ([(g(575, 185, .22), .030, .030), (g(605, 215, .235), .030, .030), (g(632, 244, .235), .020, .022)], -.4, 1), ([(g(566, 262, .235), .032, .034), (g(566, 300, .245), .032, .034), (g(560, 326, .235), .024, .026)], -.6, .94)], rnd)
    for x, y, z, w in ((165, 330, -.08, .055), (158, 372, -.14, .055), (196, 412, -.10, .050), (236, 424, -.04, .046)): lock(p, [(g(x + 8, y - 60, z), w * .9, w * .8), (g(x, y, z), w, w * .9), (g(x + 4, y + 26, z), w * .7, w * .6)], HAIR, (.45, 0, 1), rnd.uniform(.94, 1.05), rnd)
    for s, y in ((1, 1.12), (1, 1.0)): lock(p, [((s * .29, y + .10, -.06), .06, .05), ((s * .315, y, -.07), .062, .055), ((s * .30, y - .08, -.08), .044, .04)], HAIR, (0, 0, 1), 1, rnd)
    for i, x in enumerate((-.22, -.07, .08, .22)): lock(p, [((x, 1.26, -.30), .082, .05), ((x * 1.05, 1.08, -.345), .084, .055), ((x, .945 - .02 * (i % 2), -.32), .060, .04)], HAIR, k=.94 + .1 * (i % 2), rnd=rnd)
    # the beret: a dark band, soft cloth in wide panels hanging over to the back
    t = brimmed(S, 352, 218, -.055, .42, .10); m = 12; w = lambda r, y, dx=0, dz=0, j=.0, k=1: [t(((r + rnd.uniform(-j, j)) * cos(a) + dx, y + rnd.uniform(-j, j), (r + rnd.uniform(-j, j)) * k * sin(a) + dz)) for a in (2 * pi * (i + .5) / m for i in range(m))]
    tuck(p, tuft, t, .37, -.016, 0, .28, .33); rows(p, [w(.350, -.012), w(.402, -.022), w(.415, .020), w(.405, .070), w(.30, .075)], '3b3a55', edge=.010, sharp=12)
    P = [w(.38, .045), w(.468, .085, -.015, -.02, .010), w(.500, .155, -.025, -.03, .014), w(.450, .245, -.030, -.03, .014), w(.305, .310, -.03, -.02, .012), w(.10, .334, -.03, -.01, .004)]; rows(p, P, 'cloth', edge=.012, sharp=9)
    for i in range(0, m, 1): line(p, [r[i] + (r[i] - Vector(t((0, .1, 0)))).normalized() * -.003 for r in P[1:5]], shade=.76, r=.003)
    q = patch(p, S, 522, 116, True, (-.12, 1, 0)); o = Vector(q((0, 0, 0))); d = (Vector(q((0, 0, 1))) - o).normalized() + Vector((-.05, -.12, .35)); q = lying(tuple(o + d.normalized() * .016), d, (-.14, 1, 0)); p.disc(q((0, 0, 0)), d, .112, .046, '4b4152', 16); p.plate(oval(.090, .090, 16), .029, '3f2f33', .003, q, 1, .0); anchor(p, q, (0, -.004), .076, .044, 'f2b738', .02)
    k = g(140, 288, -.20); nugget(p, k, (-.6, 0, .4), .040, .040, .03, 'cloth', 1, rnd)
    for x, y, u, v, r in ((86, 300, 34, 316, .018), (96, 318, 54, 356, .018), (108, 350, 58, 420, .028), (124, 368, 98, 448, .020)): cube(p, [(k, .014, .010), (g(x, y, -.18), r, .011), (g(u, v, -.20), r * 1.1, .010)], 'cloth', (g(u, v, -.2) - k).cross(Vector((.3, 0, 1))), edge=.004, shade=rnd.uniform(.95, 1.06), pull=(.3, .2, .2))

    p.part('prop'); a, e = b(526, 440, .10), b(762, 628, .50); W = '7a5046'; f = lambda u: a.lerp(e, u)
    rod(p, f(0), f(.12), ((0, .050), (.1, .060), (.9, .060), (1, .050)), BRASS, 14); rod(p, f(.08), f(.28), ((0, .046), (1, .050)), W, 12); rod(p, f(.23), f(.34), ((0, .058), (.12, .074), (.88, .074), (1, .06)), BRASS, 14); rod(p, f(.31), f(.54), ((0, .064), (1, .070)), W, 12); rod(p, f(.48), f(.60), ((0, .076), (.12, .094), (.88, .094), (1, .08)), BRASS, 14)
    rod(p, f(.56), f(.90), ((0, .084), (1, .096)), W, 14); rod(p, f(.84), f(1.0), ((0, .098), (.10, .124), (.90, .124), (1, .116), (1.001, .092), (.70, .088)), BRASS, 18); rod(p, f(.88), f(.955), ((0, .080), (1, .092)), '6f7480', 16)
    for k, z in ((0, .10), (1, .055)): twine(p, [b(196 + 3 * k + (66 - 5 * k) * sin(i * pi / 6), 780 - 4 * k + (76 - 5 * k) * cos(i * pi / 6), z + .02 * sin(i)) for i in range(13)], .034, 'd79a52')
    return p.model({'cloth', CREAM, NAVY, SHORTS})


def zuri():
    """The lantern keeper: pale locks tied up high, a night-blue cape full of stars, a cream skirt, a lantern with a moon."""
    p = Villager('Zuri', '4b4570', 91); S = Sight(457, 6, -37); g, b, rnd = S.head, S.at, random.Random(6)
    SKIN, HAIR, INK, CREAM, BELT, GOLD = '86482f', 'ecdccb', '1f1416', 'ecd2a8', '74432f', 'efb03a'; PALE = (HAIR, 'e4d2c0')
    for s in (-1, 1): p.part('leg_R' if s < 0 else 'leg_L', (s * .122, .42, 0)); hull(p, [(.20, .098, .100, s * .176, -.026), (.40, .100, .102, s * .150, -.006)], 'e6d3b0', .02, edge=.012); boots(p, s, '5a382d', '80513d', '5a392d', top=.225, straps=False, flap=False); hull(p, [(.165, .112, .114, s * .180, -.036), (.232, .110, .112, s * .178, -.030)], '5a382d', .024, edge=.010)
    R = dict(E=b(318, 610, .02), G=b(275, 690, .07)); L = {k: Vector((-v.x, v.y, v.z)) for k, v in R.items()}
    for part, s, o in (('arm_R', -1, R), ('arm_L', 1, L), ('hold_L', 1, dict(E=b(622, 552, .02), G=b(706, 484, .08)))): limb(p, part, s, CREAM, CREAM, SKIN, cuff=(.080, .110), **o)
    trunk(p, 'cloth', SKIN); skirt(p, ((.60, .205, .150), (.48, .250, .195), (.245, .345, .290)), CREAM, 12, .045)
    line(p, [b(520, 500, .138), b(522, 560, .150)], shade=.6); [p.ball(tuple(b(526, y, .142)), .007, 'd9a04a', 0, (1, 1, .6), fine=False) for y in (508, 528, 548)]
    for q, x, y in ((((478, 612), (528, 612), (524, 848), (466, 846)), 500, 796), (((542, 612), (572, 610), (618, 832), (572, 842)), 588, 790)):
        o = [b(x_, y_, .170 if y_ < 700 else .315 - .0002 * abs(x_ - 495)) for x_, y_ in q]; slab(p, o[::-1], .014, 'cloth', edge=.004); t = patch(p, S, x, y); bar(p, t, (0, -.052), (0, .040), .007, .008, GOLD, -.01); bar(p, t, (-.040, 0), (.040, 0), .006, .008, GOLD, -.01)
    girdle(p, BELT, b(520, 612, .16).y, b(520, 566, .16).y); p.frame(b(528, 590, .172), (0, 0, 1), .044, .044, .026, .020, GOLD, r=.4); cube(p, [(b(528, 588, .180), .009, .008), (b(570, 590, .182), .007, .008)], GOLD, (0, 1, 0), edge=.003)
    for v, w in ((b(603, 632, .165), .026),): cube(p, [(v + Vector((-.012, .05, -.02)), .022, .018), (v, .032, .020), (v + Vector((.014, -.05, .01)), .026, .018)], '7d4a34', edge=.008)
    t = purse(p, S, ((352, 590, .205), (478, 590, .235), (450, 674, .275), (332, 652, .245)), .060, '7d4a34', belly=.012, folds=False); slab(p, [t(u, v, .006) for u, v in ((-1.03, -.05), (1.03, -.05), (1.03, 1.04), (-1.03, 1.04))], .014, '6d3f2d', edge=.005); cut(p, S, [(440, 556), (476, 558), (452, 668), (408, 660)], .300, .016, '8a5236', edge=.005); c = b(440, 634, .318); p.plate([(-.018, -.024), (.018, -.024), (.018, .024), (-.018, .024)], .008, GOLD, .003, lying(tuple(c), (-.1, .1, 1), (.25, 1, 0)))
    # the cape blows out to the picture's left; its long front edge runs from the brooch down to the corner
    C = [[b(500, 474, .165), b(430, 545, .225), b(330, 612, .290), b(245, 690, .345), b(192, 796, .365)], [b(400, 440, .150), b(330, 520, .200), b(235, 600, .230), b(150, 680, .250), b(110, 762, .270)], [b(330, 446, .02), b(236, 545, .02), b(140, 625, .02), b(60, 690, .02), b(14, 752, .02)],
         [Vector((-.17, .86, -.11)), Vector((-.36, .66, -.20)), Vector((-.50, .48, -.27)), Vector((-.54, .32, -.32)), Vector((-.52, .165, -.33))], [Vector((-.03, .87, -.14)), Vector((-.08, .66, -.27)), Vector((-.12, .46, -.35)), Vector((-.13, .28, -.40)), Vector((-.14, .115, -.42))], [Vector((.12, .87, -.11)), Vector((.21, .66, -.21)), Vector((.26, .46, -.28)), Vector((.29, .28, -.32)), Vector((.30, .125, -.34))],
         [Vector((.180, .86, .0)), Vector((.29, .66, -.05)), Vector((.33, .46, -.10)), Vector((.35, .30, -.13)), Vector((.37, .16, -.14))]]
    flow(p, C, 18, 'cloth', .018, 1, .030, .018, rnd)
    cut(p, S, [(548, 470), (590, 462), (622, 484), (600, 520), (566, 512)], .150, .022, 'cloth', edge=.007, tilt=-.6)
    for q in (((316, 456, .00), (352, 440, .090), (420, 442, .140), (492, 462, .165)), ((596, 462, -.02), (578, 440, .060), (556, 444, .110), (534, 462, .155))): cube(p, [(b(*v), w, e) for v, w, e in zip(q, (.040, .050, .044, .026), (.022, .028, .026, .02))], 'cloth', (0, 1, 0), edge=.010, pull=(.2, .1, .1), shade=1.04)
    cube(p, [((-.175, .880, -.01), .040, .024), ((-.11, .895, -.120), .050, .026), ((.11, .895, -.120), .050, .026), ((.175, .880, -.01), .040, .024)], 'cloth', (0, 1, 0), edge=.010)
    stitch(p, S, [(486, 500), (424, 554), (330, 610), (285, 645), (244, 695), (210, 745), (190, 772)], GOLD, .0065, 18, 8); stitch(p, S, [(186, 772), (150, 750), (95, 732), (50, 726), (32, 728)], GOLD, .0065, 18, 8); stitch(p, S, [(566, 484), (586, 500), (604, 494)], GOLD, .005, 14, 5)
    tree = p.surface()
    for x, y, r in ((392, 478, .030), (368, 530, .030), (298, 562, .036), (234, 616, .036), (166, 684, .068), (88, 682, .020), (338, 494, .016), (450, 466, .018), (572, 466, .014), (174, 604, .022), (140, 630, .014), (392, 442, .012)):
        t = patch(p, S, x, y, up=(.25, 1, 0), tree=tree); p.plate(star(r, .48), .010, GOLD, .003, t, 1, -.012)
    for x, y, z, r in ((-.32, .42, -.40, .035), (-.05, .55, -.33, .030), (.15, .36, -.36, .038), (-.18, .28, -.44, .028), (.02, .72, -.26, .022)):
        hit, n, *_ = tree.ray_cast(Vector((x, y, -1.2)), Vector((0, 0, 1)))
        if hit: p.plate(star(r, .48), .010, GOLD, .003, lying(tuple(hit), tuple(n if n.z < 0 else -n)), 1, -.012)
    c = b(516, 466, .190); o = Vector((.05, .15, 1)); p.disc(tuple(c), o, .044, .026, GOLD, 14); p.plate(oval(.031, .031, 12), .018, LIGHT, .005, lying(tuple(c), o), 1, .0)

    p.part('head', (0, .89, 0)); p.hair = HAIR; F = g(510, 146, .33).y
    visage(p, S, SKIN, INK, '4a2d28', '2c1412', (((422, 230), (440, 222), (462, 221)), ((562, 210), (578, 206), (594, 213))), F + .01, -3, ('88462f', '8a452e', '8c442d'))
    dome(p, S, 'e0cebb', F, F + .10, .300, .295, .02, shade=.92); K = lambda pts, r=.048, cols=PALE: strand(p, pts, r, cols, rnd, S=S)
    temples(p, PALE[0], F)
    knot = (282, 128, -.17)
    # combed to the knot from all round, then the ones that fall forward
    for q in (((478, 142, .315), (452, 98, .25), (392, 84, .12), (330, 100, -.02), knot), ((520, 142, .315), (506, 92, .22), (440, 74, .06), (350, 84, -.10), knot), ((562, 136, .29), (570, 98, .16), (512, 76, -.02), (400, 76, -.16), knot), ((612, 150, .20), (610, 112, .06), (560, 84, -.10), (430, 84, -.22), knot),
              ((408, 176, .30), (356, 172, .24), (300, 168, .10), (266, 156, -.06)), ((362, 238, .26), (318, 232, .20), (272, 214, .04), (258, 180, -.08)), ((302, 318, .10), (272, 268, .06), (258, 218, -.04), (262, 170, -.12))): K(q, .056)
    for x in (-.24, -.08, .09, .25): strand(p, [(x, .97, -.20), (x * 1.08, 1.12, -.27), (x * .95, 1.28, -.27), (x * .5 - .06, 1.42, -.23)], .066, PALE, rnd)
    K(((462, 116, .325), (418, 156, .365), (380, 200, .370), (370, 252, .365), (366, 306, .360), (364, 356, .355)), .052); K(((566, 122, .315), (604, 158, .335), (630, 206, .325), (652, 256, .315), (672, 300, .305)), .046); K(((636, 250, .22), (650, 300, .24), (656, 366, .245)), .036); K(((656, 372, .245), (657, 424, .245)), .042)
    c = g(320, 172, .165); p.disc(tuple(c), g(300, 168, .10) - g(356, 172, .24), .068, .050, GOLD, 10, hole=.040); k = g(*knot); d = Vector((-.62, .52, -.20)); rod(p, tuple(k - d * .045), tuple(k + d * .055), ((0, .142), (.15, .154), (.85, .154), (1, .142)), '8a4c30', 12)
    for q in (((276, 104, -.16), (206, 88, -.14), (140, 106, -.14), (84, 150, -.14)), ((286, 88, -.22), (240, 44, -.22), (170, 24, -.24), (112, 66, -.26)), ((304, 74, -.26), (284, 22, -.30), (226, 2, -.34), (190, -6, -.38)), ((330, 64, -.30), (336, 18, -.36), (310, -4, -.42), (276, -8, -.48)), ((350, 64, -.33), (376, 30, -.42), (360, 6, -.50)),
              ((262, 136, -.12), (190, 152, -.08), (140, 196, -.06), (112, 252, -.05), (104, 296, -.05)), ((268, 152, -.12), (216, 180, -.05), (188, 240, -.03), (178, 314, -.03)), ((262, 126, -.18), (170, 128, -.17), (108, 168, -.17), (84, 218, -.17)), ((272, 158, -.18), (236, 220, -.16), (218, 312, -.16), (200, 392, -.16), (186, 462, -.16), (172, 540, -.16)), ((284, 160, -.24), (262, 240, -.23), (256, 332, -.23), (250, 420, -.23), (242, 512, -.23)), ((300, 160, -.32), (306, 260, -.36), (308, 350, -.36), (306, 448, -.36)), ((330, 120, -.38), (400, 170, -.46), (420, 280, -.46), (424, 390, -.44)), ((320, 130, -.42), (352, 210, -.50), (360, 330, -.50), (360, 440, -.48))): K(q, .054)
    K(((150, 250, -.09), (142, 296, -.09), (138, 334, -.09)), .020, (GOLD, HAIR)); c = g(130, 360, -.08); p.frame(tuple(c), (-.2, 0, 1), .030, .030, .018, .020, GOLD, r=.35); line(p, [g(124, 380, -.08), g(121, 408, -.08)], GOLD, 1, .012, 6); p.plate(star(.086, .5, .06), .018, GOLD, .008, lying(tuple(g(113, 450, -.08)), (-.35, 0, 1)), 1, -.014)
    p.tube([tuple(g(222, 262, -.05)), tuple(g(226, 306, -.05))], .013, GOLD, 5); line(p, [g(331, 360, .13), g(333, 392, .13)], GOLD, 1, .006, 5); p.plate(star(.040, .45, .3), .012, GOLD, .003, lying(tuple(g(334, 408, .13)), (-.3, 0, 1)), 1, -.008)

    p.part('prop'); D = .10; c = b(728, 692, D); T = lambda x, y, z=0: tuple(c + Vector((x, y, z))); W = '7a4a3a'
    rod(p, T(0, -.170), T(0, .170), ((0, .085), (.10, .132), (.27, .172), (.5, .184), (.73, .172), (.90, .132), (1, .085)), 'ffd873', 22); rod(p, T(0, .150), T(0, .215), ((0, .100), (.30, .104), (.55, .104), (.6, .062), (.9, .050), (1, .030)), W, 14); rod(p, T(0, -.215), T(0, -.145), ((0, .056), (.28, .060), (.33, .100), (.9, .106), (1, .09)), W, 14)
    hoop(p, T(0, .262), (sin(-.38), 0, cos(-.38)), .076, .016, '8a5a48', 14, 6); q = pic(0); o = Vector(q((0, 0, 0))); V = lambda u, v, w: tuple(c + Vector(q((u, v, w))) - o)
    out = [(.098 * sin(a) + .005, .098 * cos(a)) for a in (.55 + (2 * pi - 1.1) * i / 12 for i in range(13))]; inn = [(.074 * sin(a) + .040, .080 * cos(a)) for a in (.50 + (2 * pi - 1.0) * i / 12 for i in range(13))]; vs = []
    for (a, e), (f, h) in zip(out, inn):
        for u, v, w in ((a, e, 0), (a, e, .008), (f, h, .008), (f, h, 0)): vs.append(V(u, v, math.sqrt(max(0, .184 ** 2 - u * u - v * v)) + w))
    p.skin(vs, 4, 'fff8dc')
    for u, v, r in ((-.105, .075, .024), (.112, .080, .028), (.115, -.080, .022), (-.110, -.082, .026)): z = math.sqrt(.182 ** 2 - u * u - v * v); a = Vector(V(u, v, z)); p.plate(star(r, .45, n=4), .010, 'fff8dc', .002, lying(tuple(a), a - c), 1, -.01)
    return p.model({'cloth', CREAM, 'e6d3b0'})


def ash():
    """The chimney sweep: a slouched cap over wild dark hair, soot on the cheek, an orange scarf in the wind, a round brush."""
    p = Villager('Ash', 'e27f2f', 101); S = Sight(404, -3, -46); g, b, rnd = S.head, S.at, random.Random(14)
    SKIN, HAIR, INK, COAT, SHIRT, TROUSERS, GLOVE, BELT, CAP, GOLD = 'f6b685', '5f4d50', '241a1c', '6b5a5c', '574a4e', '64545a', '6b5a5c', '5e3a35', '6e595b', 'eeb02f'
    for s in (-1, 1): trousers(p, s, TROUSERS, hem=.262, cuff=.055); boots(p, s, '7a4a35', '8b563e', '6a4132', STITCH='7a4a35', top=.31)
    R = dict(E=b(278, 572, .01), G=b(248, 712, .06)); L = {k: Vector((-v.x, v.y, v.z)) for k, v in R.items()}
    for part, s, o in (('arm_R', -1, R), ('arm_L', 1, L), ('hold_L', 1, dict(E=b(578, 575, .0), G=b(664, 606, .13)))): limb(p, part, s, COAT, '71666a', SKIN, GLOVE, cuff=(.078, .116), big=1.12, **o); f = (o['G'] - o['E']).normalized(); cube(p, [(o['G'] - f * .115, .090, .086), (o['G'] - f * .03, .096, .092)], GLOVE, (0, 0, 1) if abs(f.z) < .9 else (0, 1, 0), edge=.012)
    trunk(p, SHIRT, SKIN, TROUSERS); girdle(p, BELT, b(460, 618, .15).y, b(460, 576, .15).y)
    line(p, [b(460, 520, .135), b(462, 572, .142)], SHIRT, .6); line(p, [b(490, 622, .150), b(488, 672, .152), b(458, 690, .153)], TROUSERS, .66); line(p, [b(460, 622, .150), b(455, 688, .153), b(490, 698, .152)], TROUSERS, .66)
    # the open coat: two long fronts and the back
    cube(p, [(b(392, 478, .125), .040, .014), (b(406, 540, .160), .042, .014), (b(414, 580, .170), .042, .014)], CAP, edge=.005); p.ball(tuple(b(402, 512, .166)), .010, GOLD, 0, fine=False)
    cube(p, [(b(520, 500, .120), .040, .014), (b(541, 580, .185), .046, .015), (b(559, 670, .200), .052, .015), (b(568, 750, .205), .056, .015)], CAP, edge=.006, pull=(.3, -.2, 0)); [p.ball(tuple(b(x, y, .212)), .006, '3d3336', 0, fine=False) for x, y in ((528, 556), (536, 632), (545, 738))]
    flow(p, [[Vector((-.200, .80, .02)), Vector((-.245, .60, .0)), Vector((-.29, .36, -.02))], [Vector((-.14, .85, -.115)), Vector((-.18, .60, -.180)), Vector((-.21, .32, -.23))], [Vector((0, .86, -.13)), Vector((0, .60, -.195)), Vector((0, .31, -.25))], [Vector((.14, .85, -.115)), Vector((.18, .60, -.180)), Vector((.21, .32, -.23))], [Vector((.200, .80, .02)), Vector((.245, .60, .0)), Vector((.29, .36, -.02))]], 10, COAT, .016, 1, .012, .012, rnd)
    p.plate([(-.050, -.036), (.050, -.036), (.050, .036), (-.050, .036)], .020, GOLD, .006, lying(tuple(b(474, 598, .158)), (0, 0, 1)), 1, -.01); p.plate([(-.030, -.019), (.030, -.019), (.030, .019), (-.030, .019)], .024, '6a4a22', .002, lying(tuple(b(474, 598, .158)), (0, 0, 1)))
    t = purse(p, S, ((322, 610, .190), (434, 622, .260), (420, 704, .270), (310, 690, .200)), .058, '74483a', belly=.010, folds=False); slab(p, [t(u, v, .005) for u, v in ((.20, -1.03), (1.03, -1.03), (1.03, 1.03), (.20, 1.03))], .010, '855442', edge=.004); cut(p, S, [(322, 578), (398, 576), (396, 622), (320, 622)], .205, .018, '5a3833', edge=.006)
    cut(p, S, [(400, 570), (442, 580), (440, 616), (430, 628), (398, 620)], .272, .018, '8a5a44', edge=.006); p.ball(tuple(b(424, 598, .290)), .015, GOLD, 0, (1, 1, .7), fine=False); cube(p, [(b(354, 608, .235), .022, .014), (b(350, 645, .240), .023, .014)], GOLD, edge=.007)
    # scarf: two rolls, a short end in front, the long one in the wind
    coil(p, b(400, 458, .18).y, .245, .205, .050, .038, 'cloth', z=.004, dip=.030, rnd=rnd); coil(p, b(400, 420, .18).y, .205, .180, .046, .036, 'cloth', z=.004, dip=.010, rnd=rnd, shade=1.03)
    cube(p, [(b(500, 462, .195), .036, .026), (b(535, 488, .205), .052, .026), (b(552, 506, .195), .054, .022)], 'cloth', (-.5, 1, 0), edge=.008, pull=(.3, .1, 0))
    z = -.12; cube(p, [(b(262, 474, -.06), .055, .022), (b(205, 520, z), .064, .024), (b(162, 548, z), .055, .022)], 'cloth', (.5, 1, 0), edge=.008, shade=.96, pull=(.3, .1, .1)); cube(p, [(b(214, 540, z + .03), .060, .022), (b(172, 610, z + .02), .082, .024), (b(140, 660, z + .02), .094, .022)], 'cloth', (1, .75, 0), edge=.008, pull=(.3, -.2, .1))
    for i, (x, y) in enumerate(((92, 672), (112, 704), (138, 728), (164, 744))): a = b(106 + 24 * i, 628 + 15 * i, z + .02); cube(p, [(a, .016, .014), (b(x, y, z + .02), .018, .013)], 'cloth', (1, .75, 0), edge=.004, shade=1 - .06 * (i % 2))

    p.part('head', (0, .89, 0)); p.hair = HAIR; F = g(450, 105, .33).y
    visage(p, S, SKIN, INK, '4f4244', '5e2a22', (((364, 224), (383, 220), (396, 219)), ((498, 208), (516, 205), (534, 205))), F, 0, ('f5b180', 'f5ad7c', 'f4a977'), bold=1.35)
    for r, c, z in ((.050, 'd6a482', .3340), (.036, 'bb9079', .3350), (.020, 'a07c6c', .3360)): p.dot((-.205, 1.035, z), r * .8, r, c, 9); p.soft |= {c}
    tuft = len(p.now['v']); dome(p, S, HAIR, F, F + .09, .315, .300, .02, shade=.95)
    temples(p, HAIR, F, n=3)
    hull(p, [(F - .012, .262, .10, 0, .246), (F + .08, .27, .10, 0, .235)], HAIR, .05, edge=.02, shade=.8)
    drop(p, HAIR, [([(g(372, 120, .30), .072, .040), (g(372, 172, .355), .070, .038), (g(344, 238, .338), .044, .026)], .15, 1.04), ([(g(438, 92, .315), .074, .040), (g(446, 160, .376), .076, .042), (g(424, 246, .346), .044, .028)], 0, 1), ([(g(474, 92, .315), .054, .038), (g(490, 156, .366), .050, .038), (g(468, 230, .344), .018, .022)], 0, 1.06), ([(g(524, 112, .30), .056, .036), (g(552, 156, .345), .054, .034), (g(562, 198, .332), .030, .026)], -.1, .97),
                   ([(g(318, 150, .26), .056, .042), (g(306, 200, .315), .056, .042), (g(306, 258, .305), .036, .030)], .4, .98), ([(g(270, 170, .18), .070, .046), (g(272, 246, .250), .062, .046), (g(294, 314, .270), .034, .030)], .5, 1.02), ([(g(222, 186, .12), .056, .044), (g(222, 226, .165), .058, .044), (g(230, 252, .165), .044, .032)], .7, 1.06), ([(g(170, 200, -.02), .070, .050), (g(172, 250, .02), .072, .052), (g(152, 312, .01), .052, .042)], .9, .97),
                   ([(g(584, 138, .24), .054, .038), (g(610, 200, .285), .050, .038), (g(594, 248, .275), .034, .030)], -.4, 1.03), ([(g(576, 236, .20), .036, .036), (g(580, 270, .215), .036, .036), (g(582, 298, .20), .024, .028)], -.6, .94)], rnd)
    for q in ([(g(140, 250, -.06), .054, .046), (g(108, 284, -.06), .044, .040), (g(82, 282, -.06), .020, .024)], [(g(580, 146, .16), .040, .036), (g(622, 158, .17), .036, .034), (g(642, 140, .17), .022, .024)]): lock(p, q, HAIR, (0, 1, 0), 1.03, rnd)
    for x, y, z, w in ((164, 346, -.08, .062), (146, 376, -.14, .056), (204, 392, -.06, .054), (252, 402, -.02, .046)): lock(p, [(g(x + 8, y - 66, z), w * .9, w * .8), (g(x, y, z), w, w * .9), (g(x + 4, y + 26, z), w * .7, w * .6)], HAIR, (.45, 0, 1), rnd.uniform(.94, 1.05), rnd)
    for y in (1.14, 1.0): lock(p, [((.29, y + .10, -.06), .06, .05), ((.325, y, -.07), .062, .055), ((.31, y - .08, -.08), .044, .04)], HAIR, (0, 0, 1), 1, rnd)
    for i, x in enumerate((-.23, -.08, .08, .23)): lock(p, [((x, 1.26, -.30), .084, .05), ((x * 1.05, 1.08, -.355), .088, .058), ((x * 1.1, .945 - .02 * (i % 2), -.345), .060, .045)], HAIR, k=.94 + .1 * (i % 2), rnd=rnd)
    flatcap(p, S, 356, 172, CAP, rnd, tuft)

    p.part('prop'); a, e = b(702, 402, .13), b(606, 906, .13); W = '7a4636'; f = lambda u: a.lerp(e, u); rod(p, f(.12), f(1), ((0, .036), (.5, .040), (1, .034)), W, 8); rod(p, f(.12), f(.20), ((0, .050), (.1, .056), (.9, .056), (1, .048)), '6a4033', 8); rod(p, f(.05), f(.125), ((0, .030), (1, .060)), '4c3b3b', 9)
    c = b(702, 386, .13); q = pic(0); n = 74
    for i in range(n):
        y = 1 - 2 * (i + .5) / n; h = i * 2.39996; r = math.sqrt(1 - y * y); d = Vector(q((r * cos(h), y * .80, r * sin(h) * .55))); L = rnd.uniform(.205, .232); line(p, [c + d * .02, c + d * L], '574748', rnd.uniform(.82, 1.12), .0115)
    rod(p, tuple(c + Vector(q((-.032, .002, .075)))), tuple(c + Vector(q((.032, -.004, .075)))), ((0, .014), (1, .014)), '7a5347', 7)
    return p.model({'cloth', COAT, SHIRT, TROUSERS, '71666a'})


def mina():
    """The potion maker: a plum kerchief with coins, long dark waves, gold hoops, a zigzag skirt and a flask that bubbles."""
    p = Villager('Mina', '974062', 111); S = Sight(425, -6, -33); g, b, rnd = S.head, S.at, random.Random(10)
    SKIN, HAIR, INK, SHIRT, OLIVE, BELT, GOLD, WRAP = 'eb9a58', '43353a', '1f1416', 'f0d6b0', '6d6434', '74432f', 'efb03a', '855740'
    for s in (-1, 1): p.part('leg_R' if s < 0 else 'leg_L', (s * .122, .42, 0)); ankles(p, s, '7b4d38', '5d3b2f', '77493a', '5a382d', 'c08a3c')
    R = dict(E=b(318, 596, .01), G=b(284, 708, .07)); L = {k: Vector((-v.x, v.y, v.z)) for k, v in R.items()}
    for part, s, o in (('arm_R', -1, R), ('arm_L', 1, L), ('hold_L', 1, dict(E=b(596, 540, .02), G=b(698, 606, .15)))): limb(p, part, s, SHIRT, SHIRT, SKIN, cuff=(.095, .122), fat=1.05, big=1.04, **o)
    trunk(p, SHIRT, SKIN); hem = b(420, 928, .33).y; skirt(p, ((.665, .200, .146), (.54, .250, .190), (.32, .345, .280), (hem, .425, .335)), 'cloth', 10, .050); line(p, [b(452, 436, .125), b(480, 452, .134), b(502, 436, .125)], 'c99a68', .85); line(p, [b(480, 452, .134), b(484, 480, .138)], 'c99a68', .85)
    hull(p, [(b(480, 585, .15).y, .205, .148), (b(480, 505, .15).y, .194, .142)], OLIVE, .045, edge=.010); cut(p, S, [(428, 492), (555, 484), (566, 580), (416, 588)], .148, .022, OLIVE, edge=.007); line(p, [b(476, 540, .172), b(490, 550, .172), b(520, 545, .172)], OLIVE, .7); line(p, [b(500, 490, .172), b(500, 580, .172)], OLIVE, .7)
    for x, y in ((502, 496), (513, 518)): p.ball(tuple(b(x, y, .172)), .012, GOLD, 0, (1, 1, .6), fine=False)
    for q in (((378, 434, .05), (418, 456, .125), (440, 480, .155), (450, 510, .168)), ((500, 428, .06), (524, 446, .125), (538, 472, .155), (544, 504, .168))): cube(p, [(b(*v), .030, .011) for v in q], OLIVE, edge=.005)
    for x in (-.11, .11): cube(p, [((x, .885, .06), .028, .011), ((x, .895, -.04), .028, .011), ((x * .8, .800, -.150), .028, .011), ((x * .6, .64, -.158), .028, .011)], OLIVE, edge=.005)
    for x, y in ((452, 504), (544, 496)): p.disc(tuple(b(x, y, .182)), (0, 0, 1), .031, .016, 'c98a2c', 10); p.ball(tuple(b(x, y, .190)), .017, GOLD, 0, (1, 1, .6), fine=False)
    girdle(p, BELT, b(470, 640, .15).y, b(470, 590, .15).y, .004)
    # brown cloth where the skirt opens, a star on it; the gold border
    o = [b(x, y, z) for x, y, z in ((516, 648, .185), (588, 642, .175), (626, 845, .315), (520, 852, .345))]; slab(p, o[::-1], .016, WRAP, edge=.005); line(p, [b(556, 660, .200), b(570, 846, .345)], WRAP, .7, .003); t = patch(p, S, 586, 792, up=(.2, 1, 0)); p.plate(star(.050, .30), .009, 'f0c050', .002, t, 1, -.012)
    st = lambda *w: stitch(p, S, list(w), GOLD, .0105, 60, 0); st((190, 862), (240, 876), (292, 888), (344, 896), (396, 903), (440, 907), (480, 908)); st((480, 908), (486, 846), (440, 846)); st((206, 818), (216, 846), (252, 816), (270, 822), (294, 880)); st((306, 868), (350, 836), (394, 896)); st((402, 886), (440, 848), (472, 880))
    tree = p.surface()
    for x, y in ((248, 850), (346, 868), (444, 874)): p.plate(oval(.016, .016, 7), .010, GOLD, .002, patch(p, S, x, y, tree=tree), 1, -.01)
    c = b(560, 616, .190); o = Vector((.38, .05, 1)); p.disc(tuple(c), o, .086, .046, GOLD, 16, hole=.054); p.plate(oval(.058, .058, 14), .006, '8fb4b4', .002, lying(tuple(c), o), 1, -.02); bar(p, lying(tuple(c), o), (-.012, -.030), (.022, .026), .006, .012, 'e8eee6'); [p.ball(tuple(c + Vector((x, 0, .02))), .013, 'd1921f', 0, fine=False) for x in (-.072, .070)]
    # bag behind, a small flask on the belt, a charm on a strap
    t = purse(p, S, ((192, 662, -.13), (268, 690, -.05), (212, 836, -.03), (130, 800, -.12)), .080, '6e4238', belly=.012, folds=False); slab(p, [t(u, v, .006) for u, v in ((-1.03, -.10), (1.03, -.10), (1.03, 1.04), (-1.03, 1.04))], .016, '5f3832', edge=.006); cube(p, [(t(0, .10, .026), .018, .009), (t(-.02, -.32, .020), .018, .009)], GOLD, edge=.005)
    flask(p, tuple(b(413, 728, .315)), .088, up=(.09, 1, 0)); cube(p, [(b(448, 572, .200), .015, .009), (b(438, 612, .270), .015, .009)], '9a5a3a', edge=.004)
    cube(p, [(b(606, 590, .125), .014, .009), (b(616, 640, .170), .014, .009), (b(640, 682, .200), .013, .009)], '8a5236', edge=.004); c = b(646, 722, .215); p.disc(tuple(c), (.45, .1, 1), .058, .034, GOLD, 12); p.plate(oval(.040, .044, 10), .020, '8a5a2c', .003, lying(tuple(c), (.45, .1, 1)))

    p.part('head', (0, .89, 0)); p.hair = HAIR; F = g(470, 160, .33).y
    visage(p, S, SKIN, INK, '35292c', '5e241e', (((370, 246), (392, 237), (418, 238)), ((513, 224), (530, 214), (552, 216))), F + .01, -2, ('eb9857', 'ea9555', 'e99152'), bold=1.45)
    tuft = len(p.now['v']); dome(p, S, HAIR, F, F + .10, .315, .300, .02, shade=.95); hull(p, [(F - .012, .262, .10, 0, .246), (F + .08, .27, .10, 0, .235)], HAIR, .05, edge=.02, shade=.82)
    temples(p, HAIR, F, n=3)
    drop(p, HAIR, [([(g(432, 106, .31), .078, .036), (g(384, 150, .368), .086, .040), (g(334, 246, .335), .060, .034)], .25, 1), ([(g(352, 130, .25), .070, .042), (g(322, 190, .315), .078, .044), (g(310, 262, .300), .056, .036)], .45, 1.05), ([(g(330, 230, .28), .052, .036), (g(326, 290, .310), .050, .038), (g(324, 336, .300), .046, .034)], .4, .96),
                   ([(g(462, 104, .32), .040, .030), (g(458, 134, .362), .036, .030), (g(456, 166, .345), .012, .020)], 0, 1.06), ([(g(498, 104, .315), .060, .036), (g(548, 146, .360), .066, .038), (g(594, 214, .318), .046, .032)], -.1, 1), ([(g(588, 144, .25), .058, .040), (g(622, 210, .280), .048, .040), (g(594, 268, .270), .030, .032)], -.4, 1.05), ([(g(594, 262, .245), .030, .032), (g(634, 312, .255), .034, .034), (g(632, 354, .250), .018, .022)], -.4, .97),
                   ([(g(262, 230, .06), .060, .040), (g(244, 300, .09), .060, .042), (g(214, 384, .05), .058, .044)], .8, .95)], rnd)
    # long waves down the back
    drop(p, HAIR, [([(g(226, 330, -.06), .090, .07), (g(176, 446, -.10), .100, .08), (g(180, 540, -.12), .105, .085), (g(200, 640, -.12), .080, .06)], .8, 1), ([(g(290, 400, -.12), .085, .07), (g(256, 480, -.16), .095, .08), (g(262, 590, -.18), .095, .08), (g(268, 655, -.18), .070, .05)], .4, .93), ([(g(560, 350, -.02), .066, .06), (g(572, 420, -.02), .064, .06), (g(552, 462, -.02), .036, .04)], -.5, .95)], rnd)
    lock(p, [(g(208, 534, -.10), .046, .044), (g(150, 562, -.10), .046, .044), (g(84, 590, -.10), .050, .044)], HAIR, (0, 1, 0), 1.08, rnd)
    for i, x in enumerate((-.20, -.02, .16, .29)): lock(p, [((x, 1.22, -.28), .10, .06), ((x * 1.1, 1.0, -.355), .106, .07), ((x * 1.1, .78, -.33), .100, .065), ((x * 1.02, .62 + .05 * (i % 2), -.31), .066, .05)], HAIR, k=.94 + .1 * (i % 2), rnd=rnd)
    # the kerchief: laid from the forehead round to the nape, tied behind, its folds pulled that way
    t = brimmed(S, 366, 232, -.060, .70, .06); tuck(p, tuft, t, .33, -.014, 0, .30, .30); m = 14
    w = lambda r, d, y, dz=0, j=0: [t(((r + rnd.uniform(-j, j)) * cos(a), y + rnd.uniform(-j, j), (d + rnd.uniform(-j, j)) * sin(a) + dz)) for a in (2 * pi * (i + .5) / m for i in range(m))]
    P = [w(.345, .375, -.004), w(.378, .402, .000), w(.392, .415, .075, 0, .006), w(.378, .400, .170, -.01, .010), w(.300, .330, .265, -.03, .010), w(.18, .20, .325, -.05, .006), w(.05, .06, .340, -.06)]; rows(p, P, 'cloth', edge=.012, sharp=9)
    up = lambda v: v + (v - Vector(t((0, .05, 0)))).normalized() * .0015; line(p, [up(v) for v in P[2] + P[2][:1]], shade=.72, r=.004); line(p, [up(v.lerp(e, .55)) for v, e in zip(P[3] + P[3][:1], P[4] + P[4][:1])], shade=.76, r=.0035)
    cube(p, [(g(200, 160, -.18), .160, .13), (g(116, 200, -.28), .120, .08), (g(56, 236, -.36), .040, .026)], 'cloth', (0, .8, .5), edge=.014, pull=(.3, .1, .2)); cube(p, [(g(176, 296, -.20), .085, .07), (g(150, 346, -.22), .060, .055), (g(166, 376, -.20), .036, .036)], 'cloth', (0, .3, 1), edge=.012, pull=(.3, .2, 0), shade=.95)
    cube(p, [(g(168, 366, -.20), .030, .022), (g(110, 420, -.22), .076, .018), (g(82, 510, -.22), .022, .012)], 'cloth', (1, .6, 0), edge=.006, pull=(.5, .3, .2)); cube(p, [(g(160, 366, -.24), .030, .022), (g(150, 430, -.28), .056, .018), (g(170, 480, -.28), .018, .012)], 'cloth', (1, 0, .3), edge=.006, pull=(.5, -.2, .2), shade=.9)
    d = Vector((-.52, .12, .80)).normalized()
    for x, y, z in ((297, 188, .325), (233, 238, .205), (170, 280, .115)): o = g(x, y, z); p.disc(tuple(o), d, .056, .024, GOLD, 12); p.plate(oval(.040, .040, 12), .016, 'ffcf62', .003, lying(tuple(o), d)); p.ball(tuple(o + d * .016 + Vector((0, .036, 0))), .006, '7a4a20', 0, fine=False)
    hoop(p, tuple(g(294, 404, .055)), (-.35, 0, 1), .062, .016, GOLD, 16, 7); hoop(p, tuple(g(577, 364, .010)), (.25, 0, 1), .058, .015, GOLD, 16, 7)

    p.part('prop'); flask(p, tuple(b(723, 524, .14)), .138, up=(.0, 1, 0))
    return p.model({'cloth', SHIRT, OLIVE})


def rio():
    """The musician: pink hair in all directions, a gold hoop, a sage jacket, a satchel and an accordion that needs both hands."""
    p = Villager('Rio', '6fa283', 121); S = Sight(440, -30, -55); g, b, rnd = S.head, S.at, random.Random(7)
    SKIN, HAIR, INK, SHIRT, SHORTS, BAG, GOLD, PLUM = 'f09c5a', 'd9757a', '1f1416', 'f0d4ae', '7d5240', '74453d', 'eba931', '92404f'
    for s in (-1, 1): trousers(p, s, SHORTS, hem=.252, wide=.98); ankles(p, s, SKIN, '6d4335', '85523d', '61402f', '52352b', high=.36)
    R = dict(E=b(292, 580, .0), G=b(255, 690, .06)); L = {k: Vector((-v.x, v.y, v.z)) for k, v in R.items()}
    for part, s, o in (('arm_R', -1, R), ('arm_L', 1, L), ('hold_R', -1, dict(E=b(224, 552, .03), G=b(362, 592, .27))), ('hold_L', 1, dict(E=b(640, 560, .0), G=b(728, 604, .16)))): limb(p, part, s, 'cloth', SHIRT, SKIN, cuff=(.075, .118), long=True, fat=1.06, **o)
    trunk(p, SHIRT, SKIN, SHORTS); hull(p, [(b(480, 750, .16).y, .216, .158), (b(480, 660, .16).y, .208, .150)], SHIRT, .045, edge=.010)
    for x in (478, 520): line(p, [b(x, 690, .164), b(x, 746, .166)], 'c9a274', .85)
    line(p, [b(428, 455, .118), b(452, 448, .130), b(462, 468, .136), b(478, 446, .128), b(492, 456, .120)], 'c99a68', .85)
    V = lambda *o: [Vector(v) for v in o]
    flow(p, [[b(424, 446, .125), b(428, 560, .158), b(434, 690, .185), b(418, 798, .205)], [b(350, 440, .105), b(340, 560, .150), b(330, 690, .185), b(302, 780, .200)], V((-.205, .84, .0), (-.225, .66, .0), (-.265, .48, .0), (-.310, .345, .0)), V((-.13, .87, -.10), (-.15, .66, -.150), (-.18, .48, -.185), (-.20, .33, -.215)), V((.0, .88, -.115), (.0, .66, -.160), (.0, .48, -.200), (.0, .325, -.235)), V((.13, .87, -.10), (.15, .66, -.150), (.18, .48, -.185), (.20, .33, -.215)), V((.205, .84, .0), (.225, .66, .0), (.300, .48, .03), (.365, .345, .06)), [b(500, 440, .115), b(530, 560, .155), b(556, 690, .180), b(580, 794, .195)]], 14, 'cloth', .018, 1, .006)
    line(p, [b(300, 685, .200), b(360, 702, .205), b(362, 738, .210), b(320, 742, .210)], shade=.68); [p.ball(tuple(b(x, y, z)), .009, GOLD, 0, fine=False) for x, y, z in ((398, 744, .222), (596, 742, .200))]
    for q in ([(346, 420), (384, 410), (424, 454), (392, 482), (376, 456), (350, 462)], [(472, 388), (500, 388), (536, 436), (516, 474), (498, 448), (484, 428)]): cut(p, S, q, .152, .020, 'cloth', edge=.007, shade=1.05)
    cube(p, [((-.150, .870, .06), .050, .026), ((-.150, .900, -.04), .050, .026), ((-.09, .905, -.115), .050, .026), ((.09, .905, -.115), .050, .026), ((.150, .900, -.04), .050, .026), ((.120, .870, .06), .044, .024)], 'cloth', (0, 1, 0), edge=.010)
    # the satchel on its strap
    cube(p, [(b(546, 418, .10), .030, .010), (b(518, 470, .172), .030, .010), (b(430, 560, .200), .030, .010), (b(340, 652, .225), .030, .010), (b(296, 720, .235), .028, .010)], BAG, edge=.004); cube(p, [((.13, .90, .02), .030, .010), ((.10, .86, -.140), .030, .010), ((-.10, .62, -.200), .030, .010), ((-.30, .48, -.12), .030, .010)], BAG, edge=.004)
    t = purse(p, S, ((206, 640, .06), (294, 680, .150), (246, 832, .165), (134, 780, .07)), .100, BAG, belly=.018, folds=False); slab(p, [t(u, v, .006) for u, v in ((-1.03, .16), (-.5, -.02), (.5, -.02), (1.03, .16), (1.03, 1.04), (-1.03, 1.04))], .018, '86564c', edge=.007); slab(p, [t(-1.02, 1.05, .02), t(1.02, 1.05, .02), t(1.02, 1.05, -.10), t(-1.02, 1.05, -.10)], .018, '86564c', edge=.007)
    cube(p, [(t(-.08, .24, .028), .018, .010), (t(-.10, -.10, .020), .019, .010)], GOLD, edge=.005); cut(p, S, [(262, 712), (308, 726), (296, 772), (256, 754)], .225, .022, GOLD, edge=.006)

    p.part('head', (0, .89, 0)); p.hair = HAIR; F = g(480, 122, .33).y; C = g(372, 172, -.02)
    visage(p, S, SKIN, INK, 'c25a62', '4a1c18', (((356, 222), (378, 212), (406, 212)), ((511, 203), (530, 192), (556, 196))), F + .03, 0, ('f09a59', 'ef9757', 'ee9455'), bold=1.4)
    temples(p, HAIR, F, n=3)
    hull(p, [(.98, .26, .16, 0, -.13), (1.15, .30, .21, 0, -.12), (F, .30, .27, 0, -.05)], HAIR, .09, edge=.02, shade=.78); hull(p, [(F - .01, .285, .29, 0, .02), (F + .10, .26, .27, 0, .01), (F + .17, .14, .15, 0, 0)], HAIR, .09, edge=.02, shade=.8)
    def spike(o, d, w, h, L, k): d = Vector(d).normalized(); nugget(p, o, d, w, h, L, HAIR, k, rnd, tip=.92, edge=.010)
    for x, y, z, d, w, h, L in ((300, 92, -.02, (-.3, 1, .15), .092, .092, .12), (392, 82, -.10, (-.1, 1, .1), .080, .080, .16), (432, 70, .06, (.15, 1, .25), .100, .090, .13), (524, 92, .08, (.45, 1, .2), .084, .076, .12), (590, 140, .10, (1, .35, .35), .090, .084, .11), (604, 206, .06, (1, -.05, .3), .076, .070, .15), (212, 146, -.02, (-.8, .7, .3), .098, .084, .13), (312, 160, .22, (-.35, .35, 1), .112, .104, .11), (180, 226, -.06, (-1, .1, .3), .090, .086, .13), (236, 226, .10, (-.8, .15, .9), .088, .086, .11), (262, 120, .10, (-.6, .8, .5), .080, .078, .11), (190, 300, -.08, (-1, -.6, .2), .066, .064, .11), (222, 348, -.10, (-.6, -1, .1), .052, .050, .06), (366, 100, .22, (-.2, .9, .8), .072, .070, .09), (488, 86, .18, (.1, .8, .6), .080, .074, .12), (548, 116, .18, (.45, .7, .6), .076, .072, .11), (404, 78, .16, (-.1, 1, .6), .078, .074, .12), (346, 84, .10, (-.25, 1, .4), .078, .074, .12)): spike(g(x, y, z), d, w, h, L, rnd.uniform(.94, 1.05))
    drop(p, HAIR, [([(g(424, 66, .22), .088, .040), (g(456, 112, .378), .092, .042), (g(440, 192, .352), .080, .032)], 0, 1.04), ([(g(296, 210, .24), .044, .036), (g(300, 262, .285), .040, .034), (g(306, 306, .295), .018, .022)], .4, .95), ([(g(588, 196, .22), .030, .034), (g(592, 236, .235), .028, .032), (g(590, 266, .225), .012, .018)], -.5, .95), ([(g(540, 92, .26), .070, .042), (g(580, 134, .330), .070, .044), (g(598, 196, .300), .046, .034)], -.25, 1.02), ([(g(488, 84, .27), .054, .036), (g(522, 104, .350), .056, .034), (g(540, 134, .345), .040, .028)], 0, .97), ([(g(372, 118, .26), .060, .034), (g(350, 152, .345), .060, .034), (g(344, 206, .335), .046, .028)], .2, 1)], rnd)
    n = 40; R_ = (.335, .285, .340)
    for i in range(n):
        y = 1 - 2 * (i + .5) / n; h = i * 2.39996; e = Vector((math.sqrt(1 - y * y) * cos(h), y, math.sqrt(1 - y * y) * sin(h)))
        if e.z > .02 or y < -.75 or (e.x < -.5 and e.z > -.35): continue
        spike(Vector((C.x * 0 + e.x * R_[0], C.y + e.y * R_[1], -.02 + e.z * R_[2])) - e * .04, e + Vector((rnd.uniform(-.3, .3), .15, rnd.uniform(-.2, .2))), .100, .092, .125, rnd.uniform(.93, 1.05))
    hoop(p, tuple(g(266, 384, .075)), (-.35, 0, 1), .046, .012, GOLD, 14, 6)

    p.part('prop'); D = '5d3831'; k = lambda q, z, th, c, **o: cut(p, S, q, z, th, c, **o)
    k([(380, 482), (466, 506), (458, 716), (366, 690)], .285, .185, D, edge=.012); k([(462, 496), (506, 508), (502, 702), (454, 718)], .285, .205, GOLD, edge=.009); n = 5; P = lambda u, top: ((508 + 168 * u, 502 - 6 * u) if top else (502 + 146 * u, 692 - 8 * u))
    for i in range(n): a, e = i / n, (i + .62) / n; k([P(a, 1), P(e, 1), P(e, 0), P(a, 0)], .285, .195, PLUM, edge=.007); (x0, y0), (x1, y1), (x2, y2), (x3, y3) = P(e - .02, 1), P((i + 1.02) / n, 1), P((i + 1.02) / n, 0), P(e - .02, 0); k([(x0, y0 + 12), (x1, y1 + 12), (x2, y2 - 12), (x3, y3 - 12)], .275, .155, '6d2f3d', edge=.004)
    k([(674, 492), (720, 500), (702, 684), (646, 700)], .285, .205, GOLD, edge=.009); k([(716, 494), (750, 508), (714, 694), (696, 702)], .285, .185, D, edge=.012)
    for x, y in ((486, 538), (482, 666), (698, 530), (676, 652)): p.ball(tuple(b(x, y, .432)), .015, 'ffd06a', 0, (1, 1, .7), fine=False)
    for x, y in ((724, 536), (706, 660)): p.ball(tuple(b(x, y, .418)), .013, 'ffd06a', 0, (1, 1, .7), fine=False)
    for q in (((378, 536), (398, 526), (414, 548), (408, 562)), ((398, 612), (414, 604), (414, 626), (402, 634)), ((376, 660), (398, 652), (410, 664), (396, 674))): k(q, .412, .016, GOLD, edge=.005)
    return p.model({'cloth', SHIRT, SHORTS})


def nell():
    """The seamstress: a big copper bun with ribbons, freckles, a coat of patches, a bag full of thread."""
    p = Villager('Nell', '8aa2bf', 131); S = Sight(440, 6, -39); g, b, rnd = S.head, S.at, random.Random(17)
    SKIN, HAIR, INK, CREAM, PINK, PURPLE, BAG, STRAP, GOLD = 'f7bd93', 'cf7c3e', '2a1a1c', 'f0d8b2', 'df8580', '80779f', '85503a', '8a5338', 'edb13e'; THREAD = 'dcb25c'
    for s in (-1, 1): p.part('leg_R' if s < 0 else 'leg_L', (s * .122, .42, 0)); ankles(p, s, 'e2bd8a', '5d3b2e', '774936', '56372b', '4f3229', STITCH='8a5a45')
    R = dict(E=b(332, 590, .01), G=b(300, 700, .06)); L = {k: Vector((-v.x, v.y, v.z)) for k, v in R.items()}
    for part, s, o in (('arm_R', -1, R), ('arm_L', 1, L), ('hold_R', -1, dict(E=b(398, 606, .10), G=b(544, 640, .27))), ('hold_L', 1, dict(E=b(632, 590, .02), G=b(694, 688, .08)))):
        limb(p, part, s, 'cloth', CREAM, SKIN, cuff=(.085, .116), long=True, top=False, **o); stripes(p, part, s, Vector(o['E']), (CREAM, CREAM, PINK, 'cloth'), 1.06)
    trunk(p, 'cloth', SKIN); hem = b(440, 896, .33).y; m = 14; rows_ = ((b(440, 612, .16).y, .205, .150), (b(440, 690, .22).y, .285, .215), (b(440, 790, .28).y, .355, .280), (hem, .420, .330))
    cells = {(0, 2): PURPLE, (0, 3): PINK, (0, 4): 'cloth', (1, 2): 'cloth', (1, 3): CREAM, (1, 4): 'cloth', (2, 3): CREAM}
    def patchwork(i, k):
        a = 2 * pi * (i + 1) / (m * 2); y0, w0, d0 = rows_[k]; y1, w1, d1 = rows_[k + 1]; w, d = (w0 + w1) / 2, (d0 + d1) / 2; x, z = w * cos(a), d * sin(a)
        if z < .10: return (None, PURPLE, None, CREAM, None, PINK, None)[(i // 3 * 3 + k * 2) % 7]
        q = S.look((x, (y0 + y1) / 2, z), False).x; mid = 455 + (440 - 440); c = 0 if q < 320 else 2 if q < 402 else 3 if q < 503 else 4 if q < 575 else 5
        return {0: ('cloth', PURPLE, 'cloth'), 2: ('cloth', PURPLE, 'cloth'), 3: ('cloth', PINK, CREAM), 4: ('cloth', 'cloth', 'cloth'), 5: (PURPLE, PINK, PURPLE)}[c][k]
    skirt(p, rows_, 'cloth', m, .010, panel=patchwork)
    for w in (((338, 694), (556, 694)), ((318, 792), (556, 796)), ((402, 700), (390, 888)), ((504, 700), (502, 892)), ((330, 700), (300, 850)), ((400, 842), (330, 832)), ((620, 745), (655, 742)), ((610, 690), (650, 860))): stitch(p, S, w, THREAD, .0045, 9, 8, off=.002)
    for x, y in ((460, 738), (532, 708), (398, 740), (350, 786), (378, 882)): p.ball(patch(p, S, x, y)((0, 0, .003)), .010, GOLD, 0, fine=False)
    # sash, its long end with a fringe; the front of the coat
    girdle(p, CREAM, b(470, 628, .16).y, b(470, 586, .16).y, .004); cube(p, [(b(585, 600, .160), .040, .016), (b(590, 700, .245), .044, .014), (b(602, 780, .312), .052, .014)], CREAM, edge=.005)
    for i in range(4): cube(p, [(b(578 + 16 * i, 776, .312), .0125, .012), (b(584 + 18 * i, 838 - 3 * i, .345), .0145, .012)], CREAM, edge=.004, shade=1 - .06 * (i % 2))
    cut(p, S, [(440, 465), (512, 480), (512, 530), (470, 545), (420, 540)], .136, .014, CREAM, edge=.005); line(p, [b(486, 488, .148), b(482, 496, .148), b(488, 502, .148)], '6a4a3c', 1, .004)
    for y in (566,): p.disc(tuple(b(566, y, .152)), (0, 0, 1), .024, .016, GOLD, 10); p.ball(tuple(b(566, y, .162)), .010, 'ffd36b', 0, fine=False)
    for q in (((388, 436, -.02), (404, 414, .070), (456, 432, .140), (506, 466, .165)), ((590, 436, -.02), (570, 416, .060), (545, 436, .125), (516, 466, .160))): cube(p, [(b(*v), w, e) for v, w, e in zip(q, (.040, .050, .046, .030), (.022, .030, .030, .022))], 'cloth', (0, 1, .3), edge=.010, pull=(.25, .1, .1))
    cube(p, [((-.165, .885, -.01), .040, .024), ((-.11, .900, -.115), .050, .028), ((.11, .900, -.115), .050, .028), ((.165, .885, -.01), .040, .024)], 'cloth', (0, 1, 0), edge=.010); stitch(p, S, ((430, 446), (490, 474)), THREAD, .004, 8, 7)
    # the bag and its strap
    cube(p, [(b(590, 440, .06), .032, .011), (b(550, 490, .165), .032, .011), (b(500, 548, .180), .032, .011), (b(420, 625, .215), .032, .011), (b(352, 672, .265), .032, .011), (b(316, 740, .275), .032, .011)], STRAP, edge=.004); cube(p, [((.15, .88, .02), .030, .011), ((.09, .85, -.145), .030, .011), ((-.12, .66, -.175), .030, .011), ((-.32, .55, -.10), .030, .011)], STRAP, edge=.004); cube(p, [(b(392, 444, .03), .030, .011), (b(330, 520, .02), .032, .011), (b(262, 590, .10), .032, .011)], STRAP, (0, .4, 1), edge=.004)
    for x, y, z in ((546, 498, .180), (338, 684, .285)): p.frame(tuple(b(x, y, z)), (.1, .1, 1), .014, .020, .012, .014, GOLD, up=(.4, 1, 0), r=.4); p.ball(tuple(b(x, y, z + .008)), .012, 'ffd36b', 0, fine=False)
    t = purse(p, S, ((128, 676, .120), (316, 700, .262), (262, 852, .290), (84, 786, .150)), .125, BAG, belly=.016, folds=False); line(p, [t(u, .10, .002) for u in (-.95, -.4, .2, .9)], BAG, .66, .004); cube(p, [(b(142, 606, .02), .070, .013), (b(104, 660, .06), .072, .013), (b(80, 704, .08), .060, .012)], '6d4030', (.6, 0, .8), edge=.005)
    p.plate(star(.056, .46, .1), .012, GOLD, .004, lambda v: tuple(t(.40 + v[0] / .19, -.10 + v[1] / .15, v[2])), 1, -.004); cube(p, [(t(-.35, .62, .008), .008, .007), (t(-.15, .52, .008), .008, .007), (t(.05, .62, .008), .008, .007)], 'b57a34', (0, 1, 0), edge=.002)
    for (x0, y0), (x1, y1), r, col, z in (((168, 694), (203, 562), .084, 'cf82a6', .190), ((246, 722), (282, 604), .080, '7aa6b2', .255)):
        a, e = b(x0, y0, z), b(x1, y1, z); rod(p, tuple(a), tuple(e), ((0, r * .96), (.03, r), (.17, r), (.18, r * .72), (.82, r * .72), (.83, r), (.97, r), (1, r * .96)), CREAM, 14); f = lambda u: tuple(a.lerp(e, u)); rod(p, f(.17), f(.83), [(i / 12, r * (.80 + .05 * (i % 2))) for i in range(13)], col, 14); o = e + (e - a).normalized() * .012; hoop(p, tuple(o), (.15, .75, .6), .036, .012, 'c98c34', 11, 5)

    p.part('head', (0, .89, 0)); p.hair = HAIR; F = g(490, 138, .33).y
    visage(p, S, SKIN, INK, 'b0622c', '7a2f28', (((406, 230), (424, 219), (446, 222)), ((548, 206), (565, 201), (582, 209))), F + .01, 0); p.painted.add('e0935f')
    for s in (-1, 1):
        for x, y in ((.105, .012), (.135, .030), (.150, .000), (.178, .016), (.190, -.020), (.165, -.034), (.120, -.022), (.070, .022)): p.dot((s * x + rnd.uniform(-.008, .008), 1.050 + y + rnd.uniform(-.006, .006), .3306), .0060, .0054, 'e0935f', 6)
    dome(p, S, HAIR, F, F + .10, .305, .270, .0); hull(p, [(F - .010, .250, .10, 0, .236), (F + .06, .24, .09, 0, .210)], HAIR, .05, edge=.02, shade=.82)
    temples(p, HAIR, F, (-1, 1))
    # broad panels that start at the parting on top of the head, bend over its edge and end in a point (Tina, 2026-12-26: no slabs pinned to the front)
    X = g(484, 129, .33).x; E = lambda x, y, z, w, h: (Vector((x, F + y, z)), w, h)
    for way, across, k in (([E(X - .00, .105, -.17, .10, .03), E(-.19, .100, -.16, .115, .04), E(-.315, -.02, -.13, .110, .045), E(-.330, -.17, -.12, .070, .035)], (0, 0, 1), .95), ([E(X + .00, .105, -.17, .10, .03), E(.20, .095, -.16, .115, .04), E(.315, -.02, -.13, .110, .045), E(.335, -.20, -.13, .070, .035)], (0, 0, 1), .97),
                           ([E(X + .01, .092, .02, .10, .03), E(-.18, .090, .03, .115, .04), E(-.310, .00, .07, .110, .046), E(-.335, -.13, .10, .080, .040), E(-.318, -.24, .11, .024, .022)], (0, 0, 1), 1.03), ([E(X - .01, .092, .02, .10, .03), E(.20, .082, .03, .115, .04), E(.312, .00, .06, .105, .046), E(.330, -.12, .08, .070, .040), E(.315, -.22, .09, .024, .022)], (0, 0, 1), 1.02)): lock(p, way, HAIR, across, k, rnd)
    # the fringe: one broad bent sheet to each side of the parting, from the crown over the edge to the hairline
    for way, k in (((((X, .128, .02), (X, .130, .24), (X, .080, .336), (X, .012, .350)), ((X - .10, .140, .02), (X - .115, .158, .26), (X - .115, .078, .390), (X - .08, -.018, .384)), ((-.20, .126, .02), (-.225, .118, .26), (-.225, .026, .390), (-.165, -.086, .390)), ((-.290, .045, .06), (-.305, .012, .23), (-.295, -.065, .336), (-.235, -.158, .362)), ((-.340, -.09, .10), (-.345, -.10, .21), (-.330, -.155, .302), (-.285, -.218, .328)), ((-.330, -.18, .14), (-.332, -.20, .20), (-.318, -.232, .26), (-.300, -.252, .288))), 1.05),
                   ((((X, .126, .02), (X, .124, .24), (X, .074, .332), (X, .012, .346)), ((.135, .134, .02), (.145, .142, .25), (.150, .064, .374), (.115, -.018, .372)), ((.23, .112, .02), (.255, .090, .24), (.255, .006, .356), (.205, -.078, .362)), ((.306, .015, .06), (.320, -.016, .20), (.310, -.080, .296), (.275, -.138, .320)), ((.338, -.11, .10), (.340, -.12, .18), (.328, -.168, .25), (.300, -.205, .280))), 1)): sheet(p, [[Vector((x, F + y, z)) for x, y, z in r] for r in way], Vector((0, F - .12, .02)), .040, HAIR, k)
    # the long lock in front of each ear, in one piece
    drop(p, HAIR, [([(g(356, 185, .20), .044, .030), (g(342, 262, .278), .054, .036), (g(344, 330, .318), .048, .036), (g(340, 410, .312), .036, .028), (g(330, 462, .300), .014, .014)], .35, .97), ([(g(616, 210, .17), .036, .030), (g(652, 272, .250), .044, .040), (g(690, 328, .268), .038, .036), (g(676, 384, .262), .028, .028), (g(642, 416, .255), .012, .012)], -.4, .97),
                   ([(g(300, 120, .06), .080, .042), (g(256, 204, .10), .080, .040), (g(250, 290, .09), .064, .036)], .85, 1.0), ([(g(250, 260, .00), .076, .046), (g(214, 340, -.04), .080, .048), (g(232, 424, -.05), .066, .040)], .9, .94)], rnd)
    for i, x in enumerate((-.22, -.07, .08, .23)): lock(p, [((x * .7 - .04, 1.40, -.24), .080, .05), ((x * 1.05, 1.22, -.315), .090, .055), ((x, 1.02 - .03 * (i % 2), -.31), .070, .045)], HAIR, k=.94 + .1 * (i % 2), rnd=rnd)
    for y in (1.16, 1.02): lock(p, [((.29, y + .11, -.06), .07, .05), ((.325, y, -.07), .072, .055), ((.30, y - .08, -.08), .050, .04)], HAIR, (0, 0, 1), 1, rnd)
    first = len(p.now['v']); c = g(292, 118, -.12); f = Vector((-.66, .42, -.24)).normalized(); bun(p, c + f * .205, f, .180, HAIR, rnd, 7); rod(p, tuple(c - f * .035), tuple(c + f * .058), ((0, .140), (.2, .160), (.8, .160), (1, .145)), CREAM, 11)
    k = c + f * .015 + Vector((-.095, -.115, .085)); o = k - g(196, 206, .03); nugget(p, k, (-.3, 0, 1), .044, .044, .040, 'cloth', 1, rnd, tip=.8)              # the ribbon hangs from the band of the bun
    for x, y, u, v, w, z, col, q in ((138, 240, 98, 282, .036, .02, 'cloth', .94), (120, 306, 54, 408, .034, .01, 'cloth', 1.03), (146, 330, 88, 434, .034, .03, 'cloth', .97), (176, 330, 160, 470, .044, -.05, CREAM, .92)): e = g(u, v, z - .03) + o; cube(p, [(k + Vector((0, 0, -.01)), .018, .010), (g(x, y, z) + o, w * .9, .011), (e, w, .010)], col, (e - k).cross(Vector((.3, 0, 1))), edge=.004, shade=q, pull=(.3, .2, .2))
    p.buns.append([first, len(p.now['v']) - 1]); p.plate(star(.050, .55, .3), .016, GOLD, .004, lying(tuple(g(292, 420, .11)), (-.45, 0, 1)), 1, -.012); p.tube([tuple(g(296, 385, .10)), tuple(g(293, 405, .11))], .006, GOLD, 5)
    return p.model({'cloth', CREAM, PINK, PURPLE})


def oak():
    """The carpenter: a rust cap, black curls, square gold glasses, a pencil behind the ear, green dungarees, a mallet."""
    p = Villager('Oak', '66734d', 141); S = Sight(380, 0, -49); g, b, rnd = S.head, S.at, random.Random(9)
    SKIN, HAIR, INK, SHIRT, GLOVE, BELT, BAG, GOLD, CAP = 'b0663f', '46363a', '1f1416', 'f0d6b0', '95523d', '6b4230', '80503e', 'f0b338', 'b94f39'
    for s in (-1, 1): trousers(p, s, 'cloth', hem=.252, cuff=.075); boots(p, s, '754a3a', '8d5a47', '65412f', STITCH='c08a3c', top=.31)
    R = dict(E=b(236, 560, .01), G=b(172, 690, .07)); L = {k: Vector((-v.x, v.y, v.z)) for k, v in R.items()}
    for part, s, o in (('arm_R', -1, R), ('arm_L', 1, L), ('hold_L', 1, dict(E=b(545, 545, .0), G=b(634, 628, .13)))): limb(p, part, s, SHIRT, SHIRT, '8a4c38', GLOVE, cuff=(.100, .124), big=1.10, **o); f = (o['G'] - o['E']).normalized(); cube(p, [(o['G'] - f * .115, .090, .086), (o['G'] - f * .03, .094, .090)], GLOVE, (0, 0, 1) if abs(f.z) < .9 else (0, 1, 0), edge=.014)
    trunk(p, SHIRT, SKIN, 'cloth'); coil(p, b(410, 446, .10).y, .100, .092, .016, .010, SHIRT, n=10); line(p, [b(420, 445, .118), b(420, 482, .138)], 'c99a68', .85)
    Y = lambda y: b(430, y, .15).y; hull(p, [(Y(612), .208, .150), (Y(540), .200, .146)], 'cloth', .045, edge=.012); cut(p, S, [(352, 492), (498, 486), (508, 540), (518, 612), (326, 616), (342, 540)], .146, .026, 'cloth', edge=.010)
    cut(p, S, [(388, 522), (478, 520), (478, 578), (468, 586), (404, 588), (390, 574)], .168, .012, 'cloth', edge=.004, shade=1.05); line(p, [b(388, 532, .180), b(478, 530, .180)], shade=.7); line(p, [b(434, 492, .172), b(434, 520, .172)], shade=.72)
    for q in (((310, 422, .05), (338, 430, .115), (358, 462, .150), (368, 500, .166)), ((432, 412, .06), (458, 424, .120), (476, 460, .150), (487, 498, .166))): cube(p, [(b(*v), .034, .012) for v in q], 'cloth', edge=.005)
    for x in (-.115, .115): cube(p, [((x, .868, .06), .032, .012), ((x, .872, -.04), .032, .012), ((x * .8, .800, -.138), .032, .012), ((x * .5, .62, -.155), .032, .012)], 'cloth', edge=.005)
    for x, y in ((368, 506), (488, 502)): cut(p, S, [(x - 20, y - 18), (x + 20, y - 19), (x + 20, y + 10), (x + 14, y + 20), (x - 14, y + 20), (x - 20, y + 12)], .176, .022, GOLD, edge=.007); p.ball(tuple(b(x, y, .194)), .014, 'ffd36b', 0, (1, 1, .6), fine=False)
    hull(p, [(Y(690), .218, .154), (Y(612), .212, .150)], 'cloth', .045, edge=.012)
    girdle(p, BELT, Y(642), Y(602)); p.frame(b(446, 621, .168), (0, .02, 1), .042, .030, .018, .018, GOLD, r=.15); [cube(p, [(b(446 + x, 621, .172), .012, .006), (b(446 + x * .6, 621, .172), .010, .006)], GOLD, (0, 1, 0), edge=.002) for x in (-20, 20)]
    for x, w, c in ((332, .028, '5b3630'), (365, .018, 'cloth'), (512, .018, 'cloth')): cube(p, [(b(x, 600, .162), w, .011), (b(x, 648, .164), w, .011)], c, edge=.004)
    line(p, [b(424, 650, .152), b(424, 705, .154)], shade=.66); line(p, [b(458, 650, .152), b(456, 700, .154), b(420, 728, .154)], shade=.66)
    t = purse(p, S, ((238, 652, .165), (306, 660, .225), (300, 784, .235), (208, 770, .175)), .060, '6b433c', belly=.010, folds=False); slab(p, [t(u, v, .006) for u, v in ((-1.03, .22), (1.03, .22), (1.03, 1.04), (-1.03, 1.04))], .014, '5b3835', edge=.005); cube(p, [(t(.0, .36, .024), .015, .009), (t(.0, .02, .018), .016, .009)], GOLD, edge=.004)
    t = purse(p, S, ((474, 656, .185), (584, 652, .150), (594, 774, .165), (486, 782, .205)), .060, BAG, belly=.010, folds=False); slab(p, [t(u, v, .006) for u, v in ((-.45, .36), (1.03, .30), (1.03, 1.05), (-.45, 1.05))], .016, '8f5c48', edge=.005); cube(p, [(t(.36, .98, .024), .022, .009), (t(.36, .30, .026), .022, .009), (t(.36, .02, .016), .020, .008)], '7a4a36', edge=.004); p.ball(tuple(t(.36, .55, .040)), .014, GOLD, 0, (1, 1, .7), fine=False); rod(p, tuple(b(548, 650, .13)), tuple(b(548, 616, .13)), ((0, .026), (.6, .026), (.65, .032), (1, .030)), 'a8772f', 8)
    z = .290
    for q in ([(312, 652), (340, 650), (337, 795), (302, 795)], [(303, 764), (408, 764), (435, 795), (302, 795)]): cut(p, S, q, z, .022, GOLD, edge=.004)
    cut(p, S, [(318, 650), (344, 650), (435, 795), (404, 795)], z + .001, .021, GOLD, edge=.004); [p.ball(tuple(b(x, y, z + .017)), .006, '7a4a20', 0, fine=False) for x, y in ((358, 698), (376, 728), (320, 775), (394, 772), (330, 664))]; line(p, [b(330, 664, z), b(330, 642, .190)], GOLD, 1, .006)

    p.part('head', (0, .89, 0)); p.hair = HAIR; F = g(420, 152, .33).y; C = g(345, 240, -.02)
    visage(p, S, SKIN, INK, '3a2a2c', INK, (((330, 214), (352, 209), (376, 211)), ((484, 197), (505, 193), (526, 194))), F + .01, 0, bold=1.3)
    tuft = len(p.now['v']); dome(p, S, HAIR, F, F + .09, .300, .295, .02, shade=.85); hull(p, [(F - .010, .262, .10, 0, .246), (F + .08, .27, .10, 0, .235)], HAIR, .05, edge=.02, shade=.8)
    temples(p, HAIR, F, n=3)
    mop(p, S, C, (.325, .30, .345), ((265, 206, 46, 42), (232, 226, 34, 34), (264, 262, 32, 48), (118, 296, 34, 38), (156, 262, 40, 40), (160, 342, 38, 40), (200, 386, 32, 30), (246, 392, 34, 24), (590, 184, 44, 36), (574, 236, 26, 28), (556, 172, 30, 34)), (HAIR, '4c3b3f'), rnd, 24, .100, .075, low=-.85, front=-.15)
    drop(p, HAIR, [([(g(438, 108, .32), .078, .040), (g(442, 134, .372), .078, .040), (g(434, 184, .350), .072, .032)], 0, 1), ([(g(510, 104, .31), .060, .040), (g(532, 134, .358), .060, .038), (g(538, 166, .340), .050, .032)], -.1, 1.05), ([(g(340, 160, .29), .060, .036), (g(338, 180, .345), .058, .034), (g(330, 200, .335), .046, .028)], .15, .97)], rnd)
    flatcap(p, S, 338, 170, CAP, rnd, tuft, .50, .13, 1.00, -.070, .600)
    # glasses, a pencil behind the ear
    for s in (-1, 1): p.frame((s * .139, 1.128, .372), (s * .05, 0, 1), .076, .080, .015, .022, GOLD, r=.10); cube(p, [((s * .228, 1.128, .368), .009, .010), ((s * .290, 1.120, .24), .009, .009), ((s * .318, 1.115, .10), .009, .009)], 'c98f3a', (0, 1, 0), edge=.003)
    cube(p, [((-.052, 1.140, .374), .010, .009), ((0, 1.150, .378), .010, .009), ((.052, 1.140, .374), .010, .009)], GOLD, (0, 1, 0), edge=.003)
    a, e = S.ear(250, 292, -.375), S.ear(136, 214, -.460); f = lambda u: tuple(a.lerp(e, u)); rod(p, f(0), f(.70), ((0, .030), (1, .030)), 'f2ab2a', 6); rod(p, f(.70), f(.90), ((0, .030), (1, .011)), 'efc79a', 6); rod(p, f(.90), f(1), ((0, .011), (1, .002)), '3a3034', 6)

    p.part('prop'); H = '7a4636'; WOOD = 'b9713f'; rod(p, tuple(b(664, 478, .13)), tuple(b(596, 726, .12)), ((0, .036), (.5, .036), (1, .026)), H, 8)
    cut(p, S, [(632, 347), (668, 352), (806, 434), (758, 544), (720, 540), (578, 458)], .045, .175, WOOD, edge=.014); cut(p, S, [(652, 366), (768, 436), (722, 534), (604, 458)], .162, .012, 'c67c47', edge=.004)
    for q in (((686, 388), (636, 478)), ((736, 418), (690, 514)), ((760, 434), (742, 474))): line(p, [b(*v, .1745) for v in q], WOOD, .66, .0035)
    rod(p, tuple(b(702, 366, .10)), tuple(b(752, 396, .10)), ((0, .017), (1, .017)), 'a8653b', 7)
    return p.model({'cloth', SHIRT})


def lumi():
    """The baker: two violet buns with a gold ring, a tiny chef's hat, a stitched apron, a whisk, a warm loaf in paper."""
    p = Villager('Lumi', 'b387bd', 151); S = Sight(425, -10, -31); g, b, rnd = S.head, S.at, random.Random(6)
    SKIN, HAIR, INK, CREAM, APRON, GOLD, PLUM, LILAC = 'f8b587', '93688c', '2a1a1c', 'efd6b2', 'f2d7ae', 'e9a834', '7f4254', 'c284b0'
    for s in (-1, 1): p.part('leg_R' if s < 0 else 'leg_L', (s * .122, .42, 0)); hull(p, [(.165, .108, .112, s * .172, -.020), (.40, .108, .112, s * .150, -.006)], '6d3a45', .02, edge=.012); boots(p, s, '5f3c2e', '7b4b37', '5a392c', top=.175, straps=False, flap=False, SEAM='c08a3c')
    R = dict(E=b(292, 556, .01), G=b(238, 668, .07)); L = {k: Vector((-v.x, v.y, v.z)) for k, v in R.items()}
    for part, s, o in (('arm_R', -1, R), ('arm_L', 1, L), ('hold_L', 1, dict(E=b(604, 600, .10), G=b(678, 622, .28)))): limb(p, part, s, CREAM, CREAM, SKIN, cuff=(.098, .124), big=1.05, **o)
    trunk(p, CREAM, SKIN); line(p, [b(398, 470, .125), b(410, 520, .140), b(414, 568, .146)], 'b08f68', .85); p.disc(tuple(b(426, 488, .138)), (0, 0, 1), .020, .010, '7a4a3c', 9)
    skirt(p, ((.60, .205, .150), (.46, .290, .215), (.30, .385, .300), (b(430, 902, .36).y, .470, .362)), PLUM, 12, .018)
    top, hem = b(440, 605, .16).y, b(440, 880, .36).y; ring = lambda k, t: (lambda a, w, d, y, f: (w * f * cos(a), y, d * f * sin(a) + .004))(pi / 2 - 1.42 + 2.95 * t, (.216, .312, .404, .474)[k], (.160, .236, .320, .384)[k], top + (hem - top) * (0, .35, .70, 1)[k], 1 + .016 * k / 3 * (-1) ** round(t * 16)); p.drape((4, 16), ring, APRON, .014)
    for o in (((458, 625), (466, 690)), ((500, 620), (520, 720)), ((540, 615), (572, 690)), ((300, 780), (270, 860)), ((420, 800), (416, 872)), ((345, 805), (336, 868)), ((540, 825), (544, 870))): stitch(p, S, o, APRON, .0028, 80, 1, off=.001, shade=.78)
    hull(p, [(b(470, 612, .16).y, .216, .160), (b(470, 572, .16).y, .212, .156)], APRON, .040, edge=.008); [p.ball(tuple(b(x, y, .166)), .007, 'b9a07c', 0, fine=False) for x, y in ((450, 594), (538, 586))]
    # neckerchief
    for q in (((326, 446, -.02), (360, 432, .075), (412, 440, .140), (464, 456, .170)), ((540, 438, -.02), (522, 430, .070), (505, 436, .125), (488, 452, .168))): cube(p, [(b(*v), w, e) for v, w, e in zip(q, (.036, .044, .040, .026), (.020, .028, .026, .020))], 'cloth', (0, 1, .5), edge=.010, pull=(.2, .2, .1))
    cube(p, [((-.170, .880, -.01), .038, .022), ((-.11, .893, -.120), .046, .024), ((.11, .893, -.120), .046, .024), ((.170, .880, -.01), .038, .022)], 'cloth', (0, 1, 0), edge=.010); nugget(p, b(480, 466, .184), (0, .1, 1), .036, .040, .026, 'cloth', 1.05, rnd, tip=.8)
    for q in (((474, 482, .178), (462, 526, .196), (452, 564, .188)), ((488, 480, .178), (518, 512, .192), (552, 550, .178))): cube(p, [(b(*v), w, .014) for v, w in zip(q, (.018, .046, .010))], 'cloth', edge=.005, pull=(.5, .1, 0))
    # leaves stitched in gold
    tree = p.surface(); leaf = lambda t, a, k=1, h=.007: p.plate([(k * (u * cos(a) - v * sin(a)), k * (u * sin(a) + v * cos(a))) for u, v in ((-.020, 0), (-.004, -.010), (.020, 0), (-.004, .010))], h, GOLD, .002, t, 1, -.012)
    for x, y, a in ((536, 764, 90), (523, 780, 125), (550, 778, 55), (516, 808, 165), (560, 806, 15), (500, 790, 130), (480, 778, 120), (456, 766, 125), (446, 792, 165), (470, 794, 150), (484, 812, 10), (574, 796, 20), (580, 774, 70), (598, 772, 60), (602, 754, 80), (609, 778, 30), (594, 796, 10)): leaf(patch(p, S, x, y, tree=tree), a * pi / 180, 1.3)
    for w in ([(442, 778), (478, 802), (535, 816), (584, 796), (604, 758)], [(536, 816), (536, 776)]): stitch(p, S, w, GOLD, .0045, 60, 0)
    # whisk
    W = lambda x, y, d=.30: tuple(b(x, y, d + .02)); f = (-.37, 0, .93); hoop(p, W(399, 596, .215), f, .044, .015, GOLD, 12); rod(p, W(388, 622, .245), W(376, 662, .29), ((0, .018), (.2, .026), (.45, .018), (.7, .026), (1, .020)), GOLD, 8)
    for (x, y, d), (u, v) in (((294, 750, .30), (308, 700)), ((322, 758, .37), (346, 710)), ((346, 764, .38), (366, 710)), ((374, 766, .37), (386, 706)), ((400, 766, .30), (408, 704)), ((345, 752, .25), (360, 706))): p.tube([W(376, 660), W((376 + u) / 2 - (6 if u < 330 else -6 if u > 400 else 0), 676, .29 + (d - .30) * .3), W(u, v, d), W(x, y, d)], .0075, GOLD, 5)
    e = Vector(W(402, 784)) - Vector(W(286, 760)); u = e.normalized(); q = Vector(f).normalized(); v = q.cross(u); vs = []; m = Vector(W(345, 772))
    for i in range(16):
        a = 2 * pi * i / 16; o = m + u * .106 * cos(a) + (q + Vector((0, -.25, 0))) * .074 * sin(a); n = (u * cos(a) + q * sin(a)).normalized(); vs += [tuple(o + n * h + v * k) for h, k in ((-.008, -.024), (.010, -.024), (.010, .024), (-.008, .024))]
    p.skin(vs, 4, GOLD, closed=True)

    p.part('head', (0, .89, 0)); p.hair = HAIR; F = g(440, 150, .33).y; T = g(400, 92, -.02).y
    visage(p, S, SKIN, INK, '6b4a68', '7a2f38', (((370, 246), (388, 235), (408, 234)), ((512, 219), (530, 213), (548, 218))), F + .01, 0, ('f7b083', 'f7ab7e', 'f6a579'))
    dome(p, S, HAIR, F, F + .10, .305, .270, .0); hull(p, [(F - .010, .250, .10, 0, .236), (F + .06, .24, .09, 0, .210)], HAIR, .05, edge=.02, shade=.82)
    temples(p, HAIR, F, (-1, 1))
    # broad panels from the parting over the sides, then the fringe: four sheets from the crown over the edge down to the brows
    E = lambda x, y, z, w, h: (Vector((x, F + y, z)), w, h)
    for s in (-1, 1):
        for z, k, y in ((-.17, .95, .105), (.02, 1.02, .092)): lock(p, [E(s * -.005, y, z, .10, .03), E(s * .19, y - .006, z + .01, .115, .04), E(s * .312, -.02, z + .04, .110, .045), E(s * .332, -.20, z + .05, .080, .036)], HAIR, (0, 0, 1), k * (1 + .01 * s), rnd)
    for x0, x1, low, k in ((-.306, -.150, -.128, .99), (-.146, -.008, -.108, 1.05), (.000, .144, -.112, 1.01), (.148, .302, -.124, .97)):
        way = []
        for u in (0, .5, 1):
            x = x0 + (x1 - x0) * u; q = (x / .300) ** 2; puff = .014 * (1 - (2 * u - 1) ** 2); n = x + (.004 if u == 0 else -(.014 if x1 < 0 else .004) if u == 1 else 0)
            way.append([Vector((x * .8, F + .128 - .02 * q, .02)), Vector((x * .95, F + .112 - .035 * q + puff, .255 - .03 * q)), Vector((x, F + .045 - .020 * q + puff * .5, .345 - .045 * q * q + puff)), Vector((n, F + low, .374 - .045 * q * q + puff * .5))])
        sheet(p, way, Vector((0, F - .12, .02)), .036, HAIR, k)
    drop(p, HAIR, [([(g(560, 150, .12), .040, .028), (g(594, 196, .235), .044, .036), (g(612, 300, .275), .044, .036), (g(596, 398, .270), .036, .028)], -.45, 1.03),
                   ([(g(330, 170, .17), .050, .030), (g(308, 230, .265), .066, .040), (g(314, 320, .310), .064, .040), (g(334, 424, .305), .050, .032)], .4, .98), ([(g(280, 146, .04), .080, .036), (g(262, 224, .08), .078, .038), (g(252, 300, .08), .066, .034)], .85, 1.04), ([(g(230, 220, -.08), .080, .042), (g(208, 300, -.06), .086, .046), (g(220, 380, -.06), .070, .040)], .95, .94), ([(g(270, 350, -.02), .060, .04), (g(252, 400, -.02), .060, .04), (g(276, 428, -.02), .044, .03)], .8, .9)], rnd)
    for i, x in enumerate((-.24, -.08, .08, .24)): lock(p, [((x * .7, 1.46, -.20), .080, .045), ((x * 1.05, 1.22, -.330), .092, .050), ((x, .95 - .02 * (i % 2), -.32), .074, .040)], HAIR, k=.94 + .1 * (i % 2), rnd=rnd)
    lock(p, [((.30, 1.32, -.04), .09, .04), ((.335, 1.16, -.05), .092, .045), ((.315, .97, -.06), .070, .04)], HAIR, (0, 0, 1), .98, rnd)
    first = len(p.now['v'])
    for s, c, f, r in ((-1, g(222, 172, -.08) + Vector((.050, .030, -.02)), Vector((-.80, .34, .0)), .166), (1, g(520, 134, -.17) + Vector((-.045, .0, .05)), Vector((.80, .36, -.05)), .164)):
        f.normalize(); bun(p, c + f * .180, f, r, HAIR, rnd, 7)
        if s < 0: rod(p, tuple(c - f * .030), tuple(c + f * .055), ((0, .132), (.2, .150), (.8, .150), (1, .134)), GOLD, 11); q = c + Vector((-.03, .10, .085)); nugget(p, q, (-.2, .4, 1), .026, .026, .024, LILAC, 1, rnd)
        else: rod(p, tuple(c - f * .03), tuple(c + f * .05), ((0, .10), (1, .10)), HAIR, 10)
    k = g(192, 236, .03); nugget(p, k, (-.3, 0, 1), .042, .036, .036, LILAC, 1, rnd, tip=.8)
    for x, y, u, v, w, z, q in ((140, 290, 64, 372, .026, .02, 1.04), (152, 310, 90, 422, .028, .03, .97), (182, 330, 158, 460, .046, -.01, .86)): e = g(u, v, z - .03); cube(p, [(k + Vector((0, 0, -.01)), .016, .010), (g(x, y, z), w * .9, .011), (e, w, .010)], LILAC, (e - k).cross(Vector((.3, 0, 1))), edge=.004, shade=q, pull=(.3, .2, .2))
    p.buns.append([first, len(p.now['v']) - 1])
    a, e = g(362, 104, .02), g(338, 28, .0); t = along(tuple(a), tuple(e)); L = (e - a).length; w = lambda r, y, j=0: [t(((r * (1 + (.05 if i % 2 else -.05) * j)) * cos(q), L * y, (r * (1 + (.05 if i % 2 else -.05) * j)) * sin(q))) for i, q in ((i, 2 * pi * i / 14) for i in range(14))]
    rows(p, [w(.140, -.15), w(.142, .36)], 'f6e2c4', edge=.008, sharp=30); rows(p, [w(.130, .33), w(.175, .52, 1), w(.195, .80, 1), w(.180, 1.02, 1), w(.12, 1.16, 1), w(.04, 1.2)], 'f8e6cb', edge=.012, sharp=10)

    p.part('prop'); D = .30; a, e = b(632, 640, D), b(690, 452, D); N = Vector((-.05, .1, 1)).normalized(); X = (e - a).normalized().cross(N); cube(p, [(b(622, 696, D), .066, .050), (b(632, 652, D), .048, .044), (b(640, 610, D), .070, .056), (b(664, 540, D), .118, .078), (b(690, 446, D), .142, .092)], 'ead0ab', X, edge=.010, pull=(.18, .1, .06)); cube(p, [(b(690, 452, D), .128, .080), (b(692, 443, D), .134, .084)], 'c9a981', X, edge=.004)
    cut(p, S, [(606, 402), (660, 410), (660, 470), (590, 470)], D - .07, .012, 'dcc09a', edge=.004); cut(p, S, [(735, 440), (772, 446), (748, 500), (722, 480)], D - .03, .012, 'dcc09a', edge=.004)
    a, e = b(664, 510, D), b(748, 252, D); rod(p, tuple(a), tuple(e), ((0, .086), (.25, .094), (.60, .095), (.80, .086), (.93, .058), (1, .020)), 'd98d40', 12); ax = (e - a).normalized(); f = Vector((-sin(YAW), .1, cos(YAW)))
    for x, y, k in ((738, 322, .080), (708, 384, .090), (684, 436, .090)): p.plate(oval(.058, .022, 8), .014, 'f6cb85', .006, lying(tuple(b(x, y, D) + f * k), tuple(f), tuple(ax + Vector((.5, 0, .1)))), 1, -.025)
    tree = p.surface()
    for x, y, a in ((612, 528, 100), (636, 512, 95), (652, 502, 100), (672, 500, 80), (688, 496, 40), (650, 526, 20), (668, 516, 30), (680, 510, 20), (634, 548, 10), (620, 512, 105)): leaf(patch(p, S, x, y, tree=tree), a * pi / 180, 1.3)
    stitch(p, S, [(606, 566), (634, 536), (690, 500)], GOLD, .0045, 60, 0)
    return p.model({'cloth', CREAM, APRON})


def theo():
    """The inventor: hair like an explosion, goggles, a red waistcoat with a pocket watch, a backpack wound up with a big key."""
    p = Villager('Theo', 'b14a3c', 161); S = Sight(368, 2, -47); g, b, rnd = S.head, S.at, random.Random(44)
    SKIN, HAIR, INK, SHIRT, TROUSERS, PACK, GOLD = 'f19c5c', '5e3e39', '1f1416', 'f0d9b8', '6d4a40', '74493d', 'e9ab35'
    for s in (-1, 1): trousers(p, s, TROUSERS, hem=.262); boots(p, s, '754b39', '8f5d47', '66422f', STITCH='c98a35', top=.31)
    R = dict(E=b(216, 552, .01), G=b(166, 668, .06)); L = {k: Vector((-v.x, v.y, v.z)) for k, v in R.items()}
    for part, s, o in (('arm_R', -1, R), ('arm_L', 1, L)): limb(p, part, s, SHIRT, SHIRT, SKIN, cuff=(.100, .124), big=1.06, **o)
    trunk(p, 'cloth', SKIN, TROUSERS); line(p, [b(345, 672, .152), b(350, 715, .154), b(372, 726, .154)], TROUSERS, .66); line(p, [b(440, 668, .152), b(446, 690, .152), b(486, 698, .140)], TROUSERS, .66)
    # waistcoat with two points, a white shirt in the neck, a tie
    for q in ([(258, 560), (346, 560), (344, 640), (290, 679), (240, 648)], [(345, 560), (478, 560), (496, 654), (390, 681), (343, 640)]): cut(p, S, q, .150, .022, 'cloth', edge=.007)
    hull(p, [(b(400, 652, .15).y, .216, .152), (b(400, 560, .15).y, .204, .145)], 'cloth', .045, edge=.010); line(p, [b(300, 505, .138), b(352, 530, .148), b(430, 508, .140)], shade=.7); line(p, [b(410, 598, .174), b(450, 594, .174)], shade=.62); line(p, [b(410, 598, .174), b(418, 634, .176), b(440, 656, .176)], shade=.62); line(p, [b(345, 530, .148), b(345, 640, .174)], shade=.72)
    cut(p, S, [(326, 430), (402, 430), (392, 470), (352, 526), (330, 470)], .128, .016, SHIRT, edge=.005, shade=.95); nugget(p, b(364, 450, .150), (0, .1, 1), .036, .034, .022, 'd9802c', 1, rnd, tip=.85); cube(p, [(b(362, 468, .158), .018, .012), (b(358, 494, .164), .036, .013), (b(350, 524, .162), .006, .010)], 'edb13e', edge=.005, pull=(.6, 0, 0))
    for q in ([(312, 408), (352, 424), (322, 470), (306, 466)], [(376, 430), (436, 394), (452, 430), (410, 478)]): cut(p, S, q, .150, .020, SHIRT, edge=.007, shade=1.05)
    cube(p, [((-.135, .880, .07), .045, .022), ((-.140, .905, -.02), .048, .022), ((-.09, .910, -.105), .050, .022), ((.09, .910, -.105), .050, .022), ((.140, .905, -.02), .048, .022), ((.120, .880, .07), .045, .022)], SHIRT, (0, 1, 0), edge=.008)
    for (x0, y0), (x1, y1) in (((305, 552), (374, 557)), ((298, 609), (370, 613))): line(p, [b(x0, y0, .182), b(x1, y1, .182)], GOLD, 1, .010, 6); [(p.disc(tuple(b(x, y, .178)), (0, 0, 1), .025, .020, GOLD, 10), p.ball(tuple(b(x, y, .190)), .015, 'ffcf62', 0, (1, 1, .6), fine=False)) for x, y in ((x0, y0), (x1, y1))]
    # straps of the backpack
    for q in (((296, 436, .06), (280, 462, .115), (276, 510, .148), (286, 560, .150)), ((462, 436, .06), (450, 462, .115), (446, 510, .150), (462, 570, .150))): cube(p, [(b(*v), .030, .014) for v in q], '7a4a38', edge=.005)
    for x in (-.135, .135): cube(p, [((x, .862, .05), .030, .014), ((x, .870, -.04), .030, .014), ((x, .82, -.15), .030, .014)], '7a4a38', edge=.005)
    # the watch on its chain
    c = b(246, 734, .235); t = lying(tuple(c), (-.42, .05, 1)); p.disc(tuple(c), (-.42, .05, 1), .076, .036, GOLD, 16, hole=.054); p.plate(oval(.058, .058, 14), .010, 'f3e6cc', .002, t, 1, -.012); bar(p, t, (0, -.004), (0, .038), .004, .014, INK, .008); bar(p, t, (0, 0), (.024, .010), .004, .014, INK, .008)
    for a in range(4): q = a * pi / 2; p.plate([(x + .044 * cos(q), y + .044 * sin(q)) for x, y in oval(.005, .005, 5)], .013, '7a4a34', .001, t, 1, .006)
    hoop(p, t((0, .098, 0)), (-.42, .05, 1), .020, .008, GOLD, 9, 5); w = [b(*q) for q in ((284, 756, .245), (304, 742, .24), (316, 708, .230), (318, 684, .215), (324, 660, .190))]
    for a, e in zip(w, w[1:]):
        for k in (.15, .65): hoop(p, tuple(a.lerp(e, k)), (.5, .4, .8) if k < .5 else (-.6, .3, .7), .0125, .0055, GOLD, 7, 4)
    line(p, [b(258, 676, .225), b(268, 622, .180)], GOLD, 1, .0065, 5)
    # backpack, wound up with a key
    hull(p, [(.440, .400, .115, .13, -.285), (.62, .425, .130, .13, -.290), (.790, .410, .120, .13, -.285)], PACK, .05, edge=.020, seg=2); hull(p, [(.720, .435, .136, .13, -.286), (.840, .405, .120, .13, -.282)], '85594b', .05, edge=.016, seg=2); hull(p, [(.500, .422, .136, .13, -.288), (.540, .424, .137, .13, -.288)], '5f3d32', .05, edge=.006); slab(p, [(.34, .53, -.415), (-.08, .53, -.415), (-.08, .69, -.415), (.34, .69, -.415)], .036, '85594b', edge=.012)
    q = b(664, 592, -.155); o = Vector((.55, .05, .85)).normalized(); p.disc(tuple(q), o, .118, .044, GOLD, 13, teeth=1, hole=.060); p.disc(tuple(q), o, .024, .044, GOLD, 8); rod(p, tuple(q - o * .10), tuple(q), ((0, .030), (1, .030)), '5f3d32', 8); t = lying(tuple(q), o)
    for a in range(3): k = a * 2 * pi / 3 + .5; bar(p, t, (0, 0), (.070 * cos(k), .070 * sin(k)), .012, .012, GOLD, -.012)
    V = lambda x, y, d=-.22: tuple(b(x, y, d)); rod(p, V(596, 500), V(640, 432), ((0, .058), (.6, .050), (1, .046)), '6a4336', 10); rod(p, V(628, 446), V(656, 404), ((0, .060), (.15, .068), (.85, .068), (1, .060)), GOLD, 13); rod(p, V(650, 414), V(708, 346), ((0, .036), (1, .032)), GOLD, 8); k = Vector((-.16, -.10, 1)).normalized()
    for x, y in ((654, 314), (752, 404)): p.disc(V(x, y), tuple(k), .136, .078, GOLD, 18, hole=.062)
    t = lying(V(700, 358), tuple(k)); p.plate([(-.085, .02), (-.02, -.085), (.085, -.02), (.02, .085)], .038, GOLD, .008, t, 1, -.038); hoop(p, V(528, 420, -.24), (-.1, .1, 1), .058, .019, GOLD, 14, 7); rod(p, V(560, 455, -.24), V(600, 470, -.24), ((0, .036), (1, .040)), '5f3d32', 8)

    p.part('head', (0, .89, 0)); p.hair = HAIR; F = g(420, 162, .33).y
    visage(p, S, SKIN, INK, '4f342f', '4a1c18', (((326, 235), (348, 229), (370, 226)), ((472, 211), (493, 208), (514, 205))), F + .02, 0, ('f09857', 'ef9453', 'ee904f'), bold=1.45)
    temples(p, HAIR, F, n=3)
    hull(p, [(.97, .26, .16, 0, -.13), (1.15, .30, .21, 0, -.12), (F, .30, .27, 0, -.05)], HAIR, .09, edge=.02, shade=.8); hull(p, [(F - .01, .290, .295, 0, .02), (F + .10, .27, .28, 0, .01), (F + .17, .16, .17, 0, 0)], HAIR, .09, edge=.02, shade=.85)
    def spike(o, d, w, h, L, tip=.72): nugget(p, o, Vector(d).normalized(), w, h, L, HAIR, rnd.uniform(.93, 1.07), rnd, tip=tip, edge=.012)
    for x, y, z, d, w, h, L in ((208, 96, -.06, (-.4, 1, .1), .150, .120, .15), (352, 72, -.12, (.05, 1, 0), .095, .090, .12), (150, 176, -.04, (-1, .35, .2), .105, .098, .15), (208, 158, .06, (-.7, .6, .6), .100, .092, .13), (160, 250, -.06, (-1, -.05, .3), .092, .090, .15), (222, 236, .03, (-.9, .1, .7), .112, .112, .11), (190, 318, -.06, (-1, -.5, .3), .110, .100, .12), (200, 366, -.10, (-.5, -1, .1), .066, .060, .06), (256, 380, -.10, (-.2, -1, .1), .060, .055, .05), (540, 170, .12, (1, .15, .3), .084, .084, .12), (536, 236, .10, (1, -.1, .2), .066, .072, .09), (284, 140, .14, (-.4, .8, .6), .090, .080, .10)): spike(g(x, y, z), d, w, h, L)
    drop(p, HAIR, [([(g(424, 96, .22), .084, .040), (g(426, 134, .376), .090, .042), (g(424, 200, .350), .082, .032)], 0, 1.04), ([(g(308, 150, .24), .080, .040), (g(302, 184, .335), .078, .038), (g(294, 226, .325), .062, .030)], .25, .98), ([(g(258, 220, .20), .046, .036), (g(262, 270, .265), .042, .034), (g(272, 312, .280), .026, .026)], .45, 1.04), ([(g(506, 120, .26), .060, .036), (g(526, 146, .325), .058, .036), (g(534, 180, .300), .040, .030)], -.25, .95)], rnd)
    n = 34; C = g(330, 200, -.02)
    for i in range(n):
        y = 1 - 2 * (i + .5) / n; h = i * 2.39996; e = Vector((math.sqrt(1 - y * y) * cos(h), y, math.sqrt(1 - y * y) * sin(h)))
        if e.z > -.05 or y < -.80 or (e.x < -.5 and e.z > -.35): continue
        spike(Vector((e.x * .325, C.y + e.y * .285, -.02 + e.z * .335)) - e * .04, e + Vector((rnd.uniform(-.3, .3), .12, rnd.uniform(-.2, .2))), .115, .105, .135)
    # goggles pushed up into the hair
    for x, y, z, d in ((322, 92, .300, (-.28, .80, .62)), (484, 86, .285, (.22, .86, .55))): c = g(x, y, z); goggle(p, c, d, GOLD, '8492a4', '4a302c', 1.06, ('c3d0d8', '9db0bc'))
    cube(p, [(g(386, 96, .34), .034, .020), (g(424, 84, .34), .034, .020)], '4a302c', (0, 1, 0), edge=.008)
    for s, q in ((-1, ((268, 128, .23), (238, 180, .17), (222, 236, .09), (226, 290, .02))), (1, ((540, 110, .20), (560, 150, .10), (566, 200, .0)))): cube(p, [(g(*v), .034, .014) for v in q], '53342d', (.3, .2, 1), edge=.005)
    cube(p, [(g(260, 142, .235), .036, .014), (g(240, 188, .180), .036, .014)], 'c98a38', (.5, .3, 1), edge=.005)
    return p.model({'cloth', SHIRT, TROUSERS})


VILLAGERS = {f.__name__.capitalize(): f for f in (pip, finn, jun, moss, bea, sol, wren, kit, zuri, ash, mina, rio, nell, oak, lumi, theo)}

if __name__ == '__main__':
    file = SITE / 'islanders.json'; models = json.loads(file.read_text())
    for i, m in enumerate(models):
        if m['name'] in (sys.argv[1:] or VILLAGERS):
            models[i] = m = VILLAGERS[m['name']]()
            print(m['name'], {n: len(q[2]) // 4 for n, q in m['parts'].items()}, sum(len(q[2]) // 4 for q in m['parts'].values()), 'triangles')
    file.write_text(json.dumps(models, separators=(',', ':')))
