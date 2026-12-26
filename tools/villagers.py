"""The villagers, rebuilt to match their picture in site/villagers.png: python3 tools/villagers.py [names] (needs bpy, for the shade only).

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
    # panels from the crown down: the fringe
    drop(p, HAIR, [([(g(438, 84, .16), .060, .020), (g(412, 118, .285), .076, .026), (g(398, 165, .355), .080, .030), (g(392, 243, .358), .076, .028)], -.12, 1), ([(g(470, 84, .17), .050, .020), (g(484, 112, .290), .068, .026), (g(485, 160, .365), .072, .030), (g(480, 233, .362), .064, .028)], 0, 1.06),
                   ([(g(505, 84, .17), .046, .020), (g(548, 112, .270), .066, .026), (g(574, 160, .340), .070, .030), (g(596, 230, .342), .068, .028)], .1, .97), ([(g(560, 92, .10), .050, .020), (g(610, 140, .215), .060, .026), (g(640, 190, .270), .056, .030), (g(654, 246, .270), .044, .026)], -.8, 1.02)], rnd)
    # the locks that frame the face, then all round to the neck, tips turned out
    drop(p, HAIR, [([(g(338, 190, .24), .060, .030), (g(342, 225, .300), .076, .040), (g(350, 320, .308), .078, .044), (g(354, 446, .300), .074, .038)], .25, .98), ([(g(640, 190, .20), .050, .036), (g(648, 320, .255), .050, .042), (g(650, 440, .260), .046, .036)], -.4, .95), ([(g(290, 110, .10), .060, .026), (g(262, 190, .165), .070, .034), (g(268, 262, .17), .054, .032)], .8, .94)], rnd)
    fall = [(-1.02, 8, .60, .885), (-.80, 9, 1.0, .905), (-.56, 9, .35, .870), (-.30, 9, .6, .860), (-.04, 9, .2, .872), (.22, 9, .5, .858), (.48, 9, .3, .875), (.74, 9, .8, .900), (.98, 8, .6, .925)]
    for t, w, out, low in fall:                                                          # t: 0 straight back, +-1 beside the ear
        a = -pi / 2 + t * 1.62; o = Vector((cos(a), 0, sin(a))); R = lambda y, k: Vector((o.x * (.370 + k), y, o.z * (.370 + k * 1.4) - .135)); w = w / 100
        lock(p, [(R(F + .02, -.02), w * .8, .022), (R(1.24, .018), w, .032), (R(1.06, .030 + .02 * out), w, .036), (R(low, .050 + .075 * out), w * .82, .028)], HAIR, (-o.z, 0, o.x), rnd.uniform(.92, 1.06), rnd)
    # the ribbon: a glimpse on the crown, then from under the pin round the back
    cut(p, S, [(425, 66), (462, 62), (512, 84), (474, 86)], .10, .030, 'cloth', head=True, edge=.004); h = lambda y, t: Vector((.465 * cos(t), y, .485 * sin(t) - .135))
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
    Y = lambda k: F + k; way = [(.20, Y(.085), .350), (.318, Y(.055), .240), (.386, Y(-.010), .04), (.390, Y(-.075), -.15), (.320, Y(-.115), -.360), (.13, Y(-.130), -.480), (0, Y(-.130), -.486)]; way = [(-x, y, z) for x, y, z in way] + way[-2::-1]; p.strap([(v, (v[0], .10, v[2] + .05)) for v in way], .040, .014, '5a3a30')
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
    t = brimmed(S, 405, 262, -.05, .50, .115); n = 42; J = [(rnd.uniform(-.016, .012), rnd.uniform(-.010, .010)) for _ in range(n // 2)]
    def ring(r, y, k=0): return [t(((r + (J[i // 2][0] + (-.010 if i % 2 else 0)) * k) * cos(a), y + J[i // 2][1] * k, (r + J[i // 2][0] * k) * .97 * sin(a))) for i in range(n) for a in (2 * pi * (i // 2 + (.06 if i % 2 == 0 else .94)) / (n // 2),)]
    rows(p, [ring(.29, -.004), ring(.48, -.012, .3), ring(.690, -.040, 1), ring(.712, .000, 1), ring(.49, .034, .3), ring(.29, .034)], STRAW, edge=.007, sharp=16)
    N = Vector(t((0, 1, 0))) - Vector(t((0, 0, 0)))
    for r, y, k in ((.39, -.013, 0), (.49, -.017, .3), (.59, -.031, .6)): line(p, (lambda q: q + q[:1])(ring(r, y, k)[::2]), 'a8743a', .75, .004)
    for i in range(n // 2):
        a = 2 * pi * i / (n // 2)
        for r0, r1, y0, y1, q in ((.39, .49, -.012, -.016, .5), (.49, .59, -.016, -.030, 0), (.59, .672, -.031, -.041, .5)): c, s = cos(a + q * .15), sin(a + q * .15); line(p, [t((r0 * c, y0, r0 * .97 * s)), t((r1 * c, y1, r1 * .97 * s))], 'a8743a', .75, .0035)
        for r0, r1, y0, y1, q in ((.36, .50, .036, .034, .5), (.50, .67, .035, .013, 0)): c, s = cos(a + q * .15), sin(a + q * .15); line(p, [t((r0 * c, y0, r0 * .97 * s)), t((r1 * c, y1, r1 * .97 * s))], 'b98246', .85, .003)
    line(p, (lambda q: q + q[:1])(ring(.50, .036, .3)[::2]), 'b98246', .85, .003)
    tuck(p, tuft, t, .29); m = 14; crown = [[t(((r + rnd.uniform(-.006, .006)) * cos(a), y + rnd.uniform(-.005, .005), r * .97 * sin(a))) for a in (2 * pi * (i + .5) / m for i in range(m))] for r, y in ((.318, .02), (.312, .16), (.295, .31), (.228, .415), (.10, .455))]; rows(p, crown, STRAW, edge=.010, sharp=9)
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
