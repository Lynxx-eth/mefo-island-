// MEFO #3216, ready to drop into a Three.js game.
//   const hero = await MefoHero.load('hero.glb');  scene.add(hero.root);
//   each frame:  hero.update(dt, moveX, moveZ, camera)   (moveX / moveZ are -1..1 in world space)
//   hero.jump();  hero.play('wave');  hero.play('dance');
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';

const damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt));
const WALK = 0.5435, RUN = 1.8519; // ground speed each clip was animated for

export class MefoHero {
  static async load(url, onProgress) {
    const res = await fetch(url);
    if (!res.ok) throw new Error('The character file did not load (' + res.status + ')');
    const total = +res.headers.get('content-length') || 4.2e6, reader = res.body.getReader(), chunks = [];
    let got = 0;
    for (;;) { const { done, value } = await reader.read(); if (done) break; chunks.push(value); got += value.length; onProgress?.(Math.min(got / total, 1)); }
    const blob = new Blob(chunks); // a .glb, or a .json that carries the same .glb as text
    const bytes = url.endsWith('.json') ? Uint8Array.from(atob(JSON.parse(await blob.text()).glb), c => c.charCodeAt(0)).buffer : await blob.arrayBuffer();
    const gltf = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(bytes, '');
    return new MefoHero(gltf);
  }

  constructor(gltf) {
    this.root = new THREE.Group();
    this.model = gltf.scene;
    this.root.add(this.model);
    this.mixer = new THREE.AnimationMixer(this.model);
    this.act = {};
    for (const c of gltf.animations) if (c.name !== 'blink') this.act[c.name] = this.mixer.clipAction(c);
    for (const n of ['idle', 'walk', 'run', 'dance']) { this.act[n].play(); this.act[n].setEffectiveWeight(n === 'idle' ? 1 : 0); }
    for (const n of ['jump', 'wave']) { this.act[n].setLoop(THREE.LoopOnce); this.act[n].clampWhenFinished = true; }
    this.bone = {}; this.lids = []; this.eyes = null;
    const quiet = new Set(['thread', 'brass', 'steel', 'eye', 'lash', 'lid', 'nail', 'tape']);
    this.model.traverse(o => {
      if (o.isBone) this.bone[o.name] = o;
      if (!o.isMesh) return;
      o.frustumCulled = false; o.receiveShadow = true; o.castShadow = !quiet.has(o.material.name);
      if (o.morphTargetInfluences) this.lids.push(o);
      if (o.material.name === 'eye') { this.eyes = o.material.map; this.eyes.wrapS = this.eyes.wrapT = THREE.ClampToEdgeWrapping; }
      for (const m of [o.material.map, o.material.normalMap]) if (m) m.anisotropy = 8;
      if (o.material.name === 'skin') softSkin(o.material);
    });
    this.pos = this.root.position; this.vel = new THREE.Vector3(); this.heading = 0; this.speed = 0;
    this.w = { idle: 1, walk: 0, run: 0, dance: 0 }; this.emote = null; this.air = -1; this.t = 0;
    this.blinkAt = 1.5; this.look = { x: 0, y: 0, tx: 0, ty: 0, next: 0 };
    this.spring = { roll: 0, rv: 0, pitch: 0, pv: 0 }; this.prevV = new THREE.Vector3(); this.prevH = 0;
    this.body = null; // walls, floors, falling and swimming live in body.js
    this.swim = 0; this.sit = 0; this.sitting = false; this.stroke = 0;
  }

  jump() { if (this.air >= 0 || this.sitting || !this.body?.canJump()) return; this.stopEmote(); this.air = 0; this.leapt = false; const a = this.act.jump; a.reset().setEffectiveTimeScale(1.12).setEffectiveWeight(1).fadeIn(0.07).play(); }
  play(name) { if (this.air >= 0 || this.sitting || this.swim > .3) return; if (this.emote === name) return this.stopEmote(); this.stopEmote(); this.emote = name; if (name === 'wave') this.act.wave.reset().setEffectiveWeight(1).fadeIn(0.15).play(); else this.act.dance.time = 0; }
  stopEmote() { if (this.emote === 'wave') this.act.wave.fadeOut(0.2); this.emote = null; }

  update(dt, mx, mz, camera) {
    this.t += dt;
    const want = Math.min(Math.hypot(mx, mz), 1), moving = want > 0.06;
    if (moving && this.emote) this.stopEmote();
    const wet = this.body?.wade || 0, top = this.sitting ? 0 : this.body?.swimming ? 1.0 + want * (this.body.diving ? 2.3 : 1.6) : (want < 0.72 ? 0.35 + want * 1.7 : 4.4) * (1 - wet * .5);
    this.speed = damp(this.speed, moving && !this.sitting ? top : 0, moving ? 7 : 10, dt);
    if (moving) { const h = Math.atan2(mx, mz); let d = ((h - this.heading + Math.PI) % (2 * Math.PI) + 2 * Math.PI) % (2 * Math.PI) - Math.PI; this.heading += d * (1 - Math.exp(-11 * dt)); }
    this.vel.set(Math.sin(this.heading), 0, Math.cos(this.heading)).multiplyScalar(this.speed);
    // jump: feet leave the ground 18% into the clip; long falls hold the clip in mid-air
    if (this.air >= 0) {
      const a = this.act.jump;
      if (!this.leapt) { this.air += dt * 1.5; if (this.air > .18) { this.leapt = true; this.body.leap(); } a.time = Math.min(this.air, .2) / 1 * a.getClip().duration; }
      else if (!this.body.grounded && !this.body.swimming) { this.air = Math.min(this.air + dt * 1.05, .62); a.time = this.air * a.getClip().duration; }
      else { this.air += dt * (this.speed > 1 ? 3.2 : 1.7); a.time = Math.min(this.air, .98) * a.getClip().duration; if (this.air > (this.speed > 1 ? .78 : .93) || this.body.swimming) { a.fadeOut(.14); this.air = -1; } }
      a.setEffectiveTimeScale(0);
    } else if (this.body && !this.body.grounded && this.body.airTime > .22 && !this.body.swimming && !this.sitting) { this.stopEmote(); this.air = .45; this.leapt = true; this.act.jump.reset().setEffectiveWeight(1).fadeIn(.15).play(); }
    if (!this.sitting) this.body?.move(dt, this.vel); this.lift = 0;
    this.root.rotation.y = this.heading;

    // blend idle, walk and run by real speed so the feet do not slide
    const s = this.body?.swimming ? 0 : this.speed, run = THREE.MathUtils.smoothstep(s, 1.15, 2.0), go = THREE.MathUtils.smoothstep(s, 0.05, 0.45), dance = this.emote === 'dance' ? 1 : 0, solo = (this.air >= 0 ? 0.0001 : 1) * (this.emote === 'wave' ? 0.02 : 1);
    const goal = { idle: (1 - go) * (1 - dance), walk: go * (1 - run) * (1 - dance), run: go * run * (1 - dance), dance };
    for (const k in goal) { this.w[k] = damp(this.w[k], goal[k] * solo, 11, dt); this.act[k].setEffectiveWeight(this.w[k]); }
    this.act.walk.setEffectiveTimeScale(THREE.MathUtils.clamp(s / WALK, 0.7, 2.6)); this.act.run.setEffectiveTimeScale(THREE.MathUtils.clamp(s / RUN, 0.8, 2.05));
    if (go > 0.02 && this.w.walk > 0.02 && this.w.run > 0.02) { const a = this.act.walk, b = this.act.run; b.time = (a.time / a.getClip().duration) * b.getClip().duration; }
    if (this.emote === 'wave' && this.act.wave.time > 2.15) this.stopEmote();
    // poses laid on top last frame are taken off first, so nothing piles up on bones the clips leave alone
    const Z = this.under ||= Object.values(this.bone).map(b => [b, b.quaternion.clone()]); if (this.dirty) for (const [b, q] of Z) b.quaternion.copy(q); this.mixer.update(dt); if (this.dirty = !!this.overlay) for (const [b, q] of Z) q.copy(b.quaternion);

    this.poses(dt, camera); this.overlay?.(dt);

    // loose parts react to turns and stops
    const P = this.spring, turn = (this.heading - this.prevH) / Math.max(dt, 1e-3), acc = (this.speed - this.prevV.x) / Math.max(dt, 1e-3); this.prevH = this.heading; this.prevV.x = this.speed;
    const kick = Math.min(dt, 1 / 40);
    P.rv += ((THREE.MathUtils.clamp(-turn * 0.055, -0.4, 0.4) - P.roll) * 130 - P.rv * 9) * kick; P.roll += P.rv * kick;
    P.pv += ((THREE.MathUtils.clamp(-acc * 0.022, -0.35, 0.35) - P.pitch) * 130 - P.pv * 9) * kick; P.pitch += P.pv * kick;
    const B = this.bone, add = (b, x, z) => { if (B[b]) { B[b].rotateX(x); B[b].rotateZ(z); } };
    add('lobeL', P.pitch * 0.5, P.roll * 0.6); add('lobeR', P.pitch * 0.5, P.roll * 0.6); add('hairTip', P.pitch * 0.9, P.roll * 0.8); add('fringeF', P.pitch, P.roll); add('fringeB', P.pitch, P.roll); add('zipPull', P.pitch * 1.6, P.roll * 2.2);
    const lean = THREE.MathUtils.clamp(-turn * this.speed * 0.016, -0.16, 0.16); this.leanZ = damp(this.leanZ || 0, lean, 8, dt); this.model.rotation.z = this.leanZ * (1 - this.swim);

    // blinking and glances
    if (this.t > this.blinkAt + 0.2) this.blinkAt = this.t + (Math.random() < 0.18 ? 0.12 : 1.6 + Math.random() * 3.4);
    const b = this.t - this.blinkAt, shut = b > 0 && b < 0.17 ? (b < 0.05 ? b / 0.05 : b < 0.085 ? 1 : 1 - (b - 0.085) / 0.085) : 0;
    const u3 = shut * 3; for (const l of this.lids) for (let i = 0; i < 3; i++) l.morphTargetInfluences[i] = Math.max(0, 1 - Math.abs(u3 - i - 1)); // the lid slides round the eye in three steps
    const L = this.look; let yaw = 0, pitch = 0;
    if (camera) {
      const d = camera.position.clone().sub(this.pos), rel = Math.atan2(d.x, d.z) - this.heading; yaw = Math.atan2(Math.sin(rel), Math.cos(rel)); pitch = Math.atan2(d.y - 1.5, Math.hypot(d.x, d.z));
      const seen = Math.abs(yaw) < 1.35 && this.speed < 1.2; if (!seen) { yaw = 0; pitch = 0; }
    }
    if (this.t > L.next) { L.next = this.t + 0.7 + Math.random() * 2.2; L.tx = (Math.random() - 0.5) * 0.09; L.ty = (Math.random() - 0.5) * 0.05; }
    const calm = 1 - this.w.dance * 0.7 - (this.air >= 0 ? 0.8 : 0); this.hy = damp(this.hy || 0, THREE.MathUtils.clamp(yaw, -0.75, 0.75) * 0.62 * calm, 5, dt); this.hp = damp(this.hp || 0, THREE.MathUtils.clamp(pitch, -0.3, 0.5) * 0.5 * calm, 5, dt);
    if (B.head) { B.neck.rotateY(this.hy * 0.35); B.head.rotateY(this.hy * 0.65); B.head.rotateX(-this.hp); }
    L.x = damp(L.x, THREE.MathUtils.clamp((yaw - this.hy) * 0.17, -0.10, 0.10) + L.tx, 22, dt); L.y = damp(L.y, THREE.MathUtils.clamp((pitch - this.hp) * 0.12, -0.05, 0.05) + L.ty, 22, dt);
    if (this.eyes) this.eyes.offset.set(-L.x, L.y);
  }
}

// swimming and sitting are laid over the clips by turning bones about the body's own axes
const Q = new THREE.Quaternion(), P0 = new THREE.Quaternion(), R0 = new THREE.Quaternion(), AX = { x: new THREE.Vector3(1, 0, 0), y: new THREE.Vector3(0, 0, -1), z: new THREE.Vector3(0, 1, 0) };
MefoHero.prototype.turn = function (name, axis, rad) {
  const b = this.bone[name]; if (!b || !rad) return; let p = b.parent; P0.identity(); while (p && p !== this.model) { P0.premultiply(p.quaternion); p = p.parent; }
  R0.setFromAxisAngle(AX[axis], rad); Q.copy(P0).invert().multiply(R0).multiply(P0); b.quaternion.premultiply(Q);
};
MefoHero.prototype.poses = function (dt) {
  const swimming = this.body?.swimming ? 1 : 0; this.swim = damp(this.swim, swimming, 7, dt); this.sit = damp(this.sit, this.sitting ? 1 : 0, 9, dt);
  const dv = this.body?.diving ? 1 : 0, go = this.swim * Math.max(dv * .92, THREE.MathUtils.smoothstep(this.speed, .15, 1.3)); this.tip = damp(this.tip || 0, dv * THREE.MathUtils.clamp(-(this.body?.vd || 0) * .30, -.75, .45), 5, dt); this.lay = damp(this.lay || 0, go, 5, dt); this.stroke += dt * (2.2 + this.speed * 1.9);
  const t = this.lay * 1.22 + this.tip + (this.swim - this.lay) * .10, hip = .66, wl = THREE.MathUtils.lerp(-.40, -.05, this.lay) + Math.sin(this.t * 1.9) * .025;
  this.model.rotation.x = t; this.model.position.set(0, (hip + wl - hip * Math.cos(t)) * this.swim - hip * this.swim, -hip * Math.sin(t) * this.swim);
  if (this.swim > .02) {
    const s = this.stroke, k = this.lay, f = this.swim - this.lay;
    for (const [n, d, ph] of [['L', 1, 0], ['R', -1, Math.PI]]) {
      const a = s + ph; // front crawl while moving, slow treading while still
      this.turn('arm' + n, 'x', -k * (2.75 - (.5 + .5 * Math.cos(a)) * 2.3) - f * (.5 + .12 * Math.sin(this.t * 3 + ph))); this.turn('arm' + n, 'y', -d * (k * .25 + f * (.75 + .22 * Math.sin(this.t * 3.1)))); this.turn('fore' + n, 'x', -k * (.25 + .5 * Math.max(0, Math.sin(a))) - f * .35);
      this.turn('thigh' + n, 'x', (k * .34 + f * .30) * Math.sin(k > .5 ? s * 2.1 + ph : this.t * 3.4 + ph) - f * .25); this.turn('shin' + n, 'x', k * (.22 + .2 * Math.sin(s * 2.1 + ph - .9)) + f * (.45 + .25 * Math.sin(this.t * 3.4 + ph)));
    }
    this.turn('neck', 'x', -k * .45); this.turn('head', 'x', -k * .5);
  }
  if (this.sit > .02) { const k = this.sit; for (const n of 'LR') { this.turn('thigh' + n, 'x', -1.43 * k); this.turn('shin' + n, 'x', 1.40 * k); this.turn('arm' + n, 'x', -.49 * k); this.turn('fore' + n, 'x', -.52 * k); } }
};

// Light bleeds a little past the shadow edge in warm red, the way it does through real skin.
function softSkin(m) {
  m.onBeforeCompile = s => {
    s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
    #if NUM_DIR_LIGHTS > 0
      { vec3 Ld = directionalLights[0].direction; float nl = dot(normal, Ld); float wrap = clamp((nl + .5) / 1.5, 0., 1.); wrap = wrap * wrap - max(nl, 0.) * .72;
        #ifdef BAKED_SUN
          wrap *= bk.r;
        #endif
        reflectedLight.directDiffuse += diffuseColor.rgb * directionalLights[0].color * max(wrap, 0.) * vec3(.34, .10, .055) * .5; }
    #endif`);
  };
}
