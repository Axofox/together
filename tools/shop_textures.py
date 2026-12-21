"""Shared painted texture set for the wood workshop and the tool shop, made in Blender.

The way senior stylised artists do it:
1. sculpt: a dense mesh with big, then medium, then small shapes (planks, stones, tiles, plates)
2. bake that sculpt to a flat tile: normal, ambient occlusion, height
3. colour in layers, using the sculpt as the mask: base, variation per piece, dark warm gaps, light worn edges, dirt
4. bake base colour and ORM (occlusion R, roughness G, metal B) for the game

The metal is neutral grey: copper, brass and iron are the same maps with a tint.
Every tile repeats in both directions. Run: python3 tools/shop_textures.py [--size 1024] [--only wood,stone]
Writes assets/textures/shops/<name>_{color,normal,orm}.png (not in git, rebuilt by this script) and the
small copies the game loads, site/assets/shops/*.webp. Needs: bpy, numpy, scipy, pillow.
"""
import argparse
import os
import sys

import bpy
import numpy as np
from scipy.spatial import cKDTree

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'textures', 'shops')


# ------------------------------------------------------------------ repeating noise
def perlin(u, v, nu, nv, seed):
    """Gradient noise that repeats every 1 in u and v, nu by nv cells, about -1..1."""
    a = np.random.default_rng(seed).uniform(0, 2 * np.pi, (nv, nu))
    x, y = u * nu, v * nv
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = x - i, y - j
    def corner(di, dj):
        t = a[(j + dj) % nv, (i + di) % nu]
        return np.cos(t) * (fx - di) + np.sin(t) * (fy - dj)
    sx, sy = (t * t * t * (t * (t * 6 - 15) + 10) for t in (fx, fy))
    lo = corner(0, 0) * (1 - sx) + corner(1, 0) * sx
    hi = corner(0, 1) * (1 - sx) + corner(1, 1) * sx
    return (lo * (1 - sy) + hi * sy) * 1.5


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def cells(u, v, pts):
    """Nearest cell and the distance to its border, repeating."""
    n = len(pts)
    ring = np.array([(i, j) for j in (-1, 0, 1) for i in (-1, 0, 1)])
    allp = (pts[None] + ring[:, None]).reshape(-1, 2)
    q = np.stack([u.ravel() % 1, v.ravel() % 1], 1)
    near = cKDTree(allp).query(q, k=9, workers=-1)[1]
    d = q[:, None] - allp[near]
    b = allp[near[:, 1:]] - allp[near[:, :1]]
    edge = (np.linalg.norm(b, axis=2) / 2 - (d[:, :1] * b).sum(2) / np.linalg.norm(b, axis=2)).min(1)
    return (near[:, 0] % n).reshape(u.shape), edge.reshape(u.shape), d[:, 0, 0].reshape(u.shape), d[:, 0, 1].reshape(u.shape)


def curve(h, size, r):
    """How far the surface stands above its surroundings within r metres: + on worn edges, - in hollows."""
    n = len(h)
    f = np.fft.fftfreq(n, size / n)
    k = np.exp(-2 * (np.pi * r) ** 2 * (f[:, None] ** 2 + f[None] ** 2))
    return h - np.fft.ifft2(np.fft.fft2(h) * k).real


def relaxed(n, seed, rounds=12):
    p = np.random.default_rng(seed).random((n, 2))
    g = (np.arange(96) + .5) / 96
    u, v = np.meshgrid(g, g)
    for _ in range(rounds):
        d = np.stack([((u - x + .5) % 1 - .5) ** 2 + ((v - y + .5) % 1 - .5) ** 2 for x, y in p])
        own = d.argmin(0)
        for k in range(n):
            m = own == k
            if m.any():
                p[k, 0] = (p[k, 0] + (((u - p[k, 0] + .5) % 1 - .5)[m]).mean() * .8) % 1
                p[k, 1] = (p[k, 1] + (((v - p[k, 1] + .5) % 1 - .5)[m]).mean() * .8) % 1
    return p


# ------------------------------------------------------------------ the sculpts: height in metres + masks
def wood(u, v):
    """Eight boards, 25 cm each, grain along u."""
    rng = np.random.default_rng(4)
    n = 8
    wob = perlin(u, v, 5, 8, 11) * .010
    row = np.floor(v * n + wob * n * .5).astype(int) % n
    t = (v * n + wob * n * .5) % 1                                   # 0..1 across one board
    side = np.minimum(t, 1 - t) * .25                               # metres to the board edge
    side = side + perlin(u, v, 22, 40, 12) * .0035
    shift = rng.random(n)[row]
    uu = u + shift
    warp = perlin(uu, v, 3, 10, 13) * .55 + perlin(uu, v, 7, 24, 14) * .16
    knot = np.zeros_like(u)
    for _ in range(7):                                              # the grain flows round a few knots
        r, ku, kt = rng.integers(n), rng.random(), rng.uniform(.3, .7)
        x, y = ((u - ku + .5) % 1 - .5) * 2, (t - kt) * .25
        d = np.sqrt((x / 2.3) ** 2 + y ** 2)
        k = np.where(row == r, np.exp(-(d / .030) ** 2), 0)
        warp += k * 2.2
        knot = np.maximum(knot, np.where(row == r, smooth(.022, .012, d), 0))
    f = t * 4.2 + warp * 1.5 + shift * 9
    ring = np.abs((f % 1) * 2 - 1)
    ring = smooth(.0, .55, ring)                                     # wide soft ridges, thin valleys
    calm = smooth(-.35, .45, perlin(uu, v, 4, 16, 15))
    streak = perlin(uu, v, 5, 120, 16) * .6 + perlin(uu, v, 9, 220, 17) * .4
    crack = smooth(.055, .0, np.abs(perlin(uu, v, 3, 34, 18))) * smooth(.22, .5, perlin(uu, v, 5, 16, 19))
    body = smooth(0, .020, side)
    belly = (1 - (2 * t - 1) ** 2) * .004
    lift = (rng.random(n)[row] - .5) * .006
    h = body * (.018 + lift + belly) - (1 - ring) * .0032 * (0.3 + calm) + streak * .0011 - crack * .007 * body
    h += knot * .003 - smooth(.35, .75, knot) * smooth(1, .75, knot) * .004
    grain = np.clip((1 - ring) * (.25 + .75 * calm) * .8 + np.clip(-streak, 0, 1) * .45, 0, 1)
    return h, dict(piece=rng.permutation(n)[row] / (n - 1), grain=grain, dark=np.maximum(crack, knot * .8),
                   gap=1 - body, blotch=perlin(uu, v, 3, 9, 20) * .5 + .5)


def stone(u, v):
    """Big rounded field stones, a little wider than tall."""
    n = 26
    p = relaxed(n, 9, 5)
    rng = np.random.default_rng(5)
    wu = u + perlin(u, v, 6, 6, 21) * .012
    wv = v + perlin(u, v, 6, 6, 22) * .012
    own, e, dx, dy = cells(wu, wv, p)
    e = e * 2 + perlin(u, v, 14, 14, 23) * .006 + perlin(u, v, 34, 34, 24) * .003
    body = np.sqrt(np.clip(1 - (1 - np.clip((e - .014) / .055, 0, 1)) ** 2, 0, 1))
    tx, ty = rng.uniform(-.07, .07, (2, n))
    size = rng.uniform(.035, .055, n)[own]
    # planes: each stone is cut by a few flat faces, like chisel work
    facet = np.full(u.shape, 9.0)
    for _ in range(4):
        a, s, c = rng.uniform(0, 6.28, n)[own], rng.uniform(.10, .26, n)[own], rng.uniform(.004, .020, n)[own]
        facet = np.minimum(facet, c - (dx * np.cos(a) + dy * np.sin(a)) * 2 * s)
    top = np.minimum(size, size * .82 + facet) + (dx * tx[own] + dy * ty[own]) * 2
    pits = smooth(.62, .95, perlin(u, v, 46, 46, 25)) * .7
    h = body * top + perlin(u, v, 18, 18, 26) * .0022 * body - pits * .0025 * body
    h += (1 - body) * perlin(u, v, 60, 60, 27) * .002
    return h, dict(piece=rng.random(n)[own], grain=pits, dark=0 * u, gap=1 - smooth(0, .45, body),
                   blotch=perlin(u, v, 7, 7, 28) * .5 + .5)


def roof(u, v):
    """Eight rows of thick hand-made tiles, 25 cm showing. v goes up the slope."""
    rng = np.random.default_rng(8)
    rows, cols = 8, 8
    H = np.zeros_like(u)
    piece, gap, low = np.zeros_like(u), np.ones_like(u), np.zeros_like(u)
    done = np.zeros(u.shape, bool)
    cut = [np.sort((np.arange(cols) + .5 * (r % 2) + rng.uniform(-.13, .13, cols)) / cols) for r in range(rows)]
    drop = rng.uniform(-.016, .016, (rows, cols))
    tone = rng.random((rows, cols))
    lean = rng.uniform(-.05, .05, (rows, cols))
    for up in (1, 0, -1):                                           # the upper row lies on top of the lower one
        r = (np.floor(v * rows).astype(int) + up)
        rr = r % rows
        c = np.stack(cut)[rr]
        k = (u[..., None] >= c).sum(-1) - 1
        kk = k % cols
        left = np.take_along_axis(c, kk[..., None], -1)[..., 0]
        right = np.take_along_axis(c, ((kk + 1) % cols)[..., None], -1)[..., 0]
        x = ((u - left) % 1) * 2
        w = ((right - left) % 1) * 2
        s = np.minimum(x, w - x) + perlin(u, v, 30, 30, 31) * .003
        y = (v - r / rows) * 2 - drop[rr, kk] - lean[rr, kk] * (x - w / 2) + perlin(u, v, 26, 26, 32) * .005
        y = y - np.clip(.055 - s, 0, 1) ** 2 * 9                     # rounded lower corners
        inside = (y > 0) & (s > .003) & ~done
        rim = np.minimum(smooth(0, .016, y), smooth(.003, .017, s))
        h = .046 - .030 * np.clip(y / .27, 0, 1.3) + (rim - 1) * .012 + (x / w - .5) ** 2 * -.012
        H = np.where(inside, h, H)
        piece = np.where(inside, tone[rr, kk], piece)
        gap = np.where(inside, 1 - rim, gap)
        low = np.where(inside, smooth(.10, .0, y), low)
        done |= inside
    H = np.where(done, H, .002)
    H += perlin(u, v, 16, 16, 33) * .0022 + perlin(u, v, 50, 24, 34) * .0009
    pits = smooth(.66, .95, perlin(u, v, 48, 48, 35)) * .6
    return H - pits * .002, dict(piece=piece, grain=pits, dark=1.0 * ~done, gap=gap * .6, low=low,
                                 blotch=perlin(u, v, 6, 6, 36) * .5 + .5)


def metal(u, v):
    """Hammered sheets (1 m tile, two plates high) with a lapped seam and rivets."""
    p = relaxed(150, 3, 6)
    own, e, dx, dy = cells(u + perlin(u, v, 8, 8, 41) * .01, v + perlin(u, v, 8, 8, 42) * .01, p)
    r2 = dx * dx + dy * dy
    dent = np.clip(r2 / .0022, 0, 1.6)
    h = dent * .0022 + perlin(u, v, 4, 4, 43) * .002
    t = (v * 2) % 1
    seam = smooth(.0, .016, t) * smooth(.17, .15, t)
    h = h * (1 - seam * .8) + seam * .009
    x = (u * 8) % 1 - .5
    d = np.hypot(x / 8, (t - .085) / 2)
    riv = np.sqrt(np.clip(1 - (d / .0165) ** 2, 0, 1))
    h += riv * .012
    ring = smooth(.028, .017, d) * (riv <= 0)
    line = smooth(.03, .0, t) * (t < .5) + smooth(.030, .0, np.abs(t - .175))
    return h, dict(piece=.5 + .25 * perlin(u, v, 3, 3, 45) + .10 * (np.random.default_rng(2).random(150)[own] - .5), grain=np.clip(1 - dent, 0, 1) * .5,
                   dark=np.clip(line * .7 + ring * .8, 0, 1), gap=0 * u, blotch=perlin(u, v, 5, 5, 44) * .5 + .5)


def plaster(u, v):
    """Hand-trowelled lime plaster: broad soft strokes, a few flakes."""
    w = perlin(u, v, 4, 4, 51) * .04
    trowel = perlin(u + w, v - w, 5, 9, 52) * .6 + perlin(u - w, v + w, 12, 20, 53) * .4
    flake = .6 * smooth(.62, .66, perlin(u, v, 7, 7, 54) + perlin(u, v, 28, 28, 55) * .12)
    h = trowel * .005 + perlin(u, v, 50, 50, 56) * .0006 - flake * .004
    return h, dict(piece=0 * u + .5, grain=np.clip(-trowel, 0, 1), dark=0 * u, gap=flake, blotch=perlin(u, v, 3, 3, 57) * .5 + .5)


# colours are sRGB hex. low/high: the per-piece range. gap: deepest colour. edge: worn edge. dirt: soft stain
LOOK = {
    'wood': dict(f=wood, size=2, low='8a5432', high='b87a48', gap='3a2216', grain='6a3c24', edge='dfa870', dirt='7d5a44',
                 rough=(.66, .88), up=0.0),
    'stone': dict(f=stone, size=2, low='8f8580', high='d2c3a8', gap='4f423b', grain='857a72', edge='efe4cf', dirt='8f8f70',
                  rough=(.74, .92), up=.22),
    'roof': dict(f=roof, size=2, low='a9472f', high='d9764a', gap='4a211c', grain='8d3b2a', edge='f3a672', dirt='9a5a3e',
                 rough=(.58, .82), up=.10),
    'metal': dict(f=metal, size=1, low='cfc7bd', high='efe8df', gap='5a4a42', grain='b5aba0', edge='ffffff', dirt='a9bdb0',
                  rough=(.26, .55), up=0.0, metallic=.9),
    'plaster': dict(f=plaster, size=2, low='e9dfca', high='f1e8d6', gap='cdb897', grain='dccdb2', edge='fbf5e8', dirt='d9c6a4',
                    rough=(.86, .95), up=.03, wear=.15),
}


def lin(hexa):
    c = np.array([int(hexa[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    return tuple(np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)) + (1.0,)


# ------------------------------------------------------------------ Blender: sculpt mesh, layered material, bake
def sculpt(name, spec, n):
    g = (np.arange(n) + .5) / n
    u, v = np.meshgrid(g, g)
    h, masks = spec['f'](u, v)
    masks.setdefault('low', 0 * u)
    pad, size = n // 12, spec['size']                               # neighbours, so the bake repeats without a seam
    idx = np.arange(-pad, n + pad)
    wrap = lambda a: a[np.ix_(idx % n, idx % n)].ravel().astype(np.float32)
    m = len(idx)
    c = ((idx + .5) / n).astype(np.float32) * size
    X, Y = np.meshgrid(c, c)
    co = np.stack([X.ravel(), Y.ravel(), wrap(h)], 1)
    q = (np.arange(m - 1)[:, None] * m + np.arange(m - 1)[None]).ravel()
    faces = np.stack([q, q + 1, q + m + 1, q + m], 1).astype(np.int32)
    me = bpy.data.meshes.new(name + '_sculpt')
    me.vertices.add(m * m); me.vertices.foreach_set('co', co.ravel())
    me.loops.add(faces.size); me.loops.foreach_set('vertex_index', faces.ravel())
    me.polygons.add(len(faces)); me.polygons.foreach_set('loop_start', np.arange(len(faces), dtype=np.int32) * 4)
    me.polygons.foreach_set('use_smooth', np.ones(len(faces), bool))
    c = curve(h, spec['size'], .010) + curve(h, spec['size'], .004)
    wear = spec.get('wear', 1)
    masks['worn'] = wear * smooth(.25, 1.0, c / np.percentile(c, 99)) * smooth(-.5, .35, perlin(u, v, 11, 11, 71))
    masks['hollow'] = wear * smooth(.2, 1.0, c / np.percentile(c, 2))
    for k, a in masks.items():
        me.attributes.new(k, 'FLOAT', 'POINT').data.foreach_set('value', wrap(a))
    me.update(); me.validate()
    o = bpy.data.objects.new(name + '_sculpt', me)
    bpy.context.collection.objects.link(o)
    return o


class Nodes:
    def __init__(self, mat):
        self.t = mat.node_tree
        self.t.nodes.clear()
        self.L = self.t.links

    def add(self, kind, **kw):
        n = self.t.nodes.new(kind)
        for k, v in kw.items():
            setattr(n, k, v)
        return n

    def put(self, sock, v):
        if hasattr(v, 'is_output'):
            self.L.new(v, sock)
        else:
            sock.default_value = v

    def attr(self, name):
        return self.add('ShaderNodeAttribute', attribute_name=name).outputs['Fac']

    def math(self, op, a, b=0.0, clamp=False):
        n = self.add('ShaderNodeMath', operation=op, use_clamp=clamp)
        self.put(n.inputs[0], a); self.put(n.inputs[1], b)
        return n.outputs[0]

    def span(self, v, a, b, c=0.0, d=1.0):
        n = self.add('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP')
        for i, x in enumerate((v, a, b, c, d)):
            self.put(n.inputs[i], x)
        return n.outputs[0]

    def mix(self, fac, a, b, blend='MIX'):
        n = self.add('ShaderNodeMix', data_type='RGBA', blend_type=blend)
        self.put(n.inputs['Factor'], fac)
        ins = [s for s in n.inputs if s.type == 'RGBA']
        self.put(ins[0], a); self.put(ins[1], b)
        return [s for s in n.outputs if s.type == 'RGBA'][0]


def painted(name, spec):
    """Colour in layers, each layer masked by the sculpt itself."""
    mat = bpy.data.materials.new(name + '_paint'); mat.use_nodes = True
    n = Nodes(mat)
    ao = n.add('ShaderNodeAmbientOcclusion', samples=12)
    ao.inputs['Distance'].default_value = .09 * spec['size'] / 2
    ao = ao.outputs['AO']
    geo = n.add('ShaderNodeNewGeometry')
    worn, hollow = n.attr('worn'), n.attr('hollow')
    col = n.mix(n.attr('piece'), lin(spec['low']), lin(spec['high']))                       # 1 base, one tone per piece
    blot = n.attr('blotch')
    col = n.mix(n.math('MULTIPLY', n.span(blot, .5, .95), .45), col, lin(spec['dirt']))     # 2 soft stains
    col = n.mix(n.math('MULTIPLY', n.attr('grain'), .62), col, lin(spec['grain']))          # 3 grain, pits, dents
    col = n.mix(n.math('MULTIPLY', n.attr('low'), .30), col, lin(spec['edge']))             # 4 light on the lower tile lip
    if spec['up']:                                                                         # 5 painted light from above
        s = n.add('ShaderNodeSeparateXYZ'); n.put(s.inputs[0], geo.outputs['Normal'])
        k = n.span(s.outputs['Y'], -.7, .7, 1 - spec['up'], 1 + spec['up'])
        c = n.add('ShaderNodeCombineColor')
        for i in range(3): n.put(c.inputs[i], k)
        col = n.mix(1.0, col, c.outputs[0], 'MULTIPLY')
    deep = n.math('MAXIMUM', n.span(ao, .92, .35), n.math('MAXIMUM', n.math('MULTIPLY', hollow, .55), n.attr('dark')), True)
    col = n.mix(n.math('MULTIPLY', n.math('MAXIMUM', deep, n.math('MULTIPLY', n.attr('gap'), .75)), .88), col, lin(spec['gap']))
    col = n.mix(n.math('MULTIPLY', worn, .62), col, lin(spec['edge']))                      # 6 worn edges last
    lo, hi = spec['rough']
    r = n.math('ADD', n.span(n.math('ADD', blot, n.math('MULTIPLY', deep, .8)), .2, 1.2, lo, hi), n.math('MULTIPLY', worn, -.12), True)
    met = n.math('MULTIPLY', spec.get('metallic', 0.0), n.math('SUBTRACT', 1.0, n.math('MULTIPLY', deep, .7)), True)
    orm = n.add('ShaderNodeCombineColor')
    n.put(orm.inputs[0], n.math('POWER', ao, 1.3)); n.put(orm.inputs[1], r); n.put(orm.inputs[2], met)
    em = n.add('ShaderNodeEmission'); out = n.add('ShaderNodeOutputMaterial')
    n.L.new(em.outputs[0], out.inputs[0])
    return mat, {'color': col, 'orm': orm.outputs[0]}, em, n


def bake(name, size=1024, grid=1100):
    spec = LOOK[name]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
    sc.view_settings.view_transform = 'Standard'
    hi = sculpt(name, spec, grid)
    mat, outs, em, n = painted(name, spec)
    hi.data.materials.append(mat)
    s = spec['size']
    bpy.ops.mesh.primitive_plane_add(size=s, location=(s / 2, s / 2, 0))
    low = bpy.context.object
    lm = bpy.data.materials.new('bake'); lm.use_nodes = True; low.data.materials.append(lm)
    tex = lm.node_tree.nodes.new('ShaderNodeTexImage'); lm.node_tree.nodes.active = tex
    bpy.ops.object.select_all(action='DESELECT')
    hi.select_set(True); low.select_set(True); bpy.context.view_layer.objects.active = low
    os.makedirs(OUT, exist_ok=True)
    for kind in ('color', 'orm', 'normal'):
        img = bpy.data.images.new(kind, size, size); img.colorspace_settings.name = 'sRGB' if kind == 'color' else 'Non-Color'
        tex.image = img
        if kind != 'normal':
            for l in list(em.inputs[0].links): n.L.remove(l)
            n.L.new(outs[kind], em.inputs[0])
        sc.cycles.samples = 4 if kind == 'normal' else 8
        bpy.ops.object.bake(type='NORMAL' if kind == 'normal' else 'EMIT', use_selected_to_active=True,
                            cage_extrusion=.2, max_ray_distance=.5, margin=0)
        img.filepath_raw = os.path.join(OUT, f'{name}_{kind}.png'); img.file_format = 'PNG'; img.save()
        print('baked', name, kind, flush=True)


def for_game(name):
    from PIL import Image
    to = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(OUT))), 'site', 'assets', 'shops')
    os.makedirs(to, exist_ok=True)
    for kind in ('color', 'normal', 'orm'):
        im = Image.open(os.path.join(OUT, f'{name}_{kind}.png')).convert('RGB')
        if kind == 'orm' or name == 'plaster': im = im.resize((512, 512), Image.LANCZOS)
        im.save(os.path.join(to, f'{name}_{kind}.webp'), quality=90 if kind == 'normal' else 86, method=6)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--size', type=int, default=1024)
    ap.add_argument('--grid', type=int, default=1100)
    ap.add_argument('--only', default=','.join(LOOK))
    a = ap.parse_args(sys.argv[1:])
    for name in a.only.split(','):
        bake(name, a.size, a.grid)
        for_game(name)
