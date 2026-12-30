"""put the island together in Blender, bake its light, write the game files"""
import sys, json, base64, time; sys.path[:0]=['/home/claude/mefo/concept','/home/claude/mefo/game/src']
from cy import *; import bmesh; from land import *; from fort import castle, Fort
G='/home/claude/mefo/game/'; FAST='-f' in sys.argv; T0=time.time(); log=lambda *a:print(f'[{time.time()-T0:.0f}s]',*a,flush=True)
SUNB=Vector((-.52,-.69,.50)).normalized(); r=random.Random(11); reset(); sc=bpy.context.scene
X,Y,Z=grid(); STEP=SIZE/(RES-1)
def h(x,y): return float(ground(np.array([x*1.]),np.array([y*1.]))[0])
def slope(x,y): return math.hypot(h(x+.5,y)-h(x-.5,y),h(x,y+.5)-h(x,y-.5))
json.dump(dict(size=SIZE,cx=CX,cy=CY,res=RES,lo=-10,hi=30,data=base64.b64encode(np.round((np.clip(Z,-10,30)+10)/40*65535).astype('<u2').tobytes()).decode()),open(G+'out/height.json','w'))
def pymesh(n,V,F,mat=None,uv=None,smooth=None):
    m=D.meshes.new(n); m.from_pydata(V,[],F)
    if uv is not None: l=m.uv_layers.new(name='UVMap'); li=np.empty(len(m.loops),'i'); m.loops.foreach_get('vertex_index',li); l.data.foreach_set('uv',np.asarray(uv,'f')[li].ravel())
    if smooth is not None: m.polygons.foreach_set('use_smooth',smooth)
    o=link(D.objects.new(n,m)); 
    if mat: m.materials.append(mat)
    return o
def sel(*o): bpy.ops.object.select_all(action='DESELECT'); [k.select_set(True) for k in o]; bpy.context.view_layer.objects.active=o[0]
gm=pbr('white','#b0b0b0',.9)
# ---- land ----
i=np.arange(RES*RES).reshape(RES,RES); f=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4); v=np.stack([X,Y,Z],-1).reshape(-1,3); keep=(v[f][:,:,2].max(1)>-6.9); 
land=pymesh('land',v.tolist(),f[keep].tolist(),gm,smooth=[True]*int(keep.sum())); bm=bmesh.new(); bm.from_mesh(land.data); bmesh.ops.delete(bm,geom=[q for q in bm.verts if not q.link_faces],context='VERTS'); bm.to_mesh(land.data); bm.free()
sel(land); d=land.modifiers.new('d','DECIMATE'); d.ratio=.42; bpy.ops.object.modifier_apply(modifier='d'); log('land tris',sum(len(p.vertices)-2 for p in land.data.polygons))
co=np.empty(len(land.data.vertices)*3,'f'); land.data.vertices.foreach_get('co',co); co=co.reshape(-1,3); gap=np.abs(co[:,2]-ground(co[:,0],co[:,1])); log('land error max',gap.max())
l=land.data.uv_layers.new(name='UVMap'); li=np.empty(len(land.data.loops),'i'); land.data.loops.foreach_get('vertex_index',li); l.data.foreach_set('uv',(np.c_[(co[:,0]-CX)/SIZE+.5,(co[:,1]-CY)/SIZE+.5])[li].astype('f').ravel())
# ---- castle ----
s,sign=castle(); mats={k:pbr('m_'+k,c,.8) for k,c in dict(stone='#c9bba2',trim='#a8977e',roof='#4a2c96',wood='#6b4527',gold='#f0b43a',glow='#ffc070',dark='#120d0a',flag='#5b2cc4',banner='#5b2cc4',iron='#2a2a2e',cloth='#7a3bd0',hedge='#3c6626').items()}
root=(CASTLE[0],CASTLE[1],CASTLE[2]); fort=[]
for n,(V,F,U,S) in s.G.items():
    o=pymesh('fort_'+n,[(a+root[0],b+root[1],c+root[2]) for a,b,c in V],F,mats[n],U,S); m=o.data; bm=bmesh.new(); bm.from_mesh(m); 
    if any(S): bmesh.ops.remove_doubles(bm,verts=[q for q in bm.verts if any(k.smooth for k in q.link_faces)],dist=.0008); 
    bm.to_mesh(m); bm.free(); fort.append(o)
torches=[(a+root[0],b+root[1],c+root[2]) for a,b,c in s.torch]; log('castle tris',sum(len(p.vertices)-2 for o in fort for p in o.data.polygons))
# ---- bridge ----
BZ=14-3.72; e=put('medieval_fantasy_bridge_with_two_watchtowers',60,(0,34,BZ),math.pi/2); bo=[D.objects[n] for n in e['obs'] if D.objects[n].type=='MESH' and not D.objects[n].hide_render]; kinds={}
for o in bo:
    im=[k.image for k in o.data.materials[0].node_tree.nodes if k.type=='TEX_IMAGE'][0]; k='_'.join(o.data.materials[0].name.split('_')[1:-3] or [o.data.materials[0].name]); k=o.data.materials[0].name.rsplit('_m_',1)[0]
    kinds.setdefault(k,im); mat=D.materials.get('br_'+k)
    if not mat: n=N('br_'+k); n.surf(n.a('BsdfPrincipled',{'Base Color':n.a('TexImage',image=im).outputs[0],'Roughness':.9}).outputs[0]); mat=n.m; im.name='br_'+k
    w=o.matrix_world.copy(); o.parent=None; o.data.transform(w); o.matrix_world=Matrix(); o.data.materials.clear(); o.data.materials.append(mat)
from stones import *
isb=[];sv=[];sq=[];sk=[];kn=list(kinds);tv=[];tf=[];nv=0
for o in bo:
    m=o.data; co=np.empty(len(m.vertices)*3,'f'); m.vertices.foreach_get('co',co); m.calc_loop_triangles(); ft=np.empty(len(m.loop_triangles)*3,'i'); m.loop_triangles.foreach_get('vertices',ft); B_,K_=blocks(co.reshape(-1,3).astype(float),ft.reshape(-1,3)); ki=kn.index(m.materials[0].name[3:])
    for c in B_: sv.append(c); sq.append(QF+nv); sk+= [ki]*6; isb+=[1]*6; nv+=8
    for v_,t in K_: sv.append(v_); sq.append(np.c_[t,t[:,2]]+nv); sk+=[ki]*len(t); isb+=[0]*len(t); nv+=len(v_)
isb=np.array(isb); sv=np.concatenate(sv); sq=np.concatenate(sq); sk=np.array(sk); tri=np.concatenate([sq[:,[0,1,2]],sq[:,[0,2,3]]]); lv=np.array([v.co for v in land.data.vertices]); land.data.calc_loop_triangles(); lt=np.array([t.vertices[:] for t in land.data.loop_triangles]); op=openness(sv,sq,np.r_[sv,lv],np.r_[tri,lt+len(sv)]); op=np.maximum(op,openness(sv,sq[:,::-1],np.r_[sv,lv],np.r_[tri,lt+len(sv)],24,2)*(1-isb)); keepf=op>.045; sq=sq[keepf]; sk=sk[keepf]; used,ix=np.unique(sq,return_inverse=True); sv=sv[used]; sq=ix.reshape(-1,4)
bridge=pymesh('bridge',sv.tolist(),[tuple(dict.fromkeys(q)) for q in sq.tolist()]); [bridge.data.materials.append(D.materials['br_'+k]) for k in kn]; bridge.data.polygons.foreach_set('material_index',sk.tolist()); [D.objects.remove(o) for o in bo]; log('bridge quads',len(sq),'verts',len(sv),'kinds',kn)
co=np.empty(len(bridge.data.vertices)*3,'f'); bridge.data.vertices.foreach_get('co',co); co=co.reshape(-1,3); low=co[(co[:,2]<BZ+.9)&(co[:,1]>13)&(co[:,1]<55)]; ys=np.sort(low[:,1]); cut=np.where(np.diff(ys)>1.2)[0]; seg=np.split(ys,cut+1); PF=Fort(); piers=[]
for g in seg:
    if len(g)<8: continue
    p=low[(low[:,1]>=g[0])&(low[:,1]<=g[-1])]; x0,x1=p[:,0].min(),p[:,0].max(); piers.append((g[0],g[-1],x0,x1)); w=x1-x0+.5; dd=g[-1]-g[0]+.5; my=(g[0]+g[-1])/2; PF.box('stone',(x0+x1)/2,my,-9,w,dd,BZ+9.25); PF.box('trim',(x0+x1)/2,my,BZ-.15,w+.5,dd+.5,.4); PF.box('trim',(x0+x1)/2,my,-9,w+1.2,dd+1.2,9.9); PF.box('trim',(x0+x1)/2,my,BZ,w-1.0,dd-.95,2.9,solid=False,skip=('b',))
[im.save_render if 0 else None for im in ()]
for k,im in kinds.items():
    p_=np.empty(im.size[0]*im.size[1]*4,'f'); im.pixels.foreach_get(p_); from PIL import Image as I_; I_.fromarray((p_.reshape(im.size[1],im.size[0],4)[::-1,:,:3]*255).astype('u1')).save(G+'tex/br_'+k+'.jpg',quality=88)
log('piers',[[round(float(a),1) for a in p] for p in piers])
for y in(6.85,61.15): PF.box('trim',0,y,13.2,4.7,5.2,.80,skip=('b',))
for y in(4.1,63.9): PF.box('trim',0,y+(-.9 if y<34 else .9),13.2,3.0,1.6,.79,skip=('b',))
for y0,y1,fr,bk in((4.55,9.35,1.12,1.32),(58.65,63.45,1.32,1.12)): # a dark lining behind the tower stones, so no light leaks between them
    for sx in(-1,1):
        PF.box('trim',sx*2.56,(y0+y1)/2,10,.2,y1-y0,12.4,solid=False)
        for y,hw in((y0,fr),(y1,bk)): PF.box('trim',sx*(hw+2.5)/2,y,10,2.5-hw,.2,12.4,solid=False)
    for y in(y0,y1): PF.box('trim',0,y,17.7,2.8,.2,4.7,solid=False); [PF.box('trim',sx*c,y+(-.06 if y==y0 else .06),za,w_,.5,zb,solid=False) for sx in(-1,1) for c,w_,za,zb in((2.79,.5,10,5.6),(2.67,.46,15.6,6.6))]
pf=[pymesh('pier_'+n,V,F,mats[n],U,S) for n,(V,F,U,S) in PF.G.items()]
# ---- old towers on the south island ----
t=put('pack_of_old_towers_in_ruins',40,(0,0,0)); ob=[D.objects[n] for n in t['obs'] if D.objects[n].type=='MESH']
for o in ob: w=o.matrix_world.copy(); o.parent=None; o.data.transform(w); o.matrix_world=Matrix()
sel(*ob); 
if len(ob)>1: bpy.ops.object.join()
ruin=ob[0]; bpy.ops.mesh.separate(type='LOOSE'); parts=[o for o in bpy.context.selected_objects]; grp=[[],[],[]]
for o in parts: c=np.array([v.co.y for v in o.data.vertices]).mean(); grp[0 if c<-7 else 1 if c<7 else 2].append(o)
ruins=[]
for g,(x,y,a) in zip(grp,((33,-22,.6),(-36,-30,2.2),(24,-52,-.5))):
    sel(*g); 
    if len(g)>1: bpy.ops.object.join()
    o=g[0]; c=np.array([v.co for v in o.data.vertices]); o.data.transform(Matrix.Translation((x,y,h(x,y)-.35))@Matrix.Rotation(a,4,'Z')@Matrix.Translation((-(c[:,0].min()+c[:,0].max())/2,-(c[:,1].min()+c[:,1].max())/2,-c[:,2].min()))); o.name='ruin'; ruins.append(o)
sel(*ruins); bpy.ops.object.join(); ruin=ruins[0]; n0=len(ruin.data.polygons); d=ruin.modifiers.new('d','DECIMATE'); d.ratio=min(1,30000/n0); bpy.ops.object.modifier_apply(modifier='d'); log('ruins',n0,'to',len(ruin.data.polygons))
RU=[(33,-22),(-36,-30),(24,-52)]
# ---- rocks ----
RK=[]; rocks=[]
def putrock(x,y,k,dz=.1,sq=(1,1,.75)): o=rock(len(rocks)+3,k,(x,y,h(x,y)+dz*k),gm,sq); sel(o); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); d=o.modifiers.new('d','DECIMATE'); d.ratio=.09; bpy.ops.object.modifier_apply(modifier='d'); rocks.append(o); RK.append((x,y,k))
for x,y,k in((14,-73,1.5),(16.5,-71.5,.9),(-12,-74,1.8),(1.5,-67,.5),(-20,-58,1.4),(9,-44,1.1),(-18,-36,1.5),(4,-26,1.),(-22,-12,1.7),(14,-8,1.2),(-7,3,1.),(8.5,4,.8),(9,70,1.2),(-9.5,69,1.4),(-19.2,72.5,1.0),(-14.4,73.6,1.2),(-17,74.2,.8),(21.6,77,1.1),(17.6,78,.9),(-24,74,1.7),(29,80,1.5),(34,112,1.8),(-33,120,1.6),(-7,80.5,.6),(7.4,79.5,.7)): putrock(x,y,k)
for x,y,k in((40,40,5),(-44,30,6),(50,-80,4),(-54,-74,5),(-62,96,6),(63,118,5.5),(-30,42,3),(27,27,2.6)): putrock(x,y,k,-.05,(1,1,1.9)); rocks[-1].data.transform(Matrix.Translation((0,0,-1.5-min(v.co.z for v in rocks[-1].data.vertices)-2.5)))
sel(*rocks); bpy.ops.object.join(); rk=rocks[0]; rk.name='rocks'; rk.data.materials.clear(); rk.data.materials.append(gm); rk.data.polygons.foreach_set('material_index',[0]*len(rk.data.polygons)); log('rocks tris',len(rk.data.polygons))
# ---- plants ----
def free(x,y,m,path=2.6):
    if abs(x-float(path_x(np.array(y*1.))))<path or any(math.hypot(x-a,y-b)<5.5+m for a,b in RU) or any(math.hypot(x-a,y-b)<k*1.1+m for a,b,k in RK): return False
    if max(abs(x),abs(y-CASTLE[1]))<21.5+m or (abs(x)<6+m and -1<y<72): return False
    if y<-2 and abs(x-(8-(y+70)*.046))<9.5-.05*(y+70) and m>.5: return False # keep the castle in view from the beach
    if any(f[1]-3<y<f[1]+f[3]+2 and abs(x-float(stream_x(f,np.array(y*1.))))<f[2]*.6+1.2+m for f in FALLS): return False
    return slope(x,y)<.62
TR=dict(tree=[],pine=[],palm=[]); 
def want(n,num,box,zlo,zhi,gapd,m,path=3.2):
    k=0;t=0
    while k<num and t<9000:
        t+=1; x,y=r.uniform(*box[:2]),r.uniform(*box[2:]); z=h(x,y)
        if not zlo<z<zhi or not free(x,y,m,path) or any(math.hypot(x-a[0],y-a[1])<gapd for l_ in TR.values() for a in l_): continue
        TR[n].append((round(x,2),round(y,2),round(z,2),round(r.random()*6.28,2),round(r.uniform(.85,1.25),2))); k+=1
want('palm',22,(-50,50,-80,-56),.9,2.9,3.5,.6); want('tree',62,(-56,56,-60,8),3.2,20,4.2,1.); want('pine',46,(-50,50,66,150),12,20,2.6,.8); want('tree',20,(-46,46,70,150),12,20,4.,1.)
log({k:len(v) for k,v in TR.items()})
P=dict(tree=(tree(1),2.1),pine=(pine(1),2.2),palm=(palm(1),2.0))
for n,(o,k) in P.items():
    for x,y,z,a,q in TR[n]: c=link(D.objects.new('pl',o.data)); c.location=(x,y,z-.1); c.rotation_euler=(0,0,a); c.scale=(k*q,)*3
    o.hide_render=True; o.hide_viewport=True
# ---- solid copy to walk on ----
C=Fort()
for V,F in((s.S[0],s.S[1]),): C.solid([(a+root[0],b+root[1],c+root[2]) for a,b,c in V],F)
C.solid(PF.S[0],PF.S[1])
dg=bpy.context.evaluated_depsgraph_get(); bridge_bvh=__import__('mathutils').bvhtree.BVHTree.FromObject(bridge,dg)
deck=[]
for y in np.arange(9.0,59.01,.5):
    zs=[bridge_bvh.ray_cast(Vector((x,y,BZ+9.2 if 11<y<57 else BZ+6.4)),Vector((0,0,-1)))[0] for x in(-.6,-.2,.2,.6)]; zs=[k.z for k in zs if k and k.z>12.5]; deck.append((y,max(zs) if zs else None))
ys=[a for a,b in deck if b]; zs=[b for a,b in deck if b]; yy=np.arange(8.4,59.7,.5); zz=np.interp(yy,ys,zs); zz=np.convolve(np.pad(zz,2,'edge'),np.ones(5)/5,'valid'); zz[(yy<9.2)|(yy>58.8)]=14.; log('deck',round(zz.min(),2),round(zz.max(),2))
for a in range(len(yy)-1):
    y0,y1,z0,z1=yy[a],yy[a+1],zz[a],zz[a+1]; W=1.22; C.solid([(-W,y0,z0),(W,y0,z0),(W,y1,z1),(-W,y1,z1)],[(0,1,2,3)])
    if 10.4<y0<57.6:
        for sx in(-1,1): C.solid([(sx*W,y0,z0-1),(sx*W,y1,z1-1),(sx*W,y1,z1+.85),(sx*W,y0,z0+.85),(sx*1.75,y0,z0+.85),(sx*1.75,y1,z1+.85),(sx*1.75,y0,z0-1),(sx*1.75,y1,z1-1)],[(0,1,2,3),(3,2,5,4),(4,5,7,6)])
for y0,y1,o1 in((4.2,9.7,-1),(58.3,63.8,1)): # bridge towers: side walls, door jambs, roof
    for sx in(-1,1): C.solid([(sx*2.35,y0,12),(sx*2.35,y1,12),(sx*2.35,y1,27),(sx*2.35,y0,27),(sx*3.1,y0,12),(sx*3.1,y1,12),(sx*3.1,y1,27),(sx*3.1,y0,27)],[(0,1,2,3),(4,5,6,7),(0,3,7,4),(1,2,6,5)]); 
    for y in(y0,y1):
        hw=.88 if (y==y0)==(o1<0) else 1.22
        for sx in(-1,1): C.solid([(sx*hw,y,12),(sx*3.1,y,12),(sx*3.1,y,27),(sx*hw,y,27)],[(0,1,2,3)])
        C.solid([(-1.3,y,17.2),(1.3,y,17.2),(1.3,y,27),(-1.3,y,27)],[(0,1,2,3)])
for o,sk in((ruin,1),(rk,1)): 
    m=o.data; C.solid([tuple(k.co) for k in m.vertices],[tuple(p.vertices) for p in m.polygons])
for n,rr in(('tree',.30),('pine',.26),('palm',.24)):
    for x,y,z,a,k in TR[n]: C.solid([(x+math.cos(i/6*6.283)*rr*k,y+math.sin(i/6*6.283)*rr*k,z+d) for d in(-.5,3.2) for i in range(6)],[(i,(i+1)%6,6+(i+1)%6,6+i) for i in range(6)])
solid=pymesh('solid',*C.S,gm); log('solid tris',sum(len(p.vertices)-2 for p in solid.data.polygons)); solid.hide_render=True
# ---- light ----
w=D.worlds.new('w'); sc.world=w; w.light_settings.distance=14; su=light('SUN',(0,0,0),3,'#ffffff',.9); su.rotation_euler=SUNB.to_track_quat('Z','Y').to_euler()
bk=sc.render.bake; bk.use_clear=True; bk.margin=6; sc.cycles.use_denoising=False; sc.cycles.use_adaptive_sampling=False
def bake_img(obs,uv,size,kind,spp):
    im=D.images.new('b_'+kind+obs[0].name,size,size,float_buffer=True,is_data=True)
    for o in obs:
        for m in o.data.materials:
            nt=m.node_tree; nd=nt.nodes.get('BK') or nt.nodes.new('ShaderNodeTexImage'); nd.name='BK'; nd.image=im; nt.nodes.active=nd; nd.select=True
        o.data.uv_layers.active=o.data.uv_layers[uv]
    sel(*obs); sc.cycles.samples=spp; bpy.ops.object.bake(type=kind,target='IMAGE_TEXTURES',save_mode='INTERNAL'); a=np.empty(size*size*4,'f'); im.pixels.foreach_get(a); return a.reshape(size,size,4)
def bake_vc(o,kind,spp,name):
    m=o.data; c=m.color_attributes.get(name) or m.color_attributes.new(name,'FLOAT_COLOR','POINT'); m.color_attributes.active_color=c; sel(o); sc.cycles.samples=spp; bpy.ops.object.bake(type=kind,target='VERTEX_COLORS'); a=np.empty(len(m.vertices)*4,'f'); c.data.foreach_get('color',a); return a.reshape(-1,4)
from PIL import Image, ImageFilter
def save_lm(path,sh,ao,size=None):
    a=np.stack([np.clip(sh[...,0],0,1),np.clip(ao[...,0],0,1),np.zeros(sh.shape[:2])],-1)[::-1]; im=Image.fromarray((a*255).astype('u1')).filter(ImageFilter.GaussianBlur(.7)); im.save(path,quality=90,subsampling=0)
# castle light map: own unwrap, packed over all its parts
for o in fort+pf: o.data.uv_layers.new(name='LM')
al=fort+pf; sel(*al); [setattr(o.data.uv_layers,'active',o.data.uv_layers['LM']) for o in al]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=.0012,area_weight=0,correct_aspect=False,scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT'); log('unwrapped')
q_=4 if FAST else 1
S1=2048//(2 if FAST else 1); sh=bake_img(al,'LM',S1,'SHADOW',8//(q_)); log('castle sun',sh[...,0].min(),sh[...,0].mean(),sh[...,0].max()); ao=bake_img(al,'LM',S1,'AO',24//(q_)); save_lm(G+'out/fort_lm.jpg',sh,ao); log('castle light')
S2=2048//(2 if FAST else 1); sh=bake_img([land],'UVMap',S2,'SHADOW',8//(q_)); ao=bake_img([land],'UVMap',S2,'AO',24//(q_)); save_lm(G+'out/land_lm.jpg',sh,ao); log('land light')
for o in(bridge,ruin,rk):
    a=bake_vc(o,'SHADOW',24//q_,'b1')[:,0]; b=bake_vc(o,'AO',64//q_,'b2')[:,0]; m=o.data; c=m.color_attributes.new('Col','BYTE_COLOR','POINT'); c.data.foreach_set('color_srgb',np.c_[a,b,a*0,a*0+1].clip(0,1).astype('f').ravel()); m.color_attributes.remove(m.color_attributes['b1']); m.color_attributes.remove(m.color_attributes['b2']); m.color_attributes.active_color=m.color_attributes['Col']; m.color_attributes.render_color_index=0
log('stone light')
json.dump(dict(trees=TR,torches=[[round(k,2) for k in t] for t in torches],ruins=[[x,y,round(h(x,y),2)] for x,y in RU],rocks=[[x,y,k] for x,y,k in RK],castle=CASTLE,falls=FALLS,deck=[[round(float(a),2),round(float(b),2)] for a,b in zip(yy,zz)]),open(G+'out/place.json','w'))
def exp(obs,name,**k): sel(*obs); solid.hide_viewport=False; bpy.ops.export_scene.gltf(filepath=G+f'out/{name}.glb',use_selection=True,export_yup=True,export_apply=False,export_animations=False,export_image_format='JPEG' if name in('bridge','ruin') else 'NONE',export_jpeg_quality=85,**k)
exp([land],'land'); exp(al,'fort'); exp([bridge],'bridge',export_vertex_color='ACTIVE',export_normals=False,export_texcoords=False); exp([ruin],'ruin',export_vertex_color='ACTIVE'); exp([rk],'rocks',export_vertex_color='ACTIVE'); exp([solid],'solid',export_normals=False,export_texcoords=False)
bpy.ops.wm.save_as_mainfile(filepath=G+'tmp/island.blend'); log('done')
