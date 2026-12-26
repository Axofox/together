// The bonfire: the fire, the things in your hands and the song.
// Where it stands: site/bonfireplan.js, models: tools/bonfire.py. Play: the Bonfire part of site/main.js. Nothing is saved and it costs nothing.
import * as THREE from 'three';
import { BONFIRE, FIRE } from './bonfireplan.js';
import { loadShop } from './shops.js';

const flameMat = (color) => { const m = new THREE.MeshBasicMaterial({ color }); m.defines = { NO_SNOW: '' }; return m; };
const FLAME = new THREE.ConeGeometry(1, 2, 6).translate(0, 1, 0);

// ---- the fire: the model, its tongues of flame, the toad's bellows, and one real light so the seats aren't dark at night
export async function loadBonfire(tools) {
  const shop = await loadShop(BONFIRE.model, { ...tools, light: false }), root = shop.obj;
  root.position.set(BONFIRE.x, BONFIRE.level, -BONFIRE.y); root.rotation.y = BONFIRE.yaw;
  root.userData.what = 'bonfire';
  const node = (n) => root.getObjectByName(n), flames = ['flames', 'flames_b', 'flames_c'].map(node), throat = node('throat'), sways = ['sway', 'sway_b'].map(node);
  const light = new THREE.PointLight('#ff9a48', 0, 12, 1.5);
  light.position.set(0, FIRE.up, 0); root.add(light);
  return {
    obj: root,
    update(dt, t, lamps) {                                               // lamps: 0 by day, 1 at night
      shop.update(dt);
      const puff = Math.sin(t * 2.1);                                    // the toad breathes, the flames rise just after
      if (throat) throat.scale.setScalar(1.01 + 0.11 * puff);
      flames.forEach((f, i) => { if (f) f.scale.y = 1 + 0.09 * Math.sin(t * (6.3 + i * 1.9) + i * 2) + 0.06 * Math.sin(t * 2.1 - 0.7); });
      sways.forEach((o, i) => { if (o) o.rotation.z = Math.sin(t * 1.4 + i * 2) * 0.06; });
      light.intensity = (5 + 17 * lamps) * (1 + 0.08 * Math.sin(t * 9) + 0.05 * Math.sin(t * 14.7 + 2));
    },
  };
}

// ---- the things in your hands. They hang on the villager, so they turn with it.
// Loaded once with the fire, then every villager gets their own.
const HELD = { stick: null, guitar: null };
export async function loadHeld(tools) {
  for (const k of Object.keys(HELD)) HELD[k] = (await loadShop('bonfire_' + k, { ...tools, prepare: () => {}, light: false })).obj;   // never see-through: they are in your hands
}
const MARSHMALLOWS = ['raw', 'golden', 'burnt'];
function makeHeld(kind) {
  const g = HELD[kind].clone();
  if (kind === 'stick') {
    const flame = new THREE.Mesh(FLAME, flameMat('#ff9a2a'));
    const tip = new THREE.Box3().setFromObject(g.getObjectByName('raw')).getCenter(new THREE.Vector3());
    flame.scale.set(0.07, 0.13, 0.07); flame.position.copy(tip).y += 0.04; flame.visible = false; g.add(flame);
    g.userData = { flame, tip };
  } else { g.position.set(0, 0.62, 0.3); g.rotation.z = 0.45; }          // across the body, the neck up to your left
  return g;
}
export function holdProp(w, kind) {                 // kind: 'stick', 'guitar' or null
  w.fireProps ??= {};
  for (const [k, o] of Object.entries(w.fireProps)) o.visible = k === kind && o.parent === w.obj;
  if (!kind || !HELD[kind]) return null;
  let o = w.fireProps[kind];
  if (!o || o.parent !== w.obj) { o?.removeFromParent(); o = w.fireProps[kind] = makeHeld(kind); w.obj.add(o); }     // a new look is a new villager
  o.visible = true;
  return o;
}

// ---- the marshmallow: how done it is after so many seconds over the fire
export const ROAST = [
  { until: 4, says: 'Still cold in the middle. Hold it a little longer next time.' },
  { until: 8, says: 'Warm and soft. Nice!' },
  { until: 13, says: 'Golden and gooey. Perfect!' },
  { until: 17, says: 'Crispy outside, runny inside. Mmh!' },
  { until: Infinity, says: 'Burnt black. Some like it just like that!' },
];
export const BURNS = ROAST.at(-2).until;            // from here it is on fire
export const roastOf = (seconds) => ROAST.find((r) => seconds < r.until);
export function roastLook(stick, seconds) {
  const shown = seconds < 8 ? 'raw' : seconds < BURNS ? 'golden' : 'burnt', { flame } = stick.userData;
  for (const n of MARSHMALLOWS) { const o = stick.getObjectByName(n); if (o) o.visible = n === shown; }
  flame.visible = seconds >= BURNS && seconds < BURNS + 6;
  flame.scale.y = 0.11 + 0.04 * Math.sin(seconds * 23);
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
