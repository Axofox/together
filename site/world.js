// The Studio's island world, shared by the Studio and the game: terrain (1 m grid with land edits),
// sea, painted materials, and the models of every inventory item and tree.
import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {collection,lights,utilities,rocks,furnish} from './inventory.js'
import {finishIsland} from './materials.js'
import {terrain} from './land.js'
import {loadPiece} from './shops.js'
import {PAVING,loadPavingPieces} from './paving.js'
export const paving=Object.keys(PAVING)                 // stone paths (tools/paving.py), tiles of 3 m
export const seasonColors={Summer:'#ffffff',Spring:'#d4ffae',Autumn:'#ff9943',Winter:'#aed8fd'}
export const shapes=['Box','Cylinder','Sphere','Cone','Wedge','Half pipe','Ring']
// kit models (tools/shops.py, tools/street.py): name in the inventory, file in assets/shops
export const street={'Street light':'streetlight','Street light double':'streetlight2','Path light':'pathlight',
 'Fence':'fence','Fence gate':'gate','Picket fence':'picket','Picket gate':'picketgate','Stone wall':'stonewall','Stone wall middle':'stonewallmid','Stone wall right':'stonewallright',
 'Bench':'bench','Park bench':'parkbench','Log bench':'logbench','Crate':'crate','Apple crate':'applecrate','Crate stack':'cratestack','Chest':'chest'}
// used: the types on the island, so the game loads only those; the Studio loads all
export async function studioWorld(scene,renderer,L,get,used=null){
 const library=await collection(used),catalog=library.categories,treeNames=catalog.Trees
 const land=terrain(await get(L.terrain),scene),height=land.height
 const water=new T.Mesh(new T.PlaneGeometry(2300,2300),new T.MeshStandardMaterial({color:'#3ba7af',roughness:.65}))
 water.rotation.x=-Math.PI/2;water.position.y=-.3;scene.add(water)
 const depot=used&&!used.has('Warehouse')?new T.Group():(await new GLTFLoader().loadAsync(window.studioAssets?.['depot.glb']||'depot.glb')).scene
 // without its file a fence, bench or crate falls back to the plain shape below
 // the sunny side throws the shadow, so it starts at the foot of a box and not half a metre behind it
 const kit=new Map(),kitTools={loader:new GLTFLoader(),renderer,prepare:m=>{m.shadowSide=T.FrontSide}}
 await Promise.all(Object.entries(street).filter(([type])=>!used||used.has(type)).map(async([type,file])=>{try{const g=await loadPiece(file,kitTools);g.traverse(n=>{if(n.name.startsWith('hook_light'))n.userData.bulb=true});kit.set(type,g)}catch(e){console.warn('Kit part could not load',file,e)}}))
 if(!used||paving.some(type=>used.has(type)))try{for(const [type,g] of await loadPavingPieces(kitTools))kit.set(type,g)}catch(e){console.warn('Kit part could not load','paving',e)}
 const props=[...Object.entries(catalog).filter(([n])=>n!=='Trees').flatMap(([,a])=>a),...rocks,...utilities,...Object.keys(lights),'Barrel',...Object.keys(street),...paving,'Warehouse']
 const matCache=new Map(),templates=new Map(),instances=new Map()
function mat(color){
 if(!matCache.has(color))matCache.set(color,new T.MeshStandardMaterial({color,flatShading:true,roughness:.85}))
 return matCache.get(color)
}
function template(type){
 if(templates.has(type))return templates.get(type)
 let g=new T.Group()
 function put(geo,col,x=0,y=0,z=0){let m=new T.Mesh(geo,mat(col));m.position.set(x,y,z);g.add(m);return m}
 function block(w,h,d,x,y,z,c){return put(new T.BoxGeometry(w,h,d),c,x,y,z)}
 const wood='#a96639',trim='#e1a865',iron='#384552'
 if(library.has(type)){g=library.model(type,painted);templates.set(type,g);return g}
 if(kit.has(type)){g=kit.get(type);templates.set(type,g);return g}
 if(type==='Warehouse')g=depot
 else if(utilities.includes(type)||type in lights||rocks.slice(2).includes(type))furnish(type,put,block)
 else if(type==='Bench'||type.startsWith('Fence')){
  for(let i of [-1,1])block(.14,type==='Bench'?.55:1.35,.2,i*.81,type==='Bench'?.275:.675,0,wood)
  if(type==='Bench')block(2,.14,.56,0,.57,0,trim)
  else for(let h of [.46,1.06])block(2,.16,.12,0,h,.1,trim)
 }else if(type==='Barrel'){
  put(new T.CylinderGeometry(.46,.46,1.1,10),wood,0,.55)
  for(let h of [.15,.94])put(new T.CylinderGeometry(.48,.48,.085,10),iron,0,h)
 }else if(type==='Crate'){
  block(1,1,1,0,.5,0,wood);for(let h of [.1,.9])block(1.06,.12,1.06,0,h,0,trim)
  block(.12,1.12,.12,0,.5,.5,trim).rotation.z=.78
 }else if(type==='Boulder'||type==='Pebble'){
  let m=put(new T.DodecahedronGeometry(1),'#938e81',0,.28)
  m.scale.set(1.35,.85,1);if(type==='Pebble'){m.scale.multiplyScalar(.32);m.position.y=.08}
 }else{
  let geo
  if(type==='Wedge'){
   let path=new T.Shape();path.moveTo(-.5,0);path.lineTo(.5,0);path.lineTo(.5,1);path.closePath()
   geo=new T.ExtrudeGeometry(path,{depth:1,bevelEnabled:false});geo.center()
  }else if(type==='Ring')geo=new T.TorusGeometry(.45,.065,8,24)
  else if(type==='Half pipe'){geo=new T.TorusGeometry(.42,.095,8,20,Math.PI);geo.rotateZ(Math.PI);geo.center()}
  else if(type==='Sphere')geo=new T.SphereGeometry(.5,16,10)
  else if(type==='Cone')geo=new T.ConeGeometry(.5,1,14)
  else if(type==='Cylinder')geo=new T.CylinderGeometry(.5,.5,1,14)
  else geo=new T.BoxGeometry()
  geo.computeBoundingBox();put(geo,wood,0,-geo.boundingBox.min.y)
 }
 if(lights[type]&&type!=='Campfire')g.traverse(m=>{if(m.isMesh&&!m.userData.bulb){m.material=m.material.clone();m.material.metalness=.35;m.material.roughness=.38}})
 else if(type!=='Warehouse')g.traverse(m=>{if(m.isMesh&&!m.userData.bulb)painted.detail(m,rocks.includes(type)?'stone':props.includes(type)?'wood':'plaster')})
 templates.set(type,g);return g
}
for(const name of treeNames){const tree=library.tree(name);if(tree)instances.set(name,tree)}
let outlines=[]
// boxes and benches have flat feet: on a slope they stand on the lowest corner, so none hangs in the air
const feet=new Map()
function lowest(o,h){
 if(!feet.has(o.type)){const b=new T.Box3().setFromObject(template(o.type).clone());feet.set(o.type,[b.max.x*.9,b.max.z*.9])}
 const [w,d]=feet.get(o.type).map(v=>v*o.scale),a=o.rot*Math.PI/180
 for(const i of [-1,1])for(const j of [-1,1])h=Math.min(h,height(o.x+Math.cos(a)*w*i-Math.sin(a)*d*j,o.y+Math.sin(a)*w*i+Math.cos(a)*d*j))
 return h
}
function position(m,o){
 let h=height(o.x,o.y)
 if(kit.has(o.type)&&/ench|rate|Chest/.test(o.type))h=lowest(o,h)
 if(o.type.startsWith('Lily pad'))h=Math.max(-.26,h)
 if(o.type.startsWith('Fish '))h=Math.max(-.38,h)
 if(rocks.includes(o.type))h=Math.max(lowest(o,h),h-.45*o.scale)      // sunk into the slope, not hanging over it
 m.position.set(o.x,h+(o.z||0),-o.y)
 m.rotation.set((o.pitch||0)*Math.PI/180,o.rot*Math.PI/180,(o.lean||0)*Math.PI/180,'YXZ')
 m.scale.set(...(o.axes||[1,1,1])).multiplyScalar(o.scale);m.updateMatrix()
}
 const treeMat=new T.MeshStandardMaterial({vertexColors:true,flatShading:true})
 const painted=finishIsland(renderer,land,water,depot,treeMat)
 const isTree=o=>treeNames.includes(o.type)
 return {library,catalog,treeNames,land,height,water,depot,props,mat,template,instances,position,treeMat,painted,isTree}
}
