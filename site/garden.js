// A player's garden: beds, crops in every stage, the harvest crate and the picking robot.
// Models: tools/garden.py. Rules, prices and what the robot has picked: RULES.garden and tend() in site/net.js.
import * as THREE from 'three';
import { loadPiece, lampLevel, haloMap } from './shops.js';
import { RULES, tend, ripeAt } from './net.js';

// Metres from the middle of the garden, the arch looks to -y. BEDS as in tools/garden.py.
export const GARDEN = [-4.7, -4.2, 4.7, 4.2];
export const BEDS = [-1.9, 0.6, 3.1].flatMap(y => [-3, 0, 3].map(x => [x, y]));
const SOIL = 0.3, HALF = [0.8, 0.55];
const CRATE = [-3.62, -3.4], DOCK = [-3.64, -2.54];
// where you stand: in front of a bed, or next to the crate
export const bedSpot = (i) => [BEDS[i][0], BEDS[i][1] - 1.1];
export const CRATE_SPOT = [-2.45, -3.2];
export const ENTRANCE = [0, -5.4];
export const GARDEN_SIGN = [2.15, -4.5];                 // the sign with the owner's name, right of the arch

// circles that block walking: [x, y, radius]. A bed keeps you off its planks and no more, so the paths stay wide.
export function gardenSolid() {
  const out = [[...CRATE, 0.35], [3.72, -3.42, 0.35], [...DOCK, 0.05]];
  for (const [x, y] of BEDS) for (const dx of [-0.25, 0, 0.25]) out.push([x + dx, y, 0.2]);
  for (const [x0, y0, x1, y1] of [[-4.6, -4.1, -1.18, -4.1], [1.18, -4.1, 4.6, -4.1], [-4.6, 4.1, 4.6, 4.1], [-4.6, -4.1, -4.6, 4.1], [4.6, -4.1, 4.6, 4.1], [GARDEN_SIGN[0] - 0.7, GARDEN_SIGN[1], GARDEN_SIGN[0] + 0.7, GARDEN_SIGN[1]]]) {
    const n = Math.ceil(Math.hypot(x1 - x0, y1 - y0) / 0.4);
    for (let i = 0; i <= n; i++) out.push([x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, 0.17]);
  }
  return out;
}
// what is under a tap at (x, y): a bed's number, 'crate', or null
export function gardenPart(x, y) {
  const i = BEDS.findIndex(([bx, by]) => Math.abs(x - bx) < HALF[0] + 0.25 && Math.abs(y - by) < HALF[1] + 0.25);
  if (i >= 0) return i;
  return Math.hypot(x - CRATE[0], y - CRATE[1]) < 0.75 ? 'crate' : null;
}
export const grown = (bed, now = Date.now()) => Math.min(1, Math.max(0, (now - bed.at) / (ripeAt(bed) - bed.at)));

const COLOUR = { carrot: '#e8791e', beet: '#9c1c55', cabbage: '#b96a3c', tomato: '#e2452a', corn: '#eebc3a', pumpkin: '#e57f1f', strawberry: '#d92b2f', apple: '#cf3b2b', grape: '#8446c4', burger: '#d99a45' };
const ease = (t) => t * t * (3 - 2 * t), clamp = (t) => Math.min(1, Math.max(0, t));
const STEAM = new THREE.MeshBasicMaterial({ color: '#fff4e4', transparent: true, opacity: 0.35, depthWrite: false });
const DROP = new THREE.MeshBasicMaterial({ color: '#bfe6f5', transparent: true, opacity: 0.8 });

// Returns { obj, set(garden), update(dt), pop(bed), remove() }; `set` takes the row from the network as it is.
export async function loadGarden(row, tools) {
  const [plot, crops] = await Promise.all([loadPiece('garden', tools), loadPiece('crops', tools)]);
  const obj = new THREE.Group();
  obj.add(plot);
  const beds = BEDS.map(([x, y]) => { const g = new THREE.Group(); g.position.set(x, SOIL, -y); obj.add(g); return { g, crop: null, shown: null, pop: 0, parts: {} }; });
  const lantern = plot.getObjectByName('sway'), flame = plot.getObjectByName('hook_light');
  const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: haloMap(), color: '#ff9c45', blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, fog: false }));
  halo.position.copy(flame.position); halo.scale.setScalar(1.3); obj.add(halo);

  const pose = new THREE.Object3D(), many = (geo, mat, n) => { const m = new THREE.InstancedMesh(geo, mat, n); m.frustumCulled = false; for (let i = 0; i < n; i++) m.setMatrixAt(i, pose.matrix.makeScale(0, 0, 0)); obj.add(m); return m; };
  const steam = many(new THREE.IcosahedronGeometry(0.09, 1), STEAM, 9);          // six puffs from the tank, three from the robot
  const chimney = plot.getObjectByName('hook_smoke').position.clone();
  const heap = many(new THREE.IcosahedronGeometry(0.1, 1), new THREE.MeshStandardMaterial({ roughness: 0.6 }), RULES.garden.crate);   // what lies in the crate
  heap.castShadow = heap.receiveShadow = true;

  let g = row, now = tend(row), pip = null, loading = false, gone = false, t = Math.random() * 20, slow = 1, heaped = '';
  const jobs = [];                                                                 // beds the robot still has to visit

  function dress(b, bed) {                                                         // put the right crop on a bed
    b.shown = bed;
    if (b.crop === (bed?.crop ?? null)) return;
    b.g.clear(); b.parts = {}; b.crop = bed?.crop ?? null;
    if (!bed) return;
    for (const part of ['base', 'plant', 'fruit']) {
      const n = crops.getObjectByName(`${bed.crop}_${part}`)?.clone();
      if (n) { n.position.set(0, 0, 0); b.g.add(n); b.parts[part] = n; }
    }
  }
  function grow(b, at) {
    if (!b.shown) return;
    const u = grown(b.shown, at), again = RULES.garden.crops[b.crop].fruit && b.shown.n > 0;
    const size = again ? 1 : 0.28 + 0.72 * ease(clamp(u / 0.75)), ripe = u >= 1;
    b.parts.plant.scale.setScalar(size);
    const f = clamp((u - 0.55) / 0.45);
    b.parts.fruit.visible = f > 0;
    b.parts.fruit.scale.setScalar(Math.max(0.01, ripe ? 1 + 0.035 * Math.sin(t * 2.6 + b.g.position.x) : 0.25 + 0.5 * f));   // ripe ones breathe a little
    b.g.scale.set(1, 1 + 0.25 * Math.sin(b.pop * Math.PI * 3) * b.pop, 1);
  }
  function fill() {                                                                // one ball for each piece in the crate
    const list = Object.entries(now.crate).flatMap(([crop, n]) => Array(n).fill(crop)), id = list.join();
    if (id === heaped) return;
    heaped = id;
    const c = new THREE.Color();
    for (let i = 0; i < heap.count; i++) {
      const layer = Math.floor(i / 9), k = i % 9;
      pose.position.set(CRATE[0] + (k % 3 - 1) * 0.24 + layer * 0.05, 0.25 + layer * 0.15 + (i * 7 % 5) * 0.006, -CRATE[1] + (Math.floor(k / 3) - 1) * 0.17 + layer * 0.03);
      pose.rotation.set(i, i * 2, 0); pose.scale.setScalar(i < list.length ? 1 : 0); pose.updateMatrix();
      heap.setMatrixAt(i, pose.matrix); heap.setColorAt(i, c.set(COLOUR[list[i]] || '#ffffff'));
    }
    heap.instanceMatrix.needsUpdate = true; heap.instanceColor.needsUpdate = true;
  }
  function look(first = false) {                                                    // compare what grows with what is drawn
    now = tend(g);
    now.beds.forEach((bed, i) => {
      const b = beds[i], old = b.shown;
      if (bed && old && bed.crop === old.crop && bed.at === old.at) return;
      if (!first && pip && bed && old && bed.crop === old.crop && bed.n > old.n) { if (!jobs.includes(i)) jobs.push(i); return; }   // the robot picked it: drawn when it gets there
      if (!first && !old && bed) b.pop = 1;
      dress(b, bed);
    });
    if (g.robotAt && !pip && !loading) { loading = true; loadPiece('robot', tools).then(m => { if (!gone) pip = makePip(m); }).catch(e => console.warn('No robot', e)); }
  }

  function makePip(model) {
    const body = new THREE.Group(), inner = model.getObjectByName('pip');
    model.position.y = -inner.position.y;                                           // its own middle becomes the zero point
    body.add(model);
    body.position.set(DOCK[0], 1.35, -DOCK[1]);
    obj.add(body);
    const drops = many(new THREE.IcosahedronGeometry(0.014, 0), DROP, 10);
    return { body, model, drops, rotor: model.getObjectByName('rotor'), arms: ['arm_a', 'arm_b'].map(n => model.getObjectByName(n)), job: null, wait: 1, act: 'rest', at: new THREE.Vector3(DOCK[0], 1.35, -DOCK[1]), yaw: 0, speed: 0 };
  }
  function nextJob(p) {                                                             // pick, bring it to the crate, water, rest
    if (p.job?.kind === 'pick') return { kind: 'drop', to: [CRATE[0] + 0.1, CRATE[1]], y: 1.0, secs: 0.7 };
    if (jobs.length) { const i = jobs.shift(); return { kind: 'pick', i, to: [BEDS[i][0], BEDS[i][1] - 0.62], y: 0.98 + (i > 5 || /corn|tomato|burger/.test(beds[i].crop) ? 0.3 : 0), secs: 1.3 }; }
    const thirsty = now.beds.map((b, i) => (b && grown(b) < 1 ? i : -1)).filter(i => i >= 0);
    if (!thirsty.length) return { kind: 'rest', to: DOCK, y: 1.2, secs: 3 };         // crate full or nothing to do: back to the post
    const i = thirsty[Math.floor(Math.random() * thirsty.length)];
    return { kind: 'water', i, to: [BEDS[i][0] - 0.35, BEDS[i][1] - 0.6], y: 1.25, secs: 3.2 };
  }
  const V = new THREE.Vector3();
  function flyPip(p, dt) {
    if (!p.job) p.job = { ...nextJob(p), t: 0 };
    const j = p.job, to = V.set(j.to[0], j.y, -j.to[1]), far = Math.hypot(to.x - p.at.x, to.z - p.at.z);
    if (far > 0.5) to.y = Math.max(j.y, 1.45);                                       // over the plants, then down
    const d = to.sub(p.at), len = d.length(), want = Math.min(1.7, len * 2.2);
    p.speed += (want - p.speed) * Math.min(1, dt * 4);
    if (len > 1e-3) p.at.addScaledVector(d, Math.min(1, p.speed * dt / len));
    const there = far < 0.08 && len < 0.12, bed = j.i != null ? BEDS[j.i] : null;
    const face = there || far < 0.5 ? (bed ? Math.atan2(bed[0] - p.at.x, -bed[1] - p.at.z) : j.kind === 'drop' ? 0 : 0.6) : Math.atan2(d.x, d.z);
    p.yaw += Math.atan2(Math.sin(face - p.yaw), Math.cos(face - p.yaw)) * Math.min(1, dt * 5);
    if (there) {
      j.t += dt;
      if (j.kind === 'pick' && j.t > j.secs * 0.6 && !j.done) { j.done = true; const b = beds[j.i], bedNow = now.beds[j.i]; dress(b, bedNow); b.pop = 1; }
      if (j.kind === 'drop' && !j.done) { j.done = true; fill(); }
      if (j.t > j.secs) p.job = { ...nextJob(p), t: 0 };
    }
    const work = there && j.kind === 'pick', wet = there && j.kind === 'water';
    p.body.position.copy(p.at); p.body.position.y += Math.sin(t * 2.3) * 0.045;
    p.body.rotation.set(Math.min(0.32, p.speed * 0.16) * (there ? 0 : 1) + (work ? 0.22 : 0), p.yaw, (wet ? -0.42 : 0) + Math.sin(t * 1.7) * 0.04, 'YXZ');
    p.rotor.rotation.y += dt * 26;
    p.arms.forEach((a, i) => { a.rotation.x = work ? -0.35 + Math.sin(t * 13 + i * 2.4) * 0.45 : Math.sin(t * 2 + i) * 0.10; });
    for (let i = 0; i < p.drops.count; i++) {
      const u = (t * 1.6 + i / p.drops.count) % 1, spout = V.set(0.36 + 0.10 * u, 0.02 - u * u * 0.75, 0.02 * Math.sin(i * 4));
      spout.applyAxisAngle(THREE.Object3D.DEFAULT_UP, p.yaw).add(p.body.position);
      pose.position.copy(spout); pose.rotation.set(0, 0, 0); pose.scale.setScalar(wet && j.t > 0.4 && j.t < j.secs - 0.4 ? 1 : 0); pose.updateMatrix(); p.drops.setMatrixAt(i, pose.matrix);
    }
    p.drops.instanceMatrix.needsUpdate = true;
  }

  look(true); fill();
  function update(dt) {
    t += dt;
    if ((slow += dt) > 0.4) { slow = 0; look(); if (!pip) fill(); }
    if (pip) { flyPip(pip, dt); if (!jobs.length && pip.job?.kind !== 'pick' && pip.job?.kind !== 'drop') fill(); }
    const at = Date.now();
    for (const b of beds) { b.pop = Math.max(0, b.pop - dt * 1.4); grow(b, at); }
    lantern.rotation.set(Math.sin(t * 1.9) * 0.05, 0, Math.sin(t * 1.3 + 1) * 0.06);
    halo.material.opacity = lampLevel() * (0.6 + 0.03 * Math.sin(t * 9));
    for (let i = 0; i < 9; i++) {
      const own = i > 5, u = (t * (own ? 0.7 : 0.28) + (own ? (i - 6) / 3 : i / 6)) % 1;
      if (own && pip) pose.position.set(0.05, 0.36 + u * 0.4, -0.2).applyAxisAngle(THREE.Object3D.DEFAULT_UP, pip.yaw).add(pip.body.position);
      else pose.position.copy(chimney).add(V.set(Math.sin(i * 2 + u * 2) * 0.08 + u * 0.35, u * 1.3, 0));
      pose.rotation.set(0, i, 0); pose.scale.setScalar(own && !pip ? 0 : Math.sin(Math.PI * u) * (own ? 0.3 : 0.7 + u)); pose.updateMatrix(); steam.setMatrixAt(i, pose.matrix);
    }
    steam.instanceMatrix.needsUpdate = true;
  }
  update(0);
  return {
    obj, update,
    set(next) {
      g = next; jobs.length = 0;
      if (pip?.job?.kind === 'pick') pip.job = null;                               // it may be gone by hand: start afresh
      now = tend(g); now.beds.forEach((bed, i) => { const b = beds[i], old = b.shown; if (JSON.stringify(bed) !== JSON.stringify(old)) { if (bed && !old) b.pop = 1; dress(b, bed); } });
      heaped = ''; fill(); look();
    },
    pop(i) { beds[i].pop = 1; },
    remove() { gone = true; obj.removeFromParent(); obj.traverse(o => { if (o.isInstancedMesh) o.dispose(); }); halo.material.dispose(); },
    get robot() { return pip && { at: pip.body.position.clone(), job: pip.job?.kind ?? null, yaw: pip.yaw }; },
    get shown() { return beds.map(b => b.shown); },
  };
}
