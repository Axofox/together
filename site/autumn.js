// Autumn: the trees that change colour in real life do it here too, one after the other and twig by twig: birches turn golden yellow, oaks orange, red
// and russet, apple trees yellow with their red apples still on. Pines stay green. Their leaves drift down and lie in the grass.
// The same for everyone, from the clock, nothing is saved. How far autumn is (0 to 1) reaches every material as a negative snowLies.w (site/snow.js):
// the grass turns a little golden (site/materials.js), the crowns change (`fall` in SPECIES, site/trees.js).
import * as THREE from 'three';
import { createShed, soft, DAY } from './shed.js';
import { treeModel, SPECIES } from './trees.js';

export const AUTUMN = { from: [8, 5], full: 30, to: [11, 1], fades: 5 };     // 5 September, all colours a month later; the last leaves go under the first snow of December
export function autumnAt(ms) {                              // 0 to 1
  const y = new Date(ms).getUTCFullYear(), from = Date.UTC(y, ...AUTUMN.from), to = Date.UTC(y, ...AUTUMN.to);
  return Math.min(soft(from, from + AUTUMN.full * DAY, ms), 1 - soft(to, to + AUTUMN.fades * DAY, ms));
}

// for each tree: how many leaves in the air and on the ground, how far they get, from how high they come (see form in site/shed.js)
const FORMS = {
  oak: { fall: 16, lie: 130, reach: 5.2, high: [2.6, 3.6], size: 1.1, lobes: 1 },
  birch: { fall: 12, lie: 80, reach: 3.2, high: [3.0, 3.8], size: 0.72, lobes: 0 },
  apple: { fall: 10, lie: 80, reach: 3.4, high: [1.7, 1.7], size: 0.85, lobes: 0 },
  giant: { fall: 70, lie: 480, reach: 12, high: [6, 8], size: 1.2, lobes: 1 },
};
for (const [name, F] of Object.entries(FORMS)) F.colours = [0, 1, 1, 2].map(i => new THREE.Color(...SPECIES[name].fall[i])
  .multiplyScalar(name === 'oak' || name === 'giant' ? 1.05 : 0.75));
const formOf = (t) => FORMS[t.kind === 'giant' ? 'giant' : treeModel(t.kind)[0].replace('2', '')];
const LOOK = `vec4 look(vec2 q, float tone) {                 // pointed at both ends, an oak leaf with round lobes, the vein a little lighter
        float t = clamp(q.y + 0.5, 0.0, 1.0), wide = 0.27 * pow(sin(3.1416 * t), 0.8) * (1.0 - vTint.w * 0.32 * (0.5 + 0.5 * cos(t * 22.0)));
        float cover = smoothstep(0.0, 0.05, wide - abs(q.x)) * step(abs(q.y), 0.48);
        return vec4(vTint.rgb * (0.72 + 0.36 * tone) * (q.x > 0.0 ? 1.08 : 0.88) * (1.0 + 0.35 * smoothstep(0.035, 0.01, abs(q.x))), cover);
      }`;

// a tree that changes colour and drops its leaves: every kind but the pine
export const turns = (kind) => !!SPECIES[treeModel(kind)[0]].fall;

// world: scene, renderer, camera, groundAt and trees() for site/shed.js: all trees that turn, stand and are full grown, with their kind
export function createAutumn(world) {
  const leaf = new THREE.BufferGeometry();                    // folded along its vein, the tip curls up
  leaf.setAttribute('position', new THREE.Float32BufferAttribute([0, 0.004, -0.12, 0.058, 0.026, -0.03, 0.050, 0.022, 0.045, 0, 0.030, 0.12, -0.050, 0.018, 0.045, -0.058, 0.030, -0.03, 0, 0.004, 0], 3));
  leaf.setIndex([6, 1, 0, 6, 2, 1, 6, 3, 2, 6, 4, 3, 6, 5, 4, 6, 0, 5]); leaf.computeVertexNormals();
  const shed = createShed({ ...world, name: 'leaves', form: formOf, shape: leaf, look: LOOK, drop: 0.25, near: 62, most: 6000 });
  const api = {
    hold: null,                                              // a number keeps one season (a player's own choice, tests, pictures)
    get now() { return api.hold ?? autumnAt(Date.now()); },
    get leaves() { return shed.count; },
    update: (dt, light, middle) => shed.update(dt, light, api.now, middle),
  };
  return api;
}
