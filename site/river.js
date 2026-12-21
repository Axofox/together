import * as T from 'three'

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
  const clock={value:0}
  const mat=new T.MeshStandardMaterial({roughness:.36,metalness:.02,transparent:true,depthWrite:false})
  mat.onBeforeCompile=shader=>{
    shader.uniforms.riverTime=clock
    shader.vertexShader='attribute vec3 currentData; varying vec3 vCurrent; uniform float riverTime;\n'+shader.vertexShader.replace('#include <begin_vertex>',`
      #include <begin_vertex>
      vCurrent=currentData;
      float crest=sin(currentData.x*1.9-riverTime*3.1+sin(currentData.y*1.7));
      transformed.y+=crest*.034*smoothstep(.04,.5,currentData.z);
    `)
    shader.fragmentShader=`
      varying vec3 vCurrent;
      uniform float riverTime;
      float rippleHash(vec2 p){
        vec3 q=fract(p.xyx*vec3(.1031,.1030,.0973));
        q+=dot(q,q.yzx+33.33);
        return fract((q.x+q.y)*q.z);
      }
      float ripple(vec2 p){
        vec2 i=floor(p),u=fract(p);
        u=u*u*(3.-2.*u);
        return mix(mix(rippleHash(i),rippleHash(i+vec2(1,0)),u.x),
                   mix(rippleHash(i+vec2(0,1)),rippleHash(i+1.),u.x),u.y);
      }
    `+shader.fragmentShader.replace('#include <color_fragment>',`
      float depth=vCurrent.z;
      float river=smoothstep(-54.,-34.,vCurrent.x);
      float t=riverTime;
      vec2 uv=vCurrent.xy;
      float bend=sin(uv.x*.62+uv.y*.7-t*.92)*.18;
      vec2 q=vec2(uv.x-t*1.65,uv.y+bend);
      float a=ripple(q*vec2(.68,2.8));
      float b=ripple((q+vec2(t*.48,0.))*vec2(1.7,6.4));
      float lake=ripple(uv*vec2(1.9,3.5)-vec2(t*.62,t*.22));
      float detail=mix(lake,.68*a+.32*b,river);
      vec3 tint=mix(vec3(.115,.72,.56),vec3(.025,.35,.42),smoothstep(.0,1.5,depth));
      tint=mix(tint,vec3(.016,.235,.32),smoothstep(1.6,5.5,depth));
      float glint=smoothstep(.72,.94,detail);
      // Fade over the ocean before the river descends below the waves.
      tint=mix(tint,vec3(.039,.49,.49),smoothstep(62.,76.,vCurrent.x));
      diffuseColor.a=1.-smoothstep(74.,81.,vCurrent.x);
      float foam=(1.-smoothstep(.02,.18,depth))*(.23+.46*b);
      diffuseColor.rgb=mix(tint*(.85+.31*detail),vec3(.79,1.,.96),foam+.47*glint);
    `)
  }
  const mesh=new T.Mesh(geo,mat)
  mesh.name='Lake outlet and tidal channel'
  mesh.receiveShadow=true
  mesh.renderOrder=1
  mesh.onBeforeRender=()=>{clock.value=performance.now()*.001}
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
  return {mesh,refresh,depth}
}
