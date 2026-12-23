// Birds on the ground: the landing's pigeons and the farm's hens (tools/chicken.py).
// A few pigeons on the paved landing (tools/pigeon.py): they stroll, peck between the stones, flutter off when someone comes close
// and settle somewhere else on the paths. At night they sit. One of them is a wind-up toy. Every player sees their own birds.
//   flock = await letPigeons({ scene, loader, spots, free, groundAt })   spots: [[x, y], ...] places to land, free(x, y): may a bird walk here?
//   hens instead: model 'chicken', count, shy, hop, pace (metres a second), tints (a colour for each bird) and low: they only flutter a few metres, close to the ground
//   each frame: flock.update(dt, people, night)                          people: [{ x, y }], night: 0 to 1
import * as THREE from 'three';

const near = (from, to) => Math.atan2(Math.sin(to - from), Math.cos(to - from)), rand = (a, b) => a + Math.random() * (b - a);
const smooth = (v) => v * v * (3 - 2 * v);

// All shapes of one node in one geometry, the material's colour painted into the points.
export function painted(node) {
  const pos = [], nor = [], col = [], index = [];
  node.traverse(o => {
    if (!o.isMesh) return;
    const g = o.geometry, first = pos.length / 3, c = o.material.color;
    pos.push(...g.attributes.position.array); nor.push(...g.attributes.normal.array);
    for (let i = 0; i < g.attributes.position.count; i++) col.push(c.r, c.g, c.b);
    for (let i = 0; i < g.index.count; i++) index.push(first + g.index.getX(i));
  });
  const g = new THREE.BufferGeometry();
  for (const [name, list] of [['position', pos], ['normal', nor], ['color', col]]) g.setAttribute(name, new THREE.Float32BufferAttribute(list, 3));
  return g.setIndex(index);
}

export async function letPigeons({ scene, loader, spots, free, groundAt, model: file = 'pigeon', count = 6, shy = 1.9, hop = 1.6, pace = 0.42, tints = null, low = false }) {   // shy: metres they keep from people, hop: longest stroll
  const model = (await loader.loadAsync(`./assets/shops/${file}.glb`)).scene, mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.8 });
  mat.defines.NO_SNOW = '';
  const parts = Object.fromEntries(['body', 'rest', 'wing_a', 'wing_b', 'head', 'face', 'legs', 'key'].filter(n => model.getObjectByName(n)).map(n => {
    const node = model.getObjectByName(n), mesh = new THREE.InstancedMesh(painted(node), mat, n === 'key' ? 1 : count);
    if (tints && ['body', 'rest', 'wing_a', 'wing_b', 'head'].includes(n)) for (let i = 0; i < count; i++) mesh.setColorAt(i, new THREE.Color(...tints[i % tints.length]));
    mesh.castShadow = mesh.receiveShadow = true; mesh.frustumCulled = false; mesh.name = file + ' ' + n;
    scene.add(mesh);
    return [n, { mesh, at: node.position.clone() }];
  }));
  const crowded = (x, y, r, me) => birds.some(b => b !== me && Math.hypot((b.to?.x ?? b.x) - x, (b.to?.y ?? b.y) - y) < r);
  function landing(me, people, from = 0) {                // a free place to land: away from people, not on top of another bird
    for (let i = 0; i < 40; i++) {
      const [sx, sy] = spots[Math.floor(Math.random() * spots.length)], x = sx + rand(-0.7, 0.7), y = sy + rand(-0.7, 0.7);
      const d = Math.hypot(x - me.x, y - me.y);
      if (free(x, y) && d > from && !(low && from && d > 7) && !crowded(x, y, 0.6, me) && people.every(p => Math.hypot(p.x - x, p.y - y) > (low ? 2 : 5))) return { x, y };
    }
    return null;
  }
  const birds = [];
  for (let i = 0; i < count; i++) {                       // two small groups to begin with
    const b = { x: 1e4, y: 1e4, yaw: rand(-3, 3), size: rand(0.92, 1.12), pitch: 0, nod: 0, sit: 0, wait: rand(0, 4), peck: 0, t: rand(0, 9), to: null, fly: null, flights: 0 };
    const mate = i % 3 ? birds[i - i % 3] : null;
    let at = null;
    for (let k = 0; mate && k < 20 && !at; k++) { const x = mate.x + rand(-1.3, 1.3), y = mate.y + rand(-1.3, 1.3); if (free(x, y) && !crowded(x, y, 0.5, b)) at = { x, y }; }
    if (!i) at = { x: spots[0][0] + 0.4, y: spots[0][1] + 0.4 };             // the first group is on the square when you arrive
    at ||= landing(b, [], 0) || { x: spots[0][0], y: spots[0][1] };
    Object.assign(b, at); birds.push(b);
  }
  function takeOff(b, people) {
    const to = landing(b, people, low ? 1.5 : 5);
    if (!to) return;
    const d = Math.hypot(to.x - b.x, to.y - b.y);
    b.to = null; b.peck = 0; b.flights++;
    b.fly = { from: { x: b.x, y: b.y, h: groundAt(b.x, b.y) }, to: { ...to, h: groundAt(to.x, to.y) }, t: 0, time: (low ? 0.4 : 0.7) + d / (low ? 4 : 5.5), high: low ? 0.35 + d * 0.06 : Math.min(4.2, 1.6 + d * 0.16), bend: rand(-0.18, 0.18) * d };
  }
  const O = new THREE.Object3D(), P = new THREE.Object3D(), nothing = new THREE.Matrix4().makeScale(0, 0, 0);
  O.rotation.order = 'YXZ';
  function put(name, i, turn, show = true) {
    const { mesh, at } = parts[name];
    if (!show) { mesh.setMatrixAt(i, nothing); return; }
    P.position.copy(at); P.rotation.set(turn?.x || 0, turn?.y || 0, turn?.z || 0); P.updateMatrix();
    mesh.setMatrixAt(i, P.matrix.premultiply(O.matrix));
  }
  function update(dt, people, night = 0) {
    birds.forEach((b, i) => {
      b.t += dt;
      let h, flap = 0, step = 0, head = 0, pitch = 0;
      if (!b.fly && people.some(p => Math.hypot(p.x - b.x, p.y - b.y) < shy)) {
        takeOff(b, people);
        for (const m of birds) if (m !== b && !m.fly && Math.hypot(m.x - b.x, m.y - b.y) < 1.7) m.scare = rand(0.05, 0.4);   // the others beside it follow
      }
      if (b.scare > 0 && (b.scare -= dt) <= 0 && !b.fly) takeOff(b, people);
      if (b.fly) {
        const f = b.fly, k = Math.min(1, (f.t += dt) / f.time), s = smooth(k), dx = f.to.x - f.from.x, dy = f.to.y - f.from.y, d = Math.hypot(dx, dy) || 1, arc = Math.sin(Math.PI * s) * f.bend;
        const ox = b.x, oy = b.y;
        b.x = f.from.x + dx * s - dy / d * arc; b.y = f.from.y + dy * s + dx / d * arc;
        h = f.from.h + (f.to.h - f.from.h) * s + f.high * Math.sin(Math.PI * Math.pow(k, 0.75));
        if (Math.hypot(b.x - ox, b.y - oy) > 1e-4) b.yaw += near(b.yaw, Math.atan2(b.x - ox, -(b.y - oy))) * Math.min(1, dt * 9);
        flap = k > 0.55 && k < 0.8 ? 0.25 + 0.1 * Math.sin(b.t * 9) : Math.sin(b.t * 31) * 0.85 + 0.1;     // wings beat, a short glide, and beat again to land
        pitch = k < 0.25 ? -0.45 : k > 0.8 ? -0.6 : -0.05;
        if (k >= 1) { b.fly = null; b.wait = rand(1, 3); }
      } else {
        h = groundAt(b.x, b.y);
        const asleep = night > 0.85;
        if (b.to) {                                        // a few steps, the head nodding with each one
          const dx = b.to.x - b.x, dy = b.to.y - b.y, d = Math.hypot(dx, dy), turn = near(b.yaw, Math.atan2(dx, -dy));
          b.yaw += turn * Math.min(1, dt * 6);
          if (Math.abs(turn) < 0.6) { const go = Math.min(d, dt * pace); b.x += dx / (d || 1) * go; b.y += dy / (d || 1) * go; step = Math.sin(b.t * 13); }
          if (d < 0.05) { b.to = null; b.wait = rand(0.6, 2.5); b.peck = Math.random() < 0.75 ? rand(1.2, 3) : 0; }
        } else if (b.peck > 0) {
          b.peck -= dt;
          const beat = Math.max(0, Math.sin(b.t * 7)) ** 0.6;
          pitch = 0.62; head = 0.35 + 0.65 * beat;
        } else if ((b.wait -= dt) < 0 && !asleep) {
          const a = rand(0, 6.283), r = rand(0.4, hop), x = b.x + Math.cos(a) * r, y = b.y + Math.sin(a) * r;
          if (free(x, y) && free((x + b.x) / 2, (y + b.y) / 2) && !crowded(x, y, 0.45, b) && people.every(p => Math.hypot(p.x - x, p.y - y) > shy + 0.4)) b.to = { x, y };
          else b.wait = 0.4;
        }
        b.sit += ((asleep && !b.to && !(b.peck > 0) ? 1 : 0) - b.sit) * Math.min(1, dt * 2);
      }
      if (b.fly) b.sit = 0;
      b.pitch += (pitch - b.pitch) * Math.min(1, dt * 9); b.nod += (head - b.nod) * Math.min(1, dt * 16);
      O.position.set(b.x, h - 0.085 * b.sit * b.size, -b.y); O.rotation.set(0, b.yaw, 0); O.scale.setScalar(b.size); O.updateMatrix();
      put('legs', i, null, !b.fly && b.sit < 0.5);
      O.rotation.x = b.pitch; O.updateMatrix();
      put('body', i); put('rest', i, null, !b.fly);
      put('wing_a', i, { z: -flap }, !!b.fly); put('wing_b', i, { z: flap }, !!b.fly);
      const look = b.fly || b.to || b.peck > 0 || b.sit > 0.3 ? 0 : 0.7 * Math.sign(Math.sin(b.t * 0.9)) * Math.min(1, Math.abs(Math.sin(b.t * 0.9)) * 4);   // it looks left and right while it waits
      const turn = { x: b.nod + step * 0.16 + b.sit * 0.35 - b.pitch * (b.fly ? 0.8 : 0), y: look };
      put('head', i, turn); if (parts.face) put('face', i, turn);
      if (i === 0) put('key', 0, { y: b.t * (b.fly ? 9 : b.to ? 4 : 0.8) });
    });
    for (const { mesh } of Object.values(parts)) mesh.instanceMatrix.needsUpdate = true;
  }
  update(0, []);
  return { birds, update };
}
