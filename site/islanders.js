import * as T from 'three';
const titles=['tinkerer','fisher','courier','forager','aviator','blacksmith','gardener','sailor','lantern keeper','chimney sweep','alchemist','musician','tailor','carpenter','baker','clockmaker'];
const colors=['Teal','Coral','Honey','Leaf','Blue','Plum','Rose'];
const dyes=['148681','ed6244','ffae1a','7e992c','547ac0','844475','df596a'];
// IDs 1–16 preserve each artist palette. Subsequent rows are player dyes.
const indexOfLook=n=>Number.isInteger(n)&&n>=1&&n<=128?n-1:0;
const material=new T.MeshStandardMaterial({vertexColors:true,roughness:.72});
material.defines.NO_SNOW='';                 // people keep moving: snow does not settle on them (site/snow.js)
const fabrics=new Map();
const wornMaterials=new Map();
let trail;
function weathered(base){
  if(!trail)return base;
  if(!wornMaterials.has(base)){
    const m=base.clone();
    m.map=trail;m.defines.NO_SNOW='';
    // Blender's non-color map packs thread height, dry earth, and road dust.
    // Negative wear marks non-cloth triangles sharing the same draw call.
    m.onBeforeCompile=shader=>{
      shader.vertexShader='attribute float panelWear; varying float vWear;\n'+
        shader.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvWear=panelWear;');
      shader.fragmentShader='varying float vWear;\n'+shader.fragmentShader
        .replace('#include <map_fragment>', '')
        .replace('#include <color_fragment>',`
          #include <color_fragment>
          vec3 fabric=texture2D(map,vMapUv).rgb;
          if(vWear>=0.0){
            diffuseColor.rgb*=0.92+0.16*fabric.r;
            diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.105,.046,.017),fabric.g*vWear*.31);
            diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.57,.356,.161),fabric.b*vWear*.15);
          }
        `);
    };
    wornMaterials.set(base,m);
  }
  return wornMaterials.get(base);
}
let assets;
function load(){
  return assets??=fetch('./islanders.json').then(r=>{
    if(!r.ok)throw Error('Villagers unavailable');
    return Promise.all([r.json(),new T.TextureLoader().loadAsync('./trail-linen.webp').catch(()=>null)]).then(([models,texture])=>{
      trail=texture;
      return models;
    });
  }).catch(e=>{assets=null;throw e});
}
// Soft edges: a corner takes the light of the faces around it that turn away less than 50 degrees, big faces count most. Flat stays flat, a worn edge rounds off.
function softNormals(verts,faces){
  const n=faces.length/4,face=new Float32Array(n*3),around=new Map(),at=k=>verts[k]+'_'+verts[k+1]+'_'+verts[k+2],out=new Float32Array(n*9);
  for(let f=0;f<n;f++){
    const [a,b,c]=[0,1,2].map(j=>3*faces[4*f+j]),d=(i,j,k)=>(verts[i+k]-verts[j+k])/1000;
    const ux=d(b,a,0),uy=d(b,a,1),uz=d(b,a,2),vx=d(c,a,0),vy=d(c,a,1),vz=d(c,a,2);
    face[3*f]=uy*vz-uz*vy;face[3*f+1]=uz*vx-ux*vz;face[3*f+2]=ux*vy-uy*vx;
    for(let j=0;j<3;j++){const k=at(3*faces[4*f+j]);around.has(k)?around.get(k).push(f):around.set(k,[f])}
  }
  for(let f=0;f<n;f++){
    const x=face[3*f],y=face[3*f+1],z=face[3*f+2],l=Math.hypot(x,y,z);
    for(let j=0;j<3;j++){
      let a=0,b=0,c=0;
      for(const g of around.get(at(3*faces[4*f+j]))){
        const p=face[3*g],q=face[3*g+1],r=face[3*g+2];
        if(g===f||p*x+q*y+r*z>.64*l*Math.hypot(p,q,r)){a+=p;b+=q;c+=r}
      }
      const m=Math.hypot(a,b,c)||1;out.set([a/m,b/m,c/m],9*f+3*j);
    }
  }
  return out;
}
function geometry(model){
  const palette=model.palette.map(c=>c==='cloth'?null:new T.Color('#'+c));
  const parts=[];
  for(const [name,[pivot,verts,faces,ao]] of Object.entries(model.parts)){
    const pos=[],rgb=[],fixed=[],cloth=[],uv=[];
    const panels=model.textiles?.[name], wear=[];
    let cursor=0;
    for(let i=0;i<faces.length;i+=4){
      const color=palette[faces[i+3]];
      const textile=panels?.[cursor]===i/4;
      if(textile)cursor++;
      for(let j=0;j<3;j++){
        const k=3*faces[i+j];
        (color?fixed:cloth).push(pos.length/3);
        pos.push(verts[k]/10000,verts[k+1]/10000,verts[k+2]/10000);
        if(panels){
          if(textile){
            uv.push(panels[cursor++]/4096,panels[cursor++]/4096);
            wear.push(panels[cursor++]/255);
          }else{
            uv.push(0,0);
            wear.push(-1);
          }
        }
        const light=(ao?.[k/3]??255)/255;
        if(color)rgb.push(color.r*light,color.g*light,color.b*light);else rgb.push(light,light,light);
      }
    }
    const geo=new T.BufferGeometry();
    geo.setAttribute('position',new T.Float32BufferAttribute(pos,3));
    geo.setAttribute('color',new T.Float32BufferAttribute(rgb,3));
    if(panels){
      geo.setAttribute('uv',new T.Float32BufferAttribute(uv,2));
      geo.setAttribute('panelWear',new T.Float32BufferAttribute(wear,1));
    }
    geo.setIndex(fixed.concat(cloth));
    if(fixed.length)geo.addGroup(0,fixed.length,0);
    if(cloth.length)geo.addGroup(fixed.length,cloth.length,1);
    geo.setAttribute('normal',new T.BufferAttribute(softNormals(verts,faces),3));
    parts.push({name,geo,pivot});
  }
  return parts;
}
// Hats (tools/hats.py): one more mesh on the head. Whatever a villager wears there comes off, the hair is pressed flat below LINE.
const HEAD=.93;
export const HATS=['beanie','straw','acorn','mushroom','teapot','inventor'];
const LINE=.5;
let hatBox;
const loadHats=()=>hatBox??=fetch('./hats.json').then(r=>{if(!r.ok)throw Error('Hats unavailable');return r.json()}).catch(e=>{hatBox=null;throw e});
function flatHead(model,{hide,drop},wideBrim){
  const [pivot,verts,faces,ao]=model.parts.head,v=verts.slice(),gone=new Set();
  for(const [a,b] of hide)for(let i=a;i<=b;i++)gone.add(i);
  for(const [a,b,by] of drop)for(let i=a;i<=b;i++)v[3*i+1]-=by;
  for(let i=0;i<v.length;i+=3){
    v[i+1]=Math.min(v[i+1],LINE*10000);
    const wide=v[i+1]>4650?(Math.abs(v[i]/4000)**2.1+Math.abs(v[i+2]/3700)**2.1)**(1/2.1):0;   // corners that would stick out of the hat's opening
    if(wide>1){v[i]/=wide;v[i+2]/=wide}
    const out=wideBrim?Math.hypot(v[i],v[i+2]/.94)-3900:0;       // a flat brim shows from above: all hair around the opening goes under it
    if(out>0)v[i+1]=Math.min(v[i+1],4300-out*.22);
  }
  const f=[];
  for(let i=0;i<faces.length;i+=4)if(!gone.has(faces[i]))f.push(...faces.slice(i,i+4));
  return geometry({palette:model.palette,parts:{head:[pivot,v,f,ao]}})[0].geo;
}
function wear(head,model,hat,box,materials){
  const brim=hat==='straw'||hat==='inventor';
  head.geometry=(model.flat??={})[brim]??=flatHead(model,box.heads[model.name],brim);
  const h=box.hats[hat];h.meshes??=geometry(h);
  for(const {name,geo,pivot} of h.meshes){
    const mesh=new T.Mesh(geo,materials);
    mesh.name=name;mesh.position.fromArray(pivot).multiplyScalar(.0001);
    mesh.castShadow=mesh.receiveShadow=true;
    if(name.startsWith('gear'))mesh.onBeforeRender=()=>{mesh.rotation.z=performance.now()/1400*(name==='gear'?1:-1.5)};   // nine teeth drive six
    head.add(mesh);
  }
}
// Shoes (tools/shoe_shop.py): the villager's own boots come off both legs, a left shoe goes on, mirrored for the right foot.
export const SHOES=['clogs','bunnies','ducks','frogs','wings','steamers'];
let shoeBox;
const loadShoes=()=>shoeBox??=fetch('./shoes.json').then(r=>{if(!r.ok)throw Error('Shoes unavailable');return r.json()}).catch(e=>{shoeBox=null;throw e});
const MOVES={                                    // parts of their own, on the clock
  gear:m=>{m.rotation.x=performance.now()/900},
  wing:m=>{const t=performance.now()/1000,beat=Math.max(0,Math.sin(t*1.1));m.rotation.z=-.10+(.10+.35*beat)*Math.sin(t*(beat>.4?13:2.2))},
  ears:m=>{m.rotation.x=.10*Math.sin(performance.now()/420)},
};
function bareLeg(model,name,box){
  const [pivot,points,faces,ao]=model.parts[name],verts=points.slice(),{off,lift,to}=box.feet[model.name][name],gone=new Set(),f=[],panels=model.textiles?.[name],kept=[];
  for(const [a,b] of off)for(let i=a;i<=b;i++)gone.add(i);
  for(const [a,b] of lift)for(let i=a;i<=b;i++)verts[3*i+1]=to;
  for(let i=0,c=0;i<faces.length;i+=4){
    const stays=!gone.has(faces[i]);
    if(panels?.[c]===i/4){if(stays)kept.push(f.length/4,...panels.slice(c+1,c+10));c+=10}
    if(stays)f.push(...faces.slice(i,i+4));
  }
  return geometry({palette:model.palette,parts:{[name]:[pivot,verts,f,ao]},textiles:panels&&{[name]:kept}})[0].geo;
}
function putOn(leg,name,model,shoe,box,materials){
  const s=box.shoes[shoe],pair=new T.Group();
  s.meshes??=geometry(s);
  pair.name='shoe';pair.scale.x=name==='leg_R'?-1:1;
  for(const {name:part,geo,pivot} of s.meshes){
    const mesh=new T.Mesh(geo,materials);
    mesh.name=part==='shoe'?'sole':part;mesh.position.fromArray(pivot).multiplyScalar(.0001);
    mesh.castShadow=mesh.receiveShadow=true;
    if(MOVES[part])mesh.onBeforeRender=()=>MOVES[part](mesh);
    pair.add(mesh);
  }
  leg.userData.boots=leg.geometry;
  leg.geometry=leg.userData.bare=(model.bare??={})[name]??=bareLeg(model,name,box);
  leg.add(pair);
}
// Skates are strapped to the villager's own boots: while they are on, the shoes from the tailor wait.
export function ownBoots(legs,on){
  for(const leg of legs)if(leg?.userData.boots){leg.geometry=on?leg.userData.boots:leg.userData.bare;leg.getObjectByName('shoe').visible=!on}
}
// The tool from the picture, for the small scenes in site/manners.js: built the first time a villager takes it out. k: 0 put away, up to 1 in the hand.
export function takeOut(group,k){
  const {model,materials}=group.userData.kit??{};
  if(!model)return null;
  let own=group.userData.own;
  if(!own){
    if(!k)return null;
    const both=['L','R'].filter(n=>model.parts['hold_'+n]&&model.parts.prop),at=n=>new T.Vector3().fromArray(model.parts[n][0]).multiplyScalar(.0001);
    own=group.userData.own={arms:{},hand:both[0],prop:null};
    const part=name=>{
      const {geo}=model.meshes.find(p=>p.name===name),mesh=new T.Mesh(geo,geo.attributes.uv?materials.map(weathered):materials);
      mesh.castShadow=mesh.receiveShadow=true;return mesh;
    };
    for(const n of both){const arm=own.arms[n]=part('hold_'+n);arm.position.copy(at('hold_'+n));group.add(arm)}
    if(both.length){
      const mesh=part('prop'),middle=(mesh.geometry.computeBoundingBox(),mesh.geometry.boundingBox.getCenter(new T.Vector3())),holder=both.length>1?group.getObjectByName('body'):own.arms[both[0]];     // what takes two hands hangs on the body
      own.prop=new T.Group();own.prop.add(mesh);mesh.position.copy(middle).negate();
      own.prop.position.copy(middle).add(at('prop')).sub(at(both.length>1?'body':'hold_'+both[0]));holder.add(own.prop);
    }
  }
  for(const [n,arm] of Object.entries(own.arms)){arm.visible=k>0;group.getObjectByName('arm_'+n).visible=!(k>0)}
  if(own.prop)own.prop.visible=k>0;
  return own;
}
function make(model,tint,preview=false,hat=null,box=null,shoe=null,shop=null){
  const group=new T.Group();
  group.userData.hat=!!hat;group.userData.shoe=shoe;
  const color=dyes[tint-1]||model.base;
  if(!fabrics.has(color)){const m=new T.MeshStandardMaterial({color:'#'+color,vertexColors:true,roughness:.84});m.defines.NO_SNOW='';fabrics.set(color,m)}
  model.meshes??=geometry(model);
  group.userData.who=model.name;group.userData.kit={model,materials:[material,fabrics.get(color)]};
  for(let {name,geo,pivot} of model.meshes){
    // With the prop comes the arm that carries it (hold_L for arm_L); in the game both hands hang free.
    if(!preview&&(name==='prop'||name.startsWith('hold')))continue;
    if(preview&&model.parts[name.replace('arm','hold')]&&name.startsWith('arm'))continue;
    name=name.replace('hold','arm');
    const materials=[material,fabrics.get(color)];
    const mesh=new T.Mesh(geo,geo.attributes.uv?materials.map(weathered):materials);
    mesh.name=name;mesh.position.fromArray(pivot).multiplyScalar(.0001);
    mesh.castShadow=mesh.receiveShadow=true;
    if(name==='head'){mesh.scale.setScalar(HEAD);mesh.position.y+=.03}   // a little smaller than built, on a neck that shows, like the pictures; a hat comes along
    if(name==='head'&&hat)wear(mesh,model,hat,box,materials);
    if(shoe&&name.startsWith('leg'))putOn(mesh,name,model,shoe,shop,materials);
    mesh.userData.home=mesh.position.clone();
    group.add(mesh);
  }
  return group;
}
export async function villager(look,hat=null,shoe=null){       // hat: one of HATS, shoe: one of SHOES; anything else is none
  const id=indexOfLook(look);
  if(!HATS.includes(hat))hat=null;
  if(!SHOES.includes(shoe))shoe=null;
  const [box,shop]=await Promise.all([hat&&loadHats().catch(e=>console.warn('Hat could not load',e)),shoe&&loadShoes().catch(e=>console.warn('Shoes could not load',e))]);
  return make((await load())[id%16],Math.floor(id/16),false,box?hat:null,box,shop?shoe:null,shop);
}
export async function galleryModels(){
  return (await load()).map(model=>{
    const actor=make(model,0,true);
    actor.name=model.name;
    actor.userData.restYaw=model.angle;
    actor.getObjectByName('head').rotation.set(...POSE);
    return actor;
  });
}
// The light of the pictures: one strong warm lamp from the front right, little fill, so the sides of every block stay darker than its front.
export function stage(scene,size=1024){
  const sun=new T.DirectionalLight(0xffedd5,3.2),rim=new T.DirectionalLight(0xffd9a0,2);
  sun.castShadow=true;sun.shadow.normalBias=.007;sun.shadow.mapSize.set(size,size);
  Object.assign(sun.shadow.camera,{left:-1.6,right:1.6,top:2,bottom:-1,near:1,far:14});sun.shadow.camera.updateProjectionMatrix();
  sun.position.set(4,6,4);rim.position.set(-2.2,3,-5);
  scene.add(new T.HemisphereLight(0xfff5e8,0xffdccb,1.42),sun,rim);
  return sun;
}
export const POSE=[-.19,0,.022];                // how the pictures hold their heads
const $=id=>document.getElementById(id);
function preview(signal){
  const canvas=$('turntable').cloneNode(false);
  $('turntable').replaceWith(canvas);
  const scene=new T.Scene(),camera=new T.OrthographicCamera(-1,1,1,-1,.1,30);
  const renderer=new T.WebGLRenderer({canvas,alpha:true,antialias:true});
  renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap;
  renderer.setPixelRatio(Math.min(2,devicePixelRatio));
  camera.position.set(0,1.62,6);camera.lookAt(0,.86,0);
  const sun=stage(scene);
  const resize=new ResizeObserver(()=>{
    const w=canvas.clientWidth,h=canvas.clientHeight;if(!w||!h)return;
    const aspect=w/h,half=Math.max(1.09,.79/aspect);
    Object.assign(camera,{left:-aspect*half,right:aspect*half,top:half,bottom:-half});
    camera.updateProjectionMatrix();renderer.setSize(w,h,false);
  });
  resize.observe(canvas);
  let actor,angle=.47,drag=null,start=0,frame;
  const reduced=matchMedia('(prefers-reduced-motion: reduce)');
  canvas.addEventListener('pointerdown',e=>{drag=e.clientX;canvas.setPointerCapture(e.pointerId)},{signal});
  canvas.addEventListener('pointermove',e=>{if(drag!==null){angle+=(e.clientX-drag)*.014;drag=e.clientX}},{signal});
  canvas.addEventListener('lostpointercapture',()=>drag=null,{signal});
  canvas.addEventListener('keydown',e=>{if(['ArrowRight','ArrowLeft'].includes(e.key)){angle+=e.key==='ArrowRight'?.35:-.35;e.preventDefault()}},{signal});
  function render(now){
    if(actor){
      const t=reduced.matches?0:(now-start)/1000;
      const bob=.012*Math.sin(3*t);
      actor.rotation.y=angle+(drag===null?.07*Math.sin(t*1.6):0);
      for(const m of actor.children)if(!m.name.startsWith('leg'))m.position.y=m.userData.rest+bob;
      const head=actor.getObjectByName('head');
      head.rotation.x=POSE[0];head.rotation.z=POSE[2]+.047*Math.sin(t*2.35);
      head.rotation.y=POSE[1]+.105*Math.sin(t*1.9);
      const hand=actor.getObjectByName(['Pip','Nell'].includes(actor.name)?'arm_L':'arm_R');
      const wave=(t+6)%8;
      const lift=actor.name!=='Rio' && wave<1.8?Math.sin(Math.PI*wave/1.8)**2:0;
      hand.rotation.z=(hand.name==='arm_L'?1:-1)*lift*(2.3+.24*Math.sin(15*t));
      hand.rotation.x=-lift*.5;
      renderer.render(scene,camera);
    }
    frame=requestAnimationFrame(render);
  }
  frame=requestAnimationFrame(render);
  signal.addEventListener('abort',()=>{cancelAnimationFrame(frame);resize.disconnect();sun.shadow.dispose();renderer.dispose();renderer.forceContextLoss()});
  return (model,tint,hat,box,shoe,shop)=>{
    if(actor)scene.remove(actor);
    if(actor?.name!==model.name){start=performance.now();angle=model.angle}
    actor=make(model,tint,true,hat,box,shoe,shop);actor.name=model.name;
    for(const m of actor.children)m.userData.rest=m.position.y;
    scene.add(actor);
  };
}
export async function profileForm({first,name='',look=1,hat=null,shoe=null,online,account=false,authenticate,notice,taken}){
  const models=await load(),[box,shop]=await Promise.all([HATS.includes(hat)?loadHats().catch(()=>null):null,SHOES.includes(shoe)?loadShoes().catch(()=>null):null]);
  const dialog=$('join'),input=$('nameIn'),form=$('joinForm');
  const controller=new AbortController(),signal=controller.signal;
  const id=indexOfLook(look);
  let who=id%16,tint=Math.floor(id/16);
  const password=$('islandPassword'), modes=$('accountModes'), submit=$('joinGo');
  let mode='guest',busy=false;
  modes.hidden=!online||account;
  $('logOut').hidden=!account;
  input.readOnly=account;
  input.value=name;
  $('joinGo').textContent=first?'Join the island':'Save changes';
  $('joinCancel').hidden=first;
  $('joinNote').textContent=online?'You can change your look anytime.':'Solo mode · Changes stay on this device.';
  const draw=preview(signal);
  function paint(){
    const m=models[who];
    $('chosenName').textContent=m.name;
    $('chosenRole').textContent='The '+titles[who];
    $('originalDye').style.backgroundColor='#'+m.base;
    for(const [parent,key] of [['faces',who],['dyes',tint]]){
      Array.from($(parent).children).forEach((b,i)=>b.setAttribute('aria-pressed',String(i===key)));
    }
    draw(m,tint,box?hat:null,box,shop?shoe:null,shop);
  }
  function button(label,fn){
    const b=document.createElement('button');b.type='button';b.title=label;b.setAttribute('aria-label',label);
    b.addEventListener('click',fn,{signal});return b;
  }
  $('faces').replaceChildren(...models.map((m,i)=>{
    const b=button(m.name+', the '+titles[i],()=>{who=i;paint()});
    const portrait=document.createElement('span');
    portrait.style.transform='translate('+(-13.1-24.65*(i%4))+'%,'+(-7.3-24.85*Math.floor(i/4))+'%)';
    b.append(portrait);return b;
  }));
  $('dyes').replaceChildren(...['Original',...colors].map((c,i)=>{
    const b=button(c,()=>{tint=i;paint()});
    if(i)b.style.backgroundColor='#'+dyes[i-1];else b.id='originalDye';
    return b;
  }));
  dialog.hidden=false;dialog.showModal();form.scrollTop=0;paint();
  $('faces').children[who].focus({preventScroll:true});
  return new Promise(resolve=>{
    function clear(){input.removeAttribute('aria-invalid');$('nameErr').textContent=''}
    function finish(v){if(busy)return;password.value='';controller.abort();dialog.close();dialog.hidden=true;clear();resolve(v)}
    const guestLabel=submit.textContent,guestNote=$('joinNote').textContent;
    let guestName=name;
    function select(next){
      if(busy)return;
      if(mode==='guest')guestName=input.value;
      mode=next;
      const login=mode==='login',create=mode==='create';
      form.dataset.mode=mode;
      input.value=login?'':guestName;
      input.autocomplete=mode==='guest'?'nickname':'username';
      password.value='';
      password.autocomplete=create?'new-password':'current-password';
      $('passwordRow').hidden=mode==='guest';
      password.disabled=mode==='guest';
      for(const b of modes.children)b.setAttribute('aria-current',String(b.dataset.mode===mode));
      $('joinTitle').textContent=login?'Welcome back':create?'Save your villager':account?'Your villager':'Who will you be?';
      form.querySelector('header p').textContent=login?'Bring back your character, outfit and progress.':create?'Keep this character and your progress on any device.':account?'Your outfit saves to your account.':'Pick a villager and make them yours.';
      submit.textContent=login?'Log in':create?'Create account':guestLabel;
      $('joinNote').textContent=login?'Logging in ends your previous session.':create?'Choose a password you only use here. There is no password reset.':account?'Signed in as '+name:guestNote;
      clear();
    }
    select(notice?'login':'guest');
    if(notice)$('nameErr').textContent=notice;
    if(name&&first)refuse();                                   // the name you asked for went to someone else
    for(const b of modes.children)b.addEventListener('click',()=>{select(b.dataset.mode);if(mode==='login')input.focus()},{signal});
    function refuse(){input.setAttribute('aria-invalid','true');$('nameErr').textContent='That name is taken. Choose another one.';$('nameErr').scrollIntoView({block:'center'})}
    async function run(action){
      if(busy)return;
      busy=true;form.setAttribute('aria-busy','true');
      const controls=Array.from(form.elements).filter(el=>!el.disabled);
      const details={name:input.value.trim(),password:password.value,look:who+1+16*tint};
      controls.forEach(el=>el.disabled=true);
      try{
        if(action==='guest'){
          if(!account&&await taken?.(details.name)){refuse();return}
          busy=false;finish({name:details.name.slice(0,24),look:details.look});return;
        }
        const result=await authenticate(action,details);
        if(result){busy=false;finish(result)}
      }catch(error){$('nameErr').textContent=error.message}
      finally{busy=false;form.removeAttribute('aria-busy');controls.forEach(el=>el.disabled=false)}
    }
    $('logOut').addEventListener('click',()=>run('logout'),{signal});
    password.addEventListener('input',clear,{signal});
    input.addEventListener('input',clear,{signal});
    dialog.addEventListener('cancel',e=>{e.preventDefault();if(!first)finish(null)},{signal});
    $('joinCancel').addEventListener('click',()=>finish(null),{signal});
    form.addEventListener('submit',e=>{
      e.preventDefault();
      if(!input.value.trim()){input.setAttribute('aria-invalid','true');$('nameErr').textContent='Enter a name your friends will see.';input.focus();return}
      if(mode!=='guest'){
        if(!password.value){$('nameErr').textContent='Enter a password.';password.focus();return}
      }
      run(mode);
    },{signal});
  });
}
