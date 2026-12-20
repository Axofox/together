"""Run inside Tina's Blender (Scripting tab, or through the MCP for Blender connection).

Exports the island (collection Island_v1, object Island_terrain) and the grown trees
(FreshGrass_Trees, collections ending in _grown) as compact JSON for the game:
  island.json  verts (cm, recentred on the island), triangles, one linear rgb per triangle, lava faces
  trees.json   per tree: non-indexed triangles (cm, tree origin at 0) and one linear rgb per triangle
Copy both into site/assets/island/, then run: python3 tools/island_from_blender.py
"""
import bpy, bmesh, json, os

OUT = os.path.join(os.path.dirname(bpy.data.filepath) or os.path.expanduser('~'), 'together_export')
os.makedirs(OUT, exist_ok=True)
dg = bpy.context.evaluated_depsgraph_get()

t = bpy.data.objects['Island_terrain']
bm = bmesh.new(); bm.from_object(t, dg); bm.transform(t.matrix_world)
bmesh.ops.triangulate(bm, faces=bm.faces[:])
xs = [v.co.x for v in bm.verts]; ys = [v.co.y for v in bm.verts]
cx = round((min(xs) + max(xs)) / 2, 2); cy = round((min(ys) + max(ys)) / 2, 2)
bm.verts.index_update(); bm.faces.index_update()
col = bm.loops.layers.float_color.get('Col'); lava = bm.faces.layers.float.get('lava')
V, T, C, LV = [], [], [], []
for v in bm.verts:
    V += [round((v.co.x - cx) * 100), round((v.co.y - cy) * 100), round(v.co.z * 100)]
for f in bm.faces:
    T += [l.vert.index for l in f.loops]
    c = [sum(l[col][k] for l in f.loops) / 3 for k in range(3)] if col else [0.5, 0.5, 0.5]
    C += [max(0, min(255, round(x * 255))) for x in c]
    if lava and f[lava] > 0.5:
        LV.append(f.index)
json.dump({'source': 'Blender Island_terrain', 'offset': [cx, cy], 'unit': 'cm', 'verts': V, 'tris': T, 'cols': C, 'lava': LV},
          open(os.path.join(OUT, 'island.json'), 'w'), separators=(',', ':'))

trees = {}
for c in bpy.data.collections['FreshGrass_Trees'].children_recursive:
    if not c.name.endswith('_grown'):
        continue
    objs = list(c.objects); org = objs[0].location.copy()
    P, CC = [], []
    for o in objs:
        b = bmesh.new(); b.from_object(o, dg); b.transform(o.matrix_world); bmesh.ops.triangulate(b, faces=b.faces[:])
        mats = o.data.materials
        for f in b.faces:
            m = mats[f.material_index] if mats else None
            node = m.node_tree.nodes.get('Principled BSDF') if m and m.use_nodes else None
            bc = node.inputs['Base Color'].default_value if node else (m.diffuse_color if m else (0.5, 0.5, 0.5, 1))
            for l in f.loops:
                P += [round((l.vert.co.x - org.x) * 100), round((l.vert.co.y - org.y) * 100), round((l.vert.co.z - org.z) * 100)]
            CC += [max(0, min(255, round(bc[k] * 255))) for k in range(3)]
        b.free()
    trees[c.name.replace('_grown', '')] = {'pos': P, 'cols': CC}
json.dump({'source': 'Blender FreshGrass_Trees *_grown', 'unit': 'cm', 'note': 'non-indexed triangles, one linear rgb per triangle', 'trees': trees},
          open(os.path.join(OUT, 'trees.json'), 'w'), separators=(',', ':'))
print('exported to', OUT)
