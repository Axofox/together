// The bonfire, Toast & Toad: where everything stands. It lies under the giant lantern tree, on its north side (Tina, 2026-12-26: it covered a player's garden
// behind the wood workshop). Homes and gardens keep off the tree, so nobody builds there. A copper toad with bellows for a throat keeps it burning.
// Model: tools/bonfire.py, files site/assets/shops/bonfire*.
// Its own metres, like every plot: the fire at 0, 0, front (where you come in, from the landing) at -y. To move it, change x, y and yaw (and its path in site/dirtroads.js).
export const BONFIRE = { x: -94, y: -36, yaw: Math.PI, fp: [-5.6, -5.6, 5.6, 5.6], margin: 0.5, soft: 5, model: 'bonfire', name: 'Toast & Toad' };

const at = (deg, r) => [+(r * Math.cos(deg * Math.PI / 180)).toFixed(2), +(r * Math.sin(deg * Math.PI / 180)).toFixed(2)];      // 0: right, 90: back, 270: front
// Four logs in a ring, two people on each (nodes log_1 to log_4). Everyone looks at the fire.
export const LOGS = [325, 22, 158, 215].map(deg => ({ deg, r: 4.3, length: 2.0 }));
export const SEAT_UP = 0.40;                                          // the top of a log above the ground
export const SEATS = LOGS.flatMap(l => [-6.2, 6.2].map(d => at(l.deg + d, l.r - 0.05)));
// Standing close to the fire, with a stick. The stones end at 1.35 m.
export const ROAST = [270, 315, 0, 45, 135, 180, 225].map(deg => at(deg, 1.95));
// Free, flat ground for dancing round the fire: nothing stands between these two radii.
export const DANCE = { inner: 2.2, outer: 3.35, r: 2.8 };
// A low round stage for whoever sings or plays the guitar: up is its floor above the ground, you look at the fire.
export const STAGE = { x: at(123, 4.3)[0], y: at(123, 4.3)[1], r: 0.85, up: 0.24 };
// The barrel with sticks and marshmallows, and where you stand to take one.
export const TREATS = { x: at(57, 4.4)[0], y: at(57, 4.4)[1], stand: at(57, 3.4) };
// The light of the fire: metres above the ground, for one real light and the sparks.
export const FIRE = { up: 1.0, sparks: 1.7, r: 1.35 };

// What blocks walking, as in site/plots.js: [x0, y0, x1, y1] in its own metres. Logs lie at an angle, so each is a row of small squares.
const spot = ([x, y], h = 0.12) => [x - h, y - h, x + h, y + h].map(v => +v.toFixed(2));
export const SOLID = [
  [-0.95, -0.95, 0.95, 0.95], [-1.25, -0.4, 1.25, 0.4], [-0.4, -1.25, 0.4, 1.25],                                                       // the fire
  ...LOGS.flatMap(l => [-10, -5, 0, 5, 10].map(d => spot(at(l.deg + d, l.r)))),
  [-0.8, 4.2, 0.8, 5.5], spot([0, 3.96]),                                                                                                                // the toad and its pipe
  spot([STAGE.x, STAGE.y], 0.6), spot([TREATS.x, TREATS.y], 0.4),
  spot(at(123, 5.3), 0.2), spot(at(44, 5.25), 0.4),                                                                                     // the horn, the firewood
  spot(at(247, 4.7)), spot(at(293, 4.7)),                                                                                             // lantern poles at the way in
];
