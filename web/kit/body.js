// Where the character can and cannot go: solid stone from a collision mesh, land from the height map, water at 0.
import * as THREE from 'three';
import { MeshBVH } from 'three-mesh-bvh';
const V = () => new THREE.Vector3(), R = .27, STEP = .46, G = 19, LEAP = 6.3;

export class Solid {
  constructor(geometry) { this.g = geometry; for (const k of Object.keys(geometry.attributes)) if (k !== 'position') geometry.deleteAttribute(k); this.bvh = new MeshBVH(geometry, { maxLeafSize: 8 }); this.r = new THREE.Ray(); this.seg = new THREE.Line3(); this.box = new THREE.Box3(); this.a = V(); this.b = V(); this.n = V(); }
  ray(o, d, far) { this.r.origin.copy(o); this.r.direction.copy(d); const h = this.bvh.raycastFirst(this.r, THREE.DoubleSide, 0, far); return h ? h.distance : null; }
  // the closest wall within r metres of a point: gives the distance and fills out.point
  near(p, r, out) { const h = this.bvh.closestPointToPoint(p, this.cp ||= { point: V(), distance: 0, faceIndex: 0 }, 0, r); if (!h) return null; out.point.copy(h.point); return h.distance; }
  parts() { return [this]; }
  // push an upright capsule out of walls, sideways only
  push(p, lo, hi, rad, wet) {
    const s = this.seg, a = this.a, b = this.b; s.start.set(p.x, p.y + lo, p.z); s.end.set(p.x, p.y + hi, p.z); this.box.makeEmpty().expandByPoint(s.start).expandByPoint(s.end).expandByScalar(rad); let hit = 0;
    this.bvh.shapecast({ intersectsBounds: q => q.intersectsBox(this.box), intersectsTriangle: t => { const d = t.closestPointToSegment(s, a, b); if (d < rad) { t.getNormal(this.n); if (Math.abs(this.n.y) > .42 && a.y < p.y + (wet ? .12 : 1.25)) return; // floors and ramps carry, they do not push
      let x = b.x - a.x, z = b.z - a.z, l = Math.hypot(x, z); if (l < 1e-5) { t.getNormal(b); x = b.x; z = b.z; l = Math.hypot(x, z); if (l < .3) return; } const flat = Math.max(rad * rad - (b.y - a.y) ** 2, 0) ** .5 - l; if (flat > 0) { x *= flat / l; z *= flat / l; s.start.x += x; s.end.x += x; s.start.z += z; s.end.z += z; hit++; } } } });
    p.x = s.start.x; p.z = s.start.z; return hit;
  }
}

export class Body {
  constructor(pos) { this.pos = pos; this.vy = 0; this.grounded = true; this.swimming = false; this.diving = false; this.rise = 0; this.vd = 0; this.wade = 0; this.airTime = 0; this.on = 'land'; this.zone = null; this.safe = pos.clone(); this.safeT = 0; this.o = V(); this.p = V(); this.onLand = null; this.onSplash = null; }
  enter(zone, p) { this.zone = zone; this.pos.set(...p); this.vy = 0; this.grounded = true; this.swimming = false; this.diving = false; this.vd = 0; this.wade = 0; this.airTime = 0; this.safe.copy(this.pos); }
  canJump() { return this.grounded && !this.swimming && !this.steep; }
  leap() { this.vy = LEAP; this.grounded = false; this.airTime = 0; }
  floor(x, y, z) { // highest thing to stand on that is not above a step
    const land = this.zone.height ? this.zone.height(x, z) : -1e3; let best = land; this.on = 'land'; this.o.set(x, y + .95, z); const d = this.zone.solid.ray(this.o, DOWN, 60);
    if (d !== null) { const s = y + .95 - d; if (s > land + .015 || land > y + .95) { best = s; this.on = 'stone'; } }
    if (best < y - .5 && this.grounded) for (const [a, b] of [[.17, 0], [-.17, 0], [0, .17], [0, -.17]]) { this.o.set(x + a, y + .95, z + b); const q = this.zone.solid.ray(this.o, DOWN, 1.5); if (q !== null && y + .95 - q > y - .3) { best = y + .95 - q; this.on = 'stone'; break; } } // feet are wider than the gap between two boards
    return best;
  }
  move(dt, vel) {
    const p = this.pos, z = this.zone, len = Math.hypot(vel.x, vel.z) * dt + Math.abs(this.vy) * dt, n = Math.min(12, Math.max(1, Math.ceil(len / .09))), h = dt / n;
    for (let i = 0; i < n; i++) {
      const x0 = p.x, z0 = p.z, tryTo = (x, zz) => { if (z.height) { const a = z.height(x, zz), up = a - p.y; if (this.diving && up > .9) return false; if (!this.diving && up > STEP && !this.stoneNear(x, p.y, zz)) return false; if ((this.swimming || this.on === 'land' && (this.grounded || a > p.y - .1)) && a > -.6 && a > z.height(x0, z0) + 1e-5 && steep(z, x, zz) > 1.3) return false; } if (z.limit && !z.limit(x, zz)) return false; p.x = x; p.z = zz; return true; };
      if (vel.x || vel.z) { const x = p.x + vel.x * h, zz = p.z + vel.z * h; tryTo(x, zz) || tryTo(x, p.z) || tryTo(p.x, zz); }
      for (let k = 0; k < 3; k++) if (!(this.diving ? z.solid.push(p, -.02, .30, .34, true) : z.solid.push(p, .52, 1.32, R))) break;
      this.steep = this.grounded && this.on === 'land' && z.height && steep(z, p.x, p.z) > 1.5; if (this.steep) { p.x -= SL.x * 6 * h; p.z -= SL.y * 6 * h; } // too steep to stand on
      let f = this.floor(p.x, p.y, p.z); if (f > p.y + STEP + .06 && !this.swimming && !this.steep) { p.x = x0; p.z = z0; f = this.floor(x0, p.y, z0); } // too high to step on
      const sea = z.water !== undefined;
      if (this.swimming) {
        const top = z.water, want = this.rise * 2.3; this.vd += (want - this.vd) * Math.min(1, h * 4);
        if (!this.diving) { if (this.rise < 0 && f < top - 1.6) { this.diving = true; this.vd = -1.2; this.onSplash?.(.25); } else if (f > top - .86) { this.swimming = false; this.grounded = true; this.vy = 0; p.y = f; } else { p.y += (top - p.y) * Math.min(1, h * 6); this.vd = 0; } }
        if (this.diving) { let y = p.y + this.vd * h; if (this.vd > 0) { this.o.set(p.x, p.y + .1, p.z); const c = z.solid.ray(this.o, UP, .7 + this.vd * h); if (c !== null) y = Math.min(y, p.y); } const lowest = f + .5; if (y < lowest) y = p.y < lowest ? p.y + Math.min(lowest - p.y, 3 * h) : lowest; p.y = y; if (p.y > top - .12 && this.rise >= 0) { this.diving = false; p.y = Math.min(p.y, top); this.vd = 0; this.onSplash?.(.15); } if (f > top - .86) { this.diving = false; } }
      } else if (this.grounded) {
        if (sea && f < z.water - .92 && p.y < z.water + .1) { this.swimming = true; this.grounded = false; this.onSplash?.(.4); }
        else if (f > p.y - .42) p.y += (f - p.y) * (1 - Math.exp(-(f > p.y ? 20 : 24) * h)); else { this.grounded = false; this.vy = 0; this.airTime = 0; }
      } else {
        this.airTime += h; this.vy = Math.max(this.vy - G * h, -24); if (this.vy > 0) { this.o.set(p.x, p.y + 1.0, p.z); const c = z.solid.ray(this.o, UP, .95); if (c !== null) this.vy = 0; } p.y += this.vy * h;
        if (sea && p.y < z.water - .35 && f < z.water - .92) { this.onSplash?.(Math.min(1, -this.vy / 12)); this.swimming = true; this.vy = 0; }
        else if (this.vy <= 0 && p.y <= f) { p.y = f; this.grounded = true; this.onLand?.(-this.vy, this.on); this.vy = 0; this.airTime = 0; }
      }
    }
    this.wade = z.water !== undefined && !this.swimming ? THREE.MathUtils.clamp((z.water - p.y) / .9, 0, 1) : 0;
    if (!(p.y > -40 && p.y < 400) || !isFinite(p.x + p.z)) { p.copy(this.safe); this.vy = 0; this.grounded = true; }
    this.safeT += dt; if (this.grounded && this.safeT > 1) { this.safeT = 0; this.safe.copy(p); }
  }
  stoneNear(x, y, z) { this.o.set(x, y + .95, z); const d = this.zone.solid.ray(this.o, DOWN, 1.5); return d !== null && y + .95 - d > y - .5; }
}
const SL = new THREE.Vector2(), steep = (z, x, y) => { const e = .3; SL.set(z.height(x + e, y) - z.height(x - e, y), z.height(x, y + e) - z.height(x, y - e)).divideScalar(2 * e); const l = SL.length(); if (l > 0) SL.divideScalar(l); return l; };
const DOWN = new THREE.Vector3(0, -1, 0), UP = new THREE.Vector3(0, 1, 0);
