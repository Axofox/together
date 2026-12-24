// Wild flowers. Models and patch shapes: tools/flowers.py. All clumps are one BatchedMesh, so one draw call;
// clumps far from the camera use a simple shape, very far ones are not drawn at all.
import * as THREE from 'three';

const NEAR = 26, GONE = 150, COUNT = 46, CLOSE = 4;       // metres, metres, patches on the island, patches near the start
const wind = { value: 0 }, walker = { value: new THREE.Vector3(0, -99, 0) };

function material() {
  const m = new THREE.MeshStandardMaterial({ vertexColors: true, side: THREE.DoubleSide, roughness: 0.8 });
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, { uWind: wind, uWalker: walker });
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', '#include <common>\nattribute float bend; uniform float uWind; uniform vec3 uWalker;')
      .replace('#include <begin_vertex>', `#include <begin_vertex>
        #ifdef USE_BATCHING
          vec3 root = batchingMatrix[3].xyz;                       // the breeze rolls over the patch, and stems lean away from your legs
          float gust = sin(uWind * 1.4 + root.x * 0.35 + root.z * 0.22) + 0.4 * sin(uWind * 3.7 + root.x * 2.1 + position.y * 3.0);
          vec2 away = root.xz - uWalker.xz; float d = length(away);
          vec2 push = vec2(0.055, 0.03) * (gust + 0.4) + away / max(d, 0.05) * 0.26 * (1.0 - smoothstep(0.15, 0.75, d)) * step(abs(root.y - uWalker.y), 1.2);
          transformed += transpose(mat3(batchingMatrix)) * vec3(push.x, 0.0, push.y) * bend * bend;
        #endif`);
    // thin petals and leaves let light through: the same soft light on both sides
    sh.fragmentShader = '#define SNOW_OPEN 0.3\n#define SNOW_FROST 0.35\n' + sh.fragmentShader.replace('#include <normal_fragment_begin>', 'vec3 normal = normalize(vNormal); vec3 nonPerturbedNormal = normal;');
  };
  m.customProgramCacheKey = () => 'flowers';
  return m;
}

function shape(k) {                                        // Blender axes and millimetres to the game's
  const n = k.b.length, p = new Float32Array(n * 3), c = new Float32Array(n * 3), col = new THREE.Color();
  for (let i = 0; i < n; i++) {
    p.set([k.p[3 * i] / 1000, k.p[3 * i + 2] / 1000, -k.p[3 * i + 1] / 1000], 3 * i);
    col.setRGB(k.c[3 * i] / 255, k.c[3 * i + 1] / 255, k.c[3 * i + 2] / 255, THREE.SRGBColorSpace).toArray(c, 3 * i);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(p, 3));
  g.setAttribute('color', new THREE.BufferAttribute(c, 3));
  g.setAttribute('bend', new THREE.BufferAttribute(Float32Array.from(k.b, v => v / 100), 1));
  g.setIndex(k.i);
  g.computeVertexNormals();
  const N = g.attributes.normal, v = new THREE.Vector3();
  for (let i = 0; i < n; i++) { v.fromBufferAttribute(N, i); if (v.y < 0) v.negate(); v.y += 1.1; v.normalize(); N.setXYZ(i, v.x, v.y, v.z); }   // mostly lit like the ground they grow on
  return g;
}

/* Where the patches lie. The same island gives every player the same flowers, because the order of the clumps
   is what friends send when they pick one. ground(x, y): may a clump grow here? trees: [[x, y], ...] */
function plan(patches, { start, bounds, ground, trees }, { seed = 20261222, count = COUNT, taken = [] } = {}) {
  let s = seed;
  const rand = () => ((s = (s * 16807) % 2147483647) - 1) / 2147483646;
  const names = { open: [], wood: [] }, used = {}, out = [], centres = [];                    // taken: middles of patches that are there already
  for (const [n, p] of Object.entries(patches)) names[p.home].push(n);
  for (let t = 0; t < 9000 && centres.length < count; t++) {
    const close = centres.length < CLOSE && t < 1500, a = rand() * 6.283, r = 9 + rand() * 24;
    const x = close ? start[0] + Math.cos(a) * r : bounds[0] + rand() * (bounds[2] - bounds[0]);
    const y = close ? start[1] + Math.sin(a) * r : bounds[1] + rand() * (bounds[3] - bounds[1]);
    const pick = rand(), turn = rand() * 6.283, flip = rand() < 0.5 ? -1 : 1, size = 0.9 + rand() * 0.25;
    if (!ground(x, y) || centres.some(c => Math.hypot(c[0] - x, c[1] - y) < (close ? 13 : 19)) || taken.some(c => Math.hypot(c[0] - x, c[1] - y) < 9)) continue;
    const shade = trees.filter(q => Math.hypot(q[0] - x, q[1] - y) < 9).length;
    if (shade < 3 && trees.some(q => Math.hypot(q[0] - x, q[1] - y) < 5)) continue;   // not hidden under a single tree
    const from = names[shade > 2 ? 'wood' : 'open'], least = Math.min(...from.map(n => used[n] || 0));
    const rare = from.filter(n => (used[n] || 0) <= least), name = rare[Math.floor(pick * rare.length)];   // every kind of patch gets its turn
    const cs = Math.cos(turn) * size, sn = Math.sin(turn) * size, all = patches[name].clumps;
    const grown = [];
    for (const [kind, i, px, py, sc, rot] of all) {
      const u = px * flip, X = x + u * cs - py * sn, Y = y + u * sn + py * cs;
      if (ground(X, Y)) grown.push({ kind, i, x: X, y: Y, sc, rot });
    }
    if (grown.length < all.length * 0.7) continue;         // cut to pieces by rocks, water or a path: look elsewhere
    used[name] = (used[name] || 0) + 1;
    centres.push([x, y, name]);
    out.push(...grown);
  }
  return { clumps: out, centres };
}

// clumps: [{ kind, i, x, y, sc, rot, z }], z only where the height is already known
function plant(clumps, kinds, mat) {
  const shapes = {}, used = new Set(clumps.map(c => c.kind));
  let verts = 0, index = 0;
  for (const [n, list] of Object.entries(kinds)) if (used.has(n)) shapes[n] = list.map(pair => pair.map(k => { const g = shape(k); verts += k.b.length; index += k.i.length; return g; }));
  const mesh = new THREE.BatchedMesh(clumps.length, verts, index, mat);
  const ids = Object.fromEntries(Object.entries(shapes).map(([n, list]) => [n, list.map(pair => pair.map(g => mesh.addGeometry(g)))]));
  mesh.sortObjects = false;
  mesh.receiveShadow = true;                               // no shadows of their own: too many small ones for a phone
  mesh.userData.slots = clumps.map(({ kind, i, x, y, sc, rot, z = null }) => {
    const pair = ids[kind][i];
    mesh.addInstance(pair[1]);
    return { x, y, z, scale: [sc, sc, sc], rotY: rot, foot: 0.2, hidden: false, kind, pair, near: false };
  });
  const p = new THREE.Vector3();
  let wait = 0;
  const bed = { mesh, update, out: 1 };                   // out: 0 to 1, how many of the clumps have come up
  function update(dt, camera) {
    mesh.visible = bed.out > 0;
    if (!mesh.visible) return;
    if ((wait -= dt) > 0) return;
    wait = 0.25;
    mesh.userData.slots.forEach((sl, i) => {
      const d = p.set(sl.x, sl.top ?? 0, -sl.y).distanceTo(camera.position), near = d < NEAR + (sl.near ? 3 : 0);
      mesh.setVisibleAt(i, !sl.hidden && d < GONE && (i * 0.618) % 1 < bed.out);
      if (near !== sl.near) { sl.near = near; mesh.setGeometryIdAt(i, sl.pair[near ? 0 : 1]); }
    });
  }
  return bed;
}

export async function growFlowers(where) {
  const data = await (await fetch('./assets/flowers/flowers.json')).json(), mat = material();
  const { clumps, centres } = plan(data.patches, where);
  const { mesh, update: sway } = plant(clumps, data.kinds, mat), beds = [], p = new THREE.Vector3();
  function update(dt, camera, me) {
    wind.value += dt;
    if (me) walker.value.copy(me);
    sway(dt, camera);
    for (const b of beds) b.update(dt, camera);
  }
  // Spring flowers (site/spring.js) in patches of their own, once everything else stands. out follows the season.
  let spring = null;
  function addSpring(free) {                               // free(x, y): nothing stands here
    const p = plan(data.spring, { ...where, ground: (x, y) => where.ground(x, y) && free(x, y) }, { seed: 20270320, count: 34, taken: centres });
    spring = plant(p.clumps, data.kinds, mat); spring.out = 0; spring.mesh.visible = false; spring.centres = p.centres; beds.push(spring);
    return spring;
  }
  // More clumps in a mesh of their own (the grass along the stone paths), so the numbers friends send for a picked flower stay the same.
  function add(list) { const bed = plant(list, data.kinds, mat); beds.push(bed); return bed.mesh; }
  // What a tap means: the nearest bloom within a finger's width of the ray. Petals are too thin to hit exactly.
  function tapped(ray) {
    let best = null;
    for (const bed of spring?.out > 0.9 ? [mesh, spring.mesh] : [mesh]) bed.userData.slots.forEach((sl, i) => {
      if (sl.hidden || sl.kind === 'grass') return;
      p.set(sl.x, sl.top + 0.36 * sl.scale[1], -sl.y);
      const distance = p.distanceTo(ray.origin);
      if (distance < 60 && ray.distanceSqToPoint(p) < 0.055 && (!best || distance < best.distance)) best = { object: bed, batchId: i, distance };
    });
    return best;
  }
  return { mesh, update, add, addSpring, get spring() { return spring; }, tapped, centres, posy: new THREE.Mesh(shape(data.posy), mat) };
}
