// MEFO World Kit. One call loads any map into a three.js game.
//
//   import { MAPS, loadMap } from './kit/index.js';
//   const map = await loadMap('volcano', { renderer });
//   // every frame:
//   map.update(dt, { camera, position: player.position });
//   map.prepare(camera);                       // draws the water reflection
//   renderer.render(map.scene, camera);
//
// See docs/IMPORT.md for the full guide.
import * as THREE from 'three';
import { BASE } from './pack.js';
import { PLACES } from './places.js';
import { buildCastle } from './castle.js';
import { buildThrone, buildHall } from './rooms.js';
import { Body } from './body.js';
import { Joined, AT } from './joined.js';
import { Under } from './under.js';
import { WILD } from './life.js';
import { kit as shared } from './world.js';
import { bake, HEROSUN } from './light.js';
import { BOOK } from './book.js';
import { Rules } from './rules.js';
import { Picture } from './picture.js';
import { Purse, PRIZE } from './purse.js';
import { ITEMS, makeItem } from './items.js';
import { Gear } from './shop.js';
export { Rules, Body, Picture, Purse, PRIZE, ITEMS, makeItem, Gear };
export const VERSION = '2.0.0';

const HOME = {
  castle: { title: 'Castle Island', line: 'Waterfalls, a stone bridge and a castle on the cliff', bytes: 6.5e6, home: 'beach', build: buildCastle, spots: { beach: [[10 * Math.sin(-64 * .062), null, 70], Math.PI], keepOut: [[0, 15, -100.1], 0] }, doors: [{ x: 0, y: 15, n: -101.4, r: 2.6, label: 'Enter the castle', go: 'throneIn' }, { x: 12.5, y: 2, n: 74, r: 4.5, label: 'Set sail', map: true }] },
  throne: { title: 'The throne room', line: 'Inside the castle', bytes: 10.8e6, home: 'throneIn', inside: 'castle', build: buildThrone, spots: { throneIn: [[0, .43, 10.3], Math.PI], throneSide: [[1.5, .43, -4.25], -Math.PI / 2] }, doors: [{ x: 0, y: .4, n: 14.3, r: 2.0, label: 'Go outside', go: 'keepOut' }, { x: 5.0, y: .4, n: -4.25, r: 1.7, label: "King's Hall", go: 'hallIn' }] },
  hall: { title: "The King's Hall", line: 'Where the maps are kept', bytes: 6.9e6, home: 'hallIn', inside: 'castle', build: buildHall, spots: { hallIn: [[3.3, .41, -4.6], -Math.PI / 2] }, doors: [{ x: 7.1, y: .4, n: -4.7, r: 1.7, label: 'Throne room', go: 'throneSide' }] },
};
const INSIDE = { skyhall: 'cloud', casino: 'mefo', icehall: 'frost' }, ALL = { ...HOME, ...PLACES }, where = {}; for (const id in ALL) for (const s in ALL[id].spots) where[s] = id;
const ORDER = ['castle', 'mefo', 'volcano', 'jungle', 'cloud', 'canyon', 'sunken', 'arena', 'pirate', 'frost', 'haunt', 'redfang', 'dune', 'black', 'legion', 'bloom', 'throne', 'hall', 'casino', 'skyhall', 'icehall'];

// what every map is, before loading anything: names, start points, doors and rules
export const MAPS = Object.fromEntries(ORDER.filter(id => ALL[id]).map(id => { const p = ALL[id]; return [id, {
  id, title: p.title.replace(/^the /, 'The '), line: p.line || '', inside: p.inside || INSIDE[id] || null, bytes: p.bytes, start: p.home,
  spawns: Object.fromEntries(Object.entries(p.spots).map(([k, [[x, y, z], h]]) => [k, { x, y, z, heading: h }])), // y is null when it is simply the ground
  doors: (p.doors || []).filter(d => d.go || d.map).map(d => ({ x: d.x, y: d.y, z: d.n, r: d.r, label: d.label, to: d.go ? { map: where[d.go], spawn: d.go } : null })), // to is null at a harbour: open your own map screen
  rules: BOOK[id]?.rules || null, tour: BOOK[id]?.tour || null,
}]; }));

export class WorldMap {
  constructor(id, z, opt) {
    this.z = z; this.id = id; this.info = MAPS[id]; this.scene = z.scene; this.solid = z.solid; this.indoor = !!z.indoor; this.water = z.water; this.rules = this.info.rules; this.time = 0; this.opt = opt; this.low = opt.quality === 'low'; this.p = new THREE.Vector3(); this.a = new THREE.Vector3(); this.b = new THREE.Vector3(); this.c = { point: new THREE.Vector3() }; this.frame = 0; this.stub = { grounded: false, swimming: false, diving: false, wade: 0, vy: 0 };
    this.showroom = z.showroom || null; if (this.showroom) this.showroom.title = i => MAPS[i]?.title || i;
    if (z.under) this.sea = new Under(z, this.low); z.scene.traverse(o => { if (o.isLight) o.layers.enable(1); }); if (z.sun) z.sun.castShadow = !!opt.shadows; this.ownLevel = !!z.setLevel; this.ceiling = z.indoor ? z.ceil || 9 : z.cfg?.ceil || 90; this.resize();
  }
  // where a named start point is, on the ground: { x, y, z, heading }
  spawn(name = this.info.start) { const s = this.info.spawns[name] || Object.values(this.info.spawns)[0], y = s.y ?? this.z.height(s.x, s.z); return { ...s, y }; }
  // height of whatever you would stand on at x, z. Give fromY to look down from there (under roofs and bridges)
  ground(x, z, fromY) { const land = this.z.height ? this.z.height(x, z) : -1e3, top = fromY ?? (this.indoor ? this.ceiling - .5 : 400); const d = this.solid.ray(this.a.set(x, top, z), DOWN, 800), s = d === null ? -1e3 : top - d; return land > top ? s : Math.max(land, s); }
  // first wall or ground from a point along a direction (length 1): metres, or null
  ray(from, dir, far = 100) { let h = this.solid.ray(from, dir, far); if (this.z.height) { let s = 0; const q = this.b; while (s < (h ?? far)) { q.copy(from).addScaledVector(dir, s); const g = q.y - this.z.height(q.x, q.z); if (g < .02) { h = s; break; } s += Math.max(.12, g * .45); } } return h; }
  // lava, a long fall and so on: words to show the player, or null when the spot is fine
  danger(pos, body = this.stub) { return this.z.hazard?.(pos, body) ? this.z.cfg?.ouch || 'Careful!' : null; }
  // keep a round thing (a camera, a ball, a dragon) out of walls and ground; moves pos and returns true if it touched
  sphere(pos, r = .5) { let hit = false; for (let k = 0; k < 4; k++) { const d = this.solid.near(pos, r, this.c); if (d === null || d >= r) break; hit = true; const n = this.a.subVectors(pos, this.c.point); if (n.lengthSq() < 1e-8) n.set(0, 1, 0); pos.addScaledVector(n.normalize(), r - d + .002); } if (this.z.height) { const g = this.z.height(pos.x, pos.z) + r; if (pos.y < g) { pos.y = g; hit = true; } } return hit; }
  // is this point inside the part of the map players may use
  allowed(x, z) { return this.z.limit ? !!this.z.limit(x, z) : true; }
  // walking, stairs, jumping, swimming and diving for a character: body.move(dt, velocity) each frame
  walker(pos) { const b = new Body(pos); b.enter({ height: this.z.height, solid: this.solid, limit: this.z.limit, water: this.z.water }, pos.toArray()); return b; }
  // light your own character like the map lights itself (call once per material)
  matchLight(material) { const own = material.onBeforeCompile; material.defines = { ...(material.defines || {}), BAKED_SUN: 1 }; bake(material, { sun: HEROSUN }); const ours = material.onBeforeCompile; material.onBeforeCompile = (s, r) => { ours(s, r); own?.call(material, s, r); }; material.needsUpdate = true; return material; }
  // position: the player (sun and shade, dust and animals follow it). camera: the one you draw with
  update(dt, { camera, position, body } = {}) { this.time += dt; if (position) this.p.copy(position); else if (camera) this.p.copy(camera.position); this.z.update(this.time, dt, this.p, body || this.stub, camera); if (camera) this.sea?.update(this.time, camera); }
  // water reflection. every: draw it each nth frame on slow phones. With live shadows it starts one frame later, once their picture exists (three 0.186 warns otherwise)
  prepare(camera, every = this.low ? 3 : 1) { this.frame++; if (this.z.reflect && !this.sea?.on && !(this.frame < 2 && this.z.sun?.castShadow) && camera.position.y < 70 && (this.frame < 3 || this.frame % every === 0)) this.z.reflect(camera); }
  resize(height = globalThis.innerHeight || 800, ratio = Math.min(globalThis.devicePixelRatio || 1, 2)) { const k = height * ratio / 700; if (this.z.px) this.z.px.value = k; if (this.sea) this.sea.bub.material.uniforms.px.value = k; }
  // the lava or water that some rules raise. null puts it back
  setLevel(y) { this.z.setLevel?.(y); }
  // Castle Island only: show or hide the castles beside it ('redfang', 'dune', 'black')
  async castle(name, on = true) { this.joined ||= new Joined(this.z); await this.joined.show(name, on); this.solid = this.z.solid; }
  // background sound for a spot, if you use the little sound maker in sound.js
  sounds(pos, snd, t) { let fall = 0; if (!this.indoor) for (const f of this.z.falls || []) fall = Math.max(fall, 1 / (1 + (f.distanceTo(pos) / 13) ** 2)); snd.beds(t, this.sea?.on ? { sea: 0, wind: 0, fall: 0, room: .26 } : this.z.beds ? this.z.beds(pos, fall) : this.indoor ? { sea: 0, wind: 0, fall: 0, room: .10 } : { sea: .05 + .13 * Math.exp(-Math.max(0, pos.y) / 9), wind: .03 + .06 * Math.min(1, Math.max(0, (pos.y - 4) / 20)), fall: fall * .34, room: 0 }); }
  // free the graphics memory
  dispose() { const keep = new Set(Object.values(shared)); this.scene.traverse(o => { if (o.isSkinnedMesh) o.skeleton.dispose(); if (o.isInstancedMesh) o.dispose(); if (o.isMesh || o.isPoints || o.isSprite) { o.geometry?.dispose(); for (const m of [].concat(o.material)) { for (const k in m) if (m[k]?.isTexture && !keep.has(m[k])) m[k].dispose(); m.dispose(); } } }); this.scene.userData.free?.(); this.z.dispose?.(); }
}
const DOWN = new THREE.Vector3(0, -1, 0);

// renderer: yours. quality: 'high' or 'low' (phones). animals: dragons, whales, fish. base: address of the kit folder if you moved the d and t folders
export async function loadMap(id, { renderer, quality = 'high', animals = true, shadows = false, castles = true, base, onProgress } = {}) {
  const p = ALL[id]; if (!p) throw new Error(`No map called "${id}". There are: ${Object.keys(MAPS).join(', ')}`); if (!renderer) throw new Error('loadMap needs your renderer: loadMap(id, { renderer })');
  if (base) BASE.url = base.endsWith('/') ? base : base + '/'; WILD.on = animals; let got = 0; const z = await p.build(renderer, quality === 'low', n => { got += n; const k = got / (p.bytes + 3.5e6); onProgress?.(k < .8 ? k : .8 + .19 * (1 - Math.exp(-(k - .8) * 3))); });
  const map = new WorldMap(id, z, { quality, shadows }); if (id === 'castle' && castles) for (const k of Object.keys({ redfang: 1, dune: 1, black: 1 })) await map.castle(k); onProgress?.(1); return map;
}
// the colours were made for these settings; call once if your game does not set its own
export function look(renderer) { renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = .9; renderer.outputColorSpace = THREE.SRGBColorSpace; return renderer; }
export { AT as CASTLES };
