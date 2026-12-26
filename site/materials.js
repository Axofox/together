import * as T from 'three'

// Tileable, seeded brushwork. The middle grey in each map preserves the kit palette.
export function finishIsland(renderer,land,water,depot,trees){
 let seed=21727
 const rnd=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296)
 function tile(size,draw){
  const c=document.createElement('canvas');c.width=c.height=size
  const p=c.getContext('2d');p.fillStyle='#808080';p.fillRect(0,0,size,size)
  p.scale(size/1024,size/1024)
  function repeat(x,y,r,fn){
   for(let dx of [0,x<r?1024:-1024])for(let dy of [0,y<r?1024:-1024]){
    if(x+dx< -r||x+dx>1024+r||y+dy< -r||y+dy>1024+r)continue
    p.save();p.translate(x+dx,y+dy);fn();p.restore()
   }
  }
  function spots(n,r,ratio,alpha){
   for(let i=0;i<n;i++){
    let x=rnd()*1024,y=rnd()*1024,a=r*(.2+.8*rnd()),b=a*ratio*(.35+.65*rnd()),ang=rnd()*3
    p.fillStyle=rnd()>.5?'rgba(255,244,208,'+alpha+')':'rgba(24,30,51,'+alpha+')'
    repeat(x,y,r,()=>{p.beginPath();p.ellipse(0,0,a,b,ang,0,Math.PI*2);p.fill()})
   }
  }
  draw(p,repeat,spots)
  const map=new T.CanvasTexture(c);map.wrapS=map.wrapT=T.RepeatWrapping
  map.anisotropy=Math.min(8,renderer.capabilities.getMaxAnisotropy());return map
 }
 const fleck=tile(512,(p,rep,s)=>{s(180,65,.75,.057);s(3100,14,.68,.065);s(28000,3,.6,.095)})
 const turf=tile(2048,(p,rep,s)=>{
  s(380,74,.65,.075);s(4200,18,.58,.085);s(17000,5,.65,.10)
  for(let i=0;i<3200;i++){
   let x=rnd()*1024,y=rnd()*1024,angle=rnd()*6.28,sz=.45+rnd()*.8,bright=rnd()
   rep(x,y,25,()=>{
    p.rotate(angle);p.scale(sz,sz)
    for(let j=-1;j<2;j++){
     p.save();p.rotate(j*.63)
     p.fillStyle=bright>.55?'#c5bf7999':'#36453388'
     p.beginPath();p.moveTo(-2,1);p.quadraticCurveTo(-3,-6,2,-10+j*3);p.quadraticCurveTo(3,-4,0,1);p.fill()
     p.restore()
    }
   })
  }
  for(let i=0;i<108;i++){
   let x=rnd()*1024,y=rnd()*1024
   rep(x,y,9,()=>{p.fillStyle='#ffde84';for(let j=0;j<4;j++){p.rotate(Math.PI/2);p.beginPath();p.ellipse(3,0,2.6,1.9,0,0,6.29);p.fill()}})
  }
 })
 const gravel=tile(1024,(p,rep,s)=>{
  s(260,62,.6,.07);s(4800,12,.62,.095);s(28000,2,.8,.14)
  for(let i=0;i<810;i++){
   let r=1+rnd()**3*9,a=rnd()*3
   rep(rnd()*1024,rnd()*1024,13,()=>{for(let k=0;k<2;k++){
    p.beginPath();p.fillStyle=k?'#bbb2a1bf':'#514c4bbb';p.ellipse(0,k?-r*.22:0,r,k?r*.54:r*.72,a,0,6.29);p.fill()
   }})
  }
 })
 const wood=tile(1024,(p,rep,s)=>{
  s(610,39,.32,.035)
  for(let j=0;j<830;j++){
   let y=rnd()*1024,length=18+rnd()**2*520
   p.lineWidth=.85+4*rnd()**3;p.strokeStyle=rnd()>.5?'#e1c38749':'#2e182454'
   let x=rnd()*1024
   for(let dx of [0,-1024]){
    p.beginPath()
    for(let u=x;u<x+length;u+=4){
     const t=u*Math.PI/512
     p.lineTo(u+dx,y+Math.sin(3*t+y*.021)*4+Math.cos(t*7+y*.052)*1.6+Math.sin(t+y*.03)*8)
    }
    p.stroke()
   }
  }
  for(let j=0;j<15;j++){
   let x=rnd()*1024,y=rnd()*1024
   rep(x,y,55,()=>{p.lineWidth=2;p.strokeStyle='#42231b60';for(let i=1;i<5;i++){p.beginPath();p.ellipse(0,0,i*12,i*2,.03,0,6.29);p.stroke()}})
  }
 })
 const boards=tile(1024,(p)=>{
  p.drawImage(wood.image,0,0,1024,1024)
  for(let i=0;i<8;i++){
   let y=i*128
   p.fillStyle=i%3===0?'#51251d22':'#f6b5750b';p.fillRect(0,y,1024,128)
   p.fillStyle='#271419ba';p.fillRect(0,y,1024,5)
   p.fillStyle='#e2b77a90';p.fillRect(0,y+5,1024,4)
  }
 })
 const roof=tile(512,(p,r,s)=>{
  s(200,88,.8,.04);s(2600,18,.65,.06);s(23000,3,.85,.09)
  const grad=p.createLinearGradient(0,0,0,1024)
  for(let [t,col] of [[0,'#2c111bab'],[.065,'#471c2877'],[.25,'#4c151c12'],[.87,'#ffb86015'],[.94,'#ffd89566'],[1,'#481c24aa']])grad.addColorStop(t,col)
  p.fillStyle=grad;p.fillRect(0,0,1024,1024)
  p.strokeStyle='#4026358c';p.lineWidth=19;p.strokeRect(0,0,1024,1024)
 })
 const leaves=tile(512,(p,rep,s)=>{s(230,77,.53,.08);s(2250,24,.5,.13);s(4100,9,.48,.12)})
 const sea=tile(512,(p,rep,s)=>{
  s(230,65,.48,.052)
  for(let j=0;j<320;j++){
   let r=8+rnd()*54,dy=rnd()*9
   rep(rnd()*1024,rnd()*1024,65,()=>{p.strokeStyle='#c2fbff60';p.lineWidth=1+rnd()*4;p.beginPath();p.moveTo(-r,0);p.quadraticCurveTo(0,dy,r,0);p.stroke()})
  }
 })
 function shade(m,id,uniforms,body){
  m.customProgramCacheKey=()=>id
  m.onBeforeCompile=shader=>{
   const defs=Object.entries(uniforms).map(([k,value])=>{shader.uniforms[k]={value};return 'uniform sampler2D '+k+';'}).join('\n')
   shader.vertexShader='varying vec3 studioPos;\n'+shader.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n studioPos = '+(id==='ground'?'(modelMatrix*vec4(position,1.)).xyz':'position')+';')
   shader.fragmentShader=(id==='ground'?'#define SNOW_OPEN (1.-.85*trodden)\n#define SNOW_FROST (.45*meadow)\n#define SNOW_SOFT 2.4\n':'')+defs+'\nvarying vec3 studioPos;\n'+shader.fragmentShader.replace('#include <color_fragment>','#include <color_fragment>\n'+body)
  };m.needsUpdate=true
 }
 shade(land.tiles[0].material,'ground',{turf,gravel,fleck},`
  vec2 groundUV=studioPos.xz;
  float meadow=smoothstep(.02,.145,diffuseColor.g-diffuseColor.r);
  float trodden=smoothstep(.15,.36,(diffuseColor.r-diffuseColor.g)/max(diffuseColor.r,.01));   // roads and bare earth: less snow stays (site/snow.js)
  #ifdef SEASONS_HERE
  diffuseColor.rgb*=mix(vec3(1.),vec3(.90,1.10,.80),meadow*max(0.,snowLies.w));   // spring: fresh green (site/spring.js); the Studio has no seasons
  diffuseColor.rgb*=mix(vec3(1.),vec3(1.22,.97,.72),meadow*max(0.,-snowLies.w));   // autumn: a little golden (site/autumn.js)
  #endif
  vec3 blades=texture2D(turf,groundUV/8.).rgb;
  vec3 grit=texture2D(gravel,groundUV/4.5).rgb;
  vec3 fine=texture2D(fleck,groundUV/1.65).rgb;
  float patchShade=texture2D(fleck,groundUV/31.).r-.5;
  diffuseColor.rgb*=max(vec3(.38),vec3(.99+patchShade*.82)+(mix(grit,blades,meadow)-.5)*1.8+(fine-.5)*.57);
  diffuseColor.rgb+=meadow*smoothstep(.79,.98,blades.r)*vec3(.49,.27,.055);
  diffuseColor.rgb*=mix(vec3(.62,.60,.60),vec3(1.),smoothstep(-.32,.06,studioPos.y+(fine.r-.5)*.25));   // sand the waves have wet
 `)
 shade(trees,'canopy',{leaves,wood},`
  vec2 uvLeaf=studioPos.xy+studioPos.z*vec2(.6,-.65);
  float green=smoothstep(-.05,.08,diffuseColor.g-diffuseColor.r);
  vec3 marks=mix(texture2D(wood,uvLeaf.yx*.37).rgb,texture2D(leaves,uvLeaf*.52).rgb,green);
  diffuseColor.rgb*=.99+(marks-.5)*1.42;
 `)
 sea.repeat.set(160,160);water.material.map=sea;water.material.color.set('#55d6e0').multiplyScalar(1.38);water.material.roughness=.47
 function detail(mesh,kind){
  const g=mesh.geometry
  g.computeBoundingBox()
  const dims=g.boundingBox.getSize(new T.Vector3())
  const barrel=g.type==='CylinderGeometry'&&dims.y>.8
  const planks=kind==='wood'&&(barrel||/Cargo/.test(mesh.name)||mesh.material.name==='Deep lagoon'||g.type==='BoxGeometry'&&dims.x===1&&dims.y===1&&dims.z===1)
  if(planks){
   mesh.material=mesh.material.clone()
   mesh.material.map=boards
   mesh.material.color.multiplyScalar(1.95)
   if(barrel){
    const uv=g.attributes.uv
    for(let i=0;i<uv.count;i++){
     let u=uv.getX(i),v=uv.getY(i)
     uv.setXY(i,v*.57,u*2.5+.002)
    }
    return
   }
  }
  if(!g.attributes.uv||!g.userData.studio){
   const geo=g.index?g.toNonIndexed():g,at=geo.attributes.position,uv=[]
   geo.computeBoundingBox();const dim=geo.boundingBox.getSize(new T.Vector3()).toArray()
   let a=new T.Vector3(),b=new T.Vector3(),c=new T.Vector3()
   for(let i=0;i<at.count;i+=3){
    a.fromBufferAttribute(at,i);b.fromBufferAttribute(at,i+1);c.fromBufferAttribute(at,i+2)
    const normal=b.sub(a).cross(c.sub(a)).toArray().map(Math.abs),axis=normal.indexOf(Math.max(...normal))
    let [u,v]=[0,1,2].filter(k=>k!==axis).sort((j,k)=>dim[k]-dim[j])
    for(let j=i;j<i+3;j++){
     let xyz=a.fromBufferAttribute(at,j).toArray()
     if(planks){
      const low=geo.boundingBox.min.toArray()
      if(mesh.material.name==='Deep lagoon'&&v===2){let swap=u;u=v;v=swap}
      uv.push(xyz[u]/1.8,(xyz[v]-low[v])/(dim[v]||1)*(mesh.material.name==='Deep lagoon'?.875:.625)+.003)
     }else if(kind==='tile'){
      const box=geo.boundingBox
      uv.push((xyz[2]-box.min.z)/(dim[2]||1),(xyz[1]-box.min.y)/(dim[1]||1))
     }else uv.push(xyz[u]/2.8,xyz[v]/(kind==='wood'?1.5:2.8))
    }
   }
   geo.setAttribute('uv',new T.Float32BufferAttribute(uv,2));geo.userData.studio=true;mesh.geometry=geo
  }
  const m=mesh.material
  if(!m.map){m.map=kind==='tile'?roof:kind==='wood'?wood:kind==='stone'?gravel:fleck;m.color.multiplyScalar(1.92);m.needsUpdate=true}
 }
 depot.traverse(o=>{
  if(!o.isMesh||o.material.name==='Lantern')return
  const name=o.material.name
  detail(o,/Pantile/.test(o.name)?'tile':/oak|Pine|lagoon/.test(name)?'wood':/River/.test(name)?'stone':'plaster')
 })
 return {sea,detail}
}
