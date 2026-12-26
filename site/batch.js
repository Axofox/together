// Things that stand still are drawn together: one mesh for each material and patch of ground instead of one for each part,
// so the phone gets far fewer drawing steps and the island looks the same. The single parts stay where they are, on a
// layer the camera does not see, so taps, lamps and everything that asks about an object work as before.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

const CELL = 48;          // metres: what lies behind you is still left out, patch by patch

// plain floats, whatever the file packed them as, so parts from different files can be moved and joined
function loose(source, matrix) {
  const g = new THREE.BufferGeometry();
  for (const [name, a] of Object.entries(source.attributes)) {
    const out = new Float32Array(a.count * a.itemSize);
    for (let i = 0; i < a.count; i++) for (let k = 0; k < a.itemSize; k++) out[i * a.itemSize + k] = a.getComponent(i, k);
    g.setAttribute(name, new THREE.BufferAttribute(out, a.itemSize));
  }
  const index = source.index ? Array.from(source.index.array) : Array.from({ length: source.attributes.position.count }, (_, i) => i);
  if (matrix.determinant() < 0) for (let i = 0; i < index.length; i += 3) [index[i + 1], index[i + 2]] = [index[i + 2], index[i + 1]];   // mirrored: keep the faces outward
  g.setIndex(index);
  return g.applyMatrix4(matrix);
}

// root: what stands still. Parts under a node that swings stay single. Returns the group to add to the scene.
export function drawTogether(root, layer) {
  const groups = new Map(), at = new THREE.Vector3(), out = new THREE.Group();
  out.name = 'drawn together';
  root.updateMatrixWorld(true);
  (function walk(o) {
    if (o.name.startsWith('sway') || !o.visible) return;
    o.children.forEach(walk);
    const m = o.material;
    if (!o.isMesh || o.isInstancedMesh || o.isSkinnedMesh || Array.isArray(m) || m.transparent) return;   // glass keeps its own order
    at.setFromMatrixPosition(o.matrixWorld);
    const key = [Math.floor(at.x / CELL), Math.floor(at.z / CELL), m.uuid, o.castShadow, o.receiveShadow, Object.keys(o.geometry.attributes).sort()].join();
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key).push(o);
  })(root);
  for (const parts of groups.values()) {
    if (parts.length < 2) continue;
    const moved = parts.map(o => loose(o.geometry, o.matrixWorld)), joined = mergeGeometries(moved);
    if (!joined) continue;                                           // they stay as they are
    const mesh = new THREE.Mesh(joined, parts[0].material);
    mesh.castShadow = parts[0].castShadow; mesh.receiveShadow = parts[0].receiveShadow;
    mesh.matrixAutoUpdate = false;
    mesh.raycast = () => {};                                         // a tap meets the single part
    out.add(mesh);
    for (const o of parts) o.layers.set(layer);
  }
  return out;
}
