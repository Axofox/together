// The castle, first part: the gate, Cog & Crown, and its dragon (models: tools/castle.py, one for each finished stage). Its own metres: front at -y.
// The story (Tina, 2026-12-23): nobody knows what is being built, or for whom. When ARRIVES stages are finished a dragon flies in, circles and falls asleep beside it.
// When all are finished he takes off once more and lands on the gate: he has found his home again. While he is there the snow melts around him.
// The stage that is being built rises out of the finished one, as high as its tasks are done. The rules are in RULES.castle (site/net.js).
import * as THREE from 'three';
import { loadShop, loadPiece } from './shops.js';
import { siteToIsland, islandToSite } from './plots.js';
import { outside } from './homes.js';
import { CLIMB } from './dirtroads.js';

// On a ledge on the left shoulder of the mountain, high above the lake (Tina, 2026-12-24). The front looks west, over the island to the landing. No tree stands there.
// soft: how many metres the ground takes from the ledge back to the mountain.
export const CASTLE = {
  x: -66, y: 82, yaw: -1.35, fp: [-7.6, -5.4, 7.6, 7], margin: 1, soft: 6, model: 'castle', name: 'Cog & Crown',
};
export const CASTLE_LAWN = { ...CASTLE, fp: [7.6, -5.4, 14, 2.4] };             // he sleeps beside the gate, on the same ledge
// The long steps: pts, where they bend; rest: metres of level ground before and after a bend. The ground at the last few steps is theirs.
export const CASTLE_STEPS = { pts: CLIMB, rest: 1.3 };
CASTLE.open = CASTLE_LAWN.open = (x, y) => {
  const [a, b] = CLIMB.slice(-2).map(p => islandToSite(CASTLE, ...p)), d = Math.hypot(b[0] - a[0], b[1] - a[1]), ux = (b[0] - a[0]) / d, uy = (b[1] - a[1]) / d;
  const along = (x - a[0]) * ux + (y - a[1]) * uy, side = Math.abs((x - a[0]) * uy - (y - a[1]) * ux);
  return along < d ? Math.max(0, Math.min(1, (3.4 - side) / 1.4)) * Math.max(0, Math.min(1, -6.3 - y)) : 0;
};
// The steep banks beside the steps and round the ledge: nobody walks there, so the way up is always the steps.
export function castleBank(x, y) {
  if (Math.hypot(x - CASTLE.x, y - CASTLE.y) > 62) return false;
  let near = Infinity;
  CLIMB.slice(1).forEach(([bx, by], i) => {
    const [ax, ay] = CLIMB[i], vx = bx - ax, vy = by - ay, t = Math.max(0, Math.min(1, ((x - ax) * vx + (y - ay) * vy) / (vx * vx + vy * vy)));
    near = Math.min(near, Math.hypot(x - ax - vx * t, y - ay - vy * t));
  });
  if (near < 2.2) return false;
  const at = islandToSite(CASTLE, x, y), off = Math.min(outside(...at, CASTLE.fp), outside(...at, CASTLE_LAWN.fp));
  return off > 1.5 && (off < 7 || near < 4.2 && Math.hypot(x - CLIMB[0][0], y - CLIMB[0][1]) > 5);
}
// The mountain is steep: the ledge is cut into it behind the walls and built up in front.
export function castleLevel(height) {
  const hs = [-7, -3, 1, 5, 9, 13].map(x => height(...siteToIsland(CASTLE, x, -1.6)));
  return hs.reduce((a, h) => a + h, 0) / hs.length;
}
export const LAWN = [10.8, -0.6], TURN = 0.35;                                       // where he sleeps, and which way he looks
export const ARRIVES = 3;
const WALLS = [[-7, 0.15, -4.6, 0.15], [4.5, 0.15, 6.6, 0.15], [-5.3, -1.1, -6, -1.1], [5, -1.35, 5.7, -1.35]];              // the two ends of the wall, barrels, cut stone
const EDGE = [['stonewall', -6.4], ...[-4.4, -2.4, -0.4, 1.6, 3.6].map(x => ['stonewallmid', x]), ['stonewallright', 5.6], ['stonewall', 12.6]], RIM = -6.05;     // a low old wall along the edge, open at the steps
const TOWERS = [[-4.1, -1.1, -1.8, 1.3], [1.8, -0.9, 3.9, 1.2]], POLES = [[-5.6, -2.6, -2.1, -2.6], [2.1, -2.4, 5.3, -2.4]];
// what blocks walking when `done` stages are finished, [x0, y0, x1, y1]. The gate stays shut until the dragon's steam lifts it.
export function castleSolid(done) {
  const out = [[-7.4, RIM, 6.6, RIM], [11.6, RIM, 13.6, RIM], ...(done ? TOWERS : [])];
  if (done >= 2) out.push(...WALLS, [-1.75, -1.3, -1.6, 1.7], [1.6, -1.3, 1.75, 1.7]);
  if (done >= 3 && done < 5) out.push(...POLES, [-1.2, -0.6, 1.2, -0.6]);
  if (done >= ARRIVES && done < 5) out.push([LAWN[0] - 1.2, LAWN[1] - 1.6, LAWN[0] + 1.2, LAWN[1] + 1.8]);
  return out;
}
// Where people build: { stand, look }. Friends take different places.
export const BUILD_SPOTS = [[-0.7, -3.7], [-2.7, -3.9], [-4.7, -3.7], [1.2, -3.9], [-6.5, -3.2]].map(([x, y]) => ({ stand: [x, y], look: [x, 0] }));
export const castleSpot = () => siteToIsland(CASTLE, -1, -4.6);

const RISE = { 2: [0, 4.4], 3: [1.7, 7], 4: [3.3, 12] };                     // the new parts of a stage: from this height to that one
const SINK = 0.62;                                                           // the first stones come out of the ground
const MOVING = ['dragon', 'head', 'portcullis', 'gear', 'gear_b', 'flag', 'stakes'];
const PATCH = { asleep: 6, home: 26 }, PACE = 13;                            // how far the snow melts around him, in metres; metres a second in the air
const V = (x, y, z) => new THREE.Vector3(x, y, z);
// His way through the air, in the castle's metres (height up, front at +z). in: from far out at sea; home: up from the grass and down onto the gate.
function wayOf(kind) {
  const P = [], R = 19, ring = (a, r, h) => P.push(V(Math.sin(a) * r, h, 15 + Math.cos(a) * r));       // over the slope in front: behind the walls is the mountain
  if (kind === 'in') { for (let i = 0; i < 8; i++) { const s = 1 - i / 8; ring(0.55 + i * 0.13, R + 130 * s * s, 18 + 26 * s); } for (let i = 0; i <= 18; i++) ring(1.6 + i * 0.62, R, 18 + Math.sin(i) * 0.8); }
  else { P.push(V(LAWN[0], 1.2, -LAWN[1]), V(LAWN[0] + 0.5, 3.4, -LAWN[1] + 4), V(LAWN[0] + 3, 9, -LAWN[1] + 9)); for (let i = 0; i <= 11; i++) ring(1.2 + i * 0.62, R, Math.min(18, 12 + i)); }
  const [x, z, h] = kind === 'in' ? [LAWN[0], -LAWN[1], 1.2] : [0.5, -0.4, 5.2];                    // from the front, then straight down, wings wide
  for (const [out, up] of [[14, 11], [6, 8.5], [1.2, 6], [0, 3], [0, 0]]) P.push(V(x + out * 0.2, h + up, z + out));
  return new THREE.CatmullRomCurve3(P, false, 'centripetal');
}

// castle = loadCastle({ tools })
// set(done, part, show): so many stages are finished, and so much of the next one (0 to 1). show: he comes flying if this is his moment, else he is simply there. update(dt)
// onLand(kind): he has touched down, 'in' or 'home'. warm: the melted place (WARM in site/snow.js), left out in the Studio
export function loadCastle({ tools, tapped = 'castle', warm = null, onLand = () => {} }) {
  const obj = new THREE.Group(), cut = new THREE.Plane(new THREE.Vector3(0, -1, 0), 0), stones = [];
  obj.userData.what = tapped;
  const edge = Promise.all(EDGE.map(async ([piece, x]) => { const m = await loadPiece(piece, tools); m.position.set(x, 0, -RIM); obj.add(m); })).catch(e => console.warn('No wall on the ledge', e));
  let now = null, next = null, want = null, busy = null, part = 0, shown = 0, t = 0, lift = 0, up = 1, glad = 0;
  let first = false, him = null, sleeper = null, flyer = null, flight = null, melted = 0, puff = 0;                          // him: null, 'flying', 'asleep' or 'home'
  const node = (shop, n) => shop?.obj.getObjectByName(n);
  const drop = (shop) => { shop?.remove(); };
  async function load(stage) {
    const shop = await loadShop('castle' + stage, { ...tools, light: false }), rest = {};
    for (const n of MOVING) { const o = node(shop, n); if (o) rest[n] = o.position.clone(); }
    return Object.assign(shop, { stage, rest });
  }
  // the stage in the making: the same shapes, cut off at the height the builders have reached
  function unfinished(shop) {
    for (const n of MOVING) { const o = node(shop, n); if (o) o.visible = shop.stage === 1; }
    if (shop.stage === 1) return shop;                                       // the stakes stand from the first day
    shop.obj.traverse(o => {
      if (o.isSprite || o.isInstancedMesh) o.visible = false;
      if (!o.isMesh || o.isInstancedMesh) return;
      o.material = cutCopy(o.material);
    });
    return shop;
  }
  function copy(m) {                                                         // clone() drops defines and the shader's own parts
    const c = m.clone(); c.defines = { ...m.defines }; c.onBeforeCompile = m.onBeforeCompile; c.customProgramCacheKey = m.customProgramCacheKey;
    return c;
  }
  const bare = (o) => o?.traverse(m => { if (m.isMesh && !m.isInstancedMesh) { m.material = copy(m.material); m.material.defines.NO_SNOW = ''; } });            // the dragon is warm
  function cutCopy(m) {
    const c = copy(m);
    c.clippingPlanes = [cut]; c.clipShadows = true; c.side = THREE.DoubleSide;
    return c;
  }
  // ---- the dragon
  const lone = async (name) => { const shop = await loadShop(name, { ...tools, light: false }), h = node(shop, 'head'); shop.head = h.position.clone(); bare(shop.obj); shop.obj.visible = false; obj.add(shop.obj); return shop; };
  function setHim(state) {
    him = state;
    if (sleeper) sleeper.obj.visible = him === 'asleep';
    if (flyer) flyer.obj.visible = him === 'flying';
    if (now?.stage === 5) for (const o of [node(now, 'dragon'), node(now, 'head'), ...now.obj.children.filter(c => c.isInstancedMesh)]) if (o) o.visible = him === 'home';
  }
  async function dragonFor(done, show) {
    const fly = show && (done === ARRIVES ? 'in' : done === 5 ? 'home' : null);
    if (done >= ARRIVES && done < 5 && !sleeper) { sleeper = await lone('dragon_asleep'); sleeper.obj.position.set(LAWN[0], 0, -LAWN[1]); sleeper.obj.rotation.y = TURN; }
    if (fly && !flyer) { flyer = await lone('dragon_flying'); flyer.obj.rotation.order = 'YXZ'; }
    if (want[0] !== done) return;
    if (!fly) { flight = null; first = true; return setHim(done === 5 ? 'home' : done >= ARRIVES ? 'asleep' : null); }
    const way = wayOf(fly); flight = { kind: fly, way, long: way.getLength(), at: 0, bank: 0, yaw: null, pace: fly === 'in' ? PACE : 3 };
    if (fly === 'home') { puffs(V(LAWN[0], 0.6, -LAWN[1])); lift = 0; }
    setHim('flying'); fold(0);
  }
  function fold(k, beat = 0) { for (const [n, s] of [['wing_l', -1], ['wing_r', 1]]) node(flyer, n).rotation.z = s * (beat + 1.15 * k); }
  // steam, where he takes off and lands
  const cloud = new THREE.InstancedMesh(PUFF, new THREE.MeshStandardMaterial({ color: '#fffaf0', roughness: 1, transparent: true, opacity: 0.8, depthWrite: false }), 16), spot = V(), pose = new THREE.Object3D();
  cloud.material.defines.NO_SNOW = ''; cloud.frustumCulled = false; cloud.visible = false; obj.add(cloud);
  function puffs(at) { spot.copy(at); puff = 1.9; cloud.visible = true; }
  const p0 = V(), p1 = V();
  function fly(dt) {
    const f = flight, left = f.long - f.at;
    f.pace += (Math.min(PACE, 1.6 + left * 0.75) - f.pace) * Math.min(1, dt * 2.2);
    f.at = Math.min(f.long, f.at + f.pace * dt);
    const u = f.at / f.long, near = Math.max(0, 1 - (f.long - f.at) / 9), o = flyer.obj;                                                // near: he is about to land
    f.way.getPointAt(u, p0); f.way.getPointAt(Math.min(1, u + 1.5 / f.long), p1);
    const d = p1.clone().sub(p0), flat = Math.hypot(d.x, d.z);
    if (flat > 0.05) { const yaw = Math.atan2(d.x, d.z), turn = f.yaw === null ? 0 : Math.atan2(Math.sin(yaw - f.yaw), Math.cos(yaw - f.yaw)); f.yaw = (f.yaw ?? yaw) + turn * Math.min(1, dt * 5); f.bank += (THREE.MathUtils.clamp(-turn * 5, -0.5, 0.5) - f.bank) * Math.min(1, dt * 2); }
    if (near > 0.6) f.yaw += Math.atan2(Math.sin((f.kind === 'in' ? TURN : 0) - f.yaw), Math.cos((f.kind === 'in' ? TURN : 0) - f.yaw)) * Math.min(1, dt * 4);
    f.wing = (f.wing || 0) + dt * (d.y > 0.1 || near > 0 ? 8 : 4.6);
    const tilt = d.y > 0 ? -0.35 * Math.min(1, d.y) : 0.12 * Math.min(1, -d.y) - 0.35 * near;
    o.position.copy(p0); o.rotation.set(tilt, f.yaw, f.bank); o.position.y += 0.18 * Math.sin(f.wing + 1.5) * (1 - near); o.translateY(-3);
    fold(near * near, (0.12 + 0.42 * Math.sin(f.wing)) * (1 - 0.6 * near));
    if (f.at < f.long) return;
    flight = null; puffs(p0); setHim(f.kind === 'in' ? 'asleep' : 'home');
    if (f.kind === 'home') { glad = 7; up = 1.6; now?.kick(); }
    onLand(f.kind);
  }
  async function change() {
    const [done, , show] = want, a = done ? await load(done) : null, b = done < 4 ? unfinished(await load(done + 1)) : null;
    if (want[0] !== done) { drop(a); drop(b); return change(); }              // it went on while this was loading
    drop(now); drop(next); now = a; next = b; if (done === 5) { bare(node(a, 'dragon')); bare(node(a, 'head')); him = show ? null : 'home'; setHim(him); }
    for (const s of [a, b]) if (s) obj.add(s.obj);
    shown = part = want[1]; lift = done === 5 && !show ? 1 : 0;
    await dragonFor(done, show);
  }
  function steam(dt) {
    puff -= dt; const u = 1 - Math.max(0, puff) / 1.9; cloud.visible = puff > 0; cloud.material.opacity = 0.85 * (1 - u * u);
    for (let i = 0; i < 16; i++) { const a = i * 2.4, r = (0.6 + (i % 4) * 0.45) * (0.7 + 1.9 * Math.sqrt(u)); pose.position.set(spot.x + Math.sin(a) * r, spot.y + 0.3 + (i % 3) * 0.5 + u * 1.6, spot.z + Math.cos(a) * r); pose.scale.setScalar((0.7 + (i % 5) * 0.18) * (0.6 + 0.9 * u)); pose.updateMatrix(); cloud.setMatrixAt(i, pose.matrix); }
    cloud.instanceMatrix.needsUpdate = true;
  }
  // asleep he keeps a small patch free of snow, at home a wide circle: it grows slowly
  function melt(dt) {
    const want = PATCH[him] ?? 0, [x, y] = siteToIsland(CASTLE, ...(him === 'home' ? [0, 0] : LAWN)), s = Math.min(1, dt * 0.25);
    if (!melted) { warm[0] = x; warm[1] = -y; } else { warm[0] += (x - warm[0]) * s; warm[1] += (-y - warm[1]) * s; }
    if (first) melted = want; else melted += THREE.MathUtils.clamp(want - melted, -dt * 1.5, dt * 1.5);                            // he was here before you: it has melted already
    first = false; warm[2] = him === 'flying' && melted < 0.2 ? 0 : melted;
  }
  return {
    obj, get done() { return now?.stage ?? 0; }, get part() { return shown; }, get height() { const r = RISE[next?.stage]; return r ? r[0] + (r[1] - r[0]) * shown : 1; },
    get him() { return him; }, get flyer() { return him === 'flying' ? flyer.obj : null; }, get flight() { return flight; }, get melted() { return melted; },
    async set(done, p, show = false) {
      const same = want?.[0] === done;
      if (same) want[1] = p; else want = [done, p, show];
      part = p;
      if (!same) { busy = (busy ?? Promise.resolve()).then(change); }
      await Promise.all([busy, edge]);
    },
    kick() { up = 1.6; (now ?? next)?.kick(); },
    // a stone or a beam flies from the builder's hands to where the wall ends. from: a place in the castle's metres
    throwIn([x, y], item) {
      const m = new THREE.Mesh(item === 'wood' ? BEAM : STONE, item === 'wood' ? WOOD : ROCK);
      m.castShadow = true; m.userData.fly = { from: [x, 1.1, -y], to: [x * 0.75, Math.max(0.3, this.height), 0.6], t: 0 };
      obj.add(m); stones.push(m);
    },
    update(dt) {
      t += dt; up += (1 - up) * Math.min(1, dt); glad = Math.max(0, glad - dt);
      shown += (part - shown) * Math.min(1, dt * 1.5);
      const awake = him === 'home', breath = Math.sin(t * (awake ? 1.7 : 1.05));
      now?.update(dt); if (next?.stage === 1) next.update(dt);
      const r = RISE[next?.stage];
      if (r) cut.constant = obj.position.y + r[0] + (r[1] - r[0]) * shown;
      if (next?.stage === 1) node(next, 'castle1_shell').position.y = -SINK * (1 - shown);
      if (flight) fly(dt);
      if (sleeper && him === 'asleep') { sleeper.update(dt); sleeper.obj.scale.y = 1 + 0.016 * breath * up; node(sleeper, 'head').position.y = sleeper.head.y + 0.05 * breath * up; node(sleeper, 'head').rotation.z = 0.02 * Math.sin(t * 0.5); }
      if (puff > 0) steam(dt);
      if (warm) melt(dt);
      for (const shop of [now, next]) {
        const d = node(shop, 'dragon'), h = node(shop, 'head'), gate = node(shop, 'portcullis'), flag = node(shop, 'flag');
        if (d) d.scale.y = 1 + 0.016 * breath * up;
        if (h) {                                                              // asleep he nods, awake he looks about, and at first he can't believe it
          h.position.y = shop.rest.head.y + 0.05 * breath * up + (glad > 0 ? 0.18 * Math.abs(Math.sin(t * 4)) : 0);
          h.rotation.y = awake ? 0.22 * Math.sin(t * 0.45) + (glad > 0 ? 0.2 * Math.sin(t * 5) : 0) : 0;
          h.rotation.z = awake ? 0 : 0.02 * Math.sin(t * 0.5);
        }
        if (gate) { if (awake) lift = Math.min(1, lift + dt / 4); gate.position.y = shop.rest.portcullis.y - 1.95 * (1 - lift); }
        if (flag) flag.rotation.y = 0.16 * Math.sin(t * 1.3) + 0.06 * Math.sin(t * 3.1);
      }
      for (let i = stones.length - 1; i >= 0; i--) {
        const m = stones[i], f = m.userData.fly, u = Math.min(1, f.t += dt / 1.1);
        m.position.set(...f.from.map((a, k) => a + (f.to[k] - a) * u)); m.position.y += Math.sin(u * Math.PI) * 1.2; m.rotation.x = u * 5; m.rotation.z = u * 2;
        if (u === 1) { m.removeFromParent(); stones.splice(i, 1); }
      }
    },
  };
}
const PUFF = new THREE.IcosahedronGeometry(0.6, 1);
const STONE = new THREE.BoxGeometry(0.42, 0.3, 0.32), BEAM = new THREE.BoxGeometry(1.5, 0.2, 0.2);
const ROCK = new THREE.MeshStandardMaterial({ color: '#8f8271', roughness: 0.95 }), WOOD = new THREE.MeshStandardMaterial({ color: '#7b4a2a', roughness: 0.9 });
for (const m of [ROCK, WOOD]) m.defines.NO_SNOW = '';
