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


BUILD = {'clover': clover}
VIEWS = {'hero': (-28, 16, 3.5), 'front': (0, 4, 3.5), 'under': (-35, -13, 3.0), 'back': (150, 34, 3.5), 'top': (-10, 72, 3.5), 'face': (-16, 8, 1.9)}
AIM = {'clover': (0, 0, .92), 'face': (0, -.12, 1.0)}


def icons():
    from PIL import Image
    bpy.ops.wm.read_factory_settings(use_empty=True); S.to_blender(clover(), 'clover', S.materials('library')); S.stage(False)
    S.shot('/tmp/icon.png', (0, 0, .92), -32, 20, 3.0, (288, 288), 50)
    Image.open('/tmp/icon.png').convert('RGB').resize((144, 144), Image.LANCZOS).save(os.path.join(S.ROOT, 'site', 'assets', 'shops', 'clover.webp'), quality=82, method=6)


if __name__ == '__main__':
    if '--icons' in sys.argv: icons()
    else: main(BUILD, 'clover', {}, VIEWS, AIM, small=('clover',))
