// Winter on the lake: a sheet of ice to skate on, the lines the skates leave, and the skates. When it is there: the player's own season
// (SNOW.lies in site/main.js). The hut keeps its water open: its wheel turns and people fish there. The river never freezes.
// The ice is one solid mesh over the water, so the water below it is not painted: cheaper to draw than the lake in summer.
import * as THREE from 'three';
import { HUT } from './fishhut.js';

const LAKE = { x: -74, y: 4, r: 26.4 };                    // as in site/river.js
const HOLES = [[0, -1.3, 4, 3.3, 2.9], [-8.5, -5, 0, 0, 1.8], [8.5, -5, 0, 0, 1.8]];   // open water, in the hut's metres: the deck with the wheel, and where the two floats lie (middle, half sizes, metres of water around)
export const RINK = [-61, 5];                              // the widest piece of ice: where Places takes you
const EDGE = 0.45, THICK = 0.03;               // how far skaters keep from an edge, the ice above the water
const sat = (v) => Math.min(1, Math.max(0, v));
const wobble = (x, y) => 0.45 * Math.sin(x * 1.13 + 1.7 * Math.sin(y * 0.71)) + 0.3 * Math.sin(y * 1.9 + x * 0.6);

// Metres from the edge of the ice, positive on it. The shore is not an edge: there the ground comes up through the ice.
export function iceEdge(x, y) {
  const w = wobble(x, y);
  let d = Math.min(LAKE.r - Math.hypot(x - LAKE.x, y - LAKE.y), (-53 - (x - 0.65 * y)) / 1.19 + w);      // towards the river
  for (const [mx, my, a, b, open] of HOLES) d = Math.min(d, Math.hypot(Math.max(0, Math.abs(x - HUT.x - mx) - a), Math.max(0, Math.abs(y - HUT.y - my) - b)) - open + w * 0.45);
  return d;
}

// Cracks, scratches of other days and frost, painted once and laid like tiles. r: cracks, g: frost, b: scratches.
function paintIce(n = 512) {
  let seed = 90125;
  const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647), layer = (draw) => {
    const c = document.createElement('canvas'); c.width = c.height = n;
    const g = c.getContext('2d', { willReadFrequently: true });
    g.fillStyle = '#000'; g.fillRect(0, 0, n, n); g.strokeStyle = '#fff'; g.lineCap = g.lineJoin = 'round';
    const wrap = (f) => { for (const a of [-n, 0, n]) for (const b of [-n, 0, n]) { g.setTransform(1, 0, 0, 1, a, b); f(); } };      // over the border and in again on the other side
    draw(g, wrap);
    return g.getImageData(0, 0, n, n).data;
  };
  const cracks = layer((g, wrap) => {
    const crack = (x, y, a, long, wide) => {
      const pts = [[x, y]];
      for (let s = 0; s < long; s += 9) { a += (rnd() - 0.5) * 0.75; x += Math.cos(a) * 9; y += Math.sin(a) * 9; pts.push([x, y]); if (wide > 0.9 && rnd() < 0.13) crack(x, y, a + (rnd() < 0.5 ? -1 : 1) * (0.5 + rnd() * 0.6), long * (0.2 + rnd() * 0.25), wide * 0.6); }
      wrap(() => { for (let i = 1; i < pts.length; i++) { g.globalAlpha = 0.95 - 0.6 * i / pts.length; g.lineWidth = Math.max(0.6, wide * (1 - 0.7 * i / pts.length)); g.beginPath(); g.moveTo(...pts[i - 1]); g.lineTo(...pts[i]); g.stroke(); } });
    };
    for (let i = 0; i < 7; i++) crack(rnd() * n, rnd() * n, rnd() * 6.3, 200 + rnd() * 220, 1.6 + rnd() * 1.2);
  });
  const frost = layer((g, wrap) => {
    g.fillStyle = '#fff';
    for (let i = 0; i < 130; i++) { const x = rnd() * n, y = rnd() * n, r = 14 + rnd() * 60, a = 0.05 + rnd() * 0.10; wrap(() => { const s = g.createRadialGradient(x, y, 0, x, y, r); s.addColorStop(0, `rgba(255,255,255,${a})`); s.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = s; g.fillRect(x - r, y - r, 2 * r, 2 * r); }); }
    for (let i = 0; i < 260; i++) { const x = rnd() * n, y = rnd() * n, r = 0.7 + rnd() ** 3 * 3.5; wrap(() => { g.globalAlpha = 0.35; g.fillStyle = '#fff'; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); }); }      // bubbles caught in it
  });
  const lines = layer((g, wrap) => {
    for (let i = 0; i < 46; i++) { const x = rnd() * n, y = rnd() * n, r = 60 + rnd() * 260, a = rnd() * 6.3, s = 0.3 + rnd() * 0.8, o = 0.25 + rnd() * 0.45; wrap(() => { g.globalAlpha = o; g.lineWidth = 0.9; g.beginPath(); g.arc(x, y, r, a, a + s); g.stroke(); }); }
  });
  const data = new Uint8Array(n * n * 4);
  for (let i = 0; i < data.length; i += 4) { data[i] = cracks[i]; data[i + 1] = frost[i]; data[i + 2] = lines[i]; data[i + 3] = 255; }
  const t = new THREE.DataTexture(data, n, n);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter;
  t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true;
  return t;
}

function iceMaterial() {
  const mat = new THREE.MeshLambertMaterial({ side: THREE.DoubleSide });
  mat.defines = { ...mat.defines, SNOW_OPEN: 'iceSnow' };        // site/snow.js asks how much snow gets here
  mat.onBeforeCompile = (sh) => {
    sh.uniforms.uIce = { value: paintIce() };
    sh.vertexShader = 'attribute vec2 ice; varying vec2 vIce; varying vec3 vP;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvIce = ice; vP = position;');
    sh.fragmentShader = 'uniform sampler2D uIce; varying vec2 vIce; varying vec3 vP; float iceSnow = 0.0;\n' + sh.fragmentShader
      .replace('#include <color_fragment>', `
        vec2 p = vP.xz;                                                            // metres; vIce: depth of the water, metres to the edge
        vec4 a = texture2D(uIce, p / 13.0), wide = texture2D(uIce, p.yx / 47.0 + 0.31);
        vec3 eye = normalize(cameraPosition - vP);
        vec2 below = p - eye.xz / max(eye.y, 0.25) * 0.22;                          // a second layer of cracks deeper down: it moves against the first, so the ice looks thick
        float deepCrack = texture2D(uIce, mat2(0.6, 0.8, -0.8, 0.6) * below / 17.0).r;
        float clear = smoothstep(0.3, 2.4, vIce.x) * (1.0 - smoothstep(0.25, 0.6, wide.g));
        vec3 c = mix(vec3(0.42, 0.66, 0.74), vec3(0.13, 0.36, 0.46), clear);
        c = mix(c, vec3(0.45, 0.70, 0.78), deepCrack * 0.40);
        c = mix(c, vec3(0.70, 0.84, 0.90), clamp(a.g * 0.9 + wide.g * 0.45, 0.0, 0.7));
        c = mix(c, vec3(0.88, 0.95, 0.98), clamp(a.r * 0.75 + a.b * 0.28, 0.0, 0.85));
        float rim = 1.0 - smoothstep(0.0, 0.55, vIce.y);                            // white and wet where it ends
        diffuseColor.rgb = mix(c, vec3(0.80, 0.92, 0.96), rim * 0.75);
        iceSnow = mix(-0.9, 1.0, 1.0 - smoothstep(0.10, 0.75, vIce.x + (a.g - 0.35) * 0.9));      // drifts along the shore, and a few blown together further out
        iceSnow = max(iceSnow, mix(-0.9, 0.75, smoothstep(0.52, 0.72, wide.g + a.g * 0.25)) * smoothstep(0.4, 1.4, vIce.y));`)
      .replace('#include <opaque_fragment>', `
        #if NUM_DIR_LIGHTS > 0
        {                                                                          // a soft path of light toward the sun or moon, broken by the frost
          vec3 toSun = directionalLights[0].direction;
          float s = max(dot(normalize(vNormal), normalize(toSun + normalize(vViewPosition))), 0.0);
          float lit = smoothstep(0.02, 0.2, dot(reflectedLight.directDiffuse, vec3(1.0)));
          outgoingLight += directionalLights[0].color * (pow(s, 90.0) * 0.22 + pow(s, 14.0) * 0.05) * lit * (1.0 - a.g) * step(iceSnow, 0.2);
        }
        #endif
        #include <opaque_fragment>`)
      .replace('#include <fog_fragment>', `
        #ifdef USE_FOG
          gl_FragColor.rgb = mix(gl_FragColor.rgb, fogColor, pow(1.0 - clamp(eye.y, 0.0, 1.0), 3.0) * 0.5 * (1.0 - smoothstep(-0.2, 0.6, iceSnow)));      // looking along it you see the sky
        #endif
        #include <fog_fragment>`);
  };
  mat.customProgramCacheKey = () => 'ice';
  return mat;
}

// The sheet: a grid over the lake, cut along the edge. river: site/river.js
function iceSheet(river) {
  const pos = [], ice = [], nor = [], R = Math.ceil(LAKE.r) + 1, corner = new Map();
  const at = (x, y) => { const k = x + ',' + y; if (!corner.has(k)) corner.set(k, { x, y, h: river.level(x, y) + THICK, d: river.depth(x, y), e: iceEdge(x, y) }); return corner.get(k); };
  const cut = (a, b) => { const t = a.e / (a.e - b.e), m = (k) => a[k] + (b[k] - a[k]) * t; return { x: m('x'), y: m('y'), h: m('h'), d: m('d'), e: 0 }; };
  const push = (p, n, drop = 0) => { pos.push(p.x, p.h - drop, -p.y); ice.push(p.d, p.e); nor.push(...n); };
  const tri = (list) => {
    if (list.every(p => p.e <= 0) || list.every(p => p.d <= 0)) return;
    const out = [];
    list.forEach((p, i) => { const q = list[(i + 1) % 3]; if (p.e > 0) out.push(p); if ((p.e > 0) !== (q.e > 0)) out.push(cut(p, q)); });
    for (let i = 2; i < out.length; i++) for (const p of [out[0], out[i - 1], out[i]]) push(p, [0, 1, 0]);
    for (let i = 0; i < out.length; i++) {                                       // the side of the ice, down into the water
      const p = out[i], q = out[(i + 1) % out.length];
      if (p.e || q.e) continue;
      const l = Math.hypot(q.x - p.x, q.y - p.y) || 1, n = [(q.y - p.y) / l, 0.35, (q.x - p.x) / l];
      for (const [o, drop] of [[p, 0], [p, 0.12], [q, 0.12], [p, 0], [q, 0.12], [q, 0]]) push(o, n, drop);
    }
  };
  for (let x = LAKE.x - R; x < LAKE.x + R; x++) for (let y = LAKE.y - R; y < LAKE.y + R; y++) {
    const [a, b, c, d] = [at(x, y), at(x + 1, y), at(x + 1, y + 1), at(x, y + 1)];
    tri([a, b, c]); tri([a, c, d]);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  g.setAttribute('ice', new THREE.Float32BufferAttribute(ice, 2));
  const mesh = new THREE.Mesh(g, iceMaterial());
  mesh.name = 'ice'; mesh.receiveShadow = true;
  return mesh;
}

// The lines skates leave: thin strips, the oldest one makes room for the newest. One draw call.
const STAY = 100, LINES = 700;
function skateLines(scene) {
  const shape = new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), mat = new THREE.MeshLambertMaterial({ color: '#f3fbff', transparent: true, opacity: 0.7, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
  mat.defines = { ...mat.defines, NO_SNOW: '' };
  const mesh = new THREE.InstancedMesh(shape, mat, LINES), lines = Array.from({ length: LINES }, () => ({ age: 1e9 })), pose = new THREE.Object3D(), last = new WeakMap();
  mesh.name = 'skate lines'; mesh.frustumCulled = false; mesh.renderOrder = 1;
  scene.add(mesh);
  let next = 0, wait = 0;
  function put(i) {
    const l = lines[i], k = sat((STAY - l.age) / (STAY * 0.5));
    if (k > 0) { pose.position.set(l.x, l.h, -l.y); pose.rotation.y = l.yaw; pose.scale.set(0.028 * k, 1, l.long); } else pose.scale.setScalar(1e-4);
    pose.updateMatrix(); mesh.setMatrixAt(i, pose.matrix); mesh.instanceMatrix.needsUpdate = true;
  }
  for (let i = 0; i < LINES; i++) put(i);
  return {
    mesh, get shown() { return lines.filter(l => l.age < STAY).length; },
    update(dt, skaters, heightOf) {
      for (const w of skaters) {
        const was = last.get(w), d = was ? Math.hypot(w.x - was.x, w.y - was.y) : 9;
        if (d < 0.3) continue;
        const h = heightOf(w.x, w.y);
        if (h == null) { last.delete(w); continue; }
        const ux = was ? (w.x - was.x) / d : 0, uy = was ? (w.y - was.y) / d : 0, feet = d < 3 ? [-1, 1].map(s => { const out = s * (0.12 + 0.20 * Math.max(0, s * Math.sin(w.phase)) * (w.push || 0)); return [w.x - uy * out, w.y + ux * out]; }) : null;      // the foot that pushes draws a bow outward
        if (feet && was.feet) feet.forEach(([x, y], i) => {
          const [a, b] = was.feet[i];
          Object.assign(lines[next], { x: (x + a) / 2, y: (y + b) / 2, h: h + 0.006, yaw: Math.atan2(x - a, b - y), long: Math.hypot(x - a, y - b) + 0.02, age: 0 });
          put(next); next = (next + 1) % LINES;
        });
        last.set(w, { x: w.x, y: w.y, feet });
      }
      for (const l of lines) l.age += dt;
      if ((wait -= dt) > 0) return;
      wait = 1.5;
      lines.forEach((l, i) => { if (l.age > STAY * 0.45 && l.age < STAY + 3) put(i); });
    },
  };
}

// A pair of skates: a steel runner with a curled toe on two brass posts. The same foot for every villager (site/islanders.json).
export const BLADE = 0.075;                                 // so much taller you are on them
let runner = null;
export function skate() {
  if (!runner) {
    const s = new THREE.Shape(), B = -0.4175 - BLADE;        // seen from the side: x is forward
    s.moveTo(-0.14, B + 0.012); s.lineTo(-0.12, B); s.lineTo(0.17, B); s.quadraticCurveTo(0.262, B + 0.004, 0.258, B + 0.075); s.quadraticCurveTo(0.25, B + 0.118, 0.212, B + 0.104);
    s.quadraticCurveTo(0.236, B + 0.088, 0.228, B + 0.064); s.quadraticCurveTo(0.215, B + 0.03, 0.16, B + 0.026); s.lineTo(-0.14, B + 0.026);
    const steel = new THREE.ExtrudeGeometry(s, { depth: 0.022, bevelEnabled: false, curveSegments: 5 }).translate(0, 0, -0.011).rotateY(-Math.PI / 2);
    const post = (z) => new THREE.BoxGeometry(0.05, 0.06, 0.045).translate(0, B + 0.05, z), plate = new THREE.BoxGeometry(0.15, 0.018, 0.29).translate(0, B + BLADE - 0.004, 0.035);
    const mat = (color, roughness, metalness) => { const m = new THREE.MeshStandardMaterial({ color, roughness, metalness }); m.defines.NO_SNOW = ''; return m; };
    const brass = mat('#c9964a', 0.45, 0.35);
    runner = [[steel, mat('#dfe8ee', 0.3, 0.35)], [post(-0.07), brass], [post(0.13), brass], [plate, brass]];
  }
  const g = new THREE.Group(); g.name = 'skate';
  for (const [geo, m] of runner) { const o = new THREE.Mesh(geo, m); o.castShadow = true; g.add(o); }
  return g;
}
export function wearSkates(w, on) {                          // on the legs, so they swing with them; a new look brings new legs
  if (on && w.skates?.leg !== w.parts.leg_L) w.skates = { leg: w.parts.leg_L, pair: ['leg_L', 'leg_R'].map(n => { const s = skate(); w.parts[n]?.add(s); return s; }) };
  for (const s of w.skates?.pair ?? []) s.visible = on;
}

// ice = freezeLake({ scene, river })    ice.set(true): frozen. ice.at(x, y): height of the ice you may stand on, or null
export function freezeLake({ scene, river }) {
  let sheet = null, lines = null;
  const api = {
    frozen: false, middle: LAKE, get mesh() { return sheet; }, get lines() { return lines; },
    set(on) {
      api.frozen = on;
      if (on && !sheet) { scene.add(sheet = iceSheet(river)); lines = skateLines(scene); }
      if (sheet) sheet.visible = lines.mesh.visible = on;
    },
    at: (x, y) => (api.frozen && Math.abs(x - LAKE.x) < LAKE.r && Math.abs(y - LAKE.y) < LAKE.r && iceEdge(x, y) > EDGE && river.depth(x, y) > 0 ? river.level(x, y) + THICK : null),
    // water with nothing to stand on: the height of its surface, or null
    swim: (x, y) => (!api.frozen && Math.abs(x - LAKE.x) < 28 && Math.abs(y - LAKE.y) < 28 && river.depth(x, y) > 0.5 ? river.level(x, y) : null),
  };
  return api;
}
