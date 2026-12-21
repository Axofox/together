// The wood workshop and the tool shop. Models: tools/shops.py, painted maps: tools/shop_textures.py.
// The models carry only material names and tints; the maps are shared, so both shops load them once.
import * as THREE from 'three';

const DIR = './assets/shops/';
const TEXTURE = { boards: 'wood', timber: 'wood', door: 'wood', stone: 'stone', plaster: 'plaster', roof: 'roof', copper: 'metal', brass: 'metal', iron: 'metal', steel: 'metal' };
const SPIN = { saw: ['x', 16], flywheel: ['x', 5], gear: ['z', 1.1], pinion: ['z', -2.2] };   // idle machines turn slowly, a kick speeds them up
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
function material(src, renderer, prepare) {
  if (!mats.has(src.name)) {
    mats.set(src.name, (async () => {
      const m = new THREE.MeshStandardMaterial({ name: src.name, color: src.color.clone(), roughness: 0.85 });
      if (src.name === 'glow') { m.emissive = new THREE.Color('#ffb04a'); m.emissiveIntensity = 0.85; m.color.multiplyScalar(0.25); }
      const tex = TEXTURE[src.name];
      if (tex) {
        const [color, normal, orm] = await Promise.all(['color', 'normal', 'orm'].map(k => map(`${tex}_${k}`, renderer)));
        Object.assign(m, { map: color, normalMap: normal, aoMap: orm, roughnessMap: orm, metalnessMap: orm, roughness: 1, metalness: 0.6 });
        m.normalScale.set(1, -1);                       // same turn the glTF loader makes when a mesh has no tangents
        if (tex === 'metal') { m.color.multiplyScalar(0.8); m.envMap = reflections(renderer); m.envMapIntensity = 0.38; }
      }
      prepare(m);
      return m;
    })());
  }
  return mats.get(src.name);
}

// Returns { obj, hook(name) -> world position, kick(), update(dt) }.
export async function loadShop(name, { loader, renderer, prepare }) {
  const { scene: obj } = await loader.loadAsync(`${DIR}${name}.glb`);
  const meshes = [];
  obj.traverse(o => { if (o.isMesh) meshes.push(o); });
  await Promise.all(meshes.map(async o => {
    o.material = await material(o.material, renderer, prepare);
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
