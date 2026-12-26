// Trees in the locked style. Models and leaf atlas: tools/trees.py, bark: tools/shop_textures.py.
// One tree is one instanced mesh with two materials, bark and leaves. The models' vertex colours are numbers:
// bark: R shade, G moss. Leaves: R shade, G height (sunlit top), B a random number per twig.
import * as THREE from 'three';
import { lampLevel } from './shops.js';

const DIR = './assets/';
// Each species: its leaf atlas and bark, how strongly the bark is tinted, how mossy it gets, and the leaf tint low and high in the crown.
// fall: three colours its leaves turn to in autumn (linear), from the first to the last; a kind without it stays green, like in real life.
export const SPECIES = {
  oak: { leaves: 'oak', bark: 'bark', wood: [1.72, 1.60, 1.36], moss: 1, deep: [0.72, 1.02, 0.80], sunny: [1.50, 1.48, 0.85], fall: [[0.80, 0.40, 0.035], [0.72, 0.19, 0.022], [0.46, 0.075, 0.025]] },
  birch: { leaves: 'birch', bark: 'birch', wood: [1.26, 1.18, 1.05], moss: 0.35, deep: [0.80, 1.00, 0.80], sunny: [1.30, 1.26, 0.80], fall: [[1.08, 0.80, 0.03], [1.22, 0.70, 0.015], [1.20, 0.50, 0.012]] },
  apple: { leaves: 'apple', bark: 'bark', wood: [1.60, 1.56, 1.45], moss: 1, deep: [0.85, 1.02, 0.85], sunny: [1.45, 1.50, 1.05], petals: [1.46, 0.98, 1.02], fall: [[0.92, 0.74, 0.03], [1.10, 0.60, 0.02], [1.00, 0.34, 0.02]] },
  pine: { leaves: 'pine', bark: 'bark', wood: [1.75, 1.42, 1.14], moss: 0.6, deep: [1.20, 1.25, 1.10], sunny: [2.10, 1.85, 1.15] },
};
SPECIES.oak2 = SPECIES.oak;
SPECIES.giant = { ...SPECIES.oak, own: 'giant', bend: [6, 20] };     // the lantern tree (site/lanterntree.js): only its high crown moves
// wild bushes (LANDING.bushes in site/plots.js): the leaves of the trees, smaller, and they give way from low down
const BUSH = { set: 'bush', wood: [1.40, 1.25, 1.05], moss: 0.5, bend: [0.25, 3.2] };
SPECIES.bush1 = { ...SPECIES.birch, ...BUSH, bark: 'bark', deep: [0.72, 0.98, 0.72], sunny: [1.12, 1.16, 0.70] };
SPECIES.bush2 = { ...SPECIES.apple, ...BUSH, petals: [1.50, 0.86, 0.02] };      // golden in spring
SPECIES.bush3 = { ...SPECIES.oak, ...BUSH, wood: [1.40, 1.25, 1.05] };
// the kinds of the island and of the Studio: which model draws them, and how big
const KINDS = {
  oak_A: ['oak', 0.86], oak_B: ['oak2', 0.95], oak_C: ['oak', 0.80], oak_D: ['oak2', 1.06],
  beech_A: ['apple', 1.00], beech_B: ['oak2', 0.88], beech_C: ['apple', 1.15],
  birch_A: ['birch', 1.00], birch_B: ['birch', 0.90], birch_C: ['birch', 0.80],
  pine_A: ['pine', 1.00], pine_B: ['pine', 1.12], pine_C: ['pine', 0.74], pine_D: ['pine', 0.88],
};
const AGE = { young: 0.66, sapling: 0.36 };
export function treeModel(kind) {              // 'oak_A_young' -> ['oak', 0.57]; an unknown kind is drawn as an oak
  const [, base, age] = kind.match(/^(\w+?_[A-Z])(?:_(\w+))?$/) ?? [], [model, size] = KINDS[base] ?? KINDS.oak_A;
  return [model, size * (AGE[age] ?? 1)];
}
// what a log of this tree is: oak, birch, apple or pine (prices: RULES.wood in site/net.js, tree_wood in the database)
export const treeWood = (kind) => treeModel(kind)[0].replace('2', '');
// what you plant is a full-grown kind of its species
export const PLANTED = { oak: 'oak_A', apple: 'beech_A', birch: 'birch_A', pine: 'pine_A' };
const wind = { value: 0 }, lamp = { value: 0 }, blossom = { value: null }, bloom = { value: 0 };     // bloom: how many of the apple twigs are in blossom.
// lamp: how bright the lanterns of the giant are

// The crown leans with slow gusts that travel over the island, and every twig trembles a little.
const SWAY = `
  #ifdef USE_INSTANCING
    vec2 root = instanceMatrix[3].xz; float turnX = instanceMatrix[0].x, turnZ = instanceMatrix[0].z, grown = max(length(instanceMatrix[0].xyz), 1e-4);
  #else
    vec2 root = vec2(0.0); float turnX = 1.0, turnZ = 0.0, grown = 1.0;
  #endif
  float high = smoothstep(uBend.x, uBend.y, position.y);
  float gust = sin(uWind * 0.55 - root.x * 0.05 + root.y * 0.03) * 0.6 + sin(uWind * 1.25 + root.x * 0.11) * 0.4;
  vec2 push = vec2(1.0, 0.35) * high * high * 0.20 * (0.45 + gust);
  push *= smoothstep(0.0, 0.5, grown);                                                          // a seedling is too short for the wind
  transformed.xz += vec2(push.x * turnX + push.y * turnZ, push.y * turnX - push.x * turnZ) / grown;`;     // the wind blows one way, however the tree is turned
const FLUTTER = `
  float shiver = uWind * (1.6 + color.b) + color.b * 40.0 + root.x;
  transformed += vec3(sin(shiver), 0.6 * sin(shiver * 1.3 + 1.0), cos(shiver * 0.9)) * 0.035 * (0.7 + 0.5 * gust);`;

function moving(sh, leaves, bend = [1.5, 8]) {     // bend: from which height to which the crown gives way
  sh.uniforms.uWind = wind; sh.uniforms.uBend = { value: new THREE.Vector2(...bend) };
  sh.vertexShader = sh.vertexShader
    .replace('#include <common>', '#include <common>\nuniform float uWind; uniform vec2 uBend;')
    .replace('#include <begin_vertex>', '#include <begin_vertex>\n' + SWAY + (leaves ? FLUTTER : ''));
}
function hook(m, key, change) {
  const prev = m.onBeforeCompile;
  m.onBeforeCompile = (sh, rd) => { prev(sh, rd); change(sh); };
  m.customProgramCacheKey = () => key;
}
// The numbers in the vertex colours must not multiply the paint: read them, then tint by hand. Instance colour still tints each tree.
const NUMBERS = (sh) => {
  sh.vertexShader = sh.vertexShader
    .replace('#include <common>', '#include <common>\nvarying vec3 vNum; varying vec3 vTree; varying float vLamp; varying float vOwn;')
    .replace('#include <color_vertex>', `vNum = color.rgb; vOwn = 0.4; vTree = vec3(1.0); vLamp = 0.0;
      #ifdef USE_COLOR_ALPHA
        vLamp = color.a;                                          // only the giant: light of its own lanterns
      #endif
      #ifdef USE_INSTANCING_COLOR
        vTree = instanceColor.rgb;
      #endif
      #ifdef USE_INSTANCING
        vOwn = fract(sin(dot(floor(instanceMatrix[3].xz * 4.0), vec2(12.9898, 78.233))) * 4375.85);      // one number for each tree
      #endif
      vColor = vec4(1.0);`);
  sh.uniforms.uLamp = lamp;
  sh.fragmentShader = sh.fragmentShader
    .replace('#include <common>', '#include <common>\nvarying vec3 vNum; varying vec3 vTree; varying float vLamp; varying float vOwn; uniform float uLamp;')
    .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance += diffuseColor.rgb * vec3(1.0, 0.56, 0.24) * vLamp * uLamp * 2.0;');
};

// How far the wind pushes the giant's crown at this height: the same sum as in SWAY, for what hangs in it.
export function crownPush(height, out) {
  const [lo, hi] = SPECIES.giant.bend, h = THREE.MathUtils.smoothstep(height, lo, hi), w = wind.value;
  const gust = Math.sin(w * 0.55) * 0.6 + Math.sin(w * 1.25) * 0.4, push = h * h * 0.20 * (0.45 + gust);
  return out.set(push, 0, push * 0.35);
}

// Spring (site/spring.js): the picture of the blossoming twigs is fetched only once there is something to see.
let fetchBlossom = null;
export function openBlossoms(spring) {
  if (spring > 0 && fetchBlossom) { const go = fetchBlossom; fetchBlossom = null; go().then(t => { blossom.value = t; }, e => console.warn('No blossoms', e)); }
  bloom.value = blossom.value ? spring : 0;
}
// a tree that stands in blossom in spring and drops petals
export const blossoms = (kind) => treeWood(kind) === 'apple';

export async function loadTrees({ loader, renderer, prepare }) {
  const files = new THREE.TextureLoader();
  const tex = async (file, color) => {
    const t = await files.loadAsync(DIR + file);
    t.flipY = false; t.anisotropy = Math.min(4, renderer.capabilities.getMaxAnisotropy());
    if (color) t.colorSpace = THREE.SRGBColorSpace;
    return t;
  };
  fetchBlossom = () => tex('trees/leaves_blossom.webp', true);
  const once = new Map(), shared = (key, make) => { if (!once.has(key)) once.set(key, make()); return once.get(key); };   // species share their maps
  const barkMaps = (name) => shared('bark ' + name, async () => {
    const maps = await Promise.all([tex(`shops/${name}_color.webp`, true), tex(`shops/${name}_normal.webp`), tex(`shops/${name}_orm.webp`)]);
    for (const t of maps) t.wrapS = t.wrapT = THREE.RepeatWrapping;
    return maps;
  });
  const cut = cutWood(prepare), trees = {};
  await Promise.all(Object.entries(SPECIES).map(async ([name, look]) => {
    const [[map, normalMap, roughnessMap], leafMap, model] = await Promise.all([
      barkMaps(look.bark), shared('leaf ' + look.leaves, () => tex(`trees/leaves_${look.leaves}.webp`, true)), loader.loadAsync(`${DIR}trees/${name}.glb`)]);
    const clear = look.set ? () => {} : prepare;             // a bush is too low to hide anyone: it never fades
    const bark = shared('bark of ' + (look.own ?? (look.set ?? '') + look.leaves), () => barkMaterial(look, { map, normalMap, roughnessMap }, clear));
    const leaf = shared('leaf of ' + (look.own ?? (look.set ?? '') + look.leaves), () => leafMaterial(look, leafMap, clear));
    const part = (n) => model.scene.getObjectByName(`${name}_${n}`)?.geometry;
    trees[name] = {
      geometry: join(part('bark'), part('leaf'), look.own), materials: [bark, leaf], sheds: name !== 'pine', foot: look.leaves === 'oak' ? 1.0 : 0.6,
      stump: part('stump') && { geometry: join(part('stump'), part('cut')), materials: [bark, cut] },
      info: model.scene.getObjectByName(name).userData,
    };
  }));
  return trees;
}
const vec = (v) => ({ value: new THREE.Vector3(...v) });
function barkMaterial(look, maps, prepare) {
  const m = new THREE.MeshStandardMaterial({ name: 'bark', ...maps, vertexColors: true, roughness: 1, metalness: 0 });
  m.normalScale.set(1.2, -1.2);
  prepare(m);
  hook(m, m.customProgramCacheKey() + '-tree-bark', (sh) => {
    NUMBERS(sh); moving(sh, false, look.bend);
    Object.assign(sh.uniforms, { uWood: vec(look.wood), uMoss: { value: look.moss } });
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', '#define SNOW_OPEN 0.8\n#include <common>\nuniform vec3 uWood; uniform float uMoss;')
      .replace('#include <map_fragment>', `#include <map_fragment>
        float moss = smoothstep(0.18, 0.62, vNum.g + (0.12 - diffuseColor.g) * 1.6) * uMoss;
        diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.20, 0.27, 0.05) * (0.45 + 2.6 * min(diffuseColor.g, 0.35)), moss * 0.85);
        diffuseColor.rgb *= uWood * mix(vec3(0.42, 0.34, 0.32), vec3(1.0), vNum.r);`);
  });
  return m;
}
function leafMaterial(look, map, prepare) {
  const m = new THREE.MeshStandardMaterial({ name: 'leaf', map, vertexColors: true, roughness: 0.8, metalness: 0, alphaTest: 0.5, side: THREE.DoubleSide });
  prepare(m);
  hook(m, m.customProgramCacheKey() + '-tree-leaf' + (look.petals ? '-blossom' : '') + (look.fall ? '-fall' : ''), (sh) => {
    NUMBERS(sh); moving(sh, true, look.bend);
    Object.assign(sh.uniforms, { uDeep: vec(look.deep), uSunny: vec(look.sunny) });
    if (look.petals) Object.assign(sh.uniforms, { uBlossom: blossom, uBloom: bloom, uPetals: vec(look.petals) });
    if (look.fall) sh.uniforms.uFall = { value: look.fall.map(c => new THREE.Vector3(...c)) };
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', '#define SNOW_OPEN (0.35 + 0.65 * vNum.g * vNum.r)\n#define SNOW_FROST 0.42\n#include <common>\nuniform vec3 uDeep, uSunny;' + (look.petals ? '\nuniform sampler2D uBlossom; uniform float uBloom; uniform vec3 uPetals;' : '') + (look.fall ? '\nuniform vec3 uFall[3];' : ''))
      .replace('#include <map_fragment>', `#include <map_fragment>
        float open = 0.0;
        ${look.petals ? `if (uBloom > 0.0) {                                                  // twig by twig, a few stay green
          vec4 petal = texture2D(uBlossom, vMapUv);
          open = step(vNum.b, uBloom * 0.88);
          float fruit = smoothstep(1.1, 1.5, diffuseColor.r / max(diffuseColor.g, 0.001)) * min(1.0, uBloom * 4.0);
          diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.16, 0.30, 0.06), fruit);                  // no apples yet
          diffuseColor = mix(diffuseColor, petal, open);
        }` : ''}
        vec2 px = max(abs(dFdx(vMapUv)), abs(dFdy(vMapUv))) * 1024.0;
        diffuseColor.a *= 1.0 + 0.28 * max(0.0, log2(max(px.x, px.y)));                       // far away the small gaps would eat the crown
        vec3 tone = mix(uDeep, uSunny, smoothstep(0.10, 0.95, vNum.g));
        #ifdef SEASONS_HERE
          tone *= mix(vec3(1.0), vec3(1.14, 1.12, 0.78), max(0.0, snowLies.w));                     // spring: young leaves; the Studio has no seasons
          ${look.fall ? `if (snowLies.w < 0.0) {                                               // autumn: tree by tree, from the top down, twig by twig
            float late = vOwn * 0.45 + (1.0 - vNum.g) * 0.25 + vNum.b * 0.30, turned = smoothstep(0.0, 0.16, -snowLies.w * 1.10 - late);
            float apple = smoothstep(1.1, 1.5, diffuseColor.r / max(diffuseColor.g, 0.001));      // the apples stay red
            float ripe = clamp(vOwn * 1.1 - 0.05 + (fract(vNum.b * 7.0) - 0.5) * 0.7 + (vNum.g - 0.5) * 0.25, 0.0, 1.0) * 2.0;
            vec3 leafy = ripe < 1.0 ? mix(uFall[0], uFall[1], ripe) : mix(uFall[1], uFall[2], ripe - 1.0);
            turned *= 1.0 - apple;
            diffuseColor.rgb = mix(diffuseColor.rgb, leafy * dot(diffuseColor.rgb, vec3(0.30, 0.62, 0.08)) * 3.0, turned);
            tone = mix(tone, vec3(mix(0.80, 1.20, smoothstep(0.10, 0.95, vNum.g))), turned);
          }` : ''}
        #endif
        ${look.petals ? 'tone = mix(tone, uPetals * (0.86 + 0.16 * vNum.g), open);' : ''}
        diffuseColor.rgb *= tone * (0.90 + 0.20 * vNum.b) * vTree;
        diffuseColor.rgb *= mix(mix(vec3(0.30, 0.40, 0.36), vec3(0.62, 0.50, 0.58), open), vec3(1.0), vNum.r);`)
      .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
        reflectedLight.indirectDiffuse += diffuseColor.rgb * irradiance * ${look.petals ? '(0.22 + 0.16 * open)' : '0.22'} * vNum.r;                 // light that shines through the leaves`)
      .replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\nnormal = normalize(vNormal);');   // both sides of a twig are lit as part of the round crown
  });
  return m;
}
function cutWood(prepare) {                   // the fresh cut: pale wood, the number in green is the ring
  const m = new THREE.MeshStandardMaterial({ name: 'cut', vertexColors: true, roughness: 0.85 });
  prepare(m);
  hook(m, 'tree-cut', (sh) => {
    NUMBERS(sh);
    sh.fragmentShader = sh.fragmentShader.replace('#include <map_fragment>', 'diffuseColor.rgb = mix(vec3(0.20, 0.10, 0.045), vec3(0.72, 0.47, 0.24), vNum.g);');
  });
  return m;
}
function join(a, b, lit) {                        // two surfaces in one geometry, one group each
  const g = new THREE.BufferGeometry(), n = a.attributes.position.count;
  for (const key of ['position', 'normal', 'uv', 'color']) {
    const A = a.attributes[key], B = b.attributes[key], size = key === 'uv' ? 2 : key === 'color' && lit ? 4 : 3, out = new Float32Array((n + B.count) * size);
    [[A, 0], [B, n]].forEach(([at, from]) => { for (let i = 0; i < at.count; i++) for (let k = 0; k < size; k++) out[(from + i) * size + k] = at.getComponent(i, k); });
    g.setAttribute(key, new THREE.BufferAttribute(out, size));
  }
  g.setIndex([...a.index.array, ...Array.from(b.index.array, i => i + n)]);
  g.addGroup(0, a.index.count, 0);
  g.addGroup(a.index.count, b.index.count, 1);
  return g;
}

// Now and then a leaf comes down from a tree near you.
export function fallingLeaves(scene) {
  const COUNT = 10, m = new THREE.MeshStandardMaterial({ color: '#b9bf52', roughness: 0.8, side: THREE.DoubleSide });
  const shape = new THREE.BufferGeometry();        // a small folded leaf
  shape.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, -0.13, 0.06, 0.02, 0, 0, 0, 0.13, -0.06, 0.02, 0], 3));
  shape.setIndex([0, 2, 1, 0, 3, 2]); shape.computeVertexNormals();
  const mesh = new THREE.InstancedMesh(shape, m, COUNT), pose = new THREE.Object3D();
  const leaves = Array.from({ length: COUNT }, (_, i) => ({ wait: i * 1.7, on: false }));
  mesh.frustumCulled = false;
  scene.add(mesh);
  return (dt, x, y, trees, groundAt) => {          // x, y: where you are; trees: slots of standing trees
    wind.value += dt; lamp.value = lampLevel() ** 1.5;
    leaves.forEach((l, i) => {
      if (!l.on && (l.wait -= dt) < 0) {
        l.wait = 4 + Math.random() * 12;
        const near = trees.filter(s => !s.hidden && (s.grow ?? 1) >= 1 && Math.hypot(s.x - x, s.y - y) < 30);
        if (near.length) {
          const s = near[Math.floor(Math.random() * near.length)], a = Math.random() * 6.28, r = (1 + Math.random() * 2.2) * s.scale[0];
          Object.assign(l, { on: true, age: 0, spin: Math.random() * 6, x: s.x + Math.cos(a) * r, y: s.y + Math.sin(a) * r });
          l.floor = groundAt(l.x, l.y) + 0.03; l.h = l.floor + 3.2 * s.scale[0];
        }
      }
      pose.scale.setScalar(1e-4);
      if (l.on) {
        l.age += dt;
        const down = l.h > l.floor;
        if (down) { l.h -= dt * (0.55 + 0.25 * Math.sin(l.age * 2.6)); l.x += dt * 0.35; l.lie = 0; } else { l.h = l.floor; l.lie += dt; }
        const swing = down ? Math.sin(l.age * 1.9 + l.spin) : 0;
        pose.position.set(l.x + swing * 0.35, l.h, -l.y);
        pose.rotation.set(swing * 0.7, l.spin + (down ? l.age * 0.8 : l.turn ?? 0), swing * 0.5);
        if (down) l.turn = l.age * 0.8;
        pose.scale.setScalar(Math.min(1, l.age * 3, Math.max(1e-4, 5 - l.lie)));                   // lies a while, then it is gone
        if (l.lie > 5) l.on = false;
      }
      pose.updateMatrix(); mesh.setMatrixAt(i, pose.matrix);
    });
    mesh.instanceMatrix.needsUpdate = true;
  };
}
