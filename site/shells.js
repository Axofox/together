// Sea shells on the beach (models: tools/shells.py, kinds: site/shells.json, rules: RULES.shells in site/net.js). Every tide brings ten to another
// stretch of beach, and gulls circle above it. The places are the same for everyone, worked out from the tide's number; the shells are your own.
import * as THREE from 'three';
import { seeded } from './net.js';
import { SHELL_BOOK } from './shellbook.js';
import { glint } from './finds.js';

const FINE_TO = 8;                        // metres from the camera: closer than this you see the fine model (over 20,000 triangles), further off the light one (about 2,000)
const SIZE = 1.3;                         // a little bigger than the models, to be seen on a phone
const FETCH = 26;                         // metres: a fine model is loaded once you are this close to a shell of its shape
const mats = new Map();
function matOf(kind) {                    // one material for each collection: brass shines more than chalk
  const { of } = SHELL_BOOK.kinds[kind], [roughness, metal] = SHELL_BOOK.collections[of].finish ?? [0.42, 0];
  if (!mats.has(of)) { const m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness, metalness: metal * 0.5 }); m.defines.NO_SNOW = ''; mats.set(of, m); }          // the tide has just brought them, no snow lies on them
  return mats.get(of);
}
const HIT = new THREE.SphereGeometry(0.6, 8, 6), UNSEEN = new THREE.MeshBasicMaterial();

// Where they lie. sand: every spot by the water you can walk to, [x, y]. The middle of the stretch and ten places round it, the same for the same tide.
export function placesOfShells(tide, sand, n, { wide = 24, apart = 3.6 } = {}) {
  const random = seeded(tide * 6151 + 7);
  let best = { at: null, spots: [] };
  for (let t = 0; t < 12 && best.spots.length < n; t++) {                   // a corner too small for all of them: try another one
    const at = sand[Math.floor(random() * sand.length)], spots = [];
    if (!at) break;
    const close = sand.filter(p => Math.hypot(p[0] - at[0], p[1] - at[1]) < wide);
    for (let i = 0; i < 400 && spots.length < n; i++) {
      const p = close[Math.floor(random() * close.length)];
      if (spots.every(q => Math.hypot(p[0] - q[0], p[1] - q[1]) > apart)) spots.push(p);
    }
    if (spots.length > best.spots.length) best = { at, spots };
  }
  return best;
}

// The points of a model say how much of the five colours they wear (warm, stripe, groove, pearl; what is left is the main colour): this paints one kind.
function dress(geo, colors) {
  const share = geo.attributes.color, n = share.count, out = new Uint8Array(n * 4), c = [0, 0, 0];
  for (let i = 0; i < n; i++) {
    const w = [0, share.getX(i), share.getY(i), share.getZ(i), share.getW(i)]; w[0] = Math.max(0, 1 - w[1] - w[2] - w[3] - w[4]);
    for (let k = 0; k < 3; k++) c[k] = w.reduce((sum, v, j) => sum + v * colors[j][k], 0);
    out.set([c[0] * 255, c[1] * 255, c[2] * 255, 255].map(Math.round), i * 4);
  }
  const g = new THREE.BufferGeometry();
  g.setIndex(geo.index); g.setAttribute('position', geo.attributes.position); g.setAttribute('normal', geo.attributes.normal);
  g.setAttribute('color', new THREE.BufferAttribute(out, 4, true));
  g.boundingSphere = geo.boundingSphere;
  return g;
}

// damp sand under every shell: it stands out on dry sand and on snow
function dampSand() {
  const c = document.createElement('canvas'); c.width = c.height = 64;
  const g = c.getContext('2d'), r = g.createRadialGradient(32, 32, 8, 32, 32, 32);
  r.addColorStop(0, 'rgba(92,62,42,.6)'); r.addColorStop(0.55, 'rgba(92,62,42,.42)'); r.addColorStop(1, 'rgba(92,62,42,0)');
  g.fillStyle = r; g.fillRect(0, 0, 64, 64);
  const map = new THREE.CanvasTexture(c); map.colorSpace = THREE.SRGBColorSpace;
  const m = new THREE.MeshStandardMaterial({ map, transparent: true, depthWrite: false, roughness: 0.6, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
  m.defines.NO_SNOW = '';
  return m;
}

// Gulls: white birds with dark wing tips that sail in circles, seen from far away
function gulls(n = 5) {
  const white = new THREE.MeshStandardMaterial({ color: '#f7f3ea', roughness: 0.8, side: THREE.DoubleSide, emissive: '#fff4e0', emissiveIntensity: 0.12 }), dark = white.clone(), beak = white.clone();
  dark.color.set('#4a4a55'); dark.emissiveIntensity = 0; beak.color.set('#e8942e');
  for (const m of [white, dark, beak]) m.defines.NO_SNOW = '';
  const flat = (pts) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pts.flat(), 3)); g.setIndex([...Array(pts.length - 2).keys()].flatMap(i => [0, i + 1, i + 2])); g.computeVertexNormals(); return g; };
  const body = new THREE.SphereGeometry(0.16, 10, 7).scale(0.85, 0.8, 2.3), head = new THREE.SphereGeometry(0.115, 9, 6).translate(0, 0.07, 0.40), nose = new THREE.ConeGeometry(0.035, 0.16, 6).rotateX(Math.PI / 2).translate(0, 0.05, 0.56);
  const tail = flat([[-0.05, 0, -0.30], [0.05, 0, -0.30], [0.14, 0, -0.60], [-0.14, 0, -0.60]]);
  const inner = (s) => flat([[0, 0, 0.16], [s * 0.62, 0, 0.22], [s * 0.62, 0, -0.10], [0, 0, -0.18]]), outer = (s) => flat([[0, 0, 0.22], [s * 0.42, 0, 0.06], [s * 0.42, 0, -0.10], [0, 0, -0.10]]), tip = (s) => flat([[s * 0.42, 0, 0.06], [s * 0.72, 0, -0.16], [s * 0.42, 0, -0.10]]);
  const birds = Array.from({ length: n }, (_, i) => {
    const obj = new THREE.Group(); obj.add(new THREE.Mesh(body, white), new THREE.Mesh(head, white), new THREE.Mesh(nose, beak), new THREE.Mesh(tail, white));
    const wings = [-1, 1].map(s => {
      const arm = new THREE.Group(), hand = new THREE.Group(); arm.position.set(s * 0.09, 0.06, 0); hand.position.x = s * 0.62;
      hand.add(new THREE.Mesh(outer(s), white), new THREE.Mesh(tip(s), dark)); arm.add(new THREE.Mesh(inner(s), white), hand); obj.add(arm); return { s, arm, hand };
    });
    obj.scale.setScalar(1.25);
    return { obj, wings, r: 4 + i * 1.7, h: 4.2 + (i * 1.3) % 3, v: (i % 2 ? -1 : 1) * (0.42 - i * 0.03), at: i * 2.1 };
  });
  return {
    birds,
    update(t, x, y, z) {
      for (const [i, b] of birds.entries()) {
        const a = b.at + t * b.v, d = Math.sign(b.v);
        b.obj.position.set(x + Math.cos(a) * b.r, z + b.h + 0.6 * Math.sin(t * 0.5 + i), -y + Math.sin(a) * b.r);
        b.obj.rotation.set(0, -a + (d > 0 ? 0 : Math.PI), 0); b.obj.rotateZ(d * 0.28);                 // the beak ahead, leaning into the curve
        const flap = Math.max(0, Math.sin(t * 0.45 + i * 1.7)) ** 0.5 * Math.sin(t * 7.5 + i);          // a few beats, then they sail
        for (const { s, arm, hand } of b.wings) { arm.rotation.z = s * (0.22 + 0.42 * flap); hand.rotation.z = s * (-0.30 + 0.38 * Math.sin(t * 7.5 + i - 0.9) * Math.abs(flap)); }
      }
    },
  };
}

// beach = await layShells({ scene, loader, groundAt, sand })
// beach.set(WORLD.shells): what lies there for you. beach.all: [{ i, kind, x, y, obj }], beach.at: the middle of the stretch, null without a tide
export async function layShells({ scene, loader, groundAt, sand, each }) {
  const get = async (file) => (await loader.loadAsync(`./assets/shells/${file}.glb`)).scene, light = await get('far'), shapes = new Map(), dressed = new Map();
  const shine = glint(), damp = dampSand(), DISC = new THREE.CircleGeometry(0.52, 20).rotateX(-Math.PI / 2), flock = gulls(), sky = new THREE.Group();
  sky.add(...flock.birds.map(b => b.obj)); sky.visible = false; scene.add(sky);
  const paint = (kind, geo, fine) => { const key = kind + fine; if (!dressed.has(key)) dressed.set(key, dress(geo, SHELL_BOOK.kinds[kind].colors)); return dressed.get(key); };
  const all = [];
  let tide = null, at = null, places = null, t = 0, flown = 0;
  const drop = (s) => { all.splice(all.indexOf(s), 1); s.obj.removeFromParent(); };
  function add(i, kind) {
    const book = SHELL_BOOK.kinds[kind], p = places.spots[i];
    if (!book || !p) return;
    const [x, y] = p, obj = new THREE.Group(), lod = new THREE.LOD(), hit = new THREE.Mesh(HIT, UNSEEN), far = new THREE.Mesh(paint(kind, light.getObjectByName(book.shape + '_far').geometry, false), matOf(kind)), star = new THREE.Sprite(shine), wet = new THREE.Mesh(DISC, damp);
    far.castShadow = far.receiveShadow = true; lod.addLevel(far, 0); lod.position.y = -0.015; lod.rotation.y = seeded(tide * 97 + i)() * 6.28;
    hit.visible = false; hit.position.y = 0.2;                              // a finger is wider than a shell: a tap close by counts
    star.raycast = wet.raycast = () => {}; star.position.y = 0.62; star.scale.setScalar(0.5); wet.position.y = 0.03; wet.receiveShadow = true;
    obj.add(wet, lod, hit, star); obj.position.set(x, groundAt(x, y), -y);
    const e = 0.45, slope = new THREE.Vector3(groundAt(x - e, y) - groundAt(x + e, y), 2 * e, groundAt(x, y + e) - groundAt(x, y - e)).normalize();     // a shell lies on the slope, the damp sand too
    obj.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), slope); obj.scale.setScalar(0.001);
    const s = { i, kind, x, y, obj, lod, size: -i * 0.15, fine: false };
    obj.userData.what = 'shell'; obj.userData.shell = s;
    scene.add(obj); all.push(s);
  }
  // the fine model of a shape is fetched when you come near, once
  async function refine(s) {
    s.fine = true;
    const { shape } = SHELL_BOOK.kinds[s.kind];
    if (!shapes.has(shape)) shapes.set(shape, get(shape).then(g => g.getObjectByName(shape).geometry));
    try {
      const mesh = new THREE.Mesh(paint(s.kind, await shapes.get(shape), true), matOf(s.kind)), [{ object: far }] = s.lod.levels;
      mesh.castShadow = mesh.receiveShadow = true;
      s.lod.remove(far); s.lod.levels.length = 0; s.lod.addLevel(mesh, 0); s.lod.addLevel(far, FINE_TO, 0.1);
    } catch { shapes.delete(shape); }                                       // the light one stays
  }
  return {
    all, sky, get at() { return tide == null ? null : at; }, get objs() { return all.map(s => s.obj); },
    set(now) {
      if (now?.tide !== tide) {
        for (const s of [...all]) drop(s);
        tide = now?.tide ?? null;
        if (now) { places = placesOfShells(tide, sand, each); at = places.at; }
      }
      if (!now) return;
      for (const s of [...all]) if (now.taken & (1 << s.i)) drop(s);
      now.kinds.forEach((kind, i) => { if (!(now.taken & (1 << i)) && !all.some(s => s.i === i)) add(i, kind); });
    },
    update(dt, x, y) {
      t += dt;
      const pulse = Math.max(0, Math.sin(Math.min(1, (t % 4) / 0.9) * Math.PI));         // one glint every four seconds, as on the special finds
      shine.opacity = 0.9 * pulse; shine.rotation = t * 0.5;
      for (const s of all) {                                                // they come up one after the other
        if (s.size < 1) { s.size = Math.min(1, s.size + dt * 2.5); s.obj.scale.setScalar(Math.max(0.001, s.size * SIZE)); }
        if (!s.fine && Math.hypot(s.x - x, s.y - y) < FETCH) refine(s);
      }
      flown = Math.max(0, Math.min(1, flown + (all.length ? dt : -dt) / 3)); sky.visible = !!at && flown > 0;              // the gulls leave with the last shell
      if (sky.visible) flock.update(t, at[0], at[1], groundAt(...at) + (1 - flown) * 14);
    },
  };
}
