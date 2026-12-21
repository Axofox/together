// Material kit: painted textures with depth, plus one shared aging layer (style/STYLE.md, section 6).
// Textures come from tools/material_kit.py and tools/rock_bake.py. Clean and aged use the same images:
// dust, dirt, worn edges, moss and patina are added in the shader, with a strength from 0 to 1.
import * as THREE from 'three';

// metres = size of one texture tile. The rest tunes the aging layer:
// dirt, dust, wear = colours (linear), dustK / wearK / moss = how much, dents = uneven surface when aged (default .35),
// special = 1 chips, 2 patina, 3 dry grass, 4 water, 5 round rock.
export const KIT = {
  wood:    { metres: 1.2, dirt: [.060, .038, .022], dust: [.50, .42, .31], wear: [.55, .38, .23], dustK: .45, wearK: .6, moss: .35 },
  stone:   { metres: 1.6, dirt: [.075, .048, .028], dust: [.50, .44, .34], wear: [.62, .57, .49], dustK: .40, wearK: .7, moss: .95 },
  plaster: { metres: 2.4, dirt: [.20, .135, .08], dust: [.55, .46, .34], wear: [.52, .38, .26], dustK: .40, wearK: .8, moss: .25, special: 1 },
  tiles:   { metres: 1.6, dirt: [.060, .038, .024], dust: [.52, .42, .30], wear: [.72, .38, .22], dustK: .35, wearK: .6, moss: .85 },
  grass:   { metres: 1.8, dirt: [.10, .065, .03], dust: [.5, .42, .28], wear: [.3, .3, .1], dustK: .08, wearK: 0, moss: 0, special: 3 },
  paper:   { metres: 1.0, dirt: [.36, .22, .10], dust: [.55, .46, .34], wear: [.36, .22, .11], dustK: .20, wearK: .9, moss: 0 },
  copper:  { metres: 1.0, dirt: [.07, .05, .035], dust: [.52, .44, .33], wear: [.95, .52, .28], dustK: .60, wearK: .5, dents: 1, moss: 0, metal: 1, special: 2 },
  water:   { metres: 2.0, dirt: [.05, .08, .02], dust: [.5, .5, .3], wear: [0, 0, 0], dustK: 0, wearK: 0, moss: 0, special: 4 },
  rock:    { metres: 1.0, dirt: [.075, .048, .028], dust: [.50, .44, .34], wear: [.62, .57, .49], dustK: .35, wearK: 0, moss: .95, special: 5 },
};

const loader = new THREE.TextureLoader(), cache = new Map();
function tex(file, colour) {
  if (!cache.has(file)) {
    cache.set(file, loader.loadAsync('./assets/materials/' + file).then((t) => {
      t.wrapS = t.wrapT = THREE.RepeatWrapping;
      t.anisotropy = 4;
      if (colour) t.colorSpace = THREE.SRGBColorSpace;
      return t;
    }));
  }
  return cache.get(file);
}

const AGING = /* glsl */`
  uniform sampler2D uNoise;
  uniform float uAge, uGround, uDustK, uWearK, uMoss, uSpecial, uDents;
  uniform vec3 uDirt, uDust, uWear;
  varying vec3 vKitPos, vKitUp;
  varying vec4 vFace;                                  // metres across and up on this face, and the face's size
  float ageCover = 0.0, agePatina = 0.0;
  vec4 ageNoise(vec2 p) { return texture2D(uNoise, p); }
  vec4 ageAt(vec2 side, vec3 up, float s, float o) {     // round things blend three directions, so no line shows where they meet
    if (uSpecial < 1.5 || (uSpecial > 2.5 && uSpecial < 4.5)) return ageNoise(side * s + o);
    vec3 w = pow(abs(up), vec3(4.0)); w /= w.x + w.y + w.z;
    return ageNoise(vKitPos.zy * s + o) * w.x + ageNoise(vKitPos.xz * s + o) * w.y + ageNoise(vKitPos.xy * s + o) * w.z;
  }`;

const AGE_COLOUR = /* glsl */`
  float ageH = texture2D(roughnessMap, vRoughnessMapUv).b;            // height: gaps are low
  if (uSpecial > 3.5 && uSpecial < 4.5) diffuseColor.rgb = mix(vec3(.012, .16, .20), vec3(.10, .46, .46), smoothstep(.35, .85, ageH));
  diffuseColor.rgb = max(vec3(0.0), mix(vec3(dot(diffuseColor.rgb, vec3(.3, .59, .11))), diffuseColor.rgb, 1.22)) * .80;   // the game's light is brighter and paler than the bake
  if (uAge > 0.0) {
    vec3 up = normalize(vKitUp);
    vec2 side = abs(up.y) > .72 ? vKitPos.xz : vec2(abs(up.x) > abs(up.z) ? vKitPos.z : vKitPos.x, vKitPos.y);
    float mid = ageAt(side, up, .42, 0.0).r, big = ageAt(side, up, .31, .37).g, fine = ageAt(side, up, .6, 0.0).b;
    float tall = vKitPos.y - uGround;
    vec3 c = diffuseColor.rgb;
    float a = min(1.0, uAge * 1.25);                                     // full dirt a little before the end of the slider
    if (uSpecial > .5 && uSpecial < 1.5) {                              // plaster: chips show the clay below
      float spot = ageNoise(side * .27 + .11).r * .6 + ageNoise(side * .9 + .5).r * .4;
      float edgeNear = 1.0 - smoothstep(0.0, .5, min(tall, min(vFace.x, vFace.z - vFace.x)));
      float cut = mix(1.1, .64 - .08 * edgeNear, min(1.0, a * 1.15));
      float chip = smoothstep(cut, cut + .012, spot), rim = smoothstep(cut - .03, cut, spot) * (1.0 - chip);
      c = mix(c * (1.0 - .35 * rim), mix(vec3(.24, .15, .09), vec3(.44, .30, .20), fine), chip);
    }
    if (uSpecial > 2.5 && uSpecial < 3.5) {                              // grass: dry and bare patches
      c = mix(c, mix(vec3(.17, .11, .04), vec3(.50, .40, .17), ageH), smoothstep(.58, .82, big) * .8 * a);
      c = mix(c, uDirt * (.7 + fine), smoothstep(.70, .86, mid * .6 + big * .4) * .85 * a);
    }
    if (uSpecial > 3.5 && uSpecial < 4.5) {                                                // water: murky, algae
      c = mix(c, c * vec3(.75, .72, .34), .8 * a);
      agePatina = smoothstep(.62, .68, big * .5 + mid * .5) * a;
      c = mix(c, mix(vec3(.07, .12, .02), vec3(.24, .31, .08), fine), agePatina);
    }
    float gap = (1.0 - smoothstep(.12, .60, ageH)) * mix(.55, 1.0, mid) * .85 * a;
    if (uSpecial < 2.5 || uSpecial > 4.5) {
      c = mix(c, uDirt, gap);
      c *= mix(vec3(1.0), vec3(.52, .44, .35), smoothstep(.45, .80, big) * .8 * a);                 // blotches
      float grime = smoothstep(.10, .85, (1.0 - smoothstep(0.0, 1.3, tall)) * (.40 + mid * 1.1)) * .85 * a;   // rises from the ground
      c = mix(c, uDirt, grime);
      float wall = 1.0 - smoothstep(.2, .6, abs(up.y));
      float streak = smoothstep(.52, .82, ageNoise(vec2(side.x * .30, side.y * .10)).a) * wall * .55 * a;     // rain
      c = mix(c, uDirt, streak);
      float e = min(min(vFace.x, vFace.z - vFace.x), min(vFace.y, vFace.w - vFace.y));
      float wear = (1.0 - smoothstep(.0, .035, e - .025 * mid)) * smoothstep(.42, .60, mid) * uWearK * a;
      c = mix(c, uWear, wear);
      ageCover = max(gap, grime);
    }
    if (uSpecial > 1.5 && uSpecial < 2.5) {                              // copper: tarnish, green patina, rust from the iron rivets, scratches
      vec2 q = vRoughnessMapUv;
      float wet = (1.0 - smoothstep(.25, .5, ageH)) * .10 + smoothstep(.62, .85, ageH) * .12;
      c *= mix(vec3(1.0), mix(vec3(.62, .52, .47), vec3(.30, .21, .17), smoothstep(.35, .75, big)), a);
      vec2 cell = vec2(fract(q.x * 6.0) - .5, fract(.955 - q.y));   // below each rivet
      float run = (1.0 - smoothstep(.02, .16 + .12 * mid, abs(cell.x + (fine - .5) * .12))) * (1.0 - smoothstep(.0, .12 + .34 * mid, cell.y));
      float rust = max(run * .8, smoothstep(.56, .80, mid * .55 + fine * .2 + wet)) * smoothstep(.2, .5, mid + .1) * a;
      c = mix(c, mix(vec3(.16, .045, .014), vec3(.42, .15, .045), fine), rust * .6);
      agePatina = smoothstep(.56, .74, (1.0 - mid) * .5 + big * .4 + wet) * .65 * a;
      c = mix(c, mix(vec3(.10, .28, .23), vec3(.32, .55, .45), fine), agePatina);
      float scratch = smoothstep(.93, .985, ageNoise(vec2(q.x * 1.66667 + q.y * .5, q.y * .22 - q.x * .33333)).a) * (1.0 - agePatina) * a;
      c = mix(c, uWear, scratch * .55);
      agePatina = max(agePatina, rust * .9);
      float film = smoothstep(.30, .80, mid * .6 + fine * .3) * .60 * a;    // a thin dusty film, also on the sides
      c = mix(c, uDust * .7, film);
      ageCover = max(ageCover, film);
    }
    float moss = smoothstep(.42, .60, up.y * .32 + mid * .40 + (.6 - ageH) * .34 + big * .10) * uMoss * a;
    c = mix(c, mix(vec3(.045, .080, .010), vec3(.20, .27, .035), fine), moss);
    float dust = smoothstep(.25, .95, up.y) * mix(.2, 1.0, smoothstep(.40, .80, mid * .8 + fine * .25)) * uDustK * a * (1.0 - .8 * moss);
    c = mix(c, uDust, dust);
    ageCover = max(ageCover, max(moss, dust));
    diffuseColor.rgb = c;
  }`;

/** One kit material. group = { age: {value}, ground: {value} } is shared by everything that ages together. */
export async function kitMaterial(name, group, env) {
  const K = KIT[name];
  const [map, normalMap, orm, noise] = await Promise.all([
    tex(name + '_color.webp', true), tex(name + '_normal.webp'), tex(name + '_orm.webp'), tex('aging.png')]);
  const m = new THREE.MeshStandardMaterial({
    map, normalMap, roughnessMap: orm, aoMap: orm, metalness: K.metal || 0, envMap: env,
    envMapIntensity: K.metal || name === 'water' ? 1 : .2,
  });
  m.name = 'kit-' + name;
  const u = {
    uNoise: { value: noise }, uAge: group.age, uGround: group.ground,
    uDustK: { value: K.dustK }, uWearK: { value: K.wearK }, uMoss: { value: K.moss }, uSpecial: { value: K.special || 0 }, uDents: { value: K.dents ?? .35 },
    uDirt: { value: new THREE.Vector3(...K.dirt) }, uDust: { value: new THREE.Vector3(...K.dust) }, uWear: { value: new THREE.Vector3(...K.wear) },
  };
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, u);
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', '#include <common>\nattribute vec4 face;\nvarying vec3 vKitPos, vKitUp;\nvarying vec4 vFace;')
      .replace('#include <project_vertex>', `#include <project_vertex>
        vKitPos = (modelMatrix * vec4(transformed, 1.0)).xyz;
        vKitUp = mat3(modelMatrix) * objectNormal;
        vFace = face;`);
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', '#include <common>\n' + AGING)
      .replace('#include <color_fragment>', '#include <color_fragment>\n' + AGE_COLOUR)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
        #ifdef USE_NORMALMAP_TANGENTSPACE
          if (uAge > 0.0) {                                            // dents and uneven patches
            vec2 q = vRoughnessMapUv * .66667; float e = .012;
            float o = ageNoise(q).g * 1.4 + ageNoise(q * 2.0).r * .5;
            vec2 dent = vec2(ageNoise(q + vec2(e, 0.0)).g * 1.4 + ageNoise((q + vec2(e, 0.0)) * 2.0).r * .5, ageNoise(q + vec2(0.0, e)).g * 1.4 + ageNoise((q + vec2(0.0, e)) * 2.0).r * .5) - o;
            normal = normalize(normal - tbn * vec3(dent * 3.0 * uDents * uAge, 0.0));
          }
        #endif`)
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor = max(roughnessFactor, .9 * max(ageCover, agePatina * (uSpecial > 3.5 && uSpecial < 4.5 ? .5 : 1.0)));\nif (uSpecial > 1.5 && uSpecial < 2.5) roughnessFactor = max(roughnessFactor, mix(.2, .42, uAge));')
      .replace('#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\nmetalnessFactor *= 1.0 - max(ageCover, agePatina);');
  };
  m.customProgramCacheKey = () => 'kit';
  return m;
}

/** A small sky for shiny things to reflect: the light mood's sky colours above, ground below, the sun as a hot spot. */
export function skyEnvironment(renderer, mood, sunDirection) {
  const s = new THREE.Scene(), col = (c) => new THREE.Color(c);
  const ball = new THREE.Mesh(new THREE.SphereGeometry(50, 32, 16), new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false,
    uniforms: {
      h: { value: col(mood.sky[0]) }, m: { value: col(mood.sky[1]) }, t: { value: col(mood.sky[2]) },
      g: { value: col('#5b6a3e').multiplyScalar(.6) }, k: { value: col(mood.key[0]).multiplyScalar(mood.key[1] * 3) },
      d: { value: sunDirection.clone().normalize() },
    },
    vertexShader: 'varying vec3 p; void main() { p = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: `varying vec3 p; uniform vec3 h, m, t, g, k, d;
      void main() {
        vec3 n = normalize(p);
        vec3 c = n.y > 0.0 ? mix(mix(h, m, smoothstep(0.0, .45, n.y)), t, smoothstep(.4, 1.0, n.y)) : mix(h * .55, g, smoothstep(0.0, .35, -n.y));
        gl_FragColor = vec4(c + k * smoothstep(.965, .99, dot(n, d)), 1.0);
      }`,
  }));
  s.add(ball);
  const gen = new THREE.PMREMGenerator(renderer), rt = gen.fromScene(s, .02);
  gen.dispose(); ball.geometry.dispose(); ball.material.dispose();
  return rt;                                            // .texture is the reflection, dispose() when the mood changes
}
