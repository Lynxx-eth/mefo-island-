// what the player keeps between visits; works without storage too
const K = 'mefo-world-1', mem = { gold: 0, wins: 0, best: 0, car: 0 };
try { Object.assign(mem, JSON.parse(localStorage.getItem(K) || '{}')); } catch { }
export const save = { get: k => mem[k], set(k, v) { mem[k] = v; try { localStorage.setItem(K, JSON.stringify(mem)); } catch { } this.on?.(k, v); }, gold(n) { this.set('gold', Math.max(0, (mem.gold || 0) + n)); }, on: null };
