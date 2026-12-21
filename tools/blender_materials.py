"""Blender material sheet: the look the game kit is modelled on, clean (top) and aged (bottom).

  python3 tools/blender_materials.py 0      wood, stone, plaster, roof tiles   -> /tmp/materials_0.png
  python3 tools/blender_materials.py 1      grass, paper, copper, water        -> /tmp/materials_1.png
  optional: size (1 = 1600 px wide, default .6) and samples (default 12)

Runs headless (pip install --break-system-packages bpy). Each material is one function that builds nodes:
a height H (0 = gap, 1 = top), a colour and a roughness go into finish(), which adds the painted depth
and, when A = 1, the aging layer. Copy a function to try a new material, then rebuild it as repeating
textures in tools/material_kit.py for the game.
"""
import sys
import bpy,math,numpy as np
from mathutils import Vector
S=bpy.context.scene
def reset():
    global S
    bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
    S.render.engine='CYCLES';S.cycles.device='CPU'
    S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True
    bg=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground')
    bg.inputs[0].default_value=(.62,.72,.95,1);bg.inputs[1].default_value=.55
    return S
def sun(rot,e,ang=.03,col=(1,.86,.68)):
    l=bpy.data.lights.new('s','SUN');l.energy=e;l.angle=ang;l.color=col
    o=bpy.data.objects.new('s',l);o.rotation_euler=[math.radians(a) for a in rot];S.collection.objects.link(o);return o
def cam(loc,to,ortho=None,lens=50):
    c=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',c);o.location=loc
    o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    if ortho:c.type='ORTHO';c.ortho_scale=ortho
    else:c.lens=lens
    S.collection.objects.link(o);S.camera=o
def mat(name):
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;nt.nodes.clear()
    o=nt.nodes.new('ShaderNodeOutputMaterial');p=nt.nodes.new('ShaderNodeBsdfPrincipled')
    nt.links.new(p.outputs['BSDF'],o.inputs['Surface']);return m,nt,p,o
def render(path,w,h,s=64):
    S.render.resolution_x=w;S.render.resolution_y=h;S.cycles.samples=s;S.cycles.use_denoising=True
    S.render.filepath=path;S.render.image_settings.file_format='PNG';bpy.ops.render.render(write_still=True)
S=reset()
class N:
    def __init__(s,name):s.m,s.nt,s.p,s.o=mat(name);s.co=s('TexCoord').outputs['Object']
    def __call__(s,t,_in={},**kw):
        n=s.nt.nodes.new('ShaderNode'+t)
        for k,v in kw.items():setattr(n,k,v)
        for k,v in _in.items():s.set(n.inputs[k],v)
        return n
    def set(s,i,v):
        if isinstance(v,bpy.types.NodeSocket):s.nt.links.new(v,i)
        else:i.default_value=v
    def P(s,**k):
        for a,v in k.items():s.set(s.p.inputs[a.replace('_',' ')],v)
    def map(s,sc,rot=(0,0,0)):return s('Mapping',{'Vector':s.co,'Scale':sc,'Rotation':rot}).outputs[0]
    def noise(s,sc,det=4,vec=None,dist=0,rough=.5):return s('TexNoise',{'Vector':vec or s.co,'Scale':sc,'Detail':det,'Distortion':dist,'Roughness':rough}).outputs[0]
    def ramp(s,f,stops):
        r=s('ValToRGB',{0:f});e=r.color_ramp.elements
        while len(e)<len(stops):e.new(.5)
        for x,(p,c) in zip(e,stops):x.position=p;x.color=(*((c,)*3 if isinstance(c,(int,float)) else c),1)
        return r.outputs[0]
    def mix(s,a,b,f,mode='MIX'):
        n=s('Mix',data_type='RGBA',blend_type=mode);s.set(n.inputs[0],f);c=[i for i in n.inputs if i.type=='RGBA'];
        for i,v in zip(c,(a,b)):s.set(i,(*v,1) if isinstance(v,tuple) else v)
        return [o for o in n.outputs if o.type=='RGBA'][0]
    def math(s,op,a,b=0):return s('Math',{0:a,1:b},operation=op).outputs[0]
    def bump(s,h,d,st=1):s.set(s.p.inputs['Normal'],s('Bump',{'Height':h,'Distance':d,'Strength':st}).outputs[0])
A=0
def box(n):  # u,v per face: sides (x+y,z), top (x,y)
    s=n('SeparateXYZ',{0:n.co}).outputs;nz=n('SeparateXYZ',{0:n('TexCoord').outputs['Normal']}).outputs[2]
    top=n.math('GREATER_THAN',nz,.72);inv=n.math('SUBTRACT',1,top)
    nx=n.math('GREATER_THAN',n.math('ABSOLUTE',n('SeparateXYZ',{0:n('TexCoord').outputs['Normal']}).outputs[0]),.7071)
    side=n.math('ADD',n.math('MULTIPLY',s[1],nx),n.math('MULTIPLY',s[0],n.math('SUBTRACT',1,nx)))
    u=n.math('ADD',n.math('MULTIPLY',s[0],top),n.math('MULTIPLY',side,inv));v=n.math('ADD',n.math('MULTIPLY',s[1],top),n.math('MULTIPLY',s[2],inv))
    return u,v,top,nz,s[2],nx
def xyz(n,a,b=0,c=0):return n('CombineXYZ',{0:a,1:b,2:c}).outputs[0]
def mul(n,*a):
    r=a[0]
    for x in a[1:]:r=n.math('MULTIPLY',r,x)
    return r
def finish(n,c,H,rough,dist,metal=0,dirt=(.075,.048,.028),dust=(.62,.52,.38),dustk=.75,wear=None,moss=0,cav=.30,wearm=0,**kw):
    c=n.mix(c,n.ramp(H,[(0,cav),(.45,.86),(1,1.12)]),1.,'MULTIPLY')
    u,v,top,nz,z,nx=n.b
    if A:
        big=n.noise(1.9,5,None,.4,.62);mid=n.noise(5.5,6,None,.6,.68);fine=n.noise(26,3)
        bev=n('Bevel',{'Radius':.13},).outputs[0];dot=n('VectorMath',{0:bev,1:n('NewGeometry').outputs['True Normal']},operation='DOT_PRODUCT').outputs['Value']
        edge=n.ramp(dot,[(.90,1.),(.985,0.)])
        ao=n('AmbientOcclusion',{'Distance':.5}).outputs[1]
        # dirt settles in the gaps
        gap=n.math('MULTIPLY',n.ramp(H,[(.15,1.),(.62,0.)]),n.ramp(mid,[(.25,.55),(.5,1.)]))
        c=n.mix(c,dirt,mul(n,gap,.85))
        # blotches and grime rising from the ground
        c=n.mix(c,n.mix(c,(.42,.33,.24),1.,'MULTIPLY'),n.ramp(big,[(.50,0.),(.66,.62)]))
        gr=n.math('ADD',n.math('MULTIPLY',z,-.75),n.math('MULTIPLY',mid,.9));gm=n.ramp(gr,[(.58,0.),(1.02,.88)]);c=n.mix(c,dirt,gm)
        # rain streaks below the top edge
        st=n.noise(1,4,xyz(n,n.math('MULTIPLY',u,8),0,n.math('MULTIPLY',z,.7)),0,.6);sm=mul(n,n.ramp(st,[(.53,0.),(.68,.6)]),n.ramp(z,[(.05,0.),(.75,1.)]),n.math('SUBTRACT',1,top));c=n.mix(c,dirt,sm)
        wm=mul(n,edge,n.ramp(mid,[(.44,0.),(.54,1.)]))
        if wear:c=n.mix(c,wear,mul(n,wm,.85))
        if moss:
            mm=mul(n,n.ramp(n.math('ADD',n.math('MULTIPLY',nz,.32),n.math('ADD',mid,n.math('MULTIPLY',n.math('SUBTRACT',.6,H),.28))),[(.78,0.),(.88,1.)]),moss);c=n.mix(c,n.ramp(fine,[(.3,(.06,.10,.02)),(.7,(.24,.31,.07))]),mm)
        dm=mul(n,n.ramp(nz,[(.25,0.),(.95,1.)]),n.ramp(n.math('ADD',mid,n.math('MULTIPLY',fine,.25)),[(.44,.15),(.72,1.)]),dustk);c=n.mix(c,dust,dm)
        cover=n.math('MINIMUM',1,n.math('ADD',n.math('ADD',dm,gm),gap));rough=n.math('MAXIMUM',rough,n.math('MULTIPLY',cover,.92))
        if metal!=0:metal=n.math('MULTIPLY',metal,n.math('SUBTRACT',1,cover))
        H=n.math('ADD',H,n.math('MULTIPLY',mid,.16))
    n.P(Base_Color=c,Roughness=rough,Metallic=metal,**kw);n.bump(H,dist);return n.m
def new(name):n=N(name);n.b=box(n);return n
def wood():
    n=new('wood');u,v,top,nz,z,nx=n.b;pz=n.math('MULTIPLY',n.math('ADD',v,1),2.35);idx=n.math('FLOOR',pz);fr=n.math('FRACT',pz)
    rnd=n('TexWhiteNoise',{'W':n.math('ADD',idx,n.math('MULTIPLY',top,7))},noise_dimensions='1D').outputs[0]
    g=n.noise(1.7,6,xyz(n,n.math('ADD',u,mul(n,rnd,9)),mul(n,rnd,30),n.math('MULTIPLY',v,9)),1.1,.62)
    gap=n.ramp(n.math('PINGPONG',fr,.5),[(.025,0.),(.075,.62),(.19,1.)])
    crack=n.ramp(n.noise(1.3,3,xyz(n,n.math('ADD',u,mul(n,rnd,17)),mul(n,rnd,12),n.math('MULTIPLY',v,15)),.4),[(.31,0.),(.36,1.)])
    c=n.mix(n.ramp(g,[(.3,(.16,.065,.025)),(.5,(.38,.185,.08)),(.72,(.60,.34,.165))]),n.ramp(rnd,[(0,.62),(1,1.08)]),1.,'MULTIPLY')
    H=mul(n,gap,n.math('ADD',.55,n.math('ADD',mul(n,g,.35),mul(n,crack,.18))))
    return finish(n,c,H,n.ramp(g,[(.3,.8),(.7,.55)]),.13,wear=(.62,.44,.27),dustk=.55,moss=.35)
def stone():
    n=new('stone');off=n('VectorMath',{0:n.co,1:(3.3,1.7,5.2)},operation='ADD').outputs[0];v=n.mix(off,n('TexNoise',{'Vector':n.co,'Scale':1.8}).outputs[1],.10)
    vor=n('TexVoronoi',{'Vector':v,'Scale':1.75,'Randomness':.72},feature='DISTANCE_TO_EDGE').outputs[0];id=n('TexVoronoi',{'Vector':v,'Scale':1.75,'Randomness':.72}).outputs[1]
    f=n.ramp(vor,[(.025,0.),(.09,.55),(.17,.85),(.32,1.)]);f.node.color_ramp.interpolation='EASE';ns=n.noise(5,6,None,.2,.6)
    c=n.mix(n.ramp(n('SeparateColor',{0:id}).outputs[0],[(.1,(.27,.25,.24)),(.5,(.42,.37,.31)),(.9,(.56,.49,.39))]),n.ramp(ns,[(.3,.74),(.7,1.08)]),1.,'MULTIPLY')
    return finish(n,c,mul(n,f,n.math('ADD',.72,mul(n,ns,.4))),.88,.17,moss=.95,wear=(.62,.57,.49),dustk=.45,cav=.2)
def plaster():
    n=new('plaster');b=n.noise(1.9,4,n.map((1,1,2.6),(.5,.3,0)),.8);f=n.noise(9,4);H=n.math('ADD',.15,n.math('ADD',mul(n,b,.75),mul(n,f,.18)))
    c=n.ramp(b,[(.3,(.74,.67,.54)),(.7,(.88,.83,.72))])
    if A: # chips show the stone-coloured layer beneath
        k=n.ramp(n.noise(1.75,5,xyz(n,n.math('ADD',u0(n),4),n.math('ADD',n.b[1],2),n.b[5]),.5,.55),[(.60,1.),(.625,0.)]);c=n.mix(n.ramp(f,[(.3,(.30,.20,.13)),(.7,(.47,.33,.22))]),c,k);H=mul(n,H,n.math('ADD',.35,mul(n,k,.65)))
    return finish(n,c,H,.93,.12,dirt=(.17,.115,.07),wear=(.52,.38,.26),dustk=.45,moss=.3,cav=.62)
def u0(n):return n.b[0]
def tiles():
    n=new('tiles');u,v,*_=n.b;rh=.36;w=n.math('ADD',v,mul(n,n.noise(2.2,2),.09));row=n.math('FLOOR',n.math('DIVIDE',w,rh));y=n.math('FRACT',n.math('DIVIDE',w,rh))
    x=n.math('ADD',n.math('DIVIDE',u,.40),mul(n,n.math('FLOORED_MODULO',row,2),.5));fx=n.math('FRACT',x);id=n('TexWhiteNoise',{'Vector':xyz(n,n.math('FLOOR',x),row)},noise_dimensions='2D').outputs[0]
    dx=n.math('MULTIPLY',n.math('ABSOLUTE',n.math('SUBTRACT',fx,.5)),2) # rounded lower edge
    lipy=n.math('SUBTRACT',y,mul(n,n.math('POWER',dx,3),.30));body=n.ramp(lipy,[(0.0,0.),(.07,1.),(.95,.42)]);seam=n.ramp(dx,[(.86,1.),(.97,.12)])
    H=mul(n,body,seam,n.math('ADD',.8,mul(n,id,.25)));c=n.mix(n.ramp(id,[(0,(.34,.09,.04)),(.5,(.52,.155,.06)),(1,(.66,.25,.10))]),n.ramp(n.noise(7,5),[(.3,.75),(.7,1.05)]),1.,'MULTIPLY')
    return finish(n,c,H,.72,.15,wear=(.72,.38,.22),moss=.8,dustk=.5,cav=.15)
def grass():
    n=new('grass');bl=n.noise(3.2,5,n.map((8,8,1.2)),.7,.66);cl=n('TexVoronoi',{'Vector':n.co,'Scale':4.5},feature='SMOOTH_F1').outputs[0];big=n.noise(1.6,3)
    H=n.math('SUBTRACT',n.math('ADD',mul(n,bl,1.15),.25),mul(n,cl,.75));c=n.mix(n.ramp(bl,[(.32,(.07,.16,.025)),(.52,(.22,.38,.07)),(.7,(.52,.62,.16))]),n.ramp(big,[(.35,(.70,.86,.6)),(.65,(1.05,1.,.78))]),1.,'MULTIPLY')
    if A:c=n.mix(c,n.ramp(bl,[(.3,(.20,.13,.04)),(.7,(.58,.45,.18))]),n.ramp(n.noise(2.3,4),[(.50,0.),(.62,.8)]))
    return finish(n,c,H,.9,.16,dustk=.15,cav=.42,Sheen_Weight=.3)
def paper():
    n=new('paper');u,v,*_=n.b;f=n.noise(30,3,n.map((1,1,.35),(0,0,.6)),1.5);b=n.noise(2.2,4);wv=n.mix(n.co,n('TexNoise',{'Vector':n.co,'Scale':1.6}).outputs[1],.25)
    def crease(sc,o):return n.math('ABSOLUTE',n.math('SUBTRACT',n('TexNoise',{'Vector':n('VectorMath',{0:n.co,1:(o,o*2,3)},operation='ADD').outputs[0],'Scale':sc,'Detail':1.5}).outputs[0],.5))
    fold=n.math('MULTIPLY',n.ramp(n.math('ABSOLUTE',n.math('SUBTRACT',u,.05)),[(0,.35),(.03,1.)]),n.ramp(n.math('ABSOLUTE',n.math('ADD',v,.08)),[(0,.35),(.03,1.)]))
    H=n.math('ADD',n.math('ADD',mul(n,crease(1.7,1),1.2),mul(n,crease(3.1,5),.5)),n.math('ADD',mul(n,fold,.22),mul(n,f,.05)))
    c=n.mix(n.ramp(b,[(.3,(.70,.55,.34)),(.6,(.86,.75,.55))]),n.ramp(f,[(.35,.90),(.6,1.)]),1.,'MULTIPLY')
    if A:
        rg=n('TexVoronoi',{'Vector':n.mix(n.co,n('TexNoise',{'Vector':n.co,'Scale':2.5}).outputs[1],.18),'Scale':.95}).outputs[0];c=n.mix(c,(.33,.19,.08),n.ramp(rg,[(.40,.18),(.455,.65),(.475,0.)]))
    return finish(n,c,H,.95,.16,dirt=(.36,.22,.10),wear=(.36,.22,.11),dustk=.25,cav=.74)
def copper():
    n=new('copper');u,v,top,nz,z,nx=n.b;ham=n('TexVoronoi',{'Vector':n.co,'Scale':5.5},feature='SMOOTH_F1').outputs[0]
    pu=n.math('SUBTRACT',n.math('FRACT',n.math('DIVIDE',n.math('ADD',u,.85),.425)),.5);pv=n.math('SUBTRACT',n.math('ABSOLUTE',v),.62)
    r=n.math('SQRT',n.math('ADD',n.math('POWER',mul(n,pu,.425),2),n.math('POWER',pv,2)));riv=n.ramp(r,[(0,1.),(.055,.75),(.075,0.)]);seam=n.ramp(n.math('ABSOLUTE',n.math('SUBTRACT',n.math('ABSOLUTE',v),.47)),[(.0,0.),(.03,1.)])
    H=n.math('ADD',mul(n,seam,.45),n.math('ADD',mul(n,riv,.5),mul(n,ham,.16)));c=n.ramp(ham,[(.1,(.74,.29,.13)),(.6,(.92,.44,.22))]);m=1.;ro=n.ramp(n.noise(7,5),[(.3,.17),(.7,.36)])
    if A:
        ring=n.ramp(r,[(.07,.35),(.16,0.)]);p=n.ramp(n.math('ADD',n.noise(2.6,6,None,.6,.66),n.math('ADD',ring,mul(n,n.math('SUBTRACT',1,seam),.25))),[(.55,0.),(.66,1.)]);c=n.mix(n.mix(c,(.42,.33,.30),1.,'MULTIPLY'),n.ramp(n.noise(9,5),[(.3,(.10,.30,.25)),(.7,(.33,.60,.49))]),p);m=n.math('SUBTRACT',1,p);ro=n.math('MAXIMUM',n.math('ADD',ro,.16),mul(n,p,.85))
    return finish(n,c,H,ro,.085,metal=m,wear=(.95,.52,.28),dustk=.3,cav=.45)
def water():
    n=new('water');wv=n.mix(n.co,n('TexNoise',{'Vector':n.co,'Scale':1.6}).outputs[1],.3);e=n('TexVoronoi',{'Vector':wv,'Scale':2.1},feature='SMOOTH_F1').outputs[0];rp=n.noise(2.6,2,None,.7)
    c=n.ramp(e,[(.15,(.006,.10,.17)),(.45,(.02,.30,.34)),(.62,(.16,.58,.54))]);foam=n.ramp(e,[(.60,0.),(.70,.8)]);c=n.mix(c,(.82,.95,.90),foam)
    if A:c=n.mix(n.mix(c,(.62,.62,.34),.8,'MULTIPLY'),n.ramp(n.noise(12,4),[(.3,(.09,.14,.03)),(.7,(.26,.33,.09))]),n.ramp(n.noise(2.4,5,None,.6),[(.56,0.),(.62,.9)]))
    n.P(Base_Color=c,Roughness=.06 if not A else n.ramp(n.noise(2.4,5,None,.6),[(.56,.12),(.62,.6)]),Coat_Weight=.5);n.bump(n.math('ADD',mul(n,rp,.7),mul(n,e,.5)),.13);return n.m
from mathutils import Matrix
part=int(sys.argv[1]);q=float(sys.argv[2]) if len(sys.argv)>2 else .6;fs=((wood,stone,plaster,tiles),(grass,paper,copper,water))[part]
for a in(0,1):
    A=a
    for i,f in enumerate(fs):
        bpy.ops.mesh.primitive_cube_add(size=1.7);o=bpy.context.object;bv=o.modifiers.new('b','BEVEL');bv.width=.15;bv.segments=5;bpy.ops.object.shade_smooth()
        o.matrix_world=Matrix.Translation(((i-1.5)*2.5,0,-a*2.75))@Matrix.Rotation(math.radians(26),4,'X')@Matrix.Rotation(math.radians(38),4,'Z');o.data.materials.append(f());o.visible_shadow=False;o.visible_glossy=False;o.visible_diffuse=False
bpy.ops.mesh.primitive_plane_add(size=60,location=(0,2.6,-1.4),rotation=(math.pi/2,0,0));m,nt,p,_=mat('bg');p.inputs['Base Color'].default_value=(.60,.53,.43,1);p.inputs['Roughness'].default_value=1;bpy.context.object.data.materials.append(m)
sun((58,0,-52),4.3,.06);S.world.node_tree.nodes['Background'].inputs[1].default_value=.42
l=bpy.data.lights.new('a','AREA');l.energy=260;l.size=5;l.color=(1,.95,.88);o=bpy.data.objects.new('a',l);o.location=(-3,-6,5);o.rotation_euler=(math.radians(52),0,math.radians(-25));S.collection.objects.link(o)
cam((0,-20,-1.5),(0,0,-1.5),ortho=10.2)
render(f'/tmp/materials_{part}.png',int(1600*q),int(960*q),int(sys.argv[3]) if len(sys.argv)>3 else 12)
