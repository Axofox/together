// Roads and steps lie in the ground: under every dirt road (dirtroads.js) the ground is level from side to side and never steep along the way.
// Stone staircases lead from the road up to the quarry and up the mountain to the building site (site/castle.js), built as a mason would: every step as high as the next, each lying on the back of the
// one below, wall stones on both sides, cut into the bank. The game and the Studio both read this file (land.bed in site/land.js). Nothing here
// changes what is saved in the Studio. Model: tools/crossing.py (stonestep).
import * as THREE from 'three';
import { DIRT_ROADS, smoothLine } from './dirtroads.js';
import { ENDS, BRIDGE, ABOVE } from './bridge.js';
import { QUARRY, QUARRY_STEPS, quarryLevel } from './quarry.js';
import { CASTLE, CASTLE_STEPS, castleLevel } from './castle.js';
import { siteToIsland } from './plots.js';

const FLAT = 2.4, BLEND = 3.6, CLIMB = 0.34;       // metres: half the level width, how far to the natural ground; metres up for one metre along
const BEDDED = 0.15;                              // long steps lie so deep in the ground, so that no bump comes through
const RISER = 0.18, SLOPE = 0.56;                 // the highest step, and how steep: comfortable stairs, the yard is dug in as deep as they need
const WIDE = 2.0, DEEP = 0.64, SIDE = 0.2, WALL = 0.33;   // as in the model: between the wall stones, front to back, how much the walls stand above the tread, how wide they are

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

// Filled by layBeds. STONES: every step, [x, y, height of its tread, direction, which model, which flight]; its front edge is at (x, y), uphill is behind it.
// POSTS at the four corners and LAMPS beside them: [x, y, direction].
export const STONES = [], LAMPS = [], POSTS = [];
const FLIGHTS = [];                            // { foot, end, stones }: the first one is the quarry's, the others lead up the mountain
const near = new Map(), spot = (x, y) => Math.floor(x / 4) + ',' + Math.floor(y / 4);        // the steps around a place
// A straight staircase from foot to top, climbing `rise` metres.
// end: where the ground is as high as the last step should be.
function build(foot, top, rise, end = top) {
  const n = Math.ceil(rise / RISER), stones = [], dx = top[0] - foot[0], dy = top[1] - foot[1], yaw = Math.atan2(-dx, dy);
  for (let k = 0; k < n; k++) stones.push([foot[0] + dx * k / n, foot[1] + dy * k / n, 0, yaw, k * 5 % 3, FLIGHTS.length]);
  const side = ([x, y], s, back) => [x + s * Math.cos(yaw) - back * Math.sin(yaw), y + s * Math.sin(yaw) + back * Math.cos(yaw), yaw], out = WIDE / 2 + WALL / 2, last = stones[n - 1];
  for (const s of [-1, 1]) POSTS.push(side(foot, s * out, -0.12), side(last, s * out, DEEP + 0.1));
  LAMPS.push(side(foot, -out - 0.75, -0.2), side(last, out + 0.75, DEEP));
  STONES.push(...stones); FLIGHTS.push({ foot, end, stones });
  for (const s of stones) for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) { const k = spot(s[0] + i * 4, s[1] + j * 4); if (!near.has(k)) near.set(k, []); near.get(k).push(s); }
}
// Lays the stairs on the finished ground: all steps of a flight are equally high.
function settle(height) {
  for (const { foot, end, stones } of FLIGHTS) {
    const low = height(...foot), up = height(...end) + 0.05 - low;
    stones.forEach((s, k) => { s[2] = low + up * (k + 1) / stones.length; });
  }
}
// height(x, y): the ground without roads. wet(x, y): is there water? cell(x, y): the number of a point of the terrain. water(x, y): height of the river's surface.
// Returns the new heights: Map number -> metres.
export function layBeds(height, wet, cell, water) {
  STONES.length = LAMPS.length = POSTS.length = FLIGHTS.length = 0; near.clear();
  const step = 0.5, sum = new Map();
  BRIDGE.level = water(BRIDGE.x, BRIDGE.y) + ABOVE;
  // how a strip of ground lies: every point near the line, its distance and the height of the way there
  const strip = (line, h, reach) => {
    const best = new Map();
    line.forEach(([x, y], i) => {
      for (let a = Math.ceil(x - reach); a <= x + reach; a++) for (let b = Math.ceil(y - reach); b <= y + reach; b++) {
        const d = Math.hypot(a - x, b - y), n = cell(a, b), was = best.get(n);
        if (d < reach && (!was || d < was[0])) best.set(n, [d, h[i], a, b]);
      }
    });
    return best;
  };
  for (const road of DIRT_ROADS) {
    if (road.stairs) continue;
    const line = smoothLine(road.pts, step), h = profile(line, step, height, CLIMB);
    for (const end of [0, line.length - 1]) if (ENDS.some(e => Math.hypot(e[0] - line[end][0], e[1] - line[end][1]) < 3)) h.forEach((v, i) => {      // flush with the bridge
      const most = CLIMB * step * Math.max(0, Math.abs(i - end) - 9);
      h[i] = Math.max(BRIDGE.level - most, Math.min(BRIDGE.level + most, v));
    });
    for (const [n, [d, up, a, b]] of strip(line, h, FLAT + BLEND)) {
      const w = smooth((FLAT + BLEND - d) / BLEND);
      if (w <= 0 || wet(a, b)) continue;
      const s = sum.get(n) ?? [0, 0, 0, a, b];
      s[0] += w * w; s[1] += w * w * up; s[2] = Math.max(s[2], w); sum.set(n, s);
    }
  }
  const out = new Map();
  for (const [n, [w, up, most, a, b]] of sum) { const ground = height(a, b); out.set(n, ground + (up / w - ground) * most); }
  // several roads meet at the bridge: level with its planks whatever they say
  for (const [x, y] of ENDS) for (let a = Math.ceil(x - 6); a <= x + 6; a++) for (let b = Math.ceil(y - 6); b <= y + 6; b++) {
    const w = smooth((6 - Math.hypot(a - x, b - y)) / 3.5), n = cell(a, b), was = out.get(n) ?? height(a, b);
    if (w > 0 && !wet(a, b)) out.set(n, was + (BRIDGE.level - was) * w);
  }
  // from the road up to the quarry: one straight staircase, cut into the bank in front of the yard
  const { x, foot, top, road } = QUARRY_STEPS, at = (y) => siteToIsland(QUARRY, x, y), line = [], h = [], low = out.get(cell(...at(road).map(Math.round))) ?? height(...at(road));
  QUARRY.yard = Math.min(quarryLevel(height), low + (top - foot) * SLOPE);
  for (let y = foot; y <= top + 1.5; y += 0.1) { line.push(at(y)); h.push(low + (QUARRY.yard - low) * Math.max(0, Math.min(1, (y - foot) / (top - foot)))); }
  for (const [n, [d, up, a, b]] of strip(line, h, 3.2)) { const w = smooth((3.2 - d) / 1.4), was = out.get(n) ?? height(a, b); if (w > 0) out.set(n, was + (up - was) * w); }
  build(at(foot), at(top), QUARRY.yard - low);
  climb(height, out, cell, strip);
  settle((a, b) => out.get(cell(Math.round(a), Math.round(b))) ?? height(a, b));
  return out;
}
// Up the mountain: from the road round the lake to the ledge, flight after flight, with a level place to rest at every bend.
function climb(height, out, cell, strip) {
  const { pts, rest } = CASTLE_STEPS, runs = pts.slice(1).map((b, i) => {
    const a = pts[i], d = Math.hypot(b[0] - a[0], b[1] - a[1]), at = (m) => [a[0] + (b[0] - a[0]) * m / d, a[1] + (b[1] - a[1]) * m / d];
    return { from: i ? rest : 0, to: d - (i === pts.length - 2 ? 0.7 : rest), d, at };
  });
  const low = out.get(cell(...pts[0].map(Math.round))) ?? height(...pts[0]), all = runs.reduce((sum, r) => sum + r.to - r.from, 0), line = [], h = [];
  CASTLE.yard = Math.min(castleLevel(height), low + all * SLOPE);
  let up = low;
  for (const r of runs) {
    const top = up + (CASTLE.yard - low) * (r.to - r.from) / all;
    for (let m = 0; m <= r.d; m += 0.1) { line.push(r.at(m)); h.push(up + (top - up) * Math.max(0, Math.min(1, (m - r.from) / (r.to + 0.5 - r.from))) - BEDDED * smooth(m - r.from - 0.2) * smooth(r.to - m - 0.2)); }
    build(r.at(r.from), r.at(r.to), top - up, r.at(Math.min(r.d, r.to + 1.1)));                  // the ground is level half a metre behind the last step, which covers it
    up = top;
  }
  for (const [n, [d, to, a, b]] of strip(line, h, 6)) { const w = smooth((6 - d) / 4.2), was = out.get(n) ?? height(a, b); if (w > 0) out.set(n, was + (to - was) * w); }
}
// Top of the step or wall stone under your feet, or null.
export function stepAt(x, y) {
  let top = null;
  for (const [a, b, h, yaw] of near.get(spot(x, y)) || []) {
    const c = Math.cos(yaw), s = Math.sin(yaw), u = Math.abs((x - a) * c + (y - b) * s), v = (y - b) * c - (x - a) * s;
    if (u > WIDE / 2 + WALL || v < 0 || v > DEEP) continue;
    const up = u < WIDE / 2 ? h : h + SIDE;
    if (top == null || up > top) top = up;
  }
  return top;
}
// All steps and posts in a few batches. piece: the model stonestep (loadPiece in site/shops.js). height(x, y): the finished ground.
// settle(): lay them again after the ground has changed.
export function drawStones(piece, height) {
  const all = new THREE.Group(), drawn = [], at = new THREE.Object3D();
  for (const [name, mine] of [...['step_a', 'step_b', 'step_c'].map((name, kind) => [name, STONES.filter(s => s[4] === kind)]), ['step_post', POSTS]]) {
    piece.getObjectByName(name).traverse(o => {
      if (!o.isMesh) return;
      const m = new THREE.InstancedMesh(o.geometry, o.material, mine.length);
      m.castShadow = m.receiveShadow = true;
      all.add(m); drawn.push([m, mine, name === 'step_post']);
    });
  }
  all.name = 'stone steps';
  const lay = () => {
    settle(height);
    for (const [m, mine, post] of drawn) {
      mine.forEach((s, i) => { at.position.set(s[0], post ? height(s[0], s[1]) + 0.12 : s[2], -s[1]); at.rotation.set(0, post ? s[2] : s[3], 0); at.updateMatrix(); m.setMatrixAt(i, at.matrix); });
      m.instanceMatrix.needsUpdate = true; m.computeBoundingSphere();
    }
  };
  lay();
  return { obj: all, settle: lay };
}
