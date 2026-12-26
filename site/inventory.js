import * as T from 'three'
export const lights={'Lantern post':2.55,'Garden light':1.06,'Twin lantern':2.45,'Campfire':.48}
export const rocks=['Boulder','Pebble','Mossy rock','Stone slab','Cliff outcrop','Rock cluster']
export const utilities=['Well','Signpost','Handcart','Planter','Picnic table','Footbridge','Notice board','Woodpile']
const part=(type,x,y,rot=0,scale=1)=>({type,x,y,rot,scale})
export const sets={
 'Lantern walk':[-3,0,3].flatMap(y=>[-2,2].map(x=>part('Lantern post',x,y))),
 'Forest nook':[part('Campfire',0,0),part('Bench',0,1.8),part('Bench',-2,0,90),part('Woodpile',2,1.2),part('pine_A',-3,3),part('pine_C',1,3.8)],
 'Village well':[part('Well',0,0),part('Twin lantern',2,1.5),part('Bench',-2,0,90),part('Planter',-2,1.8),part('Barrel',1.8,-.4)],
 'Market stop':[part('Handcart',0,0,-15),part('Crate',-1.6,-.2),part('Barrel',-1.7,1),part('Signpost',1.6,1),part('Lantern post',-2.8,1)],
 'Orchard picnic':[part('Picnic table',0,0),part('oak_B',-2.8,2),part('birch_A',2,3),part('Garden light',2,0),part('Planter',-2,-1)],
 'Forest edge':['pine_A','pine_C','oak_A','beech_C','birch_B','pine_B'].map((type,i)=>part(type,(i-2.5)*2.65,Math.cos(i*3)*1.8,i*47,.86+i*.05))
}
export function furnish(type,put,block){
 const oak='#86492d',honey='#d59550',metal='#314348',gold='#e5a749',green='#226859',red='#b64b31',rock='#9d9180'
 const b=(x,y,z,w,h,d,m=oak)=>block(w,h,d,x,y,z,m)
 const tube=(x,y,z,r,h,m=metal,k=10,r2=r)=>put(new T.CylinderGeometry(r2,r,h,k),m,x,y,z)
 const glow=(x,y,z,r,h)=>{let o=tube(x,y,z,r,h,'#ffde81',6);o.material=new T.MeshStandardMaterial({color:'#fff5ae',emissive:'#ffb13e',emissiveIntensity:2});o.userData.bulb=true;return o}
 const copper='#c76832',patina='#176664',bronze='#60321d',brass='#f2b74c'
 function hoop(x,y,z,r,w,color,flat=false){
  let m=put(new T.TorusGeometry(r,w,5,20),color,x,y,z)
  if(flat)m.rotation.x=Math.PI/2
  return m
 }
 function pipe(points,r,color){
  let line=new T.CatmullRomCurve3(points.map(([x,y,z])=>new T.Vector3(x,y,z)))
  put(new T.TubeGeometry(line,18,r,7,false),color)
 }
 function cog(x,y,z,r){
  hoop(x,y,z,r*.8,r*.16,brass)
  for(let i=0;i<10;i++){
   let a=i*Math.PI/5
   b(x+Math.sin(a)*r,y+Math.cos(a)*r,z,r*.22,r*.34,.075,copper).rotation.z=-a
  }
  for(let i=0;i<3;i++)b(x,y,z,.04,r*1.52,.045,brass).rotation.z=i*Math.PI/3
  put(new T.IcosahedronGeometry(r*.23),metal,x,y,z+.055)
 }
 function lamp(x,y,blue=false){
  let glass=put(new T.SphereGeometry(.295,12,8),gold,x,y,0)
  glass.scale.y=1.36;glass.material=new T.MeshStandardMaterial({emissive:blue?0x31ffe1:0xff9a25,emissiveIntensity:2.6,color:blue?0x99ffed:0xffdd8d})
  glass.userData.bulb=true;glass.userData.blue=blue
  for(let k of [-1,1]){
   tube(x,y+k*.355,0,.2,.1,copper,12,.205)
   hoop(x,y+k*.32,0,.21,.035,brass,true)
  }
  for(let i=0;i<5;i++){
   let a=i*2*Math.PI/5
   pipe([-.35,0,.35].map((h,j)=>[x+Math.cos(a)*(j===1?.325:.19),y+h,Math.sin(a)*(j===1?.325:.19)]),.022,bronze)
  }
  hoop(x,y,0,.305,.018,brass,true)
  tube(x,y+.44,0,.4,.16,patina,12,.21);hoop(x,y+.36,0,.386,.034,brass,true)
  tube(x,y+.56,0,.21,.13,copper,10,.075);tube(x,y+.65,0,.084,.085,brass)
  tube(x,y-.46,0,.065,.16,brass,8,.2)
  put(new T.OctahedronGeometry(.093),blue?patina:brass,x,y-.58,0)
 }
 if(rocks.includes(type)){
  const stone=(x,y,z,w,h,d,m)=>{let o=put(new T.DodecahedronGeometry(1),m,x,y,z);o.scale.set(w,h,d);o.rotation.y=x*3+.4}
  if(type==='Stone slab')stone(0,.15,0,1.52,.23,1.08,'#9b9380')
  if(type==='Mossy rock'){stone(0,.42,0,1.18,.92,1,'#807d70');stone(-.11,.88,0,1.05,.53,.88,'#788d41')}
  if(type==='Rock cluster')for(let [x,z,r] of [[-.5,.2,.9],[.62,0,.62],[.1,1,.41],[-.82,1,.29]])stone(x,r*.35,z,r,r*.85,r*.9,x<0?'#807d77':'#a09888')
  if(type==='Cliff outcrop')for(let i=-2;i<=2;i++){let h=4.8-Math.abs(i)*1.25; tube(i*1.12,h/2,Math.cos(i)*.45,1.42,h,i%2?'#837972':'#938c80',7,.94)}
 }else if(lights[type]&&type!=='Campfire'){
  let y=lights[type],twin=type==='Twin lantern',low=type==='Garden light',top=low?.66:y+.92
  tube(0,.12,0,.37,.24,rock,8,.33);tube(0,.35,0,.288,.27,patina,10,.21)
  tube(0,(top+.4)/2,0,.147,top-.4,patina,10,.082)
  for(let h of [.26,.47,top-.06])tube(0,h,0,h<.5?.295:.153,.076,brass)
  if(low){lamp(0,y+.16,true);hoop(0,y+.98,0,.125,.032,brass)}
  else{
   tube(0,top+.11,0,.145,.2,copper,10,.045)
   put(new T.OctahedronGeometry(.109),brass,0,top+.25,0)
   for(let dir of twin?[-1,1]:[1]){
    let x=dir*.91
    pipe([[dir*.13,.47,0],[dir*.2,.88,0],[dir*.17,top-.32,0],[dir*.44,top+.015,0],[x,top-.012,0],[x,y+.68,0]],.069,copper)
    for(let h of [1.01,top-.62])tube(dir*.18,h,0,.091,.092,brass)
    lamp(x,y,dir<0);hoop(dir*.44,top-.29,0,.208,.036,brass)
   }
   cog(0,top-.57,.163,.27)
   tube(0,.75,0,.211,.44,copper);hoop(0,.94,0,.21,.035,brass,true)
   hoop(0,.76,.213,.148,.037,bronze)
   tube(0,.76,.217,.13,.042,'#ffecb4').rotation.x=Math.PI/2
   b(.029,.796,.251,.023,.118,.023,metal).rotation.z=-.66
  }
 }else if(type==='Campfire'){
  for(let i=0;i<10;i++)put(new T.DodecahedronGeometry(.2),rock,.64*Math.sin(i*.628),.14,.64*Math.cos(i*.628))
  for(let i=0;i<3;i++){b(0,.22+i*.045,0,1.04,.13,.16).rotation.y=i*1.05;let o=glow((i-1)*.19,.47,0,.17,i===1?.71:.43);o.scale.x=.8;o.rotation.z=(i-1)*.27}
 }else if(type==='Well'){
  for(let j=0;j<3;j++)for(let i=0;i<12;i++){
   let a=(i+j*.5)*Math.PI/6
   b(.83*Math.sin(a),.145+j*.29,.83*Math.cos(a),.425,.28,.26,(i+j)%3?rock:'#c4b197').rotation.y=a
  }
  tube(0,.56,0,.75,.1,'#448e9e',16)
  for(let i of [-1,1]){b(i*.88,1.2,0,.14,2.4,.15);b(0,2.4,i*.49,2.6,.15,1.22,red).rotation.x=i*.52}
  b(0,1.68,0,2.38,.13,.13,honey);b(0,1.4,0,.04,.56,.04);tube(0,1.1,0,.17,.34,green,10,.23)
 }else if(type==='Signpost'||type==='Notice board'){
  if(type==='Signpost'){
   b(0,1.22,0,.15,2.44,.15)
   for(let i of [-1,1]){let y=1.8+i*.23;b(i*.22,y,.13,1.28,.34,.12,i===1?green:honey);b(i*.86,y,.13,.24,.24,.115,i===1?green:honey).rotation.z=.785;b(0,y,.21,.08,.08,.04,gold)}
  }else{
   for(let i of [-1,1])b(.84*i,1,0,.15,2,.16)
   b(0,1.48,0,2,1.15,.18,green);b(0,2.1,0,2.28,.13,.5,red)
   for(let i=-1;i<2;i++)b(i*.53,1.48,.11,.44,.67,.04,'#ffe7b0').rotation.z=.1*i
  }
 }else if(type==='Planter'){
  b(0,.22,0,1.52,.44,.54,green);b(0,.45,0,1.64,.1,.62,honey)
  for(let i=0;i<13;i++){
   let x=(i-6)*.115,z=Math.sin(i*2)*.14
   put(new T.IcosahedronGeometry(.21),'#5f9040',x,.59,z)
   put(new T.IcosahedronGeometry(.11),['#f5c34c','#ff8357','#fff6da'][i%3],x,.73+Math.cos(i)*.08,z)
  }
 }else if(type==='Picnic table'){
  for(let i of [-1,1]){b(0,.43,i*.84,2.55,.14,.42,honey);for(let j of [-1,1])b(i*.85,.42,j*.38,.16,.95,.16).rotation.x=j*-.43;b(i*.85,.29,0,.14,.14,2)}
  for(let i=-1;i<2;i++)b(0,.89,i*.34,2.55,.13,.32,honey)
 }else if(type==='Woodpile'){
  for(let j=0;j<3;j++)for(let i=0;i<4-j;i++)tube(0,.16+j*.28,(i-1.5+j*.5)*.32,.164,1.7+(i%2)*.15,i%2?honey:oak).rotation.z=Math.PI/2
 }else if(type==='Handcart'){
  b(0,.62,0,1.32,.16,1.85,honey)
  for(let i of [-1,1]){
   b(i*.62,.98,0,.11,.62,1.84);b(0,.98,i*.88,1.19,.62,.1,honey);b(i*.46,.47,1.2,.09,.11,2.44)
   put(new T.TorusGeometry(.54,.075,6,16),metal,i*.78,.61,0).rotation.y=Math.PI/2
   for(let j=0;j<4;j++)b(i*.78,.61,0,.07,.08,1.04,honey).rotation.x=j*.785
  }
 }else if(type==='Footbridge'){
  for(let i=-6;i<=6;i++)b(0,.09+.29*(1-i*i/36),i*.4,2.3,.16,.39,i%2?oak:honey)
  for(let i of [-1,1]){for(let j of [-1,0,1])b(i*1.04,.73,j*2.35,.14,1.25,.14);b(i*1.04,1.3,0,.15,.13,5)}
 }
}
// Exported from Untitled.blend. Keep mesh buffers compact until the first placement.
// used: the types on the island (the game); it then takes the small copy unless one of them needs the whole file.
export async function collection(used=null){
 const read=async name=>{
  const file=await fetch(window.studioAssets?.[name]||'./'+name)
  if(!file.ok)throw Error('Missing Blender collection')
  return new Response(file.body.pipeThrough(new DecompressionStream('gzip'))).json()
 }
 let data=used&&!window.studioAssets?await read('collection-lite.bin').catch(()=>null):null
 // trees are left out of that test: the game draws its own (site/trees.js)
 if(!data||[...used].some(type=>data.items[type]&&!data.items[type][1]&&data.items[type][0]!=='Trees'))data=await read('collection.bin')
 const textures={},materials={},categories={}
 const decoder=new T.TextureLoader()
 await Promise.all(Object.entries(data.images).map(async([name,bytes])=>{
  const tex=await decoder.loadAsync('data:image/'+(bytes.startsWith('/9j')?'jpeg':'png')+';base64,'+bytes)
  tex.colorSpace=T.SRGBColorSpace;tex.wrapS=tex.wrapT=T.RepeatWrapping;tex.anisotropy=4;textures[name]=tex
 }))
 for(const [name,[cat]] of Object.entries(data.items))(categories[cat]??=[]).push(name)
 function geo(part){
  const g=new T.BufferGeometry()
  g.setAttribute('position',new T.Float32BufferAttribute(part.p.map(v=>v*.001),3))
  if(part.u.length)g.setAttribute('uv',new T.Float32BufferAttribute(part.u.map(v=>v/4096),2))
  if(part.c.length)g.setAttribute('color',new T.Float32BufferAttribute(part.c.map(v=>v/255),3))
  g.setIndex(part.i);g.computeVertexNormals();g.computeBoundingBox();return g
 }
 function model(type,painted){
  const group=new T.Group()
  for(let [key,p] of Object.entries(data.items[type][1])){
   const info=data.materials[key]||{},lit=/Glass|Glow|Fire/.test(key),textured=!!info.image
   let m=materials[key]??=new T.MeshStandardMaterial({map:textures[info.image]||null,color:p.c.length?'#ffffff':info.color||'#ffffff',vertexColors:!!p.c.length,side:T.DoubleSide,flatShading:true,roughness:.78,emissive:lit?0xffab3d:0,emissiveIntensity:lit?1.45:0})
   let child=new T.Mesh(geo(p),m)
   // R_Dirt stores coverage and rut masks in R and G, not display RGB.
   if(key==='R_Dirt'){
    const g=child.geometry, colors=g.attributes.color, pos=g.attributes.position
    const verge=new T.Color('#8f8f58'),dark=new T.Color('#977049'),light=new T.Color('#b48c60'),rut=new T.Color('#765537'),tone=new T.Color()
    for(let i=0;i<colors.count;i++){
     const x=pos.getX(i),z=pos.getZ(i)
     const variation=.5+.24*Math.sin(x*5+z*2)+.18*Math.cos(z*7-x)
     tone.copy(dark).lerp(light,variation).lerp(rut,.65*colors.getY(i)).lerp(verge,1-colors.getX(i))
     colors.setXYZ(i,tone.r,tone.g,tone.b)
    }
    painted.detail(child,'stone')
    const {position,uv}=child.geometry.attributes
    for(let i=0;i<position.count;i++)uv.setXY(i,position.getX(i)/4,position.getZ(i)/4)
   }
   if(key.startsWith('T_')&&!lit)painted.detail(child,/Wood/.test(key)?'wood':/Stone/.test(key)?'stone':'plaster')
   if(lit&&type==='Kit lamp post'){
    const marker=new T.Object3D();child.geometry.boundingBox.getCenter(marker.position);marker.userData.bulb=true;group.add(marker)
   }
   group.add(child)
  }
  return group
 }
 return {categories,model,tree:name=>data.items[name][1]&&geo(data.items[name][1].tree),has:name=>Object.hasOwn(data.items,name)}
}

