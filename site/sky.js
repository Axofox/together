// Light and air: five light moods, a slow day that is the same for everyone, a painted sky (sun, moon, stars, slow
// clouds) with cloud shadows on the ground, haze that melts the sea into the sky, and soft changes between moods. All of it is cheap: one sky dome, one small noise texture,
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

// Cloud shadows: every lit material dims the sun (light 0) with the cloud noise at its place on the island.
// CLOUD: drift x, drift z, strength, 1 / size in metres. Shared by all materials, so one change moves them all.
const CLOUD = new Float32Array([0, 0, 0, 1 / 170]);
const NOISE = cloudMap();
// The shadow of something with wings, high above the island: x, z, direction it flies to, half its span in metres (0: nothing there). Set by site/castle.js.
export const PASSING = new Float32Array([0, 0, 0, 0]);
{
  const C = THREE.ShaderChunk, put = (chunk, from, to) => { if (!C[chunk].includes(from)) console.error('sky.js: Three.js changed, cloud shadows are off'); C[chunk] = C[chunk].replace(from, to); };
  put('lights_pars_begin', 'uniform bool receiveShadow;', 'uniform bool receiveShadow;\nuniform sampler2D cloudMap; uniform vec4 cloudMove, passing;');
  put('lights_fragment_begin', 'getDirectionalLightInfo( directionalLight, directLight );', `getDirectionalLightInfo( directionalLight, directLight );
    #if UNROLLED_LOOP_INDEX == 0
      if ( cloudMove.z > 0.0 ) {
        vec3 cloudAt = - vViewPosition * mat3( viewMatrix ) + cameraPosition;
        directLight.color *= 1.0 - cloudMove.z * smoothstep( 0.48, 0.60, texture2D( cloudMap, cloudAt.xz * cloudMove.w + cloudMove.xy ).r );
      }
      if ( passing.w > 0.0 ) {                                                      // body, neck and tail in one, two wings with a scalloped rear edge
        vec2 passAt = ( ( - vViewPosition * mat3( viewMatrix ) + cameraPosition ).xz - passing.xy ) / passing.w;
        if ( dot( passAt, passAt ) < 1.7 ) {
          float passS = sin( passing.z ), passC = cos( passing.z ), passX = abs( passAt.x * passC - passAt.y * passS ), passY = passAt.x * passS + passAt.y * passC;
          float passBody = smoothstep( 0.03, -0.03, passX - 0.15 * sqrt( max( 0.0, 1.0 - passY * passY * ( passY > 0.0 ? 1.3 : 0.75 ) ) ) );
          float passWing = smoothstep( 1.0, 0.92, passX ) * smoothstep( 0.04, -0.03, passY - 0.26 + 0.35 * abs( passX - 0.38 ) ) * smoothstep( -0.05, 0.03, passY + 0.42 - 0.40 * passX + 0.10 * abs( sin( passX * 9.4 ) ) );
          directLight.color *= 1.0 - 0.95 * max( passBody, passWing );
        }
      }
    #endif`);
  for (const lib of ['standard', 'physical', 'lambert', 'phong', 'toon']) Object.assign(THREE.ShaderLib[lib].uniforms, { cloudMap: { value: NOISE }, cloudMove: { value: CLOUD }, passing: { value: PASSING } });
}

// sky: horizon, middle, top. key: sun or moon colour, strength, height, compass. glow: warmth of the sky around
// the sun. haze: how thick the air is. soft: how soft shadow edges are.
// shade: how dark cloud shadows are. mist, flies: morning mist and fireflies (site/air.js).
export const MOODS = {
  morning: { label: 'Morning', sky: ['#ffdcc6', '#cdd0e8', '#8db3de'], key: ['#ffcf9e', 3.0, 12, 110], fill: ['#a9b8f0', 0.7], hemi: ['#c2cbea', '#6f7350', 1.05], exp: 1.2,
    glow: ['#ffb98a', 0.6], cloud: ['#ffeadf', 0.7], sea: '#6fa6ba', stars: 0, haze: 1.5, soft: 3, shade: 0.22, mist: 1, flies: 0 },
  golden: { label: 'Golden', sky: ['#ffd2a0', '#dfb7c6', '#8c9fd0'], key: ['#ffb066', 4.3, 20, 150], fill: ['#8f92f0', 0.8], hemi: ['#c3b2dc', '#7a6a40', 1.0], exp: 1.3,
    glow: ['#ff9d4a', 0.75], cloud: ['#ffe3c4', 0.75], sea: '#5f9fb4', stars: 0, haze: 1.15, soft: 3, shade: 0.42, mist: 0, flies: 0 },
  day: { label: 'Day', sky: ['#e3eef2', '#a8cdea', '#6a9fd8'], key: ['#fff0d6', 3.5, 42, 135], fill: ['#cfdcff', 0.5], hemi: ['#c4dcf6', '#6c7a48', 1.05], exp: 1.05,
    glow: ['#fff1cf', 0.3], cloud: ['#ffffff', 0.9], sea: '#4f9fb8', stars: 0, haze: 0.8, soft: 2, shade: 0.55, mist: 0, flies: 0 },
  dusk: { label: 'Dusk', sky: ['#f8b193', '#b394c4', '#56649f'], key: ['#ff9a68', 2.4, 8, 178], fill: ['#8c86d6', 0.7], hemi: ['#a58fd0', '#5e4c48', 0.85], exp: 1.15,
    glow: ['#ff9560', 0.6], cloud: ['#ffb9a4', 0.6], sea: '#5a7ba6', stars: 0.25, haze: 1.2, soft: 3.5, shade: 0.12, mist: 0, flies: 1 },
  night: { label: 'Night', sky: ['#544f8a', '#302f68', '#171a42'], key: ['#aab4ff', 1.05, 40, 125], fill: ['#7a4fb8', 0.3], hemi: ['#6464ae', '#2a2e44', 0.95], exp: 1.2,
    glow: ['#8f9cff', 0.12], cloud: ['#6563a0', 0.22], sea: '#2c4068', stars: 1, haze: 1, soft: 4, shade: 0, mist: 0.2, flies: 0.4, moon: true },
};
// One island day in real minutes. It runs on the clock, so every friend sees the same time of day.
// Between two different moods the light changes slowly; the sun travels, only sun and moon swap by fading.
export const DAY_MINUTES = 48;
const DAY = [[2, 'morning'], [6, 'morning'], [10, 'day'], [22, 'day'], [27, 'golden'], [34, 'golden'], [37, 'dusk'], [39, 'dusk'], [42, 'night'], [48, 'night'], [50, 'morning']];
export function dayAt(minutes) {               // -> [mood, next mood, how far between them]
  let m = ((minutes % DAY_MINUTES) + DAY_MINUTES) % DAY_MINUTES;
  if (m < DAY[0][0]) m += DAY_MINUTES;
  const i = DAY.findIndex((d, j) => m >= d[0] && m < DAY[j + 1][0]), [t0, a] = DAY[i], [t1, b] = DAY[i + 1], u = (m - t0) / (t1 - t0);
  return [a, b, u * u * (3 - 2 * u)];
}
const WHITE = new THREE.Color('#ffffff');
const CHANGE = 2.4;            // seconds from one mood to the next

// Blender sun (elevation, azimuth) -> Three.js direction (x east, y up, z = -north)
function sunDir(elev, azim, d = 1, out = new THREE.Vector3()) {
  const e = elev * Math.PI / 180, a = azim * Math.PI / 180;
  return out.set(Math.cos(e) * Math.sin(a), Math.sin(e), Math.cos(e) * Math.cos(a)).multiplyScalar(d);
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
    col = mix(col, uGlow, min(1.0, uGlowAmt * uShow * (0.40 * pow(s, 5.0) + 0.6 * pow(s, 90.0))));
    vec2 uv = d.xz / (h + 0.22);
    float n = texture2D(uNoise, uv * 0.13 + vec2(uTime * 0.0011, uTime * 0.0004)).r * 0.72
            + texture2D(uNoise, uv * 0.41 - vec2(uTime * 0.0007, 0.0)).r * 0.28;
    float body = smoothstep(0.52, 0.68, n) * smoothstep(0.03, 0.16, h);
    vec3 lit = mix(mix(uMid, uCloud, 0.55), uCloud, smoothstep(0.52, 0.72, n));
    float disc = smoothstep(cos(uMoon), cos(uMoon * 0.6), s);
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
    look.push(0.5 + Math.pow(rnd(), 4) * 0.5, rnd() * 6.28);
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
        gl_PointSize = (1.9 + 2.2 * look.x) * uPx;
      }`,
    fragmentShader: `varying float vA;
      void main() { float a = smoothstep(0.5, 0.1, length(gl_PointCoord - 0.5)); gl_FragColor = vec4(vec3(1.0, 0.95, 0.86) * a * vA, 1.0); }`,
  });
  const p = new THREE.Points(g, m);
  p.frustumCulled = false; p.renderOrder = -999;
  return p;
}

// out = a blended toward b. fade: the first sun goes down to nothing before the next one comes up somewhere else.
function blend(out, a, b, e, fade) {
  for (const p in b) {
    if (b[p].isColor) (out[p] ??= new THREE.Color()).copy(a[p]).lerp(b[p], e);
    else out[p] = a[p] + (b[p] - a[p]) * e;
  }
  if (fade) {
    const h = e < 0.5 ? a : b, w = Math.abs(1 - 2 * e);
    out.keyI = h.keyI * w; out.show = h.show * w; out.el = h.el; out.az = h.az; out.moon = h.moon;
  }
  return out;
}
const lin = (hex) => new THREE.Color(hex);
function numbers(M) {
  return {
    low: lin(M.sky[0]), mid: lin(M.sky[1]), top: lin(M.sky[2]), glow: lin(M.glow[0]), cloud: lin(M.cloud[0]),
    key: lin(M.key[0]), fill: lin(M.fill[0]), hemiSky: lin(M.hemi[0]), hemiGround: lin(M.hemi[1]), sea: lin(M.sea),
    keyI: M.key[1], fillI: M.fill[1], hemiI: M.hemi[2], exp: M.exp, glowAmt: M.glow[1], cloudAmt: M.cloud[1], stars: M.stars, haze: M.haze, soft: M.soft,
    shade: M.shade, mist: M.mist, flies: M.flies, show: 1, el: M.key[2], az: M.key[3], moon: M.moon ? 0.030 : 0.040,
  };
}

export function createSky({ scene, renderer, camera, sun, fill, hemi }) {
  renderer.toneMapping = THREE.CustomToneMapping;
  const U = Object.fromEntries(['uLow', 'uMid', 'uTop', 'uGlow', 'uCloud', 'uDisc', 'uHaze'].map(k => [k, { value: new THREE.Color() }]));
  Object.assign(U, { uSun: { value: new THREE.Vector3(0, 1, 0) }, uNoise: { value: NOISE } });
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
  const STATE = Object.fromEntries(Object.entries(MOODS).map(([n, M]) => [n, numbers(M)]));
  const mixed = {}, dayNow = {};
  let name = null, mood = null, now = null, from = null, k = 1, time = 0, look2 = 0;
  function dayState(dt) {                                    // the light of this minute; twice a second is plenty
    if ((look2 -= dt) <= 0) {
      const [a, b, e] = dayAt(api.minutes());
      blend(dayNow, STATE[a], STATE[b], e, !!MOODS[a].moon !== !!MOODS[b].moon);
      look2 = 0.5; say(e < 0.5 ? a : b);
    }
    return dayNow;
  }
  function say(m) { if (m !== mood) { mood = m; api.onMood?.(m); } }
  const api = {
    offset, sea: null, onMood: null,
    minutes: () => Date.now() / 60000,
    get name() { return name; }, get mood() { return mood; }, get state() { return now; },
    // next: a mood, or 'auto' for the island's own day
    set(next, instant = !name) {
      if (instant) k = 1; else { from = blend({}, now, now, 0); k = 0; }
      name = next; look2 = 0;
      if (next !== 'auto') say(next);
      api.update(0, 60);
    },
    // dist: how far the camera is from what it looks at (the air is clear up close, and from high above)
    update(dt, dist) {
      time += dt;
      const goal = name === 'auto' ? dayState(dt) : STATE[name];
      now = goal;
      if (k < 1) {
        k = Math.min(1, k + dt / CHANGE);
        now = k < 1 ? blend(mixed, from, goal, k * k * (3 - 2 * k), true) : goal;
      }
      const S = now, show = S.show;
      sunDir(S.el, S.az, 1, U.uSun.value);
      sunDir(Math.max(S.el, 14), S.az, 420, offset);         // keep game shadows from getting endless
      sunDir(35, S.az + 170, 420, fill.position);
      U.uMoon.value = S.moon;
      CLOUD[0] = time * 0.011; CLOUD[1] = time * 0.004; CLOUD[2] = S.shade * show;
      sun.color.copy(S.key); sun.intensity = S.keyI; sun.shadow.radius = S.soft;
      fill.color.copy(S.fill); fill.intensity = S.fillI;
      hemi.color.copy(S.hemiSky); hemi.groundColor.copy(S.hemiGround); hemi.intensity = S.hemiI;
      renderer.toneMappingExposure = S.exp;
      if (api.sea) api.sea.material.color.copy(S.sea);
      U.uLow.value.copy(S.low); U.uMid.value.copy(S.mid); U.uTop.value.copy(S.top); U.uGlow.value.copy(S.glow); U.uCloud.value.copy(S.cloud);
      U.uDisc.value.copy(S.key).lerp(WHITE, 0.75);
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
