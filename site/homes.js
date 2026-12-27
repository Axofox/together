// Homes, level 1 to 5: the plot they share, their solid parts and the scaffold while building.
// Models: tools/homes.py and tools/home_designs.py. Names and costs: RULES.homes in site/net.js, the same numbers as home_costs in the database.
import * as THREE from 'three';
import { RULES } from './net.js';
import { STAND_SOLID } from './finds.js';

// Metres from the middle of the first room, the front door looks to -y. Every level fits on the same plot.
export const PLOT = [-4.6, -3.4, 5.4, 2.6];
export const HOME_SIGN = [0.85, -3.4];            // the sign with the owner's name, right of the garden path
export const MAILBOX = [-2.35, -3.4];             // the mailbox, left of the path (site/friends.js)
export const APART = 13;                          // between two homes, middle to middle
const ROOM = [-1.9, -1.5, 1.9, 1.5], LAUNDRY = [2.95, 0.6, 4.8, 0.6], WING = [2.2, -0.9, 4.9, 1.3], TOWER = [-3.7, -0.7, -2.5, 0.8];
const FENCE = [[-4.1, -3, -1.9, -3], [-0.1, -3, 4.6, -3]];
const SIDE = [-4.1, -3, -4.1, 1.6], HOUSE = [-2.3, -1.4, 2.3, 1.8], LEFT = [-2.3, -1.4, 1.45, 1.8], BOILER = [-3.75, -0.5, -3.35, 0.9];     // the bigger houses of tools/home_designs.py
const GARDEN = [[-4.35, -3, -1.9, -3], [-0.1, -3, 4.9, -3]], EDGE = [-4.35, -3, -4.35, 1.6];
// What stands on the plot, per level. From level 3 on a level has five designs: model, name, what is special, solid parts.
const HOMES = [
  [{ model: 'home1', solid: [ROOM, LAUNDRY, [2.5, -1.15, 2.5, -1.15], [-2.4, 0.5, -2.4, 0.5]] }],
  [{ model: 'home2', solid: [ROOM, LAUNDRY, [2.5, -1.3, 2.5, -1.3]] }],
  [
    { model: 'home3', name: 'Gable', what: 'A timbered floor on top, and a gable over the door', solid: [ROOM, ...FENCE, [2.7, -0.7, 2.8, -0.2]] },
    { model: 'home3b', name: 'Big cog', what: 'A wheel as big as a cart turns on the gable', solid: [HOUSE, ...GARDEN, BOILER] },
    { model: 'home3c', name: 'Boiler house', what: 'A ship\'s boiler on four stone walls, with portholes for windows', solid: [HOUSE, ...GARDEN, [3.4, -0.9, 3.9, 0.6]] },
    { model: 'home3d', name: 'Diver', what: 'A deep-sea helmet on the corner tower looks down the lane', solid: [[-2.3, -1.4, 1.9, 1.8], ...GARDEN, BOILER, [2.2, -1.5, 3.7, 0]] },
    { model: 'home3e', name: 'Great wheel', what: 'A flywheel taller than the door, and a copper room upstairs', solid: [[-1.65, -1.4, 2.8, 1.8], ...GARDEN, [-3.6, -1.2, -3.1, 1.4], [3.8, 0.7, 4.3, 1.2]] },
  ],
  [
    { model: 'home4', name: 'Engine wing', what: 'A stone wing at the side, and the steam engine that runs the house', solid: [ROOM, ...FENCE, WING, SIDE] },
    { model: 'home4b', name: 'Organ house', what: 'Nine brass pipes, taller than the roof, played by the boiler', solid: [LEFT, ...GARDEN, EDGE, BOILER, [2.1, -2, 4.6, 1.7]] },
    { model: 'home4c', name: 'Flying machine', what: 'A copper gyrocopter waits on the roof of the workshop', solid: [[-2.3, -1.4, 1.2, 1.8], ...GARDEN, EDGE, BOILER, [1.7, -1.65, 4.75, 1.8]] },
    { model: 'home4d', name: 'Rocket', what: 'Three round rooms on top of each other, with fins', solid: [LEFT, ...GARDEN, EDGE, BOILER, [2.3, -1.2, 4.6, 1.1]] },
    { model: 'home4e', name: 'Locomotive', what: 'Engine No. 9 came through the wall and was allowed to stay', solid: [LEFT, GARDEN[0], [-0.1, -3, 2.2, -3], EDGE, BOILER, [2.5, -2.6, 4.6, 1.7]] },
  ],
  [
    { model: 'home5', name: 'Observatory', what: 'A telescope in a copper dome, and a winter garden', solid: [ROOM, ...FENCE, WING, TOWER] },
    { model: 'home5b', name: 'Clockwork tower', what: 'The whole lane reads the time here, and the wheels run down the front', solid: [[-1.5, -1.4, 2.45, 1.8], ...GARDEN, [-4.25, -1.15, -2, 1.1], [3.4, -1.1, 3.9, 0.7]] },
    { model: 'home5c', name: 'Airship', what: 'Your own airship, as long as the house, moored over the roof', solid: [[-1.6, -1.4, 2.8, 1.8], ...GARDEN, [-3.9, -0.95, -2.2, 0.75], [3.8, -1.1, 4.3, 0.7]] },
    { model: 'home5d', name: 'Planets', what: 'A clockwork of the sky turns on top of a glass room', solid: [LEFT, ...GARDEN, BOILER, [1.95, -1.35, 4.55, 1.25]] },
    { model: 'home5e', name: 'Great teapot', what: 'What every home has on its chimney, this one is', solid: [[-2.3, -1.4, 2.9, 1.9], ...GARDEN, [-3.7, -0.3, -3.3, 0.7], [3.8, 0.1, 4.3, 0.6]] },
  ],
];
export const designsOf = (level) => HOMES[level - 1];
// The design a home has at a level: a surprise, but always the same one for this home, for all friends and in the Studio.
// It is drawn from the home's own random id, so nothing needs to be saved. b.design (a number) picks one for the test modes.
export function designOf(b, level = b.level) {
  const all = designsOf(level);
  let n = 2166136261;
  for (const c of `${b.id}:${level}`) n = Math.imul(n ^ c.charCodeAt(0), 16777619);
  n = Math.imul(n ^ (n >>> 15), 2246822507); n = (n ^ (n >>> 13)) >>> 0;
  return all[(b.design ?? n) % all.length];
}
// the colours a home (a row of buildings) was painted in, for loadShop; an unknown colour is no colour
export const paintOf = (b) => ({ door: RULES.paint.colors[b.door] ?? null, roof: RULES.paint.colors[b.roof] ?? null });
// circles that block walking: [x, y, radius] in the home's own metres
export function solidParts(b) {
  return [...designOf(b).solid, ...(b.shown?.length ? [STAND_SOLID] : []), [HOME_SIGN[0] - 0.7, HOME_SIGN[1], HOME_SIGN[0] + 0.7, HOME_SIGN[1]], [MAILBOX[0], MAILBOX[1], MAILBOX[0], MAILBOX[1]]].flatMap(([x0, y0, x1, y1]) => {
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
