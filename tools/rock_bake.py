#!/usr/bin/env python3
"""Boulder with baked detail: 81,920 triangles down to 160 (style/STYLE.md, section 6).

  pip install --break-system-packages bpy && python3 tools/rock_bake.py

Sculpts a boulder from flat cuts, noise and cracks, bakes its colour, bumps and soft shadows onto a
160 triangle copy, and writes site/assets/materials/rock.json (mesh) and rock_{color,normal,orm}.webp.
"""
import json
import pathlib
import tempfile
import bpy
import numpy as np
from mathutils import Vector, noise
from PIL import Image

OUT = pathlib.Path(__file__).resolve().parent.parent / 'site/assets/materials'
TMP = pathlib.Path(tempfile.mkdtemp())
SIZE, TRIS, REACH = 512, 160, .12
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 32
rng = np.random.default_rng(7)


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def activate(ob, *others):
    bpy.ops.object.select_all(action='DESELECT')
    for o in (*others, ob):
        o.select_set(True)
    bpy.context.view_layer.objects.active = ob


# the detailed boulder
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=7, radius=1)
high = bpy.context.object
m = high.data
V = np.empty(len(m.vertices) * 3)
m.vertices.foreach_get('co', V)
V = V.reshape(-1, 3)
cuts = rng.normal(size=(26, 3))
cuts /= np.linalg.norm(cuts, axis=1)[:, None]
t = rng.uniform(.74, .95, 26) / np.maximum(V @ cuts.T, 1e-3)
R = np.minimum(-np.log(np.exp(-28 * np.clip(t, 0, 1.2)).sum(1)) / 28, 1.05)
q = V * R[:, None]
n1 = np.array([noise.fractal(Vector(p * 2.6), 1, 2.1, 6) for p in q])
crack = ss(1.75, 2.35, np.array([noise.ridged_multi_fractal(Vector(p * 1.5), 1, 2, 5, 1, 2) for p in q]))
q = V * (R + .035 * n1 - .05 * crack)[:, None] * [1.05, .9, .8]
q[:, 2] -= q[:, 2].min()
m.vertices.foreach_set('co', q.ravel())
m.update()
m.polygons.foreach_set('use_smooth', [True] * len(m.polygons))
col = np.array([.43, .42, .40]) * ((1 + .22 * n1) * (1 - .45 * crack) * (.7 + .35 * ss(0, .5, q[:, 2])))[:, None]
a = m.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
a.data.foreach_set('color', np.c_[col, np.ones(len(q))].astype('f4').ravel())

# the simple copy, unwrapped
low = high.copy()
low.data = high.data.copy()
scene.collection.objects.link(low)
activate(low)
d = low.modifiers.new('d', 'DECIMATE')
d.ratio = TRIS / len(low.data.polygons)
bpy.ops.object.modifier_apply(modifier='d')
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=.02)
bpy.ops.object.mode_set(mode='OBJECT')

# bake high onto low
mh = bpy.data.materials.new('high')
mh.use_nodes = True
at = mh.node_tree.nodes.new('ShaderNodeAttribute')
at.attribute_name = 'Col'
em = mh.node_tree.nodes.new('ShaderNodeEmission')
mh.node_tree.links.new(at.outputs['Color'], em.inputs[0])
surf = next(n for n in mh.node_tree.nodes if n.type == 'OUTPUT_MATERIAL').inputs['Surface']
bsdf = next(n for n in mh.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
high.data.materials.append(mh)
ml = bpy.data.materials.new('low')
ml.use_nodes = True
low.data.materials.clear()
low.data.materials.append(ml)
maps = {}
for kind, bake in (('color', 'EMIT'), ('normal', 'NORMAL'), ('ao', 'AO')):
    img = bpy.data.images.new(kind, SIZE, SIZE)
    if kind != 'color':
        img.colorspace_settings.name = 'Non-Color'
    node = ml.node_tree.nodes.new('ShaderNodeTexImage')
    node.image = img
    ml.node_tree.nodes.active = node
    mh.node_tree.links.new((em if kind == 'color' else bsdf).outputs[0], surf)
    activate(low, high)
    bpy.ops.object.bake(type=bake, use_selected_to_active=True, cage_extrusion=REACH, max_ray_distance=REACH * 2.5, margin=12)
    img.filepath_raw = str(TMP / f'{kind}.png')
    img.file_format = 'PNG'
    img.save()
    maps[kind] = np.asarray(Image.open(TMP / f'{kind}.png').convert('RGB'))

# spread the edge pixels outwards, so no dark seams show at a distance
empty = maps['color'].max(-1) == 0
for _ in range(24):
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        take = empty & ~np.roll(empty, (dy, dx), (0, 1))
        for kind in maps:
            maps[kind] = np.where(take[..., None], np.roll(maps[kind], (dy, dx), (0, 1)), maps[kind])
        empty &= ~take
ao = maps['ao'][..., 0]
orm = np.stack([ao, np.full_like(ao, 224), np.clip(ao.astype(int) - 40, 0, 255).astype('uint8')], -1)   # height: open faces high, cracks low
for kind, px in (('color', maps['color']), ('normal', maps['normal']), ('orm', orm)):
    Image.fromarray(px).save(OUT / f'rock_{kind}.webp', quality=90, method=6)

# mesh: Blender z up -> three.js y up, one entry per corner
me = low.data
me.calc_loop_triangles()
uvs = me.uv_layers.active.data
pos, nor, uv = [], [], []
for tri in me.loop_triangles:
    for li in tri.loops:
        v = me.vertices[me.loops[li].vertex_index]
        n = me.corner_normals[li].vector
        pos += [round(v.co.x, 4), round(v.co.z, 4), round(-v.co.y, 4)]
        nor += [round(n.x, 4), round(n.z, 4), round(-n.y, 4)]
        uv += [round(c, 4) for c in uvs[li].uv]
(OUT / 'rock.json').write_text(json.dumps({'position': pos, 'normal': nor, 'uv': uv}, separators=(',', ':')))
print('rock:', len(me.loop_triangles), 'triangles from', len(m.polygons))
