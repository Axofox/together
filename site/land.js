import * as T from 'three'
import {makeRiver} from './river.js'
// Layout coordinates are east, north, elevation. One metre per sample.
export function terrain(src,scene){
 const W=769,H=641,N=W*H,idx=(x,y)=>(y+320)*W+x+384
 const original=new Float32Array(N).fill(-8),base=new Float32Array(N*3)
 const {verts:v,tris:t,cols:c}=src,lava=new Set(src.lava)
 for(let i=0;i<t.length;i+=3){
  let [[a,b,h],[d,e,k],[f,g,l]]=[0,1,2].map(j=>v.slice(t[i+j]*3,t[i+j]*3+3).map(n=>n/100))
  const det=(e-g)*(a-f)+(f-d)*(b-g)
  if(Math.abs(det)<1e-8)continue
  for(let y=Math.ceil(Math.min(b,e,g));y<=Math.max(b,e,g);y++)
  for(let x=Math.ceil(Math.min(a,d,f));x<=Math.max(a,d,f);x++){
   const u=((e-g)*(x-f)+(f-d)*(y-g))/det,w=((g-b)*(x-f)+(a-f)*(y-g))/det
   if(u<-.00001||w<-.00001||u+w>1.00001)continue
   let n=idx(x,y),z=u*h+w*k+(1-u-w)*l
   if(z<original[n])continue
   original[n]=z
   for(let j=0;j<3;j++)base[n*3+j]=lava.has(i/3)?[1,.23,.04][j]:c[i+j]/255
  }
 }
 const colors={Grass:'#86b95b',Meadow:'#c3cf69',Dirt:'#b58056',Sand:'#efd18b',Rock:'#888487',Path:'#dab174'}
 const paint=Object.fromEntries(Object.entries(colors).map(([k,v])=>[k,new T.Color(v)]))
 let z=original.slice(),edits={},tiles=[]
 const material=new T.MeshStandardMaterial({vertexColors:true,flatShading:true,roughness:1})
 for(let y=-320;y<320;y+=64)for(let x=-384;x<384;x+=64){
  const g=new T.PlaneGeometry(64,64,64,64);g.rotateX(-Math.PI/2)
  g.setAttribute('color',new T.BufferAttribute(new Float32Array(65*65*3),3))
  const m=new T.Mesh(g,material);m.position.set(x+32,0,-y-32);m.receiveShadow=true
  m.userData={x,y};tiles.push(m);scene.add(m)
 }
 // Optional third value stores a blended sRGB colour. Old two-element edits still work.
 const scratch=new T.Color()
 let covered=null                              // (x,y) where old 'Path' paint is not drawn, because the game has stone paths there
 let road=null                                 // (x,y) => 0 to 1: how much of the ground is one of the game's dirt roads (dirtroads.js)
 let bed=new Map(),lay=null                    // lay(height)=>Map: heights under roads and steps (steps.js), on top of your own ones
 const own=n=>bed.get(n)??edits[n]?.[0]??original[n]        // the ground without what level() did to it
 const underPath=n=>covered?.(n%W-384,Math.floor(n/W)-320)
 function ground(n,entry=edits[n]){
  if(entry?.[1]==='Path'&&underPath(n))entry=null
  if(entry?.[2] && /^#[0-9a-f]{6}$/i.test(entry[2]))return scratch.set(entry[2])
  return paint[entry?.[1]]||(original[n]<-.3&&z[n]>-.4?paint.Sand:scratch.fromArray(base,n*3))
 }
 const mixed=new T.Color()
 function surface(n){                          // what you see: the painted ground with the roads on top
  const c=ground(n),w=road?road(n%W-384,Math.floor(n/W)-320):0
  return w&&z[n]>-.3?mixed.copy(c).lerp(paint.Path,w):c
 }
 function sample(x,y){return '#'+surface(idx(Math.round(x),Math.round(y))).getHexString()}
 function stroke(from,to,{radius:r,opacity,softness,hex,preset,erase},coverage){
  const dx=to.x-from.x,dy=to.y-from.y,len=dx*dx+dy*dy
  const x0=Math.max(-383,Math.ceil(Math.min(from.x,to.x)-r)),x1=Math.min(383,Math.floor(Math.max(from.x,to.x)+r))
  const y0=Math.max(-319,Math.ceil(Math.min(from.y,to.y)-r)),y1=Math.min(319,Math.floor(Math.max(from.y,to.y)+r))
  const target=new T.Color(hex),current=new T.Color()
  for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++){
   const t=len?Math.max(0,Math.min(1,((x-from.x)*dx+(y-from.y)*dy)/len)):0
   const d=Math.hypot(x-from.x-t*dx,y-from.y-t*dy)/r,n=idx(x,y)
   if(d>1||z[n]<-.3)continue
   const f=softness?Math.min(1,(1-d)/softness):1
   const strength=erase?1:opacity*f*f*(3-2*f)
   const prev=coverage.get(n)
   if(strength<.001||prev?.strength>=strength)continue
   const originalColor=prev?.originalColor||ground(n).clone()
   coverage.set(n,{strength,originalColor})
   const h=own(n)
   if(erase){
    if(h===original[n])delete edits[n]
    else edits[n]=[h,'']
   }else if(strength===1&&preset&&!underPath(n))edits[n]=[h,preset]
   else edits[n]=[h,underPath(n)?'':preset,'#'+current.copy(originalColor).lerp(target,strength).getHexString()]
  }
  update((x0+x1)/2,(y0+y1)/2,Math.max(x1-x0,y1-y0)/2+1,true)
 }
 const river=makeRiver(scene,height)
 function update(x0=0,y0=0,r=1000,colorOnly=false){
  if(!colorOnly)river.refresh(x0,y0,r)
  for(const m of tiles){
   const {x,y}=m.userData
   if(Math.abs(x+32-x0)>33+r||Math.abs(y+32-y0)>33+r)continue
   const g=m.geometry,{position:p,color:c}=g.attributes
   let high=-10
   for(let j=0;j<65;j++)for(let i=0;i<65;i++){
    let n=idx(x+i,y+64-j),q=j*65+i,h=z[n],col=surface(n)
    high=Math.max(high,h);p.setY(q,h)
    let f=.95+.09*((Math.imul(n,2654435761)>>>0)/4294967296)
    c.setXYZ(q,f*(col?.r??base[n*3]),f*(col?.g??base[n*3+1]),f*(col?.b??base[n*3+2]))
   }
   c.needsUpdate=true;if(!colorOnly){m.visible=high>-.31;p.needsUpdate=true;g.computeBoundingSphere()}
  }
 }
 function restore(data){edits=data;z.set(original);for(let n in edits)z[n]=edits[n][0];if(lay){bed=lay(height,(x,y)=>river.depth(x,y)>0,idx);for(const [n,h] of bed)z[n]=h}update()}
 function height(x,y){
  if(Math.abs(x)>=384||Math.abs(y)>=320)return -8
  let a=Math.floor(x),b=Math.floor(y),n=idx(a,b),u=x-a,v=y-b
  return u>v?z[n]*(1-u)+z[n+1]*(u-v)+z[n+W+1]*v:z[n]*(1-v)+z[n+W]*(v-u)+z[n+W+1]*u
 }
 // Levels the ground under a home without touching the Studio's edits: at(x,y,ground) gives the new height.
 function level(cx,cy,r,at){
  for(let y=Math.max(-319,Math.floor(cy-r));y<=Math.min(319,cy+r);y++)for(let x=Math.max(-383,Math.floor(cx-r));x<=Math.min(383,cx+r);x++){
   const n=idx(x,y);z[n]=at(x,y,own(n))
  }
  update(cx,cy,r)
 }
 function brush(cx,cy,r,power,mode,level,color){
  let changes=[]
  for(let y=Math.ceil(cy-r);y<=cy+r;y++)for(let x=Math.ceil(cx-r);x<=cx+r;x++){
   let d=Math.hypot(x-cx,y-cy)/r
   if(d>1||Math.abs(x)>=383||Math.abs(y)>=319)continue
   const n=idx(x,y),h=own(n),f=1-d*d*(3-2*d),a=power*f,s=(own(n-1)+own(n+1)+own(n-W)+own(n+W))/4
   let next={Raise:h+a,Lower:h-a,Smooth:h+(s-h)*Math.min(a,1),Flatten:h+(level-h)*Math.min(a,1),Roughen:h+a*(Math.random()-.5),Paint:h,Hill:h+a*r*.4,Mound:h+a*r*.17,Crater:h+power*r*(.12*Math.exp(-80*(d-.72)**2)-.35*f),Bay:h-a*r*.6,Cliff:h+(d<.8?power*r*.35:0),Beach:Math.max(h,-8+9*Math.min(1,f*3))}[mode]
   changes.push([n,[Math.round(Math.min(140,Math.max(-30,next))*100)/100,...(mode==='Paint'?[color]:edits[n]?.slice(1)||[''])]])
  }
  for(const [n,p] of changes){edits[n]=p;z[n]=p[0];bed.delete(n)}
  update(cx,cy,r)
 }
 return {river,height,restore,level,bare:at=>{covered=at},trail:at=>{road=at},bed:at=>{lay=at},brush,stroke,sample,tiles,colors,N}
}
