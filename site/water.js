// Water kit v5: rivers and lakes from tools/water_kit.py, with animated water, swaying reeds,
// bobbing lily pads and fish. Layout coords: x east, y north. Three.js: (x, height, -y).
//   tiles = autotileWater(lakeCorners, riverCells, kit)     lake on grid corners, river on cells
//   W = placeWater(tiles, kit, terrainAt, terrainColourAt)   meshes + physics + fish
//   each frame: W.update(dt, t, focus)                       focus = {x, y} that scares fish
// The terrain must hide itself under water tiles: terrainHole(material, W.cells).
import * as THREE from 'three';

export async function loadWaterKit(url = './assets/water/water_kit.json') {
  try { const r = await fetch(url); return r.ok ? await r.json() : null; } catch { return null; }
}

const DIRS = ['N', 'E', 'S', 'W'], STEP = { N: [0, 1], E: [1, 0], S: [0, -1], W: [-1, 0] };
const turn = (set, k) => new Set([...set].map(d => DIRS[(DIRS.indexOf(d) + 4 - k) % 4]));
const rotMask = (m, k) => { for (let i = 0; i < k; i++) m = ((m << 1) | (m >> 3)) & 15; return m; };   // anticlockwise: SW -> SE
const hashV = (i, j, n) => (((i * 73856093) ^ (j * 19349663)) >>> 0) % n;
const LAKE_KINDS = ['one', 'edge', 'diag', 'three', 'full'];
// canonical exit (downstream) side per river piece
const EXIT = { straight: 'N', end: 'S', tee: 'N', cross: 'N', curve_s: 'W', mouth: 'LAKE' };

// lakeCorners: [[i, j]] wet grid corners (corner (i, j) is the point i*4, j*4)
// riverCells: [[i, j]] river cells (centre i*4+2, j*4+2); the cell where a river meets the lake
// needs two wet corners on one side (it becomes the mouth)
export function autotileWater(lakeCorners, riverCells, kit, terrainAt = null) {
  const T = kit.tile, wet = new Set(lakeCorners.map(([i, j]) => i + ',' + j));
  const river = new Set(riverCells.map(([i, j]) => i + ',' + j));
  const mask = (i, j) => (wet.has(i + ',' + j) ? 1 : 0) | (wet.has((i + 1) + ',' + j) ? 2 : 0) | (wet.has((i + 1) + ',' + (j + 1)) ? 4 : 0) | (wet.has(i + ',' + (j + 1)) ? 8 : 0);
  const cells = new Map();
  for (const [i, j] of lakeCorners) for (const [a, b] of [[i - 1, j - 1], [i, j - 1], [i - 1, j], [i, j]]) cells.set(a + ',' + b, [a, b]);
  for (const [i, j] of riverCells) cells.set(i + ',' + j, [i, j]);
  const out = [];
  for (const [i, j] of cells.values()) {
    const m = mask(i, j), k0 = i + ',' + j;
    let pick = null;
    if (river.has(k0)) {
      const want = new Set(DIRS.filter(d => river.has((i + STEP[d][0]) + ',' + (j + STEP[d][1]))));
      if (m) {                                        // the mouth: two wet corners on one side, the river opposite
        for (let k = 0; k < 4 && !pick; k++) if (rotMask(kit.mouthMask, k) === m) pick = { kind: 'mouth', k };
      } else if (want.size) {
        for (const [kind, conn] of Object.entries(kit.connect)) {
          if (kind === 'mouth') continue;
          for (let k = 0; k < 4 && !pick; k++) {
            const got = turn(new Set(conn), k);
            if (got.size === want.size && [...want].every(d => got.has(d))) pick = { kind, k };
          }
          if (pick) break;
        }
      }
    }
    if (!pick && m) for (const kind of LAKE_KINDS) {
      for (let k = 0; k < 4 && !pick; k++) if (rotMask(kit.lake[kind], k) === m) pick = { kind, k };
      if (pick) break;
    }
    if (!pick) continue;
    out.push({ kind: pick.kind, x: i * T + T / 2, y: j * T + T / 2, rot: pick.k * 90, variant: hashV(i, j, kit.pieces[pick.kind].length), cell: [i, j] });
  }
  // flow: water runs downhill, from the higher end of each river to the lower one
  const tile = new Map(out.map(t => [t.cell.join(','), t]));
  const rv = out.filter(t => t.kind in EXIT);
  const nbrs = t => DIRS.map(d => [d, tile.get((t.cell[0] + STEP[d][0]) + ',' + (t.cell[1] + STEP[d][1]))]).filter(([, n]) => n && n.kind in EXIT);
  const ends = rv.filter(t => nbrs(t).length === 1);
  const seen = new Set();
  for (const s0 of ends) {
    if (seen.has(s0)) continue;
    const comp = [], q = [s0]; seen.add(s0);                 // one connected river
    while (q.length) { const t = q.shift(); comp.push(t); for (const [, n] of nbrs(t)) if (!seen.has(n)) { seen.add(n); q.push(n); } }
    const cends = comp.filter(t => nbrs(t).length === 1);
    const h = t => (terrainAt ? terrainAt(t.x, t.y) : 0);
    const sink = cends.reduce((a, b) => (h(b) < h(a) ? b : a), cends[0]);
    const dist = new Map([[sink, 0]]), q2 = [sink];
    while (q2.length) { const t = q2.shift(); for (const [, n] of nbrs(t)) if (!dist.has(n)) { dist.set(n, dist.get(t) + 1); q2.push(n); } }
    for (const t of comp) {
      const exit = EXIT[t.kind];
      if (t === sink) { t.flip = t.kind === 'end'; continue; }   // the lowest end: water flows into its pool or lake
      if (exit === 'LAKE') { t.flip = true; continue; }          // a lake higher up feeds this river
      const d = [...turn(new Set([exit]), t.rot / 90)][0];
      const n = tile.get((t.cell[0] + STEP[d][0]) + ',' + (t.cell[1] + STEP[d][1]));
      t.flip = !(n && dist.get(n) < dist.get(t));
    }
  }
  return out;
}

// Lakes are flat: cells of each lake (and its mouths), for levelling the terrain under them.
export function lakeBodies(tiles) {
  const lake = tiles.filter(t => LAKE_KINDS.includes(t.kind) || t.kind === 'mouth');
  const by = new Map(lake.map(t => [t.cell.join(','), t])), seen = new Set(), bodies = [];
  for (const t0 of lake) {
    if (seen.has(t0)) continue;
    const body = [], q = [t0]; seen.add(t0);
    while (q.length) {
      const t = q.shift(); body.push(t.cell);
      for (const d of DIRS) { const n = by.get((t.cell[0] + STEP[d][0]) + ',' + (t.cell[1] + STEP[d][1])); if (n && !seen.has(n)) { seen.add(n); q.push(n); } }
    }
    bodies.push(body);
  }
  return bodies;
}

// a bucket grid of triangles for height lookups (layout coords)
function triGrid(cell = 1) {
  const grid = new Map(), tris = [];
  return {
    add(tri) {
      const id = tris.length; tris.push(tri);
      const xs = [tri[0], tri[3], tri[6]], ys = [tri[1], tri[4], tri[7]];
      for (let gi = Math.floor(Math.min(...xs) / cell); gi <= Math.floor(Math.max(...xs) / cell); gi++)
        for (let gj = Math.floor(Math.min(...ys) / cell); gj <= Math.floor(Math.max(...ys) / cell); gj++) {
          const k = gi + ',' + gj; if (!grid.has(k)) grid.set(k, []); grid.get(k).push(id);
        }
    },
    at(x, y) {
      let best = -Infinity;
      for (const id of grid.get(Math.floor(x / cell) + ',' + Math.floor(y / cell)) || []) {
        const [ax, ay, ah, bx, by, bh, cx, cy, ch] = tris[id];
        const v0x = bx - ax, v0y = by - ay, v1x = cx - ax, v1y = cy - ay, v2x = x - ax, v2y = y - ay;
        const den = v0x * v1y - v1x * v0y;
        if (Math.abs(den) < 1e-12) continue;
        const u = (v2x * v1y - v1x * v2y) / den, v = (v0x * v2y - v2x * v0y) / den;
        if (u >= -1e-6 && v >= -1e-6 && u + v <= 1 + 1e-6) best = Math.max(best, ah + u * (bh - ah) + v * (ch - ah));
      }
      return best;
    },
  };
}

// shared time uniform for every water material
const TIME = { value: 0 };

function waterMaterial() {
  const m = new THREE.MeshStandardMaterial({ vertexColors: true, flatShading: true, roughness: 0.16, metalness: 0.02, transparent: true, depthWrite: false });
  m.onBeforeCompile = (sh) => {
    sh.uniforms.uTime = TIME;
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', `#include <common>
        attribute vec2 flow; attribute float edge; attribute float wdepth;
        uniform float uTime; varying vec3 vW; varying vec2 vFlow; varying float vEdge; varying float vDepth;`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>
        float calm = 1.0 - 0.85 * edge;
        float fl = length(flow);
        transformed.y += calm * (0.018 * sin(position.x * 1.9 + uTime * 1.5 + position.z * 0.4)
                              + 0.014 * sin(position.z * 2.4 - uTime * 1.2 + position.x * 0.7)
                              + 0.012 * fl * sin(dot(position.xz, vec2(flow.x, -flow.y)) * 3.5 - uTime * 4.0));
        vW = position; vFlow = flow; vEdge = edge; vDepth = wdepth;`);
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', `#include <common>
        uniform float uTime; varying vec3 vW; varying vec2 vFlow; varying float vEdge; varying float vDepth;`)
      .replace('#include <color_fragment>', `#include <color_fragment>
        vec2 p = vec2(vW.x, -vW.z) - vFlow * uTime * 0.7;
        float n = sin(p.x * 2.6 + sin(p.y * 1.9 + uTime * 0.25)) * sin(p.y * 3.1 + sin(p.x * 1.6 - uTime * 0.2));
        float streak = smoothstep(0.72, 0.95, n) * (0.25 + 0.35 * min(1.0, length(vFlow)));
        float f = vEdge * (0.75 + 0.25 * sin(uTime * 1.8 + vW.x * 3.0 - vW.z * 2.6));
        float foam = smoothstep(0.62, 0.8, f);
        diffuseColor.rgb = mix(diffuseColor.rgb + streak * vec3(0.55, 0.7, 0.68), vec3(0.88, 0.97, 0.95), foam * 0.85);
        diffuseColor.a = max(mix(0.5, 0.86, smoothstep(0.05, 0.45, vDepth)), foam * 0.9);`);
  };
  return m;
}

function swayMaterial() {                    // reeds, weed and tufts move a little (weed with the current)
  const m = new THREE.MeshStandardMaterial({ vertexColors: true, flatShading: true, roughness: 0.85, metalness: 0, side: THREE.DoubleSide });
  m.onBeforeCompile = (sh) => {
    sh.uniforms.uTime = TIME;
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', '#include <common>\nattribute float sway; uniform float uTime;')
      .replace('#include <begin_vertex>', `#include <begin_vertex>
        float ph = position.x * 0.7 + position.z * 0.5;
        transformed.x += sway * 0.05 * sin(uTime * 1.6 + ph) + sway * 0.02 * sin(uTime * 3.7 + ph * 2.0);
        transformed.z += sway * 0.04 * cos(uTime * 1.3 + ph * 1.3);`);
  };
  return m;
}

// The terrain hides itself inside water tiles (the tile brings its own ground). Returns the
// material and a matching shadow material; set mesh.customDepthMaterial = depth.
export function terrainHole(material, cells, tile = 4) {
  if (!cells.length) return { mat: material, depth: null };
  const is = cells.map(c => c[0]), js = cells.map(c => c[1]);
  const i0 = Math.min(...is), j0 = Math.min(...js), w = Math.max(...is) - i0 + 1, h = Math.max(...js) - j0 + 1;
  const data = new Uint8Array(w * h * 4);
  for (const [i, j] of cells) data[((j - j0) * w + (i - i0)) * 4] = 255;
  const tex = new THREE.DataTexture(data, w, h);
  tex.magFilter = tex.minFilter = THREE.NearestFilter;
  tex.needsUpdate = true;
  const uni = { uHole: { value: tex }, uHoleO: { value: new THREE.Vector2(i0, j0) }, uHoleS: { value: new THREE.Vector2(w, h) }, uTile: { value: tile } };
  const patch = (m) => {
    m.onBeforeCompile = (sh) => {
      Object.assign(sh.uniforms, uni);
      sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vHoleW;')
        .replace('#include <begin_vertex>', '#include <begin_vertex>\nvHoleW = (modelMatrix * vec4(transformed, 1.0)).xyz;');
      sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>
        uniform sampler2D uHole; uniform vec2 uHoleO; uniform vec2 uHoleS; uniform float uTile; varying vec3 vHoleW;`)
        .replace('void main() {', `void main() {
          vec2 hc = floor(vec2(vHoleW.x, -vHoleW.z) / uTile) - uHoleO;
          if (hc.x >= 0.0 && hc.y >= 0.0 && hc.x < uHoleS.x && hc.y < uHoleS.y && texture2D(uHole, (hc + 0.5) / uHoleS).r > 0.5) discard;`);
    };
    m.customProgramCacheKey = () => 'terrain-hole';
    return m;
  };
  return { mat: patch(material.clone()), depth: patch(new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking })) };
}

// tiles: [{kind, x, y, rot, variant, flip}]; terrainAt(x, y) = terrain height; terrainColourAt(x, y) = THREE.Color or null
export function placeWater(tiles, kit, terrainAt, terrainColourAt, groundMaterial) {
  const G = { p: [], c: [] }, Wt = { p: [], c: [], e: [], d: [], f: [] }, D = { p: [], c: [], s: [] };
  const groundG = triGrid(), surfG = triGrid(), rocks = [], padList = [], deep = [], cells = [];
  const shallow = kit.colours.shallow.map(v => v / 255), deepC = kit.colours.deep.map(v => v / 255);
  const tc = new THREE.Color();
  for (const t of tiles) {
    const set = kit.pieces[t.kind];
    if (!set) continue;
    const p = set[(t.variant ?? 0) % set.length];
    const a = (t.rot || 0) * Math.PI / 180, ca = Math.cos(a), sa = Math.sin(a), sg = t.flip ? -1 : 1;
    const xf = (lx, ly) => [t.x + lx * ca - ly * sa, t.y + lx * sa + ly * ca];
    for (let i = 0; i < p.size; i++) for (let j = 0; j < p.size; j++)
      cells.push([Math.floor((t.x - p.size * 2) / 4) + i, Math.floor((t.y - p.size * 2) / 4) + j]);
    // ground: the terrain's own colour on dry land, earth and sand on the bank, the bed under water
    for (let i = 0; i < p.g.length; i += 9) {
      const tri = [];
      for (let k = 0; k < 9; k += 3) {
        const vi = (i + k) / 3, [x, y] = xf(p.g[i + k] / 1000, p.g[i + k + 1] / 1000);
        const h = terrainAt(x, y) + p.g[i + k + 2] / 1000 + 0.004;
        G.p.push(x, h, -y);
        const wgt = p.gb[vi] / 255, own = [p.gc[vi * 3] / 255, p.gc[vi * 3 + 1] / 255, p.gc[vi * 3 + 2] / 255];
        const ter = wgt > 0 && terrainColourAt ? terrainColourAt(x, y) : null;
        if (ter) G.c.push(own[0] + (ter.r - own[0]) * wgt, own[1] + (ter.g - own[1]) * wgt, own[2] + (ter.b - own[2]) * wgt);
        else G.c.push(...own);
        tri.push(x, y, h);
      }
      groundG.add(tri);
    }
    for (let i = 0; i < p.w.length; i += 9) {
      const tri = [];
      for (let k = 0; k < 9; k += 3) {
        const vi = (i + k) / 3, [x, y] = xf(p.w[i + k] / 1000, p.w[i + k + 1] / 1000);
        const h = terrainAt(x, y) + p.w[i + k + 2] / 1000;
        Wt.p.push(x, h, -y);
        const dd = p.wd[vi] / 255, mixd = Math.min(1, Math.max(0, (dd - 0.04) / 0.42));
        Wt.c.push(shallow[0] + (deepC[0] - shallow[0]) * mixd, shallow[1] + (deepC[1] - shallow[1]) * mixd, shallow[2] + (deepC[2] - shallow[2]) * mixd);
        Wt.d.push(dd); Wt.e.push(p.we[vi] / 255);
        const fx = p.wf[vi * 2] / 127 * sg, fy = p.wf[vi * 2 + 1] / 127 * sg;
        Wt.f.push(fx * ca - fy * sa, fx * sa + fy * ca);
        tri.push(x, y, h);
      }
      surfG.add(tri);
    }
    for (let i = 0; i < p.d.length; i += 3) {
      const [x, y] = xf(p.d[i] / 1000, p.d[i + 1] / 1000);
      D.p.push(x, terrainAt(x, y) + p.d[i + 2] / 1000, -y);
      D.c.push(p.dc[i] / 255, p.dc[i + 1] / 255, p.dc[i + 2] / 255);
      D.s.push(p.ds[i / 3] / 255);
    }
    for (const [lx, ly, r] of p.rocks) rocks.push([...xf(lx, ly), r]);
    for (const [lx, ly, r, rot, fl] of p.pads) padList.push([...xf(lx, ly), r, rot + a, fl]);
    for (const [lx, ly] of p.deep) deep.push(xf(lx, ly));
  }
  const geo = (P, C, extra = {}) => {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
    g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3));
    for (const [n, [arr, k]] of Object.entries(extra)) g.setAttribute(n, new THREE.Float32BufferAttribute(arr, k));
    g.computeVertexNormals();
    return g;
  };
  const group = new THREE.Group(); group.name = 'water';
  if (G.p.length) { const m = new THREE.Mesh(geo(G.p, G.c), groundMaterial); m.receiveShadow = true; m.castShadow = true; group.add(m); }
  if (D.p.length) { const m = new THREE.Mesh(geo(D.p, D.c, { sway: [D.s, 1] }), swayMaterial()); m.castShadow = true; m.receiveShadow = true; group.add(m); }
  let waterMesh = null;
  if (Wt.p.length) {
    waterMesh = new THREE.Mesh(geo(Wt.p, Wt.c, { flow: [Wt.f, 2], edge: [Wt.e, 1], wdepth: [Wt.d, 1] }), waterMaterial());
    waterMesh.renderOrder = 2; waterMesh.receiveShadow = true;
    group.add(waterMesh);
  }
  const surfaceAt = (x, y) => surfG.at(x, y);
  const groundAt = (x, y) => groundG.at(x, y);
  const cellSet = new Set(cells.map(c => c.join(',')));
  const covers = (x, y) => cellSet.has(Math.floor(x / 4) + ',' + Math.floor(y / 4));
  const depthAt = (x, y) => { const s = surfG.at(x, y); return s === -Infinity ? 0 : Math.max(0, s - groundG.at(x, y)); };

  // ---- lily pads: instanced, gently bobbing and turning
  const lily = kit.lily, pads = [];
  if (padList.length) {
    const pg = geo(lily.pad.map((v, i) => (i % 3 === 1 ? lily.pad[i + 1] : i % 3 === 2 ? -lily.pad[i - 1] : v) / 1000), lily.pc.map(v => v / 255));
    const pm = new THREE.InstancedMesh(pg, new THREE.MeshStandardMaterial({ vertexColors: true, flatShading: true, roughness: 0.6, side: THREE.DoubleSide }), padList.length);
    pm.receiveShadow = true; pm.renderOrder = 3;
    const fl = padList.filter(q => q[4]);
    let fm = null;
    if (fl.length) {
      const fp = lily.flower.map((v, i) => (i % 3 === 1 ? lily.flower[i + 1] : i % 3 === 2 ? -lily.flower[i - 1] : v) / 1000);
      const fc = [];
      for (const c of lily.fc) fc.push(...(c === -2 ? kit.colours.yolk : c === -1 ? kit.colours.pink : [255, 255, 255]).map(v => v / 255));
      fm = new THREE.InstancedMesh(geo(fp, fc), new THREE.MeshStandardMaterial({ vertexColors: true, flatShading: true, roughness: 0.5, side: THREE.DoubleSide }), fl.length);
      fm.castShadow = true;
    }
    let fi = 0;
    padList.forEach(([x, y, r, rot, f], i) => {
      const pad = { x, y, r, rot, ph: (x * 7.3 + y * 3.1) % 6.28, i, base: surfaceAt(x, y) };
      if (f) { pad.fi = fi++; if (fm) fm.setColorAt(pad.fi, new THREE.Color(1, 1, 1).lerp(new THREE.Color(...kit.colours.white.map(v => v / 255)), i % 2)); }
      pads.push(pad);
    });
    group.add(pm); if (fm) group.add(fm);
    pads.mesh = pm; pads.flowers = fm;
  }
  const m4 = new THREE.Matrix4(), q4 = new THREE.Quaternion(), s3 = new THREE.Vector3(), v3 = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0);
  function updatePads(t) {
    if (!pads.mesh) return;
    for (const p of pads) {
      if (p.base === -Infinity) continue;
      q4.setFromAxisAngle(up, p.rot + 0.08 * Math.sin(t * 0.3 + p.ph));
      v3.set(p.x, p.base + 0.012 + 0.01 * Math.sin(t * 1.4 + p.ph), -p.y);
      pads.mesh.setMatrixAt(p.i, m4.compose(v3, q4, s3.set(p.r, p.r, p.r)));
      if (p.fi != null && pads.flowers) pads.flowers.setMatrixAt(p.fi, m4.compose(v3, q4, s3.set(1, 1, 1)));
    }
    pads.mesh.instanceMatrix.needsUpdate = true;
    if (pads.flowers) pads.flowers.instanceMatrix.needsUpdate = true;
  }

  // ---- ripples: flat rings that spread and fade (fish jumps, a fish snapping at the surface)
  const ringG = new THREE.RingGeometry(0.8, 1, 24).rotateX(-Math.PI / 2);
  const ripples = [];
  for (let i = 0; i < 10; i++) {
    const m = new THREE.Mesh(ringG, new THREE.MeshBasicMaterial({ color: 0xf2fffb, transparent: true, opacity: 0, depthWrite: false }));
    m.visible = false; m.renderOrder = 4; group.add(m);
    ripples.push({ m, age: 9 });
  }
  function ripple(x, y, size = 1) {
    const r = ripples.reduce((a, b) => (b.age > a.age ? b : a));
    const h = surfaceAt(x, y);
    if (h === -Infinity) return;
    r.age = 0; r.size = size; r.m.position.set(x, h + 0.025, -y); r.m.visible = true;
  }
  function updateRipples(dt) {
    for (const r of ripples) {
      if (!r.m.visible) continue;
      r.age += dt;
      const k = r.age / 1.4;
      if (k >= 1) { r.m.visible = false; continue; }
      const s = (0.1 + k * 0.55) * r.size;
      r.m.scale.set(s, 1, s);
      r.m.material.opacity = 0.7 * (1 - k);
    }
  }

  // ---- fish: wander between deep spots, rest, dart, flee from people, jump now and then
  const fish = [];
  const models = kit.fish.map(f => {
    const conv = arr => arr.map((v, i) => (i % 3 === 1 ? arr[i + 1] : i % 3 === 2 ? -arr[i - 1] : v) / 1000);
    const tail = conv(f.tail).map((v, i) => (i % 3 === 0 ? v : v));
    return { body: geo(conv(f.body), f.bc.map(v => v / 255)), tail: geo(tail, f.tc.map(v => v / 255)), pivot: f.pivot / 1000 };
  });
  const fishMat = new THREE.MeshStandardMaterial({ vertexColors: true, flatShading: true, roughness: 0.4, side: THREE.DoubleSide });
  const okWater = (x, y) => depthAt(x, y) > 0.2;
  const pathWet = (x0, y0, x1, y1) => { for (let k = 1; k <= 6; k++) if (!okWater(x0 + (x1 - x0) * k / 6, y0 + (y1 - y0) * k / 6)) return false; return true; };
  const nFish = deep.length ? Math.max(2, Math.min(28, Math.round(deep.length / 9))) : 0;
  let seed = 7;
  const rnd = () => ((seed = (seed * 16807) % 2147483647) - 1) / 2147483646;
  for (let i = 0; i < nFish; i++) {
    const [x, y] = deep[Math.floor(rnd() * deep.length)];
    const md = models[i % models.length];
    const obj = new THREE.Group(), body = new THREE.Mesh(md.body, fishMat), tail = new THREE.Mesh(md.tail, fishMat);
    tail.position.x = md.pivot;
    obj.add(body, tail);
    const s = 0.8 + rnd() * 0.6;
    obj.scale.setScalar(s);
    group.add(obj);
    fish.push({ obj, tail, x, y, a: rnd() * 6.28, speed: 0, want: 0, tx: x, ty: y, rest: rnd() * 3, ph: rnd() * 6.28, dart: 0, jump: -1, jumpT: 0, s });
  }
  function pickTarget(f, away = null) {
    for (let k = 0; k < 14; k++) {
      const [x, y] = deep[Math.floor(rnd() * deep.length)];
      const d = Math.hypot(x - f.x, y - f.y);
      if (d < 0.8 || d > (away ? 6 : 4.5)) continue;
      if (away && (x - f.x) * (away[0] - f.x) + (y - f.y) * (away[1] - f.y) > 0) continue;   // flee away from the person
      if (pathWet(f.x, f.y, x, y)) { f.tx = x; f.ty = y; return true; }
    }
    return false;
  }
  let nextJump = 6;
  function updateFish(dt, t, focus) {
    nextJump -= dt;
    for (const f of fish) {
      if (f.jump >= 0) {                                     // in the air: a little arc out of the water and back
        f.jump += dt / 0.8;
        const k = Math.min(1, f.jump);
        f.x = f.jx + (f.jx2 - f.jx) * k; f.y = f.jy + (f.jy2 - f.jy) * k;
        const h0 = surfaceAt(f.x, f.y);
        f.obj.position.set(f.x, (h0 === -Infinity ? f.obj.position.y : h0) + Math.sin(k * Math.PI) * 0.45 * f.s - 0.05, -f.y);
        f.obj.rotation.set(0, f.a, Math.cos(k * Math.PI) * 0.9);
        f.tail.rotation.y = Math.sin(t * 22) * 0.6;
        if (k >= 1) { f.jump = -1; ripple(f.x, f.y, 1.2); f.rest = 0.5; f.obj.rotation.z = 0; }
        continue;
      }
      if (focus && Math.hypot(focus.x - f.x, focus.y - f.y) < 2.6 && f.dart <= 0) {   // someone at the edge: dart away
        if (pickTarget(f, [focus.x, focus.y])) { f.dart = 0.7; f.rest = 0; }
      }
      const d = Math.hypot(f.tx - f.x, f.ty - f.y);
      if (f.rest > 0) { f.rest -= dt; f.want = 0.04; }
      else if (d < 0.25) {
        f.rest = 0.6 + rnd() * 3.5;
        if (rnd() < 0.15) ripple(f.x + Math.cos(f.a) * 0.15, f.y + Math.sin(f.a) * 0.15, 0.5);   // a snap at a fly
        if (!pickTarget(f)) f.rest = 1;
      } else f.want = f.dart > 0 ? 2.4 : 0.45 + 0.35 * Math.sin(t * 0.3 + f.ph) ** 2;
      f.dart -= dt;
      if (nextJump < 0 && f.dart <= 0 && rnd() < 0.08) {    // a jump, if there's open water ahead
        const jx2 = f.x + Math.cos(f.a) * 1.1, jy2 = f.y + Math.sin(f.a) * 1.1;
        if (okWater(jx2, jy2) && depthAt(f.x, f.y) > 0.3) {
          Object.assign(f, { jump: 0, jx: f.x, jy: f.y, jx2, jy2 });
          ripple(f.x, f.y, 0.9); nextJump = 9 + rnd() * 16; continue;
        }
      }
      const want = Math.atan2(f.ty - f.y, f.tx - f.x);
      let da = ((want - f.a + Math.PI * 3) % (Math.PI * 2)) - Math.PI;
      const tr = (f.dart > 0 ? 7 : 2.2) * dt;
      if (f.rest <= 0) f.a += Math.max(-tr, Math.min(tr, da));
      f.speed += (f.want - f.speed) * Math.min(1, dt * (f.dart > 0 ? 8 : 2));
      const nx = f.x + Math.cos(f.a) * f.speed * dt, ny = f.y + Math.sin(f.a) * f.speed * dt;
      if (okWater(nx, ny)) { f.x = nx; f.y = ny; } else { f.speed *= 0.3; pickTarget(f); }
      f.ph += dt * (4 + f.speed * 14);
      const sf = surfaceAt(f.x, f.y), gb = groundAt(f.x, f.y);
      const y = sf === -Infinity ? f.obj.position.y : Math.max(gb + 0.07, sf - Math.min(0.17, (sf - gb) * 0.5));
      f.obj.position.set(f.x, y, -f.y);
      f.obj.rotation.set(0, f.a + Math.sin(f.ph) * 0.06, 0);
      f.tail.rotation.y = Math.sin(f.ph) * (0.35 + Math.min(0.4, f.speed * 0.3));
    }
  }

  function update(dt, t, focus) {
    TIME.value = t;
    updatePads(t);
    updateRipples(dt);
    if (deep.length) updateFish(dt, t, focus);
  }
  updatePads(0);
  return { group, cells, covers, groundAt, surfaceAt, depthAt, rocks, fish, pads, deep, update, ripple, tiles: tiles.length,
    triangles: (G.p.length + Wt.p.length + D.p.length) / 9, waterMesh };
}
