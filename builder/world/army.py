# soldiers of the kingdoms: light copies of the MEFO body on the same bones, with armour and arms
from zone import *; from cy import hero,turn
import bmesh
z=Zone('tmp',lambda X,Y:X*0,20,0,0,9,-1,1)
a=set(D.objects)
def grip(arm):
    for s,k in(('L',1),('R',-1)):
        for b,d in(('fing',62),('fingB',70)): turn(arm,b+s,Vector((0,1,0)),k*d)
        turn(arm,'thumb'+s,Vector((0,0,1)),-k*30); turn(arm,'thumb'+s,Vector((0,1,0)),k*20)
def rest(arm):
    for b in arm.pose.bones: b.matrix_basis=Matrix()
    bpy.context.view_layer.update(); grip(arm)
hero((0,0,0),0,1.7,anim=None,pose=rest); arm=[o for o in D.objects if o.type=='ARMATURE'][-1]
bpy.context.view_layer.update(); W=arm.matrix_world.copy(); B={b.name:(W@b.head_local,W@b.tail_local) for b in arm.data.bones}; print({k:tuple(round(q,3) for q in v[0]) for k,v in B.items()}); print('scale',W.to_scale())
KEEP=['hips','spine','chest','neck','head','shoulderL','armL','foreL','handL','shoulderR','armR','foreR','handR','thighL','shinL','footL','thighR','shinR','footR']
def up(n):
    b=arm.data.bones.get(n)
    while b and b.name not in KEEP: b=b.parent
    return KEEP.index(b.name) if b else 0
dg=bpy.context.evaluated_depsgraph_get()
# ---- body ----
TINT=dict(skin=None,hair=None,cotton='#8d8f96',suede='team',denim='#3b3a45',leather='#4a2f1c',boot='#3a2416',sole='#1c1512',eye=None,lid=None)
BUD=dict(skin=1000,cotton=420,suede=460,denim=420,hair=380,leather=110,boot=260,eye=90,lid=70)
def lin(h): return np.array([(int(h[i:i+2],16)/255)**2.2 for i in(1,3,5)])
PART=[] # objects made of plain points: position, colour (a=team), two bones, weight
def newobj(nm,V,Fc,col,team,jw,smooth=True):
    me=D.meshes.new(nm); me.from_pydata(V,[],Fc); me.polygons.foreach_set('use_smooth',[smooth]*len(me.polygons)); n=len(V); at=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); at.data.foreach_set('color',np.c_[np.broadcast_to(col,(n,3)),np.broadcast_to(team,n)].astype('f').ravel()); o=link(D.objects.new(nm,me))
    for i,b in enumerate(KEEP): o.vertex_groups.new(name=b)
    return o
def bodyparts():
    out=[]
    for o in [o for o in D.objects if o not in a and o.type=='MESH' and not o.name.startswith('Icosphere')]:
        e=o.evaluated_get(dg); m=D.meshes.new_from_object(e,depsgraph=dg); m.transform(e.matrix_world); print(o.name,len(m.vertices),[c.name for c in m.color_attributes])
        gi={g.index:up(g.name) for g in o.vertex_groups}; n=len(m.vertices); J=np.zeros((n,len(KEEP)))
        for v in o.data.vertices:
            for g in v.groups: J[v.index,gi[g.group]]+=g.weight
        ca=m.color_attributes[0]; C_=np.empty(len(ca.data)*4,'f'); ca.data.foreach_get('color',C_); C_=C_.reshape(-1,4)[:,:3]; li=np.empty(len(m.loops),'i'); m.loops.foreach_get('vertex_index',li); C_=C_ if ca.domain=='CORNER' else C_[li]; co=np.empty(n*3,'f'); m.vertices.foreach_get('co',co); co=co.reshape(-1,3); mi=np.empty(len(m.polygons),'i'); m.polygons.foreach_get('material_index',mi)
        for k,mt in enumerate(o.data.materials):
            nm=mt.name.split('.')[0]
            if nm not in BUD: continue
            im=[q.image for q in mt.node_tree.nodes if q.type=='TEX_IMAGE' and q.image and q.image.colorspace_settings.name=='sRGB']; avg=np.ones(3)
            if im: px=np.empty(im[0].size[0]*im[0].size[1]*4,'f'); im[0].pixels.foreach_get(px); avg=(px.reshape(-1,4)[::37,:3]**2.2).mean(0)
            V=[];Fc=[];Cc=[];Jv=[]
            uvl=m.uv_layers[0].data if m.uv_layers and nm in('eye',) else None
            for pi in np.nonzero(mi==k)[0]:
                p=m.polygons[pi]; vs=list(p.vertices); b=len(V); V+=co[vs].tolist(); Fc.append(tuple(range(b,b+len(vs)))); cc=C_[list(p.loop_indices)]*avg
                if uvl is not None:
                    w,hh=im[0].size; pxl=px.reshape(hh,w,4); cc=np.array([pxl[int((uvl[q].uv[1]%1)*(hh-1)),int((uvl[q].uv[0]%1)*(w-1)),:3]**2.2 for q in p.loop_indices])
                Cc+=cc.tolist(); Jv+=J[vs].tolist()
            if not V: continue
            Cc=np.array(Cc); t=TINT[nm]; mean=Cc.mean(0); team=0
            if t=='team': Cc=np.clip(Cc/np.maximum(mean.mean(),.004),.45,1.5)*.55; team=1
            elif t: Cc=np.clip(Cc.mean(1,keepdims=True)/max(mean.mean(),.004),.5,1.4)*lin(t)
            ob=newobj(nm,V,Fc,Cc,team,None); Jv=np.array(Jv)
            for j in range(len(KEEP)):
                for i in np.nonzero(Jv[:,j]>.01)[0]: ob.vertex_groups[j].add([int(i)],float(Jv[i,j]),'REPLACE')
            sel(ob); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=.0012); bpy.ops.object.mode_set(mode='OBJECT'); n0=sum(len(p.vertices)-2 for p in ob.data.polygons); d=ob.modifiers.new('d','DECIMATE'); d.ratio=min(1,BUD[nm]/n0); bpy.ops.object.modifier_apply(modifier='d'); print(nm,n0,sum(len(p.vertices)-2 for p in ob.data.polygons),mean.round(3)); out.append(ob)
    return out
BODY=bodyparts()
for o in D.objects:
    if o not in a and o not in BODY: o.hide_render=True
# ---- gear, built in the rest pose; every piece belongs to one bone ----
st=lin('#aeb6c4'); dk=lin('#4a505e'); gd=lin('#e8a92e'); wd=lin('#5a3a20'); lt=lin('#4a2c18'); wh=lin('#e6e2d8'); bk=lin('#15151b')
def piece(V,Fc,col,bone,team=0,smooth=True,name='p'):
    o=newobj(name,V,Fc,col,team,None,smooth); o.vertex_groups[KEEP.index(bone)].add(list(range(len(V))),1,'REPLACE'); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
def frame(o,x,zz): # matrix with given x and z axes
    x=Vector(x).normalized(); zz=Vector(zz); y=zz.cross(x).normalized(); zz=x.cross(y); return Matrix(((x.x,y.x,zz.x,o[0]),(x.y,y.y,zz.y,o[1]),(x.z,y.z,zz.z,o[2]),(0,0,0,1)))
def lathe(prof,k=16,sx=1,sy=1,a0=0,a1=2*math.pi):
    full=abs(a1-a0-2*math.pi)<1e-4; n=k if full else k+1; V=[(math.cos(a0+(a1-a0)*i/k)*r*sx,math.sin(a0+(a1-a0)*i/k)*r*sy,q) for r,q in prof for i in range(n)]; Fc=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(prof)-1) for i in range(k)]; return V,Fc
def xf(M,V): return [tuple(M@Vector(v)) for v in V]
def boxv(x0,x1,y0,y1,q0,q1): return [(x,y,q) for q in(q0,q1) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
S=W.to_scale()[0]; H=B['head'][0]
co=np.concatenate([np.array([v.co for v in o.data.vertices]) for o in BODY if o.name.split('.')[0] in('skin','hair')]); hd=co[co[:,2]>H.z+.02]; HC=(hd.min(0)+hd.max(0))/2; HR=(hd.max(0)-hd.min(0))/2; print('head',H,HC,HR); sk=np.concatenate([np.array([v.co for v in o.data.vertices]) for o in BODY if o.name.split('.')[0]=='skin']); sk=sk[sk[:,2]>H.z+.05]; cr=sk[np.abs(sk[:,0])<.16]; print('skull',cr.min(0),cr.max(0)); np.save(G+'tmp/skull.npy',cr)
hL,hR=B['handL'][0],B['handR'][0]; fL,fR=B['foreL'][0],B['foreR'][0]; aL,aR=B['armL'][0],B['armR'][0]; print('hand',hR,fR,aR,'chest',B['chest'],B['neck'])
o=dict(H=list(H),handR=list(hR),handL=list(hL),foreL=list(fL),foreR=list(fR),armL=list(aL),armR=list(aR),chest=list(B['chest'][0]),neck=list(B['neck'][0]))
json.dump(o,open(G+'tmp/bones.json','w'))

GEAR={}
def G_(k): 
    global CUR; CUR=GEAR.setdefault(k,[])
def P(VF,col,bone,team=0,metal=0,M=None,smooth=True):
    V,Fc=VF; V=xf(M,V) if M else V; o=piece(V,Fc,col,bone,team,smooth); o['metal']=metal; CUR.append(o); return o
def solidify(o,t): m=o.modifiers.new('s','SOLIDIFY'); m.thickness=t; m.offset=1; sel(o); bpy.ops.object.modifier_apply(modifier='s')
def sharp(o,ang=.7): sel(o); bpy.ops.object.shade_smooth_by_angle(angle=ang)
f=Vector((0,-1,0)); dR=(hR-fR).normalized(); dL=(hL-fL).normalized(); nL=f.cross(dL).normalized(); nL=nL if nL.x>0 else -nL; nR=Vector((-nL.x,0,nL.z)); gR=hR+dR*.045; gL=hL+dL*.045
SM=frame(gR,dR,f) # blade along local z, flat faces along x
# --- sword
G_('sword')
P(([(-.030,0,.06),(0,-.008,.06),(.030,0,.06),(0,.008,.06),(-.026,0,.66),(0,-.007,.66),(.026,0,.66),(0,.007,.66),(0,0,.80)],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,8),(5,6,8),(6,7,8),(7,4,8)]),st*1.25,'handR',0,1,SM,False)
P(boxv(-.10,.10,-.018,.018,.045,.072),gd,'handR',0,1,SM,False); P(lathe([(.015,-.09),(.017,.05)],8),lt,'handR',0,0,SM); P(lathe([(.001,-.135),(.026,-.12),(.026,-.10),(.001,-.085)],8),gd,'handR',0,1,SM)
G_('greatsword')
P(([(-.045,0,.07),(0,-.012,.07),(.045,0,.07),(0,.012,.07),(-.038,0,.98),(0,-.010,.98),(.038,0,.98),(0,.010,.98),(0,0,1.18)],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,8),(5,6,8),(6,7,8),(7,4,8)]),st*1.25,'handR',0,1,SM,False)
P(boxv(-.16,.16,-.024,.024,.05,.085),gd,'handR',0,1,SM,False); P(lathe([(.018,-.17),(.020,.05)],8),lt,'handR',0,0,SM); P(lathe([(.001,-.24),(.036,-.215),(.036,-.19),(.001,-.165)],8),lin('#c01838'),'handR',0,1,SM)
# --- shields: local x across, y up the shield, z out
def shield(k,out,w,h,off=.075):
    G_(k); C_=fL.lerp(hL,.55)+nL*off; M=frame(C_,dL*-1,nL); up_=1 if (M.to_3x3()@Vector((0,1,0))).dot(f)>0 else -1
    n=len(out); bul=lambda x,y:.05*(1-(x/w)**2)+.02*(1-(y/h)**2); rings=[1,.90,.88,.5,0.01]; V=[];Fc=[]
    for ri,r_ in enumerate(rings):
        for x,y in out: V.append((x*r_*w,y*r_*h*up_,bul(x*r_*w,y*r_*h)+(.018 if ri in(0,1) else 0)))
    for j in range(len(rings)-1):
        for i in range(n): Fc.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    rim=[q for q in Fc if q[0]<n]; face=[q for q in Fc if q[0]>=n]
    def part(Fs,c,team,metal): ids=sorted({i for q in Fs for i in q}); mp={i:k for k,i in enumerate(ids)}; return P(([V[i] for i in ids],[tuple(mp[i] for i in q) for q in Fs]),c,'foreL',team,metal,M)
    o=part(rim,gd,0,1); o=part(face,np.array([.62]*3),1,.0)
    P(([(x*w,y*h*up_,bul(x*w,y*h)-.012) for x,y in out],[tuple(range(n))]),wd,'foreL',0,0,M,False)
    # the M badge
    q=[(-.42,-.4),(-.42,.1),(-.36,.32),(-.24,.4),(-.1,.32),(0,.2),(.1,.32),(.24,.4),(.36,.32),(.42,.1),(.42,-.4),(.16,-.4),(.16,-.06),(0,-.2),(-.16,-.06),(-.16,-.4)]; s_=w*.95
    if k=='shieldm': P(([(x*s_*(up_),y*s_*up_+.02*up_,.088) for x,y in q],[(0,1,2,14),(2,3,4,14),(4,5,13,14),(5,6,12,13),(6,7,8,12),(8,9,12),(9,10,11,12),(0,14,15)]),gd,'foreL',0,1,M,False)
    else: P(lathe([(.045,.066),(.04,.092),(.001,.10)],10),gd,'foreL',0,1,M)
heat=[(0,-1.05),(.36,-.72),(.68,-.30),(.92,.18),(1,.62),(.98,.88),(.5,.96),(0,1),(-.5,.96),(-.98,.88),(-1,.62),(-.92,.18),(-.68,-.30),(-.36,-.72)]
shield('shieldm',heat,.215,.30); shield('kite',[(x,y*1.0) for x,y in heat],.215,.33); shield('round',[(math.cos(i/16*6.2832),math.sin(i/16*6.2832)) for i in range(16)],.235,.235)
# --- bow and quiver
G_('bow'); M=frame(gL,dL,f) # x forward along the arm, z along the limbs
pt=[]; 
for i in range(-9,10): u=i/9; pt.append((.0-.20*u*u+.05*math.cos(u*4.7)*(abs(u)>.6)*.5,0,u*.56,.017*(1-.55*abs(u))))
V=[];Fc=[]
for x,y,q,rr in pt: V+=[(x-rr,-rr,q),(x+rr,-rr,q),(x+rr,rr,q),(x-rr,rr,q)]
for i in range(len(pt)-1): Fc+=[(i*4+k,i*4+(k+1)%4,i*4+4+(k+1)%4,i*4+4+k) for k in range(4)]
P((V,Fc),wd*1.3,'handL',0,0,M); s0,s1=pt[0],pt[-1]; P(boxv(s0[0]-.003,s0[0]+.003,-.003,.003,s0[2],s1[2]),wh,'handL',0,0,M,False)
G_('quiver'); CZ=B['chest'][0]; M=Matrix.Translation((.07,.20,.98))@Matrix.Rotation(-.45,4,'Y')@Matrix.Rotation(.10,4,'X'); P(lathe([(.001,-.24),(.045,-.24),(.058,.20),(.045,.19),(.001,.16)],10),lt,'chest',0,0,M)
for i in range(4): a_=i*1.7; P(boxv(-.004+math.cos(a_)*.022,.004+math.cos(a_)*.022,-.018+math.sin(a_)*.022,.018+math.sin(a_)*.022,.16,.31),wh,'chest',0,0,M,False)
# --- helmets: the head is wide, with ears at the top
def helm(prof,k=20,sx=1.,sy=.86,c=(0,.0,0)): V,Fc=lathe(prof,k,sx,sy); return [(x+c[0],y+c[1],q) for x,y,q in V],Fc
G_('kettle')
P(helm([(.385,1.605),(.39,1.625),(.325,1.70),(.318,1.80),(.262,1.91),(.15,1.975),(.001,1.995)]),st,'head',0,1); P(helm([(.33,1.600),(.385,1.603)]),dk,'head',0,1); P(helm([(.330,1.690),(.334,1.70),(.332,1.735),(.326,1.74)]),np.array([.75]*3),'head',1,0); P(lathe([(.03,1.985),(.028,2.02),(.001,2.05)],8),gd,'head',0,1)
for s in(-1,1): P(([(s*.30,-.10,1.62),(s*.285,.10,1.62),(s*.235,.07,1.36),(s*.225,-.12,1.36),(s*.265,-.10,1.62),(s*.25,.10,1.62),(s*.205,.07,1.36),(s*.195,-.12,1.36)],[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]),lt,'head',0,0,None,False)
G_('greathelm')
P(helm([(.235,1.235),(.262,1.28),(.300,1.50),(.312,1.62),(.312,1.70),(.29,1.84),(.20,1.95),(.001,1.985)],22,1.,.93,(0,-.01,0)),st,'head',0,1)
P(([(-.205,-.262,1.545),(0,-.325,1.545),(.205,-.262,1.545),(.205,-.266,1.585),(0,-.33,1.585),(-.205,-.266,1.585)],[(0,1,4,5),(1,2,3,4)]),bk,'head',0,0,None,False)
P(([(-.020,-.336,1.30),(.020,-.336,1.30),(.020,-.342,1.90),(-.020,-.342,1.90),(-.02,-.24,1.30),(.02,-.24,1.30),(.02,-.20,1.93),(-.02,-.20,1.93)],[(0,1,2,3),(0,3,7,4),(1,5,6,2),(3,2,6,7)]),gd,'head',0,1,None,False); P(([(-.235,-.246,1.60),(0,-.345,1.60),(.235,-.246,1.60),(.235,-.25,1.63),(0,-.35,1.63),(-.235,-.25,1.63)],[(0,1,4,5),(1,2,3,4)]),gd,'head',0,1,None,False)
for i in range(3): 
    for s in(-1,1): P(boxv(s*(.06+i*.045)-.011,s*(.06+i*.045)+.011,-.32+i*.012,-.20,1.36,1.46),bk,'head',0,0,None,False)
V=[];n=12 # plume
for i in range(n+1):
    u=i/n; y=-.12+.56*u; q=1.96+.24*math.sin(min(1,u*1.4)*1.9)-.60*u*u; w_=.085*math.sin(math.pi*min(.97,u*.9+.10))**.6; hh=.12; V+=[(-w_,y,q-hh),(0,y,q+hh*.9),(w_,y,q-hh)]
P((V,[t for i in range(n) for t in((i*3,i*3+1,i*3+4,i*3+3),(i*3+1,i*3+2,i*3+5,i*3+4))]),np.array([.8]*3),'head',1,0)
G_('hood')
V=[];Fc=[];k=18;rows=[(1.13,.200,.165,.0),(1.25,.258,.262,.0),(1.42,.292,.300,.0),(1.60,.335,.318,.0),(1.76,.335,.305,.02),(1.88,.255,.24,.05),(1.96,.12,.12,.10),(1.985,.01,.01,.14)]
for zz,rx,ry,yo in rows:
    for i in range(k+1):
        op=(1.05 if zz<1.8 else .9*(1.96-zz)/.16 if zz<1.96 else 0)*(1 if zz>1.2 else .55); a_=-math.pi/2+op+(2*math.pi-2*op)*i/k; V.append((math.cos(a_)*rx,math.sin(a_)*ry+yo,zz))
for j in range(len(rows)-1):
    for i in range(k): Fc.append((j*(k+1)+i,j*(k+1)+i+1,(j+1)*(k+1)+i+1,(j+1)*(k+1)+i))
o=P((V,Fc),np.array([.60]*3),'head',1,0); solidify(o,.018)
P(lathe([(.30,1.00),(.25,1.09),(.14,1.17)],16,1,.72),np.array([.50]*3),'chest',1,0)
G_('crown')
V=[];Fc=[];k=32
for i in range(k):
    a_=i/k*2*math.pi; up_=.10+.13*abs(math.cos(a_*4))**1.6
    for rr,q in((.285,1.76),(.312,1.76+up_),(.300,1.76+up_),(.270,1.76)): V.append((math.cos(a_)*rr,math.sin(a_)*rr*.90,q))
for i in range(k): Fc+=[(i*4+j,((i+1)%k)*4+j,((i+1)%k)*4+(j+1)%4,i*4+(j+1)%4) for j in range(4)]
P((V,Fc),gd*1.1,'head',0,1); 
for i in range(8): a_=(i+.5)/8*6.2832; P(xf(Matrix.Translation((math.cos(a_)*.306,math.sin(a_)*.276,1.815)),lathe([(.001,-.028),(.026,0),(.001,.028)],6)[0]) and (xf(Matrix.Translation((math.cos(a_)*.306,math.sin(a_)*.276,1.815)),lathe([(.001,-.028),(.026,0),(.001,.028)],6)[0]),lathe([(.001,-.028),(.026,0),(.001,.028)],6)[1]),lin('#c01838'),'head',0,.6,None,False)
P(helm([(.292,1.70),(.300,1.73),(.290,1.79),(.22,1.90),(.001,1.95)],20,1.06,.92),np.array([.42]*3),'head',1,0)
V=[];Fc=[];k=12 # beard
for zz,rr,yy in((1.445,.150,-.15),(1.39,.200,-.13),(1.30,.205,-.15),(1.18,.150,-.18),(1.06,.075,-.20),(.99,.01,-.21)):
    for i in range(k+1): a_=math.pi+math.pi*i/k; V.append((math.cos(a_)*rr*1.12,yy+math.sin(a_)*(.165 if zz>1.2 else .10)*(1+.10*(i%2)),zz-.02*(i%2)))
for j in range(5):
    for i in range(k): Fc.append((j*(k+1)+i,j*(k+1)+i+1,(j+1)*(k+1)+i+1,(j+1)*(k+1)+i))
G_('beard'); P((V,Fc),lin('#d8d2c4'),'head',0,0)
# --- body armour
def torso(k,col,team,metal,rows,sx=1,sy=1,bone='chest'):
    G_(k); return P(lathe(rows,20,sx,sy),col,bone,team,metal)
torso('mail',dk,0,1,[(.205,.72),(.200,.80),(.205,.92),(.215,1.02),(.17,1.10),(.10,1.145)],1.0,.80); P(lathe([(.212,.755),(.216,.79),(.212,.825)],18,1,.81),lt,'spine',0,0)
def flaps(col,team,z0=.44,w0=.115):
    for s in(-1,1): 
        y=s*.176; V=[(-w0,y*.98,.79),(w0,y*.98,.79),(w0*1.12,y*1.12,z0),(0,y*1.16,z0-.05),(-w0*1.12,y*1.12,z0)]; V+=[(x,yy-s*.016,q) for x,yy,q in V]; P((V,[(0,1,2,3,4),(5,6,7,8,9),(0,1,6,5),(1,2,7,6),(2,3,8,7),(3,4,9,8),(4,0,5,9)]),col,'hips',team,0,None,False)
flaps(np.array([.62]*3),1)
for s in(-1,1): y=s*.186; V=[(-.125,y*.92,.79),(.125,y*.92,.79),(.13,y*.97,.95),(.115,y*.90,1.07),(-.115,y*.90,1.07),(-.13,y*.97,.95)]; P((V+[(x,yy-s*.03,q) for x,yy,q in V],[(0,1,2,3,4,5),(6,7,8,9,10,11)]+[(i,(i+1)%6,6+(i+1)%6,6+i) for i in range(6)]),np.array([.66]*3),'chest',1,0,None,False)
torso('plate',st,0,1,[(.215,.72),(.205,.79),(.225,.92),(.232,1.02),(.185,1.11),(.13,1.165)],1.,.86); P(lathe([(.222,.75),(.228,.785),(.222,.82)],18,1,.86),gd,'spine',0,1); P(lathe([(.222,.765),(.265,.63),(.258,.625)],18,1,.86),st*.8,'hips',0,1); flaps(np.array([.62]*3),1,.40,.10)
P(([(-.012,-.205,.82),(.012,-.205,.82),(.012,-.205,1.08),(-.012,-.205,1.08)],[(0,1,2,3)]),gd,'chest',0,1,None,False)
torso('tunic',np.array([.48]*3),1,0,[(.200,.72),(.195,.80),(.198,.92),(.205,1.02),(.165,1.10),(.10,1.145)],1.,.80); P(lathe([(.206,.755),(.212,.79),(.206,.825)],18,1,.81),lt,'spine',0,0); P(lathe([(.200,.77),(.250,.56),(.246,.555)],18,1,.84),np.array([.44]*3),'hips',1,0)
def arms(k,col,metal,r0,cuff):
    G_(k)
    for s,A_,F_,H_ in(('L',aL,fL,hL),('R',aR,fR,hR)):
        d=(F_-A_).normalized(); M=frame(A_+d*.012,f,-d); V,Fc=lathe([(.001,.075),(r0*.62,.066),(r0*.93,.030),(r0,-.018),(r0*.98,-.055),(r0*.82,-.06)],14); P((V,Fc),col,'arm'+s,0,metal,M)
        if r0>.10: V,Fc=lathe([(r0*.93,-.03),(r0*.97,-.09),(r0*.80,-.095)],14); P((V,Fc),gd,'arm'+s,0,1,M)
        d=(H_-F_).normalized(); M=frame(F_.lerp(H_,.55),f,d); P(lathe([(.088,-.080),(.092,-.06),(.076,.065),(.082,.08),(.055,.082)],12),cuff,'fore'+s,0,metal,M)
arms('pads',dk,1,.098,lt); arms('pauldrons',st,1,.125,st); arms('sleeves',lt,0,.088,lt)
G_('greaves')
for s in(-1,1): k_='L' if s>0 else 'R'; P(lathe([(.104,.12),(.108,.24),(.110,.33),(.120,.37),(.100,.43),(.07,.44)],12),st,'shin'+k_,0,1,Matrix.Translation((s*.103,-.004,0)))
G_('cape')
V=[];Fc=[];nx,ny=10,10
for j in range(ny+1):
    v=j/ny
    for i in range(nx+1): u=i/nx*2-1; w_=.17+.17*v; V.append((u*w_,.17+.10*v+.035*math.cos(u*9)*v-.05*u*u*(1-v),1.12-.98*v+.03*u*u))
for j in range(ny):
    for i in range(nx): Fc.append((j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i))
o=P((V,Fc),np.array([.62]*3),'chest',1,0); 
for v in o.data.vertices:
    t=min(1,max(0,(1.12-v.co.z)/.8)); o.vertex_groups[KEEP.index('chest')].add([v.index],1-t*.85,'REPLACE'); o.vertex_groups[KEEP.index('hips')].add([v.index],t*.85,'REPLACE')
solidify(o,.016); P(lathe([(.245,1.03),(.262,1.075),(.225,1.125),(.13,1.165)],18,1.05,.84),lin('#efe9dc'),'chest',0,0)
KIT=dict(foot=dict(gear=['kettle','mail','pads','sword','round'],cut=1.63),knight=dict(gear=['greathelm','plate','pauldrons','greaves','sword','kite'],cut=1.20),archer=dict(gear=['hood','tunic','sleeves','bow','quiver'],cut=1.80),king=dict(gear=['crown','beard','plate','pauldrons','greaves','cape','greatsword'],cut=1.79))
TOR=('cotton','suede')
def pack(obs,cut=99,bare=False):
    P_=[];N_=[];C_=[];M_=[];J_=[];I_=[];seen={}
    for o in obs:
        nm=o.name.split('.')[0]; m=o.data; m.calc_loop_triangles(); cn=m.corner_normals; col=np.empty(len(m.vertices)*4,'f'); m.color_attributes['Col'].data.foreach_get('color',col); col=col.reshape(-1,4); mt=float(o.get('metal',0)); idx=[]
        for v in m.vertices:
            g=sorted(((q.weight,q.group) for q in v.groups),reverse=True)[:2]; g=g+[(0,g[0][1])] if len(g)<2 else g; t=g[0][0]+g[1][0]; idx.append((g[0][1],g[1][1],g[0][0]/t))
        for t in m.loop_triangles:
            vs=[m.vertices[i].co for i in t.vertices]
            if nm in('skin','eye','lid') and (min(v.z for v in vs)>cut or cut<1.25 and max(v.z for v in vs)>1.24): continue
            for li,vi in zip(t.loops,t.vertices):
                n=cn[li].vector; k=(id(o),vi,round(n.x,2),round(n.y,2),round(n.z,2))
                if k not in seen:
                    seen[k]=len(P_); v=m.vertices[vi].co; P_.append((v.x,v.z,-v.y)); N_.append((n.x,n.z,-n.y)); c=col[vi]; C_.append(np.clip(c[:3],0,1)**.5); M_.append((mt,c[3],0,0)); J_.append((*idx[vi][:2],idx[vi][2]))
                I_.append(seen[k])
    b=lambda a,t:base64.b64encode(np.asarray(a).astype(t).tobytes()).decode(); J_=np.array(J_); print('  verts',len(P_),'tris',len(I_)//3)
    return dict(n=len(P_),p=b(np.round(np.array(P_)*8192),'<i2'),q=b(np.round(np.array(N_)*127),'i1'),c=b(np.round(np.array(C_)*255),'u1'),m=b(np.round(np.array(M_)*255),'u1'),j=b(np.c_[J_[:,:2],np.round(J_[:,2]*255)],'u1'),i=b(I_,'<u2'))
out=dict(bones=KEEP,rest={k:[B[k][0].x,B[k][0].z,-B[k][0].y] for k in KEEP},kit={})
for k,q in KIT.items():
    ob=[o for o in BODY if o.name.split('.')[0]!='hair' and not(o.name.split('.')[0]=='suede')]; gs=[g for n in q['gear'] for g in GEAR[n]]; print(k); out['kit'][k]=pack(ob+gs,q['cut'])
for k in('sword','shieldm','bow','quiver'): print(k); out['kit'][k]=pack(GEAR[k])
os.makedirs(G+'web/d/war',exist_ok=True); json.dump(out,open(G+'web/d/war/army.json','w')); print('KB',os.path.getsize(G+'web/d/war/army.json')//1024)
if '-p' in sys.argv:
    for o in D.objects: o.hide_render=True
    vis=[]
    for i,(k,q) in enumerate(KIT.items()):
        for o in [o for o in BODY if o.name.split('.')[0] not in('hair','suede')]+[g for n in q['gear'] for g in GEAR[n]]:
            c=link(D.objects.new('v',o.data.copy())); c.location=(i*1.5-2.25,0,0); vis.append(c)
            if o.name.split('.')[0]=='skin' and k!='king':
                bm=bmesh.new(); bm.from_mesh(c.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z>q['cut']],context='VERTS'); bm.to_mesh(c.data); bm.free()
    mt=D.materials.new('v'); mt.use_nodes=True; nt=mt.node_tree; at=nt.nodes.new('ShaderNodeVertexColor'); at.layer_name='Col'; mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; nt.links.new(at.outputs[1],mx.inputs[0]); nt.links.new(at.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(.9,.06,.05,1); bs=[k for k in nt.nodes if k.type=='BSDF_PRINCIPLED'][0]; nt.links.new(mx.outputs[2],bs.inputs['Base Color']); bs.inputs['Roughness'].default_value=.45
    for o in vis: o.data.materials.clear(); o.data.materials.append(mt)
    sc=bpy.context.scene; w=D.worlds.new('w2'); sc.world=w; n=N('',w); n.surf(n.a('Background',{0:(.6,.7,.9,1),1:.9}).outputs[0]); light('SUN',(3,-3,6),3.2,'#fff0d8',.05,target=(0,0,0))
    sc.render.engine='CYCLES'; sc.cycles.samples=16; sc.render.resolution_x=1280; sc.render.resolution_y=560; sc.render.resolution_percentage=100
    for i,(p,t) in enumerate((((-1.5,-7.5,1.7),(0,0,1.0)),((3.5,7.,2.0),(0,0,1.0)))): cam(p,t,46); sc.render.filepath=G+f'tmp/ar{i}.png'; bpy.ops.render.render(write_still=True)
