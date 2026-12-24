"""Sea shells for the beach. First three of the collection Storybook Shore: fan (common), whelk (special), clam (rare).

Run: python3 tools/shells.py                           triangles
     python3 tools/shells.py --export                  writes site/assets/shops/shells.glb
     python3 tools/shells.py --sheet /tmp/shells.png   all three on sand (--side: the same from the other side)
     python3 tools/shells.py --icons                   pictures for the lists: shell_<name>.webp

A shell is a curved skin with a thickness, worked out from a formula, and its colours are painted into the points: rings of growth,
dark grooves, a pale rim. So all shells share one material in the game. Front is -y, they lie on height 0. Sizes are for being seen: about 40 cm.
A new shell is a function that returns a list of (points, faces, colours).
"""
import os
import sys
from math import cos, exp, pi, sin

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
import shops as S
from shops import T

CREAM, PEACH, ROSE, DEEP, PEARL, SAND = (np.array(c) for c in ((.86, .66, .42), (.86, .30, .11), (.66, .095, .115), (.30, .04, .055), (.93, .82, .76), (.60, .43, .25)))
FINE = True                                                              # True: the shell seen close up. False: the light one the game draws from far away (<name>_far)
n_ = lambda fine, far: fine if FINE else far
ridge = lambda v, n, h: h * abs(sin(pi * n * v)) ** .7 * min(1, v * 5) if FINE else 0      # thin rings of growth you can see from close by
mix = lambda a, b, t: a + (b - a) * min(1, max(0, t))
bump = lambda x, at, w: exp(-((x - at) / w) ** 2)


def skin(place, paint, nu, nv, thick, lining, up=1, inner=None):
    """A curved plate: place(u, v) for u, v from 0 to 1, closed with an inner side `thick` below it (up=-1: on the other side; inner: a smoother shape for that side). paint(u, v), lining(u, v): colours."""
    P = np.array([[place(i / nu, j / nv) for j in range(nv + 1)] for i in range(nu + 1)], float)
    base = np.array([[inner(i / nu, j / nv) for j in range(nv + 1)] for i in range(nu + 1)], float) if inner else P
    n = np.cross(np.gradient(base, axis=0), np.gradient(base, axis=1)); n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9)
    Q = base - n * thick * up
    at = lambda i, j, side: side * (nu + 1) * (nv + 1) + i * (nv + 1) + j
    F = []
    for i in range(nu):
        for j in range(nv):
            F += [(at(i, j, 0), at(i + 1, j, 0), at(i + 1, j + 1, 0), at(i, j + 1, 0)), (at(i, j + 1, 1), at(i + 1, j + 1, 1), at(i + 1, j, 1), at(i, j, 1))]
    for j in range(nv): F += [(at(0, j, 1), at(0, j, 0), at(0, j + 1, 0), at(0, j + 1, 1)), (at(nu, j, 0), at(nu, j, 1), at(nu, j + 1, 1), at(nu, j + 1, 0))]
    for i in range(nu): F += [(at(i, 0, 0), at(i, 0, 1), at(i + 1, 0, 1), at(i + 1, 0, 0)), (at(i, nv, 1), at(i, nv, 0), at(i + 1, nv, 0), at(i + 1, nv, 1))]
    C = [f(i / nu, j / nv) for f in (paint, lining) for i in range(nu + 1) for j in range(nv + 1)]
    return np.concatenate([P.reshape(-1, 3), Q.reshape(-1, 3)]), F, C


def ball(r, at, colour, n=14, m=9):
    V = [(r * sin(pi * j / m) * cos(2 * pi * i / n) + at[0], r * sin(pi * j / m) * sin(2 * pi * i / n) + at[1], -r * cos(pi * j / m) + at[2]) for i in range(n) for j in range(m + 1)]
    F = [(i * (m + 1) + j, (i + 1) % n * (m + 1) + j, (i + 1) % n * (m + 1) + j + 1, i * (m + 1) + j + 1) for i in range(n) for j in range(m)]
    return np.array(V), F, [colour((v[2] - at[2]) / r) for v in V]


def moved(part, M):
    V, F, C = part
    return np.array([tuple(M @ S.Vector(v)) for v in V]), F, C


def fan(ribs=9):
    """Common: a scallop with fat ribs, domed side up, two little ears at the hinge."""
    def rib(u): return .5 + .5 * cos(2 * pi * ribs * u - pi)             # 0 in a groove, 1 on a rib
    def place(u, v):
        a = (u - .5) * 2.55; r = (.004 + .366 * v) * (1 - .10 * abs(2 * u - 1) ** 3) * (1 + .055 * v * (rib(u) - .4))
        dome = .135 * sin(pi * min(1, .10 + .90 * v)) ** .75 * (1 - .55 * abs(2 * u - 1) ** 2.4)
        return r * sin(a), .17 - r * cos(a), .012 + dome + .024 * v ** .6 * (rib(u) - .3) * (1 - .35 * v) + ridge(v, 14, .0040) + (.0022 * cos(2 * pi * ribs * 3 * u) * v if FINE else 0)
    def paint(u, v):
        c = mix(mix(ROSE, PEACH, v * 4), CREAM, (v - .22) * 3)
        for at in (3 / 7, 5 / 7): c = mix(c, ROSE, .85 * bump(v, at, .07))
        return mix(c, DEEP, .38 * (1 - rib(u)) ** 2)
    ear = lambda s: moved(skin(lambda u, v: (s * (-.004 + .114 * (u if s > 0 else 1 - u)), .118 + .075 * v - .018 * u * s, .020 + .024 * (1 - v)), lambda u, v: mix(PEACH, ROSE, v), n_(8, 3), n_(5, 2), .020, lambda u, v: ROSE), T())
    return [skin(place, paint, ribs * n_(12, 4), n_(46, 7), .016, lambda u, v: CREAM, -1), ear(-1), ear(1)]


def whelk(turns=4.3):
    """Special: a twisted shell with knobs on its shoulder, lying on its side with the pink mouth to you."""
    grow = 1.92                                                          # how much bigger every turn is
    size = lambda t: grow ** (t - turns)
    def place(u, v):
        t = turns * u; s = size(t); a = 2 * pi * t; w = 2 * pi * v
        lip = max(0, (u - .955) / .045)                                  # the mouth opens like a trumpet
        knob = .050 * s * max(0, cos(2 * pi * 7 * t)) ** 2 * bump(((v - .16 + .5) % 1) - .5, 0, .11) * (1 - lip)
        r = (.082 + .030 * lip) * s + knob + (.0035 * s * cos(2 * pi * 9 * v) + .0030 * s * cos(2 * pi * 14 * t)) * (1 - lip) * n_(1, 0)
        out = .088 * s + r * cos(w); up = -.36 * s + r * (1.42 + .55 * max(0, -sin(w)) * (u ** 6)) * sin(w)
        return max(.0005, out) * cos(a), max(.0005, out) * sin(a), up
    def paint(u, v):
        t = turns * u; c = mix(CREAM, PEACH, .12 + .4 * sin(2 * pi * v + .6)); c = mix(c, ROSE, .75 * bump(((v - .16 + .5) % 1) - .5, 0, .07))
        c = mix(c, ROSE, .60 * max(0, cos(2 * pi * 7 * t)) ** 3)          # a stripe on every knob
        c = mix(c, DEEP, .55 * bump(((v - .42 + .5) % 1) - .5, 0, .07))    # the seam between two turns
        return mix(mix(ROSE, c, u * 3.2), CREAM, (u - .965) * 28)
    body = skin(place, paint, int(turns * n_(49, 14)), n_(36, 10), .010, lambda u, v: mix(DEEP, ROSE, (u - .80) * 6))
    return [body]


def clam(waves=5):
    """Rare: a wavy clam that stands open, with a pearl on its rose lining."""
    wave = lambda u: cos(2 * pi * waves * u - pi)
    def half(up):
        def place(u, v, rough=1):
            a = (u - .5) * 3.2; r = (.004 + .311 * v) * (1 - .06 * abs(2 * u - 1) ** 3) * (1 + .05 * v * wave(u))
            z = .110 * sin(pi * min(1, .90 * v ** .62)) ** .8 * (1 - .5 * abs(2 * u - 1) ** 3) + .026 * v ** 1.6 * wave(u) * up + ridge(v, 13, .0050) * rough
            return r * sin(a) * 1.18, -r * cos(a), z
        def paint(u, v):
            c = mix(PEACH, CREAM, v * 1.2)
            for at in (.34, .58, .80): c = mix(c, PEACH, .75 * bump(v, at, .05))
            return mix(c, ROSE, .5 * bump(v, 1, .07) + .22 * max(0, -wave(u) * up) * v)
        return skin(place, paint, waves * n_(14, 6), n_(42, 7), .018, lambda u, v: mix(mix(ROSE, PEACH, v * .55), PEARL, (v - .60) * 2.4), -1, lambda u, v: place(u, v, 0))
    low = moved(half(-1), T(0, .15, .122) @ S.Matrix.Diagonal((1, 1, -1, 1)))
    low = low[0], [f[::-1] for f in low[1]], low[2]
    top = moved(half(1), T(0, .15, .126, rx=-1.2))
    hinge = moved(ball(.040, (0, 0, 0), lambda z: ROSE, n_(20, 10), n_(12, 6)), T(0, .166, .126) @ S.Matrix.Diagonal((4.0, .7, 1.0, 1)))
    return [low, top, hinge, ball(.068, (0, -.02, .088), lambda z: mix(np.array((.80, .60, .58)), PEARL * 1.03, .55 + .6 * z), n_(32, 14), n_(20, 9))]


ALL = (fan, whelk, clam)
LIE = {'fan': T(rx=.10), 'whelk': T(rz=1.0) @ T(rx=pi / 2 - .10) @ T(rz=5.1), 'clam': T(rx=.04)}      # how each one lies on the beach
SIZE = {'fan': .72, 'whelk': .86, 'clam': .78}


def build(f, mat, fine=True):
    global FINE
    FINE = fine; name = f.__name__ + ('' if fine else '_far')
    V, F, C = [], [], []
    for v, q, c in f(): F += [tuple(i + len(V) for i in t) for t in q]; V += [tuple(LIE[f.__name__] @ S.Vector(p)) for p in v]; C += list(c)
    low = min(v[2] for v in V); mid = [(min(v[i] for v in V) + max(v[i] for v in V)) / 2 for i in (0, 1)]
    me = bpy.data.meshes.new(name); me.from_pydata([((x - mid[0]) * SIZE[f.__name__], (y - mid[1]) * SIZE[f.__name__], (z - low) * SIZE[f.__name__]) for x, y, z in V], [], F)
    col = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT')
    for i, c in enumerate(C): col.data[i].color = (*np.clip(c, 0, 1), 1)
    me.color_attributes.active_color = col; me.color_attributes.render_color_index = 0
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.00005); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    me.materials.append(mat); me.shade_smooth()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    return ob


def start():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    m = bpy.data.materials.new('shell'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .42
    a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Color'; nt.links.new(a.outputs[0], b.inputs['Base Color'])
    return m


def stage():
    S.stage(False)
    bpy.data.materials['ground'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*SAND, 1)


if __name__ == '__main__':
    out = os.path.join(S.ROOT, 'site', 'assets', 'shops')
    m = start()
    if '--sheet' in sys.argv:
        for i, f in enumerate(ALL): build(f, m).location.x = (i - 1) * .56
        stage(); S.shot(sys.argv[sys.argv.index('--sheet') + 1], (0, 0, .12), 180 if '--side' in sys.argv else -6, 32, 2.75, (1400, 640), 62)
    elif '--icons' in sys.argv:
        from PIL import Image
        for f in ALL:
            m = start(); o = build(f, m); stage(); S.shot('/tmp/icon.png', (0, 0, o.dimensions.z * .45), -10, 36, (.86, .80, 1.0)[ALL.index(f)], (288, 288), 60)
            Image.open('/tmp/icon.png').convert('RGB').resize((144, 144), Image.LANCZOS).save(os.path.join(out, f'shell_{f.__name__}.webp'), quality=84, method=6)
    else:
        for f, fine in [(f, fine) for f in ALL for fine in (True, False)]: o = build(f, m, fine); print(o.name, 'triangles', sum(len(p.vertices) - 2 for p in o.data.polygons), 'size', [round(d, 2) for d in o.dimensions])
        if '--export' in sys.argv:
            bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'shells.glb'), export_format='GLB', export_yup=True, export_image_format='NONE', export_vertex_color='ACTIVE', export_texcoords=False)
