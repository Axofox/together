// The dirt roads that go on where Tina's painted road ended: past the farmer's field, to the goats, the quarry, the fishing hut, the cows and the pigs.
// They are paint on the ground, in the colour 'Path' of the Island Studio: nothing here changes the height of the ground or what Tina painted there.
// The game and the Studio both read this file (land.trail in site/land.js). No building, tree or home may stand on them.
const WIDTH = 2.3, EDGE = 1.1;               // metres from the middle to the edge, and how softly it ends

// Points in island metres; the road runs through them in one smooth line. Each begins on a road that is already there.
export const DIRT_ROADS = [
  { to: 'round the farmer\'s field', pts: [[-118.6, -3], [-117.5, 1.5], [-118, 6], [-117.8, 11], [-116.6, 16], [-113.8, 21.5], [-111.6, 27], [-111.5, 32]] },
  { to: 'the goat farm', pts: [[-111.5, 38], [-111.6, 43], [-114, 47.3], [-118.5, 49.3], [-122.6, 51.8], [-125.2, 55.6]] },
  { to: 'the quarry', pts: [[-112, 24], [-108.5, 28], [-102, 29.2], [-94, 28.4], [-85, 28], [-77, 26.4], [-71.5, 27], [-66.5, 28.6], [-61, 25.4], [-55.5, 20.8], [-50, 18.8], [-45.8, 20.6]] },
  { to: 'the fishing hut', pts: [[-105, -10.6], [-101, -9], [-97.4, -8.8], [-94.8, -11.8], [-94.6, -17], [-92.2, -22], [-87, -26], [-80.5, -26.4], [-76.4, -24.4], [-75, -21.4]] },
  { to: 'the cow farm', pts: [[-121.5, -18], [-121, -22.5], [-117.6, -27.5], [-113, -32], [-109.4, -38.5], [-106.6, -46.5], [-101.6, -54.5], [-95.6, -61], [-92.4, -65.6], [-91, -67.4]] },
  { to: 'the pig farm', pts: [[-116, -29], [-111.5, -32.6], [-104.5, -35], [-95.5, -37.6], [-86.5, -41.4], [-78, -46.4], [-69.5, -50], [-63.4, -53], [-61.6, -54]] },
];
// Where the painted road ran before it was led round something: that paint is not drawn. [x0, y0, x1, y1]
const MOVED = [[-116, 2, -105, 21], [-115, -1, -105, 2], [-114, 47, -108, 52]];
export const roadMoved = (x, y) => MOVED.some(([a, b, c, d]) => x >= a && x <= c && y >= b && y <= d);

const LINE = [];                             // every half metre: [x, y, width]
for (const { pts } of DIRT_ROADS) for (let i = 0; i < pts.length - 1; i++) {
  const [a, b, c, d] = [pts[i - 1] || pts[i], pts[i], pts[i + 1], pts[i + 2] || pts[i + 1]], n = Math.ceil(Math.hypot(c[0] - b[0], c[1] - b[1]) * 2);
  for (let k = 0; k <= n; k++) {
    const t = k / n, at = (j) => 0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3);
    const x = at(0), y = at(1);
    LINE.push([x, y, WIDTH + 0.3 * Math.sin(x * 0.55 + y * 0.31) + 0.2 * Math.sin(y * 0.83 - x * 0.2)]);        // trodden, not ruled
  }
}
const BLOCK = 8, near = new Map(), key = (x, y) => Math.floor(x / BLOCK) + ',' + Math.floor(y / BLOCK);
for (const p of LINE) for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) {
  const k = key(p[0] + i * BLOCK, p[1] + j * BLOCK);
  if (!near.has(k)) near.set(k, []);
  near.get(k).push(p);
}
// How much of the ground at (x, y) is road: 0 to 1.
export function dirtRoad(x, y) {
  let most = 0;
  for (const [a, b, w] of near.get(key(x, y)) || []) most = Math.max(most, (w - Math.hypot(x - a, y - b)) / EDGE);
  most = Math.min(1, most);
  return most * most * (3 - 2 * most);
}
