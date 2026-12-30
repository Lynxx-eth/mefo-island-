"""throne room and King's Hall: slim them, bake the light, make solid copies"""
import sys, json, time; sys.path[:0]=['/home/claude/mefo/concept','/home/claude/mefo/game/src']
from cy import *; from fort import Fort; import bmesh
from PIL import Image, ImageFilter
G='/home/claude/mefo/game/'; FAST='-f' in sys.argv; T0=time.time(); log=lambda *a:print(f'[{time.time()-T0:.0f}s]',*a,flush=True)
def sel(*o): bpy.ops.object.select_all(action='DESELECT'); [k.select_set(True) for k in o]; bpy.context.view_layer.objects.active=o[0]
def flatten(e):
    out=[]
    for n in e['obs']:
        o=D.objects[n]
        if o.type!='MESH' or o.hide_render: continue
        w=o.matrix_world.copy(); o.parent=None; o.data.transform(w); o.matrix_world=Matrix(); out.append(o)
    return out
def pymesh(n,V,F,mat,uv=None,smooth=None):
    m=D.meshes.new(n); m.from_pydata(V,[],F); 
    if uv: l=m.uv_layers.new(name='UVMap'); li=np.empty(len(m.loops),'i'); m.loops.foreach_get('vertex_index',li); l.data.foreach_set('uv',np.asarray(uv,'f')[li].ravel())
    m.materials.append(mat); o=link(D.objects.new(n,m)); return o
def solidglb(C,name): o=pymesh('solid',*C.S,pbr('sol','#888888')); sel(o); bpy.ops.export_scene.gltf(filepath=G+f'out/{name}.glb',use_selection=True,export_yup=True,export_normals=False,export_texcoords=False); log(name,'tris',sum(len(p.vertices)-2 for p in o.data.polygons)); o.hide_render=True
def tm(n,f,sc=.35):
    a=N(n); a.surf(a.a('BsdfPrincipled',{'Base Color':a.a('TexImage',image=D.images.load(G+'tex/'+f if f!='stone.jpg' else R+'web/stone.jpg',check_existing=True)).outputs[0],'Roughness':.9}).outputs[0]); return a.m
if 'throne' in sys.argv:
    reset(); s=bpy.context.scene; s.cycles.use_denoising=False; e=put('throne_room',30,(0,0,0),0,drop=('Effigy_02',)); obs=flatten(e)
    for o in obs: print(o.name,len(o.data.polygons),[m.name for m in o.data.materials],[u.name for u in o.data.uv_layers])
    st=tm('stone_in','stone.jpg'); wd=tm('wood_in','wood.jpg'); gd=pbr('goldin','#f0b43a',.3); F=Fort()
    # front wall with a double door; the model is open at the front
    y=-14.9; dw,dh=2.6,3.7; B=.42
    H=lambda x:16.3-0*x
    for x0,x1,z0,z1 in((-5.5,-dw/2,0,16.4),(dw/2,5.5,0,16.4),(-dw/2,dw/2,B+dh,16.4)): F.quad('stone_in',[(x1,y,z0),(x0,y,z0),(x0,y,z1),(x1,y,z1)],[(x1*.36,z0*.36),(x0*.36,z0*.36),(x0*.36,z1*.36),(x1*.36,z1*.36)])
    for sg in(-1,1): F.box('wood_in',sg*dw/4,y-.05,B,dw/2-.03,.14,dh,solid=False); F.box('stone_in',sg*(dw/2+.2),y+.1,B,.4,.4,dh+.4,solid=False); F.box('goldin',sg*.16,y+.05,B+1.3,.06,.08,.45,solid=False)
    F.box('stone_in',0,y+.1,B+dh,dw+.8,.42,.4,solid=False)
    dg=bpy.context.evaluated_depsgraph_get()
    def dz(x,y,z): h=s.ray_cast(dg,Vector((x,y,z)),Vector((0,0,-1))); return h[1].z if h[0] else None
    print('floor',[(yy,[round(dz(x,yy,1.9) or -9,2) for x in(-4.5,-3,-1.5,0,1.5,3,4.5)]) for yy in range(-14,15,1)])
    M=[(-.42,-.4),(-.42,.1),(-.36,.32),(-.24,.4),(-.1,.32),(0,.2),(.1,.32),(.24,.4),(.36,.32),(.42,.1),(.42,-.4),(.16,-.4),(.16,-.06),(0,-.2),(-.16,-.06),(-.16,-.4)]; n=len(M)
    for px in(-2.93,2.93): V=[(px+u*1.15,9.6-.1,2.65+v*1.15) for u,v in M]+[(px+u*1.15,9.6+.1,2.65+v*1.15) for u,v in M]; F.add('goldin',V,[(0,1,2,14),(2,3,4,14),(4,5,13,14),(5,6,12,13),(6,7,8,12),(8,9,12),(9,10,11,12),(0,14,15)]+[(j,i,n+i,n+j) for i,j in[(i,(i+1)%n) for i in range(n)]],[(0,0)]*(2*n))
    own=[pymesh('own_'+k,V,Fc,D.materials[k],U) for k,(V,Fc,U,S) in F.G.items()]; allo=obs+own
    flat('#2a2433',.55)
    for x,yy,z,p in((-4.6,-8,3.2,70),(4.6,-8,3.2,70),(-4.6,-2,3.2,90),(4.6,-2,3.2,90),(-4.6,4.4,3.7,110),(4.6,4.4,3.7,110),(0,-6,8.4,260),(0,-11.5,7,120)): light('POINT',(x*.92,yy,z),p*1.9,'#ffb873',.3)
    light('AREA',(-1.5,3.4,6.5),330,'#ffe6cc',2.5,target=(0,7.6,3)); light('AREA',(0,9,10),260,'#ffd0a0',5,target=(0,4,0))
    for i in range(4):
        for sx in(-1,1): light('SPOT',(sx*5.0,-10.6+i*3.4,8.6),1500,'#ffd2b0',.5,target=(-sx*1.2,-9+i*3.4,0),spot_size=.75,spot_blend=.8)
    keepglow=[]
    for m in D.materials:
        em=[k for k in (m.node_tree.nodes if m.node_tree else []) if k.type=='BSDF_PRINCIPLED' and (k.inputs['Emission Color'].is_linked or k.inputs['Emission Strength'].default_value>0 and max(k.inputs['Emission Color'].default_value[:3])>0)]
        if em: keepglow.append(m.name); em[0].inputs['Emission Strength'].default_value=min(em[0].inputs['Emission Strength'].default_value,1.5)
    print('glowing',keepglow)
    for o in allo:
        while len(o.data.uv_layers)>1: o.data.uv_layers.remove(o.data.uv_layers[-1])
        if not o.data.uv_layers: o.data.uv_layers.new(name='UVMap')
        o.data.uv_layers[0].name='UVMap'; o.data.uv_layers.new(name='LM')
        for i in range(len(o.data.materials)): o.data.materials[i]=o.data.materials[i].copy() if o.data.materials[i].users>1 and 0 else o.data.materials[i]
    sel(*allo); [setattr(o.data.uv_layers,'active',o.data.uv_layers['LM']) for o in allo]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=.0008,area_weight=0,correct_aspect=False,scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT'); log('unwrapped')
    S=1024 if FAST else 2048; im=D.images.new('lm',S,S,float_buffer=True,is_data=True)
    for m in {m for o in allo for m in o.data.materials}: nd=m.node_tree.nodes.new('ShaderNodeTexImage'); nd.name='BK'; nd.image=im; m.node_tree.nodes.active=nd
    bk=s.render.bake; bk.use_pass_color=False; bk.use_pass_direct=True; bk.use_pass_indirect=True; bk.margin=5; s.cycles.samples=24 if FAST else 34; s.cycles.max_bounces=5; sel(*allo); bpy.ops.object.bake(type='DIFFUSE',target='IMAGE_TEXTURES',save_mode='INTERNAL'); a=np.empty(S*S*4,'f'); im.pixels.foreach_get(a); a=a.reshape(S,S,4)[::-1,:,:3]; log('light mean',a.mean(),np.percentile(a,[50,90,99]))
    try:
        import cv2; a=cv2.bilateralFilter(np.ascontiguousarray(a),5,.25,1.6)
    except ImportError: print('no cv2')
    b=np.clip(a/4,0,1)**(1/2.2); Image.fromarray((b*255).astype('u1')).save(G+'out/throne_lm.jpg',quality=90,subsampling=0)
    for m in {m for o in allo for m in o.data.materials}: m.node_tree.nodes.remove(m.node_tree.nodes['BK'])
    sel(*allo); bpy.ops.export_scene.gltf(filepath=G+'out/throne.glb',use_selection=True,export_yup=True,export_animations=False,export_image_format='JPEG',export_jpeg_quality=85); log('throne done',sum(len(o.data.polygons) for o in allo))
    # solid: the model itself for floors, steps, tables and pillars, plus plain walls
    C=Fort()
    for o in obs:
        if any(k in o.name for k in('BaseGround','Wall_Beam','Effigy_01','Effigy_03','Throne','Table')): C.solid([tuple(v.co) for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
    for sx in(-1,1): C.solid([(sx*5.05,-15,-1),(sx*5.05,3.2,-1),(sx*5.05,3.2,16),(sx*5.05,-15,16)],[(0,1,2,3)]); C.solid([(sx*5.2,3.0,-1),(sx*5.2,15,-1),(sx*5.2,15,16),(sx*5.2,3.0,16)],[(0,1,2,3)])
    C.solid([(-6,-14.75,-1),(6,-14.75,-1),(6,-14.75,16),(-6,-14.75,16)],[(0,1,2,3)]); ap=[(5.2,8.25),(3.85,8.25),(3.8,11),(3.3,12.6),(2.3,14.1),(0,14.7)]; ap=ap+[(-a,b) for a,b in ap[-2::-1]]; [C.solid([(a[0],a[1],-1),(b[0],b[1],-1),(b[0],b[1],16),(a[0],a[1],16)],[(0,1,2,3)]) for a,b in zip(ap,ap[1:])]; C.solid([(-6,-15,.30),(6,-15,.30),(6,15,.30),(-6,15,.30)],[(0,1,2,3)])
    solidglb(C,'throne_solid')
if 'hall' in sys.argv:
    reset(); s=bpy.context.scene; e=put('the_king_s_hall',24); obs=flatten(e); sel(*obs); bpy.ops.object.join(); o=obs[0]; im=[k.image for m in o.data.materials for k in m.node_tree.nodes if k.type=='TEX_IMAGE'][0]
    n=N('scan'); n.surf(n.a('BsdfPrincipled',{'Base Color':n.a('TexImage',image=im).outputs[0],'Roughness':1}).outputs[0]); o.data.materials.clear(); o.data.materials.append(n.m); o.data.polygons.foreach_set('material_index',[0]*len(o.data.polygons))
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=.0004); bpy.ops.object.mode_set(mode='OBJECT'); log('welded',len(o.data.vertices),len(o.data.polygons))
    # drop the outer shell: triangles seen only from outside have huge edges
    d=o.modifiers.new('d','DECIMATE'); d.ratio=.20; bpy.ops.object.modifier_apply(modifier='d'); log('hall tris',len(o.data.polygons))
    fz=.41; dg=bpy.context.evaluated_depsgraph_get(); C=Fort()
    # a clean floor under the scan: photograph it from above, then fill the holes from the repeating tiles next to them
    if o.data.materials:
        t=n.t; em=n.a('Emission',{0:[k for k in t.nodes if k.type=='TEX_IMAGE'][0].outputs[0]}); n.surf(em.outputs[0]); n.m.cycles.emission_sampling='NONE'; s.cycles.max_bounces=0
    w=D.worlds.new('w'); s.world=w; nn=N('',w); nn.surf(nn.a('Background',{0:(0,0,0,1),1:0}).outputs[0]); s.view_settings.view_transform='Standard'; s.view_settings.look='None'
    log('photo'); cc=cam((0,0,40),(0,0,0),30); cc.rotation_euler=(0,0,0); cc.data.type='ORTHO'; cc.data.ortho_scale=24; cc.data.clip_start=40-(fz+.10); cc.data.clip_end=40-(fz-.12); P=1600; s.cycles.samples=8; s.render.resolution_x=s.render.resolution_y=P; s.render.film_transparent=True; s.render.image_settings.color_mode='RGBA'; s.render.filepath=G+'tmp/floor.png'; bpy.ops.render.render(write_still=True)
    log('photo done'); A=np.asarray(Image.open(G+'tmp/floor.png')).astype(float); ok=A[...,3]>250; rgb=A[...,:3]; g=rgb.mean(-1); g=g-g[ok].mean()
    X0,X1,Y0,Y1=[int(P/2+k*P/24) for k in(-5.4,5.4)]+[int(P/2-k*P/24) for k in(5.8,-8.6)]; best=None; sub=slice(int(P/2-2*P/24),int(P/2+7*P/24)),slice(int(P/2-3.5*P/24),int(P/2+3.5*P/24))
    def err(G_,O_,dy,dx,sb): 
        q=np.roll(G_,(dy,dx),(0,1))[sb]; qo=np.roll(O_,(dy,dx),(0,1))[sb]; m=O_[sb]&qo; return np.abs(G_[sb]-q)[m].mean()
    g4=np.asarray(Image.fromarray(g.astype('f')).resize((P//4,P//4))); o4=ok[::4,::4]; s4=tuple(slice(k.start//4,k.stop//4) for k in sub); c=min((err(g4,o4,dy,dx,s4),dy,dx) for dy in range(-35,36) for dx in range(0,36) if math.hypot(dx,dy)>=11)
    best=min((err(g,ok,dy,dx,sub),dy,dx) for dy in range(c[1]*4-4,c[1]*4+5) for dx in range(c[2]*4-4,c[2]*4+5))
    log('tile step',best); _,dy,dx=best; F1=rgb.copy(); fill=ok.copy()
    for ring in range(1,9):
        for i in range(-ring,ring+1):
            for sy,sx in((i,ring),(i,-ring),(ring,i),(-ring,i)):
                # second lattice direction is the first one turned by 90 degrees
                ty,tx=sy*dy-sx*dx,sy*dx+sx*dy
                if max(abs(ty),abs(tx))>P*.6: continue
                q=np.roll(rgb,(ty,tx),(0,1)); qo=np.roll(ok,(ty,tx),(0,1)); m=qo&~fill; F1[m]=q[m]; fill|=m
    F1[~fill]=rgb[ok].mean(0); from PIL import ImageFilter as IF
    k0=int(P/2-8.2*P/24),int(P/2-10.2*P/24),int(P/2+8.2*P/24),int(P/2+11.2*P/24); Image.fromarray(F1.astype('u1')).crop(k0).resize((1024,1336)).save(G+'tmp/hall_floor.jpg',quality=88)
    pn_=N('floorfill'); pi_=D.images.load(G+'tmp/hall_floor.jpg'); pn_.surf(pn_.a('BsdfPrincipled',{'Base Color':pn_.a('TexImage',image=pi_).outputs[0],'Roughness':1}).outputs[0])
    n.surf(n.a('BsdfPrincipled',{'Base Color':n.a('TexImage',image=im).outputs[0],'Roughness':1}).outputs[0])
    patch=pymesh('patch',[(-8.2,-11.2,fz-.03),(8.2,-11.2,fz-.03),(8.2,10.2,fz-.03),(-8.2,10.2,fz-.03)],[(0,1,2,3)],pn_.m,[(0,0),(1,0),(1,1),(0,1)])
    sel(o,patch); bpy.ops.export_scene.gltf(filepath=G+'out/hall.glb',use_selection=True,export_yup=True,export_animations=False,export_normals=False,export_image_format='JPEG',export_jpeg_quality=86); log('hall done')
    C.solid([(-9,-12,fz),(9,-12,fz),(9,12,fz),(-9,12,fz)],[(0,1,2,3)])
    def B(x0,y0,x1,y1,z1=5.): C.solid([(x0,y0,fz-.2),(x1,y0,fz-.2),(x1,y1,fz-.2),(x0,y1,fz-.2),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)])
    for k in((-9,-12,-6.65,3.4),(-9,3.4,-7.6,12),(-9,4.95,-7.15,12),(-7.2,8.15,7,12),(6.95,5.5,9,12),(7.6,3.9,9,5.6),(6.95,.4,9,3.95),(5.6,-5.25,9,.45),(7.15,-12,9,-5),(-9,-12,9,-9.55)): B(*k)
    for k in((-6.7,-9.2,-5.75,-7.6),(-6.7,-7.2,-5.7,-2.5),(-6.7,-2.3,-5.8,1.7),(-7.2,5.9,-6.1,7.6),(-5.5,7.2,-4.4,8.2),(-3.4,7.2,-1.9,8.2),(-.85,7.05,.6,8.2),(1.4,7.1,3.0,8.2),(4.1,7.5,5.2,8.2),(5.95,6.2,7,7.8),(6.3,1.5,7,2.7),(5.5,-5.1,5.9,-2.7),(-5.6,-9.6,-3.4,-9.2),(-2.8,-9.6,-1.4,-9.1),(-.8,-9.6,1.4,-9.2),(1.9,-9.6,3.3,-8.95),(3.8,-9.6,5.8,-9.1)): B(*k,1.75)
    B(-.68,-1.95,.68,.4,1.28); B(-1.32,-1.65,-.68,-.02,1.5); B(.68,-1.65,1.32,-.02,1.5)
    solidglb(C,'hall_solid')
