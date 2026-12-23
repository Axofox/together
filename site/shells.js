// Shells on the beaches (RULES.shells in site/net.js): a few every tide, everybody has their own. Where they lie is worked out from the tide.
import * as THREE from 'three';
import { seeded } from './net.js';

// a scallop: ribs that fan out from the hinge, pale at the rim
function scallop() {
  const N = 13, R = 4, pos = [], col = [], idx = [], inner = new THREE.Color('#b9695a'), rim = new THREE.Color('#ffe6d2'), c = new THREE.Color();
  for (let j = 0; j <= R; j++) for (let i = 0; i <= N; i++) {
    const f = j / R, a = (i / N - 0.5) * 2.7, rib = i % 2 ? 1 : 0.93, r = 0.04 + 0.2 * f * (j === R ? rib : 1);
    pos.push(Math.sin(a) * r, 0.015 + 0.075 * Math.sin(Math.PI * Math.min(1, 0.12 + f * 0.85)) + (i % 2 ? 0.014 * f : 0), Math.cos(a) * r);
    c.copy(inner).lerp(rim, f * 0.8 + (i % 2 ? 0.2 : 0)); col.push(c.r, c.g, c.b);
  }
  for (let j = 0; j < R; j++) for (let i = 0; i < N; i++) { const a = j * (N + 1) + i, b = a + N + 1; idx.push(a, b, a + 1, a + 1, b, b + 1); }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.setIndex(idx); g.computeVertexNormals();
  return g;
}
const HIT = new THREE.SphereGeometry(0.6, 8, 6), UNSEEN = new THREE.MeshBasicMaterial();
// shells = layShells({ scene, groundAt, placeOf })     placeOf(random): [x, y] or null. set(tide, each, got), all: [{ i, x, y, obj }]
export function layShells({ scene, groundAt, placeOf }) {
  const geo = scallop(), mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.45, side: THREE.DoubleSide });
  mat.defines.NO_SNOW = '';
  let all = [], tide = null;
  return {
    get all() { return all; }, get objs() { return all.map(s => s.obj); },
    set(now, each, got) {
      if (now !== tide) {
        for (const s of all) s.obj.removeFromParent();
        tide = now; all = [];
        for (let i = 0; i < each; i++) {
          const random = seeded(now * 101 + i * 7), at = placeOf(random);
          if (!at) continue;
          const obj = new THREE.Group(), m = new THREE.Mesh(geo, mat), hit = new THREE.Mesh(HIT, UNSEEN);
          m.castShadow = m.receiveShadow = true; m.rotation.set(0.12, random() * 6, 0.1); hit.visible = false; hit.position.y = 0.3;
          obj.add(m, hit); obj.position.set(at[0], groundAt(...at), -at[1]); obj.scale.setScalar(1.35 + 0.4 * random());
          const s = { i, tide: now, x: at[0], y: at[1], obj };
          obj.userData.what = 'shell'; obj.userData.shell = s;
          scene.add(obj); all.push(s);
        }
      }
      all = all.filter(s => { if (got.includes(s.i)) s.obj.removeFromParent(); return !got.includes(s.i); });
    },
  };
}
