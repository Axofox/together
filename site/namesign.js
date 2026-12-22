// The name sign in front of every home and garden: who lives here, who planted this.
// Model: name_sign() in tools/street.py. The name is written here, on both sides, in the cream letters of the shop boards.
import * as THREE from 'three';
import { loadPiece, lampLevel } from './shops.js';

const W = 1.16, H = 0.47, Y = 0.9, OUT = 0.044;           // the planks in the model, in metres, and how far the letters stand in front of the middle
const PX = 640, PY = Math.round(PX * H / W);
const plane = new THREE.PlaneGeometry(W, H);
let font = null;

function draw(c, name, what) {
  const g = c.getContext('2d'), face = (weight, size) => `${weight} ${size}px Bitter, Georgia, serif`;
  g.clearRect(0, 0, PX, PY);
  g.textAlign = 'center'; g.textBaseline = 'middle';
  const wide = (text, size) => { g.font = face(800, size); return g.measureText(text).width; };
  const fit = (lines, size) => Math.min(size, ...lines.map(l => size * (PX - 44) / Math.max(1, wide(l, size))));
  let lines = [name], size = fit(lines, 132);
  if (size < 84 && name.includes(' ')) {                    // a long name reads better on two lines
    const cuts = [...name.matchAll(/ /g)].map(m => [name.slice(0, m.index), name.slice(m.index + 1)]);
    const two = cuts.sort((a, b) => Math.max(...a.map(s => s.length)) - Math.max(...b.map(s => s.length)))[0], s = fit(two, 80);
    if (s > size) { lines = two; size = s; }
  }
  const mid = PY * (lines.length > 1 ? 0.37 : 0.41), step = size * 0.96;
  const write = (dx, dy) => {
    g.font = face(800, size);
    lines.forEach((l, i) => g.fillText(l, PX / 2 + dx, mid + dy + (i - (lines.length - 1) / 2) * step));
    g.font = face(700, 38); g.letterSpacing = '7px';
    const y = PY * 0.86, half = g.measureText(what).width / 2 + 22;
    g.fillText(what, PX / 2 + dx + 3, y + dy);
    g.letterSpacing = '0px';
    for (const s of [-1, 1]) g.fillRect(PX / 2 + dx + (s > 0 ? half : -half - 74), y + dy - 3, 74, 5);
  };
  g.fillStyle = 'rgba(16,30,26,0.55)'; write(4, 5);         // the groove the letters are cut into
  g.fillStyle = '#f7e4b4'; write(0, 0);
}

// Returns { obj, set(name, what), update(dt), remove() }.
export async function loadNameSign(tools) {
  if (!font && ![...document.fonts].some(f => /Bitter/.test(f.family))) document.fonts.add(new FontFace('Bitter', 'url(./bitter.woff2)', { weight: '100 900' }));      // the Studio's page has no such font
  font ??= Promise.all(['800 40px Bitter', '700 40px Bitter'].map(f => document.fonts.load(f))).catch(() => {});
  const [obj] = await Promise.all([loadPiece('namesign', tools), font]);
  const c = document.createElement('canvas'); c.width = PX; c.height = PY;
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  const mat = new THREE.MeshStandardMaterial({ map: tex, emissiveMap: tex, emissive: '#ffb765', emissiveIntensity: 0, transparent: true, depthWrite: false, roughness: 0.85 });
  tools.prepare(mat);
  for (const s of [1, -1]) {
    const m = new THREE.Mesh(plane, mat);
    m.position.set(0, Y, s * OUT); m.rotation.y = s > 0 ? 0 : Math.PI; m.receiveShadow = true; m.name = 'letters';
    obj.add(m);
  }
  const gear = obj.getObjectByName('gear');
  let shown = null;
  return {
    obj,
    set(name, what) {
      if (shown === name + '\n' + what) return;
      shown = name + '\n' + what; draw(c, name, what); tex.needsUpdate = true;
    },
    get text() { return shown; },
    update(dt) { gear.rotation.z += dt * 0.35; mat.emissiveIntensity = 0.55 * lampLevel() * lampLevel(); },      // still readable at night
    remove() { obj.removeFromParent(); mat.dispose(); tex.dispose(); },
  };
}
