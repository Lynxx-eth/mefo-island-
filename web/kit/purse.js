// coins, what you own and what you have picked. Game coins only: they are won by playing, never bought.
// MEFO can keep all of it in their own system: new Purse({ store: { load: async () => data, save: async data => {} } })
// or listen with purse.on('buy', e => ...) and call purse.set({...}) whenever their server answers.
import { ITEMS } from './items.js';
const KEY = 'mefo-world-purse', here = { load: () => { try { return JSON.parse(localStorage.getItem(KEY)); } catch { return null; } }, save: d => { try { localStorage.setItem(KEY, JSON.stringify(d)); } catch { } } };
export const PRIZE = { gold: 300, silver: 200, bronze: 120 };
export class Purse {
  constructor({ store = here, start = 300 } = {}) { this.store = store; this.coins = start; this.owned = []; this.worn = {}; this.fns = {}; this.ready = Promise.resolve(store.load()).then(d => { if (d) this.set(d); }, () => { }); }
  on(n, f) { (this.fns[n] ||= new Set()).add(f); return () => this.fns[n].delete(f); }
  emit(type, d = {}) { for (const n of [type, '*']) for (const f of this.fns[n] || []) f({ type, ...d, purse: this }); }
  get data() { return { coins: this.coins, owned: [...this.owned], worn: { ...this.worn } }; }
  set(d) { if (Number.isFinite(d.coins)) this.coins = Math.max(0, Math.floor(d.coins)); if (Array.isArray(d.owned)) this.owned = [...new Set(d.owned)].filter(i => ITEMS[i]); if (d.worn) { this.worn = {}; for (const k of ['hand', 'friend', 'trail']) if (this.owned.includes(d.worn[k]) && ITEMS[d.worn[k]].use === k) this.worn[k] = d.worn[k]; } this.emit('change'); }
  keep() { this.store.save(this.data); this.emit('change'); }
  has(id) { return this.owned.includes(id); }
  picked(id) { return this.worn[ITEMS[id].use] === id; }
  earn(n, why = '') { this.coins += Math.max(0, Math.floor(n)); this.keep(); this.emit('earn', { coins: n, why }); }
  // can this be bought on this map?
  sold(id, map) { return !ITEMS[id].map || ITEMS[id].map === map; }
  buy(id, map) { const it = ITEMS[id]; if (!it || this.has(id)) return { ok: false, why: 'You already own it' }; if (!this.sold(id, map)) return { ok: false, why: 'Sold on another island' }; if (this.coins < it.price) return { ok: false, why: `You need ${it.price - this.coins} more coins` }; this.coins -= it.price; this.owned.push(id); this.worn[it.use] = id; this.keep(); this.emit('buy', { id }); return { ok: true }; }
  // pick something you own, or put it away if it is already picked
  pick(id) { if (!this.has(id)) return false; const u = ITEMS[id].use; if (this.worn[u] === id) delete this.worn[u]; else this.worn[u] = id; this.keep(); this.emit('pick', { id, on: this.worn[u] === id }); return true; }
}
