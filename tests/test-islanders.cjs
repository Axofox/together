const fs=require('fs'), assert=require('assert');
const source=fs.readFileSync('net.js','utf8');
const Online=new Function('store',source.slice(source.indexOf('class Emitter'),source.indexOf('class OfflineWorld')).replaceAll('export ','')+';return OnlineWorld')({set(){}});
let tracked,sent;
const channel={on(){return this},subscribe(fn){fn('SUBSCRIBED')},track(m){tracked=m},send(m){sent=m.payload}};
const sb={channel:()=>channel,rpc(key,p){if(key==='my_tools')return {data:[]};assert(p.p_look>=1&&p.p_look<=4);return {data:[{name:p.p_name,look:p.p_look}]}}};
(async()=>{
const w=new Online(sb,'a','b',{},[],[]);
const T=await import('./vendor/three.module.js');
const s=fs.readFileSync('islanders.js','utf8');
const make=new Function('T',s.slice(s.indexOf('const titles'),s.indexOf('export async'))+';trail=new T.Texture();return make')(T);
const data=JSON.parse(fs.readFileSync('islanders.json'));
for(const model of data){
 assert.deepEqual(Object.keys(model.textiles).sort(),['arm_L','arm_R','body','leg_L','leg_R']);
 for(const [part,panels] of Object.entries(model.textiles)){
  assert.equal(panels.length%10,0);
  const faces=model.parts[part][2];
  for(let k=0;k<panels.length;k+=10){
    const tri=panels[k];
    assert(tri*4<faces.length&&(!k||tri>panels[k-10]));
    assert(!['edac43','ffda75','a06428','a4a8ae','834426'].includes(model.palette[faces[tri*4+3]]));
  }
 }
}
for(let i=1;i<=128;i++){
 await w.join('test',i,0,1);assert.equal(tracked.look,i);
 await w.rename('new',i);assert.equal(tracked.look,i);
 w.sendPos({x:1,y:0});assert.equal(sent.look,i);
 const obj=make(data[(i-1)%16],Math.floor((i-1)/16));
 assert.equal(obj.children.length,6);
 for(const mesh of obj.children){
  const {uv,panelWear,position}=mesh.geometry.attributes;
  if(mesh.name==='head'){assert(!panelWear);continue}
  assert.equal(uv.count,position.count);
  assert.equal(panelWear.count,position.count);
  assert(uv.array.every(v=>Number.isFinite(v)&&v>=0&&v<=1));
  assert(panelWear.array.some(v=>v>0)&&panelWear.array.some(v=>v===-1));
  const shader={...T.ShaderLib.standard};
  mesh.material[0].onBeforeCompile(shader);
  assert(shader.vertexShader.includes('vWear=panelWear'));
  assert(shader.fragmentShader.includes('fabric.g*vWear'));
 }
let box=new T.Box3().setFromObject(obj);assert(box.max.y<1.92&&box.min.y>=0&&box.max.y>1.3);
}
console.log('128 model, join, rename and broadcast checks passed');
})()
