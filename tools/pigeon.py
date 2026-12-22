"""The landing's pigeons, built from the shop kit (tools/shops.py): plump, calm, and one of them is a wind-up toy.

Run: python3 tools/pigeon.py --export                    writes site/assets/shops/pigeon.glb
     python3 tools/pigeon.py --sheet /tmp/pigeon.png     standing, pecking, flying and the wind-up one on stone

Front is -y. Nodes: body, rest (folded wings), wing_a and wing_b (spread, shown in flight), head, legs, key.
The materials are plain colours: site/pigeons.js paints them into the points, so the flock costs one draw call per node.
"""
import os
import sys
from math import cos, pi, radians, sin

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shops as S
from shops import Kit, Matrix, T, Vector

OWN = {'dove': (.36, .37, .40), 'pale': (.58, .58, .58), 'slate': (.10, .10, .115), 'teal': (.055, .25, .20), 'plum': (.25, .10, .24),
       'coral': (.62, .15, .085), 'beak': (.16, .14, .14), 'white': (.85, .82, .74), 'amber': (.90, .33, .03), 'gilt': (.70, .38, .09)}
for name, c in OWN.items(): S.MATS[name] = (None, c)


def ball(k, r, M, mat, n=10, m=6):
    k.lathe([(max(.0005, r * sin(pi * i / m)), -r * cos(pi * i / m)) for i in range(m + 1)], M, mat, n, False)


def sheet_of(k, poly, z, th, mat):
    """A flat piece with thickness: poly in x, y, counted anticlockwise seen from above."""
    n = len(poly); v = [(x, y, z(x, y) + s * th / 2) for s in (1, -1) for x, y in poly]
    f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    k.add(mat, v, f, [[(0, 0)] * len(q) for q in f])


def pigeon():
    k = Kit(77)
    flat = lambda x, y, z: Matrix.Diagonal((x, y, z, 1))
    k.moving('body', (0, 0, .20))
    B = T(0, 0, .20, rx=pi / 2 - .38)                                # local z runs from the tail to the breast, a little upwards
    k.lathe([(.0005, -.185), (.050, -.165), (.092, -.10), (.116, -.01), (.112, .07), (.078, .125), (.0005, .150)], B, 'dove', 12, False)
    tail = lambda x, y: .135 - (y - .14) * .30 - abs(x) * .10
    sheet_of(k, [(-.045, .12), (.045, .12), (.062, .27), (-.062, .27)], tail, .026, 'dove')
    sheet_of(k, [(-.062, .27), (.062, .27), (.060, .315), (0, .325), (-.060, .315)], tail, .024, 'slate')
    k.moving('rest', (0, 0, .20))
    for s in (-1, 1):
        W = T(s * .088, .035, .215, rx=pi / 2 - .30, rz=s * .10) @ flat(.42, 1, 1)
        k.lathe([(.0005, -.205), (.030, -.17), (.066, -.08), (.080, .02), (.058, .09), (.0005, .125)], W, 'pale', 10, False)
        for z, r in ((-.055, .079), (-.105, .058)):                   # the two dark bars every pigeon wears
            k.lathe([(r - .010, z - .018), (r, z - .011), (r + .006, z + .011), (r - .006, z + .018)], W, 'slate', 10, False)
    for s, name in ((-1, 'wing_a'), (1, 'wing_b')):
        k.moving(name, (s * .065, -.02, .255))
        rise = lambda x, y: .255 - (y + .02) * .10
        order = lambda p: [(s * x, y) for x, y in (p if s > 0 else p[::-1])]
        sheet_of(k, order([(.04, -.10), (.20, -.13), (.30, -.10), (.31, .06), (.18, .10), (.04, .10)]), rise, .026, 'pale')
        sheet_of(k, order([(.30, -.10), (.39, -.05), (.45, .05), (.42, .10), (.31, .06)]), rise, .020, 'slate')
        sheet_of(k, order([(.05, .096), (.18, .10), (.31, .06), (.31, .085), (.18, .128), (.05, .124)]), rise, .020, 'slate')
    k.moving('head', (0, -.095, .265))
    N = T(0, -.082, .245, rx=.20)
    k.lathe([(.080, -.035), (.084, .0), (.074, .035)], N, 'plum', 10, False)
    k.lathe([(.074, .035), (.062, .075), (.052, .105)], N, 'teal', 10, False)
    ball(k, .064, T(0, -.112, .372), 'dove')
    k.lathe([(.024, 0), (.020, .030), (.0005, .062)], T(0, -.165, .362, rx=pi / 2 + .28), 'beak', 7, False)
    ball(k, .020, T(0, -.176, .374) @ flat(1.1, .9, .7), 'white', 7, 4)
    for s in (-1, 1):
        E = T(s * .044, -.137, .386, rz=s * 1.05, rx=pi / 2)
        k.lathe([(.021, 0), (.021, .012), (.012, .016)], E, 'amber', 9, False)
        k.lathe([(.014, .010), (.012, .019), (.0005, .021)], E, 'slate', 8, False)
    k.moving('legs', (0, 0, .10))
    for s in (-1, 1):
        k.lathe([(.024, .125), (.013, .085), (.012, .012)], T(s * .046, .004, 0), 'coral', 6, False)
        for a in (-.55, 0, .55, pi): L = .062 if a != pi else .038; k.plain((.016, L, .014), T(s * .046, .004, .009, rz=a) @ T(0, -L / 2, 0), 'coral')
    k.moving('key', (0, .045, .305))
    k.lathe([(.013, 0), (.013, .075)], T(0, .045, .295), 'gilt', 7)
    for s in (-1, 1):                                                # two loops, like the robot store's big key
        k.lathe([(.040 + .013 * cos(2 * pi * i / 6), .013 * sin(2 * pi * i / 6)) for i in range(7)], T(s * .042, .045, .385, rx=pi / 2), 'gilt', 10, False)
    return k


def build(mode='plain'):
    k = pigeon()
    used = {p[1] for p in k.parts}
    for m in [m for m in S.MATS if m not in used and m not in ('paving',)]: del S.MATS[m]
    root = S.to_blender(k, 'pigeon', S.materials(mode))
    for o in list(root.children):
        if o.type == 'MESH' and not o.data.polygons: S.bpy.data.objects.remove(o)
    return k, root


if __name__ == '__main__':
    bpy = S.bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if '--sheet' in sys.argv:
        k, root = build('library')
        parts = {o.name: o for o in root.children}
        def pose(x, y, turn, hide, head=0, up=0, flap=0, scale=1):
            for n, o in parts.items():
                if n in hide: continue
                c = o.copy(); bpy.context.collection.objects.link(c); c.parent = None
                local = Matrix.Translation(o.location) @ Matrix.Rotation(head if n == 'head' else 0, 4, 'X') @ Matrix.Rotation(flap * {'wing_a': 1, 'wing_b': -1}.get(n, 0), 4, 'Y')
                c.matrix_world = T(x, y, up, rz=turn) @ local
        wings = ('wing_a', 'wing_b')
        pose(-.75, 0, -.5, (*wings, 'key')); pose(-.05, .05, .9, (*wings, 'key'), head=1.15)
        pose(.60, -.05, -.9, wings); pose(.25, .75, -.35, ('rest', 'legs', 'key'), up=.35, flap=.35)
        for o in parts.values(): bpy.data.objects.remove(o)
        S.stage(False)
        S.shot(sys.argv[sys.argv.index('--sheet') + 1], (0, .15, .28), -8, 20, 3.6, (1300, 700), 50)
    else:
        k, root = build()
        print('pigeon', {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in root.children}, 'floating', S.floating(k)[:4])
        if '--export' in sys.argv:
            bpy.ops.export_scene.gltf(filepath=os.path.join(S.ROOT, 'site', 'assets', 'shops', 'pigeon.glb'), export_format='GLB', export_yup=True, export_image_format='NONE', export_apply=True)
