// Roads and steps lie in the ground: under every dirt road (dirtroads.js) the ground is level from side to side and never steep along the way,
// and where a road still climbs a lot, stone steps lie on it. The steps up the volcano start behind the lake and end at the lookout on the rim.
// The game and the Studio both read this file (land.bed in site/land.js). Nothing here changes what is saved in the Studio.
// Models: tools/crossing.py (stonestep: three slabs, lookout).
import * as THREE from 'three';
import { DIRT_ROADS, smoothLine } from './dirtroads.js';
import { BRIDGE, ENDS, hidden } from './bridge.js';

const ROAD = { flat: 2.4, blend: 3.6, climb: 0.34, stones: 0.25 }, STAIRS = { flat: 1.5, blend: 3.4, climb: 0.68, stones: 0 };   // metres; climb: metres up for one metre
const RISE = 0.24, HALF = 0.95, DEEP = 0.36, THICK = 0.36, FEW = 5;    // from one step to the next, half a slab, its height; fewer than FEW in a row look lost
const LAMP_EVERY = 20;                         // metres of the stairs between two lamps

// The lookout on the rim. Its own metres: you come in from -y, the crater is at +y. Deck and telescope as in the model.
export const LOOKOUT = { x: -12.4, y: 61, yaw: -1.736, fp: [-2.5, -3.2, 2.5, 2.5], margin: 1, model: 'lookout', name: 'The lookout' };
const W = 2.3, DECK = 0.32;
export const lookoutFloor = (x, y) => (Math.abs(x) < W && Math.abs(y) < W ? DECK : null);
export const lookoutStop = (x, y) => (Math.abs(x) > W - 0.4 || y > W - 0.4 || Math.hypot(x - 0.35, y - 0.55) < 0.9 || Math.hypot(x + 1.65, y - 1.6) < 0.6);
export const lookoutRope = (x, y) => Math.max(Math.abs(x), Math.abs(y)) >= W && Math.max(Math.abs(x), y) < W + 0.5 && Math.max(Math.abs(x), y) > W - 0.1 && y > -W;
export const lookoutPlanks = () => hidden([[-W, W], [W, W], [W, -W], [-W, W], [W, -W], [-W, -W]].flatMap(([x, z]) => [x, DECK, z]));

const smooth = (t) => { t = Math.max(0, Math.min(1, t)); return t * t * (3 - 2 * t); };
// How high the way runs: the ground along the middle, evened out, and nowhere steeper than `climb`.
function profile(line, step, height, climb) {
  const raw = line.map(([x, y]) => height(x, y)), n = raw.length, wide = Math.round(4 / step);
  const even = raw.map((_, i) => {
    const r = Math.min(wide, i, n - 1 - i);     // the ends stay where they are
    let sum = 0, all = 0;
    for (let k = -r; k <= r; k++) { const w = 1 - Math.abs(k) / (r + 1); sum += raw[i + k] * w; all += w; }
    return sum / all;
  });
  const up = even.slice(), down = even.slice(), most = climb * step;
  for (let i = 1; i < n; i++) { up[i] = Math.min(up[i], up[i - 1] + most); down[i] = Math.max(down[i], down[i - 1] - most); }
  for (let i = n - 2; i >= 0; i--) { up[i] = Math.min(up[i], up[i + 1] + most); down[i] = Math.max(down[i], down[i + 1] - most); }
  return up.map((h, i) => (h + down[i]) / 2);
}

export const STONES = [], LAMPS = [];          // filled by layBeds: [x, y, height of its top, direction, which slab], [x, y, direction]
const near = new Map(), key = (x, y) => Math.floor(x / 2) + ',' + Math.floor(y / 2);
// height(x, y): the ground without roads. wet(x, y): is there water? cell(x, y): the number of a point of the terrain.
// Returns the new heights: Map number -> metres.
export function layBeds(height, wet, cell) {
  STONES.length = LAMPS.length = 0; near.clear();
  const step = 0.5, sum = new Map(), rows = [];
  BRIDGE.level = (height(...ENDS[0]) + height(...ENDS[1])) / 2;
  for (const road of DIRT_ROADS) {
    const { flat, blend, climb, stones } = road.stairs ? STAIRS : ROAD, line = smoothLine(road.pts, step), h = profile(line, step, height, climb), reach = Math.ceil(flat + blend), best = new Map();
    for (const end of [0, line.length - 1]) if (ENDS.some(e => Math.hypot(e[0] - line[end][0], e[1] - line[end][1]) < 3)) h.forEach((v, i) => {      // flush with the bridge
      const most = climb * step * Math.max(0, Math.abs(i - end) - 4);
      h[i] = Math.max(BRIDGE.level - most, Math.min(BRIDGE.level + most, v));
    });
    line.forEach(([x, y], i) => {
      for (let a = Math.ceil(x - reach); a <= x + reach; a++) for (let b = Math.ceil(y - reach); b <= y + reach; b++) {
        const d = Math.hypot(a - x, b - y), n = cell(a, b), was = best.get(n);
        if (d < reach && (!was || d < was[0])) best.set(n, [d, h[i], a, b]);
      }
    });
    for (const [n, [d, up, a, b]] of best) {
      const w = smooth((flat + blend - d) / blend);
      if (w <= 0 || wet(a, b)) continue;
      const s = sum.get(n) ?? [0, 0, 0, a, b];
      s[0] += w * w; s[1] += w * w * up; s[2] = Math.max(s[2], w); sum.set(n, s);
    }
    // a slab each time the way has climbed one step
    let last = null, lamp = LAMP_EVERY / 2, row = [];
    const lay = () => { if (row.length) rows.push([row, road.stairs]); row = []; last = null; };
    for (let i = 2; i < line.length - 2; i++) {
      const [x, y] = line[i], dx = line[i + 2][0] - line[i - 2][0], dy = line[i + 2][1] - line[i - 2][1], l = Math.hypot(dx, dy) || 1, grade = (h[i + 2] - h[i - 2]) / l;
      if (road.stairs && (lamp += step) > LAMP_EVERY) { lamp = 0; LAMPS.push([x + dy / l * 1.75, y - dx / l * 1.75, Math.atan2(dx, -dy)]); }
      if (Math.abs(grade) < stones) { lay(); continue; }
      last ??= h[i] - Math.sign(grade) * RISE;
      const from = h[i], to = h[i + 1], count = Math.floor(Math.abs(to - last) / RISE);
      for (let k = 1; k <= count; k++) {
        const top = last + Math.sign(to - last) * RISE * k, t = Math.max(0, Math.min(1, (top - from) / (to - from || 1)));
        const j = rows.length + row.length, wob = Math.sin(j * 7.3) * 0.05, s = [x + (line[i + 1][0] - x) * t, y + (line[i + 1][1] - y) * t, top + 0.05, Math.atan2(-dx, dy) + (grade < 0 ? Math.PI : 0) + wob, j * 5 % 3];
        row.push(s);
      }
      last += Math.sign(to - last) * RISE * count;
    }
    lay();
  }
  const out = new Map();
  for (const [n, [w, up, most, a, b]] of sum) { const ground = height(a, b); out.set(n, ground + (up / w - ground) * most); }
  // several roads meet at the bridge: level with its planks whatever they say
  for (const [x, y] of ENDS) for (let a = Math.ceil(x - 7); a <= x + 7; a++) for (let b = Math.ceil(y - 7); b <= y + 7; b++) {
    const w = smooth((7 - Math.hypot(a - x, b - y)) / 4.5), n = cell(a, b), was = out.get(n) ?? height(a, b);
    if (w > 0 && !wet(a, b)) out.set(n, was + (BRIDGE.level - was) * w);
  }
  // where two roads meet the ground may have ended up elsewhere: no slab there
  const ground = (x, y) => { const n = cell(Math.round(x), Math.round(y)); return out.get(n) ?? height(x, y); };
  for (const [row, stairs] of rows) { const good = stairs ? row : row.filter(s => Math.abs(s[2] - ground(s[0], s[1])) < 0.35); if (stairs || good.length >= FEW) STONES.push(...good); }
  for (const s of STONES) for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) { const q = key(s[0] + a * 2, s[1] + b * 2); if (!near.has(q)) near.set(q, new Set()); near.get(q).add(s); }
  return out;
}
// Top of the highest slab under your feet, or null.
export function stepAt(x, y) {
  let top = null;
  for (const [a, b, h, yaw] of near.get(key(x, y)) || []) {
    const c = Math.cos(yaw), s = Math.sin(yaw), u = (x - a) * c + (y - b) * s, v = (y - b) * c - (x - a) * s;
    if (Math.abs(u) < HALF && Math.abs(v) < DEEP && (top == null || h > top)) top = h;
  }
  return top;
}
// All slabs in three batches. piece: the model stonestep (loadPiece in site/shops.js). height(x, y): the finished ground, they lie on it.
// settle(): lay them down again after the ground has changed.
export function drawStones(piece, height) {
  const all = new THREE.Group(), drawn = [], at = new THREE.Object3D(), names = ['stone_a', 'stone_b', 'stone_c'];
  names.forEach((name, kind) => {
    const mine = STONES.filter(s => s[4] === kind), parts = [];
    piece.getObjectByName(name).traverse(o => { if (o.isMesh) parts.push(o); });
    for (const o of parts) {
      const m = new THREE.InstancedMesh(o.geometry, o.material, mine.length);
      m.castShadow = m.receiveShadow = true;
      all.add(m); drawn.push([m, mine]);
    }
  });
  all.name = 'stone steps';
  const settle = () => {
    for (const s of STONES) s[2] = height(s[0], s[1]) + 0.06;
    for (const [m, mine] of drawn) {
      mine.forEach(([x, y, h, yaw], i) => { at.position.set(x, h - THICK, -y); at.rotation.set(0, yaw, 0); at.updateMatrix(); m.setMatrixAt(i, at.matrix); });
      m.instanceMatrix.needsUpdate = true; m.computeBoundingSphere();
    }
  };
  settle();
  return { obj: all, settle };
}
