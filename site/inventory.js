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
 function lamp(x,y){
  glow(x,y,0,.235,.52)
  for(let i of [-1,1])for(let j of [-1,1])b(x+i*.16,y,j*.16,.039,.54,.039,metal)
  tube(x,y-.29,0,.18,.11,gold,8,.29);tube(x,y+.39,0,.38,.26,green,8,.08);tube(x,y+.56,0,.07,.12,gold)
 }
 if(rocks.includes(type)){
  const stone=(x,y,z,w,h,d,m)=>{let o=put(new T.DodecahedronGeometry(1),m,x,y,z);o.scale.set(w,h,d);o.rotation.y=x*3+.4}
  if(type==='Stone slab')stone(0,.15,0,1.52,.23,1.08,'#9b9380')
  if(type==='Mossy rock'){stone(0,.42,0,1.18,.92,1,'#807d70');stone(-.11,.88,0,1.05,.53,.88,'#788d41')}
  if(type==='Rock cluster')for(let [x,z,r] of [[-.5,.2,.9],[.62,0,.62],[.1,1,.41],[-.82,1,.29]])stone(x,r*.35,z,r,r*.85,r*.9,x<0?'#807d77':'#a09888')
  if(type==='Cliff outcrop')for(let i=-2;i<=2;i++){let h=4.8-Math.abs(i)*1.25; tube(i*1.12,h/2,Math.cos(i)*.45,1.42,h,i%2?'#837972':'#938c80',7,.94)}
 }else if(lights[type]&&type!=='Campfire'){
  let y=lights[type]
  tube(0,.14,0,.32,.28,rock,8,.24);tube(0,.4,0,.185,.32);tube(0,.49+y*.5-.4,0,.114,y-.16,green,10,.085)
  for(let h of [.55,y-.39])tube(0,h,0,.145,.09,gold)
  if(type==='Twin lantern'){
   b(0,y-.37,0,1.68,.13,.14,green);for(let i of [-1,1])lamp(i*.62,y)
  }else lamp(0,y)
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
