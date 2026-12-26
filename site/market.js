// The farmers market in play: plain placeholder shapes until the models arrive, and the Ferris wheel's turning.
// Where everything stands: site/marketplan.js (own metres of each thing, front at -y). A model that replaces a placeholder keeps the node names
// `wheel` (turns on its axle) and `gondola_1` to `gondola_8` (hang upright).
import * as THREE from 'three';
import { MARKET, STALLS, KISS, PHOTO, WHEEL, DECOR, thingSite } from './marketplan.js';

// turnMs: one round. The same turn for everyone, it comes from the clock.
export const TURN = { ms: 48 * 1000 };
// how far round gondola i is, 0 to 1; 0 is at the bottom, by the step
export const turnOf = (i, now = Date.now()) => ((now / TURN.ms + i / WHEEL.gondolas) % 1 + 1) % 1;
// the gondola that is at the step right now, or -1: between two of them you wait
export function gondolaAtStep(now = Date.now()) {
  for (let i = 0; i < WHEEL.gondolas; i++) { const t = turnOf(i, now); if (t < 0.02 || t > 0.985) return i; }
  return -1;
}

export function buildMarket({ level }) {
  const root = new THREE.Group();
  root.name = 'farmers market';
  const mat = (color) => new THREE.MeshStandardMaterial({ color, roughness: 0.9 });
  const WOOD = mat('#8a6242'), WHITE = mat('#efe6d6'), RED = mat('#b9503f'), TEAL = mat('#2c8a86'), BRASS = mat('#c9973f');
  const box = (parent, m, w, h, d, x = 0, y = 0, up = 0) => {          // y: own metres, up: its underside above the ground
    const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m);
    o.position.set(x, up + h / 2, -y); o.castShadow = o.receiveShadow = true; parent.add(o);
    return o;
  };
  const thing = (t, data = null) => {                                   // a group where the plan has it, in its own metres
    const g = new THREE.Group(), st = thingSite(t);
    g.name = t.model; g.position.set(st.x, level, -st.y); g.rotation.y = st.yaw;
    if (data) g.userData = { what: 'market', part: data };
    root.add(g);
    return g;
  };
  STALLS.forEach((t, i) => {
    const g = thing(t, { kind: 'stall', id: t.id });
    box(g, WOOD, 2.6, 0.9, 0.9);
    for (const side of [-1, 1]) box(g, WOOD, 0.1, 2.3, 0.1, side * 1.25, 0.4);
    box(g, i % 2 ? TEAL : RED, 2.9, 0.16, 1.7, 0, 0, 2.3);
    box(g, i === 2 ? WOOD : WHITE, 0.5, 0.35, 0.4, 0, 0, 0.9);
  });
  const kiss = thing(KISS, { kind: 'kiss' });
  for (const side of [-1, 1]) box(kiss, WHITE, 0.14, 2.6, 0.14, side * 1.5, 0.2);
  box(kiss, RED, 3.3, 0.3, 1.4, 0, 0, 2.6);
  const photo = thing(PHOTO, { kind: 'photo' });
  box(photo, TEAL, 5.6, 2.8, 0.2, 0, 0.4);
  for (const side of [-1, 1]) box(photo, BRASS, 0.2, 3, 0.3, side * 2.8, 0.3);
  for (const t of DECOR) {                                              // only what blocks walking, until the models arrive
    const g = thing(t);
    for (const [x0, y0, x1, y1] of t.solid) if (x1 - x0 || y1 - y0) box(g, WOOD, Math.max(0.2, x1 - x0), 0.8, Math.max(0.2, y1 - y0), (x0 + x1) / 2, (y0 + y1) / 2);
  }

  const wheelPart = thing(WHEEL, { kind: 'wheel' }), R = WHEEL.radius, A = WHEEL.axle;
  for (const side of [-1, 1]) { const leg = box(wheelPart, WOOD, 0.3, A + 0.5, 0.3); leg.position.set(side * 1.4, (A + 0.5) / 2 - 0.2, -1.1); leg.rotation.z = side * 0.42; }
  const wheel = new THREE.Group(); wheel.name = 'wheel'; wheel.position.set(0, A, -0.5); wheelPart.add(wheel);
  wheel.add(new THREE.Mesh(new THREE.TorusGeometry(R, 0.12, 6, 40), BRASS));
  for (let i = 0; i < WHEEL.gondolas; i++) { const spoke = new THREE.Mesh(new THREE.BoxGeometry(0.09, R, 0.09), WOOD); const a = i / WHEEL.gondolas * Math.PI * 2; spoke.position.set(Math.sin(a) * R / 2, -Math.cos(a) * R / 2, 0); spoke.rotation.z = a; wheel.add(spoke); }
  const gondolas = Array.from({ length: WHEEL.gondolas }, (_, i) => {
    const g = new THREE.Group(); g.name = 'gondola_' + (i + 1);
    const tub = new THREE.Mesh(new THREE.BoxGeometry(1.3, 0.45, 0.8), i % 2 ? TEAL : RED); tub.position.y = -1.15; tub.castShadow = true;
    const arm = new THREE.Mesh(new THREE.BoxGeometry(0.06, 1, 0.06), WOOD); arm.position.set(0, -0.5, -0.38);
    g.add(tub, arm); wheelPart.add(g);
    return g;
  });
  function update(now = Date.now()) {
    wheel.rotation.z = turnOf(0, now) * Math.PI * 2;
    gondolas.forEach((g, i) => { const a = turnOf(i, now) * Math.PI * 2; g.position.set(Math.sin(a) * R, A - Math.cos(a) * R, wheel.position.z); });
  }
  update();
  // where a villager's feet go when sitting in gondola i, in the world
  const seatAt = (i, seat, out = new THREE.Vector3()) => {
    const [x, y, h] = WHEEL.seats[seat];
    root.updateMatrixWorld(true);
    return gondolas[i].localToWorld(out.set(x, h - 0.4, -y));
  };
  const yaw = thingSite(WHEEL).yaw;
  return { obj: root, gondolas, update, seatAt, yaw, centre: [MARKET.x, MARKET.y] };
}
