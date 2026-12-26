// The farmers market in play: its models (tools/market.py) where site/marketplan.js puts them, and the Ferris wheel's turning.
// Nodes of the wheel: `wheel` (turns on its axle) and `gondola_1` to `gondola_8` (hang upright); of the photo booth: `camera`.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { MARKET, STALLS, KISS, PHOTO, WHEEL, THINGS, thingSite } from './marketplan.js';

// turnMs: one round. The same turn for everyone, it comes from the clock.
export const TURN = { ms: 48 * 1000 };
// how far round gondola i is, 0 to 1; 0 is at the bottom, by the step
export const turnOf = (i, now = Date.now()) => ((now / TURN.ms + i / WHEEL.gondolas) % 1 + 1) % 1;
// the gondola that is at the step right now, or -1: between two of them you wait
export function gondolaAtStep(now = Date.now()) {
  for (let i = 0; i < WHEEL.gondolas; i++) { const t = turnOf(i, now); if (t < 0.02 || t > 0.985) return i; }
  return -1;
}

const NEAR = 75;                  // metres: from further away only the big things are drawn
const BIG = new Set(['market_wheel', 'market_arch', 'market_photo']);

// What stands still is drawn together, one mesh for each material, or the phone has 300 more things to draw. The single parts stay for taps only (layer TAP).
export const TAP = 1;
const MOVES = /^(wheel|gondola_\d|camera|gear|gear_b|handwheel|spool|swing|vane|board)$/;
function drawTogether(root, things) {
  root.updateMatrixWorld(true);
  const back = root.matrixWorld.clone().invert(), bins = new Map(), out = { near: [], big: [] };
  const still = (o, top) => { for (; o && o !== top; o = o.parent) if (MOVES.test(o.name)) return false; return true; };
  for (const { t, m } of things) m.obj.traverse((o) => {
    if (!o.isMesh || o.isInstancedMesh || !still(o, m.obj)) return;
    const size = BIG.has(t.model) ? 'big' : 'near', g = o.geometry.clone().applyMatrix4(back.clone().multiply(o.matrixWorld));
    const key = size + o.material.uuid + Object.keys(g.attributes).sort() + !!g.index;
    if (!bins.has(key)) bins.set(key, { size, material: o.material, shadow: o.castShadow, list: [] });
    bins.get(key).list.push(g);
    o.layers.set(TAP);
  });
  for (const { size, material, shadow, list } of bins.values()) {
    const mesh = new THREE.Mesh(mergeGeometries(list), material);
    list.forEach(g => g.dispose());
    mesh.castShadow = shadow; mesh.receiveShadow = true; mesh.raycast = () => {};
    root.add(mesh); out[size].push(mesh);
  }
  return out;
}

// The eight gondolas are one shape: every part they share is drawn once for all of them. Returns set(), called after they moved.
function gondolasTogether(wheelPart, gondolas) {
  const partsOf = (g) => { const all = new Map(); g.traverse(o => { if (o.isMesh) all.set(o.material.uuid, o); }); return all; };
  const each = gondolas.map(partsOf), sets = [];
  for (const [id, first] of each[0]) {
    if (!each.every(p => p.get(id)?.geometry.attributes.position.count === first.geometry.attributes.position.count)) continue;      // their dyes differ
    const m = new THREE.InstancedMesh(first.geometry, first.material, gondolas.length);
    m.castShadow = first.castShadow; m.receiveShadow = true; m.frustumCulled = false; m.raycast = () => {};
    each.forEach(p => p.get(id).layers.set(TAP));
    wheelPart.add(m); sets.push([m, each.map(p => p.get(id))]);
  }
  const back = new THREE.Matrix4(), M = new THREE.Matrix4();
  return () => {
    wheelPart.updateMatrixWorld(true); back.copy(wheelPart.matrixWorld).invert();
    for (const [m, parts] of sets) { parts.forEach((o, i) => m.setMatrixAt(i, M.multiplyMatrices(back, o.matrixWorld))); m.instanceMatrix.needsUpdate = true; }
  };
}

// load(model): a building of site/shops.js.
export async function buildMarket({ level, load }) {
  const root = new THREE.Group();
  root.name = 'farmers market';
  const parts = new Map([...STALLS.map(t => [t, { kind: 'stall', id: t.id }]), [KISS, { kind: 'kiss' }], [PHOTO, { kind: 'photo' }], [WHEEL, { kind: 'wheel' }],
    ...THINGS.filter(t => t.model === 'market_spit' || t.model === 'market_table').map(t => [t, { kind: t.model === 'market_spit' ? 'pot' : 'table', thing: t }])]);   // what a tap does
  const things = await Promise.all(THINGS.map(async (t) => {
    const m = await load(t.model), st = thingSite(t);
    m.obj.name = t.model; m.obj.position.set(st.x, level, -st.y); m.obj.rotation.y = st.yaw;
    if (parts.has(t)) Object.assign(m.obj.userData, { what: 'market', part: parts.get(t) });
    root.add(m.obj);
    return { t, m };
  }));
  const together = drawTogether(root, things);
  const of = (t) => things.find(h => h.t === t).m, wheelPart = of(WHEEL).obj, wheel = wheelPart.getObjectByName('wheel'), camera = of(PHOTO).obj.getObjectByName('camera');
  const gondolas = Array.from({ length: WHEEL.gondolas }, (_, i) => wheelPart.getObjectByName('gondola_' + (i + 1)));
  const R = WHEEL.radius, A = WHEEL.axle, setGondolas = gondolasTogether(wheelPart, gondolas);
  function update(now = Date.now(), dt = 0, eye = null) {
    wheel.rotation.z = turnOf(0, now) * Math.PI * 2;
    gondolas.forEach((g, i) => { const a = turnOf(i, now) * Math.PI * 2; g.position.x = Math.sin(a) * R; g.position.y = A - Math.cos(a) * R; });
    setGondolas();
    const near = !eye || Math.hypot(eye.x - MARKET.x, eye.y - MARKET.y) < NEAR;
    for (const mesh of together.near) mesh.visible = near;
    for (const { t, m } of things) {
      m.obj.visible = near || BIG.has(t.model);
      if (dt && near) m.update(dt);
    }
  }
  update();
  // where a villager's feet go when sitting in gondola i, in the world
  const seatAt = (i, seat, out = new THREE.Vector3()) => {
    const [x, y, h] = WHEEL.seats[seat];
    root.updateMatrixWorld(true);
    return gondolas[i].localToWorld(out.set(x, h - 0.4, -y));
  };
  const yaw = thingSite(WHEEL).yaw;
  return { obj: root, gondolas, camera, update, seatAt, yaw, kick: (t) => of(t).kick(), centre: [MARKET.x, MARKET.y] };
}
