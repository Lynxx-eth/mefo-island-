from zone import *
# the circuit in 3D: a long straight, a beach run, a climb over the hill, a bridge that crosses the road below, a tunnel
CP=[(-20,-12,2.9),(-66,-10,2.9),(-106,6,2.9),(-126,44,3.0),(-116,88,4.4),(-80,120,7.6),(-36,122,10.8),(-6,98,11.4),(6,62,10.4),(-14,32,7.6),(-46,32,5.0),(-62,58,3.6),(-40,80,3.0),(0,97,3.0),(40,112,3.4),(82,120,4.4),(118,98,5.4),(118,60,6.2),(94,44,6.6),(76,24,5.4),(78,2,3.6),(62,-14,2.9),(34,-14,2.9)]
def cat(P,n=60):
    R_=[]; m=len(P)
    for i in range(m):
        a,b,c,d=[np.array(P[(i+k)%m],float) for k in(-1,0,1,2)]
        for t in np.arange(n)/n: R_.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    return np.array(R_)
TR=cat(CP); s_=np.r_[0,np.cumsum(np.hypot(*(np.roll(TR,-1,0)-TR)[:,:2].T))]; LEN=s_[-1]; NT=int(round(LEN/2)); u=np.arange(NT)*LEN/NT; TRK=np.stack([np.interp(u,s_,np.r_[TR[:,k],TR[0,k]]) for k in range(3)],-1)
def smooth(v,n):
    for _ in range(n): v=(np.roll(v,1)+2*v+np.roll(v,-1))/4
    return v
TZ=smooth(TRK[:,2],60); TRK=np.stack([smooth(TRK[:,0],40),smooth(TRK[:,1],40)],-1); NW=np.array([float(v) for v in TZ])
T_=np.roll(TRK,-1,0)-np.roll(TRK,1,0); T_/=np.hypot(*T_.T)[:,None]; NM=np.c_[-T_[:,1],T_[:,0]]
ix=lambda x,y,lo=-9,hi=99:int(np.argmin(np.hypot(TRK[:,0]-x,TRK[:,1]-y)+1e3*((TZ<lo)|(TZ>hi))))
XU=ix(-5,97,9); XL=ix(-5,95,-9,5); DK=[(XU+k)%NT for k in range(-12,13)]; T3=np.roll(T_,-3,0); cv=np.abs(T_[:,0]*T3[:,1]-T_[:,1]*T3[:,0]); print('track',round(LEN),NT,'cross',XU,TZ[XU].round(1),XL,TZ[XL].round(1),'slope',np.abs(np.diff(TZ)).max().round(2)/2,'bend',cv.max().round(2))
ONL=np.array([i not in DK for i in range(NT)])
def near(X,Y):
    q=np.stack([np.ravel(X),np.ravel(Y)],-1); o=np.empty(len(q)); hz=np.empty(len(q)); P=TRK[ONL]; Zs=TZ[ONL]
    for i in range(0,len(q),20000): D2=((q[i:i+20000,None]-P[None])**2).sum(-1); o[i:i+20000]=np.sqrt(D2.min(1)); w=1/(D2+4)**4; hz[i:i+20000]=(w*Zs).sum(1)/w.sum(1)
    return o.reshape(np.shape(X)),hz.reshape(np.shape(X))
def tdist(X,Y):
    q=np.stack([np.ravel(X),np.ravel(Y)],-1); o=np.empty(len(q))
    for i in range(0,len(q),20000): o[i:i+20000]=np.sqrt(((q[i:i+20000,None]-TRK[None])**2).sum(-1).min(1))
    return o.reshape(np.shape(X))
TN=(ix(40,112),ix(80,120))
def H(X,Y):
    r=np.hypot(X*.76,(Y-38)*.78)/(1+.05*np.sin(np.arctan2(Y-38,X)*3+1)+.035*np.sin(np.arctan2(Y-38,X)*7)); d,rz=near(X,Y); wild=2.9+.7*fbm(X/16,Y/16,3)+ss(d,14,40)*ss(Y,-28,4)*(3+6*np.clip(fbm(X/30+4,Y/30,4)+.2,0,1))+(rz-2.9)*ss(d,60,12)*.75
    g=ss(d,25,10.6); b=wild*(1-g)+rz*g
    t=np.full(np.shape(X),99.)
    for i in range(TN[0]+1,TN[1]): t=np.minimum(t,np.hypot(X-TRK[i,0],Y-TRK[i,1]))
    b=b+ss(np.minimum(t,d),11,17)*ss(t,34,21)*9.5*(1+.3*fbm(X/6,Y/6,4))
    pl=ss(np.maximum(np.abs(X)/40,np.abs(Y+56)/34),1.25,.98); b=b*(1-pl)+2.9*pl; dk=ss(np.abs(X),7,4)*ss(Y,-86,-92); b=b*(1-dk)+2.6*dk; sh=ss(r,126,108); return -7+(b+7)*sh
z=Zone('mefo',H,360,0,38,641,-8,40); z.land(.27,cut=-7.02); z.rough(1.1,scale=.28); Z0=2.9
F=z.F; h=z.h; r=random.Random(14)
RW=7.4
def strip(o0,o1,up,m,seg=None):
    V=[];U=[]
    for i in range(NT): p=TRK[i]; V+=[(*(p+NM[i]*o0),TZ[i]+up),(*(p+NM[i]*o1),TZ[i]+up)]; U+=[(o0/4,i/2),(o1/4,i/2)]
    F.add(m,V,[(2*i,2*i+1,2*((i+1)%NT)+1,2*((i+1)%NT))[::-1 if o0<o1 else 1] for i in range(NT) if seg is None or seg(i)],U); return V
V=strip(-RW-1.3,RW+1.3,.05,'asphalt'); F.solid(V,[(2*i,2*i+1,2*((i+1)%NT)+1,2*((i+1)%NT)) for i in range(NT)])
for o in(-RW+.15,RW-.35): strip(o,o+.2,.062,'c_f2f2ee_6')
for sx in(-1,1):
    a,b=(RW,RW+1.2) if sx>0 else (-RW-1.2,-RW); strip(a,b,.075,'c_f2f2ee_5',lambda i:i%2==0); strip(a,b,.075,'c_6a2be0_5',lambda i:i%2==1)
strip(-.08,.08,.06,'c_e8e8e4_6',lambda i:i%4<2)
GAP=[(-41,-12),(52,-17)]; G2=lambda p:any(math.hypot(p[0]-a,p[1]-b)<8.5 for a,b in GAP); BO=10.0
def prism(kind,i,o0,o1,lo,hi,skip=()):
    j=(i+1)%NT; C=[(*(TRK[k]+NM[k]*o),TZ[k]+q) for q in(lo,hi) for k,o in((i,o0),(j,o0),(j,o1),(i,o1))]; f=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(2,3,7,6)]; f=[q if o1>o0 else q[::-1] for q in f]
    for q in f: F.quad(kind,[C[k] for k in q][::-1],[(0,0),(2,0),(2,hi-lo),(0,hi-lo)])
for sx in(-1,1):
    for i in range(NT):
        m=(TRK[i]+TRK[(i+1)%NT])/2+NM[i]*sx*BO
        if G2(m) and m[1]<-14: continue
        prism('c_f4f4f2_6' if i%2 else 'c_6a2be0_6',i,sx*(BO-.28),sx*(BO+.28),-.4,.85); i%2==0 and prism('c_ff8a2a_6',i,sx*(BO-.31),sx*(BO+.31),.85,.98); j=(i+1)%NT
        a,b=TRK[i]+NM[i]*sx*(BO-.28),TRK[j]+NM[j]*sx*(BO-.28); a2,b2=TRK[i]+NM[i]*sx*(BO+.28),TRK[j]+NM[j]*sx*(BO+.28); F.solid([(*a,TZ[i]-.4),(*b,TZ[j]-.4),(*b,TZ[j]+.95),(*a,TZ[i]+.95),(*a2,TZ[i]-.4),(*b2,TZ[j]-.4),(*b2,TZ[j]+.95),(*a2,TZ[i]+.95)],[(0,1,2,3),(5,4,7,6),(3,2,6,7)])
# the bridge deck over the lower road
for i in DK[1:-1]: prism('c_d8d2c8_7',i,-BO-.5,BO+.5,-1.1,-.02)
V=[];Fc=[]
for q in DK[1:]: V+=[(*(TRK[q]+NM[q]*o),TZ[q]-1.1) for o in(-BO-.5,BO+.5)]
F.solid(V,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(V)//2-1)])
for q in DK[2:-1:3]:
    for o in(-8.6,8.6):
        x_,y_=TRK[q]+NM[q]*o
        if float(near(np.array([x_]),np.array([y_]))[0][0])<11.4: continue
        g=h(x_,y_)-.4; F.tube('c_d8d2c8_7',x_,y_,g,.75,.6,TZ[q]-1.1-g,16,0,solid=True)
# the tunnel: a rock vault with light strips
K=22; ids=list(range(TN[0],TN[1]+1)); V=[];Fc=[]
for j,i in enumerate(ids):
    en=abs(2*j/(len(ids)-1)-1)
    for k in range(K+1):
        a=math.pi*k/K; e=mn.fractal(Vector((math.cos(a)*1.6,j*.24,math.sin(a)*1.6)),1,2,5); rr=11.4+1.1*e+1.2*en**5; o=math.cos(a)*rr*1.02; V.append((*(TRK[i]+NM[i]*o),TZ[i]-.8+math.sin(a)**.75*rr*.80))
for j in range(len(ids)-1):
    for k in range(K): a=j*(K+1)+k; Fc.append((a,a+K+1,a+K+2,a+1))
F.add('rock',V,Fc,[(0,0)]*len(V),True); F.solid(V,Fc); n_=K+1; O=[]
for j,i in enumerate(ids):
    for k in range(n_): p=V[j*n_+k]; c=(*TRK[i],TZ[i]); O.append((c[0]+(p[0]-c[0])*1.22,c[1]+(p[1]-c[1])*1.22,c[2]+(p[2]-c[2])*1.26+.4*mn.noise(Vector((p[0]*.3,p[1]*.3,p[2]*.3)))))
F.add('rock',O,[f[::-1] for f in Fc],[(0,0)]*len(O),True)
for j0 in(0,len(ids)-1): F.add('rock',[V[j0*n_+k] for k in range(n_)]+[O[j0*n_+k] for k in range(n_)],[((k,k+1,n_+k+1,n_+k) if not j0 else (k,n_+k,n_+k+1,k+1)) for k in range(K)],[(0,0)]*(2*n_),True)
for i in ids[1:-2]:
    for sx in(-1,1): prism('n_ffb13a' if (i-ids[0])//3%2 else 'n_b04bff',i,sx*9.3,sx*9.38,3.0,3.14)
# jumps: painted ramps across the road
RMP=[]
def ramp(i,o,w=6.4,L=4,up=1.25):
    V=[]
    for k in range(L+1):
        q=(i+k)%NT; u=(k/L); zz=TZ[q]+.055+up*(u*u*(1.6-.6*u)); V+=[(*(TRK[q]+NM[q]*(o-w/2)),zz),(*(TRK[q]+NM[q]*(o+w/2)),zz)]
    for k in range(L): F.quad('c_ff8a2a_5' if k%2 else 'c_f4f4f2_5',[V[2*k],V[2*k+1],V[2*k+3],V[2*k+2]][::-1],[(0,0)]*4)
    F.solid(V,[(2*k,2*k+1,2*k+3,2*k+2) for k in range(L)]); q=(i+L)%NT; B=[(*(TRK[q]+NM[q]*(o-w/2)),TZ[q]),(*(TRK[q]+NM[q]*(o+w/2)),TZ[q])]; F.quad('c_3a1a78_5',[V[2*L],V[2*L+1],B[1],B[0]],[(0,0)]*4); F.quad('c_3a1a78_5',[V[2*L],V[2*L+1],B[1],B[0]][::-1],[(0,0)]*4)
    for s_ in(0,1):
        W=[V[2*k+s_] for k in range(L+1)]; G=[(*(TRK[(i+k)%NT]+NM[(i+k)%NT]*(o+(w/2 if s_ else -w/2))),TZ[(i+k)%NT]) for k in range(L+1)]; [F.quad('c_3a1a78_5',([G[k],G[k+1],W[k+1],W[k]] if (s_==0)==(not flip) else [G[k],W[k],W[k+1],G[k+1]]),[(0,0)]*4) for k in range(L) for flip in(0,1)]
    RMP.append([i,o,w,L])
ramp(24,0); ramp(246,0); ramp(350,-2.4,6.)
SI=int(np.argmin(np.hypot(TRK[:,0]-8,TRK[:,1]+15))); P0=TRK[SI]; TA=math.atan2(T_[SI,1],T_[SI,0]); print('start',P0,TA)
al=lambda f,o:(P0[0]+math.cos(TA)*f-math.sin(TA)*o,P0[1]+math.sin(TA)*f+math.cos(TA)*o)
for i in range(4):
    for j in range(24): x,y=al(i*.5,-6+j*.5+.25); F.box('c_f2f2ee_6' if (i+j)%2 else 'c_101014_6',x,y,Z0+.0,.5,.5,.068,TA,solid=False,skip=tuple('sewnb'))
for o in(-8.7,8.7): x,y=al(1,o); F.box('c_e6e8ee_43',x,y,Z0-.2,.6,.6,8.2,TA)
x,y=al(1,0); F.box('c_5b2cc4_5',x,y,Z0+6.4,.9,18.2,1.9,TA,solid=False); F.box('c_f0b43a_35',x,y,Z0+6.25,1.0,18.4,.16,TA,solid=False); F.box('c_f0b43a_35',x,y,Z0+8.28,1.0,18.4,.16,TA,solid=False)
def words(t,x,y,q,size,rot,kind,th=.05):
    c=D.curves.new('t','FONT'); c.body=t; c.align_x='CENTER'; c.align_y='CENTER'; c.size=size; c.extrude=th; c.offset=size*.012; c.resolution_u=3; o=link(D.objects.new('t',c)); o.location=(x,y,q); o.rotation_euler=(math.pi/2,0,rot); bpy.context.view_layer.update(); m=D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); m.transform(o.matrix_world); F.add(kind,[tuple(v.co) for v in m.vertices],[tuple(p.vertices) for p in m.polygons],[(0,0)]*len(m.vertices)); D.objects.remove(o)
for s in(-1,1): xx,yy=x+math.cos(TA)*s*.47,y+math.sin(TA)*s*.47; words('MEFO GRAND PRIX',xx,yy,Z0+7.35,1.5,TA+s*math.pi/2,'n_fff4dc')
for i in range(5):
    for s in(-1,): xx,yy=al(1+s*.55,-2+i); z.ball('n_30ff70',xx,yy,Z0+5.95,.22,10)
F.box('c_101014_5',*al(1,0),Z0+5.65,.5,6.,.6,TA,solid=False)
# grandstand facing the straight, open to walk up
CO='c_b0aaa2_8'; NR=11; sx0,sx1=-22,38; yb=-26.5
for i in range(NR):
    q=.5+i*.5; yy=yb-i*1.0; F.box(CO,(sx0+sx1)/2,yy-.5,Z0-.2,sx1-sx0,1.0,q+.2,skip=('b','s'))
    if i<NR-1:
        for a,b in((sx0+.5,6.2),(9.8,sx1-.5)): F.box('c_5b2cc4_5' if i%2 else 'c_7a4be0_5',(a+b)/2,yy-.78,Z0+q+.30,b-a,.42,.07,solid=False); F.box('c_c8ccd4_4',(a+b)/2,yy-.78,Z0+q,b-a,.12,.32,solid=False,skip=('b',))
for i in range(NR*2): F.box('c_d8d2c8_8',8,yb+.6-i*.5,Z0,3.0,.5,.25*(i+1)+.0,solid=False,skip=('b',)) if i<NR*2-1 else 0
F.solid([(6.4,yb+1.1,Z0),(9.6,yb+1.1,Z0),(9.6,yb-NR+.9,Z0+.5*NR),(6.4,yb-NR+.9,Z0+.5*NR)],[(0,1,2,3)])
TP=.5+(NR-1)*.5; F.box(CO,(sx0+sx1)/2,yb-NR-.15,Z0-.2,sx1-sx0,.3,TP+1.5)
for sx in(sx0,sx1): F.add(CO,[(sx,yb,Z0),(sx,yb-NR,Z0),(sx,yb-NR,Z0+TP+1.2),(sx,yb,Z0+1.2)],[(0,1,2,3) if sx<0 else (3,2,1,0)],[(0,0),(NR,0),(NR,TP+1.2),(0,1.2)]); F.solid([(sx,yb,Z0),(sx,yb-NR,Z0),(sx,yb-NR,Z0+TP+1.5),(sx,yb,Z0+1.5)],[(0,1,2,3)])
RF=[(sx0-1.5,yb+3.5,Z0+TP+5.4),(sx1+1.5,yb+3.5,Z0+TP+5.4),(sx1+1.5,yb-NR-1,Z0+TP+4.),(sx0-1.5,yb-NR-1,Z0+TP+4.)]; F.add('c_5b2cc4_4',RF+[(a,b,c+.35) for a,b,c in RF],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],[(0,0)]*8); F.box('c_f0b43a_35',(sx0+sx1)/2,yb+3.55,Z0+TP+5.35,sx1-sx0+3,.12,.45,solid=False)
for i in range(7): x_=sx0+.6+(sx1-sx0-1.2)*i/6; F.tube('c_e6e8ee_43',x_,yb-NR-.5,Z0,.2,.2,TP+4.2,10,0,solid=True)
words('MEFO ISLAND',8,yb+3.65,Z0+TP+5.58,.001,0,'n_fff4dc') if 0 else None
fans=[('#5b2cc4','#f3bfa0'),('#ff8a2a','#e8a98a'),('#f2f2ee','#c98b6b'),('#16b3c9','#f3bfa0'),('#ffd64a','#8f5e44'),('#e23b5a','#f3bfa0')]
for i in range(NR-1):
    x_=sx0+1.
    while x_<sx1-1:
        if not 5.6<x_<10.4 and r.random()<.52:
            b,s=r.choice(fans); y_,q_=yb-i*1.0-.76,Z0+.5+i*.5+.34; k=r.uniform(.85,1.05)
            def bl(m,cx,cy,cz,a,b_,c_): z.lathe(m,0,0,[(1e-3,-1),(.75,-.62),(1,0),(.72,.66),(1e-3,1)],7); g=F.G[m]; n=5*8; g[0][-n:]=[(cx+p[0]*a,cy+p[1]*b_,cz+p[2]*c_) for p in g[0][-n:]]
            bl('c_%s_8'%b[1:],x_,y_,q_+.34*k,.21*k,.17*k,.40*k); bl('c_%s_7'%s[1:],x_,y_,q_+.92*k,.18*k,.17*k,.24*k); [bl('c_%s_7'%s[1:],x_+e*.13*k,y_,q_+1.10*k,.10*k,.08*k,.10*k) for e in(-1,1)]
        x_+=.72
# casino house
cx,cy=0,-60; W,Dp,Ht=30,15,8.5; WA='c_3a1a78_5'; GO='c_f0b43a_35'
F.box(WA,cx,cy,Z0-.3,W,Dp,Ht+.3); F.box(GO,cx,cy,Z0+Ht,W+.8,Dp+.8,.5); F.box(WA,cx,cy,Z0+Ht+.5,W-6,Dp-3,2.2); F.box(GO,cx,cy,Z0+Ht+2.7,W-5.4,Dp-2.4,.35)
z.lathe('c_f0b43a_25',cx,cy,[(5.4*math.cos(t)+.001,Z0+Ht+3+4.6*math.sin(t)) for t in np.linspace(0,1.57,9)],32); z.lathe('n_b04bff',cx,cy,[(5.6,Z0+Ht+3.05),(5.6,Z0+Ht+3.35)],32); F.tube(GO,cx,cy,Z0+Ht+7.5,.25,.04,2.4,8,0)
for i in range(8):
    x_=cx-W/2+2+i*(W-4)/7
    if abs(x_-cx)<3.2: continue
    z.column(x_,cy-Dp/2-1.5,Z0,6.6,.42,'c_efe6d6_4',GO); F.window(x_,cy-Dp/2-.02,Z0+1.4,-math.pi/2,1.5,3.6)
for sx in(-1,1): z.column(cx+sx*3.1,cy-Dp/2-3.6,Z0,6.6,.5,'c_efe6d6_4',GO)
F.box(GO,cx,cy-Dp/2-1.5,Z0+6.6,W+1,3.4,.45,solid=False); F.box('c_efe6d6_5',cx,cy-Dp/2-1.5,Z0+7.05,W+.6,3.,.5,solid=False); F.box(GO,cx,cy-Dp/2-3.0,Z0+6.6,8,3.2,.5,solid=False); F.box(WA,cx,cy-Dp/2-3.0,Z0+7.1,7.4,2.8,2.6,solid=False)
words('CASINO',cx,cy-Dp/2-4.46,Z0+8.4,2.1,0,'n_ffd76a',.08); [F.box('n_ff3ba8',cx,cy-Dp/2-4.45,Z0+q,7.0,.1,.10,solid=False) for q in(7.25,9.5)]
F.box('c_5a3414_4',cx,cy-Dp/2-.06,Z0,3.6,.2,4.6,solid=False); F.box(GO,cx,cy-Dp/2-.12,Z0,.1,.2,4.6,solid=False); [F.box(GO,cx+sx*1.95,cy-Dp/2-.1,Z0,.35,.4,5.,solid=False) for sx in(-1,1)]; F.box(GO,cx,cy-Dp/2-.1,Z0+4.7,4.2,.4,.4,solid=False)
F.box('c_a01828_9',cx,-83.5,Z0-.1,3.2,32,.13,solid=False)
for sx in(-1,1):
    for i in range(6): x_,y_=cx+sx*2.1,-72+-i*4.6; F.tube(GO,x_,y_,Z0,.05,.05,1.,8,0); z.ball(GO,x_,y_,Z0+1.05,.1,8); F.box('x',x_,y_,Z0,.2,.2,1.1,vis=False)
# fountain with an M, lamps, dock
z.lathe('c_efe6d6_5',0,0,[(1,0),(.9,0)],3) if 0 else None
for fx_ in(-22,22):
    z.lathe('c_efe6d6_5',fx_,-84,[(4.4,Z0-.1),(4.4,Z0+.75),(3.9,Z0+.75),(3.9,Z0+.1)],36,solid=True); z.lathe('c_efe6d6_5',fx_,-84,[(.7,Z0),(.5,Z0+1.2),(1.7,Z0+1.7),(1.7,Z0+1.85),(.4,Z0+1.8),(.3,Z0+2.8),(.01,Z0+2.9)],20,solid=True)
for i in range(18): F.box('wood',0,-113+i*.98,2.62,4.4,.9,.14)
for sx in(-2.1,2.1):
    for y_ in(-112,-106,-100): F.box('wood',sx,y_,-7,.24,.24,10.6)
LP=[(sx*q,y_) for sx in(-1,1) for q,y_ in((9,-90),(9,-78),(32,-76),(32,-46))]
for x_,y_ in LP: F.tube('c_2a2a30_55',x_,y_,Z0-.2,.10,.06,4.6,8,0); F.box('x',x_,y_,Z0,.25,.25,3,vis=False); z.ball('n_fff0c8',x_,y_,Z0+4.6,.28,10)
for i in range(0,NT,13):
    p=TRK[i]+NM[i]*(-1 if i%2 else 1)*13.; x_,y_=p;
    if TN[0]-3<i<TN[1]+3 or tdist(np.array([x_]),np.array([y_]))[0]<12: continue 
    if y_<-20 and -26<x_<42: continue
    q=h(x_,y_); F.tube('c_e8eef5_4',x_,y_,q-.2,.07,.05,5.2,8,1); F.box('x',x_,y_,q,.2,.2,2,vis=False); F.add('flag' if i%2 else 'c_ff8a2a_7',[(x_+.04+u*.24,y_+.07*math.sin(u*1.1),q+4.9-v*1.1) for u in range(8) for v in(0,1)],[(2*u,2*u+2,2*u+3,2*u+1) for u in range(7)],[(u/7,1-v) for u in range(8) for v in(0,1)])
for x_,y_,k in((-60,-60,2.2),(64,-62,2.6),(-112,-22,2.4),(116,-22,2.6),(40,70,3.4),(60,84,2.6),(-90,70,3.),(-88,30,2.4),(34,34,2.4)): z.rock(x_,y_,k)
z.keepout+=[(x_,y_,3) for x_,y_ in LP]+[(0,y_,7) for y_ in range(-112,-60,4)]+[(-22,-84,6),(22,-84,6)]
ok=lambda x,y:float(tdist(np.array([x]),np.array([y]))[0])>14.5 and not(abs(x)<44 and -76<y<-20)
z.plant('palm',70,(-146,146,-108,170),1.3,9,5.,1.,.4,ok=ok); z.plant('tree',70,(-118,124,4,150),2.6,22,4.6,1.,.6,ok=ok)
for sx in(-1,1): z.column(-33+sx*3.4,-30,Z0,5.2,.42,'c_efe6d6_4','c_f0b43a_35')
F.box('c_5b2cc4_5',-33,-30,Z0+5.2,8.6,.8,1.9,solid=False); F.box('c_f0b43a_35',-33,-30,Z0+7.1,8.9,1.,.18,solid=False); F.box('c_f0b43a_35',-33,-30,Z0+5.05,8.9,1.,.18,solid=False)
for s_ in(-1,1): words('RACE HERE',-33,-30+s_*.42,Z0+6.15,1.15,0 if s_<0 else math.pi,'n_fff4dc')
for i in range(10):
    for j in range(2): F.box('c_f2f2ee_6' if (i+j)%2 else 'c_101014_6',-36.15+i*.7,-30.35+j*.7,Z0-.02,.7,.7,.05,solid=False,skip=tuple('sewnb'))
z.keepout+=[(-33,-32,6),(-49,-27,8)]
GR=[al(-5-6.5*i,(-3 if i%2 else 3)) for i in range(6)]
W_=lambda i,o=0.,up=.1:[round(float(TRK[i%NT][0]+NM[i%NT][0]*o),2),round(float(TRK[i%NT][1]+NM[i%NT][1]*o),2),round(float(TZ[i%NT])+up,2)]
sf=lambda f:(SI+int(f*NT))%NT
z.place.update(track=[[round(float(a),2),round(float(b),2),round(float(c),2)] for (a,b),c in zip(TRK,TZ)],grid=[[round(x_,2),round(y_,2)] for x_,y_ in GR],start=[float(P0[0]),float(P0[1]),TA],si=SI,ramps=RMP,tunnel=list(TN),deck=[DK[0],DK[-1]],coins=[[0,-96,None],[-22,-78,None],[22,-78,None],[-36,-60,None],[36,-60,None],[8,-37,Z0+5.02],[-20,-27.4,None],[-40,-24,None],[40,-70,None],[14,-92,None],[-14,-92,None]],fount=[-22,22])
z.finish(lm=2048,split=3.)
