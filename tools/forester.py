"""Clover, the forester: the garden robot's cousin that belongs to the whole island. It gathers seeds, plants them where a tree was cut, and waters them.

A kettle with one big eye, copper above and green below, a leaf on its head, seeds in one hand and a watering can in the other. One propeller in a
brass ring holds it up; the ring is also what it stands on. About 1 m tall.
Run: python3 tools/forester.py [--macro --export] [--shots clay|paint] [--views hero,under]   (flags as tools/shops.py)
     python3 tools/forester.py --icons        the picture for the robot store's list: site/assets/shops/clover.webp
Nodes: clover (all that is stiff), rotor_a, sprout (the leaf), arm_a (seeds), arm_b, can, seed (the one that falls). The middle of the body lies at
height 1.0. Moved by site/forester.js, front is -y.
"""
import os
import sys
from math import cos, exp, pi, sin

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import garden
import shops as S
from farm import plate
from robotstore import lens, lid, torus
from shops import Kit, T, Vector, bpy, main
from tavern import bar

Z = 1.0                       # height of the middle of the body


def high(x, y):
    """How high a leaf is at x, y (its middle points to -y): the tips rise, the halves fold up a little."""
    r = (x * x + y * y) ** .5; t = max(0.0, (r - .125) / .600)
    return .050 * t * t + .10 * abs(x) ** 1.4


def lobe(t, a):
    """A point on a clover leaf, base at the head: t 0..1 outwards, a -1..1 across. Heart shaped, with air between it and the next one."""
    f = a * (.30 + .34 * min(1, t / .45) ** .7); r = .125 + (.735 * (1 - .27 * exp(-(a / .24) ** 2)) * (1 - .24 * abs(a) ** 3.5) - .125) * t
    x, y = r * sin(f), -r * cos(f); return Vector((x, y, high(x, y)))


def seedling(k, M, s=1.0):
    P = lambda prof: [(r * s, z * s) for r, z in prof]
    k.lathe(P([(.0005, -.075), (.030, -.045), (.040, .0), (.028, .040), (.008, .062), (.0005, .064)]), M, 'gold', 9, False)
    for d in (-1, 1): k.prism([(0, 0), (.022 * s, -.012 * s), (.052 * s, .004 * s), (.022 * s, .014 * s)], .006 * s, M @ T(0, 0, .055 * s, rz=0 if d > 0 else pi) @ T(ry=-.6), 'sprout')


def leaflet(k, M, length, width, droop=.5, mat='clover', veins=True):
    """One leaf that grows from M along local -y: it rises, bends over and folds a little along its middle."""
    n, rows, mid = 9, [], []
    for i in range(n):
        u = i / (n - 1); a = .95 - (.95 + droop) * u ** .9; w = width * max(.03, sin(pi * u ** .72) ** .8)
        c = mid[-1] + Vector((0, -cos(a), sin(a))) * (length / (n - 1)) if mid else Vector((0, 0, 0)); mid.append(c)
        rows.append([M @ (c + Vector((w * v, 0, .34 * w * v * v))) for v in (-1, -.5, 0, .5, 1)])
    plate(k, mat, rows, .012, tuple(M @ Vector((0, -length * .4, -9))))
    if veins:
        bar(k, [tuple(M @ (c + Vector((0, 0, .003)))) for c in mid[::2]], .008, 'sprig', 5)
        for i in (2, 4, 6):
            for v in (0, 4): bar(k, [tuple(rows[i - 1][2]), tuple(rows[i][v].lerp(rows[i][2], .22))], .0045, 'sprig', 4)


def clover(head='leaf'):
    """The garden robot's cousin. A kettle with one big eye, a leaf on its head, a watering can in one hand, seeds in the other.
    One propeller in a brass ring below holds it up."""
    k = Kit(451); k.moving('clover', (0, 0, Z)); del k.pivots['shell']; O = T(0, 0, Z)
    k.lathe([(.0005, -.250), (.150, -.236), (.244, -.140), (.272, -.010)], O, 'clover', 18, False)                     # green enamel below the belt, copper above
    k.lathe([(.272, -.010), (.262, .070), (.225, .160), (.150, .226), (.070, .250), (.0005, .256)], O, 'softcopper', 18, False)
    k.lathe([(.262, -.040), (.292, -.032), (.292, .014), (.262, .024), (.262, -.040)], O, 'brass', 18, False)
    for i in range(12):
        a = 2 * pi * i / 12 + pi / 12
        if abs(a - 1.5 * pi) > .5: k.lathe([(.016, -.004), (.011, .010), (.0005, .014)], O @ T(rz=a) @ T(.284, 0, -.009, ry=pi / 2), 'iron', 5, False)
    n = len(k.parts); E = O @ T(0, -.196, .060, rx=pi / 2 - .14); lens(k, E, 1.22); lid(k, E, 1.23, 32, 148); eyes = set(range(n, len(k.parts)))
    k.lathe([(.080, .236), (.084, .256), (.050, .276), (.0005, .280)], O, 'brass', 12, False)                             # the lid of the kettle, the leaf grows out of it
    k.pipe([(-.07, .17, Z + .12), (-.07, .27, Z + .17), (-.07, .27, Z + .34)], .032, 'iron', 7); k.lathe([(.030, 0), (.050, .012), (.050, .044), (.028, .044)], T(-.07, .27, Z + .32), 'brass', 8, False)
    k.hook('puff', (-.07, .27, Z + .42))
    # ---- the ring below, on three struts: it lands on it
    k.lathe([(.205, -.415), (.228, -.420), (.238, -.380), (.228, -.340), (.205, -.345), (.198, -.380), (.205, -.415)], O, 'brass', 20, False)
    for i in range(3):
        a = pi / 2 + i * 2 * pi / 3; bar(k, [tuple(O @ Vector((cos(a) * r, sin(a) * r, z))) for r, z in ((.195, -.180), (.238, -.270), (.220, -.350))], .015, 'iron', 6)
    k.cyl(.022, .13, O @ T(0, 0, -.350), 'iron', 7)
    k.moving('rotor_a', (0, 0, Z - .375)); M = T(0, 0, Z - .375)
    k.lathe([(.0005, -.044), (.026, -.030), (.036, -.006), (.034, .022), (.0005, .030)], M, 'softcopper', 9, False)
    for b in range(5): k.prism([(.022, -.014), (.075, -.042), (.135, -.042), (.186, 0), (.135, .034), (.075, .030), (.022, .012)], .010, M @ T(rz=b * 2 * pi / 5) @ T(rx=pi / 2 - .32), 'sprig')
    # ---- what grows on its head
    k.moving('sprout', tuple(O @ Vector((0, 0, .272)))); g = O @ T(0, 0, .268)
    if head == 'leaf':
        bar(k, [tuple(g @ Vector(p)) for p in ((0, 0, 0), (.004, .012, .050), (.004, .010, .105))], .015, 'sprig', 6)
        leaflet(k, g @ T(.004, .012, .095, rz=.55), .52, .155, .50)
    else:
        bar(k, [tuple(g @ Vector(p)) for p in ((0, 0, 0), (.004, .016, .070), (0, .004, .150))], .014, 'sprig', 6)
        for i in range(4):
            q = g @ T(0, .004, .148, rx=.75) @ T(rz=pi / 4 + i * pi / 2) @ S.Matrix.Diagonal((.44, .44, .44, 1)); n = 8
            plate(k, 'clover', [[q @ (lobe(t, -1 + 2 * j / n) * 1.0 - Vector((0, -.118, 0))) for j in range(n + 1)] for t in (0, .3, .6, .85, 1.0)], .010, tuple(g @ Vector((0, 0, -9))))
    # ---- the arms: shoulders at the belt. Left the seeds, right the watering can
    for s, name in ((-1, 'arm_a'), (1, 'arm_b')):
        p = O @ Vector((s * .268, -.080, -.050)); k.moving(name, tuple(p)); garden.ball(k, 'brass', S.Matrix.Translation(p), .046, 8)
        e, h = p + Vector((s * .110, -.040, -.110)), p + Vector((s * .080, -.200, -.075)); bar(k, [tuple(p), tuple(e), tuple(h)], .020, 'iron', 6); garden.ball(k, 'brass', S.Matrix.Translation(e), .031, 7)
        H = S.Matrix.Translation(h)
        if s < 0:                                                                  # a cupped hand full of seeds
            k.lathe([(.0005, -.030), (.045, -.022), (.078, .012), (.088, .044), (.078, .044), (.068, .016), (.0005, -.008)], H @ T(0, -.040, .010), 'brass', 10, False)
            n = len(k.parts)
            for i in range(8):
                a, r = i * 2.4, .046 * (i / 7) ** .5; q = H @ T(cos(a) * r, -.040 + sin(a) * r, .046 + .012 * (1 - i / 7), rx=1.0, rz=a)
                k.lathe([(.0005, -.034), (.015, -.020), (.019, 0), (.013, .020), (.0005, .032)], q, 'gold', 7, False)
            seedling(k, H @ T(0, -.036, .092), .75); eyes |= set(range(n, len(k.parts)))              # the seeds lie loose in the hand
        else:
            for t in (-1, 1): bar(k, [tuple(h), tuple(h + Vector((t * .030, -.022, .010))), tuple(h + Vector((t * .020, -.052, -.012)))], .012, 'brass', 5)
            c = h + Vector((0, -.030, 0)); k.moving('can', tuple(c)); C = S.Matrix.Translation(c) @ T(0, 0, -.115)
            k.lathe([(.0005, -.140), (.094, -.140), (.100, -.132), (.088, .020), (.080, .030), (.072, .022), (.080, -.020), (.0005, -.030)], C, 'paint', 14, False)
            for z, r in ((-.118, .100), (.004, .091)): k.lathe([(r - .010, z - .009), (r + .007, z - .009), (r + .007, z + .009), (r - .010, z + .009)], C, 'brass', 14, False)
            k.lathe([(.078, -.016), (.0005, -.012)], C, 'dew', 10, False)
            bar(k, [tuple(C @ Vector(q)) for q in ((0, .084, .012), (0, .070, .090), (0, .020, .118), (0, -.040, .112), (0, -.082, .012))], .013, 'brass', 6)
            bar(k, [tuple(C @ Vector(q)) for q in ((0, -.085, -.095), (0, -.150, -.060), (0, -.215, .035))], .022, 'softcopper', 7)
            R = C @ T(0, -.210, .028, rx=.62); k.lathe([(.022, 0), (.036, .018), (.060, .048), (.060, .058), (.046, .066), (.0005, .072)], R, 'brass', 12, False)
            for i in range(6): k.lathe([(.007, -.008), (.0005, .004)], R @ (T(0, 0, .073) if i == 5 else T(cos(i * 1.257) * .030, sin(i * 1.257) * .030, .069)), 'dark', 5, False)
            k.hook('rose', tuple(R @ Vector((0, 0, .076))))
    k.moving('seed', tuple(O @ Vector((-.348, -.320, -.110)))); n = len(k.parts); seedling(k, O @ T(-.348, -.320, -.110), .9); k.grown = eyes | set(range(n, len(k.parts)))
    return k


BUILD = {'clover': clover, 'clover4': lambda: clover('clover')}
VIEWS = {'hero': (-28, 14, 3.0), 'front': (0, 4, 3.0), 'under': (-35, -13, 3.0), 'back': (150, 34, 3.5), 'top': (-10, 72, 3.5), 'face': (-16, 8, 1.9)}
AIM = {'clover': (0, -.05, 1.0), 'clover4': (0, -.05, 1.0), 'face': (0, -.12, 1.0)}


def icons():
    from PIL import Image
    bpy.ops.wm.read_factory_settings(use_empty=True); S.to_blender(clover(), 'clover', S.materials('library')); S.stage(False)
    S.shot('/tmp/icon.png', (0, -.05, 1.0), -28, 14, 2.45, (288, 288), 50)
    Image.open('/tmp/icon.png').convert('RGB').resize((144, 144), Image.LANCZOS).save(os.path.join(S.ROOT, 'site', 'assets', 'shops', 'clover.webp'), quality=82, method=6)


if __name__ == '__main__':
    if '--icons' in sys.argv: icons()
    else: main(BUILD, 'clover', {}, VIEWS, AIM, small=('clover', 'clover4'))
