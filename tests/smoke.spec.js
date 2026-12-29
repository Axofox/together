// Smoke tests: open the game in each test mode (?demo=...) and check the line it logs.
// Supabase is blocked, so the game runs in solo mode and writes nothing to the real database.
// Each test loads the whole island. Without a GPU drawing it takes far longer than playing it, so the tests
// hold the picture still (window.__still, only set here) and draw it once at the end: a broken shader still shows.
const { test, expect } = require('@playwright/test');

const holdStill = (page) => page.addInitScript(() => { window.__still = true; });
const drawOnce = (page) => page.evaluate(() => new Promise((done) => {
  window.__still = false;
  requestAnimationFrame(() => requestAnimationFrame(() => { window.__still = true; done(); }));   // the game's own loop runs in between
}));

// Opens the game in a test mode and waits for the line that starts with `prefix`.
async function openGame(page, mode, prefix, live = null) {
  const errors = [];
  page.on('pageerror', (e) => errors.push('page error: ' + e.message));
  page.on('console', (c) => {
    // "Failed to load resource" is the blocked Supabase call (expected in solo mode)
    if (c.type() === 'error' && !/Failed to load resource/.test(c.text())) errors.push('console error: ' + c.text());
  });
  // live: a published Island Studio island to serve instead of the real one (all other Supabase calls stay blocked)
  await page.route(/supabase\.co/, (r) => (live && /island_edits/.test(r.request().url())
    ? r.fulfill({ json: [{ state: live }] }) : r.abort()));
  await holdStill(page);
  await page.setViewportSize({ width: 360, height: 240 });   // small canvas: much faster without a GPU
  const line = page.waitForEvent('console', { predicate: (c) => c.text().startsWith(prefix), timeout: 0 });
  await page.goto('/index.html?demo' + (mode ? '=' + mode : ''));
  // no line will come after an error in the page: say what went wrong and how far it got, instead of waiting for the time limit
  let stuck;
  const trouble = new Promise((_, no) => {
    const tell = async (why) => no(new Error(`no "${prefix}" line: ${why}\nso far: ${await page.evaluate(() => JSON.stringify(window.__log ?? null)).catch(() => '?')}`));
    page.on('pageerror', (e) => tell(e.stack || e.message));
    stuck = setTimeout(() => tell('nothing after 170 seconds. ' + errors.join(' | ')), 170_000);
  });
  const text = (await Promise.race([line, trouble]).finally(() => { clearTimeout(stuck); trouble.catch(() => {}); })).text();
  await drawOnce(page);
  test.info().annotations.push({ type: 'log', description: text.slice(0, 2000) });
  return { text, errors };
}

test('walking, HUD and chat: you walk on load, nothing covers anything else in any menu style, a message fades by itself', async ({ page }) => {
  test.setTimeout(300_000);
  let version = 'one';
  await page.route('**/version.json', (r) => r.fulfill({ json: { version } }));
  const { text, errors } = await openGame(page, '', 'DEMO');
  await test.step('walking: the villager walks a few metres on load', async () => {
    expect(parseFloat(text.match(/walked ([\d.]+) m/)[1]), text).toBeGreaterThan(5);
  });
  await test.step('HUD: nothing covers anything else in any menu style, the bag opens next to its button', async () => {
    for (const [width, height] of [[390, 844], [667, 375], [1280, 800]]) {
      await page.setViewportSize({ width, height });
      const clashes = await page.evaluate(async () => {
        const $ = (id) => document.getElementById(id), found = [];
        const parts = '#hudBar, #shortcuts, #hudMenu, #hudWheel, .dock .chat, .sayform, #nearAction, .sheet, .buildbar, .toast, .modebar, .actbtn, .big, .zoom button, #chatShow, .netlify';
        $('chat').innerHTML = '<div><b>Mia: </b>Meet at the wood workshop?</div>';
        const before = document.body.dataset.layout;
        const netlify = document.createElement('iframe');      // the size and place of Netlify's own button on the live site
        netlify.className = 'netlify';
        netlify.style = 'position:fixed;right:0;bottom:0;width:201px;height:64px;border:0';
        document.body.append(netlify);
        for (const layout of ['rail', 'compass', 'tabs', 'belt', 'quiet', 'classic']) {
          document.body.dataset.layout = layout;
          for (const state of ['bag', 'watching', 'chat', 'building']) {
            if ((state === 'chat') !== (document.body.dataset.chat === 'open')) $(state === 'chat' ? 'chatShow' : 'chatHide').click();
            $('chat').classList.toggle('fresh', state === 'watching');   // a new message, not faded yet
            $('buildbar').hidden = state !== 'building';
            $('buildBtn').hidden = state === 'building';
            $('watchBar').hidden = state !== 'watching';
            $('stillHere').hidden = state !== 'bag' && state !== 'watching';
            $('watchBar').textContent = 'Watching Mia · tap to come back';
            if ((state === 'bag') === $('bagSheet').hidden) $('bagBtn').click();
            $('toast').textContent = 'Mia gave you 3 flowers!';
            $('toast').classList.add('on');
            await new Promise((r) => setTimeout(r, 60));
            document.querySelectorAll('.sheet, #shortcuts, .buildbar, .toast, .chat').forEach((e) => e.getAnimations().forEach((m) => m.finish()));   // skip the fades
            const shown = [...document.querySelectorAll(parts)].map((e) => [e, e.getBoundingClientRect()]).filter(([e, r]) => r.width && getComputedStyle(e).visibility !== 'hidden');
            shown.forEach(([a, p], i) => shown.slice(i + 1).forEach(([b, q]) => {
              if (a.contains(b) || b.contains(a)) return;
              const w = Math.min(p.right, q.right) - Math.max(p.left, q.left), h = Math.min(p.bottom, q.bottom) - Math.max(p.top, q.top);
              if (w > 2 && h > 2) found.push(`${innerWidth} ${layout} ${state}: ${a.id || a.className} covers ${b.id || b.className}`);
            }));
            if (state === 'bag' && layout === 'rail' && innerWidth > 1000) {
              const bag = $('bagSheet').getBoundingClientRect(), button = document.querySelector('#shortcuts [data-action=bagBtn]').getBoundingClientRect();
              if (bag.left > button.left || bag.right < button.right) found.push('the bag is not at its button');
            }
          }
        }
        netlify.remove();
        document.body.dataset.layout = before;                 // tidy up for the chat step
        $('buildbar').hidden = true; $('buildBtn').hidden = false; $('chat').innerHTML = ''; $('toast').classList.remove('on'); $('stillHere').hidden = true;
        return found;
      });
      expect(clashes).toEqual([]);
    }
    await page.setViewportSize({ width: 360, height: 240 });
  });
  // last, because its tap on the island may send the villager into a shop, and that opens a sheet
  await test.step('chat: a message fades by itself, the history stays one tap away', async () => {
    const chat = page.locator('#chat');
    await expect(chat).toBeHidden();
    await page.evaluate(() => {
      document.getElementById('sayIn').value = 'Anybody there?';
      document.getElementById('sayForm').requestSubmit();
    });
    await expect(chat).toBeVisible();
    await expect(chat).toBeHidden({ timeout: 20000 });
    await page.evaluate(() => document.getElementById('chatShow').click());
    await expect(chat).toContainText('Anybody there?');
    await expect(page.locator('#sayIn')).toBeVisible();
    // a new version goes live: one line in the chat with a button, once, and not a word before
    const news = page.locator('#chat .news'), look = () => page.evaluate(() => document.dispatchEvent(new Event('visibilitychange')));
    await look();
    await page.waitForTimeout(300);
    await expect(news).toHaveCount(0);
    version = 'two';
    await look();
    await expect(news).toContainText('Please reload');
    await expect(news.getByRole('button', { name: 'Reload now' })).toBeVisible();
    await look();
    await page.waitForTimeout(300);
    await expect(news).toHaveCount(1);
    // a long press must not select the whole screen like a text (Tina's phone, 2026-12-23), only chat messages and fields
    expect(await page.evaluate(() => ['#hudBar', '#counts', '#shopSheet', '#nameIn', '#sayIn', '#chat'].map(s => getComputedStyle(document.querySelector(s)).userSelect)))
      .toEqual(['none', 'none', 'none', 'text', 'text', 'text']);
    // a phone keyboard: the page gets lower and the phone leaves it scrolled (Tina's iPhone, 2026-12-22). The island must fill what is left.
    const pictureHeight = () => page.evaluate(() => document.querySelector('body > canvas').getBoundingClientRect().height);
    await page.setViewportSize({ width: 390, height: 700 });
    await expect.poll(pictureHeight).toBe(700);        // the game has seen the full height
    await page.evaluate(() => { document.documentElement.style.cssText = 'height:2000px;overflow:visible'; document.getElementById('sayIn').focus(); });
    await page.setViewportSize({ width: 390, height: 368 });
    await page.evaluate(() => scrollTo(0, 279));
    await expect(page.locator('body')).toHaveClass(/typing/);
    await page.waitForTimeout(500);
    const typed = await page.evaluate(() => {
      const box = (e) => { const r = document.querySelector(e).getBoundingClientRect(); return [Math.round(r.top), Math.round(r.bottom)]; };
      return { picture: box('body > canvas'), chat: box('#chat'), form: box('#sayForm'), onTop: !!document.elementFromPoint(195, (box('#sayForm')[0] + box('#sayForm')[1]) / 2).closest('#sayForm') };
    });
    expect(typed.picture, 'the picture keeps its size, so nothing jumps').toEqual([0, 700]);
    expect(typed.chat[0], 'the chat leaves room for the island').toBeGreaterThan(150);
    const you = () => page.evaluate(() => window.__screen());
    await expect.poll(you, 'your villager slides into the free part').toBeLessThan(typed.chat[0]);
    expect(await you(), 'your villager stays on the screen').toBeGreaterThan(20);
    expect(typed.form[1], 'the message field is above the keyboard').toBeLessThan(369);
    expect(typed.onTop, 'nothing lies on the message field').toBe(true);
    // sending: the keyboard stays, nothing moves, the field is empty and your message carries a tick
    await page.evaluate(() => { window.__blurs = 0; document.getElementById('sayIn').addEventListener('blur', () => window.__blurs++); });
    for (const text of ['One', 'Two', 'Three']) {
      await page.locator('#sayIn').fill(text);
      await page.locator('#sayForm [type=submit]').click();
      await expect(page.locator('#chat .mine.sent').last()).toContainText(text);
    }
    await expect(page.locator('#sayIn')).toHaveValue('');
    expect(await page.evaluate(() => window.__blurs), 'Send does not close the keyboard').toBe(0);
    expect(await page.evaluate(() => Math.round(document.getElementById('chat').getBoundingClientRect().top)), 'the chat does not grow').toBe(typed.chat[0]);
    await page.evaluate(() => { document.documentElement.style.cssText = ''; document.getElementById('sayIn').blur(); });
    await page.setViewportSize({ width: 390, height: 700 });
    await expect.poll(pictureHeight).toBe(700);
    await page.mouse.click(195, 250);   // a tap on the island closes it
    await expect(chat).toBeHidden();
  });
  expect(errors).toEqual([]);
});

test('loading: the picture and video show first, then makes room for the question who you are', async ({ page }) => {
  await page.route(/supabase\.co/, (r) => r.abort());
  await page.setViewportSize({ width: 240, height: 360 });
  let go;
  const held = new Promise((r) => { go = r; });
  await page.route(/\/main\.js/, async (r) => { await held; await r.continue(); });   // the picture must not wait for the game
  await page.goto('/index.html', { waitUntil: 'commit' });
  const img = page.locator('#loading img');
  await expect.poll(() => img.evaluate((i) => i.naturalWidth)).toBeGreaterThan(0);
  expect(await img.evaluate((i) => i.currentSrc), 'upright screens get the tall picture').toMatch(/tall\.webp$/);
  expect(await page.evaluate(() => !!document.elementFromPoint(120, 20).closest('#loading')), 'it covers the buttons').toBe(true);
  expect(await page.locator('#loading video').evaluate((v) => v.src), 'and the video fits the screen too').toMatch(/tall\.mp4$/);
  go();
  await expect(page.locator('#join')).toBeVisible({ timeout: 150_000 });
  await expect(page.locator('#loading')).toHaveCount(0);
});

test('loading: you can play while the far places are still on their way, then they stand', async ({ page }) => {
  const errors = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await page.route(/supabase\.co/, (r) => (/island_edits/.test(r.request().url()) ? r.fulfill({ json: [{ state: require('./fixtures-live-island.json') }] }) : r.abort()));
  await holdStill(page);
  await page.setViewportSize({ width: 360, height: 240 });
  await page.addInitScript(() => {                          // a player who has been here before, not a test mode
    localStorage.setItem('together.name', JSON.stringify('Tester'));
    new MutationObserver((_, o) => {
      if (!document.getElementById('loading')?.classList.contains('done')) return;
      window.__early = !window.__islandReady; window.__playable = performance.now(); o.disconnect();
    }).observe(document, { subtree: true, childList: true, attributes: true });
  });
  await page.goto('/index.html');
  await page.waitForFunction(() => window.__islandReady, null, { timeout: 170_000, polling: 250 });
  const seen = await page.evaluate(() => {
    const far = performance.getEntriesByType('resource').filter((r) => /\/(fishhut|farm|cowfarm|pigfarm|goatfarm|quarry)\.glb$/.test(r.name));
    return { early: window.__early, arrived: far.filter((r) => r.responseEnd < window.__playable).length, all: far.length };
  });
  expect(seen, 'you play before the far places have arrived, and they come').toEqual({ early: true, arrived: 0, all: 6 });
  expect(errors).toEqual([]);
});

test('slow connection: the published island is waited for, not swapped for the old one', async ({ page }) => {
  await page.route(/supabase\.co/, async (r) => {
    if (!/island_edits/.test(r.request().url())) return r.abort();
    await new Promise((done) => setTimeout(done, 7000));
    return r.fulfill({ json: [{ state: require('./fixtures-live-island.json') }] });
  });
  await holdStill(page);
  await page.setViewportSize({ width: 360, height: 240 });
  await page.addInitScript(() => localStorage.setItem('together.name', JSON.stringify('Tester')));
  await page.goto('/index.html');
  await page.waitForFunction(() => window.__islandReady, null, { timeout: 170_000, polling: 250 });
  expect(await page.evaluate(() => performance.getEntriesByType('resource').some((r) => /quarry\.glb$/.test(r.name))), 'the quarry only stands on the published island').toBe(true);
});

test('names: a taken name is refused in the form, also when someone else was faster', async ({ page }) => {
  const joined = [];
  await page.route(/supabase\.co/, (r) => {                // a made-up database: Axo is taken, Moss is snatched away at the last moment
    const url = r.request().url(), body = r.request().postDataJSON?.() ?? {};
    const answer = (json, status = 200) => r.fulfill({ json, status, headers: { 'access-control-allow-origin': '*', 'access-control-allow-headers': '*' } });
    if (r.request().method() === 'OPTIONS') return answer({});
    if (/rpc\/name_free/.test(url)) return answer(body.p_name !== 'Axo');
    if (/rpc\/join_island/.test(url)) {
      joined.push(body.p_name);
      return body.p_name === 'Moss' ? answer({ code: '23505', message: 'That name is taken. Choose another one.' }, 409)
        : answer([{ id: body.p_id, name: body.p_name, look: 1, x: 0, y: 0, coins: 20, carrying: null }]);
    }
    if (/rpc\//.test(url)) return answer(null);
    if (/village/.test(url)) return answer({ wood: 5 });
    return answer([]);
  });
  await holdStill(page);
  await page.setViewportSize({ width: 360, height: 640 });
  await page.goto('/index.html');
  const name = page.locator('#nameIn'), error = page.locator('#nameErr'), go = page.locator('#joinGo');
  await expect(name).toBeVisible({ timeout: 150_000 });
  await name.fill('Axo'); await go.click();
  await expect(error).toContainText('That name is taken');
  expect(joined).toEqual([]);
  await name.fill('Moss'); await expect(error).toBeEmpty(); await go.click();
  await expect(error).toContainText('That name is taken', { timeout: 30_000 });
  await expect(name).toHaveValue('Moss');
  await expect(error, 'on a phone too').toBeInViewport();
  await page.screenshot({ path: test.info().outputPath('taken.png') });
  await name.fill('Fern'); await go.click();
  await expect.poll(() => joined, { timeout: 30_000 }).toEqual(['Moss', 'Fern']);
  await expect(page.locator('#join')).toBeHidden();

  // changing your name later goes through the same check; your own name is no problem
  await page.evaluate(async () => {
    const { profileForm } = await import('./islanders.js');
    window.changed = null;
    profileForm({ online: true, first: false, name: 'Fern', look: 1, taken: async (n) => n === 'Axo' }).then((v) => { window.changed = v; });
  });
  await expect(error).toBeEmpty();
  await name.fill('Axo'); await go.click();
  await expect(error).toContainText('That name is taken');
  expect(await page.evaluate(() => window.changed)).toBeNull();
  await name.fill('Ivy'); await go.click();
  await expect.poll(() => page.evaluate(() => window.changed?.name)).toBe('Ivy');
});

test.skip('inside: the villager walks through the door into the tavern', async ({ page }) => {
  const { text, errors } = await openGame(page, 'inside', 'DEMO');
  // position in the tavern's own coordinates; the target was (0.5, 1.0)
  const [x, y] = JSON.parse(text.match(/DEMO inside (\[[^\]]+\])/)[1]);
  expect(Math.hypot(x - 0.5, y - 1.0), text).toBeLessThan(1.0);
  expect(text, 'arrived, so the walk target is cleared').toContain('target cleared');
  expect(errors).toEqual([]);
});

test('beach: you walk down to the waterline, never into the sea', async ({ page }) => {
  const { text, errors } = await openGame(page, 'sea', 'DEMO');
  const ground = parseFloat(text.match(/ground (-?[\d.]+)/)[1]);
  expect(parseFloat(text.match(/walked ([\d.]+) m/)[1]), text).toBeGreaterThan(10);
  expect(ground, 'stops on the sand, above the water (SEA_WALK -0.12)').toBeGreaterThanOrEqual(-0.12);
  expect(ground, 'reached the beach flat by the water').toBeLessThan(0.5);
  expect(errors).toEqual([]);
});

test('friends: a tap on a friend, beside them, among flowers or while they walk hands over the bouquet; three show up at once', async ({ page }) => {
  const { text, errors } = await openGame(page, 'give', 'GIVE');
  const g = JSON.parse(text.slice('GIVE '.length));
  for (const how of ['onFriend', 'besideFriend', 'inFlowers', 'walkingAway']) {
    expect(g[how].given, how + ': ' + text).toMatchObject({ to: 'g1', n: 3 });
    expect(g[how].left, how + ': hands are empty after giving').toBe(0);
    expect(g[how].apart, how + ': you stand in front of your friend').toBeLessThan(2);
  }
  expect(g.friends, 'three simulated friends show up').toBe(3);
  expect(g.still, '20 seconds standing still: a sign of life now and then').toBeLessThanOrEqual(3);
  expect(g.newcomer, 'somebody new hears at once where you are').toBeGreaterThan(0);
  for (const [how, w] of Object.entries(g.walks)) {
    expect(w.walked, how + ': you really walked').toBeGreaterThan(how === 'curve' ? 0.5 : 5);
    expect(w.sent, how + ': friends hear of it').toBeGreaterThan(0);
    expect(w.sent, how + ': few messages, not one for every step (only running in circles needs many)').toBeLessThanOrEqual(how === 'curve' ? 13 : 4);
    expect(w.far, how + ': on a friend\'s screen you walk where you really are').toBeLessThan(1.6);
    expect(w.end, how + ': and stop where you stop').toBeLessThan(0.4);
  }
  expect(errors).toEqual([]);
});

// Skipped (2026-12-20): the village meshes are switched off (VILLAGE in site/main.js) while the
// island comes from Blender. Turn these back on when the new buildings and spots are placed.

// ---------------------------------------------------------------- fragile spots (each was broken once)

test('flowers: patches grow on the grass, you pick a bouquet, none stand inside a shop', async ({ page }) => {
  const { text, errors } = await openGame(page, 'flowers', 'FLOWERS');
  const f = JSON.parse(text.slice('FLOWERS '.length));
  expect(f.bouquet, 'three flowers picked').toBe(3);
  expect(f.tap, 'a tap a little beside a bloom still finds a flower').toBeTruthy();
  expect(f.patches).toBeGreaterThan(20);
  expect(f.kinds, 'six flowers and the grass between them').toBe(7);
  expect(f.floating, 'clumps above the ground').toBe(0);
  expect(f.inTheWay, 'clumps inside a shop').toBe(0);
  expect(errors).toEqual([]);
});

test.skip('bridge: you walk over the deck, not through the water', async ({ page }) => {
  const { text, errors } = await openGame(page, 'bridge', 'BRIDGE');
  expect(text).toMatch(/^BRIDGE crossed true /);
  // samples are [height above terrain, distance from the bridge centre]; near the middle you must be up on the deck
  const samples = JSON.parse(text.slice(text.indexOf('[')));
  const middle = samples.filter(([, d]) => d < 4);
  expect(middle.length).toBeGreaterThan(3);
  for (const [h, d] of middle) expect(h, `height at ${d} m from the centre`).toBeGreaterThan(0.3);
  expect(errors).toEqual([]);
});

test.skip('long walk: a path to the hidden cave exists', async ({ page }) => {
  const { text, errors } = await openGame(page, 'cave', 'CAVE');
  expect(text, 'path search finds a way').not.toContain('path NONE');
  expect(text).toMatch(/blocked false$/);
  expect(errors).toEqual([]);
});

test.skip('ground: buildings, props and trees stand on the ground, nothing floats', async ({ page }) => {
  const { text, errors } = await openGame(page, 'ground', 'GROUND');
  const rows = JSON.parse(text.slice('GROUND '.length));
  const outdoors = rows.filter((r) => 'contact' in r && !/\(inside\)/.test(r.name));
  expect(outdoors.length).toBeGreaterThan(5);
  for (const r of outdoors) expect(r.contact, `${r.name}: lowest point above the ground (m)`).toBeLessThanOrEqual(0.05);
  const trees = rows.find((r) => 'floating' in r);
  expect(trees.floating, `floating instanced objects (trees, rocks, stones) in ${trees.name}, worst ${trees.maxFloat} m`).toBe(0);
  expect(errors).toEqual([]);
});

test('studio island: the published island is drawn, its land edits are walkable ground', async ({ page }) => {
  const live = structuredClone(require('./fixtures-live-island.json'));
  live.objects.find(o => o.id === 't1').tree = 7; live.objects.find(o => o.id === 't2').tree = 3;                 // as Publish writes them
  const studio = page.waitForEvent('console', { predicate: (c) => c.text().startsWith('STUDIO '), timeout: 0 });
  const { text, errors } = await openGame(page, 'studio', 'STUDIOTEST', live);
  const s = JSON.parse((await studio).text().slice('STUDIO '.length));
  expect(s.trees, 'trees come from the Studio').toBe(2);
  expect(s.numbers, 'a tree keeps the number Publish gave it, wherever it stands in the list').toEqual([7, 3]);
  expect(s.objects, 'every non-tree object is drawn, but the warehouse and the bench where the stone paths lie').toBe(5);
  expect(s.blocking, 'tall things block, the pebble and the open gate do not').toBe(3);
  const t = JSON.parse(text.slice('STUDIOTEST '.length));
  expect(t.platform, 'the raised land edit is the ground').toBeCloseTo(9, 1);
  expect(t.tavernBlocks, 'the tavern blocks walking').toBe(true);
  expect(t.walked, 'the villager can walk').toBeGreaterThan(3);
  expect(errors).toEqual([]);
});

test('mirror: the Studio shows the island as the game does', async ({ page, context }) => {
  test.setTimeout(300_000);                                                          // two whole islands
  const base = require('./fixtures-live-island.json'), at = { x: -133, y: 3.6, yaw: -0.39 };
  const more = [['Fence', -143, -10], ['Barrel', -145, -9], ['birch_A', -157, -9], ['oak_A', -131, 4], ['Barrel', -38, -60.5], ['birch_A', -36, -60], ['oak_B', -128, -28]]    // on paths, on plots, on a home, on the farm, and one in the open
    .map(([type, x, y], i) => ({ id: 'm' + i, type, x, y, rot: 0, scale: 1 }));
  const live = { ...base, objects: [...base.objects, ...more] };
  await page.addInitScript((b) => localStorage.setItem('together.solo', JSON.stringify({ buildings: [b] })), { id: 'h', owner: 'someone', kind: 'home', level: 2, ...at, doneAt: 0 });
  const seen = page.waitForEvent('console', { predicate: (c) => c.text().startsWith('MIRROR '), timeout: 0 });
  const { errors } = await openGame(page, 'studio', 'MIRROR', live);
  const game = JSON.parse((await seen).text().slice('MIRROR '.length));
  await page.close();

  const studio = await context.newPage();
  studio.on('pageerror', (e) => errors.push('Studio: ' + e.message));
  await holdStill(studio);
  await studio.setViewportSize({ width: 360, height: 240 });
  await studio.route(/supabase\.co/, (r) => {
    const url = r.request().url(), row = { id: 'h', owner: 'someone', kind: 'home', level: 2, ...at, done_at: '2026-12-01T00:00:00Z' };
    if (r.request().method() !== 'GET') return r.abort();
    return /island_edits/.test(url) ? r.fulfill({ json: [{ state: live }] }) : /buildings/.test(url) ? r.fulfill({ json: [row] }) : /gardens/.test(url) ? r.fulfill({ json: [] }) : /players/.test(url) ? r.fulfill({ json: [{ id: 'someone', name: 'Moss' }] }) : r.abort();
  });
  await studio.route(/studio-login\.js/, (r) => r.fulfill({ contentType: 'text/javascript', body: "document.body.classList.remove('locked'); document.querySelector('#gate').hidden = true; import('./editor.js');" }));   // no sign-in in the test
  const line = studio.waitForEvent('console', { predicate: (c) => c.text().startsWith('MIRROR '), timeout: 0 });
  await studio.goto('/studio.html?demo=mirror');
  const answer = await line;
  await drawOnce(studio);
  const { scenery, ...drawn } = JSON.parse(answer.text().slice('MIRROR '.length));
  expect(drawn.things, 'the same objects').toEqual(game.things);
  expect(drawn.trees, 'the same trees').toEqual(game.trees);
  expect(drawn.bushes, 'the same bushes').toEqual(game.bushes);
  expect(drawn.bushes.length).toBeGreaterThan(15);
  expect(drawn.trees, 'only the trees in the open').toEqual(['-128.0,-28.0', '-140.0,-7.0', '-158.0,-4.0']);
  drawn.heights.forEach((h, i) => expect(Math.abs(h - game.heights[i]), 'the same ground at point ' + i).toBeLessThan(0.03));
  for (const name of ['The stone paths', 'Kettle & Keg', 'Sprout & Sprocket', 'The wood workshop', 'The tool shop', 'Bolt & Buddy', 'Bobbin & Brass', 'Gill & Gear', 'Cluck & Cog', "A farmer's field", 'The lantern tree', 'Moss’s home', 'Moss’s home sign']) expect(scenery).toContain(name);
  expect(errors).toEqual([]);
});

test('street: lights follow the night, fences and boxes block, you walk through the gate', async ({ page }) => {
  const west = 9, base = require('./fixtures-live-island.json');                      // the raised square moved away from the dirt road, which would cut into it
  const row = (type, x, y, rot = 0) => ({ id: type, type, x: x - west, y, rot, scale: 1 });
  const live = { ...base, land: Object.fromEntries(Object.entries(base.land).map(([n, v]) => [n - west, v])), objects: [                  // on the flat, raised square
    row('Fence', -123.75, 6), row('Picket fence', -121.75, 6), row('Picket gate', -120, 6), row('Picket fence', -118.25, 6), row('Stone wall', -116.25, 6),
    row('Street light', -123, 3), row('Street light double', -117, 9), row('Path light', -121.5, 4), row('Bench', -122, 9), row('Crate', -116.5, 3)] };
  const { text, errors } = await openGame(page, 'street', 'STREET ', live);
  const s = JSON.parse(text.slice('STREET '.length));
  expect(s.drawn).toBe(10);
  expect(s.together, 'parts of the same material are drawn together').toBeGreaterThan(0);
  expect(s.tapped, 'a tap still meets the single part').toBe(true);
  expect(Object.values(s.solid), text).toEqual([true, true, true, true, true, true, true, true]);
  expect(s, 'three posts with four lanterns, the nine on the landing, two at the quarry steps, eight at the steps up the mountain and nine at the farmers market; the hanging ones swing').toMatchObject({ posts: 3 + 9 + 2 + 8 + 9, lanterns: 4 + 9 + 2 + 8 + 9, swinging: 3 + 6 });
  expect(s.lamps[1], 'brighter at night than by day').toBeGreaterThan(s.lamps[0] + 0.5);
  expect(Math.abs(s.through ?? 9), 'the way leads through the gate').toBeLessThan(0.75);
  expect(s.left, 'and arrives').toBeLessThan(1);
  expect(errors).toEqual([]);
});

test('paths: the paved landing leads to every counter', async ({ page }) => {
  const live = require('./fixtures-live-island.json');
  const { text, errors } = await openGame(page, 'paths', 'PATHS ', { ...live, objects: [...live.objects, { id: 'pv', type: 'Paving straight', x: -120, y: 6, rot: 90, scale: 1 }] });
  const s = JSON.parse(text.slice('PATHS '.length));
  for (const [name, w] of Object.entries(s.shops)) {
    expect(w.left, name + ': you arrive at the counter').toBeLessThan(0.7);
    expect(w.paved, name + ': most of the way is paved').toBeGreaterThan(0.5);
    expect(w.opening, name + ': the border opens in front of the counter').toBeLessThan(name === 'tavern' ? 3 : 1.6);
  }
  expect(s.floor, 'feet stand on the flagstones').toBeCloseTo(0.065, 2);
  expect(s.kerb, 'the border is higher').toBeCloseTo(0.175, 2);
  expect(s.beside, 'grass beside it').toBe(0);
  expect(s.studio, 'a path tile placed in the Studio is walkable too').toBeCloseTo(0.065, 2);
  expect(s.home, 'no home on the paths').toBe('Keep the paths free');
  expect(s.street, 'street lights stand beside the paths, pigeons flutter off and land on the stones again').toMatchObject({ pigeons: 6, scared: 1, up: true, landed: true, lights: 9, inTheWay: 0 });
  expect(s.street.bushes.count, 'wild bushes around it').toBeGreaterThan(15);
  expect(s.street.bushes.onStone, 'none on the paths').toBe(0);
  expect(s.street.bushes.tallest, 'lower than a villager').toBeLessThan(1.35);
  expect(s.street.grass, 'grass along the border').toBeGreaterThan(80);
  expect(s.onPaths, 'the old bench on the square is gone').toBe(0);
  expect(errors).toEqual([]);
});

test('shops: sell a log at the wood workshop, buy tools at the tool shop', async ({ page }) => {
  const { text, errors } = await openGame(page, 'shop', 'SHOP');
  const s = JSON.parse(text.slice('SHOP '.length));
  expect(s.pill, 'a log in your hands is a task beside the coins, one tap delivers it').toBe('Deliver wood+5');
  expect(s.sold, 'the log is paid for').toMatchObject({ coins: 45, carrying: false });
  expect(s.sold.saw, 'the steam saw speeds up').toBeGreaterThan(0.5);
  expect(s.open, 'the counter opens').toBe(true);
  expect(s.sells, 'tools only, the drinks are at the tavern').toEqual(['Axe', 'Hammer']);
  expect(s.tools).toEqual(expect.arrayContaining(['axe', 'hammer']));
  expect(s.coins, 'axe 8 and hammer 12 are paid').toBe(25);
  expect(s.solid, 'you cannot walk through the buildings').toBe(true);
  expect(errors).toEqual([]);
});

test('tavern: walk to the bar and buy a drink', async ({ page }) => {
  const { text, errors } = await openGame(page, 'tavern', 'TAVERN', require('./fixtures-live-island.json'));
  const s = JSON.parse(text.slice('TAVERN '.length));
  expect(s, 'a drink costs 2 coins and the villager drinks it').toMatchObject({ coins: 18, drinking: 'drink' });
  expect(s.away, 'you stand at the counter').toBeLessThan(1.6);
  expect(s.gear, 'the kettle stirs faster').toBeGreaterThan(0.5);
  expect(s.solid, 'house, tap room, kettle and table block walking').toBe(true);
  expect(Math.max(...s.ground.map(Math.abs)), 'the plot is level').toBeLessThan(0.1);
  expect(errors).toEqual([]);
});

test('stamina: chopping tires you, tired feet are slow, sitting, drinks and sleep help', async ({ page }) => {
  const { text, errors } = await openGame(page, 'staminatest', 'STAMINA ', require('./fixtures-live-island.json'));
  const s = JSON.parse(text.slice('STAMINA '.length));
  expect(s.chopped, 'one tree costs 3').toEqual({ wood: 'wood', stamina: 97, hud: 'Stamina 97' });
  expect(s.slower, 'tired you walk at about half speed').toBe(0.55);
  expect(s.refused, 'too tired to chop').toMatchObject({ task: false, chop: false });
  expect(s.refused.says).toContain('too tired');
  expect(s.pill, 'without a home the next step is a rest').toBe('Rest');
  expect(s.sat, '90 of 360 seconds give 25').toEqual({ rest: 'sit', stamina: 27 });
  expect(s.up, 'walking ends the rest').toBe(null);
  expect(s.bar).toEqual(['Drink · 2 coins', 'Drink · 5 coins']);
  expect(s.drunk, 'the hot brew gives 60 for 5 coins').toEqual({ coins: 15, stamina: 65 });
  expect(s.asleep, 'you are inside, Zzz over the door').toEqual({ hidden: true, rest: 'sleep', pill: 'Wake up', zzz: true });
  expect(s.slept, 'a hut fills you up in 120 seconds').toBe(65);
  expect(s.early, 'walking gets you up').toEqual({ asleep: false, visible: true, rest: null });
  expect(s.morning, 'rested, you wake up by yourself').toEqual({ asleep: false, stamina: 100 });
  expect(s.friend, 'a friend who sleeps is not on the lawn').toEqual({ hidden: true, slow: true });
  expect(s.friendUp).toEqual({ hidden: false, slow: false });
  expect(errors).toEqual([]);
});

test('cravings: a wish over the head, the right dish or company makes you happy, a friend can treat you', async ({ page }) => {
  const { text, errors } = await openGame(page, 'cravetest', 'CRAVE ', require('./fixtures-live-island.json'));
  const c = JSON.parse(text.slice('CRAVE '.length));
  expect(c.quiet, 'the first craving takes 4 minutes').toEqual({ craves: null, happy: false, coins: 60, due: 4 });
  expect(c.comes, 'alone and without eggs: a drink or soup').toEqual({ dish: true, bubble: true, says: true });
  expect(c).toMatchObject({ pill: 'Get soup', first: true, hearts: true, after: 3, gone: true });
  expect(c.wrong, 'a cider is no soup').toEqual({ craves: 'soup', happy: false, coins: 58 });
  expect(c.right).toEqual({ craves: null, happy: true, coins: 54 });
  expect(c.cost, 'happy, a pine costs 2 and an oak 3').toEqual([2, 3]);
  expect([c.strong, c.drawn], 'a pălincă in its own flask, every drink has its wish').toEqual([{ paid: 8, stamina: 88, glass: true }, []]);
  expect(c.tipsy, 'after it you walk as far as ever, but sway, and it passes').toEqual({ walked: true, sways: true, over: true });
  expect(c.missed, 'nothing bad happens, the next one comes in 20 minutes').toEqual({ craves: null, happy: false, coins: 54, next: 20 });
  expect(c.alone, 'a friend far away is no company').toMatchObject({ craves: 'company', happy: false });
  expect(c.together).toMatchObject({ craves: null, happy: true });
  expect(c.treat, 'a kettle brew for a friend').toEqual({ craves: null, happy: true, coins: 45 });
  expect(c.friend, 'nonsense from the network is ignored').toEqual({ craves: null, hearts: true });
  expect(c.innkeeper, 'everybody left').toMatchObject({ happy: true, here: 1 });
  expect(errors).toEqual([]);
});

test('homes: build, upgrade to level 5, take down', async ({ page }) => {
  const { text, errors } = await openGame(page, 'home', 'HOME ', require('./fixtures-live-island.json'));
  const { designs, drawn, same, spot, log, after } = JSON.parse(text.slice('HOME '.length));
  expect(designs.length, 'one hut, one cottage, five designs for each higher level').toBe(17);
  expect(designs.filter(([, ok]) => !ok), 'every design has its files and a free way to the door').toEqual([]);
  expect({ drawn, same }, 'the surprise finds every design, and a home keeps the one it got').toEqual({ drawn: [5, 5, 5], same: true });
  expect(spot, 'a good spot is found near you').toEqual({ why: null });
  expect(log.map(l => l.level)).toEqual([1, 2, 3, 4, 5]);
  expect(log.map(l => l.coins), 'every level is paid with your coins').toEqual([2970, 2880, 2630, 1930, 330]);
  expect(log.map(l => l.wood), 'and with village wood').toEqual([390, 370, 330, 250, 110]);
  for (const l of log) expect(l, 'walls block, the doorstep is free, the house stands on level ground').toMatchObject({ solid: true, free: true, gap: 0 });
  expect(after, 'gone, half the coins back').toEqual({ homes: 0, coins: 1665 });
  expect(errors).toEqual([]);
});

test('garden: buy a plot and seeds, sow, pick by hand, sell at the tavern, let the robot pick, remove', async ({ page }) => {
  const { text, errors } = await openGame(page, 'gardentest', 'GARDEN ', require('./fixtures-live-island.json'));
  const g = JSON.parse(text.slice('GARDEN '.length));
  expect(g.noPlot).toBe('Buy a garden plot at the greenhouse first');
  expect(g.shop, 'you walk to the greenhouse and its counter opens; this island has few trees, so it sells four tree seeds too').toEqual({ open: true, title: 'Sprout & Sprocket   ·   500 coins', rows: 15, blocks: true });
  expect(g.bought, 'plot 20, six carrot seeds 6, apple tree 20').toEqual({ coins: 454, shed: { plot: 1, carrot: 6, apple: 1 } });
  expect(g.spot, 'a good spot is found near you').toEqual({ why: null });
  expect(g.reach, 'nine beds and the crate can be reached').toBe(10);
  expect(g, 'beds block walking, the garden stands on level ground').toMatchObject({ solid: true, gap: 0 });
  expect(g.sown, 'six carrot seeds fill six beds').toEqual({ shed: { apple: 1 }, beds: ['carrot', 'carrot', 'carrot', 'carrot', 'carrot', 'carrot', null, null, null] });
  expect(g.early).toBe('Not ripe yet');
  expect(g.picked, 'you walk to the bed and pick it, then it is empty').toEqual({ basket: { carrot: 1 }, bed: null });
  expect(g.sold, 'the tavern pays 3 for a carrot').toBe(457);
  expect(g.noHome, 'the robot asks for a home').toBe('Pip needs a home of level 2');
  expect(g.hint, 'fruit with no free bed: garden, bed and bag say what to do').toEqual({ room: null, garden: true, bed: true, bag: true, same: null });
  expect(g.robot, 'nine carrot seeds 9, robot 150').toBe(298);
  expect(g.seeds, 'the robot takes your seeds').toEqual({ shed: {}, pip: { carrot: 9 } });
  // 12 carrots and 6 apples fill the crate; nine seeds are sown, so two carrot beds and the apple tree still grow and come right after
  expect(g, 'the robot fills its crate and sows while there are seeds').toMatchObject({ crate: 18, kept: 3, left: 0, flies: true, emptied: { crate: 3, basket: 18 } });
  expect(g.home, 'no home on top of a garden').toBe(true);
  expect(g.gone, 'half the price back').toEqual({ back: 85, gardens: 0, free: true });
  expect(errors).toEqual([]);
});

test('garden thieves: signs show the names, you pick next door, the owner hears who it was', async ({ page }) => {
  const { text, errors } = await openGame(page, 'thieftest', 'THIEF ', require('./fixtures-live-island.json'));
  const g = JSON.parse(text.slice('THIEF '.length));
  expect(g.signs, 'your garden, the neighbour\'s garden, a neighbour\'s home').toEqual(['Tester\nGARDEN', 'Moss\nGARDEN', 'Juniper Copperpot\nHOME']);
  expect(g, 'signs block walking, and all nine beds next door can be reached').toMatchObject({ solid: true, reach: 9 });
  expect(g.names, 'you are told who was in your garden').toHaveLength(2);
  expect(g.sheet.title).toBe('Garden thief! 4 things are gone');
  expect(g.sheet.rows.join(' ')).toContain('Took 2 × carrots, 1 × whistle corn.');
  expect(g.sheet.rows.join(' ')).toContain('Took 1 × strawberries.');
  expect(g.again, 'told once, not every time').toBe(null);
  expect(g.took, 'you walk to the bed and take what is ripe').toMatchObject({ basket: { tomato: 1 }, bed: null });
  expect(g.took.toast).toContain('You took Moss’s lantern tomatoes!');
  expect(g.empty).toContain('Moss’s garden.');
  const stays = 'The last 2 ripe beds of this stay with the owner';
  expect(g.enough, 'thieves take only part of a crop').toEqual({ toast: stays + '.', task: null, asked: stays });
  expect(g.own).toBe('This is your own garden');
  expect(g.live, 'it happens while you are here').toBe('Moss just took 1 × strawberries from your garden!');
  expect(g.renamed, 'a new name shows on the signs').toEqual(['Fern\nGARDEN', 'Mossy\nGARDEN', 'Juniper Copperpot\nHOME']);
  expect(g.left, 'the sign goes with its garden or home: only your garden and its sign are left').toBe(2);
  expect(errors).toEqual([]);
});

test('robot store: walk to the counter, buy Glim, Lug and Gust, deliver two logs, friends bring theirs', async ({ page }) => {
  const { text, errors } = await openGame(page, 'robotstest', 'ROBOTS ', require('./fixtures-live-island.json'));
  const r = JSON.parse(text.slice('ROBOTS '.length));
  expect(r.shop, 'the counter opens, Pip needs a garden first').toEqual({ open: true, title: 'Bolt & Buddy   ·   3000 coins', rows: 4, noGarden: 'Go to the greenhouse', blocks: true, gap: 0 });
  expect(r.eyes, 'the eyes of the house follow you').toEqual({ left: true, right: true });
  expect(r.locked, 'without a home no Lug').toEqual({ button: false, says: 'Lug needs a home of level 3' });
  expect(r.bought, 'Glim 60, Lug 300, Gust 400, nothing left to buy, each can be detached').toEqual({ coins: 2240, robots: ['glim', 'lug', 'gust'], buttons: 4 });
  expect(r.pace, 'Gust: a quarter faster, no help while you are tired').toEqual({ gust: 1.25, tired: 1 });
  expect(r.blows, 'Gust blows while you walk').toBe(true);
  expect(r.twice).toBe('This robot already lives with you');
  expect(r.packed, 'Lug carries the second log').toBe(true);
  expect(r.sold, 'two oak logs: sixteen coins, two wood').toEqual({ coins: 2256, wood: 402 });
  expect(r, 'they stay close and never walk through walls').toMatchObject({ through: 0, close: true });
  expect(r.friend, 'a friend brings Glim and Gust, unknown robots are ignored').toEqual(['glim', 'gust']);
  expect(r.friendPace, 'and walks faster on your screen too').toBe(1.25);
  expect(r.left, 'and takes it along').toBe(true);
  expect(r.detached, 'a detached Lug is gone and carries nothing').toEqual({ with: ['glim', 'gust'], drawn: false, logs: 1 });
  expect(r.attached, 'and comes back from the bag').toEqual({ with: ['glim', 'gust', 'lug'], drawn: true, logs: 2 });
  expect(errors).toEqual([]);
});

test('daily orders: read the board, the tavern keeps what the orders need, hand in all three, once a day', async ({ page }) => {
  const { text, errors } = await openGame(page, 'orderstest', 'ORDERS ', require('./fixtures-live-island.json'));
  const r = JSON.parse(text.slice('ORDERS '.length));
  expect(r.arrived, text).toBeLessThan(1.3);
  expect(r).toMatchObject({ blocks: [true, true, true], ground: 0, place: true, wants: true, empty: ['-Not yet', '-Not yet', '-Not yet'] });
  expect(r.sold, 'the kitchen buys only the rest: 2 carrots, corn, a tomato, pike and trout').toMatchObject({ coins: 6 + 14 + 10 + 4 + 2, basket: { carrot: 5, beet: 3, tomato: 1 }, fish: ['perch'], eggs: 2 });
  expect(r.sold.says).toContain('Kept what today');
  expect(r.sold.waits, 'the word about a full order waits for the notice before it').toBe(true);
  expect(r).toMatchObject({ kept: true, pill: 'Hand in', ready: ['-Not yet', 'Hand in', 'Hand in'] });
  expect(r.two, 'too few eggs, so the tomato goes').toEqual({ coins: 85, basket: {}, eggs: 2, rang: true });
  expect(r, 'only the right log is for the order').toMatchObject({ pine: 'Deliver wood', apple: 'Hand in' });
  expect(r.all).toMatchObject({ coins: 100, carrying: null, log: false, done: [1, 2, 0] });
  expect(r.all.says).toContain('last one for today');
  expect(r).toMatchObject({ twice: 'You did this order already', closed: [null, null, null], notes: [true, true, true], tomorrow: [false, false, false] });
  expect(errors).toEqual([]);
});

test('manners: every villager plays a scene of their trade with their own tool, walks in their own way, and puts the tool away for anything else', async ({ page }) => {
  const { text, errors } = await openGame(page, 'mannerstest', 'MANNERS ', require('./fixtures-live-island.json'));
  expect(JSON.parse(text.slice('MANNERS '.length)), text).toEqual({ scenes: 16, tools: ['Pip', 'Finn', 'Jun', 'Bea', 'Sol', 'Wren', 'Kit', 'Zuri', 'Ash', 'Mina', 'Rio', 'Oak', 'Lumi'], oneArm: true, stops: [true, true, true], cheer: true, log: -2.5,
    faster: true, leans: true, over: true, you: true, dressed: { scene: false, arms: true } });
  expect(errors).toEqual([]);
});
test('hats: seen from above, no head and no hair comes up through a brim', async ({ page }) => {
  await page.goto('/gallery.html');
  const through = await page.evaluate(async () => {
    const T = await import('three'), I = await import('./islanders.js'), models = await (await fetch('./islanders.json')).json(), down = new T.Raycaster(), found = {};
    for (let v = 0; v < 16; v++) for (const hat of [...(models[v].name === 'Wren' ? [null] : []), 'straw', 'inventor']) {          // Wren's own hat has a wide brim too
      const { name, palette, parts, hair } = models[v], head = (await I.villager(v + 1, hat)).getObjectByName('head'), own = [palette[parts.head[2][3]], hair].map(c => new T.Color('#' + c));
      head.updateMatrixWorld(true);
      for (let x = -.45; x <= .45; x += .03) for (let z = -.45; z <= .45; z += .03) if (Math.hypot(x, z) < .5) {
        down.set(new T.Vector3(x, 3, z), new T.Vector3(0, -1, 0));
        const hit = down.intersectObject(head, true)[0], c = hit?.object.geometry.attributes.color, k = hit?.face.a;
        if (hit && (hat ? hit.object === head : own.some(o => Math.abs(c.getX(k) / c.getY(k) - o.r / o.g) < .03 && Math.abs(c.getY(k) / c.getZ(k) - o.g / o.b) < .05))) found[name + ' ' + (hat ?? 'own')] = (found[name + ' ' + (hat ?? 'own')] ?? 0) + 1;
      }
    }
    return found;
  });
  expect(through).toEqual({});
});
test('hats and paint: try on, buy, change and take off a hat, paint the home, friends see it', async ({ page }) => {
  const { text, errors } = await openGame(page, 'dresstest', 'DRESS ', require('./fixtures-live-island.json'));
  const d = JSON.parse(text.slice('DRESS '.length));
  expect(d.tailor, 'you walk to the tailor, its machine sews, it blocks, it is on the map').toEqual({ near: true, sews: true, blocks: true, place: true, home: 'Too close to a shop' });
  expect(d.home.list, 'your home is in Places').toEqual(['My home']);
  expect(d.home.off, 'and leads to its door').toBeLessThan(1.6);
  expect(d.shelf).toEqual({ rows: 8, title: 'Bobbin & Brass   ·   3000 coins' });
  expect(d.tried, 'trying on is free, the hair lies flat under the hat').toEqual({ on: true, coins: 3000, hat: null, flat: 0.5 });
  expect(d.back, 'closing the sheet puts it back').toEqual({ on: false });
  expect(d.bought, 'bought is worn').toEqual({ on: true, coins: 2650, hats: ['teapot'], hat: 'teapot' });
  expect(d, 'and stays on; away from the shop you see only your own hats').toMatchObject({ kept: true, mine: 2, twice: 'This hat is yours already', notMine: 'This hat is not yours' });
  expect(d.off, 'off, but still yours').toEqual({ on: false, hat: null, hats: 1 });
  expect(d.shoes, 'shoes: trying on is free and goes back, bought ones stay on with the hat, under skates you wear your own boots').toEqual({ rows: 8, tried: true, hat: true, shoe: null, back: true,
    bought: { on: true, hat: true, coins: 2625, shoe: 'clogs', twice: 'These shoes are yours already', notMine: 'These shoes are not yours' }, skates: { on: false, boots: true }, after: true, off: { on: false, shoe: null, mine: 1 } });
  expect(d.hut, 'eight colours and the first one, no roof paint for a hut').toMatchObject({ pots: 9, noRoof: 'The roof needs a home of level 2' });
  expect(d.look, 'the house shows a colour before you pay').toEqual({ door: true, saved: null, coins: 2650 });
  expect(d.lookedOnly, 'and goes back when you only looked').toBe(false);
  expect(d.painted).toEqual({ door: true, shutters: true, saved: 'berry', coins: 2625 });
  expect(d.grown, 'the colour stays when the home grows').toEqual({ door: true, roof: false });
  expect(d.roof).toEqual({ roof: true, ridge: true, saved: 'sky', coins: 2550 });
  expect(d.plain, 'the first colour is free').toEqual({ door: false, roof: true, saved: null, coins: 2550 });
  expect(d.friend, 'a friend\'s hat comes, survives a new look, goes; unknown hats are ignored').toEqual({ comes: true, stays: true, off: false, odd: false, straw: true, shoes: true, odder: true });
  expect(errors).toEqual([]);
});

test('animal farms: far from the shops, you can walk to all three, and the animals walk about in their paddocks', async ({ page }) => {
  const { text, errors } = await openGame(page, 'animalstest', 'ANIMALS ', require('./fixtures-live-island.json'));
  const r = JSON.parse(text.slice('ANIMALS '.length));
  for (const [animal, still] of [['cow', 0], ['pig', 1], ['goat', 2]]) {
    const a = r[animal];
    expect(a, text).toMatchObject({ awake: true, says: true, blocks: true, front: true, place: true, hops: true, home: `Too close to the ${animal} farm` });
    expect(a.arrived, animal).toBeLessThan(1.7);
    expect(a.uneven, 'level ground under the whole plot, also with a neighbour').toBeLessThan(0.1);
    expect(a.trees, 'no tree on the plot').toBe(0);
    expect(a.fromShops, 'out in the countryside').toBeGreaterThan(40);
    expect(a.out, 'no animal walks through a fence').toBe(0);
    expect(a.walked, 'they walk about').toBeGreaterThanOrEqual(a.walk - 1);
    expect(a.still, 'one bathes, two stand on the rocks').toBe(still);
  }
  const ONE = 'You have a farm already. One is all a farmer can manage.';
  expect(r.noHome, 'your own home comes first').toEqual({ button: 'Needs a level 2 home', rule: 'The cow farm needs a home of level 2' });
  expect(r.bought).toEqual({ mine: 'cow', coins: -150, wood: -25, sheet: true });
  expect(r.yours, 'your farm moves to the top of Places').toEqual(['My cow farm']);
  expect(r.second, 'one farm for each player').toEqual({ button: 'One farm each', off: true, rule: ONE });
  expect(r.hens, 'the hen farm counts too').toEqual({ button: 'One farm each', rule: ONE });
  expect(r.seen, 'the milk cans stand at the farm').toBe(4);
  expect(r.pill).toBe('Collect 4 cans of milk');
  expect(r.milk).toEqual({ milk: 4, left: 0 });
  expect(r.sold, text).toMatchObject({ coins: 36, goods: {} });
  expect(r.sold.says).toContain('4 cans of milk');
  expect(r.back, 'half the coins back').toEqual({ coins: 75, free: true, yours: [] });
  expect(r.fern).toEqual({ sheet: true, rule: 'This farm belongs to somebody already' });
  expect(r.both, 'a hen farmer gets no other farm').toBe(ONE);
  expect(errors).toEqual([]);
});

test('farm: walk there from the end of the stone path, become a farmer, sow and pick in the field, collect every egg, sell them, and the tavern cooks omelettes', async ({ page }) => {
  const { text, errors } = await openGame(page, 'farmtest', 'FARM ', require('./fixtures-live-island.json'));
  const r = JSON.parse(text.slice('FARM '.length));
  expect(r.arrived, text).toBeLessThan(1.7);
  expect(r.way, 'on foot from the end of the stone path').toBe(true);
  expect(r, 'she wakes up, her parts move, the farm is on the map').toMatchObject({ awake: true, moves: true, place: true });
  expect(r.blocks).toEqual({ hen: true, door: true, board: true, eggs: true });
  expect(r.free).toEqual({ step: true, front: true });
  expect(r.uneven, 'level ground under the whole plot').toBeLessThan(0.05);
  expect(r.home, 'no home in the yard').toBe('Too close to the farm');
  expect(r.offer, 'the sheet says why it is a good idea').toBe(true);
  expect(r.claimed).toEqual({ mine: true, coins: -120, wood: -25 });
  expect(r.yours, 'your farm and field are on top of Places').toEqual(['My chicken farm', 'My field']);
  expect(r.pill).toBe('Collect 6 eggs');
  expect(r.noHome, 'your own home comes first').toEqual({ button: 'Needs a level 2 home', rule: 'The farm needs a home of level 2' });
  expect(r.field, 'nine beds in each field can be reached, sown and picked').toEqual({ reach: [9, 9], place: true, home: 'Too close to the farm', level: 0, sown: 7, wrong: 'That does not grow in this bed', picked: { carrot: 1 }, left: null });
  expect(r.eggs, 'one round reaches all six nests: ' + text).toBe(6);
  expect(r.hens).toMatchObject({ n: 5, home: true });
  expect(r.hens.walked, 'the hens walk around').toBeGreaterThan(1);
  expect(r.soldOut, 'no eggs, no omelette').toBe(true);
  expect(r.sold).toEqual({ coins: 18, kitchen: 6 });
  expect(r.omelette).toEqual({ stamina: 100, coins: -6, left: 5 });
  expect(r.fern, 'the eggs of the other farmer stay there').toEqual({ task: null, says: 'These eggs belong to Fern.' });
  expect(r.thief.task, 'nobody else takes the eggs').toBe(null);
  expect(r).toMatchObject({ jar: [2, 0], taken: true });
  expect(errors).toEqual([]);
});

test('bridge and steps: teleport to the bridge, walk over it, climb the stone steps to the quarry; the rocks lie on the shore, not on the roads', async ({ page }) => {
  const base = require('./fixtures-live-island.json');
  const heap = Array.from({ length: 60 }, (_, i) => ({ id: 'heap' + i, type: ['Stone slab', 'Mossy rock', 'Rock cluster'][i % 3], x: -34 + i % 9, y: -23 + i * 0.15, rot: i * 40 % 360, scale: 1 }));       // as they lay before, right where the bridge ends
  const { text, errors } = await openGame(page, 'waystest', 'WAYS ', { ...base, objects: [...base.objects, ...heap] });
  const r = JSON.parse(text.slice('WAYS '.length));
  expect(r.teleport, text).toBeLessThan(1.5);
  expect(r.bridge).toMatchObject({ rail: true, free: true, wet: true });
  expect(r.bridge.home, 'nobody builds in front of the bridge').not.toBe(null);
  for (const d of r.bridge.ends) expect(Math.abs(d), 'the planks end flush with the ground').toBeLessThan(0.12);
  expect(r.over.left, 'over the river on foot').toBeLessThan(1);
  expect(r.over.top, 'feet on the arch').toBeGreaterThan(0.9);
  expect(r.quarry, 'on foot from the landing to the quarry').toBeLessThan(1);
  expect(r.up, 'up the middle of the steps').toEqual({ left: expect.any(Number), straight: true });
  expect(r.up.left).toBeLessThan(1);
  expect(r.steps, 'every step as high as the next, no ground comes through').toMatchObject({ even: true, poke: 0, lamps: 2 + 8 });
  expect(r.steps.rise).toBeGreaterThan(0.12); expect(r.steps.rise).toBeLessThan(0.19);
  expect(r.steps.deep, 'room for a foot').toBeGreaterThan(0.28);
  expect(r.steps.first, 'the lowest step starts on the road').toBeLessThan(0.25);
  expect(Math.abs(r.steps.flush), 'the last one ends at the yard').toBeLessThan(0.08);
  expect(r.roads, 'every road is free').toEqual([]);
  expect(r.climb, 'the long steps up to the ledge').toMatchObject({ flights: 4, even: true, poke: [0, 0, 0, 0], left: 0, onSteps: true });
  expect(r.climb.high).toBeGreaterThan(18);
  expect(Math.abs(r.climb.top)).toBeLessThan(0.12);
  expect(r.rocks).toMatchObject({ road: 0, deep: 0, bridge: 0 });
  expect(r.rocks.n).toBeGreaterThan(20);
  expect(errors).toEqual([]);
});

test('quarry: the wagon goes in and out, one tap breaks stone until you walk away or tire, and a level 4 home takes the stone', async ({ page }) => {
  const { text, errors } = await openGame(page, 'quarrytest', 'QUARRY ', require('./fixtures-live-island.json'));
  const r = JSON.parse(text.slice('QUARRY '.length));
  expect(r.wagon, 'one smooth round into the hill and back, tipped once; the stacks grow with the stone').toEqual({ way: 7.4, smooth: true, round: true, tip: 1, stock: [0, 3, 6] });
  expect(r.place, text).toMatchObject({ rails: true, rock: true, front: true, stands: [true, true, true], list: true });
  expect(r.place.home, 'no home in the quarry').not.toBe(null);
  expect(r.place.uneven, 'level ground under the whole plot').toBeLessThan(0.05);
  expect(r.reach, 'all three places can be reached').toEqual([true, true, true]);
  expect(r.fromLanding, 'you can walk there from the landing').toBe(true);
  expect(r.roads, 'nothing stands on the dirt roads').toEqual([]);
  expect(r.roadHome).toBe('Keep the road free');
  expect(r.short, 'four stones short: the sheet and the rules say so').toEqual({ text: true, off: true, rule: 'The quarry needs 40 stone' });
  expect(r).toMatchObject({ pill: 'Break stone', walked: true, four: true });
  expect(r.pose).toEqual({ act: 'dig', pick: true, spot: true, pill: 'Stop' });
  expect(r.pay).toEqual({ coins: 8, stamina: 16 });
  expect(r.stopped, 'walking away ends it').toEqual({ digging: false, pick: false });
  expect(r.other, 'a friend keeps their place').not.toBe(0);
  expect(r.tired).toEqual({ stones: 1, says: 'You are too tired to break stone. S', pick: false });
  expect(r.built).toEqual({ level: 4, stone: 40, wood: 80 });
  expect(errors).toEqual([]);
});

test('castle: tasks, tools and stones, a stage that grows, a secret that is kept until the dragon has flown home', async ({ page }) => {
  test.setTimeout(240_000);
  const { text, errors } = await openGame(page, 'castletest', 'CASTLE ', require('./fixtures-live-island.json'));
  const r = JSON.parse(text.slice('CASTLE '.length));
  expect(r.place).toEqual({ uneven: 0, list: true, home: 'Too close to the building site', roads: [], empty: true });
  expect(r.shadow, 'a shadow glides over you').toEqual({ there: true, said: true });
  expect(r.stages, '10 to 35 tasks that add up, three different ones open, all spots free').toEqual(Array(5).fill({ count: true, open: 3, sum: true, kinds: 3, model: true, spots: true }));
  expect(r.sheet).toEqual({ text: true, bars: 6, tool: true, pin: 'Building site, stage 1: Lay 7 stones · Bring 5 eggs · Treat the builders to 1 omelette' });
  expect(r.noTool).toMatch(/You need the tool of this stage/);
  expect(r).toMatchObject({ shut: true, egg: { got: 3, left: 0 }, coins: { left: 88, done: 1 }, sale: ['Shovel'], shovel: true, choice: true, bag: 10, pill: 'Build' });
  expect(r.pose).toEqual({ act: 'build', tool: true, pill: 'Stop' });
  expect(r.built, 'five and two stones').toEqual({ stones: 3, stamina: 8, tool: false });
  expect(r.turn, 'time is up: what was brought stays').toMatchObject({ kept: 4 });
  expect(r.next).toEqual({ stage: 2, model: 1, chat: true });
  expect(r.secret, 'nothing says castle, gate or dragon before he comes').toBe(0);
  expect(r.arrival).toEqual({ flies: 'flying', gone: true, lands: 'asleep', solid: true, warm: 6, chat: true });
  expect(r.last, 'one shell of each kind stays in the collection').toEqual({ shells: { fan_rose: 1, whelk: 1 }, finds: {}, goods: {}, open: ['oil'] });
  expect(r.home).toMatchObject({ flies: 'flying', lands: 'home', warm: 26 });
  expect(r.home.thanks).toMatch(/^The dragon: .*Thank you, /);
  expect(r.awake).toEqual({ over: true, model: 5, pin: true, open: true, through: true });
  expect(r.scale, 'the first hint lies beside a shell').toBe(true);
  expect(r.friend).toBe('build');
  expect(errors).toEqual([]);
});

test('fishing hut: walk over the bridge, ten seconds to a fish, two spots for two people, the tavern buys the catch', async ({ page }) => {
  const { text, errors } = await openGame(page, 'fishtest', 'FISHHUT ', require('./fixtures-live-island.json'));
  const r = JSON.parse(text.slice('FISHHUT '.length));
  expect(r.solid, 'fish, ropes and lake block').toEqual({ fish: true, rope: true, beside: true, lake: true });
  expect(r.free, 'bridge, deck and both spots are for walking').toEqual({ bridge: true, deck: true, left: true, right: true });
  expect(r.first, 'ten seconds, one fish').toEqual({ spot: 0, seconds: 10, caught: 1 });
  expect(r.walked.wet, 'nobody wades').toBe(0);
  expect(r.walked.low, 'feet on the planks, above the water').toBeGreaterThan(1);
  expect(r.friend, 'a friend takes one rod, you get the other spot').toEqual({ rodTaken: true, other: 1, over: true });
  expect(r.second).toEqual({ spot: 1, seconds: 10, caught: 1 });
  expect(r, 'walking off ends it, the fish are in the bag').toMatchObject({ left: true, bag: 2, place: true, hook: true, release: true });
  expect(r.full, 'a full bag: sell first').toEqual({ task: null, pill: 'Sell fish' });
  expect(r.pill.text).toBe('Sell fish');
  expect(r.sold, 'the tavern buys the catch').toMatchObject({ right: true, bag: 0 });
  expect(r.both, 'two carrots and a golden fish in one tap').toBe(18);
  expect(r.net, 'three nets, one after the other; Pal stands on the left spot, so you go to the right one; friends see at most 15 fish').toEqual({
    first: ['Fish', 'Buy · 40 coins'], second: ['Fish', 'Buy · 120 coins'], third: ['Fish', 'Use', 'Use', 'In use'], coins: 10, room: 24, picked: 'net',
    spot: 1, seconds: 10, caught: 2, bag: 2, rods: true, lastPlace: 1, shoal: true, wrong: true, friend: 15 });
  expect(errors).toEqual([]);
});

test('trees: every kind is drawn, chopping leaves a stump that stays', async ({ page }) => {
  const { text, errors } = await openGame(page, 'oak', 'OAK');
  const o = JSON.parse(text.slice('OAK '.length));
  expect(o.kinds, 'two oaks, birch, apple tree, pine').toBe(5);
  expect(o.trees, 'every planted tree is drawn').toBe(o.planted);
  expect(o.triangles, 'light enough for phones').toBeLessThan(2500);
  expect(o.chopped, 'the tree is gone and a stump stays').toBe(true);
  expect(o, 'an oak needs an axe and pays 8').toMatchObject({ carrying: 'wood', log: 'oak', refused: true, pay: 8 });
  expect(o.stayed, 'no teleport with a log').toBe(true);
  expect(o.left, 'everyone sees one tree less').toBeGreaterThan(100);
  expect(o.waits, 'nothing grows back by itself').toBe(true);
  expect(errors).toEqual([]);
});

test('planting: the last 10 trees are protected, a seed on a stump grows slowly into a tree', async ({ page }) => {
  const { text, errors } = await openGame(page, 'planttest', 'PLANT');
  const p = JSON.parse(text.slice('PLANT '.length));
  expect(p.closed, 'no seeds while there is wood').toMatch(/only 10 trees/);
  expect(p.cut).toEqual([true, true]);
  expect(p.forest).toMatchObject({ left: 10, free: 10, growing: 0, open: true });
  expect(p.hud).toBe('10 trees left');
  expect(p.last, 'the last 10 stay').toBeNull();
  expect(p.planted, 'a pine where a birch stood').toEqual({ kind: 'pine_A', stump: false, seeds: { tree_pine: 4, tree_oak: 1, tree_birch: 1 }, growing: 1 });
  expect(p.sizes[0], 'it starts small').toBeLessThan(0.35);
  expect(p.sizes, 'and only gets bigger').toEqual([...p.sizes].sort((a, b) => a - b));
  expect(p.sizes[2]).toBeLessThan(1);
  expect(p.early, 'not before it has grown').toBeNull();
  expect(p.sizes[3]).toBe(1);
  expect(p.grown).toMatchObject({ left: 11, free: 10, growing: 0 });
  expect(p.friends, 'the planter goes first').toBeNull();
  expect(p.mine).toBe('pine');
  expect(p.again, 'and a stump again').toBe(true);
  expect(p.after).toMatchObject({ left: 10, growing: 0 });
  expect(p.gift, 'empty pockets get a seed').toEqual({ tree_pine: 1 });
  expect(errors).toEqual([]);
});

test('lantern tree: it stands free, its lanterns light up at night, you walk around the trunk', async ({ page }) => {
  const { text, errors } = await openGame(page, 'lantern', 'LANTERN', require('./fixtures-live-island.json'));
  const t = JSON.parse(text.slice('LANTERN '.length));
  expect(t.lanterns).toBeGreaterThan(20);
  expect(t.low, 'you fit under every lantern').toBeGreaterThan(2);
  expect(t.lamps[1], 'brighter at night than by day').toBeGreaterThan(t.lamps[0] + 0.5);
  expect(t.triangles, 'light enough for phones').toBeLessThan(30000);
  expect(t.nearest, 'the trunk is solid').toBeGreaterThan(3.6);
  expect(t.left, 'the path leads around it').toBeLessThan(1.5);
  expect(t.others, 'no tree stands in it').toBe(0);
  expect(t.home, 'no home under the crown').toBe('Too close to the lantern tree');
  expect(t.place, 'it is in Places').toBe(true);
  expect(errors).toEqual([]);
});

test('light: the button goes through all moods, the island day runs through them slowly by itself', async ({ page }) => {
  const { text, errors } = await openGame(page, 'light', 'LIGHT', require('./fixtures-live-island.json'));
  const s = JSON.parse(text.slice('LIGHT '.length));
  expect(s.seen.map((m) => m.mood)).toEqual(['dusk', 'night', 'morning', 'day', 'golden']);
  expect(s.day, 'one island day, from midnight to midnight').toEqual(['night', 'morning', 'day', 'golden', 'dusk', 'night']);
  expect(s.jump, 'no sudden change of light').toBeLessThan(1.5);
  expect(s.flies, 'fireflies over the lake at dusk').toBeGreaterThan(10);
  expect(s.mist, 'morning mist over the lake').toBeGreaterThan(10);
  for (const m of s.seen) {
    expect(m.sameAsMood, JSON.stringify(m)).toBe(true);
    expect(m.half, 'the change is gradual').toBeLessThan(m.sun);
  }
  expect(s.curve, 'our view curve is in place (it patches Three.js: check after an update)').toBe('ours');
  expect(errors, 'the sky and sea shaders compile').toEqual([]);
});

test('snow: it lies and falls in winter, you leave footprints, nothing of it is left in summer', async ({ page }) => {
  const { text, errors } = await openGame(page, 'snow', 'SNOW', require('./fixtures-live-island.json'));
  const s = JSON.parse(text.slice('SNOW '.length));
  expect(s, text).toMatchObject({ lies: 1, falling: true, summer: [0, false, false] });
  expect(s.prints, 'footprints').toBeGreaterThan(8);
  expect(s.soles, 'every pair from the tailor leaves its own print').toEqual(['clogs', 'bunnies', 'ducks', 'frogs', 'wings', 'steamers']);
  expect(s.grounds, 'sand and dirt roads keep prints without snow').toEqual([['sand', true], ['road', true]]);
  expect(s.seasons.slice(0, 4), 'each player can choose the season').toEqual([['spring', 0], ['summer', 0], ['autumn', 0], ['winter', 1]]);
  expect(s.seasons[4][0]).toBe('auto');
  expect(s.year).toMatchObject({ nov: 0, dec: 1, jan: 1, feb: 1, apr: 0, jul: 0 });
  expect(s.year.mar, 'it melts slowly').toBeGreaterThan(0.1);
  expect(s.year.mar).toBeLessThan(0.9);
  expect(s.showers, 'clear air between the showers').toBeGreaterThan(0.2);
  expect(s.showers).toBeLessThan(0.7);
  expect(errors, 'the snow shaders compile').toEqual([]);
});

test('spring: apple trees drop petals, tulips, daffodils and crocuses come up and can be picked, nothing of it is left in summer', async ({ page }) => {
  const { text, errors } = await openGame(page, 'spring', 'SPRING ');
  const s = JSON.parse(text.slice('SPRING '.length));
  expect(s, text).toMatchObject({
    spring: { up: true, kinds: ['crocus', 'daffodil', 'grass', 'tulip'], stuck: 0 }, tap: true, picked: [true, true, false],
    cut: true, early: true, summer: { air: 0, lying: 0, up: false, tap: false },
    seasons: [['spring', 1, 0], ['summer', 0, 0], ['autumn', 0, 0], ['winter', 0, 1], ['auto', null, null]],
    year: { feb: 0, mar: 1, may: 1, jul: 0, dec: 0 },
  });
  expect(s.spring.air, 'petals in the air').toBeGreaterThan(100);
  expect(s.spring.lying, 'petals in the grass').toBeGreaterThan(500);
  expect(s.spring.patches).toBeGreaterThan(15);
  expect(s.year.early, 'it comes slowly').toBeGreaterThan(0.1);
  expect(s.year.early).toBeLessThan(0.9);
  expect(errors, 'the blossom shaders compile').toEqual([]);
});

test('autumn: oaks, birches and apple trees turn, pines stay green, leaves fall and lie in the grass, nothing of it is left in summer', async ({ page }) => {
  const { text, errors } = await openGame(page, 'autumn', 'AUTUMN ');
  const s = JSON.parse(text.slice('AUTUMN '.length));
  expect(s, text).toMatchObject({
    turns: { oak: true, birch: true, apple: true, pine: false }, cut: true, early: true, summer: { air: 0, lying: 0 },
    seasons: [['spring', 0, 1, 0], ['summer', 0, 0, 0], ['autumn', 1, 0, 0], ['winter', 0, 0, 1], ['auto', null, null, null]],
    year: { aug: 0, oct: 1, nov: 1, dec: 0, apr: 0 },
  });
  expect(s.autumn.air, 'leaves in the air').toBeGreaterThan(20);
  expect(s.autumn.lying, 'leaves in the grass').toBeGreaterThan(100);
  expect(s.year.early, 'it comes slowly').toBeGreaterThan(0.1);
  expect(s.year.early).toBeLessThan(0.9);
  expect(errors, 'the leaf shaders compile').toEqual([]);
});

test('skating: the lake freezes in winter, the tailor sells five kinds of skates, you glide over it, open water stays out of reach, a friend swims where you see summer', async ({ page }) => {
  const { text, errors } = await openGame(page, 'skatetest', 'SKATE ', require('./fixtures-live-island.json'));
  const s = JSON.parse(text.slice('SKATE '.length));
  expect(s, text).toMatchObject({
    summer: { water: true, list: false },
    winter: { ice: true, list: true, finds: true, open: [true, true, true], deck: true, river: true },
    boots: { slow: true, bare: true, pill: 'Get skates' },
    shelf: ['Soup spoons · 10 coins', 'Frozen trout · 25 coins', 'Curly runners · 60 coins', 'Swan skates · 250 coins', 'Royal steamers · 900 coins'],
    poor: { coins: -10, wears: 'spoons', twice: null }, rich: { coins: -910, wears: 'royals' }, again: 'spoons', both: ['spoons', 'royals'],
    shore: true, stands: true, skates: 'royals', cog: true, upright: true, dry: true,
    pills: [['Grand twirl', 'twirl'], ['Triple jump', 'leap'], ['Swan with a turn', 'swan']],
    skill: { spoons: { sat: true, text: 'Try a jump', after: true }, trout: { sat: false, text: 'Jump', after: true }, royals: { sat: false, text: 'Triple jump', after: true } },
    friend: { skates: 'trout', there: true },
    thaw: { dry: true, friend: true, ice: false, list: false, water: true },
  });
  expect(s.there, 'you get to the place you tapped').toBeLessThan(1);
  expect(s.fast, 'faster than walking (3.4)').toBeGreaterThan(5);
  expect(s.skill.spoons.top, 'the cheapest pair is the slowest, but faster than walking').toBeGreaterThan(3.6);
  expect(s.skill.trout.top - s.skill.spoons.top, 'a normal pair is faster').toBeGreaterThan(1);
  expect(s.skill.royals.top - s.skill.trout.top, 'the dearest is the fastest').toBeGreaterThan(1);
  expect(s.skill.royals.jump, 'and jumps highest').toBeGreaterThan(s.skill.trout.jump + 0.5);
  expect(s.glide, 'you glide on after the last stroke').toBeGreaterThan(0.5);
  expect(s.lines, 'lines in the ice').toBeGreaterThan(20);
  expect(errors, 'the ice shader compiles').toEqual([]);
});

test('forester: everyone fills one jar, Clover gathers seeds, plants and waters the stumps, one a minute, also while nobody is there', async ({ page }) => {
  const { text, errors } = await openGame(page, 'clovertest', 'CLOVER ');
  const h = JSON.parse(text.slice('CLOVER '.length));
  expect(h.start, 'it stands beside the store until it is paid').toEqual({ stumps: 30, job: null, home: true, free: true });
  expect(h.jar).toMatchObject({ jar: 100, coins: 290 });
  expect(h.jar.text, 'the row says how much is in the jar').toMatch(/100 of 400 coins.*So far: .* 100/);
  expect(h.poor, 'never more than you have').toBe(390);
  expect(h.paid).toEqual({ jar: 400, coins: 490, job: true, over: 'The jar is full already' });
  expect(h.job, 'to a tree, gather, to the stump, sink down and plant in time, water').toMatchObject({ seen: ['fly', 'gather', 'fly', 'lower', 'water'], early: true });
  expect(h.job.jump, 'it flies there, it never jumps').toBeLessThan(0.6);
  expect(h.job.there, 'and waters from beside the stump').toBeLessThan(1.7);
  expect(h.planted, 'the same kind grows again').toEqual({ n: 1, growing: true, stump: false, same: true, next: true, left: 29 });
  expect(h.free, 'its trees are for everyone at once').toEqual({ state: 'tree', owner: null, why: null });
  expect(h.night, 'after a night every stump is planted').toMatchObject({ planted: 30, stumps: 0, drawn: 0, job: null });
  expect(h.night.says).toMatch(/30 trees planted so far\. No stumps left/);
  expect(errors).toEqual([]);
});

test('special finds: one turns up on open ground, you pick it up, sell it at the tool shop or show it at home, and what nobody takes is gone', async ({ page }) => {
  const { text, errors } = await openGame(page, 'findstest', 'FINDS ');
  const f = JSON.parse(text.slice('FINDS '.length));
  expect(f.places, 'every place is free and reachable, all over the island, the same on every screen').toMatchObject({ found: 40, blocked: 0, same: true });
  expect(f.places.wide).toBeGreaterThan(60);
  expect(f.news).toMatchObject({ n: 1, kind: 'musicbox' });
  expect(f.news.says).toMatch(/Something special turned up (near|about \d+ m from) the /);
  expect(f.pill).toBe('Pick up the music box');
  expect(f.ground, 'it lies on the ground').toBeLessThan(0.02);
  expect(f.picked).toEqual({ finds: { musicbox: 1 }, left: 0, near: true });
  expect(f.late, 'nobody gets it twice').toMatch(/somebody was faster/i);
  expect(f.gone).toEqual({ seen: false, pill: null, kept: false });
  expect(f.sellPill).toEqual({ text: 'Sell finds', coins: '+134' });
  expect(f.sold).toEqual({ coins: 9, finds: { star: 1, musicbox: 1 }, more: 'You don\'t have that many' });
  expect(f.shown, 'the stand blocks, the way to the door stays free').toEqual({ row: ['star', 'musicbox'], stand: ['star', 'musicbox'], bag: {}, blocks: true, door: true });
  expect(f.home).toBe(true);
  expect(f.back).toEqual({ row: ['star'], stand: ['star'], bag: { musicbox: 1 } });
  expect(f.moved, 'taking the home down puts it back into your bag').toEqual({ bag: { musicbox: 1, star: 1 }, stand: false });
  expect(errors).toEqual([]);
});

test('arriving: a special find that lies there gets its own word, before the word about the shells', async ({ page }) => {
  await page.route(/supabase\.co/, (r) => (/island_edits/.test(r.request().url()) ? r.fulfill({ json: [{ state: require('./fixtures-live-island.json') }] }) : r.abort()));
  await holdStill(page);
  await page.setViewportSize({ width: 360, height: 240 });
  await page.addInitScript(() => {                          // a player who has been here before, not a test mode
    localStorage.setItem('together.name', JSON.stringify('Tester'));
    const now = Date.now.bind(Date), tide = 12 * 60000, skew = tide + 30000 - now() % tide;      // a find and a tide came half a minute ago
    Date.now = () => now() + skew;
    window.__said = [];
    new MutationObserver(() => {
      const said = document.getElementById('toast')?.textContent;
      if (said && said !== window.__said.at(-1)) window.__said.push(said);
    }).observe(document, { subtree: true, childList: true, characterData: true });
  });
  await page.goto('/index.html');
  await page.waitForFunction(() => window.__said.some((s) => /Shells lie on the beach/.test(s)), null, { timeout: 170_000, polling: 250 });
  const said = await page.evaluate(() => window.__said.map((s) => (/^Something special turned up/.test(s) ? 'find' : /Shells lie on the beach/.test(s) ? 'shells' : null)).filter(Boolean));
  expect(said).toEqual(['find', 'shells']);
});

test('sea shells: every tide brings ten to a beach, the word says where, you pick them up, the bag shows the collection', async ({ page }) => {
  const { text, errors } = await openGame(page, 'shellstest', 'SHELLS ', require('./fixtures-live-island.json'));
  const s = JSON.parse(text.slice('SHELLS '.length));
  expect(s.places, 'forty tides: ten free places by the water each, the same on every screen').toMatchObject({ ten: true, blocked: 0, high: true, same: true });
  expect(s.places.wide, 'on many beaches').toBeGreaterThan(100);
  expect(s.lie).toEqual({ n: 10, float: 0, gulls: true });
  expect(s.detail, 'the fine shell close by, the light one far away').toEqual({ close: 'fine', off: 'light' });
  expect(s.word).toMatch(/The tide brought something in! Shells lie on the beach, .+\. Look for the gulls\./);
  expect(s.late, 'no word when the tide turns in a minute').toBe('');
  expect(s.pill, 'one tap picks up the nearest').toBe('Pick up shell');
  expect(s.walk.left, text).toBe(0);
  expect({ kinds: s.kinds, mine: s.mine, twice: s.twice, gullsLeft: s.gullsLeft, bag: s.bag }).toEqual({ kinds: true, mine: true, twice: 'You have this one already', gullsLeft: true, bag: true });
  expect(s.book, 'fifteen pictures, the missing ones as shadows').toEqual({ cells: 15, missing: true, shelves: s.hasDuplicates ? 7 : 6, says: true, name: 'Peach fan' });
  expect(s.next, 'the next tide').toEqual({ tide: 1, n: 10, word: true, kept: 10 });
  expect(s.pick, 'the picked collection').toMatchObject({ pick: 'moonlight', stays: true, all: 4 });
  expect(Math.abs(s.pick.half - 0.5), 'half of three hundred shells').toBeLessThan(0.1);
  expect(s.swap, 'take a friend\'s swap, offer one, take it back').toEqual({ offers: 3, none: 'You have no spare one of these', got: 1, whelks: 2, left: 2, offer: ['clam', 'deepblue'], clams: 2, back: 3 });
  expect(s.sell, 'spares, then the collection in two taps').toEqual({ spares: 18, once: 18, full: 318, bag: { windup: 1 }, sold: { storybook: 1 } });
  expect(errors).toEqual([]);
});

test('the small copy of the Blender collection matches the big one', () => {
  require('child_process').execFileSync('node', ['../tools/collection_lite.mjs', '--check'], { cwd: __dirname });
});

test('farmers market: buy from all four stalls, kiss a friend in the booth, take a photo, one round on the Ferris wheel', async ({ page }) => {
  const { text, errors } = await openGame(page, 'markettest', 'MARKET ', require('./fixtures-live-island.json'));
  const r = JSON.parse(text.slice(7));
  expect(r.reach, 'you can walk to every stall').toEqual([true, true, true, true]);
  expect(r.bought, 'one of each, for twice what the tavern pays').toEqual({ coins: 32, eggs: 1, goods: { milk: 1, truffle: 1, wool: 1 } });
  expect(r.food, 'soup at the pot, drinks at both tables, for the tavern\'s prices').toEqual([
    { kind: 'table', near: true, rows: 6, paid: 2 }, { kind: 'table', near: true, rows: 6, paid: 2 }, { kind: 'pot', near: true, rows: 1, paid: 4 }]);
  expect([r.kissPill, r.hearts, r.photoPill, r.photo]).toEqual(['Kiss Pal', [true, true], 'Take photo', true]);
  expect([r.boarded, r.off], 'on at the bottom, off at the bottom').toEqual([true, true]);
  expect(r.high, 'the gondola goes high up').toBeGreaterThan(6);
  expect(r.together, 'a friend sits beside you, both where you see them').toEqual({ moved: true, seen: true, apart: 0.7 });
  expect([r.full, r.next], 'two to a gondola, the third takes another one').toEqual([true, true]);
  expect(errors).toEqual([]);
});

test('bonfire: friends play and dance, you roast a marshmallow, play, sing, dance and walk away', async ({ page }) => {
  const { text, errors } = await openGame(page, 'bonfiretest', 'BONFIRE ', require('./fixtures-live-island.json'));
  const r = JSON.parse(text.slice(8));
  expect(r.pill).toBe('Join the bonfire');
  expect(r.friends, 'you see what your friends do').toEqual({ guitar: true, moved: true, ring: true, notes: true });
  expect([r.roasting, r.eatPill, r.ate]).toEqual([true, 'Eat it', 'Golden and gooey. Perfect!']);
  expect(r.tip, 'the marshmallow reaches the flames').toBeLessThan(0.8);
  expect([r.playing, r.guitar, r.singing, r.dancing, r.ring, r.left]).toEqual([true, true, true, true, true, true]);
  expect(r.stage, 'the free stage lifts you up').toBeGreaterThan(0.1);
  expect([r.danceDown, r.walkOff], 'you can dance and walk away from the stage').toEqual([true, true]);
  expect(errors).toEqual([]);
});

test('away: after half an hour the game asks, then leaves; the bonfire gives you longer; one tap brings you back', async ({ page }) => {
  const { text, errors } = await openGame(page, 'awaytest', 'AWAY ');
  const r = JSON.parse(text.slice(5));
  expect(r.idle).toEqual(['here', 'asked']);
  expect(r.tapped, 'a tap starts the time again').toEqual(['here', 'here']);
  expect(r.fire, 'an hour at the bonfire').toEqual(['here', 'asked']);
  expect(r.dancing, 'the tap does not stop your dance').toEqual(['here', 'dance']);
  expect(r.hidden, 'a short look at another tab').toEqual(['here', 'here']);
  expect([r.gone, r.left, r.card]).toEqual([['asked', 'gone'], true, true]);
  const back = page.waitForEvent('console', { predicate: (c) => c.text().startsWith('AWAY back'), timeout: 0 });
  await page.getByRole('button', { name: 'Come back' }).click();
  expect(JSON.parse((await back).text().slice(10)), 'your flowers come back with you').toEqual({ bouquet: 3, here: 'here' });
  expect(errors).toEqual([]);
});
