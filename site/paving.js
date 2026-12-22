// Stone paths (tools/paving.py): dark grey flagstones between a raised kerb, on a 3 m grid.
// Say which tiles are paved and where the openings are; the borders and corner stones find their own places.
// layPaving() merges a whole layout into one mesh per material, lays it over the ground point by point, and answers
// at(x, y) = height of the stones (feet stand on them). Layout metres: x east, y north. Three.js: (x, height, -y).
import * as THREE from 'three';
import { loadPiece } from './shops.js';

export const TILE = 3;
const HALF = TILE / 2, KERB = 0.3, GATE = 0.85, FLOOR = 0.065, TOP = 0.175;   // same numbers as tools/paving.py
const SIDES = [[0, -1], [1, 0], [0, 1], [-1, 0]];        // south, east, north, west: a quarter turn each

// The Studio's inventory: single tiles, set side by side. path: the sides where the path goes on. gate: a side with an opening.
export const PAVING = {
  'Paving straight': { path: [1, 3] }, 'Paving corner': { path: [0, 1] }, 'Paving T': { path: [0, 1, 3] }, 'Paving crossing': { path: [0, 1, 2, 3] },
  'Paving end': { path: [2] }, 'Paving entrance': { path: [2], gate: [0] }, 'Paving opening': { path: [1, 3], gate: [0] },
  'Paving square': { path: [0, 1, 2, 3], open: true }, 'Paving square edge': { path: [1, 2, 3], open: true }, 'Paving square corner': { path: [1, 2], open: true },
};

// One tile: side t is open ('path'), has a border ('kerb') or a border with an opening ('gate'); corner t lies between side t - 1 and side t.
function describe(path, gate, filled, i = 0, j = 0) {
  const sides = SIDES.map((_, t) => (path(t) ? 'path' : gate(t) ? 'gate' : 'kerb'));
  const corners = SIDES.map((_, t) => !(path(t) && path((t + 3) % 4) && filled(t)));
  const mod = (a, n) => ((a % n) + n) % n;
  const parts = [['floor_' + 'abc'[mod(i * 7 + j * 5, 3)], mod(i * 3 + j, 4)]];
  sides.forEach((s, t) => { if (s !== 'path') parts.push([s === 'gate' ? 'gate' : 'kerb_' + 'ab'[mod(i + j + t, 2)], t]); });
  corners.forEach((c, t) => { if (c) parts.push(['corner', t]); });
  return { sides, corners, parts };
}
const describePiece = ({ path, gate = [], open }) => describe(t => path.includes(t), t => gate.includes(t), () => !!open);
export function layout(cells, gates = []) {
  const has = new Set(cells.map(c => c.join())), open = new Set(gates.map(g => g.join()));
  return cells.map(([i, j]) => ({ i, j, ...describe(
    t => has.has([i + SIDES[t][0], j + SIDES[t][1]].join()), t => open.has([i, j, t].join()),
    t => has.has([i + SIDES[t][0] + SIDES[(t + 3) % 4][0], j + SIDES[t][1] + SIDES[(t + 3) % 4][1]].join()), i, j) }));
}

async function loadParts(tools) {
  const parts = new Map();
  const model = await loadPiece('paving', tools);
  for (const name of ['floor_a', 'floor_b', 'floor_c', 'kerb_a', 'kerb_b', 'gate', 'corner']) {
    const meshes = [], node = model.getObjectByName(name);
    node.position.set(0, 0, 0); node.updateMatrixWorld(true);
    node.traverse(o => { if (o.isMesh) meshes.push(o); });
    parts.set(name, meshes);
  }
  return parts;
}
// The inventory's tiles as models of their own.
export async function loadPavingPieces(tools) {
  const parts = await loadParts(tools), out = new Map();
  for (const [name, piece] of Object.entries(PAVING)) {
    const g = new THREE.Group();
    for (const [part, t] of describePiece(piece).parts) for (const m of parts.get(part)) {
      const c = new THREE.Mesh(m.geometry, m.material);
      c.rotation.y = t * Math.PI / 2; c.castShadow = c.receiveShadow = true;
      g.add(c);
    }
    out.set(name, g);
  }
  return out;
}

// Height of the stones above the ground at a spot in a tile's own metres, or 0 beside them.
function stoneAt({ sides, corners }, x, y) {
  for (let t = 0; t < 4; t++) {                          // turn the spot so that side t lies at the front
    const [u, v] = [[x, y], [y, -x], [-x, -y], [-y, x]][t];
    if (v < -HALF) return sides[t] === 'gate' && v > -HALF - 0.55 && Math.abs(u) < GATE ? FLOOR : 0;     // the doorstep
    if (Math.abs(u) > HALF) continue;
    if (v < -HALF + KERB && (sides[t] === 'kerb' || (sides[t] === 'gate' && Math.abs(u) > GATE))) return TOP;
    if (corners[t] && v < -HALF + KERB && u < -HALF + KERB) return TOP;
  }
  return Math.abs(x) <= HALF && Math.abs(y) <= HALF ? FLOOR : 0;
}
// Where feet stand: every tile, also the ones placed in the Studio. tiles: { x, y, rot (radians), scale, sides, corners }
export function pavingHeights(tiles) {
  const grid = new Map(), CELL = 4;
  for (const t of tiles) {
    const r = (HALF * 1.42 + 0.6) * (t.scale || 1);
    for (let i = Math.floor((t.x - r) / CELL); i <= Math.floor((t.x + r) / CELL); i++) for (let j = Math.floor((t.y - r) / CELL); j <= Math.floor((t.y + r) / CELL); j++) {
      const k = i + ',' + j;
      if (!grid.has(k)) grid.set(k, []);
      grid.get(k).push(t);
    }
  }
  return (x, y) => {
    let best = 0;
    for (const t of grid.get(Math.floor(x / CELL) + ',' + Math.floor(y / CELL)) || []) {
      const c = Math.cos(t.rot || 0), s = Math.sin(t.rot || 0), k = t.scale || 1, dx = (x - t.x) / k, dy = (y - t.y) / k;
      best = Math.max(best, stoneAt(t, dx * c + dy * s, -dx * s + dy * c) * k);
    }
    return best;
  };
}
// Grass for laid tiles: small clumps in loose groups along the outside of the border, and a few blades where the floor meets it
// and in the joints between two tiles. Never in an opening. Same for everyone. Returns [{ x, y, inside, scale, rot }].
export function verge(tiles) {
  let s = 4711;
  const rand = () => ((s = (s * 16807) % 2147483647) - 1) / 2147483646, out = [];
  for (const t of tiles) t.sides.forEach((side, n) => {
    const put = (u, v, inside, scale) => {                 // u along the side, v outwards from it
      const [x, y] = [[u, -HALF - v], [HALF + v, u], [-u, HALF + v], [-HALF - v, -u]][n];
      out.push({ x: t.x + x, y: t.y + y, inside, scale, rot: rand() * 6.283 });
    };
    if (side === 'path') { if (n < 2 && rand() < 0.7) for (let k = 1 + Math.floor(rand() * 2); k > 0; k--) put((rand() - 0.5) * 2.4, 0, true, 0.28 + rand() * 0.18); return; }
    const gate = side === 'gate', away = () => gate ? (rand() < 0.5 ? -1 : 1) * (GATE + 0.12 + rand() * 0.4) : (rand() - 0.5) * 2.8;
    for (let g = gate ? 2 : 2 + Math.floor(rand() * 2); g > 0; g--) {
      const u = away();
      for (let k = 3 + Math.floor(rand() * 4); k > 0; k--) {
        const w = u + (rand() - 0.5) * 0.7;
        if (!gate || Math.abs(w) > GATE + 0.1) put(w, 0.05 + rand() * rand() * 0.45, false, 0.6 + rand() * rand() * 1.0);
      }
    }
    if (!gate) for (let k = Math.floor(rand() * 3); k > 0; k--) put((rand() - 0.5) * 2.2, -KERB - 0.01, true, 0.3 + rand() * 0.22);
  });
  return out;
}
export const pieceTile = (o) => ({ x: o.x, y: o.y, rot: (o.rot || 0) * Math.PI / 180, scale: o.scale || 1, ...describePiece(PAVING[o.type]) });

// at: the middle of tile [0, 0]. ground(x, y): height of the land.
export async function layPaving({ cells, gates, at, ground, tools }) {
  const parts = await loadParts(tools), bins = new Map(), P = new THREE.Vector3(), N = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0);
  const tiles = layout(cells, gates).map(t => ({ ...t, x: at.x + t.i * TILE, y: at.y + t.j * TILE }));
  for (const tile of tiles) for (const [part, t] of tile.parts) for (const { geometry: g, material } of parts.get(part)) {
    if (!bins.has(material)) bins.set(material, { index: [], count: 0, data: {} });
    const bin = bins.get(material), a = t * Math.PI / 2, n = g.attributes.position.count;
    for (const [name, attr] of Object.entries(g.attributes)) {
      if (name === 'tangent') continue;
      const out = (bin.data[name] ??= { size: attr.itemSize, list: [] }).list;
      for (let i = 0; i < n; i++) {
        if (name === 'position') {
          P.fromBufferAttribute(attr, i).applyAxisAngle(up, a);
          const x = tile.x + P.x, z = P.z - tile.y;
          out.push(x, ground(x, -z) + P.y, z);
        } else if (name === 'normal') { N.fromBufferAttribute(attr, i).applyAxisAngle(up, a); out.push(N.x, N.y, N.z); }
        else for (let k = 0; k < attr.itemSize; k++) out.push(attr.getComponent(i, k));
      }
    }
    for (let i = 0; i < g.index.count; i++) bin.index.push(bin.count + g.index.getX(i));
    bin.count += n;
  }
  const obj = new THREE.Group(); obj.name = 'paving';
  let triangles = 0;
  for (const [material, { index, data }] of bins) {
    const g = new THREE.BufferGeometry();
    for (const [name, { size, list }] of Object.entries(data)) g.setAttribute(name, new THREE.Float32BufferAttribute(list, size));
    g.setIndex(index); triangles += index.length / 3;
    const m = new THREE.Mesh(g, material);
    m.castShadow = material.name === 'kerb'; m.receiveShadow = true;       // the flagstones lie flat: they throw no shadow worth drawing
    obj.add(m);
  }
  return { obj, tiles, triangles };
}
