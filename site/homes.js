// Homes, level 1 to 5: the plot they share, their solid parts and the scaffold while building.
// Models: tools/homes.py and tools/home_designs.py. Names and costs: RULES.homes in site/net.js, the same numbers as home_costs in the database.
import * as THREE from 'three';

// Metres from the middle of the first room, the front door looks to -y. Every level fits on the same plot.
export const PLOT = [-4.6, -3.4, 5.4, 2.6];
export const HOME_SIGN = [0.85, -3.4];            // the sign with the owner's name, right of the garden path
export const APART = 13;                          // between two homes, middle to middle
const ROOM = [-1.9, -1.5, 1.9, 1.5], LAUNDRY = [2.95, 0.6, 4.8, 0.6], WING = [2.2, -0.9, 4.9, 1.3], TOWER = [-3.7, -0.7, -2.5, 0.8];
const FENCE = [[-4.1, -3, -1.9, -3], [-0.1, -3, 4.6, -3]];
const SIDE = [-4.1, -3, -4.1, 1.6], ENGINE = [-2.9, -0.2, -2.6, 1.1], HALL = [2.2, -1, 4.9, 1.2], posts = (y, ...xs) => xs.map(x => [x, y, x, y]);
// What stands on the plot, per level. From level 3 on a level has five designs: model, name, what is special, solid parts.
const HOMES = [
  [{ model: 'home1', solid: [ROOM, LAUNDRY, [2.5, -1.15, 2.5, -1.15], [-2.4, 0.5, -2.4, 0.5]] }],
  [{ model: 'home2', solid: [ROOM, LAUNDRY, [2.5, -1.3, 2.5, -1.3]] }],
  [
    { model: 'home3', name: 'Gable', what: 'A timbered floor on top, and a gable over the door', solid: [ROOM, ...FENCE, [2.7, -0.7, 2.8, -0.2]] },
    { model: 'home3b', name: 'Tall gable', what: 'Narrow and steep, with a window under the very top', solid: [ROOM, ...FENCE, [-2.9, 0.2, -2.6, 0.6], [2.56, -1.15, 2.56, -1.15]] },
    { model: 'home3c', name: 'Dormers', what: 'Two little windows look out of one huge roof', solid: [ROOM, ...FENCE, [2.7, -1.4, 3, -1], [2.4, 0.4, 2.9, 1.5], [3.46, -0.45, 3.46, -0.45], [3.46, 1.58, 3.46, 1.58]] },
    { model: 'home3d', name: 'Turret', what: 'A round corner room with a pointed hat', solid: [ROOM, ...FENCE, [2.1, -1.9, 2.9, -1.1], [2.6, 0.8, 2.9, 1.1]] },
    { model: 'home3e', name: 'Balcony', what: 'A wide roof over a wooden balcony, for breakfast in the sun', solid: [ROOM, ...FENCE, [2.65, -0.1, 2.9, 0.3], ...posts(-2.68, -2.08, 0.1, 2.08)] },
  ],
  [
    { model: 'home4', name: 'Engine wing', what: 'A stone wing at the side, and the steam engine that runs the house', solid: [ROOM, ...FENCE, WING, SIDE] },
    { model: 'home4b', name: 'Two gables', what: 'Two houses side by side, and both look at the street', solid: [ROOM, ...FENCE, SIDE, ENGINE, [2.2, -1.8, 3.9, 0.9]] },
    { model: 'home4c', name: 'Roof terrace', what: 'A stone hall with a garden on its roof', solid: [ROOM, ...FENCE, SIDE, HALL] },
    { model: 'home4d', name: 'Round tower', what: 'Three rooms of field stone on top of each other, under a tall hat', solid: [ROOM, ...FENCE, SIDE, ENGINE, [2.3, -1.3, 3.9, 0.2]] },
    { model: 'home4e', name: 'Long house', what: 'Three gables in one long roof, and a covered walk in front', solid: [[-1.9, -1, 4.8, 1.5], ...FENCE, SIDE, ...posts(-2.55, -1.96, -0.1, 1.9, 3.92)] },
  ],
  [
    { model: 'home5', name: 'Observatory', what: 'A telescope in a copper dome, and a winter garden', solid: [ROOM, ...FENCE, WING, TOWER] },
    { model: 'home5b', name: 'Clock tower', what: 'The whole lane reads the time here, and the gears turn behind the dial', solid: [ROOM, ...FENCE, HALL, [-3.7, -0.75, -2.4, 0.6]] },
    { model: 'home5c', name: 'Airship', what: 'A mooring mast on the roof, and your own little airship', solid: [ROOM, ...FENCE, HALL, [-3.2, -0.5, -2.4, 0.6]] },
    { model: 'home5d', name: 'Glass dome', what: 'A garden under glass, warm all winter, and a slim turret', solid: [ROOM, ...FENCE, [2.3, -1, 4.6, 1.2], [1.2, 2.1, 1.9, 2.1], [-3.1, -1.3, -2.2, -0.2]] },
    { model: 'home5e', name: 'Windmill', what: 'Four sails turn over the roofs', solid: [ROOM, ...FENCE, HALL, [-3.9, -0.6, -2.2, 1.1], [-4.3, -1.62, -3.6, -1.62]] },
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
// circles that block walking: [x, y, radius] in the home's own metres
export function solidParts(b) {
  return [...designOf(b).solid, [HOME_SIGN[0] - 0.7, HOME_SIGN[1], HOME_SIGN[0] + 0.7, HOME_SIGN[1]]].flatMap(([x0, y0, x1, y1]) => {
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
