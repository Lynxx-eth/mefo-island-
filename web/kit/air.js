// real sky and air. The sky is a photograph kept as light values; the same picture lights the scene,
// shows in the water, and is what far-off things fade into, so land, sea and sky always belong together.
import * as THREE from 'three';
const f3 = c => `vec3(${c.map(q => (+q).toFixed(4))})`;
// how each map's air looks. sky: picture in t/sky. gain, tint: how bright and what colour it is. thick: haze per metre, drop: how fast it thins with height
export const AIRS = {
  castle: { sky: 'dusk', gain: 1.3, thick: .0016, drop: 34, warm: [1, .80, .55], glow: .30 },
  mefo: { sky: 'day', gain: .95, thick: .0014, drop: 30, warm: [1, .84, .62], glow: .25 },
  volcano: { sky: 'dusk', gain: 1.1, thick: 0 },
  jungle: { sky: 'day', gain: .92, tint: [.98, 1.02, .94], thick: .0062, drop: 14, warm: [1, .88, .58], glow: .55 },
  cloud: { sky: 'morning', gain: 1.25, tint: [1.06, .99, .95], thick: .0011, drop: 60, warm: [1, .74, .52], glow: .40 },
  skyhall: { sky: 'morning', gain: 1.25, thick: 0 },
  canyon: { sky: 'clear', gain: 1.0, tint: [1.02, 1, .97], thick: .0022, drop: 26, warm: [1, .78, .52], glow: .45, dust: [.80, .58, .40], dustK: .45 },
  sunken: { sky: 'clear', gain: 1.0, thick: .0012, drop: 30, warm: [1, .85, .62], glow: .25 },
  arena: { sky: 'day', gain: 1.0, tint: [1.04, 1, .94], thick: .0020, drop: 26, warm: [1, .78, .50], glow: .45, dust: [.78, .62, .44], dustK: .35 },
  pirate: { sky: 'fire', gain: 1.25, tint: [1.08, .98, .90], thick: .0024, drop: 24, warm: [1, .62, .38], glow: .42 },
  frost: { sky: 'winter', gain: .92, tint: [.97, 1, 1.04], thick: .0030, drop: 40, warm: [1, .86, .70], glow: .35 },
  icehall: { sky: 'winter', gain: .92, thick: 0 }, casino: { sky: 'grey', gain: .3, thick: 0 },
  haunt: { sky: 'grey', gain: .085, tint: [.55, .85, 1.35], thick: .0085, drop: 7, warm: [.6, .85, 1.2], glow: .035, stars: 1, moon: 1 },
  redfang: { sky: 'dusk', gain: 1.0, tint: [1.03, 1, .96], thick: .0019, drop: 30, warm: [1, .78, .50], glow: .40 },
  dune: { sky: 'clear', gain: 1.0, tint: [1.04, 1, .95], thick: .0024, drop: 24, warm: [1, .80, .54], glow: .45, dust: [.86, .68, .46], dustK: .50 },
  black: { sky: 'grey', gain: .85, tint: [.92, 1, 1.10], thick: .0050, drop: 30, warm: [1, .88, .74], glow: .25 },
  bloom: { sky: 'morning', gain: 1.35, tint: [1.08, 1, .92], thick: .0036, drop: 15, warm: [1, .80, .60], glow: .50 },
  legion: { sky: 'grey', gain: .050, tint: [.80, .95, 1.10], thick: .0105, drop: 16, warm: [.45, .75, .85], glow: .05, stars: 0, moon: 1 },
};
export const airOf = id => ({ gain: 1, tint: [1, 1, 1], thick: .0016, drop: 30, warm: [1, .82, .58], glow: .3, dust: [1, 1, 1], dustK: 0, stars: 0, moon: 0, sky: 'dusk', ...(AIRS[id] || {}) });
// code for any shader: skyCol(direction, sun) and airTo(colour, place). Needs the uniform skyT
export const airCode = a => `
  uniform sampler2D skyT; uniform float uDive; uniform vec4 uSea;
  // under water: red goes first, then green, and everything sinks into blue
  vec3 deepCol(vec3 d,vec3 sun){ float up=cameraPosition.y*.055+d.y; vec3 c=mix(uSea.rgb*.10,uSea.rgb,smoothstep(-1.1,.75,up)); return c+uSea.rgb*vec3(1.6,1.3,1.1)*pow(max(dot(d,sun),0.),5.)*.9; }
  vec3 deepTo(vec3 c,vec3 w,vec3 sun){ vec3 r=w-cameraPosition; float D=length(r); vec3 T=exp(-D*vec3(.115,.034,.030)*uSea.w); return c*T+deepCol(r/max(D,1e-3),sun)*(1.-T); }
  vec3 skyRaw(vec3 d,float lod){ vec2 u=vec2(atan(d.z,d.x)*.15915494+.5,clamp(asin(clamp(d.y,-1.,1.))*.63661977,.004,.996)); vec3 v=textureLod(skyT,u,lod).rgb; v=pow(v,vec3(2.2)); return v/max(1.-v,vec3(.045))*${f3(a.tint.map(q => q * a.gain))}; }
  vec3 hazeCol(vec3 d,vec3 sun){ vec2 h=normalize(d.xz+vec2(1e-5)); vec3 c=skyRaw(vec3(h.x,.045,h.y),5.); c=mix(c,vec3(dot(c,vec3(.33)))*${f3(a.dust)}*1.6,${a.dustK.toFixed(3)}); float s=max(dot(d,sun),0.); return min(c,vec3(1.6))+${f3(a.warm)}*pow(s,6.)*${a.glow.toFixed(3)}; }
  vec3 skyCol(vec3 d,vec3 sun){ vec3 c=skyRaw(vec3(d.x,max(d.y,0.),d.z),0.); return mix(c,hazeCol(d,sun),exp(-max(d.y,0.)*${(a.thick > .003 ? 9 : 16).toFixed(1)})*.92); }
  vec3 airTo(vec3 c,vec3 w){ if(uDive>.5) return deepTo(c,w,uSun); ${a.thick ? `vec3 r=w-cameraPosition; float D=length(r); vec3 d=r/max(D,1e-3); float k=d.y*${(1 / a.drop).toFixed(5)}*D; float th=${a.thick.toFixed(5)}*exp(-max(cameraPosition.y,0.)*${(1 / a.drop).toFixed(5)})*D*(abs(k)<.002?1.:(1.-exp(-clamp(k,-6.,60.)))/k); return mix(c,hazeCol(d,uSun),1.-exp(-th*(1.+D*.0012)));` : 'return c;'} }`;
export const AIR = { u: null, code: '', on: false }; // the map being built now; materials pick it up when they are made
// the photograph itself
export async function loadSky(name, base, on) { const t = await new THREE.TextureLoader().loadAsync(base + 't/sky/' + name + '.webp'); t.wrapS = THREE.RepeatWrapping; t.wrapT = THREE.ClampToEdgeWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.colorSpace = THREE.NoColorSpace; t.anisotropy = 1; on?.(90000); return t; }
// the dome you see: the photograph, a real sun or moon, stars at night, and slow thin cloud so it is never still
export const domeCode = a => `varying vec3 d; uniform vec3 sun; uniform sampler2D n; uniform float t,disc;
  float h1(vec3 p){ p=fract(p*.3183+.1); p*=17.; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
  void main(){ vec3 v=normalize(d); if(uDive>.5&&disc>.5){ gl_FragColor=vec4(deepCol(v,sun),1.);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
    return; } vec3 c=skyCol(v,sun); float up=max(v.y,0.);
    if(disc<.5) c=min(c,vec3(2.4));
    else { vec2 p=v.xz/(up+.16); float w=texture2D(n,p*.10+t*.0007).r*.6+texture2D(n,p*.31-t*.0011).g*.4; c*=1.+(w-.5)*.22*smoothstep(.02,.2,up);
      float s=dot(v,sun);
      ${a.moon ? `vec3 mx=normalize(cross(sun,vec3(0.,1.,0.))), my=cross(mx,sun); vec2 q=vec2(dot(v,mx),dot(v,my))/.036; float r=length(q); if(s>0.&&r<1.){ float cr=texture2D(n,q*.16+.3).r*.6+texture2D(n,q*.42+.1).g*.4; float sh=sqrt(1.-r*r); c=mix(c,vec3(.95,.97,1.)*(.62+.62*smoothstep(.35,.7,cr))*(.55+.45*sh)*1.5,smoothstep(1.,.96,r)); } c+=vec3(.55,.75,1.)*(pow(max(s,0.),700.)*.35+pow(max(s,0.),40.)*.035);`
        : `c+=vec3(1.,.93,.80)*(smoothstep(.99990,.99997,s)*60.+pow(max(s,0.),1800.)*3.5+pow(max(s,0.),120.)*.35);`}
      ${a.stars ? `vec3 g=v*190.; vec3 id=floor(g); float r1=h1(id); vec3 o=fract(g)-.5-(vec3(h1(id+7.),h1(id+13.),h1(id+29.))-.5)*.6; float st=smoothstep(.11,.0,length(o))*step(.9925,r1)*(.35+pow(h1(id+3.),6.)*3.)*(.75+.25*sin(t*2.+r1*900.)); c+=vec3(.85,.92,1.)*st*smoothstep(.02,.25,up)*(1.-smoothstep(.02,.10,dot(c,vec3(.33))));` : ''}
    } gl_FragColor=vec4(c,1.);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
  }`;

// the same air for any ordinary three.js material (animals, props you add yourself)
export function airOn(mat, u, code) { if (!u || !mat || mat.isShaderMaterial || mat.isSpriteMaterial || mat.isPointsMaterial || mat.userData.how || mat.userData.air || !mat.isMaterial) return mat; mat.userData.air = 1; const own = mat.onBeforeCompile, key = mat.customProgramCacheKey?.bind(mat); mat.onBeforeCompile = (s, r) => { own?.call(mat, s, r); Object.assign(s.uniforms, u); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vAirW;').replace('#include <fog_vertex>', '#include <fog_vertex>\nvAirW=cameraPosition+mvPosition.xyz*mat3(viewMatrix);'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vAirW; uniform vec3 uSun;' + code).replace('#include <opaque_fragment>', '#include <opaque_fragment>\ngl_FragColor.rgb=airTo(gl_FragColor.rgb,vAirW);').replace('#include <fog_fragment>', ''); }; mat.customProgramCacheKey = () => 'air' + code.length + code.slice(900, 1500) + (key ? key() : ''); mat.needsUpdate = true; return mat; }
