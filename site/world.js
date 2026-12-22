// The Studio's island world, shared by the Studio and the game: terrain (1 m grid with land edits),
// sea, painted materials, and the models of every inventory item and tree.
import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {collection,lights,utilities,rocks,furnish} from './inventory.js'
import {finishIsland} from './materials.js'
import {terrain} from './land.js'
import {loadPiece} from './shops.js'
export const seasonColors={Summer:'#ffffff',Spring:'#d4ffae',Autumn:'#ff9943',Winter:'#aed8fd'}
export const shapes=['Box','Cylinder','Sphere','Cone','Wedge','Half pipe','Ring']
export async function studioWorld(scene,renderer,L,get){
 const library=await collection(),catalog=library.categories,treeNames=catalog.Trees
 const land=terrain(await get(L.terrain),scene),height=land.height
 const water=new T.Mesh(new T.PlaneGeometry(2300,2300),new T.MeshStandardMaterial({color:'#3ba7af',roughness:.65}))
 water.rotation.x=-Math.PI/2;water.position.y=-.3;scene.add(water)
 const depot=(await new GLTFLoader().loadAsync(window.studioAssets?.['depot.glb']||'depot.glb')).scene
 // fence and gate come from the building kit (tools/shops.py); without them the plain fence below is drawn
 const kit=new Map(),kitTools={loader:new GLTFLoader(),renderer,prepare:()=>{}}
 await Promise.all([['Fence','fence'],['Fence gate','gate']].map(async([type,file])=>{try{kit.set(type,await loadPiece(file,kitTools))}catch(e){console.warn('Kit part could not load',file,e)}}))
 const props=[...Object.entries(catalog).filter(([n])=>n!=='Trees').flatMap(([,a])=>a),...rocks,...utilities,...Object.keys(lights),'Crate','Barrel','Bench','Fence','Fence gate','Warehouse']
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
for(const name of treeNames)instances.set(name,library.tree(name))
let outlines=[]
function position(m,o){
 let h=height(o.x,o.y)
 if(o.type.startsWith('Lily pad'))h=Math.max(-.26,h)
 if(o.type.startsWith('Fish '))h=Math.max(-.38,h)
 m.position.set(o.x,h+(o.z||0),-o.y)
 m.rotation.set((o.pitch||0)*Math.PI/180,o.rot*Math.PI/180,(o.lean||0)*Math.PI/180,'YXZ')
 m.scale.set(...(o.axes||[1,1,1])).multiplyScalar(o.scale);m.updateMatrix()
}
 const treeMat=new T.MeshStandardMaterial({vertexColors:true,flatShading:true})
 const painted=finishIsland(renderer,land,water,depot,treeMat)
 const isTree=o=>treeNames.includes(o.type)
 return {library,catalog,treeNames,land,height,water,depot,props,mat,template,instances,position,treeMat,painted,isTree}
}
