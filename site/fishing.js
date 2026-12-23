// Fishing: ten seconds from the cast to the fish in your hands (RULES.fishing.seconds). The same show runs for you and for every friend
// who fishes, each on their own screen; what is caught is known from the start, so all see the same fish.
// With the rod that is one fish. The nets from the hut are thrown: they open in the air, float on their corks and close around two fish or a whole shoal.
//   fishing = createFishing({ scene, kit, ring, headOf, say })
//   fishing.start(walker, { bob, stand: [x, y], level, caught: [{ fish, size }], net: its id or nothing, done })   fishing.stop(walker)   fishing.of(walker) -> { t } or undefined   fishing.update(dt)
import * as THREE from 'three';
import { RULES } from './net.js';
import { kitShape } from './waterlife.js';

// How the kinds in RULES.fishing look. look: which of the water kit's fish
const LOOKS = { perch: { look: 3 }, trout: { look: 2 }, carp: { look: 0 }, pike: { look: 3, slim: 0.72 }, 'golden fish': { look: 0, tint: '#ffd23e', glow: '#8a5200' } };
export const FISH = RULES.fishing.kinds.map(k => ({ ...k, ...LOOKS[k.name] }));

const T = RULES.fishing.seconds, SHOW = 1.8;                 // SHOW: how long you hold it up afterwards
const AT = { swing: 0.07 * T, land: 0.17 * T, nibbles: [0.34 * T, 0.47 * T], bite: 0.60 * T, leap: 0.87 * T };
const SEG = 5, LEN = 0.46;
const ease = (k) => { k = Math.max(0, Math.min(1, k)); return k * k * (3 - 2 * k); };

export function createFishing({ scene, kit, ring, headOf, say }) {
  const mat = (color, more) => { const m = new THREE.MeshStandardMaterial({ color, roughness: 0.7, ...more }); m.defines.NO_SNOW = ''; return m; };
  const wood = mat('#8a4f28'), cork = mat('#c98f5a'), brass = mat('#d9a441', { metalness: 0.5, roughness: 0.4 }), red = mat('#e0503c'), white = mat('#fbf1dc');
  const lineMat = new THREE.LineBasicMaterial({ color: '#f4eee2', transparent: true, opacity: 0.85 }), hawser = new THREE.LineBasicMaterial({ color: '#d9bd84' });
  const cyl = (a, b, h, m, y = h / 2) => { const o = new THREE.Mesh(new THREE.CylinderGeometry(b, a, h, 6), m); o.position.y = y; o.castShadow = true; return o; };
  // a rod of five pieces, each turned a little against the last, so it bends
  function makeRod() {
    const rod = new THREE.Group(); let at = rod; rod.joints = [];
    for (let i = 0; i < SEG; i++) {
      const g = new THREE.Group(); g.position.y = i ? LEN : 0; at.add(g); rod.joints.push(g); at = g;
      g.add(cyl(0.030 - i * 0.0052, 0.030 - (i + 1) * 0.0052, LEN + 0.02, wood));
    }
    rod.joints[0].add(cyl(0.042, 0.038, 0.34, cork, 0.12));
    const reel = cyl(0.075, 0.075, 0.05, brass, 0); reel.rotation.z = Math.PI / 2; reel.position.set(0, 0.36, -0.07); rod.joints[0].add(reel);
    rod.tip = new THREE.Object3D(); rod.tip.position.y = LEN; at.add(rod.tip);
    rod.position.set(0, -0.5, 0.1); rod.rotation.x = 1.75;
    return rod;
  }
  // the net: a round mesh hanging from a rope with corks. shape(R, B, D): how wide it is open, how far it bulges, how deep it hangs
  const SPOKES = 18, RINGS = 6, CORKS = 9;
  // wide: how far it opens, cord and corks: colours
  const NETS = { net: { wide: 1.25, cord: '#ecd9a6', rope: '#c9a469', corks: ['#e0503c', '#c98f5a'] }, shoalnet: { wide: 1.65, cord: '#a9d6cf', rope: '#4f8f8c', corks: ['#fbf1dc', '#3f7f86'], fine: 1.2 },
    goldnet: { wide: 1.35, cord: '#ffcf4a', rope: '#e0a530', corks: ['#ffd86b', '#b8792a'], glow: '#5a3a00' } };
  const cords = (() => {
    const c = document.createElement('canvas'), g = c.getContext('2d'); c.width = c.height = 64;
    g.strokeStyle = '#fff'; g.lineWidth = 9;
    for (const [x, y] of [[0, 0], [64, 0], [-64, 0], [0, 64], [0, -64]]) { g.beginPath(); g.moveTo(x, y); g.lineTo(x + 64, y + 64); g.moveTo(x + 64, y); g.lineTo(x, y + 64); g.stroke(); }
    const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4;
    return t;
  })();
  for (const n of Object.values(NETS)) {
    const fine = n.fine || 1, map = cords.clone(); map.repeat.set(Math.round(SPOKES * fine), RINGS * fine);
    n.mesh = new THREE.MeshStandardMaterial({ color: n.cord, emissive: n.glow || '#000000', map, alphaTest: 0.35, side: THREE.DoubleSide, roughness: 0.9 }); n.mesh.defines.NO_SNOW = '';
    n.ropeMat = mat(n.rope, { emissive: n.glow || '#000000' }); n.corkMats = n.corks.map(c => mat(c));
  }
  const corkShape = new THREE.SphereGeometry(0.07, 8, 6).scale(1, 0.8, 1);
  function makeNet({ mesh, ropeMat, corkMats }) {
    const net = new THREE.Group(), hem = SPOKES * 2, at = new Float32Array((SPOKES + 1) * (RINGS + 1) * 3), uv = [], index = [];
    for (let j = 0; j <= RINGS; j++) for (let i = 0; i <= SPOKES; i++) {
      uv.push(i / SPOKES, j / RINGS);
      if (i < SPOKES && j < RINGS) { const a = j * (SPOKES + 1) + i, b = a + SPOKES + 1; index.push(a, b, a + 1, a + 1, b, b + 1); }
    }
    const g = new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(at, 3)).setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(index);
    const bag = new THREE.Mesh(g, mesh), rim = Array.from({ length: hem }, () => new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 1, 5), ropeMat));
    const corks = Array.from({ length: CORKS }, (_, i) => { const m = new THREE.Mesh(corkShape, corkMats[i % 3 ? 1 : 0]); m.castShadow = true; return m; });
    bag.frustumCulled = false; bag.castShadow = true; net.add(bag, ...rim, ...corks);
    const from = new THREE.Vector3(), to = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0);
    net.shape = (R, B, D, t = 0, wave = 0) => {
      const edge = (a, v) => v.set(Math.cos(a) * R, wave * Math.sin(a * 3 + t * 2.2), Math.sin(a) * R);
      for (let j = 0, k = 0; j <= RINGS; j++) for (let i = 0; i <= SPOKES; i++, k += 3) {
        const s = j / RINGS, a = i / SPOKES * Math.PI * 2, q = R * s + B * Math.sin(Math.PI * s);
        at[k] = Math.cos(a) * q; at[k + 1] = -D * (1 - s * s) + wave * (s * Math.sin(a * 3 + t * 2.2) + (1 - s) * Math.sin(t * 3 + s * 9)); at[k + 2] = Math.sin(a) * q;
      }
      g.attributes.position.needsUpdate = true; g.computeVertexNormals();
      rim.forEach((m, i) => {
        edge(i / hem * Math.PI * 2, from); edge((i + 1) / hem * Math.PI * 2, to);
        m.position.lerpVectors(from, to, 0.5); m.scale.y = from.distanceTo(to) + 0.01; m.quaternion.setFromUnitVectors(up, to.sub(from).normalize());
      });
      corks.forEach((m, i) => edge(i / CORKS * Math.PI * 2, m.position));
    };
    return net;
  }
  const shapes = new Map();
  function makeFish({ look, tint, glow, slim = 1 }, size) {
    const g = new THREE.Group(), src = kit?.fish[look];
    if (!src) { g.add(new THREE.Mesh(new THREE.SphereGeometry(0.12, 8, 6).scale(1.6, 0.8, 0.5), mat(tint || '#9aa64a'))); return g; }
    if (!shapes.has(look)) shapes.set(look, [kitShape(src.body, src.bc), kitShape(src.tail, src.tc)]);
    const m = new THREE.MeshStandardMaterial({ vertexColors: !tint, color: tint || '#ffffff', emissive: glow || '#000000', flatShading: true, roughness: 0.55, side: THREE.DoubleSide }); m.defines.NO_SNOW = '';
    const [body, tail] = shapes.get(look).map(s => new THREE.Mesh(s, m));
    tail.position.x = src.pivot / 1000; g.tail = tail; g.add(body, tail); body.castShadow = true;
    const k = Math.min(3, Math.max(1.4, size / 20)); g.scale.set(k, k * slim, k * slim); g.full = g.scale.clone(); g.size = k;
    return g;
  }
  // drops that fly up when something hits the water
  const N = 36, drops = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(0.035, 0), new THREE.MeshLambertMaterial({ color: '#e6f7f5', transparent: true, opacity: 0.85 }), N);
  drops.frustumCulled = false; scene.add(drops);
  const wet = Array.from({ length: N }, () => ({ age: 9, p: new THREE.Vector3(), v: new THREE.Vector3() })), pose = new THREE.Object3D();
  let next = 0, flying = true;
  function splash(p, n, up) {
    for (let i = 0; i < n; i++) {
      const d = wet[next = (next + 1) % N], a = Math.random() * 6.283, s = 0.3 + Math.random() * 0.8;
      d.age = 0; d.p.copy(p); d.v.set(Math.cos(a) * s, up * (0.6 + Math.random() * 0.6), Math.sin(a) * s);
    }
    ring(p.x, -p.z, p.y - 0.02, 0.35 + up * 0.18);
  }
  function updateDrops(dt) {
    let any = false;
    wet.forEach((d, i) => {
      d.age += dt; d.v.y -= 9 * dt; d.p.addScaledVector(d.v, dt);
      const k = d.age < 0.8 ? 1 - d.age / 0.8 : 0; any ||= k > 0;
      pose.position.copy(d.p); pose.scale.setScalar(k); pose.updateMatrix(); drops.setMatrixAt(i, pose.matrix);
    });
    if (any || flying) drops.instanceMatrix.needsUpdate = true;
    drops.visible = flying = any;
  }

  const running = new Map(), tip = new THREE.Vector3(), hand = new THREE.Vector3(), P = 14;
  function start(w, { bob, stand, level, caught, net, done }) {
    stop(w);
    const g = new THREE.Group(), rod = net ? null : makeRod(), kindOf = NETS[net] || NETS.net, bag = net ? makeNet(kindOf) : null;
    const float = new THREE.Group(); float.add(new THREE.Mesh(new THREE.SphereGeometry(0.085, 10, 8), red), cyl(0.087, 0.087, 0.03, white, 0), cyl(0.012, 0.012, 0.16, white, 0.11));
    const line = new THREE.Line(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(new Float32Array(P * 3), 3)), net ? hawser : lineMat);
    line.frustumCulled = false;
    const fish = caught.map(c => makeFish(FISH[c.fish], c.size)); fish.forEach(f => { f.visible = false; });
    g.add(line, ...fish, net ? bag : float); scene.add(g); if (rod) (w.parts.arm_R || w.obj).add(rod);
    running.set(w, { t: 0, g, rod, net: bag, float, line, fish, wide: kindOf.wide, many: fish.length > 3, water: new THREE.Vector3(bob[0], level + 0.03, -bob[1]), at: stand, done, bend: 0, pull: 0 });
  }
  function stop(w) {
    const F = running.get(w);
    if (!F) return;
    F.g.removeFromParent(); F.rod?.removeFromParent(); F.line.geometry.dispose(); F.net?.traverse(o => { if (o.geometry && o.geometry !== corkShape) o.geometry.dispose(); }); running.delete(w);
    if (w.tag) w.tag.visible = true;
  }
  // from the water into your hands, and then held up where your name was. The second fish hangs above the first.
  const raise = (w, t) => {
    const a = w.yaw, up = ease((t - T + 0.15) / 0.35);
    if (w.tag) w.tag.visible = up < 0.5;
    return hand.copy(w.obj.position).add({ x: Math.sin(a) * 0.55, y: 0.72, z: Math.cos(a) * 0.55 }).lerp(headOf(w).add({ x: Math.sin(a) * 0.1, y: 0.72, z: Math.cos(a) * 0.1 }), up);
  };
  const wag = (f, t) => { if (f.tail) f.tail.rotation.y = Math.sin(t * (t < T ? 24 : 9)) * 0.5; };
  function drawLine(F, a, b, sag) {
    const p = F.line.geometry.attributes.position, d = a.distanceTo(b);
    for (let i = 0; i < P; i++) { const k = i / (P - 1); p.setXYZ(i, a.x + (b.x - a.x) * k, a.y + (b.y - a.y) * k - sag * 0.32 * d * k * (1 - k), a.z + (b.z - a.z) * k); }
    p.needsUpdate = true;
  }
  function stepNet(w, F, dt) {
    const was = F.t, t = F.t += dt, passed = (s) => was < s && t >= s, P1 = w.parts, water = F.water, net = F.net, WIDE = F.wide, c = net.position, a = w.yaw;
    const mix = (x, y, k) => x + (y - x) * k, held = new THREE.Vector3(Math.sin(a) * 0.5, 0.78, Math.cos(a) * 0.5).add(w.obj.position);
    let arm = -1.1, lean = 0, sag = 1;
    if (t < AT.swing) {                                                    // swing it back over the shoulder
      const k = ease(t / AT.swing);
      arm = -1.1 - 1.3 * k; lean = -0.16 * k; c.copy(held).add({ x: -Math.cos(a) * 0.42 - Math.sin(a) * 0.55 * k, y: 0.45 * k, z: Math.sin(a) * 0.42 - Math.cos(a) * 0.55 * k }); F.from = c.clone();
      net.shape(0.12, 0.17, 0.5);
    } else if (t < AT.land) {                                              // it turns and opens in the air
      const k = (t - AT.swing) / (AT.land - AT.swing), open = ease(k * 1.25);
      arm = -2.4 + 1.6 * ease(k * 2.5); lean = -0.16 + 0.42 * ease(k * 2.5) - 0.26 * ease(k * 1.6 - 0.6);
      c.lerpVectors(F.from, water, k); c.y += Math.sin(k * Math.PI) * 1.15; net.rotation.y = k * 4;
      net.shape(mix(0.12, WIDE, open), 0.17 * (1 - open), mix(0.5, -0.35 * Math.sin(k * Math.PI), open), t, 0.03);
    } else if (t < AT.bite) {                                              // it floats on its corks
      const n = AT.nibbles.find(s => t >= s && t < s + 0.45), dip = n ? Math.sin((t - n) / 0.45 * Math.PI) : 0;
      arm = -0.85 + 0.03 * Math.sin(t * 1.7); c.copy(water); c.y += 0.02 - 0.03 * dip; net.shape(WIDE, 0, 0, t, 0.022 + 0.05 * dip);
    } else if (t < AT.leap) {                                              // the rope closes it, hand over hand
      const k = ease((t - AT.bite) / (AT.leap - AT.bite)), tug = Math.sin(t * 7);
      arm = -1.25 + 0.4 * tug; lean = -0.20 + 0.05 * tug; sag = 0.05;
      c.copy(water).lerp(held.clone().setY(water.y), 0.42 * k); c.y += 0.02 + 0.04 * Math.sin(t * 21) * (1 - 0.5 * k); c.x += 0.05 * Math.sin(t * 17);
      net.shape(mix(WIDE, 0.34, k), 0.10 * k, -0.22 * k, t, 0.05); F.last = c.clone();
      if ((F.pull -= dt) < 0) { F.pull = F.many ? 0.12 : 0.26; splash(c.clone().setY(water.y).add({ x: Math.random() * 0.6 - 0.3, y: 0, z: Math.random() * 0.6 - 0.3 }), 4, 1.3); }
    } else {
      const k = Math.min(1, (t - AT.leap) / (T - AT.leap));
      arm = -1.75 + 0.55 * k; lean = -0.20 * (1 - k); sag = 0.05;
      c.lerpVectors(F.last || water, held, ease(k) * 0.6 + k * 0.4); c.y += Math.sin(k * Math.PI) * 1.2 + 0.15 * ease(k); net.rotation.z = 0.12 * Math.sin(t * 13);
      net.shape(mix(0.34, 0.10, ease(k * 3)), 0.26 + 0.02 * Math.sin(t * 19), mix(0.05, 0.62, ease(k * 3)));
      if (k < 0.5 && (F.pull -= dt) < 0) { F.pull = 0.08; splash(c.clone().setY(c.y - 0.5), 2, 0.4); }
      const top = raise(w, t);
      if (F.many) net.shape(mix(0.34, 0.10, ease(k * 3)), 0.33 + 0.02 * Math.sin(t * 19), mix(0.05, 0.66, ease(k * 3)));
      if (F.many && t >= T) { c.copy(top); c.y += 0.52; net.rotation.y = a; }                              // too many to hold: you lift the full net
      F.fish.forEach((f, i) => {
        f.visible = true; wag(f, t + i);
        if (F.many) {
          const q = i * 2.4, r = 0.06 + 0.20 * ((i * 0.618) % 1);
          f.position.copy(c).add({ x: Math.cos(q) * r + 0.03 * Math.sin(t * 13 + i), y: -0.22 - 0.34 * ((i * 0.377) % 1), z: Math.sin(q) * r }); f.rotation.set(0, q, 0.7 * Math.sin(i * 4) + 0.3 * Math.sin(t * 15 + i * 2)); f.scale.setScalar(Math.min(f.size, 1.2));
        } else if (t < T) { f.position.copy(c).add({ x: 0.05 * Math.sin(t * 15 + i * 3), y: -0.30 - 0.13 * i, z: 0 }); f.rotation.set(0, a + i * 1.4, (i ? -1 : 1) * 0.9 + 0.3 * Math.sin(t * 16 + i)); f.scale.setScalar(Math.min(f.size, 2.1)); }
        else { f.position.copy(top); f.position.y += i * 0.30; f.rotation.set(0, a + i * Math.PI, 0.10 * Math.sin(t * 9 + i)); f.scale.copy(f.full); }
      });
    }
    if (t < T) {
      if (P1.arm_R) P1.arm_R.rotation.x = arm;
      if (P1.arm_L) P1.arm_L.rotation.x = t > AT.bite && t < AT.leap ? -2.5 - arm : arm;
      if (P1.body) P1.body.rotation.x = lean;
    }
    if (passed(AT.land)) for (let i = 0; i < 6; i++) splash(water.clone().add({ x: Math.cos(i * 1.047) * WIDE, y: 0, z: Math.sin(i * 1.047) * WIDE }), 3, 1.1);
    for (const s of AT.nibbles) if (passed(s)) ring(water.x, -water.z, water.y - 0.02, 0.6);
    if (passed(AT.bite)) { say(w, F.many ? 'A whole shoal!' : F.fish.length > 1 ? 'Got them!' : 'Got one!'); splash(water, 8, 1.8); }
    if (passed(AT.leap)) splash((F.last || water).clone().setY(water.y), 14, 2.6);
    F.line.visible = t < T; net.visible = t < T || F.many;
    drawLine(F, held, tip.set(held.x - c.x, 0, held.z - c.z).setLength(t > AT.land && t < AT.bite ? WIDE : 0.1).add(c), sag);
  }
  function step(w, F, dt) {
    const was = F.t, t = F.t += dt, passed = (s) => was < s && t >= s, P1 = w.parts, water = F.water;
    let arm = -1.0, left = -0.85, lean = 0, bend = 0.10, sag = 0.5, slack = 0;
    if (t < AT.land) {                                                     // swing back, then throw
      const back = ease(t / AT.swing), go = ease((t - AT.swing) / (AT.land - AT.swing) * 2.2);
      arm = -1.0 - 1.5 * back + 1.6 * go; left = arm + 0.3; lean = -0.14 * back + 0.26 * go * (1 - ease((t - AT.land + 0.3) / 0.3)); bend = -0.55 * back + 0.9 * go * (1 - go) * 4 + 0.1;
    } else if (t < AT.bite) {
      const n = AT.nibbles.find(s => t >= s && t < s + 0.45);
      F.dip = n ? Math.sin((t - n) / 0.45 * Math.PI) : 0;
      arm += 0.03 * Math.sin(t * 1.7);
    } else if (t < AT.leap) {                                              // it bites: lean back and pull
      const k = ease((t - AT.bite) / 0.35), tug = Math.sin(t * 9) * 0.5 + Math.sin(t * 5.3) * 0.5;
      arm = -1.0 - 0.75 * k + 0.12 * tug; left = arm + 0.15; lean = (-0.20 + 0.05 * tug) * k; bend = (1.25 + 0.25 * tug) * k; sag = 0.02;
    } else if (t < T) {
      const k = ease((t - AT.leap) / (T - AT.leap));
      arm = -1.75 + 0.55 * k; left = -1.6 + 0.3 * k; lean = -0.20 * (1 - k); bend = 0.9 * (1 - k); sag = 0.1;
    }
    if (t < T) {
      if (P1.arm_R) P1.arm_R.rotation.x = arm;
      if (P1.arm_L) P1.arm_L.rotation.x = left;
      if (P1.body) P1.body.rotation.x = lean;
    }
    F.bend += (bend - F.bend) * Math.min(1, dt * 14);
    F.rod.joints.forEach((j, i) => { j.rotation.x = i ? F.bend * (0.10 + 0.075 * i) : 0; });
    F.rod.visible = t < T;
    w.obj.updateMatrixWorld(true); F.rod.tip.getWorldPosition(tip);

    const b = F.float.position;
    if (t < AT.swing + (AT.land - AT.swing) * 0.35) { b.copy(tip); b.y -= 0.35; slack = 1; }
    else if (t < AT.land) {
      const k = (t - AT.swing) / (AT.land - AT.swing), q = Math.max(0, (k - 0.35) / 0.65);
      b.lerpVectors(tip, water, q); b.y += Math.sin(q * Math.PI) * 1.3 - 0.35 * (1 - q);
    } else if (t < AT.bite) { b.copy(water); b.y += Math.sin(t * 2.4) * 0.022 - 0.09 * F.dip; F.float.rotation.set(Math.sin(t * 1.9) * 0.12, 0, Math.cos(t * 1.6) * 0.12); }
    else if (t < AT.leap) {                                                // it runs from side to side, a bit closer each time
      const k = t - AT.bite, r = Math.min(1, k * 1.5), side = Math.atan2(water.z - w.obj.position.z, water.x - w.obj.position.x) + Math.PI / 2, s = Math.sin(k * 3.1) * 0.75 * r;
      b.copy(water).lerp(tip.clone().setY(water.y), 0.16 * k / (AT.leap - AT.bite)); b.x += Math.cos(side) * s; b.z += Math.sin(side) * s; b.y = water.y - 0.10 + 0.05 * Math.sin(t * 21);
      F.last = b.clone();
      if ((F.pull -= dt) < 0) { F.pull = 0.32; splash(b.clone().setY(water.y), 4, 1.3); }
    }
    if (passed(AT.land)) splash(water, 5, 1.2);
    for (const s of AT.nibbles) if (passed(s)) ring(water.x, -water.z, water.y - 0.02, 0.45);
    if (passed(AT.bite)) { say(w, 'A bite!'); splash(water, 8, 1.8); }
    if (passed(AT.leap)) { splash((F.last || water).clone().setY(water.y), 12, 2.6); F.fish[0].visible = true; }

    if (t >= AT.leap) {
      const k = Math.min(1, (t - AT.leap) / (T - AT.leap)), c = F.fish[0];
      c.position.lerpVectors(F.last || water, raise(w, t), ease(k) * 0.6 + k * 0.4); c.position.y += Math.sin(k * Math.PI) * 1.25;
      c.rotation.set(0, w.yaw, (1 - k) * 1.1 * Math.cos(k * 3) + 0.10 * Math.sin(t * 9)); wag(c, t);
      b.copy(c.position); F.float.visible = t < T; sag = 0.05;
    }
    F.line.visible = t < T;
    drawLine(F, tip, b, slack ? 0 : sag);
  }
  return {
    start, stop,
    of(w) { const F = running.get(w); return F && F.t < T ? F : undefined; },
    showing: (w) => running.has(w),
    update(dt) {
      for (const [w, F] of running) {
        if (!w.obj.parent || Math.hypot(w.x - F.at[0], w.y - F.at[1]) > (w.remote ? 3 : 1.1)) { stop(w); continue; }           // walked away, or left the island
        const was = F.t;
        (F.net ? stepNet : step)(w, F, dt);
        if (was < T && F.t >= T) F.done?.();
        if (F.t > T + SHOW) stop(w);
      }
      if (flying || running.size) updateDrops(dt);
    },
  };
}
