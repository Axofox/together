// Friends: the mailbox in front of every home, letters with a small present, watering a friend's garden, hearts and the scarf two friends share.
// Rules and numbers: RULES.hearts, RULES.letters and RULES.garden.water in site/net.js = the migration 20261227090000_letters_help_hearts.sql.
// Models: mailbox() and watering_can() in tools/street.py; the scarf is knitted in site/scarf.js.
import * as THREE from 'three';
import { loadPiece } from './shops.js';
import { sheetRow, sheetButton } from './menu.js';
import { RULES, heartsOf, scarfOf, isWet, ripeAt, tend } from './net.js';
import { scarfColour } from './scarf.js';
import { MAILBOX } from './homes.js';

export { MAILBOX };
const ALL = RULES.hearts.points.length;
const el = (tag, className, ...inside) => { const e = document.createElement(tag); if (className) e.className = className; e.append(...inside); return e; };

// five hearts, the full ones red. Read out as "2 of 5 hearts"
export function heartRow(points) {
  const n = heartsOf(points), e = el('span', 'hearts', el('span', 'full', '♥'.repeat(n)), '♥'.repeat(ALL - n));
  e.setAttribute('role', 'img'); e.setAttribute('aria-label', `${n} of ${ALL} hearts`);
  return e;
}

// ---- the mailbox: { obj, up(on), update(dt), remove() }. Its flag goes up while a letter waits for you
export async function loadMailbox(tools) {
  const obj = await loadPiece('mailbox', tools), flag = obj.getObjectByName('flag');
  let want = -1.5, now = -1.5;                                       // down: the flag points to the front
  flag.rotation.x = now;
  return {
    obj, get waits() { return want === 0; },
    up(on) { want = on ? 0 : -1.5; },
    update(dt) { if (Math.abs(want - now) > 1e-3) { now += (want - now) * Math.min(1, dt * 5); flag.rotation.x = now; } },
    remove() { obj.removeFromParent(); },
  };
}

// ---- the watering can in somebody's hand, and the water that runs out of it
const WATER = new THREE.MeshBasicMaterial({ color: '#9fd8ee', transparent: true, opacity: 0.85, depthWrite: false });
WATER.defines = { NO_SNOW: '' };
const DROPS = 14, drop = new THREE.Object3D();
let can = null;
export async function pour(w, secs, tools) {
  const model = await (can ??= loadPiece('wateringcan', tools)), hand = w.parts.arm_R;
  if (!hand) return;
  let c = w.can;
  if (!c || c.parent !== hand) {                                     // new clothes come with new arms
    c = w.can = new THREE.Group(); c.add(model.clone());
    const drops = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(0.02, 0), WATER, DROPS), at = new THREE.Vector3(), away = new THREE.Vector3(), turn = new THREE.Quaternion();
    drops.frustumCulled = false; w.obj.add(drops); c.userData.drops = drops;
    drops.onBeforeRender = () => {                                   // they fall straight down, whichever way the arm is turned
      c.updateWorldMatrix(true, false);
      at.set(0, -0.05, 0.26).applyMatrix4(c.matrixWorld); w.obj.worldToLocal(at); away.set(0, 0, 1).applyQuaternion(c.getWorldQuaternion(turn).premultiply(w.obj.getWorldQuaternion(new THREE.Quaternion()).invert()));
      const t = performance.now() / 1000;
      for (let i = 0; i < DROPS; i++) {
        const u = (t * 1.8 + i / DROPS) % 1;
        drop.position.set(at.x + Math.sin(i * 7) * 0.05 * (0.4 + u), at.y - u * u * Math.max(0.2, at.y), at.z + 0.6 * u + Math.cos(i * 5) * 0.03); drop.scale.set(1, 1.6, 1); drop.updateMatrix(); drops.setMatrixAt(i, drop.matrix);
      }
      drops.instanceMatrix.needsUpdate = true;
    };
    c.position.set(0, -0.30, 0.06); hand.add(c);
  }
  c.rotation.x = 0.95;                                               // tipped, the arm is up in front
  c.visible = c.userData.drops.visible = true;
  clearTimeout(c.userData.timer);
  c.userData.timer = setTimeout(() => { c.visible = c.userData.drops.visible = false; }, secs * 1000);
}

// ---- play. g: what site/main.js lends us
export function createFriends(g) {
  const { WORLD, toast, showSheet, closeShop, gardenDo, act, crops, shellName, shellPicture, agoText } = g, L = RULES.letters, H = RULES.hearts;
  const nameOf = (id) => WORLD.nameOf(id) || 'A friend';
  const manyCrops = (item, n) => `${n} × ${crops[item].name.toLowerCase()}`;
  const giftText = (gift) => (gift.kind === 'coins' ? `${gift.n} coin${gift.n > 1 ? 's' : ''}` : gift.kind === 'crop' ? manyCrops(gift.item, gift.n) : `a ${shellName(gift.item)}`);
  const giftPicture = (gift) => (gift.kind === 'crop' ? 'crop_' + gift.item : gift.kind === 'shell' ? shellPicture(gift.item) : null);

  // ---- your mailbox
  function openLetters() {
    const rows = (WORLD.letters ?? []).map(l => (l.opened
      ? sheetRow(l.gift ? giftPicture(l.gift) : null, `From ${l.name}`, `“${l.body}” ${l.gift ? `With ${giftText(l.gift)}. ` : ''}${agoText(Date.now() - l.at).replace(/^./, c => c.toUpperCase())}.`,
        ...(homeOf(l.from) ? [sheetButton('Write back', () => { closeShop(); goMailbox(homeOf(l.from)); })] : []),
        sheetButton('Throw away', (e) => gardenDo(e, () => WORLD.burnLetter(l.id), openLetters)))
      : sheetRow(null, `A letter from ${l.name}`, `It came ${agoText(Date.now() - l.at)}.`, sheetButton('Open', (e) => gardenDo(e, async () => { l.got = await WORLD.openLetter(l.id); }, () => {
        openLetters(); act('cheer', 1.2);
        if (l.got.gift) toast(`${l.name} sent you ${giftText(l.got.gift)}!`, 5000);
      })))));
    if (!rows.length) rows.push(sheetRow(null, 'No letters yet', 'Write to a friend first: tap the mailbox in front of their home.'));
    showSheet(WORLD.unread ? `Your mailbox   ·   ${WORLD.unread} new` : 'Your mailbox', rows);
  }

  // ---- a letter for a friend
  let draft = { to: null, text: '', gift: null };                    // kept while you look something up
  function gifts() {                                                  // what you have with you and what fits into a letter
    const { me } = WORLD, spare = Object.keys(me.shells ?? {}).filter(k => me.shells[k] > 1).slice(0, 4);
    return [...[5, 20].filter(n => me.coins >= n).map(n => ({ kind: 'coins', n })),
      ...Object.entries(me.basket ?? {}).slice(0, 4).map(([item, n]) => ({ kind: 'crop', item, n: Math.min(n, L.crop) })),
      ...spare.map(item => ({ kind: 'shell', item, n: 1 }))];
  }
  function openWriting(to) {
    const name = nameOf(to);
    if (draft.to !== to) draft = { to, text: '', gift: null };
    const field = el('textarea'), left = el('small', 'left'), label = el('label', '', `Dear ${name},`), paper = el('li', 'letter', label, field, left);
    field.id = 'letterText'; label.htmlFor = field.id; field.maxLength = L.long; field.rows = 4; field.value = draft.text;
    const list = gifts(), same = (a, b) => !!a && !!b && a.kind === b.kind && a.item === b.item && a.n === b.n;
    if (!list.some(o => same(o, draft.gift))) draft.gift = null;
    const choices = [null, ...list].map(gift => { const b = sheetButton(gift ? giftText(gift).replace(/^a /, '') : 'Nothing', () => { draft.gift = gift; press(); }); b.gift = gift; return b; });
    const press = () => choices.forEach(b => b.setAttribute('aria-pressed', String(b.gift === draft.gift || same(b.gift, draft.gift))));
    const send = sheetButton('Post letter', (e) => {
      const { text, gift } = draft;
      gardenDo(e, () => WORLD.sendLetter(to, text, gift), () => { draft = { to: null, text: '', gift: null }; closeShop(); act('cheer', 1.2); toast(`Your letter is in ${name}’s mailbox${gift ? `, with ${giftText(gift)}` : ''}.`, 5000); });
    });
    send.classList.add('buy');
    const count = () => { draft.text = field.value; left.textContent = `${L.long - field.value.length} characters left`; send.disabled = !field.value.trim(); };
    field.addEventListener('input', count); count(); press();
    const kinds = el('div', 'kinds', ...choices); kinds.setAttribute('role', 'group'); kinds.setAttribute('aria-label', 'A present');
    showSheet(`Letter to ${name}`, [paper, el('li', 'letter', el('strong', '', 'Put a present in?'), kinds), sheetRow(null, 'Ready?', `Only ${name} can read it, also when you are not here.`, send)]);
  }

  // ---- mailboxes: h is an entry of the homes in site/main.js
  const homeOf = (owner) => [...g.homes.values()].find(h => h.b.owner === owner);
  function goMailbox(h) {
    if (!WORLD.letters) return toast(WORLD.online ? 'The post office opens soon.' : 'Letters need friends: they work on the live island.');
    g.walk({ kind: 'mailbox', home: h, near: 1.3 }, g.placeAt(h, [MAILBOX[0], MAILBOX[1] - 1]), g.placeAt(h, MAILBOX));
  }
  const atMailbox = (h) => (h.b.owner === WORLD.id ? openLetters() : openWriting(h.b.owner));
  const flags = () => { for (const h of g.homes.values()) h.mailbox?.up(h.b.owner === WORLD.id && WORLD.unread > 0); };
  let known = null;
  function letterNews(list) {
    flags(); g.refreshHud();
    const fresh = list.filter(l => !l.opened), news = known && fresh.filter(l => !known.has(l.id));
    known = new Set(list.map(l => l.id));
    if (news?.length) toast(`${news[0].name} wrote you a letter! It waits in your mailbox.`, 6000);
  }

  // ---- watering. One tap on a growing bed, then you go on by yourself until every bed has had its water
  const thirsty = (garden) => tend(garden).beds.map((b, i) => (b && !isWet(b) && ripeAt(b) > Date.now() ? i : -1)).filter(i => i >= 0);
  const canWater = (garden, i) => !!WORLD.friends && garden.owner !== WORLD.id && thirsty(garden).includes(i);
  let done = 0;
  function water(h, i, first = true) {                                // you stand in front of bed i
    if (first) done = 0;
    WORLD.sendAct('water'); g.pour(1.7);
    act('bow', 1.8, async () => {
      try { await WORLD.water(h.g.id, i); done++; } catch (e) { return toast(e.message); }
      const rest = thirsty(h.g), name = nameOf(h.g.owner);
      if (rest.length && !g.busy()) { toast(`Watered. ${rest.length} more bed${rest.length > 1 ? 's' : ''} to go.`, 2500); return g.waterNext(h, rest.sort((a, b) => Math.abs(a - i) - Math.abs(b - i))[0]); }
      act('cheer', 1.2); WORLD.sendAct('cheer');
      toast(`You watered ${done} bed${done > 1 ? 's' : ''} for ${name}. The harvest is ripe a quarter sooner.`, 5000);
    });
  }
  // who helped: told when you come back, or at once. Returns the names
  async function helpers(sheet) {
    const list = await WORLD.helpers();
    if (!list.length) return null;
    const by = new Map();
    for (const h of list) by.set(h.name, (by.get(h.name) ?? 0) + 1);
    const said = [...by].map(([name, n]) => `${name} watered ${n} bed${n > 1 ? 's' : ''}`);
    if (sheet) showSheet('Somebody helped you!', [...by].slice(0, 6).map(([name, n]) => sheetRow('garden', name, `Watered ${n} bed${n > 1 ? 's' : ''} in your garden while you were away.`)));
    else toast(`${said.join(', ')} in your garden. How kind!`, 6000);
    WORLD.helpers(list.at(-1).id);
    return [...by.keys()];
  }
  let soon = null;
  const helpedNow = () => { clearTimeout(soon); soon = setTimeout(() => helpers(false), 6000); };                  // one word for a whole round with the can

  // ---- hearts: the rows under the friends list
  function friendRows() {
    if (!WORLD.friends?.length) return WORLD.friends ? [sheetRow(null, 'Friendship hearts', 'They fill when you do things together: water a garden, write letters, swap shells, treat a friend or give flowers.')] : [];
    return WORLD.friends.map(f => {
      const n = heartsOf(f.points), next = H.points[n], wearing = WORLD.me.scarf === f.id, buttons = [];
      if (homeOf(f.id)) buttons.push(sheetButton('Write', () => { g.closeFriends(); goMailbox(homeOf(f.id)); }));
      if (n >= H.scarf) buttons.push(sheetButton(wearing ? 'Take scarf off' : 'Wear scarf', (e) => gardenDo(e, () => WORLD.wearScarf(wearing ? null : f.id), () => { toast(wearing ? 'The scarf is back in your bag.' : `You wear the scarf you share with ${f.name}.`); g.showFriends(); })));
      const row = sheetRow(null, f.name, f.today >= H.day ? 'Enough for today! More hearts tomorrow.' : n < H.scarf ? `At ${H.scarf} hearts you share a scarf.` : n < H.gold ? `You share a scarf. At ${H.gold} hearts it gets golden stripes.` : 'Best friends, with gold in your scarf.', ...buttons);
      const hearts = heartRow(f.points); if (n >= H.scarf) { const wool = el('i', 'wool'); wool.style.background = scarfColour(scarfOf(WORLD.id, f.id, f.points)); hearts.append(wool); }
      row.querySelector('.head').append(hearts);
      if (next) { const bar = el('span', 'far'), from = H.points[n - 1] ?? 0; bar.style.setProperty('--far', `${Math.round((f.points - from) / (next - from) * 100)}%`); row.querySelector('.info').append(bar); }
      return row;
    });
  }
  function heartNews(friends, old) {
    g.wear(WORLD.scarf);
    if (!old) return;
    for (const f of friends) {
      const n = heartsOf(f.points);
      if (n > heartsOf(old.find(o => o.id === f.id)?.points ?? 0)) toast(n === H.scarf ? `Three hearts with ${f.name}! You share a scarf now, look in the friends list.` : n === H.gold ? `Five hearts with ${f.name}! Your scarf has golden stripes now.` : `${n === 1 ? 'Your first heart' : `${n} hearts`} with ${f.name}!`, 6000);
    }
  }
  return { openLetters, openWriting, goMailbox, atMailbox, flags, letterNews, canWater, water, helpers, helpedNow, friendRows, heartNews, homeOf };
}
