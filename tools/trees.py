"""Trees in the locked style (style/SHOPS_STYLE.md), made in Blender: one oak so far.

A tree is two surfaces: bark (sculpted and baked like the shop wood, 'bark' in tools/shop_textures.py) and leaves.
The leaves are modelled one by one on a twig, rendered flat into a small atlas of four twigs, and the crown
carries a few hundred of those twigs around soft clumps. Normals point out of the crown, so it is lit as one soft volume.

  python3 tools/shop_textures.py --only bark     bark maps
  python3 tools/trees.py --leaves                 twig atlas -> site/assets/trees/leaves_oak.webp
  python3 tools/trees.py --export                 model -> site/assets/trees/oak.glb, prints triangles

Vertex colours carry numbers, not colour. Bark: R shade, G moss. Leaves: R shade, G height (sunlit top), B one random
number per twig. Colours live in site/trees.js. Needs: bpy, numpy, scipy, pillow.
"""
import argparse
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'site', 'assets', 'trees')


def lin(hexa):
    c = np.array([int(hexa[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


# ------------------------------------------------------------------ the twigs
def oak_leaf(n=26):
    """Half width of an oak leaf along its length 0..1: round lobes, widest past the middle."""
    t = np.linspace(0, 1, n)
    body = np.sin(np.pi * np.clip(t, 0, 1) ** 1.35) ** .75 * .30
    lobes = 1 - .30 * (.5 + .5 * np.cos(t * 2 * np.pi * 3.5 + .4)) * np.sin(np.pi * t)
    return t, body * lobes + .012 * (t < .1)


def twig(rng, verts, faces, cols, ox, oy, count=30):
    """One twig seen from above, inside a 1 x 1 cell: outer leaves first, small bright ones on top."""
    t, w = oak_leaf()
    dark, mid, light, vein = lin('4a7029'), lin('77a03a'), lin('a9c553'), lin('c9d977')
    for k in range(count):
        f = k / (count - 1)                                        # 0 outer and low, 1 centre and high
        a = k * 2.39996 + rng.uniform(-.35, .35)
        length = (.25 - .06 * f) * rng.uniform(.88, 1.12)
        start = .30 * (1 - f) ** .8 * rng.uniform(.75, 1.02) - .075
        x0, y0 = math.cos(a) * start, math.sin(a) * start
        turn = a + rng.uniform(-.5, .5)
        dx, dy = math.cos(turn), math.sin(turn)
        bend = rng.uniform(-.25, .25)
        tone = np.clip(.12 + .62 * f + rng.uniform(-.16, .16), 0, 1)
        base = mid * (1 - tone) + light * tone if tone > .4 else dark * (1 - tone / .4) + mid * tone / .4
        z = .02 + f * .2
        i0 = len(verts)
        for ti, wi in zip(t, w):
            for s, side in ((-1, .80), (-.13, .93), (0, 0), (.13, 1.06), (1, 1.10)):       # one half of a leaf catches more light
                l, c = ti * length, s * wi * length + bend * ti * ti * length
                verts.append((ox + x0 + dx * l - dy * c, oy + y0 + dy * l + dx * c, z + .01 * (1 - abs(s))))
                shade = (.62 + .45 * ti)                            # dark where leaves meet, light at the tip
                cols.append(base * shade * side if side else vein * (.45 + .4 * tone) * shade)
        for i in range(len(t) - 1):
            for j in range(4):
                p = i0 + i * 5 + j
                faces.append((p, p + 1, p + 6, p + 5))


def make_leaves(size=1024):
    from PIL import Image
    from scipy.ndimage import gaussian_filter
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rng = np.random.default_rng(31)
    V, F, C = [], [], []
    for i in range(4):
        twig(rng, V, F, C, i % 2 - .5, i // 2 - .5)
    me = bpy.data.meshes.new('twigs'); me.from_pydata(V, [], F)
    me.attributes.new('paint', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.c_[np.array(C), np.ones(len(C))].ravel().astype(np.float32))
    ob = bpy.data.objects.new('twigs', me); bpy.context.collection.objects.link(ob)
    m = bpy.data.materials.new('leaf'); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'paint'
    ao = nt.nodes.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = .10; ao.samples = 16
    ramp = nt.nodes.new('ShaderNodeMapRange'); ramp.inputs[3].default_value = .42
    mul = nt.nodes.new('ShaderNodeVectorMath'); mul.operation = 'SCALE'
    em = nt.nodes.new('ShaderNodeEmission'); out = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(ao.outputs['AO'], ramp.inputs[0]); nt.links.new(at.outputs['Color'], mul.inputs[0]); nt.links.new(ramp.outputs[0], mul.inputs['Scale'])
    nt.links.new(mul.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], out.inputs[0])
    me.materials.append(m)
    cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = 2
    co = bpy.data.objects.new('c', cam); co.location.z = 5; bpy.context.collection.objects.link(co)
    sc = bpy.context.scene; sc.camera = co
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = False
    sc.render.film_transparent = True; sc.view_settings.view_transform = 'Standard'
    sc.render.resolution_x = sc.render.resolution_y = size
    sc.render.image_settings.color_mode = 'RGBA'
    raw = '/tmp/twigs.png'; sc.render.filepath = raw
    bpy.ops.render.render(write_still=True)
    im = Image.open(raw).convert('RGBA')
    rgb, a = np.asarray(im)[..., :3].astype(np.float32), np.asarray(im)[..., 3]
    rgb, have = rgb.copy(), (a > 200).astype(np.float32)           # grow the leaf colour under the clear parts: no dark rim from far away
    for r in (2, 4, 8, 16, 32, 64):
        k = gaussian_filter(have, r, truncate=3)
        c = np.stack([gaussian_filter(rgb[..., i] * have, r, truncate=3) for i in range(3)], -1) / np.maximum(k, 1e-4)[..., None]
        todo = (have < .5) & (k > .02)
        rgb[todo], have[todo] = c[todo], 1
    rgb[have < .5] = lin('5d8432') ** (1 / 2.2) * 255
    os.makedirs(OUT, exist_ok=True)
    Image.fromarray(np.dstack([np.clip(rgb, 0, 255).astype(np.uint8), a])).save(os.path.join(OUT, 'leaves_oak.webp'), quality=84, method=6, exact=True)


# ------------------------------------------------------------------ the tree
class Tree:
    def __init__(self, seed):
        self.rng = np.random.default_rng(seed)
        self.parts = {k: dict(v=[], f=[], uv=[], c=[], n=[]) for k in ('bark', 'leaf', 'stump', 'cut')}
        self.clumps = []

    def tube(self, path, sides, part='bark', roots=0.0, turns=2, cap=False):
        """A bent, tapering limb. path: [(point, radius)]. roots: how far the foot spreads into toes."""
        P = self.parts[part]
        pts = [Vector(p) for p, _ in path]
        along = 0.0
        side = Vector((1, 0, 0))
        i0 = len(P['v'])
        phase = self.rng.uniform(0, 6)
        for i, (p, r) in enumerate(zip(pts, (r for _, r in path))):
            d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            side = (side - d * side.dot(d)).normalized(); up = d.cross(side)
            if i: along += (p - pts[i - 1]).length
            for j in range(sides + 1):
                a = 2 * math.pi * j / sides
                k = 1 + .07 * math.sin(3 * a + phase + i)
                if roots:
                    low = math.exp(-max(p.z, 0) / .34)
                    k += roots * low * (.35 + .95 * max(0, math.cos(2.5 * a + phase)) ** 1.5 + .25 * math.sin(a + 1))
                q = p + (side * math.cos(a) + up * math.sin(a)) * (r * k)
                P['v'].append(q); P['uv'].append((turns * j / sides, along * .62)); P['n'].append(None)
                P['c'].append([1, 0, 0])
        for i in range(len(pts) - 1):
            for j in range(sides):
                a = i0 + i * (sides + 1) + j
                P['f'].append((a, a + 1, a + sides + 2, a + sides + 1))

    def limb(self, a, b, r0, r1, sag=.25, sides=6, rings=4):
        a, b = Vector(a), Vector(b)
        path = []
        for i in range(rings):
            t = i / (rings - 1)
            p = a.lerp(b, t); p.z -= math.sin(math.pi * t) * sag * (b - a).length * .5
            if 0 < t < 1: p += Vector(self.rng.uniform(-.07, .07, 3))
            path.append((p, r0 + (r1 - r0) * t ** .8))
        path.insert(0, (a - (path[1][0] - a) * .12, .01))              # closed at the start, inside the wood it grows from
        self.tube(path, sides, turns=1)
        return [p for p, _ in path[1:]]

    def roots(self, part='bark'):
        """Six roots that leave the trunk high, bend over and dive into the grass."""
        rng = np.random.default_rng(23)
        for i in range(6):
            a = i * math.tau / 6 + rng.uniform(-.28, .28); reach = rng.uniform(.95, 1.45); turn = rng.uniform(-.35, .35)
            at = lambda d, k, z: (math.cos(a + turn * k) * d, math.sin(a + turn * k) * d, z)
            self.tube([(at(.22, 0, .22 if part == 'stump' else .72), .16), (at(.42, .1, .20 if part == 'stump' else .34), .19), (at(.68, .5, .12), .16), (at(reach * .85, .9, .02), .11), (at(reach * 1.15, 1.2, -.14), .05)], 6, part, turns=1)

    def crown(self, clumps, size=1.55, density=5.2):
        """Twigs around every clump, none inside another clump, few underneath; a small dark heart closes the middle."""
        P, rng = self.parts['leaf'], self.rng
        mid = sum((Vector(c[:3]) * c[3] for c in clumps), Vector()) / sum(c[3] for c in clumps)
        lo, hi = min(c[2] - c[3] for c in clumps), max(c[2] + c[3] * .8 for c in clumps)
        for cx, cy, cz, r in clumps:
            c = Vector((cx, cy, cz)); n = int(density * r * r * math.pi)
            heart = len(P['v'])
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1); ico = bpy.context.object
            for v in ico.data.vertices:
                d = v.co.normalized(); q = c + Vector((d.x, d.y, d.z * .75)) * r * .50 * rng.uniform(.85, 1.15)
                P['v'].append(q); P['uv'].append((.25 + d.x * .05, .25 + d.y * .05)); P['n'].append(d); P['c'].append([.55, .1, .5])
            P['f'] += [tuple(heart + i for i in f.vertices) for f in ico.data.polygons]
            bpy.data.objects.remove(ico)
            for i in range(n):
                z = 1 - 2 * (i + .5) / n; a = i * 2.39996 + rng.uniform(-.3, .3); s = math.sqrt(max(0, 1 - z * z))
                d = Vector((s * math.cos(a), s * math.sin(a), z))
                if z < -.45 and rng.random() < .6: continue
                p = c + Vector((d.x, d.y, d.z * .8)) * r * rng.uniform(.68, 1.10)
                if any((p - Vector(o[:3])).length < o[3] * .66 for o in clumps if o[3] != r or o[0] != cx): continue
                face = (d + Vector(rng.uniform(-.8, .8, 3)) + Vector((0, 0, .35))).normalized()
                t = face.cross(Vector((0, 0, 1)) if abs(face.z) < .95 else Vector((1, 0, 0))).normalized()
                spin = rng.uniform(0, 2 * math.pi)
                u = t * math.cos(spin) + face.cross(t) * math.sin(spin); w = face.cross(u)
                h = size * rng.uniform(.80, 1.15) / 2
                cell = int(rng.integers(4)); ox, oy = (cell % 2) / 2, (cell // 2) / 2
                k = len(P['v']); hue = rng.random()
                for x, y, up in ((-1, -1, -.30), (1, -1, -.30), (1, 1, -.30), (-1, 1, -.30), (0, 0, .10)):       # a shallow dome, not a flat card
                    q = p + (u * x + w * y + face * up) * h
                    P['v'].append(q); P['uv'].append((ox + .25 + x * .245, oy + .25 + y * .245))
                    P['n'].append(((q - c).normalized() * .65 + (q - mid).normalized() * .35 + Vector((0, 0, .15))).normalized())
                    P['c'].append([1, (.5 * (q.z - cz) / r / .8 + .5) * .5 + (q.z - lo) / (hi - lo) * .5, hue])
                P['f'] += [(k + i, k + (i + 1) % 4, k + 4) for i in range(4)]
        self.clumps += clumps

    def shade(self):
        """How much sky each point sees, past the clumps."""
        V, F = [], []
        for x, y, z, r in self.clumps:
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r * .82, location=(x, y, z)); o = bpy.context.object
            i0 = len(V); V += [Vector((v.co.x + x, v.co.y + y, v.co.z * .8 + z)) for v in o.data.vertices]; F += [tuple(i0 + i for i in f.vertices) for f in o.data.polygons]
            bpy.data.objects.remove(o)
        bvh = BVHTree.FromPolygons(V, F)
        n = 48
        dirs = [Vector((math.sqrt(1 - ((i + .5) / n) ** 2) * math.cos(i * 2.39996), math.sqrt(1 - ((i + .5) / n) ** 2) * math.sin(i * 2.39996), (i + .5) / n)) for i in range(n)]
        for name, P in self.parts.items():
            for i, q in enumerate(P['v']):
                q = Vector(q)
                k = 0
                for d in dirs:
                    hit = bvh.ray_cast(q + d * .05, d, 6)
                    k += 1 if hit[0] is None else min(1, hit[3] / 6)
                k /= n
                if name == 'leaf': P['c'][i][0] = P['c'][i][0] * (.35 + .65 * min(1, k * 1.5))
                else: P['c'][i][0] = (.45 + .55 * min(1, k * 1.5)) * (.62 + .38 * min(1, max(0, q.z) / .35))   # and darker where it meets the ground
                if name in ('bark', 'stump'):
                    P['c'][i][1] = max(0, 1 - max(0, q.z) / 1.5) ** 1.3 * (.55 + .45 * math.sin(math.atan2(q.y, q.x) - .6))

    def build(self, name):
        root = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(root)
        total = 0
        for part, P in self.parts.items():
            if not P['v']: continue
            me = bpy.data.meshes.new(part); me.from_pydata([tuple(v) for v in P['v']], [], P['f']); me.update()
            uv = me.uv_layers.new(name='uv')
            loops = np.zeros(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', loops)
            uv.data.foreach_set('uv', np.array(P['uv'], np.float32)[loops].ravel())
            col = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT')
            col.data.foreach_set('color', np.c_[np.array(P['c'], np.float32), np.ones(len(P['c']), np.float32)].ravel())
            me.polygons.foreach_set('use_smooth', np.full(len(me.polygons), part != 'cut'))
            if part in ('bark', 'stump'):                            # the seam of each limb is one line of doubled points: same normal on both
                at = {}
                for i, v in enumerate(me.vertices): at.setdefault(tuple(round(x, 4) for x in v.co), []).append(i)
                N = [v.normal.copy() for v in me.vertices]
                for g in at.values():
                    s = sum((N[i] for i in g), Vector()).normalized()
                    for i in g: N[i] = s
                me.normals_split_custom_set_from_vertices(N)
            if part == 'leaf': me.normals_split_custom_set_from_vertices(P['n'])
            m = bpy.data.materials.get(part) or bpy.data.materials.new(part)
            me.materials.append(m)
            o = bpy.data.objects.new(f'{name}_{part}', me); o.parent = root; bpy.context.collection.objects.link(o)
            tris = sum(len(f) - 2 for f in P['f'])
            print(f'{name} {part}: {tris} triangles, {len(P["v"])} points')
            total += tris if part in ('bark', 'leaf') else 0
        print(f'{name}: {total} triangles standing')


def oak():
    """A big old oak: a stout bent trunk on spreading roots, five heavy limbs, a wide crown of separate clumps."""
    t = Tree(7)
    trunk = [((0, 0, -.35), .50), ((0, 0, .0), .49), ((.01, 0, .18), .46), ((.03, .01, .5), .42), ((.10, .02, 1.2), .37), ((.16, .0, 1.9), .35), ((.12, -.04, 2.6), .35), ((.10, -.05, 3.1), .24), ((.09, -.05, 3.35), .01)]
    t.tube(trunk, 12, roots=.55)
    t.roots()
    clumps = [(-2.75, .45, 4.45, 1.40), (2.70, -.60, 4.85, 1.45), (.75, 2.45, 4.75, 1.35), (-.75, -2.35, 4.60, 1.30),
              (-1.75, .95, 6.20, 1.50), (1.75, .65, 6.40, 1.50), (.10, -1.60, 6.30, 1.45), (.0, .35, 7.15, 1.45), (3.75, 1.35, 3.85, .80)]
    fork = (.13, -.03, 2.30)
    for c, r in ((clumps[0], .20), (clumps[1], .22), (clumps[2], .18), (clumps[3], .17), (clumps[7], .19)):
        end = Vector(c[:3]) - Vector((0, 0, c[3] * .25))
        way = t.limb(fork, end, r, .07, sag=.22 if c is not clumps[7] else 0)
        if c is clumps[1]: t.limb(way[2], (3.65, 1.3, 3.65), .10, .04, sag=.05, sides=5)       # one low branch reaches out
        t.limb(way[2], end + Vector((c[1] * .25, -c[0] * .25 + .3, .7)), .09, .03, sag=.1, sides=5, rings=3)
    t.crown(clumps)
    # what stays after chopping: the same foot, cut at knee height, pale wood with rings
    keep = t.rng; t.rng = np.random.default_rng(7)
    top = .46
    t.tube([((0, 0, -.35), .50), ((0, 0, .0), .49), ((.01, 0, .18), .46), ((.03, .01, top), .42)], 12, 'stump', roots=.55)
    rim = [Vector(v) for v in t.parts['stump']['v'][-13:-1]]; t.roots('stump')
    t.rng = keep
    S, K = t.parts['stump'], t.parts['cut']
    mid = sum(rim, Vector()) / 12
    rings = [(1, .30), (.86, .42), (.84, 1), (.60, .95), (.58, .72), (.55, 1), (.30, .92), (.28, .70), (.25, .95)]
    for k, tone in rings:
        for q in rim: K['v'].append(mid + (q - mid) * k + Vector((0, 0, .012 if k < 1 else 0))); K['uv'].append((0, 0)); K['c'].append([1, tone, 0])
    K['v'].append(mid + Vector((0, 0, .012))); K['uv'].append((0, 0)); K['c'].append([1, .8, 0])
    for i in range(len(rings) - 1): K['f'] += [(i * 12 + j, i * 12 + (j + 1) % 12, i * 12 + 12 + (j + 1) % 12, i * 12 + 12 + j) for j in range(12)]
    last = (len(rings) - 1) * 12
    K['f'] += [(last + j, last + (j + 1) % 12, last + 12) for j in range(12)]
    t.shade()
    return t


BUILD = {'oak': oak}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--leaves', action='store_true')
    ap.add_argument('--export', action='store_true')
    ap.add_argument('--blend', help='also save a .blend with the tree and its materials')
    a = ap.parse_args(sys.argv[1:])
    if a.leaves: make_leaves()
    if a.export or a.blend:
        os.makedirs(OUT, exist_ok=True)
        for name, make in BUILD.items():
            bpy.ops.wm.read_factory_settings(use_empty=True)
            make().build(name)
            if a.export:
                bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, name + '.glb'), export_format='GLB', export_vertex_color='ACTIVE', export_all_vertex_colors=False,
                                          export_materials='EXPORT', export_yup=True, export_animations=False)
                print(name, os.path.getsize(os.path.join(OUT, name + '.glb')) // 1024, 'KB')
