"""Hazel, the forester: a clockwork squirrel that belongs to the whole island. She gathers seeds and plants them where a tree was cut.

A copper squirrel, 1.2 m high. Her tail is a stack of tin cups, like a pine cone. Behind the round window in her belly lie the seeds.
Run: python3 tools/hazel.py [--macro --export] [--shots clay|paint] [--views hero,back]   (flags as tools/shops.py)
     python3 tools/hazel.py --icons        the picture for the robot store's list: site/assets/shops/hazel.webp
Nodes: hazel (body), head, tail, tail_tip, arm_a, arm_b, leg_a, leg_b, cogs, seed (the one between her paws). Moved by site/hazel.js, front is -y.
"""
import os
import sys
from math import cos, pi, radians, sin

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import garden
import shops as S
from robotstore import lens, lid
from shops import Kit, T, Vector, bpy, main
from tavern import bar

HIP, NECK, SHOULDER, ROOT = .30, (0, -.075, .80), .645, (0, .20, .27)      # joints, metres


def acorn(k, M, s=1.0, mat='boards'):
    P = lambda prof: [(r * s, z * s) for r, z in prof]
    k.lathe(P([(.0005, -.095), (.010, -.080), (.042, -.050), (.052, .0), (.048, .022)]), M, mat, 9, False)
    k.lathe(P([(.050, .005), (.063, .012), (.058, .042), (.030, .066), (.0005, .070)]), M, 'timber', 9, False)
    k.lathe(P([(.009, .060), (.007, .100), (.0005, .102)]), M, 'timber', 5, False)


def curve(P, n):
    """n + 1 points on a smooth line through P (Catmull-Rom)."""
    P = [Vector(p) for p in P]; Q = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; out = []
    for i in range(n + 1):
        u = i / n * (len(P) - 1); j = min(int(u), len(P) - 2); t = u - j; a, b, c, d = Q[j:j + 4]
        out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out


def hazel():
    k = Kit(440); k.moving('hazel', (0, 0, HIP)); del k.pivots['shell']
    B = T(0, .02, .20, rx=.13)                                                     # the body: a pear that leans forward a little
    k.lathe([(.0005, -.015), (.130, .0), (.215, .070), (.245, .170), (.232, .290), (.188, .410), (.145, .510), (.120, .590), (.100, .640)], B, 'softcopper', 16, False)
    for z, r in ((.058, .202), (.400, .192)): k.lathe([(r - .02, z - .016), (r + .010, z - .016), (r + .010, z + .016), (r - .02, z + .016)], B, 'brass', 16, False)
    W = B @ T(0, -.222, .222, rx=pi / 2 + .02) @ S.Matrix.Scale(1.12, 4)                                     # the window: looks along local z
    k.lathe([(.098, -.05), (.130, -.05), (.134, .030), (.118, .046), (.100, .034), (.096, .004)], W, 'brass', 16, False)
    k.lathe([(.100, .008), (.0005, .012)], W, 'glow', 14, False)
    for x, y, a in ((-.045, -.040, .5), (.040, -.048, -.7), (.004, .022, 2.6)): acorn(k, W @ T(x, y, .022, rx=pi / 2) @ T(ry=a), .62)
    for i in range(6): k.lathe([(.011, 0), (.009, .008), (.0005, .012)], W @ T(rz=i * pi / 3 + .5) @ T(.117, 0, .042), 'iron', 5, False)
    for s in (-1, 1): garden.ball(k, 'brass', S.Matrix.Translation((s * .165, -.055, SHOULDER)), .052, 8)

    # ---- the head: a round copper cap, a muzzle with a brass nose and two front teeth
    n = Vector(NECK); k.moving('head', n); H = T(n.x, n.y - .045, n.z + .135)
    k.lathe([(.070, -.17), (.085, -.13), (.085, -.10)], H @ T(0, .04, 0), 'iron', 10, False)
    k.lathe([(.0005, -.150), (.090, -.135), (.158, -.075), (.180, .005), (.160, .085), (.100, .145), (.0005, .170)], H, 'softcopper', 16, False)
    M = H @ T(0, -.105, -.045, rx=pi / 2 + .12)
    k.lathe([(.120, -.05), (.112, .025), (.086, .082), (.050, .108), (.0005, .116)], M, 'plaster', 12, False)
    k.lathe([(.0005, .092), (.030, .100), (.036, .118), (.024, .136), (.0005, .142)], M @ T(0, .034, 0), 'iron', 8, False)
    for s in (-1, 1): k.box((.030, .016, .062), H @ T(s * .0165, -.193, -.124, rx=-.10), 'plaster', .004, 0)
    for s in (-1, 1):
        E = H @ T(s * .098, -.112, .048, rx=pi / 2 - .06) @ T(ry=s * .52); lens(k, E, .74); lid(k, E @ T(rz=-s * .42), .75, 48, 132)
        ear = H @ T(s * .108, .020, .118, ry=s * .30)                              # ears like two folded leaves with a tuft
        k.lathe([(.050, -.03), (.062, .035), (.048, .100), (.018, .160), (.0005, .172)], ear, 'softcopper', 8, False)
        k.lathe([(.034, .0), (.040, .035), (.028, .085), (.0005, .125)], ear @ T(0, -.030, .008), 'paint', 7, False)
        for a in (-.35, .05, .45): bar(k, [tuple(ear @ Vector((0, 0, .150))), tuple(ear @ Vector((sin(a) * .060, .012, .150 + cos(a) * .075)))], .007, 'brass', 4)
        for a in (-.20, .12): bar(k, [tuple(H @ Vector((s * .070, -.165, -.070))), tuple(H @ Vector((s * .215, -.185, -.070 + a * .30)))], .0045, 'iron', 4)
    C = H @ T(.012, .012, .148, rx=-.10, ry=.12)                                    # an acorn cup for a hat, with a sprout
    k.lathe([(.092, -.026), (.104, -.020), (.098, .020), (.062, .058), (.0005, .070)], C, 'timber', 12, False)
    bar(k, [tuple(C @ Vector(p)) for p in ((0, 0, .055), (.006, 0, .105), (-.004, .004, .150))], .008, 'sprout', 5)
    for s in (-1, 1): k.prism([(0, 0), (.032, -.022), (.078, -.012), (.104, .010), (.064, .026), (.024, .020)], .008, C @ T(-.004, .0, .145, rz=.25 if s > 0 else pi - .25) @ T(ry=-.42), 'sprout')

    # ---- the tail: tin cups stacked on a bent rod, big in the middle
    P = curve([ROOT, (0, .400, .270), (0, .560, .450), (0, .535, .760), (0, .480, .990), (0, .560, 1.170), (0, .710, 1.180)], 20)
    R = [.066, .104, .138, .166, .188, .204, .216, .222, .224, .222, .216, .208, .198, .186, .172, .156, .138, .118, .096, .072]
    k.moving('tail', Vector(ROOT)); garden.ball(k, 'brass', S.Matrix.Translation(ROOT), .062, 8)
    rod = lambda q: bar(k, [tuple(p) for p in q], .034, 'iron', 5)                # what the cups are threaded on
    rod(P[:13])
    for i, r in enumerate(R):
        a, b = P[i], P[i + 1]; d = (b - a).normalized(); L = (b - a).length
        if i == 12: k.moving('tail_tip', a); rod(P[12:])
        Q = S.Matrix.Translation(a) @ d.to_track_quat('Z', 'X').to_matrix().to_4x4()
        k.lathe([(.026, -.02), (r * .66, L * .10), (r * .93, L * .85), (r, L * 1.75), (r * .92, L * 1.80), (r * .55, L * 1.10), (.026, L * .80)], Q, 'paint' if i % 4 == 3 else 'softcopper', 11, False)
    d = (P[-1] - P[-2]).normalized(); k.lathe([(.045, -.03), (.050, .03), (.030, .085), (.0005, .115)], S.Matrix.Translation(P[-1]) @ d.to_track_quat('Z', 'X').to_matrix().to_4x4(), 'brass', 9, False)

    # ---- arms, paws together in front of the chest
    for s, name in ((-1, 'arm_a'), (1, 'arm_b')):
        p = Vector((s * .190, -.065, SHOULDER)); k.moving(name, p); q = Vector((s * .250, -.170, .530)); f = Vector((s * .080, -.330, .655))
        garden.ball(k, 'softcopper', S.Matrix.Translation(p), .058, 8); bar(k, [tuple(p), tuple(q), tuple(f)], .024, 'iron', 6); garden.ball(k, 'brass', S.Matrix.Translation(q), .034, 7)
        garden.ball(k, 'iron', S.Matrix.Translation(f), .042, 7)
        for t in (-.030, 0, .030): bar(k, [tuple(f), tuple(f + Vector((-s * .034, -.030, t + .008)))], .011, 'brass', 4)
    k.moving('seed', (0, -.370, .670)); acorn(k, T(0, -.370, .670, rx=.25), 1.15, 'gold')

    # ---- haunches, a long foot each, a cog on the hip that turns with every hop
    for s, name in ((-1, 'leg_a'), (1, 'leg_b')):
        p = Vector((s * .215, .045, HIP)); k.moving(name, p); X = S.Matrix.Translation(p) @ T(ry=s * pi / 2)
        k.lathe([(.100, -.075), (.150, -.040), (.158, .015), (.120, .058), (.040, .072), (.0005, .074)], X, 'softcopper', 14, False)
        bar(k, [(p.x + s * .010, .10, HIP - .10), (p.x + s * .010, .125, .070)], .034, 'iron', 7)
        k.lathe([(.040, -.150), (.056, -.125), (.056, .06), (.066, .16), (.052, .235), (.0005, .252)], T(p.x + s * .010, .02, .0505, rx=pi / 2), 'softcopper', 9, False)
        for t in (-.032, 0, .032): bar(k, [(p.x + s * .010 + t, -.200, .036), (p.x + s * .010 + t * 1.25, -.262, .022)], .013, 'brass', 5)
    for s, name in ((-1, 'cog_a'), (1, 'cog_b')):
        p = Vector((s * .295, .045, HIP)); k.moving(name, p); k.gear(.086, 9, .022, S.Matrix.Translation(p) @ T(ry=0, rz=s * pi / 2), 'brass', .45)
        k.cyl(.018, .07, S.Matrix.Translation(p + Vector((-s * .035, 0, 0))) @ T(ry=s * pi / 2), 'steel', 7)
    return k


BUILD = {'hazel': hazel}
VIEWS = {'hero': (-32, 12, 3.6), 'front': (0, 6, 3.6), 'side': (90, 6, 3.6), 'back': (150, 16, 3.6), 'face': (-18, 6, 1.7), 'top': (-30, 50, 3.6)}
AIM = {'hazel': (0, .12, .60), 'face': (0, -.12, .88)}


def icons():
    from PIL import Image
    bpy.ops.wm.read_factory_settings(use_empty=True); S.to_blender(hazel(), 'hazel', S.materials('library')); S.stage(False)
    S.shot('/tmp/icon.png', (0, .10, .64), -36, 10, 3.3, (288, 288), 50)
    Image.open('/tmp/icon.png').convert('RGB').resize((144, 144), Image.LANCZOS).save(os.path.join(S.ROOT, 'site', 'assets', 'shops', 'hazel.webp'), quality=82, method=6)


if __name__ == '__main__':
    if '--icons' in sys.argv: icons()
    else: main(BUILD, 'hazel', {}, VIEWS, AIM, small=('hazel',))
