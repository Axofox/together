import {installHud} from './hud.js';
// Together: 3D island preview, built in the browser from island_layout.json.
// Style rules: style/STYLE.md (faceted low poly, per-face colour, one flat material).
// Layout coords: x east, y north (metres). Three.js: X = x, Z = -y, Y up.
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { mergeGeometries, mergeVertices } from 'three/addons/utils/BufferGeometryUtils.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { loadWorld, loadLiveIsland, RULES, HOMES } from './net.js';
import { studioWorld } from './world.js';
import { loadRoadKit, autotile, placeRoads } from './roads.js';
import { loadWaterKit, autotileWater, lakeBodies, placeWater, terrainHole } from './water.js';

const PAL = {
  sea: '#5d86b0', sand: '#d8c48e', sand_wet: '#c4ae78', grass: '#5b8540', grass_light: '#6f9a48',
  meadow: '#86a851', pine: '#3f7a3c', pine_dark: '#2f5f33', leaf: '#a3bb3a', leaf_olive: '#6e8f3a', leaf_sage: '#8fae6f', leaf_gold: '#c2b25a',
  trunk: '#6a4a33', rock: '#aeadab', rock_dark: '#82817f', moss: '#4f7a36',
  hill1: '#7d8a52', hill2: '#9a9378', hill3: '#a9a59a', hill4: '#c9c6bd',
  path: '#c9ad7c', water: '#8fb2d6', plank: '#b88a5a', wood_dark: '#6e4a30', iron: '#55595e',
  cave: '#1e1b1a', flower_pink: '#e39ab8', flower_yellow: '#e8c94a', flower_white: '#efe8da', sky: '#a9bfd3',
};
const C = Object.fromEntries(Object.entries(PAL).map(([k, v]) => [k, new THREE.Color(v)]));

// ---------------------------------------------------------------- helpers
let seed = 1;
const rand = () => ((seed = (seed * 16807) % 2147483647) - 1) / 2147483646;
const rr = (a, b) => a + (b - a) * rand();
// fixed pseudo-random number for a grid point: same every time, so the terrain can be rebuilt identically
const hsh = (i, j, k = 0) => { const v = Math.sin(i * 127.1 + j * 311.7 + k * 74.7 + 0.5) * 43758.5453; return v - Math.floor(v); };

function insidePoly(x, y, poly) {
  let res = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const [xi, yi] = poly[i], [xj, yj] = poly[j];
    if ((yi > y) !== (yj > y) && x < (xj - xi) * (y - yi) / (yj - yi + 1e-9) + xi) res = !res;
  }
  return res;
}
function edgeDist(x, y, poly) {
  let best = 1e9;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const [ax, ay] = poly[j], [bx, by] = poly[i];
    const dx = bx - ax, dy = by - ay;
    const t = Math.max(0, Math.min(1, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy + 1e-9)));
    best = Math.min(best, Math.hypot(x - ax - t * dx, y - ay - t * dy));
  }
  return best;
}
function mountainH(m, x, y) {
  const c = Math.cos(m.rot * Math.PI / 180), s = Math.sin(m.rot * Math.PI / 180);
  const dx = x - m.x, dy = y - m.y;
  const u = (dx * c + dy * s) / m.rx, v = (-dx * s + dy * c) / m.ry;
  const r2 = u * u + v * v;
  const base = Math.max(0, 1 - r2);
  if (!base) return 0;
  const rough = 1 + 0.18 * Math.sin(x * 0.21 + y * 0.17) * Math.sin(y * 0.26 - x * 0.07) + 0.08 * Math.sin(x * 0.6 + y * 0.5);
  return m.height * base ** 1.1 * rough * (0.75 + 0.25 * Math.min(1, base * 3));
}

// Give every triangle of a non-indexed geometry one colour with a little jitter.
function paint(geom, color, jitter = 0.05, topColor = null, topMin = 0.75) {
  const g = geom.index ? geom.toNonIndexed() : geom;
  if (g.attributes.uv) g.deleteAttribute('uv');      // painted parts don't use textures; same attributes everywhere so they merge
  g.computeVertexNormals();
  const n = g.attributes.normal, cols = new Float32Array(g.attributes.position.count * 3);
  const tmp = new THREE.Color();
  for (let i = 0; i < cols.length / 9; i++) {
    const ny = (n.getY(i * 3) + n.getY(i * 3 + 1) + n.getY(i * 3 + 2)) / 3;
    tmp.copy(topColor && ny > topMin ? topColor : color).multiplyScalar(1 + rr(-jitter, jitter));
    for (let k = 0; k < 3; k++) cols.set([tmp.r, tmp.g, tmp.b], i * 9 + k * 3);
  }
  g.setAttribute('color', new THREE.BufferAttribute(cols, 3));
  return g;
}
const at = (g, x, y, z, rx = 0, ry = 0, rz = 0) => {
  g.rotateX(rx); g.rotateZ(rz); g.rotateY(ry); g.translate(x, y, z); return g;
};
const box = (w, h, d) => new THREE.BoxGeometry(w, h, d);

const MAT = new THREE.MeshStandardMaterial({ vertexColors: true, flatShading: true, roughness: 0.85, metalness: 0 });
const MAT2 = MAT.clone();
MAT2.side = THREE.DoubleSide;
// Hand-made surface: soft paint unevenness from world-space value noise (+-10 %).
// Mirrors the Blender material (style/STYLE.md, Colour and texture).
function addSurfaceNoise(mat) {
  mat.onBeforeCompile = (sh) => {
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vWPos;')
      .replace('#include <project_vertex>', `#include <project_vertex>
        vec4 wpn = vec4(transformed, 1.0);
        #ifdef USE_INSTANCING
          wpn = instanceMatrix * wpn;
        #endif
        vWPos = (modelMatrix * wpn).xyz;`);
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', `#include <common>
        varying vec3 vWPos;
        float h3(vec3 p) { p = fract(p * 0.3183099 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
        float vn(vec3 x) {
          vec3 i = floor(x), f = fract(x); f = f * f * (3.0 - 2.0 * f);
          return mix(mix(mix(h3(i), h3(i + vec3(1,0,0)), f.x), mix(h3(i + vec3(0,1,0)), h3(i + vec3(1,1,0)), f.x), f.y),
                     mix(mix(h3(i + vec3(0,0,1)), h3(i + vec3(1,0,1)), f.x), mix(h3(i + vec3(0,1,1)), h3(i + vec3(1,1,1)), f.x), f.y), f.z);
        }`)
      .replace('#include <color_fragment>', `#include <color_fragment>
        float nz = vn(vWPos * 0.35) * 0.55 + vn(vWPos * 1.7) * 0.3 + vn(vWPos * 6.0) * 0.15;
        diffuseColor.rgb *= 0.9 + 0.2 * nz;`);
  };
}
addSurfaceNoise(MAT);
addSurfaceNoise(MAT2);

// See-through: trees, buildings and props between the camera and your villager
// fade out in a soft, dithered circle around the villager, so you're never hidden.
const SEE_U = { uPlayer: { value: new THREE.Vector2(-1e4, -1e4) }, uDepth: { value: 0 }, uRadius: { value: 0 }, uNear: { value: 0 } };
const SEE = MAT.clone();
addSurfaceNoise(SEE);
(function addSeeThrough(mat) {
  const prev = mat.onBeforeCompile;
  mat.onBeforeCompile = (sh, rd) => {
    prev(sh, rd);
    Object.assign(sh.uniforms, SEE_U);
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', `#include <common>
        uniform vec2 uPlayer; uniform float uDepth; uniform float uRadius; uniform float uNear;`)
      .replace('#include <clipping_planes_fragment>', `#include <clipping_planes_fragment>
        float nd = fract(sin(dot(floor(gl_FragCoord.xy * 0.5), vec2(12.9898, 78.233))) * 43758.5453);
        if (uNear > 0.0 && vViewPosition.z < uNear && nd > smoothstep(uNear * 0.45, uNear, vViewPosition.z)) discard;   // right in front of the camera
        if (uRadius > 0.0 && vViewPosition.z < uDepth - 0.9) {
          float dpx = distance(gl_FragCoord.xy, uPlayer);
          if (dpx < uRadius) {
            float edge = smoothstep(uRadius * 0.55, uRadius, dpx);
            float n = fract(sin(dot(floor(gl_FragCoord.xy * 0.5), vec2(12.9898, 78.233))) * 43758.5453);
            if (n > edge) discard;
          }
        }`);
  };
  mat.customProgramCacheKey = () => 'see-through';
})(SEE);

// ---------------------------------------------------------------- scene
const renderer = new THREE.WebGLRenderer({ antialias: true });
const TOUCH = navigator.maxTouchPoints > 1 || matchMedia('(pointer: coarse)').matches;   // phones and iPads (iPad Safari says it's a Mac)
renderer.setPixelRatio(Math.min(devicePixelRatio, TOUCH ? 1.5 : 2));
renderer.setSize(innerWidth, innerHeight);
renderer.toneMapping = THREE.AgXToneMapping;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
// Light moods, same values as tools/lowpoly.py MOODS. sky = horizon, middle, top.
const MOODS = {
  golden: { sky: ['#f6cfae', '#d2b8d0', '#8ea7cc'], key: ['#ffb066', 3.4, 20, 150], fill: ['#8f92f0', 0.7], amb: 0.95, exp: 1.3 },
  day:    { sky: ['#e4e9ec', '#bfd0e2', '#8fb0d4'], key: ['#fff0dc', 2.9, 48, -35], fill: ['#cfdcff', 0.5], amb: 0.95, exp: 1.0 },
  dusk:   { sky: ['#f2ab8c', '#a993c4', '#5b6a9e'], key: ['#ff9a62', 2.4, 8, -60], fill: ['#8c86d6', 0.7], amb: 0.8, exp: 1.15 },
  night:  { sky: ['#7c5aa8', '#4a3d8c', '#262463'], key: ['#b3b0ff', 0.9, 45, 30], fill: ['#7a4fb8', 0.35], amb: 0.65, exp: 1.25 },
};
function skyTexture([h, m, t]) {
  const c = document.createElement('canvas');
  c.width = 4; c.height = 256;
  const g = c.getContext('2d'), gr = g.createLinearGradient(0, 256, 0, 0);
  gr.addColorStop(0, h); gr.addColorStop(0.45, m); gr.addColorStop(1, t);
  g.fillStyle = gr; g.fillRect(0, 0, 4, 256);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}
scene.fog = new THREE.Fog(C.sky, 520, 1300);

const camera = new THREE.PerspectiveCamera(42, innerWidth / innerHeight, 1, 2500);
const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.dampingFactor = 0.12;
controls.minDistance = 4;
controls.maxDistance = 820;
controls.maxPolarAngle = 1.38;
controls.screenSpacePanning = false;
controls.rotateSpeed = 0.75;
controls.zoomSpeed = 1.1;
controls.touches = { ONE: THREE.TOUCH.ROTATE, TWO: THREE.TOUCH.DOLLY_ROTATE };   // one finger turns, pinch zooms and turns

const sun = new THREE.DirectionalLight('#fff0dc', 2.8);
sun.castShadow = true;
sun.shadow.mapSize.setScalar(innerWidth > 900 && !TOUCH ? 4096 : 2048);   // big tablets: still 2048, their GPUs run hot
Object.assign(sun.shadow.camera, { left: -260, right: 260, top: 260, bottom: -260, near: 20, far: 1100 });
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.05;   // small, so shadows start right at the feet (no floating look)
const hemi = new THREE.HemisphereLight('#cfdcff', '#5b8540', 0.75);
const fill = new THREE.DirectionalLight('#cfdcff', 0.5);
scene.add(sun, sun.target, hemi, fill, fill.target);

// Blender sun (elevation, azimuth) -> Three.js direction (x east, y up, z = -north)
function sunDir(elev, azim, d = 420) {
  const e = elev * Math.PI / 180, a = azim * Math.PI / 180;
  return new THREE.Vector3(Math.cos(e) * Math.sin(a), Math.sin(e), Math.cos(e) * Math.cos(a)).multiplyScalar(d);
}
const sunOffset = new THREE.Vector3(0, 300, 0);
let moodName = 'golden';
const moodHooks = [];
function setMood(name) {
  const M = MOODS[name];
  moodName = name;
  if (scene.background && scene.background.isTexture) scene.background.dispose();
  scene.background = skyTexture(M.sky);
  scene.fog.color.set(M.sky[0]);
  sun.color.set(M.key[0]);
  sun.intensity = M.key[1];
  sunOffset.copy(sunDir(Math.max(M.key[2], 14), M.key[3]));  // keep game shadows from getting endless
  sun.position.copy(sunOffset);
  fill.color.set(M.fill[0]);
  fill.intensity = M.fill[1];
  fill.position.copy(sunDir(35, M.key[3] + 170));
  hemi.color.set(M.sky[1]);
  hemi.groundColor.set(name === 'night' ? '#2c3a2a' : '#5b6a3e');
  hemi.intensity = M.amb;
  renderer.toneMappingExposure = M.exp;
  for (const f of moodHooks) f(name);
  if (sea) sea.material.color.copy(C.sea).lerp(new THREE.Color(name === 'night' ? M.sky[2] : '#6fb4c6'), 0.45);
  const btn = document.getElementById('mood');
  if (btn) btn.textContent = { golden: 'Golden', day: 'Day', dusk: 'Dusk', night: 'Night' }[name];
}

const L = await (await fetch('./island_layout.json')).json();
// Island from Tina's Blender (2026-12-20): the terrain mesh and the tree kit come from Blender
// (tools/island_from_blender.py). The village meshes (tavern, huts, props, square, plots, spots)
// are switched off until the new kit arrives; their code stays.
const VILLAGE = false;
// The Blender beach is a wide flat at sea level: the water sits a little lower so the sand stays dry,
// and you can walk anywhere the sand is above the water (waves reach SEA_Y + 0.12).
const SEA_Y = -0.3, SEA_WALK = -0.12;
const TERRAIN = L.terrain ? await (await fetch('./' + L.terrain)).json() : null;
const TREE_KIT = L.treeKit ? await (await fetch('./' + L.treeKit)).json() : null;
// Island Studio: once Tina publishes, the Studio's island is the island (site/STUDIO.md): its terrain with the
// land edits, its trees and its objects. Without a published island the Blender export is drawn as before.
const LIVE = await loadLiveIsland();
const STUDIO = LIVE ? await studioWorld(scene, renderer, L, async p => (await fetch('./' + p)).json()).catch(e => { console.warn('Studio island failed', e); return null; }) : null;
if (STUDIO) {
  STUDIO.land.restore(LIVE.land || {});
  STUDIO.water.visible = false;                                  // the game draws its own sea
  L.trees = LIVE.objects.filter(STUDIO.isTree).map(o => [o.x, o.y, o.type, o.scale, o.rot]);
}
const MESH_GRID = new Map(), MESH_CELL = 4;   // Blender terrain triangles in layout metres, for heights
if (TERRAIN) {
  const V = TERRAIN.verts, T = TERRAIN.tris;
  TERRAIN.tri = [];
  for (let t = 0; t < T.length; t += 3) {
    const p = [T[t], T[t + 1], T[t + 2]].map(i => [V[3 * i] / 100, V[3 * i + 1] / 100, V[3 * i + 2] / 100]);
    const id = TERRAIN.tri.length; TERRAIN.tri.push(p);
    const xs = p.map(q => q[0]), ys = p.map(q => q[1]);
    for (let i = Math.floor(Math.min(...xs) / MESH_CELL); i <= Math.floor(Math.max(...xs) / MESH_CELL); i++)
      for (let j = Math.floor(Math.min(...ys) / MESH_CELL); j <= Math.floor(Math.max(...ys) / MESH_CELL); j++) {
        const k = i + ',' + j; if (!MESH_GRID.has(k)) MESH_GRID.set(k, []); MESH_GRID.get(k).push(id);
      }
  }
}
function meshHeight(x, y) {
  if (STUDIO) return STUDIO.height(x, y);
  for (const id of MESH_GRID.get(Math.floor(x / MESH_CELL) + ',' + Math.floor(y / MESH_CELL)) || []) {
    const [[ax, ay, az], [bx, by, bz], [cx, cy, cz]] = TERRAIN.tri[id];
    const den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy);
    if (Math.abs(den) < 1e-12) continue;
    const u = ((by - cy) * (x - cx) + (cx - bx) * (y - cy)) / den, v = ((cy - ay) * (x - cx) + (ax - cx) * (y - cy)) / den, w = 1 - u - v;
    if (u >= -1e-6 && v >= -1e-6 && w >= -1e-6) return u * az + v * bz + w * cz;
  }
  return -3;                                  // open sea
}
let ROADS = null;                        // road kit tiles: surface height and roadside rocks (site/roads.js)
let WATER = null;                          // water kit: rivers and lakes, their ground, surface and fish (site/water.js)
let LAKES = [];                            // flat lake beds: {cells: Set, level} (the terrain is levelled under each lake)
seed = (L.seed * 9301 + 49297) % 233280 || 1;
document.getElementById('seed').textContent = `island preview · seed ${L.seed}`;

// ---------------------------------------------------------------- height
const coast = L.coast;
const BEACH = L.config.beach;
const nseed = L.seed * 1.7;
const noise = (x, y) => 0.5 * Math.sin(x * 0.047 + nseed) * Math.sin(y * 0.053 - nseed)
  + 0.3 * Math.sin(x * 0.11 + y * 0.09 + nseed * 2) + 0.2 * Math.sin(x * 0.23 - y * 0.19);

let DISTRICT = null;                      // extra flat land off the coast for the housing district (set once the village is placed)
const smooth01 = (t) => { t = Math.max(0, Math.min(1, t)); return t * t * (3 - 2 * t); };
function districtUV(x, y) { const D = DISTRICT, dx = x - D.x, dy = y - D.y; return [dx * D.ux + dy * D.uy, -dx * D.uy + dy * D.ux]; }
function districtXY(u, v) { const D = DISTRICT; return [D.x + u * D.ux - v * D.uy, D.y + u * D.uy + v * D.ux]; }
function landHeight(x, y) {
  const ins = insidePoly(x, y, coast);
  const d = edgeDist(x, y, coast);
  let sd = ins ? d : -d;
  let h;
  if (TERRAIN) return { h: meshHeight(x, y), sd, mh: 0 };
  if (sd >= 0) h =1.0 + 1.6 * Math.min(sd / 45, 1) ** 0.8 + noise(x, y) * 0.9 * Math.min(1, sd / 12);
  else h = Math.max(-3, 1.0 + sd * 0.1);
  for (const [ix, iy, r] of L.islets) {
    const di = Math.hypot(x - ix, y - iy);
    h = Math.max(h, Math.min(2.2, 1.0 + (r - di) * 0.25));
  }
  if (DISTRICT) {                           // a gentle flat plateau with sandy edges, joined to the island
    const [u, v] = districtUV(x, y), e = Math.hypot(u / DISTRICT.a, v / DISTRICT.b);
    if (e < 1.3) {
      const hd = 0.5 + 1.75 * smooth01((1.3 - e) / 0.5) + noise(x, y) * 0.12 * smooth01((1 - e) / 0.3);
      if (hd > h) { h = hd; sd = Math.max(sd, (1.02 - e) * 22); }
    }
  }
  let mh = 0;
  for (const m of L.mountains) mh = Math.max(mh, mountainH(m, x, y));
  return { h: h + mh, sd, mh };
}
// natural ground, cached by point (terrain vertices are shared by neighbouring triangles)
const hcache = new Map();
const naturalAt = (x, y) => {
  const k = `${x.toFixed(2)},${y.toFixed(2)}`;
  let v = hcache.get(k);
  if (!v) { v = landHeight(x, y); hcache.set(k, v); }
  return v;
};

// Building sites, levelled the way it's done for real: a flat pad at the average
// ground height under the building (cut into the uphill side, filled on the
// downhill side), a margin of flat yard around it, then the earth graded back to
// the natural slope over a skirt. The building stands on a stone footing on the pad.
const SITES = [];
function siteToIsland(st, lx, ly) {
  const c = Math.cos(st.yaw), sn = Math.sin(st.yaw);
  return [st.x + lx * c - ly * sn, st.y + lx * sn + ly * c];
}
function islandToSite(st, x, y) {
  const c = Math.cos(st.yaw), sn = Math.sin(st.yaw), dx = x - st.x, dy = y - st.y;
  return [dx * c + dy * sn, -dx * sn + dy * c];
}
function makeSite(name, x, y, yaw, fp, margin, raise, level = null) {
  const st = { name, x, y, yaw, fp, margin, raise, skirt: 6 };
  let sum = 0, n = 0;
  for (let lx = fp[0]; lx <= fp[2] + 1e-6; lx += 0.5) for (let ly = fp[1]; ly <= fp[3] + 1e-6; ly += 0.5) {
    sum += naturalAt(...siteToIsland(st, lx, ly)).h; n++;
  }
  st.level = level ?? sum / n;              // balanced cut and fill (or the square's level, so everything around it is flush)
  SITES.push(st);
  return st;
}
function padAt(x, y, h) {
  let out = h, yard = false;
  for (const st of SITES) {
    const [lx, ly] = islandToSite(st, x, y);
    const ox = Math.max(st.fp[0] - st.margin - lx, 0, lx - st.fp[2] - st.margin);
    const oy = Math.max(st.fp[1] - st.margin - ly, 0, ly - st.fp[3] - st.margin);
    const d = Math.hypot(ox, oy);
    if (d >= st.skirt) continue;
    let t = 1 - d / st.skirt;
    t = t * t * (3 - 2 * t);
    out = out + (st.level - out) * t;
    if (d < 0.8) yard = true;
  }
  return { h: out, yard };
}
function lakeAt(n, x, y) {                 // lakes are flat: the ground is levelled under them and graded back over a skirt
  let out = n;
  for (const lk of LAKES) {
    const ci = Math.floor(x / 4), cj = Math.floor(y / 4);
    let d = 99;
    for (let i = ci - 4; i <= ci + 4; i++) for (let j = cj - 4; j <= cj + 4; j++) {
      if (!lk.cells.has(i + ',' + j)) continue;
      d = Math.min(d, Math.hypot(Math.max(i * 4 - x, 0, x - i * 4 - 4), Math.max(j * 4 - y, 0, y - j * 4 - 4)));
    }
    if (d >= lk.flat + lk.skirt) continue;
    const t = smooth01(1 - (d - lk.flat) / lk.skirt);
    out = { ...out, h: out.h + (lk.level - out.h) * t };
  }
  return out;
}
const heightAt = (x, y) => {
  const n = LAKES.length ? lakeAt(naturalAt(x, y), x, y) : naturalAt(x, y);
  if (!SITES.length) return n;
  const p = padAt(x, y, n.h);
  return p.h === n.h && !p.yard ? n : { ...n, h: p.h, yard: p.yard };
};

// ---------------------------------------------------------------- terrain
function inMeadow(x, y) {
  return L.meadows.some(([mx, my, r, rot]) => {
    const a = -rot * Math.PI / 180, dx = x - mx, dy = y - my;
    const u = dx * Math.cos(a) - dy * Math.sin(a), v = dx * Math.sin(a) + dy * Math.cos(a);
    return (u / r) ** 2 + (v / (r * 0.65)) ** 2 < 1;
  });
}
let terrainMesh = null;
const groundMeshes = () => (STUDIO ? STUDIO.land.tiles : [terrainMesh]);   // what a tap on the ground hits
let TERRAIN_HOLE = { mat: MAT, depth: null };   // the terrain hides itself under water tiles (site/water.js, terrainHole)
// Exact ground: the height of the terrain triangle you actually see, found through
// a 4 m grid of triangles. Everything that stands on the ground uses this.
const TCELL = 4, tgrid = new Map(), tris3 = [], tcol3 = [];
function addTri(a, b, c, col = null) {
  const id = tris3.length;
  tris3.push([a.x, a.y, a.z, b.x, b.y, b.z, c.x, c.y, c.z]);
  tcol3.push(col ? col.clone() : null);
  const x0 = Math.floor(Math.min(a.x, b.x, c.x) / TCELL), x1 = Math.floor(Math.max(a.x, b.x, c.x) / TCELL);
  const y0 = Math.floor(Math.min(-a.z, -b.z, -c.z) / TCELL), y1 = Math.floor(Math.max(-a.z, -b.z, -c.z) / TCELL);
  for (let i = x0; i <= x1; i++) for (let j = y0; j <= y1; j++) {
    const k = i + ',' + j;
    if (!tgrid.has(k)) tgrid.set(k, []);
    tgrid.get(k).push(id);
  }
}
// ground height: the terrain, or the road surface where a road tile lies on it (feet stand on the road)
function groundAt(x, y) {
  if (WATER && WATER.covers(x, y)) { const w = WATER.groundAt(x, y); if (w > -Infinity) return w; }   // a water tile brings its own ground (banks, bed)
  const g = terrainGroundAt(x, y);
  return ROADS ? Math.max(g, ROADS.at(x, y)) : g;
}
function terrainGroundAt(x, y) {
  if (STUDIO) return STUDIO.height(x, y);                         // the Studio terrain is the ground
  const z = -y;
  for (const id of tgrid.get(Math.floor(x / TCELL) + ',' + Math.floor(y / TCELL)) || []) {
    const [ax, ay, az, bx, by, bz, cx, cy, cz] = tris3[id];
    const v0x = bx - ax, v0z = bz - az, v1x = cx - ax, v1z = cz - az, v2x = x - ax, v2z = z - az;
    const den = v0x * v1z - v1x * v0z;
    if (Math.abs(den) < 1e-9) continue;
    const u = (v2x * v1z - v1x * v2z) / den, v = (v0x * v2z - v2x * v0z) / den;
    if (u >= -1e-6 && v >= -1e-6 && u + v <= 1 + 1e-6) return ay + u * (by - ay) + v * (cy - ay);
  }
  return heightAt(x, y).h;
}
function terrainColourAt(x, y) {          // colour of the terrain triangle under (x, y)
  const z = -y;
  for (const id of tgrid.get(Math.floor(x / TCELL) + ',' + Math.floor(y / TCELL)) || []) {
    const [ax, , az, bx, , bz, cx, , cz] = tris3[id];
    const v0x = bx - ax, v0z = bz - az, v1x = cx - ax, v1z = cz - az, v2x = x - ax, v2z = z - az;
    const den = v0x * v1z - v1x * v0z;
    if (Math.abs(den) < 1e-9) continue;
    const u = (v2x * v1z - v1x * v2z) / den, v = (v0x * v2z - v2x * v0z) / den;
    if (u >= -1e-6 && v >= -1e-6 && u + v <= 1 + 1e-6) return tcol3[id];
  }
  return null;
}
// lowest ground under a small round footprint (so nothing hangs over a slope)
function groundUnder(x, y, r) {
  let g = groundAt(x, y);
  if (r > 0.05) for (let k = 0; k < 6; k++) {
    const a = k * Math.PI / 3;
    g = Math.min(g, groundAt(x + Math.cos(a) * r, y + Math.sin(a) * r));
  }
  return g;
}
const DIRT = new THREE.Color('#8f7a55'), DRY_GRASS = new THREE.Color('#a9a862'), LUSH = new THREE.Color('#5f8f3e'), WORN = new THREE.Color('#9c9a63');
function buildTerrain() {
  if (terrainMesh) {                                         // rebuilding after a new building site
    scene.remove(terrainMesh);
    terrainMesh.geometry.dispose();
    tris3.length = 0;
    tcol3.length = 0;
    tgrid.clear();
  }
  if (TERRAIN) return buildMeshTerrain();
  const dx = DISTRICT ? [DISTRICT.x - 55, DISTRICT.x + 55] : [], dy = DISTRICT ? [DISTRICT.y - 55, DISTRICT.y + 55] : [];
  const xs = L.shore.map(p => p[0]).concat(L.islets.map(i => i[0] + i[2] + 15), L.islets.map(i => i[0] - i[2] - 15), dx);
  const ys = L.shore.map(p => p[1]).concat(L.islets.map(i => i[1] + i[2] + 15), L.islets.map(i => i[1] - i[2] - 15), dy);
  const x0 = Math.min(...xs) - 12, x1 = Math.max(...xs) + 12, y0 = Math.min(...ys) - 12, y1 = Math.max(...ys) + 12;
  const step = 3.6;
  const nx = Math.ceil((x1 - x0) / step), ny = Math.ceil((y1 - y0) / step);
  // jittered grid points, fixed per seed
  const P = [];
  for (let j = 0; j <= ny; j++) {
    const row = [];
    for (let i = 0; i <= nx; i++) {
      const edge = i === 0 || j === 0 || i === nx || j === ny;
      const x = x0 + i * step + (edge ? 0 : (hsh(i, j, 1) - 0.5) * 0.64 * step);
      const y = y0 + j * step + (edge ? 0 : (hsh(i, j, 2) - 0.5) * 0.64 * step);
      row.push([x, y, heightAt(x, y)]);
    }
    P.push(row);
  }
  const pos = [], col = [];
  const tmp = new THREE.Color(), a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3();
  const tri = (p, q, r) => {
    if (p[2].h < -0.6 && q[2].h < -0.6 && r[2].h < -0.6) return;
    a.set(p[0], p[2].h, -p[1]); b.set(q[0], q[2].h, -q[1]); c.set(r[0], r[2].h, -r[1]);
    const n = new THREE.Vector3().subVectors(b, a).cross(new THREE.Vector3().subVectors(c, a)).normalize();
    if (n.y < 0) { const t = b.clone(); b.copy(c); c.copy(t); n.negate(); }
    const cx = (p[0] + q[0] + r[0]) / 3, cy = (p[1] + q[1] + r[1]) / 3;
    const h = (p[2].h + q[2].h + r[2].h) / 3, sd = (p[2].sd + q[2].sd + r[2].sd) / 3;
    const mh = (p[2].mh + q[2].mh + r[2].mh) / 3;
    let k;
    if (h < 0.35) k = C.sand_wet;
    else if (sd < 0.8 && mh < 1 && h < 1.45) k = C.sand;
    else if (p[2].yard && q[2].yard && r[2].yard) k = C.path;
    else if (p[2].yard || q[2].yard || r[2].yard) k = WORN;                 // worn grass where a yard meets the meadow
    else if (mh > 1.2) {
      const m = L.mountains.reduce((best, mm) => (mountainH(mm, cx, cy) > mountainH(best, cx, cy) ? mm : best));
      const f = mh / m.height;
      k = n.y < 0.62 ? C.rock_dark : n.y < 0.78 ? C.rock : f > 0.82 ? C.hill4 : f > 0.6 ? C.hill3 : f > 0.38 ? C.hill2 : f > 0.15 ? C.moss : C.grass;
    } else if (inMeadow(cx, cy)) k = C.meadow;
    else {                                                                 // grass with a little life in it: dry patches, bare earth, lush hollows
      const n2 = noise(cx * 0.21 + 17, cy * 0.19 - 9), n3 = hsh(Math.round(cx * 0.7), Math.round(cy * 0.7), 7);
      k = n2 > 0.62 && n3 > 0.55 ? DIRT : n2 > 0.42 ? DRY_GRASS : n2 < -0.55 ? LUSH : noise(cx * 0.6, cy * 0.6) > 0.35 ? C.grass_light : C.grass;
      if (n.y < 0.86 && mh <= 1.2) k = k.clone().lerp(DIRT, 0.35);       // steeper banks show some earth
    }
    tmp.copy(k).multiplyScalar(1 + (hsh(Math.round(cx * 3), Math.round(cy * 3), 3) - 0.5) * 0.1);
    pos.push(a.x, a.y, a.z, b.x, b.y, b.z, c.x, c.y, c.z);
    addTri(a, b, c, tmp);
    for (let i = 0; i < 3; i++) col.push(tmp.r, tmp.g, tmp.b);
  };
  for (let j = 0; j < ny; j++) {
    for (let i = 0; i < nx; i++) {
      const p00 = P[j][i], p10 = P[j][i + 1], p01 = P[j + 1][i], p11 = P[j + 1][i + 1];
      if ((i + j) % 2) { tri(p00, p10, p11); tri(p00, p11, p01); }
      else { tri(p00, p10, p01); tri(p10, p11, p01); }
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.computeVertexNormals();
  const mesh = new THREE.Mesh(g, TERRAIN_HOLE.mat);
  if (TERRAIN_HOLE.depth) mesh.customDepthMaterial = TERRAIN_HOLE.depth;   // no terrain shadow from inside a river
  mesh.receiveShadow = true;
  mesh.castShadow = true;
  scene.add(mesh);
  terrainMesh = mesh;
  return { x0, x1, y0, y1 };
}
// the island exactly as modelled in Blender: its triangles and painted colours (linear rgb per triangle)
function buildMeshTerrain() {
  const pos = [], col = [], a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3();
  const lava = new Set(TERRAIN.lava || []), LAVA = new THREE.Color('#ff7a2a');
  let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
  TERRAIN.tri.forEach(([p, q, r], t) => {
    a.set(p[0], p[2], -p[1]); b.set(q[0], q[2], -q[1]); c.set(r[0], r[2], -r[1]);
    const n = new THREE.Vector3().subVectors(b, a).cross(new THREE.Vector3().subVectors(c, a));
    if (n.y < 0) { const s = b.clone(); b.copy(c); c.copy(s); }
    pos.push(a.x, a.y, a.z, b.x, b.y, b.z, c.x, c.y, c.z);
    const k = lava.has(t) ? LAVA : null, cc = TERRAIN.cols;
    const tc = k || new THREE.Color(cc[3 * t] / 255, cc[3 * t + 1] / 255, cc[3 * t + 2] / 255);
    addTri(a, b, c, tc);
    for (let i = 0; i < 3; i++) col.push(tc.r, tc.g, tc.b);
    for (const v of [p, q, r]) { x0 = Math.min(x0, v[0]); x1 = Math.max(x1, v[0]); y0 = Math.min(y0, v[1]); y1 = Math.max(y1, v[1]); }
  });
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.computeVertexNormals();
  const mesh = new THREE.Mesh(g, TERRAIN_HOLE.mat);
  if (TERRAIN_HOLE.depth) mesh.customDepthMaterial = TERRAIN_HOLE.depth;   // water kit tiles bring their own ground
  mesh.receiveShadow = true; mesh.castShadow = true;
  scene.add(mesh);
  if (STUDIO) mesh.visible = false;                              // the Studio terrain is drawn instead
  terrainMesh = mesh;
  return { x0, x1, y0, y1 };
}

function buildSea(bounds) {
  const w = (bounds.x1 - bounds.x0) + 1400, d = (bounds.y1 - bounds.y0) + 1400;
  const g = new THREE.PlaneGeometry(w, d, 90, 90).toNonIndexed();
  g.rotateX(-Math.PI / 2);
  const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) p.setY(i, Math.sin(p.getX(i) * 0.08) * Math.cos(p.getZ(i) * 0.07) * 0.12);
  g.computeVertexNormals();
  const sea = new THREE.Mesh(g, new THREE.MeshStandardMaterial({
    color: C.sea, flatShading: true, roughness: 0.5, metalness: 0, transparent: true, opacity: 0.9,
  }));
  sea.receiveShadow = true;
  if (TERRAIN) sea.position.y = SEA_Y;
  scene.add(sea);
  return sea;
}

// ---------------------------------------------------------------- ribbons (roads, streams)
function ribbon(pts0, width, color, lift, jitter = 0.04) {
  const pts = [pts0[0]];                     // resample to 1 m so the strip follows every bump
  for (let i = 1; i < pts0.length; i++) {
    const [x0, y0] = pts0[i - 1], [x1, y1] = pts0[i];
    const n = Math.max(1, Math.ceil(Math.hypot(x1 - x0, y1 - y0)));
    for (let k = 1; k <= n; k++) pts.push([x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n]);
  }
  const pos = [], col = [];
  const tmp = new THREE.Color();
  const side = [];
  for (let i = 0; i < pts.length; i++) {
    const [px, py] = pts[Math.max(0, i - 1)], [qx, qy] = pts[Math.min(pts.length - 1, i + 1)];
    let dx = qx - px, dy = qy - py;
    const n = Math.hypot(dx, dy) || 1;
    dx /= n; dy /= n;
    const [x, y] = pts[i];
    const end = Math.min(i, pts.length - 1 - i);                       // edges wander a little, like a trodden path
    const hw = width / 2 * (1 + 0.12 * Math.sin(i * 0.55 + width) + 0.06 * Math.sin(i * 1.7)) * (end < 2 ? 0.92 : 1);
    const l = [x - dy * hw, y + dx * hw], r = [x + dy * hw, y - dx * hw];
    side.push([l, r].map(([sx, sy]) => [sx, Math.max(groundAt(sx, sy), 0.25) + lift, -sy]));
  }
  for (let i = 0; i < side.length - 1; i++) {
    const [a, b] = side[i], [c, d] = side[i + 1];
    for (const t of [[a, c, b], [b, c, d]]) {
      tmp.copy(color).multiplyScalar(1 + rr(-jitter, jitter));
      for (const v of t) { pos.push(...v); col.push(tmp.r, tmp.g, tmp.b); }
    }
  }
  // rounded ends: a soft half-circle instead of a straight cut
  for (const [k, back] of [[0, 1], [side.length - 1, -1]]) {
    if (pts.length < 2) break;
    const [cx, cy] = pts[k], [nx, ny] = pts[k + back];
    const [L0, R0] = side[k], ring = [];
    const lx = L0[0], ly = -L0[2], rx = R0[0], ry = -R0[2];
    const mx = (lx + rx) / 2, my = (ly + ry) / 2, hwE = Math.hypot(lx - rx, ly - ry) / 2;
    const ang = Math.atan2(cy - ny, cx - nx), a0 = Math.atan2(ly - my, lx - mx);
    const turn = Math.cos(a0 - Math.PI / 2 - ang) > Math.cos(a0 + Math.PI / 2 - ang) ? 1 : -1;   // bulge outward, away from the path
    for (let j = 0; j <= 6; j++) {                       // from one edge round the end to the other, joining exactly
      const a = a0 - turn * Math.PI * j / 6, rad = hwE * (j === 0 || j === 6 ? 1 : 0.94 + 0.06 * Math.sin(j * 2.1 + cx));
      const sx = mx + Math.cos(a) * rad, sy = my + Math.sin(a) * rad;
      ring.push(j === 0 ? L0 : j === 6 ? R0 : [sx, Math.max(groundAt(sx, sy), 0.25) + lift, -sy]);
    }
    const c3 = [cx, Math.max(groundAt(cx, cy), 0.25) + lift, -cy];
    for (let j = 0; j < 6; j++) {
      tmp.copy(color).multiplyScalar(1 + rr(-jitter, jitter));
      for (const v of [c3, ring[j], ring[j + 1]]) { pos.push(...v); col.push(tmp.r, tmp.g, tmp.b); }
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.computeVertexNormals();
  const m = new THREE.Mesh(g, MAT2);
  m.receiveShadow = true;
  scene.add(m);
}

// the river: faceted turquoise water, deep in the middle and light at the edges, with crystal facets
const WATER_MAT = new THREE.MeshStandardMaterial({ vertexColors: true, flatShading: true, roughness: 0.22, metalness: 0.05, transparent: true, opacity: 0.9 });
const WATER_EDGE = new THREE.Color('#8fe6d6'), WATER_DEEP = new THREE.Color('#38a9b2');
function river(pts0, width, lift) {
  const pts = [pts0[0]];
  for (let i = 1; i < pts0.length; i++) {
    const [x0, y0] = pts0[i - 1], [x1, y1] = pts0[i];
    const n = Math.max(1, Math.ceil(Math.hypot(x1 - x0, y1 - y0) / 1.4));
    for (let k = 1; k <= n; k++) pts.push([x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n]);
  }
  const S = 4, rows = [];                                 // 4 strips across, so the water breaks into facets
  for (let i = 0; i < pts.length; i++) {
    const [px, py] = pts[Math.max(0, i - 1)], [qx, qy] = pts[Math.min(pts.length - 1, i + 1)];
    let dx = qx - px, dy = qy - py; const n = Math.hypot(dx, dy) || 1; dx /= n; dy /= n;
    const [x, y] = pts[i], hw = width / 2 * (1 + 0.1 * Math.sin(i * 0.8 + x));
    const row = [];
    for (let j = 0; j <= S; j++) {
      const t = j / S - 0.5, edge = j === 0 || j === S;
      const sx = x - dy * hw * 2 * t + (edge ? 0 : rr(-0.25, 0.25)), sy = y + dx * hw * 2 * t + (edge ? 0 : rr(-0.25, 0.25));
      row.push([sx, Math.max(groundAt(sx, sy), 0.25) + lift + (edge ? 0 : rr(-0.05, 0.05)), -sy, Math.abs(t) * 2]);
    }
    rows.push(row);
  }
  const pos = [], col = [], tmp = new THREE.Color();
  for (let i = 0; i < rows.length - 1; i++) for (let j = 0; j < S; j++) {
    const a = rows[i][j], b = rows[i][j + 1], c = rows[i + 1][j], d = rows[i + 1][j + 1];
    for (const tri of [[a, c, b], [b, c, d]]) {
      const e = (tri[0][3] + tri[1][3] + tri[2][3]) / 3;    // 0 in the middle, 1 at the banks
      tmp.copy(WATER_DEEP).lerp(WATER_EDGE, Math.min(1, e * 1.1)).multiplyScalar(1 + rr(-0.09, 0.09));
      for (const v of tri) { pos.push(v[0], v[1], v[2]); col.push(tmp.r, tmp.g, tmp.b); }
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.computeVertexNormals();
  const m = new THREE.Mesh(g, WATER_MAT);
  m.receiveShadow = true;
  m.renderOrder = 1;
  scene.add(m);
}
// round stones resting in the water, and lily pads in the calm bits
function buildRiverBits() {
  const stones = [], pads = [];
  for (const st of L.streams) for (let i = 1; i < st.length; i++) {
    const [x0, y0] = st[i - 1], [x1, y1] = st[i], len = Math.hypot(x1 - x0, y1 - y0);
    for (let d = rr(1, 5); d < len; d += rr(5, 10)) {
      const t = d / len, nx = -(y1 - y0) / len, ny = (x1 - x0) / len, off = rr(-1.2, 1.2);
      const x = x0 + (x1 - x0) * t + nx * off, y = y0 + (y1 - y0) * t + ny * off;
      if ((L.spots || []).filter(sp => sp.kind === 'bridge' || sp.kind === 'fishing spot').some(sp => { const [u, v] = deckUV(sp, x, y); return Math.abs(u) < 7 && Math.abs(v) < 4; })) continue;   // keep the bridge clear
      if (rand() < 0.55) stones.push([x, y]); else if (Math.abs(off) > 0.6) pads.push([x, y]);
    }
  }
  const stoneG = paint(lumpy(new THREE.IcosahedronGeometry(1, 1), 0.08).scale(1, 0.62, 0.9), new THREE.Color('#8f9190'), 0.06, new THREE.Color('#b4b5b0'), 0.5);
  instance(stoneG, stones, ([x, y]) => { const s = rr(0.3, 0.6); return { x, y, scale: [s * rr(1, 1.3), s, s], rotY: rr(0, 6.28), shade: rr(0.9, 1.08), foot: 0.2 }; });
  const padG = mergeGeometries([
    paint(new THREE.CylinderGeometry(0.42, 0.42, 0.03, 9, 1, false, 0.4, Math.PI * 2 - 0.5), new THREE.Color('#6fa53f'), 0.06),
    paint(at(new THREE.IcosahedronGeometry(0.1, 0), 0.1, 0.07, 0.05), new THREE.Color('#f0a7c3'), 0.05)]);
  instance(padG, pads, ([x, y]) => ({ x, y, z: Math.max(groundAt(x, y), 0.25) + 0.13, scale: [rr(0.7, 1.2), 1, rr(0.7, 1.2)], rotY: rr(0, 6.28), shade: 1, foot: 0 }));
}

// ---------------------------------------------------------------- props (instanced)
// Trees are tall next to people and houses (about 8 to 12 m): slim trunks,
// stacked cones for conifers, faceted teardrop crowns for leafy trees.
// storybook trees (style from the tree reference, every shape our own): forked trunks, lumpy clump
// crowns with sunlit tops, white birches, narrow cypresses, firs of many thin star-shaped tiers
const lighten = (c, k) => c.clone().lerp(new THREE.Color('#fff6dc'), k);
const TREE_COL = { oak: new THREE.Color('#7fae4a'), round: new THREE.Color('#94b955'), birch: new THREE.Color('#a9c464'),
  cypress: new THREE.Color('#5f8a45'), fir: new THREE.Color('#5d9a3e'), trunk: new THREE.Color('#9a6b4c'), birchBark: new THREE.Color('#ece6da') };
function lumpy(g, amt) {                      // nudge shared corners so a clump looks hand-made, without cracks
  g.deleteAttribute('normal'); g.deleteAttribute('uv');   // or the corners don't count as shared and faces drift apart
  g = mergeVertices(g, 1e-4);
  const p = g.attributes.position, v = new THREE.Vector3();
  for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); v.multiplyScalar(1 + rr(-amt, amt)); p.setXYZ(i, v.x, v.y, v.z); }
  return g;
}
function limb(x0, y0, z0, x1, y1, z1, r0, r1, col) {   // a tapered branch from one point to another
  const a = new THREE.Vector3(x0, y0, z0), b = new THREE.Vector3(x1, y1, z1), len = a.distanceTo(b);
  const g = new THREE.CylinderGeometry(r1, r0, len, 6);
  g.translate(0, len / 2, 0);
  g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), b.clone().sub(a).normalize()));
  g.translate(x0, y0, z0);
  return paint(g, col, 0.05);
}
function clump(x, y, z, rad, col, sy = 0.9, amt = 0.09) {
  const g = lumpy(new THREE.IcosahedronGeometry(rad, 1), amt);
  g.scale(1, sy, 1);
  return paint(at(g, x, y, z, rr(0, 1), rr(0, 1), 0), col, 0.05, lighten(col, 0.25), 0.4);
}
function oakGeom(col) {                        // forked trunk into three or four clumps
  const T = TREE_COL.trunk, parts = [limb(0, 0, 0, 0.15, 3.2, 0, 0.34, 0.22, T)];
  const tips = [[-1.6, 5.0, 0.4], [1.5, 5.2, -0.3], [0.2, 5.6, 1.3], [0.3, 5.4, -1.4]];
  for (const [x, y, z] of tips) parts.push(limb(0.15, 3.0, 0, x * 0.8, y - 0.6, z * 0.8, 0.16, 0.08, T));
  for (const [x, y, z] of tips) parts.push(clump(x, y + 0.6, z, rr(1.35, 1.7), col));
  parts.push(clump(0.1, 6.6, 0, 1.9, col));
  return mergeGeometries(parts);
}
function roundGeom(col) {                      // one big lumpy crown on a short bent trunk
  const T = TREE_COL.trunk, parts = [limb(0, 0, 0, 0.3, 2.8, 0, 0.3, 0.2, T), limb(0.25, 2.2, 0, -0.9, 3.6, 0.3, 0.12, 0.07, T), limb(0.3, 2.6, 0, 1.2, 3.8, -0.4, 0.12, 0.07, T)];
  parts.push(clump(0.2, 5.2, 0, 2.6, col, 0.82, 0.12));
  parts.push(clump(-1.3, 4.4, 0.6, 1.4, col));
  return mergeGeometries(parts);
}
function birchGeom(col) {                      // white trunk with dark marks, tall oval clumps
  const B = TREE_COL.birchBark, D = new THREE.Color('#3b3634'), parts = [limb(0, 0, 0, 0.1, 5.2, 0, 0.2, 0.12, B)];
  for (let i = 0; i < 7; i++) parts.push(paint(at(box(0.05, 0.07, 0.12 + rr(0, 0.08)), 0.17 - i * 0.004, 0.7 + i * 0.62, rr(-0.06, 0.06), 0, rr(0, 6), 0), D, 0.02));
  parts.push(limb(0.05, 3.4, 0, -0.8, 4.6, 0.2, 0.08, 0.05, B), limb(0.08, 3.8, 0, 0.9, 4.9, -0.2, 0.08, 0.05, B));
  for (const [x, y, z, rad] of [[0.1, 7.2, 0, 1.25], [-0.9, 5.8, 0.3, 1.0], [0.95, 6.0, -0.2, 1.05], [0.1, 5.6, 0.9, 0.95]]) parts.push(clump(x, y, z, rad, col, 1.55));
  return mergeGeometries(parts);
}
function cypressGeom(col) {                    // tall and narrow, a soft flame shape
  const T = TREE_COL.trunk, parts = [limb(0, 0, 0, 0, 1.4, 0, 0.22, 0.16, T)];
  const prof = [[0.001, 1.0], [0.95, 1.5], [1.15, 3.2], [1.0, 5.4], [0.6, 7.4], [0.001, 8.8]].map(([u, v]) => new THREE.Vector2(u, v));
  parts.push(paint(lumpy(new THREE.LatheGeometry(prof, 8), 0.05), col, 0.05, lighten(col, 0.2), 0.45));
  return mergeGeometries(parts);
}
function pineGeom() {                          // fir: many thin tiers with star points that droop a little
  const col = TREE_COL.fir, parts = [limb(0, 0, 0, 0, 2.2, 0, 0.24, 0.16, TREE_COL.trunk)];
  const n = 10;
  for (let i = 0; i < n; i++) {
    const t = i / (n - 1), rad = 2.3 * (1 - t * 0.85), y = 1.4 + t * 7.0;
    const cg = new THREE.ConeGeometry(rad, 0.9, 10, 1); cg.deleteAttribute('normal'); cg.deleteAttribute('uv');
    const g = mergeVertices(cg, 1e-4);
    const p = g.attributes.position;
    for (let j = 0; j < p.count; j++) {
      if (p.getY(j) > 0) continue;                                         // rim: alternate long points and short dips
      const ang = Math.atan2(p.getZ(j), p.getX(j)), k = Math.round(ang / (Math.PI * 2 / 10));
      const f = (k % 2 === 0) ? 1 : 0.72;
      p.setX(j, p.getX(j) * f); p.setZ(j, p.getZ(j) * f); p.setY(j, p.getY(j) - (f === 1 ? 0.12 : 0));
    }
    parts.push(paint(at(g, 0, y, 0, 0, i * 0.37, 0), i < 2 ? col.clone().multiplyScalar(0.88) : col, 0.05, lighten(col, 0.18), 0.5));
  }
  return mergeGeometries(parts);
}
const BLOSSOM = new THREE.Color('#e7a9c2');
function rockGeom() {
  const g = new THREE.IcosahedronGeometry(1, 0).toNonIndexed();
  const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) if (p.getY(i) < -0.3) p.setY(i, -0.3);
  return paint(g, C.rock, 0.07, C.moss, 0.85);
}

const instanced = [];
function instance(geom, items, place, mat = SEE) {
  const mesh = new THREE.InstancedMesh(geom, mat, items.length);
  const tint = new THREE.Color();
  mesh.userData.slots = items.map((it, i) => {
    const { x, y, z = null, scale = [1, 1, 1], rotY = 0, shade = 1, foot = 0.3 } = place(it);
    mesh.setColorAt(i, tint.setScalar(shade));
    return { x, y, z, scale, rotY, foot, hidden: false, item: it };
  });
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  scene.add(mesh);
  instanced.push(mesh);
  settle(mesh);
  return mesh;
}
// (re)place every instance on the ground as it is now; hidden ones shrink to nothing
function settle(mesh, only = null) {
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), s = new THREE.Vector3(), p = new THREE.Vector3();
  const Y = new THREE.Vector3(0, 1, 0);
  mesh.userData.slots.forEach((sl, i) => {
    if (only && !only(sl)) return;
    p.set(sl.x, sl.z ?? groundUnder(sl.x, sl.y, sl.foot * sl.scale[0]) - 0.06, -sl.y);
    q.setFromAxisAngle(Y, sl.rotY);
    s.set(...(sl.hidden ? [1e-4, 1e-4, 1e-4] : sl.scale)).multiplyScalar(sl.grow ?? 1);
    mesh.setMatrixAt(i, m.compose(p, q, s));
  });
  mesh.instanceMatrix.needsUpdate = true;
  mesh.computeBoundingSphere();
}

const treeMeshes = [], treeById = new Map();
function kitTreeGeom(T) {                     // a tree from the Blender kit: triangles in cm, one colour per triangle
  const P = T.pos, pos = new Float32Array(P.length), col = new Float32Array(P.length);
  for (let i = 0; i < P.length; i += 3) { pos[i] = P[i] / 100; pos[i + 1] = P[i + 2] / 100; pos[i + 2] = -P[i + 1] / 100; }
  for (let t = 0; t < P.length / 9; t++) for (let k = 0; k < 3; k++) col.set([T.cols[3 * t] / 255, T.cols[3 * t + 1] / 255, T.cols[3 * t + 2] / 255], 9 * t + 3 * k);
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  g.setAttribute('color', new THREE.BufferAttribute(col, 3));
  g.computeVertexNormals();
  return g;
}
function buildTrees() {
  if (TREE_KIT) {
    const place = ([x, y, , , sc, rot]) => { const s = sc ?? rr(0.9, 1.15); return { x, y, scale: [s, s * (sc ? 1 : rr(0.95, 1.1)), s], rotY: rot != null ? rot * Math.PI / 180 : rr(0, 6.28), shade: sc ? 1 : rr(0.92, 1.06), foot: 0.2 }; };
    for (const [name, T] of Object.entries(TREE_KIT.trees)) {
      const items = L.trees.filter(t => t[2] === name);
      if (items.length) treeMeshes.push(instance(kitTreeGeom(T), items, place));
    }
    for (const mesh of treeMeshes) mesh.userData.slots.forEach((sl, i) => treeById.set(sl.item[3], { mesh, i, sl }));
    return;
  }
  const pines = L.trees.filter(t => t[2] === 'pine');
  const rounds = L.trees.filter(t => t[2] !== 'pine');
  const place = ([x, y]) => {
    const s = rr(0.85, 1.25);
    return { x, y, scale: [s, s * rr(0.95, 1.2), s], rotY: rr(0, 6.28), shade: rr(0.88, 1.1), foot: 0.2 };
  };
  treeMeshes.push(instance(pineGeom(), pines, place));
  const kinds = [() => oakGeom(TREE_COL.oak), () => roundGeom(TREE_COL.round), () => birchGeom(TREE_COL.birch),
    () => cypressGeom(TREE_COL.cypress), () => oakGeom(C.leaf_gold), () => roundGeom(BLOSSOM)];
  const pick = (i) => (i % 13 === 6 ? 5 : i % 9 === 4 ? 4 : [0, 1, 0, 2, 1, 3][i % 6]);   // mostly oaks and round trees, a few birches, cypresses, gold and blossom
  kinds.forEach((make, k) => treeMeshes.push(instance(make(), rounds.filter((_, i) => pick(i) === k), place)));
  for (const mesh of treeMeshes) mesh.userData.slots.forEach((sl, i) => treeById.set(sl.item[3], { mesh, i, sl }));
}

function buildRocks() {
  instance(rockGeom(), L.rocks.filter(r => r[2] < 3), ([x, y, sz]) => {
    const s = 0.6 + sz;
    return { x, y, scale: [s * rr(1, 1.4), s * rr(0.6, 0.9), s], rotY: rr(0, 6.28), shade: rr(0.9, 1.08), foot: 0.8 };
  });
}

const flowerMeshes = [];
const FLOWER_COLS = ['pink', 'yellow', 'white'];
function buildFlowers() {
  const items = [];
  for (const [mx, my, r, rot] of L.meadows) {
    for (let i = 0; i < r * 9; i++) {
      const a = rr(0, 6.28), d = r * Math.sqrt(rand()) * 0.95;
      const u = Math.cos(a) * d, v = Math.sin(a) * d * 0.65, t = -rot * Math.PI / 180;
      items.push([mx + u * Math.cos(t) + v * Math.sin(t), my - u * Math.sin(t) + v * Math.cos(t)]);
    }
  }
  const head = (col) => mergeGeometries([
    paint(at(box(0.06, 0.4, 0.06), 0, 0.2, 0), C.grass),
    paint(at(new THREE.IcosahedronGeometry(0.16, 0), 0, 0.45, 0), col, 0.05),
  ]);
  [C.flower_pink, C.flower_yellow, C.flower_white].forEach((col, k) => {
    const m = instance(head(col), items.filter((_, i) => i % 3 === k), ([x, y]) => ({ x, y, rotY: rr(0, 6), scale: [1, rr(0.8, 1.3), 1], foot: 0 }));
    m.userData.flower = k;
    flowerMeshes.push(m);
  });
}

// ---------------------------------------------------------------- special spots
function group(x, y, rotDeg, zOff = 0, foot = 1.5) {
  const g = new THREE.Group();
  g.position.set(x, groundUnder(x, y, foot) + zOff, -y);
  g.rotation.y = rotDeg * Math.PI / 180;
  scene.add(g);
  return g;
}
function addMesh(g, geom) {
  const m = new THREE.Mesh(geom, MAT);
  m.castShadow = m.receiveShadow = true;
  g.add(m);
  return m;
}
const spotDecks = [];            // invisible floors you can stand on (bridge, fishing platform)
function deck(g, w, d, x, y) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ visible: false }));
  m.position.set(x, y, 0);
  g.add(m);
  g.updateMatrixWorld(true);
  spotDecks.push(m);
}
const fishingSpots = [], fishingGroups = [];
function buildSpots() {
  for (const sp of L.spots || []) {
    if (sp.kind === 'bridge') {
      const a = sp.rot * Math.PI / 180;
      const hs = [-5, 5].map(t => groundAt(sp.x + Math.cos(a) * t, sp.y + Math.sin(a) * t));
      const g = group(sp.x, sp.y, sp.rot);
      g.position.y = Math.max(...hs) + 0.35;
      const parts = [];
      for (let i = -5; i <= 5; i++) parts.push(paint(at(box(0.85, 0.16, 3.2), i * 0.95, 0, 0, 0, 0, Math.sin(i * 1.7) * 0.03), C.plank, 0.08));
      for (const z of [-1.55, 1.55]) {
        parts.push(paint(at(box(10.6, 0.14, 0.14), 0, 0.95, z), C.wood_dark));
        for (const x of [-5, -1.7, 1.7, 5]) parts.push(paint(at(box(0.18, 1.1, 0.18), x, 0.45, z), C.wood_dark));
      }
      for (const x of [-4.2, 4.2]) parts.push(paint(at(box(0.5, 3, 3.4), x, -1.5, 0), C.wood_dark));
      addMesh(g, mergeGeometries(parts));
      deck(g, 10.4, 3.0, 0, 0.08);
    }
    if (sp.kind === 'fishing spot') {
      const a0 = sp.rot * Math.PI / 180;
      fishingSpots.push({ sp, a: a0, stand: [sp.x + Math.cos(a0) * 3.2, sp.y + Math.sin(a0) * 3.2], bob: [sp.x + Math.cos(a0) * 6.6, sp.y + Math.sin(a0) * 6.6] });
      const g = group(sp.x, sp.y, sp.rot, 0.15);
      const parts = [];
      for (let i = 0; i < 6; i++) parts.push(paint(at(box(0.82, 0.14, 3), -0.6 + i * 0.85, 0.35, 0), C.plank, 0.08));
      for (const [x, z] of [[3.6, -1.3], [3.6, 1.3], [0, -1.3], [0, 1.3]]) parts.push(paint(at(box(0.2, 1.6, 0.2), x, -0.3, z), C.wood_dark));
      parts.push(paint(at(box(0.5, 0.45, 0.5), 0.6, 0.65, 0.6), C.wood_dark));            // stool
      parts.push(paint(at(new THREE.CylinderGeometry(0.28, 0.22, 0.45, 7), 1.4, 0.65, -0.8), C.iron)); // bucket
      parts.push(paint(at(box(0.05, 0.05, 3.2), 2.6, 1.3, 0.6, 0, 0.5, 0.55), C.wood_dark)); // fishing rod
      addMesh(g, mergeGeometries(parts));
      g.userData.what = 'fishing';
      g.userData.spot = fishingSpots[fishingSpots.length - 1].stand;
      fishingGroups.push(g);
      deck(g, 5.1, 3.0, 1.52, 0.42);
    }
    if (sp.kind === 'cave') {
      const g = group(sp.x, sp.y, sp.rot, -0.6);
      const parts = [paint(at(box(1.2, 3.6, 4.2), 0.2, 1.6, 0), C.cave, 0.02)];
      for (let i = 0; i < 7; i++) {
        const t = -1.3 + i * (2.6 / 6);
        const r = rr(1.2, 1.9);
        parts.push(paint(at(new THREE.IcosahedronGeometry(r, 0), rr(0.4, 1.2), 1.7 + Math.cos(t) * 2.6, Math.sin(t) * 2.9, rr(0, 3), rr(0, 3), 0),
          C.rock_dark, 0.08, C.moss, 0.8));
      }
      addMesh(g, mergeGeometries(parts));
    }
    if (sp.kind === 'lookout rock') {
      const g = group(sp.x, sp.y, sp.rot, -0.5);
      const parts = [];
      let y = 0, w = 7;
      for (let i = 0; i < 4; i++) {
        const h = rr(1.6, 2.4);
        parts.push(paint(at(box(w, h, w * rr(0.7, 0.95)), rr(-0.4, 0.4), y + h / 2, rr(-0.4, 0.4), rr(-0.05, 0.05), rr(-0.3, 0.3), rr(-0.05, 0.05)),
          C.rock, 0.07, C.grass, 0.85));
        y += h * 0.92;
        w *= 0.78;
      }
      for (let i = 0; i < 5; i++) parts.push(paint(at(box(1.4, 0.35, 1.2), -2.6 + i * 0.5, 0.2 + i * 0.75, 3.2 - i * 0.45), C.rock_dark)); // worn steps
      addMesh(g, mergeGeometries(parts));
    }
  }
}

// ---------------------------------------------------------------- camp spot
// A flat, open spot next to the first road, where players start and the tavern camp stands.
function findCamp() {
  if (L.start) return { x: L.start[0], y: L.start[1], road: [L.start[0] + 10, L.start[1]] };   // where new players arrive
  const road = L.roads[0]?.pts ?? [[0, 0]];
  const [rx, ry] = road[Math.floor(road.length * 0.45)];
  let best = null;
  for (let ring = 0; ring < 12 && !best; ring++) {
    for (let k = 0; k < 16; k++) {
      const a = k / 16 * Math.PI * 2, d = 18 + ring * 4;
      const x = rx + Math.cos(a) * d, y = ry + Math.sin(a) * d;
      const h = heightAt(x, y);
      if (h.sd < 15 || h.mh > 0.5) continue;
      const slope = Math.abs(heightAt(x + 9, y).h - heightAt(x - 9, y).h) + Math.abs(heightAt(x, y + 9).h - heightAt(x, y - 9).h);
      if (slope > 1.4) continue;
      if (L.streams.some(st => st.some(([sx, sy]) => Math.hypot(sx - x, sy - y) < 14))) continue;
      if (L.roads.some(rd => rd.pts.some(([px, py]) => Math.hypot(px - x, py - y) < 16))) continue;
      best = { x, y, road: [rx, ry] };
      break;
    }
  }
  return best ?? { x: rx, y: ry - 10, road: [rx, ry] };
}

// ---------------------------------------------------------------- build
const WORLD = await loadWorld();          // shared state (online) or this browser's solo save
const HUT_FP = [-2.1, -1.8, 2.1, 1.8];
// a home's model and footprint per level (sizes from style/KIT_V5.md); prices and times are HOMES in net.js
const HOME_MODEL = {
  1: { asset: 'hut', fp: HUT_FP },
  2: { asset: 'home_2', fp: [-2.5, -2, 2.5, 2] },
  3: { asset: 'home_3', fp: [-3, -2.5, 3, 2.5] },
};
function homeSite(b) {                    // while the builders work on an upgrade, the old house still stands
  const level = b.level > 1 && b.doneAt > Date.now() ? b.level - 1 : b.level, { asset, fp } = HOME_MODEL[level];
  return Object.assign(makeSite(asset, b.x, b.y, b.yaw, fp, 1.2, 0.02), { id: b.id, homeLevel: level });
}
const CAMP = findCamp();
DISTRICT = !VILLAGE ? null : (() => {     // off the coast nearest the village, pointing out to sea
  let best = coast[0], bd = 1e9;
  for (const p of coast) { const d = Math.hypot(p[0] - CAMP.x, p[1] - CAMP.y); if (d < bd) { bd = d; best = p; } }
  const cx = coast.reduce((a, p) => a + p[0], 0) / coast.length, cy = coast.reduce((a, p) => a + p[1], 0) / coast.length;
  let ux = best[0] - cx, uy = best[1] - cy; const n = Math.hypot(ux, uy); ux /= n; uy /= n;
  return { x: best[0] + ux * 26, y: best[1] + uy * 26, ux, uy, a: 30, b: 38 };
})();
hcache.clear();                           // heights near the coast changed
const STREET = 'Willow Lane';
const PLOTS = [];                         // marked spots where friends build their huts, along the street
if (DISTRICT) for (const v of [-21, -7, 7, 21]) for (const u of [-8.5, 8.5]) {
  const [x, y] = districtXY(u, v), [sx, sy] = districtXY(0, v);
  PLOTS.push({ n: PLOTS.length + 1, x, y, yaw: Math.atan2(sx - x, -(sy - y)) });   // the door faces the street
}
const SQUARE = { site: null };
(function planSites() {
  if (!VILLAGE) return;
  const toRoad = [CAMP.road[0] - CAMP.x, CAMP.road[1] - CAMP.y], dl = Math.hypot(...toRoad);
  const fx = toRoad[0] / dl, fy = toRoad[1] / dl;           // forward: toward the road
  const face = (dx, dy) => Math.atan2(dx, -dy);              // yaw so the door (local -Y) faces (dx, dy)
  // The village square: tavern, storehouse, workshop and a hut all face one levelled square
  // (meet, shop, chat). Positions are in square-local metres (-Y = toward the road); change them here.
  const yaw = face(fx, fy);
  const SQ = { x: CAMP.x + fx * 14, y: CAMP.y + fy * 14, yaw };
  const at = (lx, ly) => siteToIsland(SQ, lx, ly);
  const sq = makeSite('square', SQ.x, SQ.y, yaw, [-9, -9, 9, 9], 1.0, 0.0);
  SITES.pop();                                                         // planned first for its level, added last
  const toCentre = (x, y) => face(SQ.x - x, SQ.y - y);
  const LAYOUT = {
    tavern: [0, 14, [-4.5, -3.5, 4.5, 3.5], 1.6, 0.1],
    hut: [12.5, -12.5, HUT_FP, 1.2, 0.02],
    storehouse: [14, 1, [-2.5, -1.5, 2.5, 1.5], 1.4, 0.0],
    workshop: [-14.5, 1, [-2.8, -2.0, 2.8, 2.0], 1.4, 0.0],
  };
  for (const [name, [lx, ly, fp, margin, raise]] of Object.entries(LAYOUT)) {
    const [x, y] = at(lx, ly);
    makeSite(name, x, y, name === 'tavern' ? yaw : toCentre(x, y), fp, margin, raise, sq.level);
  }
  SITES.push(sq);
  SQUARE.site = sq;
  for (const b of WORLD.buildings) homeSite(b);   // huts players built
})();
// ---------------------------------------------------------------- water (water kit v5, style/STYLE.md, Water)
// Lakes live on grid corners (L.lakeCorners: [i, j], the point i*4, j*4), rivers on cells (L.riverCells: [i, j]);
// explicit tiles can go in L.waterTiles ({kind, x, y, rot, variant, flip}). Each tile brings its own ground with
// the water dug in; the terrain hides itself there. Lakes are levelled flat. Deep water blocks walking.
const WATER_KIT = await loadWaterKit();
const WATER_PLAN = (() => {
  if (!WATER_KIT) return null;
  let corners = L.lakeCorners || [], rivers = L.riverCells || [];
  if (/demo=water/.test(location.search)) { const dm = demoWater(); corners = corners.concat(dm.corners); rivers = rivers.concat(dm.rivers); }
  const tiles = (L.waterTiles || []).concat(corners.length || rivers.length ? autotileWater(corners, rivers, WATER_KIT, (x, y) => naturalAt(x, y).h) : []);
  if (!tiles.length) return null;
  for (const body of lakeBodies(tiles)) {   // balanced cut and fill under each lake
    let sum = 0, n = 0;
    for (const [i, j] of body) for (let u = 0.5; u < 4; u += 1) for (let v = 0.5; v < 4; v += 1) { sum += naturalAt(i * 4 + u, j * 4 + v).h; n++; }
    LAKES.push({ cells: new Set(body.map(c => c.join(','))), level: sum / n, flat: 4, skirt: 8 });
  }
  hcache.clear();
  const cells = [];
  for (const t of tiles) { const sz = WATER_KIT.pieces[t.kind]?.[0].size || 1; for (let i = 0; i < sz; i++) for (let j = 0; j < sz; j++) cells.push([Math.floor((t.x - sz * 2) / 4) + i, Math.floor((t.y - sz * 2) / 4) + j]); }
  TERRAIN_HOLE = terrainHole(MAT, cells);
  const near = (x, y, m) => cells.some(([i, j]) => x > i * 4 - m && x < i * 4 + 4 + m && y > j * 4 - m && y < j * 4 + 4 + m);
  L.trees = L.trees.filter(([x, y]) => !near(x, y, 1.5));            // nothing grows in the water
  L.rocks = L.rocks.filter(([x, y, sz]) => !near(x, y, 1 + Math.min(4.5, sz)));
  return { tiles, near };
})();
function demoWater() {                     // ?demo=water: a small wiggly lake with a river running from it, near the camp
  const corners = [[1, 1], [2, 1], [3, 1], [1, 2], [2, 2], [3, 2], [4, 2], [2, 3], [3, 3], [0, 2]];
  const rivers = [[2, 3], [2, 4], [2, 5], [3, 5], [4, 5], [4, 6], [5, 6], [6, 6], [6, 5], [6, 4], [7, 6], [8, 6]];
  for (let r = 40; r < 140; r += 6) for (let k = 0; k < 16; k++) {
    const a = k / 16 * Math.PI * 2, ci = Math.floor((CAMP.x + Math.cos(a) * r) / 4), cj = Math.floor((CAMP.y + Math.sin(a) * r) / 4);
    let ok = true, lo = 1e9, hi = -1e9;
    for (let x = ci * 4 - 6; x <= ci * 4 + 42 && ok; x += 2) for (let y = cj * 4 - 6; y <= cj * 4 + 34 && ok; y += 2) {
      const n = naturalAt(x, y);
      lo = Math.min(lo, n.h); hi = Math.max(hi, n.h);
      if (n.h < 1.6 || n.mh > 1 || hi - lo > 3) ok = false;
      if (L.roads.some(rd => rd.pts.some(([px, py]) => Math.hypot(px - x, py - y) < 8))) ok = false;
      if (L.streams.some(st => st.some(([px, py]) => Math.hypot(px - x, py - y) < 10))) ok = false;
      if (SITES.some(st => Math.hypot(st.x - x, st.y - y) < 16)) ok = false;
    }
    if (ok) return { corners: corners.map(([i, j]) => [ci + i, cj + j]), rivers: rivers.map(([i, j]) => [ci + i, cj + j]) };
  }
  return { corners: [], rivers: [] };
}
const bounds = buildTerrain();
const sea = buildSea(bounds);
if (WATER_PLAN) {
  WATER = placeWater(WATER_PLAN.tiles, WATER_KIT, terrainGroundAt, terrainColourAt, MAT2);
  scene.add(WATER.group);
}
for (const r of L.roads) ribbon(r.pts, r.width, C.path, 0.07);
for (const s of L.streams) { ribbon(s, 5.2, new THREE.Color('#d9c48f'), 0.05, 0.06); river(s, 3.4, 0.11); }   // sandy banks, then the water
L.trees = L.trees.map((t, i) => [t[0], t[1], t[2], i, t[3], t[4]])   // [x, y, kind, id, Studio scale, Studio turn]           // keep each tree's id (its place in the layout)
  .filter(([x, y]) => !VILLAGE || Math.hypot(x - CAMP.x, y - CAMP.y) > 22);  // a clearing for the village
buildTrees();
buildRiverBits();
buildRocks();
buildFlowers();
buildSpots();
document.getElementById('loading').remove();
const ORDER = ['golden', 'day', 'dusk', 'night'];
const fromHash = location.hash.slice(1);
setMood(MOODS[fromHash] ? fromHash : 'golden');
document.getElementById('mood').addEventListener('click', () => {
  setMood(ORDER[(ORDER.indexOf(moodName) + 1) % ORDER.length]);
});


// ---------------------------------------------------------------- game assets
const loader = new GLTFLoader();
const GLOW = new THREE.MeshStandardMaterial({ vertexColors: true, flatShading: true, roughness: 0.6,
  emissive: new THREE.Color('#ffc46b'), emissiveIntensity: 0.6 });
const glb = {};
// ---- placeholders while the art is rebuilt (3D restart, 2026-12-19) ----
// Buildings and props whose model file is gone are drawn as plain clay blocks with the same
// gameplay data (walls, footprint, door, smoke, size) from assets/placeholders.json, so the game still plays.
let PLACEHOLDERS = null;
async function placeholderData() {
  if (!PLACEHOLDERS) PLACEHOLDERS = fetch('./assets/placeholders.json').then(r => r.ok ? r.json() : { buildings: {}, props: {} }).catch(() => ({ buildings: {}, props: {} }));
  return PLACEHOLDERS;
}
function clayBox(w, h, d, tone = 0.78) {
  const g = new THREE.BoxGeometry(w, h, d).toNonIndexed();
  const c = new Float32Array(g.attributes.position.count * 3).fill(tone);
  for (let i = 0; i < c.length; i += 3) { c[i] = tone; c[i + 1] = tone * 0.97; c[i + 2] = tone * 0.92; }
  g.setAttribute('color', new THREE.BufferAttribute(c, 3));
  const m = new THREE.Mesh(g, SEE); m.castShadow = m.receiveShadow = true; m.name = 'placeholder'; return m;
}
function placeholderModel(kind, name, P) {
  const g = new THREE.Group(), root = new THREE.Group(); g.add(root); root.name = name;
  if (kind === 'buildings') {
    root.userData = { walls: P.walls, footprint: P.footprint, door: P.door, smoke: P.smoke };
    for (const [x1, y1, x2, y2] of JSON.parse(P.walls || '[]')) {   // a clay wall along each wall line, no roof
      const z0 = Math.min(0, P.min[2]), h = (P.wallHeight || 2.6) - z0;          // down into the ground like the old footing
      const L = Math.hypot(x2 - x1, y2 - y1), wall = clayBox(L + 0.3, h, 0.3);
      wall.position.set((x1 + x2) / 2, z0 + h / 2, -(y1 + y2) / 2);
      wall.rotation.y = Math.atan2(y2 - y1, x2 - x1);
      root.add(wall);
    }
  } else {                                                          // a block the size of the old prop
    const [a0, a1, a2] = P.min, [b0, b1, b2] = P.max;
    const box = clayBox(b0 - a0, b2 - a2, b1 - a1, 0.7);
    box.position.set((a0 + b0) / 2, (a2 + b2) / 2, -(a1 + b1) / 2);
    root.add(box);
  }
  return g;
}

async function loadGLB(path) {
  const ph = path.match(/assets\/(buildings|props)\/([\w-]+)\.json$/);
  if (ph && !glb[path]) {
    const data = await placeholderData(), P = data[ph[1]] && data[ph[1]][ph[2]];
    if (P) glb[path] = Promise.resolve(placeholderModel(ph[1], ph[2], P));
  }
  if (!glb[path]) {
    glb[path] = loader.loadAsync(path).then(g => {
      g.scene.traverse(o => {
        if (!o.isMesh) return;
        o.material = /Glow/.test(o.material.name) ? GLOW : (/characters/.test(path) ? MAT : SEE);
        o.castShadow = o.receiveShadow = true;
      });
      return g.scene;
    });
  }
  return (await glb[path]).clone(true);
}

// ground height under a point, from the real terrain triangles (falls back to the formula)
const down = new THREE.Raycaster(), DOWN = new THREE.Vector3(0, -1, 0), tmpV = new THREE.Vector3();
function groundY(x, y) {
  let g = tris3.length ? groundAt(x, y) : heightAt(x, y).h;
  if (floors.length) {                       // inside a building: stand on its floor
    down.set(tmpV.set(x, 200, -y), DOWN);
    const hit = down.intersectObjects(floors, false)[0];
    if (hit) g = Math.max(g, hit.point.y);
  }
  return g;
}

// ---------------------------------------------------------------- obstacles
// Circles that block walking (layout coords). Kept in an 8 m grid for speed.
const CELL = 8, grid = new Map();
const key = (cx, cy) => cx + ',' + cy;
function addObstacle(x, y, r, tag = null) {
  const cx = Math.floor(x / CELL), cy = Math.floor(y / CELL);
  if (!grid.has(key(cx, cy))) grid.set(key(cx, cy), []);
  grid.get(key(cx, cy)).push([x, y, r, tag]);
}
function removeObstacles(test) {          // e.g. trees cleared for a new building
  for (const [k, list] of grid) grid.set(k, list.filter(o => !test(o)));
}
L.trees.forEach(([x, y, , id]) => addObstacle(x, y, 0.8, 'tree:' + id));
if (STUDIO) {                                                     // objects placed in the Studio
  const things = new THREE.Group(), box = new THREE.Box3();
  things.name = 'studio objects';
  let blocking = 0;
  for (const o of LIVE.objects) {
    if (STUDIO.isTree(o)) continue;
    const m = STUDIO.template(o.type).clone();
    if (o.tint) m.traverse(p => { if (p.isMesh) p.material = STUDIO.mat(o.tint); });
    STUDIO.position(m, o);
    m.traverse(p => { if (p.isMesh) p.castShadow = p.receiveShadow = true; });
    things.add(m);
    box.setFromObject(m);
    if (box.max.y - box.min.y < 0.35 || /^(Lily pad|Fish |Pebble)/.test(o.type)) continue;   // low and small things don't block walking
    blocking++;
    for (let x = box.min.x + 0.5; x < box.max.x; x += 1) for (let z = box.min.z + 0.5; z < box.max.z; z += 1) addObstacle(x, -z, 0.6, 'studio');
  }
  scene.add(things);
  console.log('STUDIO ' + JSON.stringify({ trees: L.trees.length, objects: things.children.length, blocking, land: Object.keys(LIVE.land || {}).length }));
}
L.rocks.forEach(([x, y, sz]) => addObstacle(x, y, Math.min(4.5, 0.5 + sz)));
for (const sp of L.spots || []) {
  if (sp.kind === 'lookout rock') addObstacle(sp.x, sp.y, 4.2);
  if (sp.kind === 'cave') addObstacle(sp.x, sp.y, 2.5);
}
const bridges = (L.spots || []).filter(sp => sp.kind === 'bridge');
const platforms = (L.spots || []).filter(sp => sp.kind === 'fishing spot').map(sp => {
  const a = sp.rot * Math.PI / 180;
  return { x: sp.x + Math.cos(a) * 1.5, y: sp.y + Math.sin(a) * 1.5 };
});
const decks = (L.spots || []).filter(sp => sp.kind === 'bridge' || sp.kind === 'fishing spot');
function deckUV(sp, x, y) {
  const a = sp.rot * Math.PI / 180;
  return [(x - sp.x) * Math.cos(a) + (y - sp.y) * Math.sin(a), -(x - sp.x) * Math.sin(a) + (y - sp.y) * Math.cos(a)];
}
function onDeck(x, y) {          // standing on the bridge planks or the fishing platform
  return decks.some(sp => { const [u, v] = deckUV(sp, x, y);
    return sp.kind === 'bridge' ? Math.abs(u) < 5.4 && Math.abs(v) < 1.35 : u > -1.1 && u < 4.3 && Math.abs(v) < 1.4; });
}
function segDist(px, py, ax, ay, bx, by) {
  const vx = bx - ax, vy = by - ay, t = Math.max(0, Math.min(1, ((px - ax) * vx + (py - ay) * vy) / (vx * vx + vy * vy || 1)));
  return Math.hypot(px - ax - vx * t, py - ay - vy * t);
}
function blocked(x, y, fromH, fx = x, fy = y) {
  const h = heightAt(x, y);
  if (STUDIO && STUDIO.land.river.depth(x,y) > .16) return true;
  if (h.h < (TERRAIN ? SEA_WALK : 0.55)) return true;          // sea (on the Blender island: only where the water covers the sand)
  if (h.h - fromH > 0.9) return true;                           // too steep
  if (WATER && WATER.covers(x, y) && WATER.depthAt(x, y) > 0.1) return true;   // the water kit's rivers and lakes
  for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) {
    for (const [ox, oy, r] of grid.get(key(Math.floor(x / CELL) + i, Math.floor(y / CELL) + j)) || []) {
      const dNew = (x - ox) ** 2 + (y - oy) ** 2, rr2 = (r + 0.35) ** 2;
      if (dNew < rr2 && dNew <= (fx - ox) ** 2 + (fy - oy) ** 2) return true;  // stepping out is always allowed
    }
  }
  for (const sp of bridges) {                                    // railings: no climbing over the sides
    const [u, v] = deckUV(sp, x, y);
    if (Math.abs(u) < 5.4 && Math.abs(v) >= 1.35 && Math.abs(v) < 2.0) return true;
  }
  if (!onDeck(x, y)) {                                           // streams: the whole water, not just its points
    for (const st of L.streams) for (let i = 1; i < st.length; i++) {
      const [ax, ay] = st[i - 1], [bx, by] = st[i];
      if (x < Math.min(ax, bx) - 2.5 || x > Math.max(ax, bx) + 2.5 || y < Math.min(ay, by) - 2.5 || y > Math.max(ay, by) + 2.5) continue;
      if (segDist(x, y, ax, ay, bx, by) < 2.0) return true;
    }
  }
  return false;
}


// ---------------------------------------------------------------- roads (road kit v5, style/STYLE.md, Roads)
// Tiles come from the layout (L.roadTiles: {kind, x, y, rot, variant}) or from grid cells (L.roadCells: [i, j],
// autotiled). The road surface is part of the ground (groundAt), roadside boulders block walking.
const ROAD_KIT = await loadRoadKit();
function demoRoadCells() {                 // ?demo=roads: a small test network on a flat, empty spot near the camp
  const shape = [[0, 0], [1, 0], [2, 0], [3, 0], [4, 0], [2, 1], [2, 2], [4, 1]];
  for (let r = 34; r < 120; r += 6) for (let k = 0; k < 16; k++) {
    const a = k / 16 * Math.PI * 2, ci = Math.floor((CAMP.x + Math.cos(a) * r) / 4), cj = Math.floor((CAMP.y + Math.sin(a) * r) / 4);
    let ok = true, lo = 1e9, hi = -1e9;
    for (let x = ci * 4 - 1; x <= ci * 4 + 21 && ok; x += 1) for (let y = cj * 4 - 1; y <= cj * 4 + 13 && ok; y += 1) {
      const h = heightAt(x, y).h;
      lo = Math.min(lo, h); hi = Math.max(hi, h);
      if (blocked(x, y, h) || hi - lo > 2.5) ok = false;
      if (L.roads.some(rd => rd.pts.some(([px, py]) => Math.hypot(px - x, py - y) < 6))) ok = false;
    }
    if (ok) return shape.map(([i, j]) => [ci + i, cj + j]);
  }
  return [];
}
function layRoads() {
  if (!ROAD_KIT) return;
  let tiles = L.roadTiles || [];
  const cells = (L.roadCells || []).concat(/demo=roads/.test(location.search) ? demoRoadCells() : []);
  if (cells.length) tiles = tiles.concat(autotile(cells, ROAD_KIT, ROAD_KIT.tile));
  if (!tiles.length) return;
  const placed = placeRoads(tiles, ROAD_KIT, terrainGroundAt, MAT2);
  scene.add(placed.group);
  for (const [x, y, r] of placed.rocks) addObstacle(x, y, r, 'road-rock');
  ROADS = placed;
}
layRoads();
if (WATER) for (const [x, y, r] of WATER.rocks) addObstacle(x, y, r, 'water-rock');   // bank boulders block walking

// ---------------------------------------------------------------- pathfinding
// Walkable grid (1.5 m squares) over the island, A* search, then string-pulling
// so paths are straight where they can be. Built once after the camp is placed.
const NAV = { size: 1.0 };
function buildNav() {
  const xs = L.coast.map(p => p[0]).concat(DISTRICT ? [DISTRICT.x - 45, DISTRICT.x + 45] : []), ys = L.coast.map(p => p[1]).concat(DISTRICT ? [DISTRICT.y - 45, DISTRICT.y + 45] : []);
  const x0 = Math.min(...xs) - 4, y0 = Math.min(...ys) - 4;
  const w = Math.ceil((Math.max(...xs) + 4 - x0) / NAV.size), h = Math.ceil((Math.max(...ys) + 4 - y0) / NAV.size);
  const walk = new Uint8Array(w * h), height = new Float32Array(w * h);
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
    const x = x0 + (i + 0.5) * NAV.size, y = y0 + (j + 0.5) * NAV.size;
    const hh = heightAt(x, y).h;
    height[j * w + i] = hh;
    walk[j * w + i] = blocked(x, y, hh) ? 0 : 1;
  }
  Object.assign(NAV, { x0, y0, w, h, walk, height });
}
const cellOf = (x, y) => [Math.floor((x - NAV.x0) / NAV.size), Math.floor((y - NAV.y0) / NAV.size)];
const centerOf = (i, j) => [NAV.x0 + (i + 0.5) * NAV.size, NAV.y0 + (j + 0.5) * NAV.size];
const okCell = (i, j) => i >= 0 && j >= 0 && i < NAV.w && j < NAV.h && NAV.walk[j * NAV.w + i] === 1;

function nearestOk(i, j, maxR = 12) {
  if (okCell(i, j)) return [i, j];
  for (let rad = 1; rad <= maxR; rad++) {
    let best = null, bd = 1e9;
    for (let dj = -rad; dj <= rad; dj++) for (let di = -rad; di <= rad; di++) {
      if (Math.max(Math.abs(di), Math.abs(dj)) !== rad || !okCell(i + di, j + dj)) continue;
      const d = di * di + dj * dj;
      if (d < bd) { bd = d; best = [i + di, j + dj]; }
    }
    if (best) return best;
  }
  return null;
}
function lineOk(a, b) {           // can you walk straight from cell a to cell b?
  const n = Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) * 2);
  let ph = NAV.height[a[1] * NAV.w + a[0]];
  for (let k = 1; k <= n; k++) {
    const i = Math.round(a[0] + (b[0] - a[0]) * k / n), j = Math.round(a[1] + (b[1] - a[1]) * k / n);
    if (!okCell(i, j)) return false;
    const hh = NAV.height[j * NAV.w + i];
    if (Math.abs(hh - ph) > 0.9) return false;
    ph = hh;
  }
  return true;
}
function findPath(fx, fy, tx, ty) {
  const s = nearestOk(...cellOf(fx, fy), 3);
  let t = nearestOk(...cellOf(tx, ty));
  if (!t) {                        // tapped the sea or a cliff: walk back along the line to the nearest reachable spot
    const n = Math.ceil(Math.hypot(tx - fx, ty - fy) / NAV.size);
    for (let k = 1; k <= n && !t; k++) {
      t = nearestOk(...cellOf(tx + (fx - tx) * k / n, ty + (fy - ty) * k / n), 2);
    }
  }
  if (!s || !t) return null;
  const W = NAV.w, idx = (i, j) => j * W + i, start = idx(...s), goal = idx(...t);
  const g = new Float32Array(NAV.w * NAV.h).fill(Infinity), came = new Int32Array(NAV.w * NAV.h).fill(-1);
  const heap = [];                 // binary heap of [f, node]
  const push = (f, n) => { heap.push([f, n]); let c = heap.length - 1; while (c > 0) { const p = (c - 1) >> 1; if (heap[p][0] <= heap[c][0]) break; [heap[p], heap[c]] = [heap[c], heap[p]]; c = p; } };
  const pop = () => { const top = heap[0], last = heap.pop(); if (heap.length) { heap[0] = last; let c = 0; for (;;) { const l = 2 * c + 1, r = l + 1; let m = c; if (l < heap.length && heap[l][0] < heap[m][0]) m = l; if (r < heap.length && heap[r][0] < heap[m][0]) m = r; if (m === c) break; [heap[m], heap[c]] = [heap[c], heap[m]]; c = m; } } return top; };
  const hEst = (n) => Math.hypot(n % W - t[0], Math.floor(n / W) - t[1]);
  g[start] = 0; push(hEst(start), start);
  let seen = 0;
  const closed = new Uint8Array(NAV.w * NAV.h);
  while (heap.length && seen++ < 3000000) {
    const [, n] = pop();
    if (closed[n]) continue;                   // an old, worse entry for a spot we've already settled
    closed[n] = 1;
    if (n === goal) break;
    const i = n % W, j = Math.floor(n / W);
    for (const [di, dj] of [[1,0],[-1,0],[0,1],[0,-1],[1,1],[1,-1],[-1,1],[-1,-1]]) {
      const ni = i + di, nj = j + dj;
      if (!okCell(ni, nj)) continue;
      if (di && dj && (!okCell(i + di, j) || !okCell(i, j + dj))) continue;   // no corner cutting
      const m = idx(ni, nj);
      if (Math.abs(NAV.height[m] - NAV.height[n]) > 0.9) continue;            // too steep
      const ng = g[n] + (di && dj ? 1.414 : 1);
      if (!closed[m] && ng < g[m]) { g[m] = ng; came[m] = n; push(ng + hEst(m), m); }
    }
  }
  if (came[goal] === -1 && goal !== start) return null;
  const cells = [];
  for (let n = goal; n !== -1; n = came[n]) { cells.push([n % W, Math.floor(n / W)]); if (n === start) break; }
  cells.reverse();
  const out = [];                  // string pulling: keep only the corners you need
  let a = cells[0];
  for (let k = 1; k < cells.length; k++) {
    if (!lineOk(a, cells[k])) { a = cells[k - 1]; out.push(centerOf(...a)); }
  }
  out.push(goal === idx(...cellOf(tx, ty)) ? [tx, ty] : centerOf(...t));
  return out;
}

// ---------------------------------------------------------------- walkers
const walkers = [];
const BLOB_GEO = new THREE.CircleGeometry(0.42, 16).rotateX(-Math.PI / 2);
const BLOB_MAT = new THREE.MeshBasicMaterial({ color: '#1e1b1a', transparent: true, opacity: 0.28, depthWrite: false,
  polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
class Walker {
  constructor(obj, x, y, speed = 3.2) {
    Object.assign(this, { obj, x, y, speed, target: null, yaw: 0, phase: 0, move: 0, idleT: 0, lean: 0 });
    this.parts = Object.fromEntries(['body', 'head', 'arm_L', 'arm_R', 'leg_L', 'leg_R'].map(n => [n, obj.getObjectByName(n)]));
    this.baseY = Object.fromEntries(Object.entries(this.parts).map(([n, o]) => [n, o ? o.position.y : 0]));
    scene.add(obj);
    walkers.push(this);
    this.place();
  }
  place() {
    const want = groundY(this.x, this.y) - (this.drop || 0) + (this.bounce || 0);
    // feet follow the ground; a step up onto a floor or deck is smoothed instead of popping
    this.yS = this.yS == null || Math.abs(want - this.yS) > 1.5 ? want : this.yS + (want - this.yS) * (want > this.yS ? 0.35 : 0.5);
    this.obj.position.set(this.x, this.yS, -this.y);
    this.obj.rotation.y = this.yaw;
    if (!this.blob) {                            // soft contact shadow, so feet always sit on the ground
      this.blob = new THREE.Mesh(BLOB_GEO, BLOB_MAT);
      this.blob.renderOrder = 1;
      scene.add(this.blob);
    }
    this.blob.position.set(this.x, groundY(this.x, this.y) + 0.04, -this.y);
    this.blob.visible = this.obj.parent === scene;
  }
  stopActing() {
    const P = this.parts;
    this.acting = null; this.drop = 0; this.bounce = 0;
    for (const n of ['arm_L', 'arm_R', 'body', 'head', 'leg_L', 'leg_R']) if (P[n]) { P[n].rotation.z = 0; P[n].rotation.x = 0; }
    if (this.mug) this.mug.visible = false;
  }
  swapModel(obj) {                 // a new villager look, same place, same tags
    const old = this.obj;
    for (const c of [...old.children]) if (c.isSprite || c === this.log) obj.add(c);
    scene.remove(old);
    this.obj = obj;
    this.parts = Object.fromEntries(['body', 'head', 'arm_L', 'arm_R', 'leg_L', 'leg_R'].map(n => [n, obj.getObjectByName(n)]));
    this.baseY = Object.fromEntries(Object.entries(this.parts).map(([n, o]) => [n, o ? o.position.y : 0]));
    this.mug = null;
    scene.add(obj);
    this.place();
  }
  walkTo(x, y, usePath = true) {
    const path = usePath && NAV.walk ? findPath(this.x, this.y, x, y) : null;
    this.path = path && path.length ? path : [[x, y]];
    this.target = this.path.shift();
    return !!path;
  }
  update(dt, steer = null) {
    if (this.remote) return this.remoteUpdate(dt);
    let dx = 0, dy = 0;
    if (steer) { [dx, dy] = steer; }
    else if (this.target) {
      dx = this.target[0] - this.x; dy = this.target[1] - this.y;
      const d = Math.hypot(dx, dy);
      if (d < 0.35) { this.target = this.path?.length ? this.path.shift() : null; dx = dy = 0; }
    }
    const len = Math.hypot(dx, dy);
    let moving = false;
    if (len > 0.001) {
      const base = Math.atan2(dy, dx);
      // the hills: slower uphill, a little faster downhill
      const g0 = groundAt(this.x, this.y), g1 = groundAt(this.x + Math.cos(base) * 0.7, this.y + Math.sin(base) * 0.7);
      const grade = (g1 - g0) / 0.7;
      this.lean += (THREE.MathUtils.clamp(grade * 0.4, -0.14, 0.22) - this.lean) * Math.min(1, dt * 6);
      const hill = THREE.MathUtils.clamp(1 - grade * 0.9, 0.55, 1.18);
      const step = Math.min(this.speed * hill * dt, steer ? Infinity : len);
      const h0 = heightAt(this.x, this.y).h;
      for (const off of [0, 0.5, -0.5, 1.0, -1.0, 1.5, -1.5]) {   // slide around obstacles
        const a = base + off, nx = this.x + Math.cos(a) * step, ny = this.y + Math.sin(a) * step;
        if (!blocked(nx, ny, h0, this.x, this.y)) {
          this.x = nx; this.y = ny; moving = true;
          if (!steer?.[2]) {                                      // keys turn you themselves
            const want = Math.atan2(Math.cos(a), -Math.sin(a));       // yaw so the villager faces where it walks
            let dYaw = want - this.yaw;
            dYaw = Math.atan2(Math.sin(dYaw), Math.cos(dYaw));
            this.yaw += dYaw * Math.min(1, dt * 10);
          }
          break;
        }
      }
      if (!moving) { this.target = null; this.path = []; }        // stuck: give up quietly
    }
    if (moving && this.acting?.loop) this.stopActing();          // walking ends sitting and dancing
    this.move += ((moving ? 1 : 0) - this.move) * Math.min(1, dt * 8);
    this.phase += dt * (moving ? this.speed * 3.1 : 1.6);
    this.animate(dt);
    this.place();
  }
  remoteUpdate(dt) {            // other players: glide toward where the network says they are
    const n = this.net;
    const dx = n.x - this.x, dy = n.y - this.y, d = Math.hypot(dx, dy);
    let moving = false;
    if (d > 12) { this.x = n.x; this.y = n.y; }
    else if (d > 0.05) {
      const step = Math.min(d, Math.max(this.speed, d * 2) * dt);
      this.x += dx / d * step; this.y += dy / d * step; moving = d > 0.25;
      if (moving) { const want = Math.atan2(dx / d, -dy / d); let dY = Math.atan2(Math.sin(want - this.yaw), Math.cos(want - this.yaw)); this.yaw += dY * Math.min(1, dt * 10); }
    }
    if (moving && this.acting?.loop) this.stopActing();
    if (!moving && n.yaw != null) { let dY = Math.atan2(Math.sin(n.yaw - this.yaw), Math.cos(n.yaw - this.yaw)); this.yaw += dY * Math.min(1, dt * 6); }
    // Animate every step, even near a network target. Bridge brief packet
    // gaps without extrapolating position or interrupting a new emote.
    const stepped = d > 0.05 && d <= 12;
    this.strideHold = d > 12 ? 0 : stepped ? 0.12 : Math.max(0, (this.strideHold || 0) - dt);
    const walking = stepped || (this.strideHold > 0 && !this.acting);
    this.move += ((walking ? 1 : 0) - this.move) * Math.min(1, dt * 8);
    this.phase += dt * (walking ? this.speed * 3.1 : 1.6);
    this.animate(dt);
    this.place();
  }
  animate(dt = 0) {
    this.animateBase();
    const P = this.parts;
    if (!this.acting && P.body) P.body.rotation.x = this.lean * this.move;   // lean into the slope
    if (this.carrying && P.arm_R) P.arm_R.rotation.x = -2.5;          // steadying the log on the shoulder
    const a = this.acting;
    if (a) {
      a.t += dt;
      const k = a.t;
      if (a.kind === 'chop' && P.arm_R && P.arm_L) {
        const sw = Math.sin(k * 9);
        P.arm_R.rotation.x = -1.6 + sw * 1.1; P.arm_L.rotation.x = -1.3 + sw * 1.0;
        if (P.body) P.body.rotation.x = 0.12 + sw * 0.08;
      }
      if (a.kind === 'drink' && P.arm_R) {
        P.arm_R.rotation.x = k < 0.5 ? -k * 4.2 : -2.1 + Math.sin(k * 3) * 0.15;
        if (P.head) P.head.rotation.x = k > 0.5 ? -0.25 : 0;
      }
      if (a.kind === 'cheer' && P.arm_R && P.arm_L) {
        P.arm_R.rotation.x = -2.9 + Math.sin(k * 10) * 0.25; P.arm_L.rotation.x = -2.9 - Math.sin(k * 10) * 0.25;
      }
      if (a.kind === 'wave' && P.arm_R) {
        P.arm_R.rotation.x = -2.75; P.arm_R.rotation.z = Math.sin(k * 11) * 0.45;
        if (P.head) P.head.rotation.z = Math.sin(k * 3) * 0.08;
      }
      if (a.kind === 'dance' && P.arm_R && P.arm_L) {
        const b = Math.sin(k * 7);
        P.arm_R.rotation.x = -2.3 + b * 0.7; P.arm_L.rotation.x = -2.3 - b * 0.7;
        P.arm_R.rotation.z = -0.3; P.arm_L.rotation.z = 0.3;
        if (P.body) P.body.rotation.z = Math.sin(k * 3.5) * 0.14;
        if (P.head) P.head.rotation.z = -Math.sin(k * 3.5) * 0.12;
        if (P.leg_L) P.leg_L.rotation.x = Math.max(0, b) * -0.5;
        if (P.leg_R) P.leg_R.rotation.x = Math.max(0, -b) * -0.5;
        this.bounce = Math.abs(Math.sin(k * 7)) * 0.1;
        this.yaw += dt * 1.2;
      }
      if (a.kind === 'sit') {
        const s2 = Math.min(1, k * 3);
        if (P.leg_L) P.leg_L.rotation.x = -1.45 * s2;
        if (P.leg_R) P.leg_R.rotation.x = -1.45 * s2;
        if (P.arm_L) P.arm_L.rotation.x = -0.5 * s2;
        if (P.arm_R) P.arm_R.rotation.x = -0.5 * s2;
        this.drop = 0.36 * s2;
      }
      if (a.kind === 'bow' && P.body) {
        const s2 = Math.sin(Math.min(1, k / a.dur) * Math.PI);
        P.body.rotation.x = 0.6 * s2; if (P.head) P.head.rotation.x = 0.25 * s2;
        if (P.arm_R) P.arm_R.rotation.x = -0.9 * s2;
      }
      if (a.t >= a.dur) {
        this.stopActing();
        a.done?.();
      }
    }
  }
  animateBase() {
    const P = this.parts, m = this.move, s = Math.sin(this.phase);
    if (P.leg_L) P.leg_L.rotation.x = s * 0.7 * m;
    if (P.leg_R) P.leg_R.rotation.x = -s * 0.7 * m;
    if (P.arm_L) P.arm_L.rotation.x = -s * 0.6 * m + (1 - m) * Math.sin(this.phase * 0.7) * 0.04;
    if (P.arm_R) P.arm_R.rotation.x = s * 0.6 * m - (1 - m) * Math.sin(this.phase * 0.7) * 0.04;
    const bob = Math.abs(Math.cos(this.phase)) * 0.06 * m + (1 - m) * Math.sin(this.phase) * 0.008;
    for (const n of ['body', 'head', 'arm_L', 'arm_R']) if (P[n]) P[n].position.y = this.baseY[n] + bob;
    if (P.head) P.head.rotation.z = Math.sin(this.phase * 0.5) * 0.04 * (1 - m);
  }
}

// ---------------------------------------------------------------- village: tavern, hut, props
// Buildings come with game data in their glTF extras: walls (solid segments, door
// gaps left out), footprint and door, all in the building's own metres
// (Blender x, y). These helpers turn building-local points into island points.
const buildings = [];
// chimney smoke: soft, light puffs that rise, drift with the wind, grow and fade
const smokers = [];
const PUFF = new THREE.IcosahedronGeometry(0.42, 1);
function smokeUpdate(dt) {
  const wind = new THREE.Vector3(0.35, 0, -0.12), tmp = new THREE.Vector3();
  for (const s of smokers) {
    if ((s.t -= dt) <= 0) {
      s.t = 0.55 + Math.random() * 0.35;
      let p = s.puffs.find(q => !q.m.visible);
      if (!p && s.puffs.length < 10) {
        const m = new THREE.Mesh(PUFF, new THREE.MeshStandardMaterial({ color: '#f4f0f4', transparent: true, opacity: 0, depthWrite: false, flatShading: true, roughness: 1 }));
        m.renderOrder = 2; scene.add(m); p = { m }; s.puffs.push(p);
      }
      if (p) {
        s.obj.updateMatrixWorld(); tmp.copy(s.at).applyMatrix4(s.obj.matrixWorld);
        Object.assign(p, { age: 0, life: 4.5 + Math.random() * 1.5, spin: (Math.random() - 0.5) * 0.8, seed: Math.random() * 6 });
        p.m.position.copy(tmp); p.m.visible = true; p.m.scale.setScalar(0.35);
      }
    }
    for (const p of s.puffs) if (p.m.visible) {
      p.age += dt;
      const k = p.age / p.life;
      if (k >= 1) { p.m.visible = false; continue; }
      p.m.position.y += dt * (0.75 - k * 0.3);
      p.m.position.addScaledVector(wind, dt * k * 1.4);
      p.m.position.x += Math.sin(p.age * 1.7 + p.seed) * dt * 0.15;
      p.m.rotation.y += p.spin * dt; p.m.rotation.x += p.spin * dt * 0.5;
      p.m.scale.setScalar(0.35 + k * 1.5);
      p.m.material.opacity = Math.min(1, p.age * 2.5) * (1 - k) * 0.38;     // light, see-through smoke
    }
  }
}
const floors = [...spotDecks];     // invisible floor planes: you walk on them, taps hit them
const campLights = [];
function localToIsland(obj, lx, ly) {
  obj.updateMatrixWorld(true);
  const v = obj.localToWorld(new THREE.Vector3(lx, 0, -ly));
  return [v.x, -v.z];
}
function islandToLocal(obj, x, y) {
  const v = obj.worldToLocal(new THREE.Vector3(x, obj.position.y, -y));
  return [v.x, -v.z];
}
// rotation so the building's door (its local -Y) faces a direction on the island
const faceToward = (dx, dy) => Math.atan2(dx, -dy);

async function placeBuilding(st) {
  const asset = st.name, x = st.x, y = st.y, yaw = st.yaw;
  const o = await loadGLB(`./assets/buildings/${asset}.json`);
  let data = {};                                               // the building's data sits on the model's root node, inside the scene group
  o.traverse(n => { if (n.userData && n.userData.walls) data = n.userData; });
  const walls = JSON.parse(data.walls || '[]'), fp = JSON.parse(data.footprint || '[-2,-2,2,2]');
  o.rotation.y = yaw;
  o.userData.placed = asset;
  o.position.set(x, st.level + st.raise, -y);                 // on the levelled pad, a little raised on its footing
  scene.add(o);
  for (const [x1, y1, x2, y2] of walls) {             // walls block, every 0.4 m
    const n = Math.max(1, Math.ceil(Math.hypot(x2 - x1, y2 - y1) / 0.4));
    for (let k = 0; k <= n; k++) {
      const [ix, iy] = localToIsland(o, x1 + (x2 - x1) * k / n, y1 + (y2 - y1) * k / n);
      addObstacle(ix, iy, 0.22, st.id ? 'wall:' + st.id : 'wall');
    }
  }
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(fp[2] - fp[0], fp[3] - fp[1]).rotateX(-Math.PI / 2),
    new THREE.MeshBasicMaterial({ visible: false }));
  floor.position.set((fp[0] + fp[2]) / 2, 0.06, -(fp[1] + fp[3]) / 2);
  o.add(floor);
  floors.push(floor);
  const b = { obj: o, fp, roof: o.getObjectByName('roof'), floorY: o.position.y + 0.06 };
  if (data.smoke) { const [sx, sy, sz] = JSON.parse(data.smoke); smokers.push({ obj: o, at: new THREE.Vector3(sx, sz + 0.15, -sy), t: Math.random(), puffs: [] }); }
  buildings.push(b);
  const lit = campLights.length;
  addGlowLights(o);
  b.lights = campLights.slice(lit);
  return b;
}
async function placeProp(asset, x, y, yaw, onFloorOf = null, blockR = null, atY = null) {
  const o = await loadGLB(`./assets/props/${asset}.json`);
  const box = new THREE.Box3().setFromObject(o);             // measured unrotated, at the origin
  const size = box.getSize(new THREE.Vector3()), mid = box.getCenter(new THREE.Vector3());
  o.rotation.y = yaw;
  o.userData.placed = asset + (onFloorOf ? ' (inside)' : '');
  o.position.set(x, atY ?? (onFloorOf ? onFloorOf.floorY : groundUnder(x, y, Math.min(size.x, size.z) * 0.5) - 0.03), -y);
  scene.add(o);
  const Y = new THREE.Vector3(0, 1, 0);
  const len = Math.max(size.x, size.z), wid = Math.min(size.x, size.z);
  if (blockR == null && len > wid * 1.6) {
    // long things (bar counter, tables) block along their length, as a row of small circles
    const axis = (size.x > size.z ? new THREE.Vector3(1, 0, 0) : new THREE.Vector3(0, 0, 1)).applyAxisAngle(Y, yaw);
    const c = mid.clone().setY(0).applyAxisAngle(Y, yaw).add(o.position);
    const n = Math.ceil(len / wid);
    for (let k = 0; k < n; k++) {
      const p = c.clone().addScaledVector(axis, ((k + 0.5) / n - 0.5) * len);
      addObstacle(p.x, -p.z, wid * 0.5);
    }
  } else {
    const c = mid.clone().setY(0).applyAxisAngle(Y, yaw).add(o.position);
    addObstacle(c.x, -c.z, blockR ?? Math.max(0.4, Math.min(2.2, len * 0.45)));
  }
  addGlowLights(o);
  return o;
}
function addGlowLights(o) {
  o.traverse(m => {
    if (m.isMesh && m.material === GLOW) {
      const p = new THREE.Box3().setFromObject(m).getCenter(new THREE.Vector3());
      const light = new THREE.PointLight('#ffb35c', 0, 14, 1.6);
      light.position.copy(p);
      scene.add(light);
      campLights.push(light);
    }
  });
}

let tavernB = null, hutB = null, barObj = null, storeObj = null;

// South of the landing, across the yard from the existing freight warehouse.
async function buildTimberStore() {
  const x = CAMP.x, y = CAMP.y - 8.5, h = groundAt(x, y);
  const { scene: shop } = await loader.loadAsync('./timber.glb');
  shop.position.set(x, h, -y);
  shop.rotation.y = Math.PI;
  shop.traverse(m => {
    if (!m.isMesh) return;
    m.receiveShadow = m.castShadow = true;
    if (m.material.map) m.material.map.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy());
  });
  shop.userData.what = 'storehouse';
  shop.userData.spot = [x, y + 4.1];
  scene.add(shop);
  storeObj = shop;
  for (let i = -2; i <= 2; i++) {
    for (let j = -1.5; j <= 1.5; j++) addObstacle(x + i, y + j, .66, 'timber');
    if (Math.abs(i) < 2) addObstacle(x + i * .72, y + 2.5, .52, 'timber');
  }
}

function visitStore() {
  const at = storeObj.userData.spot;
  task = { kind: 'storehouse', at, near: .85, look: [storeObj.position.x, -storeObj.position.z] };
  player.walkTo(...at);
}

let delivering = false, drop = null;
const coinShape = new THREE.CylinderGeometry(.115, .115, .035, 16);
const coinMetal = new THREE.MeshStandardMaterial({ color: 0xffc344, metalness: .36, roughness: .32, emissive: 0x693500 });
function startDrop(origin) {
  const bed = storeObj.localToWorld(new THREE.Vector3(0, .72 + .13, 2.45));
  const log = LOG.clone();
  log.castShadow = true;
  log.position.copy(origin);
  log.rotation.y = Math.PI / 2;
  scene.add(log);
  // Solve the launch speed for contact with the tray at t = 0.62 seconds.
  const flight = .62, gravity = 9.81;
  const vy = (bed.y - origin.y) / flight + gravity * flight / 2;
  drop = { log, bed, origin, vy, gravity, flight, age: 0, coins: [] };
}
function updateDrop(dt) {
  const d = drop;
  if (!d) return;
  const { log, bed, origin, flight, gravity, coins } = d;
  d.age += dt;
  const t = Math.min(flight, d.age);
  if (d.age <= flight) {
    log.position.lerpVectors(origin, bed, t / flight);
    log.position.y = origin.y + d.vy * t - gravity * t * t / 2;
    log.rotation.x = Math.PI * 2 * t / flight;
    return;
  }
  if (!coins.length) {
    log.position.copy(bed);
    for (let i = 0; i < RULES.pay; i++) {
      const coin = new THREE.Mesh(coinShape, coinMetal);
      scene.add(coin);
      coins.push(coin);
    }
  }
  // Inelastic rebounds against the top of the receiving bed.
  let elapsed = d.age - flight, speed = (gravity * flight - d.vy) * .32;
  while (speed > .1 && elapsed > 2 * speed / gravity) {
    elapsed -= 2 * speed / gravity;
    speed *= .32;
  }
  log.position.y = bed.y + (speed > .1 ? speed * elapsed - gravity * elapsed ** 2 / 2 : 0);
  log.rotation.x = 0;
  log.scale.setScalar(THREE.MathUtils.clamp((1.8 - d.age) * 3, 0, 1));
  coins.forEach((coin, i) => {
    const u = Math.max(0, d.age - flight - i * .065);
    coin.position.copy(bed);
    coin.position.x += (i - (coins.length - 1) / 2) * u * .64;
    coin.position.y += .25 + 4.6 * u - gravity * u * u / 2;
    coin.rotation.set(Math.PI / 2, u * 9, 0, 'YXZ');
    coin.scale.setScalar(THREE.MathUtils.clamp((.88 - u) * 5, 0, 1));
  });
  if (d.age >= 1.85) {
    scene.remove(log, ...coins);
    drop = null;
  }
}

async function buildCamp() {
  if (!VILLAGE) {
    await Promise.all([buildTimberStore(), buildForge().catch(error => {
      console.error('Workshop could not load', error);
      toast('Workshop unavailable. Reload to try again.');
    })]);
    return;
  }
  const [tSite, hSite] = SITES;
  const yaw = tSite.yaw;
  tavernB = await placeBuilding(tSite);
  const T = tavernB.obj, at = (lx, ly) => localToIsland(T, lx, ly);
  // inside the tavern (tavern-local metres, door at -Y)
  for (const [asset, lx, ly, rot, r] of [
    ['bar_counter', -1.5, 2.4, 0, null], ['tavern_table', 1.6, -0.6, 0, null], ['tavern_table', -2.6, 0.2, 0, null],
    ['hearth', 3.95, 0.6, -90, 1.0], ['barrel', -3.9, 2.8, 0, 0.45], ['barrel', -3.3, 2.9, 0, 0.45],
  ]) {
    const o = await placeProp(asset, ...at(lx, ly), yaw + rot * Math.PI / 180, tavernB, r);
    if (asset === 'bar_counter') { barObj = o; o.userData.spot = at(-1.5, 1.3); o.userData.what = 'bar'; }
  }
  // outside: by the door and around
  await placeProp('notice_board', ...at(-4.0, -5.0), yaw, null);
  await placeProp('lantern_post', ...at(0.4, -4.8), yaw, null, 0.4);
  // the hut: beside the tavern, door turned toward the tavern door
  const hutYaw = hSite.yaw;
  hutB = await placeBuilding(hSite);
  const H = (lx, ly) => localToIsland(hutB.obj, lx, ly);
  await placeProp('log_pile', ...H(-3.4, 0.4), hutYaw + 1.57, null);
  await placeProp('lantern_post', ...H(1.9, -2.4), hutYaw, null, 0.4);
  await placeProp('stone_pile', ...at(6.5, 3.0), yaw + 0.3, null);
  const sSite = SITES.find(st => st.name === 'storehouse');
  storeObj = await placeProp('storehouse', sSite.x, sSite.y, sSite.yaw, null, null, sSite.level);
  storeObj.userData.spot = siteToIsland(sSite, -1.0, -2.9);
  storeObj.userData.what = 'storehouse';
  await buildWorkshop(SITES.find(st => st.name === 'workshop'));
  buildDistrict();
  await addLanterns();
  for (const st of SITES.filter(st => !st.id)) clearTreesFor(st);          // no trees on the square or the yards
  buildSquare(SQUARE.site);
  for (const st of SITES.filter(st => st.id)) { clearTreesFor(st); await raiseHut(st, WORLD.buildings.find(b => b.id === st.id)); }
  const glowFor = { day: [0, 0.3], golden: [1.5, 0.8], dusk: [8, 1.6], night: [22, 2.6] };
  const apply = (name) => {
    const [li, gi] = glowFor[name];
    campLights.forEach(l => { l.intensity = li; });
    GLOW.emissiveIntensity = gi;
  };
  moodHooks.push(apply);
  apply(moodName);
}


// ---------------------------------------------------------------- play: friends, chopping, storehouse, drinks, building
let task = null;               // what the player walks off to do: {kind, at: [x, y], tree?}
let placing = null;            // build mode: {ghost, x, y, yaw, why}
const peers = new Map();       // other players: id -> Walker
const constructing = [];       // buildings going up: {obj, start, end, label}
const falling = [];            // trees being felled: {slot, mesh, t}
const stumps = new Map();      // tree id -> stump mesh
const $ = (id) => document.getElementById(id);

function toast(text, ms = 3200) {
  const el = $('toast');
  el.textContent = text;
  el.classList.add('on');
  clearTimeout(toast.t);
  toast.t = setTimeout(() => el.classList.remove('on'), ms);
}
function refreshHud() {
  const me = WORLD.me;
  if (!me) return;
  $('coins').textContent = `${me.coins} coins${me.tools?.includes('axe') ? ' 🪓' : ''}${me.tools?.includes('hammer') ? ' 🔨' : ''}`;
  $('carry').textContent = me.carrying === 'wood' ? 'carrying wood' : bouquet ? `💐 ${bouquet} flower${bouquet > 1 ? 's' : ''}` : 'hands free';
  $('wood').textContent = `storehouse ${WORLD.village.wood} wood`;
  $('online').textContent = WORLD.online ? `${(refreshHud.count || 1)} on the island` : 'solo (offline)';
}

// ask for a name the first time (remembered in this browser); tap your name to change it later
function profileForm({ first, name = '', look = 1 }) {
  return new Promise(res => {
    const panel = $('join'), input = $('nameIn');
    $('joinTitle').textContent = first ? 'Together' : 'Your villager';
    $('joinGo').textContent = first ? 'Join the island' : 'Save';
    $('joinCancel').hidden = first;
    $('joinNote').textContent = !first ? 'Change your name or your villager. Friends see it right away.'
      : WORLD.online ? 'Pick a name your friends will see. Your villager is kept in this browser.'
      : 'Solo mode: this page can\'t reach the island server, so you play alone and your progress stays in this browser. On the live site, friends join you.';
    input.value = name;
    let pick = look;
    const mark = (n) => { pick = n; panel.querySelectorAll('.look').forEach(b => b.setAttribute('aria-pressed', String(+b.dataset.look === n))); };
    mark(look);
    const looks = [...panel.querySelectorAll('.look')];
    const onLook = (e) => mark(+e.currentTarget.dataset.look);
    looks.forEach(b => b.addEventListener('click', onLook));
    panel.hidden = false;
    input.focus();
    if (!first) input.select();             // typing replaces the old name
    const close = (val) => {
      panel.hidden = true;
      looks.forEach(b => b.removeEventListener('click', onLook));
      $('joinForm').removeEventListener('submit', go);
      $('joinCancel').removeEventListener('click', cancel);
      input.removeEventListener('input', clear);
      res(val);
    };
    const go = (e) => {
      e?.preventDefault();
      const v = input.value.trim();
      if (!v) { input.setAttribute('aria-invalid', 'true'); $('nameErr').textContent = 'Type a name first, so friends know who you are.'; return; }
      close({ name: v.slice(0, 24), look: pick });
    };
    const cancel = () => close(null);
    const clear = () => { input.removeAttribute('aria-invalid'); $('nameErr').textContent = ''; };
    $('joinForm').addEventListener('submit', go);
    $('joinCancel').addEventListener('click', cancel);
    input.addEventListener('input', clear);
  });
}
function askName() {
  const saved = WORLD.savedName();
  let look = (() => { try { return +JSON.parse(localStorage.getItem('together.look')) || 1; } catch { return 1; } })();
  if (saved || /[?&]demo/.test(location.search)) return Promise.resolve({ name: saved || 'Tester', look });
  return profileForm({ first: true, look });
}
async function editProfile() {
  if (!player || !WORLD.me) return;
  const v = await profileForm({ first: false, name: WORLD.me.name, look: WORLD.me.look });
  if (!v) return;
  try {
    const oldLook = WORLD.me.look;
    await WORLD.rename(v.name, v.look);
    addTag(player, WORLD.me.name, true);
    if (v.look !== oldLook) player.swapModel(await loadGLB(`./assets/characters/villager_${v.look}.json`));
    $('meName').textContent = WORLD.me.name;
    lastSent = '';
    toast(`You're ${WORLD.me.name} now.`);
  } catch (e) { toast(e.message); }
}

// actions: emotes and things to say
const EMOTE_TIME = { wave: 2.2, cheer: 1.4, dance: 6, sit: Infinity, bow: 1.6 };
function emote(kind) {
  if (!player) return;
  act(player, kind, EMOTE_TIME[kind]);
  WORLD.sendAct(kind);
  closeSheet();
}
function speak(text) {
  text = String(text).trim();
  if (!text || !player) return;
  say(player, text);
  WORLD.sendAct('say', { text });
  chatLine(player.name || WORLD.me?.name || 'You', text, true);
  closeSheet();
}
// Keep a rolling conversation in memory. Append only new lines for screen readers.
function scrollChatToBottom() {
  const box = $('chat');
  box.scrollTop = box.scrollHeight;
}
// The log shrinks when typing ends and changes size when the dock reappears.
new ResizeObserver(scrollChatToBottom).observe($('chat'));
$('sayForm').addEventListener('focusin', scrollChatToBottom);
$('sayForm').addEventListener('focusout', scrollChatToBottom);

function chatLine(name, text, mine = false) {
  const box = $('chat'), row = document.createElement('div'), label = document.createElement('b');
  label.textContent = name + ': ';
  row.append(label, text);
  if (mine) row.className = 'mine';
  box.hidden = false;
  box.append(row);
  if (box.childElementCount > 40) box.firstElementChild.remove();
  scrollChatToBottom();
}
function closeSheet() {
  $('actSheet').hidden = true;
  $('actBtn').setAttribute('aria-expanded', 'false');
  closeFriends();
}
$('actBtn').addEventListener('click', () => {
  const open = $('actSheet').hidden;
  closeFriends();
  $('actSheet').hidden = !open;
  $('hint').style.opacity = 0;
  $('actBtn').setAttribute('aria-expanded', String(open));
});
$('emotes').querySelectorAll('[data-act]').forEach(b => b.addEventListener('click', () => emote(b.dataset.act)));
$('says').querySelectorAll('[data-say]').forEach(b => b.addEventListener('click', () => speak(b.dataset.say)));
$('sayForm').addEventListener('submit', (e) => {  
  e.preventDefault();
  const field = $('sayIn');
  if (player && field.value.trim()) {
    speak(field.value);
    field.value = '';
  }
  field.focus({ preventScroll: true });
 });
$('meBtn').addEventListener('click', editProfile);

// how to play: the rules as they are right now
function showHelp() {
  closeSheet();
  const R = RULES;
  const items = [
    'Tap the ground to walk. Your villager finds the way around trees, walls and water.',
    'One finger turns the camera, pinch or + and − to zoom. ⟲ brings you back, Island shows everything.',
    `Tap a tree to chop it. You carry the log until you deliver it. Trees regrow after ${R.regrowMs / 60000} minutes.`,
    `Tap the storehouse to deliver: +${R.pay} coins for you and +1 wood for everyone.`,
    `Tap the tavern bar for a drink: ${R.drink} coins.`,
    `The workshop sells tools: axe ${R.tools.axe.price} coins (chop twice as fast), hammer ${R.tools.hammer.price} coins (you need it to build).`,
    `Build a hut: ${R.hutCoins} coins and ${R.hutWood} wood from the shared storehouse. Pick a flat spot away from roads, streams and other buildings.`,
    `Tap your own home to upgrade it: ${[2, 3].map(n => `${HOMES[n].name.toLowerCase()} ${HOMES[n].coins} coins and ${HOMES[n].wood} wood`).join(', ')}.`,
    'Keyboard: ↑ and ↓ walk forward and back, ← and → turn. The camera stays behind you (W A S D work too).',
    `Tap flowers in a meadow to pick a bouquet (up to ${R.bouquetMax}). Tap a friend to give it to them. Flowers grow back after ${R.flowerRegrowMs / 60000} minutes.`,
    'Tap a friend with empty hands to wave hello.',
    'Actions: wave, cheer, dance, sit, bow, or say something. Friends see it.',
    'Tap your name at the top to change your name or villager.',
    WORLD.online ? 'Everyone on this link shares the same island.' : 'Solo mode right now: on the live site, friends share the island with you.',
  ];
  const ul = $('rulesList');
  ul.replaceChildren(...items.map(t => { const li = document.createElement('li'); li.textContent = t; return li; }));
  $('help').hidden = false;
  $('helpClose').focus();
}
$('helpBtn').addEventListener('click', showHelp);
$('helpClose').addEventListener('click', () => { $('help').hidden = true; });

// name tags over heads
function addTag(w, text, mine = false) {
  const c = document.createElement('canvas');
  const g = c.getContext('2d');
  g.font = '600 44px system-ui, sans-serif';
  const tw = Math.ceil(g.measureText(text).width) + 40;
  c.width = tw; c.height = 72;
  g.font = '600 44px system-ui, sans-serif';
  g.fillStyle = mine ? 'rgba(226,178,60,0.92)' : 'rgba(46,42,40,0.82)';
  g.beginPath(); g.roundRect(0, 6, tw, 60, 30); g.fill();
  g.fillStyle = mine ? '#2e2a28' : '#f6efe2';
  g.textBaseline = 'middle'; g.textAlign = 'center';
  g.fillText(text, tw / 2, 37);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, depthWrite: false, transparent: true }));
  const h = 0.5;
  sp.scale.set(h * tw / 72, h, 1);
  sp.position.y = 2.0;
  sp.renderOrder = 10;
  if (w.tag) { w.obj.remove(w.tag); w.tag.material.map.dispose(); }
  w.obj.add(sp);
  w.tag = sp;
  w.name = text;
}

// speech bubbles over heads (a few seconds)
function say(w, text) {
  if (w.bubble) { w.obj.remove(w.bubble); w.bubble.material.map.dispose(); }
  const c = document.createElement('canvas'), g = c.getContext('2d');
  g.font = '500 40px system-ui, sans-serif';
  const words = (String(text).length > 60 ? String(text).slice(0, 59).replace(/[\uD800-\uDBFF]$/, '') + '…' : String(text)).split(' '), lines = [];
  let line = '';
  for (const wd of words) { const t = line ? line + ' ' + wd : wd; if (g.measureText(t).width > 420 && line) { lines.push(line); line = wd; } else line = t; }
  lines.push(line);
  const tw = Math.ceil(Math.max(...lines.map(l => g.measureText(l).width))) + 48, th = lines.length * 48 + 44;
  c.width = tw; c.height = th;
  g.font = '500 40px system-ui, sans-serif';
  g.fillStyle = 'rgba(255,250,240,0.96)';
  g.beginPath(); g.roundRect(0, 0, tw, th - 18, 26); g.fill();
  g.beginPath(); g.moveTo(tw / 2 - 14, th - 19); g.lineTo(tw / 2 + 14, th - 19); g.lineTo(tw / 2, th - 2); g.fill();
  g.fillStyle = '#2e2a28'; g.textAlign = 'center'; g.textBaseline = 'middle';
  lines.forEach((l, i) => g.fillText(l, tw / 2, 34 + i * 48));
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, depthWrite: false, depthTest: false, transparent: true }));
  const h = 0.5 * th / 72;
  sp.scale.set(h * tw / th, h, 1);
  sp.position.y = 2.5 + h / 2;
  sp.renderOrder = 11;
  w.obj.add(sp);
  w.bubble = sp;
  clearTimeout(w.bubbleT);
  w.bubbleT = setTimeout(() => { if (w.bubble === sp) { w.obj.remove(sp); tex.dispose(); w.bubble = null; } }, 5000);
}

// a log on the shoulder, a mug in the hand
const LOG = new THREE.Mesh(paint(at(new THREE.CylinderGeometry(0.13, 0.13, 1.3, 7), 0, 0, 0, Math.PI / 2, 0, 0), C.trunk, 0.06, C.plank), MAT);
const MUG = new THREE.Mesh(mergeGeometries([paint(new THREE.CylinderGeometry(0.06, 0.06, 0.13, 7), C.plank, 0.04),
  paint(at(new THREE.CylinderGeometry(0.05, 0.05, 0.01, 7), 0, 0.066, 0), C.flower_white, 0)]), MAT);
function setCarrying(w, on) {
  w.carrying = on;
  if (!w.log) {
    w.log = LOG.clone();
    w.log.position.set(-0.27, 1.02, 0);
    w.log.castShadow = true;
    w.obj.add(w.log);
  }
  w.log.visible = on;
}
function act(w, kind, dur, done) {
  if (w.acting) w.stopActing();
  w.acting = { kind, t: 0, dur, done, loop: dur === Infinity };
  if (kind === 'drink') {
    if (!w.mug && w.parts.arm_R) { w.mug = MUG.clone(); w.mug.position.set(0, -0.44, 0.05); w.parts.arm_R.add(w.mug); }
    if (w.mug) w.mug.visible = true;
  }
}

// trees: felling, stumps, regrowing
const STUMP = paint(at(new THREE.CylinderGeometry(0.2, 0.25, 0.35, 6), 0, 0.17, 0), C.trunk, 0.06, C.plank, 0.9);
function cutTree(id, animated = true) {
  const t = treeById.get(id);
  if (!t || t.sl.hidden) return;
  if (animated) falling.push({ ...t, k: 0 });
  else { t.sl.hidden = true; settle(t.mesh, sl => sl === t.sl); }
  if (!stumps.has(id)) {
    const m = new THREE.Mesh(STUMP, MAT);
    m.position.set(t.sl.x, groundAt(t.sl.x, t.sl.y) - 0.03, -t.sl.y);
    m.scale.setScalar(t.sl.scale[0]);
    m.castShadow = m.receiveShadow = true;
    scene.add(m);
    stumps.set(id, m);
  }
}
function regrowTrees() {
  for (const [id, m] of stumps) {
    const at = WORLD.cut.get(id);
    if (at && Date.now() - at < RULES.regrowMs) continue;
    const t = treeById.get(id);
    if (t?.cleared) continue;
    scene.remove(m); stumps.delete(id);
    if (t) { t.sl.hidden = false; t.sl.grow = 0.2; falling.push({ ...t, k: 0, grow: true }); }
  }
}
function clearTreesFor(st) {             // building sites: trees on them are cleared (rules: trees don't block building)
  for (const [id, t] of treeById) {
    const [lx, ly] = islandToSite(st, t.sl.x, t.sl.y);
    if (lx > st.fp[0] - st.margin - 1 && lx < st.fp[2] + st.margin + 1 && ly > st.fp[1] - st.margin - 1 && ly < st.fp[3] + st.margin + 1) {
      t.sl.hidden = true; t.cleared = true;
      removeObstacles(o => o[3] === 'tree:' + id);
    }
  }
  treeMeshes.forEach(m => settle(m));
}

// what did the tap hit? trees, the storehouse, the bar
function onTapThing(ray, groundHit) {
  const people = [...peers.values()].filter(Boolean);
  const hits = ray.intersectObjects([...treeMeshes, ...flowerMeshes, ...people.map(w => w.obj), storeObj, barObj, ...fishingGroups, ...waystones, workshopObj, ...buildings.filter(b => b.obj.userData.what === 'myhut').map(b => b.obj)].filter(Boolean), true);
  const h = hits[0];
  if (!h || (groundHit && groundHit.distance < h.distance - 0.5)) return false;
  if (flowerMeshes.includes(h.object)) {
    const sl = h.object.userData.slots[h.instanceId];
    if (!sl || sl.hidden) return false;
    if (WORLD.me.carrying) { toast('Your hands are full of wood.'); return true; }
    if (bouquet >= 9) { toast('Your bouquet is full. Give it to someone!'); return true; }
    const d = Math.hypot(player.x - sl.x, player.y - sl.y) || 1;
    task = { kind: 'pick', mesh: h.object.userData.flower, i: h.instanceId, at: [sl.x + (player.x - sl.x) / d * 0.8, sl.y + (player.y - sl.y) / d * 0.8], near: 1.4, look: [sl.x, sl.y] };
    player.walkTo(...task.at);
    return true;
  }
  const friend = people.find(w => { let o = h.object; while (o) { if (o === w.obj) return true; o = o.parent; } return false; });
  if (friend) {
    task = { kind: bouquet ? 'give' : 'greet', to: friend, at: [friend.x, friend.y], near: 1.8, look: [friend.x, friend.y] };
    player.walkTo(friend.x, friend.y);
    return true;
  }
  if (treeMeshes.includes(h.object)) {
    const sl = h.object.userData.slots[h.instanceId];
    if (!sl || sl.hidden) return false;
    const id = sl.item[3];
    if (WORLD.me.carrying) { toast('Your hands are full. Take the wood to the storehouse first.'); return true; }
    const d = Math.hypot(player.x - sl.x, player.y - sl.y) || 1;
    task = { kind: 'chop', tree: id, at: [sl.x + (player.x - sl.x) / d * 1.3, sl.y + (player.y - sl.y) / d * 1.3], near: 2.6, look: [sl.x, sl.y] };
    player.walkTo(...task.at);
    return true;
  }
  let o = h.object;
  while (o && !o.userData.what) o = o.parent;
  if (!o) return false;
  if (o.userData.what === 'myhut') { openHut(o.userData.hut); return true; }
  if (o === storeObj) {
    if (!WORLD.me.carrying) toast(`Timber & Co. · Bring a log for ${RULES.pay} coins.`);
    else visitStore();
    return true;
  }
  task = { kind: o.userData.what, at: o.userData.spot, near: 1.6 };
  player.walkTo(...task.at);
  return true;
}

// ---------------------------------------------------------------- flowers: pick a bouquet, give it to a friend
let bouquet = 0;
const picked = [];                         // regrow after a while
function pickFlower(k, i, mine) {
  const m = flowerMeshes[k], sl = m?.userData.slots[i];
  if (!sl || sl.hidden) return false;
  sl.hidden = true; settle(m, x => x === sl);
  picked.push({ k, i, at: performance.now() + RULES.flowerRegrowMs });
  return true;
}
function regrowFlowers() {
  while (picked.length && picked[0].at < performance.now()) {
    const { k, i } = picked.shift(), m = flowerMeshes[k], sl = m.userData.slots[i];
    sl.hidden = false; settle(m, x => x === sl);
  }
}
const BOUQUET = mergeGeometries([0, 1, 2].map(k => paint(at(new THREE.IcosahedronGeometry(0.11, 0), (k - 1) * 0.09, 0.08 + (k % 2) * 0.05, 0), [C.flower_pink, C.flower_yellow, C.flower_white][k], 0.05)));
function setBouquet(w, n) {
  w.flowers = n;
  if (n && !w.bq) { w.bq = new THREE.Mesh(BOUQUET, MAT); const hand = w.parts.arm_R || w.obj; hand.add(w.bq); w.bq.position.set(0, -0.55, 0.18); }
  if (w.bq) w.bq.visible = n > 0;
  if (w === player) { bouquet = n; refreshHud(); }
}
async function doTask(tk) {
  if (tk.look) player.yaw = Math.atan2(tk.look[0] - player.x, -(tk.look[1] - player.y));
  if (tk.kind === 'waystone') return openPlaces();
  if (tk.kind === 'workshop') {
    if (!atForge()) return toast('Walk closer to the counter.');
    player.yaw = Math.atan2(workshopObj.position.x - player.x, workshopObj.position.z + player.y);
    return openShop();
  }
  if (tk.kind === 'fishing') return startFishing(fishingSpots[0]);
  if (tk.kind === 'pick') {
    act(player, 'bow', 0.9, () => {
      if (!pickFlower(tk.mesh, tk.i)) return toast('Someone picked it first.');
      WORLD.sendAct('pick', { k: tk.mesh, i: tk.i });
      setBouquet(player, bouquet + 1);
      stepDone('pick');
      toast(bouquet === 1 ? 'A flower! Pick more, then tap a friend to give them your bouquet.' : `${bouquet} flowers in your bouquet.`);
    });
    return;
  }
  if (tk.kind === 'give' || tk.kind === 'greet') {
    const w = tk.to;
    player.yaw = Math.atan2(w.x - player.x, -(w.y - player.y));
    stepDone('friend');
    if (tk.kind === 'greet') { act(player, 'wave', EMOTE_TIME.wave || 1.6); WORLD.sendAct('wave'); return; }
    const n = bouquet;
    act(player, 'bow', 1.0);
    WORLD.sendAct('give', { to: w.netId ?? w.id, n });
    setBouquet(player, 0);
    say(player, n > 1 ? `For you, ${w.name || 'friend'}! 💐` : `For you! 🌸`);
    toast(`You gave ${w.name || 'your friend'} ${n} flower${n > 1 ? 's' : ''}.`);
    return;
  }
  if (tk.kind === 'chop') {
    const axe = WORLD.me.tools?.includes('axe'), secs = axe ? 1.2 : 2.4;
    WORLD.sendAct('chop', { axe });
    if (axe) holdTool(player, 'axe', secs);
    act(player, 'chop', secs, async () => {
      const ok = await WORLD.chop(tk.tree);
      if (!ok) { toast('Someone was quicker, or this tree is still regrowing.'); return refreshHud(); }
      cutTree(tk.tree);
      setCarrying(player, true);
      WORLD.sendAct('carry', { tree: tk.tree });
      toast('Got wood! Take it to the storehouse.');
      refreshHud();
      stepDone('chop');
    });
  }
  if (tk.kind === 'storehouse') {
    if (WORLD.me.carrying !== 'wood') return toast('Nothing to deliver yet. Tap a tree to chop it.');
    if (delivering || drop) return;
    delivering = true;
    let coins;
    try { coins = await WORLD.deliver(); }
    catch (error) { console.warn('Delivery failed', error); }
    finally { delivering = false; }
    if (coins == null) return toast('That didn\'t go through. Try again.');
    const origin = player.log.getWorldPosition(new THREE.Vector3());
    if (!VILLAGE) startDrop(origin);
    setCarrying(player, false);
    act(player, 'cheer', 1.2);
    WORLD.sendAct('cheer');
    toast(`Log delivered · +${RULES.pay} coins · Balance ${coins}`);
    refreshHud();
    stepDone('deliver');
  }
  if (tk.kind === 'bar') {
    const coins = await WORLD.drink();
    if (coins == null) return toast(`A drink costs ${RULES.drink} coins. Chop and deliver some wood first.`);
    act(player, 'drink', 3.2);
    WORLD.sendAct('drink');
    toast(`Cheers! -${RULES.drink} coins.`);
    refreshHud();
    stepDone('drink');
  }
}

// ---------------------------------------------------------------- building
function siteProblem(x, y, yaw) {
  const st = { x, y, yaw, fp: HUT_FP, margin: 1.2 };
  let lo = 1e9, hi = -1e9;
  for (const [lx, ly] of [[-3.3, -3], [3.3, -3], [-3.3, 3], [3.3, 3], [0, 0], [0, -3], [0, 3], [-3.3, 0], [3.3, 0]]) {
    const [ix, iy] = siteToIsland(st, lx, ly), n = naturalAt(ix, iy);
    if (n.sd < 6) return 'Too close to the shore';
    if (n.mh > 0.6) return 'Too steep on the mountain';
    lo = Math.min(lo, n.h); hi = Math.max(hi, n.h);
  }
  if (hi - lo > 2.2) return 'Too steep here';
  for (const o of SITES) {
    const r1 = Math.hypot(o.fp[2] - o.fp[0], o.fp[3] - o.fp[1]) / 2 + o.margin, r2 = 2.8 + 1.2;
    if (Math.hypot(o.x - x, o.y - y) < r1 + r2 + 1.5) return 'Too close to another building';
  }
  if (L.roads.some(rd => rd.pts.some(([px, py]) => Math.hypot(px - x, py - y) < 7.5))) return 'Too close to the road';
  if (L.streams.some(st2 => st2.some(([px, py]) => Math.hypot(px - x, py - y) < 7))) return 'Too close to the stream';
  return null;
}
const GHOST_OK = new THREE.MeshBasicMaterial({ color: '#9fe07a', transparent: true, opacity: 0.45, depthWrite: false });
const GHOST_NO = new THREE.MeshBasicMaterial({ color: '#e0796a', transparent: true, opacity: 0.45, depthWrite: false });
async function startPlacing() {
  if (placing || !player) return;
  if (!WORLD.me.tools?.includes('hammer')) { toast(`You need a hammer to build. Buy one at the workshop (${RULES.tools.hammer.price} coins).`); return; }
  const g = await loadGLB('./assets/buildings/hut.json');
  g.traverse(m => { if (m.isMesh) { m.material = GHOST_OK; m.castShadow = false; } });
  scene.add(g);
  const near = freePlotNear(player.x, player.y);
  if (!near) { scene.remove(g); return toast('All plots are taken for now.'); }
  if (Math.hypot(near.x - player.x, near.y - player.y) > 45) { scene.remove(g); return toast(`Huts go on the plots in ${STREET}. Go there from Places, then tap Build.`); }
  placing = { ghost: g, yaw: near.yaw };
  movePlacement(near.x, near.y);
  setView('build');
  $('buildbar').hidden = false;
  $('buildBtn').hidden = true;
  $('turnBtn').hidden = true;
  toast('Tap a free plot to pick it.', 2500);
}
function plotTaken(p) { return SITES.some(st => st.id && Math.hypot(st.x - p.x, st.y - p.y) < 3); }
function freePlotNear(x, y) {
  let best = null, bd = 1e9;
  for (const p of PLOTS) if (!plotTaken(p)) { const d = Math.hypot(p.x - x, p.y - y); if (d < bd) { bd = d; best = p; } }
  return best;
}
function movePlacement(x, y) {
  if (!placing) return;
  const p = freePlotNear(x, y);                  // huts snap onto the nearest free plot, facing the street
  if (p) { x = p.x; y = p.y; placing.yaw = p.yaw; placing.plot = p.n; }
  Object.assign(placing, { x, y });
  placing.why = siteProblem(x, y, placing.yaw);
  const g = placing.ghost;
  g.position.set(x, naturalAt(x, y).h + 0.05, -y);
  g.rotation.y = placing.yaw;
  const mat = placing.why ? GHOST_NO : GHOST_OK;
  g.traverse(m => { if (m.isMesh) m.material = mat; });
  $('buildWhy').textContent = placing.why || 'Good spot';
}
function stopPlacing() {
  if (!placing) return;
  scene.remove(placing.ghost);
  placing = null;
  playerView();
  $('turnBtn').hidden = false;
  $('buildbar').hidden = true;
  $('buildBtn').hidden = false;
}
async function confirmPlacing() {
  if (!placing) return;
  if (placing.why) return toast(placing.why);
  const { x, y, yaw } = placing;
  try {
    const b = await WORLD.build('hut', x, y, yaw);
    stopPlacing();
    await constructHut(b);
    refreshPlots();
    WORLD.sendAct('cheer');
    toast('Building your hut. It takes about 20 seconds.');
    refreshHud();
  } catch (e) {
    toast(e.message);
  }
}
// a new hut: level its site, clear the trees, rebuild the ground, raise the building
async function constructHut(b) {
  if (SITES.some(st => st.id === b.id)) return;
  const st = homeSite(b);
  buildTerrain();
  clearTreesFor(st);
  instanced.forEach(m => settle(m));
  for (const [id, m] of stumps) { const t = treeById.get(id); if (t) m.position.y = groundAt(t.sl.x, t.sl.y) - 0.03; }
  await raiseHut(st, b);
  buildNav();                             // after the walls are up, so paths go around them
}
// upgrades: the old house stays in scaffolding until doneAt, then the next level takes its place on the same plot
const upgrading = new Map();              // building id -> building
async function syncHome(b) {              // bring the house on the island in line with its saved level
  const bb = buildings.find(o => o.id === b.id);
  if (!bb || bb.swapping || b.level === bb.site.homeLevel) return;            // not up yet: raiseHut asks again
  if (b.doneAt > Date.now()) {
    if (!bb.scaffold) bb.obj.add(bb.scaffold = scaffold(bb.fp));
    upgrading.set(b.id, b);
    return;
  }
  bb.swapping = true;
  try { await loadGLB(`./assets/buildings/${HOME_MODEL[b.level].asset}.json`); }   // loaded first, so there is never an empty plot
  catch (e) { bb.swapping = false; console.warn('Home model', e); return; }
  if (!buildings.includes(bb)) return;                                        // removed in the meantime
  takeDown(bb);
  await constructHut(b);
  if (player && blocked(player.x, player.y, heightAt(player.x, player.y).h)) {  // the bigger walls came up around you
    [player.x, player.y] = freeSpot(player.x, player.y); player.yS = null; player.place();
  }
  const mine = b.owner === WORLD.id, name = HOMES[b.level].name.toLowerCase();
  toast(mine ? `Your ${name} is finished!` : `A ${name} is finished!`);
  if (mine) { act(player, 'cheer', 1.2); WORLD.sendAct('cheer'); }
  if (hutOpen === b.id) openHut(buildings.find(o => o.id === b.id));
}
function scaffold(fp) {                   // poles, rails above door height and a plank deck, in the building's own metres
  const [x0, y0, x1, y1] = [fp[0] - 0.75, fp[1] - 0.75, fp[2] + 0.75, fp[3] + 0.75], P = [];
  const w = x1 - x0, d = y1 - y0, cx = (x0 + x1) / 2, cy = (y0 + y1) / 2;
  for (const x of [x0, x1]) for (const y of [y0, cy, y1]) P.push(paint(at(box(0.12, 3.9, 0.12), x, 1.55, -y), C.wood_dark, 0.05));
  for (const h of [2.35, 3.3]) {
    for (const y of [y0, y1]) P.push(paint(at(box(w + 0.4, 0.09, 0.09), cx, h, -y), C.wood_dark, 0.05));
    for (const x of [x0, x1]) P.push(paint(at(box(0.09, 0.09, d + 0.4), x, h, -cy), C.wood_dark, 0.05));
  }
  for (const x of [x0 + 0.25, x1 - 0.25]) P.push(paint(at(box(0.5, 0.07, d + 0.3), x, 2.43, -cy), C.plank, 0.08));
  P.push(paint(at(box(Math.hypot(w, 2.3), 0.08, 0.08), cx, 1.2, -y1, 0, 0, Math.atan2(2.3, w)), C.wood_dark, 0.05));   // brace at the back
  const m = new THREE.Mesh(mergeGeometries(P), SEE);
  m.castShadow = m.receiveShadow = true; m.name = 'scaffold';
  return m;
}
async function raiseHut(st, b) {
  const bb = await placeBuilding(st);
  bb.obj.userData.what = null;
  bb.id = st.id; bb.site = st;
  if (b && (b.owner === WORLD.id || (!WORLD.online && b.owner == null))) {      // your own hut: tap it to manage
    bb.obj.userData.what = 'myhut'; bb.obj.userData.hut = bb;
    bb.obj.userData.spot = siteToIsland(st, 0.6, -3.2);
  }
  if (!b) return;
  if (b.level !== st.homeLevel) return syncHome(b);
  const end = b.doneAt ?? 0;
  if (end > Date.now()) {
    constructing.push({ obj: bb.obj, start: Date.now(), end });
    bb.obj.scale.y = 0.05;
  }
}
$('buildBtn').addEventListener('click', startPlacing);
$('cancelBtn').addEventListener('click', stopPlacing);
$('placeBtn').addEventListener('click', confirmPlacing);
$('turnBtn').addEventListener('click', () => { if (placing) { placing.yaw += Math.PI / 4; movePlacement(placing.x, placing.y); } });

// ---------------------------------------------------------------- the network
const pendingPeers = new Map();
async function addPeer(p) {
  if (p.id === WORLD.id || peers.has(p.id)) return peers.get(p.id);
  peers.set(p.id, null);                               // reserve while the model loads
  const request = loadGLB(`./assets/characters/villager_${Math.min(4, Math.max(1, p.look || 1))}.json`);
  pendingPeers.set(p.id, request);
  let model;
  try { model = await request; }
  catch (error) {
    if (pendingPeers.get(p.id) === request) removePeer(p.id);
    throw error;
  }
  if (pendingPeers.get(p.id) !== request) return;
  pendingPeers.delete(p.id);
  const w = new Walker(model, p.x ?? 0, p.y ?? 0, 3.4);
  w.remote = true; w.netId = p.id; w.name = p.name || 'friend'; w.look = p.look || 1; w.net = { x: p.x ?? 0, y: p.y ?? 0, yaw: p.yaw ?? 0 };
  addTag(w, p.name || 'friend');
  setCarrying(w, !!p.carrying);
  peers.set(p.id, w);
  return w;
}
function removePeer(id) {
  pendingPeers.delete(id);
  const key = 'p' + id;
  edgeEls.get(key)?.remove();
  edgeEls.delete(key);
  const w = peers.get(id);
  if (w) { scene.remove(w.obj); if (w.blob) scene.remove(w.blob); walkers.splice(walkers.indexOf(w), 1); }
  peers.delete(id);
}
let heartT = 0, trackT = 0, placeT = 0;
function hookNetwork() {
  // friends who were here before you: presence told us before we were listening, so add them now
  for (const [pid, m] of WORLD.peers || []) if (pid !== WORLD.id) addPeer({ id: pid, name: m.name, look: m.look, x: m.x, y: m.y });
  WORLD.on('peer', async (p) => {
    const w = peers.get(p.id) || await addPeer(p);
    if (!w) return;
    Object.assign(w.net, { x: p.x, y: p.y, yaw: p.yaw });
    if (p.name && p.name !== w.name) addTag(w, p.name);
    if (p.look && w.look && p.look !== w.look) { w.look = p.look; loadGLB(`./assets/characters/villager_${p.look}.json`).then(o => w.swapModel(o)); }
    if (p.carrying != null && w.carrying !== !!p.carrying) setCarrying(w, !!p.carrying);
  });
  WORLD.on('leave', (id) => {
    if (watching && watching.netId === id) { watching = null; $('watchBar').hidden = true; playerView(); }
    for (const [to, m] of watchers) if (m.delete(id)) { const t = to === WORLD.id ? player : peers.get(to); if (t) eyeTag(t, m.size); }
    removePeer(id);
  });
  WORLD.on('act', (p) => {
    const w = peers.get(p.id);
    if (!w) return;
    if (p.act === 'chop') { act(w, 'chop', p.axe ? 1.2 : 2.4); if (p.axe) holdTool(w, 'axe', 1.2); }
    if (p.act === 'drink') act(w, 'drink', 3.2);
    if (p.act === 'cheer') { act(w, 'cheer', 1.2); setCarrying(w, false); }
    if (p.act === 'carry') setCarrying(w, true);
    if (EMOTE_TIME[p.act]) act(w, p.act, EMOTE_TIME[p.act]);
    if (p.act === 'say' && p.text) { say(w, String(p.text)); chatLine(w.name || 'friend', String(p.text)); }
    if (p.act === 'watch' && p.to) setWatched(p.to, p.id, w.name || 'A friend', true);
    if (p.act === 'unwatch' && p.to) setWatched(p.to, p.id, w.name || 'A friend', false);
    if (p.act === 'fish') setRod(w, true);
    if (p.act === 'stopfish') setRod(w, false);
    if (p.act === 'catch') { setRod(w, false); act(w, 'cheer', 1.2); if (p.text) say(w, String(p.text).slice(0, 40)); }
    if (p.act === 'pick') { act(w, 'bow', 0.9); pickFlower(p.k, p.i); setBouquet(w, (w.flowers || 0) + 1); }
    if (p.act === 'give') {
      act(w, 'bow', 1.0); setBouquet(w, 0);
      if (p.to === WORLD.id) {
        setBouquet(player, Math.min(9, bouquet + (p.n || 1)));
        say(w, 'For you! 💐');
        toast(`${w.name || 'A friend'} gave you ${p.n > 1 ? p.n + ' flowers' : 'a flower'}! 💐`);
        act(player, 'cheer', 1.2);
      }
    }
  });
  WORLD.on('tree', (id) => cutTree(id));
  WORLD.on('village', () => refreshHud());
  WORLD.on('building', (b) => constructHut(b).then(refreshPlots));
  WORLD.on('upgraded', (b) => { syncHome(b); refreshHud(); });
  WORLD.on('unbuilt', (id) => removeHut(id));
  WORLD.on('count', (n) => { refreshHud.count = n; refreshHud(); });
  addEventListener('pagehide', () => WORLD.savePos(player.x, player.y));
}

let sendT = 0, saveT = 0, regrowT = 0, lastSent = '';
function separate() {                // villagers gently push apart instead of walking through each other
  const ws = walkers.filter(w => w.obj.parent === scene);
  for (let i = 0; i < ws.length; i++) for (let j = i + 1; j < ws.length; j++) {
    const a = ws[i], b = ws[j], dx = b.x - a.x, dy = b.y - a.y, d = Math.hypot(dx, dy);
    if (d > 0.7 || d < 1e-4) continue;
    const push = (0.7 - d) / 2, ux = dx / d, uy = dy / d;
    for (const [w, sgn] of [[a, -1], [b, 1]]) {
      if (w.remote || w.stay) continue;
      const nx = w.x + ux * push * sgn, ny = w.y + uy * push * sgn;
      if (!blocked(nx, ny, heightAt(w.x, w.y).h, w.x, w.y)) { w.x = nx; w.y = ny; }
    }
  }
}
// ---------------------------------------------------------------- first steps: a short checklist for new players
const STEPS = [
  { id: 'chop', text: 'Tap a tree to chop it.' },
  { id: 'deliver', text: 'Tap Timber & Co. to deliver your log for 5 coins.' },
  ...(VILLAGE ? [{ id: 'drink', text: 'Treat yourself: tap the tavern bar for a drink.' }] : []),
  { id: 'pick', text: 'Pick a flower in a meadow.' },
  { id: 'friend', text: 'Give your flowers to a friend, or tap one to wave hello.' },
];
const stepStore = { get() { try { return JSON.parse(localStorage.getItem('together.steps')) || {}; } catch { return {}; } },
  set(v) { try { localStorage.setItem('together.steps', JSON.stringify(v)); } catch { /* fine */ } } };
let stepsDone = stepStore.get();
const goalMark = new THREE.Mesh(new THREE.ConeGeometry(0.45, 0.9, 4).rotateX(Math.PI), new THREE.MeshBasicMaterial({ color: '#f2c14e' }));
goalMark.visible = false;
scene.add(goalMark);
function currentStep() { return stepsDone.off ? null : STEPS.find(st => !stepsDone[st.id]) || null; }
function stepDone(id) {
  if (stepsDone[id] || stepsDone.off) return;
  const was = currentStep();
  stepsDone[id] = true;
  stepStore.set(stepsDone);
  if (!currentStep()) {
    stepsDone.off = true; stepStore.set(stepsDone);
    setTimeout(() => toast(`First steps done! Save up ${RULES.hutCoins} coins to build your own hut.`), 2600);
  } else if (was && was.id === id) setTimeout(() => { if (currentStep()) toast('Step done ✓ ' + currentStep().text); }, 2600);
  showSteps();
}
function showSteps() {
  const st = currentStep(), box = $('steps');
  box.hidden = !st;
  if (!st) return;
  $('stepsHead').textContent = `FIRST STEPS ${STEPS.indexOf(st) + 1}/${STEPS.length}`;
  let t = st.text;
  if (st.id === 'friend' && !nearestFriend()) t = 'Give your flowers to a friend. Nobody else is here yet: invite someone!';
  if (st.id === 'drink' && WORLD.me && WORLD.me.coins < RULES.drink) t = 'Earn a few coins first, then tap the tavern bar for a drink.';
  $('stepsText').textContent = t;
  $('stepsGo').textContent = st.id === 'friend' && !nearestFriend() ? 'Invite' : 'Show me';
}
function nearestFriend() {
  let best = null, bd = 1e9;
  for (const w of peers.values()) if (w) { const d = Math.hypot(w.x - player.x, w.y - player.y); if (d < bd) { bd = d; best = w; } }
  return best;
}
function stepGoal() {                       // where the current step happens: [x, y] on the island, or null
  const st = currentStep();
  if (!st || !player) return null;
  if (st.id === 'chop') {
    if (WORLD.me.carrying) return storeObj ? [storeObj.position.x, -storeObj.position.z, 5.5] : null;
    let best = null, bd = 1e9;
    for (const m of treeMeshes) {
      if (!m.geometry.boundingBox) m.geometry.computeBoundingBox();
      const top = m.geometry.boundingBox.max.y;
      for (const sl of m.userData.slots) if (!sl.hidden) { const d = Math.hypot(sl.x - player.x, sl.y - player.y); if (d < bd) { bd = d; best = [sl.x, sl.y, top * sl.scale[1] + 1.2]; } }
    }
    return best;                              // [x, y, height above the ground: just over the crown]
  }
  if (st.id === 'deliver') return storeObj ? [storeObj.position.x, -storeObj.position.z, 5.5] : null;
  if (st.id === 'drink') {                  // outside: over the tavern door; inside: over the bar
    const [lx, ly] = islandToLocal(tavernB.obj, player.x, player.y), fp = tavernB.fp;
    const inside = lx > fp[0] && lx < fp[2] && ly > fp[1] && ly < fp[3];
    if (!inside) { const [dx, dy] = localToIsland(tavernB.obj, -1.4, fp[1] - 0.6); return [dx, dy, 4.2]; }
    const v = barObj?.getWorldPosition(new THREE.Vector3()); return v ? [v.x, -v.z, 2.4] : null;
  }
  if (st.id === 'pick') {
    let best = null, bd = 1e9;
    for (const m of flowerMeshes) for (const sl of m.userData.slots) if (!sl.hidden) { const d = Math.hypot(sl.x - player.x, sl.y - player.y); if (d < bd) { bd = d; best = [sl.x, sl.y, 1.6]; } }
    return best;
  }
  if (st.id === 'friend') { const w = nearestFriend(); return w ? [w.x, w.y, 3.0] : null; }
  return null;
}
let goalCache = null, goalT = 0;
function goTo(x, y) {                        // walk up to a place, stopping a little short
  const d = Math.hypot(x - player.x, y - player.y) || 1, k = Math.max(0, d - 1.6) / d;
  task = null;
  player.walkTo(player.x + (x - player.x) * k, player.y + (y - player.y) * k);
  playerView();
}
$('stepsGo').addEventListener('click', () => {
  const st = currentStep();
  if (st?.id === 'friend' && !nearestFriend()) return invite();
  if (storeObj && WORLD.me.carrying === 'wood' && (st?.id === 'deliver' || st?.id === 'chop')) return visitStore();
  const g = stepGoal();
  if (g) goTo(g[0], g[1]); else if (WORLD.me.carrying) toast('Take your wood to the storehouse first.');
});
$('stepsHide').addEventListener('click', (e) => { e.stopPropagation(); $('steps').classList.add('mini'); });
$('steps').addEventListener('click', () => { if ($('steps').classList.contains('mini')) $('steps').classList.remove('mini'); });
async function invite() {
  const url = location.origin + location.pathname;
  try { if (navigator.share) { await navigator.share({ title: 'Together', text: 'Come to my island!', url }); return; } } catch { return; }
  try { await navigator.clipboard.writeText(url); toast('Link copied. Send it to a friend!'); } catch { toast(url); }
}

// ---------------------------------------------------------------- friends: who is here, and where
function closeFriends() { $('friendSheet').hidden = true; $('online').setAttribute('aria-expanded', 'false'); }
function openFriends() {
  closeSheet();
  const list = $('friendList'), people = [...peers.values()].filter(Boolean)
    .map(w => ({ w, d: Math.hypot(w.x - player.x, w.y - player.y) })).sort((a, b) => a.d - b.d);
  list.replaceChildren(...(people.length ? people.map(({ w, d }) => {
    const li = document.createElement('li'), b = document.createElement('button');
    li.append(`${w.name || 'friend'} · ${Math.round(d)} m`);
    b.textContent = 'Go to';
    b.addEventListener('click', () => { closeFriends(); goTo(w.x, w.y); });
    const look = document.createElement('button'); look.textContent = 'Look';
    look.addEventListener('click', () => { closeFriends(); startWatching(w); });
    const tp = document.createElement('button'); tp.textContent = 'Teleport';
    tp.addEventListener('click', () => { closeFriends(); teleport(...freeSpot(w.x + 1.5, w.y), w.name || 'your friend'); });
    const two = document.createElement('span'); two.className = 'two'; two.append(b, look, tp);
    li.append(two);
    return li;
  }) : [Object.assign(document.createElement('li'), { textContent: WORLD.online ? 'Only you right now.' : 'Solo mode: friends meet on the live site.' })]));
  $('friendSheet').hidden = false;
  $('online').setAttribute('aria-expanded', 'true');
}
$('online').addEventListener('click', () => ($('friendSheet').hidden ? openFriends() : closeFriends()));
$('shareBtn').addEventListener('click', invite);
// watching: the camera follows a friend; they (and everyone) see an eye over their head
const watchers = new Map();                // watched id -> Map(watcher id -> name)
function startWatching(w) {
  stopWatching();
  watching = w;
  camMode = 'follow';
  const t = headOf(w), off = new THREE.Vector3().subVectors(camera.position, controls.target);
  controls.target.copy(t); camera.position.copy(t).add(off); controls.update();
  WORLD.sendAct('watch', { to: w.netId });
  $('watchBar').textContent = `👀 Watching ${w.name || 'a friend'} · tap to come back`;
  $('watchBar').hidden = false;
}
function stopWatching() {
  if (!watching) return;
  WORLD.sendAct('unwatch', { to: watching.netId });
  watching = null;
  $('watchBar').hidden = true;
}
$('watchBar').addEventListener('click', playerView);
function eyeTag(w, n, names) {             // 👀 over a head; n watchers
  if (w.eye) { w.obj.remove(w.eye); w.eye = null; }
  if (!n) return;
  const c = document.createElement('canvas'); c.width = 256; c.height = 96;
  const g = c.getContext('2d');
  g.fillStyle = 'rgba(46,42,40,.85)'; g.beginPath(); g.roundRect(8, 8, 240, 80, 40); g.fill();
  g.font = '600 48px system-ui, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#f6efe2';
  g.fillText(n > 1 ? `👀 ${n}` : '👀', 128, 50);
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace;
  w.eye = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, depthTest: false, transparent: true, sizeAttenuation: false }));
  w.eye.scale.set(0.09, 0.034, 1); w.eye.position.set(0, 3.15, 0); w.eye.renderOrder = 5;   // same size on screen, near or far
  w.obj.add(w.eye);
}
function setWatched(toId, fromId, fromName, on) {
  if (!watchers.has(toId)) watchers.set(toId, new Map());
  const m = watchers.get(toId);
  if (on) m.set(fromId, fromName); else m.delete(fromId);
  const target = toId === WORLD.id ? player : peers.get(toId);
  if (target) eyeTag(target, m.size);
  if (toId === WORLD.id && on) toast(`👀 ${fromName} is watching you`);
}

// arrows at the screen edge for friends (and the next step) you can't see
const edgeEls = new Map();
function edgeArrow(key, pos3, label, goal, onTap) {
  let el = edgeEls.get(key);
  if (!el) {
    el = document.createElement('button'); el.className = 'edge' + (goal ? ' goal' : '');
    el.innerHTML = '<i></i><span></span>';
    el.addEventListener('click', () => onTap());
    $('edges').append(el); edgeEls.set(key, el);
  }
  el.dataset.seen = '1';
  const v = pos3.clone().project(camera), behind = v.z > 1;
  let x = behind ? -v.x : v.x, y = behind ? -v.y : v.y;
  const onScreen = !behind && Math.abs(x) < 0.92 && Math.abs(y) < 0.86;
  if (onScreen) { el.hidden = true; return; }
  const k = 0.88 / Math.max(Math.abs(x) / 0.92, Math.abs(y) / 0.78, 1e-3);
  if (behind || Math.abs(x) > 0.92 || Math.abs(y) > 0.78) { x *= k; y *= k; }
  el.hidden = false;
  el.style.left = ((x + 1) / 2 * innerWidth) + 'px';
  el.style.top = ((1 - y) / 2 * innerHeight) + 'px';
  el.querySelector('i').style.transform = `rotate(${Math.atan2(x, y)}rad)`;
  el.querySelector('span').textContent = label;
}
function pointersUpdate(dt) {
  if (!player) return;
  for (const el of edgeEls.values()) el.dataset.seen = '';
  for (const [id, w] of peers) if (w) {
    const d = Math.round(Math.hypot(w.x - player.x, w.y - player.y));
    if (d < 8) continue;                     // right next to you: no arrow needed
    edgeArrow('p' + id, headOf(w), `${w.name || 'friend'} ${d} m`, false, () => goTo(w.x, w.y));
  }
  if ((goalT -= dt) <= 0) { goalT = 1.5; goalCache = stepGoal(); showSteps(); }
  const g = goalCache, mini = $('steps').classList.contains('mini');
  goalMark.visible = !!g && !mini && camMode === 'follow';
  if (g && !mini) {
    const y = groundAt(g[0], g[1]);
    goalMark.position.set(g[0], y + (g[2] ?? 3.2) + Math.sin(performance.now() / 300) * 0.25, -g[1]);
    goalMark.rotation.y += dt * 1.5;
    if (Math.hypot(g[0] - player.x, g[1] - player.y) > 4) edgeArrow('goal', goalMark.position, 'next step', true, () => goTo(g[0], g[1]));
  }
  for (const el of edgeEls.values()) if (!el.dataset.seen) el.hidden = true;
}

// ---------------------------------------------------------------- the square: a well in the middle, benches to sit and chat
function bigTreeGeom() {                      // an ancient village tree: squat gnarled trunk, buttress roots, huge sideways limbs, a wide crown
  const T = new THREE.Color('#7d5a43'), TD = new THREE.Color('#5e4332'), MOSS = new THREE.Color('#7f9a4a');
  const col = new THREE.Color('#7ea446'), parts = [];
  for (let k = 0; k < 5; k++) {                                            // the trunk: several twisted strands grown together
    const a = k / 5 * Math.PI * 2, r = 0.9;
    parts.push(limb(Math.cos(a) * r, -0.4, Math.sin(a) * r, Math.cos(a + 1.1) * 0.7, 6.8, Math.sin(a + 1.1) * 0.7, 1.35, 0.85, k % 2 ? T : TD));
  }
  for (let k = 0; k < 7; k++) {                                            // burls on the bark
    const a = rr(0, 6.28), y = rr(1.2, 5.5);
    parts.push(paint(at(lumpy(new THREE.IcosahedronGeometry(rr(0.45, 0.75), 0), 0.12), Math.cos(a) * 1.75, y, Math.sin(a) * 1.75), TD, 0.06));
  }
  const HOL = new THREE.Color('#3d2b20');                                 // a small arched hollow, sunk into the bark
  parts.push(paint(at(new THREE.CylinderGeometry(0.42, 0.5, 1.0, 7).scale(1, 1, 0.3), 0, 0.55, 1.5), HOL, 0.04));
  parts.push(paint(at(new THREE.SphereGeometry(0.42, 7, 4, 0, Math.PI * 2, 0, Math.PI / 2).scale(1, 0.9, 0.3), 0, 1.05, 1.5), HOL, 0.04));
  for (let k = 0; k < 9; k++) {                                            // thick buttress roots
    const a = k / 9 * Math.PI * 2 + 0.2, r = rr(3.6, 4.8);
    parts.push(limb(Math.cos(a) * 1.3, 1.2, Math.sin(a) * 1.3, Math.cos(a) * r, -0.25, Math.sin(a) * r, 0.75, 0.15, k % 2 ? T : TD));
  }
  const tips = [];
  for (let k = 0; k < 6; k++) {                                            // huge limbs: out sideways first, then up
    const a = k / 6 * Math.PI * 2 + 0.5, y0 = rr(5.2, 6.6), r1 = rr(5.5, 7.0), r2 = rr(9.0, 11.0);
    const mid = [Math.cos(a) * r1, y0 + rr(0.6, 1.6), Math.sin(a) * r1];
    const end = [Math.cos(a + 0.15) * r2, y0 + rr(3.8, 5.2), Math.sin(a + 0.15) * r2];
    parts.push(limb(Math.cos(a) * 0.6, y0, Math.sin(a) * 0.6, ...mid, 0.85, 0.5, T));
    parts.push(limb(...mid, ...end, 0.5, 0.22, T));
    parts.push(paint(at(box(1.8, 0.12, 0.7), mid[0] * 0.55, y0 + 0.85, mid[2] * 0.55, 0, -a, 0.1), MOSS, 0.08));   // moss on the limb
    tips.push(end, [Math.cos(a - 0.35) * r1 * 1.05, mid[1] + 2.2, Math.sin(a - 0.35) * r1 * 1.05]);
    if (k === 2) parts.push(limb(...mid, mid[0] * 1.35, mid[1] + 3.4, mid[2] * 1.35 + 1, 0.16, 0.05, new THREE.Color('#9a8a78')));   // an old dead branch
  }
  for (const [x, y, z] of tips) parts.push(clump(x, y + 1.0, z, rr(3.2, 4.2), col, 0.72, 0.12));   // a wide crown, broader than tall
  for (const [x, z] of [[0, 0], [3.5, 2.5], [-3.5, -2.0], [2.0, -4.0], [-2.5, 3.8]]) parts.push(clump(x, 14.0, z, rr(4.0, 4.8), col, 0.7, 0.12));
  return { geom: mergeGeometries(parts), tips: tips.filter((_, i) => i % 2 === 0) };
}
function benchGeom(len = 1.9, back = true) {   // a real bench: two seat boards, two leg frames with a rail, a stretcher, a backrest
  const W = C.plank, D = C.wood_dark, P = [];
  for (const z of [-0.1, 0.1]) P.push(paint(at(box(len, 0.05, 0.18), 0, 0.455, z, 0, 0, rr(-0.01, 0.01)), W, 0.06));
  for (const x of [-len / 2 + 0.22, len / 2 - 0.22]) {
    for (const z of [-0.16, 0.16]) P.push(paint(at(box(0.07, 0.43, 0.07), x, 0.215, z), D, 0.04));
    P.push(paint(at(box(0.07, 0.06, 0.4), x, 0.405, 0), D, 0.04));        // under the seat
    P.push(paint(at(box(0.06, 0.06, 0.34), x, 0.12, 0), D, 0.04));        // low rail
  }
  P.push(paint(at(box(len - 0.44, 0.06, 0.06), 0, 0.12, 0), D, 0.04));   // stretcher between the frames
  if (back) {
    for (const x of [-len / 2 + 0.22, len / 2 - 0.22]) P.push(paint(at(box(0.07, 0.5, 0.07), x, 0.7, 0.2, -0.12, 0, 0), D, 0.04));
    for (const y of [0.72, 0.9]) P.push(paint(at(box(len - 0.1, 0.12, 0.04), 0, y, 0.22 + (y - 0.6) * 0.12, -0.12, 0, 0), W, 0.06));
  }
  return mergeGeometries(P);
}
function buildSquare(st) {
  if (!st) return;
  const g = new THREE.Group();
  const { geom, tips } = bigTreeGeom();
  const tree = new THREE.Mesh(geom, SEE);                                  // fades when it's between you and the camera
  tree.castShadow = tree.receiveShadow = true;
  g.add(tree);
  const P = [];
  for (const [lx, ly] of [[-8.5, 7.0], [8.5, 7.0], [-8.5, -7.0], [8.5, -7.0]]) {     // benches further out, backs to the edge, facing the tree
    P.push(at(benchGeom(1.9, true), lx, 0, -ly, 0, Math.atan2(lx, -ly), 0));
  }
  const bench = new THREE.Mesh(mergeGeometries(P), SEE);
  bench.castShadow = bench.receiveShadow = true;
  g.add(bench);
  const glow = new THREE.MeshBasicMaterial({ color: '#ffd27a' });          // lanterns hanging from the branches
  tips.forEach(([x, y, z], i) => {
    if (i % 2) return;
    const hx = x * 0.62, hz = z * 0.62, hy = y - 3.2;
    const rope = new THREE.Mesh(new THREE.BoxGeometry(0.03, 1.4, 0.03), MAT); rope.position.set(hx, hy + 0.9, hz); g.add(rope);
    const lamp = new THREE.Mesh(paint(at(box(0.32, 0.4, 0.32), 0, 0, 0), C.iron, 0.04), MAT); lamp.position.set(hx, hy, hz); g.add(lamp);
    const light = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.26, 0.22), glow); light.position.set(hx, hy, hz); light.scale.set(1.02, 1, 1.02); g.add(light);
  });
  g.position.set(st.x, st.level, -st.y);
  g.rotation.y = st.yaw;
  scene.add(g);
  const [wx, wy] = siteToIsland(st, 0, 0);
  addObstacle(wx, wy, 3.4, 'prop');                                        // the trunk and roots (the round bench sits around them)
  for (const [lx, ly] of [[-8.5, 7.0], [8.5, 7.0], [-8.5, -7.0], [8.5, -7.0]]) addObstacle(...siteToIsland(st, lx, ly), 0.7, 'prop');
}

// ---------------------------------------------------------------- the district: a named street with building plots
function textBoard(text, w, h) {               // a painted wooden board with words on it
  const c = document.createElement('canvas'); c.width = 512; c.height = Math.round(512 * h / w);
  const g = c.getContext('2d');
  g.fillStyle = '#b88a5a'; g.fillRect(0, 0, c.width, c.height);
  g.fillStyle = 'rgba(80,50,30,.25)'; for (let i = 1; i < 4; i++) g.fillRect(0, c.height * i / 4, c.width, 3);
  g.fillStyle = '#3b2a1e'; g.font = `600 ${Math.round(c.height * 0.48)}px Georgia, serif`; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.fillText(text, c.width / 2, c.height / 2 + 4);
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace;
  return new THREE.Mesh(new THREE.BoxGeometry(w, h, 0.07), [MAT, MAT, MAT, MAT, new THREE.MeshStandardMaterial({ map: tex, roughness: 0.9 }), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.9 })]);
}
const plotMarks = new Map();
function signpost(x, y, yaw, text, w, h, postH) {
  const g = new THREE.Group();
  g.add(new THREE.Mesh(paint(at(box(0.14, postH, 0.14), 0, postH / 2, 0), C.wood_dark, 0.05), MAT));
  const b = textBoard(text, w, h); b.position.set(0, postH - h / 2 - 0.05, 0.1); g.add(b);
  g.position.set(x, groundAt(x, y), -y); g.rotation.y = yaw;
  g.traverse(o => { o.castShadow = true; });
  scene.add(g);
  return g;
}
function buildDistrict() {
  const pts = []; for (let v = -29; v <= 29; v += 2) pts.push(districtXY(0, v));
  ribbon(pts, 3.4, C.path, 0.07);                                              // the street
  const link = []; for (let u = -44; u <= 0; u += 2) link.push(districtXY(u, 0));
  ribbon(link, 3.0, C.path, 0.07);                                             // and the lane to the island
  const [sx, sy] = districtXY(-3, -2.6);
  const toward = districtXY(-10, -2.6);
  signpost(sx, sy, Math.atan2(toward[0] - sx, -(toward[1] - sy)), STREET, 2.0, 0.5, 2.3);   // faces people arriving from the island
  for (const p of PLOTS) {
    const g = new THREE.Group(), P = [], fp = [HUT_FP[0] - 0.8, HUT_FP[1] - 0.8, HUT_FP[2] + 0.8, HUT_FP[3] + 0.8];
    const corners = [[fp[0], fp[1]], [fp[2], fp[1]], [fp[2], fp[3]], [fp[0], fp[3]]];
    for (const [lx, ly] of corners) P.push(paint(at(box(0.12, 0.75, 0.12), lx, 0.37, -ly, 0, 0, rr(-0.06, 0.06)), C.wood_dark, 0.05));
    for (let k = 0; k < 4; k++) {
      const [ax, ay] = corners[k], [bx, by] = corners[(k + 1) % 4];
      if (k === 0) continue;                                                   // the street side stays open
      const len = Math.hypot(bx - ax, by - ay);
      P.push(paint(at(box(len, 0.03, 0.03), (ax + bx) / 2, 0.5, -(ay + by) / 2, 0, -Math.atan2(by - ay, bx - ax), 0), new THREE.Color('#d8c49a'), 0.03));
    }
    g.add(new THREE.Mesh(mergeGeometries(P), MAT));
    const sign = textBoard(`Plot ${p.n}`, 0.8, 0.32); sign.position.set(fp[0] + 0.4, 0.95, -fp[1] + 0.05); g.add(sign);
    const post = new THREE.Mesh(paint(at(box(0.08, 1.1, 0.08), fp[0] + 0.4, 0.55, -fp[1]), C.wood_dark, 0.05), MAT); g.add(post);
    g.position.set(p.x, groundAt(p.x, p.y), -p.y); g.rotation.y = p.yaw;
    g.traverse(o => { o.castShadow = true; });
    scene.add(g);
    plotMarks.set(p.n, g);
  }
  refreshPlots();
}
async function addLanterns() {                // warm lights along the places people meet and walk at night
  const spots = [];
  const sq = SQUARE.site;
  for (const [lx, ly] of [[-10.5, -10.5], [10.5, -10.5], [-10.5, 10.5], [10.5, 10.5]]) spots.push(siteToIsland(sq, lx, ly));   // square corners
  for (let v = -24; v <= 24; v += 12) spots.push(districtXY(v % 24 === 0 ? 2.4 : -2.4, v));              // along Willow Lane, alternating sides
  spots.push(districtXY(-22, 2.2), districtXY(-36, -2.2));                                                  // the lane back to the island
  for (const b of bridges) {                                                                                // both ends of the bridge
    const a = b.rot * Math.PI / 180;
    for (const t of [-6.4, 6.4]) spots.push([b.x + Math.cos(a) * t - Math.sin(a) * 1.9, b.y + Math.sin(a) * t + Math.cos(a) * 1.9]);
  }
  const before = campLights.length;
  for (const [x, y] of spots) {
    const [fx, fy] = freeSpot(x, y);
    await placeProp('lantern_post', fx, fy, rr(0, 6.28), null, 0.35);
  }
  for (const l of campLights.splice(before)) scene.remove(l);   // glowing glass only: real lights are costly on phones
}
function refreshPlots() { for (const p of PLOTS) { const g = plotMarks.get(p.n); if (g) g.visible = !plotTaken(p); } }

// ---------------------------------------------------------------- workshop: an open shed where you buy tools
let workshopObj = null;

let pressRig = null, shopping = false, buying = false;
async function buildForge() {
  const x = CAMP.x + 8.5, y = CAMP.y - 8.5;
  const { scene: shop } = await loader.loadAsync('./workshop.glb');
  shop.position.set(x, groundAt(x, y), -y);
  shop.rotation.y = Math.PI;
  shop.userData.what = 'workshop';
  shop.userData.spot = [x + 1.35, y + 3.6];
  shop.traverse(m => {
    if (!m.isMesh) return;
    m.castShadow = m.receiveShadow = true;
    if (m.material.map) m.material.map.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy());
  });
  const ram = new THREE.Group();
  ram.position.set(0, 1.96, 1.98);
  function piece(w, h, z, offset, color) {
    const mesh = new THREE.Mesh(new THREE.BoxGeometry(w, h, z),
      new THREE.MeshStandardMaterial({ color, metalness: .42, roughness: .42 }));
    mesh.position.y = offset;
    mesh.castShadow = true;
    ram.add(mesh);
  }
  piece(.17, 1.4, .17, .85, 0x997257);
  piece(.5, .32, .41, .16, 0x354153);
  piece(.53, .075, .43, .22, 0xf2a438);
  shop.add(ram);
  const sparks = new THREE.InstancedMesh(new THREE.OctahedronGeometry(.034),
    new THREE.MeshBasicMaterial({ color: 0xffb633 }), 20);
  sparks.visible = false;
  sparks.frustumCulled = false;
  shop.add(sparks);
  pressRig = { ram, sparks, speed: 0, phase: 'idle', age: 0, bursts: [], transform: new THREE.Object3D() };
  for (let i = -2.4; i < 2.5; i += .96)
    for (let j = -1.65; j < 1.8; j += .82) addObstacle(x + i, y + j, .59, 'forge');
  addObstacle(x, y + 2, .5, 'forge');
  scene.add(shop);
  workshopObj = shop;
}
function strikeForge() {
  if (!pressRig) return;
  pressRig.phase = 'fall';
  pressRig.speed = 0;
  pressRig.ram.position.y = 1.96;
}
function updateForge(dt) {
  const r = pressRig;
  if (!r || (r.phase === 'idle' && !r.sparks.visible)) return;
  const p = r.ram.position;
  // Substep the guided hammer to keep contact stable at low frame rates.
  for (let time = dt; time > 0; time -= 1 / 120) {
    const h = Math.min(time, 1 / 120);
    if (r.phase === 'lift') {
      p.y = Math.min(1.96, p.y + h * 1.55);
      if (p.y >= 1.96) r.phase = 'idle';
    } else if (r.phase === 'fall') {
      r.speed -= 9.81 * h;
      p.y += r.speed * h;
      if (p.y <= 1.1) {
        p.y = 1.1;
        if (r.speed < -2) {
          r.age = 0;
          r.sparks.visible = true;
          r.bursts = Array.from({ length: r.sparks.count }, () =>
            new THREE.Vector3(Math.random() * 4 - 2, 1 + Math.random() * 2.6, .35 + Math.random() * 1.6));
        }
        r.speed *= -.24;
        if (r.speed < .28) r.phase = 'lift';
      }
    }
  }
  if (!r.sparks.visible) return;
  const t = r.age += dt, o = r.transform;
  r.bursts.forEach((v, i) => {
    o.position.set(v.x * t, 1.13 + v.y * t - 4.905 * t * t, 2.2 + v.z * t);
    o.scale.setScalar(Math.max(0, 1 - t / .63));
    o.updateMatrix();
    r.sparks.setMatrixAt(i, o.matrix);
  });
  r.sparks.instanceMatrix.needsUpdate = true;
  if (t >= .63) r.sparks.visible = false;
}
function atForge() {
  if (!workshopObj || !player) return false;
  const [x,y] = workshopObj.userData.spot;
  return Math.hypot(player.x - x, player.y - y) <= 3.1;
}

const TERRA = new THREE.Color('#c46a4a'), TERRA_D = new THREE.Color('#a9553b');
function axeGeom() { return mergeGeometries([paint(at(box(0.06, 0.75, 0.06), 0, 0, 0), C.trunk, 0.05), paint(at(box(0.05, 0.16, 0.24), 0, 0.3, 0.1), C.iron, 0.05)]); }
function hammerGeom() { return mergeGeometries([paint(at(box(0.06, 0.6, 0.06), 0, 0, 0), C.trunk, 0.05), paint(at(box(0.12, 0.12, 0.3), 0, 0.28, 0), C.iron, 0.05)]); }
async function buildWorkshop(st) {          // storybook smithy (tools/lowpoly.py workshop()), open side faces the square
  if (!st) return;
  const wb = await placeBuilding(st);
  workshopObj = wb.obj;
  workshopObj.userData.what = 'workshop';
  workshopObj.userData.spot = siteToIsland(st, 0, -3.2);
}
function closeShop() { shopping = false; hutOpen = null; $('shopSheet').hidden = true; }
// your bag: what you carry and what you've collected
function closeBag() { $('bagSheet').hidden = true; $('bagBtn').setAttribute('aria-expanded', 'false'); }
function openBag() {
  closeSheet(); closePlaces(); closeShop();
  const me = WORLD.me, rows = [];
  const row = (text, btn, fn) => { const li = document.createElement('li'); li.append(text); if (btn) { const b = document.createElement('button'); b.textContent = btn; b.addEventListener('click', fn); li.append(b); } rows.push(li); };
  const tools = (me.tools || []).map(t => RULES.tools[t]?.name).filter(Boolean);
  row(`🪓 Tools: ${tools.length ? tools.join(', ') : 'none yet (the workshop sells them)'}`);
  row(`🪵 ${me.carrying === 'wood' ? 'A log of wood (take it to the storehouse)' : 'No wood'}`);
  row(`💐 ${bouquet ? `${bouquet} flower${bouquet > 1 ? 's' : ''} (tap a friend to give them)` : 'No flowers'}`);
  const fish = fishLog.bag || [];
  if (!fish.length) row('🐟 No fish yet (try the fishing platform)');
  fish.forEach((f, i) => row(`🐟 ${f.size} cm ${f.name}`, 'Let go', () => {
    fishLog.bag.splice(i, 1);
    try { localStorage.setItem('together.fish', JSON.stringify(fishLog)); } catch { /* fine */ }
    toast(`Splash! The ${f.name} swims away.`); openBag();
  }));
  if (fishLog.n) row(`⭐ ${fishLog.n} fish caught${fishLog.best ? `, biggest a ${fishLog.best.size} cm ${fishLog.best.name}` : ''}`);
  $('bagList').replaceChildren(...rows);
  $('bagSheet').hidden = false; $('bagBtn').setAttribute('aria-expanded', 'true');
}
$('bagBtn').addEventListener('click', () => ($('bagSheet').hidden ? openBag() : closeBag()));
$('bagClose').addEventListener('click', closeBag);
function openShop() {
  if (!atForge()) return;
  closeSheet(); closePlaces(); closeBag();
  shopping = true; hutOpen = null;
  renderStock();
  $('shopSheet').hidden = false;
}
function renderStock() {
  $('shopTitle').textContent = `Cinder & Cog   ·   ${WORLD.me.coins} coins`;
  const stock = { ...RULES.tools, drink: { price: RULES.drink, name: 'Cider', what: 'Enjoy a drink at the forge' } };
  $('shopList').replaceChildren(...Object.entries(stock).map(([id, t]) => {
    const row = document.createElement('li'), info = document.createElement('span');
    info.style.cssText = 'flex:1;min-width:120px';
    const name = document.createElement('strong'), detail = document.createElement('small');
    name.textContent = t.name;
    detail.style.cssText = 'display:block;color:#705d48;margin-top:3px';
    detail.textContent = t.what;
    info.append(name, detail);
    const button = document.createElement('button');
    const owned = WORLD.me.tools?.includes(id), short = t.price - WORLD.me.coins;
    button.textContent = owned ? 'Owned' : short > 0 ? `Need ${short} more` : `Buy · ${t.price} coins`;
    button.disabled = buying || owned || short > 0;
    button.setAttribute('aria-label', t.name + ' · ' + button.textContent);
    if (button.disabled) button.style.background = '#e3d6c1';
    if (short > 0 && !owned) name.textContent += ` · ${t.price} coins`;
    button.addEventListener('click', async () => {
      if (!shopping || buying || !atForge() || WORLD.me.tools?.includes(id) || WORLD.me.coins < t.price) return;
      buying = true;
      renderStock();
      try {
        const coins = await (id === 'drink' ? WORLD.drink() : WORLD.buyTool(id));
        if (coins == null) return toast('Purchase unavailable. Check your balance and try again.');
        refreshHud();
        if (id === 'drink') {
          act(player, 'drink', 3.2);
          WORLD.sendAct('drink');
          toast('Cheers! Enjoy your cider.');
        } else {
          strikeForge();
          act(player, 'cheer', 1.2);
          holdTool(player, id, 2);
          toast(`${t.name} added to your bag. ${t.what}.`);
        }
      } catch (error) {
        console.warn('Workshop purchase', error);
        toast('Check your bag and balance before retrying.');
      } finally {
        buying = false;
        if (shopping) renderStock();
      }
    });
    row.append(info, button);
    return row;
  }));
}
$('shopClose').addEventListener('click', closeShop);
// your own home: upgrade it, or remove it (half the coins back)
let hutOpen = null;                       // id of the home in the panel
function openHut(bb) {
  closeShop(); closeSheet(); closePlaces(); closeBag();
  const b = WORLD.buildings.find(o => o.id === bb.id);
  if (!b) return;
  hutOpen = b.id;
  const now = HOMES[bb.site.homeLevel], next = HOMES[b.level + 1], busy = b.doneAt - Date.now();
  $('shopTitle').textContent = `Your ${now.name.toLowerCase()} · level ${bb.site.homeLevel} of ${Object.keys(HOMES).length}`;
  const row = (title, text, button) => {
    const li = document.createElement('li'), info = document.createElement('span'), name = document.createElement('strong'), detail = document.createElement('small');
    info.style.cssText = 'flex:1;min-width:120px';
    detail.style.cssText = 'display:block;color:#705d48;margin-top:3px';
    name.textContent = title; detail.textContent = text;
    info.append(name, detail); li.append(info);
    if (button) li.append(button);
    return li;
  };
  const rows = [];
  if (busy > 0) {
    const s = Math.ceil(busy / 1000);
    rows.push(row(`${HOMES[b.level].name} under construction`, `Ready in about ${s > 90 ? Math.ceil(s / 60) + ' minutes' : s + ' seconds'}. You can walk away, it finishes by itself.`));
  } else if (next) {
    const up = document.createElement('button');
    const coins = next.coins - WORLD.me.coins, wood = next.wood - WORLD.village.wood;
    up.textContent = coins > 0 ? `Need ${coins} more coins` : wood > 0 ? `Need ${wood} more wood` : 'Upgrade';
    up.disabled = coins > 0 || wood > 0;
    if (up.disabled) up.style.background = '#e3d6c1';
    up.dataset.upgrade = '';
    up.addEventListener('click', async () => {
      up.disabled = true;
      try {
        await WORLD.upgrade(b.id, b.level + 1);
        closeShop();
        toast(`The builders are on it. Your ${next.name.toLowerCase()} is ready in ${next.buildMs / 60000} min.`);
      } catch (e) {
        toast(e.message);
        if (hutOpen === b.id) openHut(bb);
      }
      refreshHud();
    });
    rows.push(row(`Upgrade to a ${next.name.toLowerCase()}`, `${next.coins} coins from you, ${next.wood} wood from the storehouse, ${next.buildMs / 60000} min`, up));
  } else rows.push(row('Top level', 'Your home can\'t get any grander.'));
  const rm = document.createElement('button');
  rm.dataset.remove = '';
  rm.textContent = 'Remove';
  rm.addEventListener('click', async () => {
    if (rm.textContent === 'Remove') { rm.textContent = 'Yes, remove'; return; }
    const coins = await WORLD.removeBuilding(b.id);
    closeShop();
    if (coins == null) return toast('That didn\'t go through. Try again.');
    removeHut(b.id);
    toast(`Your home is gone. +${HOMES[b.level].back} coins.`);
    refreshHud();
  });
  rows.push(row('Remove this home', `You get ${HOMES[b.level].back} coins back`, rm));
  $('shopList').replaceChildren(...rows);
  $('shopSheet').hidden = false;
}
function takeDown(bb) {                   // the model and everything that came with it
  scene.remove(bb.obj, ...bb.lights);
  for (const l of bb.lights) campLights.splice(campLights.indexOf(l), 1);
  buildings.splice(buildings.indexOf(bb), 1);
  for (let k = smokers.length - 1; k >= 0; k--) if (smokers[k].obj === bb.obj) { smokers[k].puffs.forEach(p => scene.remove(p.m)); smokers.splice(k, 1); }
  bb.obj.traverse(n => { const f = floors.indexOf(n); if (f >= 0) floors.splice(f, 1); });
  removeObstacles(o => o[3] === 'wall:' + bb.id);
  const si = SITES.findIndex(st => st.id === bb.id); if (si >= 0) SITES.splice(si, 1);
}
function removeHut(id) {
  upgrading.delete(id);
  const bb = buildings.find(b => b.id === id);
  if (!bb) return;
  takeDown(bb);
  buildNav();
  refreshPlots();
}
function holdTool(w, kind, secs) {            // show the tool in your hand for a while
  if (!w.held) { w.held = {}; }
  if (!w.held[kind]) { w.held[kind] = new THREE.Mesh(kind === 'axe' ? axeGeom() : hammerGeom(), MAT); (w.parts.arm_R || w.obj).add(w.held[kind]); w.held[kind].position.set(0, -0.6, 0.12); w.held[kind].rotation.x = 1.4; }
  w.held[kind].visible = true;
  clearTimeout(w.held[kind].timer);
  w.held[kind].timer = setTimeout(() => { w.held[kind].visible = false; }, secs * 1000);
}

// ---------------------------------------------------------------- places: waystones you can walk or teleport to
const waystones = [], PLACES = [];
const STONE = mergeGeometries([
  paint(at(new THREE.CylinderGeometry(0.32, 0.42, 1.3, 6), 0, 0.65, 0), C.rock, 0.06),
  paint(at(new THREE.CylinderGeometry(0.5, 0.55, 0.2, 6), 0, 0.1, 0), C.rock_dark, 0.04)]);
const GEM = new THREE.MeshBasicMaterial({ color: '#a8e6ff' });
function freeSpot(x, y) {                       // nearest spot you can stand on
  for (let rad = 0; rad < 10; rad += 0.75) for (let k = 0; k < 12; k++) {
    const a = k / 12 * Math.PI * 2, px = x + Math.cos(a) * rad, py = y + Math.sin(a) * rad;
    if (!blocked(px, py, heightAt(px, py).h)) return [px, py];
    if (!rad) break;
  }
  return [x, y];
}
function addPlace(name, x, y, opts = {}) {
  const [px, py] = freeSpot(x, y);
  const place = { name, x: px, y: py, hidden: !!opts.hidden, clue: opts.clue };
  PLACES.push(place);
  if (opts.stone === false) return;
  const [sx, sy] = freeSpot(px + 1.2, py + 1.2);
  const g = new THREE.Group();
  g.add(new THREE.Mesh(STONE, MAT));
  const gem = new THREE.Mesh(new THREE.OctahedronGeometry(0.18, 0), GEM); gem.position.y = 1.55; gem.name = 'gem'; g.add(gem);
  g.position.set(sx, groundAt(sx, sy) - 0.05, -sy);
  g.traverse(o => { o.castShadow = true; });
  g.userData.what = 'waystone'; g.userData.spot = [px, py];
  g.visible = !place.hidden;
  place.stone = g;
  scene.add(g); waystones.push(g);
}
function buildPlaces() {
  if (!VILLAGE) {
    if (storeObj) addPlace('Storehouse', ...storeObj.userData.spot, { stone: false });
    if (workshopObj) addPlace('Workshop', ...workshopObj.userData.spot, { stone: false });
    return;
  }
  const T = tavernB.obj;
  addPlace('Village square', ...siteToIsland(SQUARE.site, 0, -10));   // at the edge, clear of the big tree's roots
  addPlace('Tavern', ...localToIsland(T, -1.2, -7));
  addPlace(STREET + ' (building plots)', ...districtXY(-4, 0));
  if (storeObj) addPlace('Storehouse', ...storeObj.userData.spot, { stone: false });
  if (workshopObj) addPlace('Workshop', ...workshopObj.userData.spot, { stone: false });
  for (const b of bridges) addPlace('Bridge', ...freeSpot(b.x + Math.cos(b.rot * Math.PI / 180) * 7.5, b.y + Math.sin(b.rot * Math.PI / 180) * 7.5));
  for (const f of fishingSpots) addPlace('Fishing spot', f.sp.x - Math.cos(f.a) * 2.5, f.sp.y - Math.sin(f.a) * 2.5);
  for (const sp of L.spots || []) {
    if (sp.kind === 'lookout rock') addPlace('Lookout rock', sp.x + 6, sp.y);
    if (sp.kind === 'cave') {
      const mouth = caveMouth(sp);                                  // the nearest spot you can really walk to
      buildCaveMouth(mouth, sp);
      addPlace('Hidden cave', mouth.x, mouth.y, { hidden: !localStorage.getItem('together.cave'), clue: 'under the big mountain' });
    }
  }
}
// the hidden cave: a reachable mouth, glowing crystals that sparkle when you're near, and a hint
function reachableFrom(x, y) {               // every walkable nav cell you can get to from here (flood fill)
  const W = NAV.w, seen = new Uint8Array(NAV.w * NAV.h), [i0, j0] = cellOf(x, y), q = [j0 * W + i0];
  seen[q[0]] = 1;
  while (q.length) {
    const n = q.pop(), i = n % W, j = (n - i) / W, h = NAV.height[n];
    for (const [di, dj] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
      const a = i + di, b = j + dj, m = b * W + a;
      if (a < 0 || b < 0 || a >= W || b >= NAV.h || seen[m] || !NAV.walk[m] || Math.abs(NAV.height[m] - h) > 0.9) continue;
      seen[m] = 1; q.push(m);
    }
  }
  return seen;
}
function caveMouth(sp) {
  const seen = reachableFrom(...siteToIsland(SQUARE.site, 0, -10));
  let best = null, bd = 1e9;
  for (let rad = 3; rad <= 40; rad += 1) for (let k = 0; k < 24; k++) {
    const a = k / 24 * Math.PI * 2, x = sp.x + Math.cos(a) * rad, y = sp.y + Math.sin(a) * rad, [i, j] = cellOf(x, y);
    if (i < 0 || j < 0 || i >= NAV.w || j >= NAV.h || !seen[j * NAV.w + i]) continue;
    const d = Math.hypot(x - sp.x, y - sp.y); if (d < bd) { bd = d; best = { x, y }; }
    if (best && rad > bd + 2) break;
  }
  best = best || { x: sp.x + 4, y: sp.y };
  best.face = Math.atan2(sp.x - best.x, -(sp.y - best.y));       // the opening looks back down at where you stand
  return best;
}
let caveSparkle = null;
function buildCaveMouth(m, sp) {
  const ax = m.x + (sp.x - m.x) / (Math.hypot(sp.x - m.x, sp.y - m.y) || 1) * 3.2, ay = m.y + (sp.y - m.y) / (Math.hypot(sp.x - m.x, sp.y - m.y) || 1) * 3.2;
  const g = new THREE.Group(), P = [];
  P.push(paint(at(new THREE.CylinderGeometry(1.25, 1.25, 0.5, 10, 1, false, 0, Math.PI).rotateX(Math.PI / 2).rotateZ(Math.PI / 2).rotateY(Math.PI / 2), 0, 0.05, -0.1), new THREE.Color('#141012'), 0.02));   // the dark way in
  P.push(paint(at(box(2.5, 1.2, 0.5), 0, -0.55, -0.1), new THREE.Color('#141012'), 0.02));
  for (let k = 0; k <= 8; k++) {                                   // a rough rock arch round it
    const a = Math.PI * k / 8, rad = 1.75;
    P.push(paint(at(lumpy(new THREE.IcosahedronGeometry(rr(0.55, 0.8), 0), 0.12), Math.cos(a) * rad, Math.sin(a) * rad * 1.05 - 0.2, 0.2), C.rock_dark, 0.07, C.moss, 0.6));
  }
  for (let k = 0; k < 6; k++) P.push(paint(at(lumpy(new THREE.IcosahedronGeometry(rr(1.0, 1.6), 0), 0.12), rr(-2.4, 2.4), rr(1.6, 2.6), rr(-1.2, -0.2)), C.rock, 0.07, C.moss, 0.55));   // rock above, mossy
  const rock = new THREE.Mesh(mergeGeometries(P), MAT); rock.castShadow = rock.receiveShadow = true; g.add(rock);
  const glow = new THREE.MeshBasicMaterial({ color: '#9fe8ff' }), glow2 = new THREE.MeshBasicMaterial({ color: '#d9a8ff' });
  caveSparkle = [];
  for (let k = 0; k < 7; k++) {                                    // crystals and little mushrooms at the mouth
    const c = new THREE.Mesh(new THREE.OctahedronGeometry(rr(0.12, 0.22), 0), k % 2 ? glow : glow2);
    c.scale.y = 2; c.position.set(rr(-1.3, 1.3), -0.85 + rr(0, 0.2), rr(0.1, 0.9)); c.rotation.z = rr(-0.4, 0.4);
    g.add(c); caveSparkle.push(c);
  }
  for (let k = 0; k < 4; k++) {
    const mm = new THREE.Mesh(mergeGeometries([paint(at(new THREE.CylinderGeometry(0.03, 0.04, 0.18, 5), 0, 0.09, 0), C.flower_white, 0.02), paint(at(new THREE.SphereGeometry(0.11, 6, 3, 0, Math.PI * 2, 0, Math.PI / 2), 0, 0.17, 0), new THREE.Color('#e8735a'), 0.04)]), MAT);
    mm.position.set(rr(-1.6, 1.6), -1.0, rr(0.3, 1.2)); g.add(mm);
  }
  g.position.set(ax, groundAt(ax, ay) + 1.0, -ay);
  g.rotation.y = m.face + Math.PI;
  scene.add(g);
  addObstacle(ax, ay, 1.6, 'prop');
  caveSparkle.at = [ax, ay];
}
function caveHint(pl) {
  const dx = pl.x - player.x, dy = pl.y - player.y, d = Math.hypot(dx, dy);
  const dirs = ['north', 'north-east', 'east', 'south-east', 'south', 'south-west', 'west', 'north-west'];
  const dir = dirs[(Math.round(Math.atan2(dx, dy) / (Math.PI / 4)) + 8) % 8];
  const far = d > 120 ? 'far away' : d > 60 ? 'a good walk away' : d > 25 ? 'not far now' : 'very close!';
  toast(`Something hidden lies to the ${dir}, ${pl.clue ? pl.clue + ', ' : ''}${far}. Look for a glow in the rocks.`, 6000);
}
function discoverPlaces() {                     // the hidden cave shows up in Places once you've found it
  for (const pl of PLACES) if (pl.hidden && Math.hypot(pl.x - player.x, pl.y - player.y) < 9) {
    pl.hidden = false; if (pl.stone) pl.stone.visible = true;
    try { localStorage.setItem('together.cave', '1'); } catch { /* fine */ }
    toast(`You found the ${pl.name.toLowerCase()}! It's in Places now.`);
    act(player, 'cheer', 1.2);
  }
}
function closePlaces() { $('placeSheet').hidden = true; $('placesBtn').setAttribute('aria-expanded', 'false'); }
function openPlaces() {
  closeShop(); closeSheet();
  const list = $('placeList');
  list.replaceChildren(...PLACES.map(pl => {
    const li = document.createElement('li');
    if (pl.hidden) {
      li.append('??? Something hidden (explore to find it)');
      const hb = document.createElement('button'); hb.textContent = 'Hint';
      hb.addEventListener('click', () => { closePlaces(); caveHint(pl); });
      li.append(hb);
      return li;
    }
    li.append(`${pl.name} · ${Math.round(Math.hypot(pl.x - player.x, pl.y - player.y))} m`);
    const two = document.createElement('span'); two.className = 'two';
    const walk = document.createElement('button'); walk.textContent = 'Walk';
    walk.addEventListener('click', () => {
      closePlaces();
      if (pl.name === 'Workshop' && workshopObj) {
        task = { kind: 'workshop', at: workshopObj.userData.spot, near: 1.4 };
        playerView();
        player.walkTo(...task.at);
      } else goTo(pl.x, pl.y);
    });
    const tp = document.createElement('button'); tp.textContent = 'Teleport';
    tp.addEventListener('click', () => { closePlaces(); teleport(pl.x, pl.y, pl.name); });
    two.append(walk, tp); li.append(two);
    return li;
  }));
  $('placeSheet').hidden = false;
  $('placesBtn').setAttribute('aria-expanded', 'true');
}
$('placesBtn').addEventListener('click', () => ($('placeSheet').hidden ? openPlaces() : closePlaces()));
function teleport(x, y, name) {
  stopFishing();
  const fade = $('fade');
  fade.style.opacity = 1;
  setTimeout(() => {
    task = null; player.target = null; player.path = [];
    player.x = x; player.y = y; player.yS = null; player.place();
    playerView();
    WORLD.sendPos({ x: +x.toFixed(2), y: +y.toFixed(2), yaw: +player.yaw.toFixed(2), carrying: !!player.carrying });
    fade.style.opacity = 0;
    act(player, 'cheer', 1.0);
    toast(`Welcome to the ${name.toLowerCase()}.`);
  }, 320);
}

// ---------------------------------------------------------------- fishing: cast, wait for a bite, reel in a fish
const FISH = [
  { name: 'perch', col: '#9aa64a', min: 14, max: 30, w: 30 },
  { name: 'trout', col: '#c9a27a', min: 22, max: 45, w: 28 },
  { name: 'carp', col: '#c98a3a', min: 30, max: 70, w: 20 },
  { name: 'pike', col: '#6f8a52', min: 45, max: 95, w: 12 },
  { name: 'old boot', col: '#5a4636', min: 0, max: 0, w: 7 },
  { name: 'golden fish', col: '#f2c14e', min: 10, max: 18, w: 3 },
];
function fishGeom(col) {
  return mergeGeometries([
    paint(at(new THREE.IcosahedronGeometry(0.16, 0).scale(1, 0.8, 2.1), 0, 0, 0), col, 0.06),
    paint(at(new THREE.ConeGeometry(0.13, 0.22, 4).rotateX(-Math.PI / 2), 0, 0, -0.38), col, 0.06)]);
}
const ROD = mergeGeometries([paint(at(new THREE.CylinderGeometry(0.025, 0.04, 2.4, 5), 0, 1.0, 0), C.wood_dark, 0.04)]);
let fishing = null;
const fishLog = (() => { try { return JSON.parse(localStorage.getItem('together.fish')) || { n: 0, best: null }; } catch { return { n: 0, best: null }; } })();
function setRod(w, on) {
  if (on && !w.rod) { w.rod = new THREE.Mesh(ROD, MAT); (w.parts.arm_R || w.obj).add(w.rod); w.rod.position.set(0, -0.5, 0.1); w.rod.rotation.x = 1.75; }
  if (w.rod) w.rod.visible = on;
}
function startFishing(f) {
  if (!f) return;
  if (WORLD.me.carrying) return toast('Put the wood in the storehouse first, then come fishing.');
  stopFishing();
  player.yaw = Math.atan2(Math.cos(f.a), -Math.sin(f.a));
  setRod(player, true);
  const bob = new THREE.Mesh(new THREE.SphereGeometry(0.09, 8, 6), new THREE.MeshStandardMaterial({ color: '#e0503c', roughness: 0.6 }));
  const line = new THREE.Line(new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(), new THREE.Vector3()]), new THREE.LineBasicMaterial({ color: '#eee8dd' }));
  scene.add(bob, line);
  const wy = groundAt(...f.bob) + 0.12;
  fishing = { f, bob, line, t: 0, cast: 0.7, bite: 4 + Math.random() * 6, wy, from: player.obj.position.clone(), x: player.x, y: player.y };
  WORLD.sendAct('fish');
  toast('Fishing… wait for a bite.');
}
function stopFishing(keepRod = false) {
  if (!fishing) return;
  scene.remove(fishing.bob, fishing.line);
  if (fishing.fish) scene.remove(fishing.fish);
  fishing = null;
  if (!keepRod) setRod(player, false);
}
function fishingUpdate(dt) {
  if (!fishing) return;
  const F = fishing;
  if (Math.hypot(player.x - F.x, player.y - F.y) > 0.6) { stopFishing(); WORLD.sendAct('stopfish'); return; }   // walked away
  F.t += dt;
  const arm = player.parts.arm_R;
  const tip = new THREE.Vector3(0, 2.2, 0); player.rod.localToWorld(tip.set(0, 2.2, 0));
  const water = new THREE.Vector3(F.f.bob[0], F.wy, -F.f.bob[1]);
  if (F.t < F.cast) {                                       // the cast: the float flies out in an arc
    const k = F.t / F.cast;
    if (arm) arm.rotation.x = -2.6 + k * 1.6;
    F.bob.position.lerpVectors(tip, water, k); F.bob.position.y += Math.sin(k * Math.PI) * 1.5;
  } else if (!F.caught) {
    if (arm) arm.rotation.x = -1.0;
    const biting = F.t > F.bite;
    F.bob.position.copy(water);
    F.bob.position.y += biting ? -0.12 + Math.sin(F.t * 22) * 0.06 : Math.sin(F.t * 2.4) * 0.025;
    if (biting && !F.told) { F.told = true; say(player, 'A bite!'); }
    if (F.t > F.bite + 0.9) {                               // reel it in
      let r = Math.random() * FISH.reduce((a, b) => a + b.w, 0), kind = FISH[0];
      for (const fk of FISH) { if ((r -= fk.w) < 0) { kind = fk; break; } }
      const size = kind.max ? Math.round(kind.min + Math.random() * (kind.max - kind.min)) : 0;
      F.caught = { kind, size, t: 0 };
      F.fish = new THREE.Mesh(kind.name === 'old boot' ? new THREE.BoxGeometry(0.22, 0.3, 0.42) : fishGeom(kind.col), kind.name === 'old boot' ? new THREE.MeshStandardMaterial({ color: kind.col }) : MAT);
      F.fish.scale.setScalar(kind.max ? 0.7 + size / 80 : 1);
      scene.add(F.fish);
    }
  } else {                                                  // the catch jumps out of the water into your hands
    const C2 = F.caught; C2.t += dt;
    const k = Math.min(1, C2.t / 0.8);
    if (arm) arm.rotation.x = -1.0 - k * 1.4;
    const hand = headOf(player).add(new THREE.Vector3(0, 0.6, 0));
    F.fish.position.lerpVectors(water, hand, k); F.fish.position.y += Math.sin(k * Math.PI) * 1.6;
    F.fish.rotation.set(Math.sin(C2.t * 18) * 0.6, C2.t * 3, Math.PI / 2 * k);
    F.bob.position.copy(F.fish.position);
    if (C2.t > 2.2) {
      const { kind, size } = C2;
      stopFishing();
      act(player, 'cheer', 1.2);
      const what = kind.max ? `a ${size} cm ${kind.name}` : 'an old boot';
      say(player, kind.max ? `${size} cm ${kind.name}!` : 'An old boot…');
      WORLD.sendAct('catch', { text: kind.max ? `${size} cm ${kind.name}!` : 'An old boot…' });
      if (kind.max) {
        fishLog.n++;
        fishLog.bag = [...(fishLog.bag || []), { name: kind.name, size }].slice(-12);   // kept in your bag (the 12 latest)
        const best = !fishLog.best || size > fishLog.best.size;
        if (best) fishLog.best = { size, name: kind.name };
        try { localStorage.setItem('together.fish', JSON.stringify(fishLog)); } catch { /* fine */ }
        toast(`You caught ${what}!${best && fishLog.n > 1 ? ' Your biggest yet!' : ''} Fish caught: ${fishLog.n}. Tap the platform to fish again.`);
      } else toast('Just an old boot. Tap the platform to try again.');
      return;
    }
  }
  const pts = F.line.geometry.attributes.position;
  pts.setXYZ(0, tip.x, tip.y, tip.z); pts.setXYZ(1, F.bob.position.x, F.bob.position.y, F.bob.position.z); pts.needsUpdate = true;
  F.line.geometry.computeBoundingSphere();
}

function playTick(dt) {
  pointersUpdate(dt);
  smokeUpdate(dt);
  fishingUpdate(dt);
  if (caveSparkle && player) {                                     // crystals pulse when you're within 35 m
    const near = Math.hypot(caveSparkle.at[0] - player.x, caveSparkle.at[1] - player.y) < 35, t = performance.now() / 400;
    caveSparkle.forEach((c, k) => { c.rotation.y += dt * 0.8; const sc = near ? 1 + 0.25 * Math.sin(t + k) : 1; c.scale.set(sc, sc * 2, sc); });
  }
  if ((placeT += dt) > 1) { placeT = 0; discoverPlaces(); for (const g of waystones) { const gm = g.getObjectByName('gem'); if (gm) gm.rotation.y += 0.5; } }
  separate();
  for (const w of peers.values()) if (w) w.update(dt);
  for (let i = falling.length - 1; i >= 0; i--) {     // trees toppling (or growing back)
    const f = falling[i];
    f.k += dt * (f.grow ? 0.5 : 2.5);
    f.sl.grow = f.grow ? Math.min(1, 0.2 + f.k) : Math.max(0, 1 - f.k);
    if (!f.grow && f.sl.grow <= 0) { f.sl.hidden = true; f.sl.grow = 1; }
    settle(f.mesh, sl => sl === f.sl);
    if (f.grow ? f.sl.grow >= 1 : f.sl.hidden) falling.splice(i, 1);
  }
  for (let i = constructing.length - 1; i >= 0; i--) {   // huts going up
    const c = constructing[i], k = Math.min(1, (Date.now() - c.start) / Math.max(1, c.end - c.start));
    c.obj.scale.y = 0.05 + 0.95 * (1 - (1 - k) ** 2);
    if (k >= 1) { c.obj.scale.y = 1; constructing.splice(i, 1); toast('A hut is finished!'); }
  }
  for (const b of upgrading.values()) if (Date.now() >= b.doneAt) { upgrading.delete(b.id); syncHome(b); }
  if (!player || !WORLD.me) return;
  if (task && !player.acting && !player.target && !player.path?.length) {
    const d = Math.hypot(player.x - task.at[0], player.y - task.at[1]);
    const tk = task; task = null;
    if (d < tk.near + 1.5) doTask(tk); else toast('Couldn\'t get there. Try another spot.');
  }
  if ((regrowT += dt) > 5) { regrowT = 0; regrowTrees(); regrowFlowers(); }
  if ((sendT += dt) > 0.15) {
    sendT = 0;
    const msg = { x: +player.x.toFixed(2), y: +player.y.toFixed(2), yaw: +player.yaw.toFixed(2), carrying: !!player.carrying };
    const k = JSON.stringify(msg);
    heartT += 0.15; trackT += 0.15;
    if (k !== lastSent || heartT > 3) { lastSent = k; heartT = 0; WORLD.sendPos(msg); }   // standing still: a heartbeat every 3 s
    if (trackT > 15) { trackT = 0; WORLD.retrack(msg.x, msg.y); }
  }
  if ((saveT += dt) > 5) { saveT = 0; WORLD.savePos(player.x, player.y); }
}

// ---------------------------------------------------------------- player, villagers, camera
let player = null;
async function spawnPeople() {
  try { await buildCamp(); } catch (error) {
    if (VILLAGE) throw error;
    console.error("Timber store unavailable", error);
    toast("The storehouse could not load. Reload to try again.");
  }
  buildNav();
  const T = tavernB?.obj;
  const near = (dx, dy) => { const [i, j] = nearestOk(...cellOf(CAMP.x + dx, CAMP.y + dy), 20) || cellOf(CAMP.x, CAMP.y); return centerOf(i, j); };
  const [bx, by] = T ? localToIsland(T, -1.3, 3.15) : near(4, 3);   // bartender behind the counter (or two villagers chatting at the start)
  const keeper = new Walker(await loadGLB('./assets/characters/villager_3.json'), bx, by, 0.8);
  keeper.yaw = T ? T.rotation.y : 0; keeper.npc = true; keeper.home = [bx, by]; keeper.stay = true;
  const [gx, gy] = T ? localToIsland(T, 2.5, -7) : near(-3, 5);
  const guest = new Walker(await loadGLB('./assets/characters/villager_2.json'), gx, gy, 1.4);
  guest.npc = true; guest.home = [gx, gy];
  for (const [tree, at] of WORLD.cut) if (Date.now() - at < RULES.regrowMs) cutTree(tree, false);
  // start on clear ground in front of the tavern door (new players), or at the island's start spot
  let [sx, sy] = T ? localToIsland(T, -1.2, -7) : near(0, 0);
  if (T) for (const d of [-7, -9, -5.5, -11]) {
    const [x, y] = localToIsland(T, -1.2, d);
    if (!blocked(x, y, heightAt(x, y).h)) { sx = x; sy = y; break; }
  }
  const { name, look } = await askName();
  const me = await WORLD.join(name, look, sx, sy);
  const back = me.x && me.y && !blocked(me.x, me.y, heightAt(me.x, me.y).h);
  player = new Walker(await loadGLB(`./assets/characters/villager_${look}.json`), back ? me.x : sx, back ? me.y : sy, 3.4);
  player.name = me.name;
  addTag(player, me.name, true);
  $('meName').textContent = me.name;
  setCarrying(player, me.carrying === 'wood');
  hookNetwork();
  buildPlaces();
  installHud({
    clearPanels() {
      closeSheet(); closeShop(); closeBag(); closePlaces();
      $('viewSheet').hidden = true;
    },
    context() {
      if (placing || task || shopping || delivering || !player) return null;
      const near = obj => obj && Math.hypot(player.x - obj.userData.spot[0], player.y - obj.userData.spot[1]) < 7;
      if (WORLD.me.carrying === 'wood' && near(storeObj))
        return { text: `Deliver wood · +${RULES.pay} coins`, run: visitStore };
      if (near(workshopObj)) return { text: 'Visit workshop', run() {
        task = { kind: 'workshop', at: workshopObj.userData.spot, near: 1.4 };
        player.walkTo(...task.at);
      }};
      return null;
    }
  });
  refreshHud();
  playerView();
  toast(back ? `Welcome back, ${me.name}` : `Welcome to the island, ${me.name}. Tap a tree to chop it.`);
}

// ---------------------------------------------------------------- camera
// follow: locked on your villager, smooth, a bit behind and above; turns to look
//         from behind while you walk and leave the screen alone
// free:   the island overview, pan and zoom far out
let camMode = 'free', lastTouch = -1e9;
const LOOK_UP = new THREE.Vector3(0, 1.1, 0);   // aim a bit above the head: you sit lower in the frame, more island ahead
const FOLLOW = { dist: () => (innerWidth < innerHeight ? 10.5 : 8.5), elev: 0.3 };   // low and close behind you, looking out at the island (elev: radians above the horizon)
function headOf(p) { return new THREE.Vector3(p.obj.position.x, p.obj.position.y + 1.1, p.obj.position.z); }
function playerView() {
  if (!player) return;
  stopWatching();
  leaveEyes(); lookAt = null; $('lookBar').hidden = true;
  camMode = 'follow';
  controls.touches.TWO = THREE.TOUCH.DOLLY_ROTATE;
  controls.enablePan = false;
  controls.minDistance = 4;
  controls.maxDistance = 45;
  controls.minPolarAngle = 0.3;
  controls.maxPolarAngle = 1.42;
  const t = headOf(player).add(LOOK_UP);
  const back = player.yaw + Math.PI, e = FOLLOW.elev, d = FOLLOW.dist();
  controls.target.copy(t);
  camera.position.set(t.x + Math.sin(back) * Math.cos(e) * d, t.y + Math.sin(e) * d, t.z + Math.cos(back) * Math.cos(e) * d);
  controls.update();
}
function zoomBy(f) {
  if (f < 1 && camMode === 'follow' && camera.position.distanceTo(controls.target) * f < 3.2) return enterEyes();   // all the way in: through your eyes
  if (f > 1 && camMode === 'eyes') return playerView();
  const off = new THREE.Vector3().subVectors(camera.position, controls.target);
  const len = THREE.MathUtils.clamp(off.length() * f, controls.minDistance, controls.maxDistance);
  camera.position.copy(controls.target).addScaledVector(off.normalize(), len);
  lastTouch = performance.now();
}
controls.addEventListener('start', () => { lastTouch = performance.now(); });
controls.addEventListener('end', () => { lastTouch = performance.now(); });
let watching = null;                       // a friend you're looking at (camera follows them)
const focus = () => (watching && [...peers.values()].includes(watching) ? watching : player);
// ---- Second Life style extras: look at anything, preset views, first person
let lookAt = null;                          // { obj } or { point }: the camera centres on it and follows it
let eyes = null;                            // first person: { pitch }
function lookTarget() {
  if (lookAt?.walker) return headOf(lookAt.walker);
  if (lookAt?.obj) return lookAt.obj.getWorldPosition(new THREE.Vector3()).add(new THREE.Vector3(0, lookAt.lift || 0, 0));
  return lookAt?.point?.clone();
}
function startLookAt(hitObj, point) {
  leaveEyes();
  let w = null; for (const v of [...peers.values(), player]) { let o = hitObj; while (o) { if (v && o === v.obj) w = v; o = o.parent; } }
  lookAt = w ? { walker: w } : { point: point.clone() };
  camMode = 'look';
  controls.minDistance = 1.5; controls.maxDistance = 60; controls.maxPolarAngle = 1.5;
  const t = lookTarget(), off = new THREE.Vector3().subVectors(camera.position, controls.target);
  off.setLength(Math.min(off.length(), w ? 6 : 9));
  controls.target.copy(t); camera.position.copy(t).add(off); controls.update();
  $('lookBar').textContent = `🔍 Looking at ${w ? (w === player ? 'yourself' : w.name || 'a friend') : 'this spot'} · drag to circle · tap here to come back`;
  $('lookBar').hidden = false;
}
function enterEyes() {
  if (!player) return;
  stopWatching(); lookAt = null; $('lookBar').hidden = true;
  eyes = { pitch: -0.05 };
  camMode = 'eyes';
  controls.enabled = false;
  player.obj.visible = false; if (player.blob) player.blob.visible = false;
  $('lookBar').textContent = '👁 Through your eyes · drag to look · Esc or tap here to come back';
  $('lookBar').hidden = false;
}
function leaveEyes() {
  if (!eyes) return;
  eyes = null; controls.enabled = true;
  if (player) player.obj.visible = true;
  $('lookBar').hidden = true;
}
function setView(kind) {                     // Behind, Shoulder, Front, Eyes
  if (!player) return;
  if (kind === 'build' || kind === 'top') {
    const target = camMode === 'build' ? controls.target.clone() :
      placing ? placing.ghost.position.clone() : player.obj.position.clone();
    const distance = camMode === 'build' ? controls.getDistance() : 18;
    playerView();
    camMode = 'build';
    controls.enablePan = true;
    controls.touches.TWO = THREE.TOUCH.DOLLY_PAN;
    controls.minPolarAngle = .001;
    controls.maxPolarAngle = 1.49;
    controls.minDistance = 2;
    controls.maxDistance = 180;
    controls.target.copy(target);
    camera.position.copy(target).add(new THREE.Vector3().setFromSpherical(
      new THREE.Spherical(distance, kind === 'top' ? .001 : Math.PI / 4, 0)));
    controls.update();
    toast('Drag to orbit · Right-drag to pan · Scroll to zoom · Esc to return');
    return;
  }
  if (kind === 'eyes') return enterEyes();
  playerView();
  const t = headOf(player), y = player.yaw;
  const [ang, dist, elev, side] = { behind: [y + Math.PI, FOLLOW.dist(), FOLLOW.elev, 0], shoulder: [y + Math.PI - 0.45, 4.2, 0.18, 0.7], front: [y, 5.5, 0.12, 0] }[kind];
  const c = new THREE.Vector3(Math.cos(y), 0, Math.sin(y)).multiplyScalar(side);       // a little to the side, over the shoulder
  controls.target.copy(t).add(c).add(new THREE.Vector3(0, kind === 'behind' ? LOOK_UP.y : 0.3, 0));
  camera.position.set(controls.target.x + Math.sin(ang) * Math.cos(elev) * dist, controls.target.y + Math.sin(elev) * dist, controls.target.z + Math.cos(ang) * Math.cos(elev) * dist);
  controls.update();
  lastTouch = performance.now() + 4000;      // stay put for a moment instead of swinging behind
}
function followCamera(dt) {
  if (!player) return;
  if (camMode === 'look' && lookAt) {        // keep the thing you look at in the middle, even when it moves
    const want = lookTarget(), step = new THREE.Vector3().subVectors(want, controls.target).multiplyScalar(1 - Math.exp(-dt * 8));
    controls.target.add(step); camera.position.add(step);
    return;
  }
  if (camMode === 'eyes' && eyes) {          // first person: from the head, looking where you face
    const h = headOf(player).add(new THREE.Vector3(0, 0.45, 0));
    camera.position.copy(h);
    const dir = new THREE.Vector3(Math.sin(player.yaw) * Math.cos(eyes.pitch), Math.sin(eyes.pitch), Math.cos(player.yaw) * Math.cos(eyes.pitch));
    camera.lookAt(h.clone().add(dir));
    return;
  }
  if (camMode !== 'follow') return;
  const F = focus();
  const want = headOf(F).add(LOOK_UP);
  const step = new THREE.Vector3().subVectors(want, controls.target).multiplyScalar(1 - Math.exp(-dt * 9));
  controls.target.add(step);
  camera.position.add(step);                     // keep the same angle and distance: no jumps, no drift
  const driving = performance.now() - keyDriving < 400;
  if ((F.move > 0.5 || driving) && performance.now() - lastTouch > (driving ? 0 : 1800)) {   // swing round behind while walking
    const off = new THREE.Vector3().subVectors(camera.position, controls.target);
    const sph = new THREE.Spherical().setFromVector3(off);
    const behind = F.yaw + Math.PI;
    let dA = Math.atan2(Math.sin(behind - sph.theta), Math.cos(behind - sph.theta));
    sph.theta += dA * (1 - Math.exp(-dt * (driving ? 5 : 0.9)));     // keys: locked behind, like Second Life
    if (driving) sph.phi += (Math.PI / 2 - FOLLOW.elev - sph.phi) * (1 - Math.exp(-dt * 2));  // keys: settle into the usual low view
    camera.position.copy(controls.target).add(new THREE.Vector3().setFromSpherical(sph));
  }
}
function seeThroughUpdate() {
  if (camMode !== 'follow' || !player) { SEE_U.uRadius.value = 0; SEE_U.uNear.value = 0; return; }
  const head = headOf(focus());
  const v = head.clone().project(camera), size = renderer.getDrawingBufferSize(new THREE.Vector2());
  SEE_U.uPlayer.value.set((v.x + 1) / 2 * size.x, (v.y + 1) / 2 * size.y);
  SEE_U.uDepth.value = -head.clone().applyMatrix4(camera.matrixWorldInverse).z;
  const dist = camera.position.distanceTo(head);
  SEE_U.uRadius.value = size.y * 0.13 * THREE.MathUtils.clamp(13 / dist, 0.55, 1.6);
  SEE_U.uNear.value = Math.min(dist * 0.55, 7);
}

const HOME = { pos: new THREE.Vector3(-150, 175, 235), target: new THREE.Vector3(10, 4, -5) };
function islandView() {
  camMode = 'free';
  controls.enablePan = true;
  controls.maxDistance = 820;
  controls.minPolarAngle = 0;
  controls.maxPolarAngle = 1.38;
  const k = Math.max(1, 1.35 / (innerWidth / innerHeight));
  camera.position.copy(HOME.pos).sub(HOME.target).multiplyScalar(Math.min(k, 2.3)).add(HOME.target);
  controls.target.copy(HOME.target);
  controls.update();
}
const resetView = playerView;
islandView();
document.getElementById('zoomIn').addEventListener('click', () => zoomBy(0.75));
document.getElementById('zoomOut').addEventListener('click', () => zoomBy(1.33));
document.getElementById('reset').addEventListener('click', playerView);
// quick zoom: near, mid, far (one tap each)
const ZOOMS = [['Near', 5], ['Mid', null], ['Far', 26]];
let zoomI = 1;
$('viewBtn').addEventListener('click', () => { $('viewSheet').hidden = !$('viewSheet').hidden; });
for (const b of document.querySelectorAll('#viewSheet [data-view]')) b.addEventListener('click', () => { $('viewSheet').hidden = true; setView(b.dataset.view); });
$('lookBar').addEventListener('click', playerView);
$('zoomPick').addEventListener('click', () => {
  zoomI = (zoomI + 1) % ZOOMS.length;
  const [name, d] = ZOOMS[zoomI], dist = d ?? FOLLOW.dist();
  const off = new THREE.Vector3().subVectors(camera.position, controls.target).setLength(dist);
  camera.position.copy(controls.target).add(off); controls.update();
  $('zoomPick').textContent = name; $('zoomPick').setAttribute('aria-label', 'Zoom: ' + name.toLowerCase());
});
document.getElementById('island').addEventListener('click', islandView);

// tap the ground to walk (a tap is a short press that barely moves; drags still turn the camera)
const hint = document.getElementById('hint');
const ray = new THREE.Raycaster(), ndc = new THREE.Vector2();
let press = null;
const fingers = new Set();          // pointers that are down right now (by id), so a lost event can't jam taps
const marker = new THREE.Mesh(new THREE.RingGeometry(0.45, 0.7, 6).rotateX(-Math.PI / 2),
  new THREE.MeshBasicMaterial({ color: '#fff4dc', transparent: true, opacity: 0, depthWrite: false }));
scene.add(marker);
renderer.domElement.addEventListener('contextmenu', e => {
  if (!player) return;
  ndc.set(e.clientX / innerWidth * 2 - 1, 1 - e.clientY / innerHeight * 2);
  ray.setFromCamera(ndc, camera);
  if (!ray.intersectObject(player.obj, true).length) return;
  e.preventDefault();
  press = null;
  if ($('actSheet').hidden) $('actBtn').click();
});
renderer.domElement.addEventListener('pointerdown', e => {
  if (e.button === 2) return;
  if (!$('actSheet').hidden) closeSheet();
  if (e.isPrimary) fingers.clear();                // a fresh first finger: forget anything left over
  fingers.add(e.pointerId);
  press = fingers.size === 1 ? { id: e.pointerId, x: e.clientX, y: e.clientY, t: e.timeStamp } : null;
});
addEventListener('pointerup', e => {
  const wasDown = fingers.delete(e.pointerId);
  if (!press || !player || press.id !== e.pointerId || !wasDown || fingers.size) { if (!fingers.size) press = null; return; }
  const press0 = press.t;
  const moved = Math.hypot(e.clientX - press.x, e.clientY - press.y), quick = e.timeStamp - press.t < 1500;  // a still finger is a tap, even when the device is busy drawing
  press = null;
  if (moved <= 8 && (e.altKey || e.timeStamp - press0 > 650)) {   // hold (or Alt+click): look at whatever is there
    ndc.set(e.clientX / innerWidth * 2 - 1, -(e.clientY / innerHeight) * 2 + 1);
    ray.setFromCamera(ndc, camera);
    const hits = ray.intersectObjects(scene.children, true).filter(h => h.object.visible && h.object.type !== 'Sprite' && h.object !== marker);
    if (hits[0]) { startLookAt(hits[0].object, hits[0].point); return; }
  }
  if (moved > 8 || !quick) return;
  ndc.set(e.clientX / innerWidth * 2 - 1, -(e.clientY / innerHeight) * 2 + 1);
  ray.setFromCamera(ndc, camera);
  const hit = ray.intersectObjects([...groundMeshes(), ...floors], false)[0];
  if (placing) { if (hit) movePlacement(hit.point.x, -hit.point.z); return; }
  if (onTapThing(ray, hit)) { hint.style.opacity = 0; return; }
  if (!hit) return;
  task = null;
  player.walkTo(hit.point.x, -hit.point.z);
  marker.position.copy(hit.point).add(new THREE.Vector3(0, 0.08, 0));
  marker.material.opacity = 0.9;
  hint.style.opacity = 0;
});
addEventListener('pointercancel', e => { fingers.delete(e.pointerId); press = null; });
renderer.domElement.addEventListener('wheel', e => {          // like Second Life: scroll all the way in for first person
  if (camMode === 'follow' && e.deltaY < 0 && camera.position.distanceTo(controls.target) <= controls.minDistance + 0.3) enterEyes();
  else if (camMode === 'eyes' && e.deltaY > 0) playerView();
}, { passive: true });
window.__cam = { setView: (k) => setView(k), lookAtTavern: () => startLookAt(tavernB.obj, tavernB.obj.position.clone().add(new THREE.Vector3(0, 3, 0))) };
let lastMove = null;
addEventListener('pointermove', e => {
  if (camMode !== 'eyes' || !eyes || !fingers.has(e.pointerId)) { lastMove = null; return; }
  if (lastMove) {
    player.yaw -= (e.clientX - lastMove[0]) * 0.006;
    eyes.pitch = Math.max(-1.0, Math.min(0.9, eyes.pitch - (e.clientY - lastMove[1]) * 0.005));
  }
  lastMove = [e.clientX, e.clientY];
});
addEventListener('pointerup', () => { lastMove = null; });
addEventListener('blur', () => { fingers.clear(); press = null; });
document.addEventListener('visibilitychange', () => { fingers.clear(); press = null; });

// keyboard on desktop: WASD or arrows, relative to the camera
const keys = new Set();
const typing = (e) => {                    // typing a name or a message: the keys are letters, not walking
  const el = e.target;
  return el && (el.tagName === 'INPUT' || el.tagName === 'TEXTAREA' || el.isContentEditable);
};
addEventListener('keydown', e => {
  if (typing(e)) {
    if (e.target === $('sayIn') && e.key === 'Escape' && !e.isComposing) e.target.blur();
    return;
  }
  if (e.key === 'Enter' && player && e.target === document.body && !document.querySelector('.join:not([hidden])')) {
    e.preventDefault();
    $('sayIn').focus();
    return;
  }
  if (e.code === 'Escape') { playerView(); return; }
  if (e.code === 'KeyM') { eyes ? playerView() : enterEyes(); return; }
  if (/^(Arrow|Key[WASD])/.test(e.code)) { keys.add(e.code); e.preventDefault(); }
});
addEventListener('keyup', e => keys.delete(e.code));
// Second Life style: up/down walk forward and back, left/right turn, the camera stays behind you
let keyDriving = 0;
window.__me = () => player && [+player.x.toFixed(1), +player.y.toFixed(1), +player.yaw.toFixed(2)];
function keySteer(dt = 1 / 60) {
  if (!keys.size || !player) return null;
  const f = (keys.has('KeyW') || keys.has('ArrowUp') ? 1 : 0) - (keys.has('KeyS') || keys.has('ArrowDown') ? 0.6 : 0);
  const r = (keys.has('KeyD') || keys.has('ArrowRight') ? 1 : 0) - (keys.has('KeyA') || keys.has('ArrowLeft') ? 1 : 0);
  if (!f && !r) return null;
  keyDriving = performance.now();
  player.yaw -= r * 2.4 * dt;
  player.target = null;
  player.path = [];
  task = null;
  if (!f) return null;
  return [Math.sin(player.yaw) * f, -Math.cos(player.yaw) * f, true];
}

addEventListener('resize', () => {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});

const DEMO = /[?&]demo/.test(location.search);
const clock = new THREE.Clock();
const last = new THREE.Vector3();
renderer.setAnimationLoop(() => {
  const dt = Math.min(clock.getDelta(), 0.05);
  tick(dt);
  controls.update();
  renderer.render(scene, camera);
});
function tick(dt) {
  const t = (tick.t = (tick.t || 0) + dt);
  sea.position.y = (TERRAIN ? SEA_Y : 0) + Math.sin(t * 0.6) * 0.06;
  if (WATER) WATER.update(dt, t, player);
  playTick(dt);
  updateDrop(dt);
  updateForge(dt);
  if (shopping && !atForge()) closeShop();
  if (player) {
    last.copy(player.obj.position);
    player.update(dt, keySteer(dt));
    followCamera(dt);
    for (const w of walkers) {
      if (!w.npc) continue;
      if (!w.stay && !w.target && (w.idleT -= dt) < 0) {   // villagers potter about the camp
        const a = Math.random() * Math.PI * 2, r = 2 + Math.random() * 6;
        w.walkTo(w.home[0] + Math.cos(a) * r, w.home[1] + Math.sin(a) * r, false);
        w.idleT = 2 + Math.random() * 5;
      }
      w.update(dt);
    }
  }
  // shadows: a tight, sharp shadow box around what you look at when close, the whole island when far
  const dist = camera.position.distanceTo(controls.target);
  const half = dist < 140 ? Math.max(30, dist * 1.4) : 260;
  const focus = dist < 140 ? controls.target : new THREE.Vector3();
  const sc = sun.shadow.camera;
  if (sc.right !== half) {
    Object.assign(sc, { left: -half, right: half, top: half, bottom: -half });
    sc.updateProjectionMatrix();
  }
  sun.target.position.copy(focus);
  sun.position.copy(focus).add(sunOffset);
  if (DEMO && player) document.getElementById('seed').textContent = `test · x ${player.x.toFixed(1)} y ${player.y.toFixed(1)} · moving ${player.move.toFixed(2)}`;
  if (player) for (const b of buildings) {               // walk in: the roof lifts off so you can see the room
    const [lx, ly] = islandToLocal(b.obj, player.x, player.y);
    const inside = lx > b.fp[0] + 0.1 && lx < b.fp[2] - 0.1 && ly > b.fp[1] + 0.1 && ly < b.fp[3] - 0.1;
    if (b.roof) b.roof.visible = !inside;
  }
  marker.material.opacity *= 0.985;
  seeThroughUpdate();
}

spawnPeople().then(async () => {
  if (/demo=ground/.test(location.search)) { console.log('GROUND ' + JSON.stringify(groundReport())); return; }
  if (/demo=play/.test(location.search)) { playTest(); return; }
  if (/demo=upgrade/.test(location.search)) { upgradeTest(); return; }
  if (/demo=marker/.test(location.search)) {               // test: the step marker over the nearest tree
    goalT = 0; await run(0.2);
    const g = goalCache, y = groundAt(g[0], g[1]);
    camMode = 'free'; controls.target.set(g[0], y + 5, -g[1]);
    camera.position.set(g[0] + 12, y + 7, -g[1] + 12); controls.update();
    console.log('MARKER at height ' + g[2].toFixed(1)); window.__shot1 = true;
    return;
  }
  if (!WORLD.online && /demo=shop/.test(location.search)) {                 // test: walk to the workshop, buy an axe and a hammer, chat
    WORLD.me.coins = 40; refreshHud();
    task = { kind: 'workshop', at: workshopObj.userData.spot, near: 1.6 }; player.walkTo(...task.at);
    for (let t = 0; t < 40 && $('shopSheet').hidden; t++) await run(0.5);
    const open = !$('shopSheet').hidden;
    for (let i = 0; i < 3; i++) {
      $('shopList').querySelectorAll('button')[i].click();
      await run(2);
    }
    await new Promise(r => setTimeout(r, 300));
    console.log('SHOP open ' + open + ' coins ' + WORLD.me.coins + ' tools ' + JSON.stringify(WORLD.me.tools) + ' hud "' + $('coins').textContent + '"');
    console.log('FORGE',pressRig?.phase,pressRig?.ram.position.y,pressRig?.sparks.visible);
    camMode = 'free';
    const c = workshopObj.position;
    controls.target.set(c.x, c.y + 1.2, c.z); camera.position.copy(c).add(new THREE.Vector3(...[Math.sin(workshopObj.rotation.y) * 9, 4.5, Math.cos(workshopObj.rotation.y) * 9])); controls.update();
    window.__shot1 = true;
    return;
  }
  if (/demo=pathend/.test(location.search)) {              // test: where a road stops
    let best = null;                                       // the road end lowest on the island (not up a mountain)
    for (const rd of L.roads) for (const e of [rd.pts[0], rd.pts[rd.pts.length - 1]]) if (!best || groundAt(...e) < groundAt(...best)) best = e;
    const [ex, ey] = best, y = groundAt(ex, ey);
    camMode = 'free'; controls.target.set(ex, y, -ey); camera.position.set(ex + 6, y + 14, -ey + 6); controls.update();
    window.__shot1 = true;
    return;
  }
  if (/demo=bag/.test(location.search)) {                  // test: bag, quick zoom, watching a friend
    fishLog.bag = [{ name: 'trout', size: 34 }, { name: 'pike', size: 71 }]; fishLog.n = 2; fishLog.best = { name: 'pike', size: 71 };
    setBouquet(player, 3); WORLD.me.tools = ['axe']; refreshHud();
    await friendsTest(); await run(2);
    const f = [...peers.values()].find(Boolean);
    startWatching(f); await run(1);
    setWatched(WORLD.id, 'x', 'Martin', true);
    $('zoomPick').click(); $('zoomPick').click();
    const d1 = camera.position.distanceTo(controls.target).toFixed(1);
    openBag();
    console.log('BAG rows ' + $('bagList').children.length + ' watching ' + (watching?.name) + ' far zoom ' + d1 + ' eye on me ' + !!player.eye);
    window.__shot1 = true;
    return;
  }
  if (/demo=bigtree/.test(location.search)) {              // test: the village tree from the ground
    const st = SQUARE.site, h = st.level, a = st.yaw;
    camMode = 'free'; controls.target.set(st.x, h + 1.5, -st.y); camera.position.set(st.x + Math.sin(a) * 9, h + 2.5, -st.y + Math.cos(a) * 9); controls.update();
    window.__shot1 = true;
    return;
  }
  if (/demo=cave/.test(location.search)) {                 // test: can you walk to the hidden cave, and what does it look like
    const pl = PLACES.find(q => q.name === 'Hidden cave'), sp = { x: caveSparkle.at[0], y: caveSparkle.at[1] };
    const path = findPath(player.x, player.y, pl.x, pl.y);
    console.log('CAVE place ' + pl.x.toFixed(1) + ',' + pl.y.toFixed(1) + ' path ' + (path ? path.length + ' corners, ends ' + path[path.length - 1].map(v => v.toFixed(1)) : 'NONE') + ' ground ' + groundAt(pl.x, pl.y).toFixed(1) + ' blocked ' + blocked(pl.x, pl.y, heightAt(pl.x, pl.y).h));
    const h = groundAt(sp.x, sp.y);
    camMode = 'free'; controls.target.set(sp.x, h + 1.2, -sp.y); camera.position.set(pl.x + (pl.x - sp.x) * 1.2, h + 3, -(pl.y + (pl.y - sp.y) * 1.2)); controls.update();
    window.__shot1 = true;
    return;
  }
  if (/demo=bench/.test(location.search)) {                // test: close look at the benches
    const st = SQUARE.site, [bx, by] = siteToIsland(st, 7.2, 4.6), [cx, cy] = siteToIsland(st, 12.5, 2.0), h = st.level;
    camMode = 'free'; controls.target.set(bx, h + 0.6, -by); camera.position.set(cx, h + 2.2, -cy); controls.update();
    window.__shot1 = true;
    return;
  }
  if (/demo=district/.test(location.search)) {             // test: the new district from above
    const [x, y] = districtXY(-6, 0), h = groundAt(x, y);
    const [cx, cy] = districtXY(-38, 26);
    camMode = 'free'; controls.target.set(x, h, -y); camera.position.set(cx, h + 30, -cy); controls.update();
    console.log('DISTRICT plots ' + PLOTS.length + ' free ' + PLOTS.filter(p => !plotTaken(p)).length + ' ground ' + h.toFixed(2));
    window.__shot1 = true;
    return;
  }
  if (/demo=river/.test(location.search)) {                // test: a stretch of river
    const st = L.streams[0], [x, y] = st[Math.floor(st.length * 0.6)], h = groundAt(x, y);
    camMode = 'free'; controls.target.set(x, h, -y); camera.position.set(x + 10, h + 9, -y + 10); controls.update();
    window.__shot1 = true;
    return;
  }
  if (/demo=trees/.test(location.search)) {                // test: close look at a pine and a round tree
    const all = treeMeshes.flatMap(m => m.userData.slots.filter(sl => !sl.hidden));
    const lone = (sl) => all.every(o => o === sl || Math.hypot(o.x - sl.x, o.y - sl.y) > 9);
    const pine = treeMeshes[0].userData.slots.find(sl => !sl.hidden && lone(sl)) || treeMeshes[0].userData.slots[0];
    const y = groundAt(pine.x, pine.y);
    camMode = 'free'; controls.target.set(pine.x, y + 4.5, -pine.y); camera.position.set(pine.x + 8, y + 3, -pine.y + 8); controls.update();
    window.__shot1 = true;
    return;
  }
  if (/demo=smoke/.test(location.search)) {
    console.log('SMOKE ' + smokers.length + ' ' + JSON.stringify(buildings.map(b => Object.keys(b.obj.userData))));
    const T = tavernB.obj, c = new THREE.Vector3(3.75, 8, -1.4).applyMatrix4(T.matrixWorld);
    camMode = 'free'; controls.target.copy(c); camera.position.copy(c).add(new THREE.Vector3(9, 3, 9)); controls.update();
    window.__shot1 = true;
    return;
  }
  if (/demo=fish/.test(location.search)) {                 // test: teleport to the fishing spot, walk onto the platform, fish
    const pl = PLACES.find(q => q.name === 'Fishing spot');
    teleport(pl.x, pl.y, pl.name); await new Promise(r => setTimeout(r, 500));
    task = { kind: 'fishing', at: fishingSpots[0].stand, near: 1.6 }; player.walkTo(...task.at);
    for (let t = 0; t < 40 && !fishing; t++) await run(0.5);
    await run(fishing ? fishing.bite - fishing.t + 0.4 : 0);
    const f = fishingSpots[0], mid = [(player.x + f.bob[0]) / 2, (player.y + f.bob[1]) / 2];
    camMode = 'free';
    const a = f.a + 1.4;
    controls.target.set(mid[0], groundAt(...mid) + 1, -mid[1]);
    camera.position.set(mid[0] + Math.cos(a) * 7, groundAt(...mid) + 4, -(mid[1] + Math.sin(a) * 7));
    controls.update();
    console.log('FISH places ' + PLACES.map(q => q.name + (q.hidden ? '(hidden)' : '')).join(', ') + ' | fishing ' + !!fishing + ' bite ' + !!fishing?.told + ' smokers ' + smokers.length);
    window.__shot1 = true;
    await new Promise(r => setTimeout(r, 4000));
    await run(3);
    console.log('FISH caught: ' + JSON.stringify(fishLog));
    return;
  }
  if (/demo=flowers/.test(location.search)) {              // test: pick three flowers, then try to walk into a stream
    for (let n = 0; n < 3; n++) {
      let best = null, bd = 1e9;
      flowerMeshes.forEach((m, k) => m.userData.slots.forEach((sl, i) => { const d = Math.hypot(sl.x - player.x, sl.y - player.y); if (!sl.hidden && d < bd) { bd = d; best = { k, i, sl }; } }));
      const sl = best.sl, d = bd || 1;
      task = { kind: 'pick', mesh: best.k, i: best.i, at: [sl.x + (player.x - sl.x) / d * 0.8, sl.y + (player.y - sl.y) / d * 0.8], near: 1.4, look: [sl.x, sl.y] };
      player.walkTo(...task.at);
      for (let t = 0; t < 30 && (task || player.acting); t++) await run(0.5);
      await run(1);
    }
    const st = L.streams[0], [sx, sy] = st[Math.floor(st.length / 2)];
    player.x = sx + 6; player.y = sy; player.yS = null; player.target = [sx - 6, sy]; player.path = [];
    let wet = 0;
    for (let i = 0; i < 90; i++) { await run(1 / 30); if (L.streams.some(q => q.some((p, j) => j && segDist(player.x, player.y, ...q[j - 1], ...p) < 1.5)) && !onDeck(player.x, player.y)) wet++; }
    console.log('FLOWERS bouquet ' + bouquet + ' hud "' + $('carry').textContent + '" steps in water ' + wet);
    return;
  }
  if (/demo=closeup/.test(location.search)) {              // test: feet and shadow, close and low, on a slope
    player.walkTo(player.x - 30, player.y + 14);
    await run(5);
    camMode = 'free';
    const h = headOf(player), back = player.yaw + Math.PI + 0.9;
    controls.target.set(h.x, h.y - 0.6, h.z);
    camera.position.set(h.x + Math.sin(back) * 4.5, h.y + 0.6, h.z + Math.cos(back) * 4.5);
    controls.update();
    return;
  }
  if (/demo=bridge/.test(location.search)) {               // test: walk across the bridge and onto the fishing platform
    const b = bridges[0], a = b.rot * Math.PI / 180, out = [];
    const ends = [-9, 9].map(t => [b.x + Math.cos(a) * t, b.y + Math.sin(a) * t]);
    player.x = ends[0][0]; player.y = ends[0][1]; player.yS = null; player.place();
    player.walkTo(...ends[1]);
    for (let i = 0; i < 24; i++) {
      await run(0.25);
      out.push([+(player.obj.position.y - (terrainY(player.x, player.y) ?? 0)).toFixed(2), +Math.hypot(player.x - b.x, player.y - b.y).toFixed(1)]);
    }
    const crossed = Math.hypot(player.x - ends[1][0], player.y - ends[1][1]) < 1.5;
    camMode = 'free';
    const h = headOf(player);
    controls.target.set(b.x, h.y - 1, -b.y);
    camera.position.set(b.x + 9, h.y + 5, -b.y + 9);
    controls.update();
    console.log('BRIDGE crossed ' + crossed + ' heightAboveTerrain/distFromCentre ' + JSON.stringify(out));
    return;
  }
  if (/demo=feet/.test(location.search)) {                // test: how far are the feet from the ground while walking?
    const rows = [];
    player.walkTo(player.x - 60, player.y + 25);
    for (let i = 0; i < 40; i++) {
      await run(0.5);
      const g = terrainY(player.x, player.y), f = player.obj.position.y;
      rows.push([+player.x.toFixed(1), +player.y.toFixed(1), +(f - g).toFixed(2), +groundAt(player.x, player.y).toFixed(2), +g.toFixed(2)]);
    }
    console.log('FEET ' + JSON.stringify(rows));
    return;
  }
  if (/demo=forest/.test(location.search)) {              // test: stand in a dense clump of tall trees
    let best = null;
    for (const [, t] of treeById) {
      if (t.sl.hidden) continue;
      let n = 0;
      for (const [, u] of treeById) if (Math.abs(u.sl.x - t.sl.x) < 9 && Math.abs(u.sl.y - t.sl.y) < 9) n++;
      if (!best || n > best.n) best = { n, t };
    }
    for (let k = 0; k < 40; k++) {
      const a = k * 0.7, r = 1.5 + k * 0.15, x = best.t.sl.x + Math.cos(a) * r, y = best.t.sl.y + Math.sin(a) * r;
      if (!blocked(x, y, heightAt(x, y).h)) { player.x = x; player.y = y; break; }
    }
    player.place();
    playerView();
    run(0.5).then(() => console.log('FOREST trees around: ' + best.n));
    return;
  }
  if (/demo=roads/.test(location.search)) { roadsTest(); return; }
  if (/demo=studio/.test(location.search)) { studioTest(); return; }
  if (/demo=water/.test(location.search)) { waterTest(); return; }
  if (/demo=friends/.test(location.search)) { friendsTest(); return; }
  const view = (location.search.match(/demo=view-(\w+)/) || [])[1];
  if (view) {                                              // test views: low angle at a building
    const st = SITES.find(x => x.name === view) || SITES[0];
    const [cx, cy] = siteToIsland(st, 0, 0);
    controls.target.set(cx, st.level + 1.5, -cy);
    const a = st.yaw + 2.3, far = view === 'square' ? 34 : 19;       // from the front, a bit to the side
    camera.position.set(cx + Math.sin(a) * far, st.level + (view === 'square' ? 26 : 13), -cy + Math.cos(a) * far);
    camMode = 'free';
    controls.update();
    player.x += 1000;                                        // keep the player out of the shot
    window.__shot1 = true;
    return;
  }
  if (/[?&]demo/.test(location.search)) {                // test hook: walk a little way on load
    const from = [player.x, player.y];
    const toSea = /demo=sea/.test(location.search), inside = /demo=inside/.test(location.search);
    if (inside) player.walkTo(...localToIsland(tavernB.obj, 0.5, 1.0));
    else player.walkTo(toSea ? player.x - 400 : player.x + 14, toSea ? player.y : player.y - 6);
    const before = player.obj.position.clone();
    for (let i = 0; i < (toSea ? 3600 : inside ? 900 : 240); i++) player.update(1 / 60);   // walking, run instantly
    const d = player.obj.position.clone().sub(before);
    controls.target.add(d); camera.position.add(d);
    console.log('DEMO inside', inside ? JSON.stringify(islandToLocal(tavernB.obj, player.x, player.y).map(v => +v.toFixed(2))) : '-', 'path', player.path ? player.path.length : -1, 'walked', Math.hypot(player.x - from[0], player.y - from[1]).toFixed(2), 'm', 'at', player.x.toFixed(1), player.y.toFixed(1), 'ground', heightAt(player.x, player.y).h.toFixed(2), 'target', player.target ? 'kept' : 'cleared');
  }
});
// ---------------------------------------------------------------- ground report (test mode ?demo=ground)
// For every placed thing: how far its lowest point sits above (+, floating) or
// below (-, sunk) the real terrain. Buildings also report their pad: how far the
// ground at each corner is from the floor.
function terrainY(x, y) {
  down.set(tmpV.set(x, 300, -y), DOWN);
  const hit = down.intersectObjects(groundMeshes(), false)[0];
  return hit ? hit.point.y : null;
}
function groundReport() {
  const rows = [];
  const placed = [];
  scene.traverse(o => { if (o.userData.placed) placed.push(o); });
  for (const o of placed) {
    o.updateMatrixWorld(true);
    let gap = Infinity, worst = -Infinity;
    const box = new THREE.Box3().setFromObject(o);
    const pts = [];
    o.traverse(m => {
      if (!m.isMesh || !m.visible || m.material.visible === false) return;
      const pos = m.geometry.attributes.position, v = new THREE.Vector3();
      for (let i = 0; i < pos.count; i += 3) {
        v.fromBufferAttribute(pos, i).applyMatrix4(m.matrixWorld);
        if (v.y < box.min.y + 0.12) pts.push(v.clone());
      }
    });
    for (const v of pts) {
      const g = terrainY(v.x, -v.z);
      if (g == null) continue;
      gap = Math.min(gap, v.y - g);          // the lowest point's distance to the ground under it
      worst = Math.max(worst, v.y - g);      // the most floating of its bottom points
    }
    rows.push({ name: o.userData.placed, contact: +gap.toFixed(2), worstBottom: +worst.toFixed(2) });
  }
  let trees = 0, floatTrees = 0, maxTree = 0;
  scene.traverse(o => {
    if (!o.isInstancedMesh) return;
    const m = new THREE.Matrix4(), p = new THREE.Vector3();
    for (let i = 0; i < o.count; i += 7) {
      if (o.userData.slots?.[i]?.z != null) continue;          // placed at a fixed height on purpose (lily pads float on the water)
      o.getMatrixAt(i, m); p.setFromMatrixPosition(m);
      const g = terrainY(p.x, -p.z);
      if (g == null) continue;
      trees++; const d = p.y - g;
      if (d > 0.02) floatTrees++;
      maxTree = Math.max(maxTree, d);
    }
  });
  rows.push({ name: `instanced sample (${trees})`, floating: floatTrees, maxFloat: +maxTree.toFixed(2) });
  return rows;
}

// ---------------------------------------------------------------- scripted tests (?demo=play, ?demo=friends)
async function run(seconds) {             // fast-forward the game: same tick as the real loop
  for (let i = 0; i < seconds * 30; i++) {
    tick(1 / 30);
    if (i % 10 === 0) await new Promise(r => setTimeout(r, 0));
  }
}
async function playTest() {
  const log = [];
  const say = (k) => log.push(`${k}: coins ${WORLD.me.coins}, carrying ${WORLD.me.carrying}, storehouse ${WORLD.village.wood}`);
  say('start');
  let best = null;                        // nearest standing tree
  for (const [id, t] of treeById) {
    if (t.sl.hidden) continue;
    const d = Math.hypot(t.sl.x - player.x, t.sl.y - player.y);
    if (!best || d < best.d) best = { id, d, sl: t.sl };
  }
  const d = best.d;
  task = { kind: 'chop', tree: best.id, at: [best.sl.x + (player.x - best.sl.x) / d * 1.3, best.sl.y + (player.y - best.sl.y) / d * 1.3], near: 2.6, look: [best.sl.x, best.sl.y] };
  player.walkTo(...task.at);
  await run(Math.min(60, d / 3 + 6));
  say(`chopped tree ${best.id} (${d.toFixed(0)} m away), stump ${stumps.has(best.id)}`);
  task = { kind: 'storehouse', at: storeObj.userData.spot, near: 1.6 };
  player.walkTo(...task.at);
  await run(40);
  say('delivered');
  task = { kind: 'bar', at: barObj.userData.spot, near: 1.6 };
  player.walkTo(...task.at);
  await run(25);
  say('drink');
  WORLD.village.wood = 12; WORLD.me.coins = 45; WORLD.me.tools = ['hammer'];            // skip a few rounds of chopping for the build test
  let spot = null;
  for (let r = 22; r < 70 && !spot; r += 4) for (let k = 0; k < 24 && !spot; k++) {
    const x = player.x + Math.cos(k / 24 * 6.283) * r, y = player.y + Math.sin(k / 24 * 6.283) * r;
    if (!siteProblem(x, y, 0.3)) spot = [x, y];
  }
  { const [dx, dy] = districtXY(-3, -14); player.x = dx; player.y = dy; player.yS = null; player.place(); }   // huts go on the plots
  await startPlacing();
  movePlacement(...spot);
  await confirmPlacing();
  { const h = SITES[SITES.length - 1], pl = PLOTS.reduce((a, p) => Math.hypot(p.x - h.x, p.y - h.y) < Math.hypot(a.x - h.x, a.y - h.y) ? p : a); say(`built on plot ${pl.n} (${Math.hypot(pl.x - h.x, pl.y - h.y).toFixed(2)} m off), constructing ${constructing.length}`); }
  await run(22);
  say(`after 22 s, constructing ${constructing.length}, huts ${SITES.filter(s => s.id).length}`);
  const st = SITES[SITES.length - 1], [cx, cy] = siteToIsland(st, 0, 0);
  controls.target.set(cx, st.level + 1.2, -cy);
  camera.position.set(cx + 14, st.level + 11, -cy + 16);
  controls.update();
  await run(25);
  const mine = buildings.find(b => b.obj.userData.what === 'myhut');
  const before = buildings.length;
  if (mine) { openHut(mine); const btn = $('shopList').querySelector('[data-remove]'); btn.click(); btn.click(); await new Promise(r => setTimeout(r, 300)); }
  say(`remove: mine ${!!mine}, buildings ${before} -> ${buildings.length}, coins ${WORLD.me.coins}`);
  console.log('PLAY ' + JSON.stringify(log));
}
async function upgradeTest() {             // a home from the first to the last level, then removed; solo only, it changes coins
  if (WORLD.online) return;
  const steps = [], wait = () => new Promise(r => setTimeout(r, 50));
  let spot = null;                        // straight onto free ground: this test is about upgrades, not plots
  for (let r = 14; r < 90 && !spot; r += 4) for (let k = 0; k < 24 && !spot; k++) {
    const x = player.x + Math.cos(k / 24 * 6.283) * r, y = player.y + Math.sin(k / 24 * 6.283) * r;
    if (!siteProblem(x, y, 0.3)) spot = [x, y];
  }
  WORLD.me.coins = 240; WORLD.village.wood = 69;
  const b = await WORLD.build('hut', ...spot, 0.3);
  await constructHut(b);
  const house = () => buildings.find(o => o.id === b.id);
  const note = (what) => steps.push({ what, level: house()?.site.homeLevel ?? 0, model: house()?.obj.userData.placed ?? null, scaffold: !!house()?.scaffold,
    coins: WORLD.me.coins, wood: WORLD.village.wood, homes: buildings.filter(o => o.id === b.id).length, at: house() ? [house().obj.position.x, house().obj.position.z] : null });
  const tapUpgrade = async () => { openHut(house()); const t = $('shopList').querySelector('[data-upgrade]'); t?.click(); t?.click(); await wait(); return t?.textContent; };
  const finish = async () => { b.doneAt = Date.now() - 1; for (const c of constructing) c.end = b.doneAt; await run(0.5); await wait(); };
  await tapUpgrade(); note('too early');
  await finish(); note('hut');
  await tapUpgrade(); note('upgrading');
  await finish(); note('cottage');
  steps.push({ what: 'short of wood', button: await tapUpgrade() }); note('refused');
  WORLD.village.wood = 40;
  await tapUpgrade(); await finish(); note('manor');
  steps.push({ what: 'top level', button: await tapUpgrade() ?? null });
  const at = house().obj.position;
  controls.target.copy(at); camera.position.set(at.x + 10, at.y + 8, at.z + 12); controls.update();
  const rm = $('shopList').querySelector('[data-remove]'); rm.click(); rm.click(); await wait(); note('removed');
  console.log('UPGRADE ' + JSON.stringify(steps));
}
async function friendsTest() {
  const T = tavernB?.obj;                  // near the tavern, or near you while the village is off
  const localToIsland2 = (o, lx, ly) => o ? localToIsland(o, lx, ly) : [player.x + lx, player.y + ly + 8];
  const ppl = [['a1', 'Martin', 2, -3, -8], ['a2', 'Sophie', 4, 1.5, -9], ['a3', 'Jonas', 3, 4, -6]];
  for (const [id, name, look, lx, ly] of ppl) {
    const [x, y] = localToIsland2(T, lx, ly);
    WORLD.emit('peer', { id, name, look, x, y, yaw: 0 });
  }
  await run(1);
  for (const [id, , , lx, ly] of ppl) {   // they walk a few metres
    const [x, y] = localToIsland2(T, lx + 2, ly - 3);
    WORLD.emit('peer', { id, x, y, yaw: 0, carrying: id === 'a2' });
  }
  WORLD.emit('act', { id: 'a3', act: 'drink' });
  await run(0.8);
  console.log('FRIENDS ' + peers.size);
}

window.__together = { scene, camera, controls, renderer, resetView, playerView, islandView, get player() { return player; } };

// ---------------------------------------------------------------- Studio island test (?demo=studio, with a published island)
// The raised land edit must be the ground, the warehouse must block, and the villager must still walk.
async function studioTest() {
  const platform = groundAt(-120, -10);
  const warehouseBlocks = blocked(-150, -6, heightAt(-150, -6).h);
  const x0 = player.x, y0 = player.y;
  player.walkTo(x0, y0 - 8);
  await run(4);
  console.log('STUDIOTEST ' + JSON.stringify({ platform: +platform.toFixed(2), warehouseBlocks, walked: +Math.hypot(player.x - x0, player.y - y0).toFixed(2) }));
}

// ---------------------------------------------------------------- road test (?demo=roads)
// Walks along the test road and into a roadside boulder: feet must stay on the road surface, the boulder must block.
async function roadsTest() {
  if (!ROADS) { console.log('ROADS none'); return; }
  const cs = ROADS.cells || [];
  const xs = ROADS.tilesList.map(t => t.x), ys = ROADS.tilesList.map(t => t.y);
  const y0 = Math.min(...ys), west = Math.min(...xs), east = Math.max(...xs);
  player.x = west; player.y = y0; player.yS = null; player.place();
  player.walkTo(east - 4, y0);
  // sample only while walking; on the road = inside the road surface (it may lie flush with the terrain)
  let onRoad = 0, maxGap = 0, above = 0, samples = 0;
  for (let i = 0; i < 40 && player.target; i++) {
    await run(0.2);
    const s = ROADS.at(player.x, player.y), t = terrainGroundAt(player.x, player.y);
    samples++;
    if (s > -Infinity) { onRoad++; maxGap = Math.max(maxGap, Math.abs(player.obj.position.y - Math.max(s, t))); above = Math.max(above, s - t); }
  }
  // the biggest roadside boulder: it must block, and walking at it must stop before it
  const rk = ROADS.rocks.reduce((a, b) => (b[2] > a[2] ? b : a));
  const [rx, ry, rr] = rk;
  const rockBlocked = blocked(rx, ry, heightAt(rx, ry).h);
  let sx = rx, sy = ry;
  for (let k = 0; k < 24; k++) {
    const a = k / 24 * Math.PI * 2, x = rx + Math.cos(a) * 2.2, y = ry + Math.sin(a) * 2.2;
    if (!blocked(x, y, heightAt(x, y).h)) { sx = x; sy = y; break; }
  }
  player.x = sx; player.y = sy; player.yS = null; player.place();
  player.walkTo(rx, ry);
  let rockMin = 99;
  for (let i = 0; i < 20; i++) { await run(0.2); rockMin = Math.min(rockMin, Math.hypot(player.x - rx, player.y - ry)); }
  camMode = 'free';
  const mx = (west + east) / 2, my = y0 + 3, mh = groundAt(mx, my);
  controls.target.set(mx, mh, -my);
  camera.position.set(mx + 4, mh + 9, -(my - 14));
  controls.update();
  console.log('ROADS ' + JSON.stringify({ tiles: ROADS.tiles, triangles: ROADS.triangles, rocks: ROADS.rocks.length, samples, onRoad,
    maxGap: +maxGap.toFixed(3), roadAboveTerrain: +above.toFixed(3), rockBlocked, rockR: +rr.toFixed(2), rockMin: +rockMin.toFixed(2) }));
}

// ---------------------------------------------------------------- water test (?demo=water)
// Walks at the lake: the villager must stop at the edge, feet on the bank; fish must swim; seams in the ground must be closed.
async function waterTest() {
  if (!WATER) { console.log('WATER none'); return; }
  const xs = WATER_PLAN.tiles.map(t => t.x), ys = WATER_PLAN.tiles.map(t => t.y);
  const lake = WATER_PLAN.tiles.filter(t => t.kind === 'full');
  const lc = lake.length ? lake[0] : WATER_PLAN.tiles[0];
  // start on dry land west of the lake and walk straight at it
  let sx = lc.x - 10, sy = lc.y;
  for (let k = 0; k < 20 && blocked(sx, sy, heightAt(sx, sy).h); k++) sx -= 1;
  player.x = sx; player.y = sy; player.yS = null; player.place();
  player.walkTo(lc.x, lc.y);
  let maxDepth = 0, maxGap = 0;
  for (let i = 0; i < 30; i++) {
    await run(0.2);
    maxDepth = Math.max(maxDepth, WATER.depthAt(player.x, player.y));
    maxGap = Math.max(maxGap, Math.abs(player.obj.position.y - groundAt(player.x, player.y)));
  }
  const stopAt = Math.hypot(player.x - lc.x, player.y - lc.y);
  // fish move
  const f0 = WATER.fish.map(f => [f.x, f.y]);
  await run(3);
  const moved = WATER.fish.filter((f, i) => Math.hypot(f.x - f0[i][0], f.y - f0[i][1]) > 0.2).length;
  const inWater = WATER.fish.filter(f => WATER.depthAt(f.x, f.y) > 0.15).length;
  // seams: ground heights on both sides of every shared tile edge
  let seam = 0;
  for (const t of WATER_PLAN.tiles) for (const [dx, dy] of [[2, 0], [0, 2]]) {
    for (let s = -1.9; s <= 1.9; s += 0.1) {
      const x = t.x + dx + (dy ? s : 0), y = t.y + dy + (dx ? s : 0);
      if (!WATER.covers(x + dx * 0.05, y + dy * 0.05)) continue;
      seam = Math.max(seam, Math.abs(WATER.groundAt(x - dx * 0.01, y - dy * 0.01) - WATER.groundAt(x + dx * 0.01, y + dy * 0.01)));
    }
  }
  camMode = 'free';
  const mx = (Math.min(...xs) + Math.max(...xs)) / 2, my = (Math.min(...ys) + Math.max(...ys)) / 2, mh = groundAt(mx, my);
  controls.target.set(mx, mh, -my);
  camera.position.set(mx + 6, mh + 22, -(my - 26));
  controls.update();
  const kinds = {};
  for (const t of WATER_PLAN.tiles) kinds[t.kind] = (kinds[t.kind] || 0) + 1;
  console.log('WATER ' + JSON.stringify({ tiles: WATER.tiles, kinds, triangles: WATER.triangles, fish: WATER.fish.length, moved, inWater,
    pads: WATER.pads.length, maxDepth: +maxDepth.toFixed(3), feetGap: +maxGap.toFixed(3), stopAt: +stopAt.toFixed(2), seam: +seam.toFixed(4) }));
}
