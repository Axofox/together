// The order board on the arrival square: today's three orders on three notes, and a brass bell that rings when one is done.
// Model: order_board() in tools/street.py. The orders themselves: RULES.orders and World.orders in site/net.js.
import * as THREE from 'three';
import { loadPiece, lampLevel } from './shops.js';
import { icon } from './hud.js';

// Where it stands: metres from the middle of the square, front to the south. solid: the parts that block walking.
export const BOARD = { dx: 2.3, dy: 3.7, spot: [0, -1.5], solid: [[-1.15, 0, 1.15, 0]] };

const W = 0.56, H = 0.76, PX = 300, PY = Math.round(PX * H / W);        // one note: metres and pixels
const NOTES = [[-0.62, 1.225, 0.035], [0, 1.215, -0.02], [0.62, 1.23, 0.025]];     // middle and turn, the pins of the model are at their tops
const FONT = 'Bitter, Georgia, serif';
const FISH = { any: '#8ea3a8', perch: '#a9b34f', trout: '#80bcb8', carp: '#d39a4a', pike: '#5f9466' };
const svg = (key, change = (s) => s) => 'data:image/svg+xml,' + encodeURIComponent(change(icon(key).replace('<svg', '<svg xmlns="http://www.w3.org/2000/svg" width="96" height="96" color="#37506a"')));
export function itemPicture(item) {
  const [kind, what = 'any'] = item.split('_');
  if (kind === 'fish') return svg('fish', s => s.replace('#80bcb8', FISH[what]));
  return `./assets/shops/${kind === 'log' ? 'tree_' + what : item === 'egg' ? 'egg' : 'crop_' + item}.webp`;
}
const pictures = new Map();
function picture(src) {
  if (!pictures.has(src)) pictures.set(src, new Promise((done) => { const i = new Image(); i.onload = () => done(i); i.onerror = () => done(null); i.src = src; }));
  return pictures.get(src);
}

// One note as a picture: what is wanted, how many, the coins; a stamp when it is done.
export async function drawNote(c, order) {
  const drawn = `${order.slot} ${order.who} ${order.done}`;
  if (c.drawn === drawn) return false;
  c.drawn = drawn;
  const items = await Promise.all(order.needs.map(([a, , b]) => Promise.all([picture(itemPicture(a)), b && picture(itemPicture(b))]))), coin = await picture(svg('coin'));
  await Promise.all(['800 40px Bitter', '700 40px Bitter'].map(f => document.fonts.load(f))).catch(() => {});
  if (c.drawn !== drawn) return false;                                   // something newer is on its way
  c.width = PX; c.height = PY;
  const g = c.getContext('2d');
  g.fillStyle = ['#fff4d8', '#f6f3dd', '#ffeccb'][order.slot]; g.fillRect(0, 0, PX, PY);
  g.strokeStyle = 'rgba(140,96,48,0.45)'; g.lineWidth = 5; g.strokeRect(11, 11, PX - 22, PY - 22);
  g.textBaseline = 'middle'; g.fillStyle = '#4a3524';
  const row = 262 / Math.max(2, items.length), top = 56 + (items.length === 1 ? row / 2 : 0), size = Math.min(104, row - 6);
  const word = (text, x, y, px, weight = 800) => { g.font = `${weight} ${px}px ${FONT}`; g.fillText(text, x, y); return g.measureText(text).width; };
  order.needs.forEach(([, n, b, m], i) => {
    const y = top + row * (i + 0.5), s = b ? Math.min(74, size) : size, [one, other] = items[i];
    const show = (img, x) => { if (img) { g.save(); g.beginPath(); g.roundRect(x, y - s / 2, s, s, 16); g.clip(); g.drawImage(img, x, y - s / 2, s, s); g.restore(); } };
    g.textAlign = 'left';
    if (!b) { show(one, 44); word('×', 44 + s + 18, y + 2, 44, 700); word(n, 44 + s + 52, y + 2, 78); return; }
    show(one, 26); word(n, 26 + s + 5, y + 2, 52); word('or', 138, y + 2, 26, 700); show(other, 172); word(m, 172 + s + 5, y + 2, 52);
  });
  g.textAlign = 'center';
  g.fillStyle = 'rgba(140,96,48,0.35)'; g.fillRect(40, PY - 92, PX - 80, 4);
  if (coin) g.drawImage(coin, PX / 2 - 66, PY - 82, 60, 60);
  g.fillStyle = '#4a3524'; g.textAlign = 'left'; word(order.pay, PX / 2 + 6, PY - 50, 56);
  if (order.done) {
    g.fillStyle = 'rgba(255,248,230,0.6)'; g.fillRect(14, 14, PX - 28, PY - 28);
    g.save(); g.translate(PX / 2, PY / 2); g.rotate(-0.24); g.textAlign = 'center';
    g.strokeStyle = g.fillStyle = '#3d7a55'; g.lineWidth = 9; g.beginPath(); g.roundRect(-122, -46, 244, 92, 18); g.stroke();
    word('DONE', 0, 4, 68); g.restore();
  }
  return true;
}

// Returns { obj, set(orders), update(dt), ring() }. orders: World.orders.
export async function loadOrderBoard(tools) {
  const obj = await loadPiece('orderboard', tools), paper = new THREE.PlaneGeometry(W, H, 1, 5), at = paper.attributes.position;
  for (let i = 0; i < at.count; i++) { const u = 0.5 - at.getY(i) / H; at.setZ(i, 0.055 * u * u * u); }        // the lower edge curls towards you
  paper.computeVertexNormals();
  const notes = NOTES.map(([x, y, turn], i) => {
    const c = document.createElement('canvas'); c.width = PX; c.height = PY;
    const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
    const mat = new THREE.MeshStandardMaterial({ map: tex, emissiveMap: tex, emissive: '#ffb765', emissiveIntensity: 0, side: THREE.DoubleSide, roughness: 0.9 });
    tools.prepare(mat);
    const m = new THREE.Mesh(paper, mat); m.position.set(x, y, 0.058); m.rotation.z = turn; m.receiveShadow = true; m.name = 'note'; m.visible = false;
    obj.add(m);
    return { c, tex, mat, m };
  });
  const gear = obj.getObjectByName('gear'), bell = obj.getObjectByName('bell');
  let swing = 0, t = 0;
  return {
    obj, notes,
    async set(orders) {
      await Promise.all(notes.map(async (n, i) => { const o = orders?.list[i]; n.m.visible = !!o; if (o && await drawNote(n.c, o)) n.tex.needsUpdate = true; }));
    },
    update(dt) {
      t += dt; swing = Math.max(0, swing - dt * 0.45);
      gear.rotation.z += dt * (0.3 + swing * 5);
      bell.rotation.z = Math.sin(t * 1.3) * 0.02 + Math.sin(t * 9) * 0.6 * swing * swing;
      const lit = 0.5 * lampLevel() * lampLevel();                         // still readable at night
      for (const n of notes) n.mat.emissiveIntensity = lit;
    },
    ring() { swing = 1; },
    get ringing() { return swing > 0; },
  };
}
