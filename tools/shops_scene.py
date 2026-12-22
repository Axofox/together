"""One Blender file with both shops: moving parts and plants animated, a golden-hour scene and a night scene.

Run after: python3 tools/shops.py --only workshop,toolshop,coin --macro --shots paint --views hero --blend --out /tmp/shops
Then:      python3 tools/shops_scene.py /tmp/shops [--render]    writes both-shops.blend (and day.png, night.png)
"""
import math
import os
import sys

import bpy
from mathutils import Vector
from PIL import Image

OUT = sys.argv[1]
GAP, END = 11, 240                                       # metres between the shops; frames in the loop
PLANTS = ('leaf', 'sprout', 'petal')


def family(o): return [o] + [c for x in o.children for c in family(x)]


def bring(name, x):
    """The building and its lamps from its own file, in its own collection."""
    with bpy.data.libraries.load(os.path.join(OUT, name + '.blend')) as (src, dst): dst.objects = list(src.objects)
    got = [o for o in dst.objects if o]
    root = next(o for o in got if o.type == 'EMPTY' and o.parent is None)
    keep = family(root) + [o for o in got if o.type == 'LIGHT' and o.data.type == 'POINT']
    col = bpy.data.collections.new({'toolshop': 'Crank & Spanner', 'workshop': 'Knot & Plank', 'coin': 'Coin'}[name])
    bpy.context.scene.collection.children.link(col)
    for o in keep: col.objects.link(o)
    for o in keep:
        if o.parent is None: o.location.x += x
    for o in got:
        if o not in keep: bpy.data.objects.remove(o)
    return root, col


def animate(root):
    """Loops of whole turns and slow swings, so frame 240 meets frame 1."""
    edit = bpy.context.preferences.edit
    for o in family(root):
        if o.type != 'MESH': continue
        name = o.name.split('.')[0]
        turns = {'saw': (0, 8), 'flywheel': (0, 3), 'gear': (1, 1)}.get(name)
        if turns:
            edit.keyframe_new_interpolation_type = 'LINEAR'
            for f, a in ((1, 0), (END + 1, turns[1] * 2 * math.pi)): o.rotation_euler[turns[0]] = a; o.keyframe_insert('rotation_euler', index=turns[0], frame=f)
        edit.keyframe_new_interpolation_type = 'BEZIER'
        swing = {'swing': (1, .07, 4), 'board': (0, .09, 6), 'vane': (2, .7, 2)}.get(name)
        if swing:
            ax, a, n = swing
            for i in range(n * 2 + 1):
                o.rotation_euler[ax] = (a if i % 2 else -a) * (1 if i % 4 < 2 else .6); o.keyframe_insert('rotation_euler', index=ax, frame=1 + END * i / (n * 2))
            o.rotation_euler[ax] = -a; o.keyframe_insert('rotation_euler', index=ax, frame=END + 1)
        if name == 'piston':
            y = o.location.y
            for i in range(7): o.location.y = y + (.1 if i % 2 else -.1); o.keyframe_insert('location', index=1, frame=1 + END * i / 6)
        green = {i for i, s in enumerate(o.material_slots) if s.material.name.split('.')[0] in PLANTS}
        if green:                                         # the wind bends every leaf by how far it is from its root
            me, uv = o.data, o.data.uv_layers['UVMap'].uv
            o.shape_key_add(name='Basis'); keys = [o.shape_key_add(name='Wind ' + c) for c in 'AB']
            for p in me.polygons:
                if p.material_index not in green: continue
                for li, vi in zip(p.loop_indices, p.vertices):
                    w = uv[li].vector.y ** 2; c = me.vertices[vi].co
                    phase = c.x * 1.7 + c.y * 1.3 + c.z * .8
                    for k, q in zip(keys, (math.sin(phase), math.cos(phase))): k.data[vi].co = c + Vector((.09 * w * q, .045 * w * q, 0))
            for k, off in zip(keys, (0, 1)):
                k.slider_min = -1
                for i in range(17): k.value = round(math.sin((i + off) * math.pi / 2), 3); k.keyframe_insert('value', frame=1 + END * i / 16)


def sky(name, low, mid, top, strength):
    w = bpy.data.worlds.new(name); w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; bg.inputs[1].default_value = strength
    geo, sep, ramp = (nt.nodes.new('ShaderNode' + n) for n in ('TexCoord', 'SeparateXYZ', 'ValToRGB'))
    nt.links.new(geo.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs[2], ramp.inputs[0]); nt.links.new(ramp.outputs[0], bg.inputs[0])
    e = ramp.color_ramp.elements; e[0].position, e[0].color = 0, (*low, 1); e[1].position, e[1].color = .75, (*top, 1); e.new(.22).color = (*mid, 1)
    return w


def main():
    bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, 'toolshop.blend'))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'both-shops.blend'))      # a file cannot be brought into itself
    day = bpy.context.scene; day.name = 'Golden hour'
    old = [o for o in day.objects if o.type == 'EMPTY' and o.parent is None][0]
    for o in family(old) + [o for o in day.objects if o.type == 'LIGHT' and o.data.type == 'POINT']: bpy.data.objects.remove(o)
    bpy.data.orphans_purge(do_recursive=True)
    cols = []
    for name, x in (('toolshop', 0), ('workshop', GAP), ('coin', 5.6)):
        root, col = bring(name, x); cols.append(col); animate(root)
        if name == 'coin':
            root.location.z, root.location.y = -4.4, -3.2
            c = root.children[0]; bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
            for f, a in ((1, 0), (END + 1, 4 * math.pi)): c.rotation_euler[2] = a; c.keyframe_insert('rotation_euler', index=2, frame=f)
    for im in list(bpy.data.images):                       # the shared painted maps only once
        base, _, num = im.name.rpartition('.')
        if num.isdigit() and base in bpy.data.images: im.user_remap(bpy.data.images[base])
    bpy.data.orphans_purge(do_recursive=True)
    for im in list(bpy.data.images):                       # packed as webp: the file stays small enough to send
        if not im.packed_file: continue
        raw = os.path.join(OUT, 'pack.png'); open(raw, 'wb').write(im.packed_file.data)
        web = os.path.join(OUT, im.name.split('.')[0] + '.webp'); Image.open(raw).convert('RGB').save(web, quality=94, method=4); cs = im.colorspace_settings.name
        im.unpack(method='REMOVE'); im.filepath = web; im.source = 'FILE'; im.reload(); im.colorspace_settings.name = cs; im.pack(); os.remove(raw); os.remove(web)
    cam, t = day.camera, Vector((5.4, 0, 2.5)); a, e = math.radians(-14), math.radians(11)
    cam.location = t + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * 30
    cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler()
    night = bpy.data.scenes.new('Night')
    for c in cols: night.collection.children.link(c)
    for o in day.collection.objects:
        if o.type in ('CAMERA', 'MESH'): night.collection.objects.link(o)
    night.camera = cam; night.world = sky('Night sky', (.12, .075, .25), (.07, .05, .20), (.018, .018, .085), .75)
    moon = bpy.data.lights.new('Moon', 'SUN'); moon.energy, moon.color, moon.angle = .8, (.50, .56, 1), .1
    m = bpy.data.objects.new('Moon', moon); m.rotation_euler = (math.radians(48), 0, math.radians(40)); night.collection.objects.link(m)
    for s in (day, night):
        s.frame_start, s.frame_end, s.render.fps = 1, END, 24; s.frame_set(20)
        s.render.engine = 'BLENDER_EEVEE'; s.render.resolution_x, s.render.resolution_y = 1500, 760
        s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'
    night.view_settings.exposure = 1.0
    for sc in bpy.data.screens:
        for ar in sc.areas:
            for v in ar.spaces:
                if v.type == 'VIEW_3D': v.shading.type = 'RENDERED'; v.overlay.show_relationship_lines = False
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'both-shops.blend'), compress=True)
    if '--render' in sys.argv:
        for s, f in ((day, 'day'), (night, 'night')):
            s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 32; s.cycles.use_denoising = True; s.render.filepath = os.path.join(OUT, f + '.png')
            bpy.ops.render.render(write_still=True, scene=s.name)


main()
