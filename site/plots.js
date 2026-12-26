// Where the game's own buildings stand, and what that does to the island around them: level ground, no trees, no Studio
// objects in the way. The game (site/main.js) and the Island Studio (site/scenery.js) both read it, so they show the same island.
// Layout metres: x east, y north. A plot has its own metres: front at -y, turned by yaw. fp: [x0, y0, x1, y1].
import { TILE } from './paving.js';
import { outside, PLOT } from './homes.js';

export function siteToIsland(st, lx, ly) {
  const c = Math.cos(st.yaw), sn = Math.sin(st.yaw);
  return [st.x + lx * c - ly * sn, st.y + lx * sn + ly * c];
}
export function islandToSite(st, x, y) {
  const c = Math.cos(st.yaw), sn = Math.sin(st.yaw), dx = x - st.x, dy = y - st.y;
  return [dx * c + dy * sn, -dx * sn + dy * c];
}

// The landing: a paved square where you arrive, and a path to every building. Tiles of 3 m, [east, north] of the start spot.
export const LANDING = {
  // street lights just outside the border: model, metres from the middle of the square, direction of the arm (0 east, 90 north)
  lights: [['streetlight', -4.95, 3.3, 0], ['streetlight', 4.95, -3.3, 180], ['streetlight', -1.95, -7.4, 0], ['streetlight', 1.95, -17.2, 180],
    ['streetlight', 9.2, 1.95, -90], ['streetlight', 14.2, 1.95, -90], ['pathlight', -7.6, 1.95, 0], ['pathlight', -1.5, -22.95, 0], ['pathlight', 22.95, 1.5, 0]],
  // wild bushes in loose groups: metres from the middle of the square, how many
  bushes: [[-8.2, 5.6, 4], [3.4, 8.2, 3], [-7.6, -5.4, 3], [9.4, -5.0, 4], [4.2, -20.4, 3], [-4.6, -19.2, 2], [12.6, 5.2, 3], [21.6, 4.4, 2], [25.4, -3.6, 3], [-17.8, 5.2, 2]],
  cells: [], gates: [[-1, 3, 2], [-3, 0, 3], [0, -5, 3], [0, -4, 1], [0, -7, 0], [7, 0, 2], [6, 0, 0], [7, 0, 1]],   // openings: tile and side (0 south, 1 east, 2 north, 3 west)
};
for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) LANDING.cells.push([i, j]);                  // the square
for (const j of [2, 3]) LANDING.cells.push([-1, j]);                                                   // north to the tavern
for (const i of [-2, -3]) LANDING.cells.push([i, 0]);                                                  // west to the greenhouse
for (let j = -2; j >= -7; j--) LANDING.cells.push([0, j]);                                             // south past the workshop and the tool shop
for (let i = 2; i <= 7; i++) LANDING.cells.push([i, 0]);                                               // east past the tailor and the robot store to the old road

// Every building's plot, its counter in line with an opening. solid: the parts that block walking, in the model's own metres.
export function landingPlots(camp) {
  const plot = (dx, dy, yaw, fp, margin = 1, more = {}) => ({ x: camp.x + dx, y: camp.y + dy, yaw, fp, margin, ...more });
  const TAVERN = plot(-5.8, 16.7, 0, [-5.6, -6.2, 8.2, 2.6], 0, { model: 'tavern', name: 'Kettle & Keg', solid: [
    [-3.9, -2.1, 0.9, 2.1], [1.4, -1.6, 5.1, 1.5], [6.4, -0.5, 7.5, 0.6],                      // house, tap room, kettle
    [4.15, -5.2, 5.4, -4.1], [-0.9, -2.8, 0.3, -2.8], [-4.9, 0.6, -4.6, 1.6], [2.13, -2.72, 2.13, -2.72], [4.57, -2.72, 4.57, -2.72],   // table, bench, kegs, stools
    [1.4, -5.75, 1.4, -5.75], [6.15, -5.75, 6.15, -5.75]] });                                   // lantern posts
  const GREENHOUSE = plot(-13.9, -2.45, Math.PI / 2, [-5.0, -3.3, 5.0, 2.4], 1, { model: 'greenhouse', name: 'Sprout & Sprocket', solid: [
    [-3.5, -1.4, 3.8, 1.6], [-4.35, -0.9, -4.3, 0.1], [-0.3, -2.3, 0.5, -2.3], [3.9, -2.2, 4.2, -2.1], [-3.3, -2.3, -2.7, -2.3]] });   // house, boiler, flower stand, sacks, pumpkins
  const WORKSHOP = plot(-5.6, -13.05, Math.PI / 2, [-4.2, -3.0, 4.2, 2.6], 1, { model: 'workshop', name: 'The wood workshop', solid: [
    [-3.9, -1.6, 3.6, 1.9], [-2.6, -2.9, -1.3, -2.4], [-4.0, -2.9, -3.9, -2.9], [2.6, 2.4, 3.3, 2.5]] });
  const TOOLSHOP = plot(5.4, -10.98, -Math.PI / 2, [-3.6, -3.0, 4.0, 2.4], 1, { model: 'toolshop', name: 'The tool shop', solid: [[-2.5, -1.8, 3.6, 1.8], [-3.4, -1.6, -3.4, -1.5]] });
  const ROBOTS = plot(18, -5.5, Math.PI, [-3.9, -3.2, 6.0, 2.4], 1, { model: 'robotstore', name: 'Bolt & Buddy', solid: [
    [-2.1, -1.7, 2.1, 1.7], [2.7, -1.1, 4.8, 1.2], [-3.3, 0.5, -3.1, 1.5], [-2.72, -2.62, -2.72, -2.62], [5.72, -2.62, 5.72, -2.62]] });   // house, wing, boiler, crate, sign post
  const TAILOR = plot(19.15, 5.6, 0, [-4.3, -3.0, 6.1, 2.4], 1, { model: 'tailor', name: 'Bobbin & Brass', solid: [
    [-2.8, -1.5, 3.6, 1.4], [4.3, -0.2, 5.5, 1.2], [-3.62, -2.52, -3.62, -2.52]] });   // house and shop, steam engine, dummy
  // The paved ground as plots, so it is levelled and kept free like the ground under a building.
  const PAVED = [[-1, -1, 1, 1], [-1, 2, -1, 3], [-3, 0, -2, 0], [0, -7, 0, -2], [2, 0, 7, 0]]
    .map(([a, b, c, d]) => plot(0, 0, 0, [(a - 0.5) * TILE, (b - 0.5) * TILE, (c + 0.5) * TILE, (d + 0.5) * TILE], 0, { name: 'The stone paths' }));
  return { TAVERN, GREENHOUSE, WORKSHOP, TOOLSHOP, ROBOTS, TAILOR, SHOPS: [TAVERN, GREENHOUSE, WORKSHOP, TOOLSHOP, ROBOTS, TAILOR], PAVED };
}
// Bushes: nothing in a row and nothing clipped, every group is a handful of different sizes. The same for every player.
// Returns the ones that fit beside the paths and shops, and the random numbers to go on with.
export function bushPlaces(camp, { SHOPS, PAVED }) {
  let s = 90210;
  const rand = () => ((s = (s * 16807) % 2147483647) - 1) / 2147483646, all = [];
  for (const [gx, gy, n] of LANDING.bushes) {
    const turn = rand() * 6.283, first = Math.floor(rand() * 3);
    for (let k = 0; k < n; k++) {                         // the first one big in the middle, the others smaller around it, close or a step away
      const a = turn + k * 2.0 + rand() * 0.8, r = k ? 1.1 + rand() * 1.4 : 0, size = k ? 0.62 + rand() * 0.30 : 0.90 + rand() * 0.10;
      all.push({ x: camp.x + gx + Math.cos(a) * r, y: camp.y + gy + Math.sin(a) * r, size, kind: 1 + (first + k) % 3, rot: rand() * 6.283, tone: rand() });
    }
  }
  const off = (b, p) => outside(...islandToSite(p, b.x, b.y), p.fp);
  return { rand, places: all.filter(b => PAVED.every(p => off(b, p) > 0.3 + 0.95 * b.size) && SHOPS.every(p => off(b, p) > 0.5)) };
}
export const bushShade = (b) => [0.92 + 0.18 * b.tone, 0.96 + 0.06 * b.tone, 0.98 - 0.12 * b.tone];
export const LEVEL_REACH = { landing: 36, hut: 26, farm: 16, quarry: 18, castle: 26, pasture: 18, market: 28, bonfire: 14, home: 14 };        // metres around the middle where the ground may change
export const landingMiddle = (camp) => ({ x: camp.x + 3, y: camp.y });

// The first dirt paths were painted in the Studio in the colour 'Path'. The roads of site/dirtroads.js took their place, so that old paint is not drawn.
export const oldPath = () => true;

// A Studio object of this half width at (x, y) would stand on a building's plot or on the stone paths: the game leaves it out.
export const plotUnder = (plots, x, y, wide) => plots.find(s => outside(...islandToSite(s, x, y), s.fp) < wide);
// Trees on a building site are cleared.
export function clearsTree(st, x, y) {
  const [lx, ly] = islandToSite(st, x, y);
  return lx > st.fp[0] - st.margin - 1 && lx < st.fp[2] + st.margin + 1 && ly > st.fp[1] - st.margin - 1 && ly < st.fp[3] + st.margin + 1;
}
const smooth01 = (t) => { t = Math.max(0, Math.min(1, t)); return t * t * (3 - 2 * t); };
// The ground around plots that have a level: flat a step beyond the plot, then graded back to the natural slope.
export const graded = (plots) => (x, y, ground) => {
  let out = ground;
  for (const s of plots) {
    const open = +(s.open?.(...islandToSite(s, x, y)) ?? 0);          // 1: steps lead up to it here, that ground is theirs
    const t = smooth01(1 - (outside(...islandToSite(s, x, y), s.fp) - 1.5) / (s.soft ?? 4)) * (1 - open);
    if (t > 0) out += (s.level - out) * t;
  }
  return out;
};
export const plotGrid = (fp = PLOT) => {
  const out = [];
  for (let i = 0; i <= 5; i++) for (let j = 0; j <= 4; j++) out.push([fp[0] + (fp[2] - fp[0]) * i / 5, fp[1] + (fp[3] - fp[1]) * j / 4]);
  return out;
};
export const meanLevel = (st, height) => { const hs = plotGrid(st.fp).map(p => height(...siteToIsland(st, ...p))); return hs.reduce((a, h) => a + h, 0) / hs.length; };
export const homePlot = (b) => ({ x: b.x, y: b.y, yaw: b.yaw, fp: PLOT, margin: 0.5 });
// For the test that compares the game with the Studio (tests/smoke.spec.js): the ground around the landing, and what is drawn on it.
export function snapshot(camp, height, things, trees, bushes) {
  const heights = [], at = (list) => list.map(([x, y]) => `${x.toFixed(1)},${y.toFixed(1)}`).sort();
  for (let x = -36; x <= 36; x += 4) for (let y = -36; y <= 36; y += 4) heights.push(+height(camp.x + x, camp.y + y).toFixed(2));
  return { heights, things: at(things), trees: at(trees), bushes: at(bushes) };
}
