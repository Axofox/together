// Fishing: ten seconds from the cast to the fish in your hands (RULES.fishing.seconds). The same show runs for you and for every friend
// who fishes, each on their own screen; what is caught is known from the start, so all see the same fish.
//   fishing = createFishing({ scene, kit, ring, headOf, say })
//   fishing.start(walker, { bob, stand: [x, y], level, fish, size, done })   fishing.stop(walker)   fishing.of(walker) -> { t } or undefined   fishing.update(dt)
import * as THREE from 'three';
import { RULES } from './net.js';
import { kitShape } from './waterlife.js';

// look: which of the water kit's fish, w: how often it bites, cm: smallest and biggest
export const FISH = [
  { name: 'perch', look: 3, cm: [14, 30], w: 32 },
  { name: 'trout', look: 2, cm: [22, 45], w: 30 },
  { name: 'carp', look: 0, cm: [30, 70], w: 22 },
  { name: 'pike', look: 3, cm: [45, 95], w: 13, slim: 0.72 },
  { name: 'golden fish', look: 0, cm: [10, 18], w: 3, tint: '#ffd23e', glow: '#8a5200' },
];
export function pickFish(rnd = Math.random) {
  let r = rnd() * FISH.reduce((a, f) => a + f.w, 0), i = 0;
  while (i < FISH.length - 1 && (r -= FISH[i].w) >= 0) i++;
  const [a, b] = FISH[i].cm;
  return { fish: i, size: Math.round(a + rnd() * (b - a)) };
}

const T = RULES.fishing.seconds, SHOW = 1.8;                 // SHOW: how long you hold it up afterwards
const AT = { swing: 0.07 * T, land: 0.17 * T, nibbles: [0.34 * T, 0.47 * T], bite: 0.60 * T, leap: 0.87 * T };
const SEG = 5, LEN = 0.46;
const ease = (k) => { k = Math.max(0, Math.min(1, k)); return k * k * (3 - 2 * k); };

export function createFishing({ scene, kit, ring, headOf, say }) {
  const mat = (color, more) => new THREE.MeshStandardMaterial({ color, roughness: 0.7, ...more });
  const wood = mat('#8a4f28'), cork = mat('#c98f5a'), brass = mat('#d9a441', { metalness: 0.5, roughness: 0.4 }), red = mat('#e0503c'), white = mat('#fbf1dc');
  const lineMat = new THREE.LineBasicMaterial({ color: '#f4eee2', transparent: true, opacity: 0.85 });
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
  const shapes = new Map();
  function makeFish({ look, tint, glow, slim = 1 }, size) {
    const g = new THREE.Group(), src = kit?.fish[look];
    if (!src) { g.add(new THREE.Mesh(new THREE.SphereGeometry(0.12, 8, 6).scale(1.6, 0.8, 0.5), mat(tint || '#9aa64a'))); return g; }
    if (!shapes.has(look)) shapes.set(look, [kitShape(src.body, src.bc), kitShape(src.tail, src.tc)]);
    const m = new THREE.MeshStandardMaterial({ vertexColors: !tint, color: tint || '#ffffff', emissive: glow || '#000000', flatShading: true, roughness: 0.55, side: THREE.DoubleSide });
    const [body, tail] = shapes.get(look).map(s => new THREE.Mesh(s, m));
    tail.position.x = src.pivot / 1000; g.tail = tail; g.add(body, tail); body.castShadow = true;
    const k = Math.min(3, Math.max(1.4, size / 20)); g.scale.set(k, k * slim, k * slim);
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
  function start(w, { bob, stand, level, fish, size, done }) {
    stop(w);
    const f = FISH[fish], g = new THREE.Group(), rod = makeRod();
    const float = new THREE.Group(); float.add(new THREE.Mesh(new THREE.SphereGeometry(0.085, 10, 8), red), cyl(0.087, 0.087, 0.03, white, 0), cyl(0.012, 0.012, 0.16, white, 0.11));
    const line = new THREE.Line(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(new Float32Array(P * 3), 3)), lineMat);
    line.frustumCulled = false;
    const caught = makeFish(f, size); caught.visible = false;
    g.add(float, line, caught); scene.add(g); (w.parts.arm_R || w.obj).add(rod);
    running.set(w, { t: 0, g, rod, float, line, caught, water: new THREE.Vector3(bob[0], level + 0.03, -bob[1]), at: stand, done, bend: 0, pull: 0 });
  }
  function stop(w) {
    const F = running.get(w);
    if (!F) return;
    F.g.removeFromParent(); F.rod.removeFromParent(); F.line.geometry.dispose(); running.delete(w);
    if (w.tag) w.tag.visible = true;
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
    if (passed(AT.leap)) { splash((F.last || water).clone().setY(water.y), 12, 2.6); F.caught.visible = true; }

    if (t >= AT.leap) {
      const a = w.yaw, head = headOf(w), up = ease((t - T + 0.15) / 0.35);
      hand.copy(w.obj.position).add({ x: Math.sin(a) * 0.55, y: 0.72, z: Math.cos(a) * 0.55 }).lerp(head.add({ x: Math.sin(a) * 0.1, y: 0.72, z: Math.cos(a) * 0.1 }), up);
      const k = Math.min(1, (t - AT.leap) / (T - AT.leap)), c = F.caught;
      c.position.lerpVectors(F.last || water, hand, ease(k) * 0.6 + k * 0.4); c.position.y += Math.sin(k * Math.PI) * 1.25;
      c.rotation.set(0, a, (1 - k) * 1.1 * Math.cos(k * 3) + 0.10 * Math.sin(t * 9));
      if (c.tail) c.tail.rotation.y = Math.sin(t * (t < T ? 24 : 9)) * 0.5;
      b.copy(c.position); F.float.visible = t < T; sag = 0.05;
      if (w.tag) w.tag.visible = up < 0.5;                                   // you hold it up where your name was
    }
    F.line.visible = t < T;
    const p = F.line.geometry.attributes.position, d = tip.distanceTo(b);
    for (let i = 0; i < P; i++) { const k = i / (P - 1); p.setXYZ(i, tip.x + (b.x - tip.x) * k, tip.y + (b.y - tip.y) * k - (slack ? 0 : sag * 0.16 * d * 4 * k * (1 - k) * 0.5), tip.z + (b.z - tip.z) * k); }
    p.needsUpdate = true;
    if (passed(T)) F.done?.();
    if (t > T + SHOW) stop(w);
  }
  return {
    start, stop,
    of(w) { const F = running.get(w); return F && F.t < T ? F : undefined; },
    showing: (w) => running.has(w),
    update(dt) {
      for (const [w, F] of running) {
        if (!w.obj.parent || Math.hypot(w.x - F.at[0], w.y - F.at[1]) > (w.remote ? 3 : 1.1)) { stop(w); continue; }           // walked away, or left the island
        step(w, F, dt);
      }
      if (flying || running.size) updateDrops(dt);
    },
  };
}
