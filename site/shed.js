// What trees drop: things that drift down and lie in the grass. Petals in spring (site/spring.js), leaves in autumn (site/autumn.js).
// The falling ones are one draw call that the graphics chip moves alone, the lying ones another.
import * as THREE from 'three';

export const DAY = 86400000;
export const soft = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };

// trees(): the places of all trees that drop something now, [{ x, y, scale: [s], kind }]. groundAt(x, y): what it comes to lie on, below 0.1 is water.
// form(tree): { fall, lie: how many in the air and on the ground, reach: metres around the trunk, high: [from, more] metres of the fall for a tree of size 1,
//   size, colours: [THREE.Color], lobes: 0 or 1 }. shape: the lying thing. look: GLSL, vec4 look(vec2 q, float tone): colour and cover of the falling one (tint and lobes: vTint).
// drop: the size of a falling one in metres. near: only trees this close to where you look (all of them without it), at most `most` lying things.
export function createShed({ scene, renderer, camera, trees, groundAt, name, form, shape, look, drop, near = Infinity, most = Infinity }) {
  const U = { uTime: { value: 0 }, uScale: { value: 1 }, uMuch: { value: 0 }, uLight: { value: new THREE.Color() } };
  const air = new THREE.Points(new THREE.BufferGeometry(), new THREE.ShaderMaterial({
    uniforms: U, transparent: true, depthWrite: false, fog: false,
    vertexShader: `attribute vec4 way, tint; varying float vA; varying float vTurn; varying float vTone; varying vec4 vTint; uniform float uTime, uScale, uMuch;
      void main() {                                          // way: height of the fall, how long a round takes, a random number, which ones come first
        float round = uTime / way.y + way.z, k = fract(round), down = min(1.0, k / 0.8), a = way.z * 40.0 + floor(round) * 2.4;
        vec3 p = position + vec3(cos(a) * 0.5, 0.0, sin(a) * 0.5) * (1.0 - down);
        p.y += way.x * (1.0 - down);
        float swing = (1.0 - down) * smoothstep(0.0, 0.1, down);
        p.xz += vec2(sin(uTime * 1.3 + a), cos(uTime * 1.05 + a * 1.7)) * 0.30 * swing - vec2(1.5, 0.5) * (1.0 - down);      // the wind carries it over to where it lands
        vec4 mv = viewMatrix * vec4(p, 1.0);
        vTurn = uTime * (1.1 + way.z) * step(down, 0.999) + a; vTone = fract(way.z * 17.0); vTint = tint;
        vA = smoothstep(0.0, 0.06, k) * smoothstep(1.0, 0.9, k) * step(way.w, uMuch) * smoothstep(0.6, 2.0, -mv.z) * smoothstep(60.0, 42.0, -mv.z);
        gl_Position = vA > 0.0 ? projectionMatrix * mv : vec4(2.0, 2.0, 2.0, 1.0);
        gl_PointSize = clamp(${drop.toFixed(3)} * uScale / -mv.z, 2.0, ${(200 * drop).toFixed(1)});
      }`,
    fragmentShader: `varying float vA; varying float vTurn; varying float vTone; varying vec4 vTint; uniform vec3 uLight;
      ${look}
      void main() {
        vec2 q = gl_PointCoord - 0.5; q = mat2(cos(vTurn), sin(vTurn), -sin(vTurn), cos(vTurn)) * q;
        q.x /= 0.45 + 0.5 * abs(cos(vTurn * 1.7));           // it tumbles: now flat, now on its edge
        vec4 c = look(q, vTone);
        c.a *= vA;
        if (c.a < 0.02) discard;
        gl_FragColor = vec4(c.rgb * uLight, c.a);
        #include <colorspace_fragment>
      }`,
  }));
  air.name = 'falling ' + name; air.frustumCulled = false; air.visible = false; air.renderOrder = 5;
  let lying = null, seen = '', wait = 0, todo = [], want = null;
  const own = new Map();                                     // what each tree dropped, worked out once: it stays where it is
  scene.add(air);
  const keyOf = (t) => t.x.toFixed(2) + ',' + t.y.toFixed(2) + (t.kind ?? '');
  function dropsOf(t) {
    const key = keyOf(t);
    if (own.has(key)) return own.get(key);
    let s = Math.abs(Math.round(t.x * 7919 + t.y * 104729)) % 2147483646 + 1;
    const rand = () => ((s = (s * 16807) % 2147483647) - 1) / 2147483646, size = t.scale[0], out = { fall: [], lie: [] }, F = form(t);
    const pose = new THREE.Object3D(), up = new THREE.Vector3(), Y = new THREE.Vector3(0, 1, 0), turn = new THREE.Quaternion();
    for (let i = 0; i < F.fall + F.lie; i++) {
      const a = rand() * 6.283, r = 0.5 + (F.reach * size) * Math.pow(rand(), 0.7), x = t.x + Math.cos(a) * r + 0.5, y = t.y + Math.sin(a) * r - 0.2, h = groundAt(x, y);
      if (!(h > 0.1)) continue;                              // not on the water
      if (i < F.fall) {
        const high = size * (F.high[0] + rand() * F.high[1]), c = F.colours[i % F.colours.length];
        out.fall.push([x, h + 0.04, -y, high, (7 + rand() * 6) * Math.max(1, high / 4), rand(), 0.15 + 0.75 * rand(), c.r, c.g, c.b, F.lobes]); continue;
      }
      up.set(groundAt(x - 0.15, y) - groundAt(x + 0.15, y), 0.3, groundAt(x, y + 0.15) - groundAt(x, y - 0.15));
      if (Math.abs(up.x) + Math.abs(up.z) > 0.4) continue;   // on the edge of something
      pose.position.set(x, h + 0.014, -y); pose.quaternion.setFromUnitVectors(Y, up.normalize()).multiply(turn.setFromAxisAngle(Y, rand() * 6.283));
      pose.scale.setScalar(F.size * (0.8 + rand() * 0.6)); pose.updateMatrix();
      out.lie.push([pose.matrix.clone(), F.colours[Math.floor(rand() * F.colours.length)], rand()]);
    }
    own.set(key, out);
    return out;
  }
  function lay(list) {
    const fall = [], all = [];
    for (const t of list) { const d = dropsOf(t); if (all.length + d.lie.length > most) break; fall.push(...d.fall); all.push(...d.lie); }      // the nearest trees come first
    const lie = all.sort((a, b) => a[2] - b[2]);             // mixed, so the first ones of a young season lie under every tree
    air.geometry.dispose(); air.geometry = new THREE.BufferGeometry();
    air.geometry.setAttribute('position', new THREE.Float32BufferAttribute(fall.flatMap(f => f.slice(0, 3)), 3));
    air.geometry.setAttribute('way', new THREE.Float32BufferAttribute(fall.flatMap(f => f.slice(3, 7)), 4));
    air.geometry.setAttribute('tint', new THREE.Float32BufferAttribute(fall.flatMap(f => f.slice(7)), 4));
    if (lying) { scene.remove(lying); lying.dispose(); }
    const m = lying?.material ?? new THREE.MeshStandardMaterial({ roughness: 0.8, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
    m.defines = { ...m.defines, NO_SNOW: '' };
    lying = new THREE.InstancedMesh(shape, m, Math.max(1, lie.length));
    lie.forEach(([at, c], i) => { lying.setMatrixAt(i, at); lying.setColorAt(i, c); });
    lying.name = 'fallen ' + name; lying.receiveShadow = true; lying.frustumCulled = false; lying.userData.all = lie.length;
    scene.add(lying);
  }
  return {
    get count() { return { air: air.visible ? air.geometry.attributes.position.count : 0, lying: lying?.visible ? lying.count : 0 }; },
    // after the sky has set its light. now: how far the season is, 0 to 1. middle: where you look
    update(dt, light, now, middle) {
      air.visible = now > 0.15; if (lying) lying.visible = air.visible;
      if (!air.visible) return;
      if ((wait -= dt) <= 0) {                               // a tree was cut, or has grown, or you have walked on
        wait = 1.5;
        const far = near < Infinity ? (t) => Math.hypot(t.x - middle.x, t.y + middle.z) : () => 0;
        const list = trees().filter(t => far(t) < near).sort((a, b) => far(a) - far(b)), key = list.map(keyOf).sort().join(' ');
        if (key !== seen || !lying) { seen = key; want = list; todo = list.filter(t => !own.has(keyOf(t))); }
      }
      if (want) {
        for (const t of todo.splice(0, near < Infinity ? 4 : todo.length)) dropsOf(t);      // a few trees per picture, so walking stays smooth
        if (!todo.length) { lay(want); want = null; }
      }
      if (!lying) return;
      lying.count = Math.round(lying.userData.all * now);
      U.uTime.value = (Date.now() / 1000) % 36000; U.uMuch.value = now;
      U.uScale.value = renderer.domElement.height / (2 * Math.tan(camera.fov * Math.PI / 360));
      U.uLight.value.copy(light);
    },
  };
}
