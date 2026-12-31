// the ground: four photo-scanned layers (what grows on top, shore, path, bare rock) that meet the way real
// ones do: the high parts of one show through the low parts of the other
import * as THREE from 'three';
import { bake } from './light.js';
import { AIR } from './air.js';
const v = c => `vec3(${c.map(q => (+q).toFixed(3))})`;
// which scans each map uses, how many metres one picture covers, and their colour
export const GROUNDS = {
  castle: { top: ['grass', 2.4], sand: ['sand', 2.2], path: ['forest', 2.4], rock: ['cliff', 5.5], tint: [[.36, .46, .44], [.58, .64, .58]], rockTint: [1.05, 1, .92] },
  mefo: { top: ['grass', 2.4], sand: ['sand', 2.2], path: ['forest', 2.4], rock: ['rock', 4.5], tint: [[.36, .47, .44], [.60, .67, .60]] },
  volcano: { top: ['moss', 3], sand: ['sand', 2.2], path: ['cobble', 3], rock: ['cliff', 5], tint: [[.5, .7, .4], [.8, 1, .6]] },
  jungle: { top: ['leaves', 2.2], sand: ['dirt', 2], path: ['dirt', 2], rock: ['moss', 4], tint: [[.34, .44, .20], [.62, .66, .34]], sandTint: [3.4, 3.4, 3.0], pathTint: [2.6, 2.4, 2.0], rockTint: [.9, 1, .8] },
  cloud: { top: ['grass', 2.4], sand: ['sand', 2.2], path: ['cracks', 3], rock: ['cliff', 5], tint: [[.40, .50, .46], [.64, .68, .62]], rockTint: [1.35, 1.2, 1.05], pathTint: [.9, .98, 1.1] },
  canyon: { top: ['cracks', 4.2], sand: ['sand', 2.2], path: ['sand', 2.2], rock: ['cliff', 6], tint: [[.62, .52, .48], [.92, .80, .70]], sandTint: [1.05, .86, .72], pathTint: [.92, .72, .58] },
  sunken: { top: ['moss', 3], sand: ['sand', 2.6], path: ['cobble', 3], rock: ['cliff', 5] },
  arena: { top: ['meadow', 2.4], sand: ['sand', 2.2], path: ['forest', 2.4], rock: ['cliff', 5.5], tint: [[1, 1.05, .8], [1.4, 1.35, 1]], sandTint: [1.12, 1, .86] },
  pirate: { top: ['grass', 2.4], sand: ['sand', 2.2], path: ['forest', 2.4], rock: ['cliff', 5], tint: [[.34, .43, .38], [.56, .60, .52]], rockTint: [.9, .82, .74] },
  frost: { top: ['snow', 2.6], sand: ['snow', 2.6], path: ['snow', 2.6], rock: ['cliff', 6], tint: [[.90, .95, 1], [1.04, 1.03, 1.02]], rockTint: [.8, .85, .95] },
  haunt: { top: ['leaves', 2.2], sand: ['dirt', 2], path: ['dirt', 2], rock: ['moss', 4], tint: [[.40, .46, .42], [.62, .64, .54]], sandTint: [2.6, 2.6, 2.8], pathTint: [2, 2, 2.1], rockTint: [.7, .8, .9] },
  redfang: { top: ['grass', 2.4], sand: ['sand', 2.2], path: ['forest', 2.4], rock: ['rock', 5], tint: [[.38, .45, .38], [.62, .64, .54]], rockTint: [1.15, 1, .9] },
  dune: { top: ['sand', 2.6], sand: ['sand', 2.2], path: ['cracks', 3.4], rock: ['cracks', 5], tint: [[.98, .92, .84], [1.14, 1.06, .96]], pathTint: [.62, .72, .84], rockTint: [.62, .66, .70] },
  bloom: { top: ['grass', 2.4], sand: ['cobble', 2.8], path: ['forest', 2.4], rock: ['moss', 4.5], tint: [[.40, .54, .42], [.62, .70, .56]], sandTint: [1.5, 1.45, 1.35], pathTint: [.95, .98, 1.0], rockTint: [1.25, 1.25, 1.2] },
  legion: { top: ['dirt', 2.2], sand: ['cobble', 3], path: ['cobble', 2.6], rock: ['cliff', 6], tint: [[1.3, 1.3, 1.35], [2.2, 2.1, 2.0]], sandTint: [.8, .8, .85], pathTint: [1.0, .97, .95], rockTint: [.42, .42, .46] },
  black: { top: ['snow', 2.6], sand: ['cobble', 3], path: ['cobble', 2.6], rock: ['cliff', 6], tint: [[.88, .93, 1], [1.02, 1.02, 1.02]], pathTint: [1.4, 1.4, 1.5], sandTint: [1.4, 1.4, 1.5], rockTint: [.62, .66, .76] },
};
export const groundOf = (id, cfg) => ({ top: ['grass', 2.4], sand: ['sand', 2.2], path: ['forest', 2.4], rock: ['cliff', 5.5], tint: [[.36, .46, .44], [.58, .64, .58]], sandTint: [1, 1, 1], pathTint: [1, 1, 1], rockTint: [1, 1, 1], ...(cfg.ground || GROUNDS[id] || {}) });
export const groundPics = g => [...new Set(['top', 'sand', 'path', 'rock'].map(k => g[k][0]))].flatMap(n => [[`ph/${n}.webp`, 1], [`ph/${n}_n.webp`]]);

export function groundMaterial({ T, G, ht, HU, time, cfg, place, low }) {
  const K = q => (1 / G[q][1]).toFixed(4), P2 = q => T[G[q][0]], N2 = q => T[G[q][0] + '_n'], dry = cfg.full ? 0 : 1, soft = ['sand', 'snow', 'cracks'].includes(G.top[0]);
  const m = bake(new THREE.MeshStandardMaterial({ roughness: .95, map: P2('top') }), { lm: T.land_lm, uv: 'land', full: cfg.full, walls: place.walls }, s => {
    Object.assign(s.uniforms, { ht: { value: ht }, mapn: { value: N2('top') }, rk: { value: P2('rock') }, rkn: { value: N2('rock') }, sd: { value: P2('sand') }, sdn: { value: N2('sand') }, pt: { value: P2('path') }, ptn: { value: N2('path') }, nn: { value: T.noise }, t: time });
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 wN;').replace('#include <beginnormal_vertex>', '#include <beginnormal_vertex>\nwN=normal;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
      varying vec3 wN; uniform sampler2D ht,mapn,rk,rkn,sd,sdn,pt,ptn,nn; uniform float t; ${HU} float rockK,rgh_; vec3 bump_; ${cfg.groundFn || ''}
      const mat2 TW=mat2(.8,.6,-.6,.8);
      // one scan laid twice, turned and in patches, so the eye never finds the repeat
      void scan(sampler2D a,sampler2D b,vec2 u,vec2 dx,vec2 dy,float q,out vec3 c,out vec3 n){ c=textureGrad(a,u,dx,dy).rgb; n=textureGrad(b,u,dx,dy).rgb; n.xy=n.xy*2.-1.;
        ${low ? '' : `if(q>.02){ vec2 u2=TW*u*.83+.37; vec2 ex=TW*dx*.83,ey=TW*dy*.83; vec3 c2=textureGrad(a,u2,ex,ey).rgb,n2=textureGrad(b,u2,ex,ey).rgb; n2.xy=(n2.xy*2.-1.)*TW; c=mix(c,c2,q); n=mix(n,n2,q); }`} }`)
      .replace('#include <map_fragment>', `
      vec3 N0=normalize(wN); vec2 P=wP.xz; vec4 hi=texture2D(ht,hUv(P)); float big=texture2D(nn,P*.021).r, mid=texture2D(nn,P*.13).g; float Dc=length(wP-cameraPosition), farK=smoothstep(9.,70.,Dc);
      vec2 Px=dFdx(P),Py=dFdy(P); vec3 Wx=dFdx(wP),Wy=dFdy(wP); float q_=smoothstep(.40,.60,texture2D(nn,P*.075+.4).b*.7+mid*.3);
      float st=N0.y+(mid-.5)*.22; rockK=smoothstep(${(cfg.steep?.[0] ?? .80).toFixed(2)},${(cfg.steep?.[1] ?? .66).toFixed(2)},st); float sandK=smoothstep(${(cfg.shore?.[1] ?? 2.5).toFixed(2)},${(cfg.shore?.[0] ?? 1.7).toFixed(2)},wP.y+(big-.5)*1.4+(mid-.5)*.8); float pk=smoothstep(.35,.65,hi.b+(mid-.5)*.5);
      vec3 gc=vec3(.2),gn=vec3(0.),sc=vec3(.2),sn_=vec3(0.),pc=vec3(.2),pn=vec3(0.),rc=vec3(.2),rn=vec3(0.),rw=vec3(0.);
      float wR=rockK, wS=sandK*(1.-rockK), wP_=pk*(1.-sandK*.8)*(1.-rockK), wG=clamp(1.-wR-wS-wP_,0.,1.);
      if(wG>.004){ scan(map,mapn,P*${K('top')},Px*${K('top')},Py*${K('top')},q_,gc,gn); vec3 f=textureGrad(map,P*${K('top')}*.19+.3,Px*${K('top')}*.19,Py*${K('top')}*.19).rgb; gc*=mix(vec3(1.),f/max(dot(f,vec3(.33)),.02)*(.55+dot(f,vec3(.33))*1.6),${soft ? '.10+.20*farK' : '.25+.45*farK'}); gc*=mix(${v(G.tint[0])},${v(G.tint[1])},clamp(big*1.3-.15+(mid-.5)*.4,0.,1.)); }
      if(wS>.004){ scan(sd,sdn,P*${K('sand')},Px*${K('sand')},Py*${K('sand')},q_,sc,sn_); sc*=${v(G.sandTint)}*mix(.90,1.08,mid); }
      if(wP_>.004){ scan(pt,ptn,P*${K('path')},Px*${K('path')},Py*${K('path')},q_,pc,pn); pc*=${v(G.pathTint)}*mix(.86,1.10,big); }
      if(wR>.004||${cfg.groundCode ? 'true' : 'false'}){ vec3 bw=pow(abs(N0),vec3(6.)); bw/=bw.x+bw.y+bw.z; vec3 w=wP*${K('rock')}; vec3 wx=Wx*${K('rock')},wy=Wy*${K('rock')}; rc=vec3(0.); vec3 a; float qk=smoothstep(.42,.58,texture2D(nn,vec2(wP.x+wP.z,wP.y*1.6)*.028).b*.65+texture2D(nn,vec2(wP.x-wP.z,wP.y)*.11).r*.35); w+=vec3(.37,.61,.13)*step(.5,qk);
        if(bw.x>.02){ rc+=textureGrad(rk,w.zy,wx.zy,wy.zy).rgb*bw.x; a=textureGrad(rkn,w.zy,wx.zy,wy.zy).rgb; rn+=vec3(a.xy*2.-1.,a.z)*bw.x; rw+=vec3(0.,a.y*2.-1.,a.x*2.-1.)*bw.x; }
        if(bw.z>.02){ rc+=textureGrad(rk,w.xy,wx.xy,wy.xy).rgb*bw.z; a=textureGrad(rkn,w.xy,wx.xy,wy.xy).rgb; rn+=vec3(a.xy*2.-1.,a.z)*bw.z; rw+=vec3(a.x*2.-1.,a.y*2.-1.,0.)*bw.z; }
        if(bw.y>.02){ rc+=textureGrad(rk,w.xz,wx.xz,wy.xz).rgb*bw.y; a=textureGrad(rkn,w.xz,wx.xz,wy.xz).rgb; rn+=vec3(a.xy*2.-1.,a.z)*bw.y; rw+=vec3(a.x*2.-1.,0.,a.y*2.-1.)*bw.y; }
        vec3 q=wP*${K('rock')}*.21+.13; vec3 f=textureLod(rk,q.zy,2.).rgb*bw.x+textureLod(rk,q.xy,2.).rgb*bw.z+textureLod(rk,q.xz,2.).rgb*bw.y; rc*=.45+f/max(dot(f,vec3(.33)),.02)*dot(f,vec3(.33))*2.; rc*=${v(G.rockTint)}; float sk=texture2D(nn,vec2((wP.x+wP.z)*.11,wP.y*.018)).g; rc*=mix(.72,1.10,sk); rc=mix(rc,rc*vec3(.42,.46,.40),smoothstep(1.3,.1,wP.y+mid)); }
      // whichever stands highest wins
      vec4 hv=vec4(wG*(.5+gn.z),wS*(.5+sn_.z*.6),wP_*(.5+pn.z),wR*(.6+rn.z)); float mx=max(max(hv.x,hv.y),max(hv.z,hv.w))-.22; hv=max(hv-mx,0.); hv/=dot(hv,vec4(1.));
      float wet=smoothstep(.55,.02,wP.y+.06*sin(t*.9+P.x*.35+P.y*.2))*step(-90.,wP.y)*${cfg.sea === false ? '0.' : '1.'}; sc*=mix(vec3(1.),vec3(.52,.48,.43),wet);
      gc*=${soft ? '.80+.34*gn.z' : '.42+.95*gn.z'}; sc*=.86+.24*sn_.z; pc*=.70+.52*pn.z; rc*=.66+.60*rn.z;
      vec3 c=gc*hv.x+sc*hv.y+pc*hv.z; vec3 cR=rc; c=c+cR*hv.w; rgh_=mix(.93,.30,wet*hv.y);
      bump_=(vec3(gn.x,0.,gn.y)*.95*hv.x+vec3(sn_.x,0.,sn_.y)*(.75-.45*wet)*hv.y+vec3(pn.x,0.,pn.y)*.9*hv.z)*(1.-.6*farK)+rw*1.15*hv.w*(1.-.35*farK);
      { float a=texture2D(nn,P*.13+t*.018).r,b=texture2D(nn,P*.12-t*.021+.4).b; float k=pow(max(1.-abs(a-b)*3.2,0.),7.); c+=vec3(.5,.7,.6)*k*smoothstep(0.,-.3,wP.y)*smoothstep(-40.,-1.,wP.y)*mix(.2,.45,smoothstep(-1.5,-4.,wP.y))*${dry}.; }
      ${cfg.groundCode || ''}
      diffuseColor.rgb*=c;`).replace('#include <roughnessmap_fragment>', 'float roughnessFactor=rgh_;').replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\nnormal=normalize(normal+(viewMatrix*vec4(bump_,0.)).xyz);');
  });
  m.userData.ground = 1; m.customProgramCacheKey = () => 'ground ' + cfg.id + low; return m;
}
