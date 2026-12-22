import bpy
from pathlib import Path
sc=bpy.context.scene
path=Path(__file__).parent
assert any(im.packed_file and im.name.startswith('Trail linen') for im in bpy.data.images)
assert len([o for o in sc.objects if o.type=='MESH' and o.data.uv_layers.get('Tailoring')])==80
names=['Pip','Wren','Sol']
for col in sc.collection.children:
 if col.name not in names:col.hide_render=True
 else:
  actor=bpy.data.objects[col.name]
  actor.location=((names.index(col.name)-1)*1.23,0,0)
  actor.rotation_euler.z=.22
cam=sc.camera
cam.data.ortho_scale=3.62
cam.location=(0,-14,1.127)
sc.render.resolution_x=2280
sc.render.resolution_y=743
sc.cycles.samples=20
sc.render.filepath=str(path/'Clothing.png')
bpy.ops.render.render(write_still=True)
