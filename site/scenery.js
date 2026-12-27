// What the game adds to the island, drawn in the Island Studio as well: the stone paths, the shops, the fishing hut, the farms, the quarry,
// the giant lantern tree, and the homes and gardens friends have built. Same models, plots and level ground as in the game (site/plots.js).
// It is a picture to work around: nothing here is part of the draft, and none of it can be moved in the Studio.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { loadShop, loadPiece, lampLevel } from './shops.js';
import { layPaving } from './paving.js';
import { lightStreet } from './street.js';
import { growLanternTree, TREE } from './lanterntree.js';
import { HUT, LANDING as SHORE, DECK, hutWater } from './fishhut.js';
import { FARM, FIELDS, NESTS, layNests } from './farm.js';
import { QUARRY, runQuarry } from './quarry.js';
import { CASTLE, CASTLE_LAWN, castleSolid, loadCastle } from './castle.js';
import { BRIDGE } from './bridge.js';
import { LAMPS, drawStones } from './steps.js';
import { loadStand, STAND } from './finds.js';
import { ANIMAL_FARMS, letGraze } from './livestock.js';
import { MARKET, MARKET_CELLS, MARKET_GATES, THINGS, thingSite } from './marketplan.js';
import { solidParts, designOf, scaffold, paintOf, HOME_SIGN, MAILBOX } from './homes.js';
import { loadNameSign } from './namesign.js';
import { GARDEN, GARDEN_SIGN, loadGarden } from './garden.js';
import { BONFIRE, SOLID as FIRE_SOLID } from './bonfireplan.js';
import { LANDING, LEVEL_REACH, landingPlots, landingMiddle, plotUnder, clearsTree, graded, meanLevel, homePlot, bushPlaces, bushShade, siteToIsland, islandToSite } from './plots.js';

// camp: the start spot. trees: the models of site/trees.js, for the lantern tree and the bushes. changed(): something new is drawn, or the ground moved.
export function createScenery({ scene, renderer, land, camp, trees, changed }) {
  const giant = trees?.giant;
  const { SHOPS, PAVED } = landingPlots(camp), landing = [...PAVED, ...SHOPS], river = land.river, height = land.height;
  const tools = { loader: new GLTFLoader(), renderer, prepare: () => {} }, homeTools = { ...tools, light: false }, homes = [], alive = [];
  const all = new THREE.Group(), arrival = new THREE.Group();       // the landing is one flat piece: it moves up and down as a whole
  const [farm, ...fields] = [FARM, ...FIELDS].map(st => ({ st, reach: LEVEL_REACH.farm, objects: [] })), pastures = ANIMAL_FARMS.map(st => ({ st, reach: LEVEL_REACH.pasture, objects: [] }));
  const market = { st: MARKET, reach: LEVEL_REACH.market, objects: [] }, fire = { st: BONFIRE, reach: LEVEL_REACH.bonfire, objects: [] };
  const quarry = { st: QUARRY, reach: LEVEL_REACH.quarry, level: () => QUARRY.yard, objects: [] }, gate = { st: CASTLE, reach: LEVEL_REACH.castle, level: () => CASTLE.yard, more: [CASTLE_LAWN], objects: [] }, standing = () => [farm, ...fields, ...pastures, quarry, gate, market, fire, ...homes];   // each on level ground of its own
  let base = null, hut = null, lake = null, tree = null, glow = null, slabs = null;
  scene.add(all); all.add(arrival);
  const pose = new THREE.Object3D(), bushes = !trees?.bush1 ? [] : [1, 2, 3].map(kind => {
    const items = bushPlaces(camp, { SHOPS, PAVED }).places.filter(b => b.kind === kind), T = trees['bush' + kind], m = new THREE.InstancedMesh(T.geometry, T.materials, items.length);
    m.castShadow = m.receiveShadow = true; m.userData = { items, label: 'This bush' };
    items.forEach((b, i) => m.setColorAt(i, new THREE.Color(...bushShade(b))));
    all.add(m);
    return m;
  });
  const named = (obj, name) => { obj.userData.label = name; return obj; };
  const put = (obj, st, y, name) => { obj.position.set(st.x, y, -st.y); obj.rotation.y = st.yaw; return named(obj, name); };
  const treeFoot = () => Math.min(height(TREE.x, TREE.y), ...[0, 1, 2, 3, 4, 5].map(k => height(TREE.x + Math.cos(k * Math.PI / 3) * 4, TREE.y + Math.sin(k * Math.PI / 3) * 4))) - 0.05;

  // Levels the ground as the game does, in the same order, starting from the ground you shaped. The draft keeps your own heights.
  function level() {
    const mid = landingMiddle(camp), spots = [[mid, LEVEL_REACH.landing], [SHORE, LEVEL_REACH.hut], ...standing().map(h => [h.st, h.reach])], done = [];
    for (const [at, reach] of spots) land.level(at.x, at.y, reach, (x, y, ground) => ground);
    const flat = (at, reach, plots, y) => { for (const s of plots) s.level = y; done.push(...plots); land.level(at.x, at.y, reach, graded(done)); };
    const floor = height(camp.x, camp.y);
    flat(mid, LEVEL_REACH.landing, landing, floor);
    flat(SHORE, LEVEL_REACH.hut, [SHORE], river.level(HUT.x, HUT.y) + DECK - 0.03);
    for (const h of standing()) { flat(h.st, h.reach, [h.st, ...h.more ?? []], h.level ? h.level(height) : meanLevel(h.st, height)); h.objects.forEach(o => { o.position.y = h.st.level; }); }
    base ??= floor;
    arrival.position.y = floor - base;
    slabs?.settle();
    if (tree) tree.obj.position.y = treeFoot();
    changed();
  }

  const part = (what, job) => job().then(changed, e => console.warn('The Studio could not draw ' + what, e));
  async function drawLanding() {
    const paving = await layPaving({ cells: LANDING.cells, gates: LANDING.gates, at: camp, ground: () => base, tools });
    arrival.add(named(paving.obj, 'The stone paths'));
    const lights = await Promise.all(LANDING.lights.map(async ([file, dx, dy, turn]) => {
      const m = await loadPiece(file, tools);
      m.position.set(camp.x + dx, base - 0.02, -(camp.y + dy)); m.rotation.y = turn * Math.PI / 180;
      return named(m, 'This street light');
    }));
    const now = arrival.position.y;
    arrival.position.y = 0; arrival.add(...lights);
    const flat = (x, y) => (plotUnder(PAVED, x, y, 1.5) ? base + 0.21 : height(x, y) - now);
    glow = lightStreet({ scene: arrival, lights, groundAt: flat });
    arrival.position.y = now;
  }
  async function drawHut() {
    const y = river.level(HUT.x, HUT.y);
    hut = await loadShop('fishhut', tools);
    all.add(put(hut.obj, HUT, y, 'Gill & Gear'));
    lake = hutWater({ lake: river, scene: all, level: y, toIsland: (a, b) => siteToIsland(HUT, a, b) });
  }
  async function drawFarm() {
    const hen = await loadShop(FARM.model, tools);
    all.add(put(hen.obj, FARM, FARM.level, FARM.name)); farm.objects.push(hen.obj); alive.push(hen);
    const yard = named(new THREE.Group(), 'The hens\' nests'), floor = FARM.level;
    await layNests({ scene: yard, loader: tools.loader, spots: NESTS.map(p => siteToIsland(FARM, ...p)), groundAt: (x, y) => height(x, y) - floor });
    yard.position.y = FARM.level; all.add(yard); farm.objects.push(yard);
    for (const f of fields) {                                               // nothing grows here: what a farmer has sown is only drawn in the game
      const m = await loadGarden({ beds: Array(9).fill(null), crate: {}, robotAt: null }, tools);
      all.add(put(m.obj, f.st, f.st.level, f.st.name)); f.objects.push(m.obj); alive.push(m);
    }
  }
  async function drawBonfire() {
    const shop = await loadShop(BONFIRE.model, homeTools);
    all.add(put(shop.obj, BONFIRE, BONFIRE.level, BONFIRE.name)); fire.objects.push(shop.obj); alive.push(shop);
  }
  async function drawQuarry() {
    const shop = await loadShop(QUARRY.model, tools), show = runQuarry(shop);
    all.add(put(shop.obj, QUARRY, QUARRY.level, QUARRY.name)); quarry.objects.push(shop.obj);
    alive.push({ update: (dt) => { shop.update(dt); show.update(); } });
  }
  async function drawCastle() {                                       // finished, as it will be: how far it is only shows in the game
    const castle = loadCastle({ tools });
    await castle.set(5, 0);
    all.add(put(castle.obj, CASTLE, CASTLE.level, CASTLE.name)); gate.objects.push(castle.obj); alive.push(castle);
  }
  async function drawWays() {                                         // the bridge, the stone steps and their lights
    const [b, stones] = await Promise.all([loadShop('bridge', homeTools), loadPiece('stonestep', tools)]);
    slabs = drawStones(stones, height);
    all.add(put(b.obj, BRIDGE, BRIDGE.level, BRIDGE.name), named(slabs.obj, 'The stone steps'));
    alive.push(b);
    for (const [x, y, turn] of LAMPS) all.add(put(await loadPiece('pathlight', tools), { x, y, yaw: turn }, height(x, y) - 0.03, 'This path light'));
  }
  async function drawAnimals() {
    for (const p of pastures) {
      const house = await loadShop(p.st.model, homeTools), pen = named(new THREE.Group(), `The ${p.st.animal}s`);
      all.add(put(house.obj, p.st, p.st.level, p.st.name), pen); p.objects.push(house.obj); alive.push(house);
      const [x0, y0, x1, y1] = p.st.paddock, free = (x, y) => { const [u, v] = islandToSite(p.st, x, y); return u > x0 && u < x1 && v > y0 && v < y1 && !p.st.solid.some(([a, b, c, d]) => u > a - 0.8 && u < c + 0.8 && v > b - 0.8 && v < d + 0.8); };
      const herd = await letGraze({ scene: pen, loader: tools.loader, farm: p.st, free, groundAt: height });
      alive.push({ update: (dt) => herd.update(dt, [], lampLevel()) });
    }
  }
  async function drawMarket() {
    const paving = await layPaving({ cells: MARKET_CELLS, gates: MARKET_GATES, at: MARKET, ground: () => 0, tools });
    paving.obj.position.y = MARKET.level;
    all.add(named(paving.obj, 'The market place')); market.objects.push(paving.obj);
    await Promise.all(THINGS.map(async (t) => {
      const m = await loadShop(t.model, homeTools);
      all.add(put(m.obj, thingSite(t), MARKET.level, MARKET.name)); market.objects.push(m.obj); alive.push(m);
    }));
  }
  async function drawTree() {
    tree = await growLanternTree({ model: giant, tools, groundAt: height, groundUnder: () => treeFoot() + 0.05 });
    all.add(named(tree.obj, 'The lantern tree'));
  }
  function draw() {
    return Promise.all([part('the stone paths', drawLanding), part('the fishing hut', drawHut), part('the farm', drawFarm), part('the animal farms', drawAnimals), part('the quarry', drawQuarry), part('the castle', drawCastle), part('the farmers market', drawMarket), part('the bonfire', drawBonfire), part('the bridge and the steps', drawWays), ...(giant ? [part('the lantern tree', drawTree)] : []),
      ...SHOPS.map(s => part(s.name, async () => { const shop = await loadShop(s.model, tools); arrival.add(put(shop.obj, s, base, s.name)); alive.push(shop); }))]);
  }
  // rows: buildings and gardens as the game reads them (toBuilding, toGarden in site/net.js)
  // names: player id -> name, for the signs
  function drawHomes(buildings, gardens, names = new Map()) {
    const jobs = [], whose = (row, what) => (names.has(row.owner) ? `${names.get(row.owner)}’s ${what}` : `A friend's ${what}`);
    const addSign = (row, st, at, what) => jobs.push(part('a name sign', async () => {
      const h = homes.find(o => o.st === st);
      if (!h) return;
      const sign = await loadNameSign(homeTools), [x, y] = siteToIsland(st, ...at);
      sign.set(names.get(row.owner) ?? 'A friend', what.toUpperCase());
      all.add(put(sign.obj, { x, y, yaw: st.yaw }, st.level, whose(row, what + ' sign'))); h.objects.push(sign.obj); alive.push(sign);
    }));
    const addStand = (row, st) => jobs.push(part('a stand', async () => {
      const h = homes.find(o => o.st === st);
      if (!h) return;
      const stand = await loadStand(homeTools), [x, y] = siteToIsland(st, ...STAND);
      stand.set(row.shown); all.add(put(stand.obj, { x, y, yaw: st.yaw }, st.level, whose(row, 'finds'))); h.objects.push(stand.obj); alive.push(stand);
    }));
    const addMailbox = (row, st) => jobs.push(part('a mailbox', async () => {
      const h = homes.find(o => o.st === st);
      if (!h) return;
      const box = await loadPiece('mailbox', homeTools), [x, y] = siteToIsland(st, ...MAILBOX);
      box.getObjectByName('flag').rotation.x = -1.5; all.add(put(box, { x, y, yaw: st.yaw }, st.level, whose(row, 'mailbox'))); h.objects.push(box);
    }));
    const add = (st, name, solid, load) => {
      if (height(st.x, st.y) < 0.2) return;                              // saved on an older island: the game leaves it out too
      const h = { st, name, solid, reach: LEVEL_REACH.home, objects: [] };
      homes.push(h);
      jobs.push(part(name, async () => { for (const o of await load()) { all.add(put(o, st, h.st.level, name)); h.objects.push(o); } }));
    };
    for (const b of buildings) if (b.kind === 'home') { const st = homePlot(b); add(st, whose(b, 'home'), solidParts(b), async () => {
      const rising = b.doneAt > Date.now(), at = rising ? b.level - 1 : b.level, out = [];
      if (at) { const m = await loadShop(designOf(b, at).model, { ...homeTools, paint: paintOf(b) }); alive.push(m); out.push(m.obj); }
      if (rising) out.push(scaffold(b.level));
      return out;
    }); addSign(b, st, HOME_SIGN, 'home'); addMailbox(b, st); if (b.shown?.length) addStand(b, st); }
    for (const g of gardens) { const st = { x: g.x, y: g.y, yaw: g.yaw, fp: GARDEN, margin: 1.6 }; add(st, whose(g, 'garden'), null, async () => { const m = await loadGarden(g, tools); m.set(g); alive.push(m); return [m.obj]; }); addSign(g, st, GARDEN_SIGN, 'garden'); }
    level();
    return Promise.all(jobs);
  }

  const box = new THREE.Box3();
  return {
    level, draw, drawHomes, group: all,
    near: (x, y, r) => [[landingMiddle(camp), LEVEL_REACH.landing], [SHORE, LEVEL_REACH.hut], [TREE, 5], ...standing().map(h => [h.st, h.reach])].some(([s, reach]) => Math.hypot(s.x - x, s.y - y) < r + reach * 1.42),
    // The game leaves this object or tree out: returns the name of what stands there. model: the drawn object, null for a tree.
    covers(o, model) {
      if (!model) return Math.hypot(o.x - TREE.x, o.y - TREE.y) <= TREE.clear ? 'The lantern tree'
        : [...landing, SHORE, ...standing().map(h => h.st)].some(s => clearsTree(s, o.x, o.y)) ? 'A building' : null;
      const plots = [...landing, FARM, ...FIELDS, QUARRY, CASTLE, CASTLE_LAWN, ...ANIMAL_FARMS, MARKET, BONFIRE, BRIDGE];
      if (!plotUnder(plots, o.x, o.y, 40)) return null;                // far away: no need to measure it
      box.setFromObject(model);
      return plotUnder(plots, o.x, o.y, Math.max(box.max.x - box.min.x, box.max.z - box.min.z) / 2)?.name ?? null;
    },
    // Bushes make room for a home and for what you place. things: [object, its model or null for a tree] of all that is drawn.
    growBushes(things) {
      const near = things.filter(([o]) => plotUnder(landing, o.x, o.y, 25)).map(([o, m]) => [o, m && new THREE.Box3().setFromObject(m)]).filter(([, b]) => !b || b.max.y - b.min.y >= 0.35);
      const taken = (b) => near.some(([o, r]) => (r ? b.x > r.min.x - 0.45 && b.x < r.max.x + 0.45 && -b.y > r.min.z - 0.45 && -b.y < r.max.z + 0.45 : Math.hypot(o.x - b.x, o.y - b.y) < 1.15));   // as close as the game lets you walk
      for (const m of bushes) {
        m.userData.items.forEach((b, i) => {
          b.gone = taken(b) || homes.some(({ st }) => clearsTree(st, b.x, b.y));
          pose.position.set(b.x, height(b.x, b.y) - 0.08, -b.y); pose.rotation.y = b.rot; pose.scale.setScalar(b.gone ? 1e-4 : b.size); pose.updateMatrix();
          m.setMatrixAt(i, pose.matrix);
        });
        m.instanceMatrix.needsUpdate = true; m.computeBoundingSphere();
      }
    },
    bushes: () => bushes.flatMap(m => m.userData.items).filter(b => !b.gone).map(b => [b.x, b.y]),
    // what you can't walk through when you test the ground
    blocks(x, y) {
      const inside = (st, solid) => { const [u, v] = islandToSite(st, x, y); return solid.some(([x0, y0, x1, y1]) => u > x0 - 0.45 && u < x1 + 0.45 && v > y0 - 0.45 && v < y1 + 0.45); };
      return [...SHOPS, FARM, QUARRY, { ...BONFIRE, solid: FIRE_SOLID }, { ...CASTLE, solid: castleSolid(5) }, ...ANIMAL_FARMS].some(s => inside(s, s.solid)) || THINGS.some(t => inside(thingSite(t), t.solid)) || (!!tree && tree.solid.some(([a, b, r]) => Math.hypot(x - a, y - b) < r))
        || homes.some(h => h.solid?.some(([a, b, r]) => { const [u, v] = islandToSite(h.st, x, y); return Math.hypot(u - a, v - b) < r + 0.1; }));
    },
    // the name of a building under the pointer, if it is nearer than `far`
    pick(ray, far = Infinity) {
      const hit = ray.intersectObject(all, true).find(h => h.object.isMesh && h.object.material.depthWrite !== false);
      if (!hit || hit.distance > far) return null;
      let o = hit.object;
      while (o && !o.userData.label) o = o.parent;
      return o?.userData.label ?? null;
    },
    update(dt, eye) {
      for (const m of alive) m.update(dt);
      if (hut) { hut.update(dt); lake?.update(dt, [], lampLevel(), hut.speed); }
      tree?.update(dt, eye); glow?.update(dt, eye);
    },
  };
}
