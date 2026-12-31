// the look below the waterline: thicker colour, bubbles, and shafts of light
import * as THREE from 'three';
const DEEP = new THREE.Color('#0b4a5e');
export class Under {
  constructor(z, low) {
    this.z = z; this.on = false; const n = low ? 70 : 140, a = new Float32Array(n * 3); for (let i = 0; i < n * 3; i++) a[i] = Math.random() * 16;
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(a, 3));
    this.bub = new THREE.Points(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { t: { value: 0 }, eye: { value: new THREE.Vector3() }, px: { value: 1 } }, vertexShader: 'uniform float t,px; uniform vec3 eye; varying float a; void main(){ vec3 q=position; float s=q.x*7.+q.z*3.; float up=step(.72,fract(s*3.7)); q.y+=t*mix(.05,.9,up); q.x+=sin(t*.6+s)*.4; q=eye+mod(q-eye,16.)-8.; vec4 m=viewMatrix*vec4(q,1.); a=mix(.30,.75,up)*smoothstep(8.,3.,length(q-eye))*step(q.y,-.1); gl_PointSize=clamp(px*mix(9.,20.,up)/-m.z,1.,26.); gl_Position=projectionMatrix*m; }', fragmentShader: 'varying float a; void main(){ float d=length(gl_PointCoord-.5)*2.; float r=smoothstep(1.,.8,d)*(.25+.75*smoothstep(.4,.95,d)); gl_FragColor=vec4(.78,1.,1.,r*a); }' })); this.bub.frustumCulled = false; this.bub.renderOrder = 8;
    const m = this.mat = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { t: { value: 0 } }, vertexShader: 'varying vec2 u; varying float k; void main(){ u=uv; vec4 w=modelMatrix*vec4(position,1.); k=modelMatrix[3].x+modelMatrix[3].z; gl_Position=projectionMatrix*viewMatrix*w; }', fragmentShader: 'varying vec2 u; varying float k; uniform float t; void main(){ float a=smoothstep(0.,.35,u.x)*smoothstep(1.,.65,u.x)*(.55+.45*sin(u.x*17.+t*.7+k))*(.5+.5*sin(t*.37+k*1.7))*smoothstep(0.,.9,u.y)*smoothstep(1.,.72,u.y)*.11; gl_FragColor=vec4(vec3(.62,.95,.95)*a,1.); }' });
    this.rays = new THREE.Group(); for (let i = 0; i < 9; i++) { const q = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 26), m); q.userData = { a: i * 2.4, r: 5 + i % 4 * 4 }; q.frustumCulled = false; q.renderOrder = 7; this.rays.add(q); }
  }
  update(t, cam) {
    const z = this.z, v = z.water !== undefined && cam.position.y < z.water, f = z.scene.fog;
    if (v !== this.on) { this.on = v; if (v) { this.was = f ? [f.color.clone(), f.near, f.far, z.scene.background] : null; if (f) { f.color.copy(DEEP); f.near = 1; f.far = z.cfg?.seeFar || 52; } z.scene.background = DEEP; z.scene.add(this.bub, this.rays); } else { if (f && this.was) { f.color.copy(this.was[0]); f.near = this.was[1]; f.far = this.was[2]; } z.scene.background = this.was?.[3] || null; this.bub.removeFromParent(); this.rays.removeFromParent(); } z.under?.(v); }
    if (!v) return; this.bub.material.uniforms.t.value = this.mat.uniforms.t.value = t; this.bub.material.uniforms.eye.value.copy(cam.position);
    for (const q of this.rays.children) { const u = q.userData; q.position.set(cam.position.x + Math.cos(u.a) * u.r, -9, cam.position.z + Math.sin(u.a) * u.r); q.rotation.set(0, Math.atan2(cam.position.x - q.position.x, cam.position.z - q.position.z), .35); }
  }
}
