// Texture test corner (?demo=textures): the same little house, rock, crate, boiler and basin twice,
// clean on the left and aged on the right, with sliders. Only for looking: nothing here is saved or shared.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { KIT, kitMaterial, skyEnvironment } from './materials-kit.js';

// ---------------------------------------------------------------- geometry with texture layout in metres
// quad: corners a b c d counter-clockwise from the lower left. u0, v0 shift the texture; one plank for beams.
function quads(list) {
  const pos = [], nor = [], uv = [], face = [];
  for (const { p, tile, u0 = 0, v0 = 0, turn = false, plank = null } of list) {
    const [a, b, , d] = p.map((q) => new THREE.Vector3(...q));
    const U = b.clone().sub(a), V = d.clone().sub(a), w = U.length(), h = V.length(), n = U.clone().cross(V).normalize();
    for (const i of [0, 1, 2, 0, 2, 3]) {
      const q = new THREE.Vector3(...p[i]).sub(a), x = q.dot(U) / w, y = q.dot(V) / h;
      pos.push(...p[i]); nor.push(n.x, n.y, n.z); face.push(x, y, w, h);
      let s = turn ? y : x, t = turn ? x : y;
      if (plank !== null) t = (plank + .12 + .76 * t / (turn ? w : h)) / 5 * tile;    // stay inside one of the five planks
      uv.push(s / tile + u0, t / tile + v0);
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setAttribute('face', new THREE.Float32BufferAttribute(face, 4));
  return g;
}
function boxQuads(x0, y0, z0, x1, y1, z1, o = {}) {
  const P = (x, y, z) => [x, y, z];
  const beam = o.plank !== undefined, sx = x1 - x0, sy = y1 - y0, sz = z1 - z0;
  const f = (p, w, h) => ({ ...o, p, turn: beam && h > w });          // grain runs along the beam
  return [
    f([P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1)], sx, sy),
    f([P(x1, y0, z0), P(x0, y0, z0), P(x0, y1, z0), P(x1, y1, z0)], sx, sy),
    f([P(x1, y0, z1), P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, z1)], sz, sy),
    f([P(x0, y0, z0), P(x0, y0, z1), P(x0, y1, z1), P(x0, y1, z0)], sz, sy),
    f([P(x0, y1, z1), P(x1, y1, z1), P(x1, y1, z0), P(x0, y1, z0)], sx, sz),
    f([P(x0, y0, z0), P(x1, y0, z0), P(x1, y0, z1), P(x0, y0, z1)], sx, sz),
  ];
}
function finish(g, tileU, tileV) {              // round shapes from three.js: their own layout, scaled to metres
  if (g.index) g = g.toNonIndexed();
  const n = g.attributes.position.count, uv = g.attributes.uv;
  for (let i = 0; i < n; i++) uv.setXY(i, uv.getX(i) * tileU, uv.getY(i) * tileV);
  g.setAttribute('face', new THREE.Float32BufferAttribute(new Float32Array(n * 4).fill(9).map((v, i) => (i % 4 > 1 ? 18 : 9)), 4));
  return g;
}

// ---------------------------------------------------------------- one side of the corner
// Local metres: x to the right, z towards the viewer, y up. down = how far the walls reach below the ground.
async function buildSide(group, env, label, groundAt) {
  const G = new THREE.Group(), T = (k) => KIT[k].metres, down = .7, parts = {};
  const put = (k, ...g) => (parts[k] ??= []).push(...g);
  const W = 1.5, D = 1.15, base = .62, wall = 2.15, ridge = 3.25;
  // little house: stone base, plaster walls, timber frame, tiled roof
  put('stone', quads(boxQuads(-W - .08, -down, -D - .08, W + .08, base, D + .08, { tile: T('stone') })));
  put('plaster', quads(boxQuads(-W, base, -D, W, wall, D, { tile: T('plaster') })));
  const beam = (n, ...b) => put('wood', quads(boxQuads(...b, { tile: T('wood'), plank: n % 5, u0: n * .37 })));
  let n = 0;
  for (const x of [-W, W - .16]) for (const z of [-D, D - .16]) beam(n++, x - .03, base, z - .03, x + .19, wall, z + .19);
  for (const z of [-D - .035, D - .145]) { beam(n++, -W - .04, wall - .16, z, W + .04, wall + .03, z + .18); beam(n++, -W - .04, base, z, W + .04, base + .14, z + .18); }
  for (const x of [-W - .035, W - .145]) { beam(n++, x, wall - .155, -D, x + .18, wall + .025, D); beam(n++, x, base + .005, -D, x + .18, base + .145, D); }
  // plank door with a frame, one stone step
  put('wood', quads(boxQuads(-.95, .12, D - .05, -.15, 1.86, D + .10, { tile: T('wood'), turn: true }).map((q, i) => (i < 2 ? { ...q, turn: true } : q))));
  beam(n++, -1.06, .1, D - .05, -.94, 1.98, D + .15); beam(n++, -.16, .1, D - .05, -.04, 1.98, D + .15); beam(n++, -1.1, 1.85, D - .05, 0, 1.99, D + .17);
  put('stone', quads(boxQuads(-1.15, -down, D, .05, .12, D + .5, { tile: T('stone'), u0: .3, v0: .4 })));
  // paper notice on a board
  put('wood', quads(boxQuads(.32, .98, D, 1.18, 1.72, D + .05, { tile: T('wood') })));
  put('paper', quads([{ p: [[.42, 1.05, D + .062], [1.08, 1.05, D + .062], [1.08, 1.65, D + .062], [.42, 1.65, D + .062]], tile: 1 }]));
  // roof: two slopes with some thickness, gables of plaster
  const ov = .32, ey = wall - .12, ez = D + .38, th = .11;
  for (const s of [1, -1]) {
    const x0 = -W - ov, x1 = W + ov, A = [s * x0, ey, s * ez], B = [s * x1, ey, s * ez], C = [s * x1, ridge, 0], E = [s * x0, ridge, 0];
    const lift = (p) => [p[0], p[1] + th, p[2]];
    put('tiles', quads([{ p: [A, B, C, E].map(lift), tile: T('tiles') }]));
    put('wood', quads([{ p: [B, A, E, C], tile: T('wood') }, { p: [A, B, lift(B), lift(A)], tile: T('wood'), plank: 1 },
      { p: [B, C, lift(C), lift(B)], tile: T('wood'), plank: 2 }, { p: [E, A, lift(A), lift(E)], tile: T('wood'), plank: 3 }]));
    const gx = s * W, tri = quads([{ p: [[gx, wall, s * D], [gx, wall, -s * D], [gx, ridge - .02, 0], [gx, ridge - .02, 0]], tile: T('plaster') }]);
    put('plaster', tri);
  }
  put('tiles', quads(boxQuads(-W - ov, ridge + .04, -.13, W + ov, ridge + .19, .13, { tile: T('tiles'), v0: .02 })));
  // copper stovepipe on the wall, up through the eave
  const pipe = (r0, r1, h, x, y, z) => finish(new THREE.CylinderGeometry(r0, r1, h, 20, 1), 2, h).translate(x, y, z);
  put('copper', pipe(.13, .13, 3.1, W + .24, 2.35, -.35), pipe(.24, .15, .2, W + .24, 3.95, -.35));
  // copper boiler on a stone foot
  const bx = 2.75, bz = .75;
  put('stone', quads(boxQuads(bx - .55, -down, bz - .55, bx + .55, .18, bz + .55, { tile: T('stone'), u0: .5 })));
  put('copper', finish(new THREE.CylinderGeometry(.45, .45, 1, 28, 1, true), 3, 1).translate(bx, .68, bz));
  put('copper', finish(new THREE.SphereGeometry(.45, 28, 10, 0, Math.PI * 2, 0, Math.PI / 2), 3, .5).translate(bx, 1.18, bz));
  put('copper', pipe(.07, .07, .5, bx, 1.8, bz));
  // crate
  const crate = (x, y, z, s, r) => {
    const h = s / 2, t = .07, list = boxQuads(-h, -h, -h, h, h, h, { tile: T('wood') });
    const g = [quads(list)];
    for (const a of [-h - .02, h - t + .02]) for (const b of [-h - .02, h - t + .02]) {
      g.push(quads(boxQuads(-h - .03, a, b, h + .03, a + t, b + t, { tile: T('wood'), plank: 1 })), quads(boxQuads(a, -h - .025, b, a + t, h + .025, b + t, { tile: T('wood'), plank: 2 })),
        quads(boxQuads(a, b, -h - .02, a + t, b + t, h + .02, { tile: T('wood'), plank: 4 })));
    }
    put('wood', ...g.map((q) => q.rotateY(r).translate(x, y + h, z)));
  };
  crate(1.15, groundAt(1.15, 2.35) - .02, 2.35, .74, .35);
  // basin: stone rim, water inside
  const wx = -2.75, wz = 1.1, r = .85, rim = .2, hi = .5;
  for (const [x0, z0, x1, z1] of [[-r, -r, r, -r + rim], [-r, r - rim, r, r], [-r, -r + rim, -r + rim, r - rim], [r - rim, -r + rim, r, r - rim]]) {
    put('stone', quads(boxQuads(wx + x0, -down, wz + z0, wx + x1, hi, wz + z1, { tile: T('stone'), u0: x0, v0: .15 })));
  }
  const q = r - rim;
  put('water', quads([{ p: [[wx - q, hi - .12, wz + q], [wx + q, hi - .12, wz + q], [wx + q, hi - .12, wz - q], [wx - q, hi - .12, wz - q]], tile: T('water') }]));
  // grass: a rounded patch laid on the ground
  const R = 4.25, ring = 9, seg = 40, at = (i, k) => {
    const a = k / seg * Math.PI * 2, w = 1 + .07 * Math.sin(a * 3 + 1) + .05 * Math.sin(a * 7), x = Math.cos(a) * R * i / ring * w, z = Math.sin(a) * R * .92 * i / ring * w + .55;
    return [x, groundAt(x, z) + (i === ring ? -.06 : .045), z];
  }, gp = [], gu = [];
  for (let i = 0; i < ring; i++) for (let k = 0; k < seg; k++) {
    const a = at(i, k), b = at(i + 1, k), c = at(i + 1, k + 1), d = at(i, k + 1);
    for (const p of i ? [a, d, b, d, c, b] : [a, c, b]) { gp.push(...p); gu.push(p[0] / T('grass'), -p[2] / T('grass')); }
  }
  const grass = new THREE.BufferGeometry();
  grass.setAttribute('position', new THREE.Float32BufferAttribute(gp, 3)); grass.setAttribute('uv', new THREE.Float32BufferAttribute(gu, 2)); grass.computeVertexNormals();
  put('grass', finish(grass, 1, 1));
  // boulders: 160 triangles each, detail baked from an 81,920 triangle model
  const J = await (await fetch('./assets/materials/rock.json')).json();
  for (const [x, z, s, ry] of [[-1.25, 2.75, .62, .4], [-.45, 3.2, .34, 2.3], [2.7, 2.35, .48, 4.1]]) {
    const g = new THREE.BufferGeometry();
    for (const [k, w] of [['position', 3], ['normal', 3], ['uv', 2]]) g.setAttribute(k, new THREE.Float32BufferAttribute(J[k], w));
    put('rock', finish(g, 1, 1).scale(s, s, s).rotateY(ry).translate(x, groundAt(x, z) - .10 * s - .04, z));
  }
  let tris = 0;
  for (const [k, list] of Object.entries(parts)) {
    const mesh = new THREE.Mesh(mergeGeometries(list), await kitMaterial(k, group, env));
    mesh.castShadow = k !== 'grass' && k !== 'water'; mesh.receiveShadow = true;
    tris += mesh.geometry.attributes.position.count / 3;
    if (k === 'water') {                                                 // ripples drift
      const nm = mesh.material.normalMap = mesh.material.normalMap.clone();
      mesh.onBeforeRender = () => { const t = performance.now() / 1000; nm.offset.set(t * .025, t * .017); };
    }
    G.add(mesh);
  }
  // name board above the door
  const c = document.createElement('canvas'); c.width = 256; c.height = 64;
  const p = c.getContext('2d'); p.fillStyle = '#f3e7c9'; p.fillRect(0, 0, 256, 64); p.fillStyle = '#4a3020'; p.font = '700 40px Georgia, serif'; p.textAlign = 'center'; p.fillText(label, 128, 46);
  const map = new THREE.CanvasTexture(c); map.colorSpace = THREE.SRGBColorSpace;
  const sign = new THREE.Mesh(new THREE.PlaneGeometry(.8, .2), new THREE.MeshStandardMaterial({ map, roughness: .9 }));
  sign.position.set(.75, 1.84, D + .12); G.add(sign);
  return { G, tris };
}

// ---------------------------------------------------------------- the corner and its panel
export async function buildMaterialLab({ scene, renderer, spot, groundAt, moods, moodName, sunDir, onMood, go }) {
  const age = [{ value: 0 }, { value: .6 }], mats = [], out = { tris: 0, solids: [] };
  const skyFor = (name) => skyEnvironment(renderer, moods[name], sunDir(Math.max(moods[name].key[2], 14), moods[name].key[3]));
  let sky = skyFor(moodName), reflect = true;
  for (const [i, label] of ['Clean', 'Aged'].entries()) {
    const cx = spot.x + (i ? 4.6 : -4.6), cy = spot.y, h = groundAt(cx, cy);
    const { G, tris } = await buildSide({ age: age[i], ground: { value: h } }, sky.texture, label, (x, z) => groundAt(cx + x, cy - z) - h);
    G.position.set(cx, h, -cy);
    scene.add(G);
    G.traverse((o) => { if (o.material && o.material.name.startsWith('kit-')) mats.push(o.material); });
    out.tris += tris;
    // what blocks walking: [x, y, radius] in layout metres
    for (const [x, z, r] of [[-1, -.6, .8], [0, -.6, .8], [1, -.6, .8], [-1, .5, .8], [0, .5, .8], [1, .5, .8], [2.75, .75, .6], [1.15, 2.35, .45], [-2.75, 1.1, .95], [-1.25, 2.75, .6], [2.7, 2.35, .45]]) out.solids.push([cx + x, cy - z, r]);
  }
  onMood((name) => {
    const next = skyFor(name);
    if (reflect) for (const m of mats) m.envMap = next.texture;
    sky.dispose(); sky = next;
  });
  const box = document.createElement('div');
  box.id = 'labPanel';
  box.innerHTML = `<style>
    #labPanel { position: fixed; left: 50%; top: calc(78px + env(safe-area-inset-top)); transform: translateX(-50%); width: min(340px, 100vw - 24px); box-sizing: border-box; padding: 10px 14px; border-radius: 16px; background: rgba(246, 239, 226, .95); color: #2e2a28; font: 600 14px system-ui, sans-serif; }
    #labPanel label { display: flex; align-items: center; gap: 10px; min-height: 40px; }
    #labPanel input[type=range] { flex: 1; min-width: 0; accent-color: #b9612f; height: 32px; }
    #labPanel input[type=checkbox] { width: 20px; height: 20px; accent-color: #b9612f; }
    #labPanel .row { display: flex; justify-content: space-between; align-items: center; gap: 10px; }
    #labPanel output { min-width: 42px; text-align: right; }
    #labPanel button { flex: 1; height: 40px; border: 0; border-radius: 10px; background: #e2b23c; color: #2e2a28; font: 600 14px system-ui, sans-serif; cursor: pointer; }
    #steps, .edge { display: none !important; }
    @media (max-width: 720px) { #labPanel { top: calc(120px + env(safe-area-inset-top)); } }
    #labFps { font-weight: 500; color: #5e5348; }
  </style>
  <label>Aging <input id="labAge" type="range" min="0" max="100" value="60"><output id="labAgeOut">60%</output></label>
  <div class="row"><label><input id="labBumps" type="checkbox" checked>Bumps</label><label><input id="labSky" type="checkbox" checked>Reflections</label><span id="labFps"></span></div>
  <div class="row"><button id="labClean">Go to clean</button><button id="labAged">Go to aged</button></div>`;
  document.body.append(box);
  const $ = (id) => box.querySelector('#' + id);
  $('labAge').addEventListener('input', (e) => { age[1].value = e.target.value / 100; $('labAgeOut').textContent = e.target.value + '%'; });
  $('labBumps').addEventListener('change', (e) => { for (const m of mats) m.normalScale.setScalar(e.target.checked ? 1 : 0); });
  $('labSky').addEventListener('change', (e) => { reflect = e.target.checked; for (const m of mats) { m.envMap = reflect ? sky.texture : null; m.needsUpdate = true; } });
  $('labClean').addEventListener('click', () => go(spot.x - 4.6));
  $('labAged').addEventListener('click', () => go(spot.x + 4.6));
  let n = 0, t0 = performance.now();
  (function count(t) { n++; if (t - t0 > 1000) { $('labFps').textContent = Math.round(n * 1000 / (t - t0)) + ' fps'; n = 0; t0 = t; } requestAnimationFrame(count); })(t0);
  return out;
}
