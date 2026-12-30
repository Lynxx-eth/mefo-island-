"""tools shared by every place: land, walls, models, plants, baked light, export"""
import sys, json, base64, time, os; sys.path[:0]=['/home/claude/mefo/concept','/home/claude/mefo/game/src']
from cy import *; import bmesh; from fort import Fort; from stones import openness
from PIL import Image, ImageFilter
G='/home/claude/mefo/game/'; T0=time.time(); log=lambda *a:print(f'[{time.time()-T0:.0f}s]',*a,flush=True)
SUNB=Vector((-.52,-.69,.50)).normalized(); FAST='-f' in sys.argv
COL=dict(cave='#5d5659',stone='#c9bba2',trim='#a8977e',roof='#4a2c96',wood='#6b4527',gold='#f0b43a',sign='#f0b43a',glow='#ffc070',dark='#120d0a',flag='#5b2cc4',banner='#5b2cc4',iron='#2a2a2e',cloth='#7a3bd0',hedge='#3c6626',white='#d8d4cc',snow='#e8f0f8',ice='#7fc4dc',rock='#6e655a',black='#0c0c10',paint='#6a2be0',asphalt='#2c2d32',concrete='#a9a49c',steel='#c8ccd4',felt='#0c6b3e',red='#a01828')
def pymesh(n,V,F,mat=None,uv=None,smooth=None):
    m=D.meshes.new(n); m.from_pydata(V,[],F)
    if uv is not None: l=m.uv_layers.new(name='UVMap'); li=np.empty(len(m.loops),'i'); m.loops.foreach_get('vertex_index',li); l.data.foreach_set('uv',np.asarray(uv,'f')[li].ravel())
    if smooth is not None: m.polygons.foreach_set('use_smooth',smooth)
    o=link(D.objects.new(n,m))
    if mat: m.materials.append(mat)
    return o
def sel(*o): bpy.ops.object.select_all(action='DESELECT'); [k.select_set(True) for k in o]; bpy.context.view_layer.objects.active=o[0]
def split_long(m,L):
    bm=bmesh.new(); bm.from_mesh(m); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4])
    for _ in range(6):
        e=[q for q in bm.edges if q.calc_length()>L]
        if not e: break
        bmesh.ops.subdivide_edges(bm,edges=e,cuts=1,use_grid_fill=True)
        bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4])
    bm.to_mesh(m); bm.free()
class Zone:
    def __init__(s,name,H,size,cx=0,cy=0,res=401,lo=-10,hi=30,full=False):
        reset(); s.name=name; s.H=H; s.size,s.cx,s.cy,s.res=size,cx,cy,res; s.full=full; s.out=G+f'out/{name}/'; os.makedirs(s.out,exist_ok=True); a=(np.arange(res)/(res-1)-.5)*size; s.X,s.Y=np.meshgrid(a+cx,a+cy); s.Z=H(s.X,s.Y); s.F=Fort(); s.C=Fort(); s.models=[]; s.rocks=[]; s.TR=dict(tree=[],pine=[],palm=[]); s.place={}; s.r=random.Random(7); s.keepout=[]; s.lo,s.hi=lo,hi; s.tone={}; s.gm=pbr('ground','#b0b0b0',.9)
        json.dump(dict(size=size,cx=cx,cy=cy,res=res,lo=lo,hi=hi,data=base64.b64encode(np.round((np.clip(s.Z,lo,hi)-lo)/(hi-lo)*65535).astype('<u2').tobytes()).decode()),open(s.out+'height.json','w'))
    def h(s,x,y): return float(s.H(np.array([x*1.]),np.array([y*1.]))[0])
    def slope(s,x,y): return math.hypot(s.h(x+.5,y)-s.h(x-.5,y),s.h(x,y+.5)-s.h(x,y-.5))
    def land(s,ratio=.4,cut=-6.9,keep=None):
        n=s.res; i=np.arange(n*n).reshape(n,n); f=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4); v=np.stack([s.X,s.Y,s.Z],-1).reshape(-1,3); k=v[f][:,:,2].max(1)>cut
        if keep is not None: c=v[f].mean(1); k&=keep(c[:,0],c[:,1],c[:,2])
        o=pymesh('land',v.tolist(),f[k].tolist(),s.gm,smooth=[True]*int(k.sum())); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm,geom=[q for q in bm.verts if not q.link_faces],context='VERTS'); bm.to_mesh(o.data); bm.free(); sel(o); d=o.modifiers.new('d','DECIMATE'); d.ratio=ratio; bpy.ops.object.modifier_apply(modifier='d')
        co=np.empty(len(o.data.vertices)*3,'f'); o.data.vertices.foreach_get('co',co); co=co.reshape(-1,3); l=o.data.uv_layers.new(name='UVMap'); li=np.empty(len(o.data.loops),'i'); o.data.loops.foreach_get('vertex_index',li); l.data.foreach_set('uv',(np.c_[(co[:,0]-s.cx)/s.size+.5,(co[:,1]-s.cy)/s.size+.5])[li].astype('f').ravel()); s.ground=o; log('land tris',sum(len(p.vertices)-2 for p in o.data.polygons)); return o
    def rough(s,amp=.9,steep=.80,scale=.32,out=.25):
        # real relief on the walls: ledges, cracks and bulges, pushed into the rock so nobody walks through them
        m=s.ground.data; n=len(m.vertices); co=np.empty(n*3,'f'); m.vertices.foreach_get('co',co); no=np.empty(n*3,'f'); m.vertices.foreach_get('normal',no); co=co.reshape(-1,3); no=no.reshape(-1,3); k=np.clip((steep-no[:,2])/.22,0,1); d=np.zeros(n,'f')
        for i in np.nonzero(k>.01)[0]:
            x,y,q=map(float,co[i]); a=mn.fractal(Vector((x*scale,y*scale,q*scale*.8)),1,2,5); w=x*.10+y*.08+.8*mn.noise(Vector((x*.12,y*.12,q*.1))); t=(q*.42+w)%1; st=min(t/.22,1)*(1-max(0,(t-.80)/.20)); c=abs(mn.noise(Vector((x*.55,y*.55,q*.16+7)))); d[i]=min(out,a*.95*amp-.55*amp+st*.55*amp-max(0,.10-c)*5.*amp)
        s.wallmove=(k*d); h_=no.copy(); h_[:,2]*=.35; co+=h_*(k*d)[:,None]; m.vertices.foreach_set('co',co.ravel()); m.update(); s.place['walls']=1; log('walls roughened',int((k>.01).sum()))
    def model(s,name,size,loc,rot=0,axis='max',tris=None,solid=True,drop=(),keep=None,tilt=(0,0),frame=1,ground=True,tex=None,sink=0,rename=None):
        e=put(name,size,(loc[0],loc[1],loc[2]-sink),rot,axis,drop=drop,keep=keep,tilt=tilt,frame=frame,ground=ground); obs=[]
        for n in e['obs']:
            o=D.objects[n]
            if o.type!='MESH' or o.hide_render: continue
            if o.data.users>1: o.data=o.data.copy()
            w=o.matrix_world.copy(); o.parent=None; o.data.transform(w); 
            if w.determinant()<0: o.data.flip_normals()
            o.matrix_world=Matrix(); obs.append(o)
        sel(*obs); bpy.ops.object.join() if len(obs)>1 else None; o=obs[0]; o.name='x_'+(rename or name)[:18]; m=o.data; n0=sum(len(p.vertices)-2 for p in m.polygons)
        while len(m.uv_layers)>1: m.uv_layers.remove(m.uv_layers[-1])
        if m.uv_layers: m.uv_layers[0].name='UVMap'
        for c in list(m.color_attributes): m.color_attributes.remove(c)
        if tris and n0>tris:
            bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=max(e['dim'])*2e-5); bpy.ops.object.mode_set(mode='OBJECT'); d=o.modifiers.new('d','DECIMATE'); d.ratio=tris/sum(len(p.vertices)-2 for p in m.polygons); bpy.ops.object.modifier_apply(modifier='d')
        s.plain(o,tex or 1024)
        s.models.append(o); log(name,[round(q,1) for q in e['dim']],'tris',n0,'->',sum(len(p.vertices)-2 for p in o.data.polygons))
        if solid: s.solid_of(o)
        o['dim']=list(e['dim']); return o
    def take(s,name,obs,tris=None,solid=True,px=1024):
        # turn finished objects (with bevels, instances, parents) into one plain model
        bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); new=[]
        for o in obs:
            if o.type not in('MESH','CURVE','FONT') or o.hide_render: continue
            e=o.evaluated_get(dg); m=D.meshes.new_from_object(e,depsgraph=dg); w=e.matrix_world.copy(); m.transform(w)
            if w.determinant()<0: m.flip_normals()
            new.append(D.objects.new('t',m))
        for o in obs: o.hide_render=True; o.hide_viewport=True
        for o in new:
            link(o)
            if not o.data.uv_layers: o.data.uv_layers.new(name='UVMap')
            while len(o.data.uv_layers)>1: o.data.uv_layers.remove(o.data.uv_layers[-1])
            o.data.uv_layers[0].name='UVMap'
            for c in list(o.data.color_attributes): o.data.color_attributes.remove(c)
        sel(*new); bpy.ops.object.join() if len(new)>1 else None; o=new[0]; o.name='x_'+name; n=sum(len(p.vertices)-2 for p in o.data.polygons)
        if tris and n>tris: d=o.modifiers.new('d','DECIMATE'); d.ratio=tris/n; bpy.ops.object.modifier_apply(modifier='d')
        s.plain(o,px); s.models.append(o); log(name,'taken',n,'->',sum(len(p.vertices)-2 for p in o.data.polygons))
        if solid: s.solid_of(o)
        return o
    def bridge(s,p0,p1,w=3.2,arch=1.2,slab='c_f3e6cf_5',rail='rail',step=1.25,gap=.14,posts=5):
        # floating slabs with a gold rail, and one smooth surface to walk on
        F=s.F; dx,dy=p1[0]-p0[0],p1[1]-p0[1]; L=math.hypot(dx,dy); a=math.atan2(dy,dx); n=round(L/step); f=lambda t:p0[2]+(p1[2]-p0[2])*t+arch*math.sin(math.pi*t); at=lambda t,o=0:(p0[0]+dx*t-math.sin(a)*o,p0[1]+dy*t+math.cos(a)*o); side=lambda t,o,z:(*at(t,o),z)
        for i in range(n):
            t0,t1=(i+gap/2)/n,(i+1-gap/2)/n; za,zb=f(t0),f(t1); T=.34; C=[side(t,o*w/2,z-q) for q in(T,0) for t,z in((t0,za),(t1,zb)) for o in(-1,1)]
            for q in((0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(1,3,7,5),(0,4,6,2)): F.quad(slab,[C[k] for k in q],[(0,0),(1,0),(1,1),(0,1)])
            for o in(-1,1): F.quad(rail,[side(t0,o*(w/2-.25),za+.012),side(t1,o*(w/2-.25),zb+.012),side(t1,o*(w/2-.37),zb+.012),side(t0,o*(w/2-.37),za+.012)][::1 if o<0 else -1][::-1],[(0,0)]*4)
        m=max(8,n); P=[(i/m) for i in range(m+1)]
        for t0,t1 in zip(P,P[1:]):
            za,zb=f(t0),f(t1); F.solid([side(t0,-w/2,za),side(t1,-w/2,zb),side(t1,w/2,zb),side(t0,w/2,za)],[(0,1,2,3)])
            for o in(-1,1): F.solid([side(t0,o*w/2,za-.3),side(t1,o*w/2,zb-.3),side(t1,o*w/2,zb+1.1),side(t0,o*w/2,za+1.1)],[(0,1,2,3)])
        k=max(2,round(L/posts))
        for o in(-1,1):
            for i in range(k+1): x,y=at(i/k,o*(w/2-.08)); F.box(rail,x,y,f(i/k)-.1,.14,.14,1.05,a,solid=False); F.tube(rail,x,y,f(i/k)+.93,.13,.03,.2,8,0)
            for i in range(k):
                R=6
                for j in range(R):
                    t0,t1=(i+j/R)/k,(i+(j+1)/R)/k; dip=lambda t:.80-.26*math.sin(math.pi*((t*k)%1 if t*k%1>1e-6 else 0)); za=f(t0)+dip(t0); zb=f(t1)+(dip(t1) if j<R-1 else .80); q=.05
                    A,B=side(t0,o*(w/2-.08),za),side(t1,o*(w/2-.08),zb)
                    for u,v in(((0,-q),(q*1.,0)),((q,0),(0,q)),((0,q),(-q,0)),((-q,0),(0,-q))): F.quad(rail,[(A[0]-math.sin(a)*u[0],A[1]+math.cos(a)*u[0],A[2]+u[1]),(B[0]-math.sin(a)*u[0],B[1]+math.cos(a)*u[0],B[2]+u[1]),(B[0]-math.sin(a)*v[0],B[1]+math.cos(a)*v[0],B[2]+v[1]),(A[0]-math.sin(a)*v[0],A[1]+math.cos(a)*v[0],A[2]+v[1])],[(0,0)]*4,True)
    def lathe(s,m,x,y,prof,k=40,inside=False,a0=0,a1=6.28319,solid=False,sm=True,u=1.):
        V=[];U=[];Fc=[]; n=len(prof); d=0
        for j,(r,z) in enumerate(prof):
            if j: d+=math.hypot(r-prof[j-1][0],z-prof[j-1][1])
            for i in range(k+1): t=a0+(a1-a0)*i/k; V.append((x+math.cos(t)*r,y+math.sin(t)*r,z)); U.append((i/k*(a1-a0)*max(p[0] for p in prof)*u,d*u))
        for j in range(n-1):
            for i in range(k): f=(j*(k+1)+i,j*(k+1)+i+1,(j+1)*(k+1)+i+1,(j+1)*(k+1)+i); Fc.append(f[::-1] if inside else f)
        s.F.add(m,V,Fc,U,sm); 
        if solid: s.F.solid(V,Fc)
    def ball(s,m,x,y,z,r,k=12): s.lathe(m,x,y,[(r*math.sin(t/8*math.pi)+1e-4,z-r*math.cos(t/8*math.pi)) for t in range(9)],k)
    def column(s,x,y,z,h,r=.42,m='white',cap='gold',solid=True):
        s.F.box(cap,x,y,z,r*3,r*3,.22,solid=False); s.lathe(m,x,y,[(r*1.35,z+.22),(r*1.35,z+.36),(r*1.05,z+.5),(r,z+.8),(r*.96,z+h*.5),(r*.84,z+h-.7),(r*1.0,z+h-.6),(r*1.25,z+h-.32)],20); s.F.box(cap,x,y,z+h-.32,r*2.9,r*2.9,.32,solid=False)
        if solid: s.F.box('x',x,y,z,r*2.2,r*2.2,h,vis=False)
    def castle(s,dx,dy,dz,ren={}):
        from fort import castle; c=castle(); c=c[0] if isinstance(c,tuple) else c; F=s.F
        for k,(V,Fc,U,Sm) in c.G.items():
            g=F.G.setdefault(ren.get(k,k),([],[],[],[])); n=len(g[0]); g[0].extend((x+dx,y+dy,z+dz) for x,y,z in V); g[2].extend(U); g[1].extend(tuple(i+n for i in f) for f in Fc); g[3].extend(Sm)
        F.solid([(x+dx,y+dy,z+dz) for x,y,z in c.S[0]],c.S[1]); F.torch+=[(x+dx,y+dy,z+dz) for x,y,z in c.torch]
    def plain(s,o,px):
        # keep only the colour picture of each material, no bigger than needed
        for i,m in enumerate(o.data.materials):
            if m is None or m.name.startswith('x|'): continue
            im=None; col=(.7,.7,.7,1); al=False
            for k in m.node_tree.nodes:
                if k.type=='BSDF_PRINCIPLED':
                    q=k.inputs['Base Color']; col=tuple(q.default_value); al=k.inputs['Alpha'].is_linked or k.inputs['Alpha'].default_value<.99; n=q.links[0].from_node if q.is_linked else None; g=0
                    while n and n.type!='TEX_IMAGE' and g<6: g+=1; l=[a for a in n.inputs if a.is_linked]; n=l[0].links[0].from_node if l else None; 
                    if n and n.type=='TEX_IMAGE': im=n.image
            if im is None:
                t=[k.image for k in m.node_tree.nodes if k.type=='TEX_IMAGE' and k.image and k.image.colorspace_settings.name=='sRGB']; im=t[0] if t else None
            if im and max(im.size)>px: im.scale(max(1,round(im.size[0]*px/max(im.size))),max(1,round(im.size[1]*px/max(im.size))))
            em=0; rg,mt=.85,0
            for k in m.node_tree.nodes:
                if k.type=='BSDF_PRINCIPLED':
                    if k.inputs['Emission Strength'].default_value>1.5 and not im: em=1; col=tuple(k.inputs['Emission Color'].default_value)
                    if not k.inputs['Roughness'].is_linked: rg=k.inputs['Roughness'].default_value
                    if not k.inputs['Metallic'].is_linked: mt=k.inputs['Metallic'].default_value
            col=s.tone.get(m.name.split('.')[0],col); q=N('x|'+('E|' if em else '')+m.name[:22]); p=q.a('BsdfPrincipled',{'Roughness':rg,'Metallic':0 if im else mt}); 
            if im:
                t=q.a('TexImage',image=im); q.l(t.outputs[0],p.inputs['Base Color'])
                if al: q.l(t.outputs[1],p.inputs['Alpha'])
            else: p.inputs['Base Color'].default_value=col
            q.surf(p.outputs[0]); o.data.materials[i]=q.m
    def copy(s,o,loc,rot=0,k=1,about=None,solid=True):
        q=link(D.objects.new(o.name,o.data.copy())); c=Vector(about); q.data.transform(Matrix.Translation(loc)@Matrix.Rotation(rot,4,'Z')@Matrix.Scale(k,4)@Matrix.Translation(-c)); s.models.append(q)
        if solid: s.solid_of(q)
        return q
    def solid_of(s,o,most=2600):
        n=sum(len(p.vertices)-2 for p in o.data.polygons); q=None
        if n>most:
            q=link(D.objects.new('sq',o.data.copy())); sel(q); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=.004); bpy.ops.object.mode_set(mode='OBJECT'); d=q.modifiers.new('d','DECIMATE'); d.ratio=most/n; bpy.ops.object.modifier_apply(modifier='d')
        m=(q or o).data; s.C.solid([tuple(v.co) for v in m.vertices],[tuple(p.vertices) for p in m.polygons])
        if q: D.objects.remove(q)
    def rock(s,x,y,k,dz=.1,sq=(1,1,.75),z=None,solid=True):
        o=rock(len(s.rocks)+3+int(abs(x)*7)%50,k,(x,y,(s.h(x,y) if z is None else z)+dz*k),s.gm,sq); sel(o); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); d=o.modifiers.new('d','DECIMATE'); d.ratio=.07 if k<2.5 else .09; bpy.ops.object.modifier_apply(modifier='d'); s.rocks.append(o); s.keepout.append((x,y,k*1.1))
        if solid: s.solid_of(o)
        return o
    def plant(s,kind,num,box,zlo,zhi,gap,m=.8,slope=.62,ok=None):
        k=t=0
        while k<num and t<num*160:
            t+=1; x,y=s.r.uniform(*box[:2]),s.r.uniform(*box[2:]); z=s.h(x,y)
            if not zlo<z<zhi or any(math.hypot(x-a,y-b)<c+m for a,b,c in s.keepout) or (ok and not ok(x,y)) or s.slope(x,y)>slope or any(math.hypot(x-a[0],y-a[1])<gap for l in s.TR.values() for a in l): continue
            s.TR[kind].append((round(x,2),round(y,2),round(z,2),round(s.r.random()*6.28,2),round(s.r.uniform(.85,1.25),2))); k+=1
    def finish(s,sun=True,sunspp=8,aospp=24,lm=1024,split=1.7,aod=14,fullspp=40,lights=None,scale=4,solidfix=None):
        sc=bpy.context.scene; q=4 if FAST else 1
        P=dict(tree=(tree,2.1),pine=(pine,2.2),palm=(palm,2.0))
        for n,(fn,k) in P.items():
            if not s.TR[n]: continue
            o=fn(1)
            for x,y,z,a,g in s.TR[n]:
                c=link(D.objects.new('pl',o.data)); c.location=(x,y,z-.1); c.rotation_euler=(0,0,a); c.scale=(k*g,)*3
                rr=dict(tree=.30,pine=.26,palm=.24)[n]; s.C.solid([(x+math.cos(i/6*6.283)*rr*g,y+math.sin(i/6*6.283)*rr*g,z+d) for d in(-.5,3.2) for i in range(6)],[(i,(i+1)%6,6+(i+1)%6,6+i) for i in range(6)])
            o.hide_render=True; o.hide_viewport=True
        s.C.solid(*s.F.S) if s.F.S[0] else None; build=[]
        for n,(V,F,U,S) in s.F.G.items():
            m=D.materials.get('m_'+n) or pbr('m_'+n,COL.get(n,'#a0a0a0'),.8); o=pymesh('b_'+n,V,F,m,U,S); 
            if any(S): bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=[v for v in bm.verts if any(k.smooth for k in v.link_faces)],dist=.0008); bm.to_mesh(o.data); bm.free()
            split_long(o.data,split); build.append(o)
            if n in('rail','railw'): o.visible_shadow=False; o.visible_diffuse=False
        rk=None
        if s.rocks: sel(*s.rocks); bpy.ops.object.join() if len(s.rocks)>1 else None; rk=s.rocks[0]; rk.name='rocks'; rk.data.materials.clear(); rk.data.materials.append(s.gm); rk.data.polygons.foreach_set('material_index',[0]*len(rk.data.polygons))
        sol=pymesh('solid',*s.C.S,s.gm); sol.hide_render=True; log('solid tris',sum(len(p.vertices)-2 for p in sol.data.polygons),'build tris',sum(len(p.vertices)-2 for o in build for p in o.data.polygons))
        if sun: 
            w=D.worlds.new('w'); sc.world=w; w.light_settings.distance=aod; su=light('SUN',(0,0,0),3,'#ffffff',.9); su.rotation_euler=SUNB.to_track_quat('Z','Y').to_euler()
        bk=sc.render.bake; bk.use_clear=True; bk.margin=6; sc.cycles.use_denoising=False; sc.cycles.use_adaptive_sampling=False; bk.use_pass_color=False; bk.use_pass_direct=True; bk.use_pass_indirect=True
        def img(o,kind,spp):
            im=D.images.new('b'+kind,lm,lm,float_buffer=True,is_data=True)
            for m in o.data.materials: nt=m.node_tree; nd=nt.nodes.get('BK') or nt.nodes.new('ShaderNodeTexImage'); nd.name='BK'; nd.image=im; nt.nodes.active=nd
            sel(o); sc.cycles.samples=max(1,spp//q); bpy.ops.object.bake(type=kind,target='IMAGE_TEXTURES',save_mode='INTERNAL'); a=np.empty(lm*lm*4,'f'); im.pixels.foreach_get(a); return a.reshape(lm,lm,4)[::-1]
        def vc(o,kind,spp):
            m=o.data; c=m.color_attributes.new('b','FLOAT_COLOR','POINT'); m.color_attributes.active_color=c; sel(o); sc.cycles.samples=max(1,spp//q); bpy.ops.object.bake(type=kind,target='VERTEX_COLORS'); a=np.empty(len(m.vertices)*4,'f'); c=m.color_attributes['b']; c.data.foreach_get('color',a); m.color_attributes.remove(m.color_attributes['b']); return a.reshape(-1,4)
        def setc(o,rgb): m=o.data; c=m.color_attributes.new('Col','BYTE_COLOR','POINT'); c.data.foreach_set('color_srgb',np.c_[rgb,np.ones(len(rgb))].clip(0,1).astype('f').ravel()); m.color_attributes.active_color=m.color_attributes['Col']; m.color_attributes.render_color_index=0
        allo=build+s.models+([rk] if rk else [])
        if s.full:
            if lights: lights()
            sc.cycles.max_bounces=4; a=img(s.ground,'DIFFUSE',fullspp)[...,:3]
            import cv2; a=cv2.bilateralFilter(np.ascontiguousarray(a),7,.35,2.); Image.fromarray((np.clip(a/scale,0,1)**.5*255).astype('u1')).save(s.out+'land_lm.jpg',quality=91,subsampling=0); log('ground light',np.percentile(a,[50,95]))
            for o in allo+([s.ground] if s.place.get('walls') else []): setc(o,np.clip(vc(o,'DIFFUSE',fullspp)[:,:3]/scale,0,1)**.5)
        else:
            sh=img(s.ground,'SHADOW',sunspp)[...,0]; ao=img(s.ground,'AO',aospp)[...,0]; Image.fromarray((np.stack([sh.clip(0,1),ao.clip(0,1),sh*0],-1)*255).astype('u1')).filter(ImageFilter.GaussianBlur(.7)).save(s.out+'land_lm.jpg',quality=90,subsampling=0); log('ground light')
            for o in allo+([s.ground] if s.place.get('walls') else []): a=vc(o,'SHADOW',sunspp*2)[:,0]; b=vc(o,'AO',aospp*2)[:,0]; setc(o,np.c_[a,b,a*0])
        log('light done')
        s.place['trees']=s.TR; s.place['torches']=[[round(k,2) for k in t] for t in s.F.torch]; json.dump(s.place,open(s.out+'place.json','w'))
        for m in D.materials:
            if m.node_tree and m.node_tree.nodes.get('BK'): m.node_tree.nodes.remove(m.node_tree.nodes['BK'])
        def ex(obs,name,**k): sel(*obs); bpy.ops.export_scene.gltf(filepath=s.out+name+'.glb',use_selection=True,export_yup=True,export_animations=False,**k)
        ex([s.ground],'land',export_image_format='NONE',**(dict(export_vertex_color='ACTIVE') if s.place.get('walls') else {})); s.files=['land']
        if build: ex(build,'build',export_image_format='NONE',export_vertex_color='ACTIVE'); s.files.append('build')
        if s.models: ex(s.models,'models',export_image_format='WEBP',export_image_quality=80,export_vertex_color='ACTIVE'); s.files.append('models')
        if rk: ex([rk],'rocks',export_image_format='NONE',export_vertex_color='ACTIVE'); s.files.append('rocks')
        ex([sol],'solid',export_image_format='NONE',export_normals=False,export_texcoords=False); s.files.append('solid'); json.dump(s.files,open(s.out+'files.json','w')); log(s.name,'done')
