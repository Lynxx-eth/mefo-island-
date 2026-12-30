import bpy, math, sys, os, random, numpy as np
from mathutils import Vector, Matrix, noise as mn
from bpy_extras.object_utils import world_to_camera_view
R='/home/claude/mefo/'
D=bpy.data
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=7; c.transparent_max_bounces=24; c.volume_bounces=1; c.sample_clamp_indirect=6; c.caustics_reflective=False; c.caustics_refractive=False; c.use_adaptive_sampling=True; c.adaptive_threshold=.03
    s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.render.image_settings.file_format='PNG'; s.render.threads_mode='AUTO'; return s
def link(o): bpy.context.scene.collection.objects.link(o); return o
def find(n):
    for d in('raw' if n in RAW else '','small3','small2','small','small4'):
        p=f'{R}assets/{d}/{n}.glb'
        if d and os.path.exists(p): return p
    raise SystemExit('missing '+n)
RAW=set()
def load(path,frame=None,anim=None):
    b=set(D.objects); bpy.ops.import_scene.gltf(filepath=path); o=[x for x in D.objects if x not in b]; return o
def bbox(obs):
    dg=bpy.context.evaluated_depsgraph_get(); lo=Vector((1e9,)*3); hi=-lo
    for o in obs:
        if o.type!='MESH' or o.hide_render: continue
        e=o.evaluated_get(dg); me=e.to_mesh(); q=np.empty(len(me.vertices)*3,'f'); me.vertices.foreach_get('co',q); q=q.reshape(-1,3)@np.array(e.matrix_world.to_3x3()).T+np.array(e.matrix_world.translation); e.to_mesh_clear()
        if len(q): lo=Vector(map(min,lo,q.min(0))); hi=Vector(map(max,hi,q.max(0)))
    return lo,hi
def freeze(obs):
    dg=bpy.context.evaluated_depsgraph_get(); new=[]
    for o in obs:
        if o.type!='MESH' or o.name.startswith('Icosphere'): continue
        e=o.evaluated_get(dg); m=D.meshes.new_from_object(e,depsgraph=dg); q=link(D.objects.new(o.name+'_f',m)); q.matrix_world=e.matrix_world.copy(); new.append(q)
    for o in list(obs): D.objects.remove(o)
    for a in list(D.actions): D.actions.remove(a)
    return new
def drop_z(x,y,z0=50,dirn=-1):
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); h=bpy.context.scene.ray_cast(dg,Vector((x,y,z0)),Vector((0,0,dirn))); return h[1].z if h[0] else None
def put(n,size,loc=(0,0,0),rot=0,axis='max',ground=True,frame=1,drop=(),keep=None,tilt=(0,0),obs=None):
    """load model n, scale so its bbox axis = size, stand it at loc"""
    s=bpy.context.scene; obs=obs or load(find(n)); s.frame_set(frame); bpy.context.view_layer.update()
    if D.actions and any(o.animation_data or (o.type=='MESH' and o.data.shape_keys) or any(m.type=='ARMATURE' for m in o.modifiers) for o in obs): obs=freeze(obs)
    kill=[o for o in obs if o.type=='MESH' and (any(k==o.name.split('.')[0] or (not k.startswith('Object') and k in o.name) or any(k in (m.name if m else '') for m in o.data.materials) for k in drop) or (keep and not any(k in o.name for k in keep)))]
    kill+=[o for o in obs if o.type=='MESH' and o.name.startswith('Icosphere')]
    for o in kill: o.hide_render=True; o.hide_viewport=True
    bpy.context.view_layer.update(); lo,hi=bbox(obs); d=hi-lo; k=size/{'max':max(d),'x':d.x,'y':d.y,'z':d.z}[axis]
    e=link(D.objects.new(n,None)); c=(lo+hi)/2; base=Matrix.Translation((-c.x,-c.y,-lo.z if ground else -c.z)); 
    piv=link(D.objects.new(n+'_p',None)); piv.parent=e; piv.matrix_local=base
    for o in obs:
        if o.parent is None: w=o.matrix_world.copy(); o.parent=piv; o.matrix_parent_inverse=Matrix(); o.matrix_basis=w if o.animation_data is None else o.matrix_basis
    e.location=loc; e.rotation_euler=(tilt[0],tilt[1],rot); e.scale=(k,)*3; bpy.context.view_layer.update(); e['dim']=[d.x*k,d.y*k,d.z*k]; e['obs']=[o.name for o in obs]; return e
def again(e,loc,rot=0,s=1):
    """instance of an already placed model"""
    c=D.collections.get('C_'+e.name)
    if not c:
        c=D.collections.new('C_'+e.name)
        for n in e['obs']:
            o=D.objects[n]
            if not o.hide_render and o.type=='MESH': c.objects.link(o)
        c['inv']=[x for r in e.matrix_world.inverted() for x in r]
    i=link(D.objects.new(e.name+'_i',None)); i.instance_type='COLLECTION'; i.instance_collection=c; inv=c['inv']; inv=Matrix([inv[0:4],inv[4:8],inv[8:12],inv[12:16]]); i.matrix_world=Matrix.Translation(loc)@Matrix.Rotation(rot,4,'Z')@Matrix.Scale(e.scale[0]*s,4)@inv; return i
# ---- node helper ----
class N:
    def __init__(s,name,world=None):
        s.m=world or D.materials.new(name)
        try: s.m.use_nodes=True
        except Exception: pass
        s.t=s.m.node_tree; s.t.nodes.clear(); s.out=s.a('OutputWorld' if world else 'OutputMaterial')
    def a(s,ty,inp=None,**k):
        n=s.t.nodes.new('ShaderNode'+ty)
        for a,b in k.items(): setattr(n,a,b)
        for a,b in(inp or {}).items():
            q=n.inputs[a]
            if hasattr(b,'is_output'): s.t.links.new(b,q)
            else: q.default_value=b
        return n
    def l(s,a,b): s.t.links.new(a,b)
    def math(s,op,a,b=0,c=0,clamp=False): return s.a('Math',{0:a,1:b,2:c},operation=op,use_clamp=clamp).outputs[0]
    def ramp(s,f,st):
        n=s.a('ValToRGB',{0:f}); e=n.color_ramp.elements
        while len(e)<len(st): e.new(.5)
        for q,(p,c) in zip(e,st): q.position=p; q.color=(*c,1) if len(c)==3 else c
        return n.outputs[0]
    def mr(s,v,a,b,c=0,d=1,smooth=True): return s.a('MapRange',{'Value':v,'From Min':a,'From Max':b,'To Min':c,'To Max':d},interpolation_type='SMOOTHSTEP' if smooth else 'LINEAR').outputs[0]
    def mix(s,f,a,b,mode='MIX'):
        n=s.a('MixRGB',{0:f,1:a,2:b},blend_type=mode); return n.outputs[0]
    def noise(s,scale,vec=None,detail=6,rough=.55,out=0,dist=0,dims='3D'):
        n=s.a('TexNoise',{'Scale':scale,'Detail':detail,'Roughness':rough,'Distortion':dist},noise_dimensions=dims)
        if vec: s.l(vec,n.inputs['Vector'])
        return n.outputs[out]
    def surf(s,x): s.l(x,s.out.inputs['Surface'])
    def bump(s,h,strength=.5,dist=.1): return s.a('Bump',{'Height':h,'Strength':strength,'Distance':dist}).outputs[0]
def hexc(h): 
    h=h.lstrip('#'); return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 if int(h[i:i+2],16)>10 else int(h[i:i+2],16)/255/12.92 for i in(0,2,4))
def C(h): return (*hexc(h),1)
def pbr(name,col,rough=.6,metal=0,emit=None,es=0,**k):
    n=N(name); p=n.a('BsdfPrincipled',{'Base Color':C(col),'Roughness':rough,'Metallic':metal,**k})
    if emit: p.inputs['Emission Color'].default_value=C(emit); p.inputs['Emission Strength'].default_value=es
    n.surf(p.outputs[0]); return n.m
def sky(elev=20,rot=0,strength=.12,air=1,dust=1,ozone=1,sunsize=1.2,sunint=.6):
    w=D.worlds.new('w'); bpy.context.scene.world=w; n=N('',w); t=n.a('TexSky'); types=[i.identifier for i in t.bl_rna.properties['sky_type'].enum_items]; t.sky_type='MULTIPLE_SCATTERING' if 'MULTIPLE_SCATTERING' in types else 'NISHITA'
    t.sun_elevation=math.radians(elev); t.sun_rotation=math.radians(rot); t.sun_size=math.radians(sunsize); t.sun_intensity=sunint; t.air_density=air; t.ozone_density=ozone
    for k in('dust_density','aerosol_density'):
        if hasattr(t,k): setattr(t,k,dust)
    b=n.a('Background',{0:t.outputs[0],1:strength}); n.surf(b.outputs[0]); return n,b
def flat(col,strength=1):
    w=D.worlds.new('w'); bpy.context.scene.world=w; n=N('',w); n.surf(n.a('Background',{0:C(col),1:strength}).outputs[0]); return n
def light(kind,loc,energy,col='#ffffff',size=1,target=None,**k):
    l=D.lights.new('l',kind); l.energy=energy; l.color=hexc(col)
    if kind=='AREA': l.size=size
    elif kind=='SUN': l.angle=math.radians(size)
    else: l.shadow_soft_size=size
    for a,b in k.items(): setattr(l,a,b)
    o=link(D.objects.new('l',l)); o.location=loc
    if target is not None: o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    return o
def cam(loc,target,lens=35,dof=None,f=2.8,roll=0):
    c=D.cameras.new('c'); o=link(D.objects.new('c',c)); o.location=loc; q=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y'); o.rotation_euler=(q.to_matrix().to_4x4()@Matrix.Rotation(roll,4,'Z')).to_euler(); c.lens=lens; c.clip_end=9000; c.clip_start=.02
    if dof: c.dof.use_dof=True; c.dof.focus_distance=dof; c.dof.aperture_fstop=f
    bpy.context.scene.camera=o; return o
def mesh(name,v,f,mat=None,smooth=True,uv=None):
    m=D.meshes.new(name); m.from_pydata(v,[],f); m.update()
    if smooth: m.polygons.foreach_set('use_smooth',[True]*len(m.polygons))
    if uv is not None: l=m.uv_layers.new(); li=np.empty(len(m.loops),'i'); m.loops.foreach_get('vertex_index',li); l.data.foreach_set('uv',np.asarray(uv,'f')[li].ravel())
    o=link(D.objects.new(name,m)); 
    if mat: m.materials.append(mat)
    return o
def grid(name,size,res,fn,mat,centre=(0,0),attr=None):
    xs=np.linspace(-.5,.5,res)*size; X,Y=np.meshgrid(xs+centre[0],xs+centre[1]); Z=fn(X,Y); v=np.stack([X,Y,Z],-1).reshape(-1,3); i=np.arange(res*res).reshape(res,res); f=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
    m=D.meshes.new(name); m.vertices.add(len(v)); m.vertices.foreach_set('co',v.astype('f').ravel()); m.loops.add(f.size); m.loops.foreach_set('vertex_index',f.ravel().astype('i')); m.polygons.add(len(f)); m.polygons.foreach_set('loop_start',np.arange(0,f.size,4,dtype='i')); m.update(calc_edges=True); m.polygons.foreach_set('use_smooth',[True]*len(f))
    if attr is not None: a=m.attributes.new('d','FLOAT','POINT'); a.data.foreach_set('value',np.asarray(attr(X,Y),'f').ravel())
    m.materials.append(mat); return link(D.objects.new(name,m))
# ---- numpy fractal noise ----
_p=np.random.RandomState(3).permutation(512); _p=np.concatenate([_p,_p,_p]); _g=np.random.RandomState(5).rand(512)*6.283
def pn(x,y):
    xi,yi=np.floor(x).astype(int),np.floor(y).astype(int); xf,yf=x-xi,y-yi; u,v=[t*t*t*(t*(t*6-15)+10) for t in(xf,yf)]
    def g(a,b,dx,dy): h=_g[_p[_p[a&511]+(b&511)]]; return np.cos(h)*dx+np.sin(h)*dy
    a=g(xi,yi,xf,yf); b=g(xi+1,yi,xf-1,yf); c=g(xi,yi+1,xf,yf-1); d=g(xi+1,yi+1,xf-1,yf-1); return ((a+(b-a)*u)*(1-v)+(c+(d-c)*u)*v)*1.5
def fbm(x,y,o=5,ridge=False):
    r=0;a=1;f=1;n=0
    for _ in range(o): q=pn(x*f+_*17.3,y*f-_*9.1); r=r+a*((1-np.abs(q)*2)**1 if ridge else q); n+=a; a*=.5; f*=2.03
    return r/n
def ss(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
# ---- materials ----
def land(sand='#e6cf9c',grass=('#3f6d22','#8aa63d'),rock=('#6e655a','#a89a84'),snow=None,sandh=(.3,1.2),slope=(.72,.86),scale=1):
    n=N('land'); g=n.a('NewGeometry'); s=n.a('SeparateXYZ',{0:g.outputs['Normal']}).outputs[2]; P=g.outputs['Position']; z=n.a('SeparateXYZ',{0:P}).outputs[2]
    a=n.noise(.35/scale,P); b=n.noise(3/scale,P,detail=8,rough=.65); vo=n.a('TexVoronoi',{'Scale':.6/scale,'Vector':P}).outputs[0]
    gr=n.mix(n.mr(a,.35,.65),C(grass[0]),C(grass[1])); gr=n.mix(.55,gr,n.ramp(b,[(.3,(.35,.35,.35)),(.7,(1.3,1.3,1.3))]),'MULTIPLY')
    st=n.a('Mapping',{0:P,3:(.25,.25,1.6)}).outputs[0]; r1=n.noise(1.1/scale,st,detail=10,rough=.68); rk=n.mix(n.mr(r1,.3,.7),C(rock[0]),C(rock[1])); rk=n.mix(.6,rk,n.ramp(b,[(.32,(.35,.35,.35)),(.66,(1.2,1.2,1.2))]),'MULTIPLY')
    sl=n.math('ADD',s,n.math('MULTIPLY',n.math('SUBTRACT',b,.5),.35)); c=n.mix(n.mr(sl,*slope),rk,gr)
    if snow is not None: c=n.mix(n.mr(n.math('ADD',s,n.math('MULTIPLY',n.math('SUBTRACT',b,.5),.4)),.5,.7),c,C('#f1f6fb'))
    zz=n.math('ADD',z,n.math('MULTIPLY',n.math('SUBTRACT',a,.5),1.2*scale)); sd=n.mix(n.mr(z,-.25*scale,.35*scale),C('#a98a5c'),C(sand)); c=n.mix(n.mr(zz,sandh[0]*scale,sandh[1]*scale),sd,c)
    h=n.math('ADD',n.math('MULTIPLY',r1,1),n.math('MULTIPLY',b,.5)); p=n.a('BsdfPrincipled',{'Base Color':c,'Roughness':.9,'Normal':n.bump(h,.8,.35*scale)}); n.surf(p.outputs[0]); return n.m
def seamat(shallow='#39c6bd',mid='#0c7f93',deep='#043c57',wave=1,foam=True,rough=.04):
    n=N('sea'); P=n.a('NewGeometry').outputs['Position']; d=n.a('Attribute',attribute_name='d').outputs['Fac']; w1=n.noise(.5*wave,P,detail=5,rough=.5); w2=n.noise(2.6*wave,P,detail=5,rough=.6); w3=n.noise(.09*wave,P,detail=3)
    c=n.ramp(n.math('MULTIPLY',d,.1),[(0,hexc('#a9e8d6')),(.10,hexc(shallow)),(.34,hexc(mid)),(1,hexc(deep))]); h=n.math('ADD',n.math('MULTIPLY',w1,1.),n.math('ADD',n.math('MULTIPLY',w2,.28),n.math('MULTIPLY',w3,3.)))
    p=n.a('BsdfPrincipled',{'Base Color':c,'Roughness':rough,'IOR':1.33,'Normal':n.bump(h,.55,.32/wave)}); sh=p.outputs[0]
    if foam:
        f1=n.noise(1.5*wave,P,detail=9,rough=.7); f2=n.math('ADD',d,n.math('MULTIPLY',n.math('SUBTRACT',f1,.5),1.6)); e=n.mr(f2,.42,.05); ring=n.math('MULTIPLY',n.mr(n.math('ABSOLUTE',n.math('SUBTRACT',f2,1.15)),.16,.0),.55); f=n.math('MAXIMUM',e,ring)
        sh=n.a('MixShader',{0:f,1:sh,2:n.a('BsdfDiffuse',{0:(.93,.97,.97,1)}).outputs[0]}).outputs[0]
    n.surf(sh); return n.m
def sea(size,res,land_fn,mat,z=0,centre=(0,0),amp=.12,wl=7):
    f=lambda X,Y: z+amp*(fbm(X/wl,Y/wl,4)+.5*fbm(X/wl*2.7+9,Y/wl*2.7,3)); return grid('sea',size,res,f,mat,centre,attr=(lambda X,Y: np.clip(z-land_fn(X,Y),0,30)) if land_fn else (lambda X,Y:X*0+30))
def fallmat(col='#dff5fb',emit=0,glow='#bfefff'):
    n=N('fall'); u=n.a('TexCoord').outputs['UV']; m=n.a('Mapping',{0:u,3:(9,.75,1)}).outputs[0]; a=n.noise(1.3,m,detail=8,rough=.62,dist=.35); m2=n.a('Mapping',{0:u,3:(26,1.6,1)}).outputs[0]; b=n.noise(1.5,m2,detail=6); x=n.a('SeparateXYZ',{0:u}).outputs[0]
    e=n.math('MULTIPLY',n.mr(n.math('ADD',x,n.math('MULTIPLY',n.math('SUBTRACT',a,.5),.35)),0,.16),n.mr(n.math('ADD',x,n.math('MULTIPLY',n.math('SUBTRACT',b,.5),.35)),1,.84)); k=n.mr(n.math('ADD',n.math('MULTIPLY',a,.65),n.math('MULTIPLY',b,.35)),.36,.62); al=n.math('MULTIPLY',e,n.math('ADD',.42,n.math('MULTIPLY',k,.58)))
    c=n.mix(k,C('#5fa9bd'),C(col)); p=n.a('BsdfPrincipled',{'Base Color':c,'Roughness':.35,'Alpha':al,'Normal':n.bump(a,.6,.15),'Subsurface Weight':.0,'Emission Color':C(glow),'Emission Strength':n.math('MULTIPLY',k,emit)}); n.surf(p.outputs[0]); return n.m
def fall(top,drop,w,d=(0,-1),mat=None,out=None,bulge=.12,lava=False):
    """water sheet from point top, flowing towards d then dropping"""
    d=Vector((*d,0)).normalized(); t=Vector((-d.y,d.x,0)); top=Vector(top); out=out or w*.35; V=[];U=[];F=[];S=48;K=14
    for i in range(S+1):
        k=i/S; h=max(k-.08,0)/.92
        for j in range(K+1):
            x=j/K-.5; o=-.5*out+min(k/.08,1)*.5*out+out*math.sqrt(h)*.7+w*bulge*math.cos(x*math.pi)+.04*w*mn.noise(Vector((x*9,h*3,top.x))); y=-h*drop+(.05*w*(1-k/.08) if k<.08 else 0); V.append(top+d*o+t*x*w*(1+.18*h)+Vector((0,0,y))); U.append((j/K,h*drop/w))
    for i in range(S):
        for j in range(K): a=i*(K+1)+j; F.append((a,a+1,a+K+2,a+K+1))
    return mesh('fall',V,F,mat or fallmat(),uv=U)
def mistmat(col='#ffffff',a=.5,seed=0,emit=.0):
    n=N('mist'); u=n.a('TexCoord').outputs['UV']; v=n.a('VectorMath',{0:u,1:(.5,.5,0)},operation='DISTANCE').outputs['Value']; q=n.noise(2.6,n.a('Mapping',{0:u,1:(seed*3.1,seed*1.7,seed)}).outputs[0],detail=7,rough=.55); f=n.math('MULTIPLY',n.mr(n.math('ADD',v,n.math('MULTIPLY',n.math('SUBTRACT',.5,q),1.5)),.40,.08),n.mr(v,.5,.30)); f=n.math('MULTIPLY',f,a)
    s=n.a('AddShader',{0:n.a('BsdfDiffuse',{0:C(col)}).outputs[0],1:n.a('Emission',{0:C(col),1:emit}).outputs[0]}).outputs[0]; s2=n.a('BsdfTranslucent',{0:C(col)}).outputs[0]; s=n.a('MixShader',{0:.5,1:s,2:s2}).outputs[0]
    n.surf(n.a('MixShader',{0:f,1:n.a('BsdfTransparent').outputs[0],2:s}).outputs[0]); return n.m
_mm={}
def mist(p,size,a=.5,col='#ffffff',seed=0,emit=0,asp=1):
    c=bpy.context.scene.camera; k=(col,a,seed%5,emit); m=_mm.get(k) or _mm.setdefault(k,mistmat(col,a,seed%5,emit)); o=mesh('mist',[(-.5,-.5,0),(.5,-.5,0),(.5,.5,0),(-.5,.5,0)],[(0,1,2,3)],m,uv=[(0,0),(1,0),(1,1),(0,1)]); o.location=p; o.scale=(size,size*asp,1); o.rotation_euler=c.rotation_euler; o.visible_shadow=False; return o
def fog(size,loc,density,col='#ffffff',aniso=.3,emit=None,es=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.scale=size; n=N('fog'); v=n.a('VolumePrincipled',{'Color':C(col),'Density':density,'Anisotropy':aniso}); 
    if emit: v.inputs['Emission Color'].default_value=C(emit); v.inputs['Emission Strength'].default_value=es
    n.l(v.outputs[0],n.out.inputs['Volume']); o.data.materials.append(n.m); return o
# ---- plants ----
def leafmat(a,b,trans=.35):
    n=N('leaf'); r=n.a('ObjectInfo').outputs['Random']; q=n.noise(1.3,n.a('NewGeometry').outputs['Position'],detail=2); c=n.mix(n.math('ADD',n.math('MULTIPLY',r,.5),n.math('MULTIPLY',q,.5)),C(a),C(b)); d=n.a('BsdfPrincipled',{'Base Color':c,'Roughness':.55}).outputs[0]; n.surf(n.a('MixShader',{0:trans,1:d,2:n.a('BsdfTranslucent',{0:c}).outputs[0]}).outputs[0]); return n.m
def tree(seed=1,col=('#2c5a1b','#7da23a'),leaves=5200,size=.085):
    r=random.Random(seed); V=[];F=[];MI=[]
    def tube(a,b,ra,rb,k=7):
        a,b=Vector(a),Vector(b); d=(b-a).normalized(); u=d.orthogonal().normalized(); w=d.cross(u); s=len(V)
        for p,q in((a,ra),(b,rb)):
            for i in range(k): t=i/k*6.283; V.append(p+(u*math.cos(t)+w*math.sin(t))*q)
        for i in range(k): F.append((s+i,s+(i+1)%k,s+k+(i+1)%k,s+k+i)); MI.append(0)
    p=Vector((0,0,-.2)); tr=[p]
    for i in range(5): p=p+Vector((r.uniform(-.1,.1),r.uniform(-.1,.1),.45)); tr.append(p)
    for i in range(5): tube(tr[i],tr[i+1],.13*(1-i*.13),.13*(1-(i+1)*.13))
    bl=[(tr[-1]+Vector((0,0,.55)),.75)]
    for i in range(9): a=i*2.4+r.random(); s=tr[2+i%4]; e=s+Vector((math.cos(a)*r.uniform(.6,1.05),math.sin(a)*r.uniform(.6,1.05),r.uniform(.3,.85))); tube(s,e,.05,.02,5); bl.append((e,r.uniform(.42,.68)))
    for i in range(leaves):
        c,q=r.choice(bl); d=Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(0,1))).normalized(); p=c+Vector((d.x,d.y,d.z*.75))*q*(r.random()**.33); n=(d+Vector((r.uniform(-.7,.7),r.uniform(-.7,.7),r.uniform(-.2,.9)))).normalized(); u=n.orthogonal().normalized(); u=(Matrix.Rotation(r.random()*6.28,3,n)@u); w=n.cross(u); s=size*r.uniform(.6,1.3); k=len(V); V+= [p-u*s,p+w*s*.5,p+u*s,p-w*s*.5]; F.append((k,k+1,k+2,k+3)); MI.append(1)
    o=mesh('tree',V,F,smooth=False); o.data.materials.append(D.materials.get('bark') or pbr('bark','#5b4632',.95)); o.data.materials.append(leafmat(*col)); o.data.polygons.foreach_set('material_index',MI); return o
def pine(seed=1,col=('#14351c','#3a6632'),snow=False):
    r=random.Random(seed); V=[];F=[];MI=[]
    for i in range(6): a=i/6*6.283; V+=[Vector((math.cos(a)*.09,math.sin(a)*.09,-.2)),Vector((math.cos(a)*.012,math.sin(a)*.012,3.3))]
    for i in range(6): F.append((2*i,2*((i+1)%6),2*((i+1)%6)+1,2*i+1)); MI.append(0)
    z=.45
    while z<3.25:
        L=1.02*(1-z/3.4)**.8+.05; n=int(9+8*L)
        for i in range(n):
            a=r.random()*6.283; d=Vector((math.cos(a),math.sin(a),0)); s=Vector((-d.y,d.x,0)); l=L*r.uniform(.75,1.15); m=int(12*l)+4
            for j in range(m):
                q=(j+.5)/m; p=Vector((0,0,z+r.uniform(-.05,.05)))+d*l*q+Vector((0,0,-.42*l*q*q+.05*l)); w=.17*(1.05-q)*l**.4+.035
                for sg in(1,-1): k=len(V); t=(s*sg+d*.75+Vector((0,0,r.uniform(-.25,.05)))).normalized(); h=t.cross(Vector((0,0,1))).normalized()*.05; V+=[p-h,p+h,p+t*w+h*.4,p+t*w-h*.4]; F.append((k,k+1,k+2,k+3)); MI.append(2 if snow and r.random()<.62 else 1)
        z+=.115+.05*(1-z/3.3)
    o=mesh('pine',V,F,smooth=False); o.data.materials.append(D.materials.get('bark') or pbr('bark','#4a382a',.95)); o.data.materials.append(leafmat(*col,trans=.2)); o.data.materials.append(pbr('snowleaf','#eef4fa',.8)); o.data.polygons.foreach_set('material_index',MI); return o
def palm(seed=1):
    r=random.Random(seed); V=[];F=[];MI=[]; b=r.uniform(.3,.8); pt=[Vector((b*(i/9)**2,0,3.2*i/9)) for i in range(10)]; K=8
    for i,p in enumerate(pt):
        for k in range(K): a=k/K*6.283; q=.10-.045*i/9+(.012 if i%2 else 0); V.append(p+Vector((math.cos(a)*q,math.sin(a)*q,0)))
    for i in range(9):
        for k in range(K): F.append((i*K+k,i*K+(k+1)%K,(i+1)*K+(k+1)%K,(i+1)*K+k)); MI.append(0)
    c=pt[-1]
    for i in range(17):
        a=i*2.4; el=r.uniform(-.1,.95); d=Vector((math.cos(a),math.sin(a),0)); s=Vector((-d.y,d.x,0)); l=r.uniform(1.25,1.7)
        for j in range(26):
            q=j/26; p=c+d*l*q*math.cos(el*.6)+Vector((0,0,l*(q*math.sin(el)-.75*q*q))); w=.42*math.sin(math.pi*min(q*.9+.12,1))+.04
            for sg in(1,-1): k=len(V); t=(s*sg+d*.55+Vector((0,0,-.45))).normalized(); V+=[p-d*.022,p+d*.022,p+t*w+d*.01,p+t*w]; F.append((k,k+1,k+2,k+3)); MI.append(1)
    o=mesh('palm',V,F,smooth=False); o.data.materials.append(pbr('palmbark','#8a7355',.95)); o.data.materials.append(leafmat('#2f6a22','#8dae3e')); o.data.polygons.foreach_set('material_index',MI); return o
def scatter(protos,pts,smin,smax,seed=1):
    r=random.Random(seed)
    for p in protos: p.hide_render=False
    for i,(x,y,z) in enumerate(pts):
        src=r.choice(protos); o=link(D.objects.new('s',src.data)); o.location=(x,y,z); s=r.uniform(smin,smax); o.scale=(s,s,s*r.uniform(.9,1.15)); o.rotation_euler=(r.uniform(-.05,.05),r.uniform(-.05,.05),r.random()*6.28)
    for p in protos: p.hide_render=True
def rock(seed,size,loc,mat,sq=(1,1,.75)):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5,radius=1); o=bpy.context.object; m=o.data; r=random.Random(seed); pl=[(Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(0,1))).normalized(),r.uniform(.55,.85)) for _ in range(14)]
    for v in m.vertices:
        p=v.co.copy()
        for n,d in pl:
            k=p.dot(n)-d
            if k>0: p-=n*k*.92
        p+=p.normalized()*.07*mn.fractal(p*2.4+Vector((seed,0,0)),1.,2.,6); v.co=p
    m.polygons.foreach_set('use_smooth',[True]*len(m.polygons)); m.materials.append(mat); o.location=loc; o.scale=[size*k for k in sq]; o.rotation_euler=(r.uniform(-.3,.3),r.uniform(-.3,.3),r.random()*6); return o
def stonemat(tint='#f1e3cb',scale=.35,rough=.85,box=True):
    n=N('stone'); P=n.a('TexCoord').outputs['Object']; m=n.a('Mapping',{0:P,3:(scale,)*3}).outputs[0]; i=D.images.load(R+'web/stone.jpg',check_existing=True); j=D.images.load(R+'web/stone_n.jpg',check_existing=True); j.colorspace_settings.name='Non-Color'
    a=n.a('TexImage',{0:m},image=i,projection='BOX',projection_blend=.15); b=n.a('TexImage',{0:m},image=j,projection='BOX',projection_blend=.15); q=n.noise(.5,P,detail=8,rough=.7); c=n.mix(1,a.outputs[0],C(tint),'MULTIPLY'); c=n.mix(.55,c,n.ramp(q,[(.3,(.45,.42,.38)),(.65,(1.15,1.12,1.08))]),'MULTIPLY')
    nm=n.a('NormalMap',{'Color':b.outputs[0],'Strength':1.}).outputs[0]; n.surf(n.a('BsdfPrincipled',{'Base Color':c,'Roughness':rough,'Normal':nm}).outputs[0]); return n.m
def render(name,w=1600,h=900,spp=64,draft=False,exp=0):
    s=bpy.context.scene; s.view_settings.exposure=exp; s.render.resolution_x,s.render.resolution_y=(640,360) if draft else (w,h); s.cycles.samples=20 if draft else spp; s.render.filepath=R+f'concept/{"draft/" if draft else ""}{name}.png'; import time; t=time.time(); bpy.ops.render.render(write_still=True); print('RENDERED',name,round(time.time()-t),'s',flush=True)
# ---- hero ----
def hero(loc=(0,0,0),rot=0,h=1.7,anim='idle',frame=10,pose=None,tilt=None):
    obs=load(R+'concept/hero.glb'); arm=[o for o in obs if o.type=='ARMATURE'][0]; act=[a for a in D.actions if a.name.split('_')[0].split('.')[0]==anim]
    if arm.animation_data:
        for t in arm.animation_data.nla_tracks: t.mute=True
        if act and anim: 
            arm.animation_data.action=act[-1]
            if hasattr(arm.animation_data,'action_slot') and act[-1].slots: arm.animation_data.action_slot=act[-1].slots[0]
        else: arm.animation_data.action=None
    s=bpy.context.scene; f=s.frame_current; s.frame_set(frame); bpy.context.view_layer.update()
    P={b.name:b.matrix_basis.copy() for b in arm.pose.bones}; 
    if arm.animation_data: arm.animation_data_clear()
    for b in arm.pose.bones: b.matrix_basis=P[b.name]
    if pose: bpy.context.view_layer.update(); pose(arm)
    s.frame_set(f); e=link(D.objects.new('hero',None))
    for o in obs:
        if o.parent is None: o.parent=e
    e.location=loc; e.scale=(h/1.7,)*3; e.rotation_euler=(*(tilt or(0,0)),rot); bpy.context.view_layer.update(); e['arm']=arm.name; return e
def turn(arm,b,axis,deg):
    """rotate a pose bone about a WORLD-ish (armature space) axis"""
    p=arm.pose.bones[b]; bpy.context.view_layer.update(); m=p.matrix.copy(); h=m.translation.copy(); p.matrix=Matrix.Translation(h)@Matrix.Rotation(math.radians(deg),4,axis)@Matrix.Translation(-h)@m; bpy.context.view_layer.update()
