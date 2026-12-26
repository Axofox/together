// Footprints: everybody leaves a trail where the ground is soft (snow, sand, dirt roads), and every pair of shoes from the tailor has a sole of its own.
// The soles are drawn here, on one sheet. One draw call for all prints of all walkers, and only while there are any.
// Nothing is saved or sent: every screen works it out from who walks where and in which shoes.
import * as THREE from 'three';

// What each kind of ground does to a print: its shade, and how many seconds it stays.
export const SOFT = {
  snow: { tint: '#a0b1d4', stay: 70 },
  sand: { tint: '#bd9468', stay: 60 },
  wet: { tint: '#bd9468', stay: 14 },                       // close to the water: the next wave takes it
  road: { tint: '#ab7e52', stay: 40 },
};
const TILE = 128, WIDE = 0.6;                               // one sole on the sheet: pixels, and metres on the ground
const STEP = 0.62, SIDE = 0.13;                             // metres between two prints, and from the middle of the trail to a foot

// ---- the soles: always the left foot, seen from above, toes up, the inner side on the right. 2 pixels are about a centimetre.
const deep = 'rgba(255,255,255,1)', flat = 'rgba(255,255,255,.55)';
const DRAW = {
  boots(p) { sole(p, [-38, -28, -18, -8]); block(p, -15, 22, 28, 19, 6); },
  clogs(p) {                                                // carved from one piece: a pointed toe with a tulip, and a heel
    p.fillStyle = deep;
    p.beginPath(); p.moveTo(8, -52); p.bezierCurveTo(12, -38, 26, -34, 25, -14); p.quadraticCurveTo(24, 6, 16, 9); p.lineTo(-17, 9); p.bezierCurveTo(-29, -4, -27, -34, 8, -52); p.fill();
    block(p, -18, 21, 36, 24, 8);
    hole(p, () => {
      p.beginPath(); p.moveTo(-10, -24); p.lineTo(-5, -17); p.lineTo(0, -26); p.lineTo(5, -17); p.lineTo(10, -24); p.quadraticCurveTo(12, -8, 0, -8); p.quadraticCurveTo(-12, -8, -10, -24); p.fill();
      p.fillRect(-1.5, -9, 3, 13);
    });
  },
  bunnies(p) {                                              // a rabbit's head with two long ears
    p.fillStyle = deep;
    for (const s of [-1, 1]) oval(p, s * 11, -28, 8, 25, s * 0.16);
    p.beginPath(); p.ellipse(0, 18, 25, 26, 0, 0, 7); p.fill();
    hole(p, () => { for (const s of [-1, 1]) { oval(p, s * 11, -28, 3, 15, s * 0.16); oval(p, s * 10, 11, 3.6, 4.6); } oval(p, 0, 21, 4, 3); p.lineWidth = 2.4; for (const s of [-1, 1]) { p.beginPath(); p.arc(s * 5, 24, 5, 0, Math.PI); p.stroke(); } });
  },
  ducks(p) {                                                // three toes with webs between them
    const toes = [[-34, -26], [2, -48], [34, -24]];
    p.fillStyle = flat;
    p.beginPath(); p.moveTo(-5, 34); p.lineTo(...toes[0]); p.quadraticCurveTo(-13, -24, ...toes[1]); p.quadraticCurveTo(16, -22, ...toes[2]); p.lineTo(5, 34); p.fill();
    p.lineWidth = 8; for (const [x, y] of toes) line(p, 0, 32, x, y);
    p.fillStyle = deep; oval(p, 0, 38, 7, 12); for (const [x, y] of toes) oval(p, x * 1.05, y * 1.05, 6, 7);
  },
  frogs(p) {                                                // long thin toes with round pads
    p.fillStyle = deep; p.lineWidth = 6;
    for (const [x, y] of [[-33, -8], [-20, -38], [6, -48], [31, -28]]) { line(p, 0, 16, x, y); oval(p, x, y, 9, 9); }
    oval(p, 0, 22, 15, 20); line(p, 0, 34, -20, 48); oval(p, -21, 48, 7, 7);
  },
  wings(p) {                                                // a light sole and a wing at the outer side
    p.save(); p.translate(10, 0); p.scale(0.82, 1); sole(p, [-37, -29, -21, -13], 3.5); block(p, -13, 24, 26, 16, 7); p.restore();
    p.fillStyle = deep;
    for (const [x, y, l, a] of [[-29, -4, 20, 0.75], [-30, 9, 17, 0.42], [-27, 20, 13, 0.1]]) oval(p, x, y, l, 5, a);
  },
  steamers(p) {                                             // heavy lugs round the edge, a gear in the middle, two wheels of the boiler behind
    p.fillStyle = deep;
    for (const y of [-34, -19, -4, 11]) for (const s of [-1, 1]) block(p, s * 23 - 7, y - 5, 14, 11, 2);
    block(p, -13, -52, 26, 10, 4); block(p, -24, 30, 48, 13, 3);
    for (const s of [-1, 1]) oval(p, s * 13, 53, 7, 7);
    for (let i = 0; i < 8; i++) { p.save(); p.translate(0, -8); p.rotate(i * Math.PI / 4); p.fillRect(-3, -17, 6, 8); p.restore(); }
    oval(p, 0, -8, 12, 12); hole(p, () => oval(p, 0, -8, 5, 5));
  },
};
function oval(p, x, y, a, b, turn = 0) { p.beginPath(); p.ellipse(x, y, a, b, turn, 0, Math.PI * 2); p.fill(); }
function line(p, x, y, u, v) { p.beginPath(); p.moveTo(x, y); p.lineTo(u, v); p.stroke(); }
function block(p, x, y, w, h, r) { p.fillStyle = deep; p.beginPath(); p.roundRect(x, y, w, h, r); p.fill(); }
function hole(p, draw) { p.save(); p.globalCompositeOperation = 'destination-out'; p.fillStyle = p.strokeStyle = '#fff'; draw(); p.restore(); }
function shape(p) { p.beginPath(); p.moveTo(3, -48); p.bezierCurveTo(25, -48, 29, -20, 21, 0); p.bezierCurveTo(15, 14, 21, 45, 0, 45); p.bezierCurveTo(-21, 45, -17, 16, -23, 0); p.bezierCurveTo(-31, -24, -21, -48, 3, -48); }
function sole(p, ys, h = 5) { p.save(); shape(p); p.fillStyle = flat; p.fill(); p.clip(); p.fillStyle = deep; for (const y of ys) p.fillRect(-40, y, 80, h); p.restore(); }      // an ordinary sole with bars across

export const SOLES = Object.keys(DRAW);                     // your own boots first, then the shoes of site/shoes.json
export function soleSheet() {
  const c = document.createElement('canvas'), p = c.getContext('2d');
  c.width = TILE * SOLES.length; c.height = TILE;
  SOLES.forEach((name, i) => { p.save(); p.translate((i + 0.5) * TILE, TILE / 2); p.lineCap = p.lineJoin = 'round'; p.strokeStyle = deep; DRAW[name](p); p.restore(); });
  return c;
}

// softAt(x, y): which of SOFT lies there, or null. shoeOf(walker): what they have on their feet, null for their own boots.
export function createPrints({ scene, groundAt, softAt, shoeOf, count = 260 }) {
  const map = new THREE.CanvasTexture(soleSheet()), shape = new THREE.PlaneGeometry(WIDE, WIDE).rotateX(-Math.PI / 2).rotateY(Math.PI);
  map.anisotropy = 4;
  const which = new THREE.InstancedBufferAttribute(new Float32Array(count * 3), 3);      // sole, 1 for the right foot, how clear it still is
  shape.setAttribute('which', which);
  // it darkens what lies below; not touched by the view curve, so a print has the same strength in every light
  const material = new THREE.MeshBasicMaterial({ map, transparent: true, blending: THREE.MultiplyBlending, premultipliedAlpha: true, depthWrite: false, fog: false, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
  material.onBeforeCompile = (s) => {
    s.vertexShader = 'attribute vec3 which; varying float vClear;\n' + s.vertexShader.replace('#include <uv_vertex>', `#include <uv_vertex>
      vMapUv = vec2( ( which.x + mix( uv.x, 1.0 - uv.x, which.y ) ) / ${SOLES.length}.0, uv.y ); vClear = which.z;`);
    s.fragmentShader = 'varying float vClear;\n' + s.fragmentShader.replace('#include <map_fragment>', '#include <map_fragment>\n diffuseColor.a *= vClear;');
  };
  const mesh = new THREE.InstancedMesh(shape, material, count);
  const prints = Array.from({ length: count }, () => ({ age: 1e9, soft: 'snow', sole: 0, side: 1 })), steps = new WeakMap(), pose = new THREE.Object3D(), up = new THREE.Vector3(), turn = new THREE.Quaternion(), Y = new THREE.Vector3(0, 1, 0);
  const tints = Object.fromEntries(Object.entries(SOFT).map(([k, s]) => [k, new THREE.Color(s.tint)])), left = (p) => SOFT[p.soft].stay - p.age;
  let next = 0, wait = 0;
  mesh.name = 'footprints'; mesh.frustumCulled = false; mesh.visible = false; mesh.renderOrder = 1;
  scene.add(mesh);
  function clear(i) {
    const p = prints[i];
    which.setXYZ(i, p.sole, p.side < 0 ? 1 : 0, Math.min(1, Math.max(0, left(p) / (SOFT[p.soft].stay * 0.4)))); which.needsUpdate = true;
  }
  function put(i) {
    const p = prints[i];
    up.set(-(groundAt(p.x + 0.2, p.y) - groundAt(p.x - 0.2, p.y)), 0.4, groundAt(p.x, p.y + 0.2) - groundAt(p.x, p.y - 0.2)).normalize();
    pose.position.set(p.x, groundAt(p.x, p.y) + 0.015, -p.y); pose.quaternion.setFromUnitVectors(Y, up).multiply(turn.setFromAxisAngle(Y, p.yaw));
    pose.updateMatrix(); mesh.setMatrixAt(i, pose.matrix); mesh.setColorAt(i, tints[p.soft]); mesh.instanceMatrix.needsUpdate = mesh.instanceColor.needsUpdate = true;
    clear(i);
  }
  pose.scale.setScalar(1e-4); pose.updateMatrix();
  for (let i = 0; i < count; i++) { mesh.setMatrixAt(i, pose.matrix); mesh.setColorAt(i, tints.snow); }
  pose.scale.setScalar(1);
  const seen = () => prints.filter(p => left(p) > 0);
  return {
    mesh, get shown() { return seen().length; },
    get newest() { const p = prints[(next + count - 1) % count]; return { sole: SOLES[p.sole], soft: p.soft }; },
    update(dt, walkers, snow) {                             // snow: whether it lies
      for (const w of walkers) {
        if (!w) continue;                                   // a friend whose villager is still loading
        const s = steps.get(w), d = s ? Math.hypot(w.x - s.x, w.y - s.y) : 9;
        if (d < STEP) continue;
        const side = s?.side === 1 ? -1 : 1;                // 1 is the left foot
        steps.set(w, { x: w.x, y: w.y, side });
        if (d > 3 || w.swims || w.asleep) continue;         // just arrived, or jumped
        const dx = (w.x - s.x) / d, dy = (w.y - s.y) / d, x = w.x - dy * SIDE * side, y = w.y + dx * SIDE * side, soft = softAt(x, y);
        if (!soft) continue;
        Object.assign(prints[next], { x, y, yaw: Math.atan2(dx, -dy), age: 0, soft, side, sole: Math.max(0, SOLES.indexOf(shoeOf(w))) });
        put(next); next = (next + 1) % count;
      }
      let any = false;
      prints.forEach((p, i) => {
        if (left(p) <= 0) return;
        p.age = p.soft === 'snow' && !snow ? 1e9 : p.age + dt;
        if (left(p) <= 0) clear(i); else any = true;
      });
      mesh.visible = any;
      if ((wait -= dt) > 0) return;
      wait = 0.5;
      prints.forEach((p, i) => { if (left(p) > 0 && left(p) < SOFT[p.soft].stay * 0.45) clear(i); });
    },
  };
}
