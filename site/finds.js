// Special things that turn up on the island (models: tools/treasures.py, rules: RULES.finds in site/net.js), and the stand in front of
// a home where people show theirs (model: find_stand() in tools/street.py).
import * as THREE from 'three';
import { painted } from './pigeons.js';
import { loadPiece } from './shops.js';
import { RULES, seeded } from './net.js';

let shapes = null;                        // kind -> geometry, one file for all six
const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.5, metalness: 0.15 });
mat.defines.NO_SNOW = '';
const loadShapes = (loader) => (shapes ??= loader.loadAsync('./assets/shops/treasures.glb').then(({ scene }) => Object.fromEntries(Object.keys(RULES.finds.kinds).map(kind => [kind, painted(scene.getObjectByName(kind))])))
  .catch(e => { shapes = null; throw e; }));
function thing(geo) { const m = new THREE.Mesh(geo, mat); m.castShadow = m.receiveShadow = true; return m; }

// Where a find lies: worked out from its number, so it is the same place on every screen. ok(x, y): may something lie here?
export function placeOfFind(slot, [x0, y0, x1, y1], ok) {
  const random = seeded(slot * 7919 + 13);
  for (let i = 0; i < 3000; i++) { const x = x0 + (x1 - x0) * random(), y = y0 + (y1 - y0) * random(); if (ok(x, y)) return [x, y]; }
  return null;
}

// a small glint of light, four thin rays
export function glint() {
  const c = document.createElement('canvas'); c.width = c.height = 64;
  const g = c.getContext('2d'); g.fillStyle = '#fff6d8'; g.beginPath();
  for (let i = 0; i < 8; i++) { const r = i % 2 ? 4 : 30, a = i * Math.PI / 4; g.lineTo(32 + r * Math.sin(a), 32 - r * Math.cos(a)); }
  g.fill();
  return new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false, opacity: 0 });
}
const SIZE = 1.25, EVERY = 4, SINK = 15;                  // how big they lie in the grass; seconds between two glints; seconds they take to go
const ROUND = new THREE.SphereGeometry(0.65, 8, 6), UNSEEN = new THREE.MeshBasicMaterial();

// finds = await layFinds({ scene, loader, groundAt, placeOf })     placeOf(slot): [x, y] or null
// finds.set(list): WORLD.finds. finds.all: slot -> { slot, kind, until, x, y, obj }
export async function layFinds({ scene, loader, groundAt, placeOf }) {
  const geo = await loadShapes(loader), all = new Map(), shine = glint();
  let t = 0;
  return {
    all, placeOf, get objs() { return [...all.values()].map(f => f.obj); },
    set(list) {
      for (const [slot, f] of all) if (!list?.some(o => o.slot === slot)) { f.obj.removeFromParent(); all.delete(slot); }
      for (const o of list ?? []) {
        if (all.has(o.slot)) continue;
        const at = placeOf(o.slot);
        if (!at) continue;
        const obj = new THREE.Group(), item = thing(geo[o.kind]), hit = new THREE.Mesh(ROUND, UNSEEN), star = new THREE.Sprite(shine);
        hit.visible = false; hit.position.y = 0.35;                       // a finger is wider than a key: a tap close by counts
        star.raycast = () => {}; star.position.y = 0.75; star.scale.setScalar(0.4);
        obj.add(item, hit, star);
        obj.position.set(at[0], groundAt(...at), -at[1]); obj.rotation.y = seeded(o.slot)() * 6; obj.scale.setScalar(0.001);
        const f = { ...o, x: at[0], y: at[1], obj, item, size: 0 };
        obj.userData.what = 'find'; obj.userData.find = f;
        scene.add(obj); all.set(o.slot, f);
      }
    },
    update(dt, now = Date.now()) {
      if (!all.size) return;
      t = (t + dt) % EVERY;
      const pulse = Math.max(0, Math.sin(Math.min(1, t / 0.9) * Math.PI));   // one glint, and with it a little hop
      shine.opacity = 0.9 * pulse; shine.rotation = t * 0.5;
      for (const f of all.values()) {
        f.size = Math.min(1, f.size + dt * 2.5);
        const left = Math.max(0, Math.min(1, (f.until - now) / 1000 / SINK));
        f.obj.visible = left > 0; f.obj.scale.setScalar(Math.max(0.001, SIZE * f.size * left));
        f.item.rotation.z = 0.07 * Math.sin(t * 14) * pulse; f.item.position.y = 0.04 * pulse;
      }
    },
  };
}

// ---------------------------------------------------------------- the stand in front of a home
export const STAND = [2.85, -3.4], STAND_SOLID = [2.05, -3.4, 3.65, -3.4];                  // in the home's own metres, right of the name sign
const STEPS = [[0.80, 0.15], [0.44, -0.19]], ACROSS = 0.54, SMALL = 0.68;                    // height and depth of the two steps, as in the model
// Every kind has its own place: the three rare ones stand on the upper step.
const PLACE = { musicbox: [0, -1], star: [0, 0], beetle: [0, 1], cog: [1, -1], key: [1, 0], spyglass: [1, 1] };
// Returns { obj, set(kinds), update(dt), remove() }
export async function loadStand(tools) {
  const [obj, geo] = await Promise.all([loadPiece('findstand', tools), loadShapes(tools.loader)]), gear = obj.getObjectByName('gear'), on = new Map();
  return {
    obj, get kinds() { return [...on.keys()]; },
    set(kinds) {
      for (const [kind, m] of on) if (!kinds.includes(kind)) { m.removeFromParent(); on.delete(kind); }
      for (const kind of kinds) {
        if (on.has(kind) || !geo[kind]) continue;
        const m = thing(geo[kind]), [step, i] = PLACE[kind], [up, y] = STEPS[step];
        m.position.set(i * ACROSS, up, -y); m.scale.setScalar(kind === 'beetle' ? 0.6 : SMALL); m.rotation.y = -0.25;
        obj.add(m); on.set(kind, m);
      }
    },
    update(dt) { gear.rotation.z -= dt * 0.3; },
    remove() { obj.removeFromParent(); },
  };
}
