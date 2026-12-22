// The fishing hut, Gill & Gear: a mechanical fish on a deck in the lake, with a bridge to the southern shore.
// Model: tools/fishhut.py. The sizes here are the same as there (DECK, OUT, SPOT, BRIDGE), in the hut's own metres: front at -y,
// heights above the water. What moves in the water around it: the piles, the wheel and the lamps go to the lake's shader (site/river.js),
// and a few fish shadows circle where you fish.
import * as THREE from 'three';
import { outside } from './homes.js';

export const DECK = 1.05;
export const HUT = { x: -75, y: -3.5, yaw: 0, fp: [-5.7, -16.2, 5.7, 5.4], margin: 0 };
// the first metres on the shore, levelled so the bridge ends flush with the grass
export const LANDING = { x: HUT.x, y: HUT.y, yaw: 0, fp: [-0.8, -17.6, 0.8, -17.2], margin: 1 };
const OUT = [[-2.9, -5.9], [2.9, -5.9], [4.2, -4.6], [4.2, 2.3], [3.1, 3.4], [-3.1, 3.4], [-4.2, 2.3], [-4.2, -4.6]];
const SPOT = [4.1, 5.5, -4.5, -2.7], BRIDGE = [1.15, -15.6, -5.9, 0.42];
// where you stand to fish and where the float lands
export const SPOTS = [-1, 1].map(s => ({ stand: [s * 4.85, -3.62], bob: [s * 8.5, -5.0] }));

const arch = (y) => { const t = (y - BRIDGE[1]) / (BRIDGE[2] - BRIDGE[1]); return DECK + (t > 0 && t < 1 ? BRIDGE[3] * Math.sin(Math.PI * t) ** 1.2 : 0); };
const onDeck = (x, y, inset = 0) => {
  for (let i = 0; i < OUT.length; i++) {
    const [ax, ay] = OUT[i], [bx, by] = OUT[(i + 1) % OUT.length];
    if (((bx - ax) * (y - ay) - (by - ay) * (x - ax)) / Math.hypot(bx - ax, by - ay) < inset) return false;
  }
  return true;
};
const onSpot = (x, y, inset = 0) => Math.abs(x) > SPOT[0] - 0.8 && Math.abs(x) < SPOT[1] - inset && y > SPOT[2] + inset && y < SPOT[3] - inset;
const onBridge = (x, y) => Math.abs(x) < BRIDGE[0] && y > BRIDGE[1] - 0.1 && y < BRIDGE[2] + 0.1;
// Height of the planks above the water, or null beside them.
export function floorAt(x, y) {
  if (onSpot(x, y)) return DECK + 0.085;
  if (onDeck(x, y)) return DECK;
  return onBridge(x, y) ? arch(y) : null;
}
// The fish itself: half its width along y at the height of a villager.
const BODY = [[-3.35, 1.55], [-2.5, 2.0], [-0.6, 2.25], [0.8, 2.05], [1.8, 1.7], [2.6, 1.2], [3.4, 0.9]];
const PARTS = [[-2.42, -4.92, 0.3], [2.42, -4.92, 0.3], [-3.55, 1.25, 0.5], [-4.62, -2.92, 0.12], [4.62, -2.92, 0.12]];   // flower tubs, steam engine, buckets
// True where you can't walk on the planks: the fish, what stands around, and the ropes along the edges.
export function inTheWay(x, y) {
  if (onBridge(x, y) && y < BRIDGE[2] - 0.05) return Math.abs(x) > 0.95;
  if (!onDeck(x, y, 0.3) && !onSpot(x, y, 0.25) && !(Math.abs(x) < 1.0 && y < -5)) return true;
  if (PARTS.some(([a, b, r]) => Math.hypot(x - a, y - b) < r + 0.3)) return true;
  for (let i = 1; i < BODY.length; i++) {
    const [a, w] = BODY[i - 1], [b, v] = BODY[i];
    if (y >= a && y <= b) return Math.abs(x) < w + (v - w) * (y - a) / (b - a) + 0.35;
  }
  return false;
}
// ropes on both sides of the bridge: nobody climbs in from the bank
export const atRope = (x, y) => Math.abs(x) >= BRIDGE[0] && Math.abs(x) < 1.75 && y > BRIDGE[1] - 0.4 && y < BRIDGE[2];
export const nearHut = (x, y, d = 0) => Math.min(outside(x, y, [-5.7, -6, 5.7, 5.4]), outside(x, y, [-1.6, -16, 1.6, -6])) <= d;

// The same planks as invisible planes, for feet and taps.
export function walkingFloor() {
  const p = [], quad = (a, b, c, d) => p.push(...a, ...b, ...c, ...a, ...c, ...d), at = (x, y, h) => [x, h, -y];
  for (let i = 1; i < OUT.length - 1; i++) p.push(...at(...OUT[0], DECK), ...at(...OUT[i], DECK), ...at(...OUT[i + 1], DECK));
  for (const s of [-1, 1]) {
    const c = [[SPOT[0] - 0.8, SPOT[2]], [SPOT[1], SPOT[2]], [SPOT[1], SPOT[3]], [SPOT[0] - 0.8, SPOT[3]]].map(([x, y]) => at(s * x, y, DECK + 0.085));
    quad(...(s > 0 ? c : c.reverse()));
  }
  const n = 12, w = BRIDGE[0], y = (i) => BRIDGE[1] - 0.1 + (BRIDGE[2] + 0.2 - BRIDGE[1]) * i / n;
  for (let i = 0; i < n; i++) quad(at(-w, y(i), arch(y(i))), at(w, y(i), arch(y(i))), at(w, y(i + 1), arch(y(i + 1))), at(-w, y(i + 1), arch(y(i + 1))));
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3));
  return new THREE.Mesh(g, new THREE.MeshBasicMaterial({ visible: false }));
}

// ---- the water below
const both = (list) => list.flatMap(([x, y]) => [[x, y], [-x, y]]);
const PILES = [...both([[1.42, -5.82], [2.88, -5.76], [4.06, -4.62], [4.1, -2.55], [4.1, 0.1], [4.08, 2.24], [3.04, 3.28], [1.15, 3.3], [5.4, -4.42], [5.4, -2.78],
  [1.2, -8.1], [1.2, -10.75], [1.2, -13.4], [1.6, -2], [1.6, 1]]), [-5.42, 1.15]];
const WHEEL = [-4.92, 1.15], LAMPS = [[-1.7, -6.5, 1], [1.7, -6.5, 1], [-5.9, -4.7, 1], [5.9, -4.7, 1], [-2.1, -15, 0.8], [2.1, -15, 0.8]];

// lake: site/river.js. toIsland(x, y): the hut's metres to the island's. Returns { update(dt, busy, lamps, wheel) }, busy: how far each spot's catch is, 0 to 1.
export function hutWater({ lake, scene, toIsland, level }) {
  lake.around({ middle: [...toIsland(0, -5), 14], deck: [...toIsland(0, -1.25), 4.2, 4.65], piles: PILES.map(p => toIsland(...p)), wheel: toIsland(...WHEEL), lamps: LAMPS.map(([x, y, s]) => [...toIsland(x, y), s]) });
  // shadows of fish: they circle around the floats, closer and closer while someone is waiting for a bite
  const out = [[0.5, 0], [0.3, 0.12], [0, 0.15], [-0.3, 0.05], [-0.52, 0.15], [-0.45, 0], [-0.52, -0.15], [-0.3, -0.05], [0, -0.15], [0.3, -0.12]];
  const shape = new THREE.ShapeGeometry(new THREE.Shape(out.map(p => new THREE.Vector2(...p)))).rotateX(-Math.PI / 2);
  const dark = new THREE.MeshBasicMaterial({ color: '#0d2f3a', transparent: true, opacity: 0.30, depthWrite: false });
  const fish = Array.from({ length: 6 }, (_, i) => {
    const m = new THREE.Mesh(shape, dark); m.renderOrder = 2; m.scale.setScalar(0.65 + (i * 0.37) % 0.5); scene.add(m);
    return { m, spot: i % 2, a: i * 2.1, r: 1.5 + (i * 0.53) % 1.3, v: (i % 4 < 2 ? 1 : -1) * (0.30 + (i * 0.17) % 0.2), near: 0 };
  });
  let turn = 0;
  return {
    fish,
    update(dt, busy, lamps, wheel) {
      turn += dt * wheel;
      lake.lit(lamps, turn);
      for (const f of fish) {
        f.near += ((busy[f.spot] || 0) - f.near) * Math.min(1, dt * 0.8);
        f.a += f.v * dt * (1 + f.near);
        const r = f.r * (1 - 0.72 * f.near), [x, y] = toIsland(SPOTS[f.spot].bob[0] + Math.cos(f.a) * r * 1.3, SPOTS[f.spot].bob[1] + Math.sin(f.a) * r);
        f.m.position.set(x, level + 0.03, -y);
        f.m.rotation.y = f.a + Math.sign(f.v) * Math.PI / 2 + 0.12 * Math.sin(f.a * 9);
      }
    },
  };
}
