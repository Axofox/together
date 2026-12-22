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
  // Same paint as the sea (waterlook.js). currentData: metres along the river, across, depth.
  const mat=waterMaterial('river',{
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
  return {mesh,refresh,depth,level,tick:t=>{WATER_TIME.value=t}}
}
