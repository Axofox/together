// Keeps the game's files on the phone between visits, so a second visit does not ask for each one again.
// Nobody gets stuck on an old file: files.json (written by every deploy, tools/pack.mjs) names a fingerprint for
// every file and is fetched anew each time the game is opened. A kept file is used only while its fingerprint is
// the same; without the list, everything comes from the network as if this worker were not there. The page itself
// is never kept.
const KEPT = 'together-files', base = new URL('./', self.location).href;
let list = null;

const load = () => (list = fetch(base + 'files.json', { cache: 'no-store' }).then(r => (r.ok ? r.json() : null)).then(async files => {
  if (files) {                                             // throw away what is no longer in use
    const now = new Set(Object.entries(files).map(([path, mark]) => new URL(path, base).href + '?v=' + mark));
    const cache = await caches.open(KEPT);
    await Promise.all((await cache.keys()).filter(r => !now.has(r.url)).map(r => cache.delete(r)));
  }
  return files;
}).catch(() => null));

self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));

async function answer(request, path) {
  const mark = (await (list ?? load()))?.[path];
  if (!mark) return fetch(request);
  const key = base + path + '?v=' + mark;
  const cache = await caches.open(KEPT).catch(() => null), kept = await cache?.match(key).catch(() => null);
  if (kept) return kept;
  const response = await fetch(request, { cache: 'no-cache' });
  if (response.status === 200) cache?.put(key, response.clone()).catch(() => {});      // a full phone keeps nothing more
  return response;
}

self.addEventListener('fetch', e => {
  const { request } = e, url = new URL(request.url);
  if (request.mode === 'navigate') { e.waitUntil(load()); return; }                    // the game is opened: ask for the list
  if (request.method !== 'GET' || request.headers.has('range') || url.search || !url.href.startsWith(base)) return;
  const path = decodeURIComponent(url.href.slice(base.length));
  if (path && path !== 'files.json' && path !== 'version.json') e.respondWith(answer(request, path));
});
