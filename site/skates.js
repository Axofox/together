// The five pairs of ice skates from the tailor (RULES.skates in site/net.js), from soup spoons to a steam engine for each foot. They all skate alike.
// Same foot for every villager (site/islanders.json): x is to the side, y up, z forward, in metres from the hip. One mesh per skate, coloured by its corners.
import * as THREE from 'three';
import { ownBoots } from './islanders.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

export const BLADE = 0.075;                                 // so much taller you are on them
const SOLE = -0.4175, ICE = SOLE - BLADE, V = (...p) => new THREE.Vector3(...p);
const C = { steel: '#dfe8ee', brass: '#c9964a', gold: '#f0b63c', copper: '#c8743f', wood: '#8a5a35', string: '#c8402f', white: '#fbf7ee', beak: '#f08a2c', dark: '#2b2420', ruby: '#d6244a', fish: '#5f93ad', belly: '#e6eef0', fin: '#3f7089', velvet: '#7a2450' };

const paint = (geo, color, low = null) => {                 // low: the colour of what looks down
  const g = geo.index ? geo.toNonIndexed() : geo, n = g.attributes.normal, a = new THREE.Color(color), b = new THREE.Color(low ?? color), out = new Float32Array(n.count * 3);
  g.deleteAttribute('uv');
  for (let i = 0; i < n.count; i++) (n.getY(i) < -0.15 ? b : a).toArray(out, i * 3);
  return g.setAttribute('color', new THREE.BufferAttribute(out, 3));
};
const box = (w, h, d, x, y, z, color, tilt = 0) => paint(new THREE.BoxGeometry(w, h, d).rotateX(tilt).translate(x, y, z), color);
const ball = (rx, ry, rz, x, y, z, color, { low, tilt = 0, lean = 0 } = {}) => paint(new THREE.SphereGeometry(1, 12, 8).scale(rx, ry, rz).rotateX(tilt).rotateZ(lean).translate(x, y, z), color, low);
const pipe = (points, r, color, round = 6) => paint(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(points.map(p => V(...p))), points.length * 4, r, round), color);
const drum = (r1, r2, h, x, y, z, color) => paint(new THREE.CylinderGeometry(r1, r2, h, 12).translate(x, y, z), color);
const side = (draw, thick, x, color) => {                   // a flat piece seen from the side, drawn in z and y
  const s = new THREE.Shape(); draw(s);
  return paint(new THREE.ExtrudeGeometry(s, { depth: thick, bevelEnabled: false, curveSegments: 6 }).translate(0, 0, -thick / 2).rotateY(-Math.PI / 2).translate(x, 0, 0), color);
};
// the boot: 0.23 wide, from 0.127 behind to 0.204 in front, the toe 0.2 high; one strap goes round the toe and one round the ankle
const straps = (color) => [box(0.238, 0.21, 0.026, 0, SOLE + 0.102, 0.155, color), box(0.236, 0.026, 0.25, 0, SOLE + 0.225, 0, color)];
const cog = () => {
  const s = new THREE.Shape(), n = 8;
  for (let i = 0; i < n * 4; i++) { const a = (i - 0.5) / (n * 4) * Math.PI * 2, r = i % 4 < 2 ? 0.088 : 0.066; s[i ? 'lineTo' : 'moveTo'](Math.cos(a) * r, Math.sin(a) * r); }
  const hole = new THREE.Path(); hole.absarc(0, 0, 0.034, 0, Math.PI * 2); s.holes.push(hole);
  return paint(new THREE.ExtrudeGeometry(s, { depth: 0.022, bevelEnabled: false, curveSegments: 8 }).rotateY(Math.PI / 2), C.brass);
};

const MODELS = {
  spoons: () => [
    ball(0.088, 0.026, 0.125, 0, ICE + 0.058, 0.2, C.steel, { tilt: -0.42 }), ball(0.066, 0.012, 0.098, 0, ICE + 0.079, 0.193, '#a9b8c2', { tilt: -0.42 }),
    pipe([[0, ICE + 0.03, 0.1], [0, ICE + 0.012, 0], [0, ICE + 0.012, -0.14], [0, ICE + 0.05, -0.25], [0, ICE + 0.12, -0.33]], 0.014, C.steel), ball(0.034, 0.012, 0.05, 0, ICE + 0.13, -0.345, C.steel, { tilt: 0.75 }),
    box(0.17, 0.044, 0.25, 0, SOLE - 0.022, 0.0, C.wood), ...straps(C.string),
    ...[-1, 1].map(k => pipe([[k * 0.01, SOLE + 0.21, 0.16], [k * 0.075, SOLE + 0.275, 0.18], [k * 0.095, SOLE + 0.215, 0.185], [0, SOLE + 0.21, 0.165]], 0.014, C.string)),
  ],
  trout: () => [
    ball(0.085, 0.052, 0.3, 0, ICE + 0.052, 0.04, C.fish, { low: C.belly }), ball(0.07, 0.062, 0.09, 0, ICE + 0.066, 0.27, C.fish, { low: C.belly }),
    side(s => { s.moveTo(-0.22, ICE + 0.05); s.lineTo(-0.40, ICE + 0.17); s.quadraticCurveTo(-0.345, ICE + 0.07, -0.385, ICE + 0.005); s.lineTo(-0.22, ICE + 0.035); }, 0.022, 0, C.fin),
    ...[-1, 1].flatMap(k => [ball(0.02, 0.026, 0.026, k * 0.056, ICE + 0.09, 0.29, C.white), ball(0.012, 0.014, 0.014, k * 0.072, ICE + 0.092, 0.297, C.dark), ball(0.05, 0.008, 0.032, k * 0.1, ICE + 0.045, 0.13, C.fin, { lean: k * -0.4 }), ball(0.02, 0.012, 0.03, k * 0.03, ICE + 0.048, 0.35, '#d98d86')]),
    ...straps(C.belly),
  ],
  runners: () => [
    side(s => { const B = ICE; s.moveTo(-0.16, B + 0.012); s.lineTo(-0.13, B); s.lineTo(0.18, B); s.quadraticCurveTo(0.33, B + 0.004, 0.325, B + 0.11); s.quadraticCurveTo(0.31, B + 0.185, 0.24, B + 0.165); s.quadraticCurveTo(0.29, B + 0.14, 0.285, B + 0.1); s.quadraticCurveTo(0.27, B + 0.032, 0.17, B + 0.03); s.lineTo(-0.16, B + 0.03); }, 0.026, 0, C.steel),
    box(0.05, 0.06, 0.05, 0, ICE + 0.05, -0.07, C.brass), box(0.05, 0.06, 0.05, 0, ICE + 0.05, 0.13, C.brass), box(0.2, 0.02, 0.32, 0, SOLE - 0.008, 0.035, C.brass), box(0.24, 0.05, 0.03, 0, SOLE + 0.02, -0.12, C.brass), ...straps('#5b3522').slice(0, 1),
    ball(0.03, 0.03, 0.03, 0, ICE + 0.165, 0.24, C.brass),
  ],
  swans: (out) => [
    ball(0.128, 0.06, 0.26, 0, ICE + 0.066, 0.02, C.white), box(0.022, 0.03, 0.36, 0, ICE + 0.015, 0.02, C.gold),
    pipe([[0, ICE + 0.07, 0.2], [0, ICE + 0.12, 0.29], [0, ICE + 0.2, 0.3], [0, ICE + 0.27, 0.262], [0, ICE + 0.325, 0.285], [0, ICE + 0.31, 0.325]], 0.028, C.white, 8), ball(0.04, 0.036, 0.05, 0, ICE + 0.312, 0.325, C.white),
    paint(new THREE.ConeGeometry(0.022, 0.075, 8).rotateX(Math.PI / 2 + 0.25).translate(0, ICE + 0.297, 0.4), C.beak), ...[-1, 1].map(k => ball(0.009, 0.012, 0.012, k * 0.034, ICE + 0.322, 0.345, C.dark)),
    ...[0, 1, 2].map(i => ball(0.02, 0.038, 0.13 - i * 0.02, out * (0.128 + i * 0.012), ICE + 0.115 + i * 0.05, -0.06 - i * 0.035, i ? '#efe9dc' : C.white, { tilt: 0.45 + i * 0.12 })),
    ball(0.06, 0.02, 0.09, 0, ICE + 0.115, -0.24, C.white, { tilt: 0.7 }), box(0.238, 0.03, 0.252, 0, SOLE + 0.225, 0, C.gold),
  ],
  royals: (out) => [
    side(s => { const B = ICE; s.moveTo(-0.24, B + 0.02); s.quadraticCurveTo(-0.2, B, -0.16, B); s.lineTo(0.18, B); s.quadraticCurveTo(0.36, B, 0.36, B + 0.14); s.quadraticCurveTo(0.35, B + 0.24, 0.26, B + 0.235); s.quadraticCurveTo(0.31, B + 0.19, 0.305, B + 0.13); s.quadraticCurveTo(0.29, B + 0.04, 0.17, B + 0.034); s.lineTo(-0.24, B + 0.04); }, 0.034, 0, C.gold),
    box(0.06, 0.05, 0.06, 0, ICE + 0.05, 0.12, C.gold), box(0.22, 0.022, 0.42, 0, SOLE - 0.008, -0.02, C.gold), paint(new THREE.IcosahedronGeometry(0.042, 0).translate(0, ICE + 0.235, 0.255), C.ruby),
    drum(0.058, 0.058, 0.13, 0, SOLE + 0.075, -0.195, C.copper), drum(0.063, 0.063, 0.018, 0, SOLE + 0.03, -0.195, C.gold), drum(0.063, 0.063, 0.018, 0, SOLE + 0.115, -0.195, C.gold), ball(0.056, 0.03, 0.056, 0, SOLE + 0.14, -0.195, C.copper),
    drum(0.018, 0.018, 0.12, 0, SOLE + 0.21, -0.205, C.dark), drum(0.036, 0.022, 0.034, 0, SOLE + 0.28, -0.205, C.gold),
    drum(0.062, 0.054, 0.036, 0, SOLE + 0.2, 0.17, C.gold), ...[0, 1, 2, 3, 4].map(i => { const a = i / 5 * Math.PI * 2 + 0.3; return paint(new THREE.ConeGeometry(0.021, 0.055, 4).translate(Math.sin(a) * 0.05, SOLE + 0.242, 0.17 + Math.cos(a) * 0.05), C.gold); }),
    box(0.24, 0.05, 0.254, 0, SOLE + 0.255, 0, C.velvet), box(0.244, 0.016, 0.258, 0, SOLE + 0.225, 0, C.gold), drum(0.018, 0.018, 0.02, 0, 0, 0, C.ruby).rotateZ(Math.PI / 2).translate(out * 0.134, SOLE + 0.075, -0.03),
  ],
};

let shared = null;
const made = {};
export function skate(kind, out = 1) {                      // out: which side looks away from the other foot
  if (!shared) { shared = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.42, metalness: 0.12 }); shared.defines.NO_SNOW = ''; }
  const geo = made[kind + out] ??= mergeGeometries(MODELS[kind](out).map(g => (g.index ? g.toNonIndexed() : g)));
  const g = new THREE.Mesh(geo, shared); g.name = 'skate'; g.castShadow = true;
  if (kind === 'royals') { const c = new THREE.Mesh(made.cog ??= cog(), shared); c.name = 'cog'; c.position.set(out * 0.128 - 0.011, SOLE + 0.075, -0.03); c.castShadow = true; g.add(c); }
  return g;
}
// On the legs, so they swing with them; a new look brings new legs. kind: which pair, null takes them off.
export function wearSkates(w, kind) {
  if (kind && (w.skates?.leg !== w.parts.leg_L || w.skates.kind !== kind)) {
    for (const s of w.skates?.pair ?? []) s.removeFromParent();
    w.skates = { leg: w.parts.leg_L, kind, pair: ['leg_L', 'leg_R'].map(n => { const s = skate(kind, Math.sign(w.parts[n]?.position.x) || 1); w.parts[n]?.add(s); return s; }) };
  }
  for (const s of w.skates?.pair ?? []) s.visible = !!kind;
  ownBoots([w.parts.leg_L, w.parts.leg_R], !!kind);                      // the straps go round your own boots, shoes from the tailor wait
}
export function turnCogs(w, dt) { for (const s of w.skates?.pair ?? []) for (const c of s.children) c.rotation.x += dt * (0.6 + 2.2 * Math.hypot(...(w.v ?? [0, 0]))); }
