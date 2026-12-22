// Together: network layer.
// Online: Supabase (database functions for anything that moves coins or goods,
// Realtime broadcast for positions and actions, presence for who's here,
// database change feeds for trees, buildings and the storehouse).
// Offline (no network, or the artifact preview): the same rules, run locally and
// saved in this browser, so the game is always playable solo.
import { createClient } from './vendor/supabase.js';

export const SUPABASE_URL = 'https://gchsnjqwenqoqnsjkjtz.supabase.co';
export const SUPABASE_KEY = 'sb_publishable_DCIR567YfDxjdmPeMRCM2Q_O8DNoP6m';   // publishable: safe in the page
export const RULES = { pay: 5, drink: 2, startCoins: 20, regrowMs: 20 * 60 * 1000, buildMs: 20 * 1000, flowerRegrowMs: 5 * 60 * 1000, bouquetMax: 9,
  tools: { axe: { price: 8, name: 'Axe', what: 'Chop trees twice as fast' }, hammer: { price: 12, name: 'Hammer', what: 'You need it to build a home' } },
  // your home, level 1 to 5: what each step costs you (coins) and the village (wood). Same numbers as home_costs in the database.
  homes: [
    { name: 'Hut', coins: 30, wood: 10, what: 'One room of old boards, patched where the wind got in' },
    { name: 'Cottage', coins: 60, wood: 15, what: 'Stone corners, a tiled roof and a real chimney' },
    { name: 'Timber house', coins: 120, wood: 25, what: 'A second floor and warm water from the tank' },
    { name: 'Stone house', coins: 220, wood: 40, what: 'A stone wing with a steam engine, and a porch' },
    { name: 'Manor', coins: 400, wood: 60, what: 'An observatory, a winter garden and a golden teapot' },
  ],
  // the robots that follow you, from the robot store. Same prices as buy_robot in the database; logs: how many one delivery is worth.
  robots: {
    glim: { name: 'Glim', price: 60, what: 'A clockwork firefly. Hovers beside you and lights your way in the evening' },
    lug: { name: 'Lug', price: 200, logs: 2, what: 'A barrel on four legs. Trots behind you and carries a second log, so every delivery pays double' },
  },
  // your garden: six vegetable beds and three fruit beds. Same numbers as crops() and the garden functions in the database.
  // The greenhouse sells the plot and the seeds (shed: what you bought there and still have to plant or place). wood: for the fence, from the village.
  garden: { coins: 20, wood: 5, crate: 18, robot: { name: 'Pip', price: 150 },
    // seed: coins per bed at the greenhouse, pay: coins at the tavern, minutes: until ripe. Fruit stays and grows again, vegetables are sown anew.
    crops: {
      carrot: { name: 'Carrots', seed: 1, pay: 3, minutes: 3, what: 'Plain, honest and quick' },
      beet: { name: 'Gear beets', seed: 2, pay: 5, minutes: 6, what: 'Every root wears a brass cog' },
      cabbage: { name: 'Copper cabbages', seed: 2, pay: 7, minutes: 10, what: 'Hearts wrapped in beaten copper' },
      tomato: { name: 'Lantern tomatoes', seed: 3, pay: 10, minutes: 15, what: 'They glow in the evening' },
      corn: { name: 'Whistle corn', seed: 4, pay: 14, minutes: 25, what: 'A tiny brass whistle on every cob' },
      pumpkin: { name: 'Boiler pumpkins', seed: 6, pay: 22, minutes: 45, what: 'Mind the pressure valve' },
      burger: { name: 'Burger bush', seed: 8, pay: 28, minutes: 60, what: 'Nobody knows how. Extra cheese, no weeding' },
      strawberry: { name: 'Strawberries', seed: 10, pay: 4, minutes: 10, fruit: true, what: 'A tower of three half barrels' },
      apple: { name: 'Clockwork apples', seed: 20, pay: 8, minutes: 20, fruit: true, what: 'Wind the stalk before you bite' },
      grape: { name: 'Glow grapes', seed: 30, pay: 14, minutes: 40, fruit: true, what: 'They climb a copper pipe and shine at night' },
    } } };
export const logsOf = (me) => (me.robots?.includes('lug') ? RULES.robots.lug.logs : 1);     // logs in one delivery
export const VEG_BEDS = 6;                          // beds 0 to 5 are for vegetables, 6 to 8 for fruit
export const countOf = (basket) => Object.values(basket || {}).reduce((sum, n) => sum + n, 0);
export const worthOf = (basket) => Object.entries(basket || {}).reduce((sum, [crop, n]) => sum + n * (RULES.garden.crops[crop]?.pay || 0), 0);
export const gardenRefund = (g) => Math.floor(RULES.garden.coins / 2) + (g.robotAt ? Math.floor(RULES.garden.robot.price / 2) : 0);
export const ripeAt = (bed) => bed.at + RULES.garden.crops[bed.crop].minutes * 60000;
const put = (basket, crop, n = 1) => ({ ...basket, [crop]: (basket[crop] || 0) + n });
const take = (shed, item, n = 1) => { const { [item]: had = 0, ...rest } = shed; return had > n ? { ...rest, [item]: had - n } : rest; };
export const seedText = (n, crop) => `${n} ${RULES.garden.crops[crop].fruit ? 'plant' : 'seed'}${n > 1 ? 's' : ''}`;
// What the robot has done up to now: it picks whatever was ripe first and sows it again, until the crate is full.
// Same rules as _tend in the database, so every screen shows the same without asking.
export function tend(g, now = Date.now()) {
  if (!g.robotAt) return g;
  const out = { ...g, beds: g.beds.slice() };
  for (let room = RULES.garden.crate - countOf(out.crate); room > 0; room--) {
    let first = null;
    out.beds.forEach((bed, i) => { if (bed) { const at = Math.max(ripeAt(bed), g.robotAt); if (at <= now && (!first || at < first.at)) first = { i, at }; } });
    if (!first) break;
    const bed = out.beds[first.i];
    out.crate = put(out.crate, bed.crop);
    out.beds[first.i] = { ...bed, at: first.at, n: bed.n + 1 };
  }
  return out;
}
const toGarden = (r) => ({ id: r.id, owner: r.owner, x: r.x, y: r.y, yaw: r.yaw, beds: r.beds, crate: r.crate, robotAt: r.robot_at == null ? null : Number(r.robot_at), rev: r.rev });
// half of all the coins you put into a home come back when you take it down
export const homeRefund = (level) => Math.floor(RULES.homes.slice(0, level).reduce((sum, h) => sum + h.coins, 0) / 2);
const toBuilding = (r) => ({ ...r, level: r.level ?? 1, doneAt: Date.parse(r.done_at) });

const store = {
  get(k, d = null) { try { const v = localStorage.getItem('together.' + k); return v == null ? d : JSON.parse(v); } catch { return d; } },
  set(k, v) { try { localStorage.setItem('together.' + k, JSON.stringify(v)); } catch { /* storage off: fine */ } },
};
const rid = (n) => Array.from(crypto.getRandomValues(new Uint8Array(n)), b => b.toString(16).padStart(2, '0')).join('');

function withTimeout(p, ms) {
  return Promise.race([p, new Promise((_, rej) => setTimeout(() => rej(new Error('timeout')), ms))]);
}

class Emitter {
  constructor() { this.h = {}; }
  on(e, f) { (this.h[e] ||= []).push(f); return this; }
  emit(e, ...a) { (this.h[e] || []).forEach(f => f(...a)); }
}

// ---------------------------------------------------------------- shared shape
// world: { online, village: {wood}, cut: Map(tree -> cutAt ms), buildings: [{id, owner, kind, level, x, y, yaw, doneAt}] }
export async function loadWorld() {
  const id = store.get('id') || rid(8), secret = store.get('secret') || rid(16);
  store.set('id', id); store.set('secret', secret);
  if (/[?&]demo=homes?\b/.test(location.search)) return new TrialWorld(id, secret, 'trying out homes');
  if (/[?&]demo=garden(test)?\b/.test(location.search)) {
    for (const c of Object.values(RULES.garden.crops)) c.minutes /= 20;       // everything grows 20 times faster
    return new TrialWorld(id, secret, 'trying out gardens');
  }
  if (/[?&]demo=robots(test)?\b/.test(location.search)) return new TrialWorld(id, secret, 'trying out robots');
  try {
    const sb = createClient(SUPABASE_URL, SUPABASE_KEY, { auth: { persistSession: false } });
    const [v, c, b, g] = await withTimeout(Promise.all([
      sb.from('village').select('wood').eq('id', 1).single(),
      sb.from('cut_trees').select('tree,cut_at'),
      sb.from('buildings').select('*'),
      sb.from('gardens').select('*'),
    ]), 4000);
    if (v.error || c.error || b.error) throw v.error || c.error || b.error;
    return new OnlineWorld(sb, id, secret, v.data, c.data, b.data, g.error ? null : g.data);   // no gardens table yet: the island still opens
  } catch (e) {
    return new OfflineWorld(id, secret, String(e.message || e));
  }
}

// ---------------------------------------------------------------- online
class OnlineWorld extends Emitter {
  constructor(sb, id, secret, village, cut, buildings, gardens = null) {
    super();
    Object.assign(this, { sb, id, secret, online: true });
    this.village = { wood: village.wood };
    this.cut = new Map(cut.map(r => [r.tree, Date.parse(r.cut_at)]));
    this.buildings = buildings.map(toBuilding);
    this.gardens = gardens && gardens.map(toGarden);
    this.me = null;
    this.peers = new Map();
  }
  savedName() { return store.get('name'); }
  savedLook() { return store.get('look',1); }
  async accountRequest(action,{name=null,password=null,look=null,x=0,y=0}={},session=this) {
    const {data,error}=await this.sb.rpc('island_account',{
      p_action:action,p_name:name,p_password:password,p_look:look,p_x:x,p_y:y,
      p_id:session.id,p_secret:session.secret
    });
    if(error)throw new Error(error.code==='PGRST202'?'Accounts are not available yet. You can play as a guest.':'Could not reach island accounts. Try again.');
    const messages={
      taken:'That island name is taken. Choose another or log in.',
      credentials:'Check your island name and password.',
      wait:'Too many attempts. Try again in a minute.',
      expired:'This session has ended. Log in again.',
      invalid:'Enter an island name and password.'
    };
    if(data.error)throw Object.assign(new Error(messages[data.error]||'Please try again.'),{code:data.error});
    return data;
  }
  async resumeAccount() {
    let saved;
    try{saved=JSON.parse(sessionStorage.getItem('together.account'))}catch{}
    if(!saved)return null;
    try{
      const data=await this.accountRequest('resume',{},saved);
      this.account=true;this.id=data.id;this.secret=saved.secret;
      return data;
    }catch(error){
      if(error.code==='expired')sessionStorage.removeItem('together.account');
      return {error:error.message};
    }
  }
  async authenticate(action,details) {
    if(action==='logout'){
      await this.accountRequest('logout');
      sessionStorage.removeItem('together.account');
      location.reload();
      return;
    }
    try{sessionStorage.setItem('together.probe','1');sessionStorage.removeItem('together.probe')}
    catch{throw new Error('Enable browser storage to log in.')}
    const data=await this.accountRequest(action,details);
    sessionStorage.setItem('together.account',JSON.stringify({id:data.id,secret:data.token}));
    // A converted guest can no longer be joined with its old local secret.
    if(action==='create'){
      for(const field of ['id','secret','look','name'])store.set(field,field==='look'?1:null);
    }
    if(this.me){
      // Reconnect with the new presence key instead of mutating the old channel.
      location.reload();
      return;
    }
    this.account=true;this.id=data.id;this.secret=data.token;
    return {name:data.name,look:data.look};
  }
  async join(name, look, x, y) {
    if(!this.account){store.set('name', name); store.set('look', look);}
    const { data, error } = await this.sb.rpc('join_island', { p_id: this.id, p_secret: this.secret, p_name: name, p_look: this.account ? look : 1 + (look - 1) % 4, p_x: x, p_y: y });
    if (error) throw new Error(error.message);
    // Guests remain compatible with pre-account databases.
    this.me = { ...data[0], look };
    const t = await this.sb.rpc('my_tools', { p_id: this.id, p_secret: this.secret });
    this.me.tools = t.data || [];
    this.me.robots = (await this.sb.rpc('my_robots', { p_id: this.id, p_secret: this.secret })).data ?? null;     // null: this database has no robots yet
    this.me.basket = this.gardens ? (await this.sb.rpc('my_basket', { p_id: this.id, p_secret: this.secret })).data || {} : {};
    this.me.shed = this.gardens ? (await this.sb.rpc('my_shed', { p_id: this.id, p_secret: this.secret })).data || {} : {};
    this.me.chat = (await this.sb.rpc('chat_since_login', { p_id: this.id, p_secret: this.secret })).data || [];   // empty on a database without the chat history
    this.channel = this.sb.channel('island', { config: { presence: { key: this.id }, broadcast: { self: false } } })
      .on('broadcast', { event: 'pos' }, ({ payload }) => { if (this.peers.has(payload.id)) this.emit('peer', payload); })
      .on('broadcast', { event: 'act' }, ({ payload }) => this.emit('act', payload))
      .on('presence', { event: 'sync' }, () => {
        const here = this.channel.presenceState();
        for (const pid of [...this.peers.keys()]) if (!here[pid]) { this.peers.delete(pid); this.emit('leave', pid); }
        for (const [pid, metas] of Object.entries(here)) {
          if (pid === this.id) continue;
          const m = metas[0];
          if (!this.peers.has(pid)) { this.peers.set(pid, m); this.emit('peer', { id: pid, name: m.name, look: m.look, robots: m.robots, x: m.x, y: m.y, yaw: 0 }); }
        }
        this.emit('count', Object.keys(here).length);
      })
      .on('postgres_changes', { event: '*', schema: 'public', table: 'cut_trees' }, ({ new: r }) => {
        if (r && r.tree != null) { this.cut.set(r.tree, Date.parse(r.cut_at)); this.emit('tree', r.tree); }
      })
      .on('postgres_changes', { event: 'UPDATE', schema: 'public', table: 'village' }, ({ new: r }) => {
        this.village.wood = r.wood; this.emit('village', this.village);
      })
      .on('postgres_changes', { event: 'INSERT', schema: 'public', table: 'buildings' }, ({ new: r }) => {
        if (this.buildings.some(b => b.id === r.id)) return;
        const b = toBuilding(r);
        this.buildings.push(b); this.emit('building', b);
      })
      .on('postgres_changes', { event: 'UPDATE', schema: 'public', table: 'buildings' }, ({ new: r }) => {
        const b = this.buildings.find(o => o.id === r.id);
        if (!b || b.level === r.level) return;
        Object.assign(b, toBuilding(r)); this.emit('upgraded', b);
      })
      .on('postgres_changes', { event: 'DELETE', schema: 'public', table: 'buildings' }, ({ old: r }) => {
        this.buildings = this.buildings.filter(b => b.id !== r.id); this.emit('unbuilt', r.id);
      });
    if (this.gardens) this.channel
      .on('postgres_changes', { event: 'INSERT', schema: 'public', table: 'gardens' }, ({ new: r }) => this.keepGarden(r))
      .on('postgres_changes', { event: 'UPDATE', schema: 'public', table: 'gardens' }, ({ new: r }) => this.keepGarden(r))
      .on('postgres_changes', { event: 'DELETE', schema: 'public', table: 'gardens' }, ({ old: r }) => {
        this.gardens = this.gardens.filter(g => g.id !== r.id); this.emit('ungarden', r.id);
      });
    await new Promise(res => this.channel.subscribe(st => { if (st === 'SUBSCRIBED') res(); }));
    await this.channel.track({ name: this.me.name, look: this.me.look, robots: this.me.robots, x, y });
    return this.me;
  }
  async rename(name, look) {        // change your name or villager; friends see it right away
    if(!this.account){store.set('name', name); store.set('look', look);}
    const { data, error } = await this.sb.rpc('join_island', { p_id: this.id, p_secret: this.secret, p_name: name, p_look: this.account ? look : 1 + (look - 1) % 4, p_x: this.me.x, p_y: this.me.y });
    if (error) throw new Error(error.message);
    Object.assign(this.me, { name: data[0].name, look });
    await this.channel?.track({ name: this.me.name, look: this.me.look, robots: this.me.robots, x: this.me.x, y: this.me.y });
    return this.me;
  }
  retrack(x, y) { this.channel?.track({ name: this.me.name, look: this.me.look, robots: this.me.robots, x, y }); }   // keep presence up to date for late joiners
  sendPos(p) {            // a few times a second while moving
    this.channel?.send({ type: 'broadcast', event: 'pos', payload: { id: this.id, name: this.me.name, look: this.me.look, robots: this.me.robots, ...p } });
  }
  saveChat(text) { this.sb.rpc('save_chat', { p_id: this.id, p_secret: this.secret, p_text: text }).then(() => {}); }   // for the history
  sendAct(act, extra = {}) { this.channel?.send({ type: 'broadcast', event: 'act', payload: { id: this.id, act, ...extra } }); }
  savePos(x,y) {
    this.sb.rpc('save_position',{p_id:this.id,p_secret:this.secret,p_x:x,p_y:y}).then(()=>{});
    if(this.account && Date.now()>(this.nextSessionCheck||0)){
      this.nextSessionCheck=Date.now()+30000;
      this.accountRequest('resume').catch(error=>{
        if(error.code==='expired')location.reload();
      });
    }
  }
  async chop(tree) {
    const { data, error } = await this.sb.rpc('chop_tree', { p_id: this.id, p_secret: this.secret, p_tree: tree });
    if (!error && data) { this.me.carrying = 'wood'; this.cut.set(tree, Date.now()); }
    return !error && data;
  }
  async deliver() {
    const { data, error } = await this.sb.rpc('deliver', { p_id: this.id, p_secret: this.secret });
    if (error || data == null) return null;
    this.me.coins = data; this.me.carrying = null;
    return data;
  }
  async removeBuilding(bid) {
    const { data, error } = await this.sb.rpc('remove_building', { p_id: this.id, p_secret: this.secret, p_building: bid });
    if (error || data == null) return null;
    this.me.coins = data; this.buildings = this.buildings.filter(b => b.id !== bid);
    return data;
  }
  async buyTool(tool) {
    const { data, error } = await this.sb.rpc('buy_tool', { p_id: this.id, p_secret: this.secret, p_tool: tool });
    if (error || data == null) return null;
    this.me.coins = data; this.me.tools = [...(this.me.tools || []), tool];
    return data;
  }
  async buyBuddy(robot) {           // a robot that follows you
    const { data, error } = await this.sb.rpc('buy_robot', { p_id: this.id, p_secret: this.secret, p_robot: robot });
    if (error) throw new Error(error.message);
    this.me.coins = data; this.me.robots = [...(this.me.robots || []), robot];
    this.retrack(this.me.x, this.me.y);
  }
  async drink() {
    const { data, error } = await this.sb.rpc('buy_drink', { p_id: this.id, p_secret: this.secret });
    if (error || data == null) return null;
    this.me.coins = data;
    return data;
  }
  async build(kind, x, y, yaw) {
    const { data, error } = await this.sb.rpc('build', { p_id: this.id, p_secret: this.secret, p_kind: kind, p_x: x, p_y: y, p_yaw: yaw });
    if (error) throw new Error(error.message);
    this.me.coins -= RULES.homes[0].coins;
    const b = toBuilding(data);
    if (!this.buildings.some(o => o.id === b.id)) this.buildings.push(b);
    return b;
  }
  async upgradeHome(bid) {
    const { data, error } = await this.sb.rpc('upgrade_home', { p_id: this.id, p_secret: this.secret, p_building: bid });
    if (error) throw new Error(error.message);
    const b = this.buildings.find(o => o.id === bid);
    this.me.coins -= RULES.homes[data.level - 1].coins;
    return Object.assign(b, toBuilding(data));
  }
  // ---- gardens
  keepGarden(r) {                    // the newest state wins, whether it came as an answer or as news
    const g = toGarden(r), old = this.gardens.find(o => o.id === g.id);
    if (old && old.rev >= g.rev) return old;
    this.gardens = [...this.gardens.filter(o => o !== old), g];
    this.emit('garden', g);
    return g;
  }
  async gardenCall(name, args = {}) {
    if (!this.gardens) throw new Error('Gardens open soon');
    const { data, error } = await this.sb.rpc(name, { p_id: this.id, p_secret: this.secret, ...args });
    if (error) throw new Error(error.message);
    return data;
  }
  async refreshBasket() { this.me.basket = await this.gardenCall('my_basket') || {}; }
  // buy n seeds of a crop, or 'plot'
  async buySeeds(item, n = 1) {
    this.me.shed = await this.gardenCall('buy_seeds', { p_item: item, p_n: n });
    this.me.coins -= n * (item === 'plot' ? RULES.garden.coins : RULES.garden.crops[item].seed);
  }
  async makeGarden(x, y, yaw) {
    const r = await this.gardenCall('garden_make', { p_x: x, p_y: y, p_yaw: yaw });
    this.me.shed = take(this.me.shed, 'plot');
    return this.keepGarden(r);
  }
  async plant(beds, crop) {
    const r = await this.gardenCall('garden_plant', { p_beds: beds, p_crop: crop });
    this.me.shed = take(this.me.shed, crop, beds.length);
    return this.keepGarden(r);
  }
  async pick(bed, crop) {
    const r = await this.gardenCall('garden_pick', { p_bed: bed });
    this.me.basket = put(this.me.basket, crop);
    return this.keepGarden(r);
  }
  async clearBed(bed) { return this.keepGarden(await this.gardenCall('garden_clear', { p_bed: bed })); }
  async emptyCrate() {
    const r = await this.gardenCall('garden_empty');
    await this.refreshBasket();
    return this.keepGarden(r);
  }
  async buyRobot() {
    const r = await this.gardenCall('garden_robot');
    this.me.coins -= RULES.garden.robot.price;
    return this.keepGarden(r);
  }
  async sellHarvest() {
    const coins = await this.gardenCall('sell_harvest');
    if (coins == null) return null;
    this.me.coins = coins; this.me.basket = {};
    return coins;
  }
  async removeGarden() {
    const id = this.gardens.find(g => g.owner === this.id)?.id;
    this.me.coins = await this.gardenCall('garden_remove');
    this.gardens = this.gardens.filter(g => g.id !== id);
    await this.refreshBasket();
    return this.me.coins;
  }
}

// ---------------------------------------------------------------- offline (solo, saved in this browser)
class OfflineWorld extends Emitter {
  constructor(id, secret, why) {
    super();
    Object.assign(this, { id, secret, online: false, why });
    const s = store.get('solo', {});
    this.village = { wood: s.wood ?? 0 };
    this.cut = new Map(s.cut || []);
    this.buildings = s.buildings || [];
    this.gardens = s.gardens || [];
    this.me = null;
    this.peers = new Map();
  }
  savedName() { return store.get('name'); }
  savedLook() { return store.get('look',1); }
  persist() {
    store.set('solo', { wood: this.village.wood, cut: [...this.cut], buildings: this.buildings, gardens: this.gardens, me: this.me });
  }
  async join(name, look, x, y) {
    store.set('name', name); store.set('look', look);
    const old = store.get('solo', {}).me;
    this.me = { id: this.id, name, look, x: old?.x ?? x, y: old?.y ?? y, coins: old?.coins ?? RULES.startCoins, carrying: old?.carrying ?? null, tools: old?.tools ?? [], robots: old?.robots ?? [], basket: old?.basket ?? {}, shed: old?.shed ?? {} };
    if (!old) { this.me.x = x; this.me.y = y; }
    this.persist();
    this.emit('count', 1);
    return this.me;
  }
  async rename(name, look) {
    store.set('name', name); store.set('look', look);
    Object.assign(this.me, { name, look });
    this.persist();
    return this.me;
  }
  sendPos() {}
  retrack() {}
  sendAct() {}
  saveChat() {}
  savePos(x, y) { if (this.me) { this.me.x = x; this.me.y = y; this.persist(); } }
  async chop(tree) {
    const at = this.cut.get(tree);
    if (this.me.carrying || (at && Date.now() - at < RULES.regrowMs)) return false;
    this.cut.set(tree, Date.now()); this.me.carrying = 'wood'; this.persist();
    return true;
  }
  async deliver() {
    if (this.me.carrying !== 'wood') return null;
    const logs = logsOf(this.me);
    this.me.carrying = null; this.me.coins += RULES.pay * logs; this.village.wood += logs; this.persist();
    this.emit('village', this.village);
    return this.me.coins;
  }
  async removeBuilding(bid) {
    const b = this.buildings.find(o => o.id === bid);
    if (!b) return null;
    this.buildings = this.buildings.filter(o => o !== b); this.me.coins += homeRefund(b.level); this.persist();
    return this.me.coins;
  }
  async buyTool(tool) {
    const t = RULES.tools[tool];
    if (!t || this.me.coins < t.price || this.me.tools.includes(tool)) return null;
    this.me.coins -= t.price; this.me.tools = [...this.me.tools, tool]; this.persist();
    return this.me.coins;
  }
  async buyBuddy(robot) {
    if (this.me.robots.includes(robot)) throw new Error('This robot already lives with you');
    this.pay({ coins: RULES.robots[robot].price, wood: 0 });
    this.me.robots = [...this.me.robots, robot]; this.persist();
  }
  async drink() {
    if (this.me.coins < RULES.drink) return null;
    this.me.coins -= RULES.drink; this.persist();
    return this.me.coins;
  }
  async build(kind, x, y, yaw) {
    if (this.buildings.some(b => b.kind === 'home')) throw new Error('You already have a home');
    this.pay(RULES.homes[0]);
    const b = { id: rid(8), owner: this.id, kind, level: 1, x, y, yaw, doneAt: Date.now() + RULES.buildMs };
    this.buildings.push(b); this.persist();
    this.emit('village', this.village);
    return b;
  }
  pay({ coins, wood }) {
    if (this.village.wood < wood) throw new Error(`The wood workshop needs ${wood} wood`);
    if (this.me.coins < coins) throw new Error(`You need ${coins} coins`);
    this.me.coins -= coins; this.village.wood -= wood;
  }
  async upgradeHome(bid) {
    const b = this.buildings.find(o => o.id === bid);
    if (!b || b.level >= RULES.homes.length) throw new Error('This home is already the finest');
    if (b.doneAt > Date.now()) throw new Error('The builders are still busy');
    this.pay(RULES.homes[b.level]);
    b.level += 1; b.doneAt = Date.now() + RULES.buildMs; this.persist();
    this.emit('village', this.village);
    return b;
  }
  // ---- gardens: the same rules as the database functions
  myGarden() {
    const g = this.gardens.find(o => o.owner === this.id);
    if (!g) throw new Error('You have no garden yet');
    return tend(g);
  }
  saveGarden(g) {
    g = { ...g, rev: g.rev + 1 };
    this.gardens = [...this.gardens.filter(o => o.id !== g.id), g];
    this.persist(); this.emit('garden', g);
    return g;
  }
  async buySeeds(item, n = 1) {
    const plot = item === 'plot';
    if (plot && (this.me.shed.plot || this.gardens.some(g => g.owner === this.id))) throw new Error('One garden is enough for one gardener');
    this.pay({ coins: n * (plot ? RULES.garden.coins : RULES.garden.crops[item].seed), wood: 0 });
    this.me.shed = put(this.me.shed, item, n); this.persist();
  }
  async makeGarden(x, y, yaw) {
    if (this.gardens.some(g => g.owner === this.id)) throw new Error('You already have a garden');
    if (!this.me.shed.plot) throw new Error('Buy a garden plot at the greenhouse first');
    this.pay({ coins: 0, wood: RULES.garden.wood }); this.emit('village', this.village);
    this.me.shed = take(this.me.shed, 'plot');
    return this.saveGarden({ id: rid(8), owner: this.id, x, y, yaw, beds: Array(9).fill(null), crate: {}, robotAt: null, rev: 0 });
  }
  async plant(beds, crop) {
    const g = this.myGarden(), c = RULES.garden.crops[crop];
    if (beds.some(i => (i >= VEG_BEDS) !== !!c.fruit)) throw new Error('That does not grow in this bed');
    if (beds.some(i => g.beds[i])) throw new Error('Something grows here already');
    if ((this.me.shed[crop] || 0) < beds.length) throw new Error('You have no seeds left. The greenhouse sells them.');
    this.me.shed = take(this.me.shed, crop, beds.length);
    return this.saveGarden({ ...g, beds: g.beds.map((b, i) => (beds.includes(i) ? { crop, at: Date.now(), n: 0 } : b)) });
  }
  async pick(i) {
    const g = this.myGarden(), bed = g.beds[i];
    if (!bed) throw new Error('Nothing grows here');
    if (ripeAt(bed) > Date.now()) throw new Error('Not ripe yet');
    this.me.basket = put(this.me.basket, bed.crop);
    const next = RULES.garden.crops[bed.crop].fruit ? { ...bed, at: Date.now(), n: bed.n + 1 } : null;
    return this.saveGarden({ ...g, beds: g.beds.map((b, k) => (k === i ? next : b)) });
  }
  async clearBed(i) { const g = this.myGarden(); return this.saveGarden({ ...g, beds: g.beds.map((b, k) => (k === i ? null : b)) }); }
  async emptyCrate() {
    const g = this.myGarden();
    for (const [crop, n] of Object.entries(g.crate)) this.me.basket = put(this.me.basket, crop, n);
    return this.saveGarden({ ...g, crate: {}, robotAt: g.robotAt && Date.now() });
  }
  async buyRobot() {
    const g = this.myGarden();
    if (g.robotAt) throw new Error('You already have a robot');
    this.pay({ coins: RULES.garden.robot.price, wood: 0 });
    return this.saveGarden({ ...g, robotAt: Date.now() });
  }
  async sellHarvest() {
    const worth = worthOf(this.me.basket);
    if (!worth) return null;
    this.me.coins += worth; this.me.basket = {}; this.persist();
    return this.me.coins;
  }
  async removeGarden() {
    const g = await this.emptyCrate();
    this.gardens = this.gardens.filter(o => o.id !== g.id); this.me.coins += gardenRefund(g); this.persist();
    return this.me.coins;
  }
}

// ?demo=home, ?demo=homes, ?demo=garden and ?demo=robots: try things out with full pockets. Nothing is saved, your own game stays as it is.
class TrialWorld extends OfflineWorld {
  constructor(...a) { super(...a); this.village = { wood: 200 }; this.cut = new Map(); this.buildings = []; this.gardens = []; }
  async join(name, look, x, y) {
    this.me = { id: this.id, name, look, x, y, coins: 1000, carrying: null, tools: ['hammer'], robots: [], basket: {}, shed: {} };
    this.emit('count', 1);
    return this.me;
  }
  persist() {}
}

// The island published from Island Studio (table island_edits, slot 'live'), or null: none yet, offline, or ?classic.
export async function loadLiveIsland() {
  if (/[?&]classic\b/.test(location.search)) return null;
  const ctl = new AbortController(), timer = setTimeout(() => ctl.abort(), 5000);
  try {
    const r = await fetch(`${SUPABASE_URL}/rest/v1/island_edits?slot=eq.live&select=state`, { headers: { apikey: SUPABASE_KEY }, signal: ctl.signal });
    if (!r.ok) return null;
    const rows = await r.json();
    return rows[0]?.state ?? null;
  } catch { return null; } finally { clearTimeout(timer); }
}
