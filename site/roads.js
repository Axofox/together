// Road kit v5: dirt road tiles on a 4 m grid (pieces from tools/road_kit.py).
// placeRoads() drapes the tiles over the terrain, merges them into two meshes and returns
// the physics: at(x, y) = road surface height (feet stand on it) and rocks = blocking circles.
// Layout coords: x east, y north. Three.js: (x, height, -y).
import * as THREE from 'three';

export async function loadRoadKit(url = './assets/roads/road_kit.json') {
  try { const r = await fetch(url); return r.ok ? await r.json() : null; } catch { return null; }
}

const DIRS = ['N', 'E', 'S', 'W'];
// a connector pointing E points N after a quarter turn anticlockwise
const turn = (set, k) => new Set([...set].map(d => DIRS[(DIRS.indexOf(d) + 4 - k) % 4]));

// Grid cells [i, j] (tile centre at i*4+2, j*4+2) -> tiles {kind, x, y, rot, variant}
export function autotile(cells, kit, tile = 4) {
  const has = new Set(cells.map(([i, j]) => i + ',' + j));
  const out = [];
  for (const [i, j] of cells) {
    const want = new Set();
    if (has.has(i + ',' + (j + 1))) want.add('N');
    if (has.has((i + 1) + ',' + j)) want.add('E');
    if (has.has(i + ',' + (j - 1))) want.add('S');
    if (has.has((i - 1) + ',' + j)) want.add('W');
    if (!want.size) continue;
    let pick = null;
    for (const [kind, conn] of Object.entries(kit.connect)) {
      for (let k = 0; k < 4 && !pick; k++) {
        const got = turn(new Set(conn), k);
        if (got.size === want.size && [...want].every(d => got.has(d))) pick = { kind, k };
      }
      if (pick) break;
    }
    if (!pick) continue;
    const n = kit.pieces[pick.kind].length;
    out.push({ kind: pick.kind, x: i * tile + tile / 2, y: j * tile + tile / 2, rot: pick.k * 90, variant: (((i * 73856093) ^ (j * 19349663)) >>> 0) % n });
  }
  return out;
}

// tiles: [{kind, x, y, rot (degrees, anticlockwise), variant}]; terrainAt(x, y) = ground height without roads
export function placeRoads(tiles, kit, terrainAt, material) {
  const sPos = [], sCol = [], dPos = [], dCol = [], rocks = [];
  const cell = 1, grid = new Map(), tris = [];           // physics: road surface triangles, 1 m buckets
  for (const t of tiles) {
    const set = kit.pieces[t.kind];
    if (!set) continue;
    const p = set[(t.variant ?? 0) % set.length];
    const a = (t.rot || 0) * Math.PI / 180, ca = Math.cos(a), sa = Math.sin(a);
    const xf = (lx, ly) => [t.x + lx * ca - ly * sa, t.y + lx * sa + ly * ca];
    const add = (src, col, P, C, phys) => {
      for (let i = 0; i < src.length; i += 9) {
        const tri = [];
        for (let k = 0; k < 9; k += 3) {
          const [x, y] = xf(src[i + k] / 1000, src[i + k + 1] / 1000);
          const h = terrainAt(x, y) + src[i + k + 2] / 1000;
          P.push(x, h, -y);
          C.push(col[i + k] / 255, col[i + k + 1] / 255, col[i + k + 2] / 255);
          tri.push(x, y, h);
        }
        if (phys) {
          const id = tris.length; tris.push(tri);
          const xs = [tri[0], tri[3], tri[6]], ys = [tri[1], tri[4], tri[7]];
          for (let gi = Math.floor(Math.min(...xs) / cell); gi <= Math.floor(Math.max(...xs) / cell); gi++)
            for (let gj = Math.floor(Math.min(...ys) / cell); gj <= Math.floor(Math.max(...ys) / cell); gj++) {
              const key = gi + ',' + gj;
              if (!grid.has(key)) grid.set(key, []);
              grid.get(key).push(id);
            }
        }
      }
    };
    add(p.s, p.sc, sPos, sCol, true);
    add(p.d, p.dc, dPos, dCol, false);
    for (const [lx, ly, r] of p.rocks) rocks.push([...xf(lx / 1000, ly / 1000), r]);
  }
  const mesh = (P, C) => {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
    g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3));
    g.computeVertexNormals();
    const m = new THREE.Mesh(g, material);
    m.receiveShadow = true;
    return m;
  };
  const group = new THREE.Group();
  if (sPos.length) group.add(mesh(sPos, sCol));
  if (dPos.length) { const d = mesh(dPos, dCol); d.castShadow = true; group.add(d); }
  group.name = 'roads';

  // road surface height under (x, y), or -Infinity off the road
  function at(x, y) {
    let best = -Infinity;
    for (const id of grid.get(Math.floor(x / cell) + ',' + Math.floor(y / cell)) || []) {
      const [ax, ay, ah, bx, by, bh, cx, cy, chh] = tris[id];
      const v0x = bx - ax, v0y = by - ay, v1x = cx - ax, v1y = cy - ay, v2x = x - ax, v2y = y - ay;
      const den = v0x * v1y - v1x * v0y;
      if (Math.abs(den) < 1e-12) continue;
      const u = (v2x * v1y - v1x * v2y) / den, v = (v0x * v2y - v2x * v0y) / den;
      if (u >= -1e-6 && v >= -1e-6 && u + v <= 1 + 1e-6) best = Math.max(best, ah + u * (bh - ah) + v * (chh - ah));
    }
    return best;
  }
  return { group, at, rocks, tilesList: tiles, tiles: tiles.length, triangles: (sPos.length + dPos.length) / 9 };
}
