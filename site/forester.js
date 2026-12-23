// Clover, the forester: the flying four-leaf clover that belongs to the whole island (model: tools/forester.py, rules: RULES.forester in site/net.js).
// The database says which stump is next and when; the way there is worked out here, so every friend sees it at the same stumps at the same
// moment. One job: fly to a tree, gather a seed, fly to the stump, sink down and plant, water it, rise and leave.
import * as THREE from 'three';
import { loadPiece } from './shops.js';

const GATHER = 6, LOWER = 5.5, WATER = 7, FAST = 5, STROLL = 2.2;      // seconds, seconds, seconds, metres a second
const LEAVES = 1.0, LANDED = 0.645;                                    // height of the leaves in the model, and when it stands on its roots
const FLY = 1.75, PICK = 2.0, PLANT = 1.18, POUR = 1.5, IDLE = 1.45;   // height of the leaves over the ground while it does something
const OUT = 0.400, DROP = 0.075, SEED = 0.52;                          // the propellers (as in the model); how far the seed falls
const clamp = (v, a, b) => Math.min(b, Math.max(a, v)), near = (from, to) => Math.atan2(Math.sin(to - from), Math.cos(to - from));
const lengthOf = (path, from) => path.reduce(([sum, p], q) => [sum + Math.hypot(q[0] - p[0], q[1] - p[1]), q], [0, from])[0];
const air = () => new THREE.MeshBasicMaterial({ color: '#f4fbff', transparent: true, opacity: 0, depthWrite: false, side: THREE.DoubleSide });

// env: { tools, scene, groundAt(x, y), findPath(x0, y0, x1, y1), home: { x, y, yaw } }
export async function createForester({ tools, scene, groundAt, findPath, home }) {
  const model = await loadPiece('clover', tools), node = (n) => model.getObjectByName(n);
  const rotors = ['a', 'b', 'c', 'd'].map(n => node('rotor_' + n)), sprout = node('sprout'), seed = node('seed'), seedY = seed.position.y;
  const obj = new THREE.Group(); model.position.y = -LEAVES; obj.add(model);       // it tilts around its leaves
  obj.userData.what = 'forester'; scene.add(obj);
  // circles of air: under every propeller they sink, widen and fade; on the ground they run outwards
  const wind = [0, 1, 2].map(() => air()), gust = [0, 1, 2].map(() => air());
  const rings = wind.flatMap((mat, j) => rotors.map((_, i) => {
    const m = new THREE.Mesh(RING, mat), a = Math.PI / 4 + i * Math.PI / 2;
    m.position.set(Math.sin(a) * OUT, 0, Math.cos(a) * OUT); m.userData.j = j; m.raycast = () => {}; obj.add(m); return m;
  }));
  const floor = new THREE.Group(); scene.add(floor);
  const circles = gust.map(mat => { const m = new THREE.Mesh(CIRCLE, mat); m.raycast = () => {}; floor.add(m); return m; });
  const drops = Array.from({ length: 18 }, () => { const m = new THREE.Mesh(BEAD, WET); m.visible = false; scene.add(m); return m; });
  const at = { x: home.x, y: home.y, h: null, yaw: home.yaw }, seen = { x: home.x, y: home.y }, lean = { x: 0, z: 0 };       // where it is; where you see it, a little softer
  let steps = [], key = null, t = 0, alt = LANDED, spin = 0, pour = 0;

  // a spot beside something, on the side it comes from, and the way there
  function wayTo([x, y], from, gap) {
    const d = Math.hypot(from[0] - x, from[1] - y) || 1, spot = [x + (from[0] - x) / d * gap, y + (from[1] - y) / d * gap];
    const path = findPath(...from, ...spot) || [], end = path.at(-1) ?? spot, e = Math.hypot(end[0] - x, end[1] - y) || 1;
    return [...path, [x + (end[0] - x) / e * gap, y + (end[1] - y) / e * gap]];
  }
  const jumpTo = ([x, y]) => { at.x = seen.x = x; at.y = seen.y = y; at.h = null; };
  function plan(job, now) {
    if (steps[0]?.kind === 'lower' && now >= steps[0].due) steps.shift();
    const last = steps[0]?.kind === 'water' ? [steps[0]] : [], here = last[0]?.spot ?? [at.x, at.y];       // first it finishes watering the last one
    if (!job) { steps = [...last, { kind: 'fly', path: wayTo([home.x, home.y], here, 0), pace: STROLL }, { kind: 'rest' }]; return; }
    const time = (job.due - now) / 1000 - LOWER - GATHER - (last[0]?.left ?? 0);
    let first = job.seed ? wayTo(job.seed, here, job.seedGap) : [], from = first.at(-1) ?? here;
    const second = wayTo(job.stump, from, job.stumpGap), spot = second.at(-1);
    const work = [{ kind: 'lower', look: job.stump, over: job.stump, due: job.due, seed: true }, { kind: 'water', look: job.stump, spot, left: WATER }, { kind: 'wait' }];
    let far = lengthOf(first, here) + lengthOf(second, from);
    if (far > Math.max(0, time) * FAST) {                            // you just arrived, or it is needed on the other side of the island: it is there already
      last.length = 0; jumpTo(from); first = []; far = lengthOf(second, from);
      if (far > Math.max(0, (job.due - now) / 1000 - LOWER - GATHER) * FAST) { jumpTo(spot); steps = work; return; }
    }
    const pace = clamp(far / Math.max(1, time), 1.4, FAST);
    steps = [...last, { kind: 'fly', path: first, pace }, { kind: 'gather', look: job.seed ?? job.stump, left: GATHER }, { kind: 'fly', path: second, pace, seed: true }, ...work];
  }
  function toward([x, y], step) {
    const dx = x - at.x, dy = y - at.y, d = Math.hypot(dx, dy);
    if (d <= step) { at.x = x; at.y = y; return step - d; }
    at.x += dx / d * step; at.y += dy / d * step; return 0;
  }

  return {
    obj, at,
    get doing() { return steps[0]?.kind ?? 'rest'; },
    remove() { for (const o of [obj, floor, ...drops]) o.removeFromParent(); },
    // job: { id, stump: [x, y], seed: [x, y] or null, stumpGap, seedGap (metres to the middle), due (ms) }, null: nothing to plant. awake: false until the island has paid for it
    update(dt, job, { awake = true, eye = null, now = Date.now() } = {}) {
      t += dt;
      const k = job ? job.id + ':' + Math.round(job.due / 5000) : 'none';
      if (k !== key && (awake || key === null)) { key = k; plan(awake ? job : null, now); }
      const s = steps[0], what = s?.kind, togo = what === 'lower' ? (s.due - now) / 1000 : 0;
      if (what === 'fly') {
        let left = s.pace * dt;
        while (left > 0 && s.path.length) {
          const [x, y] = s.path[0];
          if (Math.hypot(x - at.x, y - at.y) > 0.02) at.yaw += near(at.yaw, Math.atan2(x - at.x, -(y - at.y))) * Math.min(1, dt * 5);
          left = toward(s.path[0], left);
          if (at.x === x && at.y === y) s.path.shift();
        }
        if (!s.path.length) steps.shift();
      } else if (what === 'gather') { if ((s.left -= dt) <= 0) steps.shift(); }
      else if (what === 'lower') { toward(s.over, dt * 1.1); if (togo <= 0) steps.shift(); }
      else if (what === 'water') { toward(s.spot, dt * 0.8); if ((s.left -= dt) <= 0) steps.shift(); }
      if (s?.look && Math.hypot(s.look[0] - at.x, s.look[1] - at.y) > 0.3) at.yaw += near(at.yaw, Math.atan2(s.look[0] - at.x, -(s.look[1] - at.y))) * Math.min(1, dt * 5);
      if (what === 'rest') at.yaw += near(at.yaw, home.yaw) * Math.min(1, dt * 3);
      obj.visible = floor.visible = !eye || Math.hypot(eye.x - at.x, -eye.z - at.y) < 130;
      if (!obj.visible) { seen.x = at.x; seen.y = at.y; for (const d of drops) d.visible = false; return; }

      // ---- how it looks while it does it
      const ease = (v, to, speed) => v + (to - v) * Math.min(1, dt * speed);
      const bx = seen.x, by = seen.y; seen.x = ease(seen.x, at.x, 4); seen.y = ease(seen.y, at.y, 4);
      const vx = dt ? (seen.x - bx) / dt : 0, vy = dt ? (seen.y - by) / dt : 0, ahead = vx * Math.sin(at.yaw) - vy * Math.cos(at.yaw), side = vx * Math.cos(at.yaw) + vy * Math.sin(at.yaw);
      const h = groundAt(seen.x, seen.y);
      at.h = at.h == null || Math.abs(h - at.h) > 3 ? h : ease(at.h, h, 5);
      const high = !awake ? LANDED : what === 'gather' ? PICK : what === 'lower' ? (togo > LOWER - 1.4 ? FLY : PLANT) : what === 'water' ? POUR : what === 'rest' ? IDLE : FLY;
      alt = Math.abs(alt - high) > 3 ? high : ease(alt, high, spin > 0.5 || !awake ? 1.6 : 0);
      spin = ease(spin, awake ? 1 : 0, 1.8);
      const watering = what === 'water' && s.left < WATER - 1.3 && s.left > 0.8;
      pour = ease(pour, watering ? 1 : 0, 4);
      lean.x = ease(lean.x, clamp(ahead * 0.075, -0.3, 0.38) + 0.30 * pour, 5); lean.z = ease(lean.z, clamp(-side * 0.09, -0.3, 0.3), 5);
      const calm = what === 'lower' && togo < 2 ? 0.25 : 1;
      obj.position.set(seen.x, at.h + alt + spin * calm * 0.05 * Math.sin(t * 2.1), -seen.y);
      obj.rotation.set(lean.x + spin * calm * 0.025 * Math.sin(t * 1.7), at.yaw + (what === 'gather' ? 0.35 * Math.sin(t * 1.3) : 0), lean.z + spin * calm * 0.03 * Math.sin(t * 1.3), 'YXZ');
      rotors.forEach((r, i) => { r.rotation.y += dt * spin * 24 * (i % 2 ? -1 : 1); });
      sprout.rotation.x = -lean.x * 0.9 + 0.10 * Math.sin(t * 2.3) * spin + (awake ? 0 : 0.35); sprout.rotation.z = -lean.z * 0.9 + 0.08 * Math.sin(t * 1.9) * spin;
      const fall = what === 'lower' ? clamp(1 - togo / 1.1, 0, 1) : 0;                       // the seed goes into the ground at the very moment the tree is there
      seed.visible = !!s?.seed || (what === 'gather' && s.left < 1.4);
      seed.position.y = seedY - SEED * fall * fall;

      // ---- the circles of air
      for (const m of rings) {
        const f = (t * 1.15 + m.userData.j / 3) % 1;
        m.position.y = -DROP - 0.07 - 0.62 * f; m.scale.setScalar(0.92 + 0.55 * f); m.visible = spin > 0.05;
        m.material.opacity = 0.9 * spin * Math.min(1, f * 6) * (1 - f);
      }
      const lift = alt - LANDED, e = 0.5;
      floor.visible = spin > 0.05;
      floor.position.set(seen.x, h + 0.06, -seen.y);
      floor.quaternion.setFromUnitVectors(UP, NORMAL.set(groundAt(seen.x - e, seen.y) - groundAt(seen.x + e, seen.y), 2 * e, groundAt(seen.x, seen.y + e) - groundAt(seen.x, seen.y - e)).normalize());
      circles.forEach((m, j) => {
        const f = (t * 0.8 + j / 3) % 1;
        m.scale.setScalar(0.45 + 0.95 * f); m.material.opacity = spin * clamp(0.85 - 0.25 * lift, 0.2, 0.85) * Math.min(1, f * 5) * (1 - f);
      });

      // ---- the water: from the rose to the seedling
      ROSE.set(0, -0.56, 0.08).applyEuler(obj.rotation).add(obj.position);
      drops.forEach((d, i) => {
        const f0 = t * 1.7 + i / drops.length, f = f0 % 1, n = Math.floor(f0) * 7 + i, a = n * 2.4, r = 0.24 * Math.sqrt((n * 0.618) % 1);
        d.visible = pour > 0.5 && !!s?.look;
        if (!d.visible) return;
        const x = s.look[0] + Math.cos(a) * r, y = s.look[1] + Math.sin(a) * r, end = groundAt(x, y) + 0.05;
        d.position.set(ROSE.x + (x - ROSE.x) * f, ROSE.y + (end - ROSE.y) * (0.25 * f + 0.75 * f * f), ROSE.z + (-y - ROSE.z) * f);
        d.scale.set(1, 1.5, 1);
      });
    },
  };
}
const flat = (inner, outer) => new THREE.RingGeometry(inner, outer, 28).rotateX(-Math.PI / 2);
const RING = flat(0.158, 0.196), CIRCLE = flat(0.90, 1.0);
const BEAD = new THREE.IcosahedronGeometry(0.022, 1), WET = new THREE.MeshBasicMaterial({ color: '#8fd4ee' });
const UP = new THREE.Vector3(0, 1, 0), NORMAL = new THREE.Vector3(), ROSE = new THREE.Vector3();
