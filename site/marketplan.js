// The farmers market, Pumpkin & Piston: where everything stands. It lies in the middle of the farms (site/farm.js, site/livestock.js), its front looks
// to the farm lane. Models: tools/market.py, files site/assets/shops/market_*. Play: site/market.js.
// Market metres like every plot: front at -y (the farm lane, east), x to the right seen from there (north). Things have their own metres the same way.
import { siteToIsland } from './plots.js';

export const MARKET = { x: -66.5, y: -62, yaw: Math.PI / 2, fp: [-14.5, -13.6, 14.5, 13.2], margin: 1, name: 'Pumpkin & Piston' };

// A thing that stands on the market: x, y, yaw in market metres. solid: the parts that block walking, in its own metres (front at -y).
const STALL = [[-1.6, -0.85, 1.6, 0.95]];
// stand: where the customer stands (own metres), looking at the counter
export const STALLS = [
  { id: 'hen', model: 'market_eggs', x: -6.3, y: -9, yaw: Math.PI / 2, stand: [0, -2.0], solid: STALL },
  { id: 'cow', model: 'market_milk', x: 6.3, y: -9, yaw: -Math.PI / 2, stand: [0, -2.0], solid: STALL },
  { id: 'pig', model: 'market_truffles', x: -6.3, y: -3, yaw: Math.PI / 2, stand: [0, -2.0], solid: STALL },
  { id: 'goat', model: 'market_wool', x: 6.3, y: -3, yaw: -Math.PI / 2, stand: [0, -2.0], solid: STALL },
];
// two people face each other under the big heart
export const KISS = { model: 'market_kiss', x: 11.4, y: 3, yaw: -Math.PI / 2, stands: [[-0.42, -1.75], [0.42, -1.75]], solid: [[-1.7, -0.75, 1.7, 0.9]] };
// up to six in a gentle bow before the painted island. lens: where the picture is taken from, [x, y, height above the ground]; aim: what it looks at.
// The camera on its tripod is the node `camera`: hide it while the picture is taken.
export const PHOTO = { model: 'market_photo', x: -12.7, y: 4.8, yaw: Math.PI / 2, lens: [0, -5.3, 1.5], aim: [0, 0, 1.15],
  stands: [[-0.42, -1.25], [0.42, -1.25], [-1.26, -1.10], [1.26, -1.10], [-2.05, -0.85], [2.05, -0.85]], solid: [[-2.9, 0.1, 2.9, 0.7], [-0.3, -5.6, 0.3, -5.0]] };
// The wheel turns round its own y axis (the node `wheel`), gondola_1 to gondola_8 are children of the root and hang from the rim:
// number i hangs at angle (i - 1) * 45 degrees from the bottom. seats: where two sit, in a gondola's own metres from where it hangs (x, y, height of the seat).
export const WHEEL = { model: 'market_wheel', x: 0, y: 9.8, yaw: 0, axle: 6.0, radius: 4.2, gondolas: 8, seats: [[-0.34, 0.14, -1.01], [0.34, 0.14, -1.01]],
  board: [0, -2.7], solid: [[-3.3, -1.5, -2.2, 1.7], [2.2, -1.5, 3.3, 1.7], [-0.2, 1.8, 2.2, 2.3], [-1.0, -1.9, 1.0, -1.0], [1.6, -1.7, 1.6, -1.7]] };
export const DECOR = [
  { model: 'market_arch', x: 0, y: -13.0, yaw: 0, solid: [[-2.5, -0.1, -2.4, 0.1], [2.4, -0.1, 2.5, 0.1]] },
  { model: 'market_lights', x: 0, y: -6, yaw: 0, solid: [[0, 0, 0, 0], ...[-1, 1].flatMap(s => [-6, 0, 6].map(y => [s * 5, y, s * 5, y]))] },
  { model: 'market_cart', x: 9.2, y: -12.0, yaw: 0.35, solid: [[-1.2, -0.5, 1.2, 0.5]] },
  { model: 'market_harvest', x: -9.0, y: -12.0, yaw: -0.2, solid: [[-1.3, -0.4, 1.3, 0.6]] },
  // soup from the pot, drinks at the barrel tables. stand: where you stand for it (own metres)
  { model: 'market_table', stand: [0, -0.95], x: 11.2, y: 9.4, yaw: 0.3, solid: [[-0.1, -0.1, 0.1, 0.1]] },
  { model: 'market_table', stand: [0, -0.95], x: -7.6, y: 10.2, yaw: 1.2, solid: [[-0.1, -0.1, 0.1, 0.1]] },
  { model: 'market_spit', stand: [0, -1.3], x: 7.8, y: 9.4, yaw: 0, solid: [[-0.3, -0.3, 0.3, 0.3], [1.1, -0.2, 1.1, -0.2], [-1.1, 0.1, -1.1, 0.1]] },
  { model: 'market_knight', x: -4.5, y: -12.9, yaw: 0, solid: [[-0.1, -0.1, 0.1, 0.1]] },
  { model: 'market_knight', x: 4.5, y: -12.9, yaw: 0, solid: [[-0.1, -0.1, 0.1, 0.1]] },
];
// Where lamps light the ground in the evening: the lanterns at the gate, the posts of the light strings, both booths. [x, y, height of the lamp]
export const MARKET_LAMPS = [[0, -13, 2.6], [-5, -6, 2.8], [5, -6, 2.8], [-5, 0, 2.8], [5, 0, 2.8], [0, -6, 3.9], [10.4, 3, 2.9], [-11.6, 4.8, 2.9], [0, 7.6, 2.4]];
export const THINGS = [...STALLS, KISS, PHOTO, WHEEL, ...DECOR];

// Stone paths: tiles of 3 m, [east, north] of the middle, and the openings in their border (tile and side: 0 south, 1 east, 2 north, 3 west), as in LANDING.
export const MARKET_CELLS = [[4, 0], [-2, 0], [-1, -2], [-1, 2]];
for (let i = -1; i <= 3; i++) for (let j = -1; j <= 1; j++) MARKET_CELLS.push([i, j]);
export const MARKET_GATES = [[4, 0, 1], [-2, 0, 3], [-1, -2, 0], [-1, 2, 2], [3, -1, 0], [3, 1, 2], [1, -1, 0], [1, 1, 2]];

// Is this point of the island on the market's stones?
export const onMarketStones = (x, y) => MARKET_CELLS.some(([i, j]) => Math.abs(x - MARKET.x - i * 3) < 1.5 && Math.abs(y - MARKET.y - j * 3) < 1.5);

// A point in a thing's own metres on the island, and which way something looks there: yaw 0 looks to the thing's front.
export const thingSite = (t) => { const [x, y] = siteToIsland(MARKET, t.x, t.y); return { x, y, yaw: MARKET.yaw + t.yaw }; };
export const thingToIsland = (t, x, y) => siteToIsland(thingSite(t), x, y);
