// The bonfire: what it looks like (placeholder shapes until the models arrive), the things in your hands and the song.
// Where it stands: site/bonfireplan.js. Play: the Bonfire part of site/main.js. Nothing is saved and it costs nothing.
import * as THREE from 'three';
import { FIRE, LOGS, SEAT_UP, STAGE, TREATS } from './bonfireplan.js';

const mat = (color, more = {}) => {
  const m = new THREE.MeshStandardMaterial({ color, roughness: 0.9, flatShading: true, ...more });
  m.defines = { ...m.defines, NO_SNOW: '' };                    // warm things and things in your hands don't get snowed on
  return m;
};
const mesh = (geometry, material, x = 0, y = 0, z = 0) => { const o = new THREE.Mesh(geometry, material); o.position.set(x, y, z); o.castShadow = true; return o; };
const flameMat = (color) => { const m = new THREE.MeshBasicMaterial({ color }); m.defines = { NO_SNOW: '' }; return m; };
const FLAME = new THREE.ConeGeometry(1, 2, 6).translate(0, 1, 0);

// ---- the fire. The group `flames` flickers; a model replaces everything else.
export function buildBonfire(st, level) {
  const root = new THREE.Group();
  root.name = 'bonfire';
  root.position.set(st.x, level, -st.y); root.rotation.y = st.yaw;
  root.userData.what = 'bonfire';
  const stone = mat('#8d877c'), wood = mat('#6f4a2f'), log = mat('#8a6242');
  for (let i = 0; i < 11; i++) { const a = i / 11 * Math.PI * 2; root.add(mesh(new THREE.DodecahedronGeometry(0.2), stone, Math.sin(a) * 0.72, 0.1, Math.cos(a) * 0.72)); }
  for (let i = 0; i < 5; i++) { const a = i / 5 * Math.PI * 2, stick = mesh(new THREE.CylinderGeometry(0.07, 0.09, 1.1, 6), wood, Math.sin(a) * 0.26, 0.42, Math.cos(a) * 0.26); stick.rotation.set(-Math.cos(a) * 0.55, 0, Math.sin(a) * 0.55); root.add(stick); }
  LOGS.forEach(({ deg, r, length }, i) => {
    const x = r * Math.cos(deg * Math.PI / 180), y = r * Math.sin(deg * Math.PI / 180);
    const seat = mesh(new THREE.CylinderGeometry(SEAT_UP / 2, SEAT_UP / 2, length, 8).rotateZ(Math.PI / 2), log, x, SEAT_UP / 2, -y);
    seat.name = 'log_' + (i + 1); seat.rotation.y = Math.atan2(x, -y); root.add(seat);
  });
  root.add(mesh(new THREE.CylinderGeometry(STAGE.r, STAGE.r, STAGE.up, 14), log, STAGE.x, STAGE.up / 2, -STAGE.y),
    mesh(new THREE.CylinderGeometry(0.34, 0.3, 0.8, 10), wood, TREATS.x, 0.4, -TREATS.y));
  const flames = new THREE.Group(); flames.name = 'flames'; root.add(flames);
  const tongues = [['#ff7a1f', 0.34, 0.62, 0, 0], ['#ffb02e', 0.24, 0.52, 0.12, 0.08], ['#ffb02e', 0.2, 0.42, -0.16, -0.06], ['#ffe27a', 0.14, 0.34, 0, -0.02]]
    .map(([color, r, h, x, z]) => { const f = new THREE.Mesh(FLAME, flameMat(color)); f.position.set(x, 0.15, z); f.scale.set(r, h, r); flames.add(f); return { f, r, h }; });
  // the warm light on the ground, painted: no real light source
  const c = document.createElement('canvas'), g = c.getContext('2d');
  c.width = c.height = 64;
  const warm = g.createRadialGradient(32, 32, 2, 32, 32, 32);
  warm.addColorStop(0, 'rgba(255,170,70,0.9)'); warm.addColorStop(1, 'rgba(255,140,40,0)');
  g.fillStyle = warm; g.fillRect(0, 0, 64, 64);
  const glowMat = new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 });
  glowMat.defines = { NO_SNOW: '' };
  const glow = new THREE.Mesh(new THREE.PlaneGeometry(9, 9).rotateX(-Math.PI / 2), glowMat);
  glow.position.y = 0.05; root.add(glow);
  return {
    obj: root,
    update(t, lamps) {                                                   // lamps: 0 by day, 1 at night
      tongues.forEach(({ f, r, h }, i) => { const k = Math.sin(t * (7 + i * 1.7) + i * 2.1) * 0.5 + Math.sin(t * (11 + i) + i) * 0.5; f.scale.set(r * (1 - 0.1 * k), h * (1 + 0.22 * k), r * (1 - 0.1 * k)); f.rotation.z = Math.sin(t * 3 + i) * 0.08; });
      glowMat.opacity = (0.14 + 0.45 * lamps) * (0.92 + 0.08 * Math.sin(t * 9));
    },
  };
}

// ---- the things in your hands. They hang on the villager, so they turn with it.
function makeStick() {
  const g = new THREE.Group();
  const rod = mesh(new THREE.CylinderGeometry(0.018, 0.022, 1.15, 5).rotateX(Math.PI / 2), mat('#7a5433'), 0, 0, 0.575);
  const sweet = mat('#fbf6ee'), puff = mesh(new THREE.CylinderGeometry(0.085, 0.085, 0.15, 10).rotateX(Math.PI / 2), sweet, 0, 0, 1.14);
  const flame = new THREE.Mesh(FLAME, flameMat('#ff9a2a')); flame.scale.set(0.07, 0.13, 0.07); flame.position.set(0, 0.05, 1.14); flame.visible = false;
  g.add(rod, puff, flame);
  g.userData = { sweet, puff, flame };
  return g;
}
function makeGuitar() {
  const g = new THREE.Group(), wood = mat('#c9853f'), dark = mat('#4a3020');
  const body = (r, y) => mesh(new THREE.CylinderGeometry(r, r, 0.11, 14).rotateX(Math.PI / 2), wood, 0, y, 0);
  g.add(body(0.2, 0), body(0.15, 0.22), mesh(new THREE.CylinderGeometry(0.06, 0.06, 0.12, 10).rotateX(Math.PI / 2), dark, 0, 0.07, 0.004),
    mesh(new THREE.BoxGeometry(0.06, 0.5, 0.05), dark, 0, 0.55, 0.02), mesh(new THREE.BoxGeometry(0.1, 0.12, 0.05), wood, 0, 0.84, 0.02));
  g.position.set(0, 0.62, 0.34); g.rotation.z = -1.15;
  return g;
}
export function holdProp(w, kind) {                 // kind: 'stick', 'guitar' or null
  w.fireProps ??= {};
  for (const [k, o] of Object.entries(w.fireProps)) o.visible = k === kind && o.parent === w.obj;
  if (!kind) return null;
  let o = w.fireProps[kind];
  if (!o || o.parent !== w.obj) { o?.removeFromParent(); o = w.fireProps[kind] = kind === 'stick' ? makeStick() : makeGuitar(); w.obj.add(o); }     // a new look is a new villager
  o.visible = true;
  return o;
}

// ---- the marshmallow: how done it is after so many seconds over the fire
export const ROAST = [
  { until: 4, color: '#fbf6ee', name: 'pale', says: 'Still cold in the middle. Hold it a little longer next time.' },
  { until: 8, color: '#f0d29a', name: 'warm', says: 'Warm and soft. Nice!' },
  { until: 13, color: '#c8862f', name: 'golden', says: 'Golden and gooey. Perfect!' },
  { until: 17, color: '#8a5220', name: 'brown', says: 'Crispy outside, runny inside. Mmh!' },
  { until: Infinity, color: '#241a16', name: 'burnt', says: 'Burnt black. Some like it just like that!' },
];
export const BURNS = ROAST.at(-2).until;            // from here it is on fire
export const roastOf = (seconds) => ROAST.find((r) => seconds < r.until);
export function roastLook(stick, seconds) {
  const { sweet, puff, flame } = stick.userData, i = ROAST.indexOf(roastOf(seconds)), from = ROAST[i - 1], to = ROAST[i];
  const k = from && to.until !== Infinity ? (seconds - from.until) / (to.until - from.until) : 0;
  sweet.color.set(to.color).lerp(new THREE.Color(ROAST[Math.min(i + 1, ROAST.length - 1)].color), Math.min(1, Math.max(0, k)) * 0.7);
  flame.visible = seconds >= BURNS && seconds < BURNS + 6;
  flame.scale.y = 0.11 + 0.04 * Math.sin(seconds * 23);
  puff.scale.setScalar(seconds > BURNS ? 0.9 : 1 + Math.min(0.15, seconds * 0.012));     // it swells, then shrivels
}

// ---- music notes that float up over whoever plays or sings
let noteArt = null;
function noteTextures() {
  return noteArt ??= ['♪', '♫'].map((sign) => {
    const c = document.createElement('canvas'), g = c.getContext('2d');
    c.width = c.height = 64;
    g.font = '700 52px system-ui, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineWidth = 8; g.lineJoin = 'round';
    g.strokeStyle = '#fff6df'; g.strokeText(sign, 32, 32); g.fillStyle = '#5a3b6e'; g.fillText(sign, 32, 32);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
    return t;
  });
}
export function createNotes(scene) {
  const notes = [];
  return {
    count: () => notes.length,
    add(x, up, z) {
      if (notes.length > 40) return;
      const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: noteTextures()[Math.random() < 0.5 ? 0 : 1], transparent: true, depthWrite: false }));
      s.position.set(x + (Math.random() - 0.5) * 0.5, up, z + (Math.random() - 0.5) * 0.5); s.scale.setScalar(0.4); scene.add(s);
      notes.push({ s, age: 0, seed: Math.random() * 6 });
    },
    update(dt) {
      for (let i = notes.length - 1; i >= 0; i--) {
        const n = notes[i];
        n.age += dt; n.s.position.y += dt * 0.55; n.s.position.x += Math.sin(n.age * 3 + n.seed) * dt * 0.25;
        n.s.material.opacity = Math.max(0, Math.min(1, (2.4 - n.age) * 1.5));
        if (n.age > 2.4) { scene.remove(n.s); n.s.material.dispose(); notes.splice(i, 1); }
      }
    },
  };
}

// ---- the song: our own little campfire tune, made in the browser. It runs on the clock, so everyone hears the same bar at the same time.
const BEAT = 60 / 92;                                                      // seconds
const CHORDS = [[196, 247, 294, 392], [165, 247, 330, 392], [131, 262, 330, 392], [147, 220, 294, 370]];     // G, Em, C, D: a bar each
const TUNE = [[494, 440, 392, 440], [494, 494, 392, 330], [330, 392, 440, 392], [370, 440, 392, 392]];       // one note a beat
const STRUM = [0, 1, 1.5, 2.5, 3, 3.5];                                    // where in the bar the hand comes down or up
export const strumAt = (now = Date.now()) => { const b = (now / 1000 / BEAT) % 4; return STRUM.reduce((v, s) => (b >= s && b - s < 0.35 ? Math.max(v, 1 - (b - s) / 0.35) : v), 0); };
export function createSong() {
  let ctx = null, out = null, planned = 0, timer = null, loud = { guitar: 0, voice: 0 };
  const plucks = new Map();
  function pluck(f) {                                                      // a plucked string (Karplus and Strong)
    let buf = plucks.get(f);
    if (buf) return buf;
    const rate = ctx.sampleRate, n = Math.round(rate * 1.6), p = Math.round(rate / f);
    buf = ctx.createBuffer(1, n, rate);
    const d = buf.getChannelData(0);
    for (let i = 0; i < p; i++) d[i] = Math.random() * 2 - 1;
    for (let i = p; i < n; i++) d[i] = (d[i - p] + d[i - p + 1]) * 0.497;
    plucks.set(f, buf);
    return buf;
  }
  function string(f, at, gain) {
    const s = ctx.createBufferSource(), g = ctx.createGain();
    s.buffer = pluck(f); g.gain.value = gain; s.connect(g).connect(out); s.start(at);
  }
  function hum(f, at, long, gain) {                                        // a soft voice
    const o = ctx.createOscillator(), low = ctx.createBiquadFilter(), g = ctx.createGain(), shake = ctx.createOscillator(), depth = ctx.createGain();
    o.type = 'triangle'; o.frequency.value = f; shake.frequency.value = 5.5; depth.gain.value = f * 0.012; shake.connect(depth).connect(o.frequency);
    low.type = 'lowpass'; low.frequency.value = 1100;
    g.gain.setValueAtTime(0, at); g.gain.linearRampToValueAtTime(gain, at + 0.09); g.gain.setValueAtTime(gain, at + long * 0.7); g.gain.linearRampToValueAtTime(0, at + long);
    o.connect(low).connect(g).connect(out); o.start(at); shake.start(at); o.stop(at + long); shake.stop(at + long);
  }
  function plan() {                                                        // the next half second, beat by beat
    const now = Date.now() / 1000, lead = 0.5;
    for (let b = Math.max(planned, Math.ceil(now / BEAT * 2)); b * BEAT / 2 < now + lead; b++) {       // half beats
      const at = ctx.currentTime + Math.max(0, b * BEAT / 2 - now), bar = Math.floor(b / 8) % 4, in8 = b % 8, beat = in8 / 2;
      if (loud.guitar && STRUM.includes(beat)) CHORDS[bar].forEach((f, i) => string(f, at + i * 0.018, loud.guitar * (beat ? 0.11 : 0.17)));
      if (loud.voice && in8 % 2 === 0) hum(TUNE[bar][in8 / 2], at, BEAT * 0.95, loud.voice * 0.09);
      planned = b + 1;
    }
  }
  const wake = () => {
    ctx ??= new (window.AudioContext || window.webkitAudioContext)();
    if (!out) { out = ctx.createGain(); out.gain.value = 0.8; out.connect(ctx.destination); }
    if (ctx.state === 'suspended') ctx.resume().catch(() => {});
  };
  return {
    wake,                                                                  // a browser plays nothing before you have tapped
    get playing() { return !!timer; },
    set(guitar, voice) {                                                   // 0 to 1, how loud each is where you stand
      loud = { guitar, voice };
      const on = (guitar > 0 || voice > 0) && !document.hidden && ctx?.state === 'running';
      if (on && !timer) { plan(); timer = setInterval(plan, 120); }
      if (!on && timer) { clearInterval(timer); timer = null; }
    },
  };
}
