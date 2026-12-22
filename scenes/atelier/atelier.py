"""Original 16 figure set. Run from Blender 5.3 with --python atelier.py.
Dimensions are drawing units, feet at zero. Author in right-handed X-right,
Y-up, Z-toward camera, then convert to Blender coordinates on output.
"""
import bpy,json,math,random,sys
from pathlib import Path
from math import sin,cos,pi,tau
from mathutils import Vector as V, Euler, Matrix
from mathutils.bvhtree import BVHTree
path=Path(__file__).parent
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
import runpy
fabric=runpy.run_path(str(path/'fabric.py'))
linen_map=fabric['bake'](path.parents[1])
scale=.00545
gold='edac43';light='ffda75';bronze='a06428';hide='834426';dark='48281f';sole='32201c';ivory='ffe3b0';linen='eed0a3';ink='24151a';wool='fff0d3';navy='323450';steel='a4a8ae';teal='388e88';D='cloth'
# name, complexion, hair, cloth, head roll, body angle, boot stance, head width
spec=[
('Pip','a45732','392128','317572',.077,.36,35,102),
('Finn','ffb979','b65520','ffb522',.085,.30,36,101),
('Jun','ffbe89','231b22','d55440',.09,.40,34,101),
('Moss','994523','40201a','82912b',.11,.48,34,101),
('Bea','ab5833','3d2228','79456b',.148,.49,34,99),
('Sol','76391f','f5ca98','b63825',.105,.36,37,106),
('Wren','ffaf78','b8481c','858747',.143,.44,31,96),
('Kit','ffb77d','241b23','34477f',.108,.43,35,102),
('Zuri','854122','ffecd1','373052',.12,.46,35,97),
('Ash','ffb479','332529','e7761c',.127,.37,35,104),
('Mina','da7838','32202a','8b284a',.135,.51,32,99),
('Rio','d98044','d95450','548063',.166,.35,36,101),
('Nell','ffb479','c86123','7595b4',.142,.59,32,99),
('Oak','8f4928','261c20','4c5f32',.128,.41,37,103),
('Lumi','ffb586','965685','ac6c9c',.102,.40,30,99),
('Theo','ba6530','321f21','963029',.139,.47,36,101)]
def rot(x=0,y=0,z=0):return Euler((x,y,z),'XYZ').to_matrix()
def signed(v,p):return math.copysign(abs(v)**p,v)
def begin(tag,origin):
 global verts,faces,ids,pivot,part
 verts=[];faces=[];ids=[];pivot=V(origin);part=tag
def face(c,indices):
 if c not in colors:colors.append(c)
 faces.append(tuple(indices));ids.append(colors.index(c))
def join(c,loops,cap=True):
 if cap:face(c,loops[0][::-1])
 for a,b in zip(loops,loops[1:]):
  for j in range(len(a)):face(c,(a[j-1],a[j],b[j],b[j-1]))
 if cap:face(c,loops[-1])
def ring(points):
 start=len(verts);verts.extend(points);return list(range(start,len(verts)))
def shell(c,rows,n=12,p=.8,tilt=0):
 # rows = height, x radius, z radius, optional x/z center
 loops=[]
 for row in rows:
  y,w,d,*off=row;x,z=off or (0,0)
  loops.append(ring([V((x+w*signed(cos(t),p),y+tilt*w*cos(t),z-d*signed(sin(t),p))) for t in (tau*j/n for j in range(n))]))
 join(c,loops)
def block(c,pos,size,bevel=2,angles=(0,0,0)):
 w,h,d=[x/2 for x in size];r=min(bevel,w*.84,h*.84,d*.84)
 mat=rot(*angles);a=V(pos);ls=[]
 for y,W,L,R in [(-h,w-r,d-r,r*.22),(-h+r,w,d,r),(h-r,w,d,r),(h,w-r,d-r,r*.22)]:
  R=min(W*.7,L*.7,R)
  coords=[(-W+R,L),(W-R,L),(W,L-R),(W,-L+R),(W-R,-L),(-W+R,-L),(-W,-L+R),(-W,L-R)]
  ls.append(ring([a+mat@V((x,y,z)) for x,z in coords]))
 join(c,ls)
def orb(c,pos,size,k=9):
 w,h,d=[a/2 for a in size];x,y,z=pos
 shell(c,[(y+h*sin(t),w*cos(t),d*cos(t),x,z) for t in (-1.34,-.81,-.32,.22,.73,1.31)],k,1)
def pipe(c,points,r,n=8,oval=1,cap=True):
 pts=list(map(V,points));loops=[];u=None
 for j,pt in enumerate(pts):
  f=(pts[min(j+1,len(pts)-1)]-pts[max(j-1,0)]).normalized()
  if u is None:u=V((1,0,0)) if abs(f.x)<.94 else V((0,0,1))
  v=f.cross(u).normalized();u=v.cross(f).normalized()
  radius=r[j] if isinstance(r,(list,tuple)) else r
  loops.append(ring([pt+radius*(u*cos(t)+v*(oval*sin(t))) for t in (tau*q/n for q in range(n))]))
 join(c,loops,cap)
def dot(c,x,y,z,r,h=2):pipe(c,[(x,y,z-h/2),(x,y,z+h/2)],r,14)
def hoop(c,x,y,z,r,t=1.5,ratio=1):
 pipe(c,[(x+r*cos(j*tau/16),y+ratio*r*sin(j*tau/16),z) for j in range(17)],t,6,cap=False)
def star(x,y,z,r,c=gold):
 rim=ring([V((x+sin(t)*w,y+cos(t)*w,z)) for t,w in [(j*pi/5,r if j%2==0 else .44*r) for j in range(10)]])
 tip=len(verts);verts.append(V((x,y,z+1.6)))
 for j in range(10):face(c,(tip,rim[j],rim[j-1]))
 face(c,rim)
def leaf(c,a,b,r):
 u=V(a);v=V(b);pipe(c,[u,u.lerp(v,.35)+V((0,4,0)),u.lerp(v,.67)+V((0,4,0)),v],[1,r,r*.79,.35],7,.42)
def turn(start,center,m):
 a=V(center)
 for j in range(start,len(verts)):verts[j]=a+m@(verts[j]-a)
def finish():
 if part=='head':
  turn(0,(0,212,0),rot(-.052,-.014,roll*.8))
  for q in verts:
   q.y-=4 if i in (0,1,5,6,7,10,11,13,14,15) else 1
   q.x*=.97
 if part=='body':
  for q in verts:
   if q.y>134:q.y+=(q.y-134)*.114
 if part.startswith('leg'):
  for q in verts:
   if q.y<25:q.z+=2
   q.x*=.83 if i==5 and q.y>46 else .94
 geo=bpy.data.meshes.new(name+'.'+part)
 def cv(v):return (v.x*scale,-v.z*scale,v.y*scale)
 geo.from_pydata([cv(v-pivot) for v in verts],[],faces);geo.update()
 cloth_ids={j for j in set(ids) if colors[j] in fabric['panels'](part)}
 for j,c in enumerate(colors):geo.materials.append(surface(dye if c==D else c,j in cloth_ids))
 geo.polygons.foreach_set('material_index',ids)
 obj=bpy.data.objects.new(part+' — '+name,geo);col.objects.link(obj)
 obj.parent=parent;obj.location=cv(pivot);obj['joint']=part
 geo.calc_loop_triangles()
 if cloth_ids:textiles[part]=fabric['tailor'](geo,part,verts,i,cloth_ids)
 def pack(v):return [round(t*scale*10000) for t in v]
 parts[part]=[pack(pivot),[a for v in verts for a in pack(v-pivot)],[a for tri in geo.loop_triangles for a in (*tri.vertices,tri.material_index)]]
materials={}
def surface(c,fabric_panel=False):
 key=c,fabric_panel
 if key in materials:return materials[key]
 m=bpy.data.materials.new('Pigment '+c)
 rgba=[(int(c[k:k+2],16)/255)**2.2 for k in (0,2,4)]+[1]
 m.diffuse_color=rgba
 bs=m.node_tree.nodes.get('Principled BSDF')
 bs.inputs['Base Color'].default_value=rgba
 metallic=c in (gold,light,bronze,steel)
 bs.inputs['Roughness'].default_value=.31 if metallic else .73
 if metallic:bs.inputs['Metallic'].default_value=.59
 if c=='fff193':bs.inputs['Emission Color'].default_value=rgba;bs.inputs['Emission Strength'].default_value=2.8
 if fabric_panel:fabric['dress'](m,rgba,linen_map)
 materials[key]=m;return m
def shade():
 if 'draft' in sys.argv:return
 a=[];b=[]
 for obj in parent.children:
  off=len(a);a.extend([v.co+obj.location for v in obj.data.vertices])
  b.extend([tuple(off+j for j in f.vertices) for f in obj.data.polygons])
 tree=BVHTree.FromPolygons(a,b)
 dirs=[]
 for j in range(16):
  y=(j+.5)/8-1;r=math.sqrt(1-y*y);dirs.append(V((r*cos(2.4*j),r*sin(2.4*j),y)))
 for obj in parent.children:
  values=[]
  for v in obj.data.vertices:
   pos=v.co+obj.location+v.normal*.003;shade=0
   for d in dirs:
    w=d.dot(v.normal)
    if w<.04:continue
    distance=tree.ray_cast(pos,d,.104)[3]
    if distance!=None:shade+=w*(1-distance/.104)
   values.append(max(115,255-round(42*shade)))
  parts[obj['joint']].append(values)
def pouch(x,y,z,w=30,c=hide):
 block(c,(x,y,z),(w,w*.85,14),3)
 block('ab6134',(x,y+w*.16,z+8),(w+1,w*.38,5),1)
 block(gold,(x,y,z+12),(6,9,3),1)
def wheel(x,y,z,r):
 hoop(gold,x,y,z,.73*r,.154*r);dot(bronze,x,y,z,.24*r,5)
 for j in range(8):
  a=j*pi/4
  block(gold,(x+sin(a)*.895*r,y+cos(a)*.895*r,z),(.235*r,.317*r,4),.6,(0,0,-a))
  if j%2==0:pipe(gold,[(x,y,z),(x+sin(a)*r*.69,y+cos(a)*r*.69,z)],1.9)
def anchor(x,y,z):
 hoop(gold,x,y+7,z,2.1,1)
 pipe(gold,[(x,y+6,z),(x,y-8,z)],1.45)
 pipe(gold,[(x-5,y+2,z),(x+5,y+2,z)],1.22)
 pipe(gold,[(x-8,y-3,z),(x-5,y-7,z),(x,y-9,z),(x+5,y-7,z),(x+8,y-3,z)],1.4)
def flower(x,y,z,r):
 for j in range(5):orb(wool,(x+r*.62*cos(j*tau/5),y+r*.62*sin(j*tau/5),z),(r*.82,r*.86,r*.48),6)
 dot(gold,x,y,z+2,r*.33)
def shoe(s):
 x=stance*s
 begin('leg_L' if s>0 else 'leg_R',(s*21,81,0))
 short=[48,45,57,51,43,51,47,45,54,51,46,51,44,52,47,49][i]
 trouser=[D,D,'593827','654630','654757','412b26','523523','323253','493142','433337','744339','79472b','88705f',D,'624034','573329'][i]
 pipe(skin if i in (2,3,11,14) else dark,[(x,24,0),(x,short+9,0)],12.3,9)
 shell(trouser,[(short,19,19,x,0),(short+6,20,20,x,0),(short+17,21 if i==4 else 19,19,x*.94,0),(85,19,21,s*21,0),(94,18,19,s*19,0)],10,.58)
 if i in (0,1,7,9,13,15):shell(trouser,[(short-2,20,20,x,0),(short+7,20.5,20.5,x,0)],10,.56)
 j=len(verts)
 shell(sole,[(0,20,27,x,6),(3,21,28,x,6),(7,21,28,x,6)],14,.54)
 shell('75412a',[(6,20,27,x,6),(14,20,27,x,6),(21,19,25,x,6),(25,16,19,x,2),(31,15,16,x,-2),(37,16,16,x,-2)],14,.55)
 shell('512e20',[(31,16,17,x,-2),(39,16.3,17,x,-2)],12,.57)
 block(bronze,(x+8*s,35,15),(10,7,3),1)
 block(dark,(x+8*s,35,17),(6,4,1),.4)
 pipe('996044',[(x-17,8,28),(x-16,19,25),(x-11,23,21),(x+11,23,21),(x+16,19,25),(x+17,8,28)],.88,5)
 turn(j,(x,0,0),rot(0,s*.14,0))
 finish()
# Wrist centres are authored for the props on the reference sheet.
wrists=[((-77,88,17),(69,93,12)),((-72,90,13),(72,98,20)),((-63,103,10),(58,112,37)),((-68,84,21),(58,86,8)),((-68,87,14),(55,99,39)),((-66,87,13),(65,118,25)),((-69,84,21),(59,102,25)),((-67,87,18),(65,119,23)),((-66,97,8),(60,125,34)),((-68,90,13),(65,110,24)),((-74,88,19),(59,123,33)),((-50,108,52),(55,112,48)),((-27,100,59),(58,90,37)),((-70,91,16),(62,113,26)),((-63,83,14),(64,108,25)),((-68,87,12),(67,91,16))]
def sleeve(s):
 shoulder=V((s*36,149,0));hand=V(wrists[i][int(s>0)])
 begin('arm_L' if s>0 else 'arm_R',shoulder)
 elbow=shoulder.lerp(hand,.55)+V((s*5,-4,-7))
 if i in (5,7,8,9,10,11,13,14) and s>0:elbow+=V((0,-10,0))
 if i in (11,12) and s<0:elbow=V((-57,119,26))
 top=[ivory,navy,ivory,'e4c69c','69402c','403338',ivory,ivory,'68452f','504040',ivory,D,D,ivory,ivory,ivory][i]
 long=i in (4,8,11,12)
 end=elbow.lerp(hand,.51) if long else elbow
 pipe(top,[shoulder+V((0,7,0)),shoulder.lerp(elbow,.34),elbow,end] if long else [shoulder+V((0,7,0)),shoulder.lerp(elbow,.34),elbow],[12,17,17,18] if long else [11,17,17],10)
 axis=(hand-elbow if long else elbow-shoulder).normalized()
 pipe(linen,[end-axis*7,end-axis*5,end+axis*6,end+axis*8],[17,20,20,18],10)
 if i==7:
  mid=shoulder.lerp(elbow,.51);pipe(navy,[mid-axis*4,mid+axis*4],17.6,10)
 if i==12:
  mid=elbow.lerp(hand,.1);pipe('cc8180',[mid-axis*7,mid+axis*7],18,10)
 glove=i in (0,5,9,13) or (i==8 and s>0)
 color=hide if glove else skin
 pipe(color if i in (0,5,13) else skin,[end,hand],[13,12],9)
 forward=(hand-elbow).normalized()
 if glove:pipe('875036',[hand-forward*15,hand-forward*4],[16,16],9)
 pipe(color,[hand-forward*10,hand+forward*5,hand+forward*13,hand+forward*16],[13,15,11,7],9)
 orb(color,(hand.x-s*8,hand.y+1,hand.z+10),(13,17,11),7)
 finish()
def skirt(c,r,hem,pleats=12):
 rows=[]
 for y,w in [(hem,r),(hem+4,r-.6),(hem+17,r-5),(96,43),(106,40)]:
  row=[]
  for j in range(pleats*3):
   a=tau*j/(pleats*3)
   radius=w+(1.6 if j%3==1 else 0)
   row.append(V((radius*sin(a),y,(radius*.75+2)*cos(a))))
  rows.append(ring(row))
 join(c,rows)
def mantle(c,bottom,width,sweep,lining):
 rows=[]
 for m in (0,.09,.48,.96,1):
  row=[]
  for j in range(25):
   t=-2.76+5.52*j/24
   w=32+(width-32)*m
   y=162+(bottom-162)*m+abs(t)**3*m*.79
   row.append(V((w*sin(t)+sweep*m*m,y+2*m*cos(t*5),-w*.72*cos(t)-m*23+3*m*sin(t*6))))
  rows.append(ring(row))
 for j in range(4):join(lining if j==3 else c,rows[j:j+2],False)
 back=[]
 for row in rows:back.append(ring([verts[k]+V((0,-1.4,1)) for k in row[::-1]]))
 join(c,back,False)
 for j in (0,-1):pipe(lining,[verts[r[j]] for r in rows],1.6)
def garment():
 begin('body',(0,80,0))
 pipe(skin,[(0,146,0),(0,181,0)],14,12)
 tunic=[ivory,navy,ivory,'816133','654332','3c3031',ivory,ivory,'704431','4b3935',ivory,'efc17d',ivory,ivory,ivory,ivory][i]
 shell(tunic,[(78,43,29),(96,40,28),(118,36,26),(145,42,29),(155,36,24),(161,21,19)],14,.56)
 if i in (0,1,5,6,10,13):
  shell(D,[(75,44,31),(104,40,30),(119,36,29)],12,.52)
  block(D,(0,124,29),(49,34,7),2)
  for s in (-1,1):
   pipe(D,[(s*19,130,33),(s*23,154,22),(s*24,158,5),(s*23,146,-23),(s*19,112,-29)],6,8,.52)
   block(gold,(s*20,136,35),(10,10,3),1.6);dot(light,s*20,136,37,2.4)
  block(D,(0,123,34),(27,17,2),1)
  for s in (-1,1):dot(bronze,s*11,129,36,1.3)
 if i==2:skirt('603a2b',55,62)
 if i==5:
  skirt(D,60,44);pouch(0,76,41,36,'862c21')
  block(gold,(0,73,55),(18,4,3),1);block(gold,(0,68,55),(9,9,3),1)
  for j in range(4):block(linen,(-37+j*3,76,36),(5,47,5),1,(0,0,-.17))
 if i in (6,8,10,12,14):
  hem=[32,29,39,34,32][[6,8,10,12,14].index(i)]
  skirt(ivory if i in (8,14) else D,69,hem,14)
  if i==6:
   for j in range(-4,5):
    a=j*.362;x=63*sin(a);z=51*cos(a)
    if j%2==0:flower(x,47,z,6)
    else:leaf('aab745',(x-6,43,z),(x+6,53,z),3)
  if i==10:
   for j in range(-4,5):
    a=j*.269;pipe(gold,[(65*sin(a-.12),46,52*cos(a-.12)),(65*sin(a),54,52*cos(a)),(65*sin(a+.12),46,52*cos(a+.12))],1.4)
  if i==12:
   for j in range(-4,5):
    for k in range(3):
     a=j*.36;w=66-7*k
     block([D,'e8c797','c77678','859eaf'][(j+k)%4],(w*sin(a),46+19*k,(w*.77+3)*cos(a)),(w*.352,18,3),.65,(-.29,a,0))
     for q in (-.08,.08):dot(ivory,w*sin(a+q),52+19*k,(w*.77+6)*cos(a+q),.94)
  if i==14:
   for side in (-1,1):
    for k in range(5):leaf('de9833',(side*4*k,44+2*k,55-k),(side*(4*k+6),50+3*k,54-k),2.3)
 if i in (3,4,9,11,12,15):
  coat=[D,'71432e','514042',D,D,D][[3,4,9,11,12,15].index(i)]
  for side in (-1,1):
   block(coat,(side*28,119,24),(27,79,14),4,(0,side*.37,-side*.113))
   block(coat,(side*31,90,25),(29,36,11),2,(0,side*.29,-side*.14))
   block(coat,(side*25,145,28),(21,34,8),2,(0,side*.27,-side*.58))
   dot(gold,side*19,129,36,2)
 if i!=11:
  shell(hide if i!=14 else linen,[(97,43,32),(99,44,33),(110,44,33),(112,43,32)],16,.44)
  block(gold,(2,104,35),(23,16,5),2)
  block(dark,(2,104,38),(15,10,3),1);block(gold,(9,104,40),(12,3,2),.5)
  for s in [-1,1]:block(hide if i!=14 else ivory,(s*25,104,32),(6,19,6),1)
 if i==0:
  wheel(-33,84,42,17);hoop(gold,29,106,38,10,2.8)
  for j in range(3):block('3a4b49',(-36+j*7,105,35),(6,14,6),1)
 if i==1:
  pipe('b06b2e',[(-37,84,34),(29,149,32)],6)
  for j in range(11):orb(D,(-35+j*6,86+j*6,36),(12,12,12),6)
  block('253251',(-35,80,42),(27,34,9),3);anchor(-35,80,48)
  for s in (-1,1):block('52433e',(s*29,147,19),(11,35,15),2,(0,0,-s*.2))
 if i==2:
  mantle(D,67,86,-10,'a33b2c')
  for s in (-1,1):
   start=len(verts)
   shell(D,[(118,36,30,s*41,3),(127,34,29,s*35,4),(150,23,25,s*19,9),(165,16,21,s*10,8)],10,.66)
   turn(start,(s*20,154,0),rot(0,0,s*.16))
  pipe(hide,[(-48,77,30),(14,155,37)],6);pouch(-48,73,39,49)
  block('e3a442',(-48,73,54),(26,16,3),2);dot('b9462d',-48,73,57,3)
 if i in (2,3,8):
  dot(bronze,1,149,37,14);dot(gold,1,149,40,12);dot('aa6226',1,149,42,8);star(1,149,45,7,light)
 if i==3:
  mantle(D,61,65,0,'586021')
  pipe(hide,[(-37,95,34),(31,157,31)],4.6)
  pouch(-33,83,29,24);star(-33,85,43,6)
  shell('87502c',[(67,35,23,-36,-46),(128,45,27,-36,-46)],14,.66)
  for j in range(4):shell('a66333',[(72+j*16,37+j*3,26+j,-36,-46),(76+j*16,37+j*3,26+j,-36,-46)],14,.66)
  for x,y,z,r in [(-71,169,-40,24),(-41,150,-56,19),(-78,136,-23,14)]:
   pipe(linen,[(x+6,111,z),(x+5,y-15,z),(x,y,z)],[6,7,5])
   shell('c63725',[(y,r,r,x,z),(y+5,r*.95,r*.95,x,z),(y+r*.78,r*.48,r*.48,x,z),(y+r*.86,r*.21,r*.21,x,z)],12,.96)
   for q in range(6):orb(wool,(x+r*.82*sin(q*1.047),y+.38*r,z+.82*r*cos(q*1.047)),(r*.29,r*.3,r*.28),6)
 if i in (4,9,12):
  c={4:ivory,9:D,12:'6c8899'}[i]
  for j in range(2):
   shell(c,[(144+j*9,43,34),(150+j*9,47,36),(156+j*9,41,33)],13,.63,(-.11 if j==0 else .094))
  shell(c,[(152,46,37),(160,46,37),(165,39,34)],14,.72)
  block(c,(22 if i!=9 else -47,119,34 if i!=9 else -40),(23,72,10),3,(0,0,.24 if i!=9 else -.44))
  pouch(-38,87,26,29)
 if i==6:
  for s in [-1,1]:
   hoop(gold,s*7,99,42,6,1.8,1.24);pipe(gold,[(s*7,94,42),(-s*4,68,53)],1.8)
 if i==7:
  for y in (92,112,132,150):shell(D,[(y,43,32),(y+9,43,32)],12,.52)
  for s in (-1,1):
   pipe(navy,[(s*34,155,12),(s*22,151,31),(0,134,37),(s*14,115,41)],[10,9,6,8],7,.59)
  pouch(-41,92,25,24)
  for j in range(19):
   a=j*tau/19;block('d4913f',(-47+18*sin(a),69+19*cos(a),31),(9,11,8),2,(0,.38,-a+.39))
 if i==8:
  mantle(D,32,89,-41,gold)
  for s in (-1,1):block(D,(s*23,151,24),(53,18,17),4,(0,0,s*.36))
  for j in range(7):
   for t in (1.73,2.14):
    u=.27+j*.102;w=32+57*u
    star(-w*sin(t)-41*u*u,162-130*u+t**3*u*.79,-w*.72*cos(t)-23*u+5,5 if j%2 else 7)
  for j in range(7):
   y=53+j*12;x=-111+j*11
   star(x,y,-14,7 if j%2==0 else 4)
  for q in [-1,1]:block(D,(q*26,149,32),(43,22,12),4,(0,0,q*.36))
  pouch(-25,93,35,21)
 if i==10:
  for side in [-1,1]:block('777236',(side*18,136,35),(12,44,5),2,(0,0,side*.19))
  dot(gold,1,105,41,14);dot('4cb7a5',1,105,45,10)
  for s in (-1,1):
   orb('36bdaf',(s*34,78,40),(20,21,19));pipe(gold,[(s*34,85,40),(s*34,98,40)],5)
   dot(wool,s*34-3,81,49,2)
 if i==11:pouch(-48,73,7,31)
 if i==12:
  pipe(hide,[(19,146,34),(-77,85,13)],5)
  pouch(-85,68,1,60);star(-85,62,17,7)
  for s,c in [(-1,'b96882'),(1,'61adc1')]:
   for k in range(5):pipe(c,[(-85+s*12,81+k*4,1),(-85+s*12,85+k*4,1)],10)
   for y in [80,102]:pipe(gold,[(-85+s*12,y,1),(-85+s*12,y+3,1)],11)
 if i==13:
  for s in [-1,1]:pouch(s*34,88,27,26)
  pipe(gold,[(-28,102,45),(-28,68,45),(-2,68,45),(-28,102,45)],3,5)
 if i==14:
  for s in [-1,1]:block(D,(s*11,146,30),(14,35,10),3,(0,0,s*.56))
  hoop(gold,-25,99,38,6)
  for j in (-1,0,1):pipe(gold,[(-25,94,40),(-29+9*j,68,51),(-29+9*j,61,51)],1.35)
  block(gold,(-29,61,51),(25,4,5),1)
 if i==15:
  for k in range(3):
   y=101+k*15
   block(gold,(0,y,36),(34,2,2),.5)
   for s in [-1,1]:dot(gold,s*16,y,38,3)
  dot(gold,-24,87,41,12);dot(ivory,-24,87,43,9)
  pipe(dark,[(-24,94,45),(-24,87,45),(-19,84,45)],1)
  block(hide,(24,116,-43),(65,66,34),8)
  wheel(76,120,-26,20)
  pipe(gold,[(49,127,-26),(103,183,-26)],6)
  for s in [-1,1]:hoop(gold,103+s*14,183-s*12,-26,16,5,1.15)
 finish()
def lock(c,pts,r=10):pipe(c,pts,[r]*(len(pts)-1)+[r*.52],6,.84)
def goggles(x,y,z,c):
 for side in (-1,1):
  a=len(verts)
  dot(hide,x+side*25,y,z,24,16)
  dot(bronze,x+side*25,y,z+9,22,6)
  dot(c,x+side*25,y,z+13,18,3)
  hoop(light,x+side*25,y,z+15,19,2)
  pipe('91c2bc' if c=='316967' else 'baa2ac',[(x+side*25-11,y+4,z+15),(x+side*25-4,y+11,z+15)],1.26)
  turn(a,(x+side*25,y,z),rot(-.61,side*.37,0))
 block(hide,(x,y,z),(14,7,9),2)
 for side in [-1,1]:
  pipe(hide,[(side*42,y,34),(side*63,y-12,9),(side*58,y-24,-36)],9,6,.46)
  block(gold,(side*64,y-14,4),(5,18,16),2,(.34,0,0))
  block(dark,(side*67,y-14,4),(3,12,10),1,(.34,0,0))
def head():
 begin('head',(0,166,0))
 W=width/2
 shell(skin,[(171,W-11,34),(174,W-4,40),(181,W,44),(238,W,44),(249,W-5,40),(254,W-10,32)],20,.29)
 for s in (-1,1):
  block(skin,(s*W,193,0),(19,25,24),5)
  pipe(ink,[(s*19,199,44),(s*19,202,44),(s*19,210,44),(s*19,213,44)],[2.5,4.5,4.5,2.4],10,.54)
  if i in (5,8,9,10,11,13,15):block(hair if i!=5 and i!=8 else dark,(s*20,221,44),(15,5,4),1.5,(0,0,-s*.067))
  if i in (1,6,12):
   for j in range(5):dot('d27443',s*(26+3*(j%3)),194+j%2*4,43.7,1,.8)
 pipe(ink,[(-8,193,44.5),(-6,190,44.7),(-3,189,44.7),(1,188.6,44.7),(6,190,44.7),(8,193,44.5)],1.15,7)
 # Scalp inside each hairstyle; brimmed heads stop at the seat.
 hat=i in (1,3,4,6,7,9,10,13)
 shell(hair,[(235,53,45),(245,54,46),(250 if hat else 267,47,41),(251 if hat else 274,29,25)],14,.53)
 block(hair,(0,216,-35),(107,68,31),10)
 for s in [-1,1]:block(hair,(s*49,226,1),(14,36,55),4)
 if i==0:
  for s in (-1,1):
   orb(hair,(s*76,244,-11),(87,91,92))
   for j in range(11):
    t=j*tau/11
    block(hair,(s*(74+27*sin(t)),249+34*cos(t),1+7*sin(3*t)),(33,38,40),8,(j*.21,j*.74,j*.73))
   block(hair,(s*45,208,32),(13,74,25),4,(.1,.08,s*.081))
   lock(hair,[(0,256,42),(s*16,242,46),(s*39,231,44)],13)
  goggles(0,266,33,'316967')
 if i in (1,6):
  for j in range(8):
   x=(j-3.5)*(12 if i==1 else 15)
   block(hair,(x,231+5*cos(j*3),39-abs(x)*.21),(21,24,26),4,(.32,.19,j*.27))
  for s in (-1,1):
   for j in range(4):block(hair,(s*53,222-3*j,25-j*18),(19,27,25),5,(.3,.14,-s*.44))
  h=len(verts)
  c=D if i==1 else 'e6ad52'
  if i==1:
   shell(c,[(223,99,84),(227,100,85),(247,78,67),(255,70,62),(288,47,44),(294,25,24)],16,.85)
   shell('ffca4f',[(222,100,85),(225,101,86)],16,.85)
   shell('e19827',[(253,73,65),(257,71,63)],16,.85)
   block('36516c',(-66,262,9),(5,13,28),1,(0,0,-.57))
   for j in [-1,0,1]:orb(gold,(-69,262,10+j*8),(4,4,4))
   for side in (-1,1):
    pipe('d98a22',[(side*21,291,18),(side*38,252,55),(side*56,224,69)],1)
    for k in range(3):block(hair,(side*50,212+k*6,17-k*16),(17,18,18),4,(.34,k,.56))
   turn(h,(0,245,0),rot(-.167,0,.142))
  else:
   shell(c,[(242,116,96),(247,117,97),(253,85,75),(254,65,56),(284,54,49),(295,31,29)],24,.99)
   shell(hide,[(253,68,61),(267,63,56)],20,.98)
   for j in range(24):
    t=j*tau/24
    pipe('c08535',[(77*cos(t),247,67*sin(t)),(115*cos(t),244,95*sin(t))],.89,5)
   for j in range(4):leaf('708237',(-53,261,40),(-89+14*j,288-j*5,42),8)
   flower(-44,270,49,16);flower(-67,263,36,11)
   turn(h,(0,250,0),rot(-.25,0,.116))
   for s in [-1,1]:lock(hair,[(s*37,248,35),(s*49,220,43),(s*47,202,45),(s*61,184,47),(s*52,167,47),(s*56,160,52)],7)
   for j in range(7):
    block(hair,(-52-5*j+4*(-1)**j,214-16*j,-17),(34-j,31-j,35-j),7,(.17,j*.42,.55*(-1)**j))
   block(gold,(-86,110,-17),(24,10,26),3)
   for s in [-1,1]:block(hair,(-90+s*9,99,-18),(16,21,24),4,(.22,.25,s*.57))
 if i==2:
  for j in range(13):
   t=-1.98+3.96*j/12
   lock(hair,[(26*sin(t),274,-24*cos(t)),(54*sin(t),249,-51*cos(t)),(62*sin(t),204,-57*cos(t)),(74*sin(t),169,-61*cos(t))],19)
  shell(hair,[(248,65,56),(263,58,51),(279,35,33),(282,17,14)],16,.76)
  for s in (-1,1):
   lock(hair,[(s*38,252,31),(s*49,211,36),(s*51,171,33)],13)
   pipe(D,[(s*22,281,0),(s*60,252,6),(s*70,208,-6),(s*79,195,-26)],8,6,.6)
  for j in range(4):
   x=(j-1.5)*23
   lock(hair,[(x*.58,270,26),(x*.89,250,47),(x,226+(5 if j==2 else 0),51)],14)
  pipe(D,[(-68,212,-35),(-69,220,1),(-63,238,28),(-42,253,41)],7,7,.55)
  block('da8544',(-47,250,45),(32,22,5),2,(0,0,.24))
  dot('b63328',-47,250,49,3)
 if i==3:
  # Open hood is a band with thickness around a recessed face.
  section=[(-62,172),(-72,197),(-68,238),(-42,270),(0,291),(41,269),(64,240),(68,196),(56,170),(0,154)]
  rings=[]
  for size,z in [( .66,-78),(.93,-59),(1,-7),(1,37),(.98,51),(.905,52),(.9,18)]:
   rings.append(ring([V((x*size,219+(y-219)*size,z)) for x,y in section[::-1]]))
  join(D,rings,False);face(D,rings[0][::-1])
  for j in range(5):
   x=(j-2)*17
   block(hair,(x,239+4*cos(3*j),44),(22,21,24),5,(.37,.28,.16*j))
  pipe('587022',[(-14,274,-8),(-19,297,-10)],3)
  leaf('88b72a',(-19,297,-9),(-53,297,-5),10);leaf('93bb25',(-19,297,-9),(6,312,-9),9)
 if i==4:
  shell(D,[(245,68,60),(264,61,55),(287,41,37),(294,19,18)],14,.83)
  for s in [-1,1]:
   lock(hair,[(s*4,253,43),(s*32,238,44),(s*50,215,35),(s*53,181,31)],14)
   block(D,(s*69,211,-5),(26,87,72),8,(.25,.04,s*.29))
   for j in range(7):block(ivory,(s*(61+j*4),244-j*12,44-j*4),(15,17,15),4)
   for j in range(4):block(ivory,(s*84,168,12-14*j),(20,14,18),4)
  goggles(0,257,45,'735070')
  for j in range(5):block(hair,(-53-j*14,183-j*12,-42),(30-2*j,29-2*j,28),6,(.14,j*.5,(-1)**j*.67))
  block(D,(-113,131,-43),(13,13,18),4)
  block(hair,(-124,124,-43),(24,25,27),5,(0,.24,-.34))
 if i in (5,11,15):
  for j in range(25):
   t=j*2.4;radius=math.sqrt((j+.5)/25)
   x=57*radius*cos(t);z=51*radius*sin(t)
   y=285-41*radius**2+rng.uniform(-6,6)
   block(hair,(x,y,z),(26,27,26),5.4,(rng.random(),t,rng.random()))
  for side in (-1,1):
   for j in range(5):block(hair,(side*53,233+7*cos(j*4),32-j*18),(26,31,25),5,(.15,j,.49))
  if i==15:goggles(0,268,49,'343343')
  if i==11:hoop(gold,-57,185,16,8,2)
 if i in (7,9,13):
  for s in [-1,1]:
   for k in range(4):
    lock(hair,[(s*45,229,14-k*14),(s*54,218,23-k*17),(s*(64+5*(k%2)),209,27-k*18)],10)
  for j in range(5):
   x=(j-2)*20
   lock(hair,[(x-5,239,27),(x,228,39),(x+(-1)**j*7,223+3*sin(3*j+1),46)],10)
  c=D if i==7 else ('443335' if i==9 else 'a8432c')
  shell(c,[(234,62,56),(242,68,59),(266,78,64,-9,0),(281,64,55,-11,-4),(292,33,26,-9,-5)],14,.75,.085)
  shell('312431',[(235,63,57),(244,67,59)],14,.73,.067)
  if i==7:
   dot(navy,24,256,58,21,6);hoop('3c3a57',24,256,62,19,2);anchor(24,256,65)
   for j in range(3):block(D,(-77,219-j*8,-29),(9,53,7),1,(0,.1,-.54-j*.26))
  else:
   shell(c,[(237,56,35,4,43),(242,59,37,4,43),(249,52,29,4,39)],16,.81,.068)
  if i==9:
   for j in range(6):dot('b57e5f',-32+3*sin(j),190+4*cos(j),43.4,2.5,1.3)
  if i==13:
   for side in [-1,1]:
    x=side*20
    pipe(gold,[(x-13,192,50),(x+13,192,50),(x+13,219,50),(x-13,219,50),(x-13,192,50)],2.3,6)
    pipe(bronze,[(side*33,212,51),(side*59,215,21),(side*59,211,-2)],2.5)
   block(gold,(0,207,51),(14,4,4),1)
   pipe('efa72e',[(-58,203,2),(-84,231,13)],4.4)
   pipe(ivory,[(-84,231,13),(-90,237,16)],[4.4,.4])
 if i==8:
  for j in range(8):
   a=j*.81
   lock(hair,[(-21,258,-25),(-53+25*sin(a),284+25*cos(a),-14),(-83+25*sin(a),266+26*cos(a),-32),(-83+23*sin(a),218+54*cos(a),-38)],10)
  pipe(hide,[(-34,263,-19),(-42,271,-18)],32)
  for j in range(8):
   x=j*14-48
   lock(hair,[(-27,261,-14),(x*.9,269,17),(x,246,41),(x*1.27,223 if abs(x)<32 else 174,32)],10)
  for j in [-1,1]:
   dot(gold,54*j,181,14,4)
  pipe(gold,[(-82,239,0),(-87,191,0)],1.7)
  star(-87,181,0,14)
 if i==10:
  for side in (-1,1):
   for j in range(3):
    lock(hair,[(side*35,249,21-j*17),(side*55,221,24-j*27),(side*49,184,14-j*30),(side*69,157,-3-j*31),(side*53,130,-17-j*23),(side*77,111,-24-j*27)],16)
   hoop(gold,side*52,179,26,10,2.66)
  shell(D,[(236,67,59),(257,69,62,-4,0),(281,51,48,-12,0),(288,24,19,-14,-8)],16,.85,.247)
  for j in range(3):dot(gold,-55+j*13,228+j*8,60,6)
  for side in [-1,1]:
   lock(hair,[(side*10,252,44),(side*28,238,50),(side*51,225,47),(side*59,202,36)],10)
  block(D,(-58,220,-45),(38,49,39),7,(.15,.42,.71))
 if i==12:
  orb(hair,(-46,259,-48),(91,85,81),11)
  for j in range(7):
   t=j*tau/7
   block(hair,(-52+28*cos(t),257+28*sin(t),-49),(32,36,64),8,(0,.2,t))
  for s in [-1,1]:
   lock(hair,[(1,267,28),(s*29,245,45),(s*53,218,32),(s*59,188,28),(s*51,171,22)],14)
   block(D,(-68,216,-61),(15,84,12),2,(0,.27,-.32+s*.19))
  orb(ivory,(-60,240,-53),(41,35,37))
 if i==14:
  for s in [-1,1]:
   for j in range(7):
    a=j*tau/7
    block(hair,(s*71+18*cos(a),255+19*sin(a),-6),(31,31,55),7,(0,.2,a))
   orb(hair,(s*71,255,1),(47,47,63))
   block(gold,(s*53,251,16),(10,32,14),3)
   block(hair,(s*48,210,30),(19,82,28),4,(0,0,s*.081))
   block(D,(s*78,209,-21),(12,72,8),2,(0,.22,s*.39))
  for j in range(5):block(hair,((j-2)*19,244,40),(21,39,22),4,(.19,.01,.08))
  shell(ivory,[(270,22,21),(288,26,22)])
  for j in range(6):orb(wool,(19*cos(j*1.047),292,16*sin(j*1.047)),(29,31,27))
 finish()
def accessory():
 begin('prop',(0,0,0))
 if i==0:
  pipe(steel,[(-72,64,28),(-95,117,25)],8,7)
  pipe('686570',[(-75,69,34),(-92,112,32)],3,6)
  pipe(steel,[(-114,132,25),(-106,115,25),(-90,113,25),(-84,120,25),(-84,139,25)],[4,9,10,9,4],7)
 if i==1:
  shell(steel,[(24,25,24,86,17),(29,27,26,86,17),(74,34,32,86,17),(77,32,31,86,17)])
  for y,w in [(28,27),(52,31),(73,35)]:shell('c7c0ad',[(y,w,w,86,17),(y+4,w,w,86,17)])
  dot(dark,86,70,37,2)
  pipe(steel,[(56,71,17),(63,93,15),(72,100,16),(101,96,23),(116,71,21)],2.6)
  orb('728090',(94,79,22),(14,32,14))
  for s in [-1,1]:leaf(steel,(92,88,22),(91+s*16,106,22),6)
 if i==2:
  j=len(verts)
  block('ffdf99',(62,131,45),(55,39,4),2)
  pipe('c48140',[(35,150,48),(62,128,48),(89,150,48)],.91,5)
  dot('bd4328',62,128,50,7,3);hoop('e66b38',62,128,52,5,1.1)
  turn(j,(62,130,44),rot(0,-.18,.34))
 if i==3:
  pouch(-47,93,21,17)
 if i==4:
  pipe(hide,[(51,92,44),(73,156,39)],4)
  for s in (-1,1):
   a=ring([V((72,157,39)),V((72+s*61,127,45)),V((72+s*17,116,43)),V((72,120,44))])
   face(ivory,a);face(ivory,a[::-1])
   for v in (a[1],a[2],a[3]):pipe('a9602a',[verts[a[0]],verts[v]],2.3)
   pipe(hide,[verts[v] for v in a[1:]],2.2)
  orb(bronze,(72,157,40),(11,12,10))
 if i in (5,13):
  pipe(hide,[(56,91,25),(88,166,26)],7)
  j=len(verts)
  block(steel if i==5 else 'c48750',(80,174,26),(67,32,36),4)
  for s in [-1,1]:
   block('af7742' if i==13 else bronze,(80+s*29,174,26),(6,34,37),1.6)
   if i==5:
    for q in (-1,1):dot(gold,80+s*23,174+q*8,45,2)
  turn(j,(80,174,26),rot(.04,.18,-.37))
  for v in verts[j:]:v.x+=14;v.y-=5
 if i==6:
  shell('bb8436',[(57,24,22,78,32),(60,25,23,78,32),(105,22,20,78,32)])
  for y in [57,104]:shell(gold,[(y,25,23,78,32),(y+3,25,23,78,32)])
  pipe('c9933d',[(55+42*j/10,104+24*sin(pi*j/10),32) for j in range(11)],3.3)
  pipe('b78132',[(92,72,32),(119,106,32),(130,115,32)],[9,6,12])
  flower(77,81,56,9)
 if i==7:
  axis=V((.669,-.52,.53)).normalized();a=V((44,139,14))
  for j in range(5):pipe(gold if j%2==0 else dark,[a+axis*(j*16),a+axis*((j+1)*16)],9+j*1.72,12)
  pipe(ink,[a+axis*80,a+axis*81],12,14)
 if i==8:
  hoop(bronze,64,115,38,12,3);orb('ffba32',(64,74,38),(61,60,61),16)
  for y in [42,98]:shell(bronze,[(y,19,19,64,38),(y+7,20,20,64,38)])
  dot('fff193',64,74,69,17);dot('ffb52e',70,77,71,14);star(75,77,74,5,wool)
  for j in range(5):star(49+7*j,62+j%2*20,65,2.5,wool)
 if i==9:
  pipe(dark,[(48,25,26),(87,166,25)],4)
  for j in range(38):
   a=j*tau/38
   pipe('312326',[(87,166,25),(87+36*cos(a),166+34*sin(a),25+7*sin(5*a))],[1,3],5)
 if i==10:
  orb('65dfcf',(62,136,39),(48,41,46),14)
  pipe('c2e0d9',[(62,147,39),(62,167,39)],9,12)
  pipe(hide,[(62,165,39),(62,175,39)],10)
  for x,y in [(51,138),(57,129),(68,135)]:dot(wool,x,y,60,2)
 if i==11:
  for j in range(11):block('8b273d' if j%2==0 else dark,(-32+j*6,110,54),(7,53-j%2*7,39-j%2*7),1)
  for s in [-1,1]:
   block('994521',(s*39,110,54),(17,61,44),4)
   for x in (34,45):block(gold,(s*x,110,78),(4,57,3),1)
   for j in range(5):dot(gold,s*39,92+j*9,78,1.4)
 if i==12:
  block('97aac1',(-24,103,54),(38,14,32),3,(0,.24,.46))
 if i==14:
  j=len(verts);orb('e1923b',(69,142,36),(38,113,36),13)
  for k in range(3):block('ffca73',(69,145+k*15,53),(22,5,6),2,(0,0,.32))
  shell(ivory,[(79,14,12,69,36),(134,25,21,69,36)])
  for q in range(3):leaf('b96d2b',(66,98+7*q,55),(76,106+7*q,55),3)
  turn(j,(69,111,36),rot(0,.05,-.36))
 if i==15:pipe(gold,[(-24,99,44),(-20,110,42)],1.25)
 finish()
result=[]
draft='draft' in sys.argv
for i,(name,skin,hair,dye,roll,yaw,stance,width) in enumerate(spec):
 rng=random.Random(i+463)
 colors=[];parts={};textiles={}
 col=bpy.data.collections.new(name);sc.collection.children.link(col)
 parent=bpy.data.objects.new(name,None);col.objects.link(parent)
 parent.location=((i%4-1.5)*1.57,0,(1.5-i//4)*1.92-.83)
 parent.rotation_euler.z=yaw
 shoe(-1);shoe(1);garment();sleeve(-1);sleeve(1);head();accessory();shade()
 result.append(dict(name=name,palette=colors,parts=parts,textiles=textiles,base=dye,angle=yaw))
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
 lamp.location=loc;lamp.rotation_euler=(-V(loc)).to_track_quat('-Z','Y').to_euler()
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
for j,row in enumerate(spec):
 x=(j%4-1.5)*1.57;y=(1.5-j//4)*1.92-.83
 txt=bpy.data.curves.new('Caption','FONT')
 txt.body=row[0];txt.size=.201;txt.align_x='CENTER';txt.align_y='CENTER'
 if facefont:txt.font=facefont
 txt.materials.append(surface('0c3c39'))
 ob=bpy.data.objects.new(row[0]+' title',txt);studio.objects.link(ob)
 ob.location=(x,0,y-.105);ob.rotation_euler.x=pi/2
 mesh=bpy.data.meshes.new('Footfall')
 mesh.from_pydata([(-.69,0,-.036),(.69,0,-.036),(.69,0,.036),(-.69,0,.036)],[],[(0,1,2,3)])
 ob=bpy.data.objects.new(row[0]+' contact',mesh);studio.objects.link(ob);ob.location=(x,.32,y+.003)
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
 reference=bpy.data.images.load(str(path.parents[1]/'site'/'villagers.png'));reference.pack();reference.use_fake_user=True
sc.render.filepath=str(path/('Draft.png' if draft else 'Atelier.png'))
if not draft:bpy.ops.wm.save_as_mainfile(filepath=str(path/'Atelier.blend'),compress=True)
bpy.ops.render.render(write_still=True)
