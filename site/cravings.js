// What a villager fancies, in a thought bubble over the head, and the glow once they got it. Everyone sees both.
// Rules and times: RULES.craving in site/net.js. People are Walkers: `craves` (a key of WISHES or null) and `happy`, set by site/main.js.
import * as THREE from 'three';
import { lampLevel } from './shops.js';

export const WISHES = { cider: 'a cold cider', kettle: 'a hot kettle brew', soup: 'a bowl of garden soup', omelette: 'a fresh omelette', company: 'somebody to eat with' };
export const SHORT = { cider: 'cider', kettle: 'hot brew', soup: 'soup', omelette: 'an omelette' };        // for the pill

// ---- pictures, drawn once: ink outline, flat warm colours, 200 x 200 with the middle at 0, 0
const INK = '#2e4a63';
function shape(g, fill, path, width = 7) { g.beginPath(); path(g); if (fill) { g.fillStyle = fill; g.fill(); } g.lineWidth = width; g.strokeStyle = INK; g.stroke(); }
function steam(g, x, y) { for (const dx of [-24, 2, 28]) shape(g, null, () => { g.moveTo(x + dx, y); g.bezierCurveTo(x + dx - 14, y - 12, x + dx + 14, y - 22, x + dx, y - 36); }, 6); }
const DRAW = {
  cider(g) {
    shape(g, null, () => g.ellipse(46, 14, 26, 28, 0, -1.5, 1.6), 11);
    shape(g, '#e9a63a', () => g.roundRect(-46, -34, 88, 98, 12));
    g.fillStyle = '#f7d071'; g.beginPath(); g.roundRect(-34, -12, 15, 62, 7); g.fill();
    shape(g, '#fffaf0', () => { g.moveTo(-52, -28); g.bezierCurveTo(-68, -58, -34, -72, -22, -58); g.bezierCurveTo(-14, -80, 18, -78, 22, -58); g.bezierCurveTo(44, -70, 62, -48, 48, -28); g.closePath(); });
  },
  kettle(g) {
    steam(g, 0, -48);
    shape(g, null, () => g.arc(0, -8, 54, Math.PI * 1.08, Math.PI * 1.92), 9);
    shape(g, '#c98147', () => { g.moveTo(48, 28); g.quadraticCurveTo(62, 0, 84, -8); g.lineTo(78, 12); g.quadraticCurveTo(66, 40, 46, 54); g.closePath(); });
    shape(g, '#c98147', () => { g.moveTo(-34, -20); g.bezierCurveTo(-74, 10, -66, 64, -44, 68); g.lineTo(44, 68); g.bezierCurveTo(66, 64, 74, 10, 34, -20); g.closePath(); });
    g.fillStyle = '#eab27c'; g.beginPath(); g.ellipse(-32, 26, 9, 22, 0.25, 0, 7); g.fill();
    shape(g, '#e0b04a', () => g.roundRect(-38, -30, 76, 14, 7));
  },
  soup(g) {
    steam(g, 0, -34);
    shape(g, '#4f8f8b', () => { g.moveTo(-72, 0); g.bezierCurveTo(-66, 52, -34, 66, 0, 66); g.bezierCurveTo(34, 66, 66, 52, 72, 0); g.closePath(); });
    shape(g, '#e08a3c', () => g.ellipse(0, 0, 72, 19, 0, 0, 7));
    for (const [x, y, c] of [[-34, -2, '#7fa548'], [-6, 5, '#f4d27a'], [22, -4, '#7fa548'], [40, 4, '#c8452f']]) { g.fillStyle = c; g.beginPath(); g.ellipse(x, y, 9, 5, 0, 0, 7); g.fill(); }
  },
  omelette(g) {
    shape(g, '#fffaf0', () => g.ellipse(0, 26, 84, 38, 0, 0, 7));
    shape(g, null, () => g.ellipse(0, 24, 64, 26, 0, 0, 7), 3);
    shape(g, '#f0bd3e', () => { g.moveTo(-58, 28); g.bezierCurveTo(-56, -44, 56, -44, 58, 28); g.bezierCurveTo(30, 42, -30, 42, -58, 28); g.closePath(); });
    g.fillStyle = '#fbe08a'; g.beginPath(); g.ellipse(-14, -10, 24, 8, -0.2, 0, 7); g.fill();
    for (const [x, y] of [[-30, 14], [0, 8], [26, 16], [14, -10]]) { g.fillStyle = '#5b8540'; g.beginPath(); g.ellipse(x, y, 7, 4, x, 0, 7); g.fill(); }
  },
  company(g) {
    for (const [x, hair, coat] of [[-42, '#8a5a34', '#4f8f8b'], [42, '#d9a441', '#b8566a']]) {
      shape(g, coat, () => { g.moveTo(x - 34, 44); g.bezierCurveTo(x - 34, -6, x + 34, -6, x + 34, 44); g.closePath(); });
      shape(g, '#f2c9a0', () => g.arc(x, -26, 25, 0, 7));
      shape(g, hair, () => { g.arc(x, -28, 26, Math.PI * 1.02, Math.PI * 1.98); g.closePath(); });
      g.fillStyle = INK; for (const e of [-8, 8]) { g.beginPath(); g.arc(x + e, -20, 3.2, 0, 7); g.fill(); }
    }
    shape(g, '#b88a5a', () => g.roundRect(-86, 36, 172, 18, 8));
    for (const x of [-60, 60]) shape(g, '#b88a5a', () => g.rect(x - 6, 54, 12, 24), 6);
    shape(g, '#e9a63a', () => g.roundRect(-10, 12, 20, 24, 4), 5);
  },
};
const canvas = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };
const texture = (c) => { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; };
const bubbles = new Map();
function bubbleArt(what) {                  // a cloud with the wish in it, two small puffs lead down to the head
  if (bubbles.has(what)) return bubbles.get(what);
  const [c, g] = canvas(256, 288);
  g.lineJoin = g.lineCap = 'round';
  const puffs = [[70, 78, 46], [128, 58, 50], [186, 78, 46], [208, 124, 40], [184, 168, 46], [128, 184, 48], [72, 168, 46], [48, 124, 40]];
  const cloud = (grow) => { g.beginPath(); for (const [x, y, r] of puffs) { g.moveTo(x + r + grow, y); g.arc(x, y, r + grow, 0, 7); } g.rect(60, 60, 136, 124); for (const [x, y, r] of [[112, 248, 13], [124, 274, 7]]) { g.moveTo(x + r + grow, y); g.arc(x, y, r + grow, 0, 7); } g.fill(); };
  g.fillStyle = INK; cloud(6); g.fillStyle = '#fff8e8'; cloud(0);
  g.translate(128, 122); g.scale(0.82, 0.82);
  DRAW[what](g);
  bubbles.set(what, texture(c));
  return bubbles.get(what);
}
let light = null, heart = null;
function lightArt() {                       // a wide, soft pool of light
  if (light) return light;
  const [c, g] = canvas(128, 128), r = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  for (const [at, a] of [[0, 0.95], [0.3, 0.72], [0.55, 0.34], [0.8, 0.08], [1, 0]]) r.addColorStop(at, `rgba(255,255,255,${a})`);
  g.fillStyle = r; g.fillRect(0, 0, 128, 128);
  return (light = texture(c));
}
function heartArt() {
  if (heart) return heart;
  const [c, g] = canvas(128, 128);
  g.lineJoin = 'round'; g.translate(64, 66);
  shape(g, '#d9574a', () => { g.moveTo(0, 46); g.bezierCurveTo(-74, -2, -44, -54, 0, -22); g.bezierCurveTo(44, -54, 74, -2, 0, 46); g.closePath(); }, 8);
  g.fillStyle = '#f3a08f'; g.beginPath(); g.ellipse(-24, -16, 8, 12, 0.6, 0, 7); g.fill();
  return (heart = texture(c));
}

const FLAT = new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), ease = (from, to, dt, k) => from + (to - from) * Math.min(1, dt * k);
function pool(scene) {                      // light on the ground around the feet
  const m = new THREE.Mesh(FLAT, new THREE.MeshBasicMaterial({ map: lightArt(), color: '#ffc06a', toneMapped: false, transparent: true, depthWrite: false, opacity: 0, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 }));
  m.renderOrder = 2; scene.add(m);
  return m;
}
const rounds = new WeakMap();
function rounded(geo) {                      // the same shape with one shared normal at every corner, so an outline has no gaps
  if (rounds.has(geo)) return rounds.get(geo);
  const P = geo.attributes.position, N = geo.attributes.normal, sums = new Map(), out = new Float32Array(P.count * 3), key = (i) => [P.getX(i), P.getY(i), P.getZ(i)].map(v => Math.round(v * 500)).join();
  for (let i = 0; i < P.count; i++) { const k = key(i), s = sums.get(k) ?? sums.set(k, new THREE.Vector3()).get(k); s.x += N.getX(i); s.y += N.getY(i); s.z += N.getZ(i); }
  for (let i = 0; i < P.count; i++) sums.get(key(i)).clone().normalize().toArray(out, i * 3);
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', P); g.setAttribute('normal', new THREE.BufferAttribute(out, 3)); g.setIndex(geo.index);
  rounds.set(geo, g);
  return g;
}
function shells(w, material, shape = (geo) => geo) {              // a second skin on every part of the villager, moves with it
  const parts = Object.values(w.parts).filter(o => o?.isMesh);
  return parts.map(o => { const m = new THREE.Mesh(shape(o.geometry), material); m.raycast = () => {}; m.renderOrder = 3; o.add(m); return m; });
}
const skin = (more, vertex, fragment) => new THREE.ShaderMaterial({ transparent: true, fog: false, uniforms: { on: { value: 0 } }, ...more,
  vertexShader: `uniform float on; varying vec3 vN, vV; void main() { vec3 p = position; ${vertex} vec4 mv = modelViewMatrix * vec4(p, 1.0); vN = normalize(normalMatrix * normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix * mv; }`,
  fragmentShader: `uniform float on; varying vec3 vN, vV; void main() { ${fragment}\n#include <colorspace_fragment>\n }` });

// How happiness looks. Each: (walker, scene) => { update(glow 0..1, dt, seen, t), remove() }
export const LOOKS = {
  warm(w, scene) {                          // lit from inside like a lantern, brightest at the edges
    const m = skin({ blending: THREE.AdditiveBlending, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 }, '',
      'float edge = pow(1.0 - abs(dot(normalize(vN), normalize(vV))), 2.4); gl_FragColor = vec4(vec3(1.0, 0.50, 0.14) * (0.015 + 0.6 * edge) * on, 1.0);'), all = shells(w, m), floor = pool(scene);
    return {
      update(glow, dt, seen, t) {
        const breath = 0.92 + 0.08 * Math.sin(t * 1.8), at = w.obj.position;
        m.uniforms.on.value = glow * breath;
        floor.visible = seen; floor.material.opacity = glow * breath * (0.38 + 0.2 * lampLevel()); floor.scale.setScalar(3); floor.position.set(at.x, at.y + 0.06, at.z);
      },
      remove() { for (const o of [...all, floor]) o.removeFromParent(); m.dispose(); floor.material.dispose(); },
    };
  },
  outline(w) {                              // a golden line around the villager, like a sticker
    const m = skin({ side: THREE.BackSide, polygonOffset: true, polygonOffsetFactor: 2, polygonOffsetUnits: 8 }, 'p += normal * 0.03;', 'gl_FragColor = vec4(1.0, 0.62, 0.13, on);'), all = shells(w, m, rounded);
    return { update(glow) { m.uniforms.on.value = glow; }, remove() { for (const o of all) o.removeFromParent(); m.dispose(); } };
  },
  flowers(w, scene, groundAt) {             // small flowers come up where they walk or stand, and go again
    const N = 26, live = [], m = new THREE.InstancedMesh(blossom(), new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.9, side: THREE.DoubleSide }), N), o = new THREE.Object3D();
    m.frustumCulled = false; m.receiveShadow = true; scene.add(m);
    for (let i = 0; i < N; i++) m.setColorAt(i, new THREE.Color(['#ffffff', '#ff9dbd', '#ffd34d', '#ab9cff'][i % 4]));
    let wait = 0, next = 0, last = null;
    return {
      update(glow, dt, seen) {
        const at = w.obj.position, gone = last ? Math.hypot(at.x - last.x, at.z - last.z) : 9;
        if (glow > 0.5 && seen && ((wait -= dt) < 0 || gone > 0.45)) {
          const a = Math.random() * 6.283, r = 0.35 + 0.45 * Math.random(), x = at.x + Math.cos(a) * r, z = at.z + Math.sin(a) * r;
          live[next] = { x, z, y: groundAt(x, -z), age: 0, turn: a, size: 0.8 + 0.5 * Math.random() }; next = (next + 1) % N; wait = 0.4; last = at.clone();
        }
        for (let i = 0; i < N; i++) {
          const f = live[i];
          if (f) f.age += dt;
          const k = f ? Math.min(1, f.age / 0.5) * Math.max(0, Math.min(1, (9 - f.age) / 1.2)) : 0;
          if (f) { o.position.set(f.x, f.y, f.z); o.rotation.set(0.12 * Math.sin(f.turn), f.turn, 0.12 * Math.cos(f.turn)); }
          o.scale.setScalar(f && k > 0 ? f.size * k : 0.0001); o.updateMatrix(); m.setMatrixAt(i, o.matrix);
        }
        m.instanceMatrix.needsUpdate = true;
      },
      remove() { m.removeFromParent(); m.material.dispose(); m.dispose(); },
    };
  },
  hearts(w, scene) {                        // now and then a heart floats up
    const all = [0, 1].map(() => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: heartArt(), transparent: true, depthWrite: false, fog: false, toneMapped: false })); s.renderOrder = 4; scene.add(s); return s; });
    return {
      update(glow, dt, seen, t) {
        const at = w.obj.position;
        all.forEach((s, i) => {
          const k = (t / 3.2 + i / 2) % 1, side = i ? 1 : -1;
          s.visible = seen; s.material.opacity = glow * Math.min(1, k * 6, (1 - k) * 3);
          s.position.set(at.x + side * 0.72 + 0.08 * Math.sin(k * 6 + i), at.y + 1.0 + 1.1 * k, at.z); s.scale.setScalar(0.34 * (0.6 + 0.4 * Math.min(1, k * 4)));
        });
      },
      remove() { for (const s of all) { s.removeFromParent(); s.material.dispose(); } },
    };
  },
};
let bloomGeo = null;
function blossom() {                        // a stem, two leaves, five petals and a yellow middle, about 25 cm high
  if (bloomGeo) return bloomGeo;
  const pos = [], rgb = [], tri = (c, ...p) => { for (const v of p) { pos.push(...v); rgb.push(c.r, c.g, c.b); } }, col = (h) => new THREE.Color(h);
  const green = col('#5b8540'), white = col('#ffffff'), yellow = col('#e8a92e'), H = 0.24;
  tri(green, [-0.012, 0, 0], [0.012, 0, 0], [0, H, 0]); tri(green, [0, 0, -0.012], [0, 0, 0.012], [0, H, 0]);
  tri(green, [0, 0.03, 0], [0.09, 0.10, 0.02], [0.03, 0.10, -0.02]); tri(green, [0, 0.02, 0], [-0.09, 0.09, 0.03], [-0.03, 0.09, -0.02]);
  for (let i = 0; i < 5; i++) {
    const a = i / 5 * 6.283, at = (r, d, y) => [Math.cos(a + d) * r, H + y, Math.sin(a + d) * r];
    tri(white, [0, H, 0], at(0.085, -0.42, 0.02), at(0.115, 0, 0.03)); tri(white, [0, H, 0], at(0.115, 0, 0.03), at(0.085, 0.42, 0.02));
    tri(yellow, [0, H + 0.03, 0], at(0.032, 0, 0.012), at(0.032, 1.257, 0.012));
  }
  bloomGeo = new THREE.BufferGeometry();
  bloomGeo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); bloomGeo.setAttribute('color', new THREE.Float32BufferAttribute(rgb, 3)); bloomGeo.computeVertexNormals();
  return bloomGeo;
}

export function createCravings({ scene, groundAt, look }) {
  if (!Object.hasOwn(LOOKS, look)) look = 'flowers';
  const kept = new Map();                   // walker -> what is drawn for them
  function add(w) {
    const v = { t: Math.random() * 9, up: 0, glow: 0, bubble: new THREE.Sprite(new THREE.SpriteMaterial({ transparent: true, depthWrite: false, depthTest: false, opacity: 0, fog: false, toneMapped: false })) };
    v.bubble.renderOrder = 11; v.bubble.visible = false; scene.add(v.bubble);
    kept.set(w, v);
    return v;
  }
  function drop(w) { const v = kept.get(w); v.bubble.removeFromParent(); v.bubble.material.dispose(); v.look?.remove(); kept.delete(w); }
  return {
    of: (w) => kept.get(w),
    wear(name) { look = name; for (const v of kept.values()) { v.look?.remove(); v.look = null; } },      // try another look
    update(people, dt) {
      for (const w of kept.keys()) if (!people.includes(w)) drop(w);
      for (const w of people) {
        if (!w.craves && !w.happy && !kept.has(w)) continue;
        const v = kept.get(w) ?? add(w), at = w.obj.position, seen = w.obj.visible && w.obj.parent === scene;
        v.t += dt;
        v.up = ease(v.up, w.craves && !w.bubble ? 1 : 0, dt, 7);         // makes room while they speak
        v.glow = ease(v.glow, w.happy ? 1 : 0, dt, 2.2);
        if (w.craves && v.what !== w.craves) { v.what = w.craves; v.bubble.material.map = bubbleArt(w.craves); v.bubble.material.needsUpdate = true; }
        v.bubble.visible = seen && v.up > 0.02;
        v.bubble.material.opacity = v.up;
        v.bubble.scale.set(1.15 * (0.7 + 0.3 * v.up), 1.29 * (0.7 + 0.3 * v.up), 1);
        v.bubble.position.set(at.x, at.y + 2.98 + 0.05 * Math.sin(v.t * 1.8), at.z);
        if (v.look && (v.body !== w.obj || v.glow < 0.02)) { v.look.remove(); v.look = null; }                         // faded, or a new villager
        if (!v.look && v.glow >= 0.02) { v.look = LOOKS[look](w, scene, groundAt); v.body = w.obj; }
        v.look?.update(v.glow, dt, seen, v.t);
        if (!w.craves && !w.happy && v.up < 0.02 && v.glow < 0.02) drop(w);
      }
    },
  };
}
