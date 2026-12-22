// One look for all water: the sea here, the lake and river in river.js. Turquoise over sand, blue-green where it is deep,
// painted ripples, lacy foam at the shore, a soft mirror of the sky and glitter toward the sun or moon.
// Cheap on purpose: Lambert light, one small texture painted at start, no extra render passes. Rules: style/STYLE.md, Water.
import * as THREE from 'three';

// seconds, moved by the game and by the Studio
export const WATER_TIME = { value: 0 };
// The deep colour. The light mood sets it (sea.material.color, site/sky.js); the shallows are mixed from it, so the lake follows too.
export const WATER_TINT = { value: new THREE.Color('#4f9fb8') };

// A texture that repeats without a seam. r: soft ripples, g: net of light (as on the floor of a pool), b and a: slope of the ripples.
let ripples = null;
function rippleMap(n = 256) {
  if (ripples) return ripples;
  let seed = 4711;
  const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  const h = new Float32Array(n * n), net = new Float32Array(n * n);
  for (const [cells, amp] of [[6, 0.5], [12, 0.3], [24, 0.2]]) {
    const g = Float32Array.from({ length: cells * cells }, rnd), at = (x, y) => g[(y % cells) * cells + (x % cells)];
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
      const x = i / n * cells, y = j / n * cells, x0 = x | 0, y0 = y | 0, u = x - x0, v = y - y0, a = u * u * (3 - 2 * u), b = v * v * (3 - 2 * v);
      h[j * n + i] += amp * ((at(x0, y0) * (1 - a) + at(x0 + 1, y0) * a) * (1 - b) + (at(x0, y0 + 1) * (1 - a) + at(x0 + 1, y0 + 1) * a) * b);
    }
  }
  const C = 7, pts = Array.from({ length: C * C }, () => [rnd(), rnd()]);
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {        // distance to the border between the two nearest points
    const x = i / n * C, y = j / n * C, cx = x | 0, cy = y | 0;
    let d1 = 9, d2 = 9;
    for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) {
      const p = pts[((cy + dy + C) % C) * C + ((cx + dx + C) % C)], d = Math.hypot(cx + dx + p[0] - x, cy + dy + p[1] - y);
      if (d < d1) { d2 = d1; d1 = d; } else if (d < d2) d2 = d;
    }
    net[j * n + i] = 1 - Math.min(1, (d2 - d1) / 0.42);
  }
  const data = new Uint8Array(n * n * 4), byte = (v) => Math.max(0, Math.min(255, Math.round(v * 255)));
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
    const k = (j * n + i) * 4, sx = h[j * n + (i + 1) % n] - h[j * n + (i + n - 1) % n], sy = h[((j + 1) % n) * n + i] - h[((j + n - 1) % n) * n + i];
    data[k] = byte(h[j * n + i]); data[k + 1] = byte(net[j * n + i]); data[k + 2] = byte(0.5 + sx * 5); data[k + 3] = byte(0.5 + sy * 5);
  }
  const t = ripples = new THREE.DataTexture(data, n, n);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter;
  t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true;
  return t;
}

const LOOK = `
  uniform sampler2D uRipples; uniform float uWaterTime; uniform vec3 uWaterTint;
  vec3 waterGlow = vec3(0.0);                                          // lamp light on the water
  vec2 waterSlope; float waterFoam, waterStill = 1.0;                  // still: 1 in calm water, less in a current
  // p: metres, drift: how far the current has carried the pattern, depth: metres, open: 0 at the shore to 1 far out
  vec3 paintWater(vec2 p, vec2 drift, float depth, float open) {
    float t = uWaterTime;
    vec4 a = texture2D(uRipples, (p - drift) / 17.0 + vec2(t * 0.010, t * 0.006));
    vec2 pb = mat2(0.79, 0.61, -0.61, 0.79) * (p - drift * 1.25);        // turned, so the repeat never lines up
    vec4 b = texture2D(uRipples, pb / 7.3 + vec2(-t * 0.017, t * 0.012));
    vec4 wide = texture2D(uRipples, p / 210.0 + vec2(t * 0.0012, -t * 0.0008));
    float near = 1.0 - smoothstep(0.15, 1.3, length(fwidth(p)));       // from high above only the big shapes stay
    float detail = mix(0.35, 1.0, near);
    waterSlope = ((a.ba - 0.5) * 0.9 + (b.ba - 0.5) * 0.7) * mix(0.7, 1.0, near);
    float lum = dot(uWaterTint, vec3(0.2126, 0.7152, 0.0722));
    vec3 deep = uWaterTint * vec3(0.26, 0.88, 1.0);
    vec3 lagoon = mix(uWaterTint, lum * vec3(0.10, 1.50, 1.32), 0.85) * 1.30;
    vec3 shallow = mix(uWaterTint, lum * vec3(0.42, 1.60, 1.24), 0.88) * 1.62;
    float k = 1.0 - exp(-depth * 0.75);
    vec3 c = mix(shallow, lagoon, smoothstep(0.0, 0.62, k));
    c = mix(c, deep, smoothstep(0.55, 1.0, k) * mix(0.45, 1.0, open));
    c *= 0.86 + 0.30 * wide.r + 0.30 * detail * (a.r + b.r - 1.0);             // big calm patches, then ripples
    vec2 lace = (b.ba - 0.5) * 0.30;
    float net = texture2D(uRipples, p / 8.3 + lace + vec2(t * 0.013, 0.0)).g * texture2D(uRipples, pb / 6.4 - lace - vec2(0.0, t * 0.015)).g;   // light net on the sand, only where it is shallow
    c += shallow * smoothstep(0.14, 0.75, net) * 0.60 * near * waterStill * (1.0 - smoothstep(0.3, 2.6, depth));
    float stroke = smoothstep(0.60, 0.68, a.r * 0.55 + b.r * 0.45);   // a few painted brush strokes on the crests
    c += lagoon * stroke * 0.38 * detail;
    return c;
  }
  vec3 addFoam(vec3 c, float f) { waterFoam = clamp(f, 0.0, 1.0); return mix(c, vec3(1.02, 1.14, 1.12), waterFoam); }
`;

// body: GLSL that sets diffuseColor, run inside the main function. vP is the world position.
export function waterMaterial(id, { attributes = '', varyings = '', vertex = '', uniforms = {}, pars = '', body }) {
  const mat = new THREE.MeshLambertMaterial({ transparent: true });
  mat.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, { uRipples: { value: rippleMap() }, uWaterTime: WATER_TIME, uWaterTint: WATER_TINT }, uniforms);
    sh.vertexShader = `${attributes}\n${varyings}\nvarying vec3 vP;\nuniform float uWaterTime;\n` + sh.vertexShader
      .replace('#include <begin_vertex>', `#include <begin_vertex>\n${vertex}\nvP = (modelMatrix * vec4(transformed, 1.0)).xyz;`);
    sh.fragmentShader = `${varyings}\nvarying vec3 vP;\n${LOOK}\n${pars}\n` + sh.fragmentShader
      .replace('#include <color_fragment>', body)
      .replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance += waterGlow;')
      .replace('#include <normal_fragment_maps>', `
        normal = normalize((viewMatrix * vec4(waterSlope.x * -0.35, 1.0, waterSlope.y * -0.35, 0.0)).xyz);`)
      .replace('#include <opaque_fragment>', `
        #if NUM_DIR_LIGHTS > 0
        {                                                             // glitter: small glints on the way to the sun or moon
          vec3 eye = normalize(vViewPosition), L = directionalLights[0].direction;
          vec3 n = normalize((viewMatrix * vec4(waterSlope.x * -0.75, 1.0, waterSlope.y * -0.75, 0.0)).xyz);
          float s = max(dot(n, normalize(L + eye)), 0.0);
          vec3 sunny = directionalLights[0].color * max(dot(normal, L), 0.0) * RECIPROCAL_PI * diffuseColor.rgb;
          float lit = smoothstep(0.35, 0.95, dot(reflectedLight.directDiffuse, vec3(1.0)) / max(dot(sunny, vec3(1.0)), 1e-4));   // not in the shade
          float glint = smoothstep(0.80, 0.97, pow(s, 60.0)) * 0.42 + pow(s, 26.0) * 0.05;
          outgoingLight += directionalLights[0].color * glint * lit * (1.0 - waterFoam);
        }
        #endif
        #include <opaque_fragment>`)
      .replace('#include <fog_fragment>', `
        #ifdef USE_FOG
          float along = pow(1.0 - abs(dot(normal, normalize(vViewPosition))), 4.0);   // looking along the water you see the sky in it
          gl_FragColor.rgb = mix(gl_FragColor.rgb, fogColor, along * 0.6 * (1.0 - waterFoam * 0.7));
        #endif
        #include <fog_fragment>`);
  };
  mat.customProgramCacheKey = () => 'water-' + id;
  return mat;
}

// The sea bed as a small map: height above the waterline and distance to the shore, both in metres.
function shoreMap(heightAt, level, [x0, y0, x1, y1], step) {
  const w = Math.round((x1 - x0) / step), h = Math.round((y1 - y0) / step), z = new Float32Array(w * h), d = new Float32Array(w * h).fill(1e3);
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) z[j * w + i] = heightAt(x0 + (i + 0.5) * step, y0 + (j + 0.5) * step) - level;
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {          // where the waterline runs between two points, exactly
    const n = j * w + i;
    for (const m of [i + 1 < w ? n + 1 : -1, j + 1 < h ? n + w : -1]) {
      if (m < 0 || (z[n] > 0) === (z[m] > 0)) continue;
      const t = z[n] / (z[n] - z[m]);
      d[n] = Math.min(d[n], t * step); d[m] = Math.min(d[m], (1 - t) * step);
    }
  }
  const D = step * Math.SQRT2, relax = (n, m, c) => { if (d[m] + c < d[n]) d[n] = d[m] + c; };
  for (let j = 1; j < h; j++) for (let i = 1; i < w - 1; i++) { const n = j * w + i; relax(n, n - 1, step); relax(n, n - w, step); relax(n, n - w - 1, D); relax(n, n - w + 1, D); }
  for (let j = h - 2; j >= 0; j--) for (let i = w - 2; i > 0; i--) { const n = j * w + i; relax(n, n + 1, step); relax(n, n + w, step); relax(n, n + w + 1, D); relax(n, n + w - 1, D); }
  const data = new Uint16Array(w * h * 2), half = THREE.DataUtils.toHalfFloat;
  for (let n = 0; n < w * h; n++) { data[2 * n] = half(Math.max(-20, Math.min(20, z[n]))); data[2 * n + 1] = half(Math.min(d[n], 80) * (z[n] > 0 ? -1 : 1)); }
  const t = new THREE.DataTexture(data, w, h, THREE.RGFormat, THREE.HalfFloatType);
  t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true;
  return t;
}

// heightAt(x, y): the ground in layout metres. box: [x0, y0, x1, y1] around the island.
export function makeSea({ heightAt, level, box, step = 1, size = 4600 }) {
  const uShore = { value: shoreMap(heightAt, level, box, step) };
  const mat = waterMaterial('sea', {
    uniforms: { uShore, uBox: { value: new THREE.Vector4(...box) }, uLevel: { value: level } },
    pars: 'uniform sampler2D uShore; uniform vec4 uBox; uniform float uLevel;',
    body: `
      vec2 at = vec2(vP.x, -vP.z), uv = (at - uBox.xy) / (uBox.zw - uBox.xy);
      vec2 shore = texture2D(uShore, clamp(uv, 0.0, 1.0)).rg;
      vec2 past = max(max(uBox.xy - at, at - uBox.zw), 0.0);
      float away = shore.y + length(past);
      float depth = max(0.0, vP.y - uLevel - shore.x);
      vec3 water = paintWater(vP.xz, vec2(0.0), min(depth, 0.25 + max(away, 0.0) * 0.16), smoothstep(8.0, 70.0, away));
      // waves: foam lines that roll in, break up along the beach and run out as lace on the sand
      float t = uWaterTime;
      vec4 n = texture2D(uRipples, vP.xz / 11.0 + vec2(t * 0.012, 0.0)), wide = texture2D(uRipples, vP.xz / 63.0 - vec2(0.0, t * 0.004));
      float lace = texture2D(uRipples, vP.zx / 5.2 + (n.ba - 0.5) * 0.35).g;
      float blur = fwidth(away);
      float roll = (away + (n.r - 0.5) * 2.4 + (wide.r - 0.5) * 7.0) / 6.5 + t * 0.085, f = fract(roll);
      float front = smoothstep(0.0, 0.05 + blur * 0.1, f) * (1.0 - smoothstep(0.07, 0.13 + blur * 0.1, f));
      float trail = smoothstep(0.05, 0.12, f) * (1.0 - smoothstep(0.12, 0.62, f)) * smoothstep(0.45, 0.85, lace);
      float reach = (1.0 - smoothstep(4.0, 13.0, away + (wide.r - 0.5) * 9.0)) * (1.0 - smoothstep(0.6, 3.0, blur));
      float rim = 1.0 - smoothstep(0.25, 0.9 + blur, away + (n.r - 0.5) * 0.9 - 0.25 * sin(t * 0.7 + wide.r * 18.0));
      float foam = (front * 0.75 * smoothstep(0.35, 0.6, n.r + 0.12) + trail * 0.5) * reach + rim * 0.9;
      diffuseColor.rgb = addFoam(water, foam);
      diffuseColor.a = max(mix(0.5, 1.0, smoothstep(0.02, 0.5, depth)), waterFoam * 0.92);`,
  });
  mat.color = WATER_TINT.value;                                      // sky.js sets this colour, and lake and river see it as well
  const sea = new THREE.Mesh(new THREE.PlaneGeometry(size, size).rotateX(-Math.PI / 2), mat);
  sea.name = 'sea'; sea.receiveShadow = true;
  sea.renderOrder = -1;                                              // before smoke and other see-through things, or it paints over them
  sea.position.y = level;
  sea.userData.newShore = () => { uShore.value.dispose(); uShore.value = shoreMap(heightAt, level, box, step); };   // the Studio changed the coast
  return sea;
}
