// The bridge over the river, between the lake and the farms. The river turns a paddle wheel at its side, and that lights its lanterns.
// Model: tools/crossing.py (LENGTH, HALF and RISE are the same there). Its own metres: x across, y along, front (the southern bank) at -y,
// height 0 at both ends. The game and the Studio both read this file.
import * as THREE from 'three';

const HALF = 1.35, LENGTH = 19, RISE = 1.05, E = LENGTH / 2;
export const BRIDGE = { x: -38.4, y: -13, yaw: -0.824, fp: [-1.9, -E - 1.4, 1.9, E + 1.4], margin: 1, model: 'bridge', name: 'The bridge' };
// The two ends on the banks. The roads that lead here lay the ground at both to one height (layBeds in site/steps.js), BRIDGE.level.
export const ENDS = [-1, 1].map(s => [BRIDGE.x - s * (E + 0.4) * Math.sin(BRIDGE.yaw), BRIDGE.y + s * (E + 0.4) * Math.cos(BRIDGE.yaw)]);

const arch = (y) => (Math.abs(y) < E ? RISE * Math.cos(Math.PI * y / LENGTH) ** 1.2 : 0);
// Height of the planks, or null beside them.
export const floorAt = (x, y) => (Math.abs(x) < HALF && Math.abs(y) < E + 0.15 ? arch(y) : null);
// The ropes: nobody walks over the edge, or climbs in from the bank.
export const inTheWay = (x, y) => Math.abs(y) < E && Math.abs(x) > HALF - 0.3;
export const atRope = (x, y) => Math.abs(x) >= HALF && Math.abs(x) < HALF + 0.55 && Math.abs(y) < E + 0.2;

// The planks as an invisible surface, for feet and taps.
export function walkingFloor() {
  const p = [], n = 16, y = (i) => -E - 0.15 + (LENGTH + 0.3) * i / n, at = (x, i) => [x, arch(y(i)), -y(i)];
  for (let i = 0; i < n; i++) p.push(...at(-HALF, i), ...at(HALF, i), ...at(HALF, i + 1), ...at(-HALF, i), ...at(HALF, i + 1), ...at(-HALF, i + 1));
  return hidden(p);
}
export function hidden(points) {
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(points, 3));
  g.computeVertexNormals();
  return new THREE.Mesh(g, new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false, side: THREE.DoubleSide }));
}
