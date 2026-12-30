// Plays the rules of a map. It only needs to know where the player is, so it works the same for a flying camera,
// for someone on foot, and for any character. No keys, no screen, no character code in here.
//
//   const game = new Rules(map);            // uses map.rules
//   game.on('win', e => ...);               // start, step, got, wrong, hit, low, tick, win, lose, stop
//   game.start();
//   game.update(dt, playerPosition);        // every frame while playing
//   game.state                              // plain data: safe to send over a network or to draw a screen from
import * as THREE from 'three';
import { Markers } from './markers.js';

const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const flat = (p, q) => Math.hypot(p.x - q.x, p.z - q.z);

export class Rules {
  constructor(map, spec = map.rules, { show = true, scale = 1, seed = 1 } = {}) {
    this.map = map; this.spec = spec; this.fns = {}; this.reach = scale; this.seed = seed;
    this.view = show ? new Markers(map) : null; this.status = 'off'; this.reset();
  }
  on(name, fn) { (this.fns[name] ||= new Set()).add(fn); return () => this.fns[name].delete(fn); }
  emit(name, data = {}) { const e = { type: name, ...data, state: this.state }; for (const n of [name, '*']) for (const f of this.fns[n] || []) f(e); }
  random() { this.seed = (this.seed * 16807) % 2147483647; return this.seed / 2147483647; }

  // [x, metres north] sits on the ground, [x, north, y] is exact
  spot(a) { const [x, n, y] = a; return new THREE.Vector3(x, y ?? this.map.ground(x, -n) + 1.3, -n); }

  reset() {
    this.i = 0; this.time = 0; this.lives = this.spec?.lives ?? 3; this.safe = 0; this.meter = 1; this.warned = false; this.level = null; this.done = 0; this.held = 0; this.lap = 0; this.cargo = false; this.medal = null; this.why = ''; this.where = null; this.hunters = []; this.bolts = []; this.boltIn = 3; this.radius = null; this.left_ = [];
  }
  get goal() { return this.spec.goals[this.i]; }
  get state() {
    const s = this.spec, g = this.goal; if (!s) return { status: 'none' };
    return { status: this.status, name: s.name, step: this.i + 1, steps: s.goals.length, goal: g ? this.words(g) : '', done: this.count(g), need: this.need(g), time: this.time, left: s.time ? Math.max(0, s.time - this.time) : null, lives: this.lives, meter: s.meter ? { name: s.meter.name, value: this.meter } : null, carrying: this.cargo, target: this.target(), level: this.level, circle: this.radius, medal: this.medal, why: this.why };
  }
  words(g) { return g.type === 'carry' ? (this.cargo ? g.drop || 'Bring it back' : g.say) : g.say; }
  need(g) { return !g ? 0 : g.type === 'hold' ? g.secs : g.type === 'survive' ? g.secs : g.type === 'reach' ? 1 : g.type === 'gates' ? g.at.length * (g.laps || 1) : g.type === 'carry' ? g.from.length : g.need || g.at.length; }
  count(g) { return !g ? 0 : g.type === 'hold' || g.type === 'survive' ? Math.floor(this.held) : this.done; }
  // where to go next, for an arrow or a map
  target() { const g = this.goal; if (!g || this.status !== 'play') return null; const l = this.live(); if (!l.length) return null; let b = l[0], bd = 1e9; if (this.where) for (const q of l) { const d = q.p.distanceTo(this.where); if (d < bd) { bd = d; b = q; } } return [b.p.x, b.p.y, b.p.z]; }
  // the points that count right now
  live() {
    const g = this.goal, L = this.left_; if (!g) return [];
    if (g.type === 'gates' || g.type === 'order') return L.length ? [L[this.done % L.length]] : []; if (g.type === 'carry') return this.cargo ? [this.home] : L.filter(q => !q.got); return L.filter(q => !q.got);
  }

  start() { this.reset(); this.status = 'play'; this.begin(); this.hazards(); this.emit('start'); return this; }
  stop() { if (this.status === 'off') return; this.status = 'off'; this.view?.clear(); this.map.setLevel?.(null); this.emit('stop'); }
  dispose() { this.stop(); this.view?.dispose(); this.fns = {}; }
  begin() { // set up the current step
    const g = this.goal; this.done = 0; this.held = 0; this.cargo = false; const at = g.type === 'carry' ? g.from : g.type === 'survive' ? [] : g.type === 'reach' || g.type === 'hold' ? [g.at] : g.at;
    this.left_ = at.map((a, i) => ({ p: this.spot(a), i, got: false })); this.home = g.type === 'carry' ? { p: this.spot(g.to), i: 0 } : null; this.view?.goal(g, this.left_, this.home);
  }
  hazards() {
    const s = this.spec; for (const h of s.hazards || []) {
      if (h.type === 'hunt') for (const a of h.at.slice(0, h.n || 99)) { const p = this.spot(a); this.hunters.push({ h, p, home: p.clone(), rest: 0 }); }
      if (h.type === 'rise') this.level = h.from; if (h.type === 'circle') this.radius = h.from;
    }
    this.view?.hazards(s.hazards || [], this);
  }

  hit(what) {
    if (this.safe > 0 || this.status !== 'play') return; this.safe = 2.2; this.lives--; this.why = what; this.emit('hit', { what, lives: this.lives });
    if (this.cargo) { this.cargo = false; for (const q of this.left_) q.held = false; }
    if (this.lives <= 0) this.end(false, what);
  }
  end(won, why = '') {
    this.status = won ? 'won' : 'lost'; this.why = why; const m = this.spec.medals; if (won && m) this.medal = this.time <= m[0] ? 'gold' : this.time <= m[1] ? 'silver' : 'bronze';
    this.view?.clear(); this.map.setLevel?.(null); this.emit(won ? 'win' : 'lose', { why, medal: this.medal, time: this.time });
  }
  got(q, name = 'got') { this.done++; this.emit(name, { index: q.i, at: q.p.toArray(), done: this.done, need: this.need(this.goal) }); const m = this.spec.meter; if (m?.give) this.meter = clamp(this.meter + m.give, 0, 1); if (this.done >= this.need(this.goal)) this.next(); }
  next() { this.i++; if (this.i >= this.spec.goals.length) { this.end(true); return; } this.begin(); this.emit('step', { step: this.i + 1 }); }

  update(dt, pos) {
    const p = (this.where ||= new THREE.Vector3()).copy(pos); if (this.status !== 'play') { this.view?.update(dt, p, this); return; }
    dt = Math.min(dt, .1); this.time += dt; if (this.safe > 0) this.safe -= dt; const s = this.spec, g = this.goal;
    if (s.time && this.time >= s.time) { this.end(false, s.late || 'Out of time'); return; }
    this.goalTick(g, p, dt); if (this.status !== 'play') return; for (const h of s.hazards || []) { this.hazard(h, p, dt); if (this.status !== 'play') return; } this.meterTick(p, dt); if (this.status !== 'play') return;
    this.view?.update(dt, p, this);
  }
  goalTick(g, p, dt) {
    const r = (g.r || 2.6) * this.reach;
    if (g.type === 'survive') { this.held += dt; if (this.held >= g.secs) this.next(); return; }
    if (g.type === 'hold') { const c = this.left_[0].p, in_ = flat(p, c) < r && Math.abs(p.y - c.y) < (g.tall || 7); if (in_) this.held += dt; else if (g.away === 'drain') this.held = Math.max(0, this.held - dt * .5); this.inside = in_; if (this.held >= g.secs) this.next(); return; }
    for (const q of this.live()) {
      if (q.p.distanceTo(p) > r) continue;
      if (g.type === 'carry') { if (this.cargo) { this.cargo = false; const c = this.left_.find(k => k.held); if (c) { c.held = false; c.got = true; } this.got(this.home, 'got'); } else { this.cargo = true; q.held = true; this.emit('pick', { index: q.i }); } return; }
      if (g.type === 'collect') { q.got = true; this.got(q); return; } this.got(q); return;
    }
    if (g.type === 'order' && g.strict !== false && this.done > 0) for (const q of this.left_) if (q.i > this.done && q.p.distanceTo(p) < r * .8 && !(q.miss > 0)) { q.miss = 1; this.done = 0; this.emit('wrong', { index: q.i }); return; }
    if (g.type === 'order') for (const q of this.left_) if (q.miss && q.p.distanceTo(p) > r * 1.4) q.miss = 0;
  }
  hazard(h, p, dt) {
    if (h.step && this.i + 1 < h.step) return; const t = this.time - (h.after || 0); if (t < 0) return;
    if (h.type === 'rise') { const k = clamp(t / h.secs, 0, 1); this.level = h.from + (h.to - h.from) * k; this.map.setLevel?.(this.level); if (p.y < this.level + .2) this.hit(h.what); }
    if (h.type === 'circle') { const k = clamp(t / h.secs, 0, 1); this.radius = h.from + (h.to - h.from) * k; const c = this.spot(h.at); this.out = flat(p, c) > this.radius; if (this.out && (this.burn = (this.burn || 0) + dt) > (h.grace || 3)) { this.burn = 0; this.hit(h.what); } if (!this.out) this.burn = 0; }
    if (h.type === 'sweep') { const c = this.spot(h.at), a = this.sweepAngle(h), d = flat(p, c); if (d > (h.inner || 1.5) && d < h.len && p.y < c.y + (h.tall || 2.2) && p.y > c.y - 3) for (let i = 0; i < h.arms; i++) { const b = a + i / h.arms * 6.28318, along = (p.x - c.x) * Math.cos(b) + (p.z - c.z) * Math.sin(b), off = Math.abs(-(p.x - c.x) * Math.sin(b) + (p.z - c.z) * Math.cos(b)); if (along > 0 && off < (h.width || .9)) this.hit(h.what); } }
    if (h.type === 'strike') {
      this.boltIn -= dt; if (this.boltIn <= 0) { this.boltIn = h.every * (.75 + .5 * this.random()); const a = this.random() * 6.283, d = this.random() * (h.spread || 5); const q = new THREE.Vector3(p.x + Math.cos(a) * d, 0, p.z + Math.sin(a) * d); q.y = this.map.ground(q.x, q.z, p.y + 1); if (q.y < -50) q.y = p.y - 2; this.bolts.push({ p: q, t: h.warn || 1.7, r: h.r || 3, h }); this.emit('warn', { at: q.toArray() }); }
      for (const b of this.bolts) if (b.h === h && !b.off) { b.t -= dt; if (b.t <= 0) { b.off = true; b.fade = .5; this.emit('strike', { at: b.p.toArray() }); if (flat(p, b.p) < b.r && p.y < b.p.y + (h.tall || 14)) this.hit(h.what); } } this.bolts = this.bolts.filter(b => !b.off || (b.fade -= dt) > 0);
    }
    if (h.type === 'hunt') for (const q of this.hunters) if (q.h === h) {
      const d = q.p.distanceTo(p); q.rest -= dt; const chase = q.rest <= 0 && d < (h.sees || 16) && q.home.distanceTo(p) < (h.leash || 34), to = chase ? p : q.home, v = (chase ? h.speed : h.speed * .6) * dt, L = q.p.distanceTo(to); q.chase = chase; if (L > .05) q.p.lerp(to, Math.min(1, v / L)); if (d < (h.r || 1.5) && q.rest <= 0) { q.rest = 4.5; this.hit(h.what); if (this.status !== 'play') return; }
    }
  }
  sweepAngle(h) { return Math.max(0, this.time - (h.after || 0)) * h.speed * (1 + (h.faster || 0) * this.time / 60); }
  meterTick(p, dt) {
    const m = this.spec.meter; if (!m) return; let use = m.when === 'under' ? p.y < (this.map.water ?? 0) - .5 : true; for (const [x, n, y, r] of m.refill || []) if (Math.hypot(p.x - x, p.z + n) < r && (y === null || y === undefined || Math.abs(p.y - y) < Math.max(5, r))) use = null;
    this.meter = clamp(this.meter + (use === true ? -dt / m.secs : dt / (m.fill || 2)), 0, 1); if (this.meter < .3 && !this.warned) { this.warned = true; this.emit('low', { name: m.name }); } if (this.meter > .5) this.warned = false; if (this.meter <= 0) { this.meter = .55; this.hit(m.empty); }
  }
}
