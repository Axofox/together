// Trees in the locked style. Models and leaf atlas: tools/trees.py, bark: tools/shop_textures.py.
// One tree is one instanced mesh with two materials, bark and leaves. The models' vertex colours are numbers:
// bark: R shade, G moss. Leaves: R shade, G height (sunlit top), B a random number per twig.
import * as THREE from 'three';

const DIR = './assets/';
// which kinds of the island (and of the Studio) are drawn with a new model, and how big
export const NEW_TREES = {
  oak_A: ['oak', 0.86], oak_B: ['oak', 0.95], oak_C: ['oak', 0.80], oak_D: ['oak', 1.06],
  oak_A_young: ['oak', 0.62], oak_B_young: ['oak', 0.66], oak_C_young: ['oak', 0.58], oak_D_young: ['oak', 0.70],
  oak_A_sapling: ['oak', 0.34], oak_B_sapling: ['oak', 0.36], oak_C_sapling: ['oak', 0.32], oak_D_sapling: ['oak', 0.38],
};
const wind = { value: 0 };

// The crown leans with slow gusts that travel over the island, and every twig trembles a little.
const SWAY = `
  #ifdef USE_INSTANCING
    vec2 root = instanceMatrix[3].xz; float turnX = instanceMatrix[0].x, turnZ = instanceMatrix[0].z, grown = max(length(instanceMatrix[0].xyz), 1e-4);
  #else
    vec2 root = vec2(0.0); float turnX = 1.0, turnZ = 0.0, grown = 1.0;
  #endif
  float high = smoothstep(1.5, 8.0, position.y);
  float gust = sin(uWind * 0.55 - root.x * 0.05 + root.y * 0.03) * 0.6 + sin(uWind * 1.25 + root.x * 0.11) * 0.4;
  vec2 push = vec2(1.0, 0.35) * high * high * 0.20 * (0.45 + gust);
  transformed.xz += vec2(push.x * turnX + push.y * turnZ, push.y * turnX - push.x * turnZ) / grown;`;     // the wind blows one way, however the tree is turned
const FLUTTER = `
  float shiver = uWind * (1.6 + color.b) + color.b * 40.0 + root.x;
  transformed += vec3(sin(shiver), 0.6 * sin(shiver * 1.3 + 1.0), cos(shiver * 0.9)) * 0.035 * (0.7 + 0.5 * gust);`;

function moving(sh, leaves) {
  sh.uniforms.uWind = wind;
  sh.vertexShader = sh.vertexShader
    .replace('#include <common>', '#include <common>\nuniform float uWind;')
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
    .replace('#include <common>', '#include <common>\nvarying vec3 vNum; varying vec3 vTree;')
    .replace('#include <color_vertex>', `vNum = color.rgb; vTree = vec3(1.0);
      #ifdef USE_INSTANCING_COLOR
        vTree = instanceColor.rgb;
      #endif
      vColor = vec4(1.0);`);
  sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vNum; varying vec3 vTree;');
};

export async function loadTrees({ loader, renderer, prepare }) {
  const files = new THREE.TextureLoader();
  const tex = async (file, color) => {
    const t = await files.loadAsync(DIR + file);
    t.flipY = false; t.anisotropy = Math.min(4, renderer.capabilities.getMaxAnisotropy());
    if (color) t.colorSpace = THREE.SRGBColorSpace;
    return t;
  };
  const [barkMap, barkNormal, barkOrm, leafMap, model] = await Promise.all([
    tex('shops/bark_color.webp', true), tex('shops/bark_normal.webp'), tex('shops/bark_orm.webp'), tex('trees/leaves_oak.webp', true), loader.loadAsync(DIR + 'trees/oak.glb')]);
  for (const t of [barkMap, barkNormal, barkOrm]) t.wrapS = t.wrapT = THREE.RepeatWrapping;

  const bark = new THREE.MeshStandardMaterial({ name: 'bark', map: barkMap, normalMap: barkNormal, roughnessMap: barkOrm, vertexColors: true, roughness: 1, metalness: 0 });
  bark.normalScale.set(1.2, -1.2);
  prepare(bark);
  hook(bark, 'tree-bark', (sh) => {
    NUMBERS(sh); moving(sh, false);
    sh.fragmentShader = sh.fragmentShader.replace('#include <map_fragment>', `#include <map_fragment>
      float moss = smoothstep(0.18, 0.62, vNum.g + (0.12 - diffuseColor.g) * 1.6);
      diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.20, 0.27, 0.05) * (0.45 + 2.6 * diffuseColor.g), moss * 0.85);
      diffuseColor.rgb *= vec3(1.72, 1.60, 1.36) * mix(vec3(0.42, 0.34, 0.32), vec3(1.0), vNum.r);`);
  });

  const leaf = new THREE.MeshStandardMaterial({ name: 'leaf', map: leafMap, vertexColors: true, roughness: 0.8, metalness: 0, alphaTest: 0.5, side: THREE.DoubleSide });
  prepare(leaf);
  hook(leaf, 'tree-leaf', (sh) => {
    NUMBERS(sh); moving(sh, true);
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <map_fragment>', `#include <map_fragment>
        vec2 px = max(abs(dFdx(vMapUv)), abs(dFdy(vMapUv))) * 1024.0;
        diffuseColor.a *= 1.0 + 0.28 * max(0.0, log2(max(px.x, px.y)));                       // far away the small gaps would eat the crown
        vec3 deep = vec3(0.72, 1.02, 0.80), sunny = vec3(1.50, 1.48, 0.85);
        diffuseColor.rgb *= mix(deep, sunny, smoothstep(0.10, 0.95, vNum.g)) * (0.90 + 0.20 * vNum.b) * vTree;
        diffuseColor.rgb *= mix(vec3(0.30, 0.40, 0.36), vec3(1.0), vNum.r);`)
      .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
        reflectedLight.indirectDiffuse += diffuseColor.rgb * irradiance * 0.22 * vNum.r;                 // light that shines through the leaves`)
      .replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\nnormal = normalize(vNormal);');   // both sides of a twig are lit as part of the round crown
  });
  const part = (name) => model.scene.getObjectByName(name).geometry;
  return {
    names: Object.keys(NEW_TREES),
    size: (name) => NEW_TREES[name][1],
    geometry: join(part('oak_bark'), part('oak_leaf')),
    materials: [bark, leaf],
    stump: { geometry: join(part('oak_stump'), part('oak_cut')), materials: [bark, cutWood(prepare)] },

  };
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
function join(a, b) {                         // two surfaces in one geometry, one group each
  const g = new THREE.BufferGeometry(), n = a.attributes.position.count;
  for (const key of ['position', 'normal', 'uv', 'color']) {
    const A = a.attributes[key], B = b.attributes[key], size = key === 'uv' ? 2 : 3, out = new Float32Array((n + B.count) * size);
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
    wind.value += dt;
    leaves.forEach((l, i) => {
      if (!l.on && (l.wait -= dt) < 0) {
        l.wait = 4 + Math.random() * 12;
        const near = trees.filter(s => !s.hidden && Math.hypot(s.x - x, s.y - y) < 30);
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
