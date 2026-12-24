// Small life on the water: twinkling glints, lily pads with blossoms in the calm of the lake, and now and then a fish that
// jumps and leaves rings. Few and calm on purpose. All of it follows the light mood, because it uses the scene's lights.
//   life = waterLife({ scene, kit, sun, surfaces, lake, keepOff })   surfaces: [{ level(x, y), depth(x, y) }] in layout metres
//   each frame: life.update(dt, t, target, camera)
import * as THREE from 'three';

const GLINTS = 46, JUMP = 1.1;

function starTexture() {                      // a soft four-pointed star
  const n = 64, data = new Uint8Array(n * n * 4);
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
    const x = Math.abs((i + 0.5) / n * 2 - 1), y = Math.abs((j + 0.5) / n * 2 - 1), r = Math.hypot(x, y);
    const v = Math.min(1, Math.max(0, 1 - r) ** 2 * (0.055 / (x * y * 6 + 0.05)) + Math.exp(-r * r * 60)) * Math.max(0, 1 - r);
    data.fill(255, (j * n + i) * 4, (j * n + i) * 4 + 3); data[(j * n + i) * 4 + 3] = v * 255;
  }
  const t = new THREE.DataTexture(data, n, n);
  t.magFilter = t.minFilter = THREE.LinearFilter; t.needsUpdate = true;
  return t;
}

// the water kit's models: x east, y north, z up, in millimetres
export function kitShape(p, c) {
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(p.map((v, i) => (i % 3 === 1 ? p[i + 1] : i % 3 === 2 ? -p[i - 1] : v) / 1000), 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(c.map(v => v / 255), 3));
  g.computeVertexNormals();
  return g;
}

export function waterLife({ scene, kit, sun, surfaces, lake = null, keepOff = [] }) {
  const group = new THREE.Group(); group.name = 'water life';
  scene.add(group);
  const waterAt = (x, y, deep) => surfaces.find(s => s.depth(x, y) > deep);

  // ---- glints: a few stars that open and close on the water around the place you look at
  const pos = new Float32Array(GLINTS * 3), amt = new Float32Array(GLINTS), stars = Array.from({ length: GLINTS }, () => ({ age: 1, life: 0 }));
  const gg = new THREE.BufferGeometry();
  gg.setAttribute('position', new THREE.BufferAttribute(pos, 3)); gg.setAttribute('amt', new THREE.BufferAttribute(amt, 1));
  const gm = new THREE.ShaderMaterial({
    uniforms: { uMap: { value: starTexture() }, uCol: { value: new THREE.Color() }, uH: { value: 1 } },
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false,
    vertexShader: `attribute float amt; varying float vA; uniform float uH;
      void main() { vA = amt; vec4 p = modelViewMatrix * vec4(position, 1.0); gl_Position = projectionMatrix * p;
        gl_PointSize = clamp(uH * 0.42 * (0.5 + amt * 0.5) / -p.z, 3.0, uH * 0.045); }`,
    fragmentShader: `uniform sampler2D uMap; uniform vec3 uCol; varying float vA;
      void main() { gl_FragColor = vec4(uCol * texture2D(uMap, gl_PointCoord).a * vA, 1.0); }`,
  });
  const glints = new THREE.Points(gg, gm);
  glints.frustumCulled = false; glints.renderOrder = 5;
  group.add(glints);
  const white = new THREE.Color('#ffffff'), size = new THREE.Vector2();
  function updateGlints(dt, target, camera) {
    const far = camera.position.distanceTo(target), reach = Math.min(60, 12 + far * 1.1);
    glints.visible = far < 160;
    if (!glints.visible) return;
    for (let i = 0; i < GLINTS; i++) {
      const s = stars[i];
      s.age += dt;
      if (s.age > s.life) {
        const a = Math.random() * 6.283, r = Math.sqrt(Math.random()) * reach, x = target.x + Math.cos(a) * r, y = -target.z + Math.sin(a) * r, w = waterAt(x, y, 0.3);
        s.age = 0; s.life = w ? 0.9 + Math.random() * 1.5 : 0.25; s.on = !!w;
        if (w) { pos[i * 3] = x; pos[i * 3 + 1] = w.level(x, y) + 0.06; pos[i * 3 + 2] = -y; }
      }
      amt[i] = s.on ? Math.sin(Math.PI * Math.min(1, s.age / s.life)) ** 3 : 0;
    }
    gg.attributes.position.needsUpdate = gg.attributes.amt.needsUpdate = true;
    gm.uniforms.uCol.value.copy(sun.color).lerp(white, 0.35).multiplyScalar(Math.min(0.95, 0.3 + sun.intensity * 0.18));
  }

  // ---- rings that spread and fade
  const ringG = new THREE.RingGeometry(0.86, 1, 40).rotateX(-Math.PI / 2);
  const rings = Array.from({ length: 6 }, () => {
    const m = new THREE.Mesh(ringG, new THREE.MeshLambertMaterial({ color: '#e8f6f2', transparent: true, opacity: 0, depthWrite: false }));
    m.visible = false; m.renderOrder = 4; group.add(m);
    return { m, age: 9, size: 1 };
  });
  function ring(x, y, h, size = 1, wait = 0) {
    const r = rings.reduce((a, b) => (b.age > a.age ? b : a));
    r.age = -wait; r.size = size; r.m.position.set(x, h + 0.06, -y);
  }
  function updateRings(dt) {
    for (const r of rings) {
      r.age += dt;
      const k = r.age / 2.2;
      r.m.visible = k > 0 && k < 1;
      if (!r.m.visible) continue;
      const s = (0.15 + 1.5 * Math.sqrt(k)) * r.size;
      r.m.scale.set(s, 1, s); r.m.material.opacity = 0.6 * (1 - k) ** 1.5;
    }
  }

  const geo = kitShape;
  const paint = new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: true, side: THREE.DoubleSide });

  // ---- lily pads: small groups near the shore, a pink or cream blossom here and there
  let seed = 90210;
  const rnd = () => ((seed = (seed * 16807) % 2147483647) - 1) / 2147483646;
  const pads = [], blossoms = [];
  if (kit && lake) {
    const homes = [];
    for (let k = 0; k < 900 && homes.length < 6; k++) {
      const a = rnd() * 6.283, r = lake.r * Math.sqrt(rnd()), x = lake.x + Math.cos(a) * r, y = lake.y + Math.sin(a) * r, d = lake.depth(x, y);
      if (d < 0.35 || d > 1.7 || homes.some(h => Math.hypot(h[0] - x, h[1] - y) < 9)) continue;
      homes.push([x, y]);
      const want = 4 + Math.floor(rnd() * 5);
      for (let i = 0, n = 0; i < 60 && n < want; i++) {
        const b = rnd() * 6.283, q = 0.4 + 2.4 * Math.sqrt(rnd()), s = 0.38 + rnd() * 0.42, px = x + Math.cos(b) * q * 1.3, py = y + Math.sin(b) * q;
        if (lake.depth(px, py) < 0.22 || pads.some(o => Math.hypot(o.x - px, o.y - py) < (o.s + s) * 0.96) || keepOff.some(o => Math.hypot(o.x - px, o.y - py) < o.r + s)) continue;
        pads.push({ x: px, y: py, s, a: rnd() * 6.283, h: lake.level(px, py) });
        if (n % 3 === 0) blossoms.push(pads.length - 1);
        n++;
      }
    }
  }
  const up = new THREE.Vector3(0, 1, 0), m4 = new THREE.Matrix4(), q4 = new THREE.Quaternion(), v3 = new THREE.Vector3(), s3 = new THREE.Vector3();
  let padM = null, flowerM = null;
  if (pads.length) {
    const c = kit.colours, fc = kit.lily.fc.flatMap(v => (v === -2 ? c.yolk : v === -1 ? c.pink : [255, 255, 255]));
    padM = new THREE.InstancedMesh(geo(kit.lily.pad, kit.lily.pc), paint, pads.length);
    flowerM = new THREE.InstancedMesh(geo(kit.lily.flower, fc), paint, blossoms.length);
    const cream = new THREE.Color('#fff3dd');
    blossoms.forEach((_, i) => flowerM.setColorAt(i, i % 3 ? white : cream));
    padM.receiveShadow = flowerM.receiveShadow = true; padM.frustumCulled = flowerM.frustumCulled = false;
    group.add(padM, flowerM);
  }
  function updatePads(t) {
    if (!padM?.visible) return;
    const place = (p, mesh, i, s) => {
      q4.setFromAxisAngle(up, p.a + 0.10 * Math.sin(t * 0.3 + p.x));
      v3.set(p.x + 0.05 * Math.sin(t * 0.4 + p.y), p.h + 0.035 + 0.012 * Math.sin(t * 1.3 + p.x * 2), -p.y);
      mesh.setMatrixAt(i, m4.compose(v3, q4, s3.setScalar(s)));
    };
    pads.forEach((p, i) => place(p, padM, i, p.s));
    blossoms.forEach((k, i) => place(pads[k], flowerM, i, 1.9 + pads[k].s));
    padM.instanceMatrix.needsUpdate = flowerM.instanceMatrix.needsUpdate = true;
  }

  // ---- a fish jumps, somewhere you can see it
  const fish = (kit?.fish || []).map(f => {
    const g = new THREE.Group(), tail = new THREE.Mesh(geo(f.tail, f.tc), paint);
    tail.position.x = f.pivot / 1000;
    g.add(new THREE.Mesh(geo(f.body, f.bc), paint), tail); g.visible = false; g.scale.setScalar(2.1); group.add(g);
    return { g, tail };
  });
  let wait = 4, jump = null, jumps = 0;
  function updateFish(dt, t, target, camera) {
    if (!fish.length) return;
    if (!jump) {
      if ((wait -= dt) > 0) return;
      wait = 0.5;                                                    // no water here: look again soon
      const reach = 8 + 0.6 * Math.min(60, camera.position.distanceTo(target));
      const a = Math.random() * 6.283, r = 3 + Math.random() * reach, x = target.x + Math.cos(a) * r, y = -target.z + Math.sin(a) * r, b = Math.random() * 6.283;
      const w = waterAt(x, y, 0.7), x2 = x + Math.cos(b) * 1.5, y2 = y + Math.sin(b) * 1.5;
      if (!w || w.depth(x2, y2) < 0.6 || pads.some(p => Math.min(Math.hypot(p.x - x, p.y - y), Math.hypot(p.x - x2, p.y - y2)) < 1.2)) return;
      jump = { ...fish[Math.floor(Math.random() * fish.length)], x, y, x2, y2, b, k: 0, h: w.level(x, y), h2: w.level(x2, y2) };
      jump.g.visible = true;
      ring(x, y, jump.h, 0.7);
      return;
    }
    const j = jump, k = j.k = Math.min(1, j.k + dt / JUMP);
    j.g.position.set(j.x + (j.x2 - j.x) * k, j.h + (j.h2 - j.h) * k - 0.25 + 1.25 * Math.sin(k * Math.PI), -(j.y + (j.y2 - j.y) * k));
    j.g.rotation.set(0, j.b, Math.cos(k * Math.PI) * 1.0);
    j.tail.rotation.y = Math.sin(t * 20) * 0.5;
    if (k === 1) {
      j.g.visible = false; jump = null; jumps++; wait = 7 + Math.random() * 11;
      ring(j.x2, j.y2, j.h2, 1); ring(j.x2, j.y2, j.h2, 0.8, 0.35);
    }
  }

  return {
    pads, ring,
    freeze(on) { if (padM) padM.visible = flowerM.visible = !on; },         // no lily pads in the ice get jumps() { return jumps; },
    update(dt, t, target, camera) {
      camera.updateMatrixWorld();
      updateGlints(dt, target, camera); updateRings(dt); updatePads(t); updateFish(dt, t, target, camera);
    },
    resize(renderer) { gm.uniforms.uH.value = renderer.getDrawingBufferSize(size).y; },
  };
}
