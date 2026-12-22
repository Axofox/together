// Hazel, the forester: the robot squirrel who belongs to the whole island (model: tools/hazel.py, rules: RULES.forester in site/net.js).
// The database says which stump she plants next and when; the way there is worked out here, so every friend sees her at the same stumps
// at the same moment. One job: hop to a tree, gather a seed, hop to the stump, dig, plant.
import * as THREE from 'three';
import { loadPiece } from './shops.js';

const GATHER = 6, DIG = 5, CHEER = 1.4, FAST = 5, STROLL = 2.2;      // seconds, seconds, seconds, metres a second
const clamp = (v, a, b) => Math.min(b, Math.max(a, v)), near = (from, to) => Math.atan2(Math.sin(to - from), Math.cos(to - from));
const lengthOf = (path, from) => path.reduce(([sum, p], q) => [sum + Math.hypot(q[0] - p[0], q[1] - p[1]), q], [0, from])[0];

// env: { tools, scene, groundAt(x, y), findPath(x0, y0, x1, y1), home: { x, y, yaw } }
export async function createHazel({ tools, scene, groundAt, findPath, home }) {
  const obj = await loadPiece('hazel', tools), node = (n) => obj.getObjectByName(n);
  const [head, tail, tip, seed] = ['head', 'tail', 'tail_tip', 'seed'].map(node), [arms, legs, cogs] = ['arm', 'leg', 'cog'].map(n => [node(n + '_a'), node(n + '_b')]);
  const rest = { tail: tail.position.clone(), tip: tip.position.clone(), seed: seed.position.clone() };
  const at = { x: home.x, y: home.y, h: null, yaw: home.yaw };
  const dirt = Array.from({ length: 7 }, () => new THREE.Mesh(CLOD, EARTH));       // flies up while she digs
  for (const d of dirt) { d.visible = false; scene.add(d); }
  obj.userData.what = 'hazel'; scene.add(obj);
  let steps = [], key = null, t = 0, hop = 0, stride = 0, dig = 0, reach = 0, bow = 0, dug = false;

  // a spot beside something, on the side she comes from, and the way there
  function wayTo([x, y], from, gap) {
    const d = Math.hypot(from[0] - x, from[1] - y) || 1, spot = [x + (from[0] - x) / d * gap, y + (from[1] - y) / d * gap];
    const path = findPath(...from, ...spot) || [], end = path.at(-1) ?? spot, e = Math.hypot(end[0] - x, end[1] - y) || 1;
    return [...path, [x + (end[0] - x) / e * gap, y + (end[1] - y) / e * gap]];       // the last bit straight to it: she may stand closer than the path goes
  }
  function plan(job, now) {
    const cheer = dug ? [{ kind: 'cheer', left: CHEER }] : [], here = [at.x, at.y];
    dug = false;
    if (!job) { steps = [...cheer, { kind: 'walk', path: wayTo([home.x, home.y], here, 0), pace: STROLL }, { kind: 'rest' }]; return; }
    const time = (job.due - now) / 1000 - DIG - GATHER - (cheer.length ? CHEER : 0);
    let first = job.seed ? wayTo(job.seed, here, job.seedGap) : [], from = first.at(-1) ?? here;
    const second = wayTo(job.stump, from, job.stumpGap);
    let far = lengthOf(first, here) + lengthOf(second, from);
    if (far > Math.max(0, time) * FAST) {                            // you just arrived, or she is needed on the other side of the island: she is there already
      [at.x, at.y] = from; at.h = null; first = []; far = lengthOf(second, from);
      if (far > Math.max(0, time) * FAST) { [at.x, at.y] = second.at(-1); steps = [{ kind: 'dig', look: job.stump, due: job.due }, { kind: 'wait' }]; return; }
    }
    const pace = clamp(far / Math.max(1, time), 1.4, FAST);
    steps = [...cheer, { kind: 'walk', path: first, pace }, { kind: 'gather', look: job.seed ?? job.stump, left: GATHER }, { kind: 'walk', path: second, pace, seed: true }, { kind: 'dig', look: job.stump, due: job.due }, { kind: 'wait' }];
  }

  return {
    obj, at,
    get doing() { return steps[0]?.kind ?? 'rest'; },
    remove() { obj.removeFromParent(); dirt.forEach(d => d.removeFromParent()); },
    // job: { id, stump: [x, y], seed: [x, y] or null, stumpGap, seedGap (metres to the middle: roots are wide), due (ms) }, null: nothing to plant. awake: false until the island has paid for her
    update(dt, job, { awake = true, eye = null, now = Date.now() } = {}) {
      t += dt;
      const k = job ? job.id + ':' + Math.round(job.due / 5000) : 'none';
      if (k !== key && (awake || key === null)) { key = k; plan(awake ? job : null, now); }
      let s = steps[0], pace = 0;
      if (s?.kind === 'walk') {
        let left = 0;
        hop += dt * s.pace / (0.55 + 0.22 * s.pace);                                    // one hop is longer the faster she goes
        if (hop % 1 < 0.72) left = s.pace * dt / 0.72;                                  // she only moves while she is in the air
        while (left > 0 && s.path.length) {
          const [x, y] = s.path[0], dx = x - at.x, dy = y - at.y, d = Math.hypot(dx, dy);
          if (d > 0.02) at.yaw += near(at.yaw, Math.atan2(dx, -dy)) * Math.min(1, dt * 12);
          if (d <= left) { at.x = x; at.y = y; left -= d; s.path.shift(); } else { at.x += dx / d * left; at.y += dy / d * left; left = 0; }
        }
        pace = s.pace;
        if (!s.path.length) steps.shift();
      } else if (s?.kind === 'gather' || s?.kind === 'cheer') { if ((s.left -= dt) <= 0) steps.shift(); }
      else if (s?.kind === 'dig' && now >= s.due) { steps.shift(); dug = true; }
      if (s?.look) at.yaw += near(at.yaw, Math.atan2(s.look[0] - at.x, -(s.look[1] - at.y))) * Math.min(1, dt * 8);
      if (s?.kind === 'rest') at.yaw += near(at.yaw, home.yaw) * Math.min(1, dt * 4);
      obj.visible = !eye || Math.hypot(eye.x - at.x, -eye.z - at.y) < 130;
      if (!obj.visible) { for (const d of dirt) d.visible = false; return; }

      // ---- how she looks while she does it
      const ease = (v, to, speed) => v + (to - v) * Math.min(1, dt * speed), what = s?.kind;
      stride = ease(stride, pace ? 1 : 0, 9); dig = ease(dig, what === 'dig' ? 1 : 0, 6); reach = ease(reach, what === 'gather' ? 1 : 0, 6);
      const u = hop % 1, air = u < 0.72 ? u / 0.72 : 0, jump = 4 * air * (1 - air) * stride, joy = what === 'cheer' ? Math.abs(Math.sin(s.left * 7)) * 0.22 : 0;
      const last = what === 'dig' ? clamp(1 - (s.due - now) / 1300, 0, 1) : 0;           // the seed goes in: one deep bow
      bow = ease(bow, 0.42 * dig + 0.22 * last, 10);
      const h = groundAt(at.x, at.y), fx = Math.sin(at.yaw) * 0.3, fy = -Math.cos(at.yaw) * 0.3;
      at.h = at.h == null || Math.abs(h - at.h) > 1.5 ? h : ease(at.h, h, 14);
      const slope = Math.atan2(groundAt(at.x + fx, at.y + fy) - groundAt(at.x - fx, at.y - fy), 0.6);
      obj.position.set(at.x, at.h + jump * 0.26 + joy, -at.y);
      obj.rotation.set(clamp(-slope, -0.4, 0.4) + (awake ? bow + stride * (0.22 - 0.42 * (air ? 1 - air : 0.5)) : 0), at.yaw, 0, 'YXZ');
      const idle = awake ? 1 - Math.max(stride, dig, reach) : 0;
      head.rotation.x = -0.45 * reach - 0.25 * bow + 0.10 * stride + (awake ? 0 : 0.28);        // still asleep beside the store
      head.rotation.y = idle * 0.55 * Math.sin(t * 0.6) * Math.sin(t * 0.23 + 1); head.rotation.z = idle * 0.12 * Math.sin(t * 0.9);
      const wag = awake ? 1 : 0.25;
      tail.rotation.x = wag * (0.05 * Math.sin(t * 1.7) + 0.28 * jump - 0.10 * stride); tail.rotation.z = wag * (0.07 * Math.sin(t * 1.1) + 0.16 * joy * Math.sin(t * 20));
      tip.rotation.x = tail.rotation.x;
      tip.position.copy(TIP.copy(rest.tip).sub(rest.tail).applyEuler(tail.rotation)).add(rest.tail);     // it sits on the end of the tail
      arms.forEach((a, i) => { a.rotation.x = dig * (0.95 + 0.55 * Math.sin(t * 17 + i * Math.PI)) * (1 - last) + 0.8 * last - reach * (0.75 + 0.35 * Math.sin(t * 6 + i * 1.6)) - joy * 5; });
      legs.forEach(l => { l.rotation.x = stride * (air ? 0.65 * (air - 0.35) : -0.1); });
      for (const c of cogs) c.rotation.x += dt * (awake ? 0.5 + 7 * stride + 9 * dig : 0);
      seed.visible = !!s?.seed || (what === 'gather' && s.left < 1.2) || (last > 0 && last < 0.8);
      seed.position.copy(rest.seed); if (last) seed.position.y -= 0.30 * last;
      dirt.forEach((d, i) => {
        const f = (t * 1.9 + i / dirt.length) % 1, a = i * 2.4 + Math.floor(t * 1.9 + i / dirt.length) * 1.7;
        d.visible = dig > 0.6 && !last;
        if (!d.visible) return;
        const r = 0.62 + 0.35 * f, x = at.x + Math.sin(at.yaw) * r + Math.cos(a) * 0.45 * f, y = at.y - Math.cos(at.yaw) * r + Math.sin(a) * 0.45 * f;
        d.position.set(x, at.h + 0.06 + 1.7 * f * (1 - f), -y); d.rotation.set(f * 5, a, 0); d.scale.setScalar(0.7 + 0.5 * Math.sin(a * 3));
      });
    },
  };
}
const CLOD = new THREE.DodecahedronGeometry(0.05, 0), EARTH = new THREE.MeshLambertMaterial({ color: '#6b4a2f' }), TIP = new THREE.Vector3();
