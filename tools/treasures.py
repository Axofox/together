"""The special things that turn up on the island and can be picked up, from the shop kit (tools/shops.py). Big enough to be seen in the grass.

Run: python3 tools/treasures.py --export                      writes site/assets/shops/treasures.glb
     python3 tools/treasures.py --sheet /tmp/treasures.png     all six on one lawn
     python3 tools/treasures.py --icons                        pictures for the lists: treasure_<name>.webp

Front is -y. One node each: cog, key, spyglass, musicbox, beetle, star. Names, prices and how rare they are: RULES.finds in site/net.js.
The materials are plain colours: site/finds.js paints them into the points (painted), so each thing is one draw call.
"""
import os
import sys
from math import cos, pi, sin

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shops as S
from pigeon import ball, sheet_of
from shops import Kit, Matrix, T

OWN = {'gilt': (.78, .42, .08), 'gilt2': (.50, .23, .045), 'cop': (.62, .22, .09), 'verd': (.12, .38, .31), 'rusty': (.30, .13, .06), 'hide': (.24, .085, .04), 'cherry': (.36, .10, .045), 'cherry2': (.20, .055, .03),
       'cream': (.86, .76, .56), 'jewel': (.04, .34, .36), 'jewel2': (.10, .56, .52), 'ink': (.035, .03, .035), 'glow': (1.0, .30, .008), 'pane': (.42, .66, .66), 'ribbon': (.58, .05, .07), 'cork': (.52, .31, .15), 'rose': (.86, .32, .36)}
for name, c in OWN.items(): S.MATS[name] = (None, c)
FRESH = dict(S.MATS)                                                  # build() throws away what it does not need
flat = lambda x, y, z: Matrix.Diagonal((x, y, z, 1))


def ring(k, R, r, M, mat, n=16, m=7):
    """A torus lying flat around local z."""
    k.lathe([(R + r * cos(2 * pi * i / m), r * sin(2 * pi * i / m)) for i in range(m + 1)], M, mat, n, False)


def cog(k):
    """An old cog, half sunk in, leaning on a pebble."""
    k.moving('cog', (0, 0, 0))
    k.gear(.27, 10, .075, T(0, .0, .215, rx=-.42, rz=.20), 'cop', .56)
    M = T(0, .0, .215, rx=-.42, rz=.20) @ T(rx=-pi / 2)
    ring(k, .185, .022, M @ T(0, 0, .0), 'verd', 20, 6)
    for i in range(6): a = i * pi / 3 + .5; ball(k, .016, M @ T(.200 * cos(a), .200 * sin(a), .002), 'rusty', 7, 4)
    ball(k, .10, T(.05, .16, .035) @ flat(1.2, .9, .8), 'ink', 8, 5)


def key(k):
    """A big brass key with a clover handle and a ribbon, propped up."""
    k.moving('key', (0, 0, 0))
    M = T(.0, 0, .16, ry=.30, rz=-.25, rx=-.12)                        # local x runs along the key
    X = M @ T(ry=pi / 2)
    k.lathe([(.030, -.10), (.030, .34)], X, 'gilt', 10)
    for z, r in ((-.085, .052), (-.050, .044), (.29, .044), (.345, .036)): k.lathe([(r * .7, z - .018), (r, z - .008), (r, z + .008), (r * .7, z + .018)], X, 'gilt2', 12)
    for z, h in ((.180, .135), (.265, .105)): k.box((.050, .042, h), M @ T(z, 0, -h / 2 - .010), 'gilt', .010, .001)
    k.box((.030, .040, .040), M @ T(.215, 0, -.095), 'gilt', .008, .001)
    for x, z in ((-.255, 0), (-.165, .095), (-.165, -.095)): ring(k, .066, .024, M @ T(x, 0, z, rx=pi / 2), 'gilt', 14, 7)
    ball(k, .036, M @ T(-.165, 0, 0), 'jewel2', 10, 6)
    for s in (-1, 1):                                                 # the ribbon somebody tied on
        ring(k, .046, .013, M @ T(-.315 - .010, s * .046, -.02, rx=.5 * s) @ flat(.75, 1.15, 1), 'ribbon', 12, 5)
        k.beam((-.310, s * .03, .235), (-.36, s * .10, .02), .036, .012, 'ribbon', 0, (0, 0, 1))


def spyglass(k):
    """Three brass tubes, the thick one wrapped in leather, resting on its little stand."""
    k.moving('spyglass', (0, 0, 0))
    M = T(-.02, 0, .245, rx=0, ry=0, rz=.30) @ T(ry=pi / 2 - .30)       # local z looks out
    k.lathe([(.076, .0), (.092, .02), (.092, .24), (.076, .26)], M, 'hide', 16)
    for z, r in ((.0, .098), (.245, .104)): k.lathe([(r - .02, z - .022), (r, z - .014), (r, z + .014), (r - .02, z + .022)], M, 'gilt', 16)
    k.lathe([(.104, .24), (.112, .30), (.112, .325), (.094, .325), (.090, .300)], M, 'gilt', 16, False)
    k.lathe([(.0005, .312), (.070, .306), (.096, .298)], M, 'jewel2', 16, False)
    k.lathe([(.066, -.15), (.066, .0)], M, 'gilt', 14); k.lathe([(.055, -.158), (.074, -.152), (.074, -.128), (.055, -.122)], M, 'gilt2', 14)
    k.lathe([(.050, -.28), (.050, -.14)], M, 'cop', 14); k.lathe([(.040, -.31), (.068, -.305), (.062, -.27), (.045, -.262)], M, 'gilt', 14)
    for t in range(5): k.lathe([(.090, .055 + .036 * t), (.099, .061 + .036 * t), (.090, .067 + .036 * t)], M, 'cherry2', 16, False)
    for a in (.5, 2.6, 4.7): k.beam((.03, .0, .235), (.03 + .17 * cos(a), .17 * sin(a), .005), .030, .030, 'cherry', .006)
    ball(k, .045, T(.03, 0, .200), 'gilt2', 10, 6)


def musicbox(k):
    """A cherry wood box with a crank, its lid open, and a small bird that turns while it plays."""
    k.moving('musicbox', (0, 0, 0))
    k.box((.44, .32, .20), T(0, 0, .135), 'cherry', .020, .002)
    k.box((.48, .36, .045), T(0, 0, .030), 'cherry2', .012, .002)
    for s in (-1, 1):
        for t in (-1, 1): k.box((.050, .050, .215), T(s * .205, t * .145, .135), 'gilt', .012, .001); ball(k, .030, T(s * .205, t * .145, .012), 'gilt2', 8, 5)
    k.box((.40, .28, .022), T(0, 0, .240), 'ribbon', .006, .001)
    L = T(0, .155, .245, rx=-.42)                                      # the lid
    k.box((.44, .030, .30), L @ T(0, .015, .155), 'cherry', .012, .002); k.box((.36, .012, .22), L @ T(0, -.006, .155), 'cream', .004, .001)
    for x, z, r in ((-.09, .19, .030), (.05, .13, .030)): ball(k, r, L @ T(x, -.014, z) @ flat(1.2, .4, .9), 'ink', 8, 5); k.box((.012, .012, .10), L @ T(x + .030, -.014, z + .05), 'ink', 0, 0)
    k.gear(.075, 8, .028, T(0, -.178, .140), 'gilt', .5)
    C = T(.212, -.02, .14, ry=pi / 2)                                  # the crank
    k.lathe([(.040, 0), (.040, .02), (.018, .022), (.018, .088)], C, 'gilt2', 10); k.beam((.288, -.02, .14), (.288, -.10, .205), .028, .022, 'gilt', .005, (1, 0, 0)); k.lathe([(.026, 0), (.032, .03), (.024, .062)], T(.292, -.10, .205, ry=pi / 2), 'cream', 10)
    k.lathe([(.055, .0), (.055, .018), (.012, .024), (.012, .085)], T(0, -.02, .248), 'gilt', 14)
    ball(k, .062, T(0, -.02, .375) @ T(rx=.25) @ flat(.85, 1.15, .95), 'jewel2', 12, 7); ball(k, .043, T(0, -.075, .435), 'jewel2', 10, 6)
    k.lathe([(.016, 0), (.0005, .042)], T(0, -.112, .432, rx=pi / 2), 'glow', 7, False)
    for s in (-1, 1): ball(k, .010, T(s * .031, -.098, .447), 'ink', 6, 4); ball(k, .042, T(s * .050, .0, .378) @ T(rx=.35) @ flat(.35, 1.35, .8), 'jewel', 10, 6)
    k.beam((0, .035, .375), (0, .125, .425), .050, .018, 'jewel', .004, (0, 0, 1))


def beetle(k):
    """A clockwork beetle: a jewel for a back, brass legs, a key to wind it up."""
    k.moving('beetle', (0, 0, 0))
    ball(k, .20, T(0, .03, .150) @ flat(.98, 1.18, .50), 'gilt2', 18, 8)
    for s in (-1, 1):                                                  # two wing cases with a gap between them
        W = T(s * .012, .045, .160, rz=-s * .05)
        prof = [(.0005, .150), (.075, .143), (.140, .118), (.185, .070), (.202, .0)]
        n = 9; v = [(s * r * sin(pi * i / n) * 1.0, -r * cos(pi * i / n) * 1.16, z) for r, z in prof for i in range(n + 1)]
        f = [(a * (n + 1) + i, a * (n + 1) + i + 1, (a + 1) * (n + 1) + i + 1, (a + 1) * (n + 1) + i) for a in range(len(prof) - 1) for i in range(n)]
        f += [tuple((n + 1) * (len(prof) - 1) + i for i in range(n + 1)), tuple([a * (n + 1) for a in range(len(prof))] + [a * (n + 1) + n for a in range(len(prof) - 1, -1, -1)])]
        f = [q[::-1] for q in f] if s > 0 else f
        k.add('jewel2' if s > 0 else 'jewel2', v, f, [[(0, 0)] * len(q) for q in f], W)
        for y, r in ((-.07, .024), (.07, .028)): ball(k, r, T(s * .115, y + .03, .286) @ flat(1, 1, .6), 'gilt', 9, 5)
    k.beam((0, -.17, .235), (0, .245, .215), .026, .030, 'gilt', .006, (0, 0, 1))
    ball(k, .125, T(0, -.205, .150) @ flat(1.05, .72, .72), 'cop', 14, 7)
    ring(k, .115, .017, T(0, -.150, .150, rx=pi / 2) @ flat(1.12, .80, 1), 'gilt', 18, 6)
    for s in (-1, 1):
        ball(k, .040, T(s * .078, -.262, .180), 'cream', 10, 6); ball(k, .022, T(s * .086, -.294, .186), 'ink', 8, 5)
        k.beam((s * .035, -.262, .195), (s * .085, -.355, .310), .014, .014, 'gilt', 0); ball(k, .024, T(s * .088, -.360, .318), 'glow', 8, 5)
        for y, a in ((-.13, -.5), (.02, 0), (.17, .5)):                 # legs: up to a knee, down to a foot
            hip, knee, foot = (s * .14, y, .125), (s * .275, y + a * .09, .165), (s * .325, y + a * .16, .005)
            k.beam(hip, knee, .026, .026, 'gilt', .005); k.beam(knee, foot, .022, .022, 'gilt', .005); ball(k, .024, T(*knee), 'cop', 8, 5)
    k.lathe([(.016, 0), (.016, .10)], T(0, .07, .285), 'gilt2', 8)
    for s in (-1, 1): ring(k, .046, .015, T(s * .050, .07, .415, rx=pi / 2), 'gilt', 12, 6)


def star(k):
    """A fallen star that somebody caught in a lantern."""
    k.moving('star', (0, 0, 0))
    k.lathe([(.150, .0), (.165, .015), (.165, .045), (.135, .060)], T(), 'gilt2', 20)
    pts = []
    for i in range(10): r = .145 if i % 2 == 0 else .070; a = pi * i / 5; pts.append((r * sin(a), r * cos(a)))
    for s in (-1, 1):                                                  # a plump star: both faces rise to the middle
        v = [(x, 0, z) for x, z in pts] + [(0, s * .060, 0)]
        f = [(i, (i + 1) % 10, 10) if s < 0 else ((i + 1) % 10, i, 10) for i in range(10)]
        k.add('glow', v, f, [[(0, 0)] * 3 for _ in f], T(0, 0, .215, rz=.12, ry=.10))
    k.beam((0, 0, .33), (0, 0, .39), .012, .012, 'gilt2', 0)              # it hangs from the lid
    for a in range(4): t = a * pi / 2 + pi / 4 + .2; k.beam((.142 * cos(t), .142 * sin(t), .045), (.142 * cos(t), .142 * sin(t), .365), .017, .017, 'gilt', .004, (cos(t), sin(t), 0))
    for z, R in ((.070, .146), (.345, .146)): ring(k, R, .012, T(0, 0, z), 'gilt', 20, 6)
    k.lathe([(.150, .360), (.152, .378), (.100, .425), (.075, .430)], T(), 'cop', 20); k.lathe([(.066, .42), (.074, .485), (.060, .500)], T(), 'cork', 12)
    ring(k, .058, .014, T(0, 0, .555, rx=pi / 2), 'gilt', 14, 6)
    ball(k, .022, T(.050, -.035, .068), 'glow', 7, 4); ball(k, .016, T(-.055, -.030, .064), 'glow', 7, 4); ball(k, .018, T(.0, .06, .066), 'glow', 7, 4)


ALL = (cog, key, spyglass, musicbox, beetle, star)


def build(mode='plain', which=ALL):
    k = Kit(91)
    for p in which: p(k)
    k.parts = [(n, 'gilt2' if m == 'brass' else m, v, f) for n, m, v, f in k.parts]       # the kit's gears have a textured hub
    used = {p[1] for p in k.parts}
    for m in [m for m in S.MATS if m not in used and m not in OWN]: del S.MATS[m]
    root = S.to_blender(k, 'treasures', S.materials(mode))
    for o in list(root.children):
        if o.type == 'MESH' and not o.data.polygons: S.bpy.data.objects.remove(o)
    return k, root


def picture(which=ALL):
    k, root = build('library', which)
    for o in root.children:
        i = [f.__name__ for f in ALL].index(o.name)
        o.parent = None; o.matrix_world = T(*((i % 3) * 1.1, -(i // 3) * 1.0) if len(which) > 1 else (0, 0), 0, rz=(-.35, 0, 0, -.45, -.55, -.2)[i])
    S.stage(False)


if __name__ == '__main__':
    bpy = S.bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if '--sheet' in sys.argv:
        picture()
        S.shot(sys.argv[sys.argv.index('--sheet') + 1], (1.1, -.5, .15), -4, 32, 5.0, (1400, 900), 50)
    elif '--icons' in sys.argv:
        from PIL import Image
        for i, f in enumerate(ALL):
            bpy.ops.wm.read_factory_settings(use_empty=True); S.MATS.update(FRESH)
            picture((f,))
            S.shot('/tmp/icon.png', (0, 0, (.22, .20, .24, .27, .17, .28)[i]), -8, 20, (1.35, 1.45, 1.5, 1.6, 1.75, 1.35)[i], (288, 288), 50)
            Image.open('/tmp/icon.png').convert('RGB').resize((144, 144), Image.LANCZOS).save(os.path.join(S.ROOT, 'site', 'assets', 'shops', f'treasure_{f.__name__}.webp'), quality=84, method=6)
    else:
        for f in ALL:                                                  # each one alone: nothing may float
            k = Kit(91); f(k); print(f.__name__, 'floating', S.floating(k)[:4])
        k, root = build()
        print('triangles', {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in root.children})
        if '--export' in sys.argv:
            bpy.ops.export_scene.gltf(filepath=os.path.join(S.ROOT, 'site', 'assets', 'shops', 'treasures.glb'), export_format='GLB', export_yup=True, export_image_format='NONE', export_apply=True)
