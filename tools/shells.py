"""Sea shells for the beach: nine shapes. Names, collections and colours: site/shells.json (one shape can wear several colours).

Run: python3 tools/shells.py                           triangles
     python3 tools/shells.py --export                  writes site/assets/shells/<shape>.glb (fine) and far.glb (all shapes, light)
     python3 tools/shells.py --sheet /tmp/shells.png   the whole collection on sand (--side: the same from the other side; --only clam)
     python3 tools/shells.py --icons                   pictures for the lists: site/assets/shells/<kind>.webp

A shell is a curved skin with a thickness, worked out from a formula. Its points don't hold a colour but how much of each of five colours they
wear (main, warm, stripe, groove, pearl; the first is what is left over), so the game paints every kind from site/shells.json and no kind needs a model of its own.
Front is -y, they lie on height 0. Sizes are for being seen: 25 to 55 cm. A new shape is a function that returns a list of (points, faces, colours).
"""
import json
import os
import sys
from math import cos, exp, pi, sin

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
import shops as S
from shops import T

CREAM, PEACH, ROSE, DEEP, PEARL = np.eye(5)                               # shares of the five colours, not colours
SAND = (.60, .43, .25)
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


def fan(ribs=9, spread=2.55, high=.135, ears=True, rings=(3 / 7, 5 / 7)):
    """Common: a scallop with fat ribs, domed side up, two little ears at the hinge."""
    def rib(u): return .5 + .5 * cos(2 * pi * ribs * u - pi)             # 0 in a groove, 1 on a rib
    def place(u, v):
        a = (u - .5) * spread; r = (.004 + .366 * v) * (1 - .10 * abs(2 * u - 1) ** 3) * (1 + .055 * v * (rib(u) - .4))
        dome = high * sin(pi * min(1, .10 + .90 * v)) ** .75 * (1 - .55 * abs(2 * u - 1) ** 2.4)
        return r * sin(a), .17 - r * cos(a), .012 + dome + .024 * v ** .6 * (rib(u) - .3) * (1 - .35 * v) + ridge(v, 14, .0040) + (.0022 * cos(2 * pi * ribs * 3 * u) * v if FINE else 0)
    def paint(u, v):
        c = mix(mix(ROSE, PEACH, v * 4), CREAM, (v - .22) * 3)
        for at in rings: c = mix(c, ROSE, .85 * bump(v, at, .07))
        return mix(c, DEEP, .38 * (1 - rib(u)) ** 2)
    ear = lambda s: moved(skin(lambda u, v: (s * (-.004 + .114 * (u if s > 0 else 1 - u)), .118 + .075 * v - .018 * u * s, .020 + .024 * (1 - v)), lambda u, v: mix(PEACH, ROSE, v), n_(8, 3), n_(5, 2), .020, lambda u, v: ROSE), T())
    return [skin(place, paint, ribs * n_(12 if ribs < 12 else 8, 4 if ribs < 12 else 3), n_(46 if ribs < 12 else 40, 7), .016, lambda u, v: CREAM, -1), *([ear(-1), ear(1)] if ears else [])]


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
    return [low, top, hinge, ball(.068, (0, -.02, .088), lambda z: mix(mix(PEARL, ROSE, .25), PEARL, .55 + .6 * z), n_(32, 14), n_(20, 9))]


def cockle():
    """Common: a plump heart of a shell with many fine ribs."""
    return fan(15, 2.95, .215, False, (.40, .62, .82))


def limpet(ribs=8):
    """Common: a little hat with a wavy brim and a band."""
    def place(u, v):
        a = 2 * pi * u; r = .235 * (v * .94 + .06 * v ** 6) * (1 + .075 * v ** 2 * cos(ribs * a)) + .0005
        z = .190 * (1 - v ** 1.35) * (1 + .03 * cos(ribs * a) * v) + (.0035 * cos(3 * ribs * a) * v if FINE else 0) + ridge(v, 16, .0036)
        return r * cos(a) * 1.10, r * sin(a) + .030 * (1 - v), z + .012
    def paint(u, v):
        c = mix(CREAM, PEACH, .75 * max(0, cos(ribs * 2 * pi * u)) ** 2 * (1 - .5 * v)); c = mix(c, ROSE, bump(v, .66, .085)); c = mix(c, ROSE, 1 - v * 9)
        return mix(c, DEEP, .30 * max(0, -cos(ribs * 2 * pi * u)) ** 2 * v)
    return [skin(place, paint, ribs * n_(16, 4), n_(44, 7), .014, lambda u, v: PEARL, -1)]


def coil(turns, grow, tube, out, down, paint, knob=lambda t, v: 0, tall=1.0, flare=.0, fine=(44, 34), far=(12, 9), lining=None, rough=1.0):
    """A shell that winds round its axis z, growing by `grow` with every turn: tube, its distance from the axis and how far it climbs, all for the last turn."""
    def place(u, v):
        t = turns * u; s = grow ** (t - turns); a = 2 * pi * t; w = 2 * pi * v; lip = max(0, (u - .955) / .045)
        r = (tube + flare * lip) * s * (1 + knob(t, v) * (1 - lip)) + rough * (.0030 * s * cos(2 * pi * 12 * t) + .0025 * s * cos(2 * pi * 8 * v)) * (1 - lip) * n_(1, 0)
        d = max(.0005, out * s + r * cos(w))
        return d * cos(a), d * sin(a), down * s + r * tall * sin(w)
    return [skin(place, lambda u, v: paint(turns * u, v, u), int(turns * n_(fine[0], far[0])), n_(fine[1], far[1]), .009, lining or (lambda u, v: mix(DEEP, ROSE, (u - .80) * 6)))]


round_ = lambda v, at: ((v - at + .5) % 1) - .5                             # how far round the tube, -.5 to .5


def auger():
    """Special: a long twisted candle."""
    def paint(t, v, u):
        c = mix(CREAM, PEACH, .30 + .30 * sin(2 * pi * v)); c = mix(c, ROSE, .9 * bump(round_(v, .06), 0, .075))
        c = mix(c, DEEP, .6 * bump(round_(v, .36), 0, .07)); return mix(mix(ROSE, c, u * 5), PEARL, (u - .97) * 30)
    return coil(8.2, 1.34, .072, .062, -.62, paint, lambda t, v: .10 * cos(2 * pi * 9 * t) * bump(round_(v, .05), 0, .13), 1.15, .022, (30, 26), (9, 7))


def snail():
    """Special: a round snail with a sleepy spiral."""
    def paint(t, v, u):
        c = mix(CREAM, PEACH, .35 + .35 * cos(2 * pi * v)); c = mix(c, ROSE, .95 * bump(round_(v, .13), 0, .055)); c = mix(c, PEARL, .8 * bump(round_(v, .02), 0, .035))
        c = mix(c, ROSE, .30 * max(0, cos(2 * pi * 6 * t)) ** 4); return mix(mix(DEEP, c, u * 3.4), PEARL, (u - .965) * 28)
    return coil(3.6, 2.15, .150, .128, -.115, paint, tall=.98, flare=.018, rough=.6)


def cowrie():
    """Special: a glossy speckled egg, tipped over so that its toothed smile shows."""
    rnd = np.random.RandomState(5); dots = [(rnd.uniform(-.8, .8), rnd.uniform(-1.9, 1.9), rnd.uniform(.05, .13)) for _ in range(34)]
    def place(u, v):
        x = -cos(pi * u); w = 2 * pi * v; r = max(0, 1 - abs(x) ** 2.3) ** .5 * (1 + .10 * x)
        slit = bump(round_(v, 0), 0, .040) * min(1, (1 - abs(x)) * 4)
        teeth = .06 * cos(2 * pi * 15 * u) * bump(abs(round_(v, 0)), .060, .035) * min(1, (1 - abs(x)) * 4) if FINE else 0
        k = 1 - .55 * slit + teeth
        return .215 * x, .140 * r * sin(w) * (1 - .15 * slit), -.118 * r * cos(w) * k * (1 if cos(w) < 0 else .82)
    def paint(u, v):
        x = -cos(pi * u); w = 2 * pi * round_(v, .5); c = mix(CREAM, PEACH, .75 * max(0, cos(w)) + .3 * abs(x) ** 4)
        for a, b, size in dots: c = mix(c, ROSE, .95 * min(1, 1.6 * bump(((x - a) ** 2 + ((w - b) * .62) ** 2) ** .5, 0, size)))
        c = mix(c, PEARL, 1.25 * bump(round_(v, 0), 0, .15)); return mix(c, DEEP, .95 * bump(round_(v, 0), 0, .020) * min(1, (1 - abs(x)) * 5))
    return [skin(place, paint, n_(110, 22), n_(60, 16), .004, lambda u, v: DEEP, -1)]


def nautilus(turns=2.7, grow=2.75):
    """Rare: a big flat spiral standing on its edge, with flames on its back like a painted ship."""
    def paint(t, v, u):
        back = max(0, cos(2 * pi * v)); flame = .5 + .5 * cos(2 * pi * (7 * t + .16 * sin(4 * pi * v)))
        c = mix(CREAM, PEACH, .25 * back); c = mix(c, ROSE, 1.5 * max(0, flame - .45) * (.25 + back) * min(1, (1 - u) * 18)); c = mix(c, PEACH, .7 * bump(flame, .45, .10) * (.3 + back) * min(1, (1 - u) * 18))
        c = mix(c, DEEP, .5 * bump(round_(v, .5), 0, .10)); return mix(mix(ROSE, c, u * 2.4), PEARL, (u - .93) * 14)
    def place(u, v):
        t = turns * u; s = grow ** (t - turns); a = 2 * pi * t; w = 2 * pi * v; lip = max(0, (u - .93) / .07)
        r = .158 * s * (1 + .05 * lip) + (.0035 * s * cos(2 * pi * 16 * t) * max(0, cos(w)) * (1 - lip) if FINE else 0)
        d = max(.0005, .150 * s + r * cos(w)); return d * cos(a), d * sin(a), r * .92 * sin(w)
    return [skin(place, lambda u, v: paint(turns * u, v, u), int(turns * n_(60, 16)), n_(40, 11), .009, lambda u, v: mix(mix(DEEP, ROSE, (u - .55) * 3), PEARL, (u - .86) * 8))]


ALL = (fan, cockle, limpet, whelk, auger, snail, cowrie, clam, nautilus)
UP = T(rx=pi / 2)
LIE = {'fan': T(rx=.10), 'cockle': T(rx=.12), 'limpet': T(rx=.10), 'whelk': T(rz=1.0) @ T(rx=pi / 2 - .10) @ T(rz=5.1), 'auger': T(rz=.95) @ T(rx=pi / 2 + .06) @ T(rz=4.6),
       'snail': T(rx=.55) @ T(rz=2.6), 'cowrie': T(rz=.25) @ T(rx=1.95) @ T(rx=pi), 'clam': T(rx=.04), 'nautilus': T(rz=.35) @ T(rx=-.16) @ UP @ T(rz=2.3)}      # how each one lies on the beach
SIZE = {'fan': .72, 'cockle': .62, 'limpet': .72, 'whelk': .86, 'auger': .80, 'snail': .80, 'cowrie': .86, 'clam': .78, 'nautilus': .82}
BOOK = json.load(open(os.path.join(S.ROOT, 'site', 'shells.json')))['kinds']


def build(f, mat, fine=True, colors=None):
    """colors: painted for a picture; without, the points keep the shares for the game (warm, stripe, groove, pearl in r, g, b, a)."""
    global FINE
    FINE = fine; name = f.__name__ + ('' if fine else '_far')
    V, F, C = [], [], []
    for v, q, c in f(): F += [tuple(i + len(V) for i in t) for t in q]; V += [tuple(LIE[f.__name__] @ S.Vector(p)) for p in v]; C += list(c)
    low = min(v[2] for v in V); mid = [(min(v[i] for v in V) + max(v[i] for v in V)) / 2 for i in (0, 1)]
    me = bpy.data.meshes.new(name); me.from_pydata([((x - mid[0]) * SIZE[f.__name__], (y - mid[1]) * SIZE[f.__name__], (z - low) * SIZE[f.__name__]) for x, y, z in V], [], F)
    col = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT')
    C = np.clip(np.array(C), 0, 1); C /= C.sum(axis=1, keepdims=True)
    C = np.hstack([C @ np.array(colors), np.ones((len(C), 1))]) if colors else C[:, 1:]
    col.data.foreach_set('color', C.astype(np.float32).ravel())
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


def export(path):
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', export_yup=True, export_image_format='NONE', export_vertex_color='ACTIVE', export_texcoords=False)


if __name__ == '__main__':
    out = os.path.join(S.ROOT, 'site', 'assets', 'shells'); os.makedirs(out, exist_ok=True)
    only = sys.argv[sys.argv.index('--only') + 1].split(',') if '--only' in sys.argv else list(BOOK) + [f.__name__ for f in ALL]
    book = [(k, d) for k, d in BOOK.items() if k in only]; shape = {f.__name__: f for f in ALL}
    m = start()
    if '--sheet' in sys.argv:
        cols = min(5, len(book)); rows = -(-len(book) // 5); back = '--side' in sys.argv
        for i, (k, d) in enumerate(book): build(shape[d['shape']], m, '--far' not in sys.argv, d['colors']).location = ((i % 5 - (cols - 1) / 2) * .58 * (-1 if back else 1), -(i // 5 - (rows - 1) / 2) * .60 * (-1 if back else 1), 0)
        stage(); bpy.context.scene.cycles.samples = 14
        S.shot(sys.argv[sys.argv.index('--sheet') + 1], (0, 0, .10), 180 if back else 0, 42, 1.9 + max(cols * .74, rows * 1.15), (1300, 1000) if rows > 1 else (1300, 520), 62)
    elif '--icons' in sys.argv:
        from PIL import Image
        for k, d in book:
            m = start(); o = build(shape[d['shape']], m, True, d['colors']); stage(); bpy.context.scene.cycles.samples = 14
            bpy.context.scene.render.film_transparent = True; bpy.data.objects['Plane'].is_shadow_catcher = True          # see-through, so the page can show a missing one as a silhouette
            S.shot(f'/tmp/icon_{k}.png', (0, 0, o.dimensions.z * .42), -10, 36, .30 + 1.46 * max(o.dimensions.x, o.dimensions.z * 1.2, o.dimensions.y), (240, 240), 60)
            Image.open(f'/tmp/icon_{k}.png').convert('RGBA').resize((144, 144), Image.LANCZOS).save(os.path.join(out, f'{k}.webp'), quality=84, method=6)
    else:
        for f in ALL:
            if f.__name__ not in only: continue
            m = start(); o = build(f, m); print(o.name, 'triangles', sum(len(p.vertices) - 2 for p in o.data.polygons), 'size', [round(d, 2) for d in o.dimensions])
            if '--export' in sys.argv: export(os.path.join(out, f.__name__ + '.glb'))
        m = start()
        for f in ALL: o = build(f, m, False); print(o.name, 'triangles', sum(len(p.vertices) - 2 for p in o.data.polygons))
        if '--export' in sys.argv: export(os.path.join(out, 'far.glb'))
