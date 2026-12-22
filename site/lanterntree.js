// The giant lantern tree: one on the island, nobody can chop it. Tree: giant() in tools/trees.py, lantern: lantern() in
// tools/shops.py. The lanterns follow the light mood like the shop lamps. There is no real light source: the light on bark
// and leaves is baked into the model (site/trees.js), the light on the grass is one soft sheet over the ground.
import * as THREE from 'three';
import { loadLantern, lampLevel } from './shops.js';
import { crownPush } from './trees.js';

export const TREE = { x: -94, y: -46, keepOff: 15, clear: 12 };        // the open meadow south of the lake; keepOff: metres without homes, clear: without other trees
const WARM = '#ff9c45', POOL = 17;

export async function growLanternTree({ model, tools, groundAt, groundUnder }) {
  const obj = new THREE.Group(), { x, y } = TREE;
  obj.name = 'lantern tree';
  obj.position.set(x, groundUnder(x, y, 4) - 0.05, -y);
  const tree = new THREE.Mesh(model.geometry, model.materials);
  tree.castShadow = tree.receiveShadow = true;
  tree.renderOrder = 1;                                      // after the light on the grass, so that light stays off the bark
  obj.add(tree);

  const L = model.info.lanterns, lanterns = [];              // Blender axes: x, y, z of the hanging point, rope, size
  for (let i = 0; i < L.length; i += 5) lanterns.push({ at: new THREE.Vector3(L[i], L[i + 2], -L[i + 1]), rope: L[i + 3], size: L[i + 4], phase: i * 1.7 });
  const around = new THREE.Sphere(new THREE.Vector3(0, 9, 0), 17);
  const B = model.info.bulbs, bulbs = [];                    // small glass lights between the leaves
  for (let i = 0; i < B.length; i += 3) bulbs.push(new THREE.Vector3(B[i], B[i + 2], -B[i + 1]));
  const many = (geometry, material, shadow, count = lanterns.length) => {
    const m = new THREE.InstancedMesh(geometry, material, count);
    m.castShadow = shadow; m.receiveShadow = true; m.boundingSphere = around;
    obj.add(m);
    return m;
  };
  const parts = (await loadLantern(tools)).map(p => many(p.geometry, p.material, p.material.name !== 'glow'));
  const cord = new THREE.MeshStandardMaterial({ color: '#b48c58', roughness: 0.95, emissive: '#7a4a1c' });
  tools.prepare(cord);
  const ropes = many(new THREE.CylinderGeometry(0.03, 0.03, 1, 5, 1, true).translate(0, -0.5, 0), cord, false);
  const halos = many(new THREE.PlaneGeometry(1, 1), haloMaterial(), false, lanterns.length + bulbs.length);
  halos.renderOrder = 3;
  const spark = new THREE.MeshStandardMaterial({ color: '#d9a860', roughness: 0.35, emissive: '#ffa63e' });
  tools.prepare(spark);
  const sparks = many(new THREE.IcosahedronGeometry(0.11, 0), spark, false, bulbs.length);
  const pool = lightOnGround(lanterns, obj.position, groundAt);
  obj.add(pool);

  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), S = new THREE.Vector3(), P = new THREE.Vector3();
  let t = 0;
  function update(dt, eye) {
    const level = lampLevel(), flame = level * (1 + 0.04 * Math.sin(t * 7.3) + 0.03 * Math.sin(t * 12.1 + 2));
    t += dt;
    halos.material.uniforms.uLight.value = flame * 0.55;
    pool.material.uniforms.uLight.value = flame * flame;
    cord.emissiveIntensity = flame * 0.5; spark.emissiveIntensity = 0.2 + 1.7 * flame;
    if (t > dt && eye.distanceTo(obj.position) > 180) return;                     // too far away to see them swing
    const gust = 0.6 + 0.4 * Math.sin(t * 0.37) + 0.3 * Math.sin(t * 0.83 + 1);
    lanterns.forEach((l, i) => {
      const long = l.rope + 0.5 * l.size, pace = 3.1 / Math.sqrt(long);          // a longer rope swings slower
      E.set(Math.sin(t * pace * 0.93 + l.phase) * 0.03 * gust, l.phase + Math.sin(t * 0.3 + l.phase) * 0.35, Math.sin(t * pace + l.phase * 2) * 0.045 * gust + 0.015, 'ZXY');
      Q.setFromEuler(E);
      ropes.setMatrixAt(i, M.compose(l.at, Q, S.set(1, l.rope, 1)));
      P.set(0, -l.rope, 0).applyQuaternion(Q).add(l.at);
      M.compose(P, Q, S.setScalar(l.size));
      for (const p of parts) p.setMatrixAt(i, M);
      P.set(0, -l.rope - 0.5 * l.size, 0).applyQuaternion(Q).add(l.at);
      halos.setMatrixAt(i, M.makeTranslation(P.x, P.y, P.z).scale(S.setScalar(l.size * 2.6)));
    });
    bulbs.forEach((b, i) => {
      crownPush(b.y, P).add(b);
      sparks.setMatrixAt(i, M.makeTranslation(P.x, P.y, P.z));
      halos.setMatrixAt(lanterns.length + i, M.makeTranslation(P.x, P.y, P.z).scale(S.setScalar(1.05 + 0.15 * Math.sin(t * 1.3 + i * 2.1))));
    });
    for (const m of [...parts, ropes, halos, sparks]) m.instanceMatrix.needsUpdate = true;
  }
  update(0, obj.position);
  const solid = [], R = model.info.solid;                      // trunk and thick roots: [x, y, radius] on the island
  for (let i = 0; i < R.length; i += 3) solid.push([x + R[i], y + R[i + 1], R[i + 2]]);
  return { obj, tree, update, get level() { return lampLevel(); }, solid, lanterns, triangles: (model.geometry.index.count + 60 * bulbs.length + parts.reduce((n, p) => n + p.geometry.index.count, 0) * lanterns.length) / 3 };
}

// a soft round glow that always faces you, all lanterns in one draw call
export function haloMaterial() {
  return new THREE.ShaderMaterial({
    uniforms: { uLight: { value: 0 }, uColor: { value: new THREE.Color(WARM) } },
    vertexShader: `varying vec2 vAt;
      void main() {
        vAt = position.xy * 2.0;
        vec4 mid = modelViewMatrix * instanceMatrix * vec4(0.0, 0.0, 0.0, 1.0);
        mid.xyz *= 1.0 - 0.35 / max(1.0, length(mid.xyz));                        // a little in front of the lantern
        gl_Position = projectionMatrix * (mid + vec4(position.xy * length(instanceMatrix[0].xyz), 0.0, 0.0));
      }`,
    fragmentShader: `uniform float uLight; uniform vec3 uColor; varying vec2 vAt;
      void main() {
        float d = max(0.0, 1.0 - length(vAt));
        gl_FragColor = vec4(uColor, uLight * (0.55 * pow(d, 5.0) + 0.45 * d * d));
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`,
    blending: THREE.AdditiveBlending, transparent: true, depthWrite: false,
  });
}

// Light on the grass: a sheet that lies on the ground and brightens what is under it. reach: metres from the middle.
export function lightOnGround(lanterns, origin, groundAt, reach = POOL, material = lightMaterial()) {
  const pos = [], light = [], index = [], n = reach * 2 + 1, cx = Math.round(origin.x), cy = Math.round(-origin.z);
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
    const wx = cx + i - reach, wy = cy + j - reach, px = wx - origin.x, pz = -wy - origin.z, py = groundAt(wx, wy) + 0.012 - origin.y;
    let sum = 0;
    for (const l of lanterns) { const h = l.at.y - l.rope - 0.5 * l.size - py, d2 = (px - l.at.x) ** 2 + (pz - l.at.z) ** 2 + h * h; sum += 5 * (l.glow ?? l.size) * h / (d2 * Math.sqrt(d2)); }
    pos.push(px, py, pz);
    light.push(sum / (1 + 0.35 * sum) * THREE.MathUtils.smoothstep(reach - Math.hypot(px, pz), 0, Math.min(7, reach * 0.7)));
  }
  for (let j = 0; j < n - 1; j++) for (let i = 0; i < n - 1; i++) { const a = j * n + i; index.push(a, a + 1, a + n + 1, a, a + n + 1, a + n); }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('light', new THREE.Float32BufferAttribute(light, 1));
  g.setIndex(index);
  const m = new THREE.Mesh(g, material);
  m.renderOrder = 0.5;                                       // with the solid things: after the ground, before the tree
  return m;
}
function lightMaterial() {
  return new THREE.ShaderMaterial({
    uniforms: { uLight: { value: 0 }, uColor: { value: new THREE.Color(1.9, 0.56, 0.05) } },
    vertexShader: 'attribute float light; varying float vLight; void main() { vLight = light; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: 'uniform float uLight; uniform vec3 uColor; varying float vLight; void main() { gl_FragColor = vec4(uColor * vLight * uLight, 1.0); }',
    blending: THREE.CustomBlending, blendSrc: THREE.DstColorFactor, blendDst: THREE.OneFactor,          // the ground's own colour, times (1 + light)
    depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2,
  });
}
