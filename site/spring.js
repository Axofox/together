// Spring: apple trees and golden bushes in blossom, petals that drift down and lie in the grass, tulips, daffodils and crocuses, fresh green.
// The same for everyone, from the clock, nothing is saved. How far spring is (0 to 1) reaches every material as snowLies.w (site/snow.js):
// the ground turns fresher (site/materials.js), the leaves too, and twig by twig the apple trees open (site/trees.js). The flowers: site/flowers.js.
import * as THREE from 'three';

const DAY = 86400000;
const soft = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
export const SPRING = { from: [2, 3], full: 10, to: [5, 1], fades: 6 };      // 3 March, when the snow is nearly gone, full bloom ten days later; over in the first days of June
export function springAt(ms) {                              // 0 to 1
  const y = new Date(ms).getUTCFullYear(), from = Date.UTC(y, ...SPRING.from), to = Date.UTC(y, ...SPRING.to);
  return Math.min(soft(from, from + SPRING.full * DAY, ms), 1 - soft(to, to + SPRING.fades * DAY, ms));
}

const FALL = 16, LIE = 90, REACH = 3.4;                       // petals in the air and on the ground for each tree, metres around the trunk
const PINK = ['#fff0ea', '#ffd6dc', '#f9b6c4'].map(c => new THREE.Color(c));

// trees(): the places of all apple trees that stand and are full grown, [{ x, y, scale: [s] }]. groundAt(x, y): what a petal comes to lie on
export function createSpring({ scene, renderer, camera, trees, groundAt }) {
  const U = { uTime: { value: 0 }, uScale: { value: 1 }, uSpring: { value: 0 }, uLight: { value: new THREE.Color() } };
  const air = new THREE.Points(new THREE.BufferGeometry(), new THREE.ShaderMaterial({
    uniforms: U, transparent: true, depthWrite: false, fog: false,
    vertexShader: `attribute vec4 way; varying float vA; varying float vTurn; varying float vTone; uniform float uTime, uScale, uSpring;
      void main() {                                          // way: height of the fall, how long a round takes, a random number, which petals come first
        float round = uTime / way.y + way.z, k = fract(round), down = min(1.0, k / 0.8), a = way.z * 40.0 + floor(round) * 2.4;
        vec3 p = position + vec3(cos(a) * 0.5, 0.0, sin(a) * 0.5) * (1.0 - down);
        p.y += way.x * (1.0 - down);
        float swing = (1.0 - down) * smoothstep(0.0, 0.1, down);
        p.xz += vec2(sin(uTime * 1.3 + a), cos(uTime * 1.05 + a * 1.7)) * 0.30 * swing - vec2(1.5, 0.5) * (1.0 - down);      // the wind carries it over to where it lands
        vec4 mv = viewMatrix * vec4(p, 1.0);
        vTurn = uTime * (1.1 + way.z) * step(down, 0.999) + a; vTone = fract(way.z * 17.0);
        vA = smoothstep(0.0, 0.06, k) * smoothstep(1.0, 0.9, k) * step(way.w, uSpring) * smoothstep(0.6, 2.0, -mv.z) * smoothstep(60.0, 42.0, -mv.z);
        gl_Position = vA > 0.0 ? projectionMatrix * mv : vec4(2.0, 2.0, 2.0, 1.0);
        gl_PointSize = clamp(0.13 * uScale / -mv.z, 2.0, 26.0);
      }`,
    fragmentShader: `varying float vA; varying float vTurn; varying float vTone; uniform vec3 uLight;
      void main() {
        vec2 q = gl_PointCoord - 0.5; q = mat2(cos(vTurn), sin(vTurn), -sin(vTurn), cos(vTurn)) * q;
        q.x /= 0.45 + 0.5 * abs(cos(vTurn * 1.7));           // it tumbles: now flat, now on its edge
        float a = smoothstep(0.46, 0.38, length(q * vec2(1.25, 1.0)) + 0.10 * q.y) * vA;
        if (a < 0.02) discard;
        gl_FragColor = vec4(mix(vec3(1.0, 0.86, 0.87), vec3(0.95, 0.50, 0.60), vTone * 0.7 + 0.3 * (q.y + 0.5)) * uLight, a);
        #include <colorspace_fragment>
      }`,
  }));
  air.name = 'petals'; air.frustumCulled = false; air.visible = false; air.renderOrder = 5;
  const leaf = new THREE.BufferGeometry();                    // a small bowl: broad and notched at one end
  leaf.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, -0.055, 0.042, 0.010, 0.012, 0, 0.002, 0.036, -0.042, 0.010, 0.012], 3));
  leaf.setIndex([0, 2, 1, 0, 3, 2]); leaf.computeVertexNormals();
  let lying = null, seen = '', wait = 0;
  const own = new Map();                                     // the petals of each tree, worked out once: they stay where they are
  scene.add(air);
  function petalsOf(t) {
    const key = t.x.toFixed(2) + ',' + t.y.toFixed(2);
    if (own.has(key)) return own.get(key);
    let s = Math.abs(Math.round(t.x * 7919 + t.y * 104729)) % 2147483646 + 1;
    const rand = () => ((s = (s * 16807) % 2147483647) - 1) / 2147483646, size = t.scale[0], out = { fall: [], lie: [] };
    const pose = new THREE.Object3D(), up = new THREE.Vector3(), Y = new THREE.Vector3(0, 1, 0), turn = new THREE.Quaternion();
    for (let i = 0; i < FALL + LIE; i++) {
      const a = rand() * 6.283, r = 0.5 + (REACH * size) * Math.pow(rand(), 0.7), x = t.x + Math.cos(a) * r + 0.5, y = t.y + Math.sin(a) * r - 0.2, h = groundAt(x, y);
      if (!(h > 0.1)) continue;                              // not on the water
      if (i < FALL) { out.fall.push([x, h + 0.04, -y, size * (1.9 + rand() * 1.9), 7 + rand() * 6, rand(), 0.15 + 0.75 * rand()]); continue; }
      up.set(groundAt(x - 0.15, y) - groundAt(x + 0.15, y), 0.3, groundAt(x, y + 0.15) - groundAt(x, y - 0.15));
      if (Math.abs(up.x) + Math.abs(up.z) > 0.4) continue;   // on the edge of something
      pose.position.set(x, h + 0.014, -y); pose.quaternion.setFromUnitVectors(Y, up.normalize()).multiply(turn.setFromAxisAngle(Y, rand() * 6.283));
      pose.scale.setScalar(0.8 + rand() * 0.6); pose.updateMatrix();
      out.lie.push([pose.matrix.clone(), PINK[Math.floor(rand() * 3)], rand()]);
    }
    own.set(key, out);
    return out;
  }
  function lay(list) {
    const mine = list.map(petalsOf), fall = mine.flatMap(p => p.fall), lie = mine.flatMap(p => p.lie).sort((a, b) => a[2] - b[2]);      // mixed, so the first ones of a young spring lie under every tree
    air.geometry.dispose(); air.geometry = new THREE.BufferGeometry();
    air.geometry.setAttribute('position', new THREE.Float32BufferAttribute(fall.flatMap(f => f.slice(0, 3)), 3));
    air.geometry.setAttribute('way', new THREE.Float32BufferAttribute(fall.flatMap(f => f.slice(3)), 4));
    if (lying) { scene.remove(lying); lying.dispose(); }
    const m = lying?.material ?? new THREE.MeshStandardMaterial({ roughness: 0.8, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
    m.defines = { ...m.defines, NO_SNOW: '' };
    lying = new THREE.InstancedMesh(leaf, m, Math.max(1, lie.length));
    lie.forEach(([at, c], i) => { lying.setMatrixAt(i, at); lying.setColorAt(i, c); });
    lying.name = 'fallen petals'; lying.receiveShadow = true; lying.frustumCulled = false; lying.userData.all = lie.length;
    scene.add(lying);
  }
  const api = {
    hold: null,                                              // a number keeps one season (a player's own choice, tests, pictures)
    get now() { return api.hold ?? springAt(Date.now()); },
    get petals() { return { air: air.visible ? air.geometry.attributes.position.count : 0, lying: lying?.visible ? lying.count : 0 }; },
    // after the sky has set its light
    update(dt, light) {
      const now = api.now;
      air.visible = now > 0.15; if (lying) lying.visible = air.visible;
      if (!air.visible) return;
      if ((wait -= dt) <= 0) {                               // a tree was cut, or has grown
        wait = 1.5;
        const list = trees(), key = list.map(t => t.x.toFixed(1) + ',' + t.y.toFixed(1)).join(' ');
        if (key !== seen || !lying) { seen = key; lay(list); }
      }
      lying.count = Math.round(lying.userData.all * now);
      U.uTime.value = (Date.now() / 1000) % 36000; U.uSpring.value = now;
      U.uScale.value = renderer.domElement.height / (2 * Math.tan(camera.fov * Math.PI / 360));
      U.uLight.value.copy(light);
    },
  };
  return api;
}
