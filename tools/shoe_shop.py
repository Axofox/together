"""The six pairs of shoes the tailor sells, box modelled like the villagers (tools/villager_box.py): python3 tools/shoe_shop.py
writes site/shoes.json (needs bpy).

Every pair fits all 16 villagers, because they all stand on the same boot (`boots` in tools/villager_box.py). Built here is the
left shoe, pointing straight ahead: metres, y up from the ground, z to the toe, x outwards from the middle of the foot. `done`
turns it out like the boots and moves it to the hip, where the leg turns; site/islanders.js mirrors it for the right foot.
Room: the sole is .129 wide to each side and goes from z = -.166 to .242; do not go below x = -.145 or the feet touch. A stocking up to
TOP hides where the villager's own boot was. 'cloth' is the colour of the player's outfit.
`feet` in the file says which points of a villager's legs are the boot, so it comes off. Names and prices: RULES.shoes in site/net.js.
"""
import json, math, random
from math import cos, pi, sin

from villager_kit import Villager, lying, oval
from villager_box import cube, hull, line, nugget, rows
from mathutils import Matrix, Vector
from hats import SITE, runs

X, HIP, TURN, TOP = .182, Vector((.122, .42, 0)), .31, .325
BRASS, GLOW, COPPER = 'eeab36', 'ffcf62', 'c4703f'


def make(seed): p = Villager('shoe', 'cloth', seed); p.part('shoe'); return p, random.Random(seed)


def done(p):
    """Shade, then turned out from the ankle and moved to the hip."""
    p.bake(); p.thin(); t = Matrix.Rotation(TURN, 3, 'Y'); o = Vector((-.122, 0, -.040)); put = lambda v: t @ (Vector(v) - o) + o + Vector((X, 0, 0)) - HIP
    for q in p.parts.values():
        c = Vector(q['pivot']); q['v'] = [tuple(t @ Vector(v)) for v in q['v']]; q['pivot'] = tuple(put(c)) if c.length else tuple(put((0, 0, 0)))
    return p


def shell(p, sections, col, n=12, square=2.6, flat=.8, **k):
    """A shoe through slices from heel to toe (z, half width, underside, top, shift x). flat: how square the underside is."""
    R = []
    for q in sections:
        z, a, lo, hi, x = (*q, 0)[:5]; m, h = (lo + hi) / 2, (hi - lo) / 2; o = []
        for i in range(n):
            t = 2 * pi * (i + .5) / n; c, s = cos(t), sin(t); e = 2 / (square if s > 0 else square + 6 * flat)
            o.append(Vector((x + a * math.copysign(abs(c) ** e, c), m + h * math.copysign(abs(s) ** e, s), z)))
        R.append(o)
    rows(p, R, col, **k); return R


def shaft(y): u = max(0, (y - .16) / .14); return -.020 * u, -.044 + .064 * u          # the middle of the ankle at this height


def leg(p, col, sections, corner=.030, **k): hull(p, [(y, a, b, *shaft(y)) for y, a, b in sections], col, corner, **k)


def stocking(p, cols, low=.10, n=5, a=.092, b=.098):
    """A stocking in stripes, up into the trousers."""
    h = (TOP - low) / n
    for i in range(n): w = .003 * (i % 2); leg(p, cols[i % len(cols)], [(low + h * i - .001, a + w, b + w), (low + h * (i + 1), a + w, b + w)], edge=.005)


def around(y, a, b, n, square=2.6):
    """n places round the ankle: (point, outwards)."""
    x, z = shaft(y); out = []
    for i in range(n):
        t = 2 * pi * (i + .5) / n; c, s = cos(t), sin(t); e = 2 / square; v = Vector((a * math.copysign(abs(c) ** e, c), 0, b * math.copysign(abs(s) ** e, s))); out.append((v + Vector((x, y, z)), Vector((v.x / a, 0, v.z / b)).normalized()))
    return out


def ball(p, c, r, col, squash=(1, 1, 1), n=10, shade=1):
    """A soft ball; the box modelled pieces around it have worn edges, so it stays round."""
    c = Vector(c); R = [[c + Vector((r * squash[0] * cos(t) * cos(2 * pi * i / n), r * squash[1] * sin(t), r * squash[2] * cos(t) * sin(2 * pi * i / n))) for i in range(n)] for t in (-1.25, -.75, -.25, .25, .75, 1.25)]
    rows(p, R, col, edge=0, shade=shade)


def clogs():
    """Carved from one piece of wood and painted, with a nose that turns up."""
    p, _ = make(1); W, D = 'eebb48', 'd99a34'
    stocking(p, ('fbf1de', 'd8503f'), .085, 5)
    shell(p, [(-.172, .070, .030, .135), (-.140, .112, .022, .168), (-.050, .126, .022, .150), (.050, .134, .022, .146), (.130, .130, .024, .148), (.200, .102, .040, .140), (.250, .060, .074, .148), (.278, .028, .118, .168), (.284, .012, .150, .178)], W, edge=.007, sharp=26)
    for z, d, a in ((-.105, .050, .098), (.095, .046, .108)): hull(p, [(0, a, d, 0, z), (.040, a + .006, d + .004, 0, z)], D, .02, edge=.007)
    # the opening: a carved rim round the ankle
    q = [v + Vector((0, .006 - .030 * (v.z - shaft(.15)[1]) - .010, 0)) for v, _ in around(.158, .108, .112, 20)]
    p.skin([tuple(v + o) for v in q for o in ((v - Vector((0, v.y, -.044))).normalized() * .012 + Vector((0, -.022, 0)), (v - Vector((0, v.y, -.044))).normalized() * .014 + Vector((0, .004, 0)), Vector((0, .010, 0)), -(v - Vector((0, v.y, -.044))).normalized() * .014)], 4, D, closed=True)
    # a tulip on the nose, its leaves to both sides
    at = lying((0, .1480, .105), (0, 1, .0), (0, 0, 1)); flat = lambda o, h, col: p.plate([(1.45 * x, 1.45 * y) for x, y in o], h, col, .003, at, 1, -.012)
    for s in (-1, 1): flat([(s * x, y) for x, y in ((.006, -.028), (.036, -.016), (.066, .020), (.030, .012))][::s], .008, '5f9a4a')
    flat([(-.005, -.030), (.005, -.030), (.005, .020), (-.005, .020)], .009, '5f9a4a')
    for x in (-.017, .017): flat([(x - .014, .016), (x + .014, .016), (x + .020 * (1 if x > 0 else .3), .046), (x * 1.25, .072), (x - .020 * (1 if x < 0 else .3), .046)], .011, 'd8403a')
    flat([(-.013, .012), (.013, .012), (.016, .042), (0, .070), (-.016, .042)], .015, 'f0705a')
    return done(p)


def bunnies():
    """Slippers with a face. The ears are a part of their own: they flop."""
    p, rnd = make(2); F, P, I = 'fbf2e6', 'f2a0a4', '3a2b30'
    stocking(p, ('f3b2b4', 'fbe6dc'), .12, 5)
    shell(p, [(-.170, .080, .020, .110), (-.135, .118, .012, .150), (-.040, .130, .010, .160), (.060, .138, .010, .172), (.140, .138, .012, .178), (.205, .118, .020, .160), (.243, .070, .042, .122)], F, edge=.010, sharp=22)
    hull(p, [(0, .124, .196, 0, .032), (.022, .130, .203, 0, .034)], P, .06, edge=.007)
    for i, (v, d) in enumerate(around(.176, .100, .106, 11)): nugget(p, v - d * .012, (d + Vector((0, .25, 0))), .034, .030, .028, F, rnd.uniform(.96, 1.04), rnd, .7)      # the fluffy edge
    for a in range(7): t = 2 * pi * a / 7; d = Vector((cos(t), sin(t), -.35)).normalized(); nugget(p, Vector((0, .092, -.182)) + d * .016, d, .026, .024, .026, 'ffffff', 1, rnd, .7)
    nugget(p, Vector((0, .092, -.196)), (0, .1, -1), .026, .026, .022, 'ffffff', 1, rnd, .7)
    # eyes, cheeks, a nose with whiskers, two teeth
    for s in (-1, 1):
        ball(p, (s * .060, .148, .199), .0165, I, (1, 1.35, .8), 8); ball(p, (s * .055, .157, .211), .0050, 'ffffff', n=6)
        ball(p, (s * .092, .108, .196), .020, 'f6b9b4', (1, .75, .7), 8)
        for dy in (-.010, .008): line(p, [(s * .030, .098 + dy * .5, .243), (s * .085, .100 + dy * 1.6, .247), (s * .132, .104 + dy * 2.6, .232)], 'b99b93', 1, .0024)
        cube(p, [((s * .0085, .078, .243), .0078, .006), ((s * .0085, .052, .246), .0070, .005)], 'ffffff', edge=.002)
    nugget(p, (0, .114, .234), (0, .2, 1), .019, .014, .016, P, 1, None, .6); line(p, [(-.026, .080, .240), (-.012, .088, .247), (0, .096, .248), (.012, .088, .247), (.026, .080, .240)], I, 1, .0030)
    p.part('ears', (0, .165, .115))
    for s, path in ((-1, [(-.045, .158, .115), (-.058, .235, .108), (-.072, .310, .125), (-.080, .352, .150)]), (1, [(.045, .158, .115), (.066, .232, .108), (.098, .278, .128), (.128, .250, .170), (.138, .205, .188)])):
        P_ = [Vector(v) for v in path]; W = (.026, .036, .038, .020) if s < 0 else (.026, .035, .038, .036, .020); cube(p, [(v, w, .013) for v, w in zip(P_, W)], F, (1, 0, .2), edge=.008)
        n = [Vector((0, .12, 1)), Vector((0, .1, 1)), Vector((0, -.3, 1)), Vector((0, .2, 1)), Vector((0, .6, 1))] if s < 0 else [Vector((0, .1, 1)), Vector((0, .1, 1)), Vector((-.3, .4, .7)), Vector((.4, .8, .6)), Vector((.5, .3, .8))]
        cube(p, [(P_[i].lerp(P_[i + 1], .15) + n[i].normalized() * .009, W[i] * .55, .007) for i in range(len(P_) - 1)] + [(P_[-1].lerp(P_[-2], .25) + n[len(P_) - 1].normalized() * .009, .010, .006)], P, (1, 0, .2), edge=.003)
    return done(p)


def ducks():
    """Webbed feet, orange and very flat, under two fluffs of yellow down."""
    p, rnd = make(3); O, D, Y = 'f08c2e', 'd8701f', 'ffd04a'
    leg(p, O, [(.030, .066, .074), (.110, .060, .066), (.200, .060, .066), (.260, .070, .076)], edge=.014)
    for y in (.108, .142, .176): leg(p, D, [(y - .008, .066, .072), (y + .008, .066, .072)], edge=.004)
    # three long toes with claws, a heel toe, webs that sag between them
    tips = [Vector((-.118, .020, .236)), Vector((.012, .020, .292)), Vector((.150, .020, .226))]; root = Vector((0, .052, -.040))
    for i, t in enumerate(tips):
        k = root + Vector(((i - 1) * .040, 0, .03)); m = k.lerp(t, .52) + Vector((0, .026, 0)); cube(p, [(k, .036, .034), (m, .027, .028), (t.lerp(m, .22) + Vector((0, .004, 0)), .025, .022), (t, .018, .016)], O, edge=.010, pull=(.20, 0, 0))
        f = (t - k).normalized(); cube(p, [(t - f * .006 + Vector((0, .003, 0)), .011, .010), (t + f * .024 - Vector((0, .008, 0)), .004, .004)], '5a3a30', edge=.003)
    for a, b in ((0, 1), (1, 2)):
        A, B = (tips[j].lerp(root, .13) for j in (a, b)); M = A.lerp(B, .5).lerp(root, .17); k = [root + Vector((x, 0, .02)) for x in ((a - 1) * .05, (b - 1) * .05)]
        for tri in ((k[0], A, M), (k[0], M, k[1] + Vector((.001, 0, 0))), (k[1], M, B)):
            low = [Vector((v.x, .004, v.z)) for v in tri]; up = [Vector((v.x, .020 + .018 * (1 - min(1, (v - root).length / .28)), v.z)) for v in tri]; rows(p, [low, up], D, edge=0)
    cube(p, [((0, .040, -.050), .034, .030), ((0, .026, -.120), .026, .022), ((0, .016, -.168), .015, .013)], O, edge=.009)
    # the down
    for y, a, n, l in ((.292, .080, 10, .032), (.262, .094, 12, .040), (.230, .096, 12, .044), (.198, .084, 11, .042)):
        for v, d in around(y, a, a * 1.04, n): nugget(p, v - d * .020, d * .8 + Vector((0, -.75, 0)), .034, .028, l, Y if rnd.random() < .7 else 'ffdf7d', rnd.uniform(.94, 1.04), rnd, .55)
    leg(p, Y, [(.200, .082, .086), (.315, .084, .090)], edge=.012)
    return done(p)


def frogs():
    """Rubber boots that look back at you: the toe is a frog."""
    p, _ = make(4); G, L, D, I = '6fae3f', 'c9dd86', '4f8a35', '2c2a26'
    leg(p, G, [(.050, .108, .112), (.160, .101, .104), (.300, .097, .104)], edge=.012); leg(p, L, [(.262, .104, .111), (.306, .105, .112)], edge=.010); leg(p, 'f3e6bd', [(.250, .090, .096), (TOP, .088, .094)], edge=.006)
    leg(p, D, [(.150, .108, .110), (.166, .108, .110)], edge=.004)
    hull(p, [(0, .130, .204, 0, .038), (.034, .132, .207, 0, .038)], D, .055, edge=.008); hull(p, [(.030, .126, .064, 0, -.098), (.090, .108, .060, 0, -.100)], G, .03, edge=.010)
    # jaw and head: the mouth is the gap between the two
    shell(p, [(-.030, .112, .030, .092), (.060, .134, .030, .094), (.160, .134, .030, .092), (.222, .108, .034, .086), (.250, .064, .044, .078)], L, edge=.007, sharp=24)
    shell(p, [(-.030, .106, .088, .172), (.050, .130, .088, .180), (.140, .134, .090, .176), (.212, .112, .092, .150), (.248, .066, .094, .122)], G, flat=1, edge=.008, sharp=24)
    M = [v for v in ((-.136, .108, .070), (-.137, .093, .125), (-.120, .089, .206), (-.070, .087, .249), (0, .086, .257), (.070, .087, .249), (.120, .089, .206), (.137, .093, .125), (.136, .108, .070))]; line(p, M, I, .9, .0055, 5)
    for s in (-1, 1):
        ball(p, (s * .068, .178, .118), .044, G, (1, 1.02, .95), 12); ball(p, (s * .071, .189, .134), .035, 'fffbe8', (1, 1, .92), 12); ball(p, (s * .074, .193, .156), .0185, I, (1, 1.15, .75), 10); ball(p, (s * .068, .203, .168), .0062, 'ffffff', n=6)
        ball(p, (s * .022, .134, .231), .0055, D, n=6); ball(p, (s * .104, .112, .205), .017, 'f0a58c', (1, .7, .8), 8)
    for x, y, z, r in ((.110, .235, -.018, .017), (.105, .196, -.070, .012), (.018, .225, -.138, .016), (-.06, .205, -.128, .011)): ball(p, (x, y, z), r, D, (.45 if abs(x) > .08 else 1, 1, .45 if abs(x) < .08 else 1), 8)
    return done(p)


def wings():
    """High boots in your colour with laces, golden toes and a wing at each ankle, a part of its own: it flaps."""
    p, _ = make(5); S, W = 'fbf5e8', 'ffffff'
    leg(p, 'cloth', [(.050, .108, .112), (.160, .100, .103), (.300, .094, .101)], edge=.012); leg(p, S, [(.284, .101, .108), (TOP - .010, .101, .108)], edge=.011)
    hull(p, [(0, .130, .205, 0, .038), (.040, .130, .205, 0, .038)], S, .055, edge=.008); line(p, [(x, .021, z) for x, z in ((-.1305, -.10), (-.1305, .188), (-.075, .2435), (.075, .2435), (.1305, .188), (.1305, -.10))], BRASS, 1, .0045)
    shell(p, [(-.164, .096, .036, .128), (-.120, .118, .036, .146), (-.030, .122, .036, .158), (.070, .125, .036, .160), (.150, .122, .036, .136), (.210, .098, .036, .108), (.238, .062, .040, .080)], 'cloth', edge=.008, sharp=24)
    shell(p, [(.128, .1275, .036, .150), (.150, .1275, .034, .142), (.212, .104, .034, .114), (.243, .066, .038, .085)], BRASS, edge=.008, sharp=24)
    for z, y in ((.012, .1615), (.040, .1620), (.068, .1625), (.096, .1580)): cube(p, [((-.052, y - .006, z), .0085, .006), ((0, y + .004, z + .003), .0085, .006), ((.052, y - .006, z), .0085, .006)], S, (0, 0, 1), edge=.003)
    for s in (-1, 1): line(p, [(0, .165, .000), (s * .030, .190, .030), (s * .062, .176, .046), (s * .040, .164, .024), (0, .165, .004)], S, 1, .0062, 6); line(p, [(0, .164, .004), (s * .024, .164, .050), (s * .044, .150, .088)], S, 1, .0055, 6)
    ball(p, (.106, .200, -.045), .028, BRASS, (.55, 1, 1), 10); ball(p, (.119, .200, -.045), .012, GLOW, (.6, 1, 1), 8)
    p.part('wing', (.118, .200, -.050)); o = Vector((.120, .200, -.055))
    for i, (dy, dz, l, w) in enumerate(((.40, -.90, .200, .034), (.14, -1, .178, .032), (-.12, -1, .142, .029), (-.42, -.92, .100, .025))):          # long feathers, the top one the longest
        d = Vector((.30, dy, dz)).normalized(); c = o + Vector((.004 * (3 - i), -.013 * i + .012, 0)); up = Vector((0, -d.z, d.y)).normalized()
        cube(p, [(c, w * .72, .009), (c + d * l * .55 + up * .006, w, .010), (c + d * l * .88 + up * .014, w * .75, .008), (c + d * l + up * .022, w * .30, .005)], W if i % 2 == 0 else S, up, edge=.005)
    for i, (dy, dz) in enumerate(((.60, -.65), (.22, -.95), (-.18, -.95))): d = Vector((.35, dy, dz)).normalized(); up = Vector((0, -d.z, d.y)).normalized(); c = o + Vector((.016, -.012 * i + .010, 0)); cube(p, [(c, .020, .008), (c + d * .058, .025, .009), (c + d * .092 + up * .008, .010, .005)], 'fff3cf', up, edge=.004)
    return done(p)


def steamers():
    """Leather and brass with a boiler on the heel, two chimneys and a gear at the ankle, a part of its own: it turns."""
    p, _ = make(6); B, D, R = '7c4632', '4a2f2b', 'b8573a'
    leg(p, B, [(.050, .108, .112), (.160, .100, .103), (.300, .094, .101)], edge=.012); leg(p, D, [(.284, .099, .106), (TOP - .010, .099, .106)], edge=.011); leg(p, BRASS, [(.270, .101, .108), (.286, .101, .108)], edge=.005)
    hull(p, [(0, .131, .206, 0, .038), (.030, .131, .206, 0, .038)], D, .055, edge=.007); hull(p, [(.028, .129, .204, 0, .038), (.046, .129, .204, 0, .038)], BRASS, .055, edge=.005)
    shell(p, [(-.150, .096, .040, .128), (-.110, .116, .040, .146), (-.030, .121, .040, .160), (.070, .124, .040, .164), (.150, .122, .040, .142), (.215, .096, .040, .110)], B, edge=.008, sharp=24)
    shell(p, [(.118, .1275, .042, .163), (.150, .1275, .042, .151), (.212, .106, .042, .124), (.243, .068, .044, .092)], COPPER, edge=.008, sharp=24)
    cube(p, [((-.1285, .060, .118), .010, .006), ((-.118, .130, .118), .010, .006), ((-.070, .166, .118), .010, .006), ((0, .1695, .118), .010, .006), ((.070, .166, .118), .010, .006), ((.118, .130, .118), .010, .006), ((.1285, .060, .118), .010, .006)], BRASS, (0, 0, 1), edge=.003)
    for x, y in ((-.124, .098), (-.095, .152), (-.035, .172), (.035, .172), (.095, .152), (.124, .098)): ball(p, (x, y, .118), .0075, GLOW, n=6)
    # straps with buckles over the instep
    for y, z, a in ((.170, .040, .070), (.215, .078, .072), (.250, .082, .072)):
        if y < .2: continue
        x0, z0 = shaft(y); w = .1035; q = [(x0 - w, y, z0 - .02), (x0 - w + .002, y, z0 + .078), (x0 - .070, y, z0 + .110), (x0 + .070, y, z0 + .110), (x0 + w - .002, y, z0 + .078), (x0 + w, y, z0 - .02)]
        cube(p, [(v, .011, .007) for v in q], D, (0, 1, 0), edge=.003); p.frame((x0 - .02, y, z0 + .119), (0, 0, 1), .013, .011, .006, .005, BRASS)
    # the boiler lies across the heel: bands, a glowing door, a gauge, two chimneys
    c = Vector((0, .098, -.176)); tube = lambda a, b, r, col, z=0, n=14: rows(p, [[c + Vector((x, r * cos(2 * pi * i / n), r * sin(2 * pi * i / n) + z)) for i in range(n)] for x in (a, b)], col, edge=.006, sharp=40)
    tube(-.098, .098, .056, COPPER); [tube(x - .010, x + .010, .061, BRASS) for x in (-.082, 0, .082)]; tube(.096, .108, .038, D); tube(-.108, -.096, .038, D)
    p.frame((-.041, .100, -.232), (0, 0, -1), .015, .015, .007, .006, BRASS); cube(p, [((-.056, .100, -.2335), .015, .003), ((-.026, .100, -.2335), .015, .003)], 'ffa63a', (0, 1, 0), edge=0)
    g = Vector((.041, .102, -.230)); p.disc(tuple(g), (0, 0, -1), .021, .012, BRASS, 12); p.disc(tuple(g + Vector((0, 0, -.006))), (0, 0, -1), .016, .004, 'fdf3dc', 12); cube(p, [(g + Vector((-.007, -.006, -.009)), .0022, .0015), (g + Vector((.007, .008, -.009)), .0014, .0015)], 'c8402f', (0, 1, 0), edge=0)
    for x, h in ((-.046, .205), (.046, .236)):
        cube(p, [((x, .140, -.180), .019, .019), ((x, h, -.186), .019, .019)], D, edge=.006, pull=(.18, 0, 0)); cube(p, [((x, h - .012, -.186), .022, .022), ((x, h + .006, -.186), .029, .029), ((x, h + .018, -.186), .026, .026)], BRASS, edge=.005, pull=(.18, 0, 0)); cube(p, [((x, h + .015, -.186), .017, .017), ((x, h + .020, -.186), .017, .017)], '2f2024', edge=0, pull=(.18, 0, 0))
        cube(p, [((x, .166, -.181), .025, .025), ((x, .178, -.181), .025, .025)], BRASS, edge=.004, pull=(.18, 0, 0))
    a = Vector((.140, .192, -.030)); p.disc((.118, .192, -.030), (1, 0, 0), .014, .036, D, 8)
    p.part('gear', tuple(a)); p.disc(tuple(a), (1, 0, 0), .052, .016, BRASS, 8, teeth=1, hole=.026); p.disc(tuple(a), (1, 0, 0), .014, .022, GLOW, 8)
    for i in range(3): e = Vector((0, cos(2.0944 * i), sin(2.0944 * i))); cube(p, [(a + e * .010, .006, .006), (a + e * .034, .007, .006)], BRASS, (0, -e.z, e.y), edge=.002)
    return done(p)


LIFT = .30                              # the leg inside the boot ends here instead, in the stocking


def feet():
    """For every villager the points of each leg that are the boot (and what sits on it): the pieces that reach down to it, but not the leg itself or the trousers.
    `lift`: the lower end of the leg, which goes up to LIFT."""
    out = {}
    for m in json.loads((SITE / 'islanders.json').read_text()):
        out[m['name']] = {}
        for name in ('leg_L', 'leg_R'):
            (_, py, _), vs, fs = m['parts'][name][:3]; pts = [tuple(vs[i:i + 3]) for i in range(0, len(vs), 3)]; up = list(range(len(pts))); seen = {}
            def root(a):
                while up[a] != a: up[a] = up[up[a]]; a = up[a]
                return a
            for i, v in enumerate(pts): up[root(i)] = root(seen.setdefault(v, i))
            for i in range(0, len(fs), 4): up[root(fs[i])] = root(fs[i + 1]); up[root(fs[i + 1])] = root(fs[i + 2])
            groups = {}
            for i in range(len(pts)): groups.setdefault(root(i), []).append(i)
            off, lift = [], []
            for g in groups.values():
                y = [(pts[i][1] + py) / 10000 for i in g]
                if min(y) < .235 and max(y) < .345: off += g
                elif min(y) < .235 and max(pts[i][0] for i in g) - min(pts[i][0] for i in g) < 2500: lift += [i for i, h in zip(g, y) if h < LIFT]
            out[m['name']][name] = dict(off=runs(off), lift=runs(lift), to=round((LIFT * 10000 - py)))
    return out


if __name__ == '__main__':
    SHOES = {f.__name__: f().out() for f in (clogs, bunnies, ducks, frogs, wings, steamers)}
    for n, h in SHOES.items(): print(n, sum(len(p[2]) // 4 for p in h['parts'].values()), 'triangles a shoe')
    (SITE / 'shoes.json').write_text(json.dumps(dict(shoes=SHOES, feet=feet()), separators=(',', ':')))
