// The rocks of Tina's first island lay scattered around the lake and the river, some on top of each other, some half in the air.
// Here they come together in small groups along the shore: one big stone, smaller ones leaning on it, a flat slab or two towards the water.
// It happens once for an island (`tidy` on its state remembers it), the same way in the game and the Studio, so everything can be moved by hand afterwards.
import { dirtRoad } from './dirtroads.js';
import { BRIDGE } from './bridge.js';
import { HUT, LANDING as HUT_LANDING, nearHut } from './fishhut.js';
import { QUARRY } from './quarry.js';
import { outside } from './homes.js';
import { islandToSite } from './plots.js';

const LOOSE = /^(Mossy rock|Rock cluster|Stone slab|Cliff outcrop)$/, BOX = [-104, -85, 69, 32];     // everything with water in it (site/river.js)
const OUTLET = [-38.4, -13];                  // where the river leaves the lake: no tall cliffs in the water
const GAP = [10, 19];                         // metres from one group to the next

function random(seed) { return () => { seed = (seed + 0x6D2B79F5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

// state: the island as the Studio saves it. land: site/land.js, with this island's ground. isTree(object).
export function tidyIsland(state, land, isTree) {
  if (state.tidy) return state;
  const { height } = land, wet = land.river.depth, rand = random(23), out = [];
  const loose = state.objects.filter(o => LOOSE.test(o.type) && o.x > BOX[0] && o.x < BOX[2] && o.y > BOX[1] && o.y < BOX[3]);
  const trees = state.objects.filter(isTree), pool = { big: [], small: [], flat: [] };
  for (const o of loose) if (o.type !== 'Cliff outcrop') pool[o.type === 'Stone slab' ? 'flat' : o.type === 'Rock cluster' ? 'small' : 'big'].push(o);
  const ring = [0, 1, 2, 3, 4, 5, 6, 7].map(k => [Math.cos(k * Math.PI / 4), Math.sin(k * Math.PI / 4)]);
  const free = (x, y, r) => !dirtRoad(x, y) && ring.every(([a, b]) => !dirtRoad(x + a * (r + 1), y + b * (r + 1)))
    && outside(...islandToSite(BRIDGE, x, y), BRIDGE.fp) > r + 1.5 && !nearHut(...islandToSite(HUT, x, y), r + 1.5)
    && outside(...islandToSite(HUT_LANDING, x, y), HUT_LANDING.fp) > r + 2 && outside(...islandToSite(QUARRY, x, y), QUARRY.fp) > r + 2
    && trees.every(t => Math.hypot(t.x - x, t.y - y) > r + 1.3);
  const steep = (x, y, r) => { const hs = ring.map(([a, b]) => height(x + a * r, y + b * r)); return Math.max(...hs) - Math.min(...hs); };
  const shore = [];
  if (loose.length) for (let y = BOX[1]; y <= BOX[3]; y++) for (let x = BOX[0]; x <= BOX[2]; x++) {
    if (wet(x, y) > 0 || !ring.some(([a, b]) => wet(x + a * 1.5, y + b * 1.5) > 0.05) || !free(x, y, 1.5)) continue;
    const down = ring.reduce((v, [a, b]) => { const w = wet(x + a * 2.5, y + b * 2.5); return [v[0] + a * w, v[1] + b * w]; }, [0, 0]);
    shore.push([x, y, Math.atan2(down[1], down[0]), rand()]);
  }
  shore.sort((a, b) => a[3] - b[3]);
  const middles = [];
  const put = (kind, x, y, scale, turn) => {
    const r = scale * (kind === 'flat' ? 1.2 : 1.05);
    if (!pool[kind].length || !free(x, y, r) || wet(x, y) > 0.5 || (kind === 'flat' && steep(x, y, r) > 0.5) || steep(x, y, r) > 1.7) return false;
    if (out.some(o => Math.hypot(o.x - x, o.y - y) < 0.62 * (r + o.r))) return false;
    out.push({ o: pool[kind].pop(), x, y, scale, turn, r });
    return true;
  };
  for (const [x, y, water] of shore) {
    const gap = GAP[0] + (GAP[1] - GAP[0]) * rand();
    if (middles.some(m => Math.hypot(m[0] - x, m[1] - y) < gap)) continue;
    const size = 0.85 + 0.6 * rand() ** 2, start = out.length;
    if (!put(pool.big.length ? 'big' : 'small', x, y, size, rand() * 360)) continue;
    middles.push([x, y]);
    const along = water + Math.PI / 2 * (rand() < 0.5 ? 1 : -1), n = 1 + Math.floor(rand() * 3);
    for (let k = 0; k < n; k++) {                                     // each a little smaller and further along the shore
      const s = size * (0.8 - 0.15 * k) * (0.85 + 0.25 * rand()), a = along + (k % 2 ? Math.PI : 0) + (rand() - 0.5) * 1.1, d = 0.75 * (size + s) * 1.05 + k * 0.4;
      put(k === 1 && pool.big.length ? 'big' : 'small', x + Math.cos(a) * d, y + Math.sin(a) * d, Math.max(0.4, s), rand() * 360);
    }
    if (rand() < 0.6) { const a = water + (rand() - 0.5) * 0.9, s = 0.6 + 0.35 * rand(), d = size * 1.1 + s * 0.9; put('flat', x + Math.cos(a) * d, y + Math.sin(a) * d, s, a * 180 / Math.PI + 90); }
    if (out.length === start) middles.pop();
  }
  // Same rocks, new places. What was heaped up beyond that is left out; a cliff stays where it is unless it stands in the way.
  const placed = new Map(out.map(p => [p.o, p]));
  state.objects = state.objects.filter(o => !loose.includes(o) || placed.has(o) || (o.type === 'Cliff outcrop' && free(o.x, o.y, 2 * o.scale) && [OUTLET, [BRIDGE.x, BRIDGE.y]].every(([x, y]) => Math.hypot(o.x - x, o.y - y) > 15)));
  const near = (v) => Math.round(v * 100) / 100;
  for (const [o, p] of placed) Object.assign(o, { x: near(p.x), y: near(p.y), z: near(-0.12 * p.scale), rot: Math.round((p.turn % 360 + 360) % 360), scale: near(p.scale), lean: 0, pitch: 0 });
  state.tidy = 1;
  return state;
}
