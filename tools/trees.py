"""Trees in the locked style (style/SHOPS_STYLE.md), made in Blender: two oaks, a birch, a pine, an apple tree
the giant lantern tree (one on the whole island) and three wild bushes with the trees' leaves.

A tree is two surfaces: bark (sculpted and baked like the shop wood, 'bark' in tools/shop_textures.py) and leaves.
The leaves are modelled one by one on a twig, rendered flat into a small atlas of four twigs, and the crown
carries a few hundred of those twigs around soft clumps. Normals point out of the crown, so it is lit as one soft volume.

  python3 tools/shop_textures.py --only bark,birch     bark maps
  python3 tools/trees.py --leaves                 twig atlases -> site/assets/trees/leaves_<kind>.webp
  python3 tools/trees.py --export                 models -> site/assets/trees/<name>.glb, prints triangles
  Add --only birch,pine to do just those.

Vertex colours carry numbers, not colour. Bark: R shade, G moss. Leaves: R shade, G height (sunlit top), B one random
number per twig. The giant has a fourth number: how much light of its own lanterns arrives there. Colours live in site/trees.js. Needs: bpy, numpy, scipy, pillow.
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


def birch_leaf(n=14):
    """A small pointed leaf, widest near the stalk, with a few saw teeth."""
    t = np.linspace(0, 1, n)
    return t, .36 * np.sin(np.pi * t ** .62) ** .9 * (1 - .10 * (np.arange(n) % 2)) + .012 * (t < .1)


def apple_leaf(n=14):
    t = np.linspace(0, 1, n)
    return t, .27 * np.sin(np.pi * t ** .9) ** .8 + .012 * (t < .1)


# dark, mid, light, vein: leaf colours, sRGB. length: a leaf, as part of the twig. fruit: apples on two of the four twigs
LEAVES = {
    'oak': dict(shape=oak_leaf, count=30, length=.25, colours=('4a7029', '77a03a', 'a9c553', 'c9d977'), seed=31),
    'birch': dict(shape=birch_leaf, count=46, length=.19, colours=('5b8030', '8fb040', 'c3d05c', 'dde58c'), seed=32),
    'apple': dict(shape=apple_leaf, count=36, length=.22, colours=('3f6b33', '659443', '95bb58', 'bcd17f'), seed=33, fruit=5),
    'pine': dict(colours=('2f5a3c', '4a7f4a', '7ca65c', '7a5638'), seed=34),
    # spring: the apple twigs in blossom, a few young leaves behind the flowers (site/trees.js mixes them in twig by twig)
    'blossom': dict(shape=apple_leaf, count=15, length=.19, colours=('6f9a45', '93bb55', 'b9d572', 'd3e39a'), seed=35, flowers=30),
}


def bough(rng, verts, faces, cols, ox, oy, colours):
    """One pine bough: the stalk at the bottom of the cell, side shoots with thick soft needles, shorter to the tip."""
    dark, mid, light, wood = (lin(c) for c in colours)
    def blade(x, y, a, l, w, base, z):
        i = len(verts); dx, dy = math.cos(a), math.sin(a)
        for u, v, k in ((0, -.5, .55), (0, .5, .7), (.6, .45, .95), (1, 0, 1.15), (.6, -.45, .85)):
            verts.append((ox + x + dx * u * l - dy * v * w, oy + y + dy * u * l + dx * v * w, z)); cols.append(base * k)
        faces.append(tuple(range(i, i + 5)))
    def shoot(x, y, a, l, z, tone):
        n = max(4, int(l / .016))
        for i in range(n):
            t = i / (n - 1)
            for side in (-1, 1):
                tn = np.clip(tone + .45 * t + rng.uniform(-.12, .12), 0, 1)
                base = dark * (1 - 2 * tn) + mid * 2 * tn if tn < .5 else mid * (2 - 2 * tn) + light * (2 * tn - 1)
                blade(x + math.cos(a) * l * t * .9, y + math.sin(a) * l * t * .9, a + side * (.75 - .45 * t) + rng.uniform(-.1, .1), .084 * (1 - .25 * t), .022, base, z + .001 * i)
    blade(0, -.49, math.pi / 2, .75, .024, wood * .8, .0)
    pairs = 12
    for k in range(pairs):
        t = k / (pairs - 1)
        for side in (-1, 1):
            y = -.44 + .74 * t + rng.uniform(-.015, .015)
            shoot(0, y, math.pi / 2 + side * (1.02 - .35 * t + rng.uniform(-.08, .08)), (.40 * math.sin(math.pi * (.22 + .66 * t)) ** .9 + .03) * rng.uniform(.88, 1.04), .02 + .012 * k, .10 + .15 * rng.random())
    shoot(0, -.38, math.pi / 2, .80, .16, .25)


def apples(rng, verts, faces, cols, ox, oy, count):
    """Red apples between the leaves, lit from the upper left, with a small shine."""
    deep, red, gold, shine = lin('8e2320'), lin('cf3f2c'), lin('eba044'), lin('ffe3bd')
    for k in range(count):
        a = k * 2.4 + rng.uniform(-.4, .4); d = rng.uniform(.10, .27); R = rng.uniform(.048, .058)
        i = len(verts); x, y = ox + math.cos(a) * d, oy + math.sin(a) * d
        verts.append((x - R * .3, y + R * .35, .5)); cols.append(shine)
        for ring, c1, c2 in ((.30, red, gold), (.8, red, red), (1, deep, red)):
            for j in range(16):
                b = j * math.tau / 16; lit = .5 + .5 * math.cos(b - 2.2)
                verts.append((x - R * .3 * (1 - ring) + math.cos(b) * R * ring, y + R * .35 * (1 - ring) + math.sin(b) * R * ring, .5 - .02 * ring))
                cols.append(c1 * (1 - lit) + c2 * lit)
        faces += [(i, i + 1 + j, i + 1 + (j + 1) % 16) for j in range(16)]
        faces += [(i + 1 + q * 16 + j, i + 17 + q * 16 + j, i + 17 + q * 16 + (j + 1) % 16, i + 1 + q * 16 + (j + 1) % 16) for q in range(2) for j in range(16)]


def blossoms(rng, verts, faces, cols, ox, oy, count):
    """Apple blossom: five round petals, white with a pink edge, a yellow heart, and pink buds between them."""
    white, blush, pink, bud, heart = lin('fff8f4'), lin('fbdde4'), lin('f2a9bf'), lin('e0708f'), lin('e9b83c')
    for k in range(count):
        f = k / (count - 1); a = k * 2.39996 + rng.uniform(-.3, .3); d = .37 * (1 - f) ** .55 * rng.uniform(.86, 1.05)      # the last ones lie on top, in the middle
        x, y, z = ox + math.cos(a) * d, oy + math.sin(a) * d, .30 + .25 * f
        if k % 6 == 1:                                             # a bud, still closed
            i = len(verts); r = rng.uniform(.026, .034)
            verts.append((x, y, z + .02)); cols.append(pink)
            for j in range(10): b = j * math.tau / 10; verts.append((x + math.cos(b) * r, y + math.sin(b) * r * 1.2, z)); cols.append(bud)
            faces += [(i, i + 1 + j, i + 1 + (j + 1) % 10) for j in range(10)]
            continue
        R, turn, squash, lean = rng.uniform(.078, .100), rng.uniform(0, 6.28), rng.uniform(.74, 1), rng.uniform(0, 3.14)      # some look to the side
        def put(u, v, up, c):
            p, q = u * math.cos(lean) + v * math.sin(lean), (v * math.cos(lean) - u * math.sin(lean)) * squash
            verts.append((x + p * math.cos(lean) - q * math.sin(lean), y + p * math.sin(lean) + q * math.cos(lean), z + up)); cols.append(c)
        tone = rng.uniform(0, .55)
        for j in range(5):
            b = turn + j * math.tau / 5; i = len(verts); cb, sb = math.cos(b), math.sin(b); lit = 1 - .10 * (.5 - .5 * math.cos(b - 2.2)); up = .004 * (j % 2)
            put(cb * R * .10, sb * R * .10, up, blush * .90)
            rim = [(.42, -.26), (.76, -.40), (1.0, -.24), (.94, 0), (1.0, .24), (.76, .40), (.42, .26)]                       # a small notch at the tip
            for l, w in rim:
                put((cb * l - sb * w) * R, (sb * l + cb * w) * R, up + .002, ((white * (1 - tone) + blush * tone) * (1.35 - l) + pink * tone * (l - .35) + white * (1 - tone) * (l - .35)) * lit)
            faces.extend((i, i + 1 + q, i + 2 + q) for q in range(len(rim) - 1))
        i = len(verts); put(0, 0, .02, heart * 1.1)
        for j in range(8): b = j * math.tau / 8; put(math.cos(b) * R * .20, math.sin(b) * R * .20, .014, heart * .85)
        faces += [(i, i + 1 + j, i + 1 + (j + 1) % 8) for j in range(8)]


def twig(rng, verts, faces, cols, ox, oy, shape, count, length, colours, **_):
    """One twig seen from above, inside a 1 x 1 cell: outer leaves first, small bright ones on top."""
    t, w = shape()
    dark, mid, light, vein = (lin(c) for c in colours)
    size = length
    for k in range(count):
        f = k / (count - 1)                                        # 0 outer and low, 1 centre and high
        a = k * 2.39996 + rng.uniform(-.35, .35)
        length = size * (1 - .24 * f) * rng.uniform(.88, 1.12)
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


def make_leaves(kind, size=1024):
    from PIL import Image
    from scipy.ndimage import gaussian_filter
    bpy.ops.wm.read_factory_settings(use_empty=True)
    spec = LEAVES[kind]
    rng = np.random.default_rng(spec['seed'])
    V, F, C = [], [], []
    for i in range(4):
        at = i % 2 - .5, i // 2 - .5
        if kind == 'pine': bough(rng, V, F, C, *at, spec['colours'])
        else: twig(rng, V, F, C, *at, **spec)
        if spec.get('flowers'): blossoms(rng, V, F, C, *at, spec['flowers'])
        if spec.get('fruit') and i in (1, 2): apples(rng, V, F, C, *at, spec['fruit'])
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
    raw = f'/tmp/twigs_{kind}.png'; sc.render.filepath = raw
    bpy.ops.render.render(write_still=True)
    im = Image.open(raw).convert('RGBA')
    rgb, a = np.asarray(im)[..., :3].astype(np.float32), np.asarray(im)[..., 3]
    rgb, have = rgb.copy(), (a > 200).astype(np.float32)           # grow the leaf colour under the clear parts: no dark rim from far away
    for r in (2, 4, 8, 16, 32, 64):
        k = gaussian_filter(have, r, truncate=3)
        c = np.stack([gaussian_filter(rgb[..., i] * have, r, truncate=3) for i in range(3)], -1) / np.maximum(k, 1e-4)[..., None]
        todo = (have < .5) & (k > .02)
        rgb[todo], have[todo] = c[todo], 1
    rgb[have < .5] = lin(spec['colours'][1]) ** (1 / 2.2) * 255
    os.makedirs(OUT, exist_ok=True)
    Image.fromarray(np.dstack([np.clip(rgb, 0, 255).astype(np.uint8), a])).save(os.path.join(OUT, f'leaves_{kind}.webp'), quality=84, method=6, exact=True)


# ------------------------------------------------------------------ the tree
class Tree:
    def __init__(self, seed):
        self.rng = np.random.default_rng(seed)
        self.parts = {k: dict(v=[], f=[], uv=[], c=[], n=[]) for k in ('bark', 'leaf', 'stump', 'cut')}
        self.clumps = []
        self.big = 1.0                                              # how far moss and ground shade climb: 1 for a normal tree
        self.pieces = []                                            # where each limb of the giant starts in the list of bark points
        self.solid = []                                             # (x, y, radius) you can't walk through, for the giant
        self.bulbs = []                                             # (x, y, z) small lights in the crown
        self.lanterns = []                                          # (x, y, z of the hanging point, rope length, size)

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

    def roots(self, part='bark', big=1.0, count=6):
        """Roots that leave the trunk high, bend over and dive into the grass."""
        rng = np.random.default_rng(23)
        for i in range(count):
            a = i * math.tau / count + rng.uniform(-.28, .28); reach = rng.uniform(.95, 1.45); turn = rng.uniform(-.35, .35)
            at = lambda d, k, z: (math.cos(a + turn * k) * d, math.sin(a + turn * k) * d, z)
            self.tube([(Vector(q) * big, w * big) for q, w in [(at(.22, 0, .22 if part == 'stump' else .72), .16), (at(.42, .1, .20 if part == 'stump' else .34), .19), (at(.68, .5, .12), .16), (at(reach * .85, .9, .02), .11), (at(reach * 1.15, 1.2, -.14), .05)]], 6, part, turns=1)

    def crown(self, clumps, size=1.55, density=5.2, tall=.8):
        """Twigs around every clump, none inside another clump, few underneath; a small dark heart closes the middle."""
        P, rng = self.parts['leaf'], self.rng
        mid = sum((Vector(c[:3]) * c[3] for c in clumps), Vector()) / sum(c[3] for c in clumps)
        lo, hi = min(c[2] - c[3] for c in clumps), max(c[2] + c[3] * tall for c in clumps)
        for cx, cy, cz, r in clumps:
            c = Vector((cx, cy, cz)); n = int(density * r * r * math.pi)
            heart = len(P['v'])
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1); ico = bpy.context.object
            for v in ico.data.vertices:
                d = v.co.normalized(); q = c + Vector((d.x, d.y, d.z * tall * .94)) * r * .44 * rng.uniform(.75, 1.2)
                P['v'].append(q); P['uv'].append((.25 + d.x * .05, .25 + d.y * .05)); P['n'].append(d); P['c'].append([.80, .3, .5])
            P['f'] += [tuple(heart + i for i in f.vertices) for f in ico.data.polygons]
            bpy.data.objects.remove(ico)
            for i in range(n):
                z = 1 - 2 * (i + .5) / n; a = i * 2.39996 + rng.uniform(-.3, .3); s = math.sqrt(max(0, 1 - z * z))
                d = Vector((s * math.cos(a), s * math.sin(a), z))
                if z < -.45 and rng.random() < .6: continue
                p = c + Vector((d.x, d.y, d.z * tall)) * r * rng.uniform(.68, 1.10)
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
                    P['c'].append([1, (.5 * (q.z - cz) / r / tall + .5) * .5 + (q.z - lo) / (hi - lo) * .5, hue])
                P['f'] += [(k + i, k + (i + 1) % 4, k + 4) for i in range(4)]
        self.clumps += clumps; self.tall = tall

    def stump(self, seed, top, big, path, flare, count=6):
        """What stays after chopping: the same foot, cut off at `top`, pale wood with rings."""
        keep = self.rng; self.rng = np.random.default_rng(seed)
        sides = 12
        self.tube(path, sides, 'stump', roots=flare)
        rim = [Vector(v) for v in self.parts['stump']['v'][-sides - 1:-1]]
        self.roots('stump', big, count)
        self.rng = keep
        K = self.parts['cut']; mid = sum(rim, Vector()) / sides
        rings = [(1, .30), (.86, .42), (.84, 1), (.60, .95), (.58, .72), (.55, 1), (.30, .92), (.28, .70), (.25, .95)]
        for k, tone in rings:
            for q in rim: K['v'].append(mid + (q - mid) * k + Vector((0, 0, .012 if k < 1 else 0))); K['uv'].append((0, 0)); K['c'].append([1, tone, 0])
        K['v'].append(mid + Vector((0, 0, .012))); K['uv'].append((0, 0)); K['c'].append([1, .8, 0])
        for i in range(len(rings) - 1): K['f'] += [(i * 12 + j, i * 12 + (j + 1) % 12, i * 12 + 12 + (j + 1) % 12, i * 12 + 12 + j) for j in range(12)]
        last = (len(rings) - 1) * 12
        K['f'] += [(last + j, last + (j + 1) % 12, last + 12) for j in range(12)]

    def shade(self):
        """How much sky each point sees, past the clumps."""
        V, F = [], []
        for x, y, z, r in self.clumps:
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r * .82, location=(x, y, z)); o = bpy.context.object
            i0 = len(V); V += [Vector((v.co.x + x, v.co.y + y, v.co.z * self.tall + z)) for v in o.data.vertices]; F += [tuple(i0 + i for i in f.vertices) for f in o.data.polygons]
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
                else: P['c'][i][0] = (.45 + .55 * min(1, k * 1.5)) * (.62 + .38 * min(1, max(0, q.z) / (.35 * self.big)))   # and darker where it meets the ground
                if name in ('bark', 'stump'):
                    P['c'][i][1] = max(0, 1 - max(0, q.z) / (1.5 * self.big)) ** 1.3 * (.55 + .45 * math.sin(math.atan2(q.y, q.x) - .6))

    def glow(self):
        """Light of the hanging lanterns, worked out here once, so the game needs no real light sources for it."""
        at = np.array([(x, y, z - rope - .5 * size) for x, y, z, rope, size in self.lanterns])
        for part in ('bark', 'leaf'):
            P = self.parts[part]; V = np.array([tuple(v) for v in P['v']])
            if part == 'bark':
                me = bpy.data.meshes.new('n'); me.from_pydata(V.tolist(), [], P['f']); me.update()
                N = np.array([tuple(v.normal) for v in me.vertices]); bpy.data.meshes.remove(me)
            d = at[None] - V[:, None]; far = np.linalg.norm(d, axis=2)
            if part == 'bark': facing = np.clip((d * N[:, None]).sum(2) / far * .8 + .2, 0, 1)
            else: facing = np.clip(1 - (V[:, None, 2] - at[None, :, 2]) / 5, .25, 1)      # leaves pass light on, less the higher they sit
            P['glow'] = np.clip((facing * 1.0 / (.8 + far ** 2)).sum(1), 0, 1)

    def soften(self, N):
        """Where one limb grows out of another, both turn their normals to the shared middle: no hard line at the joint."""
        P = self.parts['bark']; V = [Vector(v) for v in P['v']]; cuts = self.pieces + [len(V)]
        faces = [[] for _ in self.pieces]
        for f in P['f']: faces[np.searchsorted(self.pieces, f[0], side='right') - 1].append(f)
        skins = [BVHTree.FromPolygons(V, f) for f in faces]
        out = [n.copy() for n in N]
        for own, (a, b) in enumerate(zip(cuts, cuts[1:])):
            for i in range(a, b):
                for k, skin in enumerate(skins):
                    at, n, _, d = skin.find_nearest(V[i], .9) if k != own else (None,) * 4
                    if at is not None: out[i] += n * math.exp(-(d / .38) ** 2)
                out[i].normalize()
        return out

    def build(self, name):
        root = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(root)
        if self.solid: root['solid'] = [round(float(v), 2) for s in self.solid for v in s]
        if self.bulbs: root['bulbs'] = [round(float(v), 2) for b in self.bulbs for v in b]
        if self.lanterns: root['lanterns'] = [round(float(v), 3) for l in self.lanterns for v in l]
        total = 0
        for part, P in self.parts.items():
            if not P['v']: continue
            me = bpy.data.meshes.new(part); me.from_pydata([tuple(v) for v in P['v']], [], P['f']); me.update()
            uv = me.uv_layers.new(name='uv')
            loops = np.zeros(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', loops)
            uv.data.foreach_set('uv', np.array(P['uv'], np.float32)[loops].ravel())
            col = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT')
            col.data.foreach_set('color', np.c_[np.array(P['c'], np.float32), np.asarray(P.get('glow', np.ones(len(P['c']))), np.float32)].ravel())
            me.polygons.foreach_set('use_smooth', np.full(len(me.polygons), part != 'cut'))
            if part in ('bark', 'stump'):                            # the seam of each limb is one line of doubled points: same normal on both
                at = {}
                for i, v in enumerate(me.vertices): at.setdefault(tuple(round(x, 4) for x in v.co), []).append(i)
                N = [v.normal.copy() for v in me.vertices]
                for g in at.values():
                    s = sum((N[i] for i in g), Vector()).normalized()
                    for i in g: N[i] = s
                if self.pieces: N = self.soften(N)
                me.normals_split_custom_set_from_vertices(N)
            if part == 'leaf': me.normals_split_custom_set_from_vertices(P['n'])
            m = bpy.data.materials.get(part) or bpy.data.materials.new(part)
            me.materials.append(m)
            o = bpy.data.objects.new(f'{name}_{part}', me); o.parent = root; bpy.context.collection.objects.link(o)
            tris = sum(len(f) - 2 for f in P['f'])
            print(f'{name} {part}: {tris} triangles, {len(P["v"])} points')
            total += tris if part in ('bark', 'leaf') else 0
        print(f'{name}: {total} triangles standing')


def oak(seed=7, clumps=None):
    """A big old oak: a stout bent trunk on spreading roots, five heavy limbs, a wide crown of separate clumps."""
    t = Tree(seed)
    trunk = [((0, 0, -.35), .50), ((0, 0, .0), .49), ((.01, 0, .18), .46), ((.03, .01, .5), .42), ((.10, .02, 1.2), .37), ((.16, .0, 1.9), .35), ((.12, -.04, 2.6), .35), ((.10, -.05, 3.1), .24), ((.09, -.05, 3.35), .01)]
    t.tube(trunk, 12, roots=.55)
    t.roots()
    clumps = clumps or [(-2.75, .45, 4.45, 1.40), (2.70, -.60, 4.85, 1.45), (.75, 2.45, 4.75, 1.35), (-.75, -2.35, 4.60, 1.30),
              (-1.75, .95, 6.20, 1.50), (1.75, .65, 6.40, 1.50), (.10, -1.60, 6.30, 1.45), (.0, .35, 7.15, 1.45), (3.75, 1.35, 3.85, .80)]
    fork = (.13, -.03, 2.30)
    for c, r in ((clumps[0], .20), (clumps[1], .22), (clumps[2], .18), (clumps[3], .17), (clumps[7], .19)):
        end = Vector(c[:3]) - Vector((0, 0, c[3] * .25))
        way = t.limb(fork, end, r, .07, sag=.22 if c is not clumps[7] else 0)
        if c is clumps[1]: t.limb(way[2], Vector(clumps[8][:3]) + Vector((-.1, -.05, -.2)), .10, .04, sag=.05, sides=5)       # one low branch reaches out
        t.limb(way[2], end + Vector((c[1] * .25, -c[0] * .25 + .3, .7)), .09, .03, sag=.1, sides=5, rings=3)
    t.crown(clumps)
    t.stump(7, .46, 1.0, [((0, 0, -.35), .50), ((0, 0, .0), .49), ((.01, 0, .18), .46), ((.03, .01, .46), .42)], .55)
    t.shade()
    return t


def oak2():
    """The same kind, grown another way: taller on one side, the low branch on the other."""
    return oak(19, [(-2.35, -.95, 5.15, 1.45), (2.55, .75, 4.35, 1.35), (-.65, 2.35, 4.85, 1.40), (1.05, -2.35, 4.70, 1.40),
                    (-1.45, .35, 6.75, 1.45), (1.55, .95, 5.95, 1.45), (.65, -1.15, 6.55, 1.35), (-.35, -.1, 7.75, 1.35), (3.45, -.85, 3.75, .85)])


def birch():
    """Slim and a little bent, white bark, light airy clumps that hang long."""
    t = Tree(11)
    line = [(0, 0, -.3), (0, 0, 0), (.01, 0, .25), (.05, .02, 1.2), (.16, .03, 2.6), (.20, -.02, 4.1), (.10, -.03, 5.6), (.02, 0, 7.0)]
    t.tube(list(zip(line, (.21, .205, .185, .165, .145, .115, .075, .02))), 9, roots=.35, turns=1)
    t.roots(big=.42, count=5)
    clumps = [(-1.05, .25, 4.35, .78), (1.15, -.30, 4.85, .82), (.25, 1.05, 5.15, .80), (-.10, -1.05, 5.25, .78),
              (-.65, .30, 6.05, .82), (.70, .10, 6.55, .80), (.02, -.05, 7.55, .78)]
    for c, (h, r) in zip(clumps[:6], ((3.0, .06), (3.5, .06), (3.9, .055), (4.1, .055), (4.7, .05), (5.2, .045))):
        k = max(i for i in range(len(line)) if line[i][2] <= h); u = (h - line[k][2]) / (line[k + 1][2] - line[k][2])
        t.limb(Vector(line[k]).lerp(Vector(line[k + 1]), u), Vector(c[:3]) - Vector((0, 0, .1)), r, .018, sag=.12, sides=5, rings=3)
    t.crown(clumps, size=1.12, density=11, tall=1.25)
    t.stump(11, .40, .42, [((0, 0, -.3), .21), ((0, 0, 0), .205), ((.01, 0, .25), .185), ((.02, .01, .40), .18)], .35, 5)
    t.shade()
    return t


def apple():
    """A small orchard tree: short crooked trunk, low round crown, red apples."""
    t = Tree(13)
    t.tube([((0, 0, -.3), .27), ((0, 0, 0), .26), ((.02, 0, .22), .235), ((.08, .03, .7), .20), ((.02, .05, 1.2), .20), ((-.05, .02, 1.6), .15), ((-.06, .02, 1.75), .01)], 10, roots=.5, turns=1)
    t.roots(big=.54, count=5)
    clumps = [(-1.20, .15, 2.65, .98), (1.15, .35, 2.75, 1.0), (.05, -1.20, 2.70, .95), (.10, 1.25, 2.85, .92), (-.35, -.10, 3.70, 1.05), (.65, .05, 3.80, .85)]
    for c, r in zip(clumps, (.12, .125, .10, .10, .11, .08)):
        t.limb((0, .03, 1.15), Vector(c[:3]) - Vector((0, 0, .2)), r, .04, sag=.18 if c[2] < 3 else 0, sides=6, rings=4)
    t.crown(clumps, size=1.25, density=7.5, tall=.85)
    t.stump(13, .30, .54, [((0, 0, -.3), .27), ((0, 0, 0), .26), ((.02, 0, .22), .235), ((.03, .01, .30), .225)], .5, 5)
    t.shade()
    return t


def pine():
    """A storybook pine: a straight trunk and rings of heavy boughs that bend down, a dark cone in the middle."""
    t = Tree(17); rng = t.rng
    H = 8.4
    t.tube([((0, 0, -.3), .30), ((0, 0, 0), .29), ((0, 0, .25), .25), ((.03, .01, 1.2), .21), ((.05, 0, 4), .14), ((.02, 0, H - .4), .03)], 9, roots=.4, turns=1)
    t.roots(big=.58, count=6)
    P = t.parts['leaf']
    k = len(P['v'])                                                 # the heart: a slim dark cone
    for i in range(8):
        a = i * math.tau / 8
        P['v'].append(Vector((math.cos(a) * .42, math.sin(a) * .42, 1.75))); P['uv'].append((.25 + .012 * math.cos(a), .20 + .05 * math.sin(a))); P['n'].append(Vector((math.cos(a), math.sin(a), .3)).normalized()); P['c'].append([.6, 0, .5])
    P['v'].append(Vector((.02, 0, H - .6))); P['uv'].append((.25, .24)); P['n'].append(Vector((0, 0, 1))); P['c'].append([.6, .1, .5])
    P['f'] += [(k + i, k + (i + 1) % 8, k + 8) for i in range(8)]
    tiers = 14
    for i in range(tiers):
        f = i / (tiers - 1); z = 1.95 + (H - 2.35) * f ** .76
        reach = (2.05 * (1 - f) ** .9 + .50) * rng.uniform(.93, 1.06); n = max(4, round(7 - 3 * f))
        for j in range(n):
            a = (j + .382 * i) * math.tau / n + rng.uniform(-.16, .16); L = reach * rng.uniform(.86, 1.12); W = L * (.42 + .10 * f) + .10
            out = Vector((math.cos(a), math.sin(a), 0)); side = Vector((-out.y, out.x, 0)); roll = rng.uniform(-.18, .18)
            cell = int(rng.integers(4)); hue = rng.random(); base = len(P['v']); up = .12 + .30 * f
            for q, u in enumerate((0, .36, .72, 1.0)):
                rise = up * u - (.72 + .1 * roll) * u * u + (.10 * u ** 4)   # leaves the trunk level, bends down, the tip lifts again
                for s in (-1, 0, 1):
                    p = out * (L * u) + side * (s * W) + Vector((0, 0, z + L * rise - abs(s) * W * .42 + s * roll * W))
                    P['v'].append(p); P['uv'].append(((cell % 2) / 2 + .25 + s * .24, (cell // 2) / 2 + .008 + .484 * u))
                    P['n'].append((out * (.55 + .3 * u) + side * s * .45 + Vector((0, 0, .75))).normalized())
                    P['c'].append([.45 + .55 * u, .55 * u * (1 - .25 * abs(s)) + .45 * f, hue])
            for q in range(3):
                for s in range(2):
                    b = base + q * 3 + s
                    P['f'] += [(b, b + 3, b + 4), (b, b + 4, b + 1)]
    for a in (.3, .3 + math.pi / 2):                                 # the leading shoot, two boughs crossed
        side = Vector((math.cos(a), math.sin(a), 0)); base = len(P['v'])
        for u in (0, 1):
            for s in (-1, 1):
                P['v'].append(Vector((.02, 0, H - 1.05 + 1.35 * u)) + side * s * .42); P['uv'].append((.25 + s * .24, .01 + .48 * u))
                P['n'].append((side * s * .6 + Vector((0, 0, .8))).normalized()); P['c'].append([1, .6 + .3 * u, .5])
        P['f'] += [(base, base + 1, base + 3), (base, base + 3, base + 2)]
    t.clumps = [(0, 0, 2.0 + 5.4 * u, 1.45 * (1 - u) + .2) for u in (0, .25, .5, .75, 1)]; t.tall = .8
    t.stump(17, .36, .58, [((0, 0, -.3), .30), ((0, 0, 0), .29), ((0, 0, .25), .25), ((.01, 0, .36), .24)], .4)
    t.shade()
    return t


# ------------------------------------------------------------------ the giant
def curve(points, n):
    """n points on a soft curve through the given (x, y, z, radius) points."""
    P = np.array([points[0]] + list(points) + [points[-1]], float); out = []
    for t in np.linspace(0, len(points) - 1 - 1e-6, n):
        i = int(t); u = t - i; a, b, c, d = P[i:i + 4]
        out.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return [(Vector(q[:3]), max(.01, q[3])) for q in out]


def giant():
    """The lantern tree: one ancient oak, twice as high as the others and ten times as fat. A swollen trunk with folds and burls
    on wide roots, nine heavy limbs that reach out low, a broad crown, and lanterns on ropes under the limbs."""
    t = Tree(41); t.big = 2.6
    rng = t.rng; P = t.parts['bark']
    LIMBS = 9
    angle = [i * math.tau / LIMBS + rng.uniform(-.13, .13) for i in range(LIMBS)]
    folds = [i * math.tau / 10 + rng.uniform(-.16, .16) for i in range(10)]
    burls = [(rng.uniform(0, math.tau), rng.uniform(1.2, 4.0), rng.uniform(.45, .8), rng.uniform(.16, .34)) for _ in range(9)]
    near = lambda a, b: (a - b + math.pi) % math.tau - math.pi
    # the trunk: one skin. z, radius, how deep the root folds are
    rings = [(-.6, 4.7, 1), (-.15, 4.4, 1), (.15, 4.0, .95), (.45, 3.62, .85), (.85, 3.28, .7), (1.35, 3.02, .52), (1.95, 2.86, .38), (2.6, 2.80, .28), (3.3, 2.80, .22),
             (4.0, 2.82, .22), (4.7, 2.88, .28), (5.3, 2.78, .3), (5.8, 2.38, .3), (6.15, 1.55, .2), (6.3, .7, 0), (6.32, .02, 0)]
    sides = 48; i0 = len(P['v']); along = 0
    for k, (z, r, deep) in enumerate(rings):
        if k: along += math.hypot(z - rings[k - 1][0], r - rings[k - 1][1])
        for j in range(sides + 1):
            a = math.tau * (j % sides) / sides; low = z < 2.6
            twist = a + .10 * z
            crest = max(math.exp(-(near(twist, f) / .20) ** 2) for f in (folds if low else angle))
            R = r * (1 + deep * ((.50 if low else .34) * crest - .16))
            for ba, bz, bw, bh in burls: R += bh * math.exp(-((near(a, ba) * r) ** 2 + (z - bz) ** 2) / bw ** 2)
            R *= 1 + .035 * math.sin(2 * a + 1.3) + .02 * math.sin(5 * a + z)
            P['v'].append(Vector((math.cos(a) * R + .10 * math.sin(z * .6), math.sin(a) * R, z))); P['n'].append(None); P['c'].append([1, 0, 0])
            P['uv'].append((8 * j / sides, along * .42))
    for k in range(len(rings) - 1):
        for j in range(sides):
            a = i0 + k * (sides + 1) + j
            P['f'].append((a, a + 1, a + sides + 2, a + sides + 1))
    t.pieces.append(i0)
    def tube(*args, **kw): t.pieces.append(len(P['v'])); t.tube(*args, **kw)
    # roots run on from the folds, wind over the grass and dive in
    for i, f in enumerate(folds):
        a = f - .06; reach = rng.uniform(5.6, 7.6); turn = rng.uniform(-.30, .30); fat = rng.uniform(.85, 1.15)
        q = lambda d, k, z, r: (math.cos(a + turn * k) * d, math.sin(a + turn * k) * d, z, r * fat)
        tube(curve([q(2.4, 0, 1.35, .60), q(3.4, .05, .62, .62), q(4.4, .35, .16, .46), q(reach * .85, .9, .03, .30), q(reach + .5, 1.35, -.32, .10)], 8), 8, turns=2)
        for d, k, r in ((3.5, .1, .75), (4.4, .35, .5)): t.solid.append((*q(d, k, 0, 0)[:2], r))
        if i % 3 == 0: tube(curve([q(4.1, .25, .20, .36), q(5.1, -.7, .05, .24), q(6.1, -1.3, -.25, .08)], 5), 6, turns=1)
    # limbs: out of the shoulder, low and wide, the tips lift into the crown
    clumps, ways, side = [], [], []
    for i, a in enumerate(angle):
        long = (11.8, 10.2, 11.0)[i % 3] + rng.uniform(-.4, .4); lift = (0, .9, .4)[i % 3]; bend = rng.uniform(-.22, .22)
        q = lambda d, k, z, r: (math.cos(a + bend * k) * d, math.sin(a + bend * k) * d, z, r)
        way = curve([q(1.1, 0, 4.3, .95), q(2.7, 0, 5.75, .92), q(4.9, .4, 6.75 + lift, .66), q(7.2, 1, 7.0 + lift, .46), q(long - .8, .7, 7.9 + lift, .27), q(long, .6, 9.0 + lift, .12)], 13)
        tube(way, 9, turns=3); ways.append(way)
        end = way[-1][0]
        clumps.append((end.x, end.y, end.z + .25, 2.45 + rng.uniform(-.1, .2)))
        for s, k in ((1, 6), (-1, 8)):                              # two side branches each
            p, r = way[k]; b = a + s * rng.uniform(.55, .8); d = rng.uniform(2.6, 3.3); up = rng.uniform(1.6, 2.6)
            mid = p + Vector((math.cos(b) * d * .55, math.sin(b) * d * .55, up * .3)); tip = p + Vector((math.cos(b) * d, math.sin(b) * d, up))
            tube(curve([(*p, r * .7), (*mid, r * .5), (*tip, .08)], 5), 6, turns=1)
            side.append((mid, r * .5, i, 9))
            if s > 0: clumps.append((tip.x, tip.y, tip.z + .5, 1.95 + rng.uniform(-.1, .2)))
    for i in range(6):                                               # the upper crown on its own steep limbs
        a = i * math.tau / 6 + .35 + rng.uniform(-.1, .1); q = lambda d, z, r: (math.cos(a) * d, math.sin(a) * d, z, r)
        tube(curve([q(.5, 5.2, .75), q(1.6, 7.6, .60), q(3.2, 10.0, .38), q(5.6, 12.7, .12)], 8), 8, turns=2)
        clumps.append((math.cos(a) * 6.3, math.sin(a) * 6.3, 13.0 + rng.uniform(-.4, .5), 3.0 + rng.uniform(-.15, .2)))
    tube(curve([(0, 0, 5.6, .8), (.2, .1, 9, .5), (.1, 0, 14, .12)], 7), 8, turns=2)
    for i in range(3):
        a = i * math.tau / 3 + .9
        clumps.append((math.cos(a) * 3.0, math.sin(a) * 3.0, 15.6 + .35 * i, 2.95))
    clumps.append((.1, 0, 17.3, 2.4))
    # lanterns: under limbs and side branches, never closer than 1.7 m, always high enough to walk below
    spots = [(p, r, i, k) for i, way in enumerate(ways) for k, (p, r) in enumerate(way) if 5 <= k <= 11] + side
    order = rng.permutation(len(spots))
    for j in order:
        p, r, i, k = spots[j]
        size = float(rng.choice([1.0, 1.25, 1.6], p=[.35, .4, .25])); top = p.z - r * .8
        want = rng.uniform(2.7, 5.4) if k > 6 else rng.uniform(3.2, 5.2)
        rope = top - want - .86 * size
        if rope < .35 or any(math.hypot(p.x - l[0], p.y - l[1]) < 1.9 for l in t.lanterns): continue
        t.lanterns.append((p.x, p.y, top, rope, size))
        if len(t.lanterns) == 28: break
    # small glass lights between the leaves, on the outside of the crown
    for i in range(400):
        c = clumps[int(rng.integers(len(clumps)))]; a = rng.uniform(0, math.tau); z = rng.uniform(-.35, .8); s = math.sqrt(1 - z * z)
        d = Vector((s * math.cos(a), s * math.sin(a), z)); p = Vector(c[:3]) + Vector((d.x, d.y, d.z * .8)) * c[3] * 1.06
        if d.x * c[0] + d.y * c[1] < -.2 * c[3] or any((p - Vector(o[:3])).length < o[3] * 1.0 for o in clumps if o is not c) or any((p - Vector(b)).length < 2.6 for b in t.bulbs): continue
        t.bulbs.append(tuple(p))
        if len(t.bulbs) == 44: break
    t.crown(clumps, size=2.0, density=3.5, tall=.80)
    t.shade(); t.glow()
    low = min(z - rope - .86 * s for _, _, z, rope, s in t.lanterns)
    t.solid = [(0, 0, 3.6)] + t.solid
    print('giant:', len(t.lanterns), 'lanterns,', len(t.bulbs), 'small lights, the lowest ends', round(low, 2), 'm above the ground;', len(clumps), 'clumps')
    return t


def bush(seed, clumps, shoots, size=.62, density=19):
    """A wild bush, never clipped: thin stems from one foot, uneven clumps down to the grass and a few long shoots that stick out.
    clumps: [(x, y, z, r)]. shoots: [(x, y, z)] where they end. Lower than a villager (1.35 m)."""
    t = Tree(seed); rng = t.rng; t.big = .4
    for x, y, z, r in clumps:
        foot = Vector((x, y, 0)) * .22 + Vector((*rng.uniform(-.05, .05, 2), -.10))
        t.limb(foot, (x, y, z), .034, .012, sag=-.10, sides=4, rings=3)
    t.crown(clumps, size=size, density=density, tall=.85)
    P = t.parts['leaf']
    for tip in map(Vector, shoots):
        foot = Vector((tip.x * .25, tip.y * .25, .10))
        way = t.limb(foot, tip, .022, .006, sag=-.22, sides=4, rings=4)
        for p, big in ((way[2].lerp(way[3], .35), .34), (way[3], .30)):         # small sprays of leaves along the end
            d = (tip - foot).normalized(); a = d.cross(Vector((0, 0, 1))).normalized()
            for w in (a, a.cross(d)):                                         # two crossed cards
                k = len(P['v']); cell = int(rng.integers(4)); hue = rng.random()
                for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    P['v'].append(p + (w * x + d * y) * big * .5); P['uv'].append(((cell % 2) / 2 + .25 + x * .245, (cell // 2) / 2 + .25 + y * .245))
                    P['n'].append((p.normalized() + Vector((0, 0, .6))).normalized()); P['c'].append([1, .85, hue])
                P['f'] += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
    t.shade()
    top = max(v.z for part in t.parts.values() for v in map(Vector, part['v']))
    print(f'bush: {top:.2f} m high')
    return t


def bush1():
    """Broad and rambling, light leaves."""
    return bush(41, [(-.55, .08, .46, .49), (.44, -.16, .40, .45), (.08, .40, .56, .47), (.95, .20, .26, .32), (-.16, -.46, .30, .36)],
                [(-.85, .30, 1.06), (.55, .28, 1.08), (-1.20, -.32, .60), (1.30, -.12, .52)])


def bush2():
    """Taller on one side, darker, with berries."""
    return bush(43, [(-.18, .06, .66, .46), (.40, .13, .42, .46), (-.56, -.24, .36, .40), (.14, -.45, .32, .37)],
                [(-.34, .20, 1.12), (.86, .28, .86), (-1.04, -.12, .74)], size=.58, density=20)


def bush3():
    """Low, it creeps over the grass."""
    return bush(47, [(-.40, 0, .27, .40), (.34, .16, .34, .42), (.90, -.14, .19, .29), (-.07, -.46, .19, .30)],
                [(.48, .38, .84), (-.94, .20, .56), (1.26, .06, .40)], size=.54, density=22)


BUILD = {'oak': oak, 'oak2': oak2, 'birch': birch, 'apple': apple, 'pine': pine, 'giant': giant, 'bush1': bush1, 'bush2': bush2, 'bush3': bush3}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--leaves', action='store_true')
    ap.add_argument('--export', action='store_true')
    ap.add_argument('--only', help='names, with commas')
    a = ap.parse_args(sys.argv[1:])
    want = lambda n: not a.only or n in a.only.split(',')
    if a.leaves:
        for kind in filter(want, LEAVES): make_leaves(kind)
    if a.export:
        os.makedirs(OUT, exist_ok=True)
        for name, make in BUILD.items():
            if not want(name): continue
            bpy.ops.wm.read_factory_settings(use_empty=True)
            make().build(name)
            bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, name + '.glb'), export_format='GLB', export_vertex_color='ACTIVE', export_all_vertex_colors=False,
                                      export_materials='EXPORT', export_yup=True, export_animations=False, export_extras=True)
            print(name, os.path.getsize(os.path.join(OUT, name + '.glb')) // 1024, 'KB')
