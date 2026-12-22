"""Cycles fabric bake. R = thread relief, G = soil, B = pale road dust."""
import bpy
from math import sin,cos

def graph(tree):
 def node(kind,label,x,y,**attrs):
  n=tree.nodes.new('ShaderNode'+kind)
  n.label=label;n.location=(x,y)
  for key,val in attrs.items():setattr(n,key,val)
  return n
 def connect(n,*args):
  for socket,value in zip(n.inputs,args):
   if isinstance(value,bpy.types.NodeSocket):tree.links.new(value,socket)
   elif value is not None:socket.default_value=value
  return n.outputs[0] if n.outputs else None
 def math(op,a,b,x,y,label=''):
  return connect(node('Math',label,x,y,operation=op),a,b)
 return node,connect,math

def bake(path):
 sc=bpy.context.scene
 sc.render.engine='CYCLES';sc.cycles.samples=1
 sc.render.bake.margin=0
 bpy.ops.mesh.primitive_plane_add()
 card=bpy.context.object
 recipe=bpy.data.materials.new('Loom • fabric bake source')
 recipe.use_fake_user=True
 card.data.materials.append(recipe)
 nt=recipe.node_tree;nt.nodes.clear()
 node,wire,math=graph(nt)
 uv=node('TexCoord','Cloth coordinates',-1400,300).outputs['UV']
 def noise(label,size,y,detail=3):
  n=node('TexNoise',label,-1100,y)
  n.inputs['Scale'].default_value=size;n.inputs['Detail'].default_value=detail
  n.inputs['Roughness'].default_value=.67
  return wire(n,uv)
 def band(a,b,y,f):
  return wire(node('MapRange','Break up the edges',-810,y,clamp=True),f,a,b,0,1)
 threads=[]
 for axis,y in [('X',1200),('Y',790)]:
  n=node('TexWave','Warp' if axis=='X' else 'Weft',-1100,y,bands_direction=axis)
  n.inputs['Scale'].default_value=62
  n.inputs['Distortion'].default_value=1.35
  n.inputs['Detail Scale'].default_value=5
  wire(n,uv);threads.append(n.outputs['Fac'])
 cross=math('MULTIPLY',*threads,-815,1200,'Interlaced yarn')
 yarn=math('MULTIPLY',cross,.48,-585,1150)
 fibre=math('MULTIPLY',noise('Cotton slubs',320,378,1),.76,-585,800)
 thread=math('ADD',yarn,fibre,-335,990,'Woven surface')
 soil=band(.53,.69,-36,noise('Dry earth',18,-36,6))
 grit=band(.62,.75,-452,noise('Scattered grit',162,-452,1))
 dirt=math('MAXIMUM',soil,grit,-545,-55,'Soil flecks')
 chalk=band(.55,.706,-870,noise('Powder',28,-870,5))
 cloud=band(.37,.6,-1280,noise('Patchiness',8,-1280))
 dust=math('MULTIPLY',chalk,cloud,-545,-875,'Soft dust')
 packed=wire(node('CombineColor','Weave / soil / dust',-75,320),thread,dirt,dust)
 emission=wire(node('Emission','Unlit data',160,320),packed)
 wire(node('OutputMaterial','',400,320),emission)
 canvas=bpy.data.images.new('Trail linen • packed masks',1024,1024,alpha=False)
 canvas.colorspace_settings.name='Non-Color'
 target=node('TexImage','Cycles bake target',-75,-235,image=canvas)
 nt.nodes.active=target
 bpy.ops.object.bake(type='EMIT')
 canvas.filepath_raw=str(path/'site'/'trail-linen.png')
 canvas.file_format='PNG';canvas.save();canvas.pack()
 bpy.data.objects.remove(card,do_unlink=True)
 return canvas

def dress(m,rgba,canvas):
 m.name='Trail linen • '+m.name.split()[-1]
 nt=m.node_tree
 node,wire,math=graph(nt)
 bs=nt.nodes.get('Principled BSDF');bs.location=(670,300)
 nt.nodes.get('Material Output').location=(1030,300)
 bs.inputs['Roughness'].default_value=.87
 bs.inputs['Sheen Weight'].default_value=.075
 uv=node('UVMap','Cut panels',-1420,360,uv_map='Tailoring')
 image=wire(node('TexImage','Cycles • weave, earth, dust',-1210,360,image=canvas),uv.outputs[0])
 sep=node('SeparateColor','Fabric masks',-880,360);wire(sep,image)
 r,g,b=sep.outputs
 wear=node('Attribute','Hem, knee and cuff wear',-895,-45,attribute_name='Wear').outputs['Fac']
 def blend(label,base,col,mask,x):
  return wire(node('MixRGB',label,x,420),mask,base,col)
 grain=math('ADD',.82,math('MULTIPLY',r,.36,-660,690),-420,690)
 pigment=wire(node('MixRGB','Dye and yarn',-190,420,blend_type='MULTIPLY'),1,rgba,grain)
 earth=math('MULTIPLY',math('MULTIPLY',g,wear,-645,185),.31,-412,185,'Earth strength')
 dust=math('MULTIPLY',math('MULTIPLY',b,wear,-645,-50),.15,-412,-50,'Dust strength')
 stained=blend('Dry soil',pigment,(.105,.046,.017,1),earth,40)
 color=blend('Pale dust',stained,(.57,.356,.161,1),dust,264)
 nt.links.new(color,bs.inputs['Base Color'])
 bump=node('Bump','Raised threads',285,-80)
 bump.inputs['Strength'].default_value=.21;bump.inputs['Distance'].default_value=.00095
 nt.links.new(r,bump.inputs['Height']);nt.links.new(bump.outputs['Normal'],bs.inputs['Normal'])

# The same pigments can also occur on faces and tools. Only tag garment panels.
def panels(part):
 if part.startswith('leg'):return set('cloth 593827 654630 654757 412b26 523523 323253 493142 433337 744339 79472b 88705f 624034 573329'.split())
 if part.startswith('arm'):return {'cloth','ffe3b0','eed0a3','323450','e4c69c','69402c','403338','68452f','504040','cc8180'}
 if part=='body':return set('cloth ffe3b0 eed0a3 323450 816133 654332 3c3031 704431 4b3935 efc17d 603a2b e8c797 c77678 859eaf 71432e 514042 a33b2c 586021 6c8899 777236'.split())
 return set()

def tailor(geo,part,verts,index,fabric_ids):
 uv=geo.uv_layers.new(name='Tailoring')
 attr=geo.attributes.new('Wear','FLOAT','POINT')
 # Tailored falloff. Keep the top of each garment mostly clean.
 for v,p in zip(attr.data,verts):
  if part.startswith('arm'):amount=.12+.48*max(0,min(1,(147-p.y)/28))
  elif part.startswith('leg'):amount=.2+.8*max(0,min(1,(84-p.y)/26))
  else:
   hem={2:64,3:64,5:44,6:32,8:29,10:39,12:34,14:32}.get(index,75)
   amount=.095+.87*max(0,min(1,(hem+40-p.y)/40))**1.45
  v.value=round(amount*255)/255
 # Project each cloth panel in rest space. Preserve shared UVs across triangulation.
 for poly in geo.polygons:
  if poly.material_index not in fabric_ids:continue
  x,y,z=map(abs,poly.normal)
  for loop in poly.loop_indices:
   p=verts[geo.loops[loop].vertex_index]
   u,v=(p.x,p.z) if z>max(x,y) else ((p.z,p.y) if x>y else (p.x,p.y))
   u=(u+146+28*sin(index*3.48))/320
   v=(v+93+33*cos(index*2.39))/320
   uv.data[loop].uv=(round(u*4096)/4096,round(v*4096)/4096)
 # Sparse export. Non-fabric triangles carry no texture data.
 out=[]
 for j,tri in enumerate(geo.loop_triangles):
  if tri.material_index not in fabric_ids:continue
  out.append(j)
  for loop in tri.loops:
   out.extend(round(t*4096) for t in uv.data[loop].uv)
   out.append(round(attr.data[geo.loops[loop].vertex_index].value*255))
 return out
