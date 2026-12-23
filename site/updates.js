// Notices when a newer version of the game is live. Netlify writes version.json with every deploy (netlify.toml):
// it names the state of site/, so a change to texts or tools outside it stays quiet.
// Every open game looks for itself, so nothing goes through the database. Without the file nothing happens.
const EVERY = 2 * 60 * 1000;

async function liveVersion() {
  try {
    const answer = await fetch('version.json', { cache: 'no-store' });
    return answer.ok ? (await answer.json()).version || null : null;
  } catch { return null; }                      // no connection: ask again later
}

const loaded = liveVersion();                   // asked while the game loads, so this is the version you play

// announce() is called once for every new version
export async function watchUpdates(announce) {
  let known = await loaded;
  async function look() {
    if (document.hidden) return;
    const live = await liveVersion();
    if (!live || live === known) return;
    const newer = known !== null;
    known = live;
    if (newer) announce();
  }
  setInterval(look, EVERY);
  document.addEventListener('visibilitychange', look);      // back in the game after a while
  look();
}
