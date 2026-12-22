// Street lights (tools/street.py) that stand on the island: a soft halo on every lantern and warm light on the ground,
// both following the light mood like the shop lamps. There is one real light for the whole street: it goes to the post
// nearest to you, so people, benches and fences near you are lit and a hundred posts cost no more than one.
import * as THREE from 'three';
import { lampLevel } from './shops.js';
import { haloMaterial, lightOnGround } from './lanterntree.js';

// lights: the drawn objects that carry 'hook_light' nodes, or parts marked as a bulb (the Studio's own lamps, site/inventory.js)
export function lightStreet({ scene, lights, groundAt }) {
  const spots = [], sways = [], P = new THREE.Vector3(), S = new THREE.Vector3(), M = new THREE.Matrix4();
  for (const obj of lights) {
    obj.updateWorldMatrix(true, true);
    const size = obj.getWorldScale(S).x, flames = [];
    obj.traverse(n => {
      if (n.name.startsWith('hook_light') || (n.userData.bulb && !n.userData.blue)) flames.push({ at: n.getWorldPosition(new THREE.Vector3()), size });
      if (n.name.startsWith('sway')) sways.push({ node: n, at: n.getWorldPosition(new THREE.Vector3()), phase: sways.length * 1.7 });
    });
    if (flames.length) spots.push(flames);
  }
  if (!spots.length) return null;
  const all = spots.flat(), pools = [];
  const halos = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1), haloMaterial(), all.length);
  halos.frustumCulled = false; halos.renderOrder = 3;
  all.forEach((f, i) => halos.setMatrixAt(i, M.makeTranslation(f.at.x, f.at.y, f.at.z).scale(S.setScalar(2.2 * f.size))));
  scene.add(halos);
  for (const flames of spots) {                          // one sheet of light per post
    const c = new THREE.Vector3();
    flames.forEach(f => c.addScaledVector(f.at, 1 / flames.length));
    c.y = groundAt(c.x, -c.z);
    const lanterns = flames.map(f => ({ at: f.at.clone().sub(c), rope: 0, size: 0, glow: 0.55 * f.size }));
    const pool = lightOnGround(lanterns, c, groundAt, 7, pools[0]?.material);
    pool.position.copy(c);
    scene.add(pool); pools.push(pool);
  }
  pools[0].material.uniforms.uColor.value.setRGB(1.1, 0.72, 0.32);
  const lamp = new THREE.PointLight('#ff9a48', 0, 9, 1.6), at = pools.map((p, i) => ({ x: p.position.x, y: spots[i][0].at.y, z: p.position.z }));
  scene.add(lamp);
  let t = 0, here = 0, strength = 0;
  function update(dt, eye, you = eye) {
    t += dt;
    let near = here, best = 1e9;
    at.forEach((a, i) => { const d = (a.x - you.x) ** 2 + (a.z - you.z) ** 2; if (d < best) { best = d; near = i; } });
    strength += ((near === here ? 1 : 0) - strength) * Math.min(1, dt * 5);          // fade out, move, fade in: never a jump
    if (near !== here && strength < 0.03) here = near;
    lamp.position.set(at[here].x, at[here].y - 0.35, at[here].z);
    const flame = lampLevel() * (1 + 0.04 * Math.sin(t * 7.9) + 0.03 * Math.sin(t * 13.3 + 1));
    halos.material.uniforms.uLight.value = flame * 0.5;
    pools[0].material.uniforms.uLight.value = flame * flame;
    lamp.intensity = 14 * flame * flame * strength;
    const gust = 0.6 + 0.4 * Math.sin(t * 0.37) + 0.3 * Math.sin(t * 0.83 + 1);
    for (const s of sways) {
      if (s.at.distanceToSquared(eye) > 3600) continue;    // too far away to see them swing
      s.node.rotation.set(Math.sin(t * 3.1 + s.phase) * 0.03 * gust, 0, Math.sin(t * 3.5 + s.phase * 2) * 0.05 * gust);
    }
  }
  update(0, P);
  return { update, spots, sways, get level() { return lampLevel(); } };
}
