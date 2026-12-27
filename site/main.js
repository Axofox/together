import {profileForm,villager} from './islanders.js';
import { carryYourself, playScene, endScene, paceOf as stepsOf, SCENE_NAMES } from './manners.js';
import {installHud,hudClear,icon as hudIcon} from './hud.js';
import { menuTitle, sheetRow, sheetButton, buyButton } from './menu.js';
// Together: 3D island preview, built in the browser from island_layout.json.
// Style rules: style/STYLE.md (faceted low poly, per-face colour, one flat material).
// Layout coords: x east, y north (metres). Three.js: X = x, Z = -y, Y up.
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { mergeGeometries, mergeVertices } from 'three/addons/utils/BufferGeometryUtils.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import './pack.js';
import { loadWorld, loadLiveIsland, RULES, goodsWaiting, goodsPay, pastureOf, pastureRefund, homeRefund, VEG_BEDS, countOf, worthOf, gardenRefund, ripeAt, canSteal, stealLimit, tend, seedText, logsOf, payOf, paceOf, treeState, treeOwner, crateRoom, shedOf, fishPay, fishWorth, netsOf, fishBag, eggsLaid, farmRefund, canFill, lineFrom, countItem, goodsWorth, findWorth, BUILT, DISHES, shellsOf, spareShells, castleHas, castleOver } from './net.js';
import { HOME_SIGN, PLOT, APART, designOf, designsOf, solidParts, outside, scaffold, plotOutline, paintOf } from './homes.js';
import { loadNameSign } from './namesign.js';
import { createFriends, loadMailbox, pour, MAILBOX } from './friends.js';
import { wearScarf, isScarf } from './scarf.js';
import { BOARD, drawNote, loadOrderBoard } from './orders.js';
import { CLIMB, DIRT_ROADS, dirtRoad } from './dirtroads.js';
import { LANDING, LEVEL_REACH, landingPlots, landingMiddle, oldPath, plotUnder, clearsTree, graded, plotGrid, meanLevel, homePlot, bushPlaces, bushShade, snapshot, siteToIsland, islandToSite } from './plots.js';
import { studioWorld, street as STREET_KIT, seasonColors } from './world.js';
import { GARDEN, BEDS, CRATE_SPOT, ENTRANCE, GARDEN_SIGN, bedSpot, gardenSolid, gardenPart, loadGarden } from './garden.js';
import { createBuddies } from './buddies.js';
import { createForester } from './forester.js';
import { layFinds, placeOfFind, loadStand, STAND } from './finds.js';
import { layShells } from './shells.js';
import { SHELL_BOOK } from './shellbook.js';
import { createCravings, WISHES, SHORT } from './cravings.js';
import { buildMarket, TAP, TURN, turnOf, gondolaAtStep } from './market.js';
import { MARKET, STALLS, KISS, PHOTO, WHEEL, THINGS, MARKET_CELLS, MARKET_GATES, MARKET_LAMPS, onMarketStones, thingSite, thingToIsland } from './marketplan.js';
import { BONFIRE, SEATS, SEAT_UP, ROAST as ROAST_SPOTS, DANCE, STAGE, SOLID as FIRE_SOLID } from './bonfireplan.js';
import { loadBonfire, loadHeld, holdProp, roastOf, roastLook, ROAST, BURNS, createNotes, createSong, strumAt } from './bonfire.js';
import { lightStreet } from './street.js';
import { growFlowers } from './flowers.js';
import { loadShop, loadCoin, loadPiece, setShopLight, easeShopLight, lampLevel } from './shops.js';
import { HUT, LANDING as HUT_LANDING, DECK, SPOTS, floorAt, inTheWay, atRope, nearHut, walkingFloor, hutWater } from './fishhut.js';
import { FARM, FIELDS, NESTS, HENS, YARD, layNests, nestOf } from './farm.js';
import { QUARRY, SPOTS as STONES, runQuarry } from './quarry.js';
import { CASTLE, CASTLE_LAWN, BUILD_SPOTS, castleBank, castleSolid, castleSpot, loadCastle, ARRIVES, LAWN } from './castle.js';
import * as BR from './bridge.js';
import { STONES as STONES_LAID, LAMPS as STEP_LAMPS, POSTS as STEP_POSTS, layBeds, stepAt, drawStones } from './steps.js';
import { tidyIsland } from './tidy.js';
import { drawTogether } from './batch.js';
import { ANIMAL_FARMS, FOR_SALE, letGraze, layGoods } from './livestock.js';
import { createFishing, FISH } from './fishing.js';
import { createAir } from './air.js';
import { loadTrees, treeModel, treeWood, fallingLeaves, PLANTED, blossoms, openBlossoms } from './trees.js';
import { growLanternTree, TREE } from './lanterntree.js';
import { layPaving, pavingHeights, pieceTile, verge, PAVING, TILE } from './paving.js';
import { letPigeons } from './pigeons.js';
import { createSky, MOODS, PASSING } from './sky.js';
import { createSnow, winterAt, snowfallAt, WARM } from './snow.js';
import { createPrints, SOLES } from './footprints.js';
import { createSpring, springAt } from './spring.js';
import { createAutumn, autumnAt, turns } from './autumn.js';
import { freezeLake, iceEdge, RINK } from './ice.js';
import { wearSkates, turnCogs, BLADE } from './skates.js';
import { watchUpdates } from './updates.js';
import { loadRoadKit, autotile, placeRoads } from './roads.js';
import { makeSea, WATER_TIME } from './waterlook.js';
import { waterLife } from './waterlife.js';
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
function addSeeThrough(mat, key = 'see-through') {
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
  mat.customProgramCacheKey = () => key;
}
addSeeThrough(SEE);

// ---------------------------------------------------------------- scene
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.localClippingEnabled = true;                                        // the castle grows (site/castle.js)
const TOUCH = navigator.maxTouchPoints > 1 || matchMedia('(pointer: coarse)').matches;   // phones and iPads (iPad Safari says it's a Mac)
renderer.setPixelRatio(Math.min(devicePixelRatio, TOUCH ? 1.5 : 2));
renderer.setSize(innerWidth, innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFShadowMap;
document.body.prepend(renderer.domElement);   // first: everything else on the page lies on top of it

const picture = { width: innerWidth, height: innerHeight, hidden: 0, sheet: 0, shift: 0 };   // where the picture stands on the page, see fitView
const scene = new THREE.Scene();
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

// light moods, sky and haze: site/sky.js
const SKY = createSky({ scene, renderer, camera, sun, fill, hemi });
// winter: site/snow.js. The other test modes stay without snow; ?snow lets it snow at any time of the year, ?snow=1 is a clear winter day, ?snow=0 has no snow
const SEASONS = { auto: { says: 'The season follows the calendar: snow from December to February, blossoms from March to May, coloured leaves from September to November.' }, spring: { label: 'Spring', says: 'Always spring, on your screen only.' }, summer: { label: 'Summer', says: 'Always summer, on your screen only. Best if your phone gets hot.' }, autumn: { label: 'Autumn', says: 'Always autumn, on your screen only.' }, winter: { label: 'Winter', says: 'Always winter, on your screen only.' } };
let season = 'auto';
const SNOW = createSnow({ scene, renderer, camera, sun, hemi, few: TOUCH });
// spring: site/spring.js. ?spring shows it at any time of the year (?spring=0.4 is an early one); like the snow it stays out of the other test modes
const grownTrees = (which) => [...treeById.values()].filter(t => !t.sl.hidden && !t.cleared && (t.sl.grow ?? 1) >= 1 && which(t.sl.item[2])).map(({ sl }) => ({ x: sl.x, y: sl.y, scale: sl.scale, kind: sl.item[2] }));
const restsOn = (x, y) => STUDIO?.land.river.depth(x, y) > 0 ? -1 : groundAt(x, y);      // petals and leaves don't lie on the bottom of the lake
const SPRING = createSpring({ scene, renderer, camera, groundAt: restsOn, trees: () => grownTrees(blossoms) });
// autumn: site/autumn.js. ?autumn shows it at any time of the year (?autumn=0.4 is an early one), and it stays out of the other test modes too
const AUTUMN = createAutumn({ scene, renderer, camera, groundAt: restsOn, trees: () => NEW ? [...(lanternTree ? [{ x: TREE.x, y: TREE.y, scale: [1], kind: 'giant' }] : []), ...grownTrees(turns)] : [] });
{
  const ask = new URLSearchParams(location.search), want = ask.get('snow');
  if (want !== null) SNOW.hold = want === '0' ? { lies: 0, falls: 0 } : { lies: 1, falls: want === '1' ? 0 : 0.8 };
  else if (ask.has('demo')) SNOW.hold = { lies: 0, falls: 0 };
  else try { setSeason(localStorage.getItem('together.season')); } catch { /* fine */ }
  const asked = ['spring', 'autumn'].filter(s => ask.has(s)), far = (s) => Math.min(1, Math.max(0, Number(ask.get(s) || 1) || 0));
  if (asked.length || want !== null || ask.has('demo')) { SPRING.hold = asked[0] === 'spring' ? far('spring') : 0; AUTUMN.hold = asked[0] === 'autumn' ? far('autumn') : 0; }
  if (asked.length && want === null) SNOW.hold = { lies: 0, falls: 0 };
}
// The season on your own screen only: by the calendar, always summer (nothing extra to draw, for phones that get hot), or always spring, autumn or winter. Remembered in this browser.
function setSeason(name) {
  season = SEASONS[name] ? name : 'auto';
  SNOW.hold = { spring: { lies: 0, falls: 0 }, summer: { lies: 0, falls: 0 }, autumn: { lies: 0, falls: 0 }, winter: { lies: 1 } }[season] ?? null;
  SPRING.hold = season === 'auto' ? null : season === 'spring' ? 1 : 0;
  AUTUMN.hold = season === 'auto' ? null : season === 'autumn' ? 1 : 0;
  document.getElementById('season').textContent = season === 'auto' ? `Auto (${winterAt(Date.now()) > 0.5 ? 'winter' : springAt(Date.now()) > 0 ? 'spring' : autumnAt(Date.now()) > 0 ? 'autumn' : 'summer'})` : SEASONS[season].label;
}
document.getElementById('season').addEventListener('click', () => {
  const names = Object.keys(SEASONS);
  setSeason(names[(names.indexOf(season) + 1) % names.length]);
  if (!/[?&]demo/.test(location.search)) try { localStorage.setItem('together.season', season); } catch { /* fine */ }
  toast(SEASONS[season].says);
});
// footprints: in snow, on the beach and on the dirt roads; grass, stones and planks keep none (site/footprints.js)
function softAt(x, y) {
  const h = terrainGroundAt(x, y);
  if (h < SEA_WALK || Math.abs(groundAt(x, y) - h) > 0.01 || STUDIO?.land.river.depth(x, y) > 0) return null;
  const road = dirtRoad(x, y) > 0.4;
  if (SNOW.lies > 0.5 && h > 0.4 && !road) return Math.hypot(x - WARM[0], y + WARM[1]) < WARM[2] ? null : 'snow';
  if (road) return STUDIO ? 'road' : null;
  if (!STUDIO || h > 3) return null;
  const c = parseInt(STUDIO.land.sample(x, y).slice(1), 16), r = c >> 16, g = c >> 8 & 255, b = c & 255;      // sand is yellow: more red than green, little blue
  return r > g + 8 && r > b + 40 ? (h < 0.1 ? 'wet' : 'sand') : null;
}
const PRINTS = createPrints({ scene, groundAt, softAt, shoeOf: (w) => w.obj.userData.shoe });
let moodName = 'golden';
const moodHooks = [];
function setMood(name) {            // a mood, or 'auto': the island's own slow day, the same for every friend
  SKY.sea = sea;
  SKY.set(name);
  moodLabel();
}
SKY.onMood = (name) => {           // also called when the island's day moves on
  moodName = name;
  for (const f of moodHooks) f(name);
  moodLabel();
};
function moodLabel() {
  const btn = document.getElementById('mood');
  if (btn) btn.textContent = (SKY.name === 'auto' ? 'Auto · ' : '') + MOODS[moodName].label;
}

const L = await (await fetch('./island_layout.json')).json();
// Island from Tina's Blender (2026-12-20): the terrain mesh comes from Blender
// (tools/island_from_blender.py). The village meshes (tavern, huts, props, square, plots, spots)
// are switched off until the new kit arrives; their code stays.
const VILLAGE = false;
// The Blender beach is a wide flat at sea level: the water sits a little lower so the sand stays dry,
// and you can walk anywhere the sand is above the water (waves reach SEA_Y + 0.12).
const SEA_Y = -0.3, SEA_WALK = -0.12;
const TERRAIN = L.terrain ? await (await fetch('./' + L.terrain)).json() : null;
// Island Studio: once Tina publishes, the Studio's island is the island (site/STUDIO.md): its terrain with the
// land edits, its trees and its objects. Without a published island the Blender export is drawn as before.
const LIVE = await loadLiveIsland();
// A warehouse standing on the landing is never drawn, so it and its model are left out from the start.
if (LIVE && L.start) {
  const { SHOPS, PAVED } = landingPlots({ x: L.start[0], y: L.start[1] });
  LIVE.objects = LIVE.objects.filter(o => !(o.type === 'Warehouse' && plotUnder([...SHOPS, ...PAVED], o.x, o.y, 0.01)));
}
const STUDIO = LIVE ? await studioWorld(scene, renderer, L, async p => (await fetch('./' + p)).json(), new Set(LIVE.objects.map(o => o.type))).catch(e => { console.warn('Studio island failed', e); return null; }) : null;
if (STUDIO) {
  STUDIO.land.bare(oldPath);                                      // the first painted paths make room for the roads
  STUDIO.land.trail(dirtRoad);
  STUDIO.land.bed(layBeds);                                       // level roads, and steps where they climb
  STUDIO.land.restore(LIVE.land || {});
  tidyIsland(LIVE, STUDIO.land, STUDIO.isTree);
  STUDIO.water.visible = false;                                  // the game draws its own sea
  L.trees = LIVE.objects.filter(STUDIO.isTree).map(o => [o.x, o.y, o.type, o.scale, o.rot, { tint: new THREE.Color(o.tint || seasonColors[LIVE.season] || '#ffffff').toArray(), lean: (o.lean || 0) * Math.PI / 180, up: o.z || 0, tree: o.tree }]);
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
let fishHut = null, hutLevel = 0;          // the fishing hut and the water it stands in: its planks are ground (site/fishhut.js)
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
const coastDistance = (x, y) => (insidePoly(x, y, coast) ? 1 : -1) * edgeDist(x, y, coast);
function landHeight(x, y) {
  // The coast distance is slow to work out for every square of the walking map, and a Studio island never asks for it.
  if (TERRAIN) return { h: meshHeight(x, y), sd: STUDIO ? Infinity : coastDistance(x, y), mh: 0 };
  const ins = insidePoly(x, y, coast);
  const d = edgeDist(x, y, coast);
  let sd = ins ? d : -d;
  let h;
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
  const planks = hutFloor(x, y);
  if (planks != null) return { ...naturalAt(x, y), h: planks };
  const frozen = ice?.at(x, y);
  if (frozen != null) return { ...naturalAt(x, y), h: frozen };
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
let stonesAt = null;                      // (x, y) -> height of the paving above the ground (site/paving.js)
// planks you walk on: the fishing hut's, the bridge's
let bridge = null, ice = null;              // ice: the frozen lake in winter (site/ice.js)
function hutFloor(x, y) {
  let f = fishHut && floorAt(...islandToSite(HUT, x, y));
  if (f != null) return hutLevel + f;
  f = bridge && BR.floorAt(...islandToSite(BR.BRIDGE, x, y));
  return f == null ? null : BR.BRIDGE.level + f;
}
function groundAt(x, y) {
  const planks = hutFloor(x, y);
  if (planks != null) return planks;
  const frozen = ice?.at(x, y);
  if (frozen != null) return frozen;
  if (WATER && WATER.covers(x, y)) { const w = WATER.groundAt(x, y); if (w > -Infinity) return w; }   // a water tile brings its own ground (banks, bed)
  const step = STUDIO ? stepAt(x, y) : null, g = Math.max(terrainGroundAt(x, y), step ?? -99) + (stonesAt ? stonesAt(x, y) : 0);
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

function buildSea() {
  const heightAt = TERRAIN ? meshHeight : (x, y) => landHeight(x, y).h;
  const sea = makeSea({ heightAt, level: TERRAIN ? SEA_Y : 0, box: [-384, -320, 384, 320], step: STUDIO ? 1 : 2 });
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
    const { x, y, z = null, scale = [1, 1, 1], rotY = 0, shade = 1, foot = 0.3, lean = 0, up = 0 } = place(it);
    mesh.setColorAt(i, Array.isArray(shade) ? tint.setRGB(...shade) : tint.setScalar(shade));
    return { x, y, z, scale, rotY, foot, lean, up, hidden: false, item: it };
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
  const Y = new THREE.Vector3(0, 1, 0), LEAN = new THREE.Vector3(0, 0, 1), tilt = new THREE.Quaternion();
  mesh.userData.slots.forEach((sl, i) => {
    if (only && !only(sl)) return;
    p.set(sl.x, sl.z ?? groundUnder(sl.x, sl.y, sl.foot * sl.scale[0]) - 0.06 + (sl.up || 0), -sl.y);
    sl.top = p.y;
    q.setFromAxisAngle(Y, sl.rotY);
    if (sl.lean) q.multiply(tilt.setFromAxisAngle(LEAN, sl.lean));
    s.set(...(sl.hidden ? [1e-4, 1e-4, 1e-4] : sl.scale)).multiplyScalar(sl.grow ?? 1);
    mesh.setMatrixAt(i, m.compose(p, q, s));
  });
  if (mesh.instanceMatrix) mesh.instanceMatrix.needsUpdate = true;       // the flowers are one batch and see to this themselves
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
// The trees come from site/trees.js. Only if those can't load, the old Blender kit is fetched and drawn instead.
const NEW = L.treeKit ? await loadTrees({ loader: new GLTFLoader(), renderer, prepare: (m) => addSeeThrough(m) }).catch(e => { console.warn('New trees could not load', e); return null; }) : null;
const TREE_KIT = L.treeKit && !NEW ? await (await fetch('./' + L.treeKit)).json() : null;
let dropLeaves = null, shedding = [];         // shedding: trees that lose a leaf now and then
function buildNewTrees() {
  for (const [name, T] of Object.entries(NEW)) {
    const items = L.trees.filter(t => treeModel(t[2])[0] === name);
    if (!items.length) continue;
    const mesh = instance(T.geometry, items, ([x, y, kind, , sc, rot, look]) => {
      const s = treeModel(kind)[1] * (sc ?? rr(0.92, 1.12)), warm = rr(-1, 1), light = rr(0.92, 1.08);      // a little yellower or bluer from tree to tree
      return { x, y, scale: [s, s * rr(0.95, 1.06), s], rotY: rot != null ? rot * Math.PI / 180 : rr(0, 6.28), shade: [light * (1 + 0.10 * warm), light, light * (1 - 0.14 * warm)].map((c, i) => c * (look?.tint[i] ?? 1)), foot: T.foot, lean: look?.lean, up: look?.up };
    }, T.materials);
    mesh.userData.stump = T.stump;
    mesh.userData.slots.forEach((sl, i) => treeById.set(sl.item[3], { mesh, i, sl }));
    if (T.sheds) shedding.push(...mesh.userData.slots);
    treeMeshes.push(mesh);
  }
  dropLeaves = fallingLeaves(scene);
}
function buildTrees() {
  if (NEW) return buildNewTrees();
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
let FLOWERS = null;
// Wild flowers in natural patches (tools/flowers.py, site/flowers.js): on open grass, bluebells under the trees.
async function buildFlowers() {
  const grass = (x, y) => {
    if (groundAt(x, y) < 0.7 || groundAt(x, y) > 30) return false;
    const c = STUDIO ? new THREE.Color(STUDIO.land.sample(x, y)) : terrainColourAt(x, y);
    const [r, g, b] = Array.isArray(c) ? c : [c?.r, c?.g, c?.b];
    if (!(g > r * 1.08 && g > b * 1.2)) return false;                    // sand, paths, rock and ash
    if (Math.max(Math.abs(groundAt(x + 0.5, y) - groundAt(x - 0.5, y)), Math.abs(groundAt(x, y + 0.5) - groundAt(x, y - 0.5))) > 0.5) return false;
    if (STUDIO && STUDIO.land.river.depth(x, y) > 0) return false;
    if (WATER && WATER.covers(x, y)) return false;
    if (ROADS && ROADS.at(x, y) > groundAt(x, y)) return false;
    if (Math.hypot(x - CAMP.x, y - CAMP.y) < 4) return false;            // the landing stays free
    for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) for (const [ox, oy, r] of grid.get(key(Math.floor(x / CELL) + i, Math.floor(y / CELL) + j)) || []) if (Math.hypot(x - ox, y - oy) < r + 0.1) return false;
    return true;
  };
  const xs = coast.map(p => p[0]), ys = coast.map(p => p[1]);
  FLOWERS = await growFlowers({ start: [CAMP.x, CAMP.y], bounds: [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)], ground: grass, trees: L.trees });
  scene.add(FLOWERS.mesh);
  instanced.push(FLOWERS.mesh); flowerMeshes.push(FLOWERS.mesh);
  settle(FLOWERS.mesh);
}
function buildSpringFlowers() {            // after all buildings, so none has to be cleared again; hidden until spring (site/spring.js)
  if (!FLOWERS) return;
  const bed = FLOWERS.addSpring((x, y) => !blocked(x, y, groundAt(x, y)));
  scene.add(bed.mesh); instanced.push(bed.mesh); flowerMeshes.push(bed.mesh); settle(bed.mesh);
}
function clearFlowers(inside) {            // buildings stand on bare ground
  for (const m of flowerMeshes) { for (const sl of m.userData.slots) if (inside(sl.x, sl.y)) sl.hidden = sl.cleared = true; settle(m, sl => sl.cleared); }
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
const HUT_FP = [-2.1, -1.8, 2.1, 1.8];    // the village hut and its plots (VILLAGE)
const CAMP = findCamp();
// The landing and the plots of its buildings: site/plots.js, shared with the Island Studio.
const { TAVERN, GREENHOUSE, WORKSHOP, TOOLSHOP, ROBOTS, TAILOR, SHOPS, PAVED: PATHS } = landingPlots(CAMP), PAVED = VILLAGE ? [] : PATHS;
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
const sea = buildSea();
const RIVER = STUDIO?.land.river;
const lakeDepth = RIVER && ((x, y) => (nearHut(...islandToSite(HUT, x, y), 0.4) || outside(...islandToSite(BR.BRIDGE, x, y), BR.BRIDGE.fp) < 0.4 || ice?.at(x, y) != null ? 0 : RIVER.depth(x, y)));       // no lily pads, glints or jumping fish under the fishing hut, the bridge and the ice
const WATER_LIFE = waterLife({
  scene, kit: WATER_KIT, sun, keepOff: STUDIO ? LIVE.objects.map(o => ({ x: o.x, y: o.y, r: 1.2 * (o.scale || 1) })) : [],
  lake: RIVER && { x: -74, y: 4, r: 26, level: RIVER.level, depth: lakeDepth },
  surfaces: [...(RIVER ? [{ level: RIVER.level, depth: lakeDepth }] : []),
    { level: () => sea.position.y, depth: (x, y) => sea.position.y - (TERRAIN ? meshHeight(x, y) : landHeight(x, y).h) }],
});
WATER_LIFE.resize(renderer);
if (RIVER) ice = freezeLake({ scene, river: RIVER });
if (WATER_PLAN) {
  WATER = placeWater(WATER_PLAN.tiles, WATER_KIT, terrainGroundAt, terrainColourAt, MAT2);
  scene.add(WATER.group);
}
for (const r of L.roads) ribbon(r.pts, r.width, C.path, 0.07);
for (const s of L.streams) { ribbon(s, 5.2, new THREE.Color('#d9c48f'), 0.05, 0.06); river(s, 3.4, 0.11); }   // sandy banks, then the water
L.trees = L.trees.map((t, i) => [t[0], t[1], t[2], t[5]?.tree ?? i, t[3], t[4], t[5]])   // [x, y, kind, id, Studio scale, Studio turn, Studio look]. id: the number Publish gave the tree, else its place in the list, as _island_trees in the database
  .filter(([x, y]) => Math.hypot(x - TREE.x, y - TREE.y) > TREE.clear && (!VILLAGE || Math.hypot(x - CAMP.x, y - CAMP.y) > 22));  // a clearing for the village
buildTrees();
buildRiverBits();
buildRocks();
buildSpots();
const ORDER = ['auto', 'morning', 'day', 'golden', 'dusk', 'night'];
const fromHash = location.hash.slice(1);
setMood(MOODS[fromHash] ? fromHash : /[?&]demo/.test(location.search) ? 'golden' : 'auto');   // test modes keep one light
document.getElementById('mood').addEventListener('click', () => {
  setMood(ORDER[(ORDER.indexOf(SKY.name) + 1) % ORDER.length]);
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
      const z0 = Math.min(0, P.min[2]), h = 2.6 - z0;          // down into the ground like the old footing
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
const streetLights = [], pavedTiles = [];
// Solid circles of a street or garden piece along its long side, in island coordinates. They stop 10 cm short of the
// ends, so a gate between two fences stays wide enough.
function solidSpots(o) {
  const b = new THREE.Box3().setFromObject(STUDIO.template(o.type).clone()), s = o.scale || 1, a = (o.rot || 0) * Math.PI / 180;
  if (/ light/.test(o.type)) return [[o.x, o.y, 0.3 * s]];                        // only the post
  const w = b.max.x - b.min.x, d = b.max.z - b.min.z, r = Math.max(0.3, Math.min(w, d) / 2), half = Math.max(0, w / 2 - 0.1 - r);
  const cx = (b.min.x + b.max.x) / 2, n = Math.ceil(half * 2 / 0.6);
  return Array.from({ length: n + 1 }, (_, i) => {
    const x = (cx + (n ? -half + 2 * half * i / n : 0)) * s;
    return [o.x + Math.cos(a) * x, o.y + Math.sin(a) * x, r * s];
  });
}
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
    box.setFromObject(m);
    const wide = Math.max(box.max.x - box.min.x, box.max.z - box.min.z) / 2;
    if (!VILLAGE && plotUnder([...SHOPS, ...PAVED, FARM, ...FIELDS, QUARRY, CASTLE, CASTLE_LAWN, ...ANIMAL_FARMS, BR.BRIDGE], o.x, o.y, wide)) continue;   // it stands on a building's plot or on the paths of the landing
    things.add(m);
    if (PAVING[o.type]) { pavedTiles.push(pieceTile(o)); continue; }        // you walk on it
    let lit = false; m.traverse(n => { if (n.userData.bulb && !n.userData.blue) lit = true; });
    if (lit) streetLights.push(m);
    if (box.max.y - box.min.y < 0.35 || /^(Lily pad|Fish |Pebble|Fence gate|Picket gate)/.test(o.type)) continue;   // low and small things don't block walking
    blocking++;
    if (STREET_KIT[o.type]) { for (const c of solidSpots(o)) addObstacle(...c, 'studio'); continue; }
    for (let x = box.min.x + 0.5; x < box.max.x; x += 1) for (let z = box.min.z + 0.5; z < box.max.z; z += 1) addObstacle(x, -z, 0.6, 'studio');
  }
  scene.add(things, drawTogether(things, TAP));
  stonesAt = pavingHeights(pavedTiles);
  console.log('STUDIO ' + JSON.stringify({ trees: L.trees.length, numbers: L.trees.map(t => t[3]), objects: things.children.length, blocking, land: Object.keys(LIVE.land || {}).length }));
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
  if (fishHut) {
    const at = islandToSite(HUT, x, y);
    if (floorAt(...at) != null) return inTheWay(...at) || Math.abs(h.h - fromH) > 0.9;
    if (atRope(...at)) return true;
  }
  if (bridge && Math.abs(x - BR.BRIDGE.x) < 12 && Math.abs(y - BR.BRIDGE.y) < 12) {
    const at = islandToSite(BR.BRIDGE, x, y);
    if (BR.floorAt(...at) != null) return BR.inTheWay(...at) || Math.abs(h.h - fromH) > 0.9;
    if (BR.atRope(...at)) return true;
  }
  if (STUDIO && STUDIO.land.river.depth(x,y) > .16 && ice?.at(x, y) == null) return true;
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
await buildFlowers().catch(e => console.warn('No flowers', e));            // after everything that is in their way

// ---------------------------------------------------------------- pathfinding
// Walkable grid (1.5 m squares) over the island, A* search, then string-pulling
// so paths are straight where they can be. Built once after the camp is placed.
const NAV = { size: 1.0 };
function buildNav() {
  const xs = L.coast.map(p => p[0]).concat(DISTRICT ? [DISTRICT.x - 45, DISTRICT.x + 45] : []), ys = L.coast.map(p => p[1]).concat(DISTRICT ? [DISTRICT.y - 45, DISTRICT.y + 45] : []);
  const x0 = Math.min(...xs) - 4, y0 = Math.min(...ys) - 4;
  const w = Math.ceil((Math.max(...xs) + 4 - x0) / NAV.size), h = Math.ceil((Math.max(...ys) + 4 - y0) / NAV.size);
  Object.assign(NAV, { x0, y0, w, h, walk: new Uint8Array(w * h), height: new Float32Array(w * h) });
  readNav(0, 0, w, h);
}
function readNav(i0, j0, i1, j1) {         // where you can walk in this part of the grid, and how high it is
  for (let j = j0; j < j1; j++) for (let i = i0; i < i1; i++) {
    const [x, y] = centerOf(i, j), hh = heightAt(x, y).h;
    NAV.height[j * NAV.w + i] = hh;
    NAV.walk[j * NAV.w + i] = blocked(x, y, hh) || (castle && castleBank(x, y)) ? 0 : 1;
  }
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
// A step across a corner is fine when the way itself is free: else a slanted gate can shut you out, though you fit through it.
function slantOk(i, j, ni, nj) {
  const [ax, ay] = centerOf(i, j), [bx, by] = centerOf(ni, nj), h = NAV.height[j * NAV.w + i];
  return [0.25, 0.5, 0.75].every(t => !blocked(ax + (bx - ax) * t, ay + (by - ay) * t, h));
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
      if (di && dj && (!okCell(i + di, j) || !okCell(i, j + dj)) && !slantOk(i, j, ni, nj)) continue;   // no corner cutting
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
// on the ice, one after the other from the pill beside the coins; the best skates do more of it (grand), the worst end on your bottom (clumsy)
const TRICKS = { twirl: { text: 'Twirl', time: 2.6, grand: { text: 'Grand twirl', time: 3.4 }, clumsy: { text: 'Try a twirl', time: 3.4 } }, leap: { text: 'Jump', time: 1.15, grand: { text: 'Triple jump', time: 1.8 }, clumsy: { text: 'Try a jump', time: 3 } },
  swan: { text: 'Glide like a swan', time: 3, grand: { text: 'Swan with a turn', time: 3.6 }, clumsy: { text: 'Try the swan', time: 3.4 } } };
const skillOf = (skates) => (skates ? RULES.skates[skates]?.skill ?? 'normal' : 'boots'), trickOf = (w, kind) => TRICKS[kind][skillOf(w.hasSkates)] ?? TRICKS[kind];
const WALK = 3.4;                 // metres a second for you and your friends, slower when tired, faster with Gust (paceOf, staminaTick)
class Walker {
  constructor(obj, x, y, speed = 3.2) {
    Object.assign(this, { obj, x, y, speed, target: null, yaw: 0, phase: 0, move: 0, lean: 0 });
    this.parts = Object.fromEntries(['body', 'head', 'arm_L', 'arm_R', 'leg_L', 'leg_R'].map(n => [n, obj.getObjectByName(n)]));
    this.baseY = Object.fromEntries(Object.entries(this.parts).map(([n, o]) => [n, o ? o.position.y : 0]));
    scene.add(obj);
    walkers.push(this);
    this.place();
  }
  place() {
    const swims = this.remote ? ice?.swim(this.x, this.y) ?? null : null;       // a friend skates, but on your screen the lake is water: there they swim
    this.swims = swims != null && hutFloor(this.x, this.y) == null;
    const want = this.swims ? swims - 0.78 + 0.03 * Math.sin(this.phase * 0.8) : groundY(this.x, this.y) - (this.drop || 0) + (this.bounce || 0) + (this.onIce && this.hasSkates ? BLADE : 0);
    // feet follow the ground; a step up onto a floor or deck is smoothed instead of popping
    this.yS = this.yS == null || Math.abs(want - this.yS) > 1.5 ? want : this.yS + (want - this.yS) * (want > this.yS ? 0.35 : 0.5);
    const [side, roll, turn] = this.reel ?? [0, 0, 0];                             // tipsy feet
    this.obj.position.set(this.x + Math.cos(this.yaw) * side, this.yS, -this.y - Math.sin(this.yaw) * side);
    this.obj.rotation.set(this.pitch || 0, this.yaw + (this.twirl || 0) + (this.spin || 0) + turn, (this.bank || 0) + roll, 'YXZ');
    if (!this.blob) {                            // soft contact shadow, so feet always sit on the ground
      this.blob = new THREE.Mesh(BLOB_GEO, BLOB_MAT);
      this.blob.renderOrder = 1;
      scene.add(this.blob);
    }
    this.blob.position.set(this.obj.position.x, groundY(this.x, this.y) + 0.04, this.obj.position.z);
    this.blob.visible = this.obj.parent === scene && !this.asleep && !this.swims;
    if (this.asleep) this.obj.visible = false;                                 // in bed, behind the door
  }
  stopActing() {
    const P = this.parts;
    this.acting = null; this.fallen = false; this.drop = 0; this.bounce = 0; this.twirl = 0; this.pitch = 0;
    for (const n of ['arm_L', 'arm_R', 'body', 'head', 'leg_L', 'leg_R']) if (P[n]) { P[n].rotation.z = 0; P[n].rotation.x = 0; }
    if (this.mug) this.mug.visible = false;
    for (const kind of ['pickaxe', ...Object.keys(RULES.castle.tools)]) if (this.held?.[kind]) this.held[kind].visible = false;           // they stay where the work is
  }
  swapModel(obj) {                 // a new villager look, same place, same tags
    const old = this.obj;
    wearScarf(obj, this.scarf);
    obj.visible = old.visible;
    for (const c of [...old.children]) if (c.isSprite || c === this.log) obj.add(c);
    if (this.tag) this.tag.position.y = tagHeight(obj);
    scene.remove(old);
    this.obj = obj;
    this.parts = Object.fromEntries(['body', 'head', 'arm_L', 'arm_R', 'leg_L', 'leg_R'].map(n => [n, obj.getObjectByName(n)]));
    this.baseY = Object.fromEntries(Object.entries(this.parts).map(([n, o]) => [n, o ? o.position.y : 0]));
    this.mug = null;
    scene.add(obj);
    this.place();
  }
  walkTo(x, y, usePath = true) {
    if (this === player) hopOffStage();
    const path = usePath && NAV.walk ? findPath(this.x, this.y, x, y) : null;
    this.path = path && path.length ? path : [[x, y]];
    this.target = this.path.shift();
    this.goal = [x, y];
    return !!path;
  }
  // on the Ferris wheel: the gondola carries you, legs tucked in
  ridePose() {
    market.seatAt(this.ride[0], this.ride[1], this.obj.position);
    this.yS = null; this.move = 0; this.yaw = market.yaw; this.obj.rotation.set(0, this.yaw, 0);
    for (const [n, x] of [['leg_L', -1.45], ['leg_R', -1.45], ['arm_L', -0.5], ['arm_R', -0.5]]) if (this.parts[n]) this.parts[n].rotation.x = x;
    if (this.blob) this.blob.visible = false;
  }
  update(dt, steer = null) {
    if (steer && this === player) hopOffStage();
    if (this.ride && market) return this.ridePose();
    if (this.fire?.[0] === 'dance' && bonfire) {
      if (this.remote || (!steer && !this.target)) return this.danceRound(dt);
      setFire(this, null);                                            // a tap or a key: you leave the dance
    }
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
    this.onIce = ice?.at(this.x, this.y) != null && hutFloor(this.x, this.y) == null;
    if (this.onIce) moving = this.skate(dt, dx, dy, len, steer);
    else if (this.v) { this.v = null; this.push = 0; }
    if (len > 0.001 && !this.onIce) {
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
    this.phase += dt * (this.onIce ? this.stride() : moving ? this.speed * 3.1 * stepsOf(this) : 1.6);
    this.animate(dt);
    this.place();
  }
  // dancing round the bonfire: your place in the ring comes from the clock, so everyone sees the same circle
  danceRound(dt) {
    const a = this.fire[1] + danceTurn(), tx = BONFIRE.x + Math.cos(a) * DANCE.r, ty = BONFIRE.y + Math.sin(a) * DANCE.r;
    const k = Math.min(1, dt * 6);
    this.x += (tx - this.x) * k; this.y += (ty - this.y) * k;
    const along = Math.atan2(-Math.sin(a), -Math.cos(a)), beat = DANCE_BEAT(), twirl = Math.floor(beat / (Math.PI * 8)) % 2 ? (beat / (Math.PI * 8) % 1) * Math.PI * 2 : 0;
    this.yaw = along + Math.sin(beat / 4) * 0.5 + twirl;
    this.move = 0; this.phase += dt * 6;
    this.animate(dt);
    this.place();
  }
  firePose() {
    const P = this.parts, [kind] = this.fire, t = performance.now() / 1000;
    const set = (n, x, z = 0) => { if (P[n]) { P[n].rotation.x = x; P[n].rotation.z = z; } };
    if (kind === 'dance') {
      const beat = DANCE_BEAT(), b = Math.sin(beat);
      set('arm_R', -2.2 + b * 0.8, -0.35); set('arm_L', -2.2 - b * 0.8, 0.35);
      set('leg_L', Math.max(0, b) * -0.7); set('leg_R', Math.max(0, -b) * -0.7);
      set('body', 0, Math.sin(beat / 2) * 0.16); set('head', 0, -Math.sin(beat / 2) * 0.14);
      this.bounce = Math.abs(b) * 0.14;
      return;
    }
    if (onStage(this)) {                                               // on the little stage you stand
      this.drop = -STAGE.up;
      if (kind === 'sit') return;
      set('leg_L', 0); set('leg_R', 0);
    } else {
      this.drop = 0.36 - (kind === 'roast' ? 0 : SEAT_UP);              // on the ground, or on a log
      set('leg_L', -1.45); set('leg_R', -1.45);
    }
    if (kind === 'roast') { set('arm_R', -1.05 + Math.sin(t * 1.7) * 0.05); set('arm_L', -0.5); }
    else if (kind === 'play') { const s = strumAt(); set('arm_R', -0.75 - s * 0.35, 0.25); set('arm_L', -1.05, 0.35); set('head', 0.08, Math.sin(t * 2.4) * 0.1); }
    else if (kind === 'sing') { const s = Math.sin(t * Math.PI * (92 / 60)); set('arm_R', -0.6 - 0.15 * s, -0.2); set('arm_L', -0.6 + 0.15 * s, 0.2); set('head', -0.22 + Math.sin(t * 7) * 0.05, s * 0.14); set('body', 0, s * 0.08); }
    else { set('arm_R', -0.5); set('arm_L', -0.5); }
  }
  // On the ice you have momentum: long strokes, wide bows, and you glide on when you stop. How well, says RULES.skating; in boots you slither along.
  skate(dt, dx, dy, d, steer) {
    const skill = RULES.skating[skillOf(this.hasSkates)], top = this.speed * skill.fast;
    if (this.fallen) d = 0;                                                    // on your bottom you only slide
    const v = this.v ??= [Math.sin(this.yaw) * this.speed * this.move, -Math.cos(this.yaw) * this.speed * this.move], was = Math.hypot(...v);
    const corner = !steer && this.path?.length;
    if (corner && d < 1.4) this.target = this.path.shift();                    // cut the corners of the way
    let ax = 0, ay = 0;
    if (d > 0.001) {
      const want = steer ? top * Math.min(1, d) : corner ? Math.min(top, 2 + d * 1.6) : Math.min(top, 0.9 + d * 1.5);
      ax = dx / d * want - v[0]; ay = dy / d * want - v[1];
      const a = Math.hypot(ax, ay), k = Math.min(1, skill.grip * dt / (a || 1));
      ax *= k; ay *= k;
    } else { const k = Math.min(1, ((this.fallen ? 1.6 : skill.brake) + 0.35 / Math.max(was, 0.1)) * dt); ax = -v[0] * k; ay = -v[1] * k; }
    const side = was > 0.3 ? (v[0] * ay - v[1] * ax) / was / dt : 0;           // how hard you turn: you lean into the bow
    v[0] += ax; v[1] += ay;
    this.bank = (this.bank || 0) + (THREE.MathUtils.clamp(-side * 0.05, -0.28, 0.28) - (this.bank || 0)) * Math.min(1, dt * 5);
    this.push = (this.push || 0) + ((d > 0.001 ? 1 : 0) - (this.push || 0)) * Math.min(1, dt * 4);
    const pace = Math.hypot(...v), h0 = heightAt(this.x, this.y).h;
    if (pace < 0.08 && d <= 0.001) { v[0] = v[1] = 0; return false; }
    const base = Math.atan2(v[1], v[0]), step = pace * dt;
    for (const off of [0, 0.35, -0.35, 0.8, -0.8, 1.3, -1.3]) {
      const a = base + off, nx = this.x + Math.cos(a) * step, ny = this.y + Math.sin(a) * step;
      if (blocked(nx, ny, h0, this.x, this.y)) continue;
      this.x = nx; this.y = ny;
      if (off) { const keep = pace * Math.cos(off); v[0] = Math.cos(a) * keep; v[1] = Math.sin(a) * keep; }     // along the edge, a little slower
      if (!steer?.[2] && pace > 0.35 && performance.now() - keyDriving > 200) { const to = Math.atan2(Math.cos(a), -Math.sin(a)) - this.yaw; this.yaw += Math.atan2(Math.sin(to), Math.cos(to)) * Math.min(1, dt * 8); }
      this.bump = 0;
      return pace > 0.25;
    }
    v[0] *= -0.3; v[1] *= -0.3;                                                // a soft bump
    if (this.target && (this.bump = (this.bump || 0) + 1) < 4) this.walkTo(...this.goal);      // you slid off the way: look for it again
    else { this.target = null; this.path = []; }
    return false;
  }
  stride() { return !this.hasSkates ? 1.6 + 7 * this.move : 1.5 + 3.2 * (this.push || 0) * Math.min(1, this.pace ?? Math.hypot(...(this.v ?? [0, 0])) / 3); }
  remoteUpdate(dt) {            // other players: glide toward where the network says they are
    const n = this.net;
    this.onIce = ice?.at(this.x, this.y) != null && hutFloor(this.x, this.y) == null;
    const dx = n.x - this.x, dy = n.y - this.y, d = Math.hypot(dx, dy);
    let moving = false;
    if (d > 12) { this.x = n.x; this.y = n.y; }
    else if (d > 0.05) {
      const step = this.onIce ? Math.min(d, Math.max(0.6, d * 3.5) * dt) : Math.min(d, Math.max(this.speed, d * 2) * dt);      // on the ice they don't stop at every step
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
    if (this.onIce) {
      const fast = Math.min(1, d * 3.5 / 3);
      this.pace = (this.pace || 0) + (fast - (this.pace || 0)) * Math.min(1, dt * 4);
      this.push = this.pace;
      const turn = Math.atan2(Math.sin(this.yaw - (this.yawWas ?? this.yaw)), Math.cos(this.yaw - (this.yawWas ?? this.yaw))) / Math.max(dt, 1e-3);
      this.bank = (this.bank || 0) + (THREE.MathUtils.clamp(-turn * this.pace * 0.15, -0.28, 0.28) - (this.bank || 0)) * Math.min(1, dt * 5);
    }
    this.yawWas = this.yaw;
    this.phase += dt * (this.onIce ? this.stride() : walking ? this.speed * 3.1 * stepsOf(this) : 1.6);
    this.animate(dt);
    this.place();
  }
  // after a strong drink: the way weaves a little to both sides, the head rolls, arms out for balance, now and then a hiccup.
  // Only the picture weaves, the villager really walks the straight way, so nobody ends up in a wall or the lake.
  stagger(dt, free) {
    this.tipsy = this.asleep ? 0 : Math.max(0, this.tipsy - dt); this.tipT = (this.tipT || 0) + dt;
    const want = free ? Math.min(1, this.tipsy / 8) : 0, k = this.tip = (this.tip || 0) + (want - (this.tip || 0)) * Math.min(1, dt * 2.5), t = this.tipT, m = this.move, P = this.parts;
    if (!this.tipsy && k < 0.01) { this.reel = null; this.tip = 0; return; }
    const weave = Math.sin(t * 1.9) + 0.45 * Math.sin(t * 3.1 + 1);
    this.reel = [weave * 0.2 * m * k, (Math.cos(t * 1.9 + 0.5) * (0.05 + 0.13 * m) + Math.sin(t * 3.1) * 0.03) * k, Math.cos(t * 1.9) * 0.3 * m * k];
    if (!free) return;
    const hic = t % 5.5, jump = hic < 0.3 ? Math.sin(hic / 0.3 * Math.PI) * k : 0;
    this.bounce += jump * 0.07;
    if (P.head) { P.head.rotation.z += Math.sin(t * 1.9 - 0.8) * 0.16 * k; P.head.rotation.x -= jump * 0.3; }
    if (P.arm_L && P.arm_R) { const out = (0.25 + 0.2 * Math.sin(t * 2.7)) * (0.3 + 0.7 * m) * k; P.arm_L.rotation.z += out; P.arm_R.rotation.z -= out; }
  }
  animate(dt = 0) {
    this.animateBase();
    if (this.onIce && this.hasSkates) this.skatePose();
    else if (this.skated) {                                          // back on the ground: the skates come off
      this.skated = false; this.bank = 0; if (!this.acting) this.pitch = 0;
      for (const n of ['arm_L', 'arm_R', 'leg_L', 'leg_R']) if (this.parts[n]) this.parts[n].rotation.z = 0;
      wearSkates(this, null);
    }
    if (this.onIce && !this.hasSkates) this.slipPose();
    if (this.swims) this.swimPose(dt);
    if (!this.acting) this.bounce = this.happy ? Math.abs(Math.sin(this.phase)) * 0.13 * this.move : 0;      // a spring in the step
    if (this.fire && !this.acting && this.move < 0.3) this.firePose();
    const P = this.parts;
    if (!this.acting && P.body) P.body.rotation.x = this.lean * this.move;   // lean into the slope
    const free = !this.acting && !this.onIce && !this.swims && !this.fire && !this.skated;
    carryYourself(this, dt, free, free && !this.carrying && !this.asleep && !this.mug?.visible && !Object.values(this.held ?? {}).some(o => o.visible) && !P.arm_R?.children.some(o => o.visible));      // a walk of their own, and a small scene when they stand still
    if (this.tipsy > 0 || this.reel) this.stagger(dt, free);
    if (this.carrying && P.arm_R) P.arm_R.rotation.set(-2.5, 0, 0);          // steadying the log on the shoulder
    const a = this.acting;
    if (a) {
      a.t += dt;
      const k = a.t;
      if (a.kind === 'chop' && P.arm_R && P.arm_L) {
        const sw = Math.sin(k * 9);
        P.arm_R.rotation.x = -1.6 + sw * 1.1; P.arm_L.rotation.x = -1.3 + sw * 1.0;
        if (P.body) P.body.rotation.x = 0.12 + sw * 0.08;
      }
      if (a.kind === 'dig' && P.arm_R && P.arm_L) {                    // up slowly, down hard, a short rest on the stone
        const u = (k % 1.6) / 1.6, up = u < 0.55 ? Math.sin(u / 0.55 * Math.PI / 2) : u < 0.7 ? 1 - ((u - 0.55) / 0.15) ** 2 : 0;
        P.arm_R.rotation.x = -0.75 - up * 2.0; P.arm_L.rotation.x = -0.7 - up * 1.85;
        if (P.body) P.body.rotation.x = 0.22 - up * 0.3;
      }
      if (a.kind === 'build' && P.arm_R && P.arm_L) {                  // the work at the castle, another one with every tool
        const u = (k % 1.5) / 1.5, s = Math.sin(k * 5), R = P.arm_R.rotation, L = P.arm_L.rotation, B = P.body?.rotation;
        if (a.tool === 'shovel') { const up = Math.max(0, Math.sin(u * Math.PI * 2)); R.x = -0.5 - up * 1.1; L.x = -0.75 - up * 0.9; if (B) { B.x = 0.35 - up * 0.3; B.z = up * 0.12; } }                          // in, lift, throw
        if (a.tool === 'trowel') { R.x = -1.35 + s * 0.25; R.z = Math.sin(k * 2.5) * 0.45; L.x = -1.2; if (B) B.x = 0.14; }                                                                     // spread the mortar
        if (a.tool === 'pulley') { R.x = -1.7 + s * 0.75; L.x = -1.7 - s * 0.75; if (B) B.x = -0.1 + s * 0.05; if (P.head) P.head.rotation.x = -0.25; }                                           // hand over hand on the rope
        if (a.tool === 'ladder') { const step = Math.sin(k * 6); R.x = -2.5 + step * 0.35; L.x = -2.5 - step * 0.35; if (P.leg_L) P.leg_L.rotation.x = -0.35 - step * 0.35; if (P.leg_R) P.leg_R.rotation.x = -0.35 + step * 0.35; this.drop = -(0.55 + 0.35 * Math.sin(k * 0.8)); if (this.held?.ladder) this.held.ladder.position.y = 1.55 + this.drop; }     // up and down the rungs, the ladder stands still
        if (a.tool === 'oilcan') { R.x = -1.9 + s * 0.12; R.z = Math.sin(k * 1.4) * 0.3; L.x = -0.3; if (P.head) P.head.rotation.x = -0.15; }                                                     // a drop here, a drop there
      }
      if (a.kind === 'drink' && P.arm_R) {
        P.arm_R.rotation.x = k < 0.5 ? -k * 4.2 : -2.1 + Math.sin(k * 3) * 0.15;
        if (P.head) P.head.rotation.x = k > 0.5 ? -0.25 : 0;
      }
      if (a.kind === 'munch' && P.arm_R) {                             // off the stick and into your mouth
        P.arm_R.rotation.x = -2.1 + Math.sin(k * 9) * 0.12;
        if (P.head) P.head.rotation.x = -0.12 + Math.sin(k * 9) * 0.08;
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
      if (TRICKS[a.kind]) this.trickPose(a.kind, Math.min(1, k / a.dur));
      if (a.t >= a.dur) {
        this.stopActing();
        a.done?.();
      }
    }
  }
  skatePose() {                  // one long stroke after the other; without a stroke you stand and glide
    const P = this.parts, s = Math.sin(this.phase), u = this.push || 0, go = this.move;
    if (!this.skated) { this.skated = true; }
    wearSkates(this, this.hasSkates);                                // nothing to do, unless the pair or the look changed
    const clumsy = skillOf(this.hasSkates) === 'clumsy';
    if (!this.acting) this.pitch = 0.05 * go + 0.13 * u * go;
    for (const [n, side] of [['L', 1], ['R', -1]]) {
      const out = Math.max(0, s * side) * u * go * (clumsy ? 0.55 : 1), leg = P['leg_' + n], arm = P['arm_' + n];
      if (leg) { leg.rotation.x = out * 0.75 - this.pitch - 0.10 * go * (1 - out); leg.rotation.z = side * (0.05 + out * 0.42); }
      if (arm) { arm.rotation.x = -s * side * 0.75 * u * go; arm.rotation.z = side * (0.12 + (0.45 - 0.25 * u) * go); }     // arms out while you glide
    }
    const low = -0.035 * go + 0.03 * Math.abs(s) * u * go;
    for (const n of ['body', 'head', 'arm_L', 'arm_R']) if (P[n]) P[n].position.y = this.baseY[n] + low;
    if (P.head) P.head.rotation.x = -this.pitch * 0.7;
    if (clumsy && !this.acting) {                                    // rowing with both arms, never quite upright
      const w = Math.sin(this.phase * 0.9) * Math.sin(this.phase * 0.37 + 1), r = this.phase * 2.3;
      for (const [n, side] of [['L', 1], ['R', -1]]) if (P['arm_' + n]) { P['arm_' + n].rotation.x = -1.1 * go * Math.sin(r + side); P['arm_' + n].rotation.z = side * (0.2 + (0.9 + 0.45 * w * side) * go); }
      this.bank = 0.17 * w * go; this.pitch += 0.12 * go * Math.sin(this.phase * 0.7);
    }
  }
  slipPose() {                   // boots on ice: small careful steps, arms out, a wobble now and then
    const P = this.parts, go = this.move, w = Math.sin(this.phase * 0.43) * Math.sin(this.phase * 0.17 + 1);
    this.skated = true;
    for (const [n, side] of [['L', 1], ['R', -1]]) {
      if (P['leg_' + n]) P['leg_' + n].rotation.x *= 0.5;
      if (P['arm_' + n] && !this.acting) { P['arm_' + n].rotation.x = 0.25 * w * side; P['arm_' + n].rotation.z = side * (0.15 + 0.75 * go + 0.3 * w * side * go); }
    }
    this.bank = 0.09 * w * go;
  }
  swimPose(dt) {
    const P = this.parts, s = Math.sin(this.phase * 0.55);
    for (const [n, side] of [['L', 1], ['R', -1]]) if (P['arm_' + n]) { P['arm_' + n].rotation.x = -1.35 + 0.35 * s; P['arm_' + n].rotation.z = side * (0.5 + 0.45 * s); }
    if ((this.rings = (this.rings || 0) - dt) < 0) { this.rings = 1.1; WATER_LIFE.ring(this.x, this.y, ice.swim(this.x, this.y) ?? 0, 0.8); }
  }
  tumblePose(kind, k) {          // a brave try, then down on your bottom, still turning, and up again
    const P = this.parts, ease = (v) => { const t = THREE.MathUtils.clamp(v, 0, 1); return t * t * (3 - 2 * t); }, start = ease(k / 0.12), down = ease((k - 0.34) / 0.1), sit = down * (1 - ease((k - 0.84) / 0.14)), row = Math.sin(k * 60) * start * (1 - down);
    const air = THREE.MathUtils.clamp((k - 0.14) / 0.24, 0, 1), goes = 1 - ease((k - 0.9) / 0.1);
    this.fallen = down > 0.3 && k < 0.93;
    this.twirl = { twirl: 4, leap: 2, swan: 0 }[kind] * Math.PI * (1 - (1 - Math.min(1, k / 0.78)) ** 2);
    this.bounce = kind === 'leap' ? 4 * air * (1 - air) * 0.4 : 0;
    this.pitch = (kind === 'swan' ? 0.55 : 0.15) * start * (1 - down) - 0.16 * sit; this.bank = 0.2 * row;
    this.drop = 0.43 * sit;
    for (const [n, side] of [['L', 1], ['R', -1]]) {
      const leg = P['leg_' + n], arm = P['arm_' + n];
      if (leg) { leg.rotation.x = -1.45 * sit + (side < 0 ? 0.7 : -0.1) * start * (1 - down); leg.rotation.z = side * 0.22 * sit; }
      if (arm) { arm.rotation.x = 0.55 * sit - (0.9 + 0.7 * row * side) * start * (1 - down); arm.rotation.z = side * (0.35 * sit + 1.25 * start * (1 - down)) * goes; }
    }
    if (P.head) { P.head.rotation.x = 0.1 * sit; P.head.rotation.z = 0.12 * sit * Math.sin(k * 26); }      // a little dizzy
  }
  trickPose(kind, k) {
    const skill = skillOf(this.hasSkates), grand = skill === 'grand';
    if (skill === 'clumsy') return this.tumblePose(kind, k);
    const P = this.parts, inOut = Math.min(1, k * 5, (1 - k) * 5), soft = inOut * inOut * (3 - 2 * inOut), turned = k * k * (3 - 2 * k);
    const set = (n, x, z) => { if (P[n]) { P[n].rotation.x += (x - P[n].rotation.x) * soft; P[n].rotation.z += (z - P[n].rotation.z) * soft; } };
    if (kind === 'twirl') {                                          // arms up over the head, one foot at the knee
      this.twirl = turned * Math.PI * (grand ? 18 : 10); this.pitch = 0;
      set('arm_L', -2.75, 0.45); set('arm_R', -2.75, -0.45); set('leg_L', 0, 0); set('leg_R', -0.75, 0.35);
    }
    if (kind === 'leap') {                                           // crouch, up and once round, land softly
      const air = THREE.MathUtils.clamp((k - 0.2) / 0.6, 0, 1);
      this.bounce = 4 * air * (1 - air) * (grand ? 2 : 0.95); this.twirl = air * air * (3 - 2 * air) * Math.PI * (grand ? 6 : 2); this.pitch = k < 0.2 ? 0.25 * k / 0.2 : 0.25 * (1 - air);
      set('arm_L', air > 0 && air < 1 ? -1.2 : 0.8, 0.9); set('arm_R', air > 0 && air < 1 ? -1.2 : 0.8, -0.9); set('leg_L', 0.35, 0.15); set('leg_R', -0.45, -0.1);
    }
    if (kind === 'swan') {                                           // flat over one leg, the other one high behind, arms like wings
      this.pitch = 0.85 * soft; this.bounce = 0.42 * (1 - Math.cos(this.pitch)); if (grand) this.twirl = turned * Math.PI * 4;
      set('leg_L', -this.pitch, 0); set('leg_R', 0.75, 0); set('arm_L', -0.15, 1.45); set('arm_R', -0.15, -1.45);
      if (P.head) P.head.rotation.x = -0.6 * soft;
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
  addGlowLights(o);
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

// The wood workshop (sell your logs) stands south of the landing, the tool shop beside it.
let woodShop = null, toolShop = null, tavern = null, greenhouse = null, robotStore = null, tailor = null, farm = null, quarry = null, wagon = null;
moodHooks.push(setShopLight);
async function placeShop(name, x, y, what, blocks, yaw = Math.PI, more = {}) {
  const shop = await loadShop(name, { ...more, loader, renderer, prepare: (m) => addSeeThrough(m, 'shop-see-through') });
  shop.obj.position.set(x, groundAt(x, y), -y);
  shop.obj.rotation.y = yaw;
  scene.add(shop.obj);
  const stands = new THREE.Box3().setFromObject(shop.obj);
  clearFlowers((fx, fy) => fx > stands.min.x && fx < stands.max.x && -fy > stands.min.z && -fy < stands.max.z);
  const at = shop.hook('serve');
  shop.obj.userData.what = what;
  shop.obj.userData.spot = [at.x, -at.z];
  for (const [x0, y0, x1, y1] of blocks) {                                 // solid parts, in the model's own metres (front at -y)
    const nx = Math.max(1, Math.round((x1 - x0) / 0.7)), ny = Math.max(1, Math.round((y1 - y0) / 0.7));
    for (let i = 0; i <= nx; i++) for (let j = 0; j <= ny; j++) addObstacle(...siteToIsland({ x, y, yaw }, x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny), 0.42, name);
  }
  return shop;
}
// One level for the whole landing, then the stone paths. The buildings follow.
async function buildLanding() {
  const level = terrainGroundAt(CAMP.x, CAMP.y), all = [...PAVED, ...SHOPS];
  if (STUDIO) { for (const s of all) s.level = level; levelPlot(landingMiddle(CAMP), LEVEL_REACH.landing); }
  all.forEach(clearTreesFor);
  const paving = await layPaving({ cells: LANDING.cells, gates: LANDING.gates, at: CAMP, ground: terrainGroundAt, tools: { loader, renderer, prepare: () => {} } });
  scene.add(paving.obj);
  pavedTiles.push(...paving.tiles);
  stonesAt = pavingHeights(pavedTiles);
  // grass along the border and in a few joints, as a mesh of its own beside the wild flowers
  if (FLOWERS) {
    const grass = FLOWERS.add(verge(paving.tiles).map((g, k) => ({ kind: 'grass', i: k % 3, x: g.x, y: g.y, z: terrainGroundAt(g.x, g.y) + (g.inside ? 0.03 : -0.03), sc: g.scale, rot: g.rot })));
    grass.name = 'landing grass';
    scene.add(grass); flowerMeshes.push(grass); settle(grass);
  }
  await Promise.all(LANDING.lights.map(async ([name, dx, dy, turn]) => {
    const m = await loadPiece(name, { loader, renderer, prepare: () => {} }), x = CAMP.x + dx, y = CAMP.y + dy;
    m.position.set(x, terrainGroundAt(x, y) - 0.02, -y); m.rotation.y = turn * Math.PI / 180; m.name = 'landing light';
    scene.add(m); streetLights.push(m);
    addObstacle(x, y, 0.3, 'street light');
  }));
  return paving;
}
// Where they stand: bushPlaces in site/plots.js. You walk around them.
const bushes = [];
function buildBushes() {
  if (!NEW) return;
  const { places, rand } = bushPlaces(CAMP, { SHOPS, PAVED }), tufts = [], plots = [...homes.values(), ...gardens.values()].map(h => h.st);
  const stands = places.filter(b => plots.every(p => outside(...islandToSite(p, b.x, b.y), p.fp) > 1) && !blocked(b.x, b.y, groundAt(b.x, b.y)));
  for (const kind of [1, 2, 3]) {
    const T = NEW['bush' + kind], items = stands.filter(b => b.kind === kind);
    if (!items.length) continue;
    const mesh = instance(T.geometry, items, b => ({ x: b.x, y: b.y, scale: [b.size, b.size, b.size], rotY: b.rot, foot: 0.25, shade: bushShade(b) }), T.materials);
    mesh.name = 'bushes'; bushes.push(mesh);
  }
  stands.forEach((b, i) => {
    b.tag = 'tree:bush' + i;                              // like a tree: a home may be built here, the bush makes room
    addObstacle(b.x, b.y, 0.6 * b.size, b.tag);
    for (let k = 0; k < 4; k++) { const a = rand() * 6.283, r = b.size * (0.9 + rand() * 0.5); tufts.push({ kind: 'grass', i: k % 3, x: b.x + Math.cos(a) * r, y: b.y + Math.sin(a) * r, sc: 0.7 + rand() * 0.5, rot: a }); }
  });
  clearFlowers((x, y) => stands.some(b => Math.hypot(b.x - x, b.y - y) < 0.9 * b.size));
  if (FLOWERS) { const grass = FLOWERS.add(tufts); scene.add(grass); flowerMeshes.push(grass); instanced.push(grass); settle(grass); }
}
let pigeons = null;                       // they need the finished landing: they never land where something stands
async function buildPigeons() {
  const flat = (x, y) => { const h = groundAt(x, y) - terrainGroundAt(x, y); return h > 0.03 && h < 0.1; };
  const free = (x, y) => [[0, 0], [0.25, 0], [-0.25, 0], [0, 0.25], [0, -0.25]].every(([a, b]) => flat(x + a, y + b)) && !blocked(x, y, groundAt(x, y));
  const spots = LANDING.cells.flatMap(([i, j]) => Array(Math.abs(i) < 2 && Math.abs(j) < 2 ? 3 : 1).fill([CAMP.x + i * TILE, CAMP.y + j * TILE]));   // mostly on the square
  pigeons = await letPigeons({ scene, loader, spots, free, groundAt });
}
async function buildWoodShop() {
  woodShop = await placeShop('workshop', WORKSHOP.x, WORKSHOP.y, 'storehouse', WORKSHOP.solid, WORKSHOP.yaw);
  storeObj = woodShop.obj;
  setShopLight(moodName);
  coinModel = await loadCoin({ loader, renderer, prepare: () => {} }).catch(() => null);
}
async function buildToolShop() {
  toolShop = await placeShop('toolshop', TOOLSHOP.x, TOOLSHOP.y, 'workshop', TOOLSHOP.solid, TOOLSHOP.yaw);
  workshopObj = toolShop.obj;
}
// Kettle & Keg, the tavern, looks over the landing. Its plot is TAVERN, next to CAMP.
async function buildTavern() {
  tavern = await placeShop('tavern', TAVERN.x, TAVERN.y, 'bar', TAVERN.solid, TAVERN.yaw);
  barObj = tavern.obj;
}
// Sprout & Sprocket, the greenhouse: garden plots and seeds.
async function buildGreenhouse() {
  greenhouse = await placeShop('greenhouse', GREENHOUSE.x, GREENHOUSE.y, 'greenhouse', GREENHOUSE.solid, GREENHOUSE.yaw);
}

// Bolt & Buddy, the robot store: Pip for your garden, Glim, Lug and Gust to walk with you.
async function buildRobotStore() {
  robotStore = await placeShop('robotstore', ROBOTS.x, ROBOTS.y, 'robotstore', ROBOTS.solid, ROBOTS.yaw);
}

// Bobbin & Brass, the tailor: hats. Its sewing machine makes its own awning.
async function buildTailor() {
  tailor = await placeShop('tailor', TAILOR.x, TAILOR.y, 'tailor', TAILOR.solid, TAILOR.yaw);
}

// The order board stands on the square where you arrive. What it does is further down (Daily orders).
let orderBoard = null;
async function buildOrderBoard() {
  const x = CAMP.x + BOARD.dx, y = CAMP.y + BOARD.dy, st = { x, y, yaw: 0 }, board = await loadOrderBoard(homeTools);
  board.obj.position.set(x, groundAt(x, y), -y);
  board.obj.userData.what = 'orders'; board.obj.userData.spot = siteToIsland(st, ...BOARD.spot);
  scene.add(board.obj);
  for (const [x0, y0, x1, y1] of BOARD.solid) for (let i = 0; i <= 4; i++) addObstacle(...siteToIsland(st, x0 + (x1 - x0) * i / 4, y0 + (y1 - y0) * i / 4), 0.3, 'order board');
  orderBoard = board;
}

// Cluck & Cog, the farmer's house: a mechanical hen on the farm lane south of the lake. The rules of the farm are further down (Farm).
async function buildFarm() {
  farm = await placeShop(FARM.model, FARM.x, FARM.y, 'farm', FARM.solid, FARM.yaw);
}
// Mole & Mallet, the quarry in the mountain behind the lake. Breaking stone is further down (Quarry). The old island is not dug up: there no home needs stone.
async function buildQuarry() {
  if (!STUDIO) { if (!WORLD.online) WORLD.village.stone = null; return; }
  quarry = await placeShop(QUARRY.model, QUARRY.x, QUARRY.y, 'quarry', QUARRY.solid, QUARRY.yaw);
  quarry.obj.position.y = QUARRY.level;
  wagon = runQuarry(quarry);
}
// Cog & Crown, the castle gate. Tasks and building are further down (The castle).
let castle = null;
async function buildCastle() {
  if (!STUDIO) return;
  castle = loadCastle({ tools: homeTools, warm: WARM, onLand: dragonLanded });
  castle.obj.position.set(CASTLE.x, CASTLE.level, -CASTLE.y); castle.obj.rotation.y = CASTLE.yaw; castle.obj.userData.spot = castleSpot();
  scene.add(castle.obj);
  clearFlowers((x, y) => [CASTLE, CASTLE_LAWN].some(s => outside(...islandToSite(s, x, y), s.fp) <= 0));
}
// The bridge over the river, the stone steps up to the quarry, their lights (site/bridge.js, site/steps.js).
async function buildWays() {
  if (!STUDIO) return;
  const stand = (shop, site, planks) => { shop.obj.position.y = site.level; shop.obj.add(planks); floors.push(planks); shop.obj.updateMatrixWorld(true); return shop; };
  const [b, stones] = await Promise.all([placeShop('bridge', BR.BRIDGE.x, BR.BRIDGE.y, 'bridge', [], BR.BRIDGE.yaw, { light: false }), loadPiece('stonestep', homeTools)]);
  bridge = stand(b, BR.BRIDGE, BR.walkingFloor());
  scene.add(drawStones(stones, terrainGroundAt).obj);
  for (const [x, y] of STEP_POSTS) addObstacle(x, y, 0.1, 'step post');
  await Promise.all(STEP_LAMPS.map(async ([x, y, turn]) => {
    const m = await loadPiece('pathlight', homeTools);
    m.position.set(x, terrainGroundAt(x, y) - 0.03, -y); m.rotation.y = turn; m.name = 'step light';
    scene.add(m); streetLights.push(m); addObstacle(x, y, 0.3, 'step light');
  }));
}
// The cow, pig and goat farms out in the countryside. What you do there is further down (Animal farms). No real lamp light of their own, only glowing windows.
const pastures = [];                      // { st, shop, herd, sign, goods }
async function buildPastures() {
  if (!STUDIO) return;                                                    // the old island has other hills there
  pastures.push(...await Promise.all(ANIMAL_FARMS.map(async (st) => ({ st, shop: await placeShop(st.model, st.x, st.y, 'pasture', st.solid, st.yaw, { light: false }), herd: null }))));   // in this order in Places
}
async function buildHerds() {
  for (const p of pastures) {
    const [x0, y0, x1, y1] = p.st.paddock;
    const free = (x, y) => { const [u, v] = islandToSite(p.st, x, y); return u > x0 && u < x1 && v > y0 && v < y1 && !blocked(x, y, groundAt(x, y)); };
    p.herd = await letGraze({ scene, loader, farm: p.st, free, groundAt });
    p.shop.obj.userData.farm = p.st.animal;
    if (!WORLD.pastures) continue;                                        // a database that doesn't sell them yet
    p.goods = await layGoods({ scene, loader, farm: p.st, good: RULES.pastures.kinds[p.st.animal].good, groundAt });
    p.sign = await loadNameSign(homeTools);
    const [x, y] = siteToIsland(p.st, ...FOR_SALE[p.st.animal].sign), { obj } = p.sign;
    obj.position.set(x, groundAt(x, y), -y); obj.rotation.y = p.st.yaw; Object.assign(obj.userData, p.shop.obj.userData); scene.add(obj);
    for (const dx of [-0.45, 0, 0.45]) { const [sx, sy] = FOR_SALE[p.st.animal].sign; addObstacle(...siteToIsland(p.st, sx + dx, sy), 0.3, 'farm sign'); }
    pastureSign(p);
  }
}
function updatePastures(dt) {
  const people = [player, ...peers.values()].filter(Boolean);
  for (const { st, shop, herd, sign, goods } of pastures) {
    const here = Math.hypot(camera.position.x - st.x, camera.position.z + st.y) < 100;      // farther away the animals are too small to see
    if (here) shop.update(dt);
    goods?.show(goodsWaiting(pastureRow(st.animal)));
    if (here) sign?.update(dt);
    herd?.show(here); if (here) herd?.update(dt, people, lampLevel());
  }
}
// the two fields beside it: always there, so nobody builds on them, and planted once somebody farms
async function buildFields() {
  if (!farm || !WORLD.farms) return;
  await Promise.all(FIELDS.map(async (st) => {
    const g = WORLD.farms.find(f => f.id === st.id), h = { field: st.id, st, g: fieldRow(g), model: null, ripe: null };
    for (const [x, y, r] of gardenSolid()) addObstacle(...siteToIsland(st, x, y), r, 'field:' + st.id);
    h.model = await loadGarden(h.g, homeTools);
    h.model.obj.position.set(st.x, st.level, -st.y); h.model.obj.rotation.y = st.yaw;
    h.model.obj.userData.what = 'field'; h.model.obj.userData.field = h;
    scene.add(h.model.obj); fields.set(st.id, h);
  }));
  clearFlowers((x, y) => FIELDS.some(st => outside(...islandToSite(st, x, y), st.fp) < 0.4));
}
let hens = null, nests = null;            // like the pigeons they need the finished ground
async function buildYard() {
  if (!farm) return;
  const spots = NESTS.map(p => siteToIsland(FARM, ...p));
  const inYard = (x, y) => { const [u, v] = islandToSite(FARM, x, y); return u > YARD[0] && u < YARD[2] && v > YARD[1] && v < YARD[3]; };
  const free = (x, y) => inYard(x, y) && [[0, 0], [0.3, 0], [-0.3, 0], [0, 0.3], [0, -0.3]].every(([a, b]) => !blocked(x + a, y + b, groundAt(x + a, y + b))) && spots.every(([sx, sy]) => Math.hypot(sx - x, sy - y) > 0.4);
  clearFlowers((x, y) => spots.some(([sx, sy]) => Math.hypot(sx - x, sy - y) < 0.6));
  nests = await layNests({ scene, loader, spots, groundAt });
  hens = await letPigeons({ scene, loader, spots: spots.map(([x, y]) => [x + (x - FARM.x) * 0.12, y + (y - FARM.y) * 0.12]), free, groundAt, ...HENS });
}

// Gill & Gear, the fishing hut in the lake: a mechanical fish on a deck, a bridge to the southern shore, two fishing spots.
let hutLake = null;
async function buildFishHut() {
  if (!RIVER) return;                                                     // the old island has no lake
  const level = RIVER.level(HUT.x, HUT.y);
  const hut = await placeShop('fishhut', HUT.x, HUT.y, 'fishhut', [], HUT.yaw);
  hut.obj.position.y = level;
  const planks = walkingFloor(); hut.obj.add(planks); floors.push(planks); hut.obj.updateMatrixWorld(true);
  hut.rods = ['rod_a', 'rod_b'].map(n => hut.obj.getObjectByName(n));
  SPOTS.forEach((s, i) => {
    const stand = siteToIsland(HUT, ...s.stand), bob = siteToIsland(HUT, ...s.bob);
    fishingSpots[i] = { stand, bob, level, a: Math.atan2(bob[1] - stand[1], bob[0] - stand[0]) };
  });
  hutLake = hutWater({ lake: RIVER, scene, level, toIsland: (x, y) => siteToIsland(HUT, x, y) });
  hutLevel = level; fishHut = hut;
}

// The places far from the landing: the farms, the quarry, the building site and the fishing hut. Their ground is made with
// the landing (the trees go, the land is level), their models load once you can play, so you don't wait for them.
function levelFarPlaces() {
  if (RIVER) {
    HUT_LANDING.level = RIVER.level(HUT.x, HUT.y) + DECK - 0.03;
    levelPlot(HUT_LANDING, LEVEL_REACH.hut);
    clearTreesFor(HUT_LANDING);
  }
  for (const st of [FARM, ...FIELDS]) {                    // one after the other, as in the Studio (level in site/scenery.js)
    const hs = plotGrid(st.fp).map(p => terrainGroundAt(...siteToIsland(st, ...p)));
    st.level = STUDIO ? hs.reduce((a, h) => a + h, 0) / hs.length : Math.max(...hs) - 0.05;
    if (STUDIO) levelPlot(st, LEVEL_REACH.farm);
    clearTreesFor(st);
  }
  if (!STUDIO) return;                                                    // the old island has other hills there
  for (const st of ANIMAL_FARMS) {                         // after the farm and its fields, as in the Studio
    const hs = plotGrid(st.fp).map(p => terrainGroundAt(...siteToIsland(st, ...p)));
    st.level = hs.reduce((a, h) => a + h, 0) / hs.length;
    levelPlot(st, LEVEL_REACH.pasture);
    clearTreesFor(st);
  }
  const hs = plotGrid(MARKET.fp).map(p => terrainGroundAt(...siteToIsland(MARKET, ...p)));      // after the animal farms, as in the Studio
  MARKET.level = hs.reduce((a, h) => a + h, 0) / hs.length;
  levelPlot(MARKET, LEVEL_REACH.market);
  clearTreesFor(MARKET);
  for (const [x, y, up] of MARKET_LAMPS) {                 // its lamps join the street lights: a pool of light each, the one real light goes to the nearest
    const lamp = new THREE.Object3D(), [ix, iy] = siteToIsland(MARKET, x, y);
    lamp.name = 'hook_light'; lamp.position.set(ix, MARKET.level + up, -iy);
    streetLights.push(lamp);
  }
  buildCampfire();
  QUARRY.level = QUARRY.yard;
  levelPlot(QUARRY, LEVEL_REACH.quarry);
  clearTreesFor(QUARRY);
  CASTLE.level = CASTLE_LAWN.level = CASTLE.yard;
  levelPlot(CASTLE, LEVEL_REACH.castle);
  clearTreesFor(CASTLE); clearTreesFor(CASTLE_LAWN);
}
async function buildFarPlaces() {
  const failed = (name) => (error) => { console.error(`${name} could not load`, error); toast(`${name} unavailable. Reload to try again.`); };
  await Promise.all([
    buildFishHut().catch(failed('Fishing hut')),
    buildFarm().catch(failed('Farm')).then(() => Promise.all([buildFields().catch(e => console.warn('No fields', e)), buildYard().catch(e => console.warn('No hens', e))])),
    buildPastures().then(buildHerds).catch(e => console.warn('No animal farms', e)),
    buildFarmersMarket().catch(e => console.warn('No farmers market', e)),
    buildBonfireModels().catch(e => console.warn('No bonfire', e)),
    buildQuarry().catch(failed('Quarry')),
    buildCastle().catch(e => console.warn('No castle', e)),
  ]);
}
// What is solid out there, read into the walking map a few rows at a time, so the game doesn't stop.
async function readFarNav() {
  const [i0, j0] = cellOf(-135, -105), [i1, j1] = cellOf(0, 148);         // every far place, and the banks along the long steps
  for (let j = Math.max(0, j0); j < Math.min(NAV.h, j1); j += 8) {
    readNav(Math.max(0, i0), j, Math.min(NAV.w, i1), Math.min(NAV.h, j + 8));
    await new Promise(r => setTimeout(r));
  }
}

// The head of the nearest person in front of a building (you or a friend), up to 16 m away: the robot store's eyes follow it.
const headAt = new THREE.Vector3();
function whoStandsAt(site) {
  let who = null, best = 16;
  for (const w of [player, ...peers.values()]) {
    if (!w) continue;
    const d = Math.hypot(w.x - site.x, w.y - site.y);
    if (d < best && islandToSite(site, w.x, w.y)[1] < site.fp[1] + 1.5) { best = d; who = w; }
  }
  return who && headAt.copy(who.obj.position).setY(who.obj.position.y + 1.1);
}

// The giant lantern tree stands on the meadow south of the lake. You can't chop it.
let lanternTree = null;
let streetGlow = null;                    // halos and ground light of the Studio's street lights
async function buildLanternTree() {
  if (!NEW?.giant) return;
  lanternTree = await growLanternTree({ model: NEW.giant, tools: { loader, renderer, prepare: (m) => addSeeThrough(m, 'shop-see-through') }, groundAt, groundUnder });
  scene.add(lanternTree.obj);
  for (const [x, y, r] of lanternTree.solid) addObstacle(x, y, r, 'lantern tree');
  clearFlowers((x, y) => Math.hypot(x - TREE.x, y - TREE.y) < 6.5);
  for (const s of [2.6, 3.4]) shedding.push({ x: TREE.x, y: TREE.y, scale: [s], hidden: false });          // it loses a leaf now and then
  lanternTree.tree.userData.what = 'lantern tree';
}

function visitStore() {
  const at = storeObj.userData.spot;
  task = { kind: 'storehouse', at, near: .85, look: [storeObj.position.x, -storeObj.position.z] };
  player.walkTo(...at);
}

let delivering = false, drop = null;
let coinModel = null;
function startDrop(origin, pay) {
  const bed = woodShop.hook('drop').add(new THREE.Vector3(0, .13, 0));                 // on the rollers
  woodShop.kick();                                                         // the steam saw speeds up
  const log = LOG.clone();
  log.castShadow = true;
  log.position.copy(origin);
  log.rotation.y = WORKSHOP.yaw - Math.PI / 2;                             // along the rollers
  scene.add(log);
  // Solve the launch speed for contact with the tray at t = 0.62 seconds.
  const flight = .62, gravity = 9.81;
  const vy = (bed.y - origin.y) / flight + gravity * flight / 2;
  drop = { pay, log, bed, origin, vy, gravity, flight, age: 0, coins: [] };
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
    log.rotation.z = Math.PI * 2 * t / flight;
    return;
  }
  if (!coins.length) {
    log.position.copy(bed);
    for (let i = 0; i < d.pay; i++) {
      const coin = coinModel ? coinModel.clone() : new THREE.Object3D();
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
  log.rotation.z = 0;
  log.scale.setScalar(THREE.MathUtils.clamp((1.8 - d.age) * 3, 0, 1));
  coins.forEach((coin, i) => {
    const u = Math.max(0, d.age - flight - i * .065);
    coin.position.copy(bed);
    const side = (i - (coins.length - 1) / 2) * u * .64;                   // they spread along the counter
    coin.position.x += Math.cos(WORKSHOP.yaw) * side; coin.position.z -= Math.sin(WORKSHOP.yaw) * side;
    coin.position.y += .25 + 4.6 * u - gravity * u * u / 2;
    coin.rotation.set(.15, u * 9 + i, 0, 'YXZ');
    coin.scale.setScalar(THREE.MathUtils.clamp((.88 - u) * 5, 0, 1));
  });
  if (d.age >= 1.85) {
    scene.remove(log, ...coins);
    drop = null;
  }
}

async function buildCamp() {
  if (!VILLAGE) {
    await buildLanding().catch(e => console.error('The stone paths could not load', e));
    levelFarPlaces();
    await Promise.all([buildWoodShop(), buildLanternTree().catch(e => console.warn('No lantern tree', e)), buildToolShop().catch(error => {
      console.error('Tool shop could not load', error);
      toast('Tool shop unavailable. Reload to try again.');
    }), buildTavern().catch(error => {
      console.error('Tavern could not load', error);
      toast('Tavern unavailable. Reload to try again.');
    }), buildGreenhouse().catch(error => {
      console.error('Greenhouse could not load', error);
      toast('Greenhouse unavailable. Reload to try again.');
    }), buildOrderBoard().catch(e => console.warn('No order board', e)), buildRobotStore().catch(error => {
      console.error('Robot store could not load', error);
      toast('Robot store unavailable. Reload to try again.');
    }), buildTailor().catch(error => {
      console.error('Tailor could not load', error);
      toast('Tailor unavailable. Reload to try again.');
    }), buildWays().catch(e => console.warn('No bridge or steps', e))]);
    buildBushes();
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
  const glowFor = { morning: [0, 0.5], day: [0, 0.3], golden: [1.5, 0.8], dusk: [8, 1.6], night: [22, 2.6] };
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
const falling = [];            // trees being felled: {slot, mesh, t}
const stumps = new Map();      // tree id -> { pool, sl }: the stump and its place in the batch
const $ = (id) => document.getElementById(id);

function toast(text, ms = 3200) {
  const el = $('toast');
  el.textContent = text;
  el.classList.add('on');
  clearTimeout(toast.t);
  toast.t = setTimeout(() => el.classList.remove('on'), ms);
}
const LOG_PRICES = Object.entries(RULES.wood).map(([wood, coins]) => `${wood} ${coins}`).join(', ');
function refreshHud() {
  const me = WORLD.me;
  if (!me) return;
  $('coins').textContent = `${me.coins} coins`;
  $('carry').textContent = me.carrying === 'wood' ? `carrying ${me.log || 'wood'}` : bouquet ? `💐 ${bouquet} flower${bouquet > 1 ? 's' : ''}` : 'hands free';
  $('wood').textContent = `wood workshop ${WORLD.village.wood} wood${stoneOpen() ? `, quarry ${WORLD.village.stone} stone` : ''}`;
  showStamina();
  $('trees').textContent = WORLD.forest ? `${WORLD.forest.left} trees left` : '';
  $('online').textContent = WORLD.online ? `${(refreshHud.count || 1)} on the island` : 'solo (offline)';
  orderNews();
}

// The loading video stays until the shops stand and you can play, or until we ask who you are.
function endLoading() {
  const el = $('loading');
  if (!el || el.classList.contains('done')) return;
  el.classList.add('done');
  setTimeout(() => {
    const video = el.querySelector('video');
    el.remove();
    video.removeAttribute('src'); video.load();             // stops the download and frees the decoder
  }, 600);
}
// ask for a name the first time (remembered in this browser); tap your name to change it later
async function askName(x,y) {
  const account=WORLD.online && !/[?&]demo/.test(location.search) && await WORLD.resumeAccount();
  if(account && !account.error)return account;
  const saved = WORLD.savedName();
  const look = WORLD.savedLook();
  if ((saved && !account?.error) || /[?&]demo/.test(location.search)) return Promise.resolve({ name: saved || 'Tester', look });
  return firstForm(x, y, { look:look||1, notice:account?.error });
}
function firstForm(x, y, given) {
  endLoading();
  return profileForm({ online:WORLD.online, first:true, taken:(name)=>WORLD.nameTaken(name), ...given,
    authenticate:(action,details)=>WORLD.authenticate(action,{...details,x,y}) });
}
async function editProfile() {
  if (!player || !WORLD.me) return;
  keys.clear();
  const v = await profileForm({ online:WORLD.online, first:false, account:WORLD.account, taken:(name)=>WORLD.nameTaken(name), authenticate:(action,details)=>WORLD.authenticate(action,details), name: WORLD.me.name, look: WORLD.me.look, hat: WORLD.me.hat });
  if (!v) return;
  try {
    const oldLook = WORLD.me.look;
    await WORLD.rename(v.name, v.look);
    addTag(player, WORLD.me.name, true); renameSigns(WORLD.id);
    if (v.look !== oldLook) await dress(player, v.look, WORLD.me.hat, WORLD.me.shoe);
    $('meName').textContent = WORLD.me.name;
    lastSent = '';
    toast(WORLD.me.name === v.name ? `You're ${WORLD.me.name} now.` : `That name was just taken. You're still ${WORLD.me.name}.`);
  } catch (e) { toast(e.message); }
}

// a villager in other clothes: look, hat and shoes. The last wish wins, whichever model loads first
async function dress(w, look, hat, shoe) {
  const wish = w.wish = {}, model = await villager(look, hat, shoe);
  if (w.wish === wish) w.swapModel(model);
}

// actions: emotes and things to say
const EMOTE_TIME = { wave: 2.2, cheer: 1.4, dance: 6, sit: Infinity, bow: 1.6, ...Object.fromEntries(Object.entries(TRICKS).map(([k, t]) => [k, t.time])) };
const emoteTime = (w, kind) => (TRICKS[kind] ? trickOf(w, kind).time : EMOTE_TIME[kind]);
function emote(kind) {
  if (!player) return;
  act(player, kind, emoteTime(player, kind));
  WORLD.sendAct(kind);
  closeSheet();
}
function speak(text) {
  text = String(text).trim();
  if (!text || !player) return;
  say(player, text);
  const row = chatLine(player.name || WORLD.me?.name || 'You', text, true);
  WORLD.sendChat(text).then(sent => sent ? row.classList.add('sent') : notSent(row, text));
  closeSheet();
}
// The log holds what was said since your last login and everything new. Append only new lines for screen readers.
let readingBack = false;                      // you scrolled up to read: new messages leave you there
function scrollChatToBottom() {
  const box = $('chat');
  box.scrollTop = box.scrollHeight;
  readingBack = false;
}
$('chat').addEventListener('scroll', () => { const box = $('chat'); readingBack = box.scrollHeight - box.scrollTop - box.clientHeight > 40; }, { passive: true });
// The log shrinks when typing ends and changes size when the dock reappears.
new ResizeObserver(() => { if (!readingBack) scrollChatToBottom(); }).observe($('chat'));
$('sayForm').addEventListener('focusin', scrollChatToBottom);
$('sayForm').addEventListener('focusout', scrollChatToBottom);

const CHAT_ROWS = 200;
function chatTime(at) {
  const t = new Date(at), clock = t.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  return t.toDateString() === new Date().toDateString() ? clock : `${t.toLocaleDateString([], { day: 'numeric', month: 'short' })}, ${clock}`;
}
function chatRow(name, text, mine, at = Date.now()) {
  const row = document.createElement('div'), label = document.createElement('b'), when = document.createElement('time');
  label.textContent = name + ': ';
  when.textContent = chatTime(at);
  row.append(when, label, text);
  if (mine) row.classList.add('mine');
  return row;
}
// No connection: your message says so and can be sent again.
function notSent(row, text) {
  const again = document.createElement('button');
  again.type = 'button';
  again.textContent = 'Not sent. Try again';
  again.addEventListener('mousedown', (e) => e.preventDefault());     // the keyboard stays open
  again.addEventListener('click', (e) => { e.stopPropagation(); row.remove(); speak(text); });
  row.classList.add('failed');
  row.append(again);
  if (!readingBack) scrollChatToBottom();
}
function chatHistory(messages) {
  const rows = messages.map(m => { const row = chatRow(m.name, m.body, m.mine, m.sent_at); row.classList.add('past'); if (m.mine) row.classList.add('sent'); return row; });
  $('chat').prepend(...rows);
  scrollChatToBottom();
}
function chatLine(name, text, mine = false) {
  const box = $('chat');
  const row = chatRow(name, text, mine);
  box.append(row);
  if (box.childElementCount > CHAT_ROWS) box.firstElementChild.remove();
  if (mine || !readingBack) scrollChatToBottom();
  // the log steps aside for panels and the build bar: show a friend's message as a notice instead
  if (!mine && document.querySelector('.sheet:not([hidden]), .buildbar:not([hidden])')) toast(`${name}: ${text}`);
  return row;
}
// A new version is live. Never says what changed: updates are a surprise (Tina, 2026-12-23).
function announceUpdate() {
  const row = chatLine('Island news', 'The game was updated. Please reload.'), reload = document.createElement('button');
  reload.type = 'button';
  reload.textContent = 'Reload now';
  reload.addEventListener('click', (e) => { e.stopPropagation(); location.reload(); });
  row.classList.add('news');
  row.append(reload);
  if (!readingBack) scrollChatToBottom();
}
function clearPanels() {
  closeSheet(); closeShop(); closeBag(); closePlaces();
  $('viewSheet').hidden = true;
}
function closeSheet() {
  $('actSheet').hidden = true;
  $('actBtn').setAttribute('aria-expanded', 'false');
  closeFriends();
}
$('actBtn').addEventListener('click', () => {
  const open = $('actSheet').hidden;
  clearPanels();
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
// A tap on Send must not take the field's focus: the phone would fold its keyboard and open it again.
$('sayForm').querySelector('[type=submit]').addEventListener('mousedown', (e) => e.preventDefault());
$('meBtn').addEventListener('click', editProfile);

// how to play: the rules as they are right now
function showHelp() {
  closeSheet();
  const R = RULES;
  const items = [
    'Tap the ground to walk. Your villager finds the way around trees, walls and water.',
    'One finger turns the camera, pinch or + and − to zoom. ⟲ brings you back, Island shows everything.',
    `Tap a tree to chop it. You carry the log until you deliver it. Only a stump stays: a tree doesn't grow back by itself.`,
    `The number beside the wood shows how many trees are left, the same for everyone. The last ${R.trees.keep} are protected. Once it gets that far, the greenhouse sells tree seeds: ${Object.entries(R.trees.seeds).map(([w, c]) => `${w} ${c}`).join(', ')} coins.`,
    `Tap a stump to plant a seed. The tree grows for ${R.trees.growMs / 1000} seconds, and for ${R.trees.ownMs / 60000} minutes after that only you can cut it.`,
    `Tap the wood workshop to deliver: ${LOG_PRICES} coins for you and +1 wood for everyone. With a log in your hands you walk, teleport waits.`,
    ...(WORLD.stamina == null ? [] : [
      `Chopping makes you tired: ${R.stamina.chop.pine} stamina a tree, ${R.stamina.chop.oak} for an oak, out of ${R.stamina.full}. Below ${R.stamina.tired} you walk slowly, at 0 you can't chop. The Stamina bar under your coins shows how much you have.`,
      `Sleep at home is free: tap your home. A better home has a better bed, ${R.stamina.sleep[0]} seconds in a hut, ${R.stamina.sleep.at(-1)} in a manor. No home yet? Sit down (Actions) and rest for up to ${R.stamina.sit / 60} minutes. Time away from the island counts as rest too.`]),
    `The tavern sells food and drinks: ${drinksOnSale().map(([, d]) => `${d.name} ${d.price} coins${WORLD.stamina == null ? '' : ` (+${d.gives} stamina)`}`).join(', ')}.`,
    ...(market ? ['At the farmers market the soup pot and the barrel tables serve the same, at the same prices.'] : []),
    ...(WORLD.me?.craveNext == null ? [] : [
      `Now and then a bubble over your villager shows what they fancy: a dish from the tavern, or somebody to eat with. Get it and you are happy for ${R.craving.happy / 60} minutes, and chopping costs you ${R.craving.less} stamina less. Miss it and nothing bad happens.`,
      'A bubble over a friend? Treat them at the tavern, or eat there with them: then you are both happy.']),
    ...(castleOpen() ? [`${castleOver(WORLD.castle) ? 'We built a home for the dragon,' : 'We are building something up on the mountain, and nobody knows what it will be. It goes up'} in ${GATE.stages.length} stages. Each stage has ${GATE.tasks[0]} to ${GATE.tasks[1]} small tasks, ${GATE.open} open at a time, for ${GATE.taskMs / 3600000} hours. If one isn't done in time nothing bad happens: it comes back later and keeps what was brought. Tap the building site to see what is missing. For building you need the tool of the stage from the tool shop, bringing things needs none.`] : []),
    `The tool shop sells tools: axe ${R.tools.axe.price} coins (chop twice as fast, and cut oaks), hammer ${R.tools.hammer.price} coins (you need it to build).`,
    `The tailor has hats, from ${Math.min(...Object.values(R.hats).map(h => h.price))} to ${Math.max(...Object.values(R.hats).map(h => h.price))} coins. Try them on for free, change them in your bag. Tap your home to paint the door (${R.paint.door.price} coins) or the roof (${R.paint.roof.price} coins, from level ${R.paint.roof.home} on). All of it is just for show.`,
    `Build your home: ${R.homes[0].coins} coins and ${R.homes[0].wood} village wood. Pick a flat place, then tap your home to see the next level. Level ${R.garden.robot.home} lets you buy ${PIP}, level ${R.robots.lug.home} lets you buy Lug, level ${R.robots.gust.home} lets you buy Gust.`,
    `Homes grow in five levels: ${R.homes.map(h => `${h.name} ${h.coins} coins + ${h.wood} wood${h.stone && stoneOpen() ? ` + ${h.stone} stone` : ''}`).join(', ')}. Every log you deliver is one village wood.`,
    ...(stoneOpen() ? [`The big mole in the mountain behind the lake is the quarry. Tap it to break stone: one every ${R.quarry.seconds} seconds for all of us, ${R.quarry.coins} coins for you, ${R.stamina.chop.stone} stamina. You keep going until you walk away. The two finest homes are built with it.`] : []),
    `The greenhouse sells garden plots (${R.garden.coins} coins) and seeds. Place your plot with Build: the fence takes ${R.garden.wood} village wood. Sow a bed, come back when it is ripe, pick it and sell it at the tavern. Your first tap on the tavern sells the harvest, the next one opens the bar.`,
    `Fruit beds are planted once and grow again. ${PIP}, the garden robot (${R.garden.robot.price} coins), picks for you until the crate holds ${R.garden.crateVeg} vegetables and ${R.garden.crateFruit} fruits. ${PIP} sows vegetables again as long as you have seeds.`,
    `Ripe things in a friend's garden can be picked too, but only part of them: ${R.garden.leave.at(-1)[1]} to ${R.garden.leave[0][1]} ripe beds of a kind stay with your friend, more for what sells for more. Tap the bed. Your friend is told who it was, right away or the next time they come to the island. What ${PIP} has put in the crate is safe.`,
    'In spring, from March to May, the apple trees blossom, and tulips, daffodils and crocuses come up. You can pick them too.',
    'In autumn, from September to November, birches turn yellow, oaks orange and red, and the leaves come down. Pines stay green.',
    'Phone getting hot? Island menu, Preferences, Season: choose Summer, the lightest one to draw. It changes your screen only.',
    ...(ice ? [`In winter the lake is frozen. The tailor sells ice skates, from ${skatesFrom()} to ${Math.max(...Object.values(R.skates).map(s => s.price))} coins; the cheapest pair skates worst, the dearest best. Tap far ahead and you glide on by yourself, and the button beside your coins does a trick. In boots you just slither about. The fishing hut keeps its water open.`] : []),
    'A sign in front of every home and garden shows whose it is.',
    `The robot store sells ${PIP} and robots that come with you: ${Object.values(R.robots).map(r => `${r.name} (${r.price} coins)`).join(', ')}. Glim lights your way in the evening, Lug carries a second log, so a delivery pays double, and Gust blows you along: you walk a quarter faster unless you are tired. You can detach a robot in your bag or at the store: it stays behind and does nothing until you take it along again.`,
    `${R.forester.name}, the hovering gardener beside the robot store, is for all of us: everyone puts coins into one jar, ${R.forester.price} in all. Then it gathers seeds and plants a tree on every stump, one a minute, day and night. Everyone may cut its trees.`,
    'Keyboard: ↑ and ↓ walk forward and back, ← and → turn. The camera stays behind you (W A S D work too).',
    `Tap flowers in a meadow to pick a bouquet (up to ${R.bouquetMax}). Tap a friend to give it to them. Flowers grow back after ${R.flowerRegrowMs / 60000} minutes.`,
    `The big mechanical fish on the lake is the fishing hut. Walk over the bridge and tap one of its two fishing spots: ${R.fishing.seconds} seconds later you hold a fish. It goes into your bag, which holds ${R.fishing.bag}. The tavern buys your catch: ${R.fishing.kinds.map(k => `${k.name} ${k.pay}`).join(', ')} coins. Tap the tavern to sell.`,
    `Tap the big fish itself to buy nets, which you use instead of the rod: ${R.fishing.nets.map(n => `${n.name.toLowerCase()} ${n.price} coins (${n.brings[0] === n.brings[1] ? n.brings[0] : n.brings.join(' to ')} fish with every cast)`).join(', ')}. The golden net finds more rare fish.`,
    ...(WORLD.orders ? [`The order board on the square asks for three things a day, the same for everyone: ${listed(R.orders.map(o => o.pay))} coins. That is about twice what the tavern pays. The tavern leaves what an open order needs in your bag. New orders come every day at ${new Date(86400000).toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' })}.`] : []),
    ...(WORLD.farms ? [`The big hen beside the lake is the chicken farm. Two players can be farmers. It takes a level ${R.farm.home} home, ${R.farm.coins} coins and ${R.farm.wood} village wood. A farmer gets a field with ${BEDS.length} more beds and ${R.farm.nests} nests with an egg a minute. The tavern pays ${R.farm.pay} coins for each.`,
      `While the tavern has eggs from the farm it sells omelettes: ${R.omelette.price} coins, all your stamina back, and ${R.farm.share} coins go to the farmer who sold the egg.`] : []),
    ...(WORLD.shells ? [`Every ${R.shells.everyMs / 60000} minutes the tide brings ${R.shells.each} shells to another stretch of beach, summer and winter. Look for the gulls. They are yours alone, your friends find their own. Your bag shows the collection${WORLD.me.shellPick ? `s: four with ${shellsOf(R.shells.first).length} kinds each. Pick the one you want, and half of your shells are from it. The tailor pays ${R.shells.full} coins for a full one and buys spares too` : ''}.`, ...(WORLD.swaps ? ['Tap a shell you have twice to offer it for one you are missing. Friends can take the swap, also while you are away.'] : [])] : []),
    ...(WORLD.finds ? [`Every ${R.finds.everyMs / 60000} minutes something special turns up somewhere on the island, the same for everyone, and after ${R.finds.lastsMs / 60000} minutes it is gone. Whoever is there first has it: ${Object.values(FINDS).map(f => `${f.name.toLowerCase()} ${f.pay}`).join(', ')} coins at the tool shop. Or show it in front of your home.`] : []),
    ...(pastures.length ? ['Out in the countryside stand a cow farm, a pig farm and a goat farm. Find them under Places. Tap an animal to say hello.',
      ...(WORLD.pastures ? [`They are for sale once your home has level ${R.pastures.home}: ${listed(Object.values(R.pastures.kinds).map(k => `${k.name} ${k.coins} coins`))}, and ${R.pastures.kinds.cow.wood} village wood each. The cows give milk, the pigs dig up truffles, the goats give wool. Collect it and sell it at the tavern.`,
        'Everyone can have one farm only: hens, cows, pigs or goats.'] : [])] : []),
    ...(bonfire ? ['Under the lantern tree burns the bonfire. Tap it to roast a marshmallow, play the guitar, sing along, dance round the fire or just sit and rest. Friends see and hear you.'] : []),
    'Tap a friend with empty hands to wave hello.',
    'Actions: wave, cheer, dance, sit, bow, or say something. Friends see it.',
    'Open the island menu, then Social and My profile to change your villager.',
    WORLD.online ? 'Everyone on this link shares the same island.' : 'Solo mode right now: on the live site, friends share the island with you.',
  ];
  const ul = $('rulesList');
  ul.replaceChildren(...items.map(t => { const li = document.createElement('li'); li.textContent = t; return li; }));
  $('help').hidden = false;
  $('helpClose').focus({ preventScroll: true });                              // start reading at the top
}
$('helpBtn').addEventListener('click', showHelp);
$('helpClose').addEventListener('click', () => { $('help').hidden = true; });

// name tags over heads, higher over a hat
const tagHeight = (obj) => (obj.userData.hat ? 2.45 : 2);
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
  sp.position.y = tagHeight(w.obj);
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
// beer in a big mug, the strong ones in small glasses, pălincă in its round flask
const GLASSES = (() => {
  const tube = (top, bottom, h, y, color, side = 10) => paint(at(new THREE.CylinderGeometry(top, bottom, h, side), 0, y, 0), new THREE.Color(color), 0);
  const shot = (drink, ...more) => [tube(0.05, 0.042, 0.03, -0.045, '#dcebee'), tube(0.058, 0.05, 0.075, 0.008, drink), tube(0.061, 0.058, 0.02, 0.055, '#eef6f6'), ...more];
  const flask = new THREE.LatheGeometry([[0, -0.075], [0.05, -0.075], [0.068, -0.045], [0.06, -0.005], [0.026, 0.035], [0.023, 0.075], [0.036, 0.095], [0, 0.095]].map(p => new THREE.Vector2(...p)), 10);
  const lime = at(new THREE.CylinderGeometry(0.036, 0.036, 0.012, 10), 0.055, 0.075, 0, Math.PI / 2, 0, 0), pith = at(new THREE.CylinderGeometry(0.027, 0.027, 0.016, 10), 0.055, 0.075, 0, Math.PI / 2, 0, 0);
  const models = {
    beer: [tube(0.075, 0.08, 0.15, 0, '#e2982c'), tube(0.084, 0.084, 0.02, -0.075, '#b9793a'), tube(0.086, 0.078, 0.04, 0.09, '#fff6e0'), paint(at(new THREE.SphereGeometry(0.035, 7, 5), 0.035, 0.11, 0.02), new THREE.Color('#fff6e0'), 0), paint(at(new THREE.SphereGeometry(0.04, 7, 5), -0.025, 0.11, -0.015), new THREE.Color('#fff6e0'), 0),
      paint(at(new THREE.TorusGeometry(0.045, 0.012, 5, 10), 0.09, 0, 0), new THREE.Color('#b9793a'), 0)],
    vodka: shot('#bfe0ec'), tequila: shot('#e8b23a', paint(lime, new THREE.Color('#5f9a3a'), 0), paint(pith, new THREE.Color('#cfe58a'), 0)), palinca: [paint(flask, new THREE.Color('#c9772e'), 0), tube(0.03, 0.03, 0.014, 0.036, '#a8323a')],
  };
  return Object.fromEntries(Object.entries(models).map(([id, parts]) => [id, new THREE.Mesh(mergeGeometries(parts), MAT)]));
})();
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
function act(w, kind, dur, done, what) {      // what: the drink in their hand
  if (w.acting) w.stopActing();
  w.acting = { kind, t: 0, dur, done, loop: dur === Infinity };
  if (kind === 'drink') {
    const glass = Object.hasOwn(GLASSES, what) ? GLASSES[what] : MUG;
    if (w.mug && w.mug.geometry !== glass.geometry) { w.mug.removeFromParent(); w.mug = null; }
    if (!w.mug && w.parts.arm_R) { w.mug = glass.clone(); w.mug.position.set(0, -0.46, 0.12); w.mug.rotation.x = 1.7; w.mug.scale.setScalar(1.35); w.parts.arm_R.add(w.mug); }
    if (w.mug) w.mug.visible = true;
  }
}

// Trees: felling, stumps, planting. WORLD.cut knows what became of each tree (treeState in site/net.js), this draws it.
// Stumps and planted trees come in batches that fill up as needed: a bare island has 200 stumps.
const STUMP = paint(at(new THREE.CylinderGeometry(0.2, 0.25, 0.35, 6), 0, 0.17, 0), C.trunk, 0.06, C.plank, 0.9);
const TREES = RULES.trees, stumpPools = new Map(), plantPools = new Map(), stumpMeshes = [];
function makePool(geometry, materials) {
  const mesh = new THREE.InstancedMesh(geometry, materials, L.trees.length);
  mesh.count = 0; mesh.userData.slots = []; mesh.castShadow = mesh.receiveShadow = true;
  mesh.setColorAt(0, new THREE.Color(1, 1, 1));
  scene.add(mesh); instanced.push(mesh);
  return mesh;
}
function takeSlot(mesh, sl) {
  const slots = mesh.userData.slots, free = slots.findIndex(s => s.free), i = free < 0 ? slots.length : free;
  slots[i] = sl; mesh.count = slots.length;
  mesh.setColorAt(i, new THREE.Color(...(sl.shade ?? [1, 1, 1]))); mesh.instanceColor.needsUpdate = true;
  settle(mesh, s => s === sl);
  return i;
}
function showStump(id, t) {
  const own = t.mesh.userData.stump, key = own ?? STUMP;
  if (!stumpPools.has(key)) { const m = own ? makePool(own.geometry, own.materials) : makePool(STUMP, MAT); stumpPools.set(key, m); stumpMeshes.push(m); }
  const mesh = stumpPools.get(key), size = t.sl.scale[0], sl = { x: t.sl.x, y: t.sl.y, scale: [size, size, size], rotY: t.sl.rotY, foot: 0.3, item: t.sl.item };
  takeSlot(mesh, sl);
  stumps.set(id, { mesh, sl });
}
function dropStump(id) {
  const s = stumps.get(id);
  if (!s) return;
  stumps.delete(id);
  s.sl.hidden = s.sl.free = true; settle(s.mesh, sl => sl === s.sl);
}
function cutTree(id, animated = true) {
  const t = treeById.get(id);
  if (!t || t.cleared || stumps.has(id)) return;
  if (animated && !t.sl.hidden) falling.push({ ...t, k: 0 });
  else { t.sl.hidden = true; settle(t.mesh, sl => sl === t.sl); }
  showStump(id, t);
}
// a tree of another kind was planted here: it gets a place in the batch of that kind
function changeKind(t, wood) {
  if (!NEW || treeWood(t.sl.item[2]) === wood) return;
  const old = t.sl, kind = PLANTED[wood], [model, size] = treeModel(kind), T = NEW[model];
  old.hidden = true; if (t.planted) old.free = true;
  settle(t.mesh, sl => sl === old);
  if (!plantPools.has(wood)) { const m = makePool(T.geometry, T.materials); m.userData.stump = T.stump; plantPools.set(wood, m); treeMeshes.push(m); }
  const s = size * rr(0.92, 1.06), light = rr(0.94, 1.08);
  t.mesh = plantPools.get(wood); t.planted = true;
  t.sl = { x: old.x, y: old.y, scale: [s, s * rr(0.95, 1.06), s], rotY: rr(0, 6.28), shade: [light, light, light], foot: T.foot, hidden: true, item: [old.x, old.y, kind, old.item[3]] };
  t.i = takeSlot(t.mesh, t.sl);
  if (T.sheds) shedding.push(t.sl);
}
// A seedling comes up out of a small heap of earth and grows evenly until it is a tree. How far it is follows from the time, so friends see the same.
const growing = new Map(), EARTH = paint(new THREE.SphereGeometry(0.55, 9, 5, 0, 6.3, 0, 1.4).scale(1, 0.32, 1), new THREE.Color('#6b4a2f'), 0.08);
const sizeAt = (c) => 0.05 + 0.95 * Math.min(1, Math.max(0, 1 - (c.at - Date.now()) / TREES.growMs));
function growTree(id, t) {
  if (growing.has(id)) return;
  dropStump(id);
  const heap = new THREE.Mesh(EARTH, MAT);
  heap.position.set(t.sl.x, groundAt(t.sl.x, t.sl.y) - 0.04, -t.sl.y); heap.receiveShadow = true;
  scene.add(heap);
  t.sl.hidden = false; growing.set(id, { t, heap });
  growTrees();
}
function growTrees() {
  const touched = new Map();
  for (const [id, { t, heap }] of growing) {
    const c = WORLD.cut.get(id), done = t.cleared || treeState(c) !== 'growing';
    t.sl.grow = done ? 1 : sizeAt(c);
    heap.scale.setScalar(Math.max(0.01, Math.min(1, (1 - t.sl.grow) * 4)));                       // the heap sinks in at the end
    if (!touched.has(t.mesh)) touched.set(t.mesh, new Set());
    touched.get(t.mesh).add(t.sl);
    if (!done) continue;
    growing.delete(id); scene.remove(heap);
    WORLD.countForest();
    if (c?.by === WORLD.id && !t.cleared && player) toast(`Your ${treeWood(t.sl.item[2])} has grown. You can cut it now.`);
  }
  for (const [mesh, slots] of touched) settle(mesh, sl => slots.has(sl));
}
// what became of this tree: news from the network, your own axe or seed, or the state when you arrive
function showTree(id, animated = true) {
  const t = treeById.get(id), c = WORLD.cut.get(id), state = treeState(c);
  if (!t || t.cleared) return;
  if (c?.wood) changeKind(t, c.wood);
  if (state === 'stump') return cutTree(id, animated);
  if (state === 'growing') return growTree(id, t);
  dropStump(id);
  if (!t.sl.hidden) return;
  t.sl.hidden = false; t.sl.grow = animated ? 0.2 : 1;
  if (animated) falling.push({ ...t, k: 0, grow: true }); else settle(t.mesh, sl => sl === t.sl);
}
function regrowTrees() {                 // trees cut before planting came: they still grow back by themselves
  for (const id of [...stumps.keys()]) if (treeState(WORLD.cut.get(id)) === 'tree') showTree(id);
}
const treePlots = new Set();             // plots whose trees made room
function treesBack(st) {                 // the building is gone: its trees stand again, as everyone who opens the island now sees them
  treePlots.delete(st);
  for (const [id, t] of treeById) {
    if (!t.cleared || [...treePlots].some(p => clearsTree(p, t.sl.x, t.sl.y))) continue;
    t.cleared = false; addObstacle(t.sl.x, t.sl.y, 0.8, 'tree:' + id);
    showTree(id, false);
  }
  for (const m of bushes) for (const sl of m.userData.slots) {
    if (!sl.hidden || [...treePlots].some(p => clearsTree(p, sl.x, sl.y))) continue;
    sl.hidden = false; addObstacle(sl.x, sl.y, 0.6 * sl.item.size, sl.item.tag); settle(m, q => q === sl);
  }
  WORLD.countForest();
}
function clearTreesFor(st) {             // building sites: trees on them are cleared (rules: trees don't block building)
  treePlots.add(st);
  for (const [id, t] of treeById) {
    if (!clearsTree(st, t.sl.x, t.sl.y)) continue;
    t.sl.hidden = true; t.cleared = true; dropStump(id);
    removeObstacles(o => o[3] === 'tree:' + id);
  }
  if (player) WORLD.countForest();
  for (const m of bushes) for (const sl of m.userData.slots) if (!sl.hidden && clearsTree(st, sl.x, sl.y)) { sl.hidden = true; removeObstacles(o => o[3] === sl.item.tag); }
  treeMeshes.concat(bushes).forEach(m => settle(m));
  clearFlowers((x, y) => outside(...islandToSite(st, x, y), st.fp) < 0.6);
}

// A finger is wide and a villager is thin: a tap close beside a friend means the friend.
function friendAt(ray, people) {
  const on = ray.intersectObjects(people.map(w => w.obj), true)[0], feet = new THREE.Vector3(), head = new THREE.Vector3(), p = new THREE.Vector3();
  let best = null;
  for (const w of people) {
    if (on) { let o = on.object; while (o && o !== w.obj) o = o.parent; if (o) return { friend: w, distance: on.distance }; continue; }
    feet.copy(w.obj.position); head.copy(feet).y += 1.6;
    const off = ray.ray.distanceSqToSegment(feet, head, p), distance = p.distanceTo(ray.ray.origin);
    if (off < 0.45 ** 2 && (!best || distance < best.distance)) best = { friend: w, distance };
  }
  return best;
}
function goMeet(friend) {                                   // hand over your bouquet, or wave with empty hands; playTick stops you in front of them
  task = { kind: bouquet ? 'give' : 'greet', to: friend, at: [friend.x, friend.y], near: 1.8, look: [friend.x, friend.y] };
  player.walkTo(friend.x, friend.y);
}
const needsAxe = (sl) => treeWood(sl.item[2]) === 'oak' && !WORLD.me.tools?.includes('axe');
// why this tree can't be cut now, or null (an oak's axe is needsAxe)
function whyNot(sl) {
  const c = WORLD.cut.get(sl.item[3]), owner = treeOwner(c);
  if (treeState(c) === 'growing') return `This ${treeWood(sl.item[2])} is still growing. Ready in ${waitText(c.at - Date.now())}.`;
  if (owner && owner !== WORLD.id) return `${peers.get(owner)?.name || 'A friend'} planted this tree and cuts it first. It is free for everyone in ${waitText(c.at + TREES.ownMs - Date.now())}.`;
  if (!owner && WORLD.forest?.free <= TREES.keep) return `The last ${TREES.keep} trees are protected. Get tree seeds at the greenhouse and plant your own.`;
  return null;
}
const mySeeds = () => Object.keys(TREES.seeds).filter(w => WORLD.me.shed?.['tree_' + w]);
let lastSeed = null;                     // the kind you planted last: the pill beside the coins offers it again
const nextSeed = () => { const have = mySeeds(); return have.includes(lastSeed) ? lastSeed : have[0]; };
function goPlant(id, wood = null) {
  const { sl } = stumps.get(id), have = mySeeds();
  if (WORLD.me.carrying) return toast('Your hands are full. Take the wood to the wood workshop first.');
  if (!have.length) return toast(WORLD.forest?.open ? 'A new tree can grow here. The greenhouse sells tree seeds.' : `A stump. Once only ${TREES.keep} trees are left, the greenhouse sells seeds to plant here.`, 5000);
  if (!wood && have.length > 1) return showSheet('Plant a tree', have.map(w => sheetRow('tree_' + w, `${treeName(w)} · you have ${WORLD.me.shed['tree_' + w]}`, `Pays ${RULES.wood[w]} coins.${w === 'oak' ? ' Needs an axe.' : ''}`, sheetButton('Plant', () => { closeShop(); if (stumps.has(id)) goPlant(id, w); }))));
  const d = Math.hypot(player.x - sl.x, player.y - sl.y) || 1;
  task = { kind: 'plant', tree: id, wood: wood ?? have[0], at: [sl.x + (player.x - sl.x) / d * 1.3, sl.y + (player.y - sl.y) / d * 1.3], near: 2.6, look: [sl.x, sl.y] };
  player.walkTo(...task.at);
}
const treeName = (w) => w[0].toUpperCase() + w.slice(1);
function nearestStump(x, y, reach) {
  let best = null;
  for (const [id, { sl }] of stumps) { const d = Math.hypot(sl.x - x, sl.y - y); if (d < reach) { reach = d; best = { id, d }; } }
  return best;
}
function goChop(sl) {
  const why = whyNot(sl);
  if (why) return toast(why, 5000);
  if (!WORLD.canChop(treeWood(sl.item[2]))) return toast(tooTired());
  if (needsAxe(sl)) return toast(`Oak is hard wood. You need an axe: ${RULES.tools.axe.price} coins at the tool shop.`);
  const d = Math.hypot(player.x - sl.x, player.y - sl.y) || 1;
  task = { kind: 'chop', tree: sl.item[3], wood: treeWood(sl.item[2]), at: [sl.x + (player.x - sl.x) / d * 1.3, sl.y + (player.y - sl.y) / d * 1.3], near: 2.6, look: [sl.x, sl.y] };
  player.walkTo(...task.at);
}
// Your next task, for the one-tap pill beside the coins (site/hud.js). null: no pill. The log in your hands is a task until it is delivered.
// Not for flowers (Tina, 2026-12-22): you give them with a tap on your friend.
function nextAction() {
  if (player?.asleep) return { text: 'Wake up', run: wakeUp };
  const logOrder = !task && player && !placing && !delivering && !drop && orderBoard && WORLD.me.carrying === 'wood' && readyOrder(true);
  const beam = !task && player && !placing && !delivering && !drop && WORLD.me.carrying === 'wood' && castleOpen() && !castleOver(WORLD.castle) && nearCastle() && !atWork && WORLD.me.tools.includes(stageNow().tool) && WORLD.castle.tasks.find(t => t.item === 'wood');
  if (beam) return { icon: 'log', text: 'Build it in', run: () => goBuild(beam.nr) };
  if (atWork) return { text: 'Stop', run: stopBuilding };
  const fun = marketAction() ?? bonfireAction();
  if (fun) return fun;
  if (logOrder) return { icon: 'log', text: 'Hand in', coins: `+${logOrder.pay}`, run: () => visitBoard(logOrder.slot) };
  if (player && !placing && !delivering && !drop && storeObj && WORLD.me.carrying === 'wood') return { icon: 'log', text: 'Deliver wood', coins: `+${payOf(WORLD.me)}`, run: visitStore };
  if (placing || task || shopping || delivering || fishing.of(player) || drop || !player || (player.acting && !player.acting.loop)) return null;
  const far = (x, y) => Math.hypot(player.x - x, player.y - y);
  const near = (obj) => obj?.userData.spot && far(...obj.userData.spot) < 7;
  const go = (kind, at, reach) => () => { task = { kind, at, near: reach }; player.walkTo(...at); };
  if (WORLD.me.carrying) return null;
  const find = nearFind(9);
  if (find) return { text: `Pick up the ${FINDS[find.kind].name.toLowerCase()}`, run: () => goFind(find) };
  const shell = nearShell(9);
  if (shell) return { text: 'Pick up shell', run: () => goShell(shell) };
  if (near(orderBoard?.obj) && WORLD.orders) {
    const o = readyOrder();
    if (o) return { text: 'Hand in', coins: `+${o.pay}`, run: () => visitBoard(o.slot) };
    if (far(...orderBoard.obj.userData.spot) < 3 && WORLD.orders.list.some(q => !q.done)) return { text: 'Read the orders', run: () => visitBoard() };
  }
  if (tavern && near(barObj)) return { ...(toSell() ? { text: `Sell ${toSell()}`, coins: `+${sellWorth()}` } : { text: WORLD.craving && WORLD.craving !== 'company' ? `Get ${SHORT[WORLD.craving]}` : 'Get a drink' }), run: go('bar', barObj.userData.spot, 1.4) };
  if (WORLD.tired && player.acting?.kind !== 'sit') return WORLD.sleepLevel() && myHome() ? { text: 'Sleep', run: () => goSleep(myHome()) } : { text: 'Rest', run: () => emote('sit') };
  if (near(workshopObj) && findWorth(WORLD.me.finds)) return { text: 'Sell finds', coins: `+${findWorth(WORLD.me.finds)}`, run: () => { task = { kind: 'workshop', finds: true, at: workshopObj.userData.spot, near: 1.4 }; player.walkTo(...task.at); } };
  if (near(workshopObj)) return { text: 'Visit the tool shop', run: go('workshop', workshopObj.userData.spot, 1.4) };
  const land = WORLD.pastures && pastures.find(p => near(p.shop.obj));
  if (land) {
    const row = pastureRow(land.st.animal), n = goodsWaiting(row);
    if (row.owner === WORLD.id && n) return { text: `Collect ${goodText(land.st.animal, n)}`, run: () => visitPasture(land, true) };
    if (pastureFree(row) && !WORLD.farm && !WORLD.pasture && homeLevel() >= RULES.pastures.home) return { text: `Buy the ${land.st.animal} farm`, run: () => visitPasture(land) };
  }
  if (farm && far(FARM.x, FARM.y) < 11 && WORLD.farms) {
    const n = eggsLaid(WORLD.farm);
    if (n) return { text: `Collect ${eggText(n)}`, run: goEggs };
    if (near(farm.obj) && !WORLD.farm && !WORLD.pasture && farmFree() && homeLevel() >= RULES.farm.home) return { text: 'Become a farmer', run: visitFarm };
  }
  if (quarry && stoneOpen() && islandToSite(QUARRY, player.x, player.y)[1] > -10 && far(QUARRY.x, QUARRY.y) < 13) return digging ? { text: 'Stop', run: stopDigging } : { text: 'Break stone', ...(castleOpen() && !castleOver(WORLD.castle) ? {} : { coins: `+${RULES.quarry.coins}` }), run: () => goDig() };
  if (castleOpen() && !castleOver(WORLD.castle) && nearCastle()) {
    if (atWork) return { text: 'Stop', run: stopBuilding };
    const t = WORLD.me.tools.includes(stageNow().tool) && WORLD.castle.tasks.find(o => BUILT.includes(o.item) && castleHas(WORLD.me, o.item));
    return t ? { text: 'Build', run: () => goBuild(t.nr) } : { text: 'See the tasks', run: visitCastle };
  }
  if (greenhouse && near(greenhouse.obj)) return { text: 'Buy seeds', run: visitGreenhouse };
  if (ice?.frozen && !player.hasSkates && tailor && near(tailor.obj)) return { text: 'Get skates', run: visitTailor };
  if (robotStore && near(robotStore.obj)) return { text: 'Meet the robots', run: visitRobots };
  if (tailor && near(tailor.obj)) return { text: WORLD.me.shoes ? 'Hats and shoes' : 'Try on hats', run: visitTailor };
  if (player.onIce && !player.hasSkates) return { text: 'Get skates', run: visitTailor };
  if (player.onIce) return { text: trickOf(player, nextTrick()).text, run: doTrick };
  if (fishHut && near(fishHut.obj) && bagFull()) return { text: 'Sell fish', coins: `+${fishWorth(WORLD.goods().rest.fish)}`, run: go('bar', barObj.userData.spot, 1.4) };
  if (fishHut && near(fishHut.obj)) return { text: 'Go fishing', run: () => goFishing() };
  let tree = null, best = 5;
  for (const [id, { sl, cleared }] of treeById) {
    if (sl.hidden || cleared || stumps.has(id) || needsAxe(sl)) continue;
    if (far(sl.x, sl.y) >= best || whyNot(sl)) continue;
    best = far(sl.x, sl.y); tree = sl;
  }
  const seed = nextSeed(), stump = seed && nearestStump(player.x, player.y, best);
  if (stump) return { text: `Plant ${/^[ao]/.test(seed) ? 'an' : 'a'} ${seed}`, run: () => { if (stumps.has(stump.id)) goPlant(stump.id, seed); } };
  if (tree) return { text: 'Chop this tree', run: () => goChop(tree) };
  return WORLD.craving && barObj ? { text: WORLD.craving === 'company' ? 'Eat with a friend' : `Get ${SHORT[WORLD.craving]}`, run: go('bar', barObj.userData.spot, 1.4) } : null;
}

// ---------------------------------------------------------------- skating on the frozen lake (site/ice.js), just for fun
// The lake is frozen while snow lies on your screen. Your season is your own choice: a friend who skates where you see water swims there.
let tricks = 0, toldIce = null;
const nextTrick = () => Object.keys(TRICKS)[tricks % 3];
function doTrick() { const kind = nextTrick(); tricks++; emote(kind); }
function freeze(on) {
  ice.set(on);
  WATER_LIFE.freeze(on);
  if (!NAV.walk) return;
  const { x, y, r } = ice.middle, [i0, j0] = cellOf(x - r - 2, y - r - 2), [i1, j1] = cellOf(x + r + 2, y + r + 2);
  readNav(Math.max(0, i0), Math.max(0, j0), Math.min(NAV.w, i1 + 1), Math.min(NAV.h, j1 + 1));
  const i = PLACES.findIndex(p => p.name === SKATING);
  if (i >= 0) PLACES.splice(i, 1);
  if (on) addPlace(SKATING, ...RINK, { stone: false });
  if (player && !on && ice.swim(player.x, player.y) != null && hutFloor(player.x, player.y) == null) {       // it melted under your feet
    const shore = nearestOk(...cellOf(player.x, player.y), 40);
    if (shore) { [player.x, player.y] = centerOf(...shore); player.yS = null; player.v = null; }
    player.target = null; player.path = []; task = null;
    toast('The ice is gone. You are back on the shore.');
  }
}
const SKATING = 'Frozen lake';
function skateTick(dt) {
  if (!ice) return;
  const on = SNOW.lies > 0.5;
  if (on !== ice.frozen) freeze(on);
  if (player) player.hasSkates = mySkates();
  if (!on || !player) return;
  for (const w of [player, ...peers.values()]) if (w?.skated && w.hasSkates === 'royals') turnCogs(w, dt);
  ice.lines.update(dt, [player, ...peers.values()].filter(w => w?.hasSkates && !w.asleep), (x, y) => (hutFloor(x, y) == null ? ice.at(x, y) : null));
  if (player.onIce && toldIce !== !!player.hasSkates) { toldIce = !!player.hasSkates; toast(toldIce ? 'You are on skates! Tap far ahead, you glide on by yourself. The button beside your coins does a trick.' : `Slippery! The tailor sells ice skates, from ${skatesFrom()} coins.`, 7000); }
}

// what did the tap hit? friends, flowers, trees, the storehouse, the bar
function onTapThing(ray, groundHit) {
  const people = [...peers.values()].filter(w => w && !w.asleep);
  const hits = ray.intersectObjects([...treeMeshes, ...stumpMeshes, storeObj, barObj, ...fishingGroups, ...waystones, workshopObj, greenhouse?.obj, robotStore?.obj, tailor?.obj, orderBoard?.obj, clover?.obj, ...(finds?.objs ?? []), fishHut?.obj, farm?.obj, quarry?.obj, castle?.obj, market?.obj, bonfire?.obj, ...(shells?.objs ?? []), ...(nests?.meshes ?? []), ...pastures.flatMap(p => [p.shop.obj, p.sign?.obj, p.goods?.mesh, ...(p.herd?.meshes ?? [])]), lanternTree?.tree, ...[...homes.values()].flatMap(h => [h.model?.obj, h.frame, h.sign?.obj, h.stand?.obj]), ...[...gardens.values(), ...fields.values()].flatMap(h => [h.model?.obj, h.sign?.obj])].filter(Boolean), true)
    .filter(h => h.object !== lanternTree?.tree || (h.face.materialIndex === 0 && h.point.y < lanternTree.obj.position.y + 4.5));   // only its trunk: under the crown you tap to walk
  const mate = friendAt(ray, people);                       // before the flowers: friends often stand among them
  if (mate && !(hits[0]?.distance < mate.distance) && !(groundHit?.distance < mate.distance - 0.5)) {
    goMeet(mate.friend);
    return true;
  }
  const bloom = FLOWERS?.tapped(ray.ray), h = bloom && !(hits[0]?.distance < bloom.distance) ? bloom : hits[0];
  if (!h || (groundHit && groundHit.distance < h.distance - 0.5)) {                        // a stump is small: with seeds in your bag a tap beside it counts
    const stump = groundHit && mySeeds().length && nearestStump(groundHit.point.x, -groundHit.point.z, 0.9);
    if (stump) goPlant(stump.id);
    return !!stump;
  }
  if (nests?.meshes.includes(h.object)) { goEggs(0, WORLD.farms?.[h.instanceId < RULES.farm.nests ? 0 : 1]); return true; }
  const herd = pastures.find(p => p.herd?.meshes.includes(h.object));
  if (herd) {
    herd.herd.greet(h.instanceId); toast(herd.st.says);
    if (WORLD.pasture?.id === herd.st.animal && goodsWaiting(WORLD.pasture)) visitPasture(herd, true);       // your own cow: milk her
    return true;
  }
  const waiting = pastures.find(p => p.goods?.mesh === h.object);
  if (waiting) { const own = pastureRow(waiting.st.animal).owner; if (own === WORLD.id) visitPasture(waiting, true); else toast(`This belongs to ${ownerName(own)}.`); return true; }
  if (stumpMeshes.includes(h.object)) { goPlant(h.object.userData.slots[h.instanceId].item[3]); return true; }
  if (flowerMeshes.includes(h.object)) {
    const sl = h.object.userData.slots[h.batchId];
    if (!sl || sl.hidden || sl.kind === 'grass') return false;
    if (WORLD.me.carrying) { toast('Your hands are full of wood.'); return true; }
    if (bouquet >= 9) { toast('Your bouquet is full. Give it to someone!'); return true; }
    const d = Math.hypot(player.x - sl.x, player.y - sl.y) || 1;
    task = { kind: 'pick', mesh: flowerMeshes.indexOf(h.object), i: h.batchId, at: [sl.x + (player.x - sl.x) / d * 0.8, sl.y + (player.y - sl.y) / d * 0.8], near: 1.4, look: [sl.x, sl.y] };
    player.walkTo(...task.at);
    return true;
  }
  if (treeMeshes.includes(h.object)) {
    const sl = h.object.userData.slots[h.instanceId];
    if (!sl || sl.hidden) return false;
    if (WORLD.me.carrying) { toast('Your hands are full. Take the wood to the wood workshop first.'); return true; }
    goChop(sl);
    return true;
  }
  let o = h.object;
  while (o && !o.userData.what) o = o.parent;
  if (!o) return false;
  if (o.userData.what === 'market') { goMarket(o.userData.part); return true; }
  if (o.userData.what === 'bonfire') { openBonfire(); return true; }
  if (o.userData.what === 'find') { goFind(o.userData.find); return true; }
  if (o.userData.what === 'shell') { goShell(o.userData.shell); return true; }
  if (o.userData.what === 'home') { openHome(o.userData.home); return true; }
  if (o.userData.what === 'mailbox') { friends.goMailbox(o.userData.mailbox); return true; }
  if (o === castle?.obj) { visitCastle(); return true; }
  if (o === clover?.obj) { if (foresterPaid()) showSheet('Clover, the forester', [foresterRow()]); else visitRobots(); return true; }
  if (o.userData.what === 'field') { tapField(o.userData.field, h.point); return true; }
  if (o.userData.what === 'garden') { tapGarden(o.userData.garden, h.point); return true; }
  if (o === lanternTree?.tree) { toast('The lantern tree · Older than the island’s first cottage. Nobody chops this one.'); return true; }
  if (o === fishHut?.obj) {                                 // the planks are for walking: only the fish and its fishing spots start fishing
    const [lx, ly] = islandToSite(HUT, h.point.x, -h.point.z), i = SPOTS.findIndex(s => Math.hypot(s.stand[0] - lx, s.stand[1] - ly) < 1.3 || (Math.sign(lx) === Math.sign(s.stand[0]) && Math.abs(lx) > 5));
    const up = h.point.y - hutLevel - DECK, onFish = Math.abs(lx) < 2.7 && ly > (up > 2.4 ? -5.6 : -3.7) && up > 0.25, onBoard = ly < -14.5 && up > 1.4;      // high up in front hangs the lure lantern
    if (i < 0 && !onFish && !onBoard) return false;
    if (i < 0) visitHut(); else goFishing(i);
    return true;
  }
  if (o === quarry?.obj) { const [lx, ly] = islandToSite(QUARRY, h.point.x, -h.point.z); goDig(lx, ly); return true; }
  if (o === storeObj) {
    if (!WORLD.me.carrying) toast(`Wood workshop · Coins for a log: ${LOG_PRICES}.${logsOf(WORLD.me) > 1 ? ' Double with Lug.' : ''}`, 5000);
    else visitStore();
    return true;
  }
  task = { kind: o.userData.what, at: o.userData.spot, near: 1.6, farm: o.userData.farm };
  player.walkTo(...task.at);
  return true;
}

// ---------------------------------------------------------------- flowers: pick a bouquet, give it to a friend
let bouquet = 0;
const picked = [];                         // regrow after a while
function pickFlower(k, i, mine) {
  const m = flowerMeshes[k], sl = m?.userData.slots[i];
  if (!sl || sl.hidden || sl.kind === 'grass') return false;
  sl.hidden = true; settle(m, x => x === sl);
  picked.push({ k, i, at: performance.now() + RULES.flowerRegrowMs });
  return true;
}
function regrowFlowers() {
  while (picked.length && picked[0].at < performance.now()) {
    const { k, i } = picked.shift(), m = flowerMeshes[k], sl = m.userData.slots[i];
    if (sl.cleared) continue;                                             // something was built here meanwhile
    sl.hidden = false; settle(m, x => x === sl);
  }
}
function setBouquet(w, n) {
  w.flowers = n;
  if (n && !w.bq && FLOWERS) { w.bq = FLOWERS.posy.clone(); const hand = w.parts.arm_R || w.obj; hand.add(w.bq); w.bq.position.set(0, -0.28, 0.22); w.bq.rotation.x = 0.45; }
  if (w.bq) w.bq.visible = n > 0;
  if (w === player) { bouquet = n; refreshHud(); }
}
async function doTask(tk) {
  if (tk.look) player.yaw = Math.atan2(tk.look[0] - player.x, -(tk.look[1] - player.y));
  if (tk.kind === 'waystone') return openPlaces();
  if (tk.kind === 'workshop') {
    if (!atCounter()) return toast('Walk closer to the counter.');
    player.yaw = Math.atan2(workshopObj.position.x - player.x, workshopObj.position.z + player.y);
    return tk.finds ? openFinds() : openShop();
  }
  if (tk.kind === 'find') return takeFind(tk.slot);
  if (tk.kind === 'shell') return takeShell(tk.shell);
  if (tk.kind === 'fishing') return startFishing(tk.spot ?? 0);
  if (tk.kind === 'fishhut') { player.yaw = Math.atan2(HUT.x - player.x, player.y - HUT.y); return openHut(); }
  if (tk.kind === 'pick') {
    act(player, 'bow', 0.9, () => {
      if (!pickFlower(tk.mesh, tk.i)) return toast('Someone picked it first.');
      WORLD.sendAct('pick', { k: tk.mesh, i: tk.i });
      setBouquet(player, bouquet + 1);
      toast(bouquet === 1 ? 'A flower! Pick more, then tap a friend to give them your bouquet.' : `${bouquet} flowers in your bouquet.`);
    });
    return;
  }
  if (tk.kind === 'give' || tk.kind === 'greet') {
    const w = tk.to;
    player.yaw = Math.atan2(w.x - player.x, -(w.y - player.y));
    if (tk.kind === 'greet') { act(player, 'wave', EMOTE_TIME.wave || 1.6); WORLD.sendAct('wave'); if (w.craves) toast(`${w.name || 'Your friend'} fancies ${WISHES[w.craves]}. ${w.craves === 'company' ? 'Go to the tavern together.' : 'Treat them at the tavern!'}`, 5000); return; }
    const n = bouquet;
    act(player, 'bow', 1.0);
    WORLD.sendAct('give', { to: w.netId ?? w.id, n }); WORLD.deed(w.netId, 'flowers');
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
      const ok = await WORLD.chop(tk.tree, tk.wood);
      if (!ok) { WORLD.countForest(); toast(WORLD.canChop(tk.wood) ? 'Someone was quicker, or only the protected trees are left.' : tooTired()); return refreshHud(); }
      cutTree(tk.tree);
      setCarrying(player, true);
      WORLD.sendAct('carry', { tree: tk.tree });
      toast(`Got ${tk.wood || 'wood'}! Worth ${payOf(WORLD.me)} coins at the wood workshop.`);
      refreshHud();
    });
  }
  if (tk.kind === 'plant') {
    if (!stumps.has(tk.tree)) return toast('Someone planted here first.');
    act(player, 'bow', 1.2, async () => {
      try { await WORLD.plantTree(tk.tree, tk.wood); } catch (e) { return toast(e.message); }
      lastSeed = tk.wood;
      showTree(tk.tree);
      toast(`Planted. Your ${tk.wood} needs ${TREES.growMs / 1000} seconds to grow.`);
      refreshHud();
    });
    WORLD.sendAct('plant');
    return;
  }
  if (tk.kind === 'storehouse') {
    if (WORLD.me.carrying !== 'wood') return toast('Nothing to deliver yet. Tap a tree to chop it.');
    if (delivering || drop) return;
    delivering = true;
    const logs = logsOf(WORLD.me), before = WORLD.me.coins;
    let coins;
    try { coins = await WORLD.deliver(); }
    catch (error) { console.warn('Delivery failed', error); }
    finally { delivering = false; }
    if (coins == null) return toast('That didn\'t go through. Try again.');
    const origin = player.log.getWorldPosition(new THREE.Vector3());
    const pay = coins - before;
    if (!VILLAGE) startDrop(origin, pay);
    setCarrying(player, false);
    act(player, 'cheer', 1.2);
    WORLD.sendAct('cheer');
    toast(`${logs > 1 ? `${logs} logs` : 'Log'} delivered · +${pay} coins · Balance ${coins}`);
    refreshHud();
  }
  if (tk.kind === 'greenhouse') {
    const [hx, hy] = siteToIsland(GREENHOUSE, 2.45, 0); player.yaw = Math.atan2(hx - player.x, -(hy - player.y));     // to the counter
    return openGreenhouse();
  }
  if (tk.kind === 'robotstore') {
    const [hx, hy] = siteToIsland(ROBOTS, 0, 0); player.yaw = Math.atan2(hx - player.x, -(hy - player.y));
    return openRobots();
  }
  if (tk.kind === 'tailor') {
    const [hx, hy] = siteToIsland(TAILOR, 1.85, 0); player.yaw = Math.atan2(hx - player.x, -(hy - player.y));     // to the hats in the window
    return tk.shells ? openShells() : openTailor();
  }
  if (tk.kind === 'farm') {
    player.yaw = Math.atan2(FARM.x - player.x, -(FARM.y - player.y)); farm.kick();
    return openFarm();
  }
  if (tk.kind === 'market') return atMarket(tk);
  if (tk.kind === 'bonfire') return tk.then();
  if (tk.kind === 'dig') return startDigging(tk.spot, tk.castle);
  if (tk.kind === 'castle') { player.yaw = Math.atan2(CASTLE.x - player.x, -(CASTLE.y - player.y)); return openCastle(); }
  if (tk.kind === 'build') return startBuilding(tk.spot, tk.nr);
  if (tk.kind === 'pasture') {
    const p = pastures.find(o => o.st.animal === tk.farm), { st, shop } = p;
    player.yaw = Math.atan2(st.x - player.x, -(st.y - player.y)); shop.kick();
    return tk.collect ? takeGoods(p) : openPasture(p);
  }
  if (tk.kind === 'orders') {
    player.yaw = Math.atan2(orderBoard.obj.position.x - player.x, orderBoard.obj.position.z + player.y);
    return tk.slot == null ? openOrders() : handIn(tk.slot);
  }
  if (tk.kind === 'egg') return takeEgg(tk.got);
  if (tk.kind === 'sleep') return goToBed(tk.home);
  if (tk.kind === 'harvest') return pickBed(tk.garden, tk.bed);
  if (tk.kind === 'water') return friends.water(tk.garden, tk.bed, tk.first);
  if (tk.kind === 'mailbox') return friends.atMailbox(tk.home);
  if (tk.kind === 'crate') return takeCrate(tk.garden);
  if (tk.kind === 'bar' && toSell()) return sellGoods();
  if (tk.kind === 'bar') {
    if (tavern) { const [hx, hy] = siteToIsland(TAVERN, 3.2, 0); player.yaw = Math.atan2(hx - player.x, -(hy - player.y)); }   // to the open bar
    openBar();
  }
}

// ---------------------------------------------------------------- Quarry: break stone for the village, it goes into the two finest homes
// The numbers are in RULES.quarry (site/net.js). The quarry lends everybody a pickaxe. WORLD.village.stone is null while there is no quarry.
const stoneOpen = () => WORLD.village.stone != null;
let digging = null;                       // { spot, t: seconds on this stone, busy } while you break stone
const digAt = (i) => siteToIsland(QUARRY, ...STONES[i].stand);
function goDig(lx, ly, forCastle = null) {                   // to the block you tapped, or the nearest one nobody works on
  if (!stoneOpen()) return toast(`${QUARRY.name} · The quarry opens soon.`);
  if (digging) return;
  if (WORLD.me.carrying) return toast('Put the wood in the wood workshop first, then come and break stone.');
  if (!WORLD.canChop('stone')) return toast(tooTired('break stone'));
  const wanted = castleOpen() && WORLD.castle.items.stone && WORLD.castle.items.stone[0] < WORLD.castle.items.stone[1], { stones = 0 } = WORLD.me;
  if (forCastle == null && (wanted || (castleOpen() && stones))) return showSheet(QUARRY.name, [
    ...(wanted ? [sheetRow(stageNow().tool, 'For the building site', `Into your bag, ${GATE.bag} at most. You have ${stones}. Then carry them over and build.`, stones >= GATE.bag ? sheetButton('Go to the site', () => { closeShop(); visitCastle(); }) : sheetButton('Break stone', () => { closeShop(); goDig(lx, ly, true); }))] : []),
    sheetRow('stone', 'For the village', `Homes need it. ${RULES.quarry.coins} coins for every stone.`, sheetButton('Break stone', () => { closeShop(); goDig(lx, ly, false); }),
      ...(stones ? [sheetButton(`Hand in your ${stones}`, (e) => gardenDo(e, () => WORLD.castleStonesBack(), () => { closeShop(); quarry.kick(); toast(`${stones} stone${stones > 1 ? 's' : ''} for the village. +${stones * RULES.quarry.coins} coins`); }))] : [])),
  ]);
  if (forCastle && stones >= GATE.bag) return toast('Ten stones are all you can carry. Bring them to the building site.');
  const [px, py] = lx == null ? islandToSite(QUARRY, player.x, player.y) : [lx, ly], far = (i) => Math.hypot(STONES[i].stand[0] - px, STONES[i].stand[1] - py);
  const free = STONES.map((_, i) => i).filter(i => ![...peers.values()].some(w => w && Math.hypot(w.x - digAt(i)[0], w.y - digAt(i)[1]) < 0.9)).sort((a, b) => far(a) - far(b));
  if (!free.length) return toast('All three places at the heap are taken. Wait until somebody takes a break.');
  task = { kind: 'dig', castle: !!forCastle, spot: free[0], at: digAt(free[0]), near: 0.4 };
  playerView();
  player.walkTo(...task.at);
}
function showDigging(w, i) {
  const [x, y] = siteToIsland(QUARRY, ...STONES[i].block);
  if (w === player) player.yaw = Math.atan2(x - player.x, -(y - player.y));
  if (w.acting?.kind !== 'dig') act(w, 'dig', Infinity);
  holdTool(w, 'pickaxe', 3600);
}
function startDigging(spot, forCastle = false) {
  digging = { spot, castle: forCastle, t: 0, busy: false };
  showDigging(player, spot);
  WORLD.sendAct('dig', { spot });
  toast(`One stone every ${RULES.quarry.seconds} seconds, ${forCastle ? 'for the building site' : 'for all of us'}. Walk away to stop.`);
}
function stopDigging() { if (player.acting?.kind === 'dig') player.stopActing(); }
function digTick(dt) {
  if (!digging) return;
  const mine = digging;
  if (player.acting?.kind !== 'dig' || Math.hypot(player.x - digAt(mine.spot)[0], player.y - digAt(mine.spot)[1]) > 2) {       // you walked on, sat down or teleported
    stopDigging(); digging = null; WORLD.sendAct('stopdig');
    return;
  }
  if (mine.busy || (mine.t += dt) < RULES.quarry.seconds) return;
  mine.busy = true;
  (mine.castle ? WORLD.breakCastleStone() : WORLD.breakStone()).then(ok => {
    if (ok && mine.castle) { quarry.kick(); toast(`+1 stone for the building site, ${WORLD.me.stones} of ${GATE.bag} in your bag`, 2500); }
    else if (ok) { quarry.kick(); toast(`+1 stone, now ${WORLD.village.stone}   ·   +${RULES.quarry.coins} coins`, 2500); }
    refreshHud();
    if (!ok || !WORLD.canChop('stone')) { if (digging === mine) stopDigging(); toast(tooTired('break stone'), 5000); }
    else if (mine.castle && WORLD.me.stones >= GATE.bag) { if (digging === mine) stopDigging(); toast('Your bag is full. Carry the stones to the building site!', 5000); }
    else if (digging === mine) WORLD.sendAct('dig', { spot: mine.spot });                          // also for friends who just arrived
  }, e => { if (digging === mine) stopDigging(); toast(e.message); }).finally(() => { mine.t = 0; mine.busy = false; });
}

// ---------------------------------------------------------------- The castle: small tasks for everyone, three open at a time, and a gate that grows with them.
// Nobody knows what it will be and for whom (Tina, 2026-12-23): before the last stage is finished nothing here may say castle, gate, or that a dragon has to do with it.
// The numbers are in RULES.castle (site/net.js), the model in site/castle.js. WORLD.castle is null on a database without it: then the place is empty.
const GATE = RULES.castle, castleOpen = () => !!castle && !!WORLD.castle && WORLD.me?.stones != null;
const stageNow = () => GATE.stages[WORLD.castle.stage - 1], castlePart = (c) => { const [a, b] = Object.values(c.items).reduce(([g, n], [got, need]) => [g + got / need, n + 1], [0, 0]); return b ? a / b : 0; };
// what a task asks for: picture, one and many, what to do, where to get it
const ASKS = {
  stone: ['stone', 'stone', 'stones', 'Lay', 'Break them at the quarry, for the building site.'], wood: ['logs', 'log', 'logs', 'Build in', 'Chop a tree and carry the log here.'],
  oil: ['oilcan', 'round', 'rounds', 'Oil the old cogs,', 'All it takes is your oil can.'], egg: ['egg', 'egg', 'eggs', 'Bring', 'From the hen farm.'], fish: ['fishnet', 'fish', 'fish', 'Bring', 'Any kind, from the fishing hut. The small ones go first.'],
  veg: ['crop_carrot', 'vegetable or fruit', 'vegetables or fruits', 'Bring', 'Any kind, from your garden. The cheap ones go first.'], wool: ['wool', 'ball of wool', 'balls of wool', 'Bring', 'From the goat farm.'], milk: ['milk', 'can of milk', 'cans of milk', 'Bring', 'From the cow farm.'],
  truffle: ['truffle', 'truffle', 'truffles', 'Bring', 'From the pig farm.'], shell: ['shell', 'shell', 'shells', 'Bring', `They lie on the beaches. Who wants shells for a building? A special find counts as ${GATE.find}.`], coins: ['coins', 'coin', 'coins', 'Give', 'For the masons.'],
  omelette: ['omelette', 'omelette', 'omelettes', 'Treat the builders to', 'You pay, the tavern cooks.'], soup: ['soup', 'garden soup', 'garden soups', 'Treat the builders to', 'You pay, the tavern cooks.'],
};
const askText = (item, n) => `${ASKS[item][3]} ${n} ${ASKS[item][n === 1 ? 1 : 2]}`;
const RIDDLES = ['The plan lay on the beach one morning, without a name on it. It says: two circles, very deep.', 'Now it says: an opening. Much too wide for a door.', 'Two towers. But who would live here?', 'A dragon! He lies down beside our building as if he knew it. Why here?', 'He turns in his sleep with every stone we lay. The plan has one page left.'];
const siteName = () => (castleOver(WORLD.castle) ? CASTLE.name : GATE.secret);
let atWork = null;          // atWork: { spot, nr, t: seconds of this round, busy } while you build

function visitCastle() {
  if (!castleOpen()) return toast('Somebody has measured the ground here. Whatever for?', 6000);
  task = { kind: 'castle', at: castle.obj.userData.spot, near: 1.8 };
  playerView();
  player.walkTo(...task.at);
}
// a price tag with a bar: how much is there, how much is needed
function priceBar(got, need) {
  const tag = document.createElement('div'), fill = document.createElement('i'), text = document.createElement('b');
  tag.className = 'pricebar'; tag.setAttribute('role', 'progressbar'); tag.setAttribute('aria-valuenow', got); tag.setAttribute('aria-valuemax', need);
  fill.style.width = `${Math.min(100, got / need * 100)}%`; text.textContent = `${got} of ${need}`;
  tag.append(fill, text);
  return tag;
}
const nearCastle = () => castle && Math.hypot(...islandToSite(CASTLE, player.x, player.y).map((v, i) => v - [-0.5, -4][i])) < 12;
function openCastle() {
  if (!castleOpen()) return;
  const c = WORLD.castle, me = WORLD.me, rows = [], here = nearCastle();
  if (castleOver(c)) {
    rows.push(sheetRow('castle', 'His home', 'He looked for it for a long time, and we built it again without knowing. Now his steam keeps the snow away, all around him.'));
  } else {
    const stage = stageNow(), tool = GATE.tools[stage.tool], mine = me.tools.includes(stage.tool);
    for (const t of c.tasks) {
      const missing = t.need - t.got, have = castleHas(me, t.item), n = Math.min(have, missing), [image, one, many, , where] = ASKS[t.item], coin = GATE.coin[t.item], buttons = [], bought = DISHES.includes(t.item) || t.item === 'coins';
      const give = (label, k, opts) => sheetButton(label, (e) => gardenDo(e, async () => { t.took = await WORLD.castleGive(t.nr, k, opts); }, () => {
        castle.kick(); act(player, 'cheer', 1.2); WORLD.sendAct('cheer'); toast(`${t.took} ${t.took === 1 ? one : many} for the building. Thank you!`); openCastle();
      }));
      if (!here) buttons.push(sheetButton('Go there', () => { closeShop(); visitCastle(); }));
      else if (BUILT.includes(t.item)) {
        if (!mine) buttons.push(sheetButton(`Get the ${tool.name.toLowerCase()}`, () => { closeShop(); goToolShop(); }));
        else if (have) buttons.push(sheetButton('Build', () => { closeShop(); goBuild(t.nr); }));
        else if (t.item === 'stone' && quarry) buttons.push(sheetButton('Go to the quarry', () => { closeShop(); goDig(null, null, true); }));
      } else if (bought) {
        const most = Math.min(n, missing), steps = t.item === 'coins' ? [20, 100, most] : [1, most];
        for (const k of [...new Set(steps)].filter(k => k > 0 && k <= most)) buttons.push(give(t.item === 'coins' ? `Give ${k}` : `${k} for ${k * coin} coins`, k));
        if (!most) buttons.push(sheetButton(`Need ${coin} coins`, () => {}, true));
      } else {
        if (n) buttons.push(give(`Give ${n}`, n));
        const find = t.item === 'shell' && Object.keys(FINDS).find(kind => me.finds?.[kind]);
        if (find) buttons.push(give(`Give the ${FINDS[find].name.toLowerCase()}`, 1, { find }));
        if (coin && me.coins >= coin) { const k = n ? 1 : Math.min(missing, 5, Math.floor(me.coins / coin)); buttons.push(give(`${k} for ${k * coin} coins`, k, { coins: true })); }
      }
      const row = sheetRow(image, askText(t.item, t.need), `${BUILT.includes(t.item) && !mine ? `For this you need the ${tool.name.toLowerCase()}, ${tool.price} coins at the tool shop.` : where} ${!bought && t.item !== 'oil' && have ? `You have ${have}. ` : ''}Still open for ${hoursText(t.endsAt - Date.now())}.`, ...buttons);
      row.querySelector('span').append(priceBar(t.got, t.need));
      rows.push(row);
    }
    const all = sheetRow(stage.tool, `Stage ${c.stage} of ${GATE.stages.length}: ${stage.name}`, `${c.done} of ${c.count} tasks are done. ${RIDDLES[c.stage - 1]}`), list = document.createElement('div');
    list.className = 'pricelist';
    for (const [item, [got, need]] of Object.entries(c.items)) { const line = document.createElement('div'), name = document.createElement('small'); name.textContent = ASKS[item][2]; line.append(name, priceBar(got, need)); list.append(line); }
    all.querySelector('span').append(list); rows.push(all);
  }
  if (c.helpers.length) rows.push(sheetRow(null, 'Thank you', c.helpers.map(h => `${h.name} ${h.points}`).join(', ')));
  showSheet(`${siteName()}   ·   ${me.coins} coins`, rows);
}
const castleSheet = () => !$('shopSheet').hidden && [CASTLE.name, GATE.secret].some(n => $('shopTitle').textContent.startsWith(n));
function goToolShop() { task = { kind: 'workshop', at: workshopObj.userData.spot, near: 1.4 }; playerView(); player.walkTo(...task.at); }

// ---- building: one round takes RULES.castle.seconds, and it goes on until your bag is empty, the task is done, you are tired or walk away
const buildAt = (i) => siteToIsland(CASTLE, ...BUILD_SPOTS[i].stand);
function goBuild(nr) {
  const t = WORLD.castle?.tasks.find(o => o.nr === nr);
  if (!t || atWork) return;
  if (!WORLD.canChop('stone')) return toast(tooTired('build'));
  const far = (i) => Math.hypot(buildAt(i)[0] - player.x, buildAt(i)[1] - player.y);
  const free = BUILD_SPOTS.map((_, i) => i).filter(i => ![...peers.values()].some(w => w && Math.hypot(w.x - buildAt(i)[0], w.y - buildAt(i)[1]) < 0.9)).sort((a, b) => far(a) - far(b));
  if (!free.length) return toast('It is crowded here. Wait until somebody takes a break.');
  task = { kind: 'build', spot: free[0], nr, at: buildAt(free[0]), near: 0.5 };
  playerView();
  player.walkTo(...task.at);
}
function showBuilding(w, spot, tool) {
  const [x, y] = siteToIsland(CASTLE, ...BUILD_SPOTS[spot].look);
  if (w === player) player.yaw = Math.atan2(x - player.x, -(y - player.y));
  if (w.acting?.kind !== 'build') { act(w, 'build', Infinity); w.acting.tool = tool; }
  holdTool(w, tool, 3600);
}
function startBuilding(spot, nr) {
  const tool = stageNow()?.tool;
  if (!tool || !WORLD.me.tools.includes(tool)) return openCastle();
  atWork = { spot, nr, tool, t: 0, busy: false };
  setCarrying(player, false);                                              // the log lies beside you while you work
  showBuilding(player, spot, tool);
  WORLD.sendAct('build', { spot, tool });
}
function stopBuilding() { if (player.acting?.kind === 'build') player.stopActing(); }
function buildTick(dt) {
  if (!atWork) return;
  const mine = atWork, done = () => { if (atWork === mine) stopBuilding(); };
  if (player.acting?.kind !== 'build' || Math.hypot(player.x - buildAt(mine.spot)[0], player.y - buildAt(mine.spot)[1]) > 2) {
    stopBuilding(); atWork = null; WORLD.sendAct('stopbuild'); setCarrying(player, WORLD.me.carrying === 'wood');
    return;
  }
  if (mine.busy || (mine.t += dt) < GATE.seconds) return;
  mine.busy = true;
  const item = WORLD.castle?.tasks.find(t => t.nr === mine.nr)?.item, before = WORLD.castle?.stage;
  WORLD.castleBuild(mine.nr).then(n => {
    refreshHud();
    if (!n) { done(); return toast(tooTired('build'), 5000); }
    if (item !== 'oil') castle.throwIn(BUILD_SPOTS[mine.spot].stand, item);
    castle.kick(); WORLD.sendAct('build', { spot: mine.spot, tool: mine.tool, item: item === 'oil' ? null : item });
    const t = WORLD.castle.tasks.find(o => o.nr === mine.nr), more = t && WORLD.castle.stage === before && castleHas(WORLD.me, t.item);
    if (t) toast(`${n} ${ASKS[item][n === 1 ? 1 : 2]} for the building, ${t.got} of ${t.need}`, 2500);
    if (!more) { done(); if (t) toast(`${t.got} of ${t.need}. ${ASKS[item][4]}`, 5000); }
    else if (!WORLD.canChop('stone')) { done(); toast(tooTired('build'), 5000); }
  }, e => { done(); toast(e.message); }).finally(() => { mine.t = 0; mine.busy = false; });
}

// ---- news: the model, the pin over the chat, a line in the chat, and a mark on the tab while you look at something else
async function showCastle(show = false) {
  if (!castle) return;
  const c = WORLD.castle, done = c ? c.stage - 1 : 0;
  if (castle.blocks !== done) {
    castle.blocks = done;
    removeObstacles(o => o[3] === 'castle');
    for (const [x0, y0, x1, y1] of castleSolid(done)) {
      const nx = Math.max(1, Math.round((x1 - x0) / 0.7)), ny = Math.max(1, Math.round((y1 - y0) / 0.7));
      for (let i = 0; i <= nx; i++) for (let j = 0; j <= ny; j++) addObstacle(...siteToIsland(CASTLE, x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny), 0.42, 'castle');
    }
    if (NAV.walk) buildNav();
  }
  await castle.set(done, c && !castleOver(c) ? castlePart(c) : 0, show);
  const [lx, ly] = player ? islandToSite(CASTLE, player.x, player.y) : [0, 0];
  if (done >= ARRIVES && !castleOver(c) && Math.abs(lx - LAWN[0]) < 2 && Math.abs(ly - LAWN[1]) < 2.6) { [player.x, player.y] = freeSpot(...siteToIsland(CASTLE, 5, -4.6)); player.place(); }         // you stood where he lies down
}
const castleLine = (c) => c.tasks.map(t => askText(t.item, t.need - t.got)).join(' · ');
function castlePin(c) {
  const pin = $('castlePin');
  pin.hidden = !castleOpen() || castleOver(c);
  if (!pin.hidden) pin.textContent = `Building site, stage ${c.stage}: ${castleLine(c)}`;
}
$('castlePin').addEventListener('click', (e) => { e.stopPropagation(); openCastle(); });
function castleTell(text, who = 'Building site') {
  const row = chatLine(who, text), look = document.createElement('button');
  look.type = 'button'; look.textContent = castleOver(WORLD.castle) ? 'Have a look' : 'See the tasks';
  look.addEventListener('click', (e) => { e.stopPropagation(); openCastle(); });
  for (const b of $('chat').querySelectorAll('.castle button')) b.remove();                 // one button is enough
  row.classList.add('news', 'castle'); row.append(look);
  if (!readingBack) scrollChatToBottom();
  if (document.hidden) document.title = '● Island news · ' + TITLE;
}
const TITLE = document.title;
document.addEventListener('visibilitychange', () => { if (!document.hidden) { document.title = TITLE; if (castleOpen()) WORLD.askCastle(); } });
const castleSeen = { get() { try { return JSON.parse(localStorage.getItem('together.castleSeen')); } catch { return null; } }, set(c) { if (!WORLD.trial) try { localStorage.setItem('together.castleSeen', JSON.stringify({ stage: c.stage, done: c.done })); } catch { /* storage off: fine */ } } };
function castleNews(c, old) {
  if (!c || !player) return;
  castlePin(c); castleSeen.set(c); renamePlace(c);
  if (castleSheet() && !atWork) openCastle();
  showCastle(!!old && c.stage > old.stage).catch(e => console.warn('The castle could not load', e));
  if (!old) return;
  if (c.stage > old.stage) {
    const name = GATE.stages[old.stage - 1].name;
    act(player, 'cheer', 1.4);
    if (c.stage - 1 === ARRIVES || castleOver(c)) return dragonComes(c);
    toast(`Stage finished: ${name}!`, 8000);
    return castleTell(`${name}: finished! ${RIDDLES[c.stage - 1]} Next: ${GATE.stages[c.stage - 1].name}. ${castleLine(c)}.`);
  }
  const fresh = c.tasks.filter(t => !old.tasks.some(o => o.nr === t.nr));
  if (fresh.length) castleTell(`New: ${fresh.map(t => askText(t.item, t.need - t.got)).join(' · ')}. ${c.done} of ${c.count} tasks of this stage are done.`);
}
// when you come back: what happened meanwhile, and what is open now
async function castleHello() {
  const c = WORLD.castle, was = castleSeen.get();
  // his two great moments come once for everyone, also for those who were away
  const moment = castleOpen() && !!was && ((castleOver(c) && !castleOver(was)) || (c.stage - 1 === ARRIVES && was.stage <= ARRIVES));
  await showCastle(moment).catch(e => console.warn('The castle could not load', e));
  if (!castleOpen()) return;
  castlePin(c); castleSeen.set(c);
  if (moment) return dragonComes(c);
  if (castleOver(c)) return;
  const meanwhile = !was ? '' : c.stage > was.stage ? `While you were away: ${GATE.stages[c.stage - 2].name} is finished! ` : c.done > was.done ? `While you were away: ${c.done - was.done} ${c.done - was.done === 1 ? 'task was' : 'tasks were'} finished. ` : '';
  castleTell(`${meanwhile}${RIDDLES[c.stage - 1]} Stage ${c.stage}: ${stageNow().name}. ${castleLine(c)}.`);
}
// ---- the story. He comes when three stages are finished, and flies home when all are
function dragonComes(c) {
  toast(castleOver(c) ? 'It is finished, and he opens his eyes! Look up!' : 'Look up! Something big comes flying in from the sea!', 9000);
  castleTell(castleOver(c) ? 'The last piece is in its place. He is awake!' : 'Something big comes flying in from the sea, and it circles over our building!');
}
function dragonLanded(kind) {
  const c = WORLD.castle;
  if (kind === 'in') {
    toast('A dragon! He lies down beside our building and falls asleep.', 7000);
    return castleTell(`${RIDDLES[ARRIVES]} Next: ${stageNow().name}. ${castleLine(c)}.`);
  }
  const names = c.helpers.map(h => h.name), all = names.length > 1 ? `${names.slice(0, -1).join(', ')} and ${names.at(-1)}` : names[0] ?? 'all of you';
  toast('He has found his home again!', 7000);
  castleTell(`I looked for my home for so long, and you have built it again. Thank you, ${all}! Come and warm yourselves.`, 'The dragon');
  if (castleSheet()) openCastle();
  renamePlace(c);
}
const renamePlace = (c) => { const p = PLACES.find(p => p.castle); if (p) p.name = castleOver(c) ? 'Castle' : 'Building site'; };
// Hints before he comes: every six minutes a shadow with wings passes over the island, for everyone at the same time and from another side each time.
const PASS = { every: 360, takes: 17, reach: 125, size: 15, over: [-108, -14] };
let passSaid = false, passClock = null;                                      // passClock: seconds, only for tests and pictures
function passTick() {
  const c = WORLD.castle, now = passClock ?? Date.now() / 1000, t = now % PASS.every;
  if (!castleOpen() || c.stage > ARRIVES || t > PASS.takes) { PASSING[3] = 0; return; }
  const way = Math.sin(Math.floor(now / PASS.every) * 12.9898) * 43758.5453 % (2 * Math.PI), d = (t / PASS.takes * 2 - 1) * PASS.reach;
  const x = PASS.over[0] + Math.sin(way) * d, y = PASS.over[1] - Math.cos(way) * d;
  PASSING.set([x, -y, way, PASS.size * (1 + 0.05 * Math.sin(t * 5))]);
  if (passSaid || Math.hypot(player.x - x, player.y - y) > 24) return;
  passSaid = true;
  toast('A big shadow glides over you. What was that?', 6000);
  chatLine('Island', 'A big shadow with wings glided over the island. Nobody saw what it was.');
}

// the other hint, once for everyone: a scale beside a shell (site/shells.js)
function warmScale() {
  if (!WORLD.castle || castleOver(WORLD.castle) || WORLD.castle.stage > ARRIVES) return false;
  try { if (!WORLD.trial) { if (localStorage.getItem('together.scale')) return false; localStorage.setItem('together.scale', '1'); } else if (warmScale.told) return false; } catch { return false; }
  warmScale.told = true;
  toast('Beside the shell lies a green scale, as big as a plate. It is still warm!', 7000);
  chatLine('Island', 'You found a green scale on the beach, as big as a plate and still warm. You leave it where it is.');
  return true;
}
// ---------------------------------------------------------------- Farm: two farmers at most. Each has a field and six nests, and sells to the tavern
// The numbers are in RULES.farm (site/net.js). WORLD.farm is your own place there, null when you are no farmer; WORLD.farms is null on a database without the farm.
const eggText = (n) => `${n} egg${n === 1 ? '' : 's'}`;
const farmFree = () => WORLD.farms?.find(f => !f.owner) ?? WORLD.farms?.find(f => f.gone && f.owner !== WORLD.id);     // the place somebody can take
const farmerName = (f) => (f.owner === WORLD.id ? 'you' : f.name || peers.get(f.owner)?.name || 'a friend');
const otherFarmers = () => (WORLD.farms ?? []).filter(f => f.owner && f.owner !== WORLD.id);
const homeLevel = () => WORLD.buildings.find(b => b.owner === WORLD.id && b.kind === 'home')?.level ?? 0;
const fields = new Map();                 // place at the farm (1, 2) -> { field, g, st, model, ripe }, like an entry of `gardens`
const fieldRow = (f) => ({ id: 'field' + f.id, owner: f.owner, beds: f.beds, crate: {}, seeds: {}, robotAt: null });
const myField = () => fields.get(WORLD.farm?.id);

// ---------------------------------------------------------------- Special finds: they turn up, lie there for a while and go again (site/finds.js)
// WORLD.finds: what lies on the island now, null on a database without them. The numbers are in RULES.finds.
const FINDS = RULES.finds.kinds;
let finds = null, toldFind = null;
async function buildFinds() {
  if (VILLAGE || !WORLD.finds) return;
  const plots = () => [...SHOPS, { ...HUT, fp: [-6, -18, 6, 6] }, FARM, ...FIELDS, QUARRY, CASTLE, CASTLE_LAWN, ...ANIMAL_FARMS, BR.BRIDGE, ...WORLD.buildings.filter(b => b.kind === 'home').map(homePlot), ...(WORLD.gardens ?? []).map(g => ({ x: g.x, y: g.y, yaw: g.yaw, fp: GARDEN }))];
  const near = [];                                                         // every tree and flower, also those that are gone just now: so all friends get the same place
  for (const { sl } of treeById.values()) near.push([sl.x, sl.y, 2.6]);
  for (const sl of FLOWERS?.mesh.userData.slots ?? []) if (sl.kind !== 'grass') near.push([sl.x, sl.y, 0.7]);
  const known = PLACES.filter(p => !p.name.startsWith('My ') && p.name !== SKATING);             // never far from somewhere with a name, or nobody would find it in time
  const ok = (x, y) => {
    const [i, j] = cellOf(x, y);
    if (!known.some(p => Math.hypot(p.x - x, p.y - y) < 45)) return false;
    for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) if (!okCell(i + a, j + b) || RIVER?.depth(...centerOf(i + a, j + b)) > 0.16 || Math.abs(NAV.height[(j + b) * NAV.w + i + a] - NAV.height[j * NAV.w + i]) > 0.5) return false;
    if (stonesAt?.(x, y) > 0 || near.some(([nx, ny, r]) => Math.hypot(nx - x, ny - y) < r)) return false;
    if (plots().some(s => outside(...islandToSite(s, x, y), s.fp) < 2)) return false;
    const path = findPath(CAMP.x, CAMP.y, x, y), end = path?.at(-1);
    return !!end && Math.hypot(end[0] - x, end[1] - y) < 0.5;
  };
  finds = await layFinds({ scene, loader, groundAt, placeOf: (slot) => placeOfFind(slot, [NAV.x0, NAV.y0, NAV.x0 + NAV.w * NAV.size, NAV.y0 + NAV.h * NAV.size], ok) });
  findNews(WORLD.finds, true);
}
const nearFind = (reach) => [...(finds?.all.values() ?? [])].filter(f => f.until > Date.now()).map(f => ({ f, d: Math.hypot(f.x - player.x, f.y - player.y) })).filter(o => o.d < reach).sort((a, b) => a.d - b.d)[0]?.f;
function whereIs({ x, y }) {                                               // near the tavern, or: 60 m from the tavern
  const [p, d] = PLACES.filter(q => !q.hidden && !q.name.startsWith('My ')).map(q => [q, Math.hypot(q.x - x, q.y - y)]).sort((a, b) => a[1] - b[1])[0] ?? [];
  return !p ? 'on the island' : `${d < 25 ? 'near' : `about ${Math.round(d / 10) * 10} m from`} the ${p.name.toLowerCase()}`;
}
function findNews(list, quiet = false) {
  if (!finds) return;
  finds.set(list);
  const newest = Math.max(...(list ?? []).map(f => f.slot), -1);
  if (quiet) { toldFind = newest; return; }
  if (newest <= toldFind) return;
  toldFind = newest;
  const tell = () => {                                                     // like the orders' word: it waits until the notice before it is gone
    const f = finds.all.get(newest);
    if (!f || f.until < Date.now() + 30000 && !WORLD.trial || player.asleep) return;
    if ($('toast').classList.contains('on')) return setTimeout(tell, 600);
    toast(`Something special turned up ${whereIs(f)}. Whoever is there first may keep it!`, 6000);
  };
  setTimeout(tell, 600);
}
function goFind(f) {
  const d = Math.hypot(player.x - f.x, player.y - f.y) || 1;
  task = { kind: 'find', slot: f.slot, at: [f.x + (player.x - f.x) / d * 0.8, f.y + (player.y - f.y) / d * 0.8], near: 1.6, look: [f.x, f.y] };
  player.walkTo(...task.at);
}
function takeFind(slot) {
  const f = finds.all.get(slot);
  if (!f) return toast('It is gone. Somebody was faster.');
  act(player, 'bow', 0.9, async () => {
    try { await WORLD.pickFind(slot); } catch (e) { return toast(e.message); }
    act(player, 'cheer', 1.2); WORLD.sendAct('found', { kind: f.kind });
    const { name, pay, what } = FINDS[f.kind];
    toast(`${name}! ${what}. Sell it at the tool shop for ${pay} coins, or show it in front of your home.`, 7000);
    refreshHud();
  });
}
// ---------------------------------------------------------------- Sea shells: every tide brings ten to another stretch of beach (site/shells.js)
// WORLD.shells: what this tide brought you, null on a database without them. me.shells: your bag. Names, colours and how rare: site/shells.json.
const SHELLS = SHELL_BOOK.kinds;
let shells = null, tideWord = 0, shellsReady = null;
async function buildShells() {
  if (VILLAGE || !WORLD.shells) return;
  // every spot by the sea you can walk to from the start. Homes don't count, or friends would find the shells in other places after somebody has built.
  const reach = new Uint8Array(NAV.w * NAV.h), [ci, cj] = nearestOk(...cellOf(CAMP.x, CAMP.y), 20) ?? cellOf(CAMP.x, CAMP.y), queue = [[ci, cj]];
  const homely = new Set(WORLD.buildings.flatMap(o => { const out = []; for (let a = -9; a <= 9; a++) for (let c = -9; c <= 9; c++) { const [i, j] = cellOf(o.x + a, o.y + c); out.push(j * NAV.w + i); } return out; }));
  const free = (i, j) => i >= 0 && j >= 0 && i < NAV.w && j < NAV.h && (NAV.walk[j * NAV.w + i] || homely.has(j * NAV.w + i));
  reach[cj * NAV.w + ci] = 1;
  for (let k = 0; k < queue.length; k++) for (const [a, c] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const i = queue[k][0] + a, j = queue[k][1] + c; if (free(i, j) && !reach[j * NAV.w + i]) { reach[j * NAV.w + i] = 1; queue.push([i, j]); } }
  const ways = [0, 1, 2, 3, 4, 5, 6, 7].map(k => [Math.cos(k * Math.PI / 4), Math.sin(k * Math.PI / 4)]);
  const seaAt = (x, y) => [3, 6, 9].some(d => ways.some(([a, c]) => heightAt(x + d * a, y + d * c).h < SEA_Y - 0.5));
  const sand = queue.filter(([i, j]) => { const h = NAV.height[j * NAV.w + i]; return h < 0.6 && h > SEA_WALK && ways.every(([a, c]) => reach[(j + Math.round(c)) * NAV.w + i + Math.round(a)]) && seaAt(...centerOf(i, j)); })
    .sort((a, c) => a[1] - c[1] || a[0] - c[0]).map(([i, j]) => centerOf(i, j));          // always in the same order: the tide's number picks from this list
  shells = await layShells({ scene, loader, groundAt, sand, each: RULES.shells.each });
  shells.sand = sand; shells.set(WORLD.shells);
  if (!WORLD.trial) setTimeout(() => tideNews(), 12000);                     // you have just arrived
  if (WORLD.swapsDone.length) setTimeout(() => swapNews(WORLD.swaps, WORLD.swapsDone), 5000);         // taken while you were away
}
const nearShell = (reach) => (shells?.all ?? []).map(s => ({ s, d: Math.hypot(s.x - player.x, s.y - player.y) })).filter(o => o.d < reach).sort((a, b) => a.d - b.d)[0]?.s;
function tideNews() {                                                        // waits until the notice before it is gone, like the finds' word
  if (!shells?.at || !shells.all.length || tideWord === WORLD.shells.tide || player.asleep) return;
  if ($('toast').classList.contains('on')) return setTimeout(tideNews, 600);
  tideWord = WORLD.shells.tide;
  toast(`The tide brought something in! Shells lie on the beach, ${whereIs({ x: shells.at[0], y: shells.at[1] })}. Look for the gulls.`, 7000);
}
function shellNews(now, news) {
  if (!shells) return;
  shells.set(now);
  if (news) setTimeout(tideNews, 600);
}
function goShell(s) {
  if (WORLD.me.carrying) return toast('Your hands are full of wood.');
  const d = Math.hypot(player.x - s.x, player.y - s.y) || 1;
  task = { kind: 'shell', shell: s, at: [s.x + (player.x - s.x) / d * 0.7, s.y + (player.y - s.y) / d * 0.7], near: 1.6, look: [s.x, s.y] };
  player.walkTo(...task.at);
}
function takeShell(s) {
  act(player, 'bow', 0.9, async () => {
    if (!shells.all.includes(s)) return toast('The sea has taken it back.');
    const first = !WORLD.me.shells[s.kind];
    try { await WORLD.pickShell(s.i); } catch (e) { return toast(e.message); }
    const { name, rare, of } = SHELLS[s.kind], left = shells.all.length, mine = shellsOf(of), have = mine.filter(k => WORLD.me.shells[k]).length, book = SHELL_BOOK.collections[of].name;
    if (rare !== 'common' || (first && have === mine.length)) act(player, 'cheer', 1.2);
    const what = rare === 'common' ? name : `${name}, a ${rare} one`;
    if (!(rare === 'common' && !(first && have === mine.length) && warmScale())) toast(first && have === mine.length ? `${what}! Your collection ${book} is complete, all ${mine.length} shells!${WORLD.me.shellPick ? ` The tailor pays ${RULES.shells.full} coins for it.` : ''}` : `${what}! ${first ? `New in ${book}: ${have} of ${mine.length}.` : `You have ${WORLD.me.shells[s.kind]} of these.`} ${left ? `${left} more here.` : 'That was the last one of this tide.'}`, 5000);
    refreshHud();
  });
}
function goBeach() {
  closeShop();
  const s = [...shells.all].sort((a, b) => Math.hypot(a.x - player.x, a.y - player.y) - Math.hypot(b.x - player.x, b.y - player.y))[0], to = s ? [s.x, s.y] : shells.at;
  task = null; playerView(); player.walkTo(...to);
}
// your collections: every kind with its picture, a missing one only as a shadow. The shells are easy to tell apart, so a tap says the name and what you can do with it.
// One collection is open (shelf), the others are a row each. At the tailor's window you can sell here.
let shelf = null;
const shellPic = (kind) => '../shells/' + kind, spare = (kind) => (WORLD.me.shells[kind] || 0) > 1, aShell = (kind) => SHELLS[kind]?.name ?? 'shell';
const friendSwaps = () => (WORLD.swaps ?? []).filter(s => s.owner !== WORLD.id && SHELLS[s.give] && SHELLS[s.want]);
function shellGrid(kinds, onTap) {
  const grid = document.createElement('div');
  grid.className = 'shellgrid';
  for (const k of kinds) {
    const n = WORLD.me.shells[k] || 0, { name, rare } = SHELLS[k], cell = document.createElement('button'), img = document.createElement('img');
    cell.className = `shell ${rare}${n ? '' : ' missing'}`; img.src = `./assets/shells/${k}.webp`; img.alt = ''; cell.append(img);
    cell.setAttribute('aria-label', n ? `${name}, ${rare}, you have ${n}` : `${name}, ${rare}, still missing`);
    if (n > 1) { const many = document.createElement('i'); many.textContent = '×' + n; cell.append(many); }
    cell.addEventListener('click', () => onTap(k, n, cell));
    grid.append(cell);
  }
  return grid;
}
function shellShelf(id, selling) {
  const me = WORLD.me, book = SHELL_BOOK.collections[id], kinds = shellsOf(id), have = kinds.filter(k => me.shells[k]).length, full = have === kinds.length, sold = me.shellSold?.[id];
  const li = document.createElement('li'), head = document.createElement('div'), foot = document.createElement('div'), says = document.createElement('small'), does = document.createElement('span'), { full: pay } = RULES.shells;
  li.className = 'shellbook'; foot.className = 'foot'; does.className = 'does'; says.setAttribute('role', 'status');
  head.innerHTML = '<strong></strong><b></b>'; head.firstChild.textContent = book.name; head.lastChild.textContent = `${have} of ${kinds.length}`;
  says.textContent = `${full ? `Complete!${me.shellPick ? ` The tailor pays ${pay} coins for one of each.` : ''}` : `${book.what}. ${me.shellPick === id ? 'You look for these. ' : ''}Tap a shell for its name.`}${sold ? ` Sold ${sold === 1 ? 'once' : `${sold} times`}.` : ''}`;
  if (full && selling) {
    let sure = false;                                                       // fifteen shells are quickly gone: it takes two taps
    does.append(sheetButton(`Sell · ${pay} coins`, (e) => {
      if (!sure) { sure = true; says.textContent = 'One of each kind goes to the tailor. Tap again to sell them.'; return; }
      gardenDo(e, () => WORLD.sellShells(id), () => { tailor?.kick(); act(player, 'cheer', 1.2); WORLD.sendAct('cheer'); toast(`${book.name} sold. +${pay} coins!`); openShells(); });
    }));
  } else if (me.shellPick && me.shellPick !== id) does.append(sheetButton('Look for these', (e) => gardenDo(e, () => WORLD.chooseShells(id), () => { toast(`From the next tide on, half of your shells are from ${book.name}.`, 5000); openShells(); })));
  li.append(head, shellGrid(kinds, (k, n) => {
    const { name, rare } = SHELLS[k], offer = !n && friendSwaps().find(s => s.give === k);
    says.textContent = `${name} · ${rare} · ${n ? `you have ${n}` : offer ? `${offer.name} would swap one` : 'still missing'}`;
    does.replaceChildren(...(WORLD.swaps && n > 1 ? [sheetButton('Swap one', () => openSwap(k))] : offer ? [sheetButton('See the swap', openSwaps)] : []));
  }), foot);
  foot.append(says, does);
  return li;
}
function openShells() {
  const me = WORLD.me, rows = [], minutes = Math.max(1, Math.round((WORLD.shells.until - Date.now()) / 60000)), left = shells?.all.length ?? 0, selling = atTailor(), more = spareShells(me.shells);
  shelf ??= me.shellPick ?? RULES.shells.first;
  rows.push(sheetRow(null, left ? `${left} shell${left > 1 ? 's' : ''} on the beach` : 'The beach is empty', left ? `${whereIs({ x: shells.at[0], y: shells.at[1] }).replace(/^./, c => c.toUpperCase())}. Look for the gulls. The next tide comes in ${minutes} min.` : `The next tide comes in ${minutes} min.`, ...(left ? [sheetButton('Go there', goBeach)] : [])));
  for (const [id, book] of Object.entries(SHELL_BOOK.collections)) {
    if (id === shelf) { rows.push(shellShelf(id, selling)); continue; }
    const kinds = shellsOf(id), have = kinds.filter(k => me.shells[k]);
    rows.push(sheetRow(shellPic(have.at(-1) ?? kinds[0]), `${book.name} · ${have.length} of ${kinds.length}`, `${book.what}.${me.shellPick === id ? ' You look for these.' : ''}`, sheetButton('Open', () => { shelf = id; openShells(); $('shopList').querySelector('.shellbook').scrollIntoView({ block: 'nearest' }); })));
  }
  if (WORLD.swaps) {
    const offers = friendSwaps(), good = offers.filter(s => spare(s.want)).length, mine = WORLD.swaps.length - offers.length;
    rows.push(sheetRow(null, 'Swaps', `${offers.length ? `${offers.length} from friends${good ? `, you can take ${good}` : ''}.` : 'No friend offers one right now.'} ${mine ? `${mine} of your own.` : 'Tap a shell you have twice to offer it.'}`, sheetButton('Look', openSwaps)));
  }
  if (me.shellPick && more.n) rows.push(sheetRow(null, `${more.n} spare shell${more.n > 1 ? 's' : ''} · ${more.worth} coins`, 'What you have more than once. One of each stays with you.', selling
    ? sheetButton('Sell spares', (e) => gardenDo(e, () => WORLD.sellShells(), () => { tailor?.kick(); toast(`Spare shells sold. +${more.worth} coins.`); openShells(); }))
    : sheetButton('Go to the tailor', () => { closeShop(); goSellShells(); })));
  showSheet(selling && me.shellPick ? `Your shells   ·   ${me.coins} coins` : 'Your shells', rows);
}
function goSellShells() {
  if (!tailor) return toast('The tailor is closed right now.');
  task = { kind: 'tailor', shells: true, at: tailor.obj.userData.spot, near: 1.4 }; playerView(); player.walkTo(...task.at);
}
// what friends offer, and your own offers
function openSwaps() {
  const me = WORLD.me, offers = friendSwaps().sort((a, b) => spare(b.want) - spare(a.want) || !!me.shells[a.give] - !!me.shells[b.give]), mine = WORLD.swaps.filter(s => s.owner === WORLD.id), again = (said) => () => { toast(said, 5000); openSwaps(); };
  const rows = offers.map(s => sheetRow(shellPic(s.give), aShell(s.give), `${s.name} wants a ${aShell(s.want)} for it.${me.shells[s.give] ? '' : ' You don\'t have this one yet!'}`, spare(s.want)
    ? sheetButton('Swap', (e) => gardenDo(e, () => WORLD.takeSwap(s.id), () => { act(player, 'cheer', 1.2); again(`${aShell(s.give)} is yours! ${s.name} gets your ${aShell(s.want)}.`)(); }))
    : sheetButton(me.shells[s.want] ? 'You have only one' : 'You have none', () => {}, true)));
  rows.push(...mine.map(s => sheetRow(shellPic(s.give), `${aShell(s.give)} · yours`, `You want a ${aShell(s.want)} for it. A friend can take it, also while you are away.`, sheetButton('Take back', (e) => gardenDo(e, () => WORLD.cancelSwap(s.id), again(`${aShell(s.give)} is in your bag again.`))))));
  if (!rows.length) rows.push(sheetRow(null, 'Nothing here yet', 'Open your collection and tap a shell you have twice. Then you can offer it to your friends.'));
  rows.push(sheetRow(null, 'Your collection', `You can offer ${RULES.shells.offers} shells at a time.`, sheetButton('Open', openShells)));
  showSheet('Swaps', rows);
}
// offer a spare one: which shell do you want for it?
function openSwap(give) {
  const lack = Object.keys(SHELLS).filter(k => k !== give && !WORLD.me.shells[k]), wish = lack.length ? lack : Object.keys(SHELLS).filter(k => k !== give);
  const rows = [sheetRow(shellPic(give), `Your ${aShell(give)}`, `${lack.length ? 'Which missing shell' : 'Which shell'} do you want for it? Tap one.`, sheetButton('Back', openShells))];
  let want = null;
  for (const [id, book] of Object.entries(SHELL_BOOK.collections)) {
    const kinds = wish.filter(k => SHELLS[k].of === id), li = document.createElement('li'), head = document.createElement('div'), foot = document.createElement('div'), says = document.createElement('small'), does = document.createElement('span');
    if (!kinds.length) continue;
    li.className = 'shellbook wish'; foot.className = 'foot'; does.className = 'does'; head.innerHTML = '<strong></strong>'; head.firstChild.textContent = book.name; says.setAttribute('role', 'status');
    foot.append(says, does);
    li.append(head, shellGrid(kinds, (k, n, cell) => {
      for (const o of $('shopList').querySelectorAll('.wish')) { o.querySelector('small').textContent = ''; o.querySelector('.does').replaceChildren(); o.querySelector('[aria-pressed]')?.removeAttribute('aria-pressed'); }
      want = k; cell.setAttribute('aria-pressed', 'true'); says.textContent = `${aShell(k)} · ${SHELLS[k].rare}`;
      does.replaceChildren(sheetButton('Offer the swap', (e) => gardenDo(e, () => WORLD.offerSwap(give, want), () => { toast(`Your friends can see it now: ${aShell(give)} for a ${aShell(want)}.`, 5000); openSwaps(); })));
      foot.scrollIntoView({ block: 'nearest' });
    }), foot);
    rows.push(li);
  }
  showSheet('Offer a swap', rows);
}
function swapNews(open, done) {                                             // a friend took your offer: say so once the notice before it is gone
  if (!$('shopSheet').hidden && $('shopTitle').textContent === 'Swaps') openSwaps();
  if (!done.length || !player) return;
  if ($('toast').classList.contains('on') || player.asleep) { clearTimeout(swapNews.later); swapNews.later = setTimeout(() => swapNews(WORLD.swaps, WORLD.swapsDone), 900); return; }
  const [s] = done;
  toast(`${s.name} took your swap: you get a ${aShell(s.want)} for your ${aShell(s.give)}!`, 6000);
  act(player, 'cheer', 1.2); refreshHud(); WORLD.askSwaps([s.id]);
}
// your finds: sold at the counter of the tool shop, shown at home from anywhere
function openFinds() {
  const me = WORLD.me, selling = !!atCounter(), home = WORLD.myHome(), shown = home?.shown ?? [];
  const again = (said) => () => { toast(said); openFinds(); };
  const rows = Object.entries(FINDS).filter(([kind]) => me.finds?.[kind] || shown.includes(kind)).map(([kind, f]) => {
    const n = me.finds[kind] || 0, there = shown.includes(kind), lower = f.name.toLowerCase(), buttons = [];
    if (n && selling) buttons.push(sheetButton(n > 1 ? `Sell ${n} · ${n * f.pay} coins` : `Sell · ${f.pay} coins`, (e) => gardenDo(e, async () => { await WORLD.sellFind(kind, n); toolShop?.kick(); }, again(`${f.name} sold. +${n * f.pay} coins.`))));
    if (n && home && !there) buttons.push(sheetButton('Show at home', (e) => gardenDo(e, () => WORLD.showFind(kind), again(`The ${lower} stands in front of your home now.`))));
    if (there) buttons.push(sheetButton('Take back', (e) => gardenDo(e, () => WORLD.unshowFind(kind), again(`The ${lower} is in your bag again.`))));
    return sheetRow('treasure_' + kind, n > 1 ? `${n} × ${f.name}` : f.name, `${f.what}. Worth ${f.pay} coins${n > 1 ? ' each' : ''}.${there ? ' One stands in front of your home.' : ''}`, ...buttons);
  });
  if (!rows.length) rows.push(sheetRow('treasure_spyglass', 'Nothing found yet', `Something special turns up on the island every ${RULES.finds.everyMs / 60000} minutes and is gone again after ${RULES.finds.lastsMs / 60000}.`));
  if (!selling && countOf(me.finds)) rows.push(sheetRow(null, 'The tool shop buys them', 'Bring them to the counter.', sheetButton('Go there', () => { closeShop(); task = { kind: 'workshop', finds: true, at: workshopObj.userData.spot, near: 1.4 }; playerView(); player.walkTo(...task.at); })));
  if (!home && countOf(me.finds)) rows.push(sheetRow(null, 'No home yet', 'With a home of your own you can show your finds in front of it.'));
  showSheet(selling ? `Your finds   ·   ${me.coins} coins` : 'Your finds', rows);
}
async function showStand(h) {                                              // the stand comes with the first thing on it and goes with the last
  const kinds = h.b.shown ?? [];
  if (kinds.length && !h.stand) {
    const stand = await (h.standing ??= loadStand(homeTools)); h.standing = null;
    if (homes.get(h.b.id) !== h) return stand.remove();                    // gone while loading
    if (!h.stand) {
      const [x, y] = siteToIsland(h.st, ...STAND);
      h.stand = stand; stand.obj.position.set(x, h.st.level, -y); stand.obj.rotation.y = h.st.yaw;
      stand.obj.userData.what = 'home'; stand.obj.userData.home = h; scene.add(stand.obj);
    }
  }
  if (!(h.b.shown ?? []).length) { h.stand?.remove(); h.stand = null; }
  h.stand?.set(h.b.shown);
}
function visitFarm() {
  if (!farm) return toast('The farm is closed right now.');
  task = { kind: 'farm', at: farm.obj.userData.spot, near: 1.6 };
  playerView();
  player.walkTo(...task.at);
}
function openFarm() {
  const R = RULES.farm, f = WORLD.farm, me = WORLD.me, minutes = R.eggMs / 60000, others = otherFarmers();
  if (!WORLD.farms) return toast(`${FARM.name} · The farmer's house. Nobody can move in yet, but soon.`, 5000);
  const title = `${FARM.name}   ·   ${me.coins} coins`;
  if (f) {
    const n = eggsLaid(f), h = myField();
    return showSheet(title, [
      sheetRow('egg', n ? `${eggText(n)} in your nests` : 'No eggs yet', `${n < R.nests ? `The hens lay one egg ${minutes === 1 ? 'a minute' : `every ${minutes} minutes`}, also while you are away.` : 'All your nests are full. The hens wait for you.'}${me.eggs ? ` In your basket: ${eggText(me.eggs)}, worth ${me.eggs * R.pay} coins at the tavern.` : ''}`, sheetButton('Collect', () => { closeShop(); goEggs(); }, !n)),
      ...(h ? [sheetRow('garden', 'Your field', `${gardenStatus(h)}. Tap an empty bed there to sow, a ripe one to pick.`, sheetButton('Go there', () => { closeShop(); goField(); }))] : []),
      sheetRow('omelette', `Omelette jar · ${f.jar} coins`, `${R.share} coins for you whenever somebody else eats an omelette from your eggs. The kitchen has ${eggText(f.kitchen)} of yours left.`, sheetButton('Take', (e) => { const jar = f.jar; gardenDo(e, () => WORLD.collectEggs(0), () => { toast(`+${jar} coins from the omelette jar.`); openFarm(); }); }, !f.jar)),
      sheetRow('chicken', 'Give up the farm', `You get ${farmRefund} coins back. The hens stay here, and what grows in your field is lost.`, sheetButton('Give up', (e) => {
        if (e.textContent === 'Give up') { e.textContent = 'Yes, give it up'; return; }
        gardenDo(e, () => WORLD.leaveFarm(), () => { closeShop(); toast(`Somebody else can farm here now. +${farmRefund} coins.`); });
      })),
    ]);
  }
  const free = farmFree(), left = WORLD.kitchen;
  if (!free) return showSheet(title, [
    sheetRow('chicken', `${others.map(farmerName).join(' and ')} farm here`, `There is room for ${R.farmers} farmers. If one stays away for ${R.awayDays} days, somebody else can take over.`),
    sheetRow('omelette', left ? `${left} fresh omelette${left > 1 ? 's' : ''} at the tavern` : 'No omelettes right now', left ? `${RULES.omelette.price} coins, and all your stamina is back.` : 'The tavern waits for the next eggs. Tell the farmers!', ...(left ? [sheetButton('Go there', () => { closeShop(); goTavern(); })] : [])),
  ]);
  const small = homeLevel() < R.home, short = WORLD.pasture ? 'One farm each' : small ? `Needs a level ${R.home} home` : me.coins < R.coins ? `Need ${R.coins - me.coins} more` : WORLD.village.wood < R.wood ? `Needs ${R.wood - WORLD.village.wood} more wood` : '';
  const company = free.owner ? `${farmerName(free)} has been away for a long time, so this place is free.` : others.length ? `${farmerName(others[0])} farms here already. One more place is free.` : `There is room for ${R.farmers} farmers.`;
  showSheet(title, [
    sheetRow('chicken', 'Become a farmer', `${R.coins} coins and ${R.wood} village wood${small ? `, once your home has level ${R.home}` : ''}. ${WORLD.pasture ? oneFarm() : company}`, sheetButton(short || `Move in · ${R.coins} coins`, (e) => gardenDo(e, () => WORLD.claimFarm(), () => {
      farm.kick(); act(player, 'cheer', 1.2); WORLD.sendAct('cheer'); fieldPlace();
      toast('You are a farmer! Your field is ready to sow, and the first egg comes in a minute.', 7000); openFarm();
    }), !!short)),
    sheetRow('garden', 'A field of your own', `${VEG_BEDS} more vegetable beds and ${BEDS.length - VEG_BEDS} more fruit beds, on top of your garden.`),
    sheetRow('egg', `${R.nests} nests with fresh eggs`, `One egg a minute, also while you are away. The tavern pays ${R.pay} coins for each.`),
    sheetRow('omelette', 'Breakfast for the island', `The tavern cooks omelettes from the eggs. They give all stamina back, so your friends will want them. You get ${R.share} coins for each one they eat.`),
  ]);
}
function goField() { const h = myField(); if (!h) return; task = null; playerView(); player.walkTo(...gardenAt(h, ENTRANCE)); }
function fieldPlace() {                      // your field on the map, as long as it is yours
  const i = PLACES.findIndex(p => p.name === 'My field'), h = myField();
  if (i >= 0) PLACES.splice(i, 1);
  if (h) addPlace('My field', ...gardenAt(h, ENTRANCE), { stone: false, group: 'Yours' });
}
function tapField(h, point) {
  const f = WORLD.farms.find(o => o.id === h.field), part = gardenPart(...islandToSite(h.st, point.x, -point.z));
  if (f.owner !== WORLD.id) return f.owner && !f.gone ? toast(`${farmerName(f)}'s field`) : visitFarm();
  if (typeof part !== 'number') return openFarm();
  tapBed(h, part);
}
function goTavern() { task = { kind: 'bar', at: barObj.userData.spot, near: 1.4 }; playerView(); player.walkTo(...task.at); }
// one round through the yard: from nest to nest, the oldest egg first. A tap on the ground ends it, the eggs you have are yours.
function goEggs(got = 0, whose = null) {       // whose: the place at the farm the tapped nest belongs to
  const f = WORLD.farm;
  if (!nests || !WORLD.farms) return;
  if (whose && whose !== f && whose.owner && !whose.gone) return toast(`These eggs belong to ${farmerName(whose)}.`);
  if (!f) return farmFree() && !WORLD.pasture ? toast('These nests need a farmer. Tap the big hen to move in.') : toast('These eggs belong to the farmers.');
  if (WORLD.me.carrying) return toast('Your hands are full. Take the wood to the wood workshop first.');
  if (!eggsLaid(f)) return toast(`Your nests are empty. The next egg comes in ${waitText(f.laidAt + RULES.farm.eggMs - Date.now())}.`);
  const look = nests.spots[nestOf(f.id, f.taken)], d = Math.hypot(player.x - look[0], player.y - look[1]) || 1;
  task = { kind: 'egg', got, at: [look[0] + (player.x - look[0]) / d * 0.6, look[1] + (player.y - look[1]) / d * 0.6], near: 1.5, look };
  player.walkTo(...task.at);
}
function takeEgg(had) {
  WORLD.sendAct('plant');                                                  // friends see you bend down
  act(player, 'bow', 0.8, async () => {
    const jar = WORLD.farm.jar;
    let got;
    try { got = had + await WORLD.collectEggs(1); } catch (e) { return toast(e.message); }
    refreshHud();
    if (got > had && eggsLaid(WORLD.farm) && !task && !player.path.length) return goEggs(got);
    toast(`${got === had && !had ? 'This nest is empty.' : `You collected ${eggText(got)}.`} Your basket holds ${eggText(WORLD.me.eggs)}, worth ${WORLD.me.eggs * RULES.farm.pay} coins at the tavern.${jar ? ` +${jar} coins from the omelette jar.` : ''}`, 5000);
  });
}
function farmNews(f, old) {
  const h = fields.get(f.id);
  if (h) { h.g = fieldRow(f); if (f.beds !== old.beds) h.model.set(h.g); if (f.owner !== old.owner) { h.ripe = null; fieldPlace(); } }
  if (f.owner === WORLD.id && f.jar > old.jar) toast(`Somebody enjoyed an omelette from your eggs. ${f.jar} coins wait in your jar at the farm.`);
  else if (f.owner && f.owner !== WORLD.id && f.owner === old.owner && f.kitchen > old.kitchen && WORLD.kitchen === f.kitchen - old.kitchen) toast('Fresh eggs from the farm! The tavern cooks omelettes again.');
  refreshHud();
}

// ---------------------------------------------------------------- Animal farms: the cow, pig and goat farm, one owner each, and one farm for each player (the hens count too)
// The numbers are in RULES.pastures (site/net.js). WORLD.pasture is yours, WORLD.pastures is null on a database that doesn't sell them: then they are there to visit.
const GOODS = { milk: ['can of milk', 'cans of milk', 'Fresh milk'], truffle: ['truffle', 'truffles', 'Truffles'], wool: ['ball of wool', 'balls of wool', 'Warm wool'] };
const manyOf = (good, n) => `${n} ${GOODS[good][n === 1 ? 0 : 1]}`, goodText = (animal, n) => manyOf(RULES.pastures.kinds[animal].good, n);
const pastureRow = (animal) => WORLD.pastures?.find(p => p.id === animal);
const pastureFree = (row) => !row.owner || (row.gone && row.owner !== WORLD.id);
const oneFarm = () => `Everyone can have one farm only, and you have the ${WORLD.farm ? 'hen farm' : RULES.pastures.kinds[WORLD.pasture.id].name} already. Give it up first if you would rather have this one.`;
function visitPasture(p, collect = false) {      // collect: take what waits there, else open the sheet
  if (collect && WORLD.me.carrying) return toast('Your hands are full. Take the wood to the wood workshop first.');
  task = { kind: 'pasture', farm: p.st.animal, collect, at: p.shop.obj.userData.spot, near: 1.6 };
  playerView(); player.walkTo(...task.at);
}
function pastureSign(p) {
  const { owner } = pastureRow(p.st.animal);
  p.sign?.set(owner ? ownerName(owner) : 'For sale', owner ? p.st.place.toUpperCase() : `${RULES.pastures.kinds[p.st.animal].coins} COINS`);
}
function openPasture(p) {
  const { st } = p, row = pastureRow(st.animal), R = RULES.pastures, k = R.kinds[st.animal], me = WORLD.me;
  if (!row) return toast(`${st.name}, the ${k.name}. It is not for sale yet. Tap a ${st.animal} to say hello!`, 5000);
  const title = `${st.name}   ·   ${me.coins} coins`, makes = `One ${GOODS[k.good][0]} every ${waitText(k.everyMs)}, also while you are away. Up to ${k.most} wait here. The tavern pays ${k.pay} coins for each.`;
  if (row.owner === WORLD.id) {
    const n = goodsWaiting(row), have = me.goods[k.good] || 0;
    return showSheet(title, [
      sheetRow(k.good, n ? `${goodText(st.animal, n)} ready` : 'Nothing ready yet', `${n < k.most ? `The next one comes in ${waitText(row.madeAt + (n + 1) * k.everyMs - Date.now())}.` : 'No room for more until you collect.'}${have ? ` In your basket: ${goodText(st.animal, have)}, worth ${have * k.pay} coins at the tavern.` : ''}`, sheetButton('Collect', () => { closeShop(); takeGoods(p); }, !n)),
      sheetRow(st.model, `Give up the ${k.name}`, `You get ${pastureRefund(st.animal)} coins back. The animals stay here.${n ? ' What waits here is lost.' : ''}`, sheetButton('Give up', (e) => {
        if (e.textContent === 'Give up') { e.textContent = 'Yes, give it up'; return; }
        gardenDo(e, () => WORLD.leavePasture(), () => { closeShop(); toast(`The ${k.name} is for sale again. +${pastureRefund(st.animal)} coins.`); });
      })),
    ]);
  }
  if (!pastureFree(row)) return showSheet(title, [sheetRow(st.model, `${ownerName(row.owner)} owns the ${k.name}`, `If the owner stays away for ${R.awayDays} days, somebody else can take over.`)]);
  const one = WORLD.farm || WORLD.pasture, small = homeLevel() < R.home;
  const short = one ? 'One farm each' : small ? `Needs a level ${R.home} home` : me.coins < k.coins ? `Need ${k.coins - me.coins} more` : WORLD.village.wood < k.wood ? `Needs ${k.wood - WORLD.village.wood} more wood` : '';
  showSheet(title, [
    sheetRow(st.model, `Buy the ${k.name}`, `${k.coins} coins and ${k.wood} village wood${small ? `, once your home has level ${R.home}` : ''}. ${one ? oneFarm() : `${row.owner ? `${ownerName(row.owner)} has been away for a long time, so it is free. ` : ''}Everyone can have one farm only.`}`, sheetButton(short || `Buy · ${k.coins} coins`, (e) => gardenDo(e, () => WORLD.buyPasture(st.animal), () => {
      p.shop.kick(); act(player, 'cheer', 1.2); WORLD.sendAct('cheer');
      toast(`The ${k.name} is yours! The first ${GOODS[k.good][0]} is ready in ${waitText(k.everyMs)}.`, 7000); openPasture(p);
    }), !!short)),
    sheetRow(k.good, GOODS[k.good][2], makes),
  ]);
}
function takeGoods(p) {
  WORLD.sendAct('plant');                                                  // friends see you bend down
  act(player, 'bow', 0.8, async () => {
    let got;
    try { got = await WORLD.collectGoods(); } catch (e) { return toast(e.message); }
    const { good, pay } = RULES.pastures.kinds[p.st.animal], have = WORLD.me.goods[good] || 0;
    p.shop.kick(); refreshHud();
    toast(got ? `You collected ${manyOf(good, got)}. Your basket holds ${have}, worth ${have * pay} coins at the tavern.` : 'Nothing is ready yet.', 5000);
  });
}
function pastureNews(row, old) {
  const p = pastures.find(o => o.st.animal === row.id);
  if (p && row.owner !== old.owner) pastureSign(p);
  refreshHud();
}

// ---------------------------------------------------------------- Daily orders: three a day on the board at the square, the same for everyone
// The lists and coins are in RULES.orders (site/net.js); WORLD.orders is null on a database without them, then the board stays empty.
const plain = (n, one, many) => `${n} ${n === 1 ? one : many}`;
function itemText(item, n) {
  const [kind, what] = item.split('_');
  if (kind === 'fish') return `${n} ${what || 'fish'}`;
  if (kind === 'log') return `${n === 1 ? (/^[ao]/.test(what) ? 'an' : 'a') : n} ${what} log${n === 1 ? '' : 's'}`;
  if (item === 'egg') return eggText(n);
  const many = CROPS[item].name.toLowerCase();
  return `${n} ${n > 1 ? many : { cabbage: 'copper cabbage', strawberry: 'strawberry', burger: 'burger' }[item] ?? many.replace(/(o)es$|s$/, '$1')}`;
}
const hoursText = (ms) => (ms < 3600000 ? waitText(ms) : `${Math.round(ms / 3600000)} hour${ms < 5400000 ? '' : 's'}`);
const needText = ([a, n, b, m]) => itemText(a, n) + (b ? ` or ${itemText(b, m)}` : '');
const readyOrder = (log = false) => WORLD.orders?.list.find(o => canFill(WORLD.me, o) && (!log || o.needs.some(([item]) => item.startsWith('log_'))));
function visitBoard(slot = null) {
  if (!orderBoard) return;
  task = { kind: 'orders', slot, at: orderBoard.obj.userData.spot, near: 1.2 };
  playerView();
  player.walkTo(...task.at);
}
function openOrders() {
  const orders = WORLD.orders, me = WORLD.me;
  if (!orders) return toast('The order board is still empty. The first orders come soon.');
  const rows = orders.list.map(o => {
    const missing = o.needs.filter(line => !lineFrom(me, line)), ready = canFill(me, o);
    const have = ([a, n, b, m]) => { const [x, y] = [countItem(me, a), b ? countItem(me, b) : 0]; return b && y / m > x / n ? `${y} of ${itemText(b, m)}` : `${x} of ${itemText(a, n).replace(/^an? /, '1 ')}`; };
    const row = sheetRow(null, `${o.who} · ${o.pay} coins`, `“${o.says}” Wants ${listed(o.needs.map(needText))}.`,
      ...(o.done ? [] : [sheetButton(ready ? 'Hand in' : 'Not yet', () => { closeShop(); visitBoard(o.slot); }, !ready)]));
    const state = document.createElement('small'), note = document.createElement('canvas');
    state.style.cssText = `display:block;margin-top:3px;font-weight:700;color:${o.done || ready ? '#2f6b47' : '#a0522d'}`;
    state.textContent = o.done ? 'Done for today' : ready ? 'You have everything' : `You have ${listed(missing.map(have))}`;
    row.children[0].append(state);
    note.style.cssText = 'width:62px;height:84px;border-radius:6px;box-shadow:0 1px 4px #0003'; note.setAttribute('aria-hidden', 'true');
    drawNote(note, o); row.prepend(note);
    return row;
  });
  rows.push(sheetRow(null, `New orders in ${hoursText(orders.left)}`, 'The same for everyone on the island. The tavern does not buy what an open order needs, so it stays in your bag. An order you skip costs nothing.'));
  if (WORLD.trial) rows.push(sheetRow(null, 'Only in this preview', 'See what the board asks for on other days.', sheetButton('Next day', () => { me.orders.skew += 24 * 60 * 60 * 1000; WORLD.fillPockets(); refreshHud(); openOrders(); })));
  showSheet(`Orders of the day   ·   ${me.coins} coins`, rows);
}
let handing = false;
async function handIn(slot) {
  const o = WORLD.orders?.list[slot], log = WORLD.me.carrying;
  if (!o || handing) return;
  handing = true;
  try { await WORLD.fillOrder(slot); } catch (e) { toast(e.message); return openOrders(); } finally { handing = false; refreshHud(); }
  if (log && !WORLD.me.carrying) setCarrying(player, false);
  orderBoard.ring(); act(player, 'cheer', 1.2); WORLD.sendAct('cheer');
  const left = WORLD.orders.list.filter(q => !q.done).length;
  toast(`${o.who} says thank you! +${o.pay} coins. ${left ? `${plain(left, 'order', 'orders')} left today.` : 'That was the last one for today, well done!'}`, 5000);
}
let told = '', shownOrders = '', orderTick = 0;
function orderNews() {                      // the notes on the board, and a word when you have everything for an order
  const orders = WORLD.orders;
  if (!orders || !player) return;
  const state = orders.day + ':' + orders.list.map(o => +o.done);
  if (state !== shownOrders) { shownOrders = state; orderBoard?.set(orders); }
  const o = readyOrder(), key = o ? `${orders.day} ${o.slot}` : '';
  if (key === told) return;
  told = key;
  const tell = () => {                      // it waits until the notice before it is gone, so it never hides what a sale just said
    if (told !== key || player.asleep || !canFill(WORLD.me, WORLD.orders.list[o.slot]) || !$('shopSheet').hidden) return;
    if ($('toast').classList.contains('on')) return setTimeout(tell, 600);
    toast(`You have everything for ${o.who.replace(/^The/, 'the')}! ${o.pay} coins wait at the order board.`, 5000);
  };
  if (o) setTimeout(tell, 2600);
}

// ---------------------------------------------------------------- stamina: drinks, sleep, tired feet
// The numbers are in RULES.stamina and RULES.drinks (site/net.js); WORLD.stamina is null on a database without stamina, then all of this stays quiet.
const drinksOnSale = () => Object.entries(RULES.drinks).filter(([id, d]) => id === 'cider' || (d.menu ? WORLD.menu >= d.menu : id === 'soup' ? WORLD.me?.craveNext != null : WORLD.stamina != null));     // what this database knows
const howToRest = () => (WORLD.sleepLevel() ? 'Sleep at home, or get a drink at the tavern.' : 'Get a drink at the tavern, or sit down for a while (Actions).');
const tooTired = (what = 'chop') => `You are too tired to ${what}. ${howToRest()}`;
const fancied = (id) => (WORLD.craving === id ? 'This is what you fancy! ' : '');
function drinkRows(list, kick) {
  const me = WORLD.me;
  return list.map(([id, d]) => [id, sheetRow(null, d.name, `${fancied(id)}${d.what}.${WORLD.stamina == null ? '' : ` Gives ${d.gives} stamina.`}`,
    buyButton(d.food ? 'Eat' : 'Drink', d.price, me.coins, (e) => gardenDo(e, async () => {
      await tellPlace();
      e.want = WORLD.craving;
      if (await WORLD.drink(id) == null) throw new Error('That didn\'t go through. Try again.');
    }, () => {
      closeShop(); cheers(id, e.want); kick();
    })))]);
}
const fanciedFirst = (rows) => rows.sort(([a], [b]) => (b === WORLD.craving) - (a === WORLD.craving)).map(([, row]) => row);
function openBar() {
  const rows = drinkRows(drinksOnSale(), () => tavern?.kick())          // the kettle stirs faster
    .concat(omeletteRow().map(row => ['omelette', row]), keptRow().map(row => ['kept', row]));
  showSheet(`Kettle & Keg   ·   ${WORLD.me.coins} coins`, [...treatRows(), ...fanciedFirst(rows)]);
}
function keptRow() {                       // what the kitchen left in your bag because an order needs it
  const { kept } = WORLD.goods(), worth = goodsWorth(kept);
  if (!worth) return [];
  const what = [...Object.entries(kept.basket), ...[...new Set(kept.fish.map(f => 'fish_' + f.name))].map(k => [k, countItem(kept, k)]), ...(kept.eggs ? [['egg', kept.eggs]] : [])];
  return [sheetRow(null, 'Kept for today\'s orders', `${listed(what.map(([item, n]) => itemText(item, n)))}. The orders pay more than the kitchen.`,
    sheetButton('See the orders', openOrders), sheetButton(`Sell anyway · ${worth} coins`, () => { closeShop(); sellGoods(true); }))];
}
function omeletteRow() {                    // only while the kitchen has eggs from the farm
  const d = RULES.omelette, me = WORLD.me, left = WORLD.kitchen;
  if (!WORLD.farms) return [];
  if (!left) return [sheetRow('omelette', d.name, WORLD.farms.some(f => f.owner) ? 'Sold out. The kitchen waits for eggs from the farm.' : 'The island has no farmer, so there are no eggs. You could be one!', sheetButton('See the farm', () => { closeShop(); visitFarm(); }))];
  return [sheetRow('omelette', `${d.name} · ${left} left`, `${fancied('omelette')}${d.what}.${WORLD.stamina == null ? '' : ' Gives you all your stamina back.'}${otherFarmers().length ? ` ${RULES.farm.share} coins go to the farmer.` : ''}`,
    buyButton('Eat', d.price, me.coins, (e) => gardenDo(e, async () => {
      await tellPlace();
      e.want = WORLD.craving;
      if (await WORLD.eatOmelette() == null) throw new Error('Someone ate the last one.');
    }, () => {
      closeShop(); tavern?.kick(); act(player, 'drink', 3.2); WORLD.sendAct('drink');
      toast(`Delicious! -${d.price} coins.${WORLD.stamina == null ? '' : ` Stamina ${Math.floor(WORLD.stamina)}.`}${afterMeal(e.want)}`, e.want ? 6000 : 3200);
    })))];
}
function getTipsy(w, id) {                  // w: whoever drank it, you or a friend
  const T = RULES.tipsy;
  if (w && Object.hasOwn(RULES.drinks, id) && RULES.drinks[id].strong) w.tipsy = Math.min(T.most, (w.tipsy || 0) + T.lasts);
}
function cheers(id, want) {
  getTipsy(player, id);
  act(player, 'drink', 3.2, null, id);
  WORLD.sendAct('drink', { what: id });
  toast(`${RULES.drinks[id].food ? 'Mmh!' : 'Cheers!'} -${RULES.drinks[id].price} coins.${WORLD.stamina == null ? '' : ` Stamina ${Math.floor(WORLD.stamina)}.`}${RULES.drinks[id].strong ? ' Oh, the ground sways a little.' : ''}${afterMeal(want)}`, want ? 6000 : 3200);
}

// ---------------------------------------------------------------- cravings: a wish over the head, hearts once it is met (drawn by site/cravings.js)
// Rules: RULES.craving and the cravings part of both worlds in site/net.js. Friends get `craves` and `happy` with every position.
const wishes = createCravings({ scene });
const guests = [];                          // the innkeeper, when everybody else has left
WORLD.company = () => [...peers.values()].filter(Boolean).map(w => ({ id: w.netId, name: w.name || 'a friend', d: Math.hypot(w.x - player.x, w.y - player.y) }));
const tellPlace = () => (WORLD.craving === 'company' ? WORLD.savePos(player.x, player.y) : null);     // the database looks who sits with you
const dishOf = (id) => (id === 'omelette' ? RULES.omelette : RULES.drinks[id]);
function treatRows(sold = () => true, kick = () => tavern?.kick()) {     // friends who fancy something that is sold here
  if (WORLD.me.craveNext == null) return [];
  return [...peers.values()].filter(w => w?.craves && w.craves !== 'company' && (w.craves !== 'omelette' || WORLD.kitchen) && sold(w.craves)).map(w => {
    const what = w.craves, { price } = dishOf(what), name = w.name || 'Your friend';
    return sheetRow(null, `${name} fancies ${WISHES[what]}`, `Your treat? Then you are both happy for ${RULES.craving.happy / 60} minutes.`,
      buyButton('Treat', price, WORLD.me.coins, (e) => gardenDo(e, async () => {
        if (await WORLD.treat(w.netId, what) == null) throw new Error(`${name} doesn't need it any more.`);
      }, () => {
        closeShop(); kick(); delight(); getTipsy(w, what); WORLD.sendAct('treat', { to: w.netId, what }); WORLD.deed(w.netId, 'treat');
        toast(`You treat ${name} to ${WISHES[what]}. You are both happy!`, 5000);
      })));
  });
}
function delight() { act(player, 'cheer', 1.6); refreshHud(); }
// what to say after a meal. want: what you fancied before it
function afterMeal(want) {
  if (!want || WORLD.me.craveNext == null) return '';
  if (WORLD.craving) return want === 'company' ? ' Now if only somebody came to eat with you.' : ` You still fancy ${WISHES[want]}.`;
  if (!WORLD.happy) return '';
  WORLD.sendAct('feast');                   // whoever sits with you is happy too
  const long = `You are happy for ${RULES.craving.happy / 60} minutes!`, near = WORLD.company().filter(p => p.d <= RULES.craving.near).map(p => p.name);
  if (want !== 'company') return ` Just what you fancied. ${long}`;
  if (near.length) return ` Good company: ${listed(near)}. ${long}`;
  innkeeper().catch(e => console.warn('No innkeeper', e));
  return ` Everybody left, so the innkeeper joins you. ${long}`;
}
async function innkeeper() {
  const w = new Walker(await villager(5), ...freeSpot(player.x + 1.3, player.y));
  addTag(w, 'Innkeeper'); w.yaw = Math.atan2(player.x - w.x, -(player.y - w.y));
  w.until = performance.now() + 15000; guests.push(w);
  act(w, 'drink', 5, () => act(w, 'wave', 2.2));
}
let feeling = false;
async function askCraving() {               // something is due, or a friend did something nice
  if (feeling) return;
  feeling = true;
  const had = WORLD.craving, was = WORLD.me.happyUntil;
  try { await WORLD.crave(); } catch { WORLD.me.craveNext = Date.now() + 60000; } finally { feeling = false; }
  const now = WORLD.craving;
  if (now && now !== had) toast(now === 'company' ? 'You would love to eat with somebody. Meet a friend at the tavern.' : `${had ? 'The omelettes are gone. Now you' : 'You'} fancy ${WISHES[now]}. The tavern has it.`, 6000);
  return WORLD.happy && WORLD.me.happyUntil > was + 1500;                   // true: you just became happy
}
function cravingTick(dt) {
  if (WORLD.craveDue) askCraving();
  player.craves = WORLD.craving; player.happy = WORLD.happy;
  for (let i = guests.length - 1; i >= 0; i--) {
    const w = guests[i]; w.update(dt);
    if (performance.now() > w.until) { scene.remove(w.obj); scene.remove(w.blob); walkers.splice(walkers.indexOf(w), 1); guests.splice(i, 1); }
  }
  wishes.update([player, ...peers.values()].filter(Boolean), dt);
}

// ---------------------------------------------------------------- bonfire: roast marshmallows, play the guitar, sing, dance round the fire
// Looks, hand things and the song: site/bonfire.js, place: site/bonfireplan.js. Nothing is saved: friends get `fire` = [what, number] with every position
// (roast: when you started, dance: your place in the ring) and the act `marshmallow` when somebody eats one.
let bonfire = null, fireSpot = null, noteT = 0, burnTold = false;       // fireSpot: where you sat down
const FIRE_KINDS = ['roast', 'play', 'sing', 'dance', 'sit'], MMH = ['Brrr, cold!', 'Nice!', 'Perfect!', 'Mmh!', 'Crunchy!'];
const fireNotes = createNotes(scene), song = createSong();
let musicOn = localStorage.getItem('together.music') !== 'off';
addEventListener('pointerdown', () => { if (bonfire && musicOn) song.wake(); }, { capture: true });
async function buildBonfireModels() {                  // the ground is level and solid before (buildCampfire)
  if (!STUDIO) return;
  const tools = { loader, renderer, prepare: (m) => addSeeThrough(m, 'shop-see-through') };
  await loadHeld(tools);
  bonfire = await loadBonfire(tools);
  scene.add(bonfire.obj);
}
function buildCampfire() {
  BONFIRE.level = meanLevel(BONFIRE, terrainGroundAt);
  levelPlot(BONFIRE, LEVEL_REACH.bonfire);
  clearTreesFor(BONFIRE);
  for (const [x0, y0, x1, y1] of FIRE_SOLID) {
    const nx = Math.max(1, Math.round((x1 - x0) / 0.5)), ny = Math.max(1, Math.round((y1 - y0) / 0.5));
    for (let i = 0; i <= nx; i++) for (let j = 0; j <= ny; j++) addObstacle(...siteToIsland(BONFIRE, x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny), 0.2, 'bonfire');
  }
}
const stageAt = () => siteToIsland(BONFIRE, STAGE.x, STAGE.y);
const onStage = (w) => { const [x, y] = stageAt(); return Math.hypot(w.x - x, w.y - y) < 0.5; };
const fromFire = (w) => Math.hypot(w.x - BONFIRE.x, w.y - BONFIRE.y);
const faceFire = (w) => Math.atan2(BONFIRE.x - w.x, -(BONFIRE.y - w.y));
// The stage is solid, so from on top of it no way leads anywhere: before you walk or steer off, you hop down in front of it.
function hopOffStage() {
  const [x, y] = siteToIsland(BONFIRE, STAGE.x, STAGE.y);
  if (Math.hypot(player.x - x, player.y - y) > 0.5) return;
  [player.x, player.y] = siteToIsland(BONFIRE, STAGE.x * 0.77, STAGE.y * 0.77); player.yS = null; player.place();
}
function setFire(w, fire) {
  if (w === player && !fire) fireSpot = null;
  if (w.fire && w.fire[0] !== fire?.[0]) {                             // put everything down and stand up straight
    holdProp(w, null); w.drop = 0; w.bounce = 0;
    for (const n of ['arm_L', 'arm_R', 'body', 'head', 'leg_L', 'leg_R']) if (w.parts[n]) w.parts[n].rotation.x = w.parts[n].rotation.z = 0;
    w.fire = null; w.yS = null; w.place();
  }
  w.fire = fire;
}
// a place to go to: the little stage for the first who plays or sings, a log, or close to the flames for roasting. The nearest one nobody has.
function fireSeat(kind) {
  const taken = ([x, y]) => friendsHere().some(w => Math.hypot(w.x - x, w.y - y) < 0.55);
  if ((kind === 'play' || kind === 'sing') && !taken(stageAt())) return stageAt();
  const free = (kind === 'roast' ? ROAST_SPOTS : SEATS).map(p => siteToIsland(BONFIRE, ...p)).filter(p => !taken(p));
  return free.sort((a, b) => Math.hypot(a[0] - player.x, a[1] - player.y) - Math.hypot(b[0] - player.x, b[1] - player.y))[0];
}
function goFire(kind) {
  closeShop();
  if (player.ride) return;
  if (WORLD.me.carrying) return toast('Your hands are full. Take the wood to the wood workshop first.');
  if (musicOn) song.wake();
  const stays = fireSpot && player.fire && kind !== 'dance' && (kind === 'roast') === (player.fire[0] === 'roast');
  const at = stays ? fireSpot : kind === 'dance' ? siteToIsland(BONFIRE, 0, -DANCE.r) : fireSeat(kind);
  if (!at) return toast('Every seat by the fire is taken. Come dance!');
  const start = () => {
    player.stopActing(); setCarrying(player, false);
    fireSpot = at; burnTold = false;
    const n = kind === 'roast' ? Date.now() : kind === 'dance' ? Math.atan2(player.y - BONFIRE.y, player.x - BONFIRE.x) - danceTurn() : 0;
    if (kind !== 'dance') player.yaw = faceFire(player);
    setFire(player, null); fireSpot = at; setFire(player, [kind, n]);
    if (kind === 'roast') toast('Hold it over the fire. Golden is best. Tap "Eat it" when it looks right.', 6000);
  };
  if (stays) return start();
  setFire(player, null);
  const stage = String(at) === String(stageAt());                    // the stage is solid: you walk up in front of it (the horn is behind) and hop on
  const to = stage ? siteToIsland(BONFIRE, STAGE.x * 0.77, STAGE.y * 0.77) : at;
  task = { kind: 'bonfire', at: to, near: 0.6, then: () => { if (kind !== 'dance') { [player.x, player.y] = at; player.yS = null; player.place(); } start(); } };   // you end up on the very spot
  player.walkTo(...to);
  const end = player.path.at(-1) ?? player.target;                   // the way ends on a 1 m grid: the last step goes to the very spot
  if (Math.hypot(end[0] - to[0], end[1] - to[1]) > 0.1) player.path.push(to);
}
function eatMarshmallow() {
  const done = ROAST.indexOf(roastOf((Date.now() - player.fire[1]) / 1000));
  setFire(player, ['sit', 0]); holdProp(player, null);
  fireSpot = [player.x, player.y];
  act(player, 'munch', 1.6);
  WORLD.sendAct('marshmallow', { done });
  toast(ROAST[done].says, 4500);
}
function openBonfire() {
  const row = (title, text, label, run) => sheetRow(null, title, text, sheetButton(label, run));
  showSheet('The bonfire', [
    row('Roast a marshmallow', 'Hold it over the flames. Not too long!', 'Roast', () => goFire('roast')),
    row('Play the guitar', 'Sit on a log and play. Everyone near hears you.', 'Play', () => goFire('play')),
    row('Sing along', 'Sit down and join the song.', 'Sing', () => goFire('sing')),
    row('Dance round the fire', 'Join the ring. Tap the ground to stop.', 'Dance', () => goFire('dance')),
    row('Sit by the fire', 'Just warm your toes.', 'Sit down', () => goFire('sit')),
    row('Music', musicOn ? 'You hear the guitar and the singing.' : 'The music is off on your screen.', musicOn ? 'Turn off' : 'Turn on', () => {
      musicOn = !musicOn; localStorage.setItem('together.music', musicOn ? 'on' : 'off'); if (musicOn) song.wake(); openBonfire();
    }),
  ]);
}
// the next thing to do, for the pill beside the coins
function bonfireAction() {
  if (!bonfire || !player) return null;
  if (player.fire) {
    if (player.fire[0] === 'roast') return { text: 'Eat it', run: eatMarshmallow };
    if (player.fire[0] === 'sit') return { text: 'Join in', run: openBonfire };
    return { text: 'Stop', run: () => { setFire(player, ['sit', 0]); fireSpot = [player.x, player.y]; } };
  }
  if (task || player.target || WORLD.me.carrying || fromFire(player) > 7) return null;
  return { text: 'Join the bonfire', run: openBonfire };
}
// ---- the dance: the ring turns with the clock, the same for everyone
const danceTurn = (now = Date.now()) => now / 1000 * 0.55 % (Math.PI * 2);
const DANCE_BEAT = () => Date.now() / 1000 * Math.PI * 2 * (92 / 60);       // in time with the song
function fireTickOne(w, dt) {
  const [kind] = w.fire;
  if (kind === 'roast') { const stick = holdProp(w, 'stick'); if (stick) { stick.position.set(-0.24, 0.88, 0.24); stick.rotation.x = 0.16; roastLook(stick, (Date.now() - w.fire[1]) / 1000); } }
  else holdProp(w, kind === 'play' ? 'guitar' : null);
}
function bonfireTick(dt) {
  bonfire.update(dt, performance.now() / 1000, lampLevel());
  fireNotes.update(dt);
  if (player?.fire) {
    // you walked off, sat or waved: the fire game is over
    const off = player.asleep || player.ride || (player.acting && player.acting.kind !== 'munch') || (player.fire[0] !== 'dance' && (task || player.target || Math.hypot(player.x - fireSpot[0], player.y - fireSpot[1]) > 0.8));
    if (off) setFire(player, null);
    else if (player.fire[0] === 'roast' && !burnTold && (Date.now() - player.fire[1]) / 1000 > BURNS) { burnTold = true; toast('Oh! Your marshmallow is on fire!'); }
  }
  const all = [player, ...peers.values()].filter(w => w?.fire);
  for (const w of all) fireTickOne(w, dt);
  if ((noteT += dt) > 0.55) {
    noteT = 0;
    for (const w of all) if (w.fire[0] === 'play' || w.fire[0] === 'sing') fireNotes.add(w.x, w.obj.position.y + 2.1, -w.y);
  }
  const loud = (kind) => (!musicOn || !player ? 0 : Math.max(0, ...all.filter(w => w.fire[0] === kind).map(w => THREE.MathUtils.clamp((20 - Math.hypot(w.x - player.x, w.y - player.y)) / 13, 0, 1))));
  song.set(loud('play'), loud('sing'));
}

// ---------------------------------------------------------------- farmers market: stalls with what the farms make, the kissing booth, the photo booth, the Ferris wheel
// Places: site/marketplan.js, models and the wheel's turning: site/market.js. Prices: RULES.market in site/net.js. Friends get `ride` with every position, acts `kiss`, `photo` and `sold`.
let market = null, ride = null, shot = null, lastKiss = 0;     // ride: your round on the wheel, shot: the photo countdown
async function buildFarmersMarket() {
  if (!STUDIO) return;                                                    // levelled in levelFarPlaces
  const paving = await layPaving({ cells: MARKET_CELLS, gates: MARKET_GATES, at: MARKET, ground: terrainGroundAt, tools: { loader, renderer, prepare: () => {} } });
  scene.add(paving.obj);
  pavedTiles.push(...paving.tiles);
  stonesAt = pavingHeights(pavedTiles);
  clearFlowers((x, y) => { const [u, v] = islandToSite(MARKET, x, y), [x0, y0, x1, y1] = MARKET.fp; return u > x0 && u < x1 && v > y0 && v < y1; });
  market = await buildMarket({ level: MARKET.level, load: (model) => loadShop(model, homeTools) });
  scene.add(market.obj);
  for (const t of THINGS) {
    const st = thingSite(t);
    for (const [x0, y0, x1, y1] of t.solid) {
      if (!(x1 - x0) && !(y1 - y0) && !x0 && !y0) continue;                // a point in the middle: nothing to bump into
      const nx = Math.max(1, Math.round((x1 - x0) / 0.7)), ny = Math.max(1, Math.round((y1 - y0) / 0.7));
      for (let i = 0; i <= nx; i++) for (let j = 0; j <= ny; j++) addObstacle(...siteToIsland(st, x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny), 0.42, 'market');
    }
  }
}
const standsAt = (w, t, p, r = 0.55) => { if (!w || w.ride) return false; const [x, y] = thingToIsland(t, ...p); return Math.hypot(w.x - x, w.y - y) < r; };
const friendsHere = () => [...peers.values()].filter(Boolean);
const freeOf = (t) => t.stands.findIndex(s => !friendsHere().some(w => standsAt(w, t, s)));
const inBooth = (w) => PHOTO.stands.some(s => standsAt(w, PHOTO, s));
const kissSide = (w) => KISS.stands.findIndex(s => standsAt(w, KISS, s));
function walkOnMarket(t, spot, look, then, shared = false) {      // shared: others may stand on that spot, close by is enough
  task = { kind: 'market', at: thingToIsland(t, ...spot), near: 0.4, shared, look: thingToIsland(t, ...look), then };
  player.walkTo(...task.at);
  const end = player.path.at(-1) ?? player.target;                    // the way ends on a 1 m grid: the last step goes to the very spot
  if (Math.hypot(end[0] - task.at[0], end[1] - task.at[1]) > 0.1) player.path.push(task.at);
}
const GOOD_OF = { hen: 'egg', cow: 'milk', pig: 'truffle', goat: 'wool' };
function goMarket(part) {
  if (ride) return;
  if (part.kind === 'stall') { const t = STALLS.find(o => o.id === part.id); walkOnMarket(t, t.stand, [0, 0], () => openStall(GOOD_OF[t.id]), true); }
  if (part.kind === 'kiss') {
    const i = freeOf(KISS);
    if (i < 0) return toast('Two are in the kissing booth already.');
    walkOnMarket(KISS, KISS.stands[i], KISS.stands[1 - i], () => toast('You are in the kissing booth. When a friend steps up on the other side, you can kiss.', 5000));
  }
  if (part.kind === 'photo') {
    const i = freeOf(PHOTO);
    if (i < 0) return toast('The photo booth is full.');
    walkOnMarket(PHOTO, PHOTO.stands[i], PHOTO.lens, () => toast('Stand still and smile. When everyone is in, take the photo with the button beside your coins.', 5000));
  }
  if (part.kind === 'pot' || part.kind === 'table') walkOnMarket(part.thing, part.thing.stand, [0, 0], () => openMarketFood(part), true);
  if (part.kind === 'wheel') walkOnMarket(WHEEL, WHEEL.board, [0, 0], () => { ride = { waiting: true }; toast('Here comes a gondola.'); }, true);
}
function atMarket(tk) { return tk.then(); }
// the next thing to do, for the pill beside the coins
function marketAction() {
  if (!market || !player) return null;
  if (ride) return { text: ride.waiting ? 'Stop waiting' : 'Get off', run: endRide };
  if (task || player.target || shot) return null;
  const side = kissSide(player);
  if (side >= 0) {
    const other = friendsHere().find(w => kissSide(w) === 1 - side);
    return { text: other ? `Kiss ${other.name}` : 'Blow a kiss', run: () => kiss(other) };
  }
  if (inBooth(player)) return { text: 'Take photo', run: () => { WORLD.sendAct('photo'); countDown(); } };
  return null;
}
// ---- soup at the pot, drinks at the barrel tables: the tavern's own food, at its prices
function openMarketFood({ kind, thing }) {
  const sold = (id) => (kind === 'pot' ? !!RULES.drinks[id]?.food : RULES.drinks[id] && !RULES.drinks[id].food), kick = () => market.kick(thing);
  const rows = fanciedFirst(drinkRows(drinksOnSale().filter(([id]) => sold(id)), kick));
  if (!rows.length) return toast('The market opens soon.');
  showSheet(`${kind === 'pot' ? 'Soup pot' : 'Market table'}   ·   ${WORLD.me.coins} coins`, [...treatRows(sold, kick), ...rows]);
}
// ---- the stalls
const goodsHad = (good) => (good === 'egg' ? WORLD.me.eggs : WORLD.me.goods?.[good]) || 0;
const sellersOf = (good) => (good === 'egg' ? (WORLD.farms ?? []) : (WORLD.pastures ?? []).filter(p => KINDS_OF[good] === p.id)).filter(f => f.owner && f.owner !== WORLD.id);
const KINDS_OF = { milk: 'cow', truffle: 'pig', wool: 'goat' };
function openStall(good) {
  const k = RULES.market.goods[good], me = WORLD.me, from = sellersOf(good).map(f => WORLD.nameOf(f.owner) || f.name || 'a friend');
  showSheet(`${k.name} stall   ·   ${me.coins} coins`, [
    sheetRow(good, `${k.name} · ${k.price} coins`, `${k.what}. In your basket: ${goodsHad(good)}.${from.length ? ` Half the price goes to ${listed(from)}.` : ''}`,
      buyButton('Buy', k.price, me.coins, (e) => gardenDo(e, async () => {
        const { owner, share } = await WORLD.buyGood(good);
        if (owner && share) WORLD.sendAct('sold', { to: owner, good });
        market.kick(STALLS.find(t => GOOD_OF[t.id] === good));               // the machine on its roof gets going
      }, () => { act(player, 'cheer', 0.8); WORLD.sendAct('cheer'); openStall(good); }))),
  ]);
}
// ---- the kissing booth: only two who both stepped up can kiss
function showKiss(a, b) {
  for (const w of [a, b]) { if (!w) continue; act(w, 'bow', 1.4); w.loved = performance.now() + 6000; }
}
function kiss(other) {
  if (performance.now() - lastKiss < 3000) return;
  lastKiss = performance.now();
  showKiss(player, other);
  WORLD.sendAct('kiss', { to: other?.netId ?? null });
}
// ---- the photo booth: everyone's own screen takes the same picture
function countDown(who = null) {
  if (shot) return;
  shot = { at: performance.now() + 3000, said: 0 };
  closeShop();
  if (who) toast(`${who} takes a photo. Smile!`, 1500);
}
function takePhoto() {
  const view = new THREE.PerspectiveCamera(40, camera.aspect, 0.3, 900);
  const at = ([x, y, up]) => { const [ix, iy] = thingToIsland(PHOTO, x, y); return new THREE.Vector3(ix, MARKET.level + up, -iy); };
  const eye = at(PHOTO.lens), look = at(PHOTO.aim), across = 6.5;
  view.fov = THREE.MathUtils.radToDeg(2 * Math.atan(across / 2 / eye.distanceTo(look) / Math.min(camera.aspect, 4 / 3)));     // the whole booth fits across
  view.position.copy(eye); view.lookAt(look); view.updateProjectionMatrix();
  const see = [SEE_U.uRadius.value, SEE_U.uNear.value];
  const tags = [player, ...friendsHere()].map(w => w.tag).filter(t => t?.visible);
  SEE_U.uRadius.value = SEE_U.uNear.value = 0; market.camera.visible = false;       // the picture is taken from where the camera stands, without names over the faces
  tags.forEach(t => { t.visible = false; });
  renderer.render(scene, view);
  market.camera.visible = true; tags.forEach(t => { t.visible = true; });
  const src = renderer.domElement, w = Math.min(src.width, src.height * 4 / 3), h = w * 3 / 4;       // the middle of it, 4 to 3
  const c = document.createElement('canvas'), g = c.getContext('2d'), edge = 24;
  c.width = 960; c.height = 720 + 72;
  g.fillStyle = '#f6efe2'; g.fillRect(0, 0, c.width, c.height);
  g.drawImage(src, (src.width - w) / 2, (src.height - h) / 2, w, h, edge, edge, 960 - 2 * edge, 720 - edge);
  g.fillStyle = '#4a3527'; g.font = '600 34px Bitter, serif'; g.textAlign = 'center';
  g.fillText(`Farmers market · ${new Date().toLocaleDateString(undefined, { day: 'numeric', month: 'long', year: 'numeric' })}`, c.width / 2, c.height - 30);
  [SEE_U.uRadius.value, SEE_U.uNear.value] = see;
  return c;
}
function showPhoto(canvas) {
  const url = canvas.toDataURL('image/jpeg', 0.92), li = document.createElement('li'), img = document.createElement('img');
  img.src = url; img.alt = 'Your photo from the farmers market'; img.id = 'photo'; img.style.cssText = 'width:100%;display:block';
  li.append(img);
  showSheet('Your photo', [li, sheetRow(null, 'Keep it', 'It is not saved anywhere else.', sheetButton('Save', async () => {
    const file = new File([await (await fetch(url)).blob()], 'together-market.jpg', { type: 'image/jpeg' });
    if (navigator.canShare?.({ files: [file] })) { try { await navigator.share({ files: [file] }); } catch { /* closed */ } return; }
    Object.assign(document.createElement('a'), { href: url, download: file.name }).click();
  }))]);
}
// ---- the Ferris wheel: one round, then you step off
function setRide(w, on) {
  if (!on && w.ride) { w.ride = null; w.yS = null; w.stopActing(); for (const n of ['leg_L', 'leg_R']) if (w.parts[n]) w.parts[n].rotation.x = 0; w.place(); }
  else if (on) w.ride = on;
}
function endRide() {
  if (!ride) return;
  ride = null; setRide(player, null);
  playerView();
}
function marketTick(dt) {
  market.update(Date.now(), dt, player);
  // somebody stands where you are going: you stop beside them
  if (task?.shared && Math.hypot(player.x - task.at[0], player.y - task.at[1]) < 1.3 && friendsHere().some(w => !w.ride && Math.hypot(w.x - task.at[0], w.y - task.at[1]) < 0.7)) { player.target = null; player.path = []; }
  if (ride?.waiting) {
    if (task || player.target) ride = null;                       // you walked off
    else {
      const g = gondolaAtStep();
      if (g >= 0) {
        const taken = friendsHere().filter(w => w.ride?.[0] === g).map(w => w.ride[1]), seat = [0, 1].find(s => !taken.includes(s));
        if (seat != null) {
          player.stopActing(); player.path = []; player.ride = [g, seat]; ride = { gondola: g, since: performance.now(), last: turnOf(g) };
          player.ridePose(); playerView(); zoomBy(1.8);
        }
      }
    }
  } else if (ride && player.target) endRide();                    // a tap somewhere else: you get off
  else if (ride) {
    // two who boarded in the same moment took the same seat: whoever has the higher id moves over, or waits for the next gondola
    const [g, seat] = player.ride, there = friendsHere().filter(w => w.ride?.[0] === g);
    if (there.some(w => w.ride[1] === seat && w.netId < WORLD.id)) {
      const free = [0, 1].find(k => !there.some(w => w.ride[1] === k));
      if (free == null) { setRide(player, null); ride = { waiting: true }; playerView(); return; }
      player.ride = [g, free];
    }
    const t = turnOf(ride.gondola), round = performance.now() - ride.since > TURN.ms / 2 && (t < ride.last || t > 0.99);       // back at the step
    ride.last = t;
    if (round) { endRide(); toast('What a view! Tap the wheel to go again.'); }
  }
  if (shot) {
    const left = Math.ceil((shot.at - performance.now()) / 1000);
    if (left > 0 && left !== shot.said) { shot.said = left; toast(`${left}…`, 900); }
    if (left <= 0) { shot = null; if (inBooth(player)) { act(player, 'cheer', 1.2); showPhoto(takePhoto()); } }
  }
}
// ?demo=bonfire: stand at the fire with two made-up friends who play and dance, nothing is saved. ?demo=bonfiretest: roast, play, sing, dance; logs what happened.
async function bonfireTest(test) {
  const wait = (ms) => new Promise(r => setTimeout(r, ms)), log = {};
  const stand = (p) => { const [x, y] = siteToIsland(BONFIRE, ...p); Object.assign(player, { x, y, yS: null, path: [], target: null }); player.place(); };
  const friend = async (id, name, look, p, fire) => {
    const [x, y] = siteToIsland(BONFIRE, ...p);
    addPeer({ id, name, look, x, y }); for (let t = 0; t < 200 && !peers.get(id); t++) await wait(50);
    const w = peers.get(id); WORLD.emit('peer', { id, x, y, yaw: faceFire(w), fire }); return w;
  };
  stand([0, -6]); player.yaw = faceFire(player); playerView();
  const ada = await friend('!ada', 'Ada', 3, [STAGE.x, STAGE.y], ['play', 0]);
  const bo = await friend('!bo', 'Bo', 4, [DANCE.r, 0], ['dance', 0]);
  if (!test) return toast('The bonfire. Tap the fire to join in. Nothing is saved.', 8000);
  const until = async (ok) => { for (let i = 0; i < 1200 && !ok(); i++) await run(0.1); return ok(); };
  await run(0.5);
  log.pill = nextAction()?.text;
  const where = [bo.x, bo.y];
  await wait(1500); await run(1);                              // the ring turns with the clock
  log.friends = { guitar: !!ada.fireProps?.guitar?.visible, moved: Math.hypot(bo.x - where[0], bo.y - where[1]) > 1, ring: Math.abs(fromFire(bo) - DANCE.r) < 0.2, notes: fireNotes.count() > 0 };
  goFire('roast'); log.roasting = await until(() => player.fire?.[0] === 'roast');
  await run(0.3);
  const stick = player.fireProps.stick, tip = stick.localToWorld(stick.userData.tip.clone());
  log.tip = +Math.hypot(tip.x - BONFIRE.x, -tip.z - BONFIRE.y).toFixed(1);
  player.fire[1] -= 10000; await run(0.3); log.eatPill = nextAction()?.text; nextAction().run(); log.ate = $('toast').textContent;
  await run(2);
  goFire('play'); log.playing = await until(() => player.fire?.[0] === 'play'); await run(0.3);
  log.guitar = !!player.fireProps.guitar?.visible && !stick.visible;
  goFire('sing'); log.singing = await until(() => player.fire?.[0] === 'sing');
  goFire('dance'); log.dancing = await until(() => player.fire?.[0] === 'dance'); await run(3);
  log.ring = Math.abs(fromFire(player) - DANCE.r) < 0.2;
  const [x, y] = siteToIsland(BONFIRE, 0, -6); player.walkTo(x, y); await run(4);
  log.left = !player.fire && !player.drop;
  WORLD.emit('peer', { id: '!ada', x: BONFIRE.x + 12, y: BONFIRE.y, yaw: 0, fire: null }); await run(5);
  goFire('play'); await until(() => player.fire?.[0] === 'play'); await run(0.3);
  log.stage = onStage(player) && Math.round((player.obj.position.y - groundY(player.x, player.y)) * 10) / 10;
  goFire('dance'); log.danceDown = await until(() => player.fire?.[0] === 'dance' && !onStage(player));   // the stage is solid: you must get off it again
  goFire('sing'); await until(() => player.fire?.[0] === 'sing'); await run(0.3);
  player.walkTo(x, y); await run(6); log.walkOff = Math.hypot(player.x - x, player.y - y) < 0.7;
  console.log('BONFIRE ' + JSON.stringify(log));
}
// ?demo=market: stand at the market with full pockets and a made-up friend, nothing is saved. ?demo=markettest: buy, kiss, take the photo and ride; logs what happened.
async function marketTest(test) {
  const wait = (ms) => new Promise(r => setTimeout(r, ms)), log = {};
  if (test) TURN.ms /= 4;                                     // a quicker round for the test
  const stand = (p) => { const [x, y] = siteToIsland(MARKET, ...p); Object.assign(player, { x, y, yS: null, path: [], target: null }); player.place(); };
  const friend = async (id, name, look, x, y) => { addPeer({ id, name, look, x, y }); for (let t = 0; t < 200 && !peers.get(id); t++) await wait(50); WORLD.emit('peer', { id, x, y, yaw: 0 }); return peers.get(id); };
  WORLD.me.coins = 100; refreshHud();
  stand([0, -12]); player.yaw = Math.atan2(MARKET.x - player.x, -(MARKET.y - player.y)); playerView();
  if (!test) return toast('The farmers market. Tap a stall, the booths or the wheel. Nothing is saved.', 8000);
  const until = async (ok) => { for (let i = 0; i < 2400 && !ok(); i++) await run(0.1); return ok(); };
  const go = async (part) => { goMarket(part); return until(() => !task && !player.target); };
  log.reach = [];
  for (const t of STALLS) {
    await go({ kind: 'stall', id: t.id });
    log.reach.push(standsAt(player, t, t.stand, 1.2));
    $('shopList').querySelector('button').click(); await wait(80); await run(0.2);
    closeShop();
  }
  log.bought = { coins: WORLD.me.coins, eggs: WORLD.me.eggs, goods: WORLD.me.goods };
  log.food = [];
  for (const thing of THINGS.filter(t => /spit|table/.test(t.model))) {
    const kind = thing.model === 'market_spit' ? 'pot' : 'table', coins = WORLD.me.coins;
    await go({ kind, thing });
    const near = standsAt(player, thing, thing.stand, 1.2), rows = $('shopList').children.length;
    $('shopList').querySelector('button').click(); await wait(80); await run(0.2);
    log.food.push({ kind, near, rows, paid: coins - WORLD.me.coins });
    closeShop(); player.stopActing();
  }
  const pal = await friend('pal', 'Pal', 2, ...thingToIsland(KISS, ...KISS.stands[0]));
  await go({ kind: 'kiss' }); log.kissPill = nextAction()?.text; nextAction().run(); await run(0.5);
  log.hearts = [!!wishes.of(player)?.joy, !!wishes.of(pal)?.joy];
  WORLD.emit('peer', { id: 'pal', ...Object.fromEntries(['x', 'y'].map((k, i) => [k, thingToIsland(PHOTO, ...PHOTO.stands[0])[i]])), yaw: 0 });
  await run(8);
  await go({ kind: 'photo' }); log.photoPill = nextAction()?.text; nextAction().run(); await wait(3200); await run(0.2);
  log.photo = !!$('photo') && $('photo').src.length > 5000; closeShop();
  goMarket({ kind: 'wheel' }); log.boarded = await until(() => !!player.ride);
  log.high = 0;
  const floor = player.obj.position.y;
  for (let i = 0; i < 8; i++) { await wait(TURN.ms / 10); await run(0.1); log.high = Math.max(log.high, Math.round(player.obj.position.y - floor)); }
  await wait(TURN.ms / 4); await run(0.3); log.off = !player.ride && Math.abs(player.obj.position.y - floor) < 1.5;
  // friends on the wheel: they sit where they say, and two who took the same seat sort it out
  const sits = (w) => w.obj.position.distanceTo(market.seatAt(...w.ride)) < 0.05;
  const board = () => thingToIsland(WHEEL, ...WHEEL.board);
  await friend('!ada', 'Ada', 3, ...board()); await friend('!bo', 'Bo', 4, ...board());
  const says = (id, ride) => { const [x, y] = board(); WORLD.emit('peer', { id, x, y, yaw: 0, ride }); };
  stand([0, -12]); goMarket({ kind: 'wheel' }); await until(() => !!player.ride);
  const [g, mine] = player.ride;
  says('!ada', [g, mine]); await run(0.1);
  const ada = peers.get('!ada');
  log.together = { moved: player.ride?.[1] !== mine, seen: !!player.ride && sits(ada) && sits(player), apart: +ada.obj.position.distanceTo(player.obj.position).toFixed(1) };
  says('!bo', [g, player.ride[1]]); await run(0.1);
  log.full = !player.ride && ride?.waiting === true;
  log.next = await until(() => !!player.ride) && player.ride[0] !== g;
  console.log('MARKET ' + JSON.stringify(log));
}
const homeDoor = (h) => siteToIsland(h.st, -1, -2.9);
function goSleep(h) {
  closeShop();
  task = { kind: 'sleep', home: h, at: homeDoor(h), near: 1 };
  playerView();
  player.walkTo(...task.at);
}
function goToBed(h) {
  if (homes.get(h.b.id) !== h || !WORLD.sleepLevel()) return toast('There is no bed here yet.');
  setAsleep(player, true);
  bed = [player.x, player.y];
  WORLD.rest('sleep');
  const left = Math.ceil((1 - WORLD.stamina / RULES.stamina.full) * WORLD.fillSeconds());
  toast(`Sweet dreams. You are fresh again in ${left} seconds. Tap to get up earlier.`, 5000);
}
function wakeUp() {
  setAsleep(player, false);
  WORLD.rest(null);
  toast(WORLD.stamina >= RULES.stamina.full ? 'Good morning! You feel fresh again.' : `You get up. Stamina ${Math.floor(WORLD.stamina)}.`);
}
let zzzArt = null, bed = null;               // bed: where you stood when you fell asleep
function setAsleep(w, on) {                 // inside, so you see only the Zzz over the doorstep
  if (!!w.asleep === on) return;
  w.asleep = on;
  w.obj.visible = !on;
  if (!on) { w.zzz?.removeFromParent(); return; }
  if (!zzzArt) {
    const c = document.createElement('canvas'), g = c.getContext('2d');
    c.width = 256; c.height = 128;
    g.fillStyle = '#fff6df'; g.strokeStyle = '#2e4a63'; g.lineWidth = 9; g.lineJoin = 'round';
    for (const [x, y, size] of [[40, 112, 52], [96, 88, 74], [172, 70, 92]]) { g.font = `800 ${size}px "Nunito Sans", system-ui, sans-serif`; g.strokeText('Z', x, y); g.fillText('Z', x, y); }
    zzzArt = new THREE.CanvasTexture(c); zzzArt.colorSpace = THREE.SRGBColorSpace;
  }
  w.zzz ??= new THREE.Sprite(new THREE.SpriteMaterial({ map: zzzArt, depthTest: false, transparent: true }));
  w.zzz.scale.set(1.5, 0.75, 1); w.zzz.renderOrder = 11;
  scene.add(w.zzz);
}
function showStamina() {
  const s = WORLD.stamina, el = $('stamina'), text = s == null ? '' : `stamina ${Math.floor(s)}`;
  if (el.textContent === text) return;
  el.textContent = text; el.hidden = s == null; el.classList.toggle('low', !!WORLD.tired);
}
let wasTired = false;
function staminaTick() {
  for (const w of [player, ...peers.values()]) if (w?.asleep) w.zzz.position.set(w.x, w.obj.position.y + 2.7 + 0.12 * Math.sin(performance.now() / 700), -w.y);
  player.tired = !!WORLD.tired; player.speed = WALK * paceOf(WORLD.me.robots, player.tired);
  if (WORLD.stamina == null) return;
  if (player.asleep && (task || player.target || Math.hypot(player.x - bed[0], player.y - bed[1]) > 0.1 || player.acting || WORLD.stamina >= RULES.stamina.full || !WORLD.sleepLevel())) wakeUp();
  const sits = player.acting?.kind === 'sit' || (!!player.fire && player.fire[0] !== 'dance');          // a seat by the fire rests you too
  if (!player.asleep && sits !== (WORLD.me.rest === 'sit')) WORLD.rest(sits ? 'sit' : null);
  const tired = WORLD.tired;
  if (tired && !wasTired && !player.asleep && !sits) toast(`You are getting tired and walk slowly. ${howToRest()}`, 6000);
  wasTired = tired;
  showStamina();
}

// ---------------------------------------------------------------- building
// Your home stands on one plot that has room for all five levels (site/homes.js). Friends' homes come from the
// same list. On the Studio island the ground under the plot is levelled; on the old island you need a flat place.
const homes = new Map();                 // building id -> { b, st, model, frame, shown }
const myHome = () => [...homes.values()].find(h => h.b.owner === WORLD.id);
const homeTools = { loader, renderer, light: false, prepare: (m) => addSeeThrough(m, 'shop-see-through') };
// room between two plots: less than 3 m and their level ground would run into each other
const tooClose = (a, b) => [[a, b], [b, a]].some(([p, q]) => plotGrid(p.fp).some(c => outside(...islandToSite(q, ...siteToIsland(p, ...c)), q.fp) < 3));
function onDirtRoad(st) {
  const [a, b, c, d] = st.fp;
  for (let u = a; u <= c + 0.5; u++) for (let v = b; v <= d + 0.5; v++) if (dirtRoad(...siteToIsland(st, Math.min(u, c), Math.min(v, d))) > 0.3) return true;
  return false;
}
function siteProblem(x, y, yaw, fp = PLOT) {
  const st = { x, y, yaw, fp }, garden = fp === GARDEN;
  let lo = 1e9, hi = -1e9;
  for (const [lx, ly] of plotGrid(fp)) {
    const p = siteToIsland(st, lx, ly), n = naturalAt(...p);
    if (n.h < 0.5 || (!STUDIO && n.sd < 3)) return 'Too close to the shore';
    if (STUDIO && STUDIO.land.river.depth(...p) > 0.02) return 'Too close to the water';
    if (WATER && WATER.covers(...p)) return 'Too close to the water';
    if (ROADS && ROADS.at(...p) > n.h) return 'Too close to the road';
    lo = Math.min(lo, n.h); hi = Math.max(hi, n.h);
  }
  if (hi - lo > (STUDIO ? 2.2 : 0.7)) return 'Too steep here';
  for (const h of homes.values()) if (garden ? tooClose(st, h.st) : Math.hypot(h.st.x - x, h.st.y - y) < APART) return garden ? 'Too close to a home' : 'Too close to another home';
  for (const h of gardens.values()) if (tooClose(st, h.st)) return garden ? 'Too close to another garden' : 'Too close to a garden';
  if (Math.hypot(CAMP.x - x, CAMP.y - y) < 9) return 'Keep the landing free';
  if (pavedTiles.some(t => outside(...islandToSite(st, t.x, t.y), fp) < 2.4)) return 'Keep the paths free';
  if ([FARM, ...FIELDS].some(s => tooClose(st, s))) return 'Too close to the farm';
  if (quarry && tooClose(st, QUARRY)) return 'Too close to the quarry';
  if (castle && [CASTLE, CASTLE_LAWN].some(s => tooClose(st, s))) return 'Too close to the building site';
  if (bridge && tooClose(st, BR.BRIDGE)) return 'Too close to the bridge';
  const pasture = pastures.find(p => tooClose(st, p.st)); if (pasture) return `Too close to the ${pasture.st.place.toLowerCase()}`;
  if (SHOPS.some(s => tooClose(st, s))) return 'Too close to a shop';      // room to walk around it
  if (fishHut && plotGrid(fp).some(c => outside(...islandToSite(HUT_LANDING, ...siteToIsland(st, ...c)), HUT_LANDING.fp) < 4)) return 'Too close to the fishing hut';
  if (Math.hypot(TREE.x - x, TREE.y - y) < TREE.keepOff) return 'Too close to the lantern tree';
  if (market && tooClose(st, MARKET)) return 'Too close to the market';
  if (BONFIRE && tooClose(st, BONFIRE)) return 'Too close to the bonfire';
  if (STUDIO && onDirtRoad(st)) return 'Keep the road free';
  for (let gx = Math.floor((x - 9) / CELL); gx <= Math.floor((x + 9) / CELL); gx++) for (let gy = Math.floor((y - 9) / CELL); gy <= Math.floor((y + 9) / CELL); gy++) {
    for (const [ox, oy, r, tag] of grid.get(key(gx, gy)) || []) {
      if (!String(tag).startsWith('tree:') && outside(...islandToSite(st, ox, oy), fp) < r + 0.3) return 'Something is in the way';
    }
  }
  if (L.roads.some(rd => rd.pts.some(([px, py]) => outside(...islandToSite(st, px, py), fp) < 2.5))) return 'Too close to the road';
  if (L.streams.some(s2 => s2.some(([px, py]) => outside(...islandToSite(st, px, py), fp) < 3))) return 'Too close to the stream';
  return null;
}
const GHOST_OK = new THREE.MeshBasicMaterial({ color: '#9fe07a', transparent: true, opacity: 0.45, depthWrite: false });
const GHOST_NO = new THREE.MeshBasicMaterial({ color: '#e0796a', transparent: true, opacity: 0.45, depthWrite: false });
async function startPlacing(kind = 'home') {
  if (placing || !player) return;
  if (kind === 'garden' && myGarden()) return openGarden(myGarden());
  if (kind === 'home' && myHome()) return openHome(myHome());
  const fp = kind === 'garden' ? GARDEN : PLOT;
  if (kind === 'garden' && !WORLD.me.shed.plot) return visitGreenhouse();
  if (kind === 'home' && !WORLD.me.tools?.includes('hammer')) { toast(`You need a hammer to build. Buy one at the tool shop (${RULES.tools.hammer.price} coins).`); return; }
  const near = freePlotNear(player.x, player.y, fp);
  if (!near) return toast(`No room for a ${kind} around here. Try a flat place further on.`);
  const { scene: g } = await loader.loadAsync(`./assets/shops/${kind === 'garden' ? 'garden' : 'home1'}.glb`);
  if (placing) return;
  g.add(plotOutline(fp));
  g.traverse(m => { if (m.isMesh) m.castShadow = false; });
  scene.add(g);
  placing = { kind, fp, ghost: g, yaw: Math.atan2(player.x - near[0], near[1] - player.y) };          // the door looks at you
  movePlacement(...near);
  setView('build');
  $('buildbar').hidden = false;
  $('buildBtn').hidden = true;
  $('buildWhat').textContent = kind === 'garden' ? `Garden: your plot + ${RULES.garden.wood} village wood for the fence. Six vegetable beds and three fruit beds.` : `Hut: ${RULES.homes[0].coins} coins + ${RULES.homes[0].wood} village wood. The plot leaves room for all five levels.`;
  toast(`Tap where your ${kind} should stand.`, 2500);
}
function freePlotNear(x, y, fp = PLOT) {
  for (let r = 11; r <= 45; r += 3) for (let k = 0; k < 16; k++) {
    const a = player.yaw + (k % 2 ? 1 : -1) * Math.ceil(k / 2) * Math.PI / 8, px = x + Math.sin(a) * r, py = y - Math.cos(a) * r;   // in front of you first
    if (!siteProblem(px, py, Math.atan2(x - px, py - y), fp)) return [px, py];
  }
  return null;
}
function movePlacement(x, y) {
  if (!placing) return;
  Object.assign(placing, { x, y });
  placing.why = siteProblem(x, y, placing.yaw, placing.fp);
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
  $('buildbar').hidden = true;
  $('buildBtn').hidden = false;
}
async function confirmPlacing() {
  if (!placing || placing.busy) return;
  if (placing.why) return toast(placing.why);
  const { x, y, yaw, kind } = placing;
  placing.busy = true;
  try {
    if (kind === 'garden') {
      const g = await WORLD.makeGarden(x, y, yaw);
      player.yaw = Math.atan2(x - player.x, player.y - y);
      stopPlacing();
      await raiseGarden(g);
      act(player, 'cheer', 1.2); WORLD.sendAct('cheer');
      toast(countOf(WORLD.me.shed) ? 'Your garden is ready. Tap an empty bed to sow.' : 'Your garden is ready. Now get some seeds at the greenhouse.');
      return refreshHud();
    }
    const b = await WORLD.build('home', x, y, yaw);
    player.yaw = Math.atan2(x - player.x, player.y - y);                    // turn round and watch it go up
    stopPlacing();
    await raiseHome(b);
    holdTool(player, 'hammer', 3);
    WORLD.sendAct('cheer');
    toast(`Building your home. It takes about ${RULES.buildMs / 1000} seconds.`);
    refreshHud();
  } catch (e) {
    if (placing) placing.busy = false;
    toast(e.message);
  }
}
// a home appears: level its plot, clear the trees, then show the house
async function raiseHome(b) {
  if (homes.has(b.id) || b.kind !== 'home') return;
  const st = homePlot(b);
  if (naturalAt(b.x, b.y).h < 0.2) return;                                // saved on an older island: it would stand in the sea
  const hs = plotGrid().map(p => naturalAt(...siteToIsland(st, ...p)).h);
  st.level = STUDIO ? hs.reduce((a, h) => a + h, 0) / hs.length : Math.max(...hs) - 0.05;
  const h = { b, st, model: null, frame: null, shown: 0 };
  homes.set(b.id, h);
  if (STUDIO) levelPlot(st);
  clearTreesFor(st);
  putSign(h, homes, b, HOME_SIGN, 'home');
  putMailbox(h);
  await showHome(h);
}
// the sign with the owner's name: h is an entry of `all` (homes or gardens), row what the network knows about it
const ownerName = (id) => WORLD.nameOf(id) || 'A friend';
const possessive = (name) => name + '’s';
async function putSign(h, all, row, at, what) {
  const sign = await loadNameSign(homeTools).catch(e => console.warn('Name sign could not load', e));
  if (!sign) return;
  if (all.get(row.id) !== h) return sign.remove();                         // gone while loading
  const [x, y] = siteToIsland(h.st, ...at);
  sign.obj.position.set(x, h.st.level, -y); sign.obj.rotation.y = h.st.yaw;
  sign.obj.userData.what = what; sign.obj.userData[what] = h;
  h.sign = sign; h.owner = row.owner; nameSign(h, what);
  scene.add(sign.obj);
}
async function putMailbox(h) {
  const box = await loadMailbox(homeTools).catch(e => console.warn('Mailbox could not load', e));
  if (!box) return;
  if (homes.get(h.b.id) !== h) return box.remove();                        // gone while loading
  const [x, y] = siteToIsland(h.st, ...MAILBOX);
  box.obj.position.set(x, h.st.level, -y); box.obj.rotation.y = h.st.yaw;
  box.obj.userData.what = 'mailbox'; box.obj.userData.mailbox = h;
  h.mailbox = box; scene.add(box.obj); friends.flags();
}
const nameSign = (h, what) => h.sign?.set(ownerName(h.owner), what.toUpperCase());
function renameSigns(id) {
  for (const [all, what] of [[homes, 'home'], [gardens, 'garden']]) for (const h of all.values()) if (h.owner === id) nameSign(h, what);
  for (const p of pastures) if (p.sign && pastureRow(p.st.animal).owner === id) pastureSign(p);
}
function levelPlot(st, reach = LEVEL_REACH.home) {      // flat a step beyond the plot, then graded back to the natural slope
  const cx = st.x, cy = st.y, plots = [...homes.values(), ...gardens.values()].map(h => h.st);
  for (const s of [...PAVED, ...SHOPS, HUT_LANDING, FARM, ...FIELDS, QUARRY, CASTLE, CASTLE_LAWN, ...ANIMAL_FARMS, MARKET, BONFIRE]) if (s.level != null) plots.push(s);
  STUDIO.land.level(cx, cy, reach, graded(plots));
  hcache.clear();
  instanced.forEach(m => settle(m, sl => Math.hypot(sl.x - cx, sl.y - cy) < reach + 2));
}
const building = (h) => h.b.doneAt > Date.now();
async function showHome(h) {              // the old house stays inside the scaffold until the new one is ready
  const { b, st } = h, level = building(h) ? b.level - 1 : b.level;
  h.shown = b.level + (building(h) ? 0 : 0.5);
  const now = h.shown;
  const model = level ? await loadShop(designOf(b, level).model, { ...homeTools, paint: paintOf(b) }) : null;
  if (homes.get(b.id) !== h || h.shown !== now) return model?.remove();   // gone or changed while loading
  h.model?.remove(); h.frame?.removeFromParent();
  h.model = model;
  h.frame = building(h) ? scaffold(b.level) : null;
  for (const o of [model?.obj, h.frame]) if (o) {
    o.position.set(st.x, st.level, -st.y); o.rotation.y = st.yaw;
    o.userData.what = 'home'; o.userData.home = h;
    scene.add(o);
  }
  await showStand(h).catch(e => console.warn('Stand could not load', e));
  if (homes.get(b.id) === h) blockHome(h);
}
function blockHome({ b, st }) {
  const tag = 'home:' + b.id;
  removeObstacles(o => o[3] === tag);
  for (const [lx, ly, r] of solidParts(b)) addObstacle(...siteToIsland(st, lx, ly), r, tag);   // the next level's walls count from the start
  buildNav();
}
function updateHomes(dt) {
  for (const h of homes.values()) {
    if (h.shown === h.b.level && !building(h)) {
      h.shown = -1;                                                       // once: showHome sets it again
      h.pop = 1;
      showHome(h).then(() => { if (h.b.owner === WORLD.id) { act(player, 'cheer', 1.2); toast(`Your ${RULES.homes[h.b.level - 1].name.toLowerCase()} is finished${designOf(h.b).name ? `. Surprise, it is the ${designOf(h.b).name.toLowerCase()} design` : ''}!`); } });
    }
    const near = Math.hypot(h.st.x - player.x, h.st.y - player.y) < 70, o = h.model?.obj;
    if (near) { h.sign?.update(dt); h.stand?.update(dt); h.mailbox?.update(dt); }
    if (!o) continue;
    if (h.pop && !h.frame) {                                              // it settles with a little bounce
      h.pop = Math.max(0, h.pop - dt * 1.6);
      const u = 1 - h.pop; o.scale.set(1, 1 + 0.12 * Math.sin(u * Math.PI * 3) * (1 - u), 1);
    }
    if (near) h.model.update(dt);
  }
}
function removeHome(id) {
  const h = homes.get(id);
  if (!h) return;
  homes.delete(id);
  h.model?.remove(); h.frame?.removeFromParent(); h.sign?.remove(); h.stand?.remove(); h.mailbox?.remove();
  removeObstacles(o => o[3] === 'home:' + id);
  if (STUDIO) levelPlot(h.st);
  treesBack(h.st);
  buildNav();
}
$('buildBtn').addEventListener('click', openBuild);
$('cancelBtn').addEventListener('click', stopPlacing);
$('placeBtn').addEventListener('click', confirmPlacing);
$('turnBtn').addEventListener('click', () => { if (placing) { placing.yaw += Math.PI / 4; movePlacement(placing.x, placing.y); } });

// ---------------------------------------------------------------- friends: mailboxes, letters, watering, hearts, scarves (site/friends.js)
function setScarf(w, scarf) {
  const next = isScarf(scarf) ? scarf : null;
  if (String(w.scarf ?? '') === String(next ?? '')) return;
  w.scarf = next; wearScarf(w.obj, next);
}
const friends = createFriends({
  WORLD, toast, showSheet, closeShop, gardenDo, agoText: (ms) => agoText(ms), homes, crops: RULES.garden.crops, refreshHud, closeFriends, showFriends: () => openFriends(),
  shellName: (k) => aShell(k), shellPicture: (k) => shellPic(k),
  act: (kind, secs, then) => act(player, kind, secs, then), pour: (secs) => pour(player, secs, homeTools).catch(e => console.warn('No watering can', e)),
  busy: () => !!task || !!player.target || player.path?.length > 0, waterNext: (h, bed) => walkWater(h, bed, false),
  placeAt: (h, at) => siteToIsland(h.st, ...at), walk: (tk, at, look) => { task = { ...tk, at, look }; playerView(); player.walkTo(...at); },
  wear: (scarf) => { if (player) setScarf(player, scarf); },
});
// ---------------------------------------------------------------- gardens
// One per player: six vegetable beds and three fruit beds (site/garden.js). You sow, wait and pick by hand, or Pip the
// robot picks for you and fills the crate. The tavern's kitchen buys the harvest. Rules: RULES.garden in site/net.js.
const gardens = new Map();               // garden id -> { g, st, model, ripe }
const CROPS = RULES.garden.crops, PIP = RULES.garden.robot.name;
const myGarden = () => [...gardens.values()].find(h => h.g.owner === WORLD.id);
const gardenAt = (h, at) => siteToIsland(h.st, ...at);
const waitText = (ms) => { const m = Math.ceil(ms / 60000); return ms < 60000 ? `${Math.max(1, Math.ceil(ms / 1000))} seconds` : `${m} minute${m > 1 ? 's' : ''}`; };
const harvestText = (basket) => Object.entries(basket).map(([crop, n]) => `${n} × ${CROPS[crop].name.toLowerCase()}`).join(', ');
async function raiseGarden(g) {
  if (gardens.has(g.id)) return;
  const st = { x: g.x, y: g.y, yaw: g.yaw, fp: GARDEN, margin: 1.6 };               // no crown hangs over the beds
  if (naturalAt(g.x, g.y).h < 0.2) return;                                // saved on an older island
  const hs = plotGrid(GARDEN).map(p => naturalAt(...siteToIsland(st, ...p)).h);
  st.level = STUDIO ? hs.reduce((a, h) => a + h, 0) / hs.length : Math.max(...hs) - 0.05;
  const h = { g, st, model: null, ripe: null };
  gardens.set(g.id, h);
  if (STUDIO) levelPlot(st);
  clearTreesFor(st);
  for (const [x, y, r] of gardenSolid()) addObstacle(...siteToIsland(st, x, y), r, 'garden:' + g.id);
  buildNav();
  if (g.owner === WORLD.id && player) addPlace('My garden', ...gardenAt(h, ENTRANCE), { stone: false, group: 'Yours' });
  putSign(h, gardens, g, GARDEN_SIGN, 'garden');
  const model = await loadGarden(h.g, homeTools);
  if (gardens.get(g.id) !== h) return model.remove();                     // gone while loading
  h.model = model; model.set(h.g);
  model.obj.position.set(st.x, st.level, -st.y); model.obj.rotation.y = st.yaw;
  model.obj.userData.what = 'garden'; model.obj.userData.garden = h;
  scene.add(model.obj);
}
function removeGarden(id) {
  const h = gardens.get(id);
  if (!h) return;
  gardens.delete(id);
  h.model?.remove(); h.sign?.remove();
  removeObstacles(o => o[3] === 'garden:' + id);
  if (h.g.owner === WORLD.id) { const i = PLACES.findIndex(p => p.name === 'My garden'); if (i >= 0) PLACES.splice(i, 1); }
  if (STUDIO) levelPlot(h.st);
  treesBack(h.st);
  buildNav();
}
function gardenNews(g) {                    // a row from the network, or your own change
  const h = gardens.get(g.id);
  if (!h) return raiseGarden(g).catch(e => console.warn('Garden could not load', e));
  h.g = g; h.model?.set(g);
}
let gardenT = 0;
function updateGardens(dt) {
  for (const h of [...gardens.values(), ...fields.values()]) {
    if (!h.model) continue;
    const d = Math.hypot(h.st.x - player.x, h.st.y - player.y);
    h.model.obj.visible = d < 170 || camMode === 'free';
    if (h.sign) h.sign.obj.visible = h.model.obj.visible;
    if (d < 60) { h.model.update(dt); h.sign?.update(dt); }
  }
  if ((gardenT += dt) < 1) return;
  gardenT = 0;
  const field = myField();
  if (field) {
    const n = field.g.beds.filter(b => b && ripeAt(b) <= Date.now()).length;
    if (field.ripe != null && n && !field.ripe) toast('Something is ripe in your field!');
    field.ripe = n;
  }
  const h = myGarden();
  if (!h) return;
  const g = tend(h.g), room = crateRoom(g.crate), full = !!g.robotAt && (room.veg <= 0 || room.fruit <= 0), out = !!g.robotAt && !countOf(g.seeds) && g.beds.some((b, i) => !b && i < VEG_BEDS), ripe = g.beds.filter(b => b && ripeAt(b) <= Date.now()).length;
  if (h.ripe != null && !g.robotAt && ripe && !h.ripe) toast('Something is ripe in your garden!');
  if (h.ripe != null && full && !h.full) toast(`${PIP}'s crate has no room for more ${room.veg <= 0 ? 'vegetables' : 'fruit'}. Take the harvest to the tavern.`);
  if (h.ripe != null && out && !h.out) toast(`${PIP} has no seeds left. The greenhouse sells more.`);
  h.ripe = ripe; h.full = full; h.out = out;
}
function tapGarden(h, point) {
  const part = gardenPart(...islandToSite(h.st, point.x, -point.z));
  if (h.g.owner !== WORLD.id) return tapFriendsGarden(h, part);
  if (part === null) return openGarden(h);
  const g = tend(h.g);
  if (part === 'crate') return countOf(g.crate) ? walkCrate(h) : openGarden(h);
  tapBed(h, part);
}
function tapBed(h, part) {                  // in your garden or in your field
  const bed = tend(h.g).beds[part];
  if (!bed) return openSeeds(h, part);
  if (ripeAt(bed) > Date.now()) return openBed(h, part);
  walkBed(h, part);
}
function tapFriendsGarden(h, part) {          // ripe things are anyone's, but the owner will hear about it
  const whose = possessive(ownerName(h.g.owner)), bed = tend(h.g).beds[part];
  if (part === 'crate') return toast(h.g.robotAt ? `${PIP} keeps an eye on this crate. Only what is still on a bed can be picked.` : `${whose} crate. Nothing in it for you.`);
  if (!bed) return toast(`${whose} garden. What is ripe can be picked, but ${ownerName(h.g.owner)} will hear about it.${WORLD.friends ? ' What still grows can be watered.' : ''}`);
  if (friends.canWater(h.g, part)) return walkWater(h, part, true);
  if (ripeAt(bed) > Date.now()) return toast(`${whose} ${CROPS[bed.crop].name.toLowerCase()}. Ripe in ${waitText(ripeAt(bed) - Date.now())}.${WORLD.friends ? ' It has had its water.' : ''}`);
  if (!canSteal(tend(h.g), bed.crop)) return toast(`${stealLimit(bed.crop)}.`);
  walkBed(h, part);
}
// what they took, as one line for each friend: [{ name, crop, basket, at }], the latest first
function thiefList(thefts) {
  const by = new Map();
  for (const t of thefts) { const o = by.get(t.name) || by.set(t.name, { name: t.name, basket: {} }).get(t.name); o.basket[t.crop] = (o.basket[t.crop] || 0) + 1; o.crop = t.crop; o.at = t.at; }
  return [...by.values()].sort((a, b) => b.at - a.at);
}
const agoText = (ms) => { const m = Math.floor(ms / 60000), h = Math.floor(m / 60), d = Math.floor(h / 24); return m < 2 ? 'just now' : h < 1 ? `${m} minutes ago` : d < 1 ? `${h} hour${h > 1 ? 's' : ''} ago` : `${d} day${d > 1 ? 's' : ''} ago`; };
// You enter the game: who was in your garden while you were away? The list is forgotten once you close it.
async function showThieves() {
  const thefts = await WORLD.thefts();
  if (!thefts.length) return;
  const list = thiefList(thefts), names = list.map(t => t.name), n = thefts.length, h = myGarden();
  const rows = list.slice(0, 6).map(t => sheetRow('crop_' + t.crop, t.name, `Took ${harvestText(t.basket)}. ${agoText(Date.now() - t.at).replace(/^./, c => c.toUpperCase())}.`));
  if (list.length > 6) rows.push(sheetRow(null, `And ${list.length - 6} more`, 'A popular garden.'));
  if (h) rows.push(sheetRow('garden', 'Your garden', h.g.robotAt ? `What ${PIP} puts in the crate is safe.` : `${PIP}, the garden robot, picks before the thieves do and guards the crate.`, sheetButton('Go and look', () => { closeShop(); goTo(...gardenAt(h, ENTRANCE)); })));
  showSheet(`Garden thief! ${n} thing${n > 1 ? 's are' : ' is'} gone`, rows);
  WORLD.thefts(thefts.at(-1).id);
  return names;
}
// You are here while it happens: a short notice instead
async function caughtThief() {
  const thefts = await WORLD.thefts();
  if (!thefts.length) return;
  toast(`${thiefList(thefts).map(t => `${t.name} just took ${harvestText(t.basket)}`).join('. ')} from your garden!`, 6000);
  WORLD.thefts(thefts.at(-1).id);
}
function walkBed(h, bed) {
  task = { kind: 'harvest', garden: h, bed, at: gardenAt(h, bedSpot(bed)), near: 1.2, look: gardenAt(h, BEDS[bed]) };
  player.walkTo(...task.at);
}
function walkWater(h, bed, first) {          // in a friend's garden
  task = { kind: 'water', garden: h, bed, first, at: gardenAt(h, bedSpot(bed)), near: 1.2, look: gardenAt(h, BEDS[bed]) };
  player.walkTo(...task.at);
}
function walkCrate(h) {
  task = { kind: 'crate', garden: h, at: gardenAt(h, CRATE_SPOT), near: 1.2, look: gardenAt(h, [-3.62, -3.4]) };
  player.walkTo(...task.at);
}
function pickBed(h, i) {
  const crop = tend(h.g).beds[i]?.crop, mine = h.g.owner === WORLD.id;
  if (!crop) return toast(h.g.robotAt ? `${PIP} was quicker.` : 'Nothing grows here.');
  WORLD.sendAct('bow');
  act(player, 'bow', 1.1, async () => {
    try {
      if (h.field) await WORLD.pickField(i, crop); else if (mine) await WORLD.pick(i, crop); else await WORLD.steal(h.g.id, i, crop);
      if (!mine) WORLD.sendAct('steal', { to: h.g.owner });
      toast(`${mine ? `${CROPS[crop].name} picked.` : `You took ${possessive(ownerName(h.g.owner))} ${CROPS[crop].name.toLowerCase()}!`} ${countOf(WORLD.me.basket)} in your basket, worth ${worthOf(WORLD.me.basket)} coins at the tavern.`);
      refreshHud();
    } catch (e) { toast(e.message === 'Not ripe yet' && h.g.robotAt ? `${PIP} was quicker.` : e.message); }
  });
}
function takeCrate(h) {
  WORLD.sendAct('bow');
  act(player, 'bow', 1.1, async () => {
    const had = countOf(WORLD.me.basket);
    try {
      await WORLD.emptyCrate();
      toast(`You took ${countOf(WORLD.me.basket) - had} from the crate. Your basket is worth ${worthOf(WORLD.me.basket)} coins at the tavern.`);
      refreshHud();
    } catch (e) { toast(e.message); }
  });
}
// what the tavern's kitchen can buy from you: '', 'harvest', 'fish and eggs' ...
const listed = (words) => words.join(', ').replace(/, ([^,]*)$/, ' and $1');
const toSell = (g = WORLD.goods().rest) => listed([countOf(g.basket) && 'harvest', g.fish.length && 'fish', g.eggs && 'eggs', ...Object.keys(WORLD.me.goods ?? {}).map(k => (k === 'truffle' ? 'truffles' : k))].filter(Boolean));     // not what today's orders need
const sellWorth = () => goodsWorth(WORLD.goods().rest) + goodsPay(WORLD.me.goods);
async function sellGoods(all = false) {
  if (tavern) { const [hx, hy] = siteToIsland(TAVERN, 3.2, 0); player.yaw = Math.atan2(hx - player.x, -(hy - player.y)); }
  const g = all ? WORLD.me : WORLD.goods().rest, n = countOf(g.basket), k = g.fish.length, eggs = g.eggs, more = { ...WORLD.me.goods }, sold = [], before = WORLD.me.coins;
  try {
    if (n && await WORLD.sellHarvest(all) != null) sold.push(n > 1 ? `${n} pieces of harvest` : 'harvest');
    if (k && await WORLD.sellFish(all) != null) sold.push(k > 1 ? `${k} fish` : 'fish');
    if (eggs && await WORLD.sellEggs(all) != null) sold.push(eggText(eggs));
    if (goodsPay(more) && await WORLD.sellPastureGoods() != null) sold.push(...Object.entries(more).map(([good, m]) => manyOf(good, m)));
  } catch (e) { if (!sold.length) return toast(e.message); }                    // the harvest may be sold already: then say so
  if (!sold.length) return toast('That didn\'t go through. Try again.');
  tavern?.kick();
  act(player, 'cheer', 1.2); WORLD.sendAct('cheer');
  toast(`The kitchen buys your ${listed(sold)}. +${WORLD.me.coins - before} coins.${eggs ? ' Fresh omelettes for everyone!' : ''}${!all && goodsWorth(WORLD.me) ? ' Kept what today\'s orders need.' : ''}`);
  refreshHud();
}

// sheets: rows and buttons come from site/menu.js
function showSheet(title, rows) {
  shopping = false;
  clearPanels();
  menuTitle($('shopTitle'), title);
  $('shopList').replaceChildren(...rows);
  $('shopSheet').hidden = false;
}
async function gardenDo(button, work, done) {                              // one button press: wait, then say how it went
  button.disabled = true;
  try { await work(); refreshHud(); done?.(); }
  catch (e) { button.disabled = false; toast(e.message); }
}
function openBuild() {
  if (placing || !player) return;
  const home = myHome(), garden = myGarden(), G = RULES.garden;
  showSheet(`Build   ·   ${WORLD.me.coins} coins`, [
    home ? sheetRow(designOf(home.b).model, 'Your home', `Level ${home.b.level} of ${RULES.homes.length}`, sheetButton('Open', () => openHome(home)))
      : sheetRow('home1', 'Home', `${RULES.homes[0].coins} coins and ${RULES.homes[0].wood} village wood.${WORLD.me.tools?.includes('hammer') ? '' : ' You need a hammer.'}`, sheetButton('Choose a place', () => { closeShop(); startPlacing('home'); })),
    garden ? sheetRow('garden', 'Your garden', gardenStatus(garden), sheetButton('Open', () => openGarden(garden)))
      : sheetRow('garden', 'Garden', !WORLD.gardens ? 'Gardens open soon.' : WORLD.me.shed.plot ? `Your plot is ready. The fence takes ${G.wood} village wood.` : `Grow vegetables and fruit. The greenhouse sells the plot for ${G.coins} coins, the fence takes ${G.wood} village wood.`,
        WORLD.me.shed.plot ? sheetButton('Choose a place', () => { closeShop(); startPlacing('garden'); }) : sheetButton('Go to the greenhouse', () => { closeShop(); visitGreenhouse(); }, !WORLD.gardens)),
  ]);
}
function gardenStatus(h) {
  const g = tend(h.g), planted = g.beds.filter(Boolean), ripe = planted.filter(b => ripeAt(b) <= Date.now()).length;
  return planted.length ? `${planted.length} of ${BEDS.length} beds planted, ${ripe} ripe` : 'All beds are empty';
}
// fruit in your bag that finds no free bed: fruit plants stay for good, so one has to be dug up first (null: there is room, or it would only replace its own kind)
function fruitWaits(crop) {
  const mine = [myGarden(), myField()].filter(Boolean), beds = mine.flatMap(h => tend(h.g).beds.slice(VEG_BEDS));
  return mine.length && CROPS[crop]?.fruit && WORLD.me.shed[crop] && beds.every(Boolean) && beds.some(b => b.crop !== crop) ? `Your fruit beds are full. Dig one up to plant ${CROPS[crop].name.toLowerCase()}.` : null;
}
function openGarden(h) {
  if (h.g.owner !== WORLD.id) return;
  const g = tend(h.g), R = RULES.garden, inCrate = countOf(g.crate), rows = [sheetRow('garden', gardenStatus(h), 'Tap an empty bed to sow, a ripe one to pick.')];
  const waits = Object.keys(CROPS).find(fruitWaits);
  if (waits) rows.push(sheetRow('crop_' + waits, `${CROPS[waits].name} · ${seedText(WORLD.me.shed[waits], waits)}`, `${fruitWaits(waits)} Tap a fruit bed that is still growing.`));
  if (g.robotAt) rows.push(sheetRow('robot', `${PIP}, your garden robot`, `${inCrate ? `In the crate: ${harvestText(g.crate)}.` : 'The crate is empty.'} Room for ${crateRoom(g.crate).veg} more vegetables and ${crateRoom(g.crate).fruit} more fruits. ${countOf(g.seeds) ? `Seeds to sow: ${harvestText(g.seeds)}.` : 'No vegetable seeds left to sow.'}`,
    sheetButton('Take harvest', () => { closeShop(); walkCrate(h); }, !inCrate)));
  else rows.push(sheetRow('robot', `${PIP}, a garden robot`, `Hovers over the beds, picks what is ripe and sows your seeds. The crate holds ${R.crateVeg} vegetables and ${R.crateFruit} fruits. The robot store sells ${PIP} for ${R.robot.price} coins.`,
    sheetButton('Go to the robot store', () => { closeShop(); visitRobots(); })));
  rows.push(sheetRow(null, 'Remove garden', `Take it all down. You get ${gardenRefund(g)} coins back.`, sheetButton('Remove', (e) => {
    if (e.textContent === 'Remove') { e.textContent = 'Yes, remove it'; return; }
    gardenDo(e, () => WORLD.removeGarden(), () => { closeShop(); removeGarden(h.g.id); toast(`Your garden is gone. +${gardenRefund(g)} coins.`); });
  })));
  showSheet('Your garden', rows);
}
function openSeeds(h, bed) {
  const fruit = bed >= VEG_BEDS, g = tend(h.g), free = g.beds.map((b, i) => (!b && (i >= VEG_BEDS) === fruit ? i : -1)).filter(i => i >= 0);
  const sow = (crop, beds) => (e) => gardenDo(e, () => (h.field ? WORLD.plantField(beds, crop) : WORLD.plant(beds, crop)), () => {
    closeShop(); act(player, 'bow', 1.1); WORLD.sendAct('bow');
    toast(`${CROPS[crop].name} planted. Ripe in ${waitText(CROPS[crop].minutes * 60000)}.`);
  });
  const shed = shedOf(WORLD.me, h.field ? myGarden()?.g : h.g), mine = Object.entries(CROPS).filter(([crop, c]) => !!c.fruit === fruit && shed[crop]), beds = [bed, ...free.filter(i => i !== bed)];
  showSheet(fruit ? 'Plant fruit' : 'Sow a bed', [...mine.map(([crop, c]) => {
    const n = shed[crop], many = Math.min(n, beds.length);
    return sheetRow('crop_' + crop, `${c.name} · ${seedText(n, crop)}`, `Ripe in ${waitText(c.minutes * 60000)}, sells for ${c.pay} coins.${fruit ? ' Grows again after picking.' : ''}`,
      ...(many > 1 ? [sheetButton(`Fill ${many} beds`, sow(crop, beds.slice(0, many)))] : []), sheetButton('Plant', sow(crop, [bed])));
  }), sheetRow('greenhouse', mine.length ? 'Something else?' : fruit ? 'No fruit plants yet' : 'No seeds yet', `The greenhouse sells ${fruit ? 'fruit plants' : 'seeds'}.`, sheetButton('Go there', () => { closeShop(); visitGreenhouse(); }))]);
}
function visitGreenhouse() {
  if (!greenhouse) return toast('The greenhouse is closed right now.');
  task = { kind: 'greenhouse', at: greenhouse.obj.userData.spot, near: 1.4 };
  playerView();
  player.walkTo(...task.at);
}
// the greenhouse's counter: a plot for those without a garden, then seeds and fruit plants
function openGreenhouse() {
  const G = RULES.garden, me = WORLD.me, shed = shedOf(me, myGarden()?.g), coins = (n) => `${n} coin${n > 1 ? 's' : ''}`;
  if (!WORLD.gardens) return toast('The greenhouse opens soon.');
  const buy = (item, n, said) => (e) => gardenDo(e, () => WORLD.buySeeds(item, n), () => { greenhouse.kick(); toast(said); openGreenhouse(); });
  const scroll = $('shopSheet').hidden ? 0 : $('shopList').scrollTop, top = $('shopSheet').hidden ? 0 : $('shopSheet').scrollTop;
  const rows = [], forest = WORLD.forest;
  if (forest?.open) for (const [w, price] of Object.entries(TREES.seeds)) {
    const have = me.shed['tree_' + w], gift = w === 'pine' && !me.coins && !mySeeds().length && !me.carrying, plant = (n) => (e) => gardenDo(e, () => WORLD.buyTreeSeeds(w, n), () => { greenhouse.kick(); toast(`${n} ${w} seed${n > 1 ? 's' : ''}. Tap a stump to plant.`); openGreenhouse(); });
    rows.push(sheetRow('tree_' + w, `${treeName(w)} seeds${have ? ` · you have ${have}` : ''}`, `Plant one where a stump is. A tree after ${waitText(TREES.growMs)}, its log pays ${coins(RULES.wood[w])}.${w === 'oak' ? ' Needs an axe.' : ''}`,
      sheetButton(gift ? 'Take 1 · free' : `Buy 1 · ${coins(price)}`, plant(1), me.coins < price && !gift), sheetButton(`Buy 5 · ${coins(price * 5)}`, plant(5), me.coins < price * 5)));
  }
  if (me.shed.plot) rows.push(sheetRow('garden', 'Your garden plot', `Paid and ready. The fence takes ${G.wood} village wood.`, sheetButton('Choose a place', () => { closeShop(); startPlacing('garden'); })));
  else if (!myGarden()) rows.push(sheetRow('garden', 'Garden plot', 'Six vegetable beds and three fruit beds. Put it where you like.', buyButton('Buy', G.coins, me.coins, buy('plot', 1, 'The plot is yours. Choose a place for it.'))));
  for (const [crop, c] of Object.entries(CROPS)) {
    const have = shed[crop], many = c.fruit ? 3 : VEG_BEDS;
    rows.push(sheetRow('crop_' + crop, c.name + (have ? ` · you have ${have}` : ''), `${c.what}. Ripe in ${waitText(c.minutes * 60000)}, sells for ${coins(c.pay)}.${c.fruit ? ' Grows again after picking.' : ''}`,
      sheetButton(`Buy 1 · ${coins(c.seed)}`, buy(crop, 1, `${c.name}: 1 ${c.fruit ? 'plant' : 'seed'} bought.`), me.coins < c.seed),
      sheetButton(`Buy ${many} · ${coins(c.seed * many)}`, buy(crop, many, `${c.name}: ${many} ${c.fruit ? 'plants' : 'seeds'} bought.`), me.coins < c.seed * many)));
  }
  if (forest && !forest.open) rows.push(sheetRow('tree_oak', 'Tree seeds', `On sale once only ${TREES.keep} trees are left on the island. Now there are ${forest.left}.`));
  showSheet(`Sprout & Sprocket   ·   ${coins(me.coins)}`, rows);
  $('shopList').scrollTop = scroll; $('shopSheet').scrollTop = top;                 // stay where you were after buying
}
function visitRobots() {
  if (!robotStore) return toast('The robot store is closed right now.');
  task = { kind: 'robotstore', at: robotStore.obj.userData.spot, near: 1.4 };
  playerView();
  player.walkTo(...task.at);
}
// the robot store's counter: Pip needs a garden to work in, the others come with you
function openRobots() {
  const R = RULES.garden, me = WORLD.me, garden = myGarden();
  const buy = (price, work, said) => buyButton('Buy', price, me.coins, (e) => gardenDo(e, work, () => {
    robotStore.kick(); act(player, 'cheer', 1.2); WORLD.sendAct('cheer'); toast(said); openRobots();
  }));
  const about = `${PIP} hovers over your garden, picks what is ripe and sows it again while you have seeds. The crate holds ${R.crateVeg} vegetables and ${R.crateFruit} fruits.`;
  const level = WORLD.buildings.find(b => b.owner === WORLD.id && b.kind === 'home')?.level ?? 0, locked = (r) => (r.home > level ? ` Needs a home of level ${r.home}, the ${RULES.homes[r.home - 1].name.toLowerCase()}.` : '');
  const rows = [!WORLD.gardens ? sheetRow('robot', PIP, 'Gardens open soon.')
    : !garden ? sheetRow('robot', `${PIP} · ${R.robot.price} coins`, `${about} You need a garden first.`, sheetButton('Go to the greenhouse', () => { closeShop(); visitGreenhouse(); }))
    : garden.g.robotAt ? sheetRow('robot', `${PIP} · yours`, 'Busy in your garden.', sheetButton('See the crate', () => openGarden(garden)))
    : locked(R.robot) ? sheetRow('robot', `${PIP} · ${R.robot.price} coins`, about + locked(R.robot))
    : sheetRow('robot', PIP, about, buy(R.robot.price, () => WORLD.buyRobot(), `${PIP} flies ahead to your garden and gets to work.`))];
  rows.unshift(foresterRow());
  for (const [id, r] of Object.entries(RULES.robots)) {
    const mine = me.robots?.includes(id) || me.parked?.includes(id);
    rows.push(sheetRow(id, r.name + (mine ? ' · yours' : locked(r) ? ` · ${r.price} coins` : ''), `${r.what}.${!me.robots ? ' On sale soon.' : mine ? (me.parked?.includes(id) ? ' Detached.' : '') : locked(r)}`, ...(mine ? (me.parked ? [detachButton(id, openRobots)] : []) : !me.robots || locked(r) ? []
      : [buy(r.price, async () => { await WORLD.buyBuddy(id); buddies.set(player, me.robots, true); }, `${r.name} is yours and comes along.`)])));
  }
  showSheet(`Bolt & Buddy   ·   ${me.coins} coins`, rows);
}
// detaches one of your robots, or takes it along again; `after` draws the sheet or bag anew
function detachButton(id, after) {
  const on = !!WORLD.me.parked?.includes(id), name = RULES.robots[id].name;
  return sheetButton(on ? 'Take along' : 'Detach', async (e) => {
    e.disabled = true;
    try { await WORLD.setRobot(id, on); } catch (error) { e.disabled = false; return toast(error.message); }
    buddies.set(player, WORLD.me.robots, true); refreshHud();
    toast(on ? `${name} comes along again.` : `${name} stays behind until you take it along.`); after();
  });
}
function openBed(h, i) {                    // still growing: how long, or make room
  const bed = tend(h.g).beds[i], c = CROPS[bed.crop], waits = c.fruit && Object.keys(CROPS).find(crop => crop !== bed.crop && fruitWaits(crop));
  showSheet(c.name, [sheetRow('crop_' + bed.crop, `Ripe in ${waitText(ripeAt(bed) - Date.now())}`, `${c.what}. Sells for ${c.pay} coins at the tavern.${waits ? ` ${fruitWaits(waits)}` : ''}`, sheetButton('Dig up', (e) => {
    if (e.textContent === 'Dig up') { e.textContent = 'Yes, dig it up'; return; }
    gardenDo(e, () => (h.field ? WORLD.clearField(i) : WORLD.clearBed(i)), () => { closeShop(); toast('The bed is free again.'); });
  }))]);
}

// ---------------------------------------------------------------- Clover, the forester (site/forester.js): everyone's robot, it plants the stumps
// WORLD.forester: { jar, tree (the stump it works for), due, planted, givers }, null on a database without it.
const CLOVER_HOME = (([x, y]) => ({ x, y, yaw: ROBOTS.yaw - 0.35 }))(siteToIsland(ROBOTS, -4.7, -2.3));      // beside the robot store
let clover = null, foresterJob = null;
async function buildForester() {
  if (VILLAGE || !robotStore || !WORLD.forester) return;
  clover = await createForester({ tools: { ...homeTools, prepare: () => {} }, scene, groundAt, findPath, home: CLOVER_HOME });
  foresterNews(WORLD.forester);
}
const foresterPaid = () => WORLD.forester?.jar >= RULES.forester.price;
const kindAt = (id) => treeWood(treeById.get(id).sl.item[2]);
const rootsOf = (id) => { const { sl } = treeById.get(id); return ({ oak: 1.35, apple: 1.3 }[treeWood(sl.item[2])] ?? 1.0) * Math.min(1.2, sl.scale[0]); };
function foresterNews(f, old = null) {
  if (old && old.jar < RULES.forester.price && foresterPaid()) {
    toast(`${RULES.forester.name} belongs to all of us now! It gathers seeds and plants a tree on every stump.`, 8000); robotStore?.kick();
  }
  const t = treeById.get(f.tree);
  if (!t || !f.due) foresterJob = null;
  else if (foresterJob?.id !== f.tree || Math.abs(foresterJob.due - f.due) > 5000) {
    let seed = null, seedGap = 1, best = Infinity;                                        // the nearest tree of the same kind, or any other if there is none
    for (const [id, { sl, cleared }] of treeById) {
      if (sl.hidden || cleared || growing.has(id)) continue;
      const d = Math.hypot(sl.x - t.sl.x, sl.y - t.sl.y) + (treeWood(sl.item[2]) === kindAt(f.tree) ? 0 : 1000);
      if (d < best) { best = d; seed = [sl.x, sl.y]; seedGap = rootsOf(id); }
    }
    foresterJob = { id: f.tree, due: f.due, stump: [t.sl.x, t.sl.y], seed, seedGap, stumpGap: rootsOf(f.tree) };
  }
  const open = [...$('shopList').children].find(li => li.dataset.forester);     // the sheet is open: keep the numbers fresh
  if (open && !$('shopSheet').hidden) open.replaceWith(foresterRow());
}
function updateForester(dt) { clover?.update(dt, foresterJob, { awake: foresterPaid(), eye: camera.position }); }
function foresterRow() {
  const R = RULES.forester, f = WORLD.forester, row = (...a) => { const li = sheetRow('clover', ...a); li.dataset.forester = '1'; return li; };
  if (!f) return row(`${R.name} · for all of us`, 'A hovering gardener that plants the forest again. On sale soon.');
  const names = f.givers.slice(0, 6).map(g => `${g.name} ${g.coins}`).join(', ') + (f.givers.length > 6 ? ' and more' : '');
  if (foresterPaid()) return row(`${R.name} · belongs to all of us`, `${f.planted ? `${f.planted} tree${f.planted > 1 ? 's' : ''} planted so far. ` : ''}${f.tree != null && treeById.has(f.tree) ? `Next: ${kindAt(f.tree) === 'oak' || kindAt(f.tree) === 'apple' ? 'an' : 'a'} ${kindAt(f.tree)}, in the ground in ${waitText(f.due - Date.now())}.` : 'No stumps left, so it takes a break.'} Thanks to ${names}.`,
    ...(clover ? [sheetButton('Look at it', () => { closeShop(); watchForester(); })] : []));
  const missing = R.price - f.jar, most = Math.min(missing, WORLD.me.coins);
  const give = (n) => sheetButton(n === missing ? `Give the last ${n}` : `Give ${n}`, (e) => gardenDo(e, () => WORLD.giveForester(n), () => {
    robotStore.kick(); act(player, 'cheer', 1.2); WORLD.sendAct('cheer'); WORLD.sendAct('jar', { n }); if (!foresterPaid()) toast(`${n} coins in the jar. ${R.price - WORLD.forester.jar} to go!`); openRobots();
  }));
  return row(`${R.name} · for all of us`, `Gathers seeds, plants a tree on every stump and waters it, one ${R.workMs === 60000 ? 'a minute' : `every ${waitText(R.workMs)}`}, also while nobody is here. We buy it together: ${f.jar} of ${R.price} coins are in the jar.${names ? ` So far: ${names}.` : ''}`,
    ...(most ? [...new Set([10, 50, most])].filter(n => n <= most).sort((a, b) => a - b).map(give) : [sheetButton('No coins left', () => {}, true)]));
}
function watchForester() {
  leaveEyes(); lookAt = { obj: clover.obj, lift: -0.1 }; camMode = 'look';
  controls.minDistance = 1.5; controls.maxDistance = 60; controls.maxPolarAngle = 1.5;
  const c = lookTarget(); controls.target.copy(c); camera.position.set(c.x + 3.4, c.y + 2.6, c.z + 4.2);
  $('lookBar').hidden = false;
}

// ---------------------------------------------------------------- the network
const pendingPeers = new Map();
const buddies = createBuddies({ tools: { ...homeTools, prepare: () => {} }, scene, groundAt: (x, y) => { const g = groundAt(x, y), s = ice?.swim(x, y); return s == null ? g : Math.max(g, s - 0.2); }, blocked: (x, y) => blocked(x, y, groundAt(x, y)), log: LOG });     // robots that follow you and your friends; solid like people, they never fade
async function addPeer(p) {
  if (p.id === WORLD.id || peers.has(p.id)) return peers.get(p.id);
  peers.set(p.id, null);                               // reserve while the model loads
  const request = villager(p.look, p.hat, p.shoe);
  pendingPeers.set(p.id, request);
  let model;
  try { model = await request; }
  catch (error) {
    if (pendingPeers.get(p.id) === request) removePeer(p.id);
    throw error;
  }
  if (pendingPeers.get(p.id) !== request) return;
  pendingPeers.delete(p.id);
  const w = new Walker(model, p.x ?? 0, p.y ?? 0, WALK);
  w.remote = true; w.netId = p.id; w.name = p.name || 'friend'; w.look = p.look || 1; w.hat = p.hat ?? null; w.shoe = p.shoe ?? null; w.net = { x: p.x ?? 0, y: p.y ?? 0, yaw: p.yaw ?? 0 };
  addTag(w, p.name || 'friend'); setScarf(w, p.scarf);
  setCarrying(w, !!p.carrying);
  buddies.set(w, w.robots = p.robots); w.speed = WALK * paceOf(w.robots, false);
  peers.set(p.id, w);
  return w;
}
function removePeer(id) {
  pendingPeers.delete(id);
  const key = 'p' + id;
  edgeEls.get(key)?.remove();
  edgeEls.delete(key);
  const w = peers.get(id);
  if (w) { setFire(w, null); buddies.remove(w); scene.remove(w.obj); w.zzz?.removeFromParent(); if (w.blob) scene.remove(w.blob); walkers.splice(walkers.indexOf(w), 1); }
  peers.delete(id);
}
let heartT = 0, trackT = 0, placeT = 0;
function hookNetwork() {
  // friends who were here before you: presence told us before we were listening, so add them now
  for (const [pid, m] of WORLD.peers || []) if (pid !== WORLD.id) addPeer({ id: pid, name: m.name, look: m.look, hat: m.hat, shoe: m.shoe, robots: m.robots, scarf: m.scarf, x: m.x, y: m.y });
  WORLD.on('peer', async (p) => {
    if (!peers.has(p.id)) lastSent = '';                                      // somebody new: tell them at once where you are and what you do
    const w = peers.get(p.id) || await addPeer(p);
    if (!w) return;
    Object.assign(w.net, { x: p.x, y: p.y, yaw: p.yaw });
    if (p.name && p.name !== w.name) addTag(w, p.name);
    const look = p.look || w.look, hat = 'hat' in p ? p.hat ?? null : w.hat, shoe = 'shoe' in p ? p.shoe ?? null : w.shoe;
    if (look !== w.look || hat !== w.hat || shoe !== w.shoe) { Object.assign(w, { look, hat, shoe }); dress(w, look, hat, shoe).then(() => { if (peers.get(p.id) !== w) scene.remove(w.obj); }); }
    if (p.carrying != null && w.carrying !== !!p.carrying) setCarrying(w, !!p.carrying);
    if (p.robots) buddies.set(w, w.robots = p.robots);
    if ('scarf' in p) setScarf(w, p.scarf);
    if ('asleep' in p) setAsleep(w, !!p.asleep);
    if ('craves' in p) { w.craves = Object.hasOwn(WISHES, p.craves) ? p.craves : null; w.happy = !!p.happy; }
    if ('skates' in p) w.hasSkates = Object.hasOwn(RULES.skates, p.skates) ? p.skates : null;
    w.tired = !!p.tired; w.speed = WALK * paceOf(w.robots, w.tired);
    if ('fire' in p) setFire(w, Array.isArray(p.fire) && FIRE_KINDS.includes(p.fire[0]) && Number.isFinite(p.fire[1]) ? p.fire : null);
    if ('ride' in p) setRide(w, Array.isArray(p.ride) && p.ride[0] >= 0 && p.ride[0] < WHEEL.gondolas ? p.ride : null);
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
    if (p.act === 'drink') { act(w, 'drink', 3.2, null, p.what); getTipsy(w, p.what); }
    if (p.act === 'treat' && p.to !== WORLD.id) getTipsy(peers.get(p.to), p.what);
    if (p.act === 'feast' || (p.act === 'treat' && p.to === WORLD.id)) askCraving().then(cheered => {
      if (!cheered) return;
      delight();
      if (p.act === 'treat') getTipsy(player, p.what);
      toast(p.act === 'treat' && Object.hasOwn(WISHES, p.what) ? `${w.name || 'A friend'} treats you to ${WISHES[p.what]}! You are both happy.` : `You eat with ${w.name || 'a friend'}. You are both happy!`, 6000);
      if (p.act === 'treat') WORLD.askFriends();
      if (p.act === 'treat') WORLD.rest(WORLD.me.rest ?? null);               // the meal gave you stamina: ask how much
    });
    if (p.act === 'cheer') { act(w, 'cheer', 1.2); setCarrying(w, false); }
    if (p.act === 'carry') setCarrying(w, true);
    if (EMOTE_TIME[p.act]) act(w, p.act, emoteTime(w, p.act));
    if (p.act === 'say' && p.text) { say(w, String(p.text)); chatLine(w.name || 'friend', String(p.text)); }
    if (p.act === 'watch' && p.to) setWatched(p.to, p.id, w.name || 'A friend', true);
    if (p.act === 'unwatch' && p.to) setWatched(p.to, p.id, w.name || 'A friend', false);
    if (p.act === 'jar' && p.n > 0) toast(`${w.name || 'A friend'} put ${Math.floor(p.n)} coins into the jar for ${RULES.forester.name}.`);
    if (p.act === 'found' && FINDS[p.kind]) { act(w, 'cheer', 1.2); toast(`${w.name || 'A friend'} found ${/^[aeiou]/i.test(FINDS[p.kind].name) ? 'an' : 'a'} ${FINDS[p.kind].name.toLowerCase()}!`); }
    if (p.act === 'steal' && p.to === WORLD.id) caughtThief();
    if (p.act === 'water') { act(w, 'bow', 1.8); pour(w, 1.7, homeTools).catch(() => {}); friends.helpedNow(); }
    if (p.act === 'letter' && p.to === WORLD.id) WORLD.askLetters().then(() => WORLD.askFriends());
    if (p.act === 'marshmallow' && ROAST[p.done]) { act(w, 'munch', 1.6); say(w, MMH[p.done]); }
    if (p.act === 'kiss') showKiss(w, p.to === WORLD.id ? player : peers.get(p.to));
    if (p.act === 'photo' && inBooth(player)) countDown(w.name || 'A friend');
    if (p.act === 'sold' && p.to === WORLD.id && Object.hasOwn(RULES.market.goods, p.good)) {            // the database has paid you already
      const share = RULES.market.goods[p.good].price / 2;
      WORLD.me.coins += share; refreshHud(); toast(`${w.name || 'A friend'} bought your ${p.good} at the market. +${share} coins!`, 5000);
    }
    if (p.act === 'swaps' && WORLD.swaps) {
      WORLD.askSwaps();
      if (SHELLS[p.give] && SHELLS[p.want] && !WORLD.me.shells[p.give] && spare(p.want)) toast(`${w.name || 'A friend'} would swap a ${aShell(p.give)} for your spare ${aShell(p.want)}. Look in your bag, under Sea shells.`, 6000);
    }
    if (p.act === 'fish') showFishing(w, p.spot, p);
    if (p.act === 'stopfish') fishing.stop(w);
    if (p.act === 'dig' && quarry && STONES[p.spot]) showDigging(w, p.spot);
    if (p.act === 'stopdig' && w.acting?.kind === 'dig') w.stopActing();
    if (p.act === 'build' && castle && BUILD_SPOTS[p.spot] && Object.hasOwn(RULES.castle.tools, p.tool)) { showBuilding(w, p.spot, p.tool); if (p.item) castle.throwIn(BUILD_SPOTS[p.spot].stand, p.item); }
    if (p.act === 'stopbuild' && w.acting?.kind === 'build') w.stopActing();
    if (p.act === 'catch') { act(w, 'cheer', 1.2); if (p.text) say(w, String(p.text).slice(0, 60)); }
    if (p.act === 'plant') act(w, 'bow', 1.2);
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
  WORLD.treeAt = (id) => { const { sl } = treeById.get(id); return [sl.x, sl.y]; };
  WORLD.standing = () => [...treeById].filter(([, t]) => !t.cleared).map(([id]) => id);
  let open = WORLD.forest?.open;
  WORLD.on('forest', (f) => {
    if (f.open && open === false) toast(`Only ${f.left} trees are left! They are protected now. The greenhouse sells tree seeds.`, 8000);
    open = f.open; refreshHud();
  });
  WORLD.countForest();
  WORLD.on('tree', (id) => showTree(id));
  WORLD.on('village', () => refreshHud());
  WORLD.on('building', (b) => raiseHome(b));
  WORLD.on('upgraded', (b) => { const h = homes.get(b.id); if (h) { h.b = b; showHome(h); } });
  WORLD.on('painted', (b) => { const h = homes.get(b.id); if (h) { h.b = b; h.model?.paint(paintOf(b)); } });
  WORLD.on('shown', (b) => { const h = homes.get(b.id); if (h) { h.b = b; showStand(h).then(() => blockHome(h)).catch(e => console.warn('Stand could not load', e)); } });
  WORLD.on('finds', (list) => findNews(list));
  WORLD.on('shells', shellNews); WORLD.on('swaps', swapNews);
  WORLD.on('unbuilt', (id) => removeHome(id));
  WORLD.on('farm', farmNews);
  WORLD.on('pasture', pastureNews);
  WORLD.on('forester', foresterNews);
  WORLD.on('castle', castleNews);
  WORLD.on('garden', gardenNews);
  WORLD.on('letters', friends.letterNews); WORLD.on('friends', friends.heartNews);
  if (WORLD.letters) friends.letterNews(WORLD.letters);
  setScarf(player, WORLD.scarf);
  WORLD.on('ungarden', removeGarden);
  WORLD.on('named', renameSigns);
  WORLD.on('count', (n) => { refreshHud.count = n; refreshHud(); });
  addEventListener('pagehide', () => WORLD.savePos(player.x, player.y));
}

const SEND = { every: 0.3, still: 10, track: 60 };       // seconds between two messages to friends: while something changes, while nothing does, and for the place newcomers find you at first
let tracked = [NaN, NaN];                                // NaN: not told yet since the start
let sendT = 0, saveT = 0, regrowT = 0, growT = 0, lastSent = '';
function separate() {                // villagers gently push apart instead of walking through each other
  const ws = walkers.filter(w => w.obj.parent === scene && !w.asleep && !w.ride && w.fire?.[0] !== 'dance');
  for (let i = 0; i < ws.length; i++) for (let j = i + 1; j < ws.length; j++) {
    const a = ws[i], b = ws[j], dx = b.x - a.x, dy = b.y - a.y, d = Math.hypot(dx, dy);
    if (d > 0.7 || d < 1e-4) continue;
    const push = (0.7 - d) / 2, ux = dx / d, uy = dy / d;
    for (const [w, sgn] of [[a, -1], [b, 1]]) {
      if (w.remote) continue;
      const nx = w.x + ux * push * sgn, ny = w.y + uy * push * sgn;
      if (!blocked(nx, ny, heightAt(w.x, w.y).h, w.x, w.y)) { w.x = nx; w.y = ny; }
    }
  }
}
function goTo(x, y) {                        // walk up to a place, stopping a little short
  const d = Math.hypot(x - player.x, y - player.y) || 1, k = Math.max(0, d - 1.6) / d;
  task = null;
  player.walkTo(player.x + (x - player.x) * k, player.y + (y - player.y) * k);
  playerView();
}
async function invite() {
  const url = location.origin + location.pathname;
  try { if (navigator.share) { await navigator.share({ title: 'Together', text: 'Come to my island!', url }); return; } } catch { return; }
  try { await navigator.clipboard.writeText(url); toast('Link copied. Send it to a friend!'); } catch { toast(url); }
}

// ---------------------------------------------------------------- friends: who is here, and where
function closeFriends() { $('friendSheet').hidden = true; $('online').setAttribute('aria-expanded', 'false'); }
function openFriends() {
  clearPanels();
  const list = $('friendList'), people = [...peers.values()].filter(Boolean)
    .map(w => ({ w, d: Math.hypot(w.x - player.x, w.y - player.y) })).sort((a, b) => a.d - b.d);
  list.replaceChildren(...(people.length ? people.map(({ w, d }) => {
    const li = document.createElement('li'), b = document.createElement('button');
    li.append(`${w.name || 'friend'} · ${Math.round(d)} m${w.craves ? ` · fancies ${WISHES[w.craves]}` : ''}`);
    b.textContent = 'Go to';
    b.addEventListener('click', () => { closeFriends(); goTo(w.x, w.y); });
    const look = document.createElement('button'); look.textContent = 'Look';
    look.addEventListener('click', () => { closeFriends(); startWatching(w); });
    const tp = document.createElement('button'); tp.textContent = 'Teleport';
    tp.addEventListener('click', () => { closeFriends(); teleport(...freeSpot(w.x + 1.5, w.y), w.name || 'your friend'); });
    const two = document.createElement('span'); two.className = 'two'; two.append(b, look, tp);
    li.append(two);
    return li;
  }) : [Object.assign(document.createElement('li'), { textContent: WORLD.online ? 'Only you right now.' : 'Solo mode: friends meet on the live site.' })]), ...friends.friendRows());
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

// arrows at the screen edge for friends you can't see
const edgeEls = new Map();
function edgeArrow(key, pos3, label, onTap) {
  let el = edgeEls.get(key);
  if (!el) {
    el = document.createElement('button'); el.className = 'edge';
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
  const room = hudClear();                   // stay clear of the buttons and the chat
  const text = el.querySelector('span');
  if (text.textContent !== label) { text.textContent = label; el.half = el.offsetWidth / 2; }
  const px = THREE.MathUtils.clamp((x + 1) / 2 * innerWidth, room.left + el.half, room.right - el.half);
  const py = THREE.MathUtils.clamp((1 - y) / 2 * picture.height, room.top, room.bottom);
  el.style.transform = `translate(${px.toFixed(1)}px, ${py.toFixed(1)}px) translate(-50%, -50%)`;
  el.querySelector('i').style.transform = `rotate(${Math.atan2(x, y)}rad)`;
}
function pointersUpdate(dt) {
  if (!player) return;
  for (const el of edgeEls.values()) el.dataset.seen = '';
  for (const [id, w] of peers) if (w) {
    const d = Math.round(Math.hypot(w.x - player.x, w.y - player.y));
    if (d < 8) continue;                     // right next to you: no arrow needed
    edgeArrow('p' + id, headOf(w), `${w.name || 'friend'} ${d} m`, () => goTo(w.x, w.y));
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

// ---------------------------------------------------------------- workshop: an open shed where you buy tools
let workshopObj = null;

let shopping = false, buying = false;
function atCounter() {
  if (!workshopObj || !player) return false;
  const [x,y] = workshopObj.userData.spot;
  return Math.hypot(player.x - x, player.y - y) <= 3.1;
}

const TERRA = new THREE.Color('#c46a4a'), TERRA_D = new THREE.Color('#a9553b');
function axeGeom() { return mergeGeometries([paint(at(box(0.06, 0.75, 0.06), 0, 0, 0), C.trunk, 0.05), paint(at(box(0.05, 0.16, 0.24), 0, 0.3, 0.1), C.iron, 0.05)]); }
// the tools of the castle: along the arm like the others. The ladder stands in front of you instead
const CASTLE_TOOLS = {
  shovel: () => mergeGeometries([paint(at(box(0.06, 0.8, 0.06), 0, 0, 0), C.trunk, 0.05), paint(at(box(0.22, 0.06, 0.06), 0, 0.3, 0), C.trunk, 0.05), paint(at(box(0.26, 0.32, 0.04), 0, -0.54, 0), C.iron, 0.05)]),
  trowel: () => mergeGeometries([paint(at(box(0.05, 0.2, 0.05), 0, 0, 0), C.trunk, 0.05), paint(at(box(0.16, 0.26, 0.03), 0, 0.24, 0), C.iron, 0.05)]),
  pulley: () => mergeGeometries([paint(at(new THREE.CylinderGeometry(0.025, 0.025, 2.2, 5), 0, 0.9, 0), C.trunk, 0.05), paint(at(new THREE.TorusGeometry(0.12, 0.03, 5, 10), 0, -0.1, 0), C.iron, 0.05)]),
  ladder: () => mergeGeometries([...[-1, 1].map(s => paint(at(box(0.07, 3.4, 0.07), s * 0.26, 0, 0), C.trunk, 0.05)), ...[0, 1, 2, 3, 4, 5, 6, 7].map(i => paint(at(box(0.5, 0.05, 0.05), 0, -1.5 + i * 0.42, 0), C.trunk, 0.05))]),
  oilcan: () => mergeGeometries([paint(at(new THREE.CylinderGeometry(0.06, 0.13, 0.22, 8), 0, 0, 0), C.iron, 0.05), paint(at(new THREE.CylinderGeometry(0.012, 0.03, 0.34, 5).rotateX(0.9), 0, 0.16, 0.16), C.iron, 0.05)]),
};
function pickaxeGeom() { return mergeGeometries([paint(at(box(0.06, 0.8, 0.06), 0, 0, 0), C.trunk, 0.05), paint(at(box(0.07, 0.12, 0.2), 0, 0.36, 0), C.iron, 0.05), ...[-1, 1].map(s => paint(at(box(0.055, 0.08, 0.26).rotateX(s * 0.3), 0, 0.325, s * 0.21), C.iron, 0.05))]); }
function hammerGeom() { return mergeGeometries([paint(at(box(0.06, 0.6, 0.06), 0, 0, 0), C.trunk, 0.05), paint(at(box(0.12, 0.12, 0.3), 0, 0.28, 0), C.iron, 0.05)]); }
async function buildWorkshop(st) {          // storybook smithy (tools/lowpoly.py workshop()), open side faces the square
  if (!st) return;
  const wb = await placeBuilding(st);
  workshopObj = wb.obj;
  workshopObj.userData.what = 'workshop';
  workshopObj.userData.spot = siteToIsland(st, 0, -3.2);
}
let leaveSheet = null;                       // what to put back when a sheet closes: a hat you only tried on, paint you only looked at
function closeShop() { shopping = false; $('shopSheet').hidden = true; const back = leaveSheet; leaveSheet = null; back?.(); }
// your bag: what you carry and what you've collected
function closeBag() { $('bagSheet').hidden = true; $('bagBtn').setAttribute('aria-expanded', 'false'); }
function openBag() {
  clearPanels();
  const me = WORLD.me, rows = [];
  function slot(image,name,value,hint,release){
    const li=document.createElement('li');
    li.innerHTML=hudIcon(image);
    const label=document.createElement('strong'),count=document.createElement('b'),detail=document.createElement('small');
    label.textContent=name;
    count.textContent=value;
    detail.textContent=hint;
    li.append(label,count,detail);
    if(release){
      const button=document.createElement('button');
      button.textContent='Let go';
      button.setAttribute('aria-label','Let go of '+name);
      button.onclick=release;
      li.append(button);
    }
    rows.push(li);
  }
  for(const [id,tool] of Object.entries(RULES.tools)){
    const owned=me.tools?.includes(id);
    slot(id==='axe'?'axe':'buildBtn',tool.name,owned?'Owned':'',(owned?'Ready to use':'Sold at the tool shop'));
  }
  for(const [id,tool] of Object.entries(GATE.tools))if(me.tools?.includes(id))slot('buildBtn',tool.name,'Owned',tool.what);
  if(castleOpen()&&!castleOver(WORLD.castle)){
    const c=WORLD.castle;
    slot('compass',GATE.secret,`${c.done} of ${c.count}`,`Stage ${c.stage}: ${stageNow().name}`,openCastle);
    Object.assign(rows[rows.length-1].querySelector('button'),{textContent:'See',ariaLabel:'See the tasks of the building site'});
  }
  if(me.stones)slot('stone','Stones',me.stones,'For the building site');
  for(const id of skatesOf(me)){
    const on=id===mySkates();
    slot('flower',RULES.skates[id].name,on?'On the ice':'Owned',on?'You wear them on the frozen lake':'Ice skates');
    if(!on)rows[rows.length-1].append(sheetButton('Wear',()=>{pickSkates(id);openBag()}));
    const img=document.createElement('img');img.src=`./assets/shops/skates_${id}.webp`;img.alt='';img.width=img.height=44;img.style.borderRadius='12px';
    rows[rows.length-1].querySelector('svg').replaceWith(img);
  }
  if(me.parked)for(const [id,r] of Object.entries(RULES.robots)){
    const off=me.parked.includes(id);
    if(!off&&!me.robots?.includes(id))continue;
    slot('flower',r.name,off?'Detached':'With you',off?'Waits until you take it along':r.what);
    const img=document.createElement('img');img.src=`./assets/shops/${id}.webp`;img.alt='';img.width=img.height=44;img.style.borderRadius='12px';
    rows[rows.length-1].querySelector('svg').replaceWith(img); rows[rows.length-1].append(detachButton(id,openBag));
  }
  for(const n of netsOf(me))slot('fish',n.name,'Owned',n===myNet()?'You fish with this one':'Choose it at the fishing hut');
  if(WORLD.orders){
    const open=WORLD.orders.list.filter(o=>!o.done),ready=open.filter(o=>canFill(me,o)).length;
    slot('compass','Orders of the day',`${3-open.length} of 3`,!open.length?`New ones in ${hoursText(WORLD.orders.left)}`:ready?`You can hand in ${ready}`:'See what the board asks for',openOrders);
    Object.assign(rows[rows.length-1].querySelector('button'),{textContent:'Read',ariaLabel:'Read the orders of the day'});
  }
  const wood=me.carrying==='wood';
  slot('log','Wood',wood?1:0,wood?'Deliver to the wood workshop':'Chop a tree');
  for(const [crop,n] of Object.entries(me.basket||{})){
    slot('flower',CROPS[crop].name,n,`Worth ${n*CROPS[crop].pay} coins at the tavern`);
    const img=document.createElement('img');img.src=`./assets/shops/crop_${crop}.webp`;img.alt='';img.width=img.height=44;img.style.borderRadius='12px';
    rows[rows.length-1].querySelector('svg').replaceWith(img);
  }
  if(me.eggs){
    slot('flower','Eggs',me.eggs,`Worth ${me.eggs*RULES.farm.pay} coins at the tavern`);
    const img=document.createElement('img');img.src='./assets/shops/egg.webp';img.alt='';img.width=img.height=44;img.style.borderRadius='12px';
    rows[rows.length-1].querySelector('svg').replaceWith(img);
  }
  for(const [good,n] of Object.entries(me.goods||{})){
    slot('flower',GOODS[good][2],n,`Worth ${n*pastureOf(good).pay} coins at the tavern`);
    const img=document.createElement('img');img.src=`./assets/shops/${good}.webp`;img.alt='';img.width=img.height=44;img.style.borderRadius='12px';
    rows[rows.length-1].querySelector('svg').replaceWith(img);
  }
  for(const [item,n] of Object.entries(shedOf(me,myGarden()?.g)||{})){
    if(item.startsWith('tree_')){
      slot('tree',treeName(item.slice(5))+' seeds',n,'Tap a stump to plant');
      continue;
    }
    slot('flower',item==='plot'?'Garden plot':(CROPS[item].fruit?'Plants: ':'Seeds: ')+CROPS[item].name.toLowerCase(),n,item==='plot'?'Place it with Build':fruitWaits(item)??'Plant them in your garden');
    const img=document.createElement('img');img.src=`./assets/shops/${item==='plot'?'garden':'crop_'+item}.webp`;img.alt='';img.width=img.height=44;img.style.borderRadius='12px';
    rows[rows.length-1].querySelector('svg').replaceWith(img);
  }
  if(WORLD.letters&&friends.homeOf(WORLD.id)){
    slot('chat','Letters',WORLD.unread||'',WORLD.unread?'New ones wait in your mailbox':'Your mailbox is empty');
    rows[rows.length-1].append(sheetButton('Go there',()=>{closeBag();friends.goMailbox(friends.homeOf(WORLD.id))}));
  }
  if(me.hats?.length){
    slot('flower','Hats',me.hats.length,me.hat?`You wear the ${RULES.hats[me.hat].name.toLowerCase()}`:'None on your head');
    const li=rows[rows.length-1],img=document.createElement('img');img.src=`./assets/shops/hat_${me.hat??me.hats[0]}.webp`;img.alt='';img.width=img.height=44;img.style.borderRadius='12px';
    li.querySelector('svg').replaceWith(img); li.append(sheetButton('Change',()=>openHats('hats')));
  }
  if(me.shoes?.length){
    slot('flower','Shoes',me.shoes.length,me.shoe?`You wear the ${RULES.shoes[me.shoe].name.toLowerCase()}`:'You wear your own boots');
    const li=rows[rows.length-1],img=document.createElement('img');img.src=`./assets/shops/shoes_${me.shoe??me.shoes[0]}.webp`;img.alt='';img.width=img.height=44;img.style.borderRadius='12px';
    li.querySelector('svg').replaceWith(img); li.append(sheetButton('Change',()=>openHats('shoes')));
  }
  if(WORLD.finds){
    const n=countOf(me.finds),lies=[...finds?.all.values()??[]].filter(f=>f.until>Date.now()).sort((a,b)=>b.until-a.until)[0];
    slot('compass','Special finds',n,lies?`Something lies ${whereIs(lies)}`:n?`Worth ${findWorth(me.finds)} coins at the tool shop`:'One turns up now and then');
    const li=rows[rows.length-1],kind=Object.keys(me.finds??{}).at(-1);
    if(kind){const img=document.createElement('img');img.src=`./assets/shops/treasure_${kind}.webp`;img.alt='';img.width=img.height=44;img.style.borderRadius='12px';li.querySelector('svg').replaceWith(img)}
    if(n||WORLD.myHome()?.shown?.length)li.append(sheetButton('See them',openFinds));
  }
  if(WORLD.shells&&shells){
    const n=countOf(me.shells),mine=Object.keys(SHELLS).filter(k=>me.shells[k]),lie=shells.all.length;
    slot('compass','Sea shells',n,lie?`${lie} lie on the beach, ${whereIs({x:shells.at[0],y:shells.at[1]})}`:`${mine.length} of ${Object.keys(SHELLS).length} kinds found`);
    const li=rows[rows.length-1],img=document.createElement('img');img.src=`./assets/shells/${mine.at(-1)??'fan_peach'}.webp`;img.alt='';img.width=img.height=44;img.style.borderRadius='12px';
    li.querySelector('svg').replaceWith(img); li.append(sheetButton('Collection',openShells));
  }
  slot('flower','Flowers',bouquet||0,bouquet?'Tap a friend to give':'Pick in a meadow');
  const fish=me.fish;
  if(!fish.length)slot('fish','Fish',0,'Try the fishing hut on the lake');
  for(const kind of new Set(fish.map(f=>f.name))){                            // one row for each kind: a full bag holds up to 24
    const same=fish.filter(f=>f.name===kind),pay=fishPay(kind),i=fish.findLastIndex(f=>f.name===kind);
    slot('fish',kind,same.length>1?same.length:same[0].size+' cm',`Worth ${pay} coin${pay>1?'s':''}${same.length>1?' each':''} at the tavern`,async(e)=>{
      e.target.disabled=true;
      try{await WORLD.releaseFish(i)}catch(error){e.target.disabled=false;return toast(error.message)}
      toast(`Splash! The ${kind} swims away.`); openBag();
    });
  }
  if (fishLog.n) slot('fish','Fishing record',fishLog.n,`Fish caught${fishLog.best ? `, biggest a ${fishLog.best.size} cm ${fishLog.best.name}` : ''}`);
  $('bagList').replaceChildren(...rows);
  $('bagSheet').hidden = false; $('bagBtn').setAttribute('aria-expanded', 'true');
}
$('bagBtn').addEventListener('click', () => ($('bagSheet').hidden ? openBag() : closeBag()));
$('bagClose').addEventListener('click', closeBag);
function openShop() {
  if (!atCounter()) return;
  clearPanels();
  shopping = true;
  renderStock();
  $('shopSheet').hidden = false;
}
function renderStock() {
  menuTitle($('shopTitle'), `Tool shop   ·   ${WORLD.me.coins} coins`);
  const stages = castleOpen() ? GATE.stages.slice(0, WORLD.castle.stage).map(o => o.tool).reverse() : [];                   // the building site's: the newest first
  $('shopList').replaceChildren(...[...Object.entries(RULES.tools), ...stages.map(id => [id, GATE.tools[id]])].map(([id, t]) => {
    const owned = WORLD.me.tools?.includes(id), buy = async () => {
      if (!shopping || buying || !atCounter() || WORLD.me.tools?.includes(id) || WORLD.me.coins < t.price) return;
      buying = true;
      renderStock();
      try {
        const coins = await (GATE.tools[id] ? WORLD.buyCastleTool(id).then(() => WORLD.me.coins) : WORLD.buyTool(id));
        if (coins == null) return toast('Purchase unavailable. Check your balance and try again.');
        refreshHud();
        toolShop?.kick();                                                  // the clockwork sign whirls
        act(player, 'cheer', 1.2);
        holdTool(player, id, 2);
        toast(`${t.name} added to your bag. ${t.what}.`);
      } catch (error) {
        console.warn('Workshop purchase', error);
        toast('Check your bag and balance before retrying.');
      } finally {
        buying = false;
        if (shopping) renderStock();
      }
    };
    const button = owned ? sheetButton('Owned', buy, true) : buyButton('Buy', t.price, WORLD.me.coins, buy);
    button.disabled ||= buying;
    button.setAttribute('aria-label', t.name + ' · ' + button.textContent);
    return sheetRow(GATE.tools[id] ? id : null, t.name, t.what, button);
  }), ...(WORLD.finds ? [sheetRow('treasure_key', 'Special finds', countOf(WORLD.me.finds) ? `The shop pays ${findWorth(WORLD.me.finds)} coins for what is in your bag.` : 'The shop buys special things you find on the island.', sheetButton('Your finds', openFinds))] : []));
}
// Trying things on: on an upright phone the sheet moves to the lower half, and what you look at stands above it.
function peek(on) {
  const sheet = $('shopSheet');
  sheet.classList.toggle('peek', on);
  picture.sheet = on && innerHeight > innerWidth ? Math.round(innerHeight - sheet.getBoundingClientRect().top) : 0;
  fitView();
}
const peeking = () => !$('shopSheet').hidden && $('shopSheet').classList.contains('peek');
function lookAtHome({ b, st }) {                                            // the whole front, a little from the side
  const far = Math.max(12, [3.4, 3.6, 4.4, 5.6, 5.8][b.level - 1] / (Math.tan(camera.fov * Math.PI / 360) * Math.min(1.3, camera.aspect))), up = 0.32, y = st.level + [1.8, 2.4, 3, 3.2, 3.8][b.level - 1];
  const trees = [...treeById.values()].filter(({ sl }) => !sl.hidden).map(({ sl }) => [sl.x - st.x, sl.y - st.y]);
  const free = (a) => Math.min(9, ...trees.map(([x, y]) => { const along = x * Math.sin(a) - y * Math.cos(a); return along < 0 || along > far + 3 ? 9 : Math.abs(x * Math.cos(a) + y * Math.sin(a)); }));   // how far the nearest tree stands from the line of sight
  const a = [-0.35, 0.35, 0, -0.7, 0.7].map(t => st.yaw + t).reduce((best, t) => (free(t) > free(best) + 0.5 ? t : best));
  playerView(); camMode = 'free';
  controls.target.set(st.x, y, -st.y);
  camera.position.set(st.x + Math.sin(a) * Math.cos(up) * far, y + Math.sin(up) * far, -st.y + Math.cos(a) * Math.cos(up) * far); controls.update();
}
function lookAtMe(feet = false, turn = true) {                              // your face (or your feet), your back to the shop: you turn to where it is open in front of you
  const { x, y, yaw } = player, open = (a) => [2, 3.5, 5, 6.5].filter(d => !blocked(x + Math.sin(a) * d, y - Math.cos(a) * d, groundAt(x, y))).length;
  if (turn) player.yaw = [0, Math.PI, Math.PI / 2, -Math.PI / 2].map(t => yaw + t).reduce((best, a) => (open(a) > open(best) ? a : best));
  playerView(); camMode = 'free'; player.tag.visible = false;
  const a = player.yaw + 0.3, far = feet ? 4.2 : 6, p = player.obj.position;
  controls.target.set(p.x, p.y + (feet ? 0.45 : 1.35), p.z);
  camera.position.set(p.x + Math.sin(a) * far, p.y + (feet ? 1.9 : 2.1), p.z + Math.cos(a) * far); controls.update();
}
// The tailor, Bobbin & Brass
function visitTailor() {
  if (!tailor) return toast('The tailor is closed right now.');
  task = { kind: 'tailor', at: tailor.obj.userData.spot, near: 1.4 };
  playerView();
  player.walkTo(...task.at);
}
const atTailor = () => !!tailor && !!player && Math.hypot(player.x - tailor.obj.userData.spot[0], player.y - tailor.obj.userData.spot[1]) <= 3.1;
function openTailor() {
  tailor.kick();
  if (WORLD.me.hats) return openHats();
  showSheet('Bobbin & Brass', [sheetRow('hat_straw', 'Hats', 'On sale soon.')]);
}
// what the tailor sells, one kind at a time: hats, shoes, ice skates; away from the shop it shows only what you own
const WARDROBE = {
  hats: { label: 'Hats', rules: RULES.hats, own: 'hats', worn: 'hat', on: 'on your head', off: 'Hat off.', picture: 'hat_', title: 'Your hats', buy: (id) => WORLD.buyHat(id), wear: (id) => WORLD.wearHat(id), yours: (n) => `${n} is yours. It suits you!`, head: ['Every hat fits every villager', 'Switch, and your hats come along.'] },
  shoes: { label: 'Shoes', rules: RULES.shoes, own: 'shoes', worn: 'shoe', on: 'on your feet', off: 'Back in your own boots.', picture: 'shoes_', title: 'Your shoes', buy: (id) => WORLD.buyShoes(id), wear: (id) => WORLD.wearShoes(id), yours: (n) => `${n}: yours. They suit you!`, head: ['Every pair fits every villager', 'Switch, and your shoes come along.'] },
};
let openKind = null;                                                       // what the sheet shows now
function openHats(kind) {
  const me = WORLD.me, selling = atTailor();
  if (!(kind in WARDROBE) && kind !== 'skates') kind = selling && ice?.frozen && !skatesOf(me).length ? 'skates' : 'hats';      // the lake is frozen and you have no skates: those first
  if (kind === 'shoes' && !me.shoes) kind = 'hats';
  const same = peeking() && openKind === kind, feet = kind !== 'hats', top = same ? $('shopSheet').scrollTop : 0, rows = [];
  openKind = kind;
  const show = (more) => { const w = { hat: me.hat, shoe: me.shoe, ...more }; return dress(player, me.look, w.hat, w.shoe).catch(e => console.warn('Clothes could not load', e)); };
  if (selling) {
    const tabs = document.createElement('span');
    tabs.className = 'kinds'; tabs.setAttribute('role', 'group'); tabs.setAttribute('aria-label', 'What the tailor sells');
    tabs.append(...[['hats', 'Hats'], ...(me.shoes ? [['shoes', 'Shoes']] : []), ['skates', 'Ice skates']].map(([id, label]) => {
      const b = sheetButton(label, () => { show(); openHats(id); }); b.setAttribute('aria-pressed', String(id === kind)); return b;
    }));
    const row = sheetRow(null, 'What are you looking for?', ''); row.lastChild.append(tabs); rows.push(row);
    if (kind === 'hats' && WORLD.shells && me.shellPick) rows.push(sheetRow(shellPic('fan_peach'), 'Sea shells', `The tailor sews with them: ${RULES.shells.full} coins for a full collection, and a few for spares.`, sheetButton('Sell shells', openShells)));
  }
  if (kind === 'skates') {
    rows.push(sheetRow(null, 'Ice skates', `Any pair takes you over the frozen lake. Soup spoons wobble, royal steamers fly.${ice?.frozen ? ' It is frozen now!' : ''}`), ...Object.entries(RULES.skates).map(([id, S]) => {
      const mine = me.tools?.includes(id), on = mySkates() === id, short = S.price - me.coins;
      return sheetRow('skates_' + id, S.name + (on ? ' · yours, you wear them' : mine ? ' · yours' : ` · ${S.price} coins`), S.what + '.', ...(on ? [] : mine ? [sheetButton('Wear', () => { pickSkates(id); toast(`${S.name} it is, next time you are on the ice.`); openHats('skates'); })]
        : [sheetButton(short > 0 ? `Need ${short} more` : 'Buy', (e) => gardenDo(e, async () => { if (await WORLD.buyTool(id) == null) throw new Error('That didn\'t go through. Try again.'); pickSkates(id); }, () => { tailor?.kick(); act(player, 'cheer', 1.2); WORLD.sendAct('cheer'); toast(`${S.name}: yours! ${ice?.frozen ? 'Off to the frozen lake!' : 'Now wait for winter!'}`); openHats('skates'); }), short > 0)]));
    }));
  } else {
    const K = WARDROBE[kind], put = (work, said) => (e) => gardenDo(e, async () => { await work(); await show(); }, () => { lastSent = ''; toast(said); openHats(kind); });
    rows.push(sheetRow(null, ...K.head, sheetButton('Switch villager', async () => { closeShop(); await editProfile(); openHats(kind); })));
    for (const [id, h] of Object.entries(K.rules)) {
      const mine = me[K.own].includes(id), on = me[K.worn] === id;
      if (!selling && !mine) continue;
      rows.push(sheetRow(K.picture + id, h.name + (on ? ` · ${K.on}` : mine ? ' · yours' : ` · ${h.price} coins`), h.what + '.', ...(on ? [sheetButton('Take off', put(() => K.wear(null), K.off))]
        : mine ? [sheetButton('Wear', put(() => K.wear(id), `${h.name} on.`))]
        : [sheetButton('Try on', () => { show({ [K.worn]: id }); toast(`${h.name}: only trying ${kind === 'hats' ? 'it' : 'them'} on.`); }),
          buyButton('Buy', h.price, me.coins, put(async () => { await K.buy(id); tailor?.kick(); act(player, 'cheer', 1.2); WORLD.sendAct('cheer'); }, K.yours(h.name)))])));
    }
  }
  const turn = !peeking();
  if (!turn) leaveSheet = null;
  if (!same) lookAtMe(feet, turn);                                         // hats: your face, shoes: your feet
  showSheet(selling ? `Bobbin & Brass   ·   ${me.coins} coins` : WARDROBE[kind].title, rows);
  peek(true); leaveSheet = () => { peek(false); player.tag.visible = true; show(); playerView(); };
  $('shopSheet').scrollTop = top;                                          // stay where you were
}
$('shopClose').addEventListener('click', closeShop);
// paint for your home: tap a colour and the house shows it, pay to keep it
function openPaint(h, pick = {}) {
  const { b } = h, P = RULES.paint, me = WORLD.me, seen = { ...b, ...pick };
  const rows = ['door', 'roof'].map(part => {
    const { name, price, home } = P[part], now = b[part] ?? null, want = seen[part] ?? null;
    if (b.level < home) return sheetRow(null, name, `A ${RULES.homes[0].name.toLowerCase()} has no tiled roof. From level ${home} on you can paint it.`);
    const row = sheetRow(null, `${name} · ${price} coins`, want === now ? 'Tap a colour to see it on your house.' : want ? 'Only a look so far. Your friends see it once it is painted.' : 'The way it was built, free.',
      ...(want === now ? [] : [(want ? (go) => buyButton('Paint', price, me.coins, go) : (go) => sheetButton('Take it off', go))((e) => gardenDo(e, () => WORLD.paintHome(part, want), () => {
        holdTool(player, 'hammer', 1.5); act(player, 'cheer', 1.2); WORLD.sendAct('cheer'); toast(want ? 'Freshly painted!' : 'Back to how it was built.');
        const rest = { ...pick }; delete rest[part]; openPaint(h, rest);
      }))]));
    const pots = document.createElement('span');
    pots.className = 'pots'; pots.setAttribute('role', 'group'); pots.setAttribute('aria-label', name);
    pots.append(...[[null, 'As it was built'], ...Object.keys(P.colors).map(c => [c, c[0].toUpperCase() + c.slice(1)])].map(([c, label]) => {
      const pot = sheetButton('', () => openPaint(h, { ...pick, [part]: c }));
      pot.title = label; pot.setAttribute('aria-label', label); pot.setAttribute('aria-pressed', String(c === want));
      if (c) pot.style.setProperty('--pot', P.colors[c]); else pot.textContent = '✦';
      return pot;
    }));
    row.lastChild.append(pots);
    return row;
  });
  if (peeking()) leaveSheet = null; else lookAtHome(h);                       // from one colour to the next nothing flips back
  showSheet(`Paint your home   ·   ${me.coins} coins`, rows);
  h.model?.paint(paintOf(seen));
  peek(true); leaveSheet = () => { peek(false); h.model?.paint(paintOf(h.b)); playerView(); };
}
// a home's sheet: what it is, what the next level looks like and costs, and taking it down
function openHome(h) {
  shopping = false;
  clearPanels();
  const { b } = h, now = RULES.homes[b.level - 1], next = RULES.homes[b.level], mine = b.owner === WORLD.id;
  const look = designOf(b), row = (picture, ...rest) => sheetRow(picture || null, ...rest), button = sheetButton;
  const who = mine ? 'Your home' : `${possessive(ownerName(b.owner))} home`;
  menuTitle($('shopTitle'), `${who}   ·   level ${b.level} of ${RULES.homes.length}`);
  const unlocks = { [RULES.garden.robot.home]: PIP, [RULES.robots.lug.home]: 'Lug', [RULES.robots.gust.home]: 'Gust' };
  const rows = [row(look.model, look.name ? `${now.name}: ${look.name}` : now.name, building(h) ? 'The builders are busy. Come back in a moment.' : look.what ?? now.what)];
  if (mine && WORLD.stamina != null && WORLD.sleepLevel()) {
    const fresh = WORLD.stamina >= RULES.stamina.full - 1;
    rows.push(row(0, 'Your bed', `${fresh ? 'You are not tired.' : `Stamina ${Math.floor(WORLD.stamina)} of ${RULES.stamina.full}.`} Sleep is free and fills you up in ${WORLD.fillSeconds('sleep')} seconds at most.`, ...(fresh ? [] : [button('Sleep', () => goSleep(h))])));
  }
  if (mine && next) {
    const coins = next.coins - WORLD.me.coins, wood = next.wood - WORLD.village.wood, blocks = stoneOpen() ? next.stone ?? 0 : 0, stone = blocks - (WORLD.village.stone ?? 0);
    const up = button('Upgrade', async (e) => {
      e.disabled = true;
      try {
        await WORLD.upgradeHome(b.id);
        closeShop();
        await showHome(h);
        holdTool(player, 'hammer', 3);
        WORLD.sendAct('cheer');
        toast(`The builders start on your ${next.name.toLowerCase()}. It takes about ${RULES.buildMs / 1000} seconds.`);
        refreshHud();
      } catch (err) { e.disabled = false; toast(err.message); }
    });
    up.classList.add('buy'); up.disabled = building(h) || coins > 0 || wood > 0 || stone > 0;
    const need = listed([coins > 0 && `${coins} more coins`, wood > 0 && `${wood} more wood`, stone > 0 && `${stone} more stone from the quarry`].filter(Boolean));
    const designs = designsOf(b.level + 1).length;
    rows.push(row(designs > 1 ? `home${b.level + 1}_surprise` : designOf(b, b.level + 1).model, `Next: ${next.name}`, `${next.what}.${designs > 1 ? ` One of ${designs} designs, yours is a surprise.` : ''} Costs ${blocks ? `${next.coins} coins, ${next.wood} village wood and ${blocks} stone` : `${next.coins} coins and ${next.wood} village wood`}.${need ? ` You need ${need}.` : ''}${unlocks[b.level + 1] ? ` Then you can buy ${unlocks[b.level + 1]} at the robot store.` : ''}`, up));
  }
  if (mine && WORLD.me.hats) rows.push(row(0, 'Paint', `A new colour for the door and shutters, ${RULES.paint.door.price} coins${b.level >= RULES.paint.roof.home ? `, or the roof, ${RULES.paint.roof.price} coins` : ''}.`, button('Choose colours', () => openPaint(h), building(h))));       // hats and paint came to the database together
  if (mine && WORLD.finds) { const n = b.shown?.length ?? 0; rows.push(row(0, 'Your finds', n ? `${n} of ${Object.keys(FINDS).length} special things stand in front of your home.` : 'Show special things you found in front of your home, so friends can see them.', button('Choose', openFinds))); }
  if (mine) rows.push(row(0, 'Move away', `Take this home down. You get ${homeRefund(b)} coins back.`, button('Take down', async (e) => {
    if (e.textContent === 'Take down') { e.textContent = 'Yes, take it down'; return; }
    const before = WORLD.me.coins, coins = await WORLD.removeBuilding(b.id);
    closeShop();
    if (coins == null) return toast('That didn\'t go through. Try again.');
    removeHome(b.id);
    toast(`Your home is gone. +${coins - before} coins.`);
    refreshHud();
  })));
  $('shopList').replaceChildren(...rows);
  $('shopSheet').hidden = false;
}
function holdTool(w, kind, secs) {            // show the tool in your hand for a while
  if (!w.held) { w.held = {}; }
  if (!w.held[kind]) { w.held[kind] = new THREE.Mesh({ axe: axeGeom, hammer: hammerGeom, pickaxe: pickaxeGeom, ...CASTLE_TOOLS }[kind](), MAT); (kind === 'ladder' ? w.obj : w.parts.arm_R || w.obj).add(w.held[kind]); w.held[kind].position.set(0, -0.6, 0.12); w.held[kind].rotation.x = 1.4;
    if (kind === 'ladder') { w.held[kind].position.set(0, 1.55, 0.62); w.held[kind].rotation.x = 0.16; }          // it leans against the wall while you climb
    if (kind === 'shovel') w.held[kind].rotation.x = -0.25;
  }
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
  const place = { name, x: px, y: py, hidden: !!opts.hidden, clue: opts.clue, group: opts.group ?? 'Around the island' };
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
    if (storeObj) addPlace('Wood workshop', ...storeObj.userData.spot, { stone: false, group: 'Shops' });
    if (workshopObj) addPlace('Tool shop', ...workshopObj.userData.spot, { stone: false, group: 'Shops' });
    if (barObj) addPlace('Tavern', ...barObj.userData.spot, { stone: false, group: 'Shops' });
    if (greenhouse) addPlace('Greenhouse', ...greenhouse.obj.userData.spot, { stone: false, group: 'Shops' });
    if (robotStore) addPlace('Robot store', ...robotStore.obj.userData.spot, { stone: false, group: 'Shops' });
    if (tailor) addPlace('Tailor', ...tailor.obj.userData.spot, { stone: false, group: 'Shops' });
    if (fishHut) addPlace('Fishing hut', ...fishHut.obj.userData.spot, { stone: false, group: 'Shops' });
    if (orderBoard) addPlace('Order board', ...orderBoard.obj.userData.spot, { stone: false });
    if (farm) addPlace('Chicken farm', ...farm.obj.userData.spot, { stone: false, group: 'Farms' });
    fieldPlace();
    if (quarry) addPlace('Quarry', ...quarry.obj.userData.spot, { stone: false });
    if (castle) { addPlace('Building site', ...castle.obj.userData.spot, { stone: false }); PLACES.at(-1).castle = true; if (WORLD?.castle) renamePlace(WORLD.castle); }
    for (const { st, shop } of pastures) addPlace(st.place, ...shop.obj.userData.spot, { stone: false, group: 'Farms' });
    if (ice?.frozen && !PLACES.some(p => p.name === SKATING)) addPlace(SKATING, ...RINK, { stone: false });
    if (market) addPlace('Farmers market', ...siteToIsland(MARKET, 0, -11), { stone: false, group: 'Farms' });
    if (bonfire) addPlace(BONFIRE.name, ...siteToIsland(BONFIRE, 0, -5), { stone: false });
    if (bridge) addPlace('Bridge', ...siteToIsland(BR.BRIDGE, 0, -11), { stone: false });
    if (lanternTree) addPlace('Lantern tree', TREE.x - 7, TREE.y + 5, { stone: false });
    return;
  }
  const T = tavernB.obj;
  addPlace('Village square', ...siteToIsland(SQUARE.site, 0, -10));   // at the edge, clear of the big tree's roots
  addPlace('Tavern', ...localToIsland(T, -1.2, -7));
  addPlace(STREET + ' (building plots)', ...districtXY(-4, 0));
  if (storeObj) addPlace('Wood workshop', ...storeObj.userData.spot, { stone: false });
  if (workshopObj) addPlace('Tool shop', ...workshopObj.userData.spot, { stone: false });
  for (const b of bridges) addPlace('Bridge', ...freeSpot(b.x + Math.cos(b.rot * Math.PI / 180) * 7.5, b.y + Math.sin(b.rot * Math.PI / 180) * 7.5));
  for (const f of fishingSpots) addPlace('Fishing spot', f.stand[0] - Math.cos(f.a) * 5.7, f.stand[1] - Math.sin(f.a) * 5.7);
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
// The list in groups, what is yours first. Your home and your farm are worked out when the list opens, so they are right after moving, buying or giving up.
const PLACE_GROUPS = ['Yours', 'Shops', 'Farms', 'Around the island'], MINE_FIRST = ['My home', 'My garden'];
function placeGroups() {
  const home = myHome(), mine = WORLD.farm ? 'Chicken farm' : pastures.find(p => p.st.animal === WORLD.pasture?.id)?.st.place;
  const all = PLACES.map(pl => (pl.name === mine ? { ...pl, label: 'My ' + mine.toLowerCase(), group: 'Yours' } : pl));
  if (home) { const [x, y] = freeSpot(...homeDoor(home)); all.push({ name: 'My home', x, y, group: 'Yours' }); }
  const rank = (pl) => (MINE_FIRST.indexOf(pl.name) + 1) || (pl.name === 'My field' ? 9 : 5);       // home, garden, farm, field
  return PLACE_GROUPS.map(name => [name, all.filter(pl => pl.group === name).sort((a, b) => (name === 'Yours' ? rank(a) - rank(b) : 0))]).filter(([, list]) => list.length);
}
const yoursInPlaces = () => placeGroups().filter(([name]) => name === 'Yours').flatMap(([, list]) => list.map(pl => pl.label ?? pl.name));      // for the test modes
function openPlaces() {
  clearPanels();
  const list = $('placeList');
  const heading = (name) => { const li = document.createElement('li'); li.className = 'group'; li.textContent = name; return li; };
  list.replaceChildren(...placeGroups().flatMap(([name, places]) => [heading(name), ...places.map(pl => {
    const li = document.createElement('li');
    if (pl.hidden) {
      li.append('??? Something hidden (explore to find it)');
      const hb = document.createElement('button'); hb.textContent = 'Hint';
      hb.addEventListener('click', () => { closePlaces(); caveHint(pl); });
      li.append(hb);
      return li;
    }
    li.append(`${pl.label ?? pl.name} · ${Math.round(Math.hypot(pl.x - player.x, pl.y - player.y))} m`);
    const two = document.createElement('span'); two.className = 'two';
    const walk = document.createElement('button'); walk.textContent = 'Walk';
    walk.addEventListener('click', () => {
      closePlaces();
      if (pl.name === 'Tool shop' && workshopObj) {
        task = { kind: 'workshop', at: workshopObj.userData.spot, near: 1.4 };
        playerView();
        player.walkTo(...task.at);
      } else if (pl.name === 'Greenhouse') visitGreenhouse();
      else if (pl.name === 'Robot store') visitRobots();
      else if (pl.name === 'Tailor') visitTailor();
      else if (pl.name === 'Chicken farm') visitFarm();
      else if (pl.name === 'Order board') visitBoard();
      else goTo(pl.x, pl.y);
    });
    const tp = document.createElement('button'); tp.textContent = 'Teleport';
    tp.addEventListener('click', () => { closePlaces(); teleport(pl.x, pl.y, pl.label ?? pl.name, pl.group === 'Yours'); });
    two.append(walk, tp); li.append(two);
    return li;
  })]));
  $('placeSheet').hidden = false;
  $('placesBtn').setAttribute('aria-expanded', 'true');
}
$('placesBtn').addEventListener('click', () => ($('placeSheet').hidden ? openPlaces() : closePlaces()));
function teleport(x, y, name, mine = false) {
  if (WORLD.me.carrying) return toast('A log is too heavy to teleport with. Take it to the wood workshop first.');
  stopFishing();
  endRide();
  const fade = $('fade');
  fade.style.opacity = 1;
  setTimeout(() => {
    task = null; player.target = null; player.path = [];
    player.x = x; player.y = y; player.yS = null; player.v = null; player.place();
    playerView();
    WORLD.sendPos({ x: +x.toFixed(2), y: +y.toFixed(2), yaw: +player.yaw.toFixed(2), carrying: !!player.carrying });
    fade.style.opacity = 0;
    act(player, 'cheer', 1.0);
    toast(`Welcome to ${mine ? name.replace('My', 'your') : 'the ' + name.toLowerCase()}.`);
  }, 320);
}

// ---------------------------------------------------------------- fishing (site/fishing.js): ten seconds from the cast to the fish
const fishing = createFishing({ scene, kit: WATER_KIT, ring: WATER_LIFE.ring, headOf, say });
const fishLog = (() => { try { return JSON.parse(localStorage.getItem('together.fish')) || { n: 0, best: null }; } catch { return { n: 0, best: null }; } })();      // your record, kept in this browser; the fish themselves are WORLD.me.fish
const bagFull = () => WORLD.me.fish.length >= fishBag(WORLD.me), sellFirst = () => toast(`Your bag is full: ${fishBag(WORLD.me)} fish. The tavern buys them.`);
const atSpot = (i) => [player, ...peers.values()].find(w => w && w.fishSpot === i && fishing.of(w));     // who fishes there
function goFishing(want) {                 // to the spot you tapped, or the free one that is nearer
  if (WORLD.me.carrying) return toast('Put the wood in the wood workshop first, then come fishing.');
  if (fishing.of(player)) return;
  if (bagFull()) return sellFirst();
  const far = (i) => Math.hypot(fishingSpots[i].stand[0] - player.x, fishingSpots[i].stand[1] - player.y);
  const inUse = (i) => [...peers.values()].some(w => w && Math.hypot(w.x - fishingSpots[i].stand[0], w.y - fishingSpots[i].stand[1]) < 0.9);      // a friend just stands there: you can't get past
  const free = fishingSpots.map((_, i) => i).filter(i => !atSpot(i)).sort((a, b) => inUse(a) - inUse(b) || (b === want) - (a === want) || far(a) - far(b));
  if (!free.length) return toast('Both fishing spots are taken. One is free again in a few seconds.');
  task = { kind: 'fishing', spot: free[0], at: fishingSpots[free[0]].stand, near: 0.8 };
  player.walkTo(...task.at);
}
// Gill & Gear also sells nets. You fish with your best one, or with the one you chose at the hut (kept in this browser).
// Ice skates: any pair will do. You wear the one you chose last, or the dearest you have.
const skatesOf = (me) => Object.keys(RULES.skates).filter(id => me?.tools?.includes(id)), skatesFrom = () => Math.min(...Object.values(RULES.skates).map(s => s.price));
let skatesPick = null; try { skatesPick = localStorage.getItem('together.skates'); } catch { /* fine */ }
const mySkates = () => { const mine = skatesOf(WORLD.me); return mine.includes(skatesPick) ? skatesPick : mine.at(-1) ?? null; };
function pickSkates(id) { skatesPick = id; lastSent = ''; if (!/demo=/.test(location.search)) try { localStorage.setItem('together.skates', id); } catch { /* fine */ } }
let netPick = null; try { netPick = localStorage.getItem('together.net'); } catch { /* fine */ }
const myNet = () => { const mine = netsOf(WORLD.me); return mine.find(n => n.id === netPick) ?? mine.at(-1); };
function pickNet(id) { netPick = id; if (!/demo=fish/.test(location.search)) try { localStorage.setItem('together.net', id); } catch { /* fine */ } }
function visitHut() {
  if (WORLD.me.carrying) return toast('Put the wood in the wood workshop first, then come fishing.');
  task = { kind: 'fishhut', at: fishHut.obj.userData.spot, near: 1.4 };
  playerView();
  player.walkTo(...task.at);
}
function openHut() {
  const me = WORLD.me, mine = netsOf(me), { nets } = RULES.fishing;
  const buy = (n) => buyButton('Buy', n.price, me.coins, (e) => gardenDo(e, async () => {
    if (await WORLD.buyTool(n.id) == null) throw new Error(WORLD.online ? 'The nets aren\'t on sale yet. Try again later.' : 'That didn\'t go through. Try again.');
  }, () => { pickNet(n.id); fishHut.kick(); act(player, 'cheer', 1.2); WORLD.sendAct('cheer'); toast(`The ${n.name.toLowerCase()} is yours. You fish with it from now on.`); openHut(); }));
  showSheet(`Gill & Gear   ·   ${me.coins} coins`, [
    sheetRow('fishhut', 'Go fishing', mine.length ? `With your ${myNet().name.toLowerCase()}, from one of the two spots.` : 'The rods at the two spots are free to use.', sheetButton('Fish', () => { closeShop(); goFishing(); })),
    ...nets.map((n, i) => {
      const own = mine.includes(n), open = !i || mine.includes(nets[i - 1]);
      return sheetRow('fish' + n.id, `${n.name} · ${own ? 'yours' : `level ${i + 1}`}`, `${n.what}.${own || open ? '' : ` ${n.price} coins, after the ${nets[i - 1].name.toLowerCase()}.`}`,
        ...(own ? (mine.length > 1 ? [sheetButton(n === myNet() ? 'In use' : 'Use', () => { pickNet(n.id); openHut(); }, n === myNet())] : []) : open ? [buy(n)] : []));
    }),
  ]);
}
// The same show for you and for friends. What a friend sends is checked: a wrong number must not break your game.
function showFishing(w, spot, { fish, size, net, more }, done) {
  const f = fishingSpots[spot], known = RULES.fishing.nets.find(n => n.id === net), rest = known && Array.isArray(more) ? more.slice(0, known.brings[1] - 1) : [];
  const caught = [[fish, size], ...rest].map(c => ({ fish: c?.[0], size: Math.round(c?.[1]) }));
  if (!f || !caught.every(c => FISH[c.fish] && c.size > 0 && c.size < 200)) return;
  w.fishSpot = spot;
  fishing.start(w, { bob: f.bob, stand: f.stand, level: f.level ?? groundAt(...f.bob) + 0.1, caught, net: known?.id, done });
}
let casting = false;                       // asking which fish will bite
async function startFishing(i) {
  const f = fishingSpots[i];
  if (!f || casting) return;
  if (WORLD.me.carrying) return toast('Put the wood in the wood workshop first, then come fishing.');
  if (Math.hypot(player.x - f.stand[0], player.y - f.stand[1]) > 0.9) return toast('Walk up to the fishing spot.');
  if (atSpot(i)) return toast('Someone was quicker. Try the other fishing spot.');
  if (bagFull()) return sellFirst();
  player.yaw = Math.atan2(Math.cos(f.a), -Math.sin(f.a));
  let hooked = null;
  casting = true;
  try { hooked = await WORLD.castLine(myNet()?.id); } catch (e) { return toast(e.message); } finally { casting = false; }
  const all = (hooked || []).map(h => ({ fish: FISH.findIndex(k => k.name === h.name), size: h.size }));
  if (!all.length) return toast('That didn\'t go through. Try again.');
  if (task || Math.hypot(player.x - f.stand[0], player.y - f.stand[1]) > 0.9 || atSpot(i)) return;       // you walked on, or a friend was quicker
  const show = { ...all[0], net: myNet()?.id, more: all.slice(1).map(c => [c.fish, c.size]) };            // friends with an older game still see the first fish
  WORLD.sendAct('fish', { spot: i, ...show });
  showFishing(player, i, show, () => caughtFish(all));
  refreshHud();
}
function stopFishing() {
  if (!fishing.of(player)) return;
  fishing.stop(player); WORLD.sendAct('stopfish');
}
// '34 cm trout and 20 cm perch', or '9 perch and 2 trout' for a whole shoal
function fishText(fish, a = '') {
  if (fish.length < 3) return fish.map(f => `${a}${f.size} cm ${f.name}`).join(' and ');
  return FISH.map(k => [fish.filter(f => f.name === k.name).length, k.name]).filter(([n]) => n).map(([n, name]) => `${n} ${name}`).join(' and ');
}
async function caughtFish(all) {
  const named = all.map(({ fish, size }) => ({ name: FISH[fish].name, size })), text = fishText(named), pay = fishWorth(named);
  const big = named.reduce((a, b) => (b.size > a.size ? b : a)), best = !fishLog.best || big.size > fishLog.best.size;
  act(player, 'cheer', 1.6); say(player, text + '!'); fishHut?.kick();
  WORLD.sendAct('catch', { text: text + '!' });
  const landed = WORLD.landFish().catch(() => false);
  fishLog.n += all.length;
  delete fishLog.bag;                                                      // from before the tavern bought fish
  if (best) fishLog.best = big;
  if (!/demo=fish/.test(location.search)) try { localStorage.setItem('together.fish', JSON.stringify(fishLog)); } catch { /* fine */ }
  if (!await landed) return toast(all.length > 1 ? 'They slipped through the net. Try again.' : `The ${big.name} slipped out of your hands. Try again.`);
  toast(`You caught ${fishText(named, 'a ')}!${best && fishLog.n > all.length ? ' Your biggest yet!' : ''} ${bagFull() ? `Your bag is full, worth ${fishWorth(WORLD.me.fish)} coins at the tavern.` : `Worth ${pay} coin${pay > 1 ? 's' : ''} at the tavern.`}`);
  refreshHud();
}

function playTick(dt) {
  pointersUpdate(dt);
  smokeUpdate(dt);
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
  if (!player || !WORLD.me) return;
  staminaTick();
  cravingTick(dt);
  digTick(dt);
  if (quarry) document.body.classList.toggle('at-quarry', Math.hypot(player.x - QUARRY.x, player.y - QUARRY.y) < 20);
  if (task?.to && (!player.acting || player.acting.loop)) {   // on the way to a friend: stop in front of them (you can't stand where they stand), follow if they move
    const w = task.to, d = Math.hypot(w.x - player.x, w.y - player.y);
    if (peers.get(w.netId) !== w) { task = null; player.target = null; player.path = []; toast(`${w.name || 'Your friend'} just left.`); }
    else if (d < 1.3) { if (player.acting) player.stopActing(); player.target = null; player.path = []; task.at = [w.x, w.y]; }
    else if (Math.hypot(w.x - task.at[0], w.y - task.at[1]) > Math.max(1, d * 0.25)) { task.at = [w.x, w.y]; player.walkTo(w.x, w.y); }
  }
  if (task && !player.acting && !player.target && !player.path?.length) {
    const d = Math.hypot(player.x - task.at[0], player.y - task.at[1]);
    const tk = task; task = null;
    if (d < tk.near + 1.5) doTask(tk); else toast('Couldn\'t get there. Try another spot.');
  }
  if (growing.size && (growT += dt) > 0.1) { growT = 0; growTrees(); }
  if ((regrowT += dt) > 5) { regrowT = 0; regrowTrees(); regrowFlowers(); }
  // Every message counts, once for you and once for each friend who gets it, and the database's plan has a limit (2 million a month).
  if ((sendT += dt) > SEND.every) {
    heartT += sendT; trackT += sendT; sendT = 0;
    const msg = { x: +player.x.toFixed(2), y: +player.y.toFixed(2), yaw: +player.yaw.toFixed(2), carrying: !!player.carrying, asleep: !!player.asleep, tired: !!WORLD.tired, skates: player.hasSkates || false, craves: WORLD.craving, happy: WORLD.happy, ride: player.ride ?? null, fire: player.fire ?? null };
    const k = JSON.stringify(msg);
    if (k !== lastSent || heartT > SEND.still) { lastSent = k; heartT = 0; WORLD.sendPos(msg); }
    if (trackT > SEND.track && !(Math.hypot(msg.x - tracked[0], msg.y - tracked[1]) < 3)) { trackT = 0; tracked = [msg.x, msg.y]; WORLD.retrack(msg.x, msg.y); }
  }
  if ((saveT += dt) > 5) { saveT = 0; WORLD.savePos(player.x, player.y); }
}

// ---------------------------------------------------------------- player, villagers, camera
let player = null;
async function spawnPeople() {
  try { await buildCamp(); } catch (error) {
    if (VILLAGE) throw error;
    console.error("Wood workshop unavailable", error);
    toast("The wood workshop could not load. Reload to try again.");
  }
  // the sheets of light on the ground have a point every metre: over paving they lie just above the border, or the stones would hide them
  const paved = (x, y) => [-1, 0, 1].some(i => [-1, 0, 1].some(j => stonesAt?.(x + i, y + j) > 0));
  streetGlow = lightStreet({ scene, lights: streetLights, groundAt: (x, y) => (paved(x, y) || STUDIO && onMarketStones(x, y) ? terrainGroundAt(x, y) + 0.21 : groundAt(x, y)) });     // after the plots are level
  if (ice && SNOW.lies > 0.5) freeze(true);                                     // before you arrive: you may have left on the ice
  buildNav();
  if (!VILLAGE) await buildPigeons().catch(e => console.warn('No pigeons', e));
  const T = tavernB?.obj;
  const near = (dx, dy) => { const [i, j] = nearestOk(...cellOf(CAMP.x + dx, CAMP.y + dy), 20) || cellOf(CAMP.x, CAMP.y); return centerOf(i, j); };
  for (const tree of WORLD.cut.keys()) showTree(tree, false);
  // start on clear ground in front of the tavern door (new players), or at the island's start spot
  let [sx, sy] = T ? localToIsland(T, -1.2, -7) : near(0, 0);
  if (T) for (const d of [-7, -9, -5.5, -11]) {
    const [x, y] = localToIsland(T, -1.2, d);
    if (!blocked(x, y, heightAt(x, y).h)) { sx = x; sy = y; break; }
  }
  let { name, look } = await askName(sx,sy), me;
  while (!me) try { me = await WORLD.join(name, look, sx, sy); } catch (e) {
    if (!e.taken) throw e;
    ({ name, look } = await firstForm(sx, sy, { name, look }));      // someone else has this name: ask for another
  }
  // you left far from the landing: the far places come first, or you might stand inside one. The test modes wait for all.
  let farDone = false;
  const far = async () => { if (farDone || VILLAGE) return; farDone = true; await buildFarPlaces(); await readFarNav(); };
  if (/[?&]demo/.test(location.search) || (me.x && me.y && Math.hypot(me.x - CAMP.x, me.y - CAMP.y) > 40)) await far();
  const back = me.x && me.y && !blocked(me.x, me.y, heightAt(me.x, me.y).h);
  player = new Walker(await villager(look, me.hat, me.shoe), back ? me.x : sx, back ? me.y : sy, WALK);
  player.name = me.name;
  addTag(player, me.name, true);
  $('meName').textContent = me.name;
  setCarrying(player, me.carrying === 'wood');
  buddies.set(player, me.robots, true);
  hookNetwork();
  installHud({
    clearPanels,
    context: nextAction,
    fitView
  });
  chatHistory(me.chat ?? []);
  watchUpdates(announceUpdate);
  refreshHud();
  playerView();
  endLoading();                                                  // you can play: the rest of the island follows
  toast(back ? `Welcome back, ${me.name}` : `Welcome to the island, ${me.name}. Tap a tree to chop it.`);
  await far();
  if (!VILLAGE && blocked(player.x, player.y, heightAt(player.x, player.y).h)) {          // you teleported to a friend before the place stood there
    const free = nearestOk(...cellOf(player.x, player.y), 20);
    if (free) { [player.x, player.y] = centerOf(...free); player.target = null; player.path = []; player.yS = null; player.place(); }
  }
  buildSpringFlowers();
  await buildForester().catch(e => console.warn('Clover could not load', e));
  buildPlaces();
  await buildFinds().catch(e => console.warn('No special finds', e));
  shellsReady = buildShells().catch(e => console.warn('No shells', e));       // nobody waits for it
  await castleHello();
  refreshHud();
  window.__islandReady = true;                                   // for the tests: everything stands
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
  if (player) player.obj.visible = !player.asleep;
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
  if (player.ride) SEE_U.uRadius.value = 0;                                        // on the Ferris wheel your gondola stays whole around you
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
$('viewBtn').addEventListener('click', () => { const open = $('viewSheet').hidden; clearPanels(); $('viewSheet').hidden = !open; });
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
ray.layers.enable(TAP);
let press = null;
const fingers = new Set();          // pointers that are down right now (by id), so a lost event can't jam taps
const marker = new THREE.Mesh(new THREE.RingGeometry(0.45, 0.7, 6).rotateX(-Math.PI / 2),
  new THREE.MeshBasicMaterial({ color: '#fff4dc', transparent: true, opacity: 0, depthWrite: false }));
scene.add(marker);
renderer.domElement.addEventListener('contextmenu', e => {
  if (!player) return;
  ndc.set(e.clientX / innerWidth * 2 - 1, 1 - e.clientY / picture.height * 2);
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
    ndc.set(e.clientX / innerWidth * 2 - 1, -(e.clientY / picture.height) * 2 + 1);
    ray.setFromCamera(ndc, camera);
    const hits = ray.intersectObjects(scene.children, true).filter(h => h.object.visible && h.object.type !== 'Sprite' && h.object !== marker);
    if (hits[0]) { startLookAt(hits[0].object, hits[0].point); return; }
  }
  if (moved > 8 || !quick) return;
  ndc.set(e.clientX / innerWidth * 2 - 1, -(e.clientY / picture.height) * 2 + 1);
  ray.setFromCamera(ndc, camera);
  const hit = ray.intersectObjects([...groundMeshes(), ...floors, ...(ice?.frozen ? [ice.mesh] : [])], false)[0];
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
document.addEventListener('visibilitychange', () => {
  fingers.clear(); press = null;
  if (!document.hidden && player && WORLD.me) WORLD.rest(WORLD.me.rest);       // the time the game was in the background counts as rest
});

// keyboard on desktop: WASD or arrows, relative to the camera
const keys = new Set();
const typing = (e) => {                    // typing a name or a message: the keys are letters, not walking
  const el = e.target;
  return el && (el.tagName === 'INPUT' || el.tagName === 'TEXTAREA' || el.isContentEditable);
};
addEventListener('keydown', e => {
  if (!$('join').hidden) return;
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
window.__screen = () => { const v = player.obj.position.clone().setY(player.obj.position.y + 1).project(camera); return (1 - v.y) / 2 * picture.height; };   // for the tests: how far down the page you stand
window.__me = () => player && [+player.x.toFixed(1), +player.y.toFixed(1), +player.yaw.toFixed(2)];
function keySteer(dt = 1 / 60) {
  if (!$('join').hidden || !keys.size || !player) return null;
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

// The picture fills the window. While a phone keyboard is open it keeps its size (a new size would flash and make your
// villager small) and slides up, so your villager stands in the part that is still free. hidden: how much of the picture's
// height the keyboard and the chat take (site/hud.js), or the sheet you try hats and paint in (peek).
function fitView({ hidden = picture.sheet } = {}) {
  picture.hidden = hidden;
  clearTimeout(fitView.later);
  if (hidden && innerWidth === picture.width) return;
  // The page is lower while a keyboard folds away (Chrome on iPhone): wait before making the picture smaller.
  if (innerWidth === picture.width && innerHeight < picture.height) fitView.later = setTimeout(sizePicture, 600);
  else sizePicture();
}
function sizePicture() {
  if (picture.width === innerWidth && picture.height === innerHeight) return;
  if (innerWidth === picture.width && innerHeight < picture.height && /^(INPUT|TEXTAREA)$/.test(document.activeElement?.tagName) && matchMedia('(pointer:coarse)').matches) return;   // a keyboard is coming
  Object.assign(picture, { width: innerWidth, height: innerHeight });
  camera.aspect = innerWidth / innerHeight;
  slideView(0);
  renderer.setSize(innerWidth, innerHeight);
  WATER_LIFE.resize(renderer);
}
const CALM = matchMedia('(prefers-reduced-motion:reduce)');
function slideView(dt) {                     // you stand a little below the middle of the picture: a little more shows you above the chat
  const to = picture.hidden && picture.hidden / 2 + (picture.sheet ? 0 : picture.height * 0.035), was = picture.shift;
  if (dt && was === to) return;
  picture.shift = CALM.matches || Math.abs(to - was) < 0.5 ? to : was + (to - was) * (1 - Math.exp(-14 * dt));
  if (picture.shift) camera.setViewOffset(picture.width, picture.height, 0, picture.shift, picture.width, picture.height); else camera.clearViewOffset();
  camera.updateProjectionMatrix();
}
addEventListener('resize', () => { fitView({ hidden: picture.hidden }); });

const DEMO = /[?&]demo/.test(location.search);
const clock = new THREE.Clock();
const last = new THREE.Vector3();
renderer.setAnimationLoop(() => {
  const passed = clock.getDelta(), dt = Math.min(passed, 0.05);
  tick(dt);
  controls.update();
  slideView(passed);             // real time: a slow phone slides just as fast
  if (!window.__still) renderer.render(scene, camera);      // the smoke tests hold the picture still: without a GPU drawing takes most of their time
});
// fireflies and mist (site/air.js): they need to know where the trees and the water are
let AIR = null;
function makeAir() {
  const water = [];
  for (let x = -380; x <= 380; x += 5) for (let y = -316; y <= 316; y += 5) {
    const river = STUDIO ? STUDIO.land.river.depth(x, y) : WATER ? WATER.depthAt(x, y) : 0;
    if (river > 0.15) { water.push([x, y, terrainGroundAt(x, y) + river, true]); continue; }
    const h = terrainGroundAt(x, y);
    if (h < -0.5 && h > -2.5) water.push([x, y, SEA_Y]);                     // shallow sea along the beach
  }
  return createAir({ scene, renderer, camera, places: { trees: L.trees, water, groundAt } });
}
const petalLight = new THREE.Color(), WHITE = new THREE.Color('#ffffff');
function seasonTick(dt) {
  const now = SPRING.now, fall = AUTUMN.now, sky = scene.fog.color;
  SNOW.season = now || -fall; openBlossoms(now);
  if (FLOWERS?.spring) FLOWERS.spring.out = now;
  petalLight.copy(sky).lerp(WHITE, 0.7 * Math.min(1, sky.r + sky.g + sky.b));      // petals and leaves are as bright as the day
  SPRING.update(dt, petalLight); AUTUMN.update(dt, petalLight, controls.target);
}
function tick(dt) {
  const t = (tick.t = (tick.t || 0) + dt);
  sea.position.y = (TERRAIN ? SEA_Y : 0) + Math.sin(t * 0.6) * 0.06;
  WATER_TIME.value = t;
  WATER_LIFE.update(dt, t, controls.target, camera);
  if (WATER) WATER.update(dt, t, player);
  playTick(dt);
  updateDrop(dt);
  dropLeaves?.(dt, player?.x ?? 0, player?.y ?? 0, AUTUMN.now > 0.15 ? [] : shedding, groundAt);
  woodShop?.update(dt); toolShop?.update(dt); tavern?.update(dt); greenhouse?.update(dt); robotStore?.update(dt, whoStandsAt(ROBOTS)); tailor?.update(dt); fishHut?.update(dt); bridge?.update(dt); farm?.update(dt); if (quarry && Math.hypot(camera.position.x - QUARRY.x, camera.position.z + QUARRY.y) < 140) { quarry.update(dt); wagon.update(WORLD?.village.stone); } orderBoard?.update(dt); if ((orderTick += dt) > 5) { orderTick = 0; orderNews(); } lanternTree?.update(dt, camera.position); streetGlow?.update(dt, camera.position, player?.obj.position);
  if (pigeons && player && Math.hypot(camera.position.x - CAMP.x, camera.position.z + CAMP.y) < 110) pigeons.update(dt, [player, ...peers.values()].filter(Boolean), lampLevel());
  if (hens && player && Math.hypot(camera.position.x - FARM.x, camera.position.z + FARM.y) < 90) { hens.update(dt, [player, ...peers.values()].filter(Boolean), lampLevel()); nests.show((WORLD.farms ?? []).map(f => [f.taken, eggsLaid(f)])); }
  updatePastures(dt);
  if (bonfire) bonfireTick(dt);
  if (market) marketTick(dt);
  if (player) { updateHomes(dt); updateGardens(dt); }
  if (shopping && !atCounter()) closeShop();
  if (player) {
    last.copy(player.obj.position);
    player.update(dt, keySteer(dt));
    buddies.update(dt, player);
    updateForester(dt);
    finds?.update(dt);
    buildTick(dt);
    if (castle && Math.hypot(camera.position.x - CASTLE.x, camera.position.z + CASTLE.y) < 150 || castle?.him === 'flying') castle?.update(dt);
    if (castle) passTick();
    shells?.update(dt, player.x, player.y);
    followCamera(dt);
  }
  if (fishing.of(player) && Math.hypot(player.x - fishing.of(player).at[0], player.y - fishing.of(player).at[1]) > 1) stopFishing();     // you walked off, tell the friends too
  fishing.update(dt);                                       // after everyone has moved: it holds their arms
  if (fishHut) {
    const busy = [0, 1].map(i => { const w = atSpot(i); return w ? fishing.of(w).t / RULES.fishing.seconds : 0; });
    fishHut.rods.forEach((rod, i) => { rod.visible = !busy[i] || !!fishing.of(atSpot(i))?.net; });
    hutLake.update(dt, busy, lampLevel(), fishHut.speed);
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
  sun.position.copy(focus).add(SKY.offset);
  SKY.update(dt, dist);
  seasonTick(dt);
  SNOW.update(dt, controls.target, SKY.state);
  if (player) PRINTS.update(dt, [player, ...peers.values()], SNOW.lies > 0.5);
  skateTick(dt);
  easeShopLight(dt);
  if (player) (AIR ??= makeAir()).update(dt, player.x, player.y, SKY.state.flies, SKY.state.mist, scene.fog.color);
  FLOWERS?.update(dt, camera, player?.obj.position);
  if (DEMO && player) document.getElementById('seed').textContent = `test · x ${player.x.toFixed(1)} y ${player.y.toFixed(1)} · moving ${player.move.toFixed(2)}`;
  if (player) for (const b of buildings) {               // walk in: the roof lifts off so you can see the room
    const [lx, ly] = islandToLocal(b.obj, player.x, player.y);
    const inside = lx > b.fp[0] + 0.1 && lx < b.fp[2] - 0.1 && ly > b.fp[1] + 0.1 && ly < b.fp[3] - 0.1;
    if (b.roof) b.roof.visible = !inside;
  }
  marker.material.opacity *= 0.985;
  seeThroughUpdate();
}

spawnPeople().finally(endLoading).then(async () => {
  for (const b of WORLD.buildings) await raiseHome(b).catch(e => console.warn('Home could not load', e));
  for (const g of WORLD.gardens || []) await raiseGarden(g).catch(e => console.warn('Garden could not load', e));
  if (/demo=thief(test)?\b/.test(location.search)) return thiefTest(/demo=thieftest/.test(location.search));
  if (!/[?&]demo/.test(location.search)) showThieves().then(names => friends.helpers(!names)).then(names => { if (!names && WORLD.unread) toast(`${WORLD.unread > 1 ? `${WORLD.unread} letters wait` : 'A letter waits'} in your mailbox at home!`, 6000); }).catch(e => console.warn('Garden news could not load', e));
  if (/demo=pals(test)?\b/.test(location.search)) return palsTest(/demo=palstest/.test(location.search));
  if (/demo=plant(test)?\b/.test(location.search)) return plantTest(/demo=planttest/.test(location.search));
  if (/demo=clover(test)?\b/.test(location.search)) return foresterTest(/demo=clovertest/.test(location.search));
  if (/demo=finds(test)?\b/.test(location.search)) return findsTest(/demo=findstest/.test(location.search));
  if (/demo=shells(test)?\b/.test(location.search)) return shellsReady.then(() => shellsTest(/demo=shellstest/.test(location.search)));
  if (/demo=robots(test)?\b/.test(location.search)) return robotTest(/demo=robotstest/.test(location.search));
  if (/demo=orders(test)?\b/.test(location.search)) return ordersTest(/demo=orderstest/.test(location.search));
  if (/demo=ways(test)?\b/.test(location.search)) return waysTest(/demo=waystest/.test(location.search));
  if (/demo=castle(test)?\b/.test(location.search)) return castleTest(/demo=castletest/.test(location.search));
  if (/demo=quarry(test)?\b/.test(location.search)) return quarryTest(/demo=quarrytest/.test(location.search));
  if (/demo=animals(test)?\b/.test(location.search)) return animalsTest(/demo=animalstest/.test(location.search));
  if (/demo=farm(test)?\b/.test(location.search)) return farmTest(/demo=farmtest/.test(location.search));
  if (/demo=bonfire(test)?\b/.test(location.search)) return bonfireTest(/demo=bonfiretest/.test(location.search));
  if (/demo=market(test)?\b/.test(location.search)) return marketTest(/demo=markettest/.test(location.search));
  if (/demo=fish(test)?\b/.test(location.search)) return fishTest(/demo=fishtest/.test(location.search));
  if (/demo=skate(test)?\b/.test(location.search)) return skateTest(/demo=skatetest/.test(location.search));
  if (/demo=garden(test)?\b/.test(location.search)) return gardenTest(/demo=gardentest/.test(location.search));
  if (/demo=stamina(test)?\b/.test(location.search)) return staminaDemo(/demo=staminatest/.test(location.search));
  if (/demo=prints\b/.test(location.search)) return printsDemo();
  if (/demo=manners(test)?\b/.test(location.search)) return mannersTest(/demo=mannerstest/.test(location.search));
  if (/demo=dress(test)?\b/.test(location.search)) return dressTest(/demo=dresstest/.test(location.search));
  if (/demo=crave(test)?\b/.test(location.search)) return craveDemo(/demo=cravetest/.test(location.search));
  if (/demo=homes?\b/.test(location.search)) return homesTest(/demo=homes\b/.test(location.search));
  if (/demo=light/.test(location.search)) {                // test: press the light button through all moods
    const seen = [];
    for (let i = 0; i < 6; i++) {
      $('mood').click();
      await run(1.2); const half = sun.intensity;                          // halfway: one sun fades out before the next comes up
      await run(3);
      renderer.render(scene, camera);
      if (SKY.name === 'auto') continue;
      seen.push({ mood: moodName, half: +half.toFixed(2), sun: +sun.intensity.toFixed(2), sameAsMood: sun.intensity === MOODS[moodName].key[1] });
    }
    const day = [], real = SKY.minutes;                                    // run one island day, minute by minute
    if (STUDIO) { player.x = -74; player.y = -28; }                          // beside the lake
    let jump = 0, last = null, flies = 0, mist = 0;
    setMood('auto');
    SKY.minutes = () => 0;
    for (let i = 0; i < 6; i++) SKY.update(0.6, 60);                         // let the change to midnight finish first
    for (let m = 0; m <= 48 * 4; m++) {
      SKY.minutes = () => m / 4;
      SKY.update(0.6, 60); AIR.update(0.6, player.x, player.y, SKY.state.flies, SKY.state.mist, scene.fog.color);   // only light and air: much faster than run()
      if ( last !== null) jump = Math.max(jump, Math.abs(sun.intensity - last));
      last = sun.intensity;
      if (day[day.length - 1] !== moodName) day.push(moodName);
      if (moodName === 'dusk') flies = Math.max(flies, AIR.flies.filter(f => f.on).length);
      if (moodName === 'morning') mist = Math.max(mist, AIR.puffs.filter(p => p.on).length);
    }
    SKY.minutes = real;
    console.log('LIGHT ' + JSON.stringify({ day, jump: +jump.toFixed(2), flies, mist, seen, curve: THREE.ShaderChunk.tonemapping_pars_fragment.includes('vec3 CustomToneMapping( vec3 color ) { return color; }') ? 'plain' : 'ours' }));
    return;
  }
  if (/demo=snow/.test(location.search)) {                 // test: a snowy day, a walk through it, and the calendar
    SNOW.hold = { lies: 1, falls: 0.8 };
    const from = [player.x, player.y], free = [[0, 9], [9, 0], [-9, 0], [0, -9], [14, 14]].map(([a, b]) => [from[0] + a, from[1] + b]).filter(p => !blocked(...p, groundAt(...p)));
    for (const p of free) { player.walkTo(...p); await run(4); }
    renderer.render(scene, camera);
    const log = { lies: SNOW.lies, falling: SNOW.flakes.visible, prints: PRINTS.shown };
    log.soles = [];                                        // each pair from the tailor has a sole of its own, on both feet of the trail
    const step = async (at, m) => { Object.assign(player, { x: at[0], y: at[1], yS: null, path: [], target: null }); await run(0.1); player.target = null; for (let d = 0; d < m; d += 0.1) { player.x += at[2] * 0.1; player.y += at[3] * 0.1; PRINTS.update(0.03, [player], SNOW.lies > 0.5); } };
    const inSnow = softPlace('snow');
    for (const shoe of SOLES.slice(1)) { await dress(player, 1, null, shoe); await step(inSnow, 2); log.soles.push(PRINTS.newest.sole); }
    SNOW.hold = { lies: 0, falls: 1 };
    await run(0.2); renderer.render(scene, camera);
    Object.assign(log, { summer: [SNOW.lies, SNOW.flakes.visible, PRINTS.mesh.visible] });
    log.grounds = [];                                      // sand and dirt roads keep prints without snow too
    for (const kind of ['sand', 'road']) { const at = softPlace(kind); if (at) { await step(at, 2); log.grounds.push([PRINTS.newest.soft, PRINTS.mesh.visible]); } }
    const pick = $('season');
    log.seasons = [];
    setSeason('auto');
    for (let i = 0; i < 5; i++) { pick.click(); await run(0.1); log.seasons.push([season, SNOW.lies]); }
    const day = (m, d) => +winterAt(Date.UTC(2027, m - 1, d, 12)).toFixed(2), hours = Array.from({ length: 3000 }, (_, i) => snowfallAt(i));
    log.year = { nov: day(11, 15), dec: day(12, 24), jan: day(1, 15), feb: day(2, 27), mar: day(3, 3), apr: day(4, 1), jul: day(7, 1) };
    log.showers = +(hours.filter(v => v > 0.05).length / hours.length).toFixed(2);
    console.log('SNOW ' + JSON.stringify(log));
    return;
  }
  if (/demo=autumn/.test(location.search)) {               // test: which trees turn, leaves in the air and in the grass, cut a tree, summer, the calendar
    const log = window.__log = {}, near = (t) => Math.hypot(t.sl.x - player.x, t.sl.y - player.y), pick = $('season');
    const [id, t] = [...treeById].filter(([, t]) => !t.sl.hidden && !t.cleared && turns(t.sl.item[2])).sort((a, b) => near(a[1]) - near(b[1]))[0];
    player.x = t.sl.x; player.y = t.sl.y - 5; player.yS = null;
    camMode = 'free'; controls.target.set(player.x, groundAt(player.x, player.y), -player.y); camera.position.copy(controls.target).add(new THREE.Vector3(6, 8, 12)); controls.update();      // the camera stands still, so the trees around it stay the same
    AUTUMN.hold = 1; await run(8);
    log.turns = Object.fromEntries(Object.entries(PLANTED).map(([wood, kind]) => [wood, turns(kind)]));
    log.autumn = AUTUMN.leaves;
    cutTree(id, false); await run(2);                     // soon: the game puts a tree back that nobody chopped
    log.cut = AUTUMN.leaves.lying < log.autumn.lying;
    const full = AUTUMN.leaves.lying;
    AUTUMN.hold = 0.4; await run(0.5);
    log.early = AUTUMN.leaves.lying > 0 && AUTUMN.leaves.lying < full / 2;
    AUTUMN.hold = 0; await run(0.5);
    log.summer = AUTUMN.leaves;
    setSeason('auto'); log.seasons = [];
    for (let k = 0; k < 5; k++) { pick.click(); await run(0.1); log.seasons.push([season, AUTUMN.hold, SPRING.hold, SNOW.hold?.lies ?? null]); }
    const day = (m, d) => +autumnAt(Date.UTC(2027, m - 1, d, 12)).toFixed(2);
    log.year = { aug: day(8, 31), early: day(9, 20), oct: day(10, 10), nov: day(11, 29), dec: day(12, 24), apr: day(4, 10) };
    setSeason('autumn'); await run(2);                     // the picture at the end: the shaders have to compile
    console.log('AUTUMN ' + JSON.stringify(log));
    return;
  }
  if (/demo=spring/.test(location.search)) {               // test: blossoms, petals and flowers, pick one, cut a tree, summer, the calendar
    const log = window.__log = {}, bed = FLOWERS.spring, up = () => bed.mesh.visible, wait = (ms) => new Promise(r => setTimeout(r, ms));
    SNOW.hold = { lies: 0, falls: 0 }; SPRING.hold = 1;
    await run(0.2); await wait(1500); await run(2);
    log.spring = { ...SPRING.petals, up: up(), kinds: [...new Set(bed.mesh.userData.slots.map(sl => sl.kind))].sort(), patches: bed.centres.length, stuck: bed.mesh.userData.slots.filter(sl => !sl.hidden && blocked(sl.x, sl.y, groundAt(sl.x, sl.y))).length };
    const i = bed.mesh.userData.slots.findIndex(sl => !sl.hidden && sl.kind === 'tulip'), sl = bed.mesh.userData.slots[i], eye = new THREE.Vector3(sl.x + 1, sl.top + 3, -sl.y + 1);
    const hit = () => { const h = FLOWERS.tapped(new THREE.Ray(eye, new THREE.Vector3(sl.x, sl.top + 0.36, -sl.y).sub(eye).normalize())); return !!h && h.object === bed.mesh && h.batchId === i; };
    log.tap = hit();
    log.picked = [pickFlower(flowerMeshes.indexOf(bed.mesh), i), sl.hidden, hit()];
    const [id] = [...treeById].find(([, t]) => !t.sl.hidden && blossoms(t.sl.item[2]));
    cutTree(id, false); await run(2);
    log.cut = SPRING.petals.lying < log.spring.lying;
    SPRING.hold = 0.4; await run(0.5);
    log.early = SPRING.petals.lying > 0 && SPRING.petals.lying < log.spring.lying / 2;
    renderer.render(scene, camera);
    SPRING.hold = 0; await run(0.5);
    log.summer = { ...SPRING.petals, up: up(), tap: hit() };
    const pick = $('season');
    setSeason('auto'); log.seasons = [];
    for (let k = 0; k < 5; k++) { pick.click(); await run(0.1); log.seasons.push([season, SPRING.hold, SNOW.hold?.lies ?? null]); }
    const day = (m, d) => +springAt(Date.UTC(2027, m - 1, d, 12)).toFixed(2);
    log.year = { feb: day(2, 20), early: day(3, 7), mar: day(3, 20), may: day(5, 25), jul: day(7, 1), dec: day(12, 24) };
    SPRING.hold = 1; await run(0.2);                       // the picture at the end: the shaders have to compile
    console.log('SPRING ' + JSON.stringify(log));
    return;
  }
  if (/demo=ground/.test(location.search)) { console.log('GROUND ' + JSON.stringify(groundReport())); return; }
  if (/demo=play/.test(location.search)) { playTest(); return; }
  if (!WORLD.online && /demo=shop/.test(location.search)) {                 // test: sell a log at the wood workshop, then buy tools at the tool shop
    WORLD.me.coins = 40; WORLD.me.carrying = 'wood'; setCarrying(player, 'wood'); refreshHud();
    await new Promise(r => setTimeout(r, 700));
    const pill = $('nearAction').hidden ? '' : $('nearAction').textContent;
    $('nearAction').click();
    for (let t = 0; t < 40 && WORLD.me.carrying; t++) { await run(0.5); await new Promise(r => setTimeout(r, 30)); }
    await run(0.1);
    const sold = { coins: WORLD.me.coins, carrying: !!WORLD.me.carrying, saw: +woodShop.speed.toFixed(2) };
    await run(3);
    task = { kind: 'workshop', at: workshopObj.userData.spot, near: 1.6 }; player.walkTo(...task.at);
    for (let t = 0; t < 40 && $('shopSheet').hidden; t++) await run(0.5);
    const open = !$('shopSheet').hidden, sells = [...$('shopList').querySelectorAll('strong')].map(e => e.textContent);
    for (let i = 0; i < 2; i++) {
      $('shopList').querySelectorAll('button')[i].click();
      await new Promise(r => setTimeout(r, 100));
      await run(1);
    }
    const solid = [storeObj, workshopObj].every(o => blocked(o.position.x, -o.position.z, groundAt(o.position.x, -o.position.z)));
    console.log('SHOP ' + JSON.stringify({ pill, sold, open, sells, coins: WORLD.me.coins, tools: WORLD.me.tools, sign: +toolShop.speed.toFixed(2), solid }));
    closeShop();
    camMode = 'free';
    window.__look = (which, yaw, up, dist, h = 2) => {                       // for screenshots
      const o = which === 'both' ? null : which === 'wood' ? storeObj : workshopObj;
      const c = o ? o.position.clone() : storeObj.position.clone().add(workshopObj.position).multiplyScalar(0.5);
      controls.target.set(c.x, c.y + h, c.z);
      camera.position.copy(controls.target).add(new THREE.Vector3(Math.sin(yaw) * dist, up, -Math.cos(yaw) * dist)); controls.update();
    };
    window.__mood = setMood; window.__snow = SNOW;                                               // for screenshots
    window.__coins = () => [0, 1, 2, 3, 4].forEach(i => {                  // five coins in front of the workshop, each turned a little more
      const c = coinModel.clone(); c.position.copy(woodShop.hook('drop')).setX(storeObj.position.x + (i - 2) * 0.42); c.position.y += 0.7; c.rotation.y = i * 0.4; scene.add(c);
    });
    window.__look('both', 0, 4, 15);
    window.__shot1 = true;
    return;
  }
  if (!WORLD.online && /demo=tavern/.test(location.search)) {               // test: walk to the bar and buy a drink
    WORLD.me.coins = 20; refreshHud();
    const spot = barObj.userData.spot;
    task = { kind: 'bar', at: spot, near: 1.4 }; player.walkTo(...spot);
    for (let t = 0; t < 80 && $('shopSheet').hidden; t++) { await run(0.5); await new Promise(r => setTimeout(r, 30)); }
    $('shopList').querySelectorAll('button')[0].click();
    await new Promise(r => setTimeout(r, 50));
    await run(0.5);
    const at = (lx, ly) => siteToIsland(TAVERN, lx, ly), hs = [];
    for (let lx = TAVERN.fp[0]; lx <= TAVERN.fp[2]; lx += 1) for (let ly = TAVERN.fp[1]; ly <= TAVERN.fp[3]; ly += 1) hs.push(terrainGroundAt(...at(lx, ly)) - barObj.position.y);
    const solid = [[-1.5, 0], [3.3, 0], [6.95, 0], [4.5, -4.5]].every(p => blocked(...at(...p), groundAt(...at(...p))));
    console.log('TAVERN ' + JSON.stringify({ coins: WORLD.me.coins, drinking: player.acting?.kind ?? null, gear: +tavern.speed.toFixed(2), solid,
      away: +Math.hypot(player.x - spot[0], player.y - spot[1]).toFixed(2), ground: [Math.min(...hs), Math.max(...hs)].map(v => +v.toFixed(2)) }));
    camMode = 'free';
    window.__mood = setMood; window.__snow = SNOW;                                               // for screenshots
    window.__look = (yaw, up, dist, h = 2.4, dx = 0) => {
      controls.target.set(barObj.position.x + dx, barObj.position.y + h, barObj.position.z);
      camera.position.copy(controls.target).add(new THREE.Vector3(Math.sin(yaw) * dist, up, Math.cos(yaw) * dist)); controls.update();
    };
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
    WORLD.me.fish = [{ name: 'trout', size: 34 }, { name: 'pike', size: 71 }]; fishLog.n = 2; fishLog.best = { name: 'pike', size: 71 };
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
    console.log('DISTRICT plots ' + PLOTS.length + ' ground ' + h.toFixed(2));
    window.__shot1 = true;
    return;
  }
  if (/demo=river/.test(location.search)) {                // test: a stretch of river
    const st = L.streams[0], [x, y] = st[Math.floor(st.length * 0.6)], h = groundAt(x, y);
    camMode = 'free'; controls.target.set(x, h, -y); camera.position.set(x + 10, h + 9, -y + 10); controls.update();
    window.__shot1 = true;
    return;
  }
  if (/demo=oak/.test(location.search)) {                  // test: chop an oak, see the stump, let it grow back (&kind=birch: another kind)
    const all = treeMeshes.flatMap(m => m.userData.slots), sort = (location.search.match(/kind=(\w+)/) || [, 'oak'])[1], oaks = all.filter(sl => !sl.hidden && sl.item[2].startsWith(sort));
    const room = (sl) => Math.min(...all.map(o => o === sl ? 1e9 : Math.hypot(o.x - sl.x, o.y - sl.y)));
    const oak = oaks.reduce((a, b) => room(b) > room(a) ? b : a), id = oak.item[3];
    const models = treeMeshes.map(m => (m.geometry.index || m.geometry.attributes.position).count / 3);
    player.x = oak.x + 1.9; player.y = oak.y - 1.6; player.place();
    const look = (far, up) => { camMode = 'free'; const y = groundAt(oak.x, oak.y); controls.target.set(oak.x, y + up, -oak.y); camera.position.set(oak.x + far * 0.55, y + up + far * 0.22, -oak.y + far * 0.8); controls.update(); };
    window.__oak = { oak, id, look, run, setMood, step: () => { player.x += 1.6; player.place(); }, cut: () => { WORLD.cut.set(id, { at: null, wood: null, by: null }); cutTree(id); } };
    look(13, 3.6); await run(0.3);
    if (/hold/.test(location.search)) { window.__shot1 = true; return; }      // tools take pictures from here
    WORLD.me.tools = [];
    goChop(oak); const refused = sort === 'oak' ? !task : null;     // an oak needs an axe
    WORLD.me.tools = ['axe'];
    task = { kind: 'chop', tree: id, wood: treeWood(oak.item[2]), at: [player.x, player.y], near: 2.6, look: [oak.x, oak.y] };
    await run(6);
    const stump = stumps.has(id), hidden = oak.hidden;
    const [x0, pay] = [player.x, payOf(WORLD.me)]; teleport(player.x + 40, player.y, 'nowhere'); await new Promise(r => setTimeout(r, 400));
    const stayed = player.x === x0, left = WORLD.forest.left;
    await run(9); const waits = oak.hidden && stumps.has(id);          // a stump stays a stump
    console.log('OAK ' + JSON.stringify({ kinds: treeMeshes.length, trees: treeById.size, planted: L.trees.length, triangles: Math.max(...models), chopped: hidden && stump, carrying: WORLD.me.carrying, log: WORLD.me.log, refused, pay, stayed, left, waits }));
    return;
  }
  if (/demo=lantern/.test(location.search)) {              // test: walk to the giant lantern tree, look at it by day and by night
    const T = lanternTree, y = T.obj.position.y;
    const look = (turn, up, far, at = 7) => { camMode = 'free'; controls.target.set(TREE.x, y + at, -TREE.y); camera.position.set(TREE.x + Math.sin(turn) * far, y + at + up, -TREE.y + Math.cos(turn) * far); controls.update(); };
    player.x = TREE.x - 16; player.y = TREE.y + 3; player.place();
    window.__tree = { look, run, setMood, player, playerView };
    look(-0.6, 4, 40);
    if (/hold/.test(location.search)) { window.__shot1 = true; return; }      // tools take pictures from here
    const lamps = [];
    for (const mood of ['day', 'night']) { setMood(mood); await run(4); renderer.render(scene, camera); lamps.push(+T.level.toFixed(2)); }
    player.walkTo(TREE.x + 16, TREE.y); let nearest = 99;                      // the way leads around the trunk
    for (let i = 0; i < 40; i++) { await run(0.4); nearest = Math.min(nearest, Math.hypot(player.x - TREE.x, player.y - TREE.y)); }
    const low = Math.min(...T.lanterns.map(l => l.at.y - l.rope - 0.87 * l.size + y - groundAt(TREE.x + l.at.x, TREE.y - l.at.z)));
    console.log('LANTERN ' + JSON.stringify({ lanterns: T.lanterns.length, low: +low.toFixed(2), lamps, triangles: T.triangles, nearest: +nearest.toFixed(1), left: +Math.hypot(player.x - TREE.x - 16, player.y - TREE.y).toFixed(1),
      others: L.trees.filter(t => Math.hypot(t[0] - TREE.x, t[1] - TREE.y) < 12).length, home: siteProblem(TREE.x + 9, TREE.y, 0), place: PLACES.some(p => p.name === 'Lantern tree') }));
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
  if (/demo=flowers/.test(location.search)) {              // test: pick three flowers, look at the patches
    for (let n = 0; n < 3; n++) {
      let best = null, bd = 1e9;
      flowerMeshes.forEach((m, k) => m.userData.slots.forEach((sl, i) => { const d = Math.hypot(sl.x - player.x, sl.y - player.y); if (!sl.hidden && sl.kind !== 'grass' && d < bd) { bd = d; best = { k, i, sl }; } }));
      const sl = best.sl, d = bd || 1;
      task = { kind: 'pick', mesh: best.k, i: best.i, at: [sl.x + (player.x - sl.x) / d * 0.8, sl.y + (player.y - sl.y) / d * 0.8], near: 1.4, look: [sl.x, sl.y] };
      player.walkTo(...task.at);
      for (let t = 0; t < 30 && (task || player.acting); t++) await run(0.5);
      await run(1);
    }
    const slots = FLOWERS.mesh.userData.slots, up = slots.filter(sl => !sl.hidden);
    window.__look = (x, y, yaw, up, dist, h = 0.4) => {                      // for screenshots: one frame, as a picture
      renderer.setAnimationLoop(null); camMode = 'free';
      controls.minDistance = 0.5; controls.target.set(x, groundAt(x, y) + h, -y);
      camera.position.copy(controls.target).add(new THREE.Vector3(Math.sin(yaw) * dist, up, Math.cos(yaw) * dist)); controls.update();
      for (let i = 0; i < 12; i++) tick(1 / 30);
      renderer.render(scene, camera);
      return renderer.domElement.toDataURL('image/jpeg', 0.92);
    };
    window.__patches = FLOWERS.centres; window.__flowers = FLOWERS.mesh; window.__stand = (x, y) => { player.x = x; player.y = y; player.yS = null; player.path = []; player.target = null; }; window.__mood = setMood; window.__snow = SNOW; window.__spring = SPRING; window.__autumn = AUTUMN; window.__trees = treeById; window.__bed = FLOWERS.spring; window.__bushes = bushes.find(m => m.material.some(o => o.customProgramCacheKey().includes('blossom')))?.userData.slots; window.__info = renderer.info.render;
    const aim = up.find(sl => sl.kind !== 'grass' && Math.hypot(sl.x - player.x, sl.y - player.y) < 12), eye = camera.position;
    const hit = FLOWERS.tapped(new THREE.Ray(eye.clone(), new THREE.Vector3(aim.x + 0.1, aim.top + 0.36, -aim.y).sub(eye).normalize()));
    console.log('FLOWERS ' + JSON.stringify({ tap: hit && slots[hit.batchId].kind, bouquet, hud: $('carry').textContent, patches: FLOWERS.centres.length, clumps: slots.length, kinds: [...new Set(slots.map(sl => sl.kind))].length,
      floating: up.filter(sl => sl.top > groundAt(sl.x, sl.y) + 0.02).length, inTheWay: up.filter(sl => blocked(sl.x, sl.y, heightAt(sl.x, sl.y).h) && [storeObj, workshopObj].some(o => Math.hypot(o.position.x - sl.x, -o.position.z - sl.y) < 4)).length }));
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
  if (/demo=street/.test(location.search)) { streetTest(); return; }
  if (/demo=paths/.test(location.search)) { pathsTest(); return; }
  if (/demo=water/.test(location.search)) { waterTest(); return; }
  if (/demo=friends/.test(location.search)) { friendsTest(); return; }
  if (/demo=give/.test(location.search)) { giveTest(); return; }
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
  $('shopList').querySelector('button')?.click(); await run(0.5);
  say('drink');
  console.log('PLAY ' + JSON.stringify(log));
}
// ?demo=homes: all five levels side by side; ?demo=homes&level=4: the five designs of that level. ?demo=home: build, upgrade to the top, take down, and log what happened.
async function homesTest(show) {
  if (show) {
    const at = freeRow(5), level = +new URLSearchParams(location.search).get('level');
    for (let i = 0; i < 5; i++) await raiseHome({ id: 'show' + i, owner: 'show', kind: 'home', level: level || i + 1, design: level ? i : 0, ...at[i], doneAt: 0 });
    console.log('HOMES ' + JSON.stringify(at.map(p => [+p.x.toFixed(1), +p.y.toFixed(1)])));
    window.__mood = setMood; window.__snow = SNOW;
    window.__home = (i, turn, up, dist, h = 2.5) => {                       // for screenshots
      const { st } = homes.get('show' + (i - 1)), a = st.yaw + turn;
      camMode = 'free'; controls.target.set(st.x, st.level + h, -st.y);
      camera.position.set(st.x + Math.sin(a) * dist, st.level + h + up, -st.y + Math.cos(a) * dist); controls.update();
    };
    player.x = at[2].x + Math.sin(at[2].yaw) * 9; player.y = at[2].y - Math.cos(at[2].yaw) * 9; player.yS = null; player.place(); player.yaw = at[2].yaw + Math.PI; playerView();
    return;
  }
  const log = [], wait = (ms) => new Promise(r => setTimeout(r, ms)), pause = async () => { for (let i = 0; i < 100 && [...homes.values()].some(h => !h.model && !h.frame); i++) await wait(50); };
  RULES.buildMs = 300;
  await startPlacing();
  const spot = placing && { why: placing.why };
  await confirmPlacing();
  for (let level = 1; level <= 5; level++) {
    await wait(350); await run(0.2);
    for (let i = 0; i < 200 && myHome().shown !== level + 0.5 || !myHome().model || myHome().frame; i++) await wait(50);
    await run(1);
    const h = myHome(), solid = blocked(h.st.x, h.st.y, h.st.level), door = siteToIsland(h.st, -1, -2.9), free = !blocked(...door, groundAt(...door));
    openHome(h);
    const buttons = [...$('shopList').querySelectorAll('button')];
    log.push({ level: h.b.level, coins: WORLD.me.coins, wood: WORLD.village.wood, solid, free, gap: +(groundAt(h.st.x, h.st.y) - h.st.level).toFixed(2) });
    if (level < 5) buttons[0].click(); else { const down = buttons.find(b => b.textContent === 'Take down'); down.click(); down.click(); }
    await pause();
  }
  await wait(200);
  // every design: its model and picture are there, the way to the door is free, and the random pick finds all of them
  const designs = [];
  for (const level of [1, 2, 3, 4, 5]) for (const [design, d] of designsOf(level).entries()) {
    const files = await Promise.all(['.glb', '.webp', '_macro.webp'].map(f => fetch(`./assets/shops/${d.model}${f}`, { method: 'HEAD' }).then(r => r.ok)));
    const way = [-2.9, -3.4, -4].every(y => solidParts({ id: '', level, design }).every(([a, b, r]) => Math.hypot(a + 1, b - y) > r + 0.4));
    designs.push([d.model, files.every(Boolean) && way]);
  }
  const drawn = [3, 4, 5].map(level => new Set(Array.from({ length: 200 }, (_, i) => designOf({ id: 'home' + i, level }).model)).size), same = designOf({ id: 'x', level: 4 }) === designOf({ id: 'x', level: 5 }, 4);
  console.log('HOME ' + JSON.stringify({ designs, drawn, same, spot, log, after: { homes: homes.size, coins: WORLD.me.coins } }));
}
// ?demo=garden: a garden with everything in it, full pockets, crops 20 times faster, yours to play with.
// ?demo=gardentest: sow, pick by hand, sell, buy the robot, let it work, remove; logs what happened.
async function gardenTest(test) {
  WORLD.me.coins = 500; refreshHud();
  const wait = (ms) => new Promise(r => setTimeout(r, ms)), log = {};
  if (test) {                                                                                  // the shop first: no plot, no garden
    log.noPlot = await WORLD.makeGarden(0, 0, 0).then(() => 'made', e => e.message);
    visitGreenhouse();
    for (let t = 0; t < 90 && $('shopSheet').hidden; t++) { await run(0.5); await wait(5); }
    log.shop = { open: !$('shopSheet').hidden, title: $('shopTitle').textContent, rows: $('shopList').children.length, blocks: blocked(GREENHOUSE.x, GREENHOUSE.y, groundAt(GREENHOUSE.x, GREENHOUSE.y)) };
    const press = (row, k) => [...$('shopList').children].find(li => li.querySelector('strong').textContent.startsWith(row)).querySelectorAll('button')[k].click();
    press('Garden plot', 0); await wait(50);
    press('Carrots', 1); await wait(50);                                                          // six seeds
    await WORLD.buySeeds('apple'); closeShop();
    log.bought = { coins: WORLD.me.coins, shed: { ...WORLD.me.shed } };
  } else for (const [crop, n] of Object.entries({ plot: 1, carrot: 6, burger: 2, beet: 1, cabbage: 1, tomato: 1, corn: 1, pumpkin: 1, strawberry: 1, apple: 1, grape: 1 })) await WORLD.buySeeds(crop, n);
  await startPlacing('garden');
  log.spot = placing && { why: placing.why };
  await confirmPlacing();
  const h = myGarden(), age = (i, ms) => { const g = { ...h.g, beds: h.g.beds.map((b, k) => (b && (i == null || k === i) ? { ...b, at: b.at - ms } : b)) }; WORLD.saveGarden(g); };
  window.__garden = { h, age, run, buy: () => WORLD.buyRobot(), setMood, sheet: openSeeds, open: openGarden, build: openBuild, shop: visitGreenhouse, counter: openGreenhouse, GREENHOUSE, look: (turn, up, far, at = 0.6, x = 0, y = 0) => { camMode = 'free'; const [gx, gy] = gardenAt(h, [x, y]), a = h.st.yaw + turn; controls.minDistance = 0.5; controls.target.set(gx, h.st.level + at, -gy); camera.position.set(gx + Math.sin(a) * far, h.st.level + at + up, -gy + Math.cos(a) * far); controls.update(); } };
  if (!test) {
    let i = 0;
    for (const crop of ['burger', 'beet', 'cabbage', 'tomato', 'corn', 'pumpkin', 'strawberry', 'apple', 'grape']) await WORLD.plant([i++], crop);
    [1, 1, 0.8, 1, 0.45, 1, 1, 1, 0.8].forEach((u, k) => age(k, u * CROPS[h.g.beds[k].crop].minutes * 60000));
    WORLD.me.coins = 500; refreshHud();
    const [x, y] = gardenAt(h, [0, -7]);
    player.x = x; player.y = y; player.yS = null; player.path = []; player.target = null; player.place();
    player.yaw = h.st.yaw + Math.PI; playerView();
    return toast('Try it out: tap a ripe bed to pick, tap the fence to meet the robot, and find the greenhouse on the map. Nothing is saved.', 9000);
  }
  for (let t = 0; t < 600 && !h.model; t++) await wait(50);                                     // a slow machine is still loading it
  // every bed and the crate can be reached, whatever way the garden is turned
  log.reach = [...BEDS.map((_, i) => bedSpot(i)), CRATE_SPOT].filter(at => { const p = gardenAt(h, at), path = findPath(player.x, player.y, ...p), end = path?.[path.length - 1]; return end && Math.hypot(end[0] - p[0], end[1] - p[1]) < 1.3; }).length;
  log.solid = BEDS.every(at => { const p = gardenAt(h, at); return blocked(...p, groundAt(...p)); });
  log.gap = +(groundAt(h.st.x, h.st.y) - h.st.level).toFixed(2);
  openSeeds(h, 0);
  $('shopList').querySelectorAll('button')[0].click(); await wait(50);                            // carrots in all six beds
  log.sown = { shed: { ...WORLD.me.shed }, beds: h.g.beds.map(b => b?.crop ?? null) };
  log.early = await WORLD.pick(0, 'carrot').then(() => 'picked', e => e.message);
  age(null, 60 * 60000);
  tapGarden(h, new THREE.Vector3(gardenAt(h, BEDS[4])[0], 0, -gardenAt(h, BEDS[4])[1]));
  for (let t = 0; t < 60 && !countOf(WORLD.me.basket); t++) { await run(0.5); await wait(5); }
  log.picked = { basket: { ...WORLD.me.basket }, bed: h.g.beds[4] };
  await sellGoods();
  log.sold = WORLD.me.coins;
  const home = WORLD.buildings; WORLD.buildings = [];
  log.noHome = await WORLD.buyRobot().then(() => 'sold', e => e.message); WORLD.buildings = home;
  {                                                                                            // fruit in the bag and no free fruit bed: the game says why
    const { shed } = WORLD.me, { beds } = h.g, fill = (n) => WORLD.saveGarden({ ...h.g, beds: beds.map((b, i) => (i >= VEG_BEDS && i < VEG_BEDS + n ? { crop: 'apple', at: Date.now(), n: 0 } : b)) }), says = () => $('shopList').textContent.includes('Your fruit beds are full. Dig one up to plant glow grapes.');
    WORLD.me.shed = { grape: 1 }; fill(2); log.hint = { room: fruitWaits('grape') };
    fill(3); openGarden(h); log.hint.garden = says(); openBed(h, 6); log.hint.bed = says(); openBag(); log.hint.bag = document.body.textContent.includes(fruitWaits('grape'));
    WORLD.me.shed = { apple: 1 }; log.hint.same = fruitWaits('apple');
    closeShop(); WORLD.me.shed = shed; WORLD.saveGarden({ ...h.g, beds });
  }
  await WORLD.plant([7], 'apple'); await WORLD.buySeeds('carrot', 9); await WORLD.buyRobot();
  log.seeds = { shed: { ...WORLD.me.shed }, pip: { ...h.g.seeds } };
  log.robot = WORLD.me.coins;
  for (let t = 0; t < 40 && !h.model.robot; t++) { await wait(50); await run(0.1); }
  await run(1);
  age(7, 60 * 60000); WORLD.saveGarden({ ...h.g, robotAt: Date.now() - 60 * 60000 });                                // it had an hour
  const g = tend(h.g); log.crate = countOf(g.crate); log.kept = g.beds.filter(Boolean).length; log.left = countOf(g.seeds);
  await run(6); log.flies = !!h.model.robot && h.model.robot.at.y > 0.6;
  await WORLD.emptyCrate(); log.emptied = { crate: countOf(tend(h.g).crate), basket: countOf(WORLD.me.basket) };
  log.home = siteProblem(h.st.x + 8, h.st.y, 0) !== null;
  renderer.render(scene, camera);
  const before = WORLD.me.coins; await WORLD.removeGarden(); removeGarden(h.g.id);
  log.gone = { back: WORLD.me.coins - before, gardens: gardens.size, free: !blocked(h.st.x, h.st.y, groundAt(h.st.x, h.st.y)) };
  console.log('GARDEN ' + JSON.stringify(log));
}
// ?demo=thief: a neighbour's home and garden with ripe crops to pick, and a neighbour who was in yours. Nothing is saved.
// ?demo=thieftest: read the signs, pick next door, meet the thieves' list; logs what happened.
async function thiefTest(test) {
  const log = {}, wait = (ms) => new Promise(r => setTimeout(r, ms)), DAY = 864e5, name = WORLD.me.name;
  const grown = (crops) => crops.map(crop => crop && { crop, at: Date.now() - DAY, n: 0 });
  WORLD.heard('moss', 'Moss'); WORLD.heard('juniper', 'Juniper Copperpot');
  async function put(kind, owner, beds) {
    const fp = kind === 'garden' ? GARDEN : PLOT, at = freePlotNear(player.x, player.y, fp), row = { id: `${owner}-${kind}`, owner, x: at[0], y: at[1], yaw: Math.atan2(player.x - at[0], at[1] - player.y) };
    if (kind === 'garden') { WORLD.saveGarden({ ...row, beds, crate: {}, seeds: {}, robotAt: null, rev: 0 }); await wait(0); return gardens.get(row.id); }
    const b = { ...row, kind, level: 3, doneAt: 0 }; WORLD.buildings.push(b); await raiseHome(b); return homes.get(b.id);
  }
  const mine = await put('garden', WORLD.id, grown(['carrot', 'carrot', 'carrot', 'corn', 'corn', 'corn', 'strawberry', 'strawberry', 'strawberry']));
  const moss = await put('garden', 'moss', grown(['tomato', 'tomato', 'tomato', 'corn', 'pumpkin', null, 'strawberry', 'apple', 'grape'])), house = await put('home', 'juniper');
  const all = [mine, moss, house];
  for (let i = 0; i < 200 && !all.every(h => h.sign && h.model); i++) await wait(50);
  for (const [who, bed] of [['moss', 0], ['moss', 1], ['moss', 3], ['juniper', 6]]) await WORLD.steal(mine.g.id, bed, null, who);
  window.__thief = { WORLD, mine, moss, house, run, setMood, showThieves, look: (h, at, turn, up, far, high = 0.9) => { camMode = 'free'; const [x, y] = siteToIsland(h.st, ...at), a = h.st.yaw + turn; controls.minDistance = 0.5; controls.target.set(x, h.st.level + high, -y); camera.position.set(x + Math.sin(a) * far, h.st.level + high + up, -y + Math.cos(a) * far); controls.update(); }, HOME_SIGN, GARDEN_SIGN };
  if (!test) { await showThieves(); return; }
  log.signs = all.map(h => h.sign.text);
  log.solid = all.every(h => { const p = siteToIsland(h.st, ...(h === house ? HOME_SIGN : GARDEN_SIGN)); return blocked(...p, groundAt(...p)); });
  log.reach = BEDS.map((_, i) => bedSpot(i)).filter(at => { const p = gardenAt(moss, at), path = findPath(player.x, player.y, ...p), end = path?.[path.length - 1]; return end && Math.hypot(end[0] - p[0], end[1] - p[1]) < 1.3; }).length;
  log.names = await showThieves();
  log.sheet = { title: $('shopTitle').textContent, rows: [...$('shopList').children].map(li => li.querySelector('small').textContent) };
  closeShop(); log.again = await showThieves() ?? null;
  const [tx, ty] = gardenAt(moss, BEDS[2]);
  tapGarden(moss, new THREE.Vector3(tx, 0, -ty));
  for (let t = 0; t < 90 && !countOf(WORLD.me.basket); t++) { await run(0.5); await wait(5); }
  log.took = { basket: { ...WORLD.me.basket }, bed: moss.g.beds[2], toast: $('toast').textContent };
  tapGarden(moss, new THREE.Vector3(tx, 0, -ty)); log.empty = $('toast').textContent;
  { const [x, y] = gardenAt(moss, BEDS[1]); task = null; tapGarden(moss, new THREE.Vector3(x, 0, -y)); log.enough = { toast: $('toast').textContent, task: task?.kind ?? null, asked: await WORLD.steal(moss.g.id, 1, 'tomato').then(() => 'taken', e => e.message) }; }
  log.own = await WORLD.steal(mine.g.id, 3, 'corn').then(() => 'taken', e => e.message);
  await WORLD.steal(mine.g.id, 7, 'strawberry', 'moss'); await caughtThief(); log.live = $('toast').textContent;
  WORLD.heard('moss', 'Mossy'); WORLD.me.name = 'Fern'; renameSigns(WORLD.id);
  log.renamed = all.map(h => h.sign.text); WORLD.me.name = name;
  removeGarden(moss.g.id); removeHome(house.b.id); log.left = scene.children.filter(o => o.userData.what && ['home', 'garden'].includes(o.userData.what)).length;
  console.log('THIEF ' + JSON.stringify(log));
}
// ?demo=pals: your home with a letter in the mailbox, and Moss's home and garden to write to and to water. Nothing is saved.
// ?demo=palstest: read, write with a present, water every bed, hearts and the scarf; logs what happened.
async function palsTest(test) {
  const log = {}, wait = (ms) => new Promise(r => setTimeout(r, ms)), until = async (done, most = 90) => { for (let t = 0; t < most && !done(); t += 0.5) { await run(0.5); await wait(5); } };
  const now = Date.now(), bed = (crop, share, n = 0) => ({ crop, n, at: now - share * CROPS[crop].minutes * 60000 });
  async function put(kind, owner, more) {
    const fp = kind === 'garden' ? GARDEN : PLOT, at = freePlotNear(player.x, player.y, fp), row = { id: `${owner}-${kind}`, owner, x: at[0], y: at[1], yaw: Math.atan2(player.x - at[0], at[1] - player.y) };
    if (kind === 'garden') { WORLD.saveGarden({ ...row, crate: {}, seeds: {}, robotAt: null, rev: 0, ...more }); await wait(0); return gardens.get(row.id); }
    const b = { ...row, kind, level: 2, doneAt: 0, ...more }; WORLD.buildings.push(b); await raiseHome(b); return homes.get(b.id);
  }
  const home = await put('home', WORLD.id), moss = await put('home', 'moss', { level: 3 }), plot = await put('garden', 'moss', { beds: [bed('carrot', 0.2), bed('tomato', 0.5), bed('corn', 2), null, bed('pumpkin', 0.1), null, bed('strawberry', 0.9, 2), null, null] });
  for (let i = 0; i < 200 && !(home.mailbox && moss.mailbox && plot.model); i++) await wait(50);
  const look = (h, at, turn, up, far, high = 0.9) => { camMode = 'free'; const [x, y] = siteToIsland(h.st, ...at), a = h.st.yaw + turn; controls.minDistance = 0.5; controls.target.set(x, h.st.level + high, -y); camera.position.set(x + Math.sin(a) * far, h.st.level + high + up, -y + Math.cos(a) * far); controls.update(); };
  window.__pals = { WORLD, home, moss, plot, run, friends, player, look, MAILBOX, openFriends, openBag, walkWater, setMood, pour: () => pour(player, 60, homeTools), addPeer, peers, setScarf, act };
  if (!test) return toast('A letter waits in your mailbox. Moss lives next door: write back, and water their garden. Nothing is saved.', 9000);
  const sheet = () => ({ title: $('shopTitle').textContent, rows: [...$('shopList').children].map(li => li.querySelector('strong, label')?.textContent) }), press = async (word) => { [...$('shopList').querySelectorAll('button')].find(b => b.textContent.startsWith(word)).click(); await wait(30); };
  log.flags = [home.mailbox.waits, moss.mailbox.waits];
  log.solid = [home, moss].every(h => { const p = siteToIsland(h.st, ...MAILBOX); return blocked(...p, groundAt(...p)); });
  log.helped = await friends.helpers(true); log.helpSheet = sheet(); log.again = await friends.helpers(true); closeShop();
  // your own mailbox: walk there, open the letter
  friends.goMailbox(home); await until(() => !$('shopSheet').hidden); log.mine = sheet();
  const coins = WORLD.me.coins; await press('Open'); log.opened = { got: WORLD.me.coins - coins, unread: WORLD.unread, flag: home.mailbox.waits, text: $('shopList').textContent.includes('sit by the fire'), twice: await WORLD.openLetter(2).then(() => 'open', e => e.message) };
  await press('Throw away'); log.thrown = WORLD.letters.length; closeShop();
  // a letter for Moss with a shell in it
  friends.goMailbox(moss); await until(() => !$('shopSheet').hidden); log.write = { ...sheet(), empty: [...$('shopList').querySelectorAll('button')].at(-1).disabled };
  $('letterText').value = 'See you at the lake!'; $('letterText').dispatchEvent(new Event('input')); await press('Rose whelk');
  await press('Post letter'); log.sent = { ...WORLD.posted[0], shells: WORLD.me.shells.whelk, open: !$('shopSheet').hidden, toast: $('toast').textContent, points: WORLD.friend('moss').points };
  // three hearts with Juno come next; the scarf with Moss is there
  log.early = await WORLD.wearScarf('juno').then(() => 'worn', e => e.message);
  openFriends(); log.friends = [...$('friendList').querySelectorAll('.hearts')].map(e => e.getAttribute('aria-label')); [...$('friendList').querySelectorAll('button')].find(b => b.textContent === 'Wear scarf').click(); await wait(30);
  log.scarf = { worn: WORLD.me.scarf, drawn: !!player.obj.getObjectByName('scarf') }; closeFriends();
  await dress(player, 5, 'beanie', null); log.scarf.kept = !!player.obj.getObjectByName('scarf');
  // water: one tap, then bed after bed, never the ripe one
  const before = plot.g.beds.map(b => b?.at), [tx, ty] = gardenAt(plot, BEDS[0]); task = null; player.path = []; player.target = null;
  tapGarden(plot, new THREE.Vector3(tx, 0, -ty)); await until(() => /You watered/.test($('toast').textContent), 120);
  log.watered = { sooner: plot.g.beds.map((b, i) => (b ? Math.round((before[i] - b.at) / (CROPS[b.crop].minutes * 60000) * 100) : null)), toast: $('toast').textContent, twice: await WORLD.water(plot.g.id, 0).then(() => 'wet', e => e.message), points: WORLD.friend('moss').points };
  task = null; tapGarden(plot, new THREE.Vector3(tx, 0, -ty)); log.dry = $('toast').textContent;
  for (let i = 0; i < 9; i++) await WORLD.deed('moss', 'game'); log.day = WORLD.friend('moss').today;
  await WORLD.wearScarf(null); log.off = !player.obj.getObjectByName('scarf');
  await addPeer({ id: 'moss', name: 'Moss', look: 4, x: player.x + 2, y: player.y, scarf: [2, 1] }); const w = peers.get('moss'); log.peer = [!!w.obj.getObjectByName('scarf')]; WORLD.emit('peer', { id: 'moss', x: w.x, y: w.y, yaw: 0, scarf: ['<b>', 9] }); await wait(20); log.peer.push(!!w.obj.getObjectByName('scarf'));
  removeHome(moss.b.id); log.gone = scene.children.filter(o => o.userData.what === 'mailbox').length;
  console.log('PALS ' + JSON.stringify(log));
}
// ?demo=plant: only 12 trees are left, full pockets; plant and watch.
// ?demo=planttest: cut down to the last 10, buy seeds, plant, let it grow, cut it; logs what happened.
async function plantTest(test) {
  const wait = (ms) => new Promise(r => setTimeout(r, ms)), log = {};
  const near = [...treeById].filter(([, t]) => !t.cleared).sort(([, a], [, b]) => Math.hypot(a.sl.x - player.x, a.sl.y - player.y) - Math.hypot(b.sl.x - player.x, b.sl.y - player.y)).map(([id]) => id);
  log.start = WORLD.forest.left;
  for (const id of near.slice(2, 2 + near.length - 12)) { WORLD.cut.set(id, { at: null, wood: null, by: null }); showTree(id, false); }     // the two nearest stay
  WORLD.me.coins = 200; WORLD.me.tools = ['axe', 'hammer']; await WORLD.countForest(); refreshHud();
  if (!test) return toast('12 trees are left. Cut two, then get tree seeds at the greenhouse and plant them on the stumps. Nothing is saved.', 9000);
  const jump = (sl) => { player.x = sl.x + 1.6; player.y = sl.y; player.yS = null; player.path = []; player.target = null; player.place(); };
  const chop = async (id) => { const { sl } = treeById.get(id); jump(sl); goChop(sl); await run(4); const got = WORLD.me.log; if (got) await WORLD.deliver(); setCarrying(player, false); return got; };
  log.closed = await WORLD.buyTreeSeeds('pine').then(() => 'sold', e => e.message);
  log.cut = [!!await chop(near[0]), !!await chop(near[1])]; log.forest = { ...WORLD.forest }; log.hud = $('trees').textContent;
  log.last = await chop(near[near.length - 1]);                                                    // protected
  openGreenhouse(); log.rows = $('shopList').children[0].textContent;
  $('shopList').querySelectorAll('button')[1].click(); await wait(50); closeShop();                    // five pine seeds
  await WORLD.buyTreeSeeds('oak', 1); await WORLD.buyTreeSeeds('birch', 1);
  const id = near.find(i => stumps.has(i) && treeWood(treeById.get(i).sl.item[2]) === 'birch') ?? near[0];
  window.__plant = { id, treeById, WORLD, run, growTrees, showTree, stumps, near, jump, openGreenhouse, openBag, look: (far, up, at = 2) => { const { sl } = treeById.get(id), y = groundAt(sl.x, sl.y); camMode = 'free'; controls.minDistance = 0.5; controls.target.set(sl.x, y + at, -sl.y); camera.position.set(sl.x + far * 0.5, y + up, -sl.y + far * 0.85); controls.update(); } };
  jump(stumps.get(id).sl); goPlant(id, 'pine'); await run(3);
  const size = () => +(treeById.get(id).sl.grow ?? 1).toFixed(2), later = async (ms) => { WORLD.cut.get(id).at -= ms; await run(0.3); return size(); };
  log.planted = { kind: treeById.get(id).sl.item[2], stump: stumps.has(id), seeds: { ...WORLD.me.shed }, growing: WORLD.forest.growing };
  if (/hold/.test(location.search)) { window.__shot1 = true; return; }                            // tools take pictures from here
  log.sizes = [size(), await later(15000), await later(15000)]; log.early = await chop(id);
  log.sizes.push(await later(25000)); log.grown = { ...WORLD.forest };
  WORLD.cut.get(id).by = 'a-friend'; log.friends = await chop(id); WORLD.cut.get(id).by = WORLD.id;
  log.mine = await chop(id); log.again = stumps.has(id); log.after = { ...WORLD.forest };
  WORLD.me.coins = 0; WORLD.me.shed = {}; await WORLD.buyTreeSeeds('pine'); log.gift = { ...WORLD.me.shed };
  renderer.render(scene, camera);
  console.log('PLANT ' + JSON.stringify(log));
}
// ?demo=orders: beside the order board with what today's orders need, nothing is saved; the sheet can jump to the next day.
// ?demo=orderstest: a fixed day; read the board, sell at the tavern, hand in all three; logs what happened.
async function ordersTest(test) {
  const wait = (ms) => new Promise(r => setTimeout(r, ms)), board = orderBoard.obj, spot = board.userData.spot, log = {};
  const put = (x, y, yaw = Math.PI) => { Object.assign(player, { x, y, yS: null, target: null, path: [], yaw }); player.place(); };
  const until = async (done, most = 60) => { for (let t = 0; t < most && !done(); t += 0.5) { await run(0.5); await wait(2); } };
  put(CAMP.x + 1.2, CAMP.y - 2.5); playerView();
  window.__orders = { WORLD, orderBoard, player, run, setMood, openOrders, openBar, openBag, visitBoard, nextAction, draw: () => { renderer.render(scene, camera); return renderer.domElement.toDataURL('image/jpeg', 0.92); },
    look: (turn, up, far, at = 1.2) => { camMode = 'free'; const { x, y, z } = board.position; controls.minDistance = 0.5; controls.target.set(x, y + at, z); camera.position.set(x + Math.sin(turn) * far, y + at + up, z + Math.cos(turn) * far); controls.update(); } };
  if (!test) { WORLD.fillPockets(); refreshHud(); return toast('This is the order board. Your bag has what today\'s orders need, except logs. Tap the board to read it. Nothing is saved.', 9000); }
  const { me } = WORLD, sheet = () => $('shopList').textContent, rows = () => [...$('shopList').children].slice(0, 3).map(r => [...r.querySelectorAll('button')].map(b => (b.disabled ? '-' : '') + b.textContent)[0] ?? null);
  const day = 20000 + [...Array(504).keys()].find(i => (20000 + i) % 8 === 5 && (20000 + i) % 7 === 0 && (20000 + i) % 9 === 3);      // an apple log and a fish; 5 carrots; 3 eggs or a tomato, and 3 beets
  me.orders.skew = (day + 0.5) * 24 * 3600000 - Date.now(); me.coins = 0;
  put(CAMP.x - 3, CAMP.y - 3); visitBoard(); await until(() => !task);
  log.arrived = +Math.hypot(player.x - spot[0], player.y - spot[1]).toFixed(1);
  log.blocks = [-1, 0, 1].map(x => blocked(board.position.x + x, -board.position.z, groundAt(board.position.x + x, -board.position.z)));
  log.ground = +(board.position.y - groundAt(board.position.x, -board.position.z)).toFixed(2); log.place = PLACES.some(p => p.name === 'Order board');
  log.empty = rows(); log.wants = /5 carrots/.test(sheet()) && /3 eggs or 1 lantern tomato and 3 gear beets/.test(sheet()); closeShop();
  Object.assign(me, { basket: { carrot: 7, beet: 3, tomato: 2, corn: 1 }, fish: ['pike', 'perch', 'trout'].map(name => ({ name, size: 40 })), eggs: 2 }); refreshHud();
  toast('An older notice'); await wait(2800); const waits = $('toast').textContent === 'An older notice';      // the word about a full order does not push another notice away
  await doTask({ kind: 'bar' }); const says = $('toast').textContent; await until(() => !player.acting);
  log.sold = { coins: me.coins, basket: { ...me.basket }, fish: me.fish.map(f => f.name), eggs: me.eggs, says, waits };
  openBar(); log.kept = /5 carrots, 3 gear beets, 1 lantern tomato, 1 perch and 2 eggs/.test(sheet()); closeShop();
  put(...spot); log.pill = nextAction()?.text; openOrders(); log.ready = rows(); closeShop();
  await doTask({ kind: 'orders', slot: 1 }); await until(() => !player.acting);
  await doTask({ kind: 'orders', slot: 2 }); await until(() => !player.acting);
  log.two = { coins: me.coins - log.sold.coins, basket: { ...me.basket }, eggs: me.eggs, rang: orderBoard.ringing };
  me.carrying = 'wood'; me.log = 'pine'; setCarrying(player, true); log.pine = nextAction()?.text;
  me.log = 'apple'; log.apple = nextAction()?.text;
  await doTask({ kind: 'orders', slot: 0 }); const thanks = $('toast').textContent; await until(() => !player.acting);
  log.all = { coins: me.coins - log.sold.coins, carrying: me.carrying, log: player.log?.visible ?? false, done: me.orders.done, says: thanks };
  log.twice = await WORLD.fillOrder(1).then(() => 'paid', e => e.message);
  openOrders(); log.closed = rows(); await wait(50); log.notes = orderBoard.notes.map(n => n.m.visible && / true$/.test(n.c.drawn)); closeShop();
  me.orders.skew += 24 * 3600000; log.tomorrow = WORLD.orders.list.map(o => o.done);
  console.log('ORDERS ' + JSON.stringify(log));
}
// ?demo=farm: stand in front of the farm with full pockets, nothing is saved. ?demo=farmtest: walk there from the landing, become the farmer, collect the eggs, sell them, eat an omelette; logs what happened.
async function farmTest(test) {
  const wait = (ms) => new Promise(r => setTimeout(r, ms)), solid = (x, y) => { const p = siteToIsland(FARM, x, y); return blocked(...p, groundAt(...p)); };
  const put = (x, y) => { Object.assign(player, { x, y, yS: null, target: null, path: [] }); player.place(); };
  const later = (minutes) => { for (const f of WORLD.farms) f.laidAt -= minutes * 60000; };
  put(...siteToIsland(FARM, 0.5, -8)); player.yaw = FARM.yaw + Math.PI; player.place(); playerView();
  window.__farm = { FARM, FIELDS, fields, siteProblem, farm, hens, nests, player, WORLD, later, openFarm, openBar, setMood, run, draw: () => { renderer.render(scene, camera); return renderer.domElement.toDataURL('image/jpeg', 0.92); },
    look: (turn, up, far, at = 2, x = 0, y = 0) => { camMode = 'free'; const [gx, gy] = siteToIsland(FARM, x, y), a = FARM.yaw + turn, h = groundAt(FARM.x, FARM.y); controls.minDistance = 0.5; controls.target.set(gx, h + at, -gy); camera.position.set(gx + Math.sin(a) * far, h + at + up, -gy + Math.cos(a) * far); controls.update(); } };
  const fern = (more) => WORLD.setFarm(WORLD.farms.find(f => f.id === 2), { owner: 'a-friend', name: 'Fern', laidAt: Date.now() - 4 * 60000, ...more });      // a friend on the second place
  if (!test) {
    fern({ kitchen: 3, beds: ['tomato', 'corn', 'carrot', 'cabbage', null, 'pumpkin', 'apple', null, 'strawberry'].map((crop, i) => crop && { crop, at: Date.now() - CROPS[crop].minutes * 60000 * [1, 0.6, 1, 0.8, 0, 1, 1, 0, 0.7][i], n: 0 }) });
    for (const [crop, n] of Object.entries({ carrot: 6, tomato: 3, corn: 3, strawberry: 2, apple: 1 })) await WORLD.buySeeds(crop, n);
    WORLD.me.coins = 3000; refreshHud();
    return toast('This is Cluck & Cog, the farm. Tap the big hen to become a farmer. Fern farms here already, and plants grow 20 times faster. Nothing is saved.', 9000);
  }
  const spot = farm.obj.userData.spot, before = farm.speed, heights = plotGrid(FARM.fp).map(p => terrainGroundAt(...siteToIsland(FARM, ...p)));
  const until = async (done, most = 60) => { let t = 0; for (; t < most && !done(); t += 0.5) { await run(0.5); await wait(2); } return t; };
  const sheet = () => $('shopList').textContent, press = async (text) => { [...$('shopList').querySelectorAll('button')].find(b => b.textContent.startsWith(text)).click(); await wait(20); };
  const way = findPath(CAMP.x + 21, CAMP.y, ...spot)?.at(-1);       // from where the stone path ends; the last stretch is walked for real
  put(-54, -28);
  task = { kind: 'farm', at: spot, near: 1.6 }; player.walkTo(...spot);
  const t = await until(() => !task), log = { arrived: +Math.hypot(player.x - spot[0], player.y - spot[1]).toFixed(1), seconds: t, awake: farm.speed > before, blocks: { hen: solid(0, 0), door: solid(-0.45, -2.9), board: solid(-3.3, -3.2), eggs: solid(4.8, -1) },
    free: { step: !solid(-0.45, -4.4), front: !solid(0.5, -5) }, uneven: STUDIO ? +(Math.max(...heights) - Math.min(...heights)).toFixed(2) : 0, place: PLACES.some(p => p.name === 'Chicken farm'), home: siteProblem(FARM.x, FARM.y - 9, 0), moves: ['tail', 'board', 'flywheel'].every(n => farm.obj.getObjectByName(n)) };
  log.way = !!way && Math.hypot(way[0] - spot[0], way[1] - spot[1]) < 1;
  window.__log = log;
  const { coins } = WORLD.me, { wood } = WORLD.village;
  log.offer = /tavern pays 3 coins/.test(sheet()) && /omelette/.test(sheet());
  const home = WORLD.buildings; WORLD.buildings = []; openFarm();
  log.noHome = { button: $('shopList').querySelector('button').textContent, rule: await WORLD.claimFarm().then(() => 'moved in', e => e.message) };
  WORLD.buildings = home; openFarm();
  await press('Move in'); log.claimed = { mine: !!WORLD.farm, coins: WORLD.me.coins - coins, wood: WORLD.village.wood - wood };
  log.yours = yoursInPlaces();
  closeShop(); await until(() => !player.acting);
  const h = myField(), ways = fields.size === 2 && [...fields.values()].map(o => [...BEDS.map((_, i) => bedSpot(i))].filter(at => { const p = gardenAt(o, at), end = findPath(player.x, player.y, ...p)?.at(-1); return end && Math.hypot(end[0] - p[0], end[1] - p[1]) < 1.3; }).length);
  const tapBedAt = (i) => tapField(h, new THREE.Vector3(gardenAt(h, BEDS[i])[0], 0, -gardenAt(h, BEDS[i])[1]));
  log.field = { reach: ways, place: PLACES.some(p => p.name === 'My field'), home: siteProblem(h.st.x, h.st.y, 0), level: +(groundAt(h.st.x, h.st.y) - h.st.level).toFixed(2) };
  await WORLD.buySeeds('carrot', 6); await WORLD.buySeeds('apple'); tapBedAt(0); await press('Fill 6'); await WORLD.plantField([7], 'apple');
  log.field.sown = h.g.beds.filter(Boolean).length; log.field.wrong = await WORLD.plantField([8], 'carrot').then(() => 'sown', e => e.message);
  WORLD.setFarm(WORLD.farm, { beds: WORLD.farm.beds.map(b => b && { ...b, at: b.at - 3600000 }) });
  await until(() => !player.acting); tapBedAt(4); await until(() => countOf(WORLD.me.basket)); log.field.picked = { ...WORLD.me.basket }; log.field.left = h.g.beds[4]; WORLD.me.basket = {};
  await until(() => !player.acting && !task); put(...siteToIsland(FARM, 0.5, -8)); later(500); log.pill = nextAction()?.text;
  const were = hens.birds.map(b => [b.x, b.y]); goEggs();
  log.round = await until(() => !task && !player.acting && !eggsLaid(WORLD.farm), 150); log.eggs = WORLD.me.eggs;
  log.hens = { n: hens.birds.length, walked: hens.birds.filter((b, i) => Math.hypot(b.x - were[i][0], b.y - were[i][1]) > 0.3).length, home: hens.birds.every(b => Math.abs(b.x - FARM.x) < 9 && Math.abs(b.y - FARM.y) < 9 && (b.fly || !blocked(b.x, b.y, groundAt(b.x, b.y)))) };
  openBar(); log.soldOut = /Sold out/.test(sheet()); closeShop();
  const purse = WORLD.me.coins; await doTask({ kind: 'bar' }); await until(() => !player.acting);
  log.sold = { coins: WORLD.me.coins - purse, kitchen: WORLD.kitchen };
  WORLD.setStamina(5); openBar(); await press('Eat · 6'); log.omelette = { stamina: Math.round(WORLD.stamina), coins: WORLD.me.coins - purse - log.sold.coins, left: WORLD.kitchen };
  fern({}); goEggs(0, WORLD.farms[1]); log.fern = { task: task?.kind ?? null, says: $('toast').textContent };
  WORLD.setFarm(WORLD.farm, { owner: 'another', name: 'Moss' }); later(5); goEggs(); log.thief = { task: task?.kind ?? null, says: $('toast').textContent };
  await until(() => !player.acting); openBar(); await press('Eat · 6'); log.jar = WORLD.farms.map(f => f.jar); openFarm(); log.taken = /Moss and Fern farm here/.test(sheet()); closeShop();
  console.log('FARM ' + JSON.stringify(log));
}
// ?demo=ways: stand at the bridge (&at=steps, &at=farms), nothing is saved. ?demo=waystest: teleport to the bridge, walk over it, climb the steps to the quarry; logs what happened.
async function waysTest(test) {
  if (!bridge) return console.log('WAYS ' + JSON.stringify({ bridge: false }));
  const B = BR.BRIDGE, on = (x, y) => siteToIsland(B, x, y), solid = (x, y) => { const p = on(x, y); return blocked(...p, groundAt(...p)); }, stairs = DIRT_ROADS.find(r => r.stairs).pts;
  const put = ([x, y], [tx, ty]) => { Object.assign(player, { x, y, yS: null, target: null, path: [], yaw: Math.atan2(tx - x, y - ty) }); player.place(); playerView(); };
  const spots = { bridge: [on(0, -12.5), on(0, 0)], steps: stairs, farms: [[-49.5, -44], [-49.5, -70]] };
  put(...(spots[/at=(\w+)/.exec(location.search)?.[1]] ?? spots.bridge));
  if (!test) return toast('Walk over the bridge to the quarry, the stone steps lead up to it. Nothing is saved.', 9000);
  const until = async (f, s = 60) => { for (let t = 0; t < s * 5 && !f(); t++) { await run(0.2); await new Promise(r => setTimeout(r, 0)); } return !!f(); }, off = ([x, y]) => +Math.hypot(player.x - x, player.y - y).toFixed(1), log = {};
  window.__log = log;
  put([CAMP.x + 3, CAMP.y], on(0, 0));
  openPlaces(); [...$('placeList').children].find(li => li.textContent.startsWith('Bridge')).querySelector('.two').lastChild.click();
  await new Promise(r => setTimeout(r, 600)); log.teleport = off(on(0, -11));
  const ends = BR.ENDS.map(p => +(terrainGroundAt(...p) - B.level).toFixed(2));
  log.bridge = { ends, rail: solid(1.3, 0) && solid(-1.3, 0) && solid(1.6, 5), free: [-9, -5, 0, 5, 9].every(y => !solid(0, y)), wet: RIVER.depth(B.x, B.y) > 0.5, home: siteProblem(...on(0, -14), 0) };
  let top = 0; player.walkTo(...on(0, 12));
  await until(() => { top = Math.max(top, player.obj.position.y - B.level); return !player.target && !player.path.length; }); log.over = { left: off(on(0, 12)), top: +top.toFixed(1) };
  const way = (from, to) => { const p = findPath(...from, ...to), end = p?.at(-1); return end ? +Math.hypot(end[0] - to[0], end[1] - to[1]).toFixed(1) : null; };
  const yard = siteToIsland(QUARRY, -1, -7);
  log.quarry = way([CAMP.x + 3, CAMP.y], yard);
  put(...stairs); player.walkTo(...yard); let straight = 0;                 // up the middle of the steps, not around them
  await until(() => { straight = Math.max(straight, Math.abs(islandToSite(QUARRY, player.x, player.y)[0] + 1)); return !player.target && !player.path.length; }); log.up = { left: off(yard), straight: straight < 0.8 };
  const poke = (list) => list.filter(([x, y, h, a]) => [-0.9, 0, 0.9].some(u => [0.05, 0.28].some(v => terrainGroundAt(x + u * Math.cos(a) - v * Math.sin(a), y + u * Math.sin(a) + v * Math.cos(a)) > h + 0.01))).length;
  const QUARRY_STONES = STONES_LAID.filter(s => !s[5]), tread = QUARRY_STONES.map(s => s[2]), rise = tread.slice(1).map((h, i) => h - tread[i]), last = QUARRY_STONES.at(-1);
  log.steps = { n: tread.length, rise: +rise[0].toFixed(2), even: Math.max(...rise) - Math.min(...rise) < 0.001, deep: +Math.hypot(last[0] - QUARRY_STONES[0][0], last[1] - QUARRY_STONES[0][1]).toFixed(1) / (tread.length - 1),
    first: +(tread[0] - terrainGroundAt(...STONES_LAID[0])).toFixed(2), flush: +(tread.at(-1) - QUARRY.level).toFixed(2), poke: poke(QUARRY_STONES), lamps: STEP_LAMPS.length };
  // the long steps up the mountain: even in every flight, nothing pokes through, and the way from the landing goes up them
  const flights = [1, 2, 3, 4].map(k => STONES_LAID.filter(s => s[5] === k)), ledge = siteToIsland(CASTLE, 9, -4), up = findPath(CAMP.x + 3, CAMP.y, ...ledge) ?? [];
  log.climb = { flights: flights.length, even: flights.every(f => f.every((s, i) => !i || (s[2] - f[i - 1][2] > 0.1 && s[2] - f[i - 1][2] < 0.19))), poke: flights.map(poke), top: +(flights[3].at(-1)[2] - CASTLE.level).toFixed(2), left: way([CAMP.x + 3, CAMP.y], ledge),
    onSteps: CLIMB.slice(1, -1).every(p => up.some((q, i) => i && segDist(...p, ...up[i - 1], ...q) < 2)), high: Math.round(CASTLE.level - groundAt(...CLIMB[0])) };
  log.roads = DIRT_ROADS.filter(r => r.pts.some(p => blocked(...p, groundAt(...p)))).map(r => r.to);
  const rocks = LIVE.objects.filter(o => /^(Mossy rock|Rock cluster|Stone slab)$/.test(o.type));
  log.rocks = { n: rocks.length, road: rocks.filter(o => dirtRoad(o.x, o.y)).length, deep: rocks.filter(o => RIVER.depth(o.x, o.y) > 0.6).length, bridge: rocks.filter(o => outside(...islandToSite(B, o.x, o.y), B.fp) < 1).length };
  renderer.render(scene, camera);
  console.log('WAYS ' + JSON.stringify(log));
}
// ?demo=castle: stand at the building site with full pockets and something of everything, nothing is saved (&stage=1 to 6, &part=0 to 1: how much of it is done).
// ?demo=castletest: buy the shovel, bring things, break stones, build, a task runs out, a stage is finished, the dragon wakes; logs what happened.
async function castleTest(test) {
  if (!castle) return console.log('CASTLE ' + JSON.stringify({ castle: false }));
  const wait = (ms) => new Promise(r => setTimeout(r, ms)), at = (x, y) => siteToIsland(CASTLE, x, y), solid = (x, y) => { const p = at(x, y); return blocked(...p, groundAt(...p)); }, { me } = WORLD, q = new URLSearchParams(location.search);
  const put = ([x, y]) => { Object.assign(player, { x, y, yS: null, target: null, path: [] }); player.place(); playerView(); };
  const until = async (f, s = 40) => { for (let t = 0; t < s * 5 && !f(); t++) { await run(0.2); await wait(0); } return !!f(); };
  const stage = async (n, part = 0) => {                                      // begin stage n, with some of its tasks done
    WORLD.gate = { stage: n, tasks: [], points: 0 }; if (castleOver(WORLD.gate)) WORLD.gate.tasks = [];
    await WORLD.askCastle();
    if (part) { const { tasks } = WORLD.gate; for (const t of tasks.slice(0, Math.round(tasks.length * part))) t.got = t.need; await WORLD.askCastle(); }
    await showCastle();
  };
  const stock = () => Object.assign(me, { stones: 10, shells: { fan_rose: 8, cockle_honey: 5, whelk: 1 }, eggs: 30, basket: { carrot: 20, grape: 4 }, fish: Array.from({ length: 12 }, (_, i) => ({ name: i ? 'perch' : 'pike', size: 20 })), goods: { wool: 9, milk: 6, truffle: 4 }, finds: { cog: 2 } });
  put(at(-1, -5.2)); player.yaw = CASTLE.yaw + Math.PI;
  window.__castle = { CASTLE, BUILD_SPOTS, castle, SNOW, PASSING, pass: (s) => { passClock = s; passTick(); }, player, WORLD, stage, stock, openCastle, goBuild, visitCastle, showCastle, castleTell, blocked, groundAt, at, put, run, setMood, addPeer, peers, showBuilding, homes, siteProblem, until, findPath,
    lookAt: (from, to, up, high) => { camMode = 'free'; controls.minDistance = 0.5; controls.maxDistance = 900; controls.target.set(to[0], high, -to[1]); camera.position.set(from[0], groundAt(...from) + up, -from[1]); controls.update(); },
    draw: () => { renderer.render(scene, camera); return renderer.domElement.toDataURL('image/jpeg', 0.92); },
    look: (turn, up, far, high = 3, x = 0, y = 0) => { camMode = 'free'; const [gx, gy] = at(x, y), a = CASTLE.yaw + turn; controls.minDistance = 0.5; controls.target.set(gx, CASTLE.level + high, -gy); camera.position.set(gx + Math.sin(a) * far, CASTLE.level + high + up, -gy + Math.cos(a) * far); controls.update(); } };
  if (!test) {
    stock();
    if (q.has('fly')) { const to = +q.get('stage') === 6 ? 6 : 4; WORLD.gate = { stage: to - 1, tasks: [], points: 7 }; await WORLD.askCastle(); await showCastle(); refreshHud(); await wait(5000); WORLD.gate.tasks.forEach(t => { t.got = t.need; }); return WORLD.askCastle(); }
    await stage(+q.get('stage') || 1, +q.get('part') || 0); refreshHud();
    return toast('Here we are building something. Tap the building site to see what is missing. Nothing is saved.', 9000);
  }
  const log = window.__log = { }, sheet = () => ($('shopSheet').hidden ? '' : $('shopList').textContent), press = async (text) => { const b = [...$('shopList').querySelectorAll('button')].find(e => e.textContent.startsWith(text) && !e.disabled); b?.click(); await wait(60); return !!b; };
  const fixed = async (n, ...list) => { WORLD.gate = { stage: n, points: 0, tasks: list.map(([item, need, got = 0], i) => ({ nr: n * 100 + i, place: i, item, need, got, endsAt: null })) }; await WORLD.askCastle(); await showCastle(); };
  // the place: level, off the roads, you can get to every spot, no home fits there
  const hs = [...plotGrid(CASTLE.fp), ...plotGrid(CASTLE_LAWN.fp)].map(p => terrainGroundAt(...at(...p)));
  log.place = { uneven: +(Math.max(...hs) - Math.min(...hs)).toFixed(2), list: PLACES.some(p => p.castle), home: siteProblem(CASTLE.x, CASTLE.y, 0), roads: DIRT_ROADS.filter(r => r.pts.some(p => blocked(...p, groundAt(...p)))).map(r => r.to), empty: !solid(...LAWN) };
  passClock = PASS.takes / 2; passTick(); log.shadow = { there: PASSING[3] > 5, said: 0 }; put([PASSING[0], -PASSING[1]]); passTick(); log.shadow.said = /big shadow/.test($('chat').lastElementChild.textContent); passClock = null; put(at(-1, -5.2));
  // every stage draws 10 to 35 tasks that add up, shows three different ones, and its spots stay free
  log.stages = [];
  for (let n = 1; n <= 5; n++) {
    await stage(n); const c = WORLD.castle, needs = Object.entries(GATE.stages[n - 1].needs);
    log.stages.push({ count: c.count >= 10 && c.count <= 35, open: c.tasks.length, sum: needs.every(([k, [need]]) => c.items[k][1] === need), kinds: new Set(c.tasks.map(t => t.item)).size, model: castle.done === n - 1,
      spots: BUILD_SPOTS.every((_, i) => { const p = buildAt(i), end = findPath(CAMP.x, CAMP.y, ...p)?.at(-1); return !!end && Math.hypot(end[0] - p[0], end[1] - p[1]) < 0.7; }) });
  }
  log.shut = solid(0, -0.6) && solid(...LAWN);                                                  // the gate is shut until he wakes
  // stage 1: no shovel, no digging; eggs from the bag, coins instead, dishes for coins
  await fixed(1, ['stone', 7], ['egg', 5], ['omelette', 1], ['stone', 9]);
  me.tools = []; me.eggs = 3; me.coins = 100; openCastle();
  log.sheet = { text: /Lay 7 stones/.test(sheet()) && /Bring 5 eggs/.test(sheet()), bars: $('shopList').querySelectorAll('[role=progressbar]').length, tool: /you need the shovel, 15 coins/.test(sheet()), pin: $('castlePin').textContent };
  log.noTool = await WORLD.castleBuild(100).catch(e => e.message);
  await press('Give 3'); const egg = WORLD.castle.tasks.find(t => t.item === 'egg'); log.egg = { got: egg.got, left: me.eggs };
  await press('2 for 12'); log.coins = { left: me.coins, done: WORLD.castle.done };
  put(workshopObj.userData.spot); openShop(); log.sale = [...$('shopList').children].map(l => l.querySelector('strong').textContent).filter(t => GATE.stages.some(s => t.startsWith(GATE.tools[s.tool].name)));
  await press('Buy · 15'); log.shovel = me.tools.includes('shovel') && me.coins === 73; closeShop();
  // stones: the quarry asks for whom, ten at most
  if (quarry) {
    put(siteToIsland(QUARRY, -1, -8)); goDig(); log.choice = /For the building site/.test(sheet()) && /For the village/.test(sheet()); await press('Break stone');
    await until(() => digging); me.stones = 8; log.bag = await until(() => { if (digging && !digging.busy) digging.t = Math.max(digging.t, RULES.quarry.seconds - 1); return !digging; }, 30) && me.stones; closeShop();
  } else me.stones = 10;
  // walk there and build two rounds: five and two stones
  put(at(-1, -5)); const pill = nextAction(); log.pill = pill?.text; const stamina = WORLD.stamina; pill?.run();
  await until(() => atWork); log.pose = { act: player.acting?.kind, tool: !!player.held?.shovel?.visible, pill: nextAction()?.text };
  await until(() => { if (atWork && !atWork.busy) atWork.t = Math.max(atWork.t, GATE.seconds - 1); return !atWork; }, 60);
  log.built = { stones: me.stones, stamina: Math.round(stamina - WORLD.stamina), tool: player.held.shovel.visible };
  // time is up: another task opens, what was brought stays; a stage ends with the last task
  const t0 = WORLD.castle.tasks.find(t => t.item === 'stone'); WORLD.gate.tasks.find(t => t.nr === t0.nr).got = 4; WORLD.gate.tasks.push({ nr: 190, place: 9, item: 'egg', need: 2, got: 0, endsAt: null }, { nr: 191, place: 10, item: 'egg', need: 3, got: 0, endsAt: null });
  WORLD.castleSkew = GATE.taskMs + 1000; await WORLD.askCastle(); log.turn = { kept: WORLD.gate.tasks.find(t => t.nr === t0.nr).got, open: WORLD.castle.tasks.map(t => t.nr) };
  WORLD.gate.tasks.forEach(t => { t.got = t.need; }); await WORLD.askCastle(); await showCastle(); log.next = { stage: WORLD.castle.stage, model: castle.done, chat: [...$('chat').children].some(r => /Foundations: finished!/.test(r.textContent)) };
  // stage 3 is finished: he comes flying, circles and lies down; the snow melts a little there
  const spoilt = () => [...$('chat').children, $('castlePin'), $('shopTitle')].filter(e => /dragon|castle|gate\b/i.test(e.textContent)).length;
  await fixed(3, ['veg', 1]); openCastle(); log.secret = spoilt() + (/dragon|castle|gate\b/i.test(sheet()) ? 1 : 0); closeShop();
  WORLD.gate.tasks.forEach(t => { t.got = t.need; }); await WORLD.askCastle(); await showCastle(); log.arrival = { flies: castle.him }; await run(3); log.arrival.gone = Math.round(castle.flight.at) > 20;
  await until(() => castle.him === 'asleep', 60); await run(5); log.arrival.lands = castle.him; log.arrival.solid = solid(...LAWN); log.arrival.warm = Math.round(WARM[2]); log.arrival.chat = /A dragon!/.test($('chat').lastElementChild.textContent);
  // the last stage: shells, a special find, and he wakes
  await fixed(5, ['shell', 8], ['oil', 1], ['milk', 2]); Object.assign(me, { shells: { fan_rose: 4, whelk: 1 }, finds: { cog: 1 }, goods: { milk: 2 }, tools: ['oilcan'] }); put(at(-1, -5)); openCastle();
  await press('Give the lost cog'); await press('Give 3'); await press('Give 2'); log.last = { shells: me.shells, finds: me.finds, goods: me.goods, open: WORLD.castle.tasks.map(t => t.item) }; closeShop();
  const oil = WORLD.castle.tasks[0]; await WORLD.castleBuild(oil.nr); await showCastle(); await until(() => castle.done === 5, 10); log.home = { flies: castle.him }; await until(() => castle.him === 'home', 60); await run(20); log.home.lands = castle.him; log.home.warm = Math.round(WARM[2]); log.home.thanks = $('chat').lastElementChild.textContent.replace(/^[\d:.\sAPM]*/, '');
  log.awake = { over: castleOver(WORLD.castle), model: castle.done, pin: $('castlePin').hidden, open: !solid(0, -0.6), through: (() => { const end = findPath(...at(0, -4), ...at(0, 5))?.at(-1), p = at(0, 5); return !!end && Math.hypot(end[0] - p[0], end[1] - p[1]) < 1; })() };
  // the first hint: a warm scale beside a shell, only before he is here
  await stage(1); WORLD.nextShell = Array(10).fill('fan_rose'); WORLD.askShells(); shells.set(null); shells.set(WORLD.shells); const s = shells.all[0]; /* laid out again: what lay there may be a rare one, and those hide no scale */ warmScale.told = false; put(freeSpot(s.x + 2, s.y)); goShell(s); await until(() => warmScale.told, 20); log.scale = [...$('chat').children].some(r => /green scale/.test(r.textContent));
  await addPeer({ id: 'pal', name: 'Pal', look: 2, x: buildAt(0)[0], y: buildAt(0)[1] }); showBuilding(peers.get('pal'), 0, 'oilcan'); await run(0.5); log.friend = peers.get('pal').acting?.kind;
  console.log('CASTLE ' + JSON.stringify(log));
}
// ?demo=quarry: stand in front of the quarry with full pockets and a level 3 home nearby, nothing is saved. ?demo=quarrytest: watch one round of the wagon,
// break stone until tired, build level 4 with it; logs what happened.
async function quarryTest(test) {
  if (!quarry) return console.log('QUARRY ' + JSON.stringify({ quarry: false }));
  const wait = (ms) => new Promise(r => setTimeout(r, ms)), at = (x, y) => siteToIsland(QUARRY, x, y), solid = (x, y) => { const p = at(x, y); return blocked(...p, groundAt(...p)); };
  const put = ([x, y]) => { Object.assign(player, { x, y, yS: null, target: null, path: [] }); player.place(); playerView(); };
  put(at(-1.2, -9.5)); player.yaw = QUARRY.yaw + Math.PI;
  window.__quarry = { QUARRY, STONES, quarry, wagon, player, WORLD, goDig, openHome, homes, siteProblem, blocked, groundAt, at, addPeer, peers, showDigging, setMood, run, draw: () => { renderer.render(scene, camera); return renderer.domElement.toDataURL('image/jpeg', 0.92); },
    look: (turn, up, far, high = 2, x = 0, y = 0) => { camMode = 'free'; const [gx, gy] = at(x, y), a = QUARRY.yaw + turn; controls.minDistance = 0.5; controls.target.set(gx, QUARRY.level + high, -gy); camera.position.set(gx + Math.sin(a) * far, QUARRY.level + high + up, -gy + Math.cos(a) * far); controls.update(); } };
  if (!test) return toast('Tap the quarry to break stone. Your home is four stones short of the next level. Nothing is saved.', 9000);
  const until = async (f, s = 40) => { for (let t = 0; t < s * 5 && !f(); t++) { await run(0.2); await wait(0); } return !!f(); }, sheet = () => $('shopSheet').hidden ? '' : $('shopList').textContent, log = {};
  window.__log = log;
  const heights = plotGrid(QUARRY.fp).map(p => terrainGroundAt(...at(...p)));
  // one round of the wagon: in the dark, out, tipped, back
  const zs = [], tips = []; let jump = 0;
  for (let t = 0; t <= 36; t += 0.1) { wagon.update(0, t); const z = quarry.obj.getObjectByName('wagon').position.z; if (zs.length) jump = Math.max(jump, Math.abs(z - zs.at(-1))); zs.push(z); tips.push(quarry.obj.getObjectByName('bucket').rotation.z); }
  log.wagon = { way: +(Math.max(...zs) - Math.min(...zs)).toFixed(1), smooth: jump < 0.3, round: Math.abs(zs[0] - zs.at(-1)) < 0.01, tip: +Math.max(...tips).toFixed(2), stock: [0, 30, 200].map(n => { wagon.update(n, 0); return [1, 2, 3, 4, 5, 6].filter(i => quarry.obj.getObjectByName('stock_' + i).visible).length; }) };
  log.place = { uneven: +(Math.max(...heights) - Math.min(...heights)).toFixed(2), rails: solid(0, -4), rock: solid(5, 1.5) && solid(-5, 1.5), front: !solid(-1, -8), stands: STONES.map(s => !solid(...s.stand)), list: PLACES.some(p => p.name === 'Quarry'), home: siteProblem(QUARRY.x, QUARRY.y, 0) };
  log.reach = STONES.map((_, i) => { const p = digAt(i), end = findPath(player.x, player.y, ...p)?.at(-1); return !!end && Math.hypot(end[0] - p[0], end[1] - p[1]) < 0.6; });
  { const p = digAt(1), end = findPath(CAMP.x, CAMP.y, ...p)?.at(-1); log.fromLanding = !!end && Math.hypot(end[0] - p[0], end[1] - p[1]) < 0.6; }          // on foot from the landing
  log.roads = DIRT_ROADS.filter(r => r.pts.some(p => blocked(...p, groundAt(...p)) || !(dirtRoad(...p) > 0.9))).map(r => r.to); log.roadHome = siteProblem(-93, 28.7, 0);      // you can walk all of them, nobody builds on them
  // break stone: four in a row without another tap, then the home can grow
  const before = { ...WORLD.me, stone: WORLD.village.stone, stamina: WORLD.stamina }, home = homes.get('trial');
  openHome(home); log.short = { text: /4 more stone from the quarry/.test(sheet()), off: [...$('shopList').querySelectorAll('button')].find(b => b.textContent === 'Upgrade').disabled, rule: await WORLD.upgradeHome('trial').then(() => 'built', e => e.message) }; closeShop();
  log.pill = nextAction()?.text; nextAction().run();
  log.walked = await until(() => digging); log.pose = { act: player.acting?.kind, pick: !!player.held?.pickaxe?.visible, spot: Math.hypot(player.x - digAt(digging.spot)[0], player.y - digAt(digging.spot)[1]) < 1, pill: nextAction()?.text };
  log.four = await until(() => { if (digging && !digging.busy) digging.t = Math.max(digging.t, RULES.quarry.seconds - 1); return WORLD.village.stone >= 40; }, 10);     // a second for each stone, nobody wants to wait
  log.pay = { coins: WORLD.me.coins - before.coins, stamina: Math.round(before.stamina - WORLD.stamina) };
  await addPeer({ id: 'pal', name: 'Pal', look: 2, x: digAt(0)[0], y: digAt(0)[1] }); showDigging(peers.get('pal'), 0);
  player.walkTo(...at(-1.2, -9.5)); await until(() => !digging, 5); log.stopped = { digging: !!digging, pick: player.held.pickaxe.visible };
  await until(() => !player.target && !player.path.length); goDig(...STONES[0].stand); log.other = task?.spot; task = null; player.target = null; player.path = []; removePeer('pal');
  WORLD.setStamina(5); goDig(); await until(() => digging); digging.t = RULES.quarry.seconds - 1; const left = WORLD.village.stone; await until(() => !digging, 30); log.tired = { stones: WORLD.village.stone - left, says: $('toast').textContent.slice(0, 35), pick: player.held.pickaxe.visible };
  const wood = WORLD.village.wood, had = WORLD.village.stone; openHome(home); [...$('shopList').querySelectorAll('button')].find(b => b.textContent === 'Upgrade').click();
  await until(() => home.b.level === 4, 5); log.built = { level: home.b.level, stone: had - WORLD.village.stone, wood: wood - WORLD.village.wood };
  renderer.render(scene, camera);
  console.log('QUARRY ' + JSON.stringify(log));
}
// ?demo=shells: you stand near the beach as the tide comes in, a new one every two minutes, nothing is saved; &snow=1 in winter. ?demo=shellstest: where they lie, the word, pick all up, the collection, the next tide; logs what happened.
async function shellsTest(test) {
  const wait = (ms) => new Promise(r => setTimeout(r, ms)), log = {}, { me } = WORLD, until = async (ok, most = 60) => { for (let t = 0; t < most && !ok(); t += 0.5) { await run(0.5); await wait(1); } return !!ok(); };
  window.__log = log;
  const all = shells.all, near = () => [...all].sort((a, b) => Math.hypot(a.x - shells.at[0], a.y - shells.at[1]) - Math.hypot(b.x - shells.at[0], b.y - shells.at[1]))[0];
  const put = (x, y, yaw = player.yaw) => { Object.assign(player, { x, y, yaw, yS: null, target: null, path: [], acting: null }); player.place(); task = null; playerView(); };
  const stand = () => { const s = near(), [x, y] = freeSpot(...shells.at); put(x, y, s ? Math.atan2(s.x - x, y - s.y) + 0.45 : player.yaw); };
  stand(); refreshHud();
  window.__shells = { shells, WORLD, SHELLS, player, run, put, stand, groundAt, openBag, openShells, openSwaps, openSwap, tideNews, setMood, look: (x, y, turn, up, far, high = 0.2) => { camMode = 'free'; const z = groundAt(x, y) + high; controls.minDistance = 0.3; controls.target.set(x, z, -y); camera.position.set(x + Math.sin(turn) * far, z + up, -y + Math.cos(turn) * far); controls.update(); }, draw: () => { renderer.render(scene, camera); return renderer.domElement.toDataURL('image/jpeg', 0.92); } };
  if (!test) return tideNews();
  // forty tides: always ten, on free ground by the water, on many beaches, the same every time
  const { placesOfShells } = await import('./shells.js'), tides = Array.from({ length: 40 }, (_, i) => placesOfShells(9000 + i, shells.sand, 10)), spots = tides.flatMap(p => p.spots);
  log.places = { ten: tides.every(p => p.spots.length === 10), blocked: spots.filter(p => blocked(...p, groundAt(...p))).length, high: Math.max(...spots.map(p => groundAt(...p))) < 0.7, wide: Math.round(Math.max(...spots.map(p => p[0])) - Math.min(...spots.map(p => p[0]))), same: String(placesOfShells(9007, shells.sand, 10).spots) === String(tides[7].spots) };
  await until(() => all.every(s => s.fine && s.lod.levels.length === 2), 20);
  log.lie = { n: all.length, float: +Math.max(...all.map(s => Math.abs(s.obj.position.y - groundAt(s.x, s.y)))).toFixed(2), gulls: shells.sky.visible };
  const lod = all[0].lod, eye = (d) => { const c = camera.clone(); c.position.copy(all[0].obj.position); c.position.x += d; c.updateMatrixWorld(); lod.updateWorldMatrix(true, false); lod.update(c); return lod.levels[0].object.visible ? 'fine' : 'light'; };
  log.detail = { close: eye(3), off: eye(15) };
  $('toast').classList.remove('on'); tideNews(); log.word = $('toast').textContent; log.pill = nextAction()?.text;
  WORLD.nextShell = null; const kinds = WORLD.shells.kinds; log.kinds = kinds.every(k => SHELLS[k]); log.hasDuplicates = new Set(kinds).size < kinds.length;
  const last = [player.x, player.y]; let way = 0, seconds = 0;
  while (all.length && seconds < 400) {                                    // from one to the next, like somebody who strolls along
    const n = all.length, s = nearShell(1e4); goShell(s);
    if (!await until(() => { way += Math.hypot(player.x - last[0], player.y - last[1]); last[0] = player.x; last[1] = player.y; seconds += 0.5; return all.length < n; })) { log.stuck = [s.x, s.y]; break; }
  }
  log.walk = { left: all.length, metres: Math.round(way), seconds }; log.mine = countOf(me.shells) === 10 && kinds.every(k => me.shells[k]);
  log.twice = await WORLD.pickShell(0).catch(e => e.message);
  await until(() => !player.acting && !shells.sky.visible, 8); log.gullsLeft = !shells.sky.visible;
  openBag(); log.bag = /Sea shells/.test($('bagSheet').textContent); openShells();
  const grid = $('shopList').querySelector('.shellgrid'); log.book = { cells: grid.children.length, missing: grid.querySelectorAll('.missing').length === 15 - new Set(kinds.filter(k => SHELLS[k].of === 'storybook')).size, shelves: $('shopList').querySelectorAll('li').length, says: /The beach is empty/.test($('shopList').textContent) }; grid.children[0].click(); log.book.name = $('shopList').querySelector('.shellbook small').textContent.split(' · ')[0]; closeShop();
  const tide = WORLD.shells.tide; WORLD.tideSkew = (WORLD.tideSkew || 0) + RULES.shells.everyMs; $('toast').classList.remove('on'); WORLD.askShells(); clearTimeout(WORLD.nextTide); await wait(900);
  log.next = { tide: WORLD.shells.tide - tide, n: all.length, word: /The tide brought something in/.test($('toast').textContent), kept: countOf(me.shells) };
  // pick a collection: what lies there stays, the next tides bring more of it
  const press = async (label, row) => { const b = [...$('shopList').querySelectorAll('button')].find(o => o.textContent.startsWith(label) && (!row || o.closest('li').textContent.includes(row))); b?.click(); await wait(30); return !!b; }, now = String(WORLD.shells.kinds);
  openShells(); await press('Open', 'Moonlight'); await press('Look for these'); WORLD.askShells(); clearTimeout(WORLD.nextTide);
  const share = []; for (let i = 0; i < 30; i++) { WORLD.tideSkew += RULES.shells.everyMs; WORLD.askShells(); clearTimeout(WORLD.nextTide); if (!i) log.pick = { pick: me.shellPick, stays: String(share.now ?? now) === now }; share.push(...WORLD.shells.kinds.map(k => SHELLS[k].of)); }
  log.pick.half = share.filter(o => o === 'moonlight').length / share.length; log.pick.all = new Set(share).size;
  // swap: take a friend's, offer one, take it back
  me.shells = { ...Object.fromEntries(shellsOf('storybook').map(k => [k, 1])), whelk: 3, clam: 3 };
  openSwaps(); log.swap = { offers: WORLD.swaps.length, none: await WORLD.takeSwap(2).catch(e => e.message) }; await press('Swap', 'Wind-up snail');
  Object.assign(log.swap, { got: me.shells.windup, whelks: me.shells.whelk, left: WORLD.swaps.length });
  shelf = 'storybook'; openShells(); [...$('shopList').querySelectorAll('.shell')].find(c => c.getAttribute('aria-label').startsWith('Pearl clam')).click(); await press('Swap one');
  $('shopList').querySelector('.wish .shell').click(); await press('Offer the swap'); const own = WORLD.swaps.find(o => o.owner === WORLD.id);
  Object.assign(log.swap, { offer: own && [own.give, SHELLS[own.want].of], clams: me.shells.clam }); await press('Take back'); log.swap.back = me.shells.clam;
  // sell at the tailor's window: the spares, then the full collection in two taps
  Object.assign(player, { x: tailor.obj.userData.spot[0], y: tailor.obj.userData.spot[1] }); const purse = me.coins;
  openShells(); await press('Sell spares'); log.sell = { spares: me.coins - purse }; await press('Sell'); log.sell.once = me.coins - purse; await press('Sell'); Object.assign(log.sell, { full: me.coins - purse, bag: { ...me.shells }, sold: me.shellSold });
  renderer.render(scene, camera);
  console.log('SHELLS ' + JSON.stringify(log));
}
// ?demo=finds: a find every half minute, one of each in your bag and a cottage, nothing is saved. ?demo=findstest: one turns up, pick it up, sell, show at home, take back, one fades; logs what happened.
async function findsTest(test) {
  const wait = (ms) => new Promise(r => setTimeout(r, ms)), log = {}, { me } = WORLD, until = async (ok, most = 60) => { for (let t = 0; t < most && !ok(); t += 0.5) { await run(0.5); await wait(2); } };
  window.__log = log;
  const put = (x, y, yaw = player.yaw) => { Object.assign(player, { x, y, yaw, yS: null, target: null, path: [], acting: null }); player.place(); task = null; playerView(); };
  const [ax, ay] = freePlotNear(player.x, player.y, PLOT), b = { id: 'trial', owner: WORLD.id, kind: 'home', level: 2, x: ax, y: ay, yaw: Math.atan2(player.x - ax, ay - player.y), doneAt: 0, shown: [] };
  WORLD.buildings.push(b); await raiseHome(b);
  const h = homes.get('trial'), kinds = Object.keys(FINDS), lying = () => [...finds.all.values()];
  const at = () => { const f = lying()[0]; return f && [f.x, f.y]; };
  window.__finds = { WORLD, finds, h, player, run, lying, openFinds, openBag, openHome, setMood, put, whereIs, shelf: workshopObj.userData.spot, draw: () => { renderer.render(scene, camera); return renderer.domElement.toDataURL('image/jpeg', 0.92); },
    look: (x, y, turn, up, far, high = 0.4) => { camMode = 'free'; const z = groundAt(x, y) + high; controls.minDistance = 0.5; controls.target.set(x, z, -y); camera.position.set(x + Math.sin(turn) * far, z + up, -y + Math.cos(turn) * far); controls.update(); }, STAND, siteToIsland };
  if (!test) { me.finds = Object.fromEntries(kinds.map(k => [k, 1])); refreshHud(); return toast('Something special turns up every half minute here. Your bag has one of each: show them in front of your home. Nothing is saved.', 9000); }
  const press = async (row, text) => { [...$('shopList').children].find(li => li.textContent.includes(row)).querySelectorAll('button').forEach(e => { if (e.textContent.startsWith(text)) e.click(); }); await wait(60); };
  // a hundred places: on open ground you can walk to, spread over the island, the same every time
  const spots = Array.from({ length: 40 }, (_, i) => finds.placeOf(5000 + i));
  log.places = { found: spots.filter(Boolean).length, blocked: spots.filter(p => p && blocked(...p, groundAt(...p))).length, wide: Math.round(Math.max(...spots.map(p => p[0])) - Math.min(...spots.map(p => p[0]))), same: String(finds.placeOf(5003)) === String(spots[3]) };
  // one turns up, you walk there and pick it up
  WORLD.nextKind = {}; for (const s of Array(4000).keys()) WORLD.nextKind[Math.floor(Date.now() / RULES.finds.everyMs) + s] = 'musicbox';
  WORLD.taken = lying().map(f => f.slot); WORLD.findSkew = RULES.finds.everyMs; $('toast').classList.remove('on'); WORLD.askFinds(); clearTimeout(WORLD.nextFind);
  const f = lying()[0]; await wait(900); log.news = { n: lying().length, kind: f.kind, says: $('toast').textContent };
  put(...freeSpot(f.x + 5, f.y)); log.pill = nextAction()?.text; await run(1); log.ground = +Math.abs(f.obj.position.y - groundAt(f.x, f.y)).toFixed(2);
  nextAction().run(); await until(() => me.finds.musicbox); log.picked = { finds: { ...me.finds }, left: lying().length, near: Math.hypot(player.x - f.x, player.y - f.y) < 2.2 };
  log.late = await WORLD.pickFind(f.slot).catch(e => e.message);
  // one that nobody picks up is gone again
  WORLD.findSkew += RULES.finds.everyMs; WORLD.askFinds(); clearTimeout(WORLD.nextFind); const old = lying()[0]; old.until = Date.now() - 1; await run(0.2); log.gone = { seen: old.obj.visible, pill: nearFind(1e4)?.slot ?? null };
  WORLD.findSkew += RULES.finds.lastsMs + RULES.finds.everyMs; WORLD.askFinds(); clearTimeout(WORLD.nextFind); log.gone.kept = lying().some(o => o.slot === old.slot);
  // sell at the counter, only what you have
  WORLD.taken = [...WORLD.taken, ...lying().map(o => o.slot)]; WORLD.askFinds(); clearTimeout(WORLD.nextFind);          // this minute's own find may lie right here
  me.finds = { cog: 3, star: 1, musicbox: 1 }; put(...workshopObj.userData.spot); log.sellPill = nextAction();
  delete log.sellPill.run; openFinds(); const before = me.coins; await press('Lost cog', 'Sell 3'); log.sold = { coins: me.coins - before, finds: { ...me.finds }, more: await WORLD.sellFind('cog').catch(e => e.message) };
  // show at home: the stand comes, blocks, friends can read it from the home
  await press('Fallen star', 'Show at home'); await press('Music box', 'Show at home'); await until(() => h.stand?.kinds.length === 2);
  const p = siteToIsland(h.st, ...STAND), door = siteToIsland(h.st, -1, -3.4); log.shown = { row: b.shown, stand: h.stand?.kinds, bag: { ...me.finds }, blocks: blocked(...p, groundAt(...p)), door: !blocked(...door, groundAt(...door)) };
  put(...siteToIsland(h.st, -1, -6)); openHome(h); log.home = /2 of 6 special things/.test($('shopList').textContent); await press('Your finds', 'Choose'); await press('Music box', 'Take back'); await wait(200);
  log.back = { row: b.shown, stand: h.stand?.kinds, bag: { ...me.finds } };
  await WORLD.removeBuilding('trial'); removeHome('trial'); log.moved = { bag: { ...me.finds }, stand: !!h.stand?.obj.parent };
  closeShop(); console.log('FINDS ' + JSON.stringify(log));
}
// ?demo=animals: stand in front of the cow farm (&at=pig, &at=goat), nothing is saved. ?demo=animalstest: walk to all three, watch the animals for a while; logs what happened.
async function animalsTest(test) {
  const put = (x, y) => { Object.assign(player, { x, y, yS: null, target: null, path: [] }); player.place(); }, at = new URLSearchParams(location.search).get('at') || 'cow';
  const first = pastures.find(p => p.st.animal === at);
  if (!first) return toast('The animal farms are only on an island from the Studio.', 9000);
  put(...siteToIsland(first.st, 1.5, -8.5)); player.yaw = first.st.yaw + Math.PI; player.place(); playerView();
  window.__animals = { pastures, player, setMood, run, open: (a) => openPasture(pastures.find(p => p.st.animal === a)), fill: () => WORLD.setPasture(WORLD.pasture, { madeAt: 1 }), leave: () => WORLD.leavePasture(), renderer, siteProblem, draw: () => { renderer.render(scene, camera); return renderer.domElement.toDataURL('image/jpeg', 0.92); },
    look: (animal, turn, up, far, high = 2, x = 0, y = 0) => { camMode = 'free'; const { st } = pastures.find(p => p.st.animal === animal), [gx, gy] = siteToIsland(st, x, y), a = st.yaw + turn; controls.minDistance = 0.5; controls.target.set(gx, st.level + high, -gy); camera.position.set(gx + Math.sin(a) * far, st.level + high + up, -gy + Math.cos(a) * far); controls.update(); } };
  if (!test) return toast('The cow farm, the pig farm and the goat farm. Find all three under Places. Tap a building to buy the farm: one for each player. Milk, truffles and wool come 20 times faster. Nothing is saved.', 9000);
  const log = {};
  for (const { st, shop, herd } of pastures) {
    const spot = shop.obj.userData.spot, solid = (x, y) => { const p = siteToIsland(st, x, y); return blocked(...p, groundAt(...p)); }, before = shop.speed;
    put(...siteToIsland(st, 0, -13)); await run(0.2);
    task = { kind: 'pasture', farm: st.animal, at: spot, near: 1.6 }; player.walkTo(...spot);
    let t = 0; for (; t < 40 && task; t += 0.5) { await run(0.5); await new Promise(r => setTimeout(r, 2)); }
    const arrived = +Math.hypot(player.x - spot[0], player.y - spot[1]).toFixed(1), says = $('shopTitle').textContent.startsWith(st.name) && !$('shopSheet').hidden, from = herd.animals.map(a => [a.x, a.y]), gone = herd.animals.map(() => 0);
    const [px, py] = siteToIsland(st, (st.paddock[0] + st.paddock[2]) / 2, -13); put(px, py);
    const awake = shop.speed > before; let out = 0, trees = 0;
    for (let i = 0; i < 800; i++) {
      herd.update(0.08, [player]);
      herd.animals.forEach((a, k) => { gone[k] = Math.max(gone[k], Math.hypot(a.x - from[k][0], a.y - from[k][1])); if (!a.post && blocked(a.x, a.y, groundAt(a.x, a.y))) out++; });
    }
    for (const { sl, cleared } of treeById.values()) if (!cleared && clearsTree(st, sl.x, sl.y)) trees++;
    const heights = plotGrid(st.fp).map(p => terrainGroundAt(...siteToIsland(st, ...p)));
    const wide = [...SHOPS, ...PAVED].map(s => Math.hypot(s.x - st.x, s.y - st.y));
    log[st.animal] = { arrived, awake, says, blocks: solid(0, 0) && solid(...st.solid.at(-1).slice(0, 2)), front: !solid(1, -7), out, trees, walk: herd.animals.filter(a => !a.post).length, walked: gone.filter(d => d > 0.6).length, still: gone.filter((d, i) => herd.animals[i].post && d === 0).length,
      uneven: +(Math.max(...heights) - Math.min(...heights)).toFixed(2), home: siteProblem(...siteToIsland(st, 0, -8), st.yaw), place: PLACES.some(p => p.name === st.place), fromShops: Math.round(Math.min(...wide)) };
    herd.greet(0); await run(0.3); log[st.animal].hops = herd.animals[0].hop > 0; window.__log = log;
  }
  // buy the cow farm, collect, sell; then no other farm, not even the hens
  const wait = (ms) => new Promise(r => setTimeout(r, ms)), sheet = () => $('shopList').textContent, button = () => $('shopList').querySelector('button'), press = async (text) => { [...$('shopList').querySelectorAll('button')].find(b => b.textContent.startsWith(text)).click(); await wait(20); };
  const [cow, pig, goat] = ['cow', 'pig', 'goat'].map(a => pastures.find(p => p.st.animal === a)), me = WORLD.me, wood = WORLD.village.wood, coins = me.coins, buy = (id) => WORLD.buyPasture(id).then(() => 'bought', e => e.message);
  const home = WORLD.buildings; WORLD.buildings = []; openPasture(cow); log.noHome = { button: button().textContent, rule: await buy('cow') }; WORLD.buildings = home;
  openPasture(cow); await press('Buy'); log.bought = { mine: WORLD.pasture?.id, coins: me.coins - coins, wood: WORLD.village.wood - wood, sheet: /Nothing ready yet/.test(sheet()) };
  log.yours = yoursInPlaces();
  openPasture(goat); log.second = { button: button().textContent, off: button().disabled, rule: await buy('goat') }; openFarm(); log.hens = { button: button().textContent, rule: await WORLD.claimFarm().then(() => 'moved in', e => e.message) }; closeShop();
  WORLD.setPasture(WORLD.pasture, { madeAt: Date.now() - 100 * 60000 }); await run(1.5);
  put(...cow.shop.obj.userData.spot); updatePastures(0.1); log.seen = cow.goods.mesh.count; const next = nextAction(); log.pill = next?.text;
  next.run(); for (let t = 0; t < 40 && !me.goods.milk; t++) { await run(0.25); await wait(5); }
  updatePastures(0.1); log.milk = { ...me.goods, left: cow.goods.mesh.count };
  const purse = me.coins; await sellGoods(); log.sold = { coins: me.coins - purse, goods: { ...me.goods }, says: $('toast').textContent };
  openPasture(cow); await press('Give up'); await press('Yes'); log.back = { coins: me.coins - purse - log.sold.coins, free: !WORLD.pasture, yours: yoursInPlaces() };
  WORLD.names.set('a-friend', 'Fern'); WORLD.setPasture(pastureRow('pig'), { owner: 'a-friend', madeAt: Date.now() }); openPasture(pig); log.fern = { sheet: /Fern owns the pig farm/.test(sheet()), rule: await buy('pig') }; closeShop();
  log.both = await WORLD.claimFarm().then(() => buy('goat'));
  console.log('ANIMALS ' + JSON.stringify(log));
}
// ?demo=clover: 30 stumps and full pockets, nothing is saved. ?demo=clovertest: fill the jar, watch it plant two stumps, let a night pass; logs what happened.
async function foresterTest(test) {
  const wait = (ms) => new Promise(r => setTimeout(r, ms)), log = {}, F = () => WORLD.forester;
  const near = [...treeById].filter(([, t]) => !t.cleared).sort(([, a], [, b]) => Math.hypot(a.sl.x - CLOVER_HOME.x, a.sl.y - CLOVER_HOME.y) - Math.hypot(b.sl.x - CLOVER_HOME.x, b.sl.y - CLOVER_HOME.y)).map(([id]) => id);
  for (const id of near.filter((_, i) => i < 60 && i % 2)) { WORLD.cut.set(id, { at: null, wood: null, by: null }); showTree(id, false); }
  Object.assign(player, { x: robotStore.obj.userData.spot[0], y: robotStore.obj.userData.spot[1], yS: null, target: null, path: [], yaw: ROBOTS.yaw + Math.PI }); player.place(); playerView(); await WORLD.countForest();
  // the clock of the game runs ahead by itself in tests, so its minute is moved instead
  const cam = (far, up, turn = 0, lift = -0.2) => { camMode = 'free'; const { x, z, y } = clover.obj.position, a = clover.at.yaw + turn; controls.minDistance = 0.5; controls.target.set(x, y + lift, z); camera.position.set(x + Math.sin(a) * far, y + up, z + Math.cos(a) * far); controls.update(); };
  window.__clover = { clover, WORLD, player, run, cam, setMood, openRobots, CLOVER_HOME, near, stumps, get job() { return foresterJob; }, draw: () => { renderer.render(scene, camera); return renderer.domElement.toDataURL('image/jpeg', 0.92); } };
  if (!test) return toast('30 trees are gone. Fill the jar for Clover at the robot store and it plants them again. Nothing is saved.', 9000);
  const give = async (label) => { openRobots(); const b = [...$('shopList').children[0].querySelectorAll('button')].find(e => e.textContent.startsWith(label)); b.click(); await wait(60); };
  log.start = { stumps: WORLD.forest.stumps, job: F().tree, home: Math.hypot(clover.at.x - CLOVER_HOME.x, clover.at.y - CLOVER_HOME.y) < 0.1, free: !blocked(CLOVER_HOME.x, CLOVER_HOME.y, groundAt(CLOVER_HOME.x, CLOVER_HOME.y)) };
  WORLD.me.coins = 390; await give('Give 50'); await give('Give 50'); log.jar = { jar: F().jar, coins: WORLD.me.coins, text: $('shopList').children[0].textContent };
  await give('Give 290'); log.poor = F().jar; WORLD.me.coins = 500; await give('Give the last 10');
  log.paid = { jar: F().jar, coins: WORLD.me.coins, job: F().tree != null, over: await WORLD.giveForester(5).then(() => 'taken', e => e.message) }; closeShop();
  // one whole job in real order: the steps follow the time that is left
  const seen = [], first = F().tree, wood = kindAt(first), stump = [...foresterJob.stump], start = Date.now(), due = F().due;
  let far = 0, last = [clover.at.x, clover.at.y], t = 0, lowAt = null;
  for (; t < 63; t += 1 / 15) {                                                // a minute of game time in a few seconds
    clover.update(1 / 15, foresterJob, { awake: true, now: due - 60000 + t * 1000 });
    if (seen.at(-1) !== clover.doing) seen.push(clover.doing);
    far = Math.max(far, Math.hypot(clover.at.x - last[0], clover.at.y - last[1])); last = [clover.at.x, clover.at.y];
    if (clover.doing === 'lower') lowAt ??= t;
  }
  log.job = { seen, jump: +far.toFixed(2), early: lowAt != null && lowAt < 56, there: +Math.hypot(clover.at.x - stump[0], clover.at.y - stump[1]).toFixed(2), real: Date.now() - start < 50000 };
  if (/hold/.test(location.search)) { window.__held = true; return; }
  const later = async (ms) => { F().due -= ms; await WORLD.askForester(); await run(0.3); };
  await later(F().due - Date.now() + 10);
  log.planted = { n: F().planted, growing: growing.has(first), stump: stumps.has(first), same: kindAt(first) === wood, next: F().tree !== first && stumps.has(F().tree), left: WORLD.forest.stumps };
  WORLD.cut.get(first).at = Date.now() - 1; await run(0.5); await WORLD.countForest(); const c = WORLD.cut.get(first);
  log.free = { state: treeState(c), owner: treeOwner(c), why: whyNot(treeById.get(first).sl) };
  await later(8 * 3600000); await run(1);                                        // nobody was here for a night
  log.night = { planted: F().planted, stumps: WORLD.forest.stumps, drawn: stumps.size, growing: growing.size, job: F().tree, says: (openRobots(), $('shopList').children[0].textContent.replace('Look at it', '')) }; closeShop();
  renderer.render(scene, camera);
  console.log('CLOVER ' + JSON.stringify(log));
}
// ?demo=robots: the robot store with full pockets. ?demo=robotstest: buy all three, chop and deliver with Lug; logs what happened.
async function robotTest(test) {
  const wait = (ms) => new Promise(r => setTimeout(r, ms)), log = {}, solid = (x, y) => blocked(x, y, groundAt(x, y));
  const [sx, sy] = siteToIsland(ROBOTS, -1.5, -9);
  Object.assign(player, { x: sx, y: sy, yS: null, target: null, path: [], yaw: ROBOTS.yaw + Math.PI }); player.place(); playerView();
  window.__robots = { ROBOTS, buddies, player, WORLD, setMood, run, draw: () => { renderer.render(scene, camera); return renderer.domElement.toDataURL('image/jpeg', 0.9); }, open: openRobots, visit: visitRobots, buy: async (id) => { await WORLD.buyBuddy(id); buddies.set(player, WORLD.me.robots, true); },
    cam: (at, from) => { camMode = 'free'; controls.minDistance = 0.5; controls.target.set(...at); camera.position.set(...from); controls.update(); },
    look: (turn, up, far, at = 2, x = 0, y = 0) => { camMode = 'free'; const [gx, gy] = siteToIsland(ROBOTS, x, y), a = ROBOTS.yaw + turn, h = groundAt(ROBOTS.x, ROBOTS.y); controls.minDistance = 0.5; controls.target.set(gx, h + at, -gy); camera.position.set(gx + Math.sin(a) * far, h + at + up, -gy + Math.cos(a) * far); controls.update(); } };
  if (!test) return toast('Try it out: tap the robot store. Your pockets are full and nothing is saved.', 9000);
  const own = () => [...$('shopList').children].filter(li => !li.dataset.forester), press = async (row) => { own()[row].querySelector('button').click(); await wait(60); };       // Clover is everyone's: ?demo=clovertest
  visitRobots();
  for (let t = 0; t < 90 && $('shopSheet').hidden; t++) { await run(0.5); await wait(5); }
  log.shop = { open: !$('shopSheet').hidden, title: $('shopTitle').textContent, rows: own().length, noGarden: own()[0].querySelector('button').textContent, blocks: solid(ROBOTS.x, ROBOTS.y), gap: +(terrainGroundAt(ROBOTS.x, ROBOTS.y) - terrainGroundAt(...robotStore.obj.userData.spot)).toFixed(2) };
  const gaze = async (x) => { const [gx, gy] = siteToIsland(ROBOTS, x, -4.5); Object.assign(player, { x: gx, y: gy, yS: null, path: [], target: null }); player.place(); for (let t = 0; t < 30; t++) robotStore.update(0.05, whoStandsAt(ROBOTS)); return robotStore.gaze.x; };
  const spot = [player.x, player.y];
  log.eyes = { left: await gaze(-5) < -0.3, right: await gaze(5) > 0.3 };
  Object.assign(player, { x: spot[0], y: spot[1], yS: null }); player.place();
  const home = WORLD.buildings; WORLD.buildings = []; openRobots();
  log.locked = { button: !!own()[2].querySelector('button'), says: await WORLD.buyBuddy('lug').then(() => 'sold', e => e.message) };
  WORLD.buildings = home; openRobots();
  // a quarter faster with Gust, and slow when tired, with or without it (the walking speed itself: metres covered jitter on a slow machine)
  const pace = async (stamina) => { WORLD.setStamina(stamina, null); await run(0.1); return player.speed; };
  const slow = await pace(5), plain = await pace(100);
  await press(1); await press(2); await press(3);
  log.pace = { gust: +(await pace(100) / plain).toFixed(2), tired: +(await pace(5) / slow).toFixed(2) }; WORLD.setStamina(100, null);
  Object.assign(player, { x: spot[0], y: spot[1], yS: null, target: null, path: [] }); player.place();
  log.bought = { coins: WORLD.me.coins, robots: WORLD.me.robots, buttons: own().filter(li => li.querySelector('button')).length };
  log.twice = await WORLD.buyBuddy('lug').then(() => 'sold', e => e.message);
  closeShop();
  const mine = buddies.of(player);
  for (let t = 0; t < 200 && ![...mine.values()].every(Boolean); t++) await wait(50);
  WORLD.me.carrying = 'wood'; WORLD.me.log = 'oak'; setCarrying(player, true); await run(0.2);
  log.packed = mine.get('lug').obj.children.some(o => o.geometry === LOG.geometry && o.visible);
  visitStore();
  let through = 0, far = 0, blows = 0;
  for (let t = 0; t < 400 && WORLD.me.carrying; t++) { await run(0.1); await wait(2); const at = mine.get('lug').at; through += solid(...at); far = Math.max(far, Math.hypot(at[0] - player.x, at[1] - player.y), ...['glim', 'gust'].map(n => mine.get(n).obj.position.distanceTo(player.obj.position))); blows = Math.max(blows, mine.get('gust').blow); }
  log.sold = { coins: WORLD.me.coins, wood: WORLD.village.wood }; log.through = through; log.close = far < 3.2; log.blows = blows > 0.8;
  addPeer({ id: 'pal', name: 'Pal', look: 2, x: player.x + 2, y: player.y, robots: ['glim', 'gust', 'rogue'] });
  for (let t = 0; t < 200 && !buddies.of(peers.get('pal'))?.get('glim'); t++) await wait(50);
  log.friendPace = +(peers.get('pal').speed / WALK).toFixed(2); log.friend = [...buddies.of(peers.get('pal'))?.keys() ?? []];
  const his = buddies.of(peers.get('pal')).get('glim').obj; removePeer('pal');   log.left = !his.parent;
  // detach Lug at the store, take it along again from the bag
  const tap = async (list, start, text) => { [...list.children].find(li => li.textContent.startsWith(start)).querySelectorAll('button').forEach(e => { if (e.textContent === text) e.click(); }); await wait(60); };
  openRobots(); await tap($('shopList'), 'Lug', 'Detach'); closeShop();
  log.detached = { with: [...WORLD.me.robots], drawn: buddies.of(player).has('lug'), logs: logsOf(WORLD.me) };
  openBag(); await tap($('bagList'), 'Lug', 'Take along'); closeBag();
  for (let t = 0; t < 200 && !buddies.of(player).get('lug'); t++) await wait(50);
  log.attached = { with: [...WORLD.me.robots].sort(), drawn: !!buddies.of(player).get('lug'), logs: logsOf(WORLD.me) };
  await run(0.3); renderer.render(scene, camera);
  console.log('ROBOTS ' + JSON.stringify(log));
}
// ?demo=dress: full pockets, a cottage of your own and three friends in hats. ?demo=dresstest: try on, buy, change and take off hats, paint the cottage; logs what happened.
async function dressTest(test) {
  const wait = (ms) => new Promise(r => setTimeout(r, ms)), log = {}, until = async (ok) => { for (let i = 0; i < 100 && !ok(); i++) await wait(50); };
  const [ax, ay] = freePlotNear(player.x, player.y, PLOT), at = { x: ax, y: ay, yaw: Math.atan2(player.x - ax, ay - player.y) }, me = WORLD.me, hatOn = (w) => w.parts.head.getObjectByName('hat')?.geometry, tops = (w) => { w.parts.head.geometry.computeBoundingBox(); return +w.parts.head.geometry.boundingBox.max.y.toFixed(2); };
  const b = { id: 'trial', owner: WORLD.id, kind: 'home', level: test ? 1 : 3, ...at, doneAt: 0 };
  WORLD.buildings.push(b); await raiseHome(b);
  window.__log = log;                                                      // how far it got, for the test report
  const h = homes.get('trial'), coat = (n) => { let found = null; h.model.obj.traverse(o => { if (o.isMesh && o.material.name === n) found = o.material.customProgramCacheKey().includes('-coat'); }); return found; };
  const stand = ([x, y], [tx, ty]) => { Object.assign(player, { x, y, yS: null, path: [], target: null, yaw: Math.atan2(tx - x, -(ty - y)) }); player.place(); playerView(); };
  const press = async (row, text) => { [...$('shopList').children].find(li => li.textContent.startsWith(row)).querySelectorAll('button').forEach(e => { if (e.textContent.startsWith(text)) e.click(); }); await wait(60); };
  const shelf = tailor.obj.userData.spot;
  if (!test) {
    stand(siteToIsland(h.st, 1.6, -5.2), [at.x, at.y]);
    for (const [i, hat] of ['teapot', 'mushroom', 'inventor'].entries()) { const [x, y] = siteToIsland(h.st, -3.2 + 1.5 * i, -4.3); await addPeer({ id: 'pal' + i, name: ['Fern', 'Otto', 'Juno'][i], look: [7, 10, 12][i], hat, shoe: ['ducks', 'frogs', 'wings'][i], x, y, yaw: h.st.yaw }); }
    window.__dress = { WORLD, player, run, h, openHome, openPaint, openHats, shelf, counter: [tailor.obj.position.x, -tailor.obj.position.z], tailor, TAILOR, groundAt, openTailor, visitTailor, camera, controls, free: () => { camMode = 'free'; }, draw: () => { renderer.render(scene, camera); return renderer.domElement.toDataURL('image/jpeg', 0.92); }, stand, setView, setMood };
    return toast('Try it out: tap your home and choose Paint, or visit the tailor for hats and shoes. Nothing is saved.', 9000);
  }
  stand([CAMP.x + 9, CAMP.y], shelf); visitTailor(); const came = Date.now(); while (!peeking() && Date.now() - came < 60000) { await run(0.25); await wait(5); }
  const needle = tailor.obj.getObjectByName('needle'), ups = []; for (let i = 0; i < 40; i++) { tailor.update(0.05); ups.push(needle.position.y); }
  log.tailor = { near: atTailor(), sews: Math.max(...ups) - Math.min(...ups) > 0.05, blocks: blocked(TAILOR.x, TAILOR.y, groundAt(TAILOR.x, TAILOR.y)), place: PLACES.some(p => p.name === 'Tailor'), home: siteProblem(TAILOR.x - 9, TAILOR.y + 5, 0) };
  log.home = { list: yoursInPlaces(), off: +Math.hypot(...((p) => [p.x - homeDoor(h)[0], p.y - homeDoor(h)[1]])(placeGroups()[0][1][0])).toFixed(1) };
  log.shelf = { rows: $('shopList').children.length, title: $('shopTitle').textContent };
  await press('Teapot', 'Try on'); await until(() => hatOn(player)); log.tried = { on: !!hatOn(player), coins: me.coins, hat: me.hat, flat: tops(player) };
  closeShop(); await until(() => !hatOn(player)); log.back = { on: !!hatOn(player) };
  openHats(); await press('Teapot', 'Buy'); await until(() => hatOn(player)); log.bought = { on: !!hatOn(player), coins: me.coins, hats: me.hats, hat: me.hat };
  log.twice = await WORLD.buyHat('teapot').catch(e => e.message); log.notMine = await WORLD.wearHat('straw').catch(e => e.message);
  closeShop(); await wait(100); log.kept = !!hatOn(player);
  const shoeOn = (w) => ['leg_L', 'leg_R'].every(n => w.parts[n].getObjectByName('shoe')?.visible && w.parts[n].geometry === w.parts[n].userData.bare);
  openHats(); await press('What are', 'Shoes'); await press('Frog', 'Try on'); await until(() => shoeOn(player)); log.shoes = { rows: $('shopList').children.length, tried: shoeOn(player), hat: !!hatOn(player), shoe: me.shoe };
  closeShop(); await until(() => !shoeOn(player)); log.shoes.back = !shoeOn(player);
  openHats('shoes'); await press('Tulip', 'Buy'); await until(() => shoeOn(player)); log.shoes.bought = { on: shoeOn(player), hat: !!hatOn(player), coins: me.coins, shoe: me.shoe, twice: await WORLD.buyShoes('clogs').catch(e => e.message), notMine: await WORLD.wearShoes('wings').catch(e => e.message) };
  wearSkates(player, 'trout'); log.shoes.skates = { on: shoeOn(player), boots: player.parts.leg_L.geometry === player.parts.leg_L.userData.boots }; wearSkates(player, null); log.shoes.after = shoeOn(player);
  await press('Tulip', 'Take off'); await until(() => !shoeOn(player)); log.shoes.off = { on: shoeOn(player), shoe: me.shoe, mine: me.shoes.length }; closeShop(); await wait(100); me.coins += RULES.shoes.clogs.price;
  stand(siteToIsland(h.st, -1, -7), [at.x, at.y]);
  openBag(); [...$('bagList').querySelectorAll('button')].find(e => e.textContent === 'Change').click(); log.mine = $('shopList').children.length;
  await press('Teapot', 'Take off'); await until(() => !hatOn(player)); log.off = { on: !!hatOn(player), hat: me.hat, hats: me.hats.length };
  openHome(h); await press('Paint', 'Choose'); log.hut = { roof: $('shopList').children[1].textContent, pots: $('shopList').querySelectorAll('.pots button').length, noRoof: await WORLD.paintHome('roof', 'sky').catch(e => e.message) };
  const pot = async (row, label) => { [...$('shopList').children].find(li => li.textContent.startsWith(row)).querySelector(`[aria-label="${label}"]`).click(); await wait(300); };
  await pot('Door', 'Berry'); log.look = { door: coat('door'), saved: b.door ?? null, coins: me.coins };
  closeShop(); await wait(100); log.lookedOnly = coat('door');
  openPaint(h); await pot('Door', 'Berry'); await press('Door', 'Paint'); await wait(300); log.painted = { door: coat('door'), shutters: coat('paint'), saved: b.door, coins: me.coins };
  b.level = 2; await showHome(h); log.grown = { door: coat('door'), roof: coat('roof') };
  openPaint(h); await pot('Roof', 'Sky'); await press('Roof', 'Paint'); await wait(300); log.roof = { roof: coat('roof'), ridge: coat('clay'), saved: b.roof, coins: me.coins };
  await pot('Door', 'As it was built'); await press('Door', 'Take it off'); await wait(300); log.plain = { door: coat('door'), roof: coat('roof'), saved: b.door, coins: me.coins };
  closeShop();
  const pal = await addPeer({ id: 'pal', name: 'Fern', look: 1, hat: 'mushroom', x: player.x + 2, y: player.y, yaw: 0 }), news = async (more) => { WORLD.emit('peer', { id: 'pal', x: pal.x, y: pal.y, yaw: 0, ...more }); await wait(300); return !!hatOn(pal); };
  log.friend = { comes: !!hatOn(pal), stays: await news({ look: 5 }), off: await news({ hat: null }), odd: await news({ hat: 'crown' }), straw: await news({ hat: 'straw' }), shoes: (await news({ shoe: 'wings' }), shoeOn(pal)), odder: (await news({ shoe: 'crown' }), !shoeOn(pal)) };
  removePeer('pal');
  console.log('DRESS ' + JSON.stringify(log));
}
// ?demo=prints: six friends, each in another pair, walk up and down beside each other in the snow and leave their footprints (&at=sand on the beach, &at=road on a dirt road). Nothing is saved.
// A place where `n` can walk side by side for `long` metres on one kind of ground: [x, y, dx, dy], or null.
function softPlace(kind, n = 1, long = 5, apart = 0.75) {
  const around = [[player.x, player.y], ...DIRT_ROADS.filter(r => !r.stairs).flatMap(r => r.pts)];
  for (const [a, b] of around) for (let r = 0; r <= 12; r += 3) for (let k = 0; k < (r ? 8 : 1); k++) for (let t = 0; t < 8; t++) {
    const x = a + r * Math.cos(k * Math.PI / 4), y = b + r * Math.sin(k * Math.PI / 4), dx = Math.cos(t * Math.PI / 4), dy = Math.sin(t * Math.PI / 4);
    let ok = true;
    for (let i = 0; ok && i < n; i++) for (let d = 0; ok && d <= long; d += 0.5) { const u = (i - (n - 1) / 2) * apart, p = [x + dx * d - dy * u, y + dy * d + dx * u]; ok = softAt(...p) === kind && !blocked(...p, groundAt(...p)); }
    if (ok) return [x, y, dx, dy];
  }
  return null;
}
async function printsDemo() {
  const kind = (/at=(sand|road)/.exec(location.search) || [0, 'snow'])[1], shoes = SOLES.map((s, i) => (i ? s : null)), long = 7, apart = kind === 'road' ? 0.6 : 0.95;
  SNOW.hold = { lies: kind === 'snow' ? 1 : 0, falls: 0 }; await run(0.1);
  const at = softPlace(kind, shoes.length, long, apart);
  if (!at) return toast('No free place for the walk here.', 9000);
  const [x, y, dx, dy] = at, spot = (i, d) => { const u = (i - (shoes.length - 1) / 2) * apart; return { x: x + dx * d - dy * u, y: y + dy * d + dx * u }; };
  const all = await Promise.all(shoes.map((shoe, i) => addPeer({ id: 'p' + i, name: shoe ? RULES.shoes[shoe].name : 'Own boots', look: i + 1, shoe, ...spot(i, 0), yaw: Math.atan2(dx, -dy) })));
  Object.assign(player, { x: x + dx * (long / 2) - dy * 5.5, y: y + dy * (long / 2) + dx * 5.5, yS: null, path: [], target: null }); player.place(); playerView();
  let far = false;
  const go = () => { far = !far; all.forEach((w, i) => Object.assign(w.net, spot(i, far ? long : 0))); };
  go(); setInterval(go, 6000);
  window.__prints = { all, spot, at, run, PRINTS, SNOW, camera, controls, groundAt, setMood, free: () => { camMode = 'free'; }, draw: () => { renderer.render(scene, camera); return renderer.domElement.toDataURL('image/jpeg', 0.92); } };
  toast('Every pair leaves its own footprints. Nothing is saved.', 9000);
}
// ?demo=manners: all 16 villagers around you, each at the work of their trade. ?demo=mannerstest: a scene, walking off in the middle of it, other gestures; logs what happened.
async function mannersTest(test) {
  const log = {}, start = [player.x, player.y], face = Math.PI;
  const all = await Promise.all(SCENE_NAMES.map((name, i) => { const x = start[0] + (i % 4 - 1.5) * 2.2, y = start[1] + 3 + Math.floor(i / 4) * 2.2; return addPeer({ id: 'm' + i, name, look: i + 1, x, y, yaw: 0 }); }));
  if (!test) { await run(0.05); all.forEach((w, i) => { w.wait = 0.5 + i * 0.6; }); window.__manners = { all, playScene, run, player, camera, controls, draw: () => { renderer.render(scene, camera); return renderer.domElement.toDataURL('image/jpeg', 0.92); }, free: () => { camMode = 'free'; } }; return toast('All 16 villagers with their own scene. Walk around and watch. Nothing is saved.', 9000); }
  const tool = (w) => !!w.obj.userData.own?.prop?.visible, empty = (w) => w.parts.arm_L.visible && w.parts.arm_R.visible, home = (w) => ['body', 'head', 'arm_L', 'arm_R'].every(n => Math.abs(w.parts[n].position.x - w.parts[n].userData.home.x) + Math.abs(w.parts[n].position.z - w.parts[n].userData.home.z) < 1e-6 && w.parts[n].rotation.y === 0);
  all.forEach(w => playScene(w)); await run(1.5);
  log.scenes = all.filter(w => w.scene).length; log.tools = all.filter(tool).map(w => w.name); log.oneArm = all.filter(tool).every(w => !empty(w));
  act(all[0], 'cheer', 1); setCarrying(all[1], true); all[2].net.x += 4; await run(0.6);
  log.stops = [0, 1, 2].map(i => !all[i].scene && !tool(all[i]) && empty(all[i])); log.cheer = home(all[0]) && all[0].parts.arm_L.rotation.x < -2; log.log = +all[1].parts.arm_R.rotation.x.toFixed(1);
  const steps = [2, 9].map(i => { const w = all[i], p = w.phase; w.net.x += 9; return [w, p]; }); await run(1); log.faster = steps[0][0].phase - steps[0][1] > steps[1][0].phase - steps[1][1] + 1; log.leans = all[2].parts.body.rotation.x > 0.1;
  await run(8); log.over = all.slice(3).every(w => w.scene ? w.scene.t < 6.5 : !tool(w) && empty(w));
  endScene(player); playScene(player); await run(0.8); log.you = !!player.scene; await dress(player, 6, 'teapot', 'ducks'); await run(0.1); log.dressed = { scene: !!player.scene, arms: empty(player) };
  console.log('MANNERS ' + JSON.stringify(log));
}
// ?demo=stamina: a tired villager with a cottage and coins, yours to play with. ?demo=staminatest: chop, get tired, sit, drink, sleep; logs what happened.
async function staminaDemo(test) {
  const wait = (ms) => new Promise(r => setTimeout(r, ms)), log = {}, full = () => Math.round(WORLD.stamina);
  const at = freeRow(3)[1];                                                 // open ground on both sides
  if (!test) {
    const b = { id: 'trial', owner: WORLD.id, kind: 'home', level: 2, ...at, doneAt: 0 };
    WORLD.buildings.push(b); await raiseHome(b);
    const [x, y] = siteToIsland(homes.get('trial').st, -1, -4.4);
    Object.assign(player, { x, y, yS: null, path: [], target: null, yaw: Math.atan2(at.x - x, -(at.y - y)) }); player.place(); playerView();
    WORLD.me.coins = 60; WORLD.me.tools = ['axe', 'hammer']; WORLD.setStamina(26); refreshHud();
    window.__stamina = { WORLD, player, run, homes, openHome, openBar };
    return toast('Try it out: chop a few trees until you get tired, then tap your home to sleep or visit the tavern. Nothing is saved.', 9000);
  }
  const stroll = async () => { keys.add('ArrowUp'); await run(1); keys.clear(); await run(0.5); };
  WORLD.me.coins = 20; TREES.keep = 0; refreshHud();                          // the test island has few trees
  let tree = null, best = 1e9;
  for (const { sl } of treeById.values()) { const d = Math.hypot(sl.x - player.x, sl.y - player.y); if (!sl.hidden && !needsAxe(sl) && d < best) { best = d; tree = sl; } }
  goChop(tree);
  for (let t = 0; t < 120 && !WORLD.me.carrying; t++) { await run(0.5); await wait(5); }
  log.chopped = { wood: WORLD.me.carrying, stamina: full(), hud: $('staminaBar').innerText.replace(/\s+/g, ' ').trim() };
  WORLD.me.carrying = WORLD.me.log = null; setCarrying(player, false); WORLD.me.tools = ['axe']; tree = [...treeById.values()].find(t => t.sl !== tree && !t.sl.hidden).sl;
  await run(2);
  WORLD.setStamina(2); await run(0.1);
  log.slower = +(player.speed / WALK).toFixed(2);
  goChop(tree);
  log.refused = { task: !!task, says: $('toast').textContent, chop: await WORLD.chop(tree.item[3], 'pine') };
  log.pill = nextAction()?.text;
  emote('sit'); await run(0.2);
  WORLD.me.staminaAt -= 90000; await run(0.1);
  log.sat = { rest: WORLD.me.rest, stamina: full() };
  await stroll();
  log.up = WORLD.me.rest;
  WORLD.setStamina(5);
  openBar(); const [cider, brew] = $('shopList').querySelectorAll('button');
  log.bar = [cider.textContent, brew.textContent];
  brew.click(); await wait(50); await run(4);
  log.drunk = { coins: WORLD.me.coins, stamina: full() };
  const b = { id: 'trial', owner: WORLD.id, kind: 'home', level: 1, ...at, doneAt: 0 }, h = () => homes.get('trial');
  WORLD.buildings.push(b); await raiseHome(b);
  const [x, y] = siteToIsland(h().st, -1, -7); Object.assign(player, { x, y, yS: null, path: [], target: null });
  WORLD.setStamina(40); openHome(h());
  [...$('shopList').querySelectorAll('button')].find(e => e.textContent === 'Sleep').click();
  for (let t = 0; t < 60 && !player.asleep; t++) { await run(0.5); await wait(5); }
  log.asleep = { hidden: !player.obj.visible, rest: WORLD.me.rest, pill: nextAction()?.text, zzz: !!player.zzz.parent };
  WORLD.me.staminaAt -= 30000; await run(0.1);
  log.slept = Math.round(WORLD.stamina / 5) * 5;                             // 40 and 25 more in half a minute
  await stroll();
  log.early = { asleep: player.asleep, visible: player.obj.visible, rest: WORLD.me.rest };
  goSleep(h());
  for (let t = 0; t < 60 && !player.asleep; t++) { await run(0.5); await wait(5); }
  WORLD.me.staminaAt -= 120000; await run(0.2);
  log.morning = { asleep: player.asleep, stamina: full() };
  addPeer({ id: 'pal', name: 'Pal', look: 2, x: player.x + 2, y: player.y });
  for (let t = 0; t < 200 && !peers.get('pal'); t++) await wait(50);
  const pal = peers.get('pal'), news = (more) => { WORLD.emit('peer', { id: 'pal', x: player.x + 2, y: player.y, yaw: 0, ...more }); return run(0.1); };
  await news({ asleep: true, tired: true }); log.friend = { hidden: !pal.obj.visible, slow: pal.speed < 2 };
  await news({ asleep: false, tired: false }); log.friendUp = { hidden: !pal.obj.visible, slow: pal.speed < 2 };
  renderer.render(scene, camera);
  console.log('STAMINA ' + JSON.stringify(log));
}
// ?demo=crave: beside the tavern with two friends, you fancy soup, nothing is saved. ?demo=cravetest: the right and the wrong dish, company, a treat, the innkeeper; logs what happened.
async function craveDemo(test) {
  const wait = (ms) => new Promise(r => setTimeout(r, ms)), log = {}, { spot } = barObj.userData, C = RULES.craving;
  const stand = (x, y) => { Object.assign(player, { x, y, yS: null, path: [], target: null }); player.place(); };
  const friend = async (id, name, look, x, y, more) => { addPeer({ id, name, look, x, y }); for (let t = 0; t < 200 && !peers.get(id); t++) await wait(50); WORLD.emit('peer', { id, x, y, yaw: 0, ...more }); return peers.get(id); };
  const wish = (what) => { WORLD.me.happyUntil = 0; WORLD.keepCraving({ what, left: C.lasts, next: 0, happy: 0 }); return run(0.1); };
  const press = async (text) => { [...$('shopList').querySelectorAll('button')].find(b => b.textContent.startsWith(text) || b.closest('li').textContent.startsWith(text)).click(); await wait(80); await run(0.3); };
  const how = () => ({ craves: WORLD.craving, happy: WORLD.happy, coins: WORLD.me.coins });
  stand(...freeSpot(spot[0], spot[1] - 5)); player.yaw = Math.PI; playerView();
  WORLD.me.coins = 60; WORLD.me.tools = ['axe', 'hammer']; WORLD.setStamina(40); refreshHud();
  window.__crave = { camera, WORLD, player, peers, wishes, run, wish, friend, stand, spot, openBar, setMood, innkeeper, freeSpot, draw: () => { renderer.render(scene, camera); return renderer.domElement.toDataURL('image/jpeg', 0.92); },
    cam: (at, from) => { camMode = 'free'; controls.minDistance = 0.5; controls.target.set(...at); camera.position.set(...from); controls.update(); } };
  if (!test) {
    const [fx, fy] = freeSpot(player.x + 2.4, player.y + 1.5), [gx, gy] = freeSpot(player.x - 2.4, player.y + 1.2);
    await friend('pal', 'Pal', 2, fx, fy, { craves: 'cider', happy: false }); await friend('fern', 'Fern', 6, gx, gy, { craves: null, happy: true });
    await wish('soup');
    const treat = WORLD.treat.bind(WORLD);                                  // a made-up friend is happy as soon as you treat them
    WORLD.treat = async (id, what) => { const left = await treat(id, what); if (left != null) { const w = peers.get(id); WORLD.emit('peer', { id, x: w.x, y: w.y, yaw: 0, craves: null, happy: true }); act(w, 'cheer', 1.6); } return left; };
    return toast('Try it out: you fancy garden soup. Tap the tavern, and treat Pal to a cider. Nothing is saved.', 9000);
  }
  log.quiet = { ...how(), due: Math.round((WORLD.me.craveNext - Date.now()) / 60000) };
  WORLD.me.craveNext = Date.now() - 1; await run(0.2); await wait(20); await run(0.2);
  log.comes = { dish: Object.hasOwn(RULES.drinks, WORLD.craving), bubble: !!wishes.of(player)?.bubble.visible, says: $('toast').textContent.includes('fancy') };
  await wish('soup'); log.pill = nextAction()?.text;
  openBar(); log.first = $('shopList').children[0].textContent.includes('what you fancy');
  await press('Cider'); log.wrong = how();
  openBar(); await press('Garden soup'); log.right = how(); log.hearts = !!wishes.of(player)?.joy;
  log.cost = [WORLD.costOf('pine'), WORLD.costOf('oak')];
  { const { coins } = WORLD.me; WORLD.setStamina(0); openBar(); await press('Pălincă'); log.strong = { paid: coins - WORLD.me.coins, stamina: Math.floor(WORLD.stamina), glass: player.mug?.geometry === GLASSES.palinca.geometry }; WORLD.me.coins = coins;
    player.stopActing(); const from = [player.x, player.y], off = () => Math.hypot(player.obj.position.x - player.x, player.obj.position.z + player.y); let far = 0;
    player.walkTo(...freeSpot(player.x, player.y - 9)); for (let t = 0; t < 12; t++) { await run(0.25); far = Math.max(far, off()); }
    const walked = Math.hypot(player.x - from[0], player.y - from[1]);
    player.target = null; player.path = []; player.tipsy = Math.min(player.tipsy, 0.1); await run(4); log.tipsy = { walked: walked > 3, sways: far > 0.08 && far < 0.35, over: !player.reel && off() === 0 }; stand(...from); }
  log.drawn = Object.keys(RULES.drinks).filter(id => !WISHES[id] || !SHORT[id]);
  WORLD.me.happyUntil = Date.now() - 1; await run(0.1); log.after = WORLD.costOf('pine');
  await wish('cider'); WORLD.me.craving.until = Date.now() - 1; await run(0.1); await wait(20); log.missed = { ...how(), next: Math.round((WORLD.me.craveNext - Date.now()) / 60000) };
  await friend('pal', 'Pal', 2, player.x + 40, player.y, { craves: 'kettle' });
  await wish('company'); openBar(); await press('Cider'); log.alone = how();
  const pal = peers.get('pal'); Object.assign(pal, { x: player.x + 2, y: player.y }); Object.assign(pal.net, { x: pal.x, y: pal.y }); await run(0.1);
  openBar(); await press('Cider'); log.together = how();
  WORLD.me.happyUntil = 0; openBar(); await press('Treat'); log.treat = how();
  WORLD.emit('peer', { id: 'pal', x: pal.x, y: pal.y, yaw: 0, craves: 'rubbish', happy: true }); await run(0.5); log.friend = { craves: pal.craves, hearts: !!wishes.of(pal)?.joy };
  removePeer('pal'); await run(0.1); log.gone = !wishes.of(pal);
  await wish('company'); openBar(); await press('Cider'); for (let t = 0; t < 100 && !guests.length; t++) await wait(50); log.innkeeper = { ...how(), here: guests.length };
  await run(0.2); renderer.render(scene, camera);
  console.log('CRAVE ' + JSON.stringify(log));
}
// ?demo=fish: on the shore in front of the fishing hut, nothing is saved. ?demo=fishtest: walk in, fish at both spots; logs what happened.
// ?demo=skate: a clear winter day on the frozen lake with a friend, nothing is saved. ?demo=skatetest: freeze, skate, tricks, open water, a friend's view, thaw; logs what happened.
async function skateTest(test) {
  if (!ice) return test ? console.log('SKATE ' + JSON.stringify({ ice: false })) : toast('The lake is only on an island from the Studio.', 9000);
  const put = (x, y, look = RINK) => { Object.assign(player, { x, y, yS: null, target: null, path: [], v: null, yaw: Math.atan2(look[0] - x, y - look[1]) }); player.place(); playerView(); };
  const { x: LX, y: LY } = ice.middle, [RX, RY] = RINK, log = window.__log = {}, winter = (on) => { SNOW.hold = { lies: on ? 1 : 0, falls: 0 }; }, solid = (x, y) => blocked(x, y, groundAt(x, y)), at = (x, y) => siteToIsland(HUT, x, y);
  const friend = async (x, y) => { const w = await addPeer({ id: 'skater', name: 'Fern', look: 21, x, y }); w.hasSkates = 'swans'; return w; };
  window.__skate = { player, peers, ice, SNOW, setMood, run, tick, put, freeze, friend, iceEdge, act, TRICKS, nextAction, RIVER, blocked, groundAt, camera, controls, setSeason, steer: (x, y) => player.walkTo(x, y), skates: () => player.skates,
    draw: () => { renderer.render(scene, camera); return renderer.domElement.toDataURL('image/jpeg', 0.92); },
    five: () => Promise.all(Object.keys(RULES.skates).map(async (id, i) => { const w = await addPeer({ id, name: RULES.skates[id].name, look: [3, 8, 14, 21, 26][i], x: RX - 2.4 + i * 1.2, y: RY - 3 }); w.hasSkates = id; return w; })),     // one skater in each pair, side by side
    look: (turn, up, far, high = 1, x = player.x, y = player.y) => { camMode = 'free'; const h = groundAt(x, y) + high; controls.minDistance = 0.5; controls.target.set(x, h, -y); camera.position.set(x + Math.sin(turn) * far, h + up, -y + Math.cos(turn) * far); controls.update(); } };
  const shore = () => { for (let a = 0.4; a < 7; a += 0.2) { const p = [LX + Math.cos(a) * 30, LY + Math.sin(a) * 30], path = !solid(...p) && findPath(...p, RX, RY); if (path && Math.hypot(path.at(-1)[0] - RX, path.at(-1)[1] - RY) < 1) return p; } };
  if (!test) {
    winter(true); await run(0.2); put(...freeSpot(tailor.obj.userData.spot[0] + 1, tailor.obj.userData.spot[1]), [tailor.obj.position.x, -tailor.obj.position.z]);
    const w = await friend(RX, RY); let t = 0;
    setInterval(() => { t += 0.1; w.net = { x: RX + 1 + 3.5 * Math.sin(t * 0.9), y: RY + 1 + 7 * Math.sin(t * 0.45), yaw: null }; if (Math.random() < 0.012 && !w.acting) { const k = Object.keys(TRICKS)[Math.floor(Math.random() * 3)]; act(w, k, trickOf(w, k).time); } }, 100);
    return toast('The lake is frozen. Buy skates here at the tailor, then open Places and go to Frozen lake. Fern is there already. Nothing is saved.', 9000);
  }
  winter(false); await run(0.2);
  const slots = [1, 2, 3, 4, 5, 6].map(i => finds?.placeOf(i)?.join());
  log.summer = { water: solid(RX, RY), list: PLACES.some(p => p.name === SKATING) };
  winter(true); await run(0.2);
  log.winter = { ice: !solid(RX, RY), list: PLACES.some(p => p.name === SKATING), finds: slots.every((s, i) => s === finds?.placeOf(i + 1)?.join()), open: [solid(...at(...SPOTS[0].bob)), solid(...at(...SPOTS[1].bob)), solid(...at(-6.3, 1))], deck: !solid(...at(0, -4.6)) && !solid(...at(0, -10)), river: solid(-38, -13) };
  // in boots you slither, slower than on land; then a pair from the tailor
  put(RX, RY); await run(0.1); player.walkTo(RX, RY + 6); let boots = 0; for (let i = 0; i < 15; i++) { await run(0.1); boots = Math.max(boots, Math.hypot(...(player.v ?? [0, 0]))); }
  log.boots = { slow: boots > 1 && boots < 3.4, bare: !player.skates, pill: nextAction()?.text };
  put(...tailor.obj.userData.spot); const purse = WORLD.me.coins; openHats();
  const press = async (name) => { [...$('shopList').children].find(li => li.textContent.startsWith(name)).querySelector('button').click(); await run(0.2); };
  const pairs = () => [...$('shopList').children].map(li => li.querySelector('strong,h3,b')?.textContent ?? li.textContent).filter(t => Object.values(RULES.skates).some(S => t.startsWith(S.name)));
  log.shelf = pairs(); await press('Soup spoons'); log.poor = { coins: WORLD.me.coins - purse, wears: mySkates(), twice: await WORLD.buyTool('spoons') };
  await press('Royal steamers'); log.rich = { coins: WORLD.me.coins - purse, wears: mySkates() }; await press('Soup spoons'); log.again = mySkates(); await press('Royal steamers'); log.both = skatesOf(WORLD.me); closeShop(); await run(1.5);
  // from the shore onto the ice, and gliding on after the last stroke
  const from = shore(); log.shore = !!from; if (from) put(...from);
  player.walkTo(RX, RY);
  let fast = 0, near = 9;
  for (let t = 0; t < 30 && player.target; t += 0.1) { await run(0.1); fast = Math.max(fast, Math.hypot(...(player.v ?? [0, 0]))); if (player.onIce) near = Math.min(near, iceEdge(player.x, player.y)); }
  const end = [player.x, player.y]; log.there = +Math.hypot(end[0] - RX, end[1] - RY).toFixed(1); log.fast = +fast.toFixed(1);
  await run(3); log.glide = +Math.hypot(player.x - end[0], player.y - end[1]).toFixed(2); log.stands = Math.hypot(...player.v) < 0.1;
  log.lines = ice.lines.shown; log.skates = player.skates?.pair[0].visible && player.skates.kind; log.cog = player.skates?.pair[0].children[0]?.rotation.x > 1; log.height = +(player.obj.position.y - RIVER.level(player.x, player.y)).toFixed(2);
  log.pills = []; for (let i = 0; i < 3; i++) { const a = nextAction(); a.run(); log.pills.push([a.text, player.acting?.kind]); await run(4); }
  log.upright = Math.abs(player.pitch) < 0.05 && !player.twirl && !player.acting;
  // the same way in three pairs: the worst, a normal one and the best
  WORLD.me.tools = [...WORLD.me.tools, 'trout']; log.skill = {};
  for (const id of ['spoons', 'trout', 'royals']) {
    pickSkates(id); put(RX, RY - 7); await run(0.2); player.walkTo(RX, RY + 7); let top = 0, up = 0, sat = false;
    for (let t = 0; t < 12 && player.target; t += 0.1) { await run(0.1); top = Math.max(top, Math.hypot(...(player.v ?? [0, 0]))); }
    tricks = 1; const a = nextAction(), floor = player.obj.position.y; a.run(); while (player.acting) { await run(0.1); up = Math.max(up, player.bounce); sat ||= !!player.fallen; }
    log.skill[id] = { top: +top.toFixed(1), jump: +up.toFixed(1), sat, text: a.text, after: !player.fallen && !player.drop && Math.abs(player.obj.position.y - floor) < 0.1 };
  }
  // straight at the open water around the hut, and round the lake
  for (const [x, y] of [[LX, LY - 5], at(8.5, -5), [LX - 20, LY], [LX + 12, LY + 10]]) { for (let t = 0; t < 40; t++) { const d = Math.hypot(x - player.x, y - player.y); player.update(0.05, d > 1 ? [(x - player.x) / d, (y - player.y) / d] : null); if (player.onIce) near = Math.min(near, iceEdge(player.x, player.y)); } await run(0.03); }
  log.dry = near > 0.4 && !(RIVER.depth(player.x, player.y) > 0.16 && !player.onIce);
  // a friend skates; on a screen where it is summer they swim, and you are back on the shore
  const w = await friend(RX - 2, RY); w.net.x += 5; await run(1.5); WORLD.emit('peer', { id: 'skater', x: w.net.x, y: w.net.y, yaw: 0, skates: 'trout' }); await run(0.3);
  log.friend = { skates: w.onIce && w.skates.pair[0].visible && w.skates.kind, there: Math.hypot(w.x - w.net.x, w.y - w.net.y) < 0.6 };
  put(RX, RY); winter(false); await run(0.5);
  log.thaw = { dry: !(RIVER.depth(player.x, player.y) > 0.16) && !solid(player.x, player.y), friend: w.swims && !w.skates.pair[0].visible && w.obj.position.y > RIVER.level(w.x, w.y) - 1, ice: ice.mesh.visible, list: PLACES.some(p => p.name === SKATING), water: solid(RX, RY) };
  winter(true); await run(0.2); put(RX, RY); await run(0.2);
  console.log('SKATE ' + JSON.stringify(log));
}
async function fishTest(test) {
  const log = {}, at = (x, y) => siteToIsland(HUT, x, y), solid = (x, y) => { const p = at(x, y); return blocked(...p, groundAt(...p)); };
  const put = (x, y) => { const p = at(x, y); Object.assign(player, { x: p[0], y: p[1], yS: null, target: null, path: [] }); player.place(); };
  put(0.3, -21); player.yaw = Math.PI; playerView();
  window.__fish = { pick: pickNet, HUT, SPOTS, player, fishing, fishHut, WORLD, FISH, setMood, run, tick, put, goFishing, showFishing, addPeer, peers, seeThroughUpdate, controls, draw: () => { renderer.render(scene, camera); return renderer.domElement.toDataURL('image/jpeg', 0.9); },
    look: (turn, up, far, high = 1.5, x = 0, y = 0) => { camMode = 'free'; const [gx, gy] = at(x, y), h = hutLevel + high; controls.minDistance = 0.5; controls.target.set(gx, h, -gy); camera.position.set(gx + Math.sin(turn) * far, h + up, -gy + Math.cos(turn) * far); controls.update(); } };
  if (!test) return toast('Try it out: tap the big fish to buy nets, or walk over the bridge and fish. Nothing is saved.', 9000);
  log.solid = { fish: solid(0, 0), rope: solid(3.95, -1), beside: solid(1.4, -10), lake: solid(0, 8) };
  log.free = { bridge: !solid(0, -10), deck: !solid(0, -4.6), left: !solid(...SPOTS[0].stand), right: !solid(...SPOTS[1].stand) };
  let low = 9, wet = 0;
  const cast = async (i) => {
    goFishing(i);
    for (let t = 0; t < 60 && !fishing.of(player); t++) {
      await run(0.5);
      const [lx, ly] = islandToSite(HUT, player.x, player.y);
      if (ly > -15 && ly < 5) { low = Math.min(low, player.obj.position.y - hutLevel); wet += STUDIO.land.river.depth(player.x, player.y) > 0.16 && floorAt(lx, ly) == null; }
    }
    if (!fishing.of(player)) return null;
    let t = fishing.of(player).t; const n = fishLog.n;
    while (fishLog.n === n && t < 20) { tick(1 / 30); t += 1 / 30; }
    await run(2);
    return { spot: player.fishSpot, seconds: Math.round(t * 10) / 10, caught: fishLog.n - n };
  };
  fishLog.n = 0; fishLog.best = null;
  log.first = await cast(0); log.walked = { low: +low.toFixed(1), wet };
  await addPeer({ id: 'pal', name: 'Pal', look: 2, x: at(...SPOTS[0].stand)[0], y: at(...SPOTS[0].stand)[1] });
  showFishing(peers.get('pal'), 0, { fish: 2, size: 44 }); showFishing(peers.get('pal'), 7, { fish: 99, size: 'x' });
  log.friend = { rodTaken: null, other: null };
  await run(0.2); log.friend.rodTaken = !fishHut.rods[0].visible && fishHut.rods[1].visible;
  goFishing(0); log.friend.other = task?.spot;                                    // the left one is taken: you get the right one
  task = null; player.target = null; player.path = [];
  await run(10); log.friend.over = !fishing.of(peers.get('pal'));
  log.second = await cast(1);
  goFishing(1); for (let t = 0; t < 40 && !fishing.of(player); t++) await run(0.2);
  put(0, -4.6); await run(0.2); log.left = !fishing.of(player);                      // walk away: the line is gone
  const kept = WORLD.me.line, caught = WORLD.me.fish, worth = fishWorth(caught);
  log.hook = !!kept && JSON.stringify(await WORLD.castLine()) === JSON.stringify(kept);                               // the fish you walked away from is still there
  openBag(); log.release = $('bagList').querySelectorAll('button').length === new Set(caught.map(f => f.name)).size; closeBag();
  WORLD.me.fish = Array(RULES.fishing.bag).fill(caught[0]); goFishing(0); log.full = { task: task?.kind ?? null, pill: nextAction()?.text };
  WORLD.me.fish = caught; WORLD.me.basket = {}; const before = WORLD.me.coins;
  [player.x, player.y] = barObj.userData.spot; player.place(); log.pill = nextAction();
  await doTask({ kind: 'bar' }); log.sold = { right: worth > 0 && WORLD.me.coins - before === worth, bag: WORLD.me.fish.length, pill: nextAction()?.text ?? null, says: $('toast')?.textContent };
  WORLD.me.fish = [{ name: 'golden fish', size: 12 }]; WORLD.me.basket = { carrot: 2 }; await doTask({ kind: 'bar' }); log.both = WORLD.me.coins - before - worth;
  // the net: tap the fish, buy it, two fish with one cast; friends see it, wrong numbers from outside don't break anything
  const press = async (text) => { [...$('shopList').querySelectorAll('button')].find(b => b.textContent.startsWith(text))?.click(); await new Promise(r => setTimeout(r, 20)); };
  const buttons = () => [...$('shopList').querySelectorAll('button')].map(b => b.textContent);
  WORLD.me.fish = []; WORLD.me.line = null; WORLD.me.coins = 520; put(0, -4.6);
  await doTask({ kind: 'fishhut' }); log.net = { first: buttons() }; await press('Buy'); log.net.second = buttons(); closeShop(); player.acting = null;
  const one = await cast(0); Object.assign(log.net, { ...one, bag: WORLD.me.fish.length, rods: fishHut.rods.every(r => r.visible) });
  WORLD.me.fish = Array(RULES.fishing.bag - 1).fill(caught[0]); log.net.lastPlace = (await WORLD.castLine()).length; WORLD.me.line = null; WORLD.me.fish = [];
  openHut(); await press('Buy'); closeShop(); player.acting = null; const many = await cast(1); log.net.shoal = many?.caught >= 5 && many.caught <= 15 && WORLD.me.fish.length === many.caught && WORLD.me.fish.every(f => /perch|trout/.test(f.name));
  openHut(); await press('Buy'); Object.assign(log.net, { third: buttons(), coins: WORLD.me.coins, room: fishBag(WORLD.me) }); await press('Use'); log.net.picked = myNet().id; closeShop();
  const pal = peers.get('pal'), sent = { fish: 1, size: 30, net: 'shoalnet' };
  showFishing(pal, 0, { ...sent, more: [[99, 5]] }); showFishing(pal, 0, { ...sent, more: [null] }); log.net.wrong = !fishing.of(pal);
  showFishing(pal, 0, { ...sent, more: Array(40).fill([0, 20]) }); await run(0.2); log.net.friend = fishing.of(pal)?.fish.length;
  log.bag = caught.length; log.place = PLACES.some(p => p.name === 'Fishing hut');
  renderer.render(scene, camera);
  console.log('FISHHUT ' + JSON.stringify(log));
}
function freeRow(n) {                      // a row of n free plots
  for (let r = 14; r < 200; r += 6) for (let k = 0; k < 24; k++) {
    const a = k / 24 * Math.PI * 2, x = CAMP.x + Math.cos(a) * r, y = CAMP.y + Math.sin(a) * r;
    for (let d = 0; d < 6; d++) {
      const dir = d / 6 * Math.PI * 2, row = Array.from({ length: n }, (_, i) => ({ x: x + Math.cos(dir) * i * 13.2, y: y + Math.sin(dir) * i * 13.2, yaw: dir }));
      if (row.every(p => !siteProblem(p.x, p.y, p.yaw))) return row;
    }
  }
  throw new Error('no room for a row of homes');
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

// Give a bouquet with a real tap on the screen: on a friend, beside them (fingers are wide), one who stands in flowers, one who walks on.
async function giveTest() {
  const sent = [], send = WORLD.sendAct.bind(WORLD), out = {};
  WORLD.sendAct = (act, extra) => { sent.push({ act, ...extra }); send(act, extra); };
  const tapAt = (v, dx = 0) => {
    camera.updateMatrixWorld(); v.project(camera);
    const at = { clientX: (v.x + 1) / 2 * innerWidth + dx, clientY: (1 - v.y) / 2 * innerHeight, pointerId: 1, isPrimary: true, bubbles: true };
    renderer.domElement.dispatchEvent(new PointerEvent('pointerdown', at)); renderer.domElement.dispatchEvent(new PointerEvent('pointerup', at));
  };
  const slots = FLOWERS.mesh.userData.slots.filter(sl => sl.kind !== 'grass' && !sl.hidden);
  const from = (sl) => Math.hypot(sl.x - player.x, sl.y - player.y);
  const free = (x, y) => [-1, 0, 1].every(i => okCell(...cellOf(x + i, y)) && lineOk(cellOf(x + i, y - 18), cellOf(x + i, y)));   // open ground, also below the camera
  const bloom = slots.filter(sl => free(sl.x, sl.y)).sort((a, b) => from(a) - from(b))[0];
  let sx = bloom.x, sy = bloom.y;
  for (let k = 0; k < 900 && !(free(sx, sy) && slots.every(sl => Math.hypot(sl.x - sx, sl.y - sy) > 3)); k++) { sx = bloom.x + Math.cos(k) * k * 0.05; sy = bloom.y + Math.sin(k) * k * 0.05; }
  for (const [name, x, y, beside] of [['onFriend', sx, sy, 0], ['besideFriend', sx, sy, 0.4], ['inFlowers', bloom.x, bloom.y, 0], ['walkingAway', sx, sy, 0]]) {
    player.x = x; player.y = y - 5; player.yaw = Math.PI; player.yS = null; player.path = []; player.target = null; task = null;
    WORLD.emit('leave', 'g1');
    WORLD.emit('peer', { id: 'g1', name: 'Martin', look: 2, x, y, yaw: 0 });
    await run(1.5); playerView();
    setBouquet(player, 3); sent.length = 0;
    const w = peers.get('g1'), px = (v) => (v.project(camera).x + 1) / 2 * innerWidth;
    camera.updateMatrixWorld();
    const c = headOf(w); c.y -= name === 'inFlowers' ? 0.75 : 0.3;
    const metre = Math.abs(px(headOf(w).add(new THREE.Vector3().setFromMatrixColumn(camera.matrixWorld, 0))) - px(headOf(w)));
    tapAt(c, beside * metre);
    const first = task?.kind ?? null;
    if (name === 'walkingAway') WORLD.emit('peer', { id: 'g1', x: x + 1, y: y + 6, yaw: 0 });
    let t = 0;
    while (t < 12 && (task || player.acting)) { await run(0.5); t += 0.5; }
    out[name] = { first, seconds: t, left: bouquet, given: sent.find(m => m.act === 'give') ?? null, apart: +Math.hypot(player.x - w.x, player.y - w.y).toFixed(2) };
  }
  WORLD.emit('leave', 'g1');
  await friendsTest();                      // and three friends at once
  out.friends = peers.size;
  let told = 0; const tell = WORLD.sendPos.bind(WORLD);                     // what friends hear from you: few messages, but a newcomer hears you at once
  WORLD.sendPos = (p) => { told++; tell(p); };
  task = null; player.target = null; player.path = []; await run(1);
  told = 0; await run(20); out.still = told;
  told = 0; WORLD.emit('peer', { id: 'new', name: 'Ida', look: 5, x: player.x + 3, y: player.y, yaw: 0 }); await run(0.5); out.newcomer = told; WORLD.emit('leave', 'new');
  player.walkTo(sx, sy - 9); await run(0.5); told = 0; await run(3); out.walking = told;
  WORLD.sendPos = tell;
  console.log('GIVE ' + JSON.stringify(out));
}

window.__together = { scene, camera, controls, renderer, resetView, playerView, islandView, get player() { return player; } };

// ---------------------------------------------------------------- Studio island test (?demo=studio, with a published island)
// The raised land edit must be the ground, the tavern must block, and the villager must still walk.
async function studioTest() {
  const platform = groundAt(-120, 6);
  const inside = siteToIsland(TAVERN, 0, 0), tavernBlocks = blocked(...inside, heightAt(...inside).h);
  const x0 = player.x, y0 = player.y;
  player.walkTo(x0, y0 - 8);
  await run(4);
  console.log('MIRROR ' + JSON.stringify(snapshot(CAMP, terrainGroundAt, scene.getObjectByName('studio objects').children.map(m => [m.position.x, -m.position.z]), [...treeById.values()].filter(t => !t.cleared).map(t => [t.sl.x, t.sl.y]), bushes.flatMap(m => m.userData.slots).filter(sl => !sl.hidden).map(sl => [sl.x, sl.y]))));
  console.log('STUDIOTEST ' + JSON.stringify({ platform: +platform.toFixed(2), tavernBlocks, walked: +Math.hypot(player.x - x0, player.y - y0).toFixed(2) }));
}

// ---------------------------------------------------------------- street test (?demo=street, with a published island that has street pieces)
// The lights follow the mood, fences and boxes block, and the way leads through the gate.
async function streetTest() {
  const things = scene.getObjectByName('studio objects'), kinds = LIVE.objects.filter(o => STREET_KIT[o.type]);
  const gate = kinds.find(o => /gate/.test(o.type)), solid = {};
  window.__street = { ground: groundAt, run, setMood, look: (x, y, turn, up, far, at = 1) => { camMode = 'free'; controls.target.set(x, groundAt(x, y) + at, -y); camera.position.copy(controls.target).add(new THREE.Vector3(Math.sin(turn) * far, up, Math.cos(turn) * far)); controls.update(); } };
  for (const o of kinds) if (o !== gate) solid[o.type] = blocked(o.x, o.y, groundAt(o.x, o.y));
  const lamps = [];
  for (const mood of ['day', 'night']) { setMood(mood); await run(4); renderer.render(scene, camera); lamps.push(+streetGlow.level.toFixed(2)); }
  player.x = gate.x + 2; player.y = gate.y - 3; player.place();
  player.walkTo(gate.x + 2, gate.y + 3);
  let through = null;
  for (let i = 0; i < 40; i++) { const y = player.y; await run(0.1); if (y < gate.y && player.y >= gate.y) through = +(player.x - gate.x).toFixed(2); }
  const together = scene.getObjectByName('drawn together'), down = new THREE.Raycaster(), fence = things.children[0];
  down.layers.enable(TAP); down.set(new THREE.Box3().setFromObject(fence).getCenter(new THREE.Vector3()).setY(99), new THREE.Vector3(0, -1, 0));
  console.log('STREET ' + JSON.stringify({ drawn: things.children.length, together: together.children.length, tapped: down.intersectObjects([things, together], true)[0]?.object.parent !== together, solid, lamps, posts: streetGlow.spots.length, lanterns: streetGlow.spots.flat().length, swinging: streetGlow.sways.length,
    through, left: +Math.hypot(player.x - gate.x - 2, player.y - gate.y - 3).toFixed(2) }));
}

// ---------------------------------------------------------------- landing test (?demo=paths)
// From the square to every counter: the opening in the border lies in front of it, feet stand on the stones, and you arrive.
async function pathsTest() {
  const shops = { workshop: woodShop, toolshop: toolShop, tavern, greenhouse, robots: robotStore, tailor }, log = {}, high = (x, y) => groundAt(x, y) - terrainGroundAt(x, y);
  const doors = LANDING.gates.map(([i, j, t]) => [CAMP.x + i * TILE + [0, 1.5, 0, -1.5][t], CAMP.y + j * TILE + [-1.5, 0, 1.5, 0][t]]);
  for (const [name, shop] of Object.entries(shops)) {
    const [sx, sy] = shop.obj.userData.spot;
    Object.assign(player, { x: CAMP.x, y: CAMP.y, yS: null, target: null, path: [] }); player.place();
    player.walkTo(sx, sy);
    let paved = 0, all = 0, t = 0;
    for (; t < 30 && (t < 1 || player.target || player.path.length) && Math.hypot(player.x - sx, player.y - sy) > 0.6; t += 0.25) { await run(0.25); all++; if (high(player.x, player.y) > 0.01) paved++; }
    log[name] = { left: +Math.hypot(player.x - sx, player.y - sy).toFixed(2), paved: +(paved / all).toFixed(2), opening: +Math.min(...doors.map(([x, y]) => Math.hypot(x - sx, y - sy))).toFixed(2) };
  }
  // a pigeon keeps its distance: walk up to one and it is gone; it lands on the stones again
  Object.assign(player, { x: CAMP.x + 60, y: CAMP.y, target: null, path: [] }); player.place();
  await run(20);
  const bird = pigeons.birds.find(b => !b.fly), before = bird.flights;
  Object.assign(player, { x: bird.x + 0.9, y: bird.y, yS: null }); player.place();
  await run(0.3);
  const scared = bird.flights - before, up = !!bird.fly;
  Object.assign(player, { x: CAMP.x + 60, y: CAMP.y, yS: null }); player.place();
  await run(12);
  const tall = (sl) => { const g = bushes.find(m => m.userData.slots.includes(sl)).geometry; g.computeBoundingBox(); return +(g.boundingBox.max.y * sl.scale[1]).toFixed(2); };
  const street = { pigeons: pigeons.birds.length, scared, up, landed: pigeons.birds.every(b => !b.fly && high(b.x, b.y) > 0.03 && high(b.x, b.y) < 0.1),
    lights: streetLights.filter(m => m.name === 'landing light').length, inTheWay: streetLights.filter(m => m.name === 'landing light' && high(m.position.x, -m.position.z) > 0).length,
    bushes: bushes.flatMap(m => m.userData.slots).map(sl => [sl, tall(sl)]).reduce((o, [sl, top]) => ({ count: o.count + 1, tallest: Math.max(o.tallest, top), onStone: o.onStone + (high(sl.x, sl.y) > 0 ? 1 : 0) }), { count: 0, tallest: 0, onStone: 0 }),
    grass: flowerMeshes[1]?.userData.slots.filter(sl => !sl.hidden).length };
  const own = LIVE?.objects.find(o => PAVING[o.type]);
  console.log('PATHS ' + JSON.stringify({ shops: log, street, floor: +high(CAMP.x, CAMP.y).toFixed(3), kerb: +high(CAMP.x + 2.6, CAMP.y + 4.35).toFixed(3), beside: +high(CAMP.x + 2.6, CAMP.y + 5).toFixed(3),
    studio: own ? +high(own.x, own.y).toFixed(3) : null, home: siteProblem(CAMP.x + 13, CAMP.y + 3, 0), onPaths: LIVE ? LIVE.objects.filter(o => o.type === 'Bench' && scene.getObjectByName('studio objects').children.some(m => m.position.x === o.x && m.position.z === -o.y)).length : 0 }));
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
