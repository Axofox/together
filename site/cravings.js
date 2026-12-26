// What a villager fancies, in a thought bubble over the head, and the hearts once they got it. Everyone sees both.
// Rules and times: RULES.craving in site/net.js. People are Walkers: `craves` (a key of WISHES or null) and `happy`, set by site/main.js.
import * as THREE from 'three';

export const WISHES = { cider: 'a cold cider', kettle: 'a hot kettle brew', soup: 'a bowl of garden soup', omelette: 'a fresh omelette', beer: 'a cold beer', vodka: 'a small vodka', tequila: 'a tequila with lime', palinca: 'a glass of pălincă', company: 'somebody to eat with' };
export const SHORT = { cider: 'cider', kettle: 'hot brew', soup: 'soup', omelette: 'an omelette', beer: 'beer', vodka: 'vodka', tequila: 'tequila', palinca: 'pălincă' };        // for the pill

// ---- pictures, drawn once: ink outline, flat warm colours, 200 x 200 with the middle at 0, 0
const INK = '#2e4a63';
function shape(g, fill, path, width = 7) { g.beginPath(); path(g); if (fill) { g.fillStyle = fill; g.fill(); } g.lineWidth = width; g.strokeStyle = INK; g.stroke(); }
const shine = (g, x, y, h) => { g.fillStyle = 'rgba(255,255,255,0.6)'; g.beginPath(); g.roundRect(x, y, 10, h, 5); g.fill(); };
function shot(g, drink) {                    // a small glass with a thick bottom
  shape(g, '#e6f1f2', () => { g.moveTo(-46, -52); g.lineTo(-34, 66); g.lineTo(34, 66); g.lineTo(46, -52); g.closePath(); });
  g.fillStyle = drink; g.beginPath(); g.moveTo(-39, -26); g.lineTo(-31, 46); g.lineTo(31, 46); g.lineTo(39, -26); g.closePath(); g.fill();
  shine(g, -26, -14, 46);
}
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
  beer(g) {                                 // taller than the cider, with a wooden foot and foam running over
    shape(g, null, () => g.ellipse(50, 8, 26, 32, 0, -1.5, 1.6), 12);
    shape(g, '#f0b93a', () => g.roundRect(-46, -44, 92, 100, 8));
    shape(g, '#b9793a', () => g.roundRect(-54, 48, 108, 22, 8));
    for (const x of [-16, 14]) { g.lineWidth = 5; g.strokeStyle = '#c98a22'; g.beginPath(); g.moveTo(x, -10); g.lineTo(x, 38); g.stroke(); }
    shine(g, -36, -8, 42);
    shape(g, '#fffaf0', () => { g.moveTo(-52, -36); g.bezierCurveTo(-76, -64, -46, -88, -26, -72); g.bezierCurveTo(-14, -96, 20, -94, 26, -72); g.bezierCurveTo(52, -86, 74, -58, 52, -36); g.bezierCurveTo(44, -28, 40, 0, 28, -4); g.bezierCurveTo(16, -8, 24, -30, 8, -32); g.closePath(); });
  },
  vodka(g) {                                // clear and ice cold
    shot(g, '#b9deec');
    for (const [x, y, a] of [[-6, -8, 0.3], [14, 14, -0.25]]) { g.save(); g.translate(x, y); g.rotate(a); shape(g, '#f4fbfd', () => g.roundRect(-13, -13, 26, 26, 5), 4); g.restore(); }
  },
  tequila(g) {
    shot(g, '#eeb83c');
    shape(g, '#5f9a3a', () => g.arc(46, -50, 30, 0, 7));
    g.fillStyle = '#d9ec9c'; g.beginPath(); g.arc(46, -50, 21, 0, 7); g.fill();
    g.lineWidth = 4; g.strokeStyle = '#5f9a3a'; for (let i = 0; i < 3; i++) { const a = i * Math.PI / 3; g.beginPath(); g.moveTo(46 - 20 * Math.cos(a), -50 - 20 * Math.sin(a)); g.lineTo(46 + 20 * Math.cos(a), -50 + 20 * Math.sin(a)); g.stroke(); }
  },
  palinca(g) {                              // a round flask with a red ribbon, and the plum it is made from
    shape(g, '#d58a3a', () => { g.moveTo(-30, -72); g.lineTo(-24, -30); g.bezierCurveTo(-74, -6, -68, 68, -36, 68); g.lineTo(20, 68); g.bezierCurveTo(52, 68, 58, -6, 8, -30); g.lineTo(14, -72); g.closePath(); });
    shape(g, '#e6f1f2', () => g.roundRect(-38, -82, 60, 16, 7));
    shape(g, '#b8323c', () => g.roundRect(-30, -40, 44, 13, 5), 5);
    shine(g, -46, 4, 38);
    shape(g, '#6b4a86', () => g.ellipse(52, 46, 25, 29, 0.25, 0, 7));
    shape(g, '#7fa548', () => { g.moveTo(56, 16); g.quadraticCurveTo(66, -10, 90, -4); g.quadraticCurveTo(82, 18, 56, 16); g.closePath(); }, 5);
    g.fillStyle = '#a98bc0'; g.beginPath(); g.ellipse(43, 38, 5, 9, 0.4, 0, 7); g.fill();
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
let heart = null;
function heartArt() {
  if (heart) return heart;
  const [c, g] = canvas(128, 128);
  g.lineJoin = 'round'; g.translate(64, 66);
  shape(g, '#d9574a', () => { g.moveTo(0, 46); g.bezierCurveTo(-74, -2, -44, -54, 0, -22); g.bezierCurveTo(44, -54, 74, -2, 0, 46); g.closePath(); }, 8);
  g.fillStyle = '#f3a08f'; g.beginPath(); g.ellipse(-24, -16, 8, 12, 0.6, 0, 7); g.fill();
  return (heart = texture(c));
}

const ease = (from, to, dt, k) => from + (to - from) * Math.min(1, dt * k);
function hearts(w, scene) {                 // how happiness looks (Tina, 2026-12-23: no sparkles, no glow): now and then a heart floats up
  const all = [0, 1].map(() => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: heartArt(), transparent: true, depthWrite: false, fog: false, toneMapped: false })); s.renderOrder = 4; scene.add(s); return s; });
  return {
    update(happy, dt, seen, t) {
      const at = w.obj.position;
      all.forEach((s, i) => {
        const k = (t / 3.2 + i / 2) % 1, side = i ? 1 : -1;
        s.visible = seen; s.material.opacity = happy * Math.min(1, k * 6, (1 - k) * 3);
const size = 0.34 * (0.6 + 0.4 * Math.min(1, k * 4));
        s.position.set(at.x, at.y + 1.0 + 1.1 * k, at.z); s.scale.setScalar(size);
        s.center.set(0.5 - (side * 0.72 + 0.08 * Math.sin(k * 6 + i)) / size, 0.5);          // left and right of the head on the screen, wherever the camera is
      });
    },
    remove() { for (const s of all) { s.removeFromParent(); s.material.dispose(); } },
  };
}

export function createCravings({ scene }) {
  const kept = new Map();                   // walker -> what is drawn for them
  function add(w) {
    const v = { t: Math.random() * 9, up: 0, happy: 0, bubble: new THREE.Sprite(new THREE.SpriteMaterial({ transparent: true, depthWrite: false, depthTest: false, opacity: 0, fog: false, toneMapped: false })) };
    v.bubble.renderOrder = 11; v.bubble.visible = false; scene.add(v.bubble);
    kept.set(w, v);
    return v;
  }
  function drop(w) { const v = kept.get(w); v.bubble.removeFromParent(); v.bubble.material.dispose(); v.joy?.remove(); kept.delete(w); }
  return {
    of: (w) => kept.get(w),
    update(people, dt) {
      for (const w of kept.keys()) if (!people.includes(w)) drop(w);
      for (const w of people) {
        const happy = w.happy || w.loved > performance.now();      // loved: just kissed at the farmers market
        if (!w.craves && !happy && !kept.has(w)) continue;
        const v = kept.get(w) ?? add(w), at = w.obj.position, seen = w.obj.visible && w.obj.parent === scene;
        v.t += dt;
        v.up = ease(v.up, w.craves && !w.bubble ? 1 : 0, dt, 7);         // makes room while they speak
        v.happy = ease(v.happy, happy ? 1 : 0, dt, 2.2);
        if (w.craves && v.what !== w.craves) { v.what = w.craves; v.bubble.material.map = bubbleArt(w.craves); v.bubble.material.needsUpdate = true; }
        v.bubble.visible = seen && v.up > 0.02;
        v.bubble.material.opacity = v.up;
        v.bubble.scale.set(1.15 * (0.7 + 0.3 * v.up), 1.29 * (0.7 + 0.3 * v.up), 1);
        v.bubble.position.set(at.x, at.y + (w.obj.userData.hat ? 3.43 : 2.98) + 0.05 * Math.sin(v.t * 1.8), at.z);
        if (v.joy && v.happy < 0.02) { v.joy.remove(); v.joy = null; }
        if (!v.joy && v.happy >= 0.02) v.joy = hearts(w, scene);
        v.joy?.update(v.happy, dt, seen, v.t);
        if (!w.craves && !happy && v.up < 0.02 && v.happy < 0.02) drop(w);
      }
    },
  };
}
