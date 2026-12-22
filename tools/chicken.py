"""The farm's hens, with their eggs, a straw nest and an omelette, from the shop kit (tools/shops.py). Round, short-legged, and one of them is a wind-up toy.

Run: python3 tools/chicken.py --export                    writes site/assets/shops/chicken.glb
     python3 tools/chicken.py --sheet /tmp/chicken.png     standing, pecking, fluttering, a nest with an egg and an omelette
     python3 tools/chicken.py --icons                      small pictures for the lists: chicken.webp, egg.webp, omelette.webp

Front is -y. Nodes as in tools/pigeon.py: body, rest, wing_a, wing_b, head, legs, key; more: face (comb, beak, eyes, wattles), nest, egg.
body, rest, wings and head are nearly white: site/pigeons.js gives every hen her own colour.
"""
import os
import sys
from math import cos, pi, sin

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shops as S
from pigeon import ball, sheet_of
from shops import Kit, Matrix, T

OWN = {'down': (.84, .80, .72), 'quill': (.60, .55, .48), 'comb': (.62, .045, .030), 'bill': (.86, .36, .04), 'shank': (.80, .34, .05), 'white': (.85, .82, .74),
       'black': (.03, .03, .035), 'gilt': (.70, .38, .09), 'hay': (.72, .47, .13), 'hay2': (.52, .31, .07), 'shell': (.86, .62, .42),
       'yolk': (.93, .58, .07), 'crust': (.80, .36, .04), 'plate': (.86, .84, .78), 'rim': (.06, .27, .27), 'herb': (.10, .34, .06), 'red': (.70, .07, .03)}
for name, c in OWN.items(): S.MATS[name] = (None, c)
flat = lambda x, y, z: Matrix.Diagonal((x, y, z, 1))


def hen(k):
    k.moving('body', (0, 0, .24))
    B = T(0, .01, .27, rx=pi / 2 - .22)                               # local z runs from the tail to the breast
    k.lathe([(.0005, -.21), (.075, -.185), (.135, -.10), (.165, 0), (.158, .09), (.110, .165), (.0005, .195)], B, 'down', 14, False)
    for i, a in enumerate((-.55, 0, .55)):                            # a proud tail, three broad feathers
        k.lathe([(.0005, -.02), (.052, .06), (.058, .14), (.030, .20), (.0005, .215)], T(a * .10, .155, .335, rx=-.62 + abs(a) * .3, ry=a) @ flat(1, .42, 1), 'quill' if i != 1 else 'down', 8, False)
    k.moving('rest', (0, 0, .28))
    for s in (-1, 1):
        W = T(s * .148, .035, .295, rx=pi / 2 - .16, rz=s * .10) @ flat(.36, 1, 1)
        k.lathe([(.0005, -.165), (.045, -.135), (.088, -.05), (.092, .03), (.060, .10), (.0005, .13)], W, 'down', 10, False)
        k.lathe([(.074, -.092), (.092, -.070), (.099, -.035), (.090, -.030)], W, 'quill', 10, False)
    for s, name in ((-1, 'wing_a'), (1, 'wing_b')):
        k.moving(name, (s * .11, .02, .34))
        rise = lambda x, y: .34 - (y - .02) * .10
        order = lambda p: [(s * x, y) for x, y in (p if s > 0 else p[::-1])]
        sheet_of(k, order([(.08, -.08), (.24, -.10), (.31, -.05), (.30, .08), (.20, .13), (.08, .12)]), rise, .034, 'down')
        sheet_of(k, order([(.30, -.05), (.37, .0), (.38, .09), (.30, .13), (.20, .16), (.20, .125), (.295, .08)]), rise, .026, 'quill')
    k.moving('head', (0, -.115, .36))
    N = T(0, -.115, .335, rx=.16)
    k.lathe([(.118, -.045), (.108, .02), (.084, .085), (.068, .13)], N, 'down', 12, False)
    ball(k, .078, T(0, -.142, .498), 'down', 12, 7)
    k.moving('face', (0, -.115, .36))
    for y, z, r in ((-.195, .572, .025), (-.150, .592, .033), (-.100, .578, .026)): ball(k, r, T(0, y, z) @ flat(.62, 1, 1.35), 'comb', 8, 5)
    k.lathe([(.030, 0), (.023, .030), (.0005, .062)], T(0, -.206, .488, rx=pi / 2 + .22), 'bill', 8, False)
    for s in (-1, 1):
        ball(k, .021, T(s * .018, -.212, .440) @ flat(.75, .8, 1.35), 'comb', 7, 5)
        E = T(s * .052, -.188, .515, rz=s * .95, rx=pi / 2)
        k.lathe([(.021, 0), (.020, .010), (.0005, .015)], E, 'white', 9, False)
        k.lathe([(.013, .010), (.011, .017), (.0005, .019)], E, 'black', 8, False)
    k.moving('legs', (0, 0, .13))
    for s in (-1, 1):
        k.lathe([(.034, .17), (.018, .11), (.016, .014)], T(s * .068, .005, 0), 'shank', 7, False)
        for a in (-.55, 0, .55, pi): L = .080 if a != pi else .045; k.plain((.021, L, .018), T(s * .068, .005, .011, rz=a) @ T(0, -L / 2, 0), 'shank')
    k.moving('key', (0, .06, .43))
    k.lathe([(.016, 0), (.016, .095)], T(0, .06, .415), 'gilt', 7)
    for s in (-1, 1):
        k.lathe([(.050 + .016 * cos(2 * pi * i / 6), .016 * sin(2 * pi * i / 6)) for i in range(7)], T(s * .054, .06, .53, rx=pi / 2), 'gilt', 10, False)


def nest(k):
    k.moving('nest', (0, 0, 0))
    k.lathe([(.0005, .022), (.10, .026), (.135, .075), (.175, .085), (.215, .050), (.225, -.03)], T(0, 0, 0), 'hay', 13, False)
    for i in range(16):                                               # loose straws, each with both ends in the ring
        a = i * 2.4; r = .165 + .025 * sin(i * 5.1)
        k.plain((.15, .017, .015), T(r * cos(a), r * sin(a), .076 + .012 * sin(i * 3.3), rz=a + pi / 2 + .35 * sin(i * 7.7), rx=.12 * sin(i)), 'hay2' if i % 3 else 'hay')
    k.moving('egg', (0, 0, .03))
    k.lathe([(.0005, 0), (.050, .014), (.072, .055), (.066, .100), (.040, .137), (.0005, .152)], T(0, 0, .022, rx=.30), 'shell', 12, False)


def omelette(k):
    k.moving('omelette', (0, 0, 0))
    k.lathe([(.0005, 0), (.17, 0), (.27, .035), (.275, .045), (.17, .018), (.0005, .015)], T(0, 0, 0), 'plate', 26, False)
    k.lathe([(.245, .026), (.274, .037), (.276, .048), (.242, .036)], T(0, 0, 0), 'rim', 26, False)
    n = 15                                                            # folded once: a plump half moon
    for z, h, R, m in ((.016, .040, .205, 'yolk'), (.050, .046, .190, 'yolk')):
        pts = [(R * cos(pi * i / n), .07 - (.80 + (z < .03) * .06) * R * sin(pi * i / n)) for i in range(n, -1, -1)]
        sheet_of(k, pts, lambda x, y, z=z, h=h: z + h / 2 + .022 * cos(x * 7), h, m)
    for x, y, r in ((-.09, .015, .032), (.02, -.005, .042), (.10, .025, .028), (-.02, -.055, .022)):
        ball(k, r, T(x, y, .112 + .010 * cos(x * 7)) @ flat(1.35, .8, .22), 'crust', 9, 4)
    for i in range(9): k.plain((.026, .012, .010), T(-.13 + .033 * i, -.005 + .035 * sin(i * 2.6), .122, rz=i * 1.9), 'herb')
    for x, y in ((-.075, .125), (.0, .145), (.075, .125)):
        ball(k, .036, T(x, y, .045), 'red', 10, 6)
        k.plain((.030, .010, .008), T(x, y, .082, rz=x * 9), 'herb')


def build(parts, mode='plain'):
    k = Kit(78)
    for p in parts: p(k)
    used = {p[1] for p in k.parts}
    for m in [m for m in S.MATS if m not in used and m not in OWN and m != 'paving']: del S.MATS[m]
    root = S.to_blender(k, 'chicken', S.materials(mode))
    for o in list(root.children):
        if o.type == 'MESH' and not o.data.polygons: S.bpy.data.objects.remove(o)
    return k, root


TINTS = ((1, 1, 1), (.62, .27, .10), (.95, .66, .34))                 # the same as in site/farm.js


def picture():
    """All poses side by side; returns nothing, the scene is ready for S.shot."""
    k, root = build((hen, nest, omelette), 'library')
    parts = {o.name: o for o in root.children}

    def pose(x, y, turn, show, tint=(1, 1, 1), head=0, flap=0, up=0):
        for n in show:
            c = parts[n].copy(); S.bpy.context.collection.objects.link(c); c.parent = None
            if tint != (1, 1, 1) and n in ('body', 'rest', 'head', 'wing_a', 'wing_b'):
                c.data = c.data.copy()
                for i, m in enumerate(c.data.materials):
                    m = m.copy(); c.data.materials[i] = m
                    b = m.node_tree.nodes.get('Principled BSDF').inputs['Base Color']
                    for l in list(b.links): m.node_tree.links.remove(l)
                    b.default_value = (*(a * t for a, t in zip(OWN[m.name.split('.')[0]], tint)), 1)
            local = Matrix.Translation(parts[n].location) @ Matrix.Rotation(head if n in ('head', 'face') else 0, 4, 'X') @ Matrix.Rotation(flap * {'wing_a': 1, 'wing_b': -1}.get(n, 0), 4, 'Y')
            c.matrix_world = T(x, y, up, rz=turn) @ local
    still = ('body', 'rest', 'head', 'face', 'legs')
    pose(-1.05, 0, -.5, still, TINTS[0]); pose(-.25, .1, .9, still, TINTS[1], head=1.15); pose(.55, -.05, -.8, (*still, 'key'), TINTS[2])
    pose(.15, .95, -.35, ('body', 'head', 'face', 'wing_a', 'wing_b'), TINTS[0], flap=.35, up=.3)
    pose(1.25, -.1, 0, ('nest', 'egg')); pose(2.0, -.1, 0, ('omelette',))
    for o in parts.values(): S.bpy.data.objects.remove(o)
    S.stage(False)


if __name__ == '__main__':
    bpy = S.bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if '--sheet' in sys.argv:
        picture()
        S.shot(sys.argv[sys.argv.index('--sheet') + 1], (.45, .15, .25), -6, 24, 5.2, (1400, 650), 50)
    elif '--icons' in sys.argv:
        from PIL import Image
        picture()
        for name, at, yaw, pitch, dist in (('chicken', (-1.05, 0, .33), -6, 12, 1.22), ('egg', (1.25, -.1, .07), -20, 28, .78), ('omelette', (2.0, -.12, .04), -14, 38, .92)):
            S.shot('/tmp/icon.png', at, yaw, pitch, dist, (288, 288), 50)
            Image.open('/tmp/icon.png').convert('RGB').resize((144, 144), Image.LANCZOS).save(os.path.join(S.ROOT, 'site', 'assets', 'shops', name + '.webp'), quality=82, method=6)
    else:
        k, root = build((hen, nest))
        print('chicken', {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in root.children}, 'floating', S.floating(k)[:4])
        if '--export' in sys.argv:
            bpy.ops.export_scene.gltf(filepath=os.path.join(S.ROOT, 'site', 'assets', 'shops', 'chicken.glb'), export_format='GLB', export_yup=True, export_image_format='NONE', export_apply=True)
