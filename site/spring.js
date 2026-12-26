// Spring: apple trees and golden bushes in blossom, petals that drift down and lie in the grass, tulips, daffodils and crocuses, fresh green.
// The same for everyone, from the clock, nothing is saved. How far spring is (0 to 1) reaches every material as snowLies.w (site/snow.js):
// the ground turns fresher (site/materials.js), the leaves too, and twig by twig the apple trees open (site/trees.js). The flowers: site/flowers.js.
import * as THREE from 'three';
import { createShed, soft, DAY } from './shed.js';

export const SPRING = { from: [2, 3], full: 10, to: [5, 1], fades: 6 };      // 3 March, when the snow is nearly gone, full bloom ten days later; over in the first days of June
export function springAt(ms) {                              // 0 to 1
  const y = new Date(ms).getUTCFullYear(), from = Date.UTC(y, ...SPRING.from), to = Date.UTC(y, ...SPRING.to);
  return Math.min(soft(from, from + SPRING.full * DAY, ms), 1 - soft(to, to + SPRING.fades * DAY, ms));
}

const PETALS = { fall: 16, lie: 90, reach: 3.4, high: [1.9, 1.9], size: 1, lobes: 0, colours: ['#fff0ea', '#ffd6dc', '#f9b6c4'].map(c => new THREE.Color(c)) };      // for each tree
const LOOK = `vec4 look(vec2 q, float tone) {
        return vec4(mix(vec3(1.0, 0.86, 0.87), vec3(0.95, 0.50, 0.60), tone * 0.7 + 0.3 * (q.y + 0.5)), smoothstep(0.46, 0.38, length(q * vec2(1.25, 1.0)) + 0.10 * q.y));
      }`;

// world: scene, renderer, camera, groundAt and trees() for site/shed.js: all apple trees that stand and are full grown
export function createSpring(world) {
  const petal = new THREE.BufferGeometry();                   // a small bowl: broad and notched at one end
  petal.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, -0.055, 0.042, 0.010, 0.012, 0, 0.002, 0.036, -0.042, 0.010, 0.012], 3));
  petal.setIndex([0, 2, 1, 0, 3, 2]); petal.computeVertexNormals();
  const shed = createShed({ ...world, name: 'petals', form: () => PETALS, shape: petal, look: LOOK, drop: 0.13 });
  const api = {
    hold: null,                                              // a number keeps one season (a player's own choice, tests, pictures)
    get now() { return api.hold ?? springAt(Date.now()); },
    get petals() { return shed.count; },
    update: (dt, light) => shed.update(dt, light, api.now),
  };
  return api;
}
