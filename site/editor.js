import {lights,utilities,rocks,sets} from './inventory.js'
import * as T from 'three'
import {OrbitControls} from 'three/addons/controls/OrbitControls.js'
import {villager as makeVillager} from './islanders.js'
import {studioWorld,seasonColors,shapes,street,paving} from './world.js'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {loadTrees,treeModel} from './trees.js'
import {setShopLight,easeShopLight} from './shops.js'
import {createSky} from './sky.js'
import {makeSea} from './waterlook.js'
import {createScenery} from './scenery.js'
import {oldPath,snapshot} from './plots.js'
import {dirtRoad} from './dirtroads.js'
import {layBeds} from './steps.js'
import {tidyIsland} from './tidy.js'
import {toBuilding,toGarden,loadLiveIsland} from './net.js'
import {client} from './studio-client.js'
const $=q=>document.querySelector(q),note=$('#note'),panel=$('aside'),nav=$('nav'),mini=$('#mini'),ctx=mini.getContext('2d')
let timer
function say(msg){clearTimeout(timer);note.hidden=false;note.textContent=msg;timer=setTimeout(()=>note.hidden=true,3200)}
const scene=new T.Scene(),camera=new T.PerspectiveCamera(43,1,.15,2400)
let renderer
try{renderer=new T.WebGLRenderer({antialias:true})}catch(e){note.textContent='Enable WebGL 2 or open this file in Chrome or Edge.';throw e}
const canvas=renderer.domElement;document.body.append(canvas)
renderer.setPixelRatio(Math.max(1,Math.min(2,Math.max(1.4,devicePixelRatio),Math.sqrt(5100000/(innerWidth*innerHeight)))))
function size(){camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();renderer.setSize(innerWidth,innerHeight)}
size();window.onresize=size
const sun=new T.DirectionalLight(),hemi=new T.HemisphereLight(),fillLight=new T.DirectionalLight()
scene.add(sun,sun.target,hemi,fillLight,fillLight.target)
const sky=createSky({scene,renderer,camera,sun,fill:fillLight,hemi})       // the game's light and air (sky.js)
sky.set('day')
renderer.shadowMap.enabled=true;renderer.shadowMap.autoUpdate=false;renderer.shadowMap.type=T.PCFShadowMap;sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);Object.assign(sun.shadow.camera,{left:-58,right:58,top:58,bottom:-58,near:20,far:1100});sun.shadow.camera.updateProjectionMatrix();sun.shadow.normalBias=.05;sun.shadow.bias=-.0004
const orbit=new OrbitControls(camera,canvas)
orbit.maxPolarAngle=1.52;orbit.minDistance=1.2;orbit.maxDistance=810;orbit.screenSpacePanning=false
orbit.mouseButtons={LEFT:T.MOUSE.PAN,MIDDLE:T.MOUSE.PAN,RIGHT:T.MOUSE.ROTATE}
orbit.touches={ONE:T.TOUCH.PAN,TWO:T.TOUCH.DOLLY_ROTATE}
const get=async path=>window.studioAssets?.[path]??await (await fetch(path)).json()
const L=await get('island_layout.json')
const {library,catalog,treeNames,land,height,water,depot,props,mat,template,instances,position,treeMat,painted}=await studioWorld(scene,renderer,L,get)
land.bare(oldPath);land.trail(dirtRoad);land.bed(layBeds)
// the game's sea; the old flat one stays, unseen, to catch taps on open water
water.visible=false
const sea=makeSea({heightAt:height,level:water.position.y,box:[-384,-320,384,320]})
scene.add(sea);sky.sea=sea
let shoreTimer
function newShore(){clearTimeout(shoreTimer);shoreTimer=setTimeout(sea.userData.newShore,400)}
// the same tree models as the game (trees.js); if they can't load, the old ones from the collection stay
const treeModels=await loadTrees({loader:new GLTFLoader(),renderer,prepare:()=>{}}).catch(e=>{console.warn('New trees could not load',e);return null})
const treeMaterial=type=>treeModels?treeModels[treeModel(type)[0]].materials:treeMat
if(treeModels)for(const type of treeNames){
 const [model,size]=treeModel(type),g=treeModels[model].geometry.clone().scale(size,size,size)
 g.computeBoundingBox();instances.set(type,g)
}
// what the game itself builds: shops, stone paths, homes of friends
const scenery=createScenery({scene,renderer,land,camp:{x:L.start[0],y:L.start[1]},trees:treeModels,changed:()=>redraw()})
let redrawing=false
function redraw(){if(!redrawing){redrawing=true;requestAnimationFrame(()=>{redrawing=false;rebuild()})}}
function setLand(){land.restore(state.land);scenery.level();newShore()}
const villager=await makeVillager(1) // Pip
scene.add(villager);villager.visible=false
const seedObjects=L.trees.map(([x,y,type],i)=>({id:'tree:'+type+':'+i,type,x,y,rot:i*137%360,scale:1}))
const key='together.island.studio.2'
const finishes={Plaster:'#fff4dc',Stone:'#a39d94',Timber:'#945732',Terracotta:'#cf6040',Brass:'#dda641',Glass:'#81d6de'}
let state={version:1,objects:structuredClone(seedObjects),land:{},season:'Summer',groups:[]},sel=[],past=[],future=[],walking=false,mode='Explore',tool='Raise',radius=9,strength=1,paint='Grass',choice='Warehouse',species=treeNames[0],shape='Box',snap=false,density=5,boxMode=false,brush='Single',multi=false,dirty=false
const isTree=o=>treeNames.includes(o.type),uid=()=>crypto.randomUUID?.()||String(Math.random())
const group=new T.Group();scene.add(group)
const lookup=new Map(),hidden=new Map()   // hidden: objects the game leaves out, and what stands there instead
let outlines=[]
const dummy=new T.Object3D()
function shadows(){
 let p=walking?villager.position:orbit.target
 sun.target.position.copy(p);sun.position.copy(sky.offset).add(p);renderer.shadowMap.needsUpdate=true
}
function rebuild(){
 for(let m of group.children)if(m.isInstancedMesh)m.dispose()
 group.clear();lookup.clear();hidden.clear()
 for(let m of outlines){m.removeFromParent();m.geometry.dispose();m.material.dispose()}outlines=[]
 const trees=new Map()
 for(const o of state.objects){
  if(isTree(o)){
   const what=scenery.covers(o,null);if(what){hidden.set(o.id,what);if(!sel.includes(o.id))continue}
   if(!trees.has(o.type))trees.set(o.type,[]);trees.get(o.type).push(o);continue
  }
  const m=template(o.type).clone();m.userData.id=o.id
  if(o.tint)m.traverse(p=>{if(p.isMesh)p.material=mat(o.tint)})
  position(m,o)
  const what=scenery.covers(o,m);if(what){hidden.set(o.id,what);if(!sel.includes(o.id))continue}
  group.add(m);lookup.set(o.id,m)
 }
 for(let [type,items] of trees){
  let m=new T.InstancedMesh(instances.get(type),treeMaterial(type),items.length);m.userData.items=items;group.add(m)
  items.forEach((o,i)=>{
   position(dummy,o);m.setMatrixAt(i,dummy.matrix);m.setColorAt(i,new T.Color(o.tint||seasonColors[state.season]))
   lookup.set(o.id,{bounds:m.geometry.boundingBox.clone().applyMatrix4(dummy.matrix)})
  })
 }
 scenery.growBushes(state.objects.filter(o=>!hidden.has(o.id)).map(o=>[o,isTree(o)?null:lookup.get(o.id)]))
 sources=[];group.updateMatrixWorld(true);group.traverse(o=>{if(o.userData.bulb)sources.push(Object.assign(o.getWorldPosition(new T.Vector3()),{blue:o.userData.blue}))});relight();group.traverse(m=>{if(m.isMesh)m.castShadow=m.receiveShadow=true});shadows()
 if(!walking)for(let id of sel){
  let m=lookup.get(id);if(!m)continue
  let h=new T.Box3Helper(m.bounds||new T.Box3().setFromObject(m),0xffed72);scene.add(h);outlines.push(h)
 }
}
function record(){past.push(JSON.stringify(state));if(past.length>(past.at(-1).length>1000000?12:36))past.shift();future=[]}
// The draft lives in the database (island_edits, slot 'draft'): saved a moment after each change.
// A copy stays in this browser as a backup. Publish copies the draft to 'live', which the game reads.
const demoRun=new URLSearchParams(location.search).has('demo')
const mirrorRun=new URLSearchParams(location.search).get('demo')==='mirror'   // test: the published island, to compare with the game
let cloud='Saved',saveTimer=null,saving=null
async function upload(){
 clearTimeout(saveTimer);saveTimer=null
 if(demoRun)return
 await saving
 cloud='Saving…'
 saving=(async()=>{
  const {data:{user}}=await client.auth.getUser()
  const {error}=await client.from('island_edits').upsert({slot:'draft',state,updated_at:new Date().toISOString(),updated_by:user?.id})
  if(error)throw error
 })()
 try{await saving;cloud=saveTimer?'Saving…':'Saved'}catch{cloud='Not saved';say('Could not save the draft. Check your connection; it retries on the next change.')}
 finally{saving=null}
}
function persist(){
 if(!demoRun)try{localStorage.setItem(key,JSON.stringify(state));localStorage.setItem(key+'.at',Date.now())}catch{}
 if(!demoRun){dirty=true;cloud='Saving…';clearTimeout(saveTimer);saveTimer=setTimeout(()=>upload().then(()=>dirty=false),1500)}
 $('#undo').disabled=!past.length;$('#redo').disabled=!future.length
 map()
}
function restore(save=true){placing=false;lastBatch=[];brush='Single';sel=[];setLand();rebuild();if(save)persist();else map();ui()}
function historyStep(a,b){if(!a.length||walking)return;b.push(JSON.stringify(state));state=JSON.parse(a.pop());restore()}
// the game would not show it here: say so and leave everything as it was
const taken=name=>say(name+(name==='The stone paths'?' run':' stands')+' here in the game. Pick another spot.')
function change(fn,refresh=true){
 record();fn();rebuild()
 const what=sel.map(id=>hidden.get(id)).find(Boolean)
 if(what){const keep=sel;state=JSON.parse(past.pop());setLand();sel=keep.filter(id=>state.objects.some(o=>o.id===id));rebuild();ui();taken(what);return}
 persist();if(refresh)ui()
}
function selected(){return state.objects.filter(o=>sel.includes(o.id))}
function focus(x,y,dist=46){
 orbit.target.set(x,Math.max(0,height(x,y)),-y);camera.position.copy(orbit.target).add(new T.Vector3(.36,.65,.82).multiplyScalar(dist));orbit.update()
}
function map(){
 ctx.fillStyle='#459fa7';ctx.fillRect(0,0,174,144)
 for(let y=0;y<144;y++)for(let x=0;x<174;x++){
  let h=height((x-87)*4,(72-y)*4)
  if(h<-.3)continue
  ctx.fillStyle=h<.6?'#f6d990':h<12?'#9ebc65':h<32?'#619267':'#886c50';ctx.fillRect(x,y,1,1)
 }
 ctx.fillStyle='#255c41';for(let o of state.objects)if(!hidden.has(o.id))ctx.fillRect(87+o.x/4,72-o.y/4,1.5,1.5)
 ctx.beginPath();ctx.arc(87+orbit.target.x/4,72+orbit.target.z/4,4,0,7);ctx.fillStyle='white';ctx.fill();ctx.stroke()
}
mini.onclick=e=>{if(!walking){focus((e.offsetX-87)*4,(72-e.offsetY)*4);map()}}
orbit.addEventListener('end',()=>{map();shadows()})
const tools=['Explore','Select','Add','Trees','Land','Paint','Shapes'],icons=['✥','➤','＋','♠','◒','✎','◇']
function btn(title,fn,active=false,parent=panel){
 let b=document.createElement('button');b.textContent=title;b.onclick=fn;b.classList.toggle('active',active);parent.append(b);return b
}
function el(tag,text='',parent=panel){let n=document.createElement(tag);n.textContent=text;parent.append(n);return n}
// saved islands keep the old type names; the beeches are drawn as apple trees and an oak now
const renamed={beech_A:'apple tree A',beech_B:'oak E',beech_C:'apple tree B'}
const plainName=n=>n==='Stone wall'?'Stone wall left':String(n).replace(/^beech_[ABC]/,k=>renamed[k]).replaceAll('_',' ')
function options(title,values,value,fn){
 let label=el('label',title),s=el('select','',label)
 for(let v of values)s.add(new Option(plainName(v),v))
 s.value=value;s.onchange=()=>fn(s.value)
}
function slider(title,min,max,step,v,fn,live=false){
 let l=el('label',title+'  ·  '+v),r=el('input');Object.assign(r,{type:'range',min,max,step,value:v})
 r.oninput=()=>{l.textContent=title+'  ·  '+r.value;if(live)fn(+r.value)}
 r.onchange=()=>{if(!live)fn(+r.value)}
}
function check(title,v,fn){let n=el('input','',el('label',title));n.type='checkbox';n.checked=v;n.onchange=()=>fn(n.checked)}
function row(){let n=el('div');n.className='row';return n}
let collapsed=innerWidth<780
$('#panel').onclick=()=>{collapsed=!collapsed;ui()}
function setMode(m){panMode(false);brush='Single';placing=false;collapsed=m===mode?!collapsed:false;mode=m;boxMode=false;sel=[];rebuild();ui()}
function remove(){if(sel.length)change(()=>{state.objects=state.objects.filter(o=>!sel.includes(o.id));sel=[]})}
function duplicate(){if(sel.length)change(()=>{let a=selected().map(o=>({...structuredClone(o),id:uid(),x:o.x+2,rot:o.rot+Math.random()*9}));state.objects.push(...a);sel=a.map(o=>o.id)})}
function modify(fn){if(sel.length)change(()=>selected().forEach(fn),false)}
let growth='All stages',category='Featured',query='',inventoryScroll=0,night=false,placing=false
const libraryStyle=el('style','',document.head)
libraryStyle.textContent=`
aside.library{width:min(348px,92vw);padding:14px;max-height:calc(100dvh - 186px);overflow:auto}
.library h2{display:flex;align-items:center;justify-content:space-between}
.library h2 button{font:600 12px system-ui;min-height:30px;padding:6px 11px}
.library input[type=search]{width:100%;background:#efeede;padding:10px 12px}
.categories{display:flex;flex-wrap:wrap;gap:4px;margin:9px 0}
.categories button{font:600 12px system-ui;padding:5px 9px;min-height:27px;border-radius:20px}
.shelf{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;max-height:clamp(125px,36vh,460px);overflow:auto;padding-right:2px}
.shelf button{font-size:12px;padding:5px 1px 7px;background:#eeeede;line-height:1.15;display:flex;flex-direction:column;align-items:center;justify-content:space-between}
.shelf button:hover{background:#e2ebcd}.shelf button.active{background:#d4e5cf;color:#174e3d;box-shadow:inset 0 0 0 2px #28745b}
.shelf img{width:100%;height:72px;object-fit:contain;display:block;margin-bottom:3px}
.library small{margin:8px 0}.library label{margin:6px 0}
@media(max-width:760px){aside.library{max-height:calc(100dvh - 145px);width:min(320px,91vw)}.shelf{max-height:30vh}.shelf img{height:56px}}
`
const lamps=Array.from({length:5},()=>{let light=new T.PointLight(0xffac47,0,8,2);scene.add(light);return light})
let sources=[]
function relight(){
 const target=walking?villager.position:orbit.target
 sources.sort((a,b)=>a.distanceToSquared(target)-b.distanceToSquared(target))
 lamps.forEach((lamp,i)=>{let src=sources[i];lamp.intensity=night&&src?16:0;if(src){lamp.position.copy(src);lamp.color.set(src.blue?0x61ffeb:0xffac47)}})
}
function shopLamps(){setShopLight(night?'dusk':'day');easeShopLight(9)}
shopLamps()
function dusk(){
 night=!night;shopLamps();sky.set(night?'dusk':'day',true);shadows();relight();ui()
}
const thumbs=new Map(),catalogScene=new T.Scene(),lens=new T.OrthographicCamera(-1,1,1,-1,.01,5000)
const fill=new T.DirectionalLight(0xffefcf,2.4);fill.position.set(-4,7,5)
catalogScene.background=new T.Color('#eeeede');catalogScene.add(new T.HemisphereLight(0xffffff,0xdfd5c1,1.8),fill)
const miniatureTree=new T.MeshStandardMaterial({vertexColors:true,flatShading:true})
function parts(name){
 if(Object.hasOwn(sets,name))return sets[name]
 if(name.startsWith('Set '))return state.groups[Number(name.slice(4))-1]||[]
 return [{type:name,x:0,y:0,scale:1,rot:0}]
}
function preview(name){
 const items=parts(name),cache=name.startsWith('Set ')?JSON.stringify(items):name
 if(thumbs.has(cache))return thumbs.get(cache)
 const model=new T.Group()
 for(let item of items){
  const child=isTree(item)?new T.Mesh(instances.get(item.type),treeModels?treeMaterial(item.type):miniatureTree):template(item.type).clone()
  position(child,item);child.position.y=item.z||0;child.updateMatrix();model.add(child)
 }
 catalogScene.add(model)
 const box=new T.Box3().setFromObject(model),center=box.getCenter(new T.Vector3()),extent=box.getSize(new T.Vector3())
 const span=Math.max(.35,extent.x*.85+extent.z*.54,extent.y*.9+extent.z*.36+extent.x*.22)*.55
 lens.position.copy(center).add(new T.Vector3(5,3.8,8).normalize().multiplyScalar(2+span*3));lens.lookAt(center)
 Object.assign(lens,{left:-span,right:span,top:span,bottom:-span});lens.updateProjectionMatrix()
 const img=document.createElement('canvas');img.width=img.height=144
 const size=144/renderer.getPixelRatio(),vp=renderer.getViewport(new T.Vector4()),need=renderer.shadowMap.needsUpdate
 renderer.setScissorTest(true);renderer.setScissor(0,0,size,size);renderer.setViewport(0,0,size,size)
 renderer.render(catalogScene,lens)
 img.getContext('2d').drawImage(canvas,0,canvas.height-144,144,144,0,0,144,144)
 renderer.setScissorTest(false);renderer.setViewport(vp);renderer.shadowMap.needsUpdate=need
 model.removeFromParent();let url=img.toDataURL();thumbs.set(cache,url);return url
}
const labelName=n=>plainName(n).replace(/^./,c=>c.toUpperCase())
function inventory(){
 const saved=state.groups.map((_,i)=>'Set '+(i+1))
 const all={Featured:['Twin lantern','oak_A_young','Brass Kettle 2','Painted House','Boiler','Forest nook','White House B','Garden light','Kit lamp post'],Street:Object.keys(street),Paving:paving,Trees:treeNames,Rocks:[...rocks,...catalog.Pond.filter(n=>n.startsWith('Bank'))],Lighting:[...Object.keys(lights),'Kit lamp post','Street light','Street light double','Path light'],Utilities:[...utilities,'Bench','Fence','Fence gate','Crate','Barrel'],Buildings:[...catalog.Buildings,'Warehouse'],Steamworks:catalog.Steamworks,Paths:catalog.Paths,'Road kit':catalog['Road kit'],Pond:catalog.Pond,Sets:Object.keys(sets),Saved:saved}
 const search=el('input');search.type='search';search.placeholder='Search the inventory';search.value=query
 const categories=el('div');categories.className='categories'
 for(let k in all)btn(k,()=>{category=k;query='';inventoryScroll=0;ui()},!query&&category===k,categories)
 if(category==='Trees')options('Growth',['All stages','Sapling','Young','Grown'],growth,v=>{growth=v;inventoryScroll=0;ui()})
 const info=el('small'),shelf=el('div');shelf.className='shelf'
 function list(){
  shelf.replaceChildren()
  const items=query?[...new Set(Object.values(all).flat())].filter(k=>labelName(k).toLowerCase().includes(query.toLowerCase())):category==='Trees'&&growth!=='All stages'?treeNames.filter(n=>growth==='Grown'?n.split('_').length===2:n.endsWith(growth.toLowerCase())):all[category]
  info.textContent=items.length?items.length+' items · '+(placing?'Placing '+labelName(choice):'Choose an item, then tap the land'):category==='Saved'&&!query?'Multi-select objects and choose Save set.':'No matches. Try a different name.'
  for(let name of items){
   const b=btn(labelName(name),()=>{
    choice=name;placing=true;lastBatch=[];brush='Single';inventoryScroll=shelf.scrollTop
    if(innerWidth<760)collapsed=true
    ui();say(labelName(name)+' • Tap to place · Esc to finish')
   },placing&&name===choice,shelf)
   let img=new Image();img.alt='';b.prepend(img)
   if(thumbs.has(name))img.src=thumbs.get(name)
   else requestAnimationFrame(()=>{if(img.isConnected)img.src=preview(name)})
  }
  shelf.scrollTop=inventoryScroll
 }
 search.oninput=()=>{query=search.value;inventoryScroll=0;list()}
 shelf.onscroll=()=>{if(shelf.isConnected)inventoryScroll=shelf.scrollTop}
 list()
 if(placing){
  const r=row()
  btn('Done',()=>{placing=false;brush='Single';ui()},false,r)
  btn('Select last',()=>{if(!lastBatch.length)return;setMode('Select');sel=lastBatch.slice();collapsed=false;rebuild();ui()},false,r)
 }
}
let lastBatch=[]
function placeBundle(x,y,type){
 const items=parts(type)
 if(!items.length)return
 const ax=items.reduce((sum,o)=>sum+o.x,0)/items.length,ay=items.reduce((sum,o)=>sum+o.y,0)/items.length
 const batch=items.map(o=>({...structuredClone(o),id:uid(),x:x+o.x-ax,y:y+o.y-ay}))
 if(batch.some(o=>height(o.x,o.y)<-.12)){say('Place the whole set on dry land.');return}
 lastBatch=batch.map(o=>o.id);state.objects.push(...batch)
}

let paintRadius=4,opacity=100,softness=40,pigment=land.colors.Grass,action='Brush'
const painting=()=>mode==='Paint'||mode==='Land'&&tool==='Paint'
const brushRadius=()=>painting()?paintRadius:radius
function paintPanel(){
 const actions=row()
 for(const a of ['Brush','Pick','Erase'])btn(a,()=>{action=a;ui()},action===a,actions)
 const palette=el('div')
 palette.style.cssText='display:grid;grid-template-columns:repeat(3,1fr);gap:5px;margin:9px 0'
 for(const [name,hex] of Object.entries(land.colors)){
  let b=btn(name,()=>{paint=name;pigment=hex;action='Brush';ui()},paint===name&&action==='Brush',palette)
  b.style.cssText='padding:5px 1px;font-size:12px'
  const dot=document.createElement('span')
  dot.style.cssText='display:block;height:19px;border-radius:6px;margin:0 4px 4px;background:'+hex
  b.prepend(dot)
 }
 const label=el('label','Custom color'),pick=el('input','',label)
 pick.type='color';pick.value=pigment;pick.onchange=()=>{pigment=pick.value;paint='';action='Brush';ui()}
 if(action!=='Pick')slider('Radius (m)',1,32,1,paintRadius,v=>paintRadius=v,true)
 if(action==='Brush'){
  slider('Opacity (%)',5,100,5,opacity,v=>opacity=v,true)
  slider('Soft edge (%)',0,100,5,softness,v=>softness=v,true)
 }
 el('small',action==='Pick'?'Tap the ground to sample its color.':action==='Erase'?'Drag to restore the original ground color.':'Drag to color the ground. Height stays unchanged.')
}
function ui(){
 panel.classList.toggle('library',mode==='Add')
 panel.replaceChildren();nav.replaceChildren();panel.hidden=walking||collapsed;$('#panel').hidden=walking;nav.hidden=walking
 orbit.enabled=!walking;mini.hidden=walking;$('#views').hidden=walking
 $('#walk').textContent=walking?'Edit':'Walk'
 for(let id of ['save','undo','redo'])$('#'+id).hidden=walking
 if(walking)return
 tools.forEach((v,i)=>{let b=btn(v==='Add'?'Inventory':v,()=>setMode(v),mode===v,nav);b.prepend(el('i',icons[i],document.createDocumentFragment()))})
 let a=selected(),o=a[0]
 ring.visible=false;el('h2',mode==='Select'&&o?(a.length===1?o.type.replace('_',' '):a.length+' selected'):mode==='Explore'?'Island studio':mode==='Add'?'Inventory':mode)
 if(['Add','Explore'].includes(mode))btn(night?'Daylight':'Dusk',dusk,night,panel.querySelector('h2'))
 if(mode==='Explore'){
  el('small',(state.objects.length-hidden.size)+' objects  ·  1 m terrain grid')
  el('p','Use Camera for top, angled and low views. Hold Space and drag to pan in any tool. Right-drag to orbit. Scroll or pinch to zoom.')
  let r=row();btn('Whole island',()=>{focus(0,0,Math.min(695,Math.max(435,435/camera.aspect)));map();shadows();collapsed=true;ui()},false,r);btn('Start',()=>{focus(-146,-12,32);map();shadows()},false,r)
  el('p','WASD moves the camera. R and F change altitude. Walk tests the ground under the centre of your view.')
  el('p','The shops, stone paths, lantern tree and the homes of friends stand where they stand in the game. They stay in place here.')
  el('small','Saved as you work. Publish puts the island in the game.')
  btn('Reset island',()=>{if(confirm('Restore the original island? You can undo this.')){record();state={version:1,objects:structuredClone(seedObjects),land:{},season:'Summer',groups:[],tidy:1};restore()}})
 }
 if(mode==='Select'){
  if(!o)el('p','Click an object to inspect it. Drag to move. Shift adds to your selection.')
  check('Box select',boxMode,v=>boxMode=v);check('Multi-select',multi,v=>multi=v)
  if(o){
   el('small',o.x.toFixed(1)+' m east · '+o.y.toFixed(1)+' m north')
   let r=row();btn('Duplicate',duplicate,false,r);btn('Delete',remove,false,r)
   slider('Scale',.5,2,.05,o.scale,v=>modify(t=>t.scale=v))
   slider('Rotation',0,360,snap?15:1,Math.round((o.rot%360+360)%360),v=>modify(t=>t.rot=v))
   slider('Elevation',-2,20,.1,o.z||0,v=>modify(t=>t.z=v))
   if(isTree(o)){
    options('Species',treeNames,o.type,v=>modify(t=>{if(isTree(t))t.type=v}))
    options('Lean',['0','2','7'],String(o.lean||0),v=>modify(t=>t.lean=+v))
    options('Leaves',['Seasonal','Spring','Summer','Autumn','Winter','Blossom'],o.leaves||'Seasonal',v=>modify(t=>{t.leaves=v;t.tint=v==='Blossom'?'#ff9bb9':seasonColors[v]}))
   }
   if(shapes.includes(o.type)){
    ;['Width','Height','Depth'].forEach((label,i)=>slider(label,.1,15,.1,o.axes?.[i]||1,v=>modify(t=>{t.axes??=[1,1,1];t.axes[i]=v})))
    slider('Pitch',-180,180,1,o.pitch||0,v=>modify(t=>t.pitch=v))
    slider('Roll',-180,180,1,o.lean||0,v=>modify(t=>t.lean=v))
    options('Material',Object.keys(finishes),o.finish||'Timber',v=>modify(t=>{t.finish=v;t.tint=finishes[v]}))
   }
   let color=el('input','',el('label','Tint'));color.type='color';color.value=o.tint||'#ffffff';color.onchange=()=>modify(t=>t.tint=color.value)
   let r2=row();btn('Randomise',()=>modify(t=>{t.rot=Math.random()*360;t.scale=.75+Math.random()*.6}),false,r2)
   btn('Save set',()=>change(()=>{state.groups.push(structuredClone(a));say('Saved to Inventory → Saved')}),false,r2)
  }
 }
 if(mode==='Add'||mode==='Trees'||mode==='Shapes'){
  if(mode==='Add')inventory()
  if(mode==='Trees'){
   options('Species',[...treeNames,'Mixed'],species,v=>species=v)
   options('Season',Object.keys(seasonColors),state.season,v=>change(()=>state.season=v))
  }
  if(mode==='Shapes')options('Shape',shapes,shape,v=>shape=v)
  if(mode==='Trees'||mode==='Add'&&placing&&parts(choice).length===1&&!choice.startsWith('Set ')){
   options('Brush',['Single','Scatter','Erase'],brush,v=>{brush=v;ui()})
   if(brush!=='Single'){
    slider('Radius (m)',2,32,1,radius,v=>radius=v,true)
    if(brush==='Scatter')slider('Density',1,20,1,density,v=>density=v,true)
   }
  }
  if(mode!=='Add')el('p','Tap the land to place. Use Select to adjust objects. Right-drag to orbit.')
 }
 if(['Select','Add','Trees','Shapes'].includes(mode))check('Snap 1 m / 15°',snap,v=>{snap=v;ui()})
 if(mode==='Paint')paintPanel()
 if(mode==='Land'){
  options('Brush',['Raise','Lower','Smooth','Flatten','Roughen','Paint','Beach','Hill','Mound','Crater','Cliff','Bay'],tool,v=>{tool=v;ui()})
  if(tool!=='Paint')slider('Radius (m)',1,48,1,radius,v=>radius=v,true)
  if(tool==='Paint')paintPanel()
  else slider('Strength',.1,4,.1,strength,v=>strength=v,true)
  if(tool!=='Paint')el('p','Drag to sculpt. Flatten samples the first point. Beach raises the seabed. Lower floods the land.')
 }
}
function addAt(x,y){
 if(snap||(mode==='Add'&&paving.includes(choice))){x=Math.round(x);y=Math.round(y)}
 const single=brush==='Single'||mode==='Shapes'
 if(!single&&brush==='Erase'){
  state.objects=state.objects.filter(o=>!((mode==='Trees'?isTree(o):o.type===choice)&&Math.hypot(o.x-x,o.y-y)<radius));return
 }
 let type=mode==='Trees'?species:mode==='Shapes'?shape:choice
 for(let i=0;i<(single?1:density);i++){
  const d=single?0:Math.sqrt(Math.random())*radius,t=Math.random()*6.28,px=x+Math.sin(t)*d,py=y+Math.cos(t)*d
  if(height(px,py)<-.12&&!catalog.Pond.includes(type))continue
  if(mode==='Add'&&(Object.hasOwn(sets,type)||type.startsWith('Set '))){placeBundle(px,py,type);continue}
  if(type.startsWith('Set ')){
   let set=state.groups[+type.slice(4)-1];if(!set)continue
   for(let o of set)state.objects.push({...structuredClone(o),id:uid(),x:px+o.x-set[0].x,y:py+o.y-set[0].y})
  }else state.objects.push({id:uid(),x:px,y:py,type:type==='Mixed'?treeNames[Math.floor(Math.random()*treeNames.length)]:type,scale:single?1:.7+Math.random()*.6,rot:single?0:Math.random()*360})
 }
}
const ray=new T.Raycaster(),ring=new T.Mesh(new T.RingGeometry(.97,1,64),new T.MeshBasicMaterial({color:0xfff1a3,depthTest:false,transparent:true,side:T.DoubleSide}))
ring.rotation.x=-Math.PI/2;ring.renderOrder=10;ring.visible=false;scene.add(ring)
function point(e,pick=false){
 ray.setFromCamera(new T.Vector2(e.clientX/innerWidth*2-1,1-e.clientY/innerHeight*2),camera)
 if(pick){
  const hit=ray.intersectObject(group)[0],fixed=scenery.pick(ray,hit?.distance)
  if(fixed){say(fixed+(fixed==='The stone paths'?' belong to the game and stay':' belongs to the game and stays')+' in place here.');return}
  if(!hit)return
  let m=hit.object;while(m.parent&&m.parent!==group)m=m.parent
  return m.userData.items?.[hit.instanceId]?.id||m.userData.id
 }
 const hit=ray.intersectObjects([...land.tiles.filter(m=>m.visible),water],false)[0]
 if(!hit)return
 const {x,z,y}=hit.point
 if(Math.abs(x)>382||Math.abs(z)>318)return
 return {x,y:-z,h:y}
}
let drag=null,touches=new Set()

let panLocked=false,previousView=null
const viewOptions=$('#viewOptions'),cameraMenu=$('#cameraMenu')
function panMode(on){
 panLocked=on
 $('#panMode').setAttribute('aria-pressed',String(on))
 cameraMenu.textContent=on?'Panning ▾':'Camera ▾'
 canvas.style.cursor=on?'grab':''
 ring.visible=false
}
cameraMenu.onclick=()=>{
 viewOptions.hidden=!viewOptions.hidden
 cameraMenu.setAttribute('aria-expanded',String(!viewOptions.hidden))
}
$('#panMode').onclick=()=>panMode(!panLocked)
function viewAngle(kind){
 if(walking||drag)return
 const here={pos:camera.position.clone(),target:orbit.target.clone()}
 if(kind==='back'){
  if(!previousView)return say('Choose a view first.')
  camera.position.copy(previousView.pos);orbit.target.copy(previousView.target)
 }else{
  const offset=new T.Spherical().setFromVector3(camera.position.clone().sub(orbit.target))
  if(kind==='focus'){
   const bounds=new T.Box3()
   for(const id of sel){
    const obj=lookup.get(id)
    if(obj?.bounds)bounds.union(obj.bounds)
    else if(obj?.isObject3D)bounds.expandByObject(obj)
   }
   if(bounds.isEmpty()){
    orbit.target.y=Math.max(0,height(orbit.target.x,-orbit.target.z))
    offset.radius=Math.min(18,offset.radius)
   }else{
    const sphere=bounds.getBoundingSphere(new T.Sphere())
    orbit.target.copy(sphere.center)
    offset.radius=Math.max(3,1.3*sphere.radius/Math.sin(Math.atan(Math.tan(camera.fov*Math.PI/360)*Math.min(1,camera.aspect))))
   }
  }
  if(kind==='top'){offset.phi=.001;offset.theta=0}
  if(kind==='angle')offset.phi=Math.PI/4
  if(kind==='low')offset.phi=1.35
  if(kind==='left'||kind==='right')offset.theta+=(kind==='left'?-1:1)*Math.PI/4
  camera.position.copy(orbit.target).add(new T.Vector3().setFromSpherical(offset))
 }
 previousView=here;orbit.update();map();shadows()
}
$('#frameView').onclick=()=>viewAngle('focus')
for(const b of viewOptions.querySelectorAll('[data-angle]'))b.onclick=()=>viewAngle(b.dataset.angle)

function stroke(p){
 if(painting()){
  drag.coverage??=new Map()
  land.stroke(drag.last,p,{radius:paintRadius,opacity:opacity/100,softness:softness/100,hex:pigment,preset:paint,erase:action==='Erase'},drag.coverage)
  drag.last=p
  return
 }
 if(mode==='Land'){
  land.brush(p.x,p.y,radius,strength,tool,drag.h,paint)
  if(scenery.near(p.x,p.y,radius))scenery.level()
  newShore()
 }else{
  const before=new Set(state.objects.map(o=>o.id));addAt(p.x,p.y);rebuild()
  const lost=state.objects.filter(o=>!before.has(o.id)&&hidden.has(o.id))
  if(lost.length){const what=hidden.get(lost[0].id);state.objects=state.objects.filter(o=>!lost.includes(o));if(brush==='Single')taken(what)}
  if(mode==='Add'&&brush!=='Erase')lastBatch=state.objects.filter(o=>!before.has(o.id)).map(o=>o.id)
 }
 drag.last=p;rebuild()
}
function finish(){
 if(!drag)return
 if(drag.rect){
  const r=$('#box').getBoundingClientRect();sel=[]
  for(let o of state.objects){
   if(hidden.has(o.id))continue
   let p=new T.Vector3(o.x,height(o.x,o.y),-o.y).project(camera),x=(p.x+1)*innerWidth/2,y=(1-p.y)*innerHeight/2
   if(p.z<1&&x>=r.left&&x<=r.right&&y>=r.top&&y<=r.bottom)sel.push(o.id)
  }
  $('#box').hidden=true;boxMode=false;rebuild()
 }
 const what=mode==='Select'&&drag.changed&&drag.start?.map(([o])=>hidden.get(o.id)).find(Boolean)
 if(what){for(const [o,x,y] of drag.start){o.x=x;o.y=y}past.pop();rebuild();taken(what)}
 else if(drag.changed)persist()
 drag=null;ui()
}
canvas.addEventListener('pointerdown',e=>{
 if(walking||panLocked||keys.has(' ')||e.button!==0||mode==='Explore'||mode==='Add'&&!placing)return
 touches.add(e.pointerId)
 if(touches.size>1){finish();orbit.enabled=true;return}
 let p=point(e);if(!p)return
 if(painting()&&action==='Pick'){
  pigment=land.sample(p.x,p.y);paint='';action='Brush';ui();say('Sampled '+pigment);return
 }
 orbit.enabled=false;canvas.setPointerCapture(e.pointerId)
 drag={...p,h:height(p.x,p.y),sx:e.clientX,sy:e.clientY,last:p}
 if(mode==='Select'){
  if(boxMode){drag.rect=true;$('#box').hidden=false;Object.assign($('#box').style,{left:e.clientX+'px',top:e.clientY+'px',width:'0',height:'0'});return}
  let id=point(e,true)
  if(!id)sel=[]
  else if(e.shiftKey||multi)sel=sel.includes(id)?sel.filter(i=>i!==id):[...sel,id]
  else if(!sel.includes(id))sel=[id]
  if(sel.length)collapsed=false;drag.start=selected().map(o=>[o,o.x,o.y]);rebuild()
 }else if(e.pointerType!=='touch'){record();drag.changed=true;stroke(p)}
},true)
canvas.addEventListener('pointermove',e=>{
 if(walking||mode==='Explore'){ring.visible=false;return}
 if(!drag&&(panLocked||keys.has(' '))){ring.visible=false;return}
 if(drag?.rect){
  Object.assign($('#box').style,{left:Math.min(drag.sx,e.clientX)+'px',top:Math.min(drag.sy,e.clientY)+'px',width:Math.abs(drag.sx-e.clientX)+'px',height:Math.abs(drag.sy-e.clientY)+'px'});return
 }
 let p=point(e);if(!p)return
 ring.material.color.set(painting()&&action==='Brush'?pigment:'#fff1a3');ring.visible=painting()||mode==='Land'||(['Trees','Add'].includes(mode)&&brush!=='Single')
 ring.position.set(p.x,p.h+.1,-p.y);ring.scale.setScalar(brushRadius())
 if(!drag||Math.hypot(e.clientX-drag.sx,e.clientY-drag.sy)<4)return
 if(mode==='Select'){
  if(!drag.start.length)return
  if(!drag.changed){record();drag.changed=true}
  for(let [o,x,y] of drag.start){let round=snap?Math.round:v=>v;o.x=round(x+p.x-drag.x);o.y=round(y+p.y-drag.y)}
  rebuild()
 }else if(ring.visible&&Math.hypot(p.x-drag.last.x,p.y-drag.last.y)>brushRadius()*.18){
  if(!drag.changed){record();drag.changed=true}stroke(p)
 }
})
canvas.addEventListener('pointerup',e=>{
 touches.delete(e.pointerId)
 if(drag&&painting()&&drag.changed){const end=point(e);if(end)stroke(end)}
 if(drag&&!drag.changed&&mode!=='Select'){record();drag.changed=true;stroke(drag)}
 finish()
},true)
canvas.onpointercancel=e=>{touches.delete(e.pointerId);finish()}
const keys=new Set()
function toggleWalk(){
 panMode(false)
 if(!walking){
  let x=orbit.target.x,y=-orbit.target.z
  if(height(x,y)<-.12||land.river.depth(x,y)>.16){say('Centre your view on dry ground first.');return}
  for(let o of state.objects)if(o.type==='Warehouse'&&!hidden.has(o.id)&&Math.hypot(x-o.x,y-o.y)<6*o.scale){
   const a=o.rot*Math.PI/180,nx=o.x+Math.sin(a)*8*o.scale,ny=o.y-Math.cos(a)*8*o.scale
   if(pass(nx,ny)){x=nx;y=ny}
  }
  if(!pass(x,y)){say('Pick a clear spot away from objects.');return}
  villager.position.set(x,height(x,y),-y);ring.visible=false;sel=[]
 }else focus(villager.position.x,-villager.position.z,32)
 walking=!walking;villager.visible=walking;rebuild();ui();keys.clear()
 if(walking)say('WASD or hold the ground to walk. E returns to editing.')
}
$('#walk').onclick=toggleWalk
let goal=null
canvas.addEventListener('pointerdown',e=>{if(walking)goal=point(e)})
canvas.addEventListener('pointermove',e=>{if(walking&&e.buttons)goal=point(e)})
window.addEventListener('pointerup',()=>goal=null)
function pass(x,y){
 if(height(x,y)<-.12||land.river.depth(x,y)>.16||scenery.blocks(x,y))return false
 return !state.objects.some(o=>{
  if(hidden.has(o.id))return false
  if(Math.abs(x-o.x)>12||Math.abs(y-o.y)>12)return false
  let a=o.rot*Math.PI/180,u=((x-o.x)*Math.cos(a)+(y-o.y)*Math.sin(a))/o.scale,v=(-(x-o.x)*Math.sin(a)+(y-o.y)*Math.cos(a))/o.scale
  if(o.type==='Footbridge'||catalog.Paths.includes(o.type)||catalog['Road kit'].includes(o.type)||catalog.Pond.includes(o.type))return false
  if(o.type==='Warehouse')return Math.abs(u)<3.15&&Math.abs(v)<4.15&&(Math.abs(u)>2.58||v>3.6||v< -3.55&&Math.abs(u)>1)
  if(shapes.includes(o.type))return Math.abs(u)<(o.axes?.[0]||1)*.5&&Math.abs(v)<(o.axes?.[2]||1)*.5
  return Math.hypot(u,v)<(o.type==='Boulder'?1.2:.49)
 })
}
function update(dt){
 let axis=(a,b)=>Number(keys.has(a))-Number(keys.has(b)),dx=axis('d','a')+axis('arrowright','arrowleft'),dz=axis('s','w')+axis('arrowdown','arrowup')
 if(walking){
  let p=villager.position
  if(goal){dx=goal.x-p.x;dz=-goal.y-p.z}
  let l=Math.hypot(dx,dz)
  if(l>.08){
   let x=p.x+dx/l*dt*4,z=p.z+dz/l*dt*4,h=height(x,-z)
   if(pass(x,-z)&&Math.abs(h-p.y)<.06+dt*4*.82)p.set(x,h,z)
   villager.rotation.y=Math.atan2(dx,dz)
  }
  for(let o of state.objects)if(o.type==='Warehouse'&&lookup.has(o.id)){
   const m=lookup.get(o.id)
   m.visible=!(Math.abs(p.x-o.x)<4*o.scale&&o.y+p.z<4*o.scale&&o.y+p.z> -9*o.scale)
  }
  camera.position.copy(p).add(new T.Vector3(0,5,8));camera.lookAt(p.x,p.y+1,p.z)
 }else{
  let speed=dt*Math.max(8,orbit.getDistance()*.55)*(keys.has('shift')?2:1)
  let delta=new T.Vector3(dx,axis('r','f'),dz).applyAxisAngle(new T.Vector3(0,1,0),orbit.getAzimuthalAngle()).multiplyScalar(speed)
  if(delta.lengthSq()){shadows();orbit.target.add(delta);camera.position.add(delta)}
  orbit.update()
 }
}
$('#undo').onclick=()=>historyStep(past,future);$('#redo').onclick=()=>historyStep(future,past)
window.onkeydown=e=>{
 if(['INPUT','SELECT'].includes(e.target.tagName))return
 const k=e.key.toLowerCase(),ctrl=e.ctrlKey||e.metaKey
 if(ctrl&&['s','z','y','d'].includes(k)){e.preventDefault();if(e.repeat||walking)return
  if(k==='d')duplicate();else if(k==='s')upload();else $(k==='y'||e.shiftKey?'#redo':'#undo').click();return}
 if(!walking&&!ctrl&&!e.altKey&&k==='c'){if(!e.repeat)viewAngle('focus');return}
 if(!walking&&k===' '&&e.target.tagName!=='BUTTON')e.preventDefault()
 keys.add(k);if(e.repeat)return
 if(k==='b'&&!walking)setMode('Paint');if(k==='i'&&!walking)setMode('Add');if(k==='escape'){if(walking)toggleWalk();else setMode('Explore')}
 if((k==='e'||k==='q')&&sel.length)modify(t=>t.rot+=(k==='q'?-15:15))
 else if(k==='e')toggleWalk()
 if(k==='delete')remove()
}
window.onkeyup=e=>keys.delete(e.key.toLowerCase());window.onblur=()=>{keys.clear();goal=null;finish()}
$('#save').onclick=async()=>{
 if(!confirm('Publish this island? Everyone sees it the next time they open the game.'))return
 const b=$('#save');b.disabled=true
 try{
  await upload();if(cloud!=='Saved')throw Error('draft not saved')
  const {error}=await client.rpc('publish_island');if(error)throw error
  say('Published • Friends see it when they open the game')
 }catch{say('Could not publish. Check your connection and try again.')}
 finally{b.disabled=false}
}
function validate(s){
 // Retire the test model without invalidating earlier islands or mixed sets.
 const keep=o=>o?.type!=='Cottage'
 s.objects=s.objects.filter(keep)
 s.groups=s.groups.map(items=>items.filter(keep)).filter(items=>items.length)
 const obj=o=>o&&typeof o.id==='string'&&[...props,...treeNames,...shapes].includes(o.type)&&[o.x,o.y,o.scale,o.rot,o.lean??0,o.z??0,o.pitch??0].every(Number.isFinite)&&o.scale>0&&o.scale<=2&&(!o.axes||Array.isArray(o.axes)&&o.axes.length===3&&o.axes.every(Number.isFinite))&&(!o.tint||/^#[0-9a-f]{6}$/i.test(o.tint))
 if(s.version!==1||!Object.hasOwn(seasonColors,s.season)||!s.objects.every(obj)||!s.groups.every(a=>a.length&&a.every(obj))||!Object.entries(s.land).every(([i,v])=>Number.isInteger(+i)&&+i>=0&&+i<land.N&&Number.isFinite(v[0])&&(!v[1]||Object.hasOwn(land.colors,v[1]))&&(v[2]==null||/^#[0-9a-f]{6}$/i.test(v[2]))))throw Error('Invalid island')
 return s
}
// start from the newer of the database draft and this browser's backup
let localDraft=null,localAt=0,cloudDraft=null,cloudAt=0
try{if(localStorage.getItem(key)){localDraft=validate(JSON.parse(localStorage.getItem(key)));localAt=+localStorage.getItem(key+'.at')||0}}catch{say('Could not restore the last draft.')}
if(!demoRun)try{
 const {data,error}=await client.from('island_edits').select('state,updated_at').eq('slot','draft').maybeSingle()
 if(error)throw error
 if(data){cloudDraft=validate(data.state);cloudAt=Date.parse(data.updated_at)}
}catch{cloud='Not saved';say('Could not load the saved draft. Working from this browser for now.')}
if(mirrorRun)cloudDraft=validate(await loadLiveIsland())
if(cloudDraft&&(mirrorRun||cloudAt>=localAt))state=cloudDraft
else if(localDraft){state=localDraft;if(!demoRun)await upload()}
land.restore(state.land);tidyIsland(state,land,isTree)                  // the draft itself stays as it was until something is changed here
focus(-146,-12,32);restore(false);focus(-146,-12,32);map();shadows()
const drawn=[scenery.draw()]
if(!demoRun||mirrorRun)drawn.push(Promise.all(['buildings','gardens'].map(t=>client.from(t).select('*'))).then(async([b,g])=>{
 if(b.error||g.error)throw b.error||g.error
 const owners=[...new Set([...b.data,...g.data].map(r=>r.owner))],who=owners.length?await client.from('players').select('id,name').in('id',owners):{}   // for the name signs; without it they say A friend
 return scenery.drawHomes(b.data.map(toBuilding),g.data.map(toGarden),new Map((who.data||[]).map(p=>[p.id,p.name])))
}).catch(e=>{console.warn('Homes',e);say('Could not load the homes of friends. Reload to try again.')}))
if(mirrorRun)Promise.all(drawn).then(()=>{
 rebuild()   // first: it finds out what the game leaves out
 const shown=state.objects.filter(o=>!hidden.has(o.id)),spots=list=>list.map(o=>[o.x,o.y])
 console.log('MIRROR '+JSON.stringify({...snapshot({x:L.start[0],y:L.start[1]},height,spots(shown.filter(o=>!isTree(o))),spots(shown.filter(isTree)),scenery.bushes()),scenery:scenery.group.getObjectsByProperty('visible',true).filter(o=>o.userData.label).map(o=>o.userData.label)}))
})
say('Island ready • Select a tool below')
let prev=0
const demo=new URLSearchParams(location.search).get('demo')
if(demo==='editor'||demo==='land'){
 const before=JSON.stringify(state),previousPast=past,previousFuture=future
 past=[];future=[]
 try{
  if(demo==='editor'){
   const count=state.objects.length
   mode='Add';choice='Boulder';addAt(-146,-12)
   let rock=state.objects.at(-1);rock.x+=2;rock.rot=45;record()
   const tree=state.objects.findIndex(isTree);state.objects.splice(tree,1)
   const deleted=state.objects.length===count
   state=validate(JSON.parse(past.pop()))
   const readBack=validate(JSON.parse(JSON.stringify(state)))
   const ok=deleted&&readBack.objects.length===count+1&&readBack.objects.at(-1).x===-144&&readBack.objects.at(-1).rot===45
   console.log('EDIT '+JSON.stringify({ok,count}))
   say(ok?'EDIT • Object checks passed':'EDIT • Check failed')
  }else{
   const h=height(-146,-12)
   land.brush(-146,-12,8,1,'Raise',0)
   const raised=height(-146,-12)>h&&pass(-146,-12)
   const sea=height(285,115)<-.3
   land.brush(285,115,8,1,'Beach',0)
   const point={x:285,y:115},elevation=height(285,115)
   land.stroke(point,point,{radius:3,opacity:1,softness:.5,hex:'#9555ff',preset:'',erase:false},new Map())
   const copy=validate(JSON.parse(JSON.stringify(state)))
   land.restore(copy.land)
   const colored=land.sample(285,115)==='#9555ff'&&height(285,115)===elevation
   land.stroke(point,point,{radius:3,erase:true},new Map())
   const ok=colored&&height(285,115)===elevation&&land.sample(285,115)!=='#9555ff'&&raised&&sea&&pass(285,115)&&pass(286,115)
   console.log('LAND '+JSON.stringify({ok,raised,sea}))
   say(ok?'LAND • Terrain checks passed':'LAND • Check failed')
  }
 }finally{state=JSON.parse(before);past=previousPast;future=previousFuture;mode='Explore';setLand();rebuild();ui()}
}
renderer.setAnimationLoop(time=>{
 if(night)relight();const dt=Math.min(.06,(time-prev)/1000);prev=time;update(dt)
 scenery.update(dt,camera.position);sky.update(dt,walking?9:orbit.getDistance())
 const p=walking?villager.position:orbit.target
 $('#status').textContent=(walking?'Walking':cloud)+'  ·  '+Math.round(p.x)+', '+Math.round(-p.z)+' m'
 land.river.tick(time*.001);painted.sea.offset.set(time*.000013,time*.000028);if(!window.__still)renderer.render(scene,camera)   // held still by the smoke tests, as in the game
})

