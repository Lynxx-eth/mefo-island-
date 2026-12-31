"""Blossom Valley: a mountain lake garden. Pier, red gates, lake with a pavilion, tea house, bamboo, the thousand steps, the pagoda"""
from zone import *; from extra import *
def ell(X,Y,cx,cy,rx,ry): return np.hypot((X-cx)/rx,(Y-cy)/ry)
ISL=[(0,2,9.5,8.5),(-19,-7,4.6,4.0),(20,9,4.2,4.6)]
STEP=[(0,34,2.6),(0,41,2.6),(-13,47,6.5),(-13,53,8.0),(6,59,15),(6,64,16.),(0,70,22.5),(0,78,23)] # the way up: x, north, height
def seg(X,Y,a,b):
    p,q=b[0]-a[0],b[1]-a[1]; u=np.clip(((X-a[0])*p+(Y-a[1])*q)/(p*p+q*q),0,1); return np.hypot(X-a[0]-p*u,Y-a[1]-q*u),a[2]+(b[2]-a[2])*u
def H(X,Y):
    X=np.asarray(X,float); Y=np.asarray(Y,float); a=np.arctan2(Y-6,X); r=np.hypot(X,(Y-8)*.94)/(1+.06*np.sin(a*3+.6)+.05*np.sin(a*5+2)+.05*fbm(X/11,Y/11,3)); n=fbm(X/9,Y/9,4)
    b=2.0+.55*n+ss(np.abs(X),34,70)*(5+7*fbm(X/16+2,Y/16,4)); up=ss(Y+.10*np.abs(X)+3*fbm(X/10,Y/10+4,3),40,44)*4.6+ss(Y+5*fbm(X/12+1,Y/12,3),52,56)*7.4+ss(Y+4*fbm(X/12,Y/12+7,3),64.5,68)*7.6; b=b+up*(1-.35*ss(np.abs(X),40,74))
    top=ss(ell(X,Y,0,79,19,12.5),1.10,.96); b=b*(1-top)+23.*top
    pk=ss(np.hypot(X*.8,Y-112),46,8)*ss(Y,86,104)*(18+30*np.abs(fbm(X/12,Y/12+3,5))); b=b+pk
    l=ell(X,Y,0,1,34+3*np.sin(a*4),23+2*np.sin(a*3+1)); lk=ss(l,1.06,.90); bed=-3.4+.4*n; b=b*(1-lk)+bed*lk
    for cx,cy,rx,ry in ISL: k=ss(ell(X,Y,cx,cy,rx,ry),1.22,.86); b=np.maximum(b,-3.4+(1.45+.18*n+3.4)*k)
    for p,q in zip(STEP,STEP[1:]): d,h_=seg(X,Y,p,q); g=ss(d,4.2,2.3); b=b*(1-g)+h_*g
    st=ss(np.hypot(X-27,Y-(50+0)),6.5,3.5)*ss(Y,47.5,49.5); b=b*(1-st)+11.2*st # the stream above the big fall
    te=ss(np.maximum(np.abs(X+31)/8.5,np.abs(Y+24)/7.5),1.35,1.02); b=b*(1-te)+2.9*te
    sh=ss(r,104,82); south=ss(-Y,96,78); sh=np.minimum(sh,south); return -7+(b+7)*sh
z=Zone('bloom',H,248,0,12,497,-8,70); z.land(.44,cut=-7.02); z.rough(1.2,scale=.27,out=.2); F=z.F; h=z.h; r=random.Random(31); RD='c_8d2318_5'; WD='c_3a2418_7'; WH='c_efe6d4_8'; PA='n_ffd9a0'; S_='stone'; T_='trim'
# ---- a curved roof with lifted corners ----
def roof(x,y,q,w,d,hh,lift=.55,top=.0,a=0,m='roof',N=9):
    V=[];U=[];Fc=[]; ca,sa=math.cos(a),math.sin(a)
    for s in range(4):
        L,Dp=(w,d) if s%2==0 else (d,w); b=len(V)
        for j in range(N+1):
            t=j/N; k=1-(1-top)*t; zz=hh*(t**1.55)
            for i in range(N+1):
                u=i/N*2-1; px,py=u*L/2*k,-Dp/2*k; c=lift*(abs(u)**3.2)*(1-t)**2.2; zq=zz+c; 
                X,Y=[(px,py),(-py,px),(-px,-py),(py,-px)][s]; V.append((x+ca*X-sa*Y,y+sa*X+ca*Y,q+zq)); U.append((u*L/2*k,math.hypot(Dp/2*(1-k),zz)))
        for j in range(N):
            for i in range(N): o=b+j*(N+1)+i; Fc.append((o,o+1,o+N+2,o+N+1))
    F.add(m,V,Fc,U,True); F.add(WD,[(p[0],p[1],p[2]-.16) for p in V],[f[::-1] for f in Fc],U,True)
    E=[]; 
    for s in range(4):
        L,Dp=(w,d) if s%2==0 else (d,w)
        for i in range(N+1): u=i/N*2-1; px,py=u*L/2,-Dp/2; X,Y=[(px,py),(-py,px),(-px,-py),(py,-px)][s]; E.append((x+ca*X-sa*Y,y+sa*X+ca*Y,q+lift*abs(u)**3.2-.07))
    loft(z,RD,E+[E[0]],[(.07,.11)]*(len(E)+1),K=6,smooth=False,cap=False)
    for sx in(-1,1):
        for sy in(-1,1): P_=[(1-(1-top)*t,hh*t**1.55+lift*(1-t)**2.2) for t in(0,.25,.5,.75,1)]; loft(z,m,[(x+ca*sx*w/2*k-sa*sy*d/2*k,y+sa*sx*w/2*k+ca*sy*d/2*k,q+zz+.07) for k,zz in P_],[(.10,.12)]*5,K=6)
def posts(x,y,q,w,d,hh,nx,ny,m=RD,rr=.15):
    for i in range(nx+1):
        for j in range(ny+1):
            if 0<i<nx and 0<j<ny: continue
            F.tube(m,x-w/2+w*i/nx,y-d/2+d*j/ny,q,rr,rr*.94,hh,10,1,solid=True); F.tube(S_,x-w/2+w*i/nx,y-d/2+d*j/ny,q-.05,rr*1.7,rr*1.5,.16,10,1)
def lamp(x,y,k=1.,q=None):
    q=h(x,y)-.06 if q is None else q; z.lathe(T_,x,y,[(.34*k,q),(.34*k,q+.14*k),(.15*k,q+.22*k),(.13*k,q+.82*k),(.32*k,q+.95*k),(.34*k,q+1.05*k)],8,sm=False); F.box(PA,x,y,q+1.08*k,.30*k,.30*k,.26*k,solid=False); [F.box(T_,x+sx*.19*k,y+sy*.19*k,q+1.05*k,.08*k,.08*k,.32*k,solid=False) for sx in(-1,1) for sy in(-1,1)]; z.lathe(T_,x,y,[(.50*k,q+1.40*k),(.44*k,q+1.46*k),(.20*k,q+1.66*k),(.07*k,q+1.74*k),(.09*k,q+1.84*k),(.01,q+1.96*k)],8,sm=False); F.box('x',x,y,q,.5*k,.5*k,1.9*k,vis=False); z.keepout.append((x,y,.8))
def gate(x,y,w,hh,a=0,q=None):
    q=h(x,y)-.1 if q is None else q; ca,sa=math.cos(a),math.sin(a); at=lambda u,t:(x+ca*u,y+sa*u,q+t)
    for s in(-1,1): u=at(s*w/2,0); F.tube(RD,*u,.25*hh/5,.20*hh/5,hh,14,1,solid=True); F.tube('c_1c1714_7',*u,.31*hh/5,.29*hh/5,.5,14,1)
    loft(z,'c_1c1714_7',[at((i/8-.5)*w*1.62,hh+.16+.42*(abs(i/8-.5)*2)**2.4) for i in range(9)],[(.30,.13)]*9,K=6,smooth=False); loft(z,RD,[at((i/8-.5)*w*1.54,hh-.14+.38*(abs(i/8-.5)*2)**2.4) for i in range(9)],[(.20,.17)]*9,K=6,smooth=False); F.box(RD,x,y,q+hh*.80,w*1.28,.20,.30,a,solid=False); F.box(RD,x,y,q+hh*.80+.3,.34,.22,hh*.20-.35,a,solid=False); z.keepout.append((x,y,w*.7))
# ---- pier and the row of gates ----
for i in range(30): y=-74-i*.55; F.box('wood',r.uniform(-.05,.05),y,1.35+r.uniform(-.015,.015),2.8+r.uniform(-.12,.16),.5,.12,r.uniform(-.02,.02),solid=False)
F.box('x',0,-82,1.0,2.8,17.5,.46,vis=False); [F.tube('wood',s*1.45,y,-7,.15,.13,9.1,8,1) for y in(-75,-79,-83,-87,-90) for s in(-1,1)]; z.keepout.append((0,-80,4))
gate(0,-66,5.4,6.2)
for i in range(9): gate(0,-57+i*3.1,3.5,4.0)
for y in(-70,-61,-50,-38): [lamp(s*3.6,y) for s in(-1,1)]
# ---- the lake: red bridges, stepping stones, the pavilion ----
z.bridge((0,-26.5,h(0,-26.5)+.12),(0,-6.0,1.75),3.0,2.4,slab='wood',rail=RD); z.bridge((0,10.6,1.75),(0,29.5,h(0,29.5)+.12),3.0,2.2,slab='wood',rail=RD); z.keepout+=[(0,-26,4),(0,29,4)]
for i in range(9): t=i/8; x,y=-9.5-t*6,-1-t*4.6+math.sin(t*9)*.5; F.tube(S_,x,y,-3.4,.75,.62+.1*r.random(),3.72,9,1,solid=True)
for i in range(9): t=i/8; x,y=9.8+t*6.6,4+t*3.6+math.sin(t*8)*.5; F.tube(S_,x,y,-3.4,.75,.62+.1*r.random(),3.72,9,1,solid=True)
px,py=0,2.2; q=1.55; F.box(S_,px,py,q-1.6,9.4,9.4,1.75); F.box(T_,px,py,q+.13,9.7,9.7,.12); F.box('wood',px,py,q+.25,9.0,9.0,.06,solid=False); posts(px,py,q+.28,7.6,7.6,3.5,3,3)
for s in(-1,1):
    for u in(-2.53,2.53): F.box(RD,px+s*3.8,py+u,q+1.05,.10,2.4,.10,solid=False); F.box(RD,px+s*3.8,py+u,q+.62,.07,2.4,.07,solid=False); F.box('x',px+s*3.8,py+u,q+.2,.14,2.4,1.1,vis=False); F.box(RD,px+u,py+s*3.8,q+1.05,2.4,.10,.10,solid=False); F.box('x',px+u,py+s*3.8,q+.2,2.4,.14,1.1,vis=False)
for e in(3.8,-3.8): F.box(RD,px,py+e,q+3.62,8.2,.26,.34,solid=False); F.box(RD,px+e,py,q+3.62,.26,8.2,.34,solid=False)
roof(px,py,q+3.9,11.4,11.4,1.6,.7,top=.46); F.box(RD,px,py,q+5.4,4.2,4.2,1.3,solid=False); roof(px,py,q+6.55,7.4,7.4,2.6,.6,top=.02); z.lathe('gold',px,py,[(.34,q+9.0),(.30,q+9.2),(.12,q+9.3),(.26,q+9.6),(.30,q+9.8),(.06,q+10.1),(.01,q+10.7)],14); z.keepout.append((0,2,8))
F.tube('gold',px,py,q+2.0,.02,.02,1.6,6,0); z.lathe('gold',px,py,[(.42,q+1.2),(.40,q+1.3),(.33,q+1.75),(.24,q+2.0),(.02,q+2.08)],20) 
for cx,cy,_,_ in ISL[1:]: lamp(cx,cy,1.35)
# ---- tea house ----
tx,ty=-31,-24; q=2.9; F.box(S_,tx,ty,q-1.2,13,11,1.45); F.box('wood',tx,ty,q+.25,12.4,10.4,.30); posts(tx,ty,q+.55,11.6,9.6,2.9,4,3,WD,.12)
hollow(F,WH,tx-4.4,tx+4.4,ty-3.4,ty+3.4,q+.55,2.9,[(tx-4.25,tx+4.25,ty-3.25,ty+3.25),(tx+2,tx+9,ty-1.4,ty+1.4)]); 
for i in range(4): x=tx-3.3+i*2.2; [F.box(PA,x,ty+s*3.43,q+1.0,1.8,.03,2.0,solid=False) for s in(-1,1)]; [[F.box(WD,x+e*.45,ty+s*3.47,q+1.0,.05,.05,2.0,solid=False) for e in(-2,-1,0,1,2)] for s in(-1,1)]; [[F.box(WD,x,ty+s*3.47,q+1.0+e*.5,1.85,.05,.05,solid=False) for e in range(5)] for s in(-1,1)]
F.box('c_9a8a4c_9',tx,ty,q+.55,8.4,6.4,.05,solid=False); F.box(WD,tx,ty,q+.6,1.8,1.1,.38); [F.box('c_7a1f2a_9',tx+a_,ty+b_,q+.6,.7,.7,.12,solid=False) for a_,b_ in((-1.5,0),(1.5,0),(0,1.1),(0,-1.1))]; z.lathe('c_2f4a4a_4',tx,ty,[(.0,q+.98),(.13,q+.99),(.17,q+1.08),(.12,q+1.17),(.03,q+1.2)],16)
roof(tx,ty,q+3.4,15.4,13.2,3.6,.62,top=.30); roof(tx,ty,q+6.3,6.4,5.4,1.7,.4,top=.04); [F.box(S_,tx+7.0+i*.42,ty,q+.38-i*.2-1.,.42,3,1.0) for i in range(3)]; z.keepout.append((tx,ty,10)); lamp(tx+9.4,ty+3.2); lamp(tx+9.4,ty-3.2)
# ---- the thousand steps ----
for p,qq in zip(STEP,STEP[1:]):
    L=math.hypot(qq[0]-p[0],qq[1]-p[1]); a=math.atan2(qq[1]-p[1],qq[0]-p[0]); up=qq[2]-p[2]; n=max(2,round(abs(up)/.19)) if up>1.2 else 0
    if n:
        for i in range(n): t=(i+.5)/n; F.box(T_,p[0]+(qq[0]-p[0])*t,p[1]+(qq[1]-p[1])*t,p[2]+up*(i+1)/n-.9,L/n+.03,3.3,.98,a)
        for s in(-1,1): 
            for i in range(0,n,3): t=(i+.5)/n; F.box(S_,p[0]+(qq[0]-p[0])*t-math.sin(a)*1.9*s,p[1]+(qq[1]-p[1])*t+math.cos(a)*1.9*s,p[2]+up*(i+1)/n-.8,L/n*3.05,.42,1.25,a)
    for s in(-1,1): lamp(p[0]-math.sin(a)*2.9*s,p[1]+math.cos(a)*2.9*s,.95) if n else None
gate(-13,50,3.8,4.4,math.pi/2*0); gate(6,61.6,3.8,4.4); gate(0,72.6,4.6,5.2)
# ---- the pagoda ----
gx,gy=0,82; q=23.; F.box(S_,gx,gy,q-3,15.5,15.5,3.9); F.box(T_,gx,gy,q+.9,15.9,15.9,.16); [F.box(T_,gx,gy-7.75-.36*(i+.5),q-1+(1.0-.2*(i+1)),4.4,.37,1.0) for i in range(4)]
W=9.6; zz=q+1.06; hs=[4.3,3.5,3.2,3.0,2.8]
for lv in range(5):
    w=W-lv*1.28; hh=hs[lv]; hollow(F,WH,gx-w/2,gx+w/2,gy-w/2,gy+w/2,zz,hh,[(gx-w/2+.3,gx+w/2-.3,gy-w/2+.3,gy+w/2-.3)]+([(gx-1.3,gx+1.3,gy-w/2-1,gy-w/2+1)] if lv==0 else []),solid=lv==0) if lv==0 else F.box(WH,gx,gy,zz,w,w,hh)
    n=4 if lv<3 else 3
    for i in range(n+1):
        u=-w/2+w*i/n
        for s in(-1,1): F.box(RD,gx+u,gy+s*w/2,zz,.30,.30,hh,solid=False); F.box(RD,gx+s*w/2,gy+u,zz,.30,.30,hh,solid=False)
    for s in(-1,1):
        for t_ in(.35,hh*.52,hh-.3): lv==0 and s<0 and t_<hh-.4 or F.box(RD,gx,gy+s*w/2,zz+t_,w,.22,.16,solid=False); F.box(RD,gx+s*w/2,gy,zz+t_,.22,w,.16,solid=False)
        for i in range(n):
            u=-w/2+w*(i+.5)/n
            if not(lv==0 and s<0 and abs(u)<1.6): F.box(PA,gx+u,gy+s*(w/2+.02),zz+hh*.56,w/n*.52,.05,hh*.30,solid=False); F.box(WD,gx+u,gy+s*(w/2+.05),zz+hh*.56,.05,.05,hh*.30,solid=False)
            F.box(PA,gx+s*(w/2+.02),gy+u,zz+hh*.56,.05,w/n*.52,hh*.30,solid=False); F.box(WD,gx+s*(w/2+.05),gy+u,zz+hh*.56,.05,.05,hh*.30,solid=False)
    if lv==0: F.box('wood',gx,gy,zz-.02,w-.5,w-.5,.06,solid=False); F.box(WH,gx,gy,zz+hh-.2,w-.4,w-.4,.2,solid=False)
    zz+=hh; F.box(WD,gx,gy,zz-.1,w+.9,w+.9,.22,solid=False); [F.box(WD,gx+(i-4)*(w+1.6)/8,gy,zz+.1,.16,w+2.6,.16,solid=False) for i in range(9)]; roof(gx,gy,zz+.24,w+4.6-lv*.2,w+4.6-lv*.2,1.55 if lv<4 else 3.3,.75,top=(w-1.28)/(w+4.6-lv*.2) if lv<4 else .03); zz+=1.62
    if lv<4: ww=w-1.28+1.5; [F.box(RD,gx,gy+s*ww/2,zz+.62,ww,.08,.09,solid=False) for s in(-1,1)]; [F.box(RD,gx+s*ww/2,gy,zz+.62,.08,ww,.09,solid=False) for s in(-1,1)]
    for sx in(-1,1):
        for sy in(-1,1): e=(w+4.4-lv*.2)/2; F.tube('gold',gx+sx*e,gy+sy*e,zz-1.62+.35,.015,.015,.5,5,0); z.lathe('gold',gx+sx*e,gy+sy*e,[(.13,zz-1.62+.05),(.10,zz-1.62+.22),(.02,zz-1.62+.36)],10)
zz+=1.75; F.tube('gold',gx,gy,zz-.5,.10,.05,6.2,10,1); [z.lathe('gold',gx,gy,[(.10,zz+.5+i*.55),(.55-.045*i,zz+.55+i*.55),(.55-.045*i,zz+.63+i*.55),(.10,zz+.68+i*.55)],20) for i in range(8)]; z.ball('gold',gx,gy,zz+5.6,.26,14); z.keepout.append((gx,gy,12))
# inside: a great bronze bell
F.tube('wood',gx,gy,q+4.6,.10,.10,.8,8,0); z.lathe('c_5d4a2c_57',gx,gy,[(.95,q+1.75),(.98,q+1.85),(.90,q+2.4),(.82,q+3.3),(.70,q+4.0),(.40,q+4.45),(.10,q+4.6)],36); z.lathe('c_5d4a2c_57',gx,gy,[(.90,q+1.75),(.80,q+2.4),(.60,q+4.0)],36,inside=True); F.box('x',gx,gy,q+1.2,1.6,1.6,3.4,vis=False); [lamp(s*6.6,72.2,1.2) for s in(-1,1)]
# ---- the big waterfall, drum bridge, stones, plants ----
z.place['falls']=[[27,47.6,5.2,6,11.4,1.5]]; z.keepout.append((27,49,6))
for i in range(26): a=r.random()*6.28; k=r.uniform(.95,1.12); x,y=math.cos(a)*(34+3*math.sin(math.atan2(math.sin(a)*23-5,math.cos(a)*34)*4))*k,1+math.sin(a)*24*k; (abs(x)>4.5) and z.rock(x,y,r.uniform(.4,1.5),sq=(1,1,.8))
for i in range(20): x=27+r.gauss(0,4.5); y=44.5+r.gauss(0,1.6); z.rock(x,y,r.uniform(.5,1.5))
for _ in range(16): a=r.random()*6.28; z.rock(math.cos(a)*r.uniform(70,88),6+math.sin(a)*r.uniform(66,82),r.uniform(1,3.2),sq=(1,.9,1.1))
pd=lambda x,y:min([float(seg(np.array(x*1.),np.array(y*1.),a,b)[0]) for a,b in zip(STEP,STEP[1:])]+[abs(x) if y<-24 else 99])
C=[] ; z.plant('tree',96,(-78,78,-70,90),1.2,26,4.6,ok=lambda x,y:pd(x,y)>4.4 and not(x>30 and y<-18 and y>-62 and x<72))
z.plant('pine',34,(-84,84,20,108),6,46,4.4,slope=.95,ok=lambda x,y:pd(x,y)>5)
for _ in range(900):
    x,y=r.uniform(32,70),r.uniform(-60,-20)
    if len(C)<62 and all(math.hypot(x-a,y-b)>2.7 for a,b,*_ in C) and h(x,y)>1.5 and z.slope(x,y)<.6 and abs((x-32)-(y+60)*.55-6)>2.1: C.append((round(x,2),round(y,2),round(h(x,y),2),round(r.random()*6.28,2),round(r.uniform(.8,1.25),2)))
z.place['bamboo']=C; z.place['steps']=STEP; [z.keepout.append((c[0],c[1],1.)) for c in C]
z.place['ferns']=[]; 
for _ in range(700):
    x,y=r.uniform(-60,60),r.uniform(-60,66)
    if len(z.place['ferns'])<120 and h(x,y)>1.0 and pd(x,y)>3 and not any(math.hypot(x-a,y-b)<c for a,b,c in z.keepout): z.place['ferns'].append((round(x,2),round(y,2),round(h(x,y)-.05,2),round(r.uniform(.5,1.1),2)))
z.finish(lm=2048,split=1.7,sunspp=12,aospp=32)
