# an open MEFO race buggy and a seated driver, both light enough to have six on the road
from zone import *; from cy import hero,turn; from props import sit
import bmesh
z=Zone('tmp',lambda X,Y:X*0,20,0,0,9,-1,1)
paint=pbr('paint','#6a2be0',.22,.3); trim=pbr('trimc','#f5bb45',.28,.9); blk=pbr('blk','#0d0d10',.55); dark=pbr('cab','#17131f',.8); met=pbr('rim','#c9ccd4',.2,1); tyre=pbr('tyre','#101012',.9); hl=pbr('hl','#ffffff',.3,0,'#fff2d0',30); tl=pbr('tl','#ff1a10',.3,0,'#ff1a10',14); white=pbr('white','#f6f2ea',.4); seat=pbr('seat','#a01c30',.7)
O=[]
def add(o,m,sm=True):
    o.data.materials.clear(); o.data.materials.append(m); 
    if sm: o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))
    O.append(o); return o
def loft(secs,m,cap=True,sub=1):
    # secs: list of (x, [(y,z)...]) right half profile, mirrored
    n=len(secs[0][1]); V=[];Fc=[]
    for x,P in secs: V+=[(x,y,q) for y,q in P]+[(x,-y,q) for y,q in P[::-1]]
    k=2*n
    for i in range(len(secs)-1):
        for j in range(k): Fc.append((i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j))
    if cap: Fc+=[tuple(range(k)),tuple((len(secs)-1)*k+j for j in range(k))[::-1]]
    o=mesh('l',V,Fc); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free()
    if sub: s=o.modifiers.new('s','SUBSURF'); s.levels=s.render_levels=sub
    return add(o,m)
def pipe(P,r,m,k=8,cyc=False):
    c=D.curves.new('p','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=1; c.resolution_u=4; s=c.splines.new('POLY'); s.points.add(len(P)-1); s.use_cyclic_u=cyc
    for a,p in zip(s.points,P): a.co=(*p,1)
    o=link(D.objects.new('p',c)); c.materials.append(m); c.use_fill_caps=True; O.append(o)
def box(x,y,q,a,b,c,m,rz=0,ry=0,rx=0,bv=.02):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,q),rotation=(rx,ry,rz)); o=bpy.context.object; o.scale=(a,b,c); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); w=o.modifiers.new('b','BEVEL'); w.width=bv; w.segments=2; return add(o,m,False)
def cyl(x,y,q,r,L,m,rot=(0,0,0),k=16,r2=None): bpy.ops.mesh.primitive_cone_add(radius1=r,radius2=r if r2 is None else r2,depth=L,vertices=k,location=(x,y,q),rotation=rot); return add(bpy.context.object,m)
arc=lambda cx,cz,r,a0,a1,n:[(cx+math.cos(a0+(a1-a0)*i/n)*r,cz+math.sin(a0+(a1-a0)*i/n)*r) for i in range(n+1)]
# tub, nose, tail
loft([(-1.55,[(.50,.34),(.66,.40),(.70,.62),(.62,.78)]),(-1.0,[(.60,.28),(.76,.36),(.80,.66),(.70,.84)]),(-.2,[(.62,.26),(.80,.34),(.84,.64),(.74,.82)]),(.55,[(.58,.26),(.76,.34),(.80,.64),(.68,.84)]),(1.0,[(.50,.28),(.64,.36),(.66,.62),(.54,.82)])],paint,sub=1)
loft([(.62,[(.30,.60),(.56,.70),(.54,.92),(.26,1.00)]),(1.1,[(.30,.40),(.55,.50),(.53,.80),(.26,.90)]),(1.6,[(.26,.34),(.48,.42),(.44,.66),(.22,.75)]),(2.02,[(.18,.34),(.34,.40),(.31,.54),(.16,.60)])],paint,sub=1)
box(1.36,0,.845,.95,.16,.02,trim,ry=.235,bv=.005)
# cockpit
box(-.18,0,.775,1.45,1.14,.16,dark,bv=.05); 
for s in(-1,): 
    box(-.42,0,.82,.52,.56,.16,seat,bv=.06); box(-.70,0,1.14,.16,.56,.66,seat,ry=-.16,bv=.07); box(-.735,0,1.56,.12,.30,.20,seat,ry=-.16,bv=.05)
pipe([(.50,0,.98),(.24,0,1.10)],.028,blk); bpy.ops.mesh.primitive_torus_add(major_radius=.17,minor_radius=.026,major_segments=24,minor_segments=8,location=(.22,0,1.11),rotation=(0,-1.15,0)); add(bpy.context.object,blk); box(.22,0,1.11,.045,.30,.02,trim,ry=-1.15,bv=.005)
# roll cage and lamps
for s in(-1,1):
    pipe([(.62,s*.60,.84),(.34,s*.62,1.30),(.12,s*.60,2.06),(.0,s*.56,2.15),(-.80,s*.56,2.18),(-.95,s*.58,2.10),(-1.35,s*.60,.86)],.040,trim); pipe([(-.92,s*.58,2.10),(-.92,s*.68,.84)],.036,trim)
pipe([(.04,-.58,2.13),(.04,.58,2.13)],.036,trim); pipe([(-.84,-.56,2.17),(-.84,.56,2.17)],.036,trim); pipe([(-.92,-.62,1.36),(-.92,.62,1.36)],.030,trim)
for y in(-.39,-.13,.13,.39): cyl(.10,y,2.23,.098,.12,blk,(0,math.pi/2,0),14); cyl(.168,y,2.23,.082,.02,hl,(0,math.pi/2,0),14)
# engine, pipes, spoiler, bumpers, lamps
box(-1.32,0,.92,.50,.60,.30,met,bv=.04); [cyl(-1.32,s*.17,1.12,.10,.16,trim,k=14) for s in(-1,1)]; box(-1.32,0,1.02,.56,.40,.06,blk)
for s in(-1,1): pipe([(-1.35,s*.36,.86),(-1.62,s*.40,.80),(-1.85,s*.40,.92),(-2.05,s*.40,1.10)],.062,met); pipe([(-1.45,s*.52,.84),(-1.80,s*.58,1.48)],.030,blk); box(-1.88,s*.80,1.55,.46,.035,.30,paint)
box(-1.88,0,1.53,.36,1.60,.045,paint,ry=.16); box(-2.05,0,1.585,.05,1.60,.05,trim,ry=.16,bv=.01); box(-1.62,0,.55,.08,1.10,.12,blk); [box(-1.67,s*.42,.68,.04,.26,.08,tl,bv=.01) for s in(-1,1)]
pipe([(1.85,-.70,.42),(2.16,-.50,.42),(2.22,0,.42),(2.16,.50,.42),(1.85,.70,.42)],.045,trim); pipe([(2.05,-.40,.62),(2.12,0,.64),(2.05,.40,.62)],.035,trim)
for s in(-1,1): cyl(1.80,s*.37,.70,.125,.16,blk,(0,math.pi/2,0),16); cyl(1.89,s*.37,.70,.105,.02,hl,(0,math.pi/2,0),16)
for s in(-1,1): pipe([(1.80,s*.22,.44),(2.21,s*.22,.42)],.03,blk); pipe([(1.72,s*.25,.60),(2.09,s*.25,.62)],.025,blk); pipe([(1.80,s*.18,.62),(1.80,s*.37,.68)],.035,blk)
# M on the nose
q=[(-.42,-.4),(-.42,.1),(-.36,.32),(-.24,.4),(-.1,.32),(0,.2),(.1,.32),(.24,.4),(.36,.32),(.42,.1),(.42,-.4),(.16,-.4),(.16,-.06),(0,-.2),(-.16,-.06),(-.16,-.4)]
def disc(P,m,sc,x,y,q0,ry,rz=0,rx=0): V=[Vector((b*sc,-a*sc,0)) for a,b in P]; R=Matrix.Rotation(rz,3,'Z')@Matrix.Rotation(ry,3,'Y')@Matrix.Rotation(rx,3,'X'); o=mesh('d',[tuple(R@v+Vector((x,y,q0))) for v in V],[tuple(range(len(V)))[::-1]]); o.data.update(); add(o,m,False); 
circ=[(math.cos(i/20*6.2832)*.5,math.sin(i/20*6.2832)*.5) for i in range(20)]
for s in(-1,1): 
    o=mesh('n',[(-.35+a*.44,s*.852,.60+b*.44) for a,b in circ],[tuple(range(20)) if s<0 else tuple(range(20))[::-1]]); add(o,white,False); o=mesh('n',[(-.35+(a*.36)*(1 if s<0 else -1),s*.862,.60+b*.36) for a,b in q],[tuple(range(16))[::-1] if s<0 else tuple(range(16))]); add(o,paint,False)
# mudguards and arms
WP=[(1.32,.86,.42,.40,.30),(-1.12,.92,.48,.48,.40)] # x, y, z centre, radius, width
for wx,wy,wz,wr,ww in WP:
    for s in(-1,1):
        V=[];Fc=[];n=14
        for i in range(n+1):
            t=.35+(2.5-.35)*i/n
            for rr,o in((wr+.10,-.5),(wr+.13,-.5),(wr+.13,.5),(wr+.10,.5)): V.append((wx+math.cos(t)*rr,s*wy+o*ww*1.15,wz+math.sin(t)*rr))
        for i in range(n): 
            for j in range(4): a,b=i*4+j,i*4+(j+1)%4; Fc.append((a,b,b+4,a+4))
        Fc+=[(0,1,2,3),(n*4+3,n*4+2,n*4+1,n*4)]; o=mesh('g',V,Fc); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); w=o.modifiers.new('b','BEVEL'); w.width=.012; add(o,paint)
        pipe([(wx,s*.45,wz-.02),(wx,s*(wy-.05),wz)],.045,blk); pipe([(wx-.25,s*.5,wz+.06),(wx,s*(wy-.10),wz+.10)],.028,met); pipe([(wx+.08,s*.52,wz+.42),(wx,s*(wy-.12),wz+.02)],.045,trim)
body=z.take('body',O,11000,False,128); body.name='body'; out=[body]
for i,(wx,wy,wz,wr,ww,s) in enumerate([(*w,s) for w in WP for s in(-1,1)]):
    O.clear(); V=[];Fc=[];K=20; prof=[(wr*.62,-.5),(wr*.90,-.5),(wr*.99,-.40),(wr,-.2),(wr,.2),(wr*.99,.40),(wr*.90,.5),(wr*.62,.5)]
    for a in range(K):
        t=a/K*6.28319; kn=1.035 if a%2 else 1.0
        for r_,o_ in prof: V.append((math.cos(t)*r_*(kn if r_>wr*.95 else 1),o_*ww,math.sin(t)*r_*(kn if r_>wr*.95 else 1)))
    n=len(prof); Fc=[(a*n+j,a*n+j+1,((a+1)%K)*n+j+1,((a+1)%K)*n+j) for a in range(K) for j in range(n-1)]; o=mesh('t',V,Fc); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); add(o,tyre,False)
    cyl(0,0,0,wr*.63,ww*.80,blk,(math.pi/2,0,0),20); 
    for a in range(5): t=a/5*6.283; box(math.cos(t)*wr*.30,s*ww*.42,math.sin(t)*wr*.30,wr*.60,.04,.09,met,ry=-t,bv=.012)
    cyl(0,s*ww*.45,0,.07,.06,trim,(math.pi/2,0,0),10)
    w=z.take('wheel%d'%i,O,1300,False,128); w.name='wheel%d'%i; w.location=(wx,s*wy,wz); out.append(w)
sel(*out); bpy.ops.export_scene.gltf(filepath='/home/claude/mefo/game/out/life/buggy.glb',use_selection=True,export_yup=True,export_image_format='NONE')
print('mats',[m.name for m in body.data.materials])
# driver: the hero seated, hands on the wheel
for o in out: o.hide_render=True
a=set(D.objects)
def pose(arm):
    sit(arm)
    for s_ in 'LR': turn(arm,'arm'+s_,'X',-34); turn(arm,'fore'+s_,'X',-22)
e=hero((0,0,0),0,1.7,anim='idle',frame=10,pose=pose); obs=[o for o in D.objects if o not in a and not o.name.startswith('Icosphere')]; print([(o.name,[m and m.name for m in o.data.materials],len(o.data.polygons)) for o in obs if o.type=='MESH'])
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); parts={}
GRP={'skin':'skin','lid':'skin','nail':'skin','hair':'hair','suede':'vest','cotton':'shirt'}
for o in obs:
    if o.type!='MESH': continue
    e=o.evaluated_get(dg); m=D.meshes.new_from_object(e,depsgraph=dg); m.transform(e.matrix_world); ca=m.color_attributes[0]; nl=len(m.loops); C_=np.empty(len(ca.data)*4,'f'); ca.data.foreach_get('color',C_); C_=C_.reshape(-1,4)[:,:3]; li=np.empty(nl,'i'); m.loops.foreach_get('vertex_index',li); C_=C_ if ca.domain=='CORNER' else C_[li]
    co=np.empty(len(m.vertices)*3,'f'); m.vertices.foreach_get('co',co); co=co.reshape(-1,3); mi=np.empty(len(m.polygons),'i'); m.polygons.foreach_get('material_index',mi)
    for k,mt in enumerate(o.data.materials):
        im=[n.image for n in mt.node_tree.nodes if n.type=='TEX_IMAGE' and n.image and n.image.colorspace_settings.name=='sRGB']; avg=np.ones(3)
        if im: px=np.empty(im[0].size[0]*im[0].size[1]*4,'f'); im[0].pixels.foreach_get(px); avg=(px.reshape(-1,4)[::37,:3]**2.2).mean(0)
        nm=mt.name.split('.')[0]; g=GRP.get(nm,'rest')
        for pi in np.nonzero(mi==k)[0]:
            p=m.polygons[pi]; vs=list(p.vertices); q=parts.setdefault(nm,([],[],[],g)); b=len(q[0]); q[0].extend(co[vs].tolist()); q[1].append(tuple(range(b,b+len(vs)))); q[2].extend((C_[list(p.loop_indices)]*avg).tolist())
BUD={'skin':3000,'cotton':900,'suede':700,'denim':500,'hair':900,'leather':250,'boot':250,'eye':200,'lid':200}
DR=[]
for nm,(V,Fc,Cc,g) in parts.items():
    if nm in('nail','thread','brass','tape','steel','sole','lash'): continue
    me=D.meshes.new(nm); me.from_pydata(V,[],Fc); Cc=np.array(Cc); mean=Cc.mean(0); print(nm,len(Fc),'mean',mean.round(3))
    if g!='rest': Cc=np.clip(Cc/np.maximum(mean,.01),0,1.6)/1.6
    at=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); at.data.foreach_set('color',np.c_[Cc,np.ones(len(Cc))].astype('f').ravel()); o=link(D.objects.new(nm,me)); sel(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=.0012); bpy.ops.object.mode_set(mode='OBJECT')
    n=sum(len(p.vertices)-2 for p in me.polygons); d=o.modifiers.new('d','DECIMATE'); d.ratio=min(1,BUD.get(nm,300)/n); bpy.ops.object.modifier_apply(modifier='d'); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); mt=D.materials.get('y|'+g) or pbr('y|'+g,'#ffffff',.6); me.materials.append(mt); DR.append(o)
for o in obs: o.hide_render=True
sel(*DR); bpy.ops.object.join(); d=DR[0]; d.name='driver'; v=np.array([p.co for p in d.data.vertices]); print('driver',v.min(0),v.max(0),len(d.data.polygons),[m.name for m in d.data.materials]); d.data.color_attributes.active_color_index=0; d.data.color_attributes.render_color_index=0
sel(d); bpy.ops.export_scene.gltf(filepath='/home/claude/mefo/game/out/life/driver.glb',use_selection=True,export_yup=True,export_image_format='NONE',export_vertex_color='ACTIVE',export_all_vertex_colors=False)
for m in d.data.materials: n=N('',m) if 0 else None; nt=m.node_tree; a_=nt.nodes.new('ShaderNodeVertexColor'); a_.layer_name='Col'; nt.links.new(a_.outputs[0],[k for k in nt.nodes if k.type=='BSDF_PRINCIPLED'][0].inputs['Base Color'])
# a look at it
for o in D.objects: o.hide_render=o not in out+[d]; o.hide_viewport=False
d.rotation_euler=(0,0,math.pi/2); d.location=(-.40,0,.40); d.scale=(.82,)*3
sc=bpy.context.scene; w=D.worlds.new('w2'); sc.world=w; n=N('',w); n.surf(n.a('Background',{0:(.6,.7,.9,1),1:.9}).outputs[0]); light('SUN',(3,3,6),3.2,'#fff0d8',.05,target=(0,0,0)); 
bpy.ops.mesh.primitive_plane_add(size=30); 
sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.render.resolution_x=760; sc.render.resolution_y=480; sc.render.resolution_percentage=100
for i,(p,t) in enumerate((((4.2,-3.6,2.4),(0,0,.8)),((-4.4,-2.6,2.8),(0,0,.8)))): cam(p,t,38); sc.render.filepath=f'/home/claude/mefo/game/tmp/bug{i}.png'; bpy.ops.render.render(write_still=True)
