// The cow farm, the pig farm and the goat farm, out in the countryside, and the animals that live there.
// Models: tools/farms.py (buildings), tools/livestock.py (animals, one file for all three). They can be bought: rules and prices are RULES.pastures in site/net.js, play is the Animal farms part of site/main.js.
// The cow and pig farm look to the back of the farmers market (site/marketplan.js), which stands where they stood until 2026-12-26.
// Every farm has its own metres: front at -y, the building looks to -x, the paddock is on its right.
import * as THREE from 'three';
import { painted } from './pigeons.js';
import { siteToIsland } from './plots.js';

// solid: the parts that block walking. paddock: where the animals walk, [x0, y0, x1, y1]. herd: size and tint of each one.
// posts: animals that stay in one place, [x, y, height, yaw, size, what they stand on: a rock or mud].
export const ANIMAL_FARMS = [
  { x: -93, y: -62.9, yaw: Math.PI / 2, fp: [-6.0, -5.4, 9.8, 2.8], margin: 1, model: 'cowfarm', name: 'Moo & Motor', place: 'Cow farm', animal: 'cow', says: 'Mooo!',
    solid: [[-2.6, -1.4, 2.3, 1.3], [-1.1, -4.2, 0.1, -2.9], [1.1, -2.9, 2.6, -2.9], [2.2, -3.4, 2.5, -3.1], [-4.7, -3.6, -1.9, -3.6],     // cow, stairs, counter, milk crates, name board
      [2.9, 1.4, 3.0, 1.7], [4.1, 1.5, 6.2, 1.8], [3.5, -5.1, 9.5, -5.1], [9.5, -5.0, 9.5, 2.4], [3.9, 2.4, 9.5, 2.4]],                  // boiler, hay, fence
    paddock: [4.2, -4.2, 8.7, 0.8], herd: [[1.08, [1, 1, 1]], [1.0, [0.95, 0.66, 0.45]], [0.64, [1, 0.9, 0.78]]], posts: [] },
  { x: -93, y: -84, yaw: Math.PI / 2, fp: [-6.4, -6.0, 9.4, 3.0], margin: 1, model: 'pigfarm', name: 'Snout & Steam', place: 'Pig farm', animal: 'pig', says: 'Oink!',
    solid: [[-3.6, -1.2, 2.9, 1.8], [-2.4, -2.6, 2.2, -1.2], [-2.2, 1.8, 1.4, 2.6], [-1.1, -3.5, 0, -2.8], [0.4, -3.0, 2.0, -2.9],        // pig, porch, window
      [-6.3, -3.5, -3.3, -3.5], [2.0, -3.6, 2.5, -3.5], [4.0, -0.3, 5.0, 2.2], [3.6, -3.4, 5.7, -1.0],                                    // name board, crates, boiler, mud bath
      [2.9, -5.7, 9.1, -5.7], [9.1, -5.6, 9.1, 2.6], [5.7, 2.6, 9.1, 2.6]],
    paddock: [3.6, -5.0, 8.3, 1.8], herd: [[1.1, [1, 1, 1]], [0.95, [1, 0.88, 0.84]], [0.55, [1, 1, 1]], [0.5, [1, 0.92, 0.9]]], posts: [[4.4, -2.2, -0.08, 0.25, 1.05, 'mud']] },
  { x: -38, y: -80, yaw: -Math.PI / 2, fp: [-5.2, -5.8, 9.0, 2.6], margin: 1, model: 'goatfarm', name: 'Wool & Whistle', place: 'Goat farm', animal: 'goat', says: 'Meh-eh-eh!',
    solid: [[-2.4, -1.7, 1.9, 1.4], [2.4, -0.7, 3.9, 1.0], [0.5, -2.7, 2.0, -2.3], [-4.9, -2.3, -1.7, -1.9], [-3.7, -0.9, -3.0, 0.2],      // crag, rocks, yarn baskets, spinning wheel, boiler
      [2.7, -5.5, 8.7, -5.5], [8.7, -5.4, 8.7, 2.2], [4.9, 2.2, 8.7, 2.2]],
    paddock: [3.2, -4.7, 7.9, 1.4], herd: [[1.05, [1, 1, 1]], [1.0, [0.86, 0.66, 0.46]], [0.62, [1, 1, 1]]], posts: [[2.62, -0.62, 1.82, 0.5, 0.92, 'rock'], [4.05, 0.2, 0.92, 2.74, 0.95, 'rock']] },
];

// In the farm's own metres: the name sign on the fence, and where milk, truffles or wool wait for the owner, beside the counter.
export const FOR_SALE = {
  cow: { sign: [6.4, -5.5], goods: [[0.9, -3.6], [1.35, -3.75], [1.8, -3.6], [1.55, -3.25]] },
  pig: { sign: [6.0, -6.15], goods: [[2.0, -4.2], [2.5, -4.35], [2.95, -4.2]] },
  goat: { sign: [5.8, -5.95], goods: [[2.35, -2.95], [2.75, -2.75], [3.15, -3.0], [2.6, -3.35], [3.0, -3.45]] },
};
// goods = await layGoods({ scene, loader, farm, good, groundAt }); goods.show(n): so many wait there now (models: tools/farms.py --goods)
export async function layGoods({ scene, loader, farm, good, groundAt }) {
  const node = (await loader.loadAsync('./assets/shops/farmgoods.glb')).scene.getObjectByName(good), spots = FOR_SALE[farm.animal].goods, O = new THREE.Object3D();
  const mesh = new THREE.InstancedMesh(painted(node), new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.6 }), spots.length);
  mesh.material.defines.NO_SNOW = '';
  spots.forEach((p, i) => { const [x, y] = siteToIsland(farm, ...p); O.position.set(x, groundAt(x, y), -y); O.rotation.y = farm.yaw + i * 1.9; O.updateMatrix(); mesh.setMatrixAt(i, O.matrix); });
  mesh.computeBoundingSphere(); mesh.count = 0; mesh.castShadow = mesh.receiveShadow = true; mesh.name = good; scene.add(mesh);
  return { mesh, show(n) { mesh.count = n; } };
}

const near = (from, to) => Math.atan2(Math.sin(to - from), Math.cos(to - from)), rand = (a, b) => a + Math.random() * (b - a);
const NODES = ['body', 'head', 'tail', 'key', 'leg_a', 'leg_b', 'leg_c', 'leg_d'];
// how far the head goes down to the grass, how long the legs are, metres a second
const KIND = { cow: { graze: 1.05, leg: 0.42, pace: 0.42 }, pig: { graze: 0.55, leg: 0.25, pace: 0.55 }, goat: { graze: 1.15, leg: 0.34, pace: 0.62 } };

// herd = await letGraze({ scene, loader, farm, free, groundAt })        farm: one of ANIMAL_FARMS, free(x, y): may an animal walk here?
//   each frame: herd.update(dt, people, night)                          people: [{ x, y }], night: 0 to 1
//   herd.meshes, herd.greet(i): number i (the instance of a tapped mesh) looks up and hops
export async function letGraze({ scene, loader, farm, free, groundAt }) {
  const model = (await loader.loadAsync('./assets/shops/livestock.glb')).scene, mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.8 });
  mat.defines.NO_SNOW = '';
  const { graze, leg, pace } = KIND[farm.animal], [x0, y0, x1, y1] = farm.paddock, floor = groundAt(farm.x, farm.y);
  const [mx, my] = siteToIsland(farm, (x0 + x1) / 2, (y0 + y1) / 2), reach = new THREE.Sphere(new THREE.Vector3(mx, floor + 1, -my), Math.hypot(x1 - x0, y1 - y0) / 2 + 2.5);
  const animals = [], spot = () => siteToIsland(farm, rand(x0, x1), rand(y0, y1));
  const crowded = (x, y, r, me) => animals.some(a => a !== me && !a.post && Math.hypot((a.to?.[0] ?? a.x) - x, (a.to?.[1] ?? a.y) - y) < r);
  const start = (size, tint) => ({ size, tint, yaw: rand(-3, 3), t: rand(0, 9), wait: rand(0, 3), graze: 0, down: 0, turn: 0, sit: 0, hop: 0, step: 0, stride: 0, to: null, x: mx, y: my });
  for (const [size, tint] of farm.herd) {
    const a = start(size, tint);
    for (let k = 0; k < 60; k++) { const [x, y] = spot(); if (free(x, y) && !crowded(x, y, 1.4, a)) { a.x = x; a.y = y; break; } }
    animals.push(a);
  }
  for (const [x, y, up, yaw, size, post] of farm.posts) { const [ix, iy] = siteToIsland(farm, x, y); animals.push({ ...start(size, [1, 1, 1]), x: ix, y: iy, up, yaw: farm.yaw + yaw, post }); }
  const parts = NODES.map(n => {
    const node = model.getObjectByName(`${farm.animal}_${n}`), mesh = new THREE.InstancedMesh(painted(node), mat, animals.length);
    animals.forEach((a, i) => mesh.setColorAt(i, new THREE.Color(...(n === 'key' ? [1, 1, 1] : a.tint))));
    mesh.castShadow = mesh.receiveShadow = true; mesh.boundingSphere = reach; mesh.name = `${farm.animal} ${n}`;
    scene.add(mesh);
    return { n, mesh, at: node.position };
  });
  const O = new THREE.Object3D(), P = new THREE.Object3D();
  function think(a, dt, people, asleep) {
    if (a.to) {                                            // a slow walk, the legs in step with the ground
      const dx = a.to[0] - a.x, dy = a.to[1] - a.y, d = Math.hypot(dx, dy), turn = near(a.yaw, Math.atan2(-dy, -dx));   // the models look to -x
      a.yaw += Math.sign(turn) * Math.min(Math.abs(turn), dt * 1.6);
      const go = Math.abs(turn) < 0.5 ? Math.min(d, dt * pace) : dt * 0.1;
      if (Math.abs(turn) < 0.5) {
        const x = a.x + dx / (d || 1) * go, y = a.y + dy / (d || 1) * go;
        if (!free(x, y)) { a.to = null; a.wait = 0.5; return; }        // a corner the look ahead missed
        a.x = x; a.y = y;
      }
      a.step += go / (leg * a.size) * 2.1;
      if (d < 0.05) { a.to = null; a.wait = rand(1, 3); a.graze = Math.random() < 0.8 ? rand(4, 10) : 0; }
    } else if (a.graze > 0) a.graze -= dt;
    else if ((a.wait -= dt) < 0 && !asleep) {
      const [x, y] = spot(), d = Math.hypot(x - a.x, y - a.y), n = Math.ceil(d / 0.1);
      const clear = Array.from({ length: n + 1 }, (_, i) => i / n).every(k => free(a.x + (x - a.x) * k, a.y + (y - a.y) * k));
      if (d > 0.8 && clear && !crowded(x, y, 1.3, a) && people.every(p => Math.hypot(p.x - x, p.y - y) > 1)) a.to = [x, y];
      else a.wait = 0.3;
    }
  }
  function update(dt, people, night = 0) {
    const asleep = night > 0.85;
    animals.forEach((a, i) => {
      a.t += dt; a.hop = Math.max(0, a.hop - dt);
      const who = people.reduce((best, p) => { const d = Math.hypot(p.x - a.x, p.y - a.y); return d < (best?.d ?? 3.6) ? { p, d } : best; }, null);
      const close = who && who.d < 1.1;                    // somebody stands right there: it waits
      if (!a.post && !close && !a.hop) think(a, dt, people, asleep);
      const lying = asleep && !a.to && a.graze <= 0 && !a.post;
      a.sit += ((lying ? 1 : 0) - a.sit) * Math.min(1, dt * 1.5);
      const walking = a.to && !close && !a.hop, eats = !walking && a.graze > 0 && !who && !a.hop;
      a.stride += ((walking ? 1 : 0) - a.stride) * Math.min(1, dt * 6);
      a.down += ((eats ? 1 : 0) - a.down) * Math.min(1, dt * 2.5);
      const to = who && !walking && !lying ? Math.max(-0.9, Math.min(0.9, near(a.yaw, Math.atan2(a.y - who.p.y, a.x - who.p.x)))) : a.down > 0.2 || walking ? 0 : 0.5 * Math.sin(a.t * 0.5);
      a.turn += (to - a.turn) * Math.min(1, dt * 3);
      const jump = a.hop ? Math.abs(Math.sin(a.hop * Math.PI * 2)) * 0.16 : 0, s = a.size;
      const h = a.post === 'rock' || a.post === 'mud' ? floor + a.up + (a.post === 'mud' ? Math.sin(a.t * 0.9) * 0.02 : 0) : groundAt(a.x, a.y);
      O.position.set(a.x, h + jump - a.sit * leg * 0.62 * s, -a.y); O.rotation.set(0, a.yaw, 0); O.scale.setScalar(s); O.updateMatrix();
      for (const { n, mesh, at } of parts) {
        P.position.copy(at); P.rotation.set(0, 0, 0); P.scale.setScalar(1);
        if (n === 'head') P.rotation.set(0, a.turn, a.down * (graze + 0.07 * Math.sin(a.t * 5)) + a.sit * 0.25 + a.stride * 0.05 * Math.sin(a.step * 2));
        else if (n === 'tail') P.rotation.x = 0.28 * Math.sin(a.t * 2.1) * (0.5 + 0.5 * Math.sin(a.t * 0.43));
        else if (n === 'key') P.rotation.y = a.t * (a.hop ? 6 : walking ? 1.8 : 0.5);
        else if (n !== 'body') { P.rotation.z = a.stride * 0.42 * Math.sin(a.step + (n === 'leg_a' || n === 'leg_d' ? 0 : Math.PI)); P.scale.y = 1 - 0.62 * a.sit; }      // opposite legs together
        P.updateMatrix(); mesh.setMatrixAt(i, P.matrix.premultiply(O.matrix));
      }
    });
    for (const { mesh } of parts) mesh.instanceMatrix.needsUpdate = true;
  }
  update(0, []);
  return { animals, update, meshes: parts.map(p => p.mesh), greet(i) { Object.assign(animals[i], { hop: 1, graze: 0, sit: 0 }); }, show(on) { for (const { mesh } of parts) mesh.visible = on; } };
}
