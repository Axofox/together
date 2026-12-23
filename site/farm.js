// The farmer's house, Cluck & Cog: a mechanical hen on her nest (model: tools/farm.py), on the farm lane south of the lake.
// Its own metres: front at -y, she looks to -x. The front faces the lane.
import * as THREE from 'three';
import { painted } from './pigeons.js';
import { GARDEN } from './garden.js';
import { RULES } from './net.js';

export const FARM = {
  x: -38, y: -60, yaw: -Math.PI / 2, fp: [-5.4, -5.2, 5.6, 3.3], margin: 1, model: 'farm', name: 'Cluck & Cog',
  // the parts that block walking
  solid: [[-2.5, -1.9, 2.4, 1.9], [-1.1, -3.0, 0.2, -2.2], [0.6, -3.2, 2.2, -2.3],      // the hen on her nest, porch, window with the crates below
    [-1.5, -3.5, -1.5, -3.5], [2.7, -3.0, 2.7, -3.0], [-4.6, -3.2, -2.1, -3.2],          // posts under the wing, name board
    [-4.6, -0.7, -4.5, 0.7], [3.2, -1.0, 4.9, -1.0], [3.9, 0.7, 4.0, 2.4], [-2.1, -3.7, -1.6, -3.4]],   // straw bales, chute and egg box, boiler, pumpkins
};

// The farmers' fields, nine beds each (model and beds: site/garden.js): side by side at the end of the lane, the gates look to it.
export const FIELDS = [[-22.5, -70.5, -Math.PI / 2], [-22.5, -82.5, -Math.PI / 2]].map(([x, y, yaw], i) => ({ id: i + 1, x, y, yaw, fp: GARDEN, margin: 1.6, name: 'A farmer\'s field' }));

// ---------------------------------------------------------------- the yard: hens that walk around, and nests in the grass (models: tools/chicken.py)
// The nests stand in a ring around the house, in the order you walk it. The first six belong to the first farmer, the others to the second.
// A farmer's egg number n lies in their nest n % 6 (eggsLaid in site/net.js), so everyone sees the same.
export const NESTS = [[1.4, -4.6], [3.3, -4.3], [5.1, -3.4], [6.6, -2.0], [6.8, 0.6], [6.0, 2.8], [3.6, 4.1], [0.8, 3.7], [-1.8, 3.8], [-4.4, 3.2], [-6.3, 0.9], [-6.1, -2.0]];
export const HENS = { model: 'chicken', count: 5, shy: 0.75, hop: 2.4, pace: 0.55, low: true, tints: [[0.95, 0.66, 0.34], [1, 1, 1], [0.62, 0.27, 0.10], [1, 1, 1], [0.40, 0.20, 0.11]] };   // the first one is the wind-up hen
export const YARD = [-8, -7.5, 8, 5.5];                    // they stay in here (metres of the farm)

// nests = await layNests({ scene, loader, spots, groundAt })   spots: NESTS on the island, [x, y]
// nests.show([[taken, n], ...]): for each farmer, n eggs wait and the oldest is egg number `taken`
export const nestOf = (farmer, egg) => (farmer - 1) * RULES.farm.nests + egg % RULES.farm.nests;
export async function layNests({ scene, loader, spots, groundAt }) {
  const model = (await loader.loadAsync('./assets/shops/chicken.glb')).scene, O = new THREE.Object3D();
  const [nest, egg] = ['nest', 'egg'].map(n => {
    const mesh = new THREE.InstancedMesh(painted(model.getObjectByName(n)), new THREE.MeshStandardMaterial({ vertexColors: true, roughness: n === 'egg' ? 0.45 : 0.9 }), spots.length);
    if (n === 'egg') mesh.material.defines.NO_SNOW = '';
    mesh.castShadow = mesh.receiveShadow = true; mesh.name = 'farm ' + n; scene.add(mesh);
    return mesh;
  });
  const lift = model.getObjectByName('egg').position.y;
  function place(mesh, i, up, size) { const [x, y] = spots[i]; O.position.set(x, groundAt(x, y) + up, -y); O.rotation.y = i * 2.1; O.scale.setScalar(size); O.updateMatrix(); mesh.setMatrixAt(i, O.matrix); }
  spots.forEach((_, i) => { place(nest, i, 0, 1.15); place(egg, i, lift, 0); });
  nest.computeBoundingSphere(); egg.boundingSphere = nest.boundingSphere;
  let shown = '';
  function show(farmers) {
    if (shown === farmers.join()) return;
    shown = farmers.join();
    const k = RULES.farm.nests;
    farmers.forEach(([taken, n], f) => { for (let i = 0; i < k; i++) place(egg, f * k + i, lift, (i - taken % k + k) % k < n ? 1.25 : 0); });
    egg.instanceMatrix.needsUpdate = true;
  }
  return { meshes: [nest, egg], spots, show };
}
