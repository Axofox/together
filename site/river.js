import * as T from 'three'
import {waterMaterial,WATER_TIME} from './waterlook.js'

// Layout coordinates in metres, lake to ocean. The final stations sink below the swell.
const course = [
 [-100,4,3.89],[-75,5,3.89],[-58,3,3.89],[-49,1,3.89],
 [-43,-5,3.83],[-38,-13,3.72],[-32,-19,3.51],[-24,-21,3.18],
 [-12,-18,2.77],[-5,-17,2.57],[3,-18,2.31],[11,-22,2.08],
 [18,-26,1.82],[24,-33,1.54],[30,-39,1.13],[35,-46,.78],
 [40,-54,.42],[46,-60,.10],[52,-66,-.20],[60,-76,-.62]
]
const stations = course.map(([x,y])=>x-.65*y)
function profile(x,y) {
  const s=x-.65*y
  let i=1
  while(i<stations.length-1 && stations[i]<s)i++
  const t=T.MathUtils.clamp((s-stations[i-1])/(stations[i]-stations[i-1]),0,1)
  const [a,b,h]=course[i-1], [c,d,k]=course[i]
  return [s,h+t*(k-h),((y-b)*(c-a)-(x-a)*(d-b))/Math.hypot(c-a,d-b)]
}

// Match the terrain's triangle diagonal so shorelines follow the actual bed.
export function makeRiver(scene,height) {
  const positions=[], flow=[], indices=[], vertices=new Map()
  const geo=new T.BufferGeometry()
  function vertex(x,y) {
    const key=x+512*y
    if(vertices.has(key))return vertices.get(key)
    const [s,h,across]=profile(x,y)
    const id=positions.length/3
    positions.push(x,h,-y)
    flow.push(s*.84,across,0)
    vertices.set(key,id)
    return id
  }
  for(let y=-85;y<32;y++)for(let x=-104;x<69;x++){
    const [s,,cross]=profile(x+.5,y+.5)
    const lake=Math.hypot(x+74,y-4)<27
    if(!lake && (s < -60 || s>106 || Math.abs(cross)>14))continue
    const a=vertex(x,y),b=vertex(x+1,y),c=vertex(x+1,y+1),d=vertex(x,y+1)
    indices.push(a,b,c,a,c,d)
  }
  const pos=new T.Float32BufferAttribute(positions,3)
  const data=new T.Float32BufferAttribute(flow,3)
  geo.setAttribute('position',pos)
  geo.setAttribute('currentData',data)
  geo.setIndex(indices)
  geo.computeVertexNormals()
  // What stands in the lake (the fishing hut, site/fishhut.js): rings run out from every pile, the paddle wheel leaves a wake,
  // the shaded water below the deck is choppy with light dancing on it, and lamps shine on the surface.
  const PILES=32,LAMPS=6
  const hut={uHut:{value:new T.Vector3(0,0,0)},uDeck:{value:new T.Vector4(0,0,1,1)},uWheel:{value:new T.Vector3()},uPileN:{value:0},
    uPiles:{value:Array.from({length:PILES},()=>new T.Vector2())},uLamps:{value:Array.from({length:LAMPS},()=>new T.Vector3())},uLampLevel:{value:0}}
  // Same paint as the sea (waterlook.js). currentData: metres along the river, across, depth.
  const mat=waterMaterial('river',{
    uniforms:hut,
    pars:`uniform vec3 uHut,uWheel; uniform vec4 uDeck; uniform int uPileN; uniform vec2 uPiles[${PILES}]; uniform vec3 uLamps[${LAMPS}]; uniform float uLampLevel;`,
    attributes:'attribute vec3 currentData;',
    varyings:'varying vec3 vCurrent;',
    vertex:`
      vCurrent=currentData;
      float crest=sin(currentData.x*1.9-uWaterTime*2.2+sin(currentData.y*1.7));
      transformed.y+=crest*.022*smoothstep(.04,.5,currentData.z)*smoothstep(-54.,-34.,currentData.x);`,
    body:`
      float depth=max(vCurrent.z,0.),t=uWaterTime;
      float river=smoothstep(-54.,-34.,vCurrent.x), sea=smoothstep(73.,81.,vCurrent.x);
      waterStill=1.-.7*river;
      vec3 water=paintWater(vP.xz,vec2(0.),depth,smoothstep(1.,5.,depth)*(1.-river));
      // the current: long soft strokes that drift downstream and bend round the curves
      vec2 q=vec2(vCurrent.x-t*1.15,vCurrent.y+sin(vCurrent.x*.31-t*.4)*.25);
      vec4 slow=texture2D(uRipples,q*vec2(.045,.16)),quick=texture2D(uRipples,(q-vec2(t*.5,0.))*vec2(.10,.42)+.37);
      float stroke=smoothstep(.57,.70,slow.r*.6+quick.r*.4);
      water*=1.+(slow.r-.5)*.5*river;
      vec4 n=texture2D(uRipples,vP.xz/6.+vec2(t*.012,-t*.008));
      float rim=1.-smoothstep(.03,.20,depth+(n.r-.5)*.16+.025*sin(t*.9+n.g*4.+vP.x*.6));
      float foam=rim*.8+stroke*.42*river*(1.-sea);
      vec2 at=vec2(vP.x,-vP.z);
      if(uPileN>0 && distance(at,uHut.xy)<uHut.z){
        float lap=0.; vec2 push=vec2(0.);
        for(int i=0;i<${PILES};i++){
          if(i>=uPileN)break;
          vec2 d=at-uPiles[i]; float r=length(d);
          if(r>2.2)continue;
          float w=sin(r*12.-t*3.4+float(i)*1.9)*exp(-r*1.7)*(1.-smoothstep(1.5,2.2,r));
          lap+=w; push+=d/max(r,.05)*w;
          foam+=(1.-smoothstep(.17,.32,r+(n.r-.5)*.22+.03*sin(t*2.3+float(i)*2.)))*.55;
        }
        vec2 wd=at-uWheel.xy; float wr=length(wd);                             // the wheel: strong rings, and foam that drifts off behind it
        float churn=sin(wr*8.-uWheel.z*5.)*exp(-wr*.75)*(1.-smoothstep(3.,4.5,wr));
        lap+=churn*1.3; push+=wd/max(wr,.05)*churn*1.3;
        float behind=wd.y+.4, wake=smoothstep(-.6,.5,behind)*(1.-smoothstep(1.2,5.5,behind))*(1.-smoothstep(.35,.75+behind*.18,abs(wd.x+.25*sin(behind*1.3-t))));
        float froth=texture2D(uRipples,vec2(at.x*.36,at.y*.21-uWheel.z*.11)).g*.7+texture2D(uRipples,vec2(at.x*.21+.4,at.y*.33-uWheel.z*.17)).r*.6;
        foam+=wake*smoothstep(.55,.85,froth)*.8;
        vec2 q2=abs(at-uDeck.xy)-uDeck.zw;
        float under=1.-smoothstep(-.5,.7,max(q2.x,q2.y));                      // the small, quick water below the deck
        vec4 c1=texture2D(uRipples,at/3.1+vec2(t*.045,t*.031)),c2=texture2D(uRipples,at.yx/2.3-vec2(t*.052,t*.024));
        waterSlope+=push*.9+(c1.ba+c2.ba-1.)*under*.8;
        water*=1.+lap*.55;
        water+=water*under*(smoothstep(.30,.75,c1.g*c2.g*1.6)*1.5-.12);
        for(int i=0;i<${LAMPS};i++){                                             // a warm path of light, broken by the ripples
          vec2 d=at-uLamps[i].xy; float g=exp(-dot(d,d)*.55);
          waterGlow+=vec3(1.,.50,.16)*g*uLamps[i].z*uLampLevel*(.13+.26*smoothstep(.34,.80,c1.r*.5+c2.r*.5+lap*.4));
        }
      }
      diffuseColor.rgb=addFoam(water,foam);
      // clear at the edge, and gone over the sea before the river sinks below the waves
      diffuseColor.a=max(mix(.5,.98,smoothstep(.02,.45,depth)),waterFoam*.9)*(1.-sea);`
  })
  mat.depthWrite=false
  const mesh=new T.Mesh(geo,mat)
  mesh.name='Lake outlet and tidal channel'
  mesh.receiveShadow=true
  mesh.renderOrder=1
  scene.add(mesh)
  function refresh(cx,cy,r){
    if(cx+r < -104 || cx-r>70 || cy+r < -85 || cy-r>32)return
    for(let i=0;i<pos.count;i++){
      const x=pos.getX(i), y=-pos.getZ(i)
      if(Math.abs(x-cx)<=r+1 && Math.abs(y-cy)<=r+1)
        data.setZ(i,pos.getY(i)-height(x,y))
    }
    data.needsUpdate=true
  }
  function depth(x,y){
    if(x < -104 || x>69 || y < -85 || y>32)return 0
    const [s,h,cross]=profile(x,y)
    if(Math.hypot(x+74,y-4)>27 && (s < -60 || s>106 || Math.abs(cross)>14))return 0
    return Math.max(0,h-height(x,y))
  }
  const level=(x,y)=>profile(x,y)[1]      // height of the water surface
  // positions in island metres. middle: x, y, how far its water reaches; deck: x, y, half sizes; lamps: x, y, strength
  function around({middle,deck,piles,wheel,lamps}){
    hut.uHut.value.set(...middle);hut.uDeck.value.set(...deck);hut.uWheel.value.set(...wheel,0)
    piles.slice(0,PILES).forEach((p,i)=>hut.uPiles.value[i].set(...p));hut.uPileN.value=Math.min(PILES,piles.length)
    lamps.slice(0,LAMPS).forEach((p,i)=>hut.uLamps.value[i].set(...p))
  }
  function lit(level,turn){hut.uLampLevel.value=level;hut.uWheel.value.z=turn}
  return {mesh,refresh,depth,level,around,lit,tick:t=>{WATER_TIME.value=t}}
}
