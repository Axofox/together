// Walking, told to friends in few messages. Every message counts once for you and once for each friend who gets it, and
// the database's plan has a limit, so nobody sends every step. You send where you are and the way you are going (`go`),
// and every screen walks you along it. Your own screen walks the same way beside you: that is what friends see right
// now. Only when it is no longer where you really are, or you do something new, the next message goes out.
//
// go: { pace: metres a second, hill: slower uphill like Walker.update, way: [[x, y], ...] corners still to come }, or null: standing.

export const SEND = { every: 0.3,      // seconds between two messages at least
  stop: 0.1,                           // but you stopped: friends hear it sooner, or they see you walk on
  still: 30, walking: 10,              // a sign of life when nothing changed, in case a message got lost
  off: 0.8, ice: 1.3, rest: 0.3,       // metres friends may see you beside the real place: walking, skating, standing
  turn: 0.35,                          // the same for the way you face, in radians
  ahead: 3,                            // keys and gliding have no goal: friends see you go straight on for so many seconds
  track: 60 };                         // seconds between two updates of the place where newcomers find you

const CORNER = 0.35, MAX = 400, FAST = 15;
const angle = (a) => Math.abs(Math.atan2(Math.sin(a), Math.cos(a)));

// One step along the way, for a friend on your screen and for yourself as friends see you. at: { x, y, yaw, go }
export function follow(at, dt, groundAt) {
  const go = at.go, to = go?.way[0];
  if (!to) { at.go = null; return at; }
  const dx = to[0] - at.x, dy = to[1] - at.y, d = Math.hypot(dx, dy);
  if (d < CORNER) { go.way.shift(); if (!go.way.length) at.go = null; return at; }
  const ux = dx / d, uy = dy / d;
  const grade = go.hill ? (groundAt(at.x + ux * 0.7, at.y + uy * 0.7) - groundAt(at.x, at.y)) / 0.7 : 0;      // the hills, the same as in Walker.update
  const step = Math.min(d, go.pace * Math.max(0.55, Math.min(1.18, 1 - grade * 0.9)) * dt);
  at.x += ux * step; at.y += uy * step; at.yaw = Math.atan2(ux, -uy);
  return at;
}

// A message took a while (the friend's villager was still loading): walk on for that long.
export function catchUp(at, seconds, groundAt) {
  for (let t = Math.min(seconds, 60); t > 0 && at.go; t -= 0.1) follow(at, Math.min(t, 0.1), groundAt);
  return at;
}

// What a friend sends is checked: a wrong number must not break your game. A game from before this sends no way.
export function readGo(go) {
  if (!go || !Array.isArray(go.way) || !(go.pace > 0)) return null;
  const way = go.way.slice(0, MAX).filter(p => Array.isArray(p) && Number.isFinite(p[0]) && Number.isFinite(p[1])).map(p => [p[0], p[1]]);
  return way.length ? { pace: Math.min(FAST, go.pace), hill: !!go.hill, way } : null;
}

// Decides when friends need to hear from you. tick() gives the message, or null.
export function createTeller(groundAt) {
  let seen = null, said = '', since = 0, goal = null, was = null, v = [0, 0];
  const round = (n) => +n.toFixed(2);
  return {
    again() { said = null; },                          // somebody new, or a new look: tell everything at the next chance
    // w: your villager. state: what else friends must know. fixed: the clock moves you on every screen (wheel, dance).
    tick(dt, w, state, { fixed = false, pause = false } = {}) {
      since += dt;
      const jump = was ? Math.hypot(w.x - was[0], w.y - was[1]) : 0;
      if (jump > 2) v = [0, 0];                        // you teleported, that was no walking
      else if (was && dt > 0) { const k = Math.min(1, dt * 12); v = [0, 1].map(i => v[i] + (((i ? w.y : w.x) - was[i]) / dt - v[i]) * k); }
      was = [w.x, w.y];
      if (seen) follow(seen, dt, groundAt);
      const pace = Math.hypot(...v);
      const going = pause || fixed ? null : w.target ? 'way' : w.going && pace > 0.2 ? 'on' : null;
      const key = JSON.stringify(state), off = seen ? Math.hypot(seen.x - w.x, seen.y - w.y) : Infinity;
      const stopped = !going && !fixed && !!seen?.go;
      const ends = going === 'way' ? w.path?.at(-1) ?? w.target : null;
      const due = key !== said || since > (going ? SEND.walking : SEND.still) || stopped
        || (going ? off > (w.onIce ? SEND.ice : SEND.off) || !seen.go || !!(ends && goal && Math.hypot(ends[0] - goal[0], ends[1] - goal[1]) > 2)
          : !fixed && (off > SEND.rest || (!w.acting && angle(seen.yaw - w.yaw) > SEND.turn)));
      if (!due || since < (stopped ? SEND.stop : SEND.every)) return null;
      const go = going === 'way' ? { pace: round(w.onIce ? Math.max(1.5, pace) : w.speed), hill: !w.onIce, way: [w.target, ...(w.path ?? [])].map(p => p.map(round)) }
        : going ? { pace: round(w.onIce ? pace : w.speed), hill: !w.onIce, way: [[0, 1].map(i => round((i ? w.y : w.x) + v[i] / pace * (w.onIce ? pace : w.speed) * SEND.ahead))] } : null;
      const msg = { x: round(w.x), y: round(w.y), yaw: round(w.yaw), go, ...state };
      seen = { x: msg.x, y: msg.y, yaw: msg.yaw, go: readGo(go) };
      since = 0; said = key; goal = ends;
      return msg;
    },
  };
}
