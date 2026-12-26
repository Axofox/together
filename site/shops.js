// The wood workshop, the tool shop, the tavern, the greenhouse, the robot store, the tailor, the farms and the quarry (and what is built from the same kit). Models: tools/shops.py, tools/tavern.py, tools/greenhouse.py, tools/robotstore.py, tools/tailor.py, tools/farm.py, tools/farms.py, tools/quarry.py, painted maps: tools/shop_textures.py.
// The models carry only material names and tints; the painted maps are shared, so both shops load them once.
// Each building adds one map of its own on a second UV: red shade in corners, green dirt, blue broad tone.
import * as THREE from 'three';

const DIR = './assets/shops/';
const TEXTURE = { boards: 'wood', timber: 'wood', door: 'wood', stone: 'stone', block: 'block', clay: 'block', paving: 'block', kerb: 'block', brick: 'brick', plaster: 'plaster', roof: 'roof', paint: 'paint', copper: 'copper', softcopper: 'softcopper', iron: 'iron', brass: 'metal', steel: 'metal', gold: 'metal', sign: 'sign', tavernsign: 'tavernsign', greensign: 'greensign', robotsign: 'robotsign', fishsign: 'fishsign', farmsign: 'farmsign', tailorsign: 'tailorsign', quarrysign: 'quarrysign', castlesign: 'castlesign', marketsign: 'marketsign', toad: 'metal', sky: 'cloth', meadow: 'plaster', nightcap: 'cloth', cliff: 'block', grit: 'block', mole: 'metal', cowsign: 'cowsign', pigsign: 'pigsign', goatsign: 'goatsign', rosy: 'plaster', linen: 'cloth', plum: 'cloth', tape: 'cloth', enamel: 'plaster', straw: 'straw', comb: 'metal', clover: 'plaster', sprig: 'plaster', lit: 'plaster' };
const PLANTS = new Set(['leaf', 'sprout', 'petal', 'frond']);
const GLOWS = { clover: ['#58c22a', 0.12, 0.3], sprig: ['#a4e03a', 0.2, 0.4], tomato: ['#ff3a10', 0.05, 0.95], grape: ['#7a3cff', 0.05, 1.0],
  ember: ['#ff3a08', 0.75, 1.1], blaze: ['#ff7a10', 0.8, 1.15], flare: ['#ffc23a', 0.85, 1.2] };   // things that shine by themselves, garden crops in the evening: colour, by day, by night
const NO_SNOW = new Set(['glim', 'lug', 'gust', 'robot', 'clover', 'coin', 'crops', 'pickaxe', 'gold', 'glow', 'lit', 'glass', 'ember', 'blaze', 'flare', 'bonfire_stick', 'bonfire_guitar']);   // models and materials snow does not settle on (site/snow.js): what moves about, is warm, or must be seen
const METAL = new Set(['metal', 'copper', 'softcopper', 'iron']);
const LIGHT = { morning: 0.3, day: 0.12, golden: 0.38, dusk: 0.8, night: 1 };   // how much the lamps matter in each light mood
// what a coat of paint covers (homes): the part it belongs to and how bright its texture is on average, so every colour comes out as chosen
const COAT = { door: ['door', 0.157], paint: ['door', 0.159], roof: ['roof', 0.163], clay: ['roof', 0.32] };
const wind = { value: 0 };
const lamps = [];                     // every glowing material, dimmed or lit together
let mood = 'golden', level = LIGHT.golden;   // level: how bright the lamps are right now
const SPIN = { saw: ['x', 16], flywheel: ['x', 5], handwheel: ['x', 6.1], spool: ['y', 1.2], gear: ['z', 1.1], key: ['x', 1.6], turntable: ['y', 1.5], paddle: ['x', 3.4],
  gear_b: ['z', -2.2], millwheel: ['z', 1.4], coin: ['y', 1.2], gear_c: ['z', 1.1], wheel_b: ['x', 5], wheel_c: ['x', 5], rotor: ['y', 9], prop: ['x', 11], prop_b: ['x', -11], drill: ['z', 7] };   // idle machines turn slowly, a kick speeds them up
const IDLE = 0.16;
const maps = new Map(), mats = new Map();
let sky = null;

const PUFF = new THREE.IcosahedronGeometry(0.13, 1);
let halo = null;
export function haloMap() {
  if (halo) return halo;
  const c = document.createElement('canvas'); c.width = c.height = 128;
  const g = c.getContext('2d'), r = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  for (const [at, a] of [[0, 0.9], [0.12, 0.5], [0.35, 0.16], [0.7, 0.03], [1, 0]]) r.addColorStop(at, `rgba(255,255,255,${a})`);
  g.fillStyle = r; g.fillRect(0, 0, 128, 128);
  return (halo = new THREE.CanvasTexture(c));
}
// Windows and lamps follow the light mood: hardly there at noon, bright at night.
export function setShopLight(name) {
  mood = name;
  easeShopLight(0);
}
export function easeShopLight(dt) {     // lamps light up and go out gently, never with a jump
  level += (LIGHT[mood] - level) * Math.min(1, dt * 1.6);
  for (const [m, low, high] of lamps) m.emissiveIntensity = low + (high - low) * level;
}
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
// how much snow reaches a spot: corners and eaves in the baked shade stay free, stone paths, steps, the bridge and garden beds are swept
const SNOW_OPEN = (m) => m.userData.swept ? '(0.12 + 0.25 * macro.r)' : m.name === 'paving' || m.name === 'joint' ? '(0.06 + 0.20 * macro.r)' : m.name === 'soil' ? '0.2' : m.name === 'kerb' ? '0.75' : 'smoothstep(0.25, 0.75, macro.r)';
// Same numbers as SHADE, DIRT, DIRT_AMOUNT, DUST and DUST_AMOUNT in tools/shops.py.
function weather(m, macro, coat = null) {
  const prev = m.onBeforeCompile, plant = PLANTS.has(m.name), dusty = !plant && m.name !== 'gold' && m.name !== 'lit' && m.name !== 'glass' && m.name !== 'paving' && m.name !== 'kerb', key = m.customProgramCacheKey() + (plant ? '-plant' : dusty ? '-dusty' : '') + (coat ? '-coat' : '');
  m.onBeforeCompile = (sh, rd) => {
    prev(sh, rd);
    sh.uniforms.uMacro = { value: macro };
    if (coat) sh.uniforms.uCoat = { value: new THREE.Vector4(...new THREE.Color(coat).toArray(), 1 / COAT[m.name][1]) };
    sh.uniforms.uWind = wind;
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', '#include <common>\nattribute vec2 macroUv; varying vec2 vMacroUv; varying float vUp; uniform float uWind;' + (plant ? ' attribute float bend;' : ''))
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvMacroUv = macroUv; vUp = normal.y;' + (plant ? `
        float gust = sin(uWind * 1.7 + position.x * 1.1 + position.z * 0.8) + 0.45 * sin(uWind * 4.3 + position.x * 5.0 + position.y * 3.0);
        transformed.xz += vec2(0.055, 0.03) * bend * bend * (gust + 0.5);` : ''));
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', '#define SNOW_OPEN ' + SNOW_OPEN(m) + (plant ? '\n#define SNOW_FROST 0.5' : '') + '\n#include <common>\nuniform vec4 uCoat; uniform sampler2D uMacro; varying vec2 vMacroUv; varying float vUp;')
      .replace('#include <map_fragment>', `#include <map_fragment>
        ${coat ? 'diffuseColor.rgb = mix(uCoat.rgb * (0.3 + 0.7 * dot(diffuseColor.rgb, vec3(0.2126, 0.7152, 0.0722)) * uCoat.a), diffuseColor.rgb, ' + (m.name === 'paint' ? 'smoothstep(0.02, 0.10, diffuseColor.r - diffuseColor.g)' : '0.0') + ');' : ''}   // new paint keeps the light and dark of the wood or tiles, and the chips
        vec3 macro = texture2D(uMacro, vMacroUv).rgb, shade = mix(vec3(0.30, 0.23, 0.24), vec3(1.0), macro.r);
        ${plant ? 'shade = mix(shade, vec3(1.0), 0.5);' : ''}
        diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.105, 0.075, 0.045), macro.g * ${plant ? '0.0' : '0.68'});
        ${dusty ? 'diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.43, 0.35, 0.24), smoothstep(0.55, 0.98, vUp) * macro.b * 0.30);' : ''}
        diffuseColor.rgb *= mix(vec3(0.84, 0.84, 0.87), vec3(1.12, 1.10, 1.06), macro.b) * shade;`)
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance *= shade;');
  };
  m.customProgramCacheKey = () => key + '-weather' + SNOW_OPEN(m);        // each amount of snow is a shader of its own
}
// Models that stand close together share one sheet of baked shade and dirt (tools/market.py --pack, 4 by 4 squares in this order), and so their materials:
// what stands still can then be drawn together (site/market.js).
const SHEETS = { market: ['market_eggs', 'market_milk', 'market_truffles', 'market_wool', 'market_kiss', 'market_photo', 'market_wheel', 'market_arch', 'market_lights', 'market_cart', 'market_harvest', 'market_table', 'market_knight', 'market_spit'] };
const sheetOf = (name) => { for (const [sheet, names] of Object.entries(SHEETS)) { const i = names.indexOf(name); if (i >= 0) return { sheet, x: i % 4 / 4, y: Math.floor(i / 4) / 4 }; } return null; };
function material(shop, src, renderer, prepare, coat = null) {
  const id = shop + ':' + src.name + (coat ? ':' + coat : '');
  if (!mats.has(id)) {
    mats.set(id, (async () => {
      const m = new THREE.MeshStandardMaterial({ name: src.name, color: coat ? '#ffffff' : src.color.clone(), roughness: 0.85 });
      if (NO_SNOW.has(shop) || NO_SNOW.has(src.name)) m.defines.NO_SNOW = '';
      if (shop === 'stonestep' || shop === 'bridge' && src.name === 'boards') m.userData.swept = true;       // people walk here
      if (src.name === 'glow') { m.emissive = new THREE.Color('#ffa63e'); m.color.multiplyScalar(0.25); lamps.push([m, 0.75, 1.9]); }
      if (src.name === 'lit') { m.emissive = new THREE.Color('#ff9d48'); lamps.push([m, 0.25, 1.5]); }
      if (src.name === 'cliff') m.color.multiply(new THREE.Color(1.75, 1.45, 1.1));         // warm sandstone, also in the shade of its hill
      if (src.name === 'straw') m.color.multiplyScalar(1.3);          // keeps it yellow in warm light
      if (GLOWS[src.name]) { const [c, low, high] = GLOWS[src.name]; m.emissive = new THREE.Color(c); m.roughness = 0.4; lamps.push([m, low, high]); }
      if (src.name === 'glass') Object.assign(m, { side: THREE.DoubleSide, transparent: true, opacity: 0.16, depthWrite: false, roughness: 0.15, envMap: reflections(renderer), envMapIntensity: 0.6, emissive: new THREE.Color('#ff9d48') }), lamps.push([m, 0, 0.7]);   // clear panes, warm in the evening
      if (PLANTS.has(src.name)) { m.side = THREE.DoubleSide; m.roughness = 0.65; }
      const tex = TEXTURE[src.name];
      if (tex) {
        const [color, normal, orm] = await Promise.all(['color', 'normal', 'orm'].map(k => map(`${tex}_${k}`, renderer)));
        Object.assign(m, { map: color, normalMap: normal, aoMap: orm, roughnessMap: orm, metalnessMap: orm, roughness: 1, metalness: 0.6 });
        m.normalScale.set(1.3, -1.3);                    // same turn the glTF loader makes when a mesh has no tangents
        if (src.name === 'lit') m.emissiveMap = color;
        if (src.name === 'brass' || src.name === 'gold') m.metalness = 0.95;
        if (src.name === 'gold') { m.color.setRGB(0.86, 0.43, 0.01); m.emissive = new THREE.Color('#8a5200'); m.emissiveIntensity = 0.35; }   // deep: the tone mapping washes bright yellow out
        if (METAL.has(tex)) { if (src.name !== 'gold') m.color.multiplyScalar(0.8); m.envMap = reflections(renderer); m.envMapIntensity = src.name === 'gold' ? 0.9 : 0.38; }
      }
      prepare(m);
      weather(m, await map(shop + '_macro', renderer), coat);
      return m;
    })());
  }
  return mats.get(id);
}

const models = new Map();                // each model loads once; every copy shares its shapes and materials
async function loadModel(name, tools) {
  if (!models.has(name)) {
    const loading = readModel(name, tools);
    models.set(name, loading);
    loading.catch(() => models.delete(name));
  }
  return (await models.get(name)).clone();
}
async function readModel(name, { loader, renderer, prepare }) {
  const { scene: obj } = await loader.loadAsync(`${DIR}${name}.glb`);
  const meshes = [], on = sheetOf(name);
  obj.traverse(o => { if (o.isMesh) meshes.push(o); });
  await Promise.all(meshes.map(async o => {
    o.geometry.setAttribute('macroUv', o.geometry.attributes.uv1);
    o.geometry.deleteAttribute('uv1');
    if (on) { const uv = o.geometry.attributes.macroUv, at = new Float32Array(uv.count * 2); for (let i = 0; i < uv.count; i++) { at[i * 2] = on.x + uv.getX(i) / 4; at[i * 2 + 1] = on.y + uv.getY(i) / 4; } o.geometry.setAttribute('macroUv', new THREE.BufferAttribute(at, 2)); }
    if (PLANTS.has(o.material.name)) {                    // how far each point sways: the plain uv, root 0 to tip 1 (glTF counts v downwards)
      const uv = o.geometry.attributes.uv, b = new Float32Array(uv.count);
      for (let i = 0; i < b.length; i++) b[i] = 1 - uv.getY(i);
      o.geometry.setAttribute('bend', new THREE.BufferAttribute(b, 1));
    }
    o.material = await material(on?.sheet ?? name, o.material, renderer, prepare);
    o.castShadow = o.receiveShadow = o.material.name !== 'glass';
  }));
  setShopLight(mood);
  return obj;
}
// A single kit part (rail fence, gate): the Studio's inventory and the game share it.
export const loadPiece = (name, tools) => loadModel(name, tools);
// One gold coin, 32 cm across.
export async function loadCoin(tools) {
  const coin = (await loadModel('coin', tools)).getObjectByName('gold_coin');
  coin.position.set(0, 0, 0);
  coin.removeFromParent();
  return coin;
}

// The hanging lantern of the giant tree (site/lanterntree.js): one { geometry, material } per material, hanging from its zero point.
export async function loadLantern(tools) {
  const parts = [];
  (await loadModel('lantern', tools)).traverse(o => { if (o.isMesh) parts.push(o); });
  return parts;
}
export const lampLevel = () => level;     // how bright lamps are right now, 0 to 1

// Homes: paint = { door, roof }, each a colour or null for how it was built.
async function repaint(obj, name, paint, { renderer, prepare }) {
  const parts = [];
  obj.traverse(o => { if (o.isMesh && COAT[o.material.name]) parts.push(o); });
  const now = await Promise.all(parts.map(o => { const coat = paint[COAT[o.material.name][0]]; return coat ? material(name, o.material, renderer, prepare, coat) : mats.get(name + ':' + o.material.name); }));
  if (obj.userData.paint === paint) parts.forEach((o, i) => { o.material = now[i]; });       // else: another colour was picked meanwhile
}
// Returns { obj, hook(name) -> world position, kick(), update(dt) }.
export async function loadShop(name, tools) {
  const obj = await loadModel(name, tools), paint = (p) => repaint(obj, name, obj.userData.paint = p, tools);
  if (tools.paint) await paint(tools.paint);
  const node = n => obj.getObjectByName(n), hookAt = n => node('hook_' + n)?.position;
  const wheels = Object.entries(SPIN).map(([n, [axis, speed]]) => ({ node: node(n), axis, speed })).filter(w => w.node);
  const swing = node('swing'), board = node('board'), vane = node('vane'), piston = node('piston'), lids = node('lids'), eyes = node('eyes'), flywheel = node('flywheel'), tail = node('tail'), fins = ['fin_a', 'fin_b'].map(node), needle = node('needle'), needleY = needle?.position.y;
  const pistonZ = piston?.position.z, phase = name.length;
  const gaze = new THREE.Vector2(0, -0.6), look = new THREE.Vector3(), eyesAt = eyes?.position.clone();   // where the eyes look: right and up, a circle of 1
  const pose = new THREE.Object3D();
  // steam from the engine, slower and greyer smoke from the chimney
  const clouds = [['steam', '#fffaf0', 0.55, 7, 0.25, 1.5, 0.75], ['smoke', '#b9aeb4', 0.5, 9, 0.10, 2.8, 1.5]].filter(c => hookAt(c[0])).map(([n, color, opacity, count, pace, rise, size]) => {
    const puffs = new THREE.InstancedMesh(PUFF, new THREE.MeshStandardMaterial({ color, roughness: 1, transparent: true, opacity, depthWrite: false }), count);
    puffs.frustumCulled = false;
    obj.add(puffs);
    return { puffs, from: hookAt(n), pace, rise, size, age: 0 };
  });
  // lamp light: one real light in front of the building, soft halos on the lamp and in the shop window
  const light = new THREE.PointLight('#ff9a48', 0, 11, 1.7);
  if (tools.light !== false) { light.position.copy(hookAt('light')); obj.add(light); }   // many homes: only their windows glow, every real light costs the phone
  const bulbs = []; obj.traverse(o => { if (o.name.startsWith('hook_bulb_')) bulbs.push([o.name.slice(5), 0.9, 0.65]); });
  const halos = [['lamp', 1.5, 0.75], ['window', 3.2, 0.30], ...bulbs].filter(h => hookAt(h[0])).map(([n, size, bright]) => {
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: haloMap(), color: '#ff9c45', blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, fog: false }));
    s.position.copy(hookAt(n)); s.position.z += 0.25; s.scale.setScalar(size); s.bright = bright; obj.add(s);
    return s;
  });
  let speed = IDLE, t = phase * 3;
  function update(dt, someone) {              // someone: the world position the eyes follow, if any
    t += dt;
    wind.value = t;
    speed += (IDLE - speed) * Math.min(1, dt * 0.8);
    for (const w of wheels) w.node.rotation[w.axis] += w.speed * speed * dt;
    if (piston) piston.position.z = pistonZ + Math.sin(flywheel.rotation.x) * 0.10;
    if (needle) needle.position.y = needleY + 0.09 * (1 - Math.cos(node('handwheel').rotation.x * 2));                                    // the tailor's machine: two stitches a turn, up from the cloth
    if (lids) { const u = t % 5.3, shut = Math.max(0, 1 - Math.abs(u - 0.12) / 0.12, u > 2.6 ? 1 - Math.abs(u - 2.72) / 0.12 : 0); lids.scale.y = 1 + 0.95 * shut; }   // the robot store blinks
    if (eyes) {                                                                              // nobody there: they look about, slowly
      if (someone) { obj.worldToLocal(look.copy(someone)).sub(eyesAt); look.multiplyScalar(1.5 / Math.max(look.length(), 0.1)); }
      else look.set(Math.sin(t * 0.5) * 0.7, -0.35, 0);
      const far = Math.max(1, Math.hypot(look.x, look.y)), ease = 1 - Math.exp(-dt * 7);
      gaze.x += (look.x / far - gaze.x) * ease; gaze.y += (look.y / far - gaze.y) * ease;
      eyes.position.x = eyesAt.x + gaze.x * 0.11; eyes.position.y = eyesAt.y + 0.095 + gaze.y * 0.12;   // the model rests with its pupils 0.095 below the middle
    }
    const gust = Math.sin(t * 0.37) * 0.6 + Math.sin(t * 0.83 + 1) * 0.4;                    // slow, uneven wind
    if (swing) swing.rotation.z = Math.sin(t * 1.55) * (0.045 + 0.03 * gust);
    if (board) board.rotation.x = Math.sin(t * 2.3) * (0.06 + 0.05 * gust);
    if (tail) tail.rotation.y = Math.sin(t * 1.1) * 0.20 + Math.sin(t * 6) * 0.10 * Math.max(0, speed - IDLE);                    // the fishing hut and the farm's hen wag, harder when something happened
    if (fins[0]) fins.forEach((f, i) => { f.rotation.z = (i ? -1 : 1) * (0.10 + Math.sin(t * 1.3 + 0.6) * 0.14); });
    if (vane) vane.rotation.y = 0.5 + gust * 0.7 + Math.sin(t * 2.1) * 0.06;
    for (const c of clouds) {
      c.age += dt * (c.pace + speed * c.pace * 2);
      for (let i = 0; i < c.puffs.count; i++) {
        const u = (c.age + i / c.puffs.count) % 1;
        pose.position.copy(c.from).add({ x: Math.sin(i * 2.4 + u * 2) * 0.12 + u * u * (0.5 + 0.3 * gust) * c.rise * 0.5, y: u * c.rise, z: Math.cos(i * 1.7) * 0.1 });
        pose.scale.setScalar(Math.sin(Math.PI * Math.min(1, u * 1.02)) * (c.size + u * 1.3 * c.size) * (0.8 + 0.4 * Math.min(1, speed)));
        pose.updateMatrix();
        c.puffs.setMatrixAt(i, pose.matrix);
      }
      c.puffs.instanceMatrix.needsUpdate = true;
    }
    const flame = level * (1 + 0.05 * Math.sin(t * 9.1) + 0.04 * Math.sin(t * 14.7 + 2));  // oil lamps are never quite still
    light.intensity = 18 * flame * flame;
    halos.forEach(h => { h.material.opacity = flame * h.bright; });
  }
  update(0);
  return {
    obj, update, gaze, paint,
    remove() { obj.removeFromParent(); clouds.forEach(c => { c.puffs.material.dispose(); c.puffs.dispose(); }); halos.forEach(h => h.material.dispose()); },
    kick() { speed = 1.6; },
    get speed() { return speed; },
    hook(n) { obj.updateWorldMatrix(true, true); return obj.getObjectByName('hook_' + n).getWorldPosition(new THREE.Vector3()); },
  };
}
