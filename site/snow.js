// Winter: snow that lies on everything that looks up, and snow that falls. It knows nothing about the island's shape:
// every lit material asks "do I face the sky?" in its shader, so a new layout, a new building or a new tree gets its snow by itself.
// Lying snow costs two reads of a small texture per pixel, falling snow is one draw call that the graphics chip moves alone.
// What moves about (people, animals, robots) or glows stays free of it: bare(material). Rules: style/STYLE.md, Snow.
import * as THREE from 'three';

// amount lying 0 to 1, height of the beach line, sparkle, the season: how far spring is, 0 to 1 (site/spring.js), or autumn, 0 to -1 (site/autumn.js). Shared by all materials, so one change reaches them all.
const LIES = new Float32Array([0, 0, 0, 0]);
// A warm place where no snow stays: x, z, how far it reaches in metres. Set by site/castle.js: somebody lies there.
export const WARM = new Float32Array([0, 0, 0, 0]);
{
  const C = THREE.ShaderChunk;
  C.lights_pars_begin = `#ifndef SNOW_OPEN
      #define SNOW_OPEN 1.0
    #endif
    #ifndef SNOW_SOFT
      #define SNOW_SOFT 0.6
    #endif
    #define SEASONS_HERE
    uniform vec4 snowLies, snowWarm;\n` + C.lights_pars_begin;
  // SNOW_OPEN: how much snow reaches this place, 0 to 1. A material that knows better (under an eave, on a trodden path) defines it.
  C.normal_fragment_maps += `
    // SNOW_SOFT: how much it evens out the faces below; more on the ground, whose flat triangles would show as squares.
    #if defined( OPAQUE ) && ! defined( NO_SNOW ) && ! defined( USE_SKINNING )
      if ( snowLies.x > 0.0 ) {
        vec3 snowAt = - vViewPosition * mat3( viewMatrix ) + cameraPosition;
        float snowUp = inverseTransformDirection( normal, viewMatrix ).y;
        #ifdef USE_NORMALMAP_TANGENTSPACE
          snowUp = mix( snowUp, inverseTransformDirection( nonPerturbedNormal, viewMatrix ).y, 0.55 );   // tiles and stones show through a little
        #endif
        float snowWide = texture2D( cloudMap, snowAt.xz / 41.0 ).r, snowNear = texture2D( cloudMap, snowAt.zx / 6.3 + snowAt.y * 0.03 ).r;
        float snowLump = snowWide * 0.45 + snowNear * 0.55;
        float snowHere = snowLies.x;
        if ( snowWarm.z > 0.0 ) snowHere *= smoothstep( snowWarm.z * 0.8, snowWarm.z * 1.1, distance( snowAt.xz, snowWarm.xy ) + ( snowLump - 0.5 ) * 5.0 );      // the edge of a melted patch is ragged
        float snowEdge = mix( 1.25, 0.52, snowHere ) + ( 0.5 - snowLump ) * 0.55 + ( 1.0 - SNOW_OPEN ) * 0.62 + smoothstep( 0.40, 0.30, snowLump ) * 0.55;      // here and there it lies thin
        float snow = smoothstep( snowEdge - 0.09, snowEdge + 0.09, snowUp );
        snow *= smoothstep( snowLies.y, snowLies.y + 0.45, snowAt.y + ( snowLump - 0.5 ) * 1.6 );      // the waves keep the beach free
        #ifdef SNOW_FROST                                                                             // leaves and grass: paler, with rime on every twig
          float snowGrey = dot( diffuseColor.rgb, vec3( 0.2126, 0.7152, 0.0722 ) );
          diffuseColor.rgb = mix( diffuseColor.rgb, vec3( 0.88, 1.00, 0.92 ) * snowGrey * 0.95 + 0.035, SNOW_FROST * snowHere );
        #endif
        diffuseColor.rgb = mix( diffuseColor.rgb, vec3( 0.88, 0.91, 0.97 ) * ( 0.84 + 0.30 * snowLump ), snow * 0.96 );
        normal = normalize( mix( normal, normalize( nonPerturbedNormal + vec3( viewMatrix[ 0 ].y, viewMatrix[ 1 ].y, viewMatrix[ 2 ].y ) * SNOW_SOFT ), snow * min( 1.0, 0.6 + 0.25 * SNOW_SOFT ) ) );   // soft: it fills joints and rounds what is below
        #ifdef STANDARD
          roughnessFactor = mix( roughnessFactor, 0.9, snow ); metalnessFactor *= 1.0 - snow;
        #endif
        #if NUM_DIR_LIGHTS > 0
          if ( snowLies.z > 0.0 && vViewPosition.z < 26.0 ) {                                              // a few crystals catch the sun
            vec2 snowCell = floor( snowAt.xz * 11.0 );
            float snowDie = fract( sin( dot( snowCell, vec2( 12.9898, 78.233 ) ) ) * 43758.5453 );
            float snowTurn = fract( snowDie * 57.0 + dot( normalize( vViewPosition ), vec3( 9.0, 13.0, 5.0 ) ) );
            float snowDot = smoothstep( 0.32, 0.10, length( fract( snowAt.xz * 11.0 ) - 0.5 ) );
            totalEmissiveRadiance += directionalLights[ 0 ].color * snowLies.z * snow * snowDot * step( 0.965, snowDie ) * smoothstep( 0.75, 1.0, snowTurn ) * smoothstep( 26.0, 9.0, vViewPosition.z );
          }
        #endif
      }
    #endif`;
  for (const lib of ['standard', 'physical', 'lambert', 'phong', 'toon']) THREE.ShaderLib[lib].uniforms.snowLies = { value: LIES }, THREE.ShaderLib[lib].uniforms.snowWarm = { value: WARM };
}

// ---- when: the same for everyone, from the clock, nothing is saved
const DAY = 86400000;
const soft = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
export const WINTER = { months: [11, 0, 1], change: 5 };   // December to February; it settles and melts within this many days
export function winterAt(ms) {                              // how much snow lies on this day, 0 to 1
  const d = new Date(ms), y = d.getUTCFullYear() - (d.getUTCMonth() < 6 ? 1 : 0);
  const from = Date.UTC(y, 11, 1), to = Date.UTC(y + 1, 2, 1);
  return Math.min(soft(from - DAY, from + WINTER.change * DAY, ms), 1 - soft(to, to + WINTER.change * DAY, ms));
}
export function snowfallAt(minutes) {                       // showers of ten to twenty minutes with clear air between them, 0 to 1
  return soft(0.05, 0.75, Math.sin(minutes / 7.3) + 0.55 * Math.sin(minutes / 17.9 + 2) + 0.25 * Math.sin(minutes / 3.1));
}

const BOX = new THREE.Vector3(44, 24, 44);                  // flakes live in a box of this size around you and wrap at its sides
export function createSnow({ scene, renderer, camera, sun, hemi, few }) {
  const N = few ? 900 : 1500, place = new Float32Array(N * 3), look = new Float32Array(N * 2);
  for (let i = 0; i < N; i++) { place.set([Math.random(), Math.random(), Math.random()], i * 3); look.set([Math.random(), i / N], i * 2); }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(place, 3));
  g.setAttribute('look', new THREE.BufferAttribute(look, 2));
  const U = { uTime: { value: 0 }, uFall: { value: 0 }, uScale: { value: 1 }, uMid: { value: new THREE.Vector3() }, uBox: { value: BOX }, uColor: { value: new THREE.Color() } };
  const flakes = new THREE.Points(g, new THREE.ShaderMaterial({
    uniforms: U, transparent: true, depthWrite: false, fog: false,
    vertexShader: `attribute vec2 look; varying float vA; uniform float uTime, uFall, uScale; uniform vec3 uMid, uBox;
      void main() {
        float t = uTime * (0.8 + 0.5 * look.x), a = look.x * 40.0;
        vec3 p = position * uBox + vec3(t * 0.55 + sin(uTime * 0.7 + a) * 0.45, -t * 1.15, t * 0.2 + cos(uTime * 0.55 + a * 1.7) * 0.45);
        p = mod(p - uMid + uBox * 0.5, uBox) - uBox * 0.5;                      // it stays where it is while you walk through it
        vec3 side = 1.0 - smoothstep(0.36, 0.5, abs(p) / uBox);
        vec4 mv = viewMatrix * vec4(p + uMid, 1.0);
        vA = side.x * side.y * side.z * step(look.y, uFall) * smoothstep(1.0, 3.5, -mv.z);
        gl_Position = vA > 0.0 ? projectionMatrix * mv : vec4(2.0, 2.0, 2.0, 1.0);
        gl_PointSize = clamp((0.06 + 0.06 * look.x) * uScale / -mv.z, 1.6, 22.0);
      }`,
    fragmentShader: `varying float vA; uniform vec3 uColor;
      void main() {
        float a = smoothstep(0.5, 0.18, length(gl_PointCoord - 0.5)) * vA * 0.9;
        gl_FragColor = vec4(uColor, a);
        #include <colorspace_fragment>
      }`,
  }));
  flakes.name = 'snowfall'; flakes.frustumCulled = false; flakes.visible = false; flakes.renderOrder = 5;
  scene.add(flakes);
  const WHITE = new THREE.Color('#ffffff'), BOUNCE = new THREE.Color('#b9c4dc'), ahead = new THREE.Vector3();
  const api = {
    set season(v) { LIES[3] = v; },
    flakes, hold: null,                                    // hold: { lies, falls } keeps one weather (a player's own season, tests, pictures); without falls it comes and goes by the clock
    get lies() { return LIES[0]; }, get falls() { return U.uFall.value; },
    // after the sky has set its light. middle: where you look. S: the sky's numbers of this moment
    update(dt, middle, S) {
      const now = Date.now(), lies = api.hold ? api.hold.lies : winterAt(now), falls = (api.hold?.falls ?? snowfallAt(now / 60000)) * (lies > 0.3 ? 1 : 0);
      LIES[0] = lies; LIES[1] = -0.05; LIES[2] = S.moon < 0.035 ? 0.25 : 0.12 * (1 - falls);
      U.uFall.value = falls; flakes.visible = falls > 0.01;
      if (!lies) return;
      hemi.groundColor.lerp(BOUNCE, 0.45 * lies);           // snow throws light back up, under eaves and crowns
      renderer.toneMappingExposure *= 1 + 0.10 * lies;      // and the whole day is brighter
      if (!flakes.visible) return;
      U.uTime.value = (now / 1000) % 36000;
      sun.intensity *= 1 - 0.15 * falls;
      scene.fog.near *= 1 - 0.4 * falls; scene.fog.far *= 1 - 0.45 * falls;
      camera.getWorldDirection(ahead);
      U.uMid.value.copy(camera.position).addScaledVector(ahead, Math.min(16, camera.position.distanceTo(middle)));
      U.uScale.value = renderer.domElement.height / (2 * Math.tan(camera.fov * Math.PI / 360));
      U.uColor.value.copy(scene.fog.color).lerp(WHITE, 0.7);
    },
  };
  return api;
}

// Footprints: every walker leaves a trail that slowly fills up again. One draw call, and only while snow lies.
export function createPrints({ scene, groundAt, snowy, count = 220 }) {
  const shape = new THREE.CircleGeometry(1, 10).rotateX(-Math.PI / 2).scale(0.085, 1, 0.15);
  const mesh = new THREE.InstancedMesh(shape, new THREE.MeshBasicMaterial({ color: '#c0cbe0', transparent: true, blending: THREE.MultiplyBlending, premultipliedAlpha: true, depthWrite: false, fog: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }), count);
  const prints = Array.from({ length: count }, () => ({ age: 1e9 })), steps = new WeakMap(), pose = new THREE.Object3D(), up = new THREE.Vector3(), turn = new THREE.Quaternion(), Y = new THREE.Vector3(0, 1, 0);
  const STEP = 0.62, STAY = 70;                            // metres between two prints, seconds a print is seen
  let next = 0, wait = 0;
  mesh.name = 'footprints'; mesh.frustumCulled = false; mesh.visible = false; mesh.renderOrder = 1;
  scene.add(mesh);
  function put(i) {
    const p = prints[i], k = Math.min(1, Math.max(0, (STAY - p.age) / (STAY * 0.4)));
    if (k > 0) {
      up.set(-(groundAt(p.x + 0.2, p.y) - groundAt(p.x - 0.2, p.y)), 0.4, groundAt(p.x, p.y + 0.2) - groundAt(p.x, p.y - 0.2)).normalize();
      pose.position.set(p.x, groundAt(p.x, p.y) + 0.012, -p.y); pose.quaternion.setFromUnitVectors(Y, up).multiply(turn.setFromAxisAngle(Y, p.yaw));
      pose.scale.setScalar(k);
    } else pose.scale.setScalar(1e-4);
    pose.updateMatrix(); mesh.setMatrixAt(i, pose.matrix); mesh.instanceMatrix.needsUpdate = true;
  }
  for (let i = 0; i < count; i++) put(i);
  return {
    mesh, get shown() { return prints.filter(p => p.age < STAY).length; },
    update(dt, walkers, lies) {
      mesh.visible = lies > 0.5;
      if (!mesh.visible) return;
      for (const w of walkers) {
        const s = steps.get(w), d = s ? Math.hypot(w.x - s.x, w.y - s.y) : 9;
        if (d < STEP) continue;
        const side = s?.side === 1 ? -1 : 1;
        steps.set(w, { x: w.x, y: w.y, side });
        if (d > 3) continue;                               // just arrived, or jumped
        const dx = (w.x - s.x) / d, dy = (w.y - s.y) / d, x = w.x - dy * 0.11 * side, y = w.y + dx * 0.11 * side;
        if (!snowy(x, y) || Math.hypot(x - WARM[0], y + WARM[1]) < WARM[2]) continue;
        Object.assign(prints[next], { x, y, yaw: Math.atan2(dx, -dy), age: 0 });
        put(next); next = (next + 1) % count;
      }
      for (const p of prints) p.age += dt;
      if ((wait -= dt) > 0) return;
      wait = 1;
      prints.forEach((p, i) => { if (p.age > STAY * 0.6 && p.age < STAY + 2) put(i); });
    },
  };
}
