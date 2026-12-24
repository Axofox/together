// Sea shells on the beach (models: tools/shells.py). First test only, `?demo=shells`: one stretch, three kinds of the collection
// Storybook Shore, nothing is saved and nothing is in the database yet. Names, chances and prices are proposals.
import * as THREE from 'three';
import { seeded } from './net.js';

export const SHELLS = {
  fan: { name: 'Peach fan', rare: 'common', w: 75 },
  whelk: { name: 'Rose whelk', rare: 'special', w: 20 },
  clam: { name: 'Pearl clam', rare: 'rare', w: 5 },
};
export const SHELL_TEST = { at: [-170, -84], wide: 34, n: 10, next: 25, kinds: ['fan', 'fan', 'fan', 'fan', 'fan', 'fan', 'fan', 'whelk', 'whelk', 'clam'] };   // where, metres around it, how many, seconds until the sea brings new ones; one of each kind for sure

const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.42 });
mat.defines.NO_SNOW = '';
const FINE_TO = 8;                        // metres from the camera: closer than this you see the fine model (about 20,000 triangles), further off the light one (about 2,000)
const HIT = new THREE.SphereGeometry(0.6, 8, 6), UNSEEN = new THREE.MeshBasicMaterial();

// Where they lie: places on the wet sand, at least `apart` metres between two, the same for the same tide. ok(x, y): may a shell lie here?
export function placesOfShells(tide, { at: [cx, cy], wide, n }, ok, apart = 4) {
  const random = seeded(tide * 6151 + 7), out = [];
  for (let i = 0; i < 6000 && out.length < n; i++) {
    const x = cx + (random() * 2 - 1) * wide, y = cy + (random() * 2 - 1) * wide;
    if (Math.hypot(x - cx, y - cy) < wide && out.every(p => Math.hypot(p[0] - x, p[1] - y) > apart) && ok(x, y)) out.push([x, y]);
  }
  return out;
}

// beach = await layShells({ scene, loader, groundAt, ok })     beach.wash(tide): new ones; beach.take(shell); beach.all: [{ kind, x, y, obj }]
export async function layShells({ scene, loader, groundAt, ok }) {
  const model = (await loader.loadAsync('./assets/shops/shells.glb')).scene, geo = {};
  for (const kind of Object.keys(SHELLS)) geo[kind] = [kind, kind + '_far'].map(n => model.getObjectByName(n).geometry);
  const all = [];
  return {
    all, get objs() { return all.map(s => s.obj); },
    wash(tide) {
      while (all.length) all.pop().obj.removeFromParent();
      const random = seeded(tide * 31 + 5), kinds = SHELL_TEST.kinds.map(k => [random(), k]).sort((a, b) => a[0] - b[0]);
      placesOfShells(tide, SHELL_TEST, ok).forEach(([x, y], i) => {
        const obj = new THREE.Group(), m = new THREE.LOD(), hit = new THREE.Mesh(HIT, UNSEEN);
        geo[kinds[i][1]].forEach((g, far) => { const mesh = new THREE.Mesh(g, mat); mesh.castShadow = true; mesh.receiveShadow = true; m.addLevel(mesh, far * FINE_TO, 0.1); });
        hit.visible = false; hit.position.y = 0.2;           // a finger is wider than a shell: a tap close by counts
        m.position.y = -0.015; obj.add(m, hit); obj.position.set(x, groundAt(x, y), -y); obj.rotation.y = random() * 6.28; obj.scale.setScalar(0.001);
        const s = { kind: kinds[i][1], x, y, obj, size: -i * 0.15 };
        obj.userData.what = 'shell'; obj.userData.shell = s;
        scene.add(obj); all.push(s);
      });
      return all.length;
    },
    take(s) { const i = all.indexOf(s); if (i < 0) return false; all.splice(i, 1); s.obj.removeFromParent(); return true; },
    update(dt) { for (const s of all) if (s.size < 1) { s.size = Math.min(1, s.size + dt * 2.5); s.obj.scale.setScalar(Math.max(0.001, s.size)); } },      // they come up one after the other
  };
}
