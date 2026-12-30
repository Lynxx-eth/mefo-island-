"""Volcano Cave: a lake under an open roof on one side, lava pouring from ledge to ledge on the other, a crystal cavern and two hidden rooms"""
from zone import *
HX,HY,HRX,HRY=-20,44,15,19   # the hole in the roof
def seg(X,Y,a,b):
    dx,dy=b[0]-a[0],b[1]-a[1]; t=np.clip(((X-a[0])*dx+(Y-a[1])*dy)/(dx*dx+dy*dy),0,1); return np.hypot(X-a[0]-dx*t,Y-a[1]-dy*t),t
def qmain(X,Y): return np.hypot(X/46,(Y-30)/44)
def rooms(X,Y):
    n=2.6*fbm(X/9,Y/9,4); d=(qmain(X,Y)-1)*44+n*1.3
    d=np.minimum(d,np.hypot(X-50,Y+12)-14+n*.8); d=np.minimum(d,seg(X,Y,(31,9),(44,-5))[0]-4.4+n*.4); d=np.minimum(d,seg(X,Y,(-16,-46),(-16,-4))[0]-6+n*.5)
    d=np.minimum(d,seg(X,Y,(-20,64),(-20,79))[0]-3.6+n*.2); d=np.minimum(d,np.hypot(X+20,Y-79)-6.8+n*.3); d=np.minimum(d,seg(X,Y,(58,-19),(67,-26))[0]-3.6+n*.2); return np.minimum(d,np.hypot(X-67,Y+26)-6+n*.3)
# lava: where it lies, height of its surface. each piece flows downhill, falls join them
FLOW=[[(22,64),(21.5,57),(20,52),(20,47.4)],[(20,44.8),(19.5,40),(17,34),(15.5,28.4)],[(19.5,40),(25,36),(28.5,31.5),(29,28.4)],[(15.5,25.8),(15,20),(14.6,15),(13.4,10.4)],[(29,25.8),(30,18),(28.5,10),(25,4.6)],[(24,2.2),(19,-1.8),(13,-3.6),(9.5,-3.4)]]
FZ=[15.55,9.5,9.5,4.1,4.1,2.0]; HW=[2.5,2.3,2.0,2.0,2.1,1.9]
def lava(X,Y):
    b=np.full(np.shape(X),99.); z=np.zeros(np.shape(X)); w=np.ones(np.shape(X))
    for P,h,k in zip(FLOW,FZ,HW):
        for a,c in zip(P,P[1:]): d=seg(X,Y,a,c)[0]-k; m=d<b; b=np.where(m,d,b); z=np.where(m,h,z)
    p=np.hypot((X-21.5)/1.1,Y-59)-5.2; m=p<b; b=np.where(m,p,b); z=np.where(m,FZ[0],z); p=np.hypot((X-20)/1.2,Y-39.5)-4.; m=p<b; return np.where(m,p,b),np.where(m,FZ[1],z)
def lake(X,Y): return np.minimum((np.hypot((X+17)/18,(Y-36)/21)-1)*18,(np.hypot(X/14,(Y-6)/10)-1)*10)+1.1*fbm(X/6,Y/6,3)
def ramp(X,Y,x,w,y0,y1,z0,z1,base):
    k=ss(np.abs(X-x),w+1.1,w)*((Y>y0-1.5)&(Y<y1+1.5)); return base*(1-k)+(z0+(z1-z0)*np.clip((Y-y0)/(y1-y0),0,1))*k
def H(X,Y):
    X=np.asarray(X,float); Y=np.asarray(Y,float); dw=rooms(X,Y); dl=lake(X,Y); d1=(qmain(X,Y)-1)*44; f=fbm(X/8,Y/8,4)
    z=2.9+.7*f; main=qmain(X,Y)<1.08
    rg=1.9*fbm(X/3.6+5,Y/3.6,4)+1.5*fbm(X/11+2,Y/11,3); e=lambda q,a: (.42*ss(q+rg,-1.5,-.8)+.58*ss(q+rg*.8,.5,1.2))*a
    L1=e(np.minimum(X-(9.4+1.6*np.sin(Y*.35)+f),Y-(3.2+1.3*np.sin(X*.4)+f)),1)*main; z=z*(1-L1)+(4.75+.35*f)*L1
    L2=e(np.minimum(X-(3.5+1.5*np.sin(Y*.4)),Y-(27.2+1.1*np.sin(X*.45+1)+f)),1)*main; z=z*(1-L2)+(10.2+.35*f)*L2
    L3=e(np.minimum(X+7,Y-(46.2+1.1*np.sin(X*.4+2)+f)),1)*main; z=z*(1-L3)+(16.2+.3*f)*L3
    z=np.where(dl<4.5,z*ss(dl,-1.,4.2)+(-5.6-.8*f)*(1-ss(dl,-9.5,3.6))*1.0+(1-ss(dl,-1.,4.2))*2.2*ss(dl,-9.5,3.6),z)*1.
    led=ss(d1,-8.2-1.2*f,-7.2-1.2*f)*ss(X,1,-3)*ss(Y,8,13)*main; zl=np.where(Y<53,3.0+13.2*np.clip((Y-13)/40,0,1),16.2); z=z*(1-led)+(zl+.15*f)*led
    z=ramp(X,Y,38.4,2.4,17,31,4.75,10.2,z); z=ramp(X,Y,33.2,2.2,36.5,50.5,10.2,16.2,z)
    # rooms beyond the main cave
    k=ss(seg(X,Y,(-20,65),(-20,79))[0],7.5,6)*(Y>63.5); z=z*(1-k)+16.2*k
    c,t=seg(X,Y,(33,7),(44,-5)); k=ss(c,5.5,4.2)*ss(t,.0,.12); z=z*(1-k)+(4.75-3.1*np.clip(t,0,1))*k; k=ss(np.minimum(np.hypot(X-50,Y+12)-14,seg(X,Y,(58,-19),(67,-26))[0]-6),2.5,.5)*(Y<1.5+.0*X)*(1-ss(c,5.5,4.2)*(t<.98)); z=z*(1-k)+(1.65+.35*f)*k; k=ss(np.hypot(X-67,Y+26),7.5,6.2); z=z*(1-k)+1.9*k
    k=ss(np.abs(X+16),8,6)*ss(Y,2,-6); z=z*(1-k)+(2.6+.15*f)*k; z=np.where(Y<-36,z*(1-ss(Y,-38,-47))+(-3.)*ss(Y,-38,-47),z)
    lv,lz=lava(X,Y); k=ss(lv,1.15,-.2); inb=(np.abs(z-lz)<3.2); z=np.where(inb,z*(1-k)+(lz-1.0)*k,z)
    wall=ss(dw,-.6,6.); flat=np.minimum(ss(dl,1,4),ss(lv,1,2.4)); return z+(1.8*wall**.5+40*wall**1.25)+.16*fbm(X/1.7,Y/1.7,4)*(.25+.75*wall)*np.maximum(flat,.3)
z=Zone('volcano',H,164,0,20,547,-9,46,full=True); z.gm=pbr('ground','#6f686b',.95); z.land(.50,cut=-99,keep=lambda x,y,q:(rooms(x,y)<7.5)|((np.abs(x+16)<18)&(y<-30))); z.rough(1.25)
F=z.F; h=z.h; r=random.Random(3); one=lambda f,x,y: float(np.asarray(f(np.array([x*1.]),np.array([y*1.])))[0])
# ---- the roof, open over the lake ----
xs=np.linspace(-56,80,236); ys=np.linspace(-50,92,246); XX,YY=np.meshgrid(xs,ys); q=qmain(XX,YY); nz=np.clip(fbm(XX/8,YY/8,5)+.1,0,1)**1.3
R=np.where(q<1,33-8*q**3,25-60*(q-1))-6.5*nz*(q<1.02)-1.6*np.abs(fbm(XX/3.4+9,YY/3.4,4))*(q<1.02)-1.2*fbm(XX/2.,YY/2.,3)*(q<1.02)
qc=np.hypot(XX-50,YY+12)/14; R=np.maximum(R,np.where(qc<1.1,13.5-5*qc**2.4-3*nz,8-30*(qc-1.1)))
def tube(a,b,w,top): d,_=seg(XX,YY,a,b); return top-(d/w)**2*2.6-np.maximum(d-w,0)*3
for a,b,w,t in(((31,9),(44,-5),4.6,8.6),((-16,-60),(-16,-2),6.4,11.),((-20,63),(-20,79),3.8,21.6),((-20,79),(-20,80),7,22.6),((58,-19),(67,-26),3.8,7.4),((67,-26),(67.5,-26),6.4,8.4)): R=np.maximum(R,tube(a,b,w,t)+.8*fbm(XX/4,YY/4,4))
rim=np.hypot((XX-HX)/HRX,(YY-HY)/HRY)*(1+.10*fbm(XX/6,YY/6,3)); hole=rim<1; R=R+1.6*np.exp(-((rim-1)/.12)**2)*0
i=np.arange(XX.size).reshape(XX.shape); fc=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4); hv=hole.ravel(); vis=(R>np.full(R.shape,1.))&(rooms(XX,YY)<9); vv=vis.ravel(); fc=fc[(~hv[fc].any(1))&vv[fc].any(1)]
V=np.stack([XX.ravel(),YY.ravel(),R.ravel()],-1); u,inv=np.unique(fc,return_inverse=True); V=V[u].tolist(); fc=inv.reshape(-1,4).tolist(); F.add('rock',V,[tuple(f) for f in fc],[(a,b) for a,b,_ in V],True); F.solid(V[:],[tuple(f) for f in fc])
Rf=lambda x,y: float(R[np.abs(ys-y).argmin(),np.abs(xs-x).argmin()])
# the thick broken edge of the hole
A=110; EV=[];EF=[];J=11
def rimk(c,s_):
    k=1.02
    for _ in range(12): x,y=HX+c*HRX*k,HY+s_*HRY*k; k+=.5*(1-float(np.hypot((x-HX)/HRX,(y-HY)/HRY)*(1+.10*one(lambda X,Y:fbm(X/6,Y/6,3),x,y))))
    return k
for j in range(J):
    for a in range(A):
        t=a/A*6.28318; c,s_=math.cos(t),math.sin(t); k=rimk(c,s_); g=max(0,j-4); kk=k+.10-.05*math.sin(min(j,4)/4*math.pi)+g*.055+.035*mn.noise(Vector((c*4,s_*4,j*.8))); x,y=HX+c*HRX*kk,HY+s_*HRY*kk; base=Rf(HX+c*HRX*(k+.12),HY+s_*HRY*(k+.12)); f_=mn.fractal(Vector((x*.35,y*.35,j*.5)),1,2,4); EV.append((x+.8*f_,y+.8*mn.noise(Vector((y*.5,x*.5,j))),base-1.0+min(j,4)*1.05+g*1.15+.9*f_))
for j in range(J-1):
    for a in range(A): EF.append((j*A+a,j*A+(a+1)%A,(j+1)*A+(a+1)%A,(j+1)*A+a)[::-1])
F.add('rock',EV,EF,[(0,0)]*len(EV),True); F.solid(EV,EF); EDGE=[EV[a] for a in range(A)]; LIP=EV[4*A:9*A]
def stal(x,y,z0,L,q,up=False):
    K=9;S=9;V=[];Fc=[]; bx,by=r.uniform(-.10,.10)*L,r.uniform(-.10,.10)*L
    for j in range(S+1):
        k=j/S; w0=q*(.95*(1-k)**1.1+1.5*max(0,1-k*4.5)**2)+.02
        for a in range(K): t=a/K*6.2832; w=w0*(1+.42*mn.noise(Vector((math.cos(t)*1.6,math.sin(t)*1.6+x,k*4+y)))+.18*math.sin(k*17+x)); V.append((x+math.cos(t)*w+bx*k*k,y+math.sin(t)*w+by*k*k,z0+(L*k if up else -L*k)))
    for j in range(S):
        for a in range(K): f=(j*K+a,j*K+(a+1)%K,(j+1)*K+(a+1)%K,(j+1)*K+a); Fc.append(f if up else f[::-1])
    F.add('rock',V,Fc,[(0,0)]*len(V),True)
    if up: F.solid(V,Fc)
onhole=lambda x,y,m: math.hypot((x-HX)/(HRX+m),(y-HY)/(HRY+m))<1
n=0
while n<64:
    x,y=r.uniform(-44,64),r.uniform(-26,72)
    if one(rooms,x,y)>-1.5 or onhole(x,y,2.5): continue
    top=Rf(x,y); lo=h(x,y) if one(lake,x,y)>0 else 0; gap=top-lo; L=min(r.uniform(1.6,7),gap-4.5); n+=1
    if L<1: continue
    stal(x,y,top+1.6,L+1.6,r.uniform(.6,1.4))
    for _ in range(r.randint(1,4)): a,d=r.random()*6.28,r.uniform(.9,2.4); x1,y1=x+math.cos(a)*d,y+math.sin(a)*d; stal(x1,y1,Rf(x1,y1)+1.4,1.4+L*r.uniform(.2,.6),r.uniform(.25,.6))
# ---- crossings ----
def slab(yb,xa,xb,w=1.7):
    K=14;S=24; ha,hb=h(xa,yb)-.05,h(xb,yb)-.05; V=[];Fc=[]; TP=lambda x:(lambda q: ha+(hb-ha)*q+.75*math.sin(math.pi*q))(max(0,min(1,(x-xa)/(xb-xa))))
    for j in range(S+1):
        t=j/S; x=xa-.8+(xb-xa+1.6)*t; top=TP(x); th=.8+1.1*abs(2*t-1)**2
        for a in range(K):
            q=a/K*6.2832; cy,cz=math.cos(q)*(w+.4),math.sin(q); e=mn.noise(Vector((x*.55,cy*.8+yb,cz*1.1)))*.55+mn.noise(Vector((x*1.6,cy*2+yb,cz*2.)))*.18; zz=top+min(cz,.12)/.12*.06 if cz>0 else top+cz*th*(1+e); V.append((x,yb+(cy*(1+.22*e) if abs(cy)>1. else cy)+.2*math.sin(x*.9),zz+(e*.05 if cz>0 else 0)))
    for j in range(S):
        for a in range(K): Fc.append((j*K+a,j*K+(a+1)%K,(j+1)*K+(a+1)%K,(j+1)*K+a))
    F.add('rock',V,Fc,[(0,0)]*len(V),True); P=[(xa+(xb-xa)*q/12,TP(xa+(xb-xa)*q/12)+.06) for q in range(13)]
    for (a,za),(b,zb) in zip(P,P[1:]): F.solid([(a,yb-w+.1,za),(b,yb-w+.1,zb),(b,yb+w-.1,zb),(a,yb+w-.1,za)],[(0,1,2,3)])
    z.keepout.append(((xa+xb)/2,yb,(xb-xa)/2+1.5))
SL=[(20,11.2,19.),(18,26.,34.),(31.5,12.4,20.4),(32.5,24.6,32.),(51,16.4,24.)]
for s_ in SL: slab(*s_)
def ropebridge(a,b,w=2.4,sag=1.25):
    dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy); an=math.atan2(dy,dx); px,py=-dy/L,dx/L; zz=lambda t:a[2]+(b[2]-a[2])*t-sag*4*t*(1-t); at=lambda t,o,k=0:(a[0]+dx*t+px*o,a[1]+dy*t+py*o,zz(t)+k); n=round(L/.46)
    def rope(P,q=.035):
        for p0,p1 in zip(P,P[1:]):
            for u,v in(((0,-q),(q,0)),((q,0),(0,q)),((0,q),(-q,0)),((-q,0),(0,-q))): F.quad('wood',[(p0[0]+px*u[0],p0[1]+py*u[0],p0[2]+u[1]),(p1[0]+px*u[0],p1[1]+py*u[0],p1[2]+u[1]),(p1[0]+px*v[0],p1[1]+py*v[0],p1[2]+v[1]),(p0[0]+px*v[0],p0[1]+py*v[0],p0[2]+v[1])],[(0,0),(1,0),(1,.05),(0,.05)],True)
    for i in range(n): x,y,k=at((i+.5)/n,r.uniform(-.06,.06)); F.box('wood',x,y,k-.09+r.uniform(-.015,.015),.37,w+r.uniform(-.12,.16),.09,an+r.uniform(-.035,.035),solid=False)
    m=24; T=[i/m for i in range(m+1)]
    for t0,t1 in zip(T,T[1:]):
        F.solid([at(t0,-w/2),at(t1,-w/2),at(t1,w/2),at(t0,w/2)],[(0,1,2,3)])
        for o in(-1,1): F.solid([at(t0,o*w/2,-.2),at(t1,o*w/2,-.2),at(t1,o*w/2,1.15),at(t0,o*w/2,1.15)],[(0,1,2,3)])
    G=8; drp=lambda t:1.05-.20*math.sin(math.pi*((t*G)%1))
    for o in(-1,1):
        for hh in(0,.42): rope([at(i/64,o*(w/2-.03),drp(i/64)-hh*1.) for i in range(65)],.036 if hh==0 else .024)
        for i in range(G+1): x,y,k=at(i/G,o*(w/2)); F.tube('wood',x,y,k-.45,.085,.07,1.62,8,1)
        for i in range(33): t=i/32; x,y,k=at(t,o*(w/2-.03)); F.box('wood',x,y,k-.05,.03,.03,drp(t)+.05,an,solid=False)
        for t in(-.02,1.02): x,y,k=at(t,o*(w/2+.10)); F.tube('wood',x,y,k-1.6,.19,.15,3.4,10,1); F.tube('trim',x,y,k-1.7,.42,.30,1.75,9,1); F.box('x',x,y,k-1.6,.34,.34,3.4,an,vis=False)
    z.keepout+=[(a[0],a[1],3.5),(b[0],b[1],3.5)]
BA=(-15.6,6.2); BB=(9.6,18.6)
for k in range(12):
    if h(*BA)>2.2: break
    BA=(BA[0]-.6,BA[1]-.2)
for k in range(10):
    if h(*BB)>4.2: break
    BB=(BB[0]+.35,BB[1]+.17)
print('bridge ends',BA,h(*BA),BB,h(*BB)); ropebridge((*BA,h(*BA)+.16),(*BB,h(*BB)+.16))
# ---- crystals ----
c=z.model('stylized_crystal',4.6,(50,-14,h(50,-14)-.3),.3,axis='z'); C0=(50,-14,h(50,-14)-.3); CR=[(50,-14,1.)]
for x,y,k,a in((41,-19,1.5,1),(58,-6,1.7,2),(57,-21,.9,4),(44,-3.5,.7,.3),(61,-13,1.1,5),(46,-24,1.0,.6),(52,1,.8,2),(39,-10,.8,3.3),(-21,-1,1.05,.5),(-25.5,3,.6,2),(24,19,.62,3),(21,13.5,.5,1),(7,38,.95,5),(9,42.5,.55,2.2),(37,22,.45,1.4),(-1.5,58,.8,.4),(-42,37,.6,3),(-24,75.5,.5,1),(-15.6,82,.6,2.2),(28,42.4,.6,2),(-35,-.5,.9,1.9)):
    if one(lava,x,y) if False else float(lava(np.array([x*1.]),np.array([y*1.]))[0][0])<1.4*k or one(rooms,x,y)>0: print('crystal skipped',x,y); continue
    z.copy(c,(x,y,h(x,y)-.3),a,k,C0); CR.append((x,y,k))
for x,y,k,a in((47,-9,.9,1),(55,-15,1.2,2),(51,-20,.7,3),(58,-10,.6,4),(43,-14,.8,5)): # and hanging from the cavern roof
    q=z.copy(c,(0,0,0),a,k,C0,solid=False); q.data.transform(Matrix.Translation((x,y,Rf(x,y)+.4))@Matrix.Rotation(math.pi,4,'X')); q.data.update()
ch=z.model('chest__fantasy',2.3,(-20,81.5,h(-20,81.5)),0,frame=125); z.copy(ch,(68.6,-27.4,h(68.6,-27.4)),-.9,1.,(-20,81.5,h(-20,81.5)))
def pile(x,y,k): # heaps of gold
    g=h(x,y); z.lathe('gold',x,y,[(1.5*k,g-.05),(1.2*k,g+.18*k),(.7*k,g+.5*k),(.25*k,g+.72*k),(.001,g+.76*k)],16,sm=False)
    for _ in range(int(46*k)): a,d=r.random()*6.28,(r.random()**.6)*2.1*k; F.tube('gold',x+math.cos(a)*d,y+math.sin(a)*d,max(h(x+math.cos(a)*d,y+math.sin(a)*d),g+.72*k*max(0,1-d/(1.45*k))**1.2)+.0,.13,.13,.05,10,1,solid=False)
for p in((-23.4,82.,1.),(-16.8,80.6,.8),(-22.4,78.4,.5),(66.,-29.,.9),(70.4,-24.6,.8),(65,-24.4,.45)): pile(*p)
# ---- rocks, torches, dock ----
for x,y,k in((-9.5,-1.5,1.6),(-23,12,1.3),(6,-5.5,1.2),(12,-7,1.7),(-32,8,2.1),(-2,24.5,1.9),(-6,45,1.7),(-27,28,1.4),(20.5,24,1.1),(34.5,12.6,1.4),(9,31.5,1.3),(34,33,1.2),(29.6,48.4,1.1),(11,57,1.5),(3,51,1.2),(-10,69,1.2),(-38,56,1.2),(8,8.3,1.2),(33,58,1.4)): z.rock(x,y,k,z=None if one(lake,x,y)>0 else h(x,y))
T_=[(-20.6,-12),(-11.4,-12),(-20.6,-28),(-11.4,-28),(7.6,22),(36,15.6),(42.4,32),(30.6,52),(-4,63),(-17.3,72),(-22.7,72),(36.4,7.6),(39.6,-3.4)]
for x,y in T_:
    if float(lava(np.array([x*1.]),np.array([y*1.]))[0][0])<.8: print('torch skipped',x,y); continue
    g=h(x,y); F.box('iron',x,y,g-.2,.12,.12,1.9,solid=False); F.tube('iron',x,y,g+1.55,.10,.20,.25,8,1); F.torch.append((x,y,g+1.85)); F.box('iron',x,y,g,.2,.2,1.8,vis=False)
[F.box('wood',-16,-47.5+i*.62,1.05,3.2,.56,.20) for i in range(20)]; [F.box('wood',-16+sx*1.5,-47+i*3.6,-3,.2,.2,4.9) for sx in(-1,1) for i in range(4)]
F.solid([(-17.6,-36.,1.2),(-14.4,-36.,1.2),(-14.4,-33.,2.75),(-17.6,-33.,2.75)],[(0,1,2,3)]); [F.box('wood',-16,-35.8+i*.6,1.25+i*.30,3.2,.6,.16) for i in range(5)]
KP=lambda x,y,q: one(lake,x,y)<-3 or float(lava(np.array([x*1.]),np.array([y*1.]))[0][0])<q*.9+.3 or abs(x+16)<6 and y<4 or seg(x,y,(31,9),(44,-5))[0]<4.4+q or any(abs(x-a)<3.4+q and b0-3<y<b1+3 for a,b0,b1 in((38.4,17,31),(33.2,36.5,50.5))) or any(math.hypot(x-m[0],y-m[1])<m[2]+q*.7 for m in z.keepout) or any(math.hypot(x-c0[0],y-c0[1])<2.2*c0[2]+q for c0 in CR)
for _ in range(6000):
    if len(z.rocks)>150: break
    x,y=r.uniform(-40,44),r.uniform(-6,64); q=r.uniform(.5,1.9); sl=z.slope(x,y)
    if one(rooms,x,y)>-1 or not(sl>1.1 or -2<one(lake,x,y)<2.4) or KP(x,y,q) or x<-30 and y>8 or y>61 and x<0: continue
    lo=min(h(x+a,y+b) for a in(-q,q) for b in(-q,q)); z.rock(x,y,q,.0,(1,1,r.uniform(.8,1.5)),z=lo+q*.35 if sl>1.1 else None,solid=sl<1.1)
for _ in range(900):
    x,y=r.uniform(-46,66),r.uniform(-32,74); d=one(rooms,x,y); q=r.uniform(.9,2.6)
    if len(z.rocks)>190: break
    if not -5.5<d<-.2 or one(lake,x,y)<2 or float(lava(np.array([x*1.]),np.array([y*1.]))[0][0])<q+1 or abs(x+16)<7.5 and y<2 or seg(x,y,(31,9),(44,-5))[0]<4.6 or y>60 and x<-2 or x<-28 and y>10 or any(abs(x-a)<4.8 and b0-3<y<b1+3 for a,b0,b1 in((38.4,17,31),(33.2,36.5,50.5))) or any(math.hypot(x-m[0],y-m[1])<m[2]+q*.8 for m in z.keepout) or any(math.hypot(x-c0[0],y-c0[1])<2.6*c0[2]+q for c0 in CR) or x>60: continue
    z.rock(x,y,q,.0,(1,1,r.uniform(.7,1.3)))
# ---- green things where the daylight falls ----
fern=[];vine=[]
for _ in range(9000):
    if len(fern)>=330: break
    x,y=r.uniform(-45,12),r.uniform(-8,66); g=h(x,y); day=math.exp(-(max(0,math.hypot((x-HX)/1.1,y-HY)-16)/17)**2)
    if g<.35 or r.random()>day+.12 or one(rooms,x,y)>-.3 or z.slope(x,y)>1.0 or math.hypot(x-BA[0],y-BA[1])<2.4 or abs(x+16)<2.6 and y<4 or float(lava(np.array([x*1.]),np.array([y*1.]))[0][0])<3 or any(math.hypot(x-a[0],y-a[1])<.75 for a in fern): continue
    if one(lambda X,Y:(qmain(X,Y)-1)*44,x,y)>-7.6 and y>12 and one(rooms,x,y)<-2.6: continue # keep the high path clear
    fern.append([round(x,2),round(y,2),round(g-.05,2),round(r.uniform(.7,1.7),2),round(.35+.75*day,2)])
for x,y,k in LIP:
    if r.random()<.55: fern.append([round(x,2),round(y,2),round(k-.1,2),round(r.uniform(.9,2.1),2),1.05])
for a in range(0,A):
    x,y,k=EDGE[a]
    if r.random()<.80: vine.append([round(x,2),round(y,2),round(k+.6,2),round(r.uniform(3,13),1),1.05])
for _ in range(4000):
    if len(vine)>=150: break
    x,y=r.uniform(-44,14),r.uniform(0,68); day=math.exp(-(max(0,math.hypot((x-HX)/1.1,y-HY)-16)/15)**2)
    if onhole(x,y,.5) or r.random()>day or one(rooms,x,y)>-.8: continue
    vine.append([round(x,2),round(y,2),round(Rf(x,y)+.4,2),round(r.uniform(2,8),1),round(.35+.6*day,2)])
for a in(8,19,33,47,58,71,83,97): x,y,k=EV[7*A+a]; z.TR['palm'].append((round(x,2),round(y,2),round(k-.3,2),round(r.random()*6.28,2),round(r.uniform(.7,1.05),2)))
z.plant('palm',14,(-36,-19,8,22),2.2,5.4,3.0,1.0,ok=lambda x,y:one(lake,x,y)>2 and abs(x+16)>3.4 and one(rooms,x,y)<-2.5 and math.hypot(x-BA[0],y-BA[1])>4)
z.place.update(ferns=fern,vines=vine,flow=[[[x,y] for x,y in P] for P in FLOW],flowz=FZ,floww=HW,falls=[[-20,61.6,7.4,2.2,Rf(-20,64.5)+.3,0.]],crystals=[[x,y,round(h(x,y),2),k] for x,y,k in CR],bridge=[*BA,*BB])
print('ferns',len(fern),'vines',len(vine),'rocks',len(z.rocks),'fall top',Rf(-20,64.5))
for n_,(x,y) in dict(entrance=(-16,-20),bank=(-20,2),l1mid=(22,16),l1east=(36,14),l2=(36,34),l2west=(8,34),l3east=(31,55),l3west=(6,56),high=(-20,66),room=(-20,76),west=(-41.5,34),cavern=(48,-8),cache=(66,-25)).items(): print(n_,x,y,round(h(x,y),2))
def lights():
    w=D.worlds.new('w'); bpy.context.scene.world=w; n=N('',w); n.surf(n.a('Background',{0:(.075,.055,.085,1),1:1.0}).outputs[0])
    for P,zz in zip(FLOW,FZ):
        for (x0,y0),(x1,y1) in zip(P,P[1:]):
            for t in(.25,.75): light('POINT',(x0+(x1-x0)*t,y0+(y1-y0)*t,zz+1.0),330,'#ff6a26',1.2)
    light('POINT',(22,59,18.5),2000,'#ff6a26',3); light('AREA',(22,63.5,24),5200,'#ff7430',6,target=(18,40,14)); light('POINT',(20,39,12.5),900,'#ff6a26',2); light('AREA',(20,52,17.5),1900,'#ff7a3c',9,target=(20,50,40)); light('AREA',(22,20,7),1400,'#ff8a50',12,target=(20,22,40)); light('AREA',(-12,8,9),1700,'#8fb6ff',14,target=(-10,6,40))
    light('SPOT',(-38,8,92),680000,'#ffeccf',2.2,target=(-15,44,2),spot_size=math.radians(24),spot_blend=.5); light('AREA',(HX,HY,34),21000,'#a9d2ff',24,target=(HX,HY-4,0))
    light('AREA',(-16,-50,8),4200,'#cfe6ff',12,target=(-16,-20,3)); light('AREA',(-16,2,17),900,'#bcd8ff',16,target=(-14,4,0))
    for x,y,k in CR:
        cav=x>38 and y<4; light('POINT',(x,y-1.0*k,h(x,y)+2.4*k),(560 if cav else 260)*k*k+90,'#a34bff' if int(x)%3 else '#5f6bff',.8)
    for x,y in((47,-9),(55,-15),(58,-10)): light('POINT',(x,y,Rf(x,y)-3.4),620,'#8a5bff',.8)
    light('POINT',(-20,78.5,20.2),900,'#ffc870',.7); light('POINT',(-20,71,20),260,'#ffb060',.6); light('POINT',(66.5,-26,6.2),700,'#ffc870',.7)
    for x,y,q in F.torch: light('POINT',(x,y,q+.2),70,'#ff9a48',.15)
z.finish(False,lm=2048,split=99,fullspp=26,lights=lights)
