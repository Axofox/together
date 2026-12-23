// The quarry, Mole & Mallet: a mechanical mole that digs into the mountain behind the lake (model: tools/quarry.py). A wagon brings the stone out on
// rails, tips it onto the heap and is pulled back in by the winch. Its own metres: front at -y. The game and the Studio both read this file.
import { RULES } from './net.js';
import { siteToIsland } from './plots.js';

// where the rock begins, x metres from the tunnel: a bowl, the same as front() in the model
const front = (x) => 1.35 - 3 * Math.min(1, Math.abs(x) / 8.4) ** 2.1;
const rock = [];
for (let x = -8.7; x <= 8.75; x += 0.725) rock.push([x, front(x) + 0.35, x, 5.2]);

// fp ends behind the front of the rock: from there the hill climbs again and closes behind the ledges.
export const QUARRY = {
  x: -42, y: 28, yaw: -0.4, fp: [-9, -6.6, 9, 2], margin: 1, model: 'quarry', name: 'Mole & Mallet',
  // the parts that block walking
  solid: [...rock, [-1.4, 0.45, -1.4, 0.45], [1.4, 0.45, 1.4, 0.45],                        // the ledges, the posts of the tunnel
    [-0.45, -5.6, 0.45, 1.2],                                                             // the rails: nobody gets run over
    [-4.4, -4.9, -1.9, -3.7], [-3.4, -5.7, -3.4, -5.7], [-3.33, -2.95, -3.33, -2.95],          // the heap and its three big blocks
    [2.1, -2.3, 6.4, -1.5], [4.3, -5.7, 5.2, -4.6], [5.9, -5.2, 6.7, -4.3],                    // winch and boiler, stacks of cut stone
    [-7.2, -6.62, -4.6, -6.62], [3.05, -6.35, 3.05, -6.35], [-5.55, -1.55, -5.55, -1.55], [-6.72, -2.62, -6.72, -2.62]],   // name board, lamp post, barrel, box
};
// Where you break stone: { stand, block }, a place in front of each big block of the heap.
export const SPOTS = [[[-5.55, -4.25], [-4.47, -4.25]], [[-3.45, -6.75], [-3.4, -5.72]], [[-3.45, -1.85], [-3.33, -2.9]]].map(([stand, block]) => ({ stand, block }));
// The dirt road runs below the yard, and stone steps lead up to it (site/steps.js): x of their middle, y where they start and where they end.
export const QUARRY_STEPS = { x: -1, foot: -12.2, top: -8.1, road: -14.4 };
QUARRY.open = (x, y) => y < QUARRY_STEPS.top && Math.abs(x - QUARRY_STEPS.x) < 2.6;          // the ground there belongs to the steps
// The hill rises behind it, so the ground is cut to the height in front, not to the middle one.
export function quarryLevel(height) {
  const [x0, y0, x1] = QUARRY.fp, at = [0, 1, 2, 3, 4, 5].map(i => height(...siteToIsland(QUARRY, x0 + (x1 - x0) * i / 5, y0 - 1.4)));
  return at.reduce((a, h) => a + h, 0) / at.length;
}

// ---------------------------------------------------------------- the wagon
// One round, in seconds: full and out of the dark, up to the heap, tip, wait for the last stone, back to the winch. It follows the clock, so all friends see the same.
const ROUND = 36, OUT = [4, 13], TIP = [14.5, 16.3], UP = [18.3, 20], BACK = [21.5, 29.5];
const DEEP = 7.4, WHEEL = 0.21, DRUM = 0.24, TILT = 1.0;     // metres into the hill, radius of a wheel and of the rope on the winch, how far the bucket tips
const ease = (t, [a, b]) => { const u = Math.max(0, Math.min(1, (t - a) / (b - a))); return u * u * (3 - 2 * u); };
// t: seconds. in: metres into the hill, tip: 0 to 1, slide: how far the stones have slid out (0 to 1), pulling: the winch is at work
export function wagonAt(t) {
  t = ((t % ROUND) + ROUND) % ROUND;
  return { in: DEEP * (1 - ease(t, OUT) + ease(t, BACK)), tip: ease(t, TIP) - ease(t, UP), slide: ease(t, [15.4, 16.6]), full: t < 16.6 || t > BACK[1], pulling: t > BACK[0] && t < BACK[1] };
}
// shop: what loadShop returned. show.update(stone): stone is what the village has, or null
export function runQuarry(shop) {
  const node = (n) => shop.obj.getObjectByName(n), parts = ['wagon', 'axle_a', 'axle_b', 'bucket', 'load'].map(n => ({ o: node(n), at: node(n).position.clone() }));
  const [, a, b, bucket, load] = parts.map(p => p.o), drum = node('drum'), stock = RULES.quarry.pile.map((_, i) => node('stock_' + (i + 1)));
  let state = null;
  function update(stone = null, seconds = Date.now() / 1000) {
    state = wagonAt(seconds);
    for (const { o, at } of parts) o.position.z = at.z - state.in;
    a.rotation.x = b.rotation.x = -state.in / WHEEL;
    drum.rotation.x = state.in / DRUM;
    bucket.rotation.z = load.rotation.z = state.tip * TILT;
    load.visible = state.full;
    load.position.x = parts[4].at.x - state.slide * 0.95; load.position.y = parts[4].at.y - state.slide * 0.75;     // down the bucket's floor, onto the heap
    load.scale.setScalar(1 - state.slide * 0.25);
    stock.forEach((s, i) => { if (s) s.visible = stone == null || stone >= RULES.quarry.pile[i]; });
    if (state.pulling) shop.kick();                                              // steam for the winch
  }
  update();
  return { update, get state() { return state; } };
}
