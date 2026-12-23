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
let glow = null;
function glowArt() {                        // wide and soft: a lamp's halo is too small to be seen around a whole villager by day
  if (glow) return glow;
  const [c, g] = canvas(128, 128), r = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  for (const [at, a] of [[0, 0.95], [0.3, 0.72], [0.55, 0.34], [0.8, 0.08], [1, 0]]) r.addColorStop(at, `rgba(255,255,255,${a})`);
  g.fillStyle = r; g.fillRect(0, 0, 128, 128);
  return (glow = texture(c));
}
let spark = null, note = null;
function sparkArt() {
  if (spark) return [spark, note];
  let [c, g] = canvas(64, 64);
  g.fillStyle = '#fff'; g.beginPath(); g.moveTo(32, 2); g.quadraticCurveTo(35, 29, 62, 32); g.quadraticCurveTo(35, 35, 32, 62); g.quadraticCurveTo(29, 35, 2, 32); g.quadraticCurveTo(29, 29, 32, 2); g.fill();
  spark = texture(c);
  [c, g] = canvas(64, 64);                  // they hum
  g.fillStyle = g.strokeStyle = '#fff'; g.lineWidth = 6; g.beginPath(); g.ellipse(22, 50, 12, 9, -0.35, 0, 7); g.fill();
  g.beginPath(); g.moveTo(32, 48); g.lineTo(32, 10); g.quadraticCurveTo(50, 14, 52, 32); g.stroke();
  note = texture(c);
  return [spark, note];
}

const DISC = new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), BITS = 6, GOLD = '#ffc94d';
const ease = (from, to, dt, k) => from + (to - from) * Math.min(1, dt * k);

export function createCravings({ scene }) {
  const kept = new Map();                   // walker -> what is drawn for them
  const sprite = (map, more = {}) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map, transparent: true, depthWrite: false, opacity: 0, ...more })); s.visible = false; scene.add(s); return s; };
  function add(w) {
    const [star, tune] = sparkArt();
    const v = { t: Math.random() * 9, up: 0, glow: 0,
      bubble: sprite(null, { depthTest: false, fog: false, toneMapped: false }), halo: sprite(glowArt(), { color: GOLD, fog: false, toneMapped: false }),
      disc: new THREE.Mesh(DISC, new THREE.MeshBasicMaterial({ map: glowArt(), color: GOLD, toneMapped: false, transparent: true, depthWrite: false, opacity: 0, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 })),
      bits: Array.from({ length: BITS }, (_, i) => sprite(i % 3 === 2 ? tune : star, { color: i % 2 ? '#fff0b8' : '#ffd25e', fog: false, toneMapped: false })) };
    v.bubble.renderOrder = 11; v.halo.renderOrder = 3; v.disc.renderOrder = 2; v.disc.visible = false; scene.add(v.disc);
    for (const b of v.bits) b.renderOrder = 4;
    kept.set(w, v);
    return v;
  }
  function drop(w) { const v = kept.get(w); for (const o of [v.bubble, v.halo, v.disc, ...v.bits]) { o.removeFromParent(); o.material.dispose(); } kept.delete(w); }
  return {
    of: (w) => kept.get(w),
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
        const lit = seen && v.glow > 0.02, breath = 1 + 0.07 * Math.sin(v.t * 2.4), night = lampLevel();
        v.halo.visible = v.disc.visible = lit;
        v.halo.material.opacity = v.glow * (0.95 - 0.25 * night); v.halo.scale.set(3.3 * breath, 3.9 * breath, 1); v.halo.position.set(at.x, at.y + 0.95, at.z);
        v.disc.material.opacity = v.glow * (0.8 - 0.1 * night); v.disc.scale.setScalar(3.6 * breath); v.disc.position.set(at.x, at.y + 0.06, at.z);
        v.bits.forEach((b, i) => {                                          // sparks and notes rise in a slow spiral
          const k = (v.t * 0.32 + i / BITS) % 1, a = i * 2.4 + k * 2.2, r = 0.5 + 0.18 * k, size = (i % 3 === 2 ? 0.24 : 0.2) * (0.6 + 0.4 * Math.sin(k * Math.PI));
          b.visible = lit;
          b.position.set(at.x + Math.cos(a) * r, at.y + 0.3 + 1.9 * k, at.z + Math.sin(a) * r);
          b.scale.setScalar(size); b.material.opacity = v.glow * Math.sin(k * Math.PI);
        });
        if (!w.craves && !w.happy && v.up < 0.02 && v.glow < 0.02) drop(w);
      }
    },
  };
}
