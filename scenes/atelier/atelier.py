"""Build the textured game models and studio scene from the original lineup.
Islanders.blend is the editable mesh source. Atelier.blend is the staged render.
Run Blender in background with --factory-startup --python scenes/atelier/atelier.py.
"""
import bpy,json,math,runpy,sys
from mathutils import Vector
from math import pi
from pathlib import Path

path=Path(__file__).resolve().parent
draft='draft' in sys.argv
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
result=json.loads((path/'palettes.json').read_text())
names=[m['name'] for m in result]
gold,steel='ffb538','91aab2'
fabric=runpy.run_path(str(path/'fabric.py'))
linen_map=fabric['bake'](path.parents[1])
materials={}
def surface(c,fabric_panel=False):
 key=c,fabric_panel
 if key in materials:return materials[key]
 m=bpy.data.materials.new('Pigment '+c)
 rgba=[(int(c[k:k+2],16)/255)**2.2 for k in (0,2,4)]+[1]
 m.diffuse_color=rgba
 bs=m.node_tree.nodes.get('Principled BSDF')
 bs.inputs['Base Color'].default_value=rgba
 metallic=c in (gold,steel)
 bs.inputs['Roughness'].default_value=.31 if metallic else .73
 if metallic:bs.inputs['Metallic'].default_value=.59
 if c=='fff193':bs.inputs['Emission Color'].default_value=rgba;bs.inputs['Emission Strength'].default_value=2.8
 if fabric_panel:fabric['dress'](m,rgba,linen_map)
 materials[key]=m;return m
# Load only the original collections. Rebuilding bevels can change triangulation.
with bpy.data.libraries.load(str(path/'Islanders.blend')) as (source,dest):
 dest.collections=names.copy()
def xyz(v):return [round(q*10000) for q in (v.x,v.z,-v.y)]
for i,model in enumerate(result):
 name=model['name']
 col=bpy.data.collections[name]
 sc.collection.children.link(col)
 root=col.objects[name]
 root.location=((i%4-1.5)*1.57,0,(1.5-i//4)*1.92-.83)
 root.rotation_euler.z=model['angle']=.35
 parts=model['parts']={}
 textiles=model['textiles']={}
 for part in ('leg_R','arm_R','leg_L','arm_L','body','head','prop'):
  obj=col.objects[name+' '+part]
  obj['joint']=part
  mesh=obj.data
  allowed=fabric['panels'](part)
  cloth=set()
  for j in range(len(mesh.materials)):
   c=model['palette'][j]
   if c in allowed:cloth.add(j)
   mesh.materials[j]=surface(model['base'] if c=='cloth' else c,j in cloth)
  mesh.calc_loop_triangles()
  parts[part]=[xyz(obj.location),[q for v in mesh.vertices for q in xyz(v.co)],
               [q for tri in mesh.loop_triangles for q in (*tri.vertices,tri.material_index)]]
  if cloth:
   points=[Vector((v.x,v.z,-v.y))/.00545 for v in (vert.co+obj.location for vert in mesh.vertices)]
   textiles[part]=fabric['tailor'](mesh,part,points,i,cloth)
print('New geometry:',sum(len(o.data.polygons) for o in sc.objects if o.type=='MESH'),'faces',flush=True)
if not draft:(path.parents[1]/'site'/'islanders.json').write_text(json.dumps(result,separators=(',',':')))
def add(obj):sc.collection.objects.link(obj);return obj
cam=add(bpy.data.objects.new('Lineup',bpy.data.cameras.new('Studio')))
cam.data.type='ORTHO';cam.data.ortho_scale=7.95;cam.location=(0,-14,.63);cam.rotation_euler.x=math.radians(87.5)
sc.camera=cam;sc.render.engine='CYCLES';sc.cycles.samples=4 if draft else 12;sc.cycles.use_denoising=True;sc.cycles.max_bounces=2
sc.render.resolution_x=1120 if draft else 1680;sc.render.resolution_y=1400 if draft else 2100;sc.render.resolution_percentage=100
sc.world=bpy.data.worlds.new('Morning');sc.world.color=(.76,.655,.54)
for loc,power,color in [((4,-6,5),670,(1,.91,.79)),((-5,-5,2),260,(1,.79,.69)),((2,-5,-3),265,(1,.875,.76)),((-3,2,6),1100,(1,.77,.53))]:
 lamp=add(bpy.data.objects.new('Softbox',bpy.data.lights.new('Softbox','AREA')))
 lamp.data.energy=power;lamp.data.size=5;lamp.data.color=color
 lamp.location=loc;lamp.rotation_euler=(-Vector(loc)).to_track_quat('-Z','Y').to_euler()
bpy.ops.mesh.primitive_plane_add(size=24,location=(0,2,0),rotation=(pi/2,0,0))
wall=bpy.context.object;wall.name='Backdrop';wall.visible_diffuse=False
mat=bpy.data.materials.new('Vanilla studio');tree=mat.node_tree;em=tree.nodes.new('ShaderNodeEmission')
em.inputs[0].default_value=(1,.72,.47,1);em.inputs[1].default_value=4.4
tree.links.new(em.outputs[0],tree.nodes.get('Material Output').inputs[0]);wall.data.materials.append(mat)
# Separate studio lettering and ground shadows, never exported as player meshes.
studio=bpy.data.collections.new('Sheet typography and contact shadows');sc.collection.children.link(studio)
fontpath=Path('C:/Windows/Fonts/georgiab.ttf')
facefont=bpy.data.fonts.load(str(fontpath)) if fontpath.exists() else bpy.data.fonts.get('Bfont Regular')
if fontpath.exists():facefont.pack()
sc.render.film_transparent=False
for j,title in enumerate(names):
 x=(j%4-1.5)*1.57;y=(1.5-j//4)*1.92-.83
 txt=bpy.data.curves.new('Caption','FONT')
 txt.body=title;txt.size=.201;txt.align_x='CENTER';txt.align_y='CENTER'
 if facefont:txt.font=facefont
 txt.materials.append(surface('0c3c39'))
 ob=bpy.data.objects.new(title+' title',txt);studio.objects.link(ob)
 ob.location=(x,0,y-.105);ob.rotation_euler.x=pi/2
 mesh=bpy.data.meshes.new('Footfall')
 mesh.from_pydata([(-.69,0,-.036),(.69,0,-.036),(.69,0,.036),(-.69,0,.036)],[],[(0,1,2,3)])
 ob=bpy.data.objects.new(title+' contact',mesh);studio.objects.link(ob);ob.location=(x,.32,y+.003)
 if j==0:
  sh=bpy.data.materials.new('Faded contact');nt=sh.node_tree
  def node(k):return nt.nodes.new('ShaderNode'+k)
  tex=node('TexCoord');dist=node('VectorMath');dist.operation='DISTANCE';dist.inputs[1].default_value=(.5,.5,.5)
  nt.links.new(tex.outputs['Generated'],dist.inputs[0])
  ramp=node('MapRange');ramp.inputs[2].default_value=.49;ramp.inputs[3].default_value=.58;ramp.inputs[4].default_value=1
  nt.links.new(dist.outputs['Value'],ramp.inputs[0])
  trans=node('BsdfTransparent');nt.links.new(ramp.outputs[0],trans.inputs[0]);nt.links.new(trans.outputs[0],nt.nodes.get('Material Output').inputs[0])
 mesh.materials.append(sh)
sc.view_settings.look='AgX - Medium High Contrast'
for a in bpy.context.screen.areas:
 if a.type=='VIEW_3D':
  sp=a.spaces.active;sp.shading.color_type='MATERIAL';sp.shading.show_cavity=True;sp.overlay.show_overlays=False
  sp.region_3d.view_perspective='CAMERA'
if not draft:
 # Keep the sheet on hand in the scene without covering the models.
 reference=bpy.data.images.load(str(path.parents[1]/'site'/'villagers.webp'));reference.pack();reference.use_fake_user=True
sc.render.filepath=str(path/('Draft.png' if draft else 'Atelier.png'))
if not draft:bpy.ops.wm.save_as_mainfile(filepath=str(path/'Atelier.blend'),compress=True)
bpy.ops.render.render(write_still=True)
