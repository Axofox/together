// The scarf two friends share (hearts, RULES.hearts in site/net.js): two soft wraps round the neck, a knot and two ends with a fringe.
// It is laid round each villager's own collar and chest, so one pattern fits all sixteen. For show only.
import * as THREE from 'three';

// main colour and the colour of the stripes, a pair of friends always gets the same (scarfOf in site/net.js)
const WOOL = [['#c8443a', '#f4e3c3'], ['#2c8a86', '#f4e3c3'], ['#e2a02c', '#7a3f24'], ['#80498f', '#f0c4cf'], ['#5a83bd', '#f4e3c3'], ['#6f8f30', '#f2d27a'], ['#dc7391', '#fff0e2'], ['#3f4a63', '#e58b4a']], GOLD = '#ffcf4a';
const MAT = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.95, side: THREE.DoubleSide });
MAT.defines.NO_SNOW = '';
const AROUND = 40, ROUND = 10, NECK = 0.795, TAIL = 0.34;
const made = new Map();

// how far a villager's body reaches at height y towards angle a (0: front), in the body's own metres
function reach(points, y, a, band, low, high) {
  let r = low;
  const sx = Math.sin(a), sz = Math.cos(a);
  for (let i = 0; i < points.count; i++) {
    if (Math.abs(points.getY(i) - y) > band) continue;
    const x = points.getX(i), z = points.getZ(i), out = x * sx + z * sz;
    if (out > r && Math.abs(x * sz - z * sx) < 0.07) r = out;
  }
  return Math.min(r, high);
}
function weave(body, [main, stripe], gold) {
  const at = body.geometry.attributes.position, lift = body.position.y, pos = [], col = [], idx = [], A = new THREE.Color(main), B = new THREE.Color(stripe), G = new THREE.Color(GOLD), c = new THREE.Color();
  const paint = (u, light) => { const k = ((u % 1) + 1) % 1, s = k < 0.26; c.copy(s ? (gold ? G : B) : A).multiplyScalar(light); if (gold && k > 0.34 && k < 0.42) c.copy(B).multiplyScalar(light); col.push(c.r, c.g, c.b); };
  const grid = (n, m, closed, point) => {
    const from = pos.length / 3;
    for (let i = 0; i <= n; i++) for (let j = 0; j <= m; j++) point(i, j);
    for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) { const a = from + i * (m + 1) + j, b = a + m + 1; idx.push(a, b, a + 1, b, b + 1, a + 1); }
  };
  // two wraps, the upper one a little tighter
  for (const [y, low, thick, turn] of [[NECK - 0.045, 0.225, 0.062, 0], [NECK + 0.035, 0.2, 0.056, 0.45]]) {
    const raw = Array.from({ length: AROUND }, (_, i) => reach(at, y - lift, i / AROUND * Math.PI * 2, 0.05, low, low + 0.14));
    const r = raw.map((_, i) => { let s = 0; for (let k = -3; k <= 3; k++) s += raw[(i + k + AROUND) % AROUND]; return s / 7; });
    grid(AROUND, ROUND, true, (i, j) => {
      const a = i / AROUND * Math.PI * 2, b = j / ROUND * Math.PI * 2, rib = 1 + 0.09 * Math.cos(b * 5) , t = thick * rib, R = r[i % AROUND] + thick * 0.35 + Math.cos(b) * t * 0.85;
      pos.push(Math.sin(a) * R, y - lift + Math.sin(b) * t + 0.012 * Math.sin(a * 2 + turn * 5), Math.cos(a) * R);
      paint(i / AROUND * 6 + turn, 0.72 + 0.28 * (0.5 + 0.5 * Math.sin(b + 0.4)));
    });
  }
  // the ends hang from the knot over the chest, one longer than the other
  const front = (x, y) => { let z = 0.12; for (let i = 0; i < at.count; i++) if (Math.abs(at.getX(i) - x) < 0.07 && Math.abs(at.getY(i) - y) < 0.05) z = Math.max(z, at.getZ(i)); return z; };
  const ka = 0.42, kr = reach(at, NECK - 0.05 - lift, ka, 0.05, 0.225, 0.365) + 0.055, kx = Math.sin(ka) * kr, kz = Math.cos(ka) * kr, ky = NECK - 0.075 - lift;
  grid(10, 8, true, (i, j) => { const a = i / 10 * Math.PI * 2, b = j / 8 * Math.PI; pos.push(kx + 0.062 * Math.cos(a) * Math.sin(b), ky + 0.062 * Math.cos(b), kz + 0.05 * Math.sin(a) * Math.sin(b)); paint(0.6, 0.78 + 0.22 * Math.cos(b)); });
  for (const [side, long] of [[-1, TAIL], [1, TAIL * 0.74]]) {
    const N = 9, W = 0.052, path = [];
    let z = kz;
    for (let i = 0; i <= N; i++) { const u = i / N, x = kx + side * (0.012 + 0.05 * u), y = ky - 0.02 - u * long; z = Math.min(kz + 0.012, Math.max(z - 0.02, front(x, y) + 0.028)); path.push([x, y, z]); }
    grid(N, 7, true, (i, j) => {
      const [x, y, zz] = path[i], b = j / 7 * Math.PI * 2, w = W * (0.72 + 0.28 * Math.min(1, i / 3));
      pos.push(x + Math.cos(b) * w, y, zz + Math.sin(b) * 0.02); paint(i / N * 2.6 + 0.5, 0.78 + 0.22 * (0.5 + 0.5 * Math.sin(b)));
    });
    for (let k = 0; k < 5; k++) {                                          // the fringe
      const [x, y, zz] = path[N], fx = x + (k - 2) * W * 0.42, n = pos.length / 3;
      for (const [dx, dy, dz] of [[-0.009, 0, 0.012], [0.009, 0, 0.012], [0.007, -0.045, 0.006], [-0.007, -0.045, 0.006], [0, 0, -0.012], [0, -0.045, -0.006]]) { pos.push(fx + dx, y + 0.004 + dy, zz + dz); paint(k % 2 ? 0.1 : 0.6, 0.9); }
      idx.push(n, n + 2, n + 1, n, n + 3, n + 2, n + 1, n + 2, n + 5, n + 1, n + 5, n + 4, n, n + 5, n + 3, n, n + 4, n + 5);
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); geo.setIndex(idx); geo.computeVertexNormals();
  return geo;
}
// scarf: [colour, gold] as it comes from the network, or null: none. villager: what villager() in site/islanders.js made
export function wearScarf(villager, scarf) {
  const body = villager.getObjectByName('body'), old = villager.getObjectByName('scarf');
  old?.removeFromParent();
  if (!body || !isScarf(scarf)) return;
  const key = `${villager.userData.who}:${scarf[0]}:${scarf[1]}`;
  if (!made.has(key)) made.set(key, weave(body, WOOL[scarf[0]], !!scarf[1]));
  const m = new THREE.Mesh(made.get(key), MAT);
  m.name = 'scarf'; m.castShadow = m.receiveShadow = true;
  body.add(m);
}
export const isScarf = (s) => Array.isArray(s) && Number.isInteger(s[0]) && s[0] >= 0 && s[0] < WOOL.length;
export const scarfColour = (s) => WOOL[s[0]][0];
