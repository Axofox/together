"""Clover, the forester: a flying four-leaf clover that belongs to the whole island. It gathers seeds, plants them where a tree was cut, and waters them.

Four enamelled leaves around a copper head. Under every leaf a brass ring with a propeller whose blades are small leaves. Below the head hangs
the water tank, with a round window, the rose of a watering can and three curled roots to land on. 1.3 m across.
Run: python3 tools/forester.py [--macro --export] [--shots clay|paint] [--views hero,under]   (flags as tools/shops.py)
     python3 tools/forester.py --icons        the picture for the robot store's list: site/assets/shops/clover.webp
Nodes: clover (all that is stiff), rotor_a..d, sprout, seed. The leaves lie at height 1.0. Moved by site/forester.js, front is -y.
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

Z, OUT, DROP, RING = 1.0, .400, .075, .205                       # height of the leaves; a propeller: metres from the middle, below the leaf, its radius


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


def clover():
    k = Kit(450); k.moving('clover', (0, 0, Z)); del k.pivots['shell']; O = T(0, 0, Z); H = T(0, 0, Z + .085)
    # ---- the head, like the middle of a flower
    k.lathe([(.120, -.075), (.170, -.040), (.205, .030), (.212, .100), (.186, .180), (.120, .240), (.045, .262), (.0005, .266)], H, 'softcopper', 18, False)
    k.lathe([(.150, -.10), (.150, .06)], O, 'softcopper', 16, False); k.lathe([(.130, -.026), (.222, -.018), (.222, .014), (.140, .026)], O, 'brass', 18, False)
    for i in range(8):                                                          # rivets round the collar
        k.lathe([(.013, -.004), (.011, .008), (.0005, .012)], O @ T(rz=i * pi / 4 + pi / 8) @ T(0, -.220, -.001, rx=pi / 2), 'iron', 5, False)
    n = len(k.parts)
    for s in (-1, 1):
        E = H @ T(s * .088, -.168, .112, rx=pi / 2 - .08) @ T(ry=s * .40); lens(k, E, .80); lid(k, E @ T(rz=-s * .20), .81, 50, 130)
    eyes = set(range(n, len(k.parts)))                                          # their small parts lie loose in the rim, as in the other robots
    k.prism([(cos(pi + pi * i / 8) * .038, sin(pi + pi * i / 8) * .022) for i in range(9)], .014, H @ T(0, -.219, .046, rx=.10), 'dark')          # a small smile
    for i in range(5):                                                          # sepals: small green leaves lie over the crown
        q = H @ T(rz=i * 2 * pi / 5 + pi / 5); rows = []
        for u, w in ((0, .040), (.35, .080), (.70, .062), (1.0, .010)):
            h = .272 - .115 * u ** 1.6; r = .020 + .190 * u ** .8
            rows.append([q @ Vector((w * v, -r, h - abs(v) * .010)) for v in (-1, 0, 1)])
        plate(k, 'clover', rows, .014, tuple(O @ Vector((0, 0, 0))))
    # ---- four leaves with a midrib and a copper edge
    for i in range(4):
        q = O @ T(rz=pi / 4 + i * pi / 2); n = 12
        plate(k, 'clover', [[q @ lobe(t, -1 + 2 * j / n) for j in range(n + 1)] for t in (0, .18, .36, .54, .72, .87, 1.0)], .020, tuple(O @ Vector((0, 0, -9))))
        edge = [lobe(1, -1 + 2 * j / n) for j in range(n + 1)]; edge = [lobe(t, -1) for t in (.18, .36, .54, .72, .87)] + edge + [lobe(t, 1) for t in (.87, .72, .54, .36, .18)]
        for a, b in zip(edge, edge[1:]): k.cyl(.0135, (b - a).length + .010, S.Matrix.Translation(q @ (a - Vector((0, 0, .010)))) @ (q.to_3x3() @ (b - a)).to_track_quat('Z', 'Y').to_matrix().to_4x4(), 'softcopper', 5)
        bar(k, [tuple(q @ (lobe(t, 0) + Vector((0, 0, .004)))) for t in (0, .3, .6, .97)], .012, 'brass', 5)
        for d in (-1, 1):
            for t in (.34, .62): bar(k, [tuple(q @ (lobe(t, 0) + Vector((0, 0, .002)))), tuple(q @ (lobe(min(1, t + .20), d * .52) + Vector((0, 0, .001))))], .0065, 'brass', 4)
        c = Vector((0, -OUT, -DROP)); C = q @ S.Matrix.Translation(c)               # the ring, hung from the leaf on three struts
        k.lathe([(RING, -.030), (RING + .020, -.034), (RING + .028, 0), (RING + .020, .034), (RING, .030), (RING - .006, 0), (RING, -.030)], C, 'brass', 20, False)
        for g in (pi / 2, pi / 2 + 2.05, pi / 2 - 2.05):
            p = c + Vector((cos(g) * (RING + .010), sin(g) * (RING + .010), .02)); top = Vector((p.x, p.y, high(p.x, p.y) - .008))
            bar(k, [tuple(q @ p), tuple(q @ top)], .011, 'iron', 5)
        bar(k, [tuple(q @ Vector((0, -.150, -.050))), tuple(q @ (c + Vector((0, 0, -.004))))], .014, 'iron', 6)           # the axle's arm
    # ---- the tank with its window
    k.lathe([(.095, -.060), (.150, -.090), (.176, -.160), (.180, -.235), (.158, -.310), (.105, -.360), (.050, -.378), (.0005, -.380)], O, 'softcopper', 18, False)
    for z, r in ((-.120, .164), (-.292, .166)): k.lathe([(r - .02, z - .013), (r + .010, z - .013), (r + .010, z + .013), (r - .02, z + .013)], O, 'brass', 18, False)
    W = O @ T(0, -.158, -.206, rx=pi / 2)
    k.lathe([(.064, -.03), (.086, -.03), (.088, .034), (.076, .044), (.066, .036), (.062, .010)], W, 'brass', 14, False); k.lathe([(.066, .014), (.0005, .022)], W, 'dew', 12, False)
    for x, y, r in ((-.022, -.026, .010), (.018, .004, .013), (-.012, .028, .007)): garden.ball(k, 'plaster', W @ T(x, y, .016), r, 6, .7)          # bubbles
    k.pipe([(.150, .070, Z - .160), (.215, .100, Z - .160), (.215, .100, Z - .02)], .018, 'copper', 6)                                            # rain goes in here
    k.lathe([(.020, 0), (.052, .034), (.056, .040), (.046, .038), (.0005, .016)], T(.215, .100, Z - .030), 'brass', 9, False)
    # ---- the rose of a watering can
    bar(k, [(0, 0, Z - .365), (0, -.010, Z - .420), (0, -.040, Z - .455)], .024, 'softcopper', 7)
    R = T(0, -.036, Z - .450, rx=pi - .45)
    k.lathe([(.024, 0), (.040, .020), (.078, .060), (.080, .070), (.060, .082), (.0005, .090)], R, 'brass', 13, False)
    for i in range(7): k.lathe([(.009, -.006), (.0005, .003)], R @ (T(0, 0, .092) if i == 6 else T(cos(i * pi / 3) * .040, sin(i * pi / 3) * .040, .081)), 'dark', 5, False)
    k.hook('rose', tuple(R @ Vector((0, 0, .095))))
    # ---- three roots, curled at the end
    for i in range(3):
        q = O @ T(rz=pi / 3 * (2 * i + 1)); pts = [(.080, -.350), (.170, -.400), (.215, -.490), (.205, -.580), (.225, -.632), (.265, -.640), (.288, -.612), (.272, -.586), (.250, -.594)]
        bar(k, [tuple(q @ Vector((0, r, z))) for r, z in pts], .017, 'iron', 6)
    # ---- what moves
    for i, name in enumerate(('rotor_a', 'rotor_b', 'rotor_c', 'rotor_d')):
        p = O @ T(rz=pi / 4 + i * pi / 2) @ Vector((0, -OUT, -DROP)); k.moving(name, p); M = S.Matrix.Translation(p)
        k.lathe([(.0005, -.050), (.022, -.036), (.030, -.010), (.030, .014), (.0005, .022)], M, 'softcopper', 9, False)
        for b in range(4):
            q = M @ T(rz=b * pi / 2) @ T(0, 0, -.012, rx=.0) @ T(ry=0); tw = .30 if i % 2 else -.30
            k.prism([(.018, -.012), (.070, -.036), (.130, -.036), (.186, 0), (.130, .030), (.070, .026), (.018, .010)], .009, q @ T(rx=pi / 2 + tw), 'sprig')
    k.moving('sprout', tuple(H @ Vector((0, 0, .262)))); g = H @ T(0, 0, .255)
    bar(k, [tuple(g @ Vector(p)) for p in ((0, 0, 0), (.004, .012, .060), (0, .004, .120), (0, -.022, .165))], .010, 'brass', 6)
    k.lathe([(.0005, -.008), (.020, -.008), (.034, .008), (.030, .024), (.022, .028)], g @ T(0, -.022, .165), 'softcopper', 9, False); k.lathe([(.0005, .010), (.028, .022), (.036, .044), (.030, .072), (.010, .094), (.0005, .100)], g @ T(0, -.022, .165), 'glow', 9, False)
    k.moving('seed', (0, -.060, Z - .600)); n = len(k.parts); seedling(k, T(0, -.060, Z - .600), 1.25); k.grown = eyes | set(range(n, len(k.parts)))       # held by nothing: it drops into the ground
    return k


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


def gardener(head='leaf'):
    """The second design: the garden robot's cousin. A kettle with one big eye, a leaf on its head, a watering can in one hand, seeds in the other.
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


BUILD = {'clover': clover, 'gardener': gardener, 'gardener4': lambda: gardener('clover')}
VIEWS = {'hero': (-28, 14, 3.0), 'front': (0, 4, 3.0), 'under': (-35, -13, 3.0), 'back': (150, 34, 3.5), 'top': (-10, 72, 3.5), 'face': (-16, 8, 1.9)}
AIM = {'gardener': (0, -.05, 1.08), 'gardener4': (0, -.05, 1.08), 'clover': (0, 0, .92), 'face': (0, -.12, 1.0)}


def icons():
    from PIL import Image
    bpy.ops.wm.read_factory_settings(use_empty=True); S.to_blender(clover(), 'clover', S.materials('library')); S.stage(False)
    S.shot('/tmp/icon.png', (0, 0, .92), -32, 20, 3.0, (288, 288), 50)
    Image.open('/tmp/icon.png').convert('RGB').resize((144, 144), Image.LANCZOS).save(os.path.join(S.ROOT, 'site', 'assets', 'shops', 'clover.webp'), quality=82, method=6)


if __name__ == '__main__':
    if '--icons' in sys.argv: icons()
    else: main(BUILD, 'clover', {}, VIEWS, AIM, small=('clover', 'gardener', 'gardener4'))
