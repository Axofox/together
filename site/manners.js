// How each of the 16 villagers carries themselves: a walk of their own, and a small scene of their trade when they stand still, with the tool from
// their picture (`hold_L`, `hold_R` and `prop` in site/islanders.json). For show only: nothing is saved or sent, every screen plays its own.
// Angles in radians. x: a positive one swings a limb back, lowers a raised hand, bows body and head forward; y turns to the left; z leans.
import * as THREE from 'three';
import { takeOut } from './islanders.js';

// pace: steps a second (1 is the common walk), leg, arm: how far they swing, bob: up and down, roll: from foot to foot, twist: shoulders against hips,
// lean: forward, out: arms away from the body, reach: arms held forward, nod: head with the steps, look: head from side to side
const PLAIN = { pace: 1, leg: 0.7, arm: 0.6, bob: 0.06, roll: 0, twist: 0, lean: 0, out: 0, reach: 0, nod: 0, look: 0 };
export const WALKS = {
  Pip: { pace: 1.12, arm: 0.85, bob: 0.085, twist: 0.10, lean: 0.05, nod: 0.05 },                     // always a next idea: brisk, with a bounce
  Finn: { pace: 0.94, leg: 0.62, arm: 0.35, roll: 0.12, out: 0.22 },                                  // rubber boots: from one foot to the other
  Jun: { pace: 1.2, leg: 0.78, arm: 0.95, bob: 0.075, lean: 0.17, twist: 0.08 },                      // the post is late, nearly a run
  Moss: { pace: 0.98, leg: 0.6, arm: 0.25, bob: 0.03, lean: 0.12, reach: 0.25, look: 0.5 },           // quiet steps, eyes left and right
  Bea: { pace: 1.04, arm: 0.12, bob: 0.08, roll: 0.10, out: 1.05, lean: 0.10 },                       // arms are wings
  Sol: { pace: 0.86, leg: 0.74, arm: 0.5, bob: 0.045, roll: 0.07, twist: 0.16, out: 0.26 },           // broad and heavy
  Wren: { pace: 1.06, arm: 0.45, bob: 0.10, roll: 0.04, out: 0.14, nod: 0.03, look: 0.12 },           // nearly skipping
  Kit: { pace: 0.92, leg: 0.68, arm: 0.45, roll: 0.17, twist: 0.06, out: 0.12 },                      // the deck still moves
  Zuri: { pace: 0.98, leg: 0.5, arm: 0.16, bob: 0.015, lean: -0.03, out: 0.10 },                      // floats along
  Ash: { pace: 0.9, leg: 0.52, arm: 0.28, bob: 0.03, lean: 0.14, nod: 0.04, roll: 0.05 },             // hands deep down, a shuffle
  Mina: { pace: 1, leg: 0.6, arm: 0.5, bob: 0.05, roll: 0.09, twist: 0.24, out: 0.16 },               // the skirt swings
  Rio: { pace: 1, arm: 0.7, bob: 0.05, twist: 0.14, roll: 0.06, beat: true },                         // there is always a tune: two bounces a step
  Nell: { pace: 1.3, leg: 0.5, arm: 0.28, bob: 0.035, reach: 0.35, lean: 0.05 },                      // small quick steps
  Oak: { pace: 0.92, leg: 0.8, arm: 0.42, bob: 0.05, lean: -0.04 },                                   // measures the way with long, even steps
  Lumi: { pace: 1.14, leg: 0.52, arm: 0.10, bob: 0.055, reach: 0.8, roll: 0.03 },                     // as if carrying a tray
  Theo: { pace: 1, leg: 0.68, arm: 0.6, bob: 0.03, ticks: true },                                     // clockwork: tick, tick, tick
};
for (const n in WALKS) WALKS[n] = { ...PLAIN, ...WALKS[n] };
export const paceOf = (w) => WALKS[w.obj?.userData.who]?.pace ?? 1;

const { sin, cos, abs, max, min, PI, floor } = Math;
const ease = (v) => { const t = min(1, max(0, v)); return t * t * (3 - 2 * t); }, during = (t, a, b, soft = 0.3) => ease((t - a) / soft) * ease((b - t) / soft);
const tick = (p, n = 4) => { const u = p / PI * n, i = floor(u); return (i + ease((u - i) * 2.6)) * PI / n; };        // the same way in small jerks

// Scenes: [seconds, what happens at the moment t]. `tool` moves the hand with the tool, from the way the picture holds it.
const SCENES = {
  Pip: [5.2, (t, g) => {                                             // turns a nut that sits tight
    const pull = sin(t * 5) * during(t, 0.8, 4.2); g.tool(-0.25 + 0.30 * pull, 0, -0.30 * pull); g.arm('L', -0.9 * during(t, 0.6, 4.4), -0.35); g.head(0.20, -0.28, 0.05 * pull); g.body(0.10, -0.12 - 0.08 * pull, 0);
    g.hop(0.10 * abs(sin(max(0, t - 4.35) * 7)) * during(t, 4.3, 5.1, 0.1)); }],
  Finn: [5.4, (t, g) => {                                            // the fish in the bucket is not asleep
    const kick = sin(t * 23) * (during(t, 1.6, 2.2, 0.1) + during(t, 3.3, 4.1, 0.1)); g.tool(-0.35, 0, 0.06 * kick); g.prop(0, 0, 0.16 * kick); g.head(0.30, 0.45, 0); g.body(0.06, 0.12, -0.05);
    const oh = during(t, 3.3, 4.6); g.arm('R', -1.5 * oh, -0.5 * oh); g.hop(0.05 * during(t, 3.3, 3.6, 0.1)); }],
  Jun: [5.6, (t, g) => {                                             // whose letter is this? Ah, I know
    const read = during(t, 0.4, 3.6); g.tool(-0.15, -0.25 * read, 0); g.head(0.16 * read, 0.30 * read + 0.12 * sin(t * 4) * read, 0.10 * sin(t * 1.4) * read);
    const know = during(t, 3.8, 5.3, 0.2); g.tool(-0.55 * know, 0.35 * know, 0.10 * sin(t * 12) * know); g.head(-0.12 * know, 0, 0); g.hop(0.12 * abs(sin((t - 3.8) * 6)) * know); }],
  Moss: [5.8, (t, g) => {                                            // smells mushrooms, takes one out of the basket, eats it
    const sniff = during(t, 0.2, 2.0), grab = during(t, 2.0, 3.1), eat = during(t, 3.3, 5.5); g.head(-0.22 * sniff + 0.03 * sin(t * 14) * sniff, -0.55 * sin(t * 1.6) * sniff - 0.35 * grab, 0);
    g.arm('R', 1.0 * grab, -0.45 * grab); g.body(0, -0.28 * grab, 0); g.arm('R', -2.05 * eat, 0.42 * eat); g.head((0.10 + 0.05 * sin(t * 13)) * eat, 0, 0.05 * sin(t * 6.5) * eat); }],
  Bea: [5.6, (t, g) => {                                             // the glider takes off, turns a bow and lands
    const fly = during(t, 0.5, 5.0, 0.6), a = t * 2.3; g.tool((-0.75 + 0.45 * sin(a)) * fly, 0.60 * cos(a) * fly, 0.20 * sin(a) * fly); g.prop(0.25 * cos(a) * fly, 0, -0.45 * cos(a) * fly);
    g.head(-0.20 * fly - 0.15 * sin(a) * fly, 0.35 * cos(a) * fly + 0.15, 0.06 * cos(a)); g.body(0, 0.14 * cos(a) * fly, 0.09 * cos(a) * fly); g.arm('R', 0, -0.75 * fly); }],
  Sol: [5.0, (t, g) => {                                             // three strikes on the anvil, then a look at the work
    const on = during(t, 0.4, 3.7), u = ((t - 0.4) / 1.1) % 1, up = on * (u < 0.6 ? ease(u / 0.6) : 1 - ((u - 0.6) / 0.16) ** 2 * (u < 0.76 ? 1 : 0) - (u >= 0.76 ? 1 : 0)); g.tool(-1.25 * up + 1.0 * on * (1 - up), 0, 0.05 * up);
    g.body(0.22 * on - 0.24 * up, 0.10 * on * (1 - up), 0); g.arm('R', -0.75 * on, 0.15 * on); g.head(0.22 * on - 0.10 * up, 0.12 * on, 0); const see = during(t, 3.8, 4.9); g.head(0.05 * see, 0.25 * see, 0.14 * see); }],
  Wren: [5.8, (t, g) => {                                            // waters whatever grows at their feet
    const pour = during(t, 0.7, 4.9, 0.6), s = sin(t * 1.9); g.tool(-0.55 * pour, (-0.30 + 0.35 * s) * pour, 0); g.prop(0, 0, -0.62 * pour); g.body(0.14 * pour, (0.10 + 0.14 * s) * pour, 0); g.head(0.20 * pour, (0.18 + 0.24 * s) * pour, 0.08 * sin(t * 1.3) * pour); g.arm('R', 0.25 * pour, -0.45 * pour); }],
  Kit: [6.4, (t, g) => {                                             // looks for a sail along the horizon
    const look = during(t, 0.6, 4.6, 0.5), way = 0.6 * sin((t - 0.6) * 1.25); g.tool(-1.02 * look, -0.42 * look, 0); g.prop(0.42 * look, 0, 0); g.turn(way * look); g.head(-0.06 * look, 0.18 * look, 0.05 * look); g.arm('R', 0.10 * look, -0.55 * look); g.body(-0.04 * look, 0, 0);
    const hey = during(t, 4.9, 6.2); g.arm('R', -2.75 * hey, (-0.15 + 0.35 * sin(t * 12)) * hey); }],
  Zuri: [6.0, (t, g) => {                                            // lifts the moon lantern and looks into the dark
    const up = during(t, 0.4, 5.3, 0.7), s = sin(t * 1.15 - 0.6); g.tool(-1.25 * up, 0.30 * s * up, 0); g.prop(1.15 * up + 0.10 * sin(t * 2.6) * up, 0, 0.12 * sin(t * 2.1)); g.head(-0.08 * up, 0.55 * s * up, 0); g.body(0, 0.20 * s * up, 0); }],
  Ash: [5.8, (t, g) => {                                             // sweeps a chimney, breathes the soot, sneezes
    const work = during(t, 0.4, 3.2); g.tool((-1.0 - 0.45 * sin(t * 8)) * work, 0, 0); g.head(-0.30 * work, 0.15 * work, 0); g.arm('R', -0.4 * work, -0.2 * work);
    const in_ = during(t, 3.4, 4.3, 0.5), out = during(t, 4.32, 4.75, 0.08); g.head(-0.38 * in_ + 0.50 * out, 0, 0); g.body(-0.10 * in_ + 0.34 * out, 0, 0); g.arm('R', -1.7 * max(in_, out), 0.35 * max(in_, out)); g.hop(0.05 * out); }],
  Mina: [5.8, (t, g) => {                                            // swirls the potion, looks closely, jumps back
    const swirl = during(t, 0.3, 2.9), a = t * 7; g.tool((-0.20 + 0.12 * sin(a)) * swirl, 0.14 * cos(a) * swirl, 0); g.prop(0.16 * sin(a) * swirl, 0, 0.16 * cos(a) * swirl); g.head(0.05 * swirl, 0.40 * swirl, 0);
    const near = during(t, 2.9, 4.1); g.tool(-0.30 * near, -0.18 * near, 0); g.head(0.14 * near, 0.42 * near, 0.12 * near); g.body(0.10 * near, 0.08 * near, 0); const puff = during(t, 4.15, 5.3, 0.12); g.tool(0.10 * puff, 0.45 * puff, 0); g.body(-0.16 * puff, 0, 0); g.head(-0.12 * puff, 0.15 * puff, 0); g.arm('R', -1.2 * puff, -0.7 * puff); g.hop(0.09 * during(t, 4.12, 4.4, 0.12)); }],
  Rio: [7.0, (t, g) => {                                             // a short tune, one foot keeps the time
    const on = during(t, 0.4, 6.6, 0.4), a = t * 4.2, air = sin(a) * on; g.squeeze(1 + 0.13 * air); g.tool(0.03 * air, 0.17 * air, 0); g.arm('R', 0, 0, -0.17 * air); g.body(0, 0.10 * sin(a / 2) * on, 0.09 * sin(a / 2) * on); g.head(0.06 * abs(sin(a)) * on, 0.10 * sin(a / 2) * on, -0.14 * sin(a / 2) * on); g.leg('R', -0.28 * max(0, sin(a * 2)) * on); }],
  Nell: [5.6, (t, g) => {                                            // measures cloth between the hands, twice, and nods
    const on = during(t, 0.2, 4.5), wide = during(t, 1.0, 2.2) + during(t, 2.9, 4.1); for (const [n, s] of [['L', 1], ['R', -1]]) g.arm(n, -1.20 * on, s * 0.10 * on, s * (-0.10 + 0.95 * wide) * on); g.head(0.15 * on, 0.42 * sin((t - 1) * 2.4) * wide, 0);
    const yes = during(t, 4.4, 5.5, 0.2); g.head(0.13 * sin(t * 11) * yes, 0, 0); }],
  Oak: [5.8, (t, g) => {                                             // tap, tap, thumb
    const on = during(t, 0.3, 2.5), hit = max(0, sin((t - 0.4) * 7.5)); g.arm('R', -1.05 * on, 0.45 * on); g.tool((-0.65 * hit + 0.55 * (1 - hit)) * on, -0.35 * on, 0); g.head(0.26 * on, 0, 0); g.body(0.10 * on, 0, 0);
    const ow = during(t, 2.55, 5.2, 0.12); g.arm('R', (-1.5 + 0.10 * sin(t * 26)) * ow, (-0.35 + 0.38 * sin(t * 24)) * ow); g.head(0.05 * ow, -0.35 * ow, 0.09 * sin(t * 12) * ow); g.body(0, -0.08 * ow, 0); g.hop(0.09 * abs(sin((t - 2.55) * 8)) * during(t, 2.55, 3.7, 0.1)); }],
  Lumi: [5.6, (t, g) => {                                            // the bread is still warm
    const smell = during(t, 0.4, 3.0, 0.5); g.tool(-0.12 * smell, -0.30 * smell, 0); g.head((0.10 - 0.12 * ease((t - 1.4) / 1.2)) * smell, 0.40 * smell, -0.16 * smell); g.body(0.04 * smell, 0.10 * smell, 0);
    const joy = during(t, 3.0, 5.3); g.body(0, 0, 0.09 * sin(t * 5) * joy); g.head(-0.08 * joy, 0, 0.15 * sin(t * 5) * joy); g.arm('R', -0.7 * joy, -0.35 * joy); g.hop(0.05 * abs(sin(t * 5)) * joy); }],
  Theo: [6.4, (t, g) => {                                            // runs down like a clock, then the key on the back turns and off it goes again
    const slow = ease((t - 0.3) / 2.4) * ease((5.2 - t) / 0.35), wound = during(t, 3.6, 5.2, 0.1), jerk = tick((t - 3.6) * 4) - (t - 3.6) * 4; g.body((0.26 + 0.14 * jerk) * slow, 0, 0.05 * jerk * wound); g.head(0.50 * slow - 0.10 * jerk * wound, 0, 0.12 * slow); g.arm('L', -0.30 * slow, 0); g.arm('R', -0.30 * slow, 0);
    const go = during(t, 5.2, 6.2, 0.1), k = tick(t * 9, 2); g.arm('L', -0.9 * sin(k) * go, 0); g.arm('R', 0.9 * sin(k) * go, 0); g.head(-0.08 * go, 0.25 * sin(k) * go, 0); }],
};
export const SCENE_NAMES = Object.keys(SCENES);

const E = new THREE.Euler(), V = new THREE.Vector3(), SHOULDERS = ['head', 'arm_L', 'arm_R'], ALL = ['body', ...SHOULDERS, 'leg_L', 'leg_R'];
function tilt(P, x, y, z, lift) {                                     // the body leans over the hips, head and shoulders come along
  const hip = P.body.userData.home;
  P.body.rotation.set(x, y, z); P.body.position.y = hip.y + lift; E.set(x, y, z);
  for (const n of SHOULDERS) { V.copy(P[n].userData.home).sub(hip).applyEuler(E).add(hip); P[n].position.set(V.x, V.y + lift, V.z); P[n].rotation.y += y; }
}
function rest(w) {                                                    // back to how everyone else expects the parts
  const P = w.parts;
  for (const n of ALL) { const o = P[n]; if (!o) continue; o.position.x = o.userData.home.x; o.position.z = o.userData.home.z; o.rotation.y = 0; if (!n.startsWith('leg')) o.rotation.z = 0; }
  if (P.body) P.body.position.y = P.body.userData.home.y;
  w.spin = 0; w.mannered = false;
}
export function endScene(w) {
  if (w.scene) { w.scene = null; takeOut(w.obj, 0); for (const n of ['leg_L', 'leg_R']) w.parts[n].position.y = w.parts[n].userData.home.y; }
  w.still = 0; w.spin = 0;
}
function settle(w) { if (w.sceneOf !== w.obj) Object.assign(w, { sceneOf: w.obj, scene: null, still: 0, wait: 3 + Math.random() * 5 }); }          // another look: the old scene went with the old model
export function playScene(w) { settle(w); const s = SCENES[w.obj.userData.who]; if (s && !w.scene) w.scene = { t: 0, seconds: s[0], run: s[1], k: 0 }; return !!w.scene; }

// After the common walk (animateBase): theirs. free: nothing else moves this villager; quiet: free hands and time for a scene
export function carryYourself(w, dt, free, quiet) {
  const P = w.parts, W = WALKS[w.obj.userData.who];
  if (!W || !P.body || !P.head || !P.arm_L || !P.arm_R) return;
  settle(w);
  if (!free) { if (w.scene) endScene(w); w.still = 0; if (w.mannered) rest(w); return; }
  const m = w.move, p = W.ticks ? tick(w.phase) : w.phase, s = sin(p), c = cos(p), idle = (1 - m) * sin(w.phase * 0.7) * 0.04;
  const add = { body: [w.lean * m + W.lean * m, W.twist * s * m, W.roll * c * m], head: [W.nod * abs(c) * m, W.look * sin(w.phase * 0.27) * m, (1 - m) * sin(w.phase * 0.5) * 0.04 - W.roll * 0.6 * c * m] };
  let lift = (W.beat ? abs(sin(p * 2)) : abs(c)) * W.bob * m + (1 - m) * sin(w.phase) * 0.008;
  for (const [n, d] of [['L', 1], ['R', -1]]) {
    P['leg_' + n].rotation.x = d * s * W.leg * m;
    P['arm_' + n].rotation.set((-d * s * W.arm - W.reach) * m + d * idle, 0, d * W.out * m * (1 - 0.12 * abs(c)));
  }
  w.mannered = true; w.spin = 0;
  // the scene
  w.still = quiet && m < 0.05 ? w.still + dt : 0;
  if (!w.scene && w.still > w.wait) { playScene(w); w.wait = 9 + Math.random() * 9; }
  const S = w.scene;
  if (S) {
    S.t += dt; w.still = 0;
    const want = quiet && m < 0.3 ? min(1, S.t / 0.4, (S.seconds - S.t) / 0.4) : 0;
    S.k = want < S.k ? max(want, S.k - dt * 6) : want;               // walking off: the tool is away in a moment
    if (S.k <= 0 && S.t > 0.1 || S.t >= S.seconds) endScene(w);
    else {
      const k = ease(S.k), own = takeOut(w.obj, k), tool = [0, 0, 0], prop = [0, 0, 0], arms = { L: P.arm_L, R: P.arm_R }, mix = (to, ...r) => r.forEach((v, i) => { to[i] += v * k; });
      let squeeze = 1, hop = 0;
      S.run(S.t, {
        body: (...r) => mix(add.body, ...r), head: (...r) => mix(add.head, ...r), tool: (...r) => mix(tool, ...r), prop: (...r) => mix(prop, ...r), hop: (h) => { hop = h * k; }, turn: (a) => { w.spin = a * k; }, squeeze: (v) => { squeeze = v; },
        arm: (n, x, z, y = 0) => { const r = arms[n].rotation; r.x += x * k; r.y += y * k; r.z += z * k; }, leg: (n, x) => { P['leg_' + n].rotation.x += x * k; },
      });
      lift += hop; for (const n of ['leg_L', 'leg_R']) P[n].position.y = P[n].userData.home.y + hop;                  // both feet off the ground
      tilt(P, ...add.body, lift); P.head.rotation.set(add.head[0], add.head[1] + add.body[1], add.head[2]);
      if (own) {                                                      // the arm with the tool takes the place of the empty one
        for (const [n, arm] of Object.entries(own.arms)) {
          const empty = P['arm_' + n], main = n === own.hand; arm.position.copy(empty.position);
          if (main) arm.rotation.set(tool[0] + (1 - k) * 0.9, tool[1] + add.body[1], tool[2]); else arm.rotation.set(empty.rotation.x + (1 - k) * 0.9, empty.rotation.y, empty.rotation.z);
        }
        if (own.prop) { own.prop.rotation.set(...prop); own.prop.scale.set(k * squeeze, k, k); }
      }
      return;
    }
  }
  tilt(P, ...add.body, lift); P.head.rotation.set(add.head[0], add.head[1], add.head[2]);
}
