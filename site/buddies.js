// The robots from the robot store that follow their owner: Glim, a firefly with a lantern, Lug, a barrel on legs that carries
// a second log, and Gust, a flying bellows that blows its owner along (the speed itself: paceOf in site/net.js). Models: tools/robotstore.py. Prices and what they do: RULES.robots in site/net.js. Friends see them too.
import * as THREE from 'three';
import { loadPiece, lampLevel, haloMap } from './shops.js';
import { RULES } from './net.js';

export const BUDDIES = Object.keys(RULES.robots);
const clamp = (v, a, b) => Math.min(b, Math.max(a, v)), near = (from, to) => Math.atan2(Math.sin(to - from), Math.cos(to - from));
const BEHIND = 1.5, JUMP = 7;                       // Lug's distance on your trail; a longer jump is a teleport

// Each returns { obj, update(dt, owner), remove() }. owner: a Walker (x, y, yaw, obj, carrying, tired).
const MAKE = {
  async glim({ tools, scene, groundAt, mine }) {
    const model = await loadPiece('glim', tools), obj = new THREE.Group(), body = model.getObjectByName('glim');
    model.position.y = -body.position.y;             // its own middle is the zero point
    obj.add(model); scene.add(obj);
    const wings = ['wing_a', 'wing_b'].map(n => model.getObjectByName(n)), tail = model.getObjectByName('hook_light').position.clone().add(model.position);
    const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: haloMap(), color: '#ffb04a', blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, fog: false }));
    halo.position.copy(tail); halo.scale.setScalar(1.25); obj.add(halo);
    const lamp = mine ? new THREE.PointLight('#ffa04e', 0, 9, 1.5) : null;       // only your own is a real light: each one costs the phone
    if (lamp) { lamp.position.copy(tail); obj.add(lamp); }
    let t = Math.random() * 9, yaw = 0, lean = 0, placed = false;
    const at = new THREE.Vector3(), to = new THREE.Vector3(), old = new THREE.Vector3();
    return {
      obj,
      update(dt, w) {
        t += dt;
        const c = Math.cos(w.yaw), s = Math.sin(w.yaw), side = 0.78 + 0.10 * Math.sin(t * 0.7), back = -0.22 + 0.14 * Math.sin(t * 0.43 + 1);
        to.set(w.obj.position.x + c * side + s * back, w.obj.position.y + 1.16 + 0.07 * Math.sin(t * 1.9), w.obj.position.z - s * side + c * back);
        to.y = Math.max(to.y, groundAt(to.x, -to.z) + 0.8);
        if (!placed || at.distanceTo(to) > JUMP) { at.copy(to); yaw = w.yaw; placed = true; }
        old.copy(at);
        at.lerp(to, 1 - Math.exp(-dt * 3.6));
        const pace = dt > 0 ? Math.hypot(at.x - old.x, at.z - old.z) / dt : 0;
        yaw += near(yaw, pace > 0.6 ? Math.atan2(at.x - old.x, at.z - old.z) : w.yaw + 0.5 * Math.sin(t * 0.5)) * Math.min(1, dt * 5);
        lean += (clamp(pace * 0.10, 0, 0.35) - lean) * Math.min(1, dt * 5);
        obj.position.copy(at); obj.rotation.set(lean, yaw, 0.06 * Math.sin(t * 1.3), 'YXZ');
        const flap = Math.sin(t * 34) * 0.55 + 0.15;
        wings[0].rotation.z = -flap; wings[1].rotation.z = flap;
        const flame = lampLevel() * (1 + 0.05 * Math.sin(t * 7) + 0.03 * Math.sin(t * 12.3));
        halo.material.opacity = 0.12 + 0.6 * flame;
        if (lamp) lamp.intensity = 9 * flame * flame;
      },
      remove() { obj.removeFromParent(); halo.material.dispose(); lamp?.dispose(); },
    };
  },
  async lug({ tools, scene, groundAt, log, blocked }) {
    const obj = await loadPiece('lug', tools), node = (n) => obj.getObjectByName(n);
    scene.add(obj);
    const body = node('lug'), key = node('key'), legs = ['leg_a', 'leg_b', 'leg_c', 'leg_d'].map(node), pack = log.clone();
    pack.position.copy(node('hook_log').position); pack.scale.set(0.95, 0.95, 0.72); pack.visible = false; pack.castShadow = true; obj.add(pack);
    const trail = [];                                // where its owner walked, newest last: it takes the same way, so never through a wall
    const at = { x: 0, y: 0, h: null }, rest = legs.map(l => l.position.y), base = body.position.y;
    let phase = 0, stride = 0, yaw = 0, t = Math.random() * 9;
    function goal(w) {                               // the point BEHIND metres back along the trail
      let px = w.x, py = w.y, left = BEHIND;
      for (let i = trail.length - 1; i >= 0; i--) {
        const [x, y] = trail[i], d = Math.hypot(x - px, y - py);
        if (d >= left) { if (i > 1) trail.splice(0, i - 1); return [px + (x - px) * left / d, py + (y - py) * left / d]; }
        left -= d; px = x; py = y;
      }
      return [px, py];
    }
    function arrive(w) {                             // next to its owner, on free ground
      trail.length = 0;
      const spot = [2.6, 1.2, 0, 3.6, 5].map(a => [w.x - Math.sin(w.yaw + a - 2.6) * BEHIND, w.y + Math.cos(w.yaw + a - 2.6) * BEHIND]).find(p => !blocked(...p)) || [w.x, w.y];
      trail.push(spot); [at.x, at.y] = spot; at.h = null; yaw = w.yaw;
    }
    return {
      obj,
      update(dt, w) {
        t += dt;
        const last = trail[trail.length - 1];
        if (!last || Math.hypot(w.x - last[0], w.y - last[1]) > JUMP) arrive(w);
        else if (Math.hypot(w.x - last[0], w.y - last[1]) > 0.25) trail.push([w.x, w.y]);
        let [gx, gy] = goal(w);
        const dx = gx - at.x, dy = gy - at.y, k = 1 - Math.exp(-dt * 6);
        let mx = dx * k, my = dy * k;
        const ox = at.x + mx - w.x, oy = at.y + my - w.y, gap = Math.hypot(ox, oy);
        if (gap < 0.75 && gap > 1e-3) {              // you turned round and walk into it: it steps aside
          const nx = w.x + ox / gap * 0.75, ny = w.y + oy / gap * 0.75;
          if (!blocked(nx, ny)) { mx = nx - at.x; my = ny - at.y; }
        }
        at.x += mx; at.y += my;
        const pace = dt > 0 ? Math.min(6, Math.hypot(mx, my) / dt) : 0;
        stride += (clamp(pace / 2.2, 0, 1) - stride) * Math.min(1, dt * 8);
        phase += dt * (2 + pace * 3.4);
        if (pace > 0.25) yaw += near(yaw, Math.atan2(mx, -my)) * Math.min(1, dt * 8);
        const h = groundAt(at.x, at.y);
        at.h = at.h == null || Math.abs(h - at.h) > 1.5 ? h : at.h + (h - at.h) * Math.min(1, dt * 14);
        const fx = Math.sin(yaw) * 0.3, fy = -Math.cos(yaw) * 0.3, slope = Math.atan2(groundAt(at.x + fx, at.y + fy) - groundAt(at.x - fx, at.y - fy), 0.6);
        obj.position.set(at.x, at.h, -at.y); obj.rotation.set(clamp(-slope, -0.4, 0.4), yaw, 0, 'YXZ');
        legs.forEach((l, i) => { const p = phase + (i === 0 || i === 3 ? 0 : Math.PI); l.rotation.x = Math.sin(p) * 0.55 * stride; l.position.y = rest[i] + Math.max(0, -Math.cos(p)) * 0.05 * stride; });   // it trots: opposite legs together
        body.position.y = base + Math.abs(Math.sin(phase)) * 0.035 * stride + Math.sin(t * 1.8) * 0.006;
        body.rotation.z = Math.sin(phase) * 0.035 * stride;
        pack.position.y = node('hook_log').position.y + body.position.y - base;
        pack.visible = !!w.carrying;
        key.rotation.z += dt * (0.9 + 5 * stride);
      },
      remove() { obj.removeFromParent(); },
      get at() { return [at.x, at.y]; },
    };
  },
  async gust({ tools, scene, groundAt }) {
    const model = await loadPiece('gust', tools), obj = new THREE.Group(), node = (n) => model.getObjectByName(n);
    model.position.y = -node('folds').position.y;      // the hinge is the zero point
    obj.add(model); scene.add(obj);
    const boards = [node('board_a'), node('board_b')], folds = node('folds'), rotors = [node('rotor_a'), node('rotor_b')], REST = 17 * Math.PI / 180;     // the boards' opening in the model, A in tools/robotstore.py
    const breath = Array.from({ length: 3 }, () => new THREE.Sprite(new THREE.SpriteMaterial({ map: haloMap(), color: '#f4f7ff', depthWrite: false, transparent: true, opacity: 0 })));   // the wind you can see
    obj.add(...breath);
    let t = Math.random() * 9, yaw = 0, lean = 0, blow = 0, pump = 0, placed = false;
    const at = new THREE.Vector3(), to = new THREE.Vector3(), old = new THREE.Vector3();
    return {
      obj,
      update(dt, w) {
        t += dt;
        const c = Math.cos(w.yaw), s = Math.sin(w.yaw), side = -0.72 + 0.05 * Math.sin(t * 0.8), back = -0.72 + 0.05 * Math.sin(t * 0.6 + 1);
        to.set(w.obj.position.x + c * side + s * back, w.obj.position.y + (w.tired ? 0.72 : 0.95) + 0.05 * Math.sin(t * 2.1), w.obj.position.z - s * side + c * back);
        to.y = Math.max(to.y, groundAt(to.x, -to.z) + 0.55);
        if (!placed || at.distanceTo(to) > JUMP) { at.copy(to); yaw = w.yaw; placed = true; }
        old.copy(at);
        at.lerp(to, 1 - Math.exp(-dt * 11));
        const pace = dt > 0 ? Math.hypot(at.x - old.x, at.z - old.z) / dt : 0;
        yaw += near(yaw, Math.atan2(w.obj.position.x - at.x, w.obj.position.z - at.z)) * Math.min(1, dt * 7);      // the nose points at your back
        lean += (clamp(pace * 0.05, 0, 0.2) - lean) * Math.min(1, dt * 5);
        obj.position.copy(at); obj.rotation.set(lean, yaw, 0.05 * Math.sin(t * 1.5), 'YXZ');
        blow += ((pace > 1 && !w.tired ? 1 : 0) - blow) * Math.min(1, dt * 5);
        pump += dt * (1.6 + 7.4 * blow);
        const open = REST * (1 + (0.10 + 0.32 * blow) * Math.sin(pump));                 // it breathes, and pumps while you walk
        boards[0].rotation.x = REST - open; boards[1].rotation.x = open - REST;
        folds.scale.y = Math.tan(open) / Math.tan(REST);
        rotors[0].rotation.y += dt * 24; rotors[1].rotation.y -= dt * 24;
        breath.forEach((b, i) => { const k = (pump / (2 * Math.PI) + i / 3) % 1; b.position.set(0.05 * Math.sin(i * 2 + pump), 0.02, 0.44 + 0.6 * k); b.scale.setScalar(0.16 + 0.42 * k); b.material.opacity = 0.9 * blow * Math.sin(Math.PI * k); });
      },
      remove() { obj.removeFromParent(); for (const b of breath) b.material.dispose(); },
      get blow() { return blow; },
    };
  },
};

// Keeps the robots next to their owners. env: { tools, scene, groundAt, blocked(x, y), log }
export function createBuddies(env) {
  const all = new Map();                             // owner -> Map(kind -> robot, null while it loads)
  function set(w, kinds, mine = false) {             // what this player owns now; anything unknown is ignored
    const want = BUDDIES.filter(k => Array.isArray(kinds) && kinds.includes(k));
    if (!all.has(w)) { if (!want.length) return; all.set(w, new Map()); }
    const have = all.get(w);
    for (const [k, r] of have) if (!want.includes(k)) { r?.remove(); have.delete(k); }
    for (const k of want) if (!have.has(k)) {
      have.set(k, null);
      MAKE[k]({ ...env, mine }).then(r => { if (all.get(w) === have && have.has(k)) have.set(k, r); else r.remove(); })
        .catch(e => { have.delete(k); console.warn('Robot could not load', k, e); });
    }
  }
  return {
    set,
    remove(w) { all.get(w)?.forEach(r => r?.remove()); all.delete(w); },
    of: (w) => all.get(w),
    update(dt, you) {
      for (const [w, have] of all) for (const r of have.values()) {
        if (!r) continue;
        r.obj.visible = w === you || Math.hypot(w.x - you.x, w.y - you.y) < 90;
        if (r.obj.visible) r.update(dt, w);
      }
    },
  };
}
