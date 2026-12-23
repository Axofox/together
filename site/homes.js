// Homes, level 1 to 5: the plot they share, their solid parts and the scaffold while building.
// Models: tools/homes.py. Names and costs: RULES.homes in site/net.js, the same numbers as home_costs in the database.
import * as THREE from 'three';
import { RULES } from './net.js';

// Metres from the middle of the first room, the front door looks to -y. Every level fits on the same plot.
export const PLOT = [-4.6, -3.4, 5.4, 2.6];
export const HOME_SIGN = [0.85, -3.4];            // the sign with the owner's name, right of the garden path
export const APART = 13;                          // between two homes, middle to middle
const ROOM = [-1.9, -1.5, 1.9, 1.5], LAUNDRY = [2.95, 0.6, 4.8, 0.6], WING = [2.2, -0.9, 4.9, 1.3], TOWER = [-3.7, -0.7, -2.5, 0.8];
const FENCE = [[-4.1, -3, -1.9, -3], [-0.1, -3, 4.6, -3]];
const SOLID = [
  [ROOM, LAUNDRY, [2.5, -1.15, 2.5, -1.15], [-2.4, 0.5, -2.4, 0.5]],
  [ROOM, LAUNDRY, [2.5, -1.3, 2.5, -1.3]],
  [ROOM, ...FENCE, [2.7, -0.7, 2.8, -0.2]],
  [ROOM, ...FENCE, WING, [-4.1, -3, -4.1, 1.6]],
  [ROOM, ...FENCE, WING, TOWER],
];
// the colours a home (a row of buildings) was painted in, for loadShop; an unknown colour is no colour
export const paintOf = (b) => ({ door: RULES.paint.colors[b.door] ?? null, roof: RULES.paint.colors[b.roof] ?? null });
// circles that block walking: [x, y, radius] in the home's own metres
export function solidParts(level) {
  return [...SOLID[level - 1], [HOME_SIGN[0] - 0.7, HOME_SIGN[1], HOME_SIGN[0] + 0.7, HOME_SIGN[1]]].flatMap(([x0, y0, x1, y1]) => {
    const thin = x0 === x1 || y0 === y1, r = thin ? 0.15 : 0.42, step = thin ? 0.4 : 0.7;
    const nx = Math.max(1, Math.round((x1 - x0) / step)), ny = Math.max(1, Math.round((y1 - y0) / step)), out = [];
    for (let i = 0; i <= (x1 > x0 ? nx : 0); i++) for (let j = 0; j <= (y1 > y0 ? ny : 0); j++) out.push([x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny, r]);
    return out;
  });
}
// a point's distance outside a plot, in the plot's own metres
export const outside = (x, y, fp = PLOT) => Math.hypot(Math.max(fp[0] - x, 0, x - fp[2]), Math.max(fp[1] - y, 0, y - fp[3]));

// Poles, planks and a ladder round the house while the builders are in.
export function scaffold(level) {
  const g = new THREE.Group(), h = [2.6, 3.2, 4.6, 5, 5.6][level - 1];
  const wood = new THREE.MeshStandardMaterial({ color: '#a9713f', roughness: 0.9 }), plank = new THREE.MeshStandardMaterial({ color: '#c99a5b', roughness: 0.9 });
  const bar = (w, t, d, x, y, z, m = wood, turn = 0) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, t, d), m); b.position.set(x, y, z); b.rotation.z = turn; b.castShadow = true; g.add(b); };
  for (const x of [-2.7, 0, 2.7]) for (const z of [-2.3, 2.45]) bar(0.1, h, 0.1, x, h / 2, z);
  for (let y = 1.4; y < h; y += 1.5) for (const z of [-2.3, 2.45]) { bar(5.8, 0.08, 0.08, 0, y, z); bar(5.6, 0.05, 0.45, 0, y + 0.07, z + Math.sign(z) * 0.12, plank); }
  for (const z of [-2.34, 2.5]) bar(Math.hypot(2.7, h - 0.4), 0.07, 0.07, 1.35, h / 2, z, wood, Math.atan2(h - 0.4, 2.7));
  return g;
}
// the plot on the ground while you choose a place
export function plotOutline(fp = PLOT) {
  const [x0, y0, x1, y1] = fp;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(x1 - x0, y1 - y0).rotateX(-Math.PI / 2));
  m.position.set((x0 + x1) / 2, 0.04, -(y0 + y1) / 2);
  return m;
}
