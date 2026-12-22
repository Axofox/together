// Small living things in the air around your villager: fireflies over the lake and the river at
// dusk (a few stay into the night, and now and then one near the trees),
// thin mist over the water in the morning. One draw call each, and only close to you, so phones keep up.
import * as THREE from 'three';

const rnd = (a, b) => a + Math.random() * (b - a);

// places: { trees: [[x, y]], water: [[x, y, surface, fresh]], groundAt }, fresh = lake or river, not the sea, in island metres (x east, y north)
export function createAir({ scene, renderer, camera, places }) {
  // ---- fireflies
  const N = 34, NEAR = 30, RARE = 5, flies    // RARE: how many of them live away from the water
     = [];
  const pos = new Float32Array(N * 3), glow = new Float32Array(N);
  const fg = new THREE.BufferGeometry();
  fg.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  fg.setAttribute('glow', new THREE.BufferAttribute(glow, 1));
  const fireflies = new THREE.Points(fg, new THREE.ShaderMaterial({
    uniforms: { uScale: { value: 1 } }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false,
    vertexShader: `attribute float glow; varying float vG; uniform float uScale;
      void main() {
        vec4 mv = modelViewMatrix * vec4(position, 1.0);
        vG = glow; gl_Position = projectionMatrix * mv;
        gl_PointSize = clamp(0.6 * uScale / -mv.z, 3.0, 64.0);
      }`,
    fragmentShader: `varying float vG;
      void main() {
        float r = length(gl_PointCoord - 0.5) * 2.0;
        float halo = pow(max(0.0, 1.0 - r), 2.5), core = smoothstep(0.26, 0.08, r);
        gl_FragColor = vec4((vec3(1.0, 0.72, 0.22) * halo * 0.55 + vec3(1.0, 0.95, 0.62) * core) * vG, 1.0);
      }`,
  }));
  fireflies.name = 'fireflies'; fireflies.frustumCulled = false; fireflies.visible = false; fireflies.renderOrder = 4;
  scene.add(fireflies);
  for (let i = 0; i < N; i++) flies.push({ on: false, age: 0, life: 0, a: rnd(0, 6), b: rnd(0, 6) });
  function wake(f, near, wet) {
    f.on = false;
    if (!near.length) return;
    if (wet) {                                                          // low over the water
      const [x, y, s] = near[Math.floor(Math.random() * near.length)];
      Object.assign(f, { x: x + rnd(-2.5, 2.5), y: y + rnd(-2.5, 2.5), h: s + rnd(0.5, 1.9), age: 0, life: rnd(9, 18), on: true });
      f.h = Math.max(f.h, places.groundAt(f.x, f.y) + 0.4);
      return;
    }
    const [tx, ty] = near[Math.floor(Math.random() * near.length)], a = rnd(0, 6.283), r = rnd(1.6, 5);
    f.x = tx + Math.cos(a) * r; f.y = ty + Math.sin(a) * r;
    f.h = places.groundAt(f.x, f.y) + rnd(0.5, 2.1);
    if (!Number.isFinite(f.h) || f.h < 0) return;                      // not out over the sea
    f.age = 0; f.life = rnd(9, 18); f.on = true;
  }

  // ---- mist
  const M = 34, FAR = 62, puffs = [];
  const mg = new THREE.InstancedBufferGeometry();
  mg.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3));
  mg.setIndex([0, 1, 2, 0, 2, 3]);
  const at = new THREE.InstancedBufferAttribute(new Float32Array(M * 4), 4), look = new THREE.InstancedBufferAttribute(new Float32Array(M * 2), 2);
  mg.setAttribute('at', at); mg.setAttribute('look', look);             // at: centre and half width; look: opacity, seed
  const mist = new THREE.Mesh(mg, new THREE.ShaderMaterial({
    uniforms: { uColor: { value: new THREE.Color() }, uTime: { value: 0 } }, transparent: true, depthWrite: false, fog: false,
    vertexShader: `attribute vec4 at; attribute vec2 look; varying vec2 vP; varying vec2 vLook;
      void main() {
        vec4 mv = viewMatrix * vec4(at.xyz, 1.0);
        mv.xyz += position.x * at.w * vec3(1.0, 0.0, 0.0) + position.y * at.w * 0.20 * normalize(viewMatrix[1].xyz);
        vP = position.xy; vLook = vec2(look.x * smoothstep(5.0, 16.0, -mv.z), look.y);     // clears when you stand in it
        gl_Position = projectionMatrix * mv;
      }`,
    fragmentShader: `varying vec2 vP; varying vec2 vLook; uniform vec3 uColor; uniform float uTime;
      void main() {
        float wave = 0.72 + 0.28 * sin(vP.x * 4.0 + vLook.y + uTime * 0.12) * sin(vP.x * 2.3 - vP.y * 2.0 + vLook.y * 2.0);
        float a = smoothstep(1.0, 0.0, length(vP)) * wave * vLook.x;
        gl_FragColor = vec4(uColor, a);
        #include <colorspace_fragment>
      }`,
  }));
  mist.name = 'mist'; mist.frustumCulled = false; mist.visible = false; mist.renderOrder = 3;
  scene.add(mist);
  for (let i = 0; i < M; i++) puffs.push({ on: false, age: 0, life: 0, seed: rnd(0, 6) });
  function rise(p, near, first) {
    p.on = false;
    if (!near.length) return;
    const [x, y, s] = near[Math.floor(Math.random() * near.length)];
    Object.assign(p, { x: x + rnd(-2, 2), y: y + rnd(-2, 2), h: s + rnd(0.6, 1.4), w: rnd(8, 15), life: rnd(16, 28), on: true });
    p.age = first ? rnd(0, p.life) : 0;
  }

  const within = (list, x, y, r) => list.filter(q => Math.hypot(q[0] - x, q[1] - y) < r);
  let nearTrees = [], nearWater = [], nearFresh = [], look1 = 0, time = 0;
  return {
    fireflies, mist, flies, puffs,
    // x, y: your villager. amount of each from the light mood, 0 to 1
    update(dt, x, y, flyAmount, mistAmount, air) {
      time += dt;
      const showFlies = flyAmount > 0.02, showMist = mistAmount > 0.02, started = showMist && !mist.visible;
      fireflies.visible = showFlies; mist.visible = showMist;
      if (!showFlies && !showMist) { look1 = 0; return; }
      if ((look1 -= dt) <= 0) { look1 = 1; nearTrees = showFlies ? within(places.trees, x, y, NEAR) : []; nearWater = showMist ? within(places.water, x, y, FAR) : []; nearFresh = showFlies ? within(places.water, x, y, NEAR).filter(q => q[3]) : []; }
      if (showFlies) {
        flies.forEach((f, i) => {
          f.age += dt;
          if (!f.on || f.age > f.life || Math.hypot(f.x - x, f.y - y) > NEAR + 10) { if (i < N * flyAmount) i % Math.round(N / RARE) ? wake(f, nearFresh, true) : wake(f, nearTrees, false); else f.on = false; }
          if (!f.on) { glow[i] = 0; return; }
          const t = time + f.a * 10, k = f.age / f.life;
          pos[i * 3] = f.x + Math.sin(t * 0.37 + f.a) * 1.1 + Math.sin(t * 0.91 + f.b) * 0.35;
          pos[i * 3 + 1] = f.h + Math.sin(t * 0.53 + f.b) * 0.4;
          pos[i * 3 + 2] = -(f.y + Math.cos(t * 0.31 + f.b) * 1.1 + Math.cos(t * 1.03 + f.a) * 0.3);
          const blink = Math.pow(0.5 + 0.5 * Math.sin(t * 1.5 + f.b * 3), 1.6);           // slow breathing light, each its own rhythm
          glow[i] = Math.min(1, flyAmount * 3) * Math.min(1, k * 6, (1 - k) * 6) * (0.08 + 0.92 * blink);
        });
        fg.attributes.position.needsUpdate = fg.attributes.glow.needsUpdate = true;
        fireflies.material.uniforms.uScale.value = renderer.domElement.height / (2 * Math.tan(camera.fov * Math.PI / 360));
      }
      if (showMist) {
        puffs.forEach((p, i) => {
          p.age += dt;
          if (!p.on || p.age > p.life || Math.hypot(p.x - x, p.y - y) > FAR + 12) rise(p, nearWater, started);
          if (!p.on) { look.setXY(i, 0, 0); return; }
          p.x += dt * 0.22; p.y += dt * 0.08;
          const k = p.age / p.life;
          at.setXYZW(i, p.x, p.h, -p.y, p.w);
          look.setXY(i, 0.55 * mistAmount * Math.sin(Math.PI * k), p.seed);
        });
        at.needsUpdate = look.needsUpdate = true;
        mist.material.uniforms.uColor.value.copy(air).lerp(WHITE, 0.45);
        mist.material.uniforms.uTime.value = time;
      }
    },
  };
}
const WHITE = new THREE.Color('#ffffff');
