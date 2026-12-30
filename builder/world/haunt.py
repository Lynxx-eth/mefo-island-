from zone import *
PT=[(0,-46),(0,-20),(3.2,-6),(-1.5,12),(3,30),(-1,48),(2,64)]
def pdist(X,Y):
    d=np.full(np.shape(X),99.)
    for (a,b),(c,e) in zip(PT,PT[1:]): p,q=c-a,e-b; u=np.clip(((X-a)*p+(Y-b)*q)/(p*p+q*q),0,1); d=np.minimum(d,np.hypot(X-a-p*u,Y-b-q*u))
    return d
def H(X,Y):
    r=np.hypot(X*1.05,Y-14)/(1+.08*np.sin(np.arctan2(Y-14,X)*3+2)+.05*fbm(X/9,Y/9,3)); b=2.2+.45*fbm(X/7,Y/7,4)+ss(np.abs(X),26,58)*11*(1+.8*fbm(X/14,Y/14,4))+ss(np.hypot(X-2,Y-74),34,17)*11.5; g=ss(pdist(X,Y),6,2.5); yy=np.clip((Y-44)/18,0,1); b=b*(1-g)+(2.3+11.3*yy*yy*(3-2*yy))*g
    mz=ss(np.maximum(np.abs(X+17)/6,np.abs(Y-20)/6.5),1.5,1.1); b=b*(1-mz)+2.5*mz; t=ss(np.hypot(X-2,Y-74),15,12); b=b*(1-t)+13.6*t; sh=ss(r,86,66); return -7+(b+7)*sh
z=Zone('haunt',H,216,0,16,433,-8,40); z.land(.46,cut=-7.02); z.rough(1.1,scale=.28)
F=z.F; h=z.h; r=random.Random(12)
gy=load(find('halloween_graveyard_pack')); bpy.context.view_layer.update(); T={o.name:o for o in gy if o.type=='MESH'}
for o in gy: o.hide_render=True
G_={}
def pc(n_,size,loc,rot=0,axis='z',tilt=(0,0),solid=True,tris=None):
    k_=[k for k in T if k.startswith(n_)][0]; o=T[k_]
    if n_ not in G_:
        m=o.data.copy(); q=np.empty(len(m.vertices)*3,'f'); m.vertices.foreach_get('co',q); q=q.reshape(-1,3)@np.array(o.matrix_world.to_3x3()).T; lo,hi=q.min(0),q.max(0); q-=[(lo[0]+hi[0])/2,(lo[1]+hi[1])/2,lo[2]]; m.vertices.foreach_set('co',q.astype('f').ravel()); m.update()
        if o.matrix_world.determinant()<0: m.flip_normals()
        while len(m.uv_layers)>1: m.uv_layers.remove(m.uv_layers[-1])
        if m.uv_layers: m.uv_layers[0].name='UVMap'
        for c in list(m.color_attributes): m.color_attributes.remove(c)
        t=D.objects.new('t',m); link(t)
        if tris: dd=t.modifiers.new('d','DECIMATE'); dd.ratio=min(1,tris/max(1,sum(len(p.vertices)-2 for p in m.polygons))); sel(t); bpy.ops.object.modifier_apply(modifier='d')
        z.plain(t,512); G_[n_]=(t.data,hi-lo); t.hide_render=True; t.hide_viewport=True
    m,d=G_[n_]; s_=size/d['xyz'.index(axis)]; k=link(D.objects.new('x_'+n_,m.copy())); k.data.transform(Matrix.Translation(loc)@Matrix.Rotation(rot,4,'Z')@Matrix.Rotation(tilt[0],4,'X')@Matrix.Rotation(tilt[1],4,'Y')@Matrix.Scale(s_,4)); z.models.append(k)
    if solid: x,y,q=loc; F.box('x',x,y,q-.2,max(.12,d[0]*s_*.92),max(.12,d[1]*s_*.92),d[2]*s_+.2,rot,vis=False)
    return k
print({k:[round(float(x),2) for x in o.dimensions] for k,o in T.items()})
st=['tonbstone_large','tombstone_small','tombstone_cross']; pd=lambda x,y:float(pdist(np.array(x*1.),np.array(y*1.)))
n=0; used=[]
for _ in range(900):
    x,y=r.uniform(-21,21),r.uniform(-14,42); 
    if n>=62 or pd(x,y)<2.6 or max(abs(x+17)/6,abs(y-20)/6.5)<1.45 or any(math.hypot(x-a,y-b)<2.5 for a,b in used): continue
    q=r.choice(st); pc(q,(1.7 if 'large' in q else 1.15 if 'small' in q else 1.5)*r.uniform(.85,1.15),(x,y,h(x,y)-.08),r.uniform(-.35,.35),'z',(r.uniform(-.09,.09),r.uniform(-.12,.12)),tris=300); used.append((x,y)); z.keepout.append((x,y,1.)); n+=1
for x,y,q,a in((-10,-10,6.5,0),(12,-4,8.5,2),(-20,6,9,4),(20,12,8,1),(10,24,7,3),(-9,34,8,5),(18,36,9,2.4),(-24,30,8,1.2),(14,54,7,.5),(-16,56,8,3.6),(9,-30,7,1.),(-12,-34,8,2.2)):
    if pd(x,y)<2.4: continue
    pc('tree_large',q,(x,y,h(x,y)-.2),a,solid=False,tris=1600); F.box('x',x,y,h(x,y)-.3,.7,.7,3,vis=False); z.keepout.append((x,y,1.))
# iron fence round the graves, stone posts, the gate standing open
Q=[(-23,-16),(23,-16),(23,43),(-23,43)]
def fence(x0,y0,x1,y1):
    L=math.hypot(x1-x0,y1-y0); k=round(L/3.05); a=math.atan2(y1-y0,x1-x0)
    for i in range(k):
        t=(i+.5)/k; x,y=x0+(x1-x0)*t,y0+(y1-y0)*t
        if pd(x,y)<2.6: continue
        pc('fence.015',L/k*1.01,(x,y,h(x,y)-.12),a,'x',solid=False,tris=420); F.box('x',x,y,h(x,y)-.3,L/k,.14,2.6,a,vis=False)
        if i%3==0: x,y=x0+(x1-x0)*i/k,y0+(y1-y0)*i/k; pd(x,y)>2.2 and pc('fence_post',2.3,(x,y,h(x,y)-.1),a,tris=300)
for (a,b),(c,e) in zip(Q,Q[1:]+Q[:1]): fence(a,b,c,e)
gx=.9; g=h(gx,-16); 
for sx,nm in((-1,'gate_L'),(1,'gate_R')): pc('fence_post',3.0,(gx+sx*2.45,-16,g-.05),0,tris=300); F.torch.append((gx+sx*2.45,-16,g+3.05)); pc(nm,2.7,(gx+sx*2.2,-14.9,g),sx*1.35,solid=False,tris=900)
def ang(names,size,x,y,rot): z.model('scanned_angel_statue_collection',size,(x,y,h(x,y)-.05),rot,axis='z',keep=names,tex=1024,solid=False); F.box('x',x,y,h(x,y)-.2,1.2,1.2,3,vis=False); z.keepout.append((x,y,1.6))
ang(['Object_3'],4.6,-4.6,-9.5,-1.2); ang(['Object_6'],3.4,7.2,-9,-1.9); ang(['Object_3'],5.,-7.4,46.5,-.9); ang(['Object_6'],3.6,6.3,44.5,-2.1)
# mausoleum: walk in under the pediment
mx,my=-17,20; q=2.5; K='stoneg'; W=7.4; Dp=8.6; Ht=4.1
F.box(K,mx,my,q-.6,W+1.6,Dp+1.6,.75); 
for sy in(-1,1): F.box(K,mx,my+sy*(Dp/2-.2),q+.15,W,.4,Ht)
F.box(K,mx-W/2+.2,my,q+.15,.4,Dp-.8,Ht); [F.box(K,mx+W/2-.2,my+sy*(Dp/4+.45),q+.15,.4,Dp/2-1.7,Ht) for sy in(-1,1)]; F.box(K,mx+W/2-.2,my,q+3.,.4,2.7,Ht-2.85)
F.box(K,mx,my,q+.15+Ht,W+1.2,Dp+1.2,.4); 
R_=[(mx-W/2-.7,my-Dp/2-.8,q+Ht+.55),(mx+W/2+.9,my-Dp/2-.8,q+Ht+.55),(mx+W/2+.9,my+Dp/2+.8,q+Ht+.55),(mx-W/2-.7,my+Dp/2+.8,q+Ht+.55),(mx-W/2-.7,my,q+Ht+2.5),(mx+W/2+.9,my,q+Ht+2.5)]; F.add('c_4a4d58_8',R_,[(0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4)],[(p[0]*.3,p[1]*.3) for p in R_])
for sy in(-1.9,-3.7,1.9,3.7): z.column(mx+W/2+.55,my+sy,q+.15,Ht,.24,'c_a5a7b0_7','c_8d8f98_8')
F.box('c_8d8f98_8',mx+W/2+1.5,my,q-.35,1.6,4.,.32); F.box('c_6f7078_7',mx-1.2,my,q+.15,1.3,2.8,.85); F.box('c_8d8f98_7',mx-1.2,my,q+1.0,1.5,3.0,.16)
for sx,sy in((-2.7,-3.4),(-2.7,3.4),(2.4,-3.4),(2.4,3.4)): F.box('c_5a5b62_8',mx+sx,my+sy,q+.15,.4,.4,1.1); F.torch.append((mx+sx,my+sy,q+1.4))
z.model('chest__fantasy',1.2,(mx-2.6,my+1.6,q+.15),0,tris=1500,frame=125)
# the haunted tower on the hill, hollow, with a winding stair to the roof
tx,ty=2,74; tz=13.6; F.ring('stoneg',tx,ty,tz-.5,4.3,5.3,14.5,doors=(-math.pi/2,),dh=3.6,dw=.62,k=36); F.disc('c_5d5a62_9',tx,ty,tz+.03,4.6,36,solid=True); F.tube('stoneg',tx,ty,tz,.8,.7,13.9,14,0,solid=True); F.spiral(tx,ty,tz+.03,tz+13.2,.75,4.35,-math.pi/2+.9,2.35*6.28319,58)
F.ring('stoneg',tx,ty,tz+13.6,4.3,6.0,.45,k=36); 
for i in range(14): a=(i+.5)/14*6.28319; F.box('stoneg',tx+math.cos(a)*5.7,ty+math.sin(a)*5.7,tz+14.0,.55,1.4,1.25,a)
for i in range(6): a=i/6*6.28319+.3; F.window(tx+math.cos(a)*5.28,ty+math.sin(a)*5.28,tz+4.5+(i%3)*3,a,.6,1.7); F.torchat(tx+math.cos(a+.5)*4.28,ty+math.sin(a+.5)*4.28,tz+2.6+i*2.1,a+.5+math.pi)
for sx in(-1,1): F.torchat(tx+sx*1.9,ty-5.0,tz+3.,-math.pi/2)
# pumpkins, candles, landing stage
PK=[]
for i in range(34):
    y=-22+i*2.45; s_=r.choice((-1,1)); x0=float(np.interp(y,[p[1] for p in PT],[p[0] for p in PT])); x=x0+s_*r.uniform(1.9,2.4)
    if y>58: continue
    if i%2: pc(('pumpkin1','pumpkin2','pumpkin3')[i%3],r.uniform(.5,.75),(x,y,h(x,y)-.03),r.uniform(-2,2),tris=420); PK.append([x,y,h(x,y)+.3])
    else: pc(('candle1','candle2','candle3')[i%3],.30,(x,y,h(x,y)),solid=False,tris=160); F.torch.append((x,y,h(x,y)+.30)) if i%4==0 else 0
for i in range(17): F.box('wood',0,-58+i*.95,1.55,3.2,.86,.14)
for sx in(-1.5,1.5):
    for y in(-57,-52,-47): F.box('wood',sx,y,-7,.22,.22,9.6)
F.torch+=[(1.5,-57,2.75),(-1.5,-47,2.75)]
for x,y,k in((8,-38,1.6),(-9,-42,2.),(30,-10,2.4),(-30,0,2.2),(28,48,2.8),(-26,52,2.)): z.rock(x,y,k)
z.keepout+=[(mx,my,8),(tx,ty,9)]+[(float(np.interp(y,[p[1] for p in PT],[p[0] for p in PT])),y,4) for y in range(-50,66,3)]
z.plant('pine',60,(-60,60,-50,90),3,26,3.4,.8,.75,ok=lambda x,y:abs(x)>25 or y>48 or y<-24)
z.place.update(pumpkins=[[round(k,2) for k in p] for p in PK],coins=[[0,-30,None],[3,-6,None],[-1,12,None],[2.6,29,None],[-1,48,None],[-15.2,17,2.65],[12,8,None],[-9,2,None],[15,33,None],[tx,ty-3,tz+.03],[tx+5.0,ty,tz+14.05],[tx,ty+5.0,tz+14.05]],ghosts=[[5,2,2.2],[-6,8,2.6],[2.5,20,3.2],[10,30,2.8],[-10,30,2.4],[-13.5,20,1.4],[2,58,3.]],pt=PT)
z.finish(lm=1024)
