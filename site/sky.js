// Light and air: the four light moods, a painted sky (sun, moon, stars, slow clouds), haze that melts the sea
// into the sky, and soft changes between moods. All of it is cheap: one sky dome, one small noise texture,
// no post-processing. Rules: style/STYLE.md, Light and atmosphere.
import * as THREE from 'three';

// The same view curve as our Blender renders (AgX with more contrast), so colours match the renders.
// Plain AgX looks grey and flat next to them. Costs nothing extra: it replaces the tone mapping step.
const CONTRAST = 1.16, SATURATION = 1.08;
{
  const chunk = THREE.ShaderChunk.tonemapping_pars_fragment;
  const agx = chunk.slice(chunk.indexOf('vec3 AgXToneMapping('), chunk.indexOf('vec3 NeutralToneMapping('));
  const look = agx.replace('vec3 AgXToneMapping(', 'vec3 CustomToneMapping(')
    .replace('color = agxDefaultContrastApprox( color );', `color = agxDefaultContrastApprox( color );
      color = pow( max( color, 0.0 ), vec3( ${CONTRAST.toFixed(3)} ) );
      color = mix( vec3( dot( color, vec3( 0.2126, 0.7152, 0.0722 ) ) ), color, ${SATURATION.toFixed(3)} );`);
  THREE.ShaderChunk.tonemapping_pars_fragment = chunk.replace('vec3 CustomToneMapping( vec3 color ) { return color; }', look);
}

// sky: horizon, middle, top. key: sun or moon colour, strength, height, compass. glow: warmth of the sky around
// the sun. haze: how thick the air is. soft: how soft shadow edges are.
export const MOODS = {
  golden: { label: 'Golden', sky: ['#ffd2a0', '#dfb7c6', '#8c9fd0'], key: ['#ffb066', 4.3, 20, 150], fill: ['#8f92f0', 0.8], hemi: ['#c3b2dc', '#7a6a40', 1.0], exp: 1.3,
    glow: ['#ff9d4a', 0.75], cloud: ['#ffe3c4', 0.75], sea: '#5f9fb4', stars: 0, haze: 1.15, soft: 3 },
  day: { label: 'Day', sky: ['#e3eef2', '#a8cdea', '#6a9fd8'], key: ['#fff0d6', 3.5, 48, 135], fill: ['#cfdcff', 0.5], hemi: ['#c4dcf6', '#6c7a48', 1.05], exp: 1.05,
    glow: ['#fff1cf', 0.3], cloud: ['#ffffff', 0.9], sea: '#4f9fb8', stars: 0, haze: 0.8, soft: 2 },
  dusk: { label: 'Dusk', sky: ['#f8b193', '#b394c4', '#56649f'], key: ['#ff9a68', 2.4, 8, -60], fill: ['#8c86d6', 0.7], hemi: ['#a58fd0', '#5e4c48', 0.85], exp: 1.15,
    glow: ['#ff8752', 0.75], cloud: ['#ffb9a4', 0.6], sea: '#5a7ba6', stars: 0.25, haze: 1.2, soft: 3.5 },
  night: { label: 'Night', sky: ['#544f8a', '#302f68', '#171a42'], key: ['#aab4ff', 1.05, 40, 125], fill: ['#7a4fb8', 0.3], hemi: ['#6464ae', '#2a2e44', 0.95], exp: 1.2,
    glow: ['#8f9cff', 0.12], cloud: ['#6563a0', 0.22], sea: '#2c4068', stars: 1, haze: 1, soft: 4 },
};
const WHITE = new THREE.Color('#ffffff');
const CHANGE = 2.4;            // seconds from one mood to the next

// Blender sun (elevation, azimuth) -> Three.js direction (x east, y up, z = -north)
function sunDir(elev, azim, d = 1) {
  const e = elev * Math.PI / 180, a = azim * Math.PI / 180;
  return new THREE.Vector3(Math.cos(e) * Math.sin(a), Math.sin(e), Math.cos(e) * Math.cos(a)).multiplyScalar(d);
}

// soft cloud noise that repeats without a seam, painted once
function cloudMap(n = 256) {
  let seed = 7;
  const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  const sum = new Float32Array(n * n);
  for (const [cells, amp] of [[4, 0.5], [8, 0.27], [16, 0.14], [32, 0.09]]) {
    const g = Float32Array.from({ length: cells * cells }, rnd), at = (x, y) => g[(y % cells) * cells + (x % cells)];
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
      const x = i / n * cells, y = j / n * cells, x0 = x | 0, y0 = y | 0;
      const u = x - x0, v = y - y0, a = u * u * (3 - 2 * u), b = v * v * (3 - 2 * v);
      sum[j * n + i] += amp * ((at(x0, y0) * (1 - a) + at(x0 + 1, y0) * a) * (1 - b) + (at(x0, y0 + 1) * (1 - a) + at(x0 + 1, y0 + 1) * a) * b);
    }
  }
  const t = new THREE.DataTexture(Uint8Array.from(sum, v => v * 255), n, n, THREE.RedFormat);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter;
  t.generateMipmaps = true; t.needsUpdate = true;
  return t;
}

const DOME_VERT = `varying vec3 vDir;
  void main() { vDir = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`;
// Three.js adds fog after tone mapping, so the sky skips tone mapping too: then haze and horizon are the same colour,
// and the hex values in MOODS are what you see.
const DOME_FRAG = `varying vec3 vDir;
  uniform vec3 uLow, uMid, uTop, uGlow, uCloud, uSun, uDisc, uHaze;
  uniform float uGlowAmt, uCloudAmt, uShow, uTime, uMoon;
  uniform sampler2D uNoise;
  void main() {
    vec3 d = normalize(vDir);
    float h = max(d.y, 0.0), s = max(dot(d, uSun), 0.0);
    vec3 col = mix(uLow, uMid, smoothstep(0.0, 0.26, h));
    col = mix(col, uTop, smoothstep(0.16, 0.8, h));
    col = mix(col, uGlow, min(1.0, uGlowAmt * uShow * (0.40 * pow(s, 5.0) + 0.5 * pow(s, 48.0))));
    vec2 uv = d.xz / (h + 0.22);
    float n = texture2D(uNoise, uv * 0.13 + vec2(uTime * 0.0011, uTime * 0.0004)).r * 0.72
            + texture2D(uNoise, uv * 0.41 - vec2(uTime * 0.0007, 0.0)).r * 0.28;
    float body = smoothstep(0.52, 0.68, n) * smoothstep(0.03, 0.16, h);
    vec3 lit = mix(mix(uMid, uCloud, 0.55), uCloud, smoothstep(0.52, 0.72, n));
    float disc = smoothstep(cos(uMoon), cos(uMoon * 0.86), s);
    col = mix(col, uDisc, disc * uShow);
    col = mix(col, lit, body * uCloudAmt);
    col = mix(uHaze, col, smoothstep(0.0, 0.09, d.y));      // the horizon is exactly the haze colour: the sea melts into it
    gl_FragColor = vec4(col, 1.0);
    #include <colorspace_fragment>
  }`;

function starField(count = 420) {
  let seed = 11;
  const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  const pos = [], look = [];
  while (look.length < count * 2) {
    const v = new THREE.Vector3(rnd() * 2 - 1, rnd(), rnd() * 2 - 1);
    if (v.length() > 1 || v.length() < 0.1 || v.normalize().y < 0.06) continue;
    pos.push(v.x * 900, v.y * 900, v.z * 900);
    look.push(0.35 + Math.pow(rnd(), 5) * 0.65, rnd() * 6.28);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('look', new THREE.Float32BufferAttribute(look, 2));
  const m = new THREE.ShaderMaterial({
    uniforms: { uAmt: { value: 0 }, uTime: { value: 0 }, uPx: { value: 1 } }, transparent: true, depthTest: false, depthWrite: false, blending: THREE.AdditiveBlending, fog: false,
    vertexShader: `attribute vec2 look; varying float vA; uniform float uAmt, uTime, uPx;
      void main() {
        vA = uAmt * look.x * (0.8 + 0.2 * sin(uTime * 1.3 + look.y * 7.0)) * smoothstep(0.05, 0.35, position.y / 900.0);
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
        gl_PointSize = (1.6 + 2.0 * look.x) * uPx;
      }`,
    fragmentShader: `varying float vA;
      void main() { float a = smoothstep(0.5, 0.1, length(gl_PointCoord - 0.5)); gl_FragColor = vec4(vec3(1.0, 0.95, 0.86) * a * vA, 1.0); }`,
  });
  const p = new THREE.Points(g, m);
  p.frustumCulled = false; p.renderOrder = -999;
  return p;
}

const lin = (hex) => new THREE.Color(hex);
function numbers(M) {
  return {
    low: lin(M.sky[0]), mid: lin(M.sky[1]), top: lin(M.sky[2]), glow: lin(M.glow[0]), cloud: lin(M.cloud[0]),
    key: lin(M.key[0]), fill: lin(M.fill[0]), hemiSky: lin(M.hemi[0]), hemiGround: lin(M.hemi[1]), sea: lin(M.sea),
    keyI: M.key[1], fillI: M.fill[1], hemiI: M.hemi[2], exp: M.exp, glowAmt: M.glow[1], cloudAmt: M.cloud[1], stars: M.stars, haze: M.haze, soft: M.soft,
  };
}

// The sea mirrors the sky when you look along it, more and more toward the horizon.
export function mirrorSky(mat) {
  mat.onBeforeCompile = (sh) => {
    sh.fragmentShader = sh.fragmentShader.replace('#include <fog_fragment>', `
      #ifdef USE_FOG
        float along = pow(1.0 - abs(dot(normal, normalize(vViewPosition))), 4.0);
        gl_FragColor.rgb = mix(gl_FragColor.rgb, fogColor, along * 0.62);
      #endif
      #include <fog_fragment>`);
  };
  mat.customProgramCacheKey = () => 'mirror-sky';
}

export function createSky({ scene, renderer, camera, sun, fill, hemi }) {
  renderer.toneMapping = THREE.CustomToneMapping;
  const U = Object.fromEntries(['uLow', 'uMid', 'uTop', 'uGlow', 'uCloud', 'uDisc', 'uHaze'].map(k => [k, { value: new THREE.Color() }]));
  Object.assign(U, { uSun: { value: new THREE.Vector3(0, 1, 0) }, uNoise: { value: cloudMap() } });
  for (const k of ['uGlowAmt', 'uCloudAmt', 'uShow', 'uTime', 'uMoon']) U[k] = { value: 0 };
  const dome = new THREE.Mesh(new THREE.SphereGeometry(1000, 32, 20), new THREE.ShaderMaterial({
    uniforms: U, vertexShader: DOME_VERT, fragmentShader: DOME_FRAG, side: THREE.BackSide, depthTest: false, depthWrite: false, fog: false,
  }));
  dome.name = 'sky'; dome.frustumCulled = false; dome.renderOrder = -1000;
  const stars = starField();
  dome.add(stars);
  // the sky stays around whatever camera is looking
  dome.onBeforeRender = (r, s, cam) => { dome.position.setFromMatrixPosition(cam.matrixWorld); dome.updateMatrixWorld(true); dome.modelViewMatrix.multiplyMatrices(cam.matrixWorldInverse, dome.matrixWorld); };
  scene.add(dome);
  scene.background = null;
  scene.fog = new THREE.Fog('#ffffff', 100, 1000);

  const offset = new THREE.Vector3(0, 300, 0), look = new THREE.Vector3(), flat = new THREE.Vector3();
  let name = null, now = null, from = null, to = null, k = 1, turned = true, time = 0;
  function aim(M) {                                          // where the sun (or moon) stands
    U.uSun.value.copy(sunDir(M.key[2], M.key[3]));
    U.uMoon.value = M === MOODS.night ? 0.040 : 0.052;
    offset.copy(sunDir(Math.max(M.key[2], 14), M.key[3], 420));   // keep game shadows from getting endless
    fill.position.copy(sunDir(35, M.key[3] + 170, 420));
    turned = true;
  }
  const api = {
    offset, sea: null,
    get name() { return name; },
    set(next, instant = !name) {
      name = next;
      to = numbers(MOODS[next]);
      if (instant) { now = to; k = 1; aim(MOODS[next]); } else { from = now; k = 0; turned = false; }
      api.update(0, 60);
    },
    // dist: how far the camera is from what it looks at (the air is clear up close, and from high above)
    update(dt, dist) {
      time += dt;
      if (k < 1) {
        k = Math.min(1, k + dt / CHANGE);
        const e = k * k * (3 - 2 * k), mix = {};
        for (const p in to) mix[p] = to[p].isColor ? from[p].clone().lerp(to[p], e) : from[p] + (to[p] - from[p]) * e;
        mix.keyI = e < 0.5 ? from.keyI * (1 - 2 * e) : to.keyI * (2 * e - 1);   // the old sun fades out, the new one fades in
        mix.show = e < 0.5 ? (from.show ?? 1) * (1 - 2 * e) : 2 * e - 1;
        if (e >= 0.5 && !turned) aim(MOODS[name]);
        now = mix;
      }
      const S = now, show = S.show ?? 1;
      sun.color.copy(S.key); sun.intensity = S.keyI; sun.shadow.radius = S.soft;
      fill.color.copy(S.fill); fill.intensity = S.fillI;
      hemi.color.copy(S.hemiSky); hemi.groundColor.copy(S.hemiGround); hemi.intensity = S.hemiI;
      renderer.toneMappingExposure = S.exp;
      if (api.sea) api.sea.material.color.copy(S.sea);
      U.uLow.value.copy(S.low); U.uMid.value.copy(S.mid); U.uTop.value.copy(S.top); U.uGlow.value.copy(S.glow); U.uCloud.value.copy(S.cloud);
      U.uDisc.value.copy(S.key).lerp(WHITE, 0.6);
      U.uGlowAmt.value = S.glowAmt; U.uCloudAmt.value = S.cloudAmt; U.uShow.value = show; U.uTime.value = time;
      stars.visible = S.stars > 0.01;
      stars.material.uniforms.uAmt.value = S.stars; stars.material.uniforms.uTime.value = time; stars.material.uniforms.uPx.value = renderer.getPixelRatio();
      // haze: warmer when you look toward the sun, thinner when you look from far above
      camera.getWorldDirection(look).setY(0).normalize();
      const toward = Math.max(0, look.dot(flat.copy(U.uSun.value).setY(0).normalize()));
      scene.fog.color.copy(S.low).lerp(S.glow, 0.45 * S.glowAmt * show * toward ** 4);
      U.uHaze.value.copy(scene.fog.color);
      scene.fog.near = 45 / S.haze + dist * 1.1;
      scene.fog.far = 820 / S.haze + dist * 1.6;
    },
  };
  return api;
}
