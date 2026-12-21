// The wood workshop and the tool shop. Models: tools/shops.py, painted maps: tools/shop_textures.py.
// The models carry only material names and tints; the painted maps are shared, so both shops load them once.
// Each building adds one map of its own on a second UV: red shade in corners, green dirt, blue broad tone.
import * as THREE from 'three';

const DIR = './assets/shops/';
const TEXTURE = { boards: 'wood', timber: 'wood', door: 'wood', stone: 'stone', block: 'block', clay: 'block', brick: 'brick', plaster: 'plaster', roof: 'roof', paint: 'paint', copper: 'copper', iron: 'iron', brass: 'metal', steel: 'metal' };
const METAL = new Set(['metal', 'copper', 'iron']);
const SPIN = { saw: ['x', 16], flywheel: ['x', 5], gear: ['z', 1.1] };   // idle machines turn slowly, a kick speeds them up
const IDLE = 0.16;
const maps = new Map(), mats = new Map();
let sky = null;

function map(file, renderer) {
  if (!maps.has(file)) {
    maps.set(file, new THREE.TextureLoader().loadAsync(DIR + file + '.webp').then(t => {
      t.flipY = false;
      t.wrapS = t.wrapT = THREE.RepeatWrapping;
      t.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy());
      if (file.endsWith('_color')) t.colorSpace = THREE.SRGBColorSpace;
      return t;
    }));
  }
  return maps.get(file);
}
// metal needs something to reflect: a small soft sky, warm at the horizon
function reflections(renderer) {
  if (sky) return sky;
  const s = new THREE.Scene(), g = new THREE.SphereGeometry(10, 24, 12), c = [], p = g.attributes.position;
  const low = new THREE.Color('#5a5a3c'), mid = new THREE.Color('#ffe2bf'), top = new THREE.Color('#8fb0d8'), k = new THREE.Color();
  for (let i = 0; i < p.count; i++) {
    const h = p.getY(i) / 10;
    k.copy(mid).lerp(h > 0 ? top : low, Math.min(1, Math.abs(h) * 2.2)); c.push(k.r, k.g, k.b);
  }
  g.setAttribute('color', new THREE.Float32BufferAttribute(c, 3));
  s.add(new THREE.Mesh(g, new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.BackSide })));
  const pm = new THREE.PMREMGenerator(renderer);
  sky = pm.fromScene(s, 0.04).texture;
  pm.dispose();
  return sky;
}
// Same numbers as SHADE, DIRT and DIRT_AMOUNT in tools/shops.py.
function weather(m, macro) {
  const prev = m.onBeforeCompile, key = m.customProgramCacheKey();
  m.onBeforeCompile = (sh, rd) => {
    prev(sh, rd);
    sh.uniforms.uMacro = { value: macro };
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', '#include <common>\nattribute vec2 macroUv; varying vec2 vMacroUv;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvMacroUv = macroUv;');
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', '#include <common>\nuniform sampler2D uMacro; varying vec2 vMacroUv;')
      .replace('#include <map_fragment>', `#include <map_fragment>
        vec3 macro = texture2D(uMacro, vMacroUv).rgb, shade = mix(vec3(0.30, 0.23, 0.24), vec3(1.0), macro.r);
        diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.105, 0.075, 0.045), macro.g * 0.62) * mix(vec3(0.84, 0.84, 0.87), vec3(1.12, 1.10, 1.06), macro.b) * shade;`)
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance *= shade;');
  };
  m.customProgramCacheKey = () => key + '-weather';
}
function material(shop, src, renderer, prepare) {
  const id = shop + ':' + src.name;
  if (!mats.has(id)) {
    mats.set(id, (async () => {
      const m = new THREE.MeshStandardMaterial({ name: src.name, color: src.color.clone(), roughness: 0.85 });
      if (src.name === 'glow') { m.emissive = new THREE.Color('#ffb04a'); m.emissiveIntensity = 0.85; m.color.multiplyScalar(0.25); }
      const tex = TEXTURE[src.name];
      if (tex) {
        const [color, normal, orm] = await Promise.all(['color', 'normal', 'orm'].map(k => map(`${tex}_${k}`, renderer)));
        Object.assign(m, { map: color, normalMap: normal, aoMap: orm, roughnessMap: orm, metalnessMap: orm, roughness: 1, metalness: 0.6 });
        m.normalScale.set(1.3, -1.3);                    // same turn the glTF loader makes when a mesh has no tangents
        if (METAL.has(tex)) { m.color.multiplyScalar(0.8); m.envMap = reflections(renderer); m.envMapIntensity = 0.38; }
      }
      prepare(m);
      weather(m, await map(shop + '_macro', renderer));
      return m;
    })());
  }
  return mats.get(id);
}

// Returns { obj, hook(name) -> world position, kick(), update(dt) }.
export async function loadShop(name, { loader, renderer, prepare }) {
  const { scene: obj } = await loader.loadAsync(`${DIR}${name}.glb`);
  const meshes = [];
  obj.traverse(o => { if (o.isMesh) meshes.push(o); });
  await Promise.all(meshes.map(async o => {
    o.geometry.setAttribute('macroUv', o.geometry.attributes.uv1);
    o.geometry.deleteAttribute('uv1');
    o.material = await material(name, o.material, renderer, prepare);
    o.castShadow = o.receiveShadow = true;
  }));
  const wheels = Object.entries(SPIN).map(([n, [axis, speed]]) => ({ node: obj.getObjectByName(n), axis, speed })).filter(w => w.node);
  const stack = obj.getObjectByName('hook_steam');
  const puffs = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(0.13, 1), new THREE.MeshStandardMaterial({ color: '#fffaf0', roughness: 1, transparent: true, opacity: 0.55, depthWrite: false }), 7);
  puffs.frustumCulled = false;
  obj.add(puffs);
  const pose = new THREE.Object3D();
  let speed = IDLE, age = 0;
  function update(dt) {
    speed += (IDLE - speed) * Math.min(1, dt * 0.8);
    age += dt * (0.25 + speed * 0.5);
    for (const w of wheels) w.node.rotation[w.axis] += w.speed * speed * dt;
    for (let i = 0; i < puffs.count; i++) {
      const u = (age + i / puffs.count) % 1;
      pose.position.copy(stack.position).add({ x: Math.sin(i * 2.4 + u * 2) * 0.12 + u * 0.35, y: u * 1.5, z: Math.cos(i * 1.7) * 0.1 });
      pose.scale.setScalar(Math.sin(Math.PI * Math.min(1, u * 1.02)) * (0.6 + u * 1.3) * (0.7 + 0.5 * Math.min(1, speed)));
      pose.updateMatrix();
      puffs.setMatrixAt(i, pose.matrix);
    }
    puffs.instanceMatrix.needsUpdate = true;
  }
  update(0);
  return {
    obj, update,
    kick() { speed = 1.6; },
    get speed() { return speed; },
    hook(n) { obj.updateWorldMatrix(true, true); return obj.getObjectByName('hook_' + n).getWorldPosition(new THREE.Vector3()); },
  };
}
