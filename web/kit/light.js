// sunlight and shade worked out ahead of time, mixed with live sun, sky and the character's own shadow
import * as THREE from 'three';
import { AIR } from './air.js';
export const SUN = new THREE.Vector3(-0.52, 0.50, 0.69).normalize();
const V3 = c => `vec3(${c.map(q => q.toFixed(3))})`;
export const skyCode = ({ hor = [.60, .80, .86], mid = [.13, .46, .74], top = [.04, .22, .50], glow = [1, .74, .50], halo = [1, .74, .44], amt = .80 } = {}) => `
  vec3 skyCol(vec3 d, vec3 sun){ float h=clamp(d.y,0.,1.); vec3 c=mix(${V3(hor)},${V3(mid)},smoothstep(0.,.38,h)); c=mix(c,${V3(top)},smoothstep(.25,.95,h));
    float s=max(dot(d,sun),0.); c=mix(c,${V3(glow)},(1.-smoothstep(0.,.34,h))*(.12+.80*pow(s,2.))*${amt.toFixed(2)}); c+=${V3(halo)}*(pow(s,7.)*.28+pow(s,90.)*.6); return c; }`;
const LIGHTS = THREE.ShaderChunk.lights_fragment_begin.replace('getDirectionalLightInfo( directionalLight, directLight );', 'getDirectionalLightInfo( directionalLight, directLight );\n\t\tif ( UNROLLED_LOOP_INDEX == 0 ) directLight.color *= bk.r;');
if (LIGHTS === THREE.ShaderChunk.lights_fragment_begin) console.warn('light patch did not apply');
// how: {lm, uv:'uv1'|'land'} light map, {vcol:true} light kept in vertex colours, {sun:uniform} one value for a moving thing
export const TIME = { value: 0 };
export const HEROSUN = { value: new THREE.Vector2(1, 1) }; // how much sun and sky reaches the character
export function bake(mat, how, extra) {
  mat.userData.how = how; const air = how.air === false || !AIR.on ? null : { u: AIR.u, code: AIR.code };
  mat.onBeforeCompile = (s, r) => {
    if (how.lm) s.uniforms.lm = { value: how.lm }; if (how.sun) s.uniforms.heroSun = how.sun; if (how.torch) s.uniforms.torch = { value: how.torch }; if (how.time) s.uniforms.time = how.time;
    s.uniforms.uT = TIME; let vh = '\nvarying vec3 wP; varying vec2 vLm;' + (how.full ? ' varying vec3 vFl;' : ''), vb = '\nwP=(modelMatrix*vec4(position,1.)).xyz;', fh = '\nvarying vec3 wP; varying vec2 vLm; vec2 bk=vec2(1.); uniform float uT;' + (how.full ? ' varying vec3 vFl; vec3 fl;' : '') + (how.time ? ' uniform float time;' : ''), get = '';
    if (how.uv === 'uv1') { vh += '\n#ifndef USE_UV1\nattribute vec2 uv1;\n#endif'; vb += ' vLm=uv1;'; fh += ' uniform sampler2D lm;'; get = 'bk=texture2D(lm,vLm).rg; bk=vec2(smoothstep(.06,.94,bk.r),bk.g);'; }
    if (how.uv === 'land') { vb += ' vLm=uv;'; fh += ' uniform sampler2D lm;'; get = how.full ? 'fl=texture2D(lm,vLm).rgb;' : 'bk=texture2D(lm,vLm).rg;'; }
    if (how.walls) { vh += '\nattribute vec4 color; varying float vUp;' + (how.full ? '' : ' varying vec2 vWl;'); vb += (how.full ? ' vFl=pow(max(color.rgb,vec3(0.)),vec3(.4545));' : ' vWl=color.rg;') + ' vUp=normal.y;'; fh += ' varying float vUp;' + (how.full ? '' : ' varying vec2 vWl;'); get = how.full ? 'fl=mix(vFl,texture2D(lm,vLm).rgb,smoothstep(.62,.84,vUp));' : 'bk=mix(vWl,texture2D(lm,vLm).rg,smoothstep(.62,.84,vUp));'; }
    if (how.vcol) { vh += '\nattribute vec4 color;'; vb += how.full ? ' vFl=pow(max(color.rgb,vec3(0.)),vec3(.4545));' : ' vLm=color.rg;'; get = how.full ? 'fl=vFl;' : 'bk=vLm;'; }
    if (how.sun) { fh += ' uniform vec2 heroSun;'; get = 'bk=heroSun;'; }
    if (how.torch) fh += ` uniform vec3 torch[${how.torch.length}];`;
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>' + vh).replace('#include <begin_vertex>', '#include <begin_vertex>' + vb);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>' + fh).replace('#include <map_fragment>', get + '\n#include <map_fragment>').replace('#include <lights_fragment_begin>', LIGHTS)
      .replace('#include <aomap_fragment>', `#include <aomap_fragment>\n float ao_=bk.g; ${how.sun ? '' : how.soft ? 'ao_=ao_*.72+.28;' : 'ao_=ao_*.90+.10;'} reflectedLight.indirectDiffuse*=ao_; reflectedLight.indirectSpecular*=ao_; reflectedLight.indirectDiffuse+=diffuseColor.rgb*vec3(1.,.86,.66)*.10*ao_;` + (how.torch ? ` for(int i=0;i<${how.torch.length};i++){ vec3 q=torch[i]-wP; float d2=dot(q,q); reflectedLight.indirectDiffuse+=diffuseColor.rgb*vec3(1.,.50,.18)*1.5/(1.+d2*.9)*smoothstep(60.,4.,d2); }` : ''));
    if (how.full) s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', `{ vec3 ir=fl*fl*${(typeof how.full === 'number' ? how.full : 4).toFixed(2)}*3.1416; outgoingLight=diffuseColor.rgb*mix(1.,.45,metalnessFactor)*ir+totalEmissiveRadiance; ${how.shine === 0 ? '' : 'outgoingLight+=reflectedLight.indirectSpecular*mix(.55,1.5,metalnessFactor)*clamp(dot(ir,vec3(.45)),.05,1.2)*smoothstep(.85,.3,roughnessFactor);'} }\n#include <opaque_fragment>`);
    else if ((!how.sun || how.bed) && !how.dry) s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', `if(wP.y<-.1){ vec2 q=wP.xz*.55+wP.y*.18; float a=0.; for(int i=0;i<3;i++){ q+=vec2(sin(q.y*1.3+uT*.9+float(i)),cos(q.x*1.2-uT*.8)); a+=1./(abs(sin(q.x+q.y*.4))*6.+.35); } float cs=pow(a*.33,2.0)*.26*smoothstep(-.1,-1.6,wP.y)*exp(wP.y*.045); outgoingLight*=mix(vec3(1.),vec3(.50,.86,.92),smoothstep(0.,-5.,wP.y)); outgoingLight+=diffuseColor.rgb*vec3(.75,1.,.9)*cs*clamp(normalize(cross(dFdx(wP),dFdy(wP))).y+.55,.15,1.)*bk.r; }\n#include <opaque_fragment>`);
    if (mat.normalMap?.userData.nh) s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_maps>', THREE.ShaderChunk.normal_fragment_maps.replace(/(vec3 mapN = [^;]+;)/, '$1 mapN.z=sqrt(max(1.-dot(mapN.xy,mapN.xy),.02));'));
    if (air) { Object.assign(s.uniforms, air.u); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec3 uSun;' + air.code).replace('#include <opaque_fragment>', '#include <opaque_fragment>\ngl_FragColor.rgb=airTo(gl_FragColor.rgb,wP);').replace('#include <fog_fragment>', ''); }
    extra?.(s);
  };
  mat.customProgramCacheKey = () => JSON.stringify([how.bed, how.full, !!how.walls, how.dry, how.uv, !!how.vcol, !!how.soft, !!how.sun, how.torch?.length, extra?.toString(), air?.code, !!mat.normalMap?.userData.nh]);
  return mat;
}
