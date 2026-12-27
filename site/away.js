// Nobody there: the game leaves the island (Tina, 2026-12-27). A forgotten tab still gets every message your friends
// send, and each one counts for the database's plan. Everything you own is saved, so coming back is a fresh start of
// the game: one tap, no login, the same place.
const MIN = 60000;
export const AWAY = { idle: 30 * MIN,      // without a tap, a key or a turn of the wheel
  fire: 60 * MIN,                          // at the bonfire: one tap and you dance for as long as you like
  warn: 2 * MIN,                           // so long before that the game asks if you are still there
  hidden: 5 * MIN };                       // another tab, a locked phone

// limit(): how long you may do nothing right now. warn(on): show or hide the question. leave(byItself): leave the island;
// byItself: you were in another tab, so you come back without a tap. back(): you look at the game again after that.
export function watchAway({ limit, warn, leave, back, now = Date.now }) {
  let touched = now(), hiddenAt = document.hidden ? now() : null, asking = false, gone = false;
  const ask = (on) => { if (on !== asking) warn(asking = on); };
  const go = (byItself) => { if (gone) return; ask(false); gone = true; leave(byItself); };
  function look() {
    if (gone) return;
    if (hiddenAt != null && now() - hiddenAt >= AWAY.hidden) return go(true);
    const left = limit() - (now() - touched);
    if (left <= 0) go(document.hidden); else ask(left <= AWAY.warn);
  }
  // look first: a computer that slept for hours wakes up with your tap, and by then you are long gone
  const touch = () => { look(); if (!gone) { touched = now(); ask(false); } };
  for (const what of ['pointerdown', 'keydown', 'input', 'wheel']) addEventListener(what, touch, { capture: true, passive: true });
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) { hiddenAt ??= now(); return; }
    look();                                                // a phone stands still while it is locked: only now it can see how long that was
    hiddenAt = null;
    if (gone) back(); else touch();
  });
  setInterval(look, 1000);
  return { look, get gone() { return gone; } };
}

// Starting again without a connection would open the island for you alone: wait until the site answers.
export async function online(every = 3000) {
  for (;;) {
    try { await fetch('version.json', { cache: 'no-store', signal: AbortSignal.timeout?.(8000) }); return; } catch { /* not yet */ }
    await new Promise(r => setTimeout(r, every));
  }
}
