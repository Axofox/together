// The dirt roads: from the stone paths of the landing round the lake and over the bridge, down the lane between the farms, through the forest to
// the eastern beach, past the northern homes, and to the beach by the landing. Every road starts at another one or at a place you can visit.
// They are paint on the ground, in the colour 'Path' of the Island Studio: nothing here changes what is saved there.
// How the ground lies under them, and the stone steps where they climb: site/steps.js. The game and the Studio both read this file (land.trail in site/land.js). No building, tree or home may stand on them.
const WIDTH = 2.3, EDGE = 1.1;               // metres from the middle to the edge, and how softly it ends

// Points in island metres; the road runs through them in one smooth line. Each begins on a road that is already there.
export const DIRT_ROADS = [
  { to: 'the bridge, south of the lake', pts: [[-123.4, -11], [-118.6, -12], [-114.6, -15], [-111, -19.8], [-106.4, -23.4], [-100, -24.8], [-94, -24.4], [-87.3, -23.6], [-80.1, -23], [-73.4, -22.2], [-67, -23.5], [-61, -25.4], [-55.4, -25.6], [-50.4, -23.4], [-46.4, -20.4]] },
  { to: 'the quarry', pts: [[-30.4, -5.6], [-29.4, -2.6], [-31, 2.6], [-34.4, 8.6], [-39, 14.4], [-45.4, 19.6]] },
  { to: 'the landing, north of the lake', pts: [[-45.4, 19.6], [-52, 21], [-58.2, 24.6], [-64.6, 28.1], [-71.9, 28.8], [-79, 29], [-86, 28.8], [-93, 28.7], [-99.4, 27.8], [-105.4, 25.2], [-110.8, 21], [-113.6, 15], [-114.2, 8], [-114.2, 1], [-115, -6], [-117, -11.4]] },
  { to: 'the farms', pts: [[-55.4, -25.6], [-52.6, -31.4], [-50, -37], [-49.8, -44], [-50, -52], [-49.4, -60], [-49.1, -68], [-49.1, -76], [-49.6, -84]] },
  { to: 'the farmers\' fields', pts: [[-49.2, -70.6], [-43, -71], [-37, -71], [-32, -72.6], [-30.4, -77], [-30.4, -82]] },
  { to: 'the northern homes and beach', pts: [[-110.8, 21], [-111.4, 28], [-111.2, 36], [-110.8, 44], [-109.2, 52], [-107.4, 59], [-107.2, 66], [-109.4, 72.4], [-112.2, 78.8], [-113.2, 85], [-111.8, 91], [-110.4, 95]] },
  { to: 'the beach by the landing', pts: [[-146, -33.6], [-147, -39.8], [-149.4, -45.6], [-152, -50.6], [-155, -55.6]] },
  { to: 'the forest and the eastern beach', pts: [[-29.4, -2.6], [-25.6, -5.4], [-20, -6.8], [-13.6, -6], [-7, -5.2], [-1, -6], [4, -6.6], [8, -5.7], [12.3, -7.2], [14.8, -11.7], [21.6, -16.7], [25.6, -22.1], [32.3, -25.5], [37.7, -29.8], [43.9, -33.1], [49.7, -35.6], [55, -37.7], [60.4, -39.2], [66.6, -37.4], [72.8, -34.7], [77.5, -34.5], [83, -28], [85.1, -19.6], [87.8, -13.5], [92.4, -8.6], [97.5, -5.6], [105, -5.1], [111.8, -4.1], [118.9, -7], [125.9, -6], [130.9, -10.2], [137.3, -11.8], [144, -9.8], [151, -6.6]] },
  { to: 'the lookout on the volcano', stairs: true, pts: [[-58.4, 24.4], [-57.2, 29.6], [-55.6, 34.2], [-52.9, 38.2], [-51, 42.2], [-49.7, 46.4], [-47.6, 50], [-46.2, 54.1], [-45.6, 59.2], [-43.2, 64.8], [-39.8, 70.2], [-35, 73.2], [-30.8, 73], [-27.4, 71], [-24.6, 68.4], [-21.8, 65.8], [-18.6, 63.2], [-15.8, 61.7]] },
];
// The road as points `step` metres apart.
export function smoothLine(pts, step) {
  const out = [];
  for (let i = 0; i < pts.length - 1; i++) {
    const [a, b, c, d] = [pts[i - 1] || pts[i], pts[i], pts[i + 1], pts[i + 2] || pts[i + 1]], n = Math.ceil(Math.hypot(c[0] - b[0], c[1] - b[1]) / step);
    for (let k = 0; k < n; k++) {
      const t = k / n, at = (j) => 0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3);
      out.push([at(0), at(1)]);
    }
  }
  out.push(pts[pts.length - 1]);
  return out;
}
const LINE = [];                             // every half metre: [x, y, width]
for (const { pts, stairs } of DIRT_ROADS) for (const [x, y] of smoothLine(pts, 0.5)) LINE.push([x, y, (stairs ? 1.5 : WIDTH) + 0.3 * Math.sin(x * 0.55 + y * 0.31) + 0.2 * Math.sin(y * 0.83 - x * 0.2)]);        // trodden, not ruled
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
