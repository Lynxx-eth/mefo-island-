"""Crown Arena: a great oval arena on a rock in the sea, four coloured gates, cover to hide behind and a stepped dais for the crown"""
from zone import *; from extra import *
AX,AY=1.0,.86   # the oval: x radius is r, y radius is r*AY
Z0=9.; RI,RS,RO=27.,47.,54.
def H(X,Y):
    X=np.asarray(X,float); Y=np.asarray(Y,float); a=np.arctan2(Y,X); f=fbm(X/12,Y/12,4); R=1+.06*np.sin(a*3+.7)+.045*np.sin(a*7)+.05*fbm(X/14+3,Y/14,3); q=np.hypot(X,Y/AY)
    z=-9+18.*ss(q/R,76,66)+.35*f; k=ss(q,66,62); z=z*(1-k)+Z0*k
    sand=ss(q,RI+.6,RI-.2); z=z*(1-sand)+(Z0-2.4+.16*f+.10*np.sin(X*.7+Y*.35))*sand
    r2=ss(np.abs(X),5.5,3.4)*ss(Y,-60,-64); t=np.clip((-Y-62)/30,0,1); z=np.where((Y<-60),z*(1-r2)+np.maximum(Z0-7.4*t,-9.+0*X)*r2,z); z=np.where(Y<-93,z*(1-ss(Y,-93,-100))+(-9)*ss(Y,-93,-100),z); return z
z=Zone('arena',H,214,0,-8,561,-10,18); z.gm=pbr('ground','#b0a08c',.9); z.land(.26,cut=-8.6); z.rough(1.3,scale=.28); F=z.F; h=z.h; r=random.Random(5)
P=lambda a,q,zz: (math.cos(a)*q*AX,math.sin(a)*q*AY,zz)
GATES=[-math.pi/2,0,math.pi/2,math.pi]; GW=3.1   # half width of a gate passage
CL=['violet','red','gold_','teal']; HEX=['c_5b2cc4_8','c_b3202c_8','c_e0a11e_7','c_12908c_8']
def near(a,q): return min(abs((a-g+math.pi)%(2*math.pi)-math.pi) for g in GATES)*q
def qd(m,V,U,want): # a face that always looks the way it should
    a,b,c=[Vector(q) for q in V[:3]]; n=(b-a).cross(c-a); f=n.dot(Vector(want))<0; F.quad(m,V[::-1] if f else V,U[::-1] if f else U)
def sheet(m,V,Fc,U,t=.025): # cloth with two faces
    a,b,c=[Vector(V[i]) for i in Fc[0][:3]]; n=(b-a).cross(c-a).normalized()*t; F.add(m,V,Fc,U); F.add(m,[tuple(Vector(q)-n) for q in V],[f[::-1] for f in Fc],U)
N=144; A=[i/N*2*math.pi for i in range(N+1)]
gap=[near((A[i]+A[i+1])/2,1)<.105 for i in range(N)]  # segments left open for the four gates
def strip(m,i,q0,z0,q1,z1,sol=True,uv=1.,flip=False):
    a,b=A[i],A[i+1]; V=[P(a,q0,z0),P(b,q0,z0),P(b,q1,z1),P(a,q1,z1)]; L=(b-a)*(q0+q1)/2; o=i*L; hgt=math.hypot(q1-q0,z1-z0); U=[(o,0),(o+L,0),(o+L,hgt),(o,hgt)]; am=(a+b)/2; w=(-math.cos(am),-math.sin(am),0) if abs(q1-q0)<1e-6 else (0,0,1); qd(m,V,U,tuple(-k for k in w) if flip else w)
    if sol: F.solid(V,[(0,1,2,3)])
STEP=[]; q,zz=RI+1.6,Z0+1.3; rows=13
for k in range(rows): STEP.append((q,zz)); q+=(RS-RI-1.6)/rows; zz+=.92
aisle=lambda i: (i%12) in(5,6)
for i in range(N):
    if gap[i]: continue
    strip('stone',i,RI,Z0-2.8,RI,Z0+2.35,flip=False); strip('trim',i,RI,Z0+2.35,RI+.55,Z0+2.35); strip('stone',i,RI+.55,Z0+1.3,RI+.55,Z0+2.35,flip=True); strip('trim',i,RI+.55,Z0+1.3,RI+1.6,Z0+1.3)
    if aisle(i): # steps between the seats, smooth to walk on
        n=rows*2; q0,z0=STEP[0]; q1=RS; z1=STEP[-1][1]+.0
        for k in range(n): a0=q0+(q1-q0)*k/n; a1=q0+(q1-q0)*(k+1)/n; b0=z0+(z1-z0)*k/n; b1=z0+(z1-z0)*(k+1)/n; strip('trim',i,a0,b0,a0,b1,False); strip('trim',i,a0,b1,a1,b1,False)
        a,b=A[i],A[i+1]; F.solid([P(a,q0-.5,z0),P(b,q0-.5,z0),P(b,q1,z1),P(a,q1,z1)],[(0,1,2,3)])
    else:
        for k in range(rows):
            q0,z0=STEP[k]; q1=STEP[k+1][0] if k<rows-1 else RS; z1=z0+.92; strip('stone',i,q0,z0,q0,z1,True); strip('trim' if k%4==3 else 'stone',i,q0,z1,q1,z1,True)
ZT=STEP[-1][1]+.92
# ---- the outer wall: three floors of arches ----
B=72; ZF=[Z0,Z0+5.4,Z0+10.2,ZT+3.6]
def bay(i,lv):
    a0,a1=(i-.5)/B*2*math.pi,(i+.5)/B*2*math.pi; am=(a0+a1)/2; z0,z1=ZF[lv],ZF[lv+1]; Rm=RO-lv*.55; hw=(a1-a0)*Rm*.5; ow=hw*(.60 if lv<2 else .46); spring=z0+(z1-z0)*(.50 if lv<2 else .42); th=1.5
    q=lambda o,qq,zz: P(am+o/Rm,qq,zz)
    for sd in(-1,1): # piers
        for qq,fl in((Rm,1),(Rm-th,-1)): V=[q(sd*ow,qq,z0),q(sd*hw,qq,z0),q(sd*hw,qq,spring),q(sd*ow,qq,spring)]; qd('stone',V,[(sd*ow,z0),(sd*hw,z0),(sd*hw,spring),(sd*ow,spring)],(math.cos(am)*fl,math.sin(am)*fl,0))
        V=[q(sd*ow,Rm-th,z0),q(sd*ow,Rm,z0),q(sd*ow,Rm,spring),q(sd*ow,Rm-th,spring)]; qd('trim',V,[(0,0),(th,0),(th,2),(0,2)],(sd*math.sin(am),-sd*math.cos(am),0))
    K=8
    for k in range(K): # the arch and the wall above it
        t0,t1=math.pi*k/K,math.pi*(k+1)/K; x0,y0,x1,y1=-math.cos(t0)*ow,spring+math.sin(t0)*ow,-math.cos(t1)*ow,spring+math.sin(t1)*ow; e0,e1=x0*hw/ow,x1*hw/ow
        for qq,fl in((Rm,1),(Rm-th,-1)): V=[q(x0,qq,y0),q(x1,qq,y1),q(e1,qq,z1),q(e0,qq,z1)]; qd('stone',V,[(x0,y0),(x1,y1),(e1,z1),(e0,z1)],(math.cos(am)*fl,math.sin(am)*fl,0))
        xm=(x0+x1)/2; qd('trim',[q(x0,Rm,y0),q(x0,Rm-th,y0),q(x1,Rm-th,y1),q(x1,Rm,y1)],[(0,k),(1,k),(1,k+1),(0,k+1)],(math.sin(am)*xm,-math.cos(am)*xm,-(y0+y1-2*spring)/2))
    for sd in(-1,1):
        for qq,fl in((Rm,1),(Rm-th,-1)): V=[q(sd*ow,qq,spring),q(sd*hw,qq,spring),q(sd*hw,qq,z1)]; f=((Vector(V[1])-Vector(V[0])).cross(Vector(V[2])-Vector(V[0]))).dot(Vector((math.cos(am)*fl,math.sin(am)*fl,0)))<0; U=[(sd*ow,spring),(sd*hw,spring),(sd*hw,z1)]; F.add('stone',V[::-1] if f else V,[(0,1,2)],U[::-1] if f else U)
        V=[q(sd*ow,Rm,z0),q(sd*hw,Rm,z0),q(sd*hw,Rm,z1),q(sd*ow,Rm,z1),q(sd*ow,Rm-th,z0),q(sd*hw,Rm-th,z0),q(sd*hw,Rm-th,z1),q(sd*ow,Rm-th,z1)]; F.solid(V,[(0,1,2,3),(4,5,6,7),(0,4,7,3)])
    F.solid([q(-hw,Rm,spring+ow),q(hw,Rm,spring+ow),q(hw,Rm,z1),q(-hw,Rm,z1)],[(0,1,2,3)])
    if lv<2 or i%2==0:
        c=q(0,Rm+.16,z1-.55); F.box('trim',*c,.5,.35,.8,am+math.pi/2,solid=False)
OPEN=[any(abs((i/B*2*math.pi-g+math.pi)%(2*math.pi)-math.pi)*RO<GW+1.6 for g in GATES) for i in range(B)]
for i in range(B):
    for lv in range(3):
        if OPEN[i] and lv<2: continue
        bay(i,lv)
def ringband(m,q0,q1,z0,z1,skip=lambda i:False,sol=False):
    for i in range(N):
        if skip(i): continue
        strip(m,i,q1,z0,q1,z1,sol,flip=True); strip(m,i,q0,z1,q1,z1,sol); strip(m,i,q0,z0,q0,z1,sol); strip(m,i,q0,z0,q1,z0,False,flip=True)
for lv in(1,2): ringband('trim',RO-1.9-lv*.5,RO+.45-lv*.5,ZF[lv]-.35,ZF[lv]+.12,lambda i:gap[i] and lv<2)
ringband('trim',RO-3.2,RO+.1,ZF[3]-.1,ZF[3]+.45); ringband('stone',RO-1.35,RO-.75,ZF[3]+.45,ZF[3]+1.3)
# walkway behind the top row, and the roofed ring under it
for i in range(N):
    if gap[i]: continue
    strip('trim',i,RS,ZT,RO-2.4,ZT); strip('stone',i,RS,Z0,RS,ZT,True,flip=True); strip('stone',i,RS,Z0+5.0,RO-1.5,Z0+5.0,False,flip=True)
# cloth roof poles and sails over the seats
for i in range(24):
    a=(i+.5)/24*2*math.pi; x,y,_=P(a,RO-2.0,0); F.tube('wood',x,y,ZF[3],.16,.10,6.2,8,1)
    if i%3!=2:
        a0,a1=(i+.5)/24*2*math.pi,(i+1.5)/24*2*math.pi; top=ZF[3]+5.9; K=8; m=['cloth','white'][i%2]; V=[];U=[]
        for u in range(K+1):
            for v in range(5): aa=a0+(a1-a0)*u/K; qq=RO-2.0-14.5*v/4*(1-.10*math.sin(u/K*math.pi)); V.append(P(aa,qq,top-1.7*v/4-1.1*math.sin(u/K*math.pi)*math.sin(v/4*math.pi)-.35*math.sin(u/K*math.pi))); U.append((u/K*2,v/4*2))
        sheet(m,V,[(u*5+v,u*5+v+1,(u+1)*5+v+1,(u+1)*5+v) for u in range(K) for v in range(4)],U)
# ---- the four gates ----
for g,hexm in zip(GATES,HEX):
    c,s_=math.cos(g),math.sin(g); at=lambda o,q: (c*q*AX-s_*o,s_*q*AY+c*o); k_=AX if abs(c)>.5 else AY; ln=(RO+1.2-RI); mid=(RO+1.2+RI)/2
    for sd in(-1,1): # side walls of the passage
        x,y=at(sd*(GW+.55),mid); F.box('stone',x,y,Z0-2.6,ln*k_,1.1,9.6,g); x,y=at(sd*(GW+.55),RI+.3); F.box('trim',x,y,Z0-2.6,1.5,1.5,11.2,g); F.box('gold',x,y,Z0+8.6,1.9,1.9,.35,g,solid=False); F.tube('iron',x,y,Z0+8.95,.35,.75,.7,10,1); F.torch.append((x,y,Z0+9.75))
        for q in(RI+7,RI+14,RI+21): x,y=at(sd*(GW-.02),q); F.box('iron',x,y,Z0+1.0,.12,.3,.12,g,solid=False); xx,yy=at(sd*(GW-.28),q); F.tube('iron',xx,yy,Z0+1.05,.08,.18,.32,8,1); F.torch.append((xx,yy,Z0+1.5))
        x,y=at(sd*(GW+2.0),RO+.9); F.box('stone',x,y,Z0-.6,2.4,3.4,15.6,g); F.box('trim',x,y,Z0+15,2.9,3.9,.5,g,solid=False); z.column(x,y,Z0+15.5,.9,1.0,'stone','trim',False)
        x,y=at(sd*(GW+2.0),RO+2.35); V=[];w=1.15
        for t in range(9): V+=[(x-s_*(-w)+c*.10*math.sin(t),y+c*(-w)+s_*.10*math.sin(t),Z0+13.2-t*1.05),(x-s_*w+c*.10*math.sin(t),y+c*w+s_*.10*math.sin(t),Z0+13.2-t*1.05)]
        sheet(hexm,V,[(2*t,2*t+1,2*t+3,2*t+2) for t in range(8)],[(0,0)]*len(V))
    n=10; rise=2.4
    for i in range(n): q=RI+ .2+i*.55; x,y=at(0,q); F.box('trim',x,y,Z0-2.6,.56*1.0,GW*2,.22+rise*(i+1)/n,g,solid=False)
    p=[at(o,q) for q,o in((RI-.5,-GW),(RI-.5,GW),(RI+.2+n*.55,GW),(RI+.2+n*.55,-GW))]; F.solid([(*p[0],Z0-2.42),(*p[1],Z0-2.42),(*p[2],Z0+.02),(*p[3],Z0+.02)],[(0,1,2,3)])
    q0,q1=RI+.2+n*.55-.3,RO+1.4; x,y=at(0,(q0+q1)/2); F.box('trim',x,y,Z0-.6,(q1-q0)*k_,GW*2,.62,g)
    for qq,zz,hh in((RO+.9,Z0+8.2,5.4),): x,y=at(0,qq); F.box('stone',x,y,zz,2.2,GW*2+1.4,hh,g); F.box('trim',x,y,zz-.4,2.6,GW*2+1.8,.5,g,solid=False); F.box('trim',x,y,zz+hh,2.7,GW*2+2.,.5,g,solid=False); xx,yy=at(0,qq+1.2); F.box('gold',xx,yy,zz+1.6,.2,2.6,2.2,g,solid=False); xx,yy=at(0,qq+1.32); F.box(hexm,xx,yy,zz+1.9,.2,1.9,1.6,g,solid=False)
    x,y=at(0,RI+9.); F.box('stone',x,y,Z0+6.6,17.*k_,GW*2+2.4,.9,g); F.box('trim',x,y,Z0+7.5,17.4*k_,GW*2+2.8,.35,g)
    # ground marks and starting plates in team colours
    x,y=at(0,RI-4.5); gz=h(x,y); F.tube('trim',x,y,gz-.4,2.6,2.6,.52,28,1,solid=True); F.tube(hexm,x,y,gz+.10,1.9,1.9,.06,28,1)
    for sd in(-1,1): x,y=at(sd*4.6,RI-1.6); gz=h(x,y); F.tube('wood',x,y,gz-.2,.10,.07,7.6,8,1,solid=True); V=[]; [V.extend([(x-s_*sd*(.1+t*.30)+c*.12*math.sin(t),y+c*sd*(.1+t*.30)+s_*.12*math.sin(t),gz+7.2-.05*t),(x-s_*sd*(.1+t*.30)+c*.12*math.sin(t),y+c*sd*(.1+t*.30)+s_*.12*math.sin(t),gz+5.4+.05*t)]) for t in range(8)]; sheet(hexm,V,[(2*t,2*t+1,2*t+3,2*t+2) for t in range(7)],[(0,0)]*16)
# ---- royal box over the north gate ----
bx,by=0,(RI+8.5)*AY; bz=Z0+7.85; F.box('trim',0,by,bz,14,8.0,.4); F.box('wood',0,by+2.2,bz+.4,2.4,1.6,1.1); F.box('gold',0,by+2.9,bz+.4,2.6,.4,3.6,solid=False); F.box('cloth',0,by+2.1,bz+1.5,1.9,1.2,.25,solid=False)
for sd in(-1,1): F.box('wood',sd*1.35,by+2.2,bz+.4,.35,1.6,1.7)
for x,y in((-6.2,-3.2),(6.2,-3.2),(-6.2,3.2),(6.2,3.2)): z.column(x,by+y,bz+.4,4.6,.34,'white','gold')
for sd in(-1,1): F.box('trim',sd*4.9,by-3.6,bz+.4,4.0,.3,1.0); F.box('trim',sd*6.8,by,bz+.4,.3,7.6,1.0)
F.box('trim',0,by-3.6,bz+.4,5.8,.3,1.0); F.box('gold',0,by,bz+5.0,14.2,8.0,.35); V=[(sx*7.4,by+sy*4.2,bz+5.35) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))]+[(0,by,bz+8.0)]; F.add('cloth',V,[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],[(0,0),(2,0),(2,2),(0,2),(1,1)]); F.tube('gold',0,by,bz+7.8,.3,.05,1.4,10,1)
for x in(-6.2,6.2): F.torch.append((x,by-3.2,bz+5.9)); F.tube('iron',x,by-3.2,bz+5.3,.12,.28,.35,8,1)
# ---- the dais and the cover on the sand ----
gz=Z0-2.4
for i,(q,hh) in enumerate(((7.2,.0),(5.9,.42),(4.6,.84),(3.3,1.26))): F.tube(['trim','stone','trim','white'][i],0,0,gz-.5+hh,q,q-.12,.92,48,1,solid=True)
F.tube('gold',0,0,gz+1.68,2.6,2.6,.03,40,1); F.tube('stone',0,0,gz+1.68,.75,.55,1.0,8,1,solid=True); F.tube('gold',0,0,gz+2.68,.8,.8,.12,8,1)
for k in range(8):
    a=k/8*6.283+.393; x,y=math.cos(a)*14.5,math.sin(a)*14.5*AY; g=h(x,y)
    if k%2: F.box('stone',x,y,g-.4,1.9,1.9,4.2,a); F.box('trim',x,y,g+3.8,2.2,2.2,.4,a); V=[(x+math.cos(a+q)*1.15,y+math.sin(a+q)*1.15,g+4.2) for q in(.785,2.356,3.927,5.498)]+[(x,y,g+7.4)]; F.add('stone',V,[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],[(0,0),(1,0),(1,1),(0,1),(.5,3)]); F.tube('gold',x,y,g+7.1,.22,.03,.7,8,1)
    else: F.box('wood',x,y,g-.2,.35,5.2,2.3,a); [F.box('iron',x,y,g+q,.42,5.3,.12,a,solid=False) for q in(.3,1.7)]; [F.box('wood',x+math.cos(a)*o*.9,y+math.sin(a)*o*.9,g-.2,.9,.3,1.4,a) for o in(1,)]
for k in range(4): a=k*1.571+.785; x,y=math.cos(a)*21.5,math.sin(a)*21.5*AY; g=h(x,y); F.tube('trim',x,y,g-.4,1.1,1.3,1.0,12,1,solid=True); F.tube('iron',x,y,g+.6,1.0,1.35,.5,12,1); F.torch+=[(x,y,g+1.2),(x+.35,y+.2,g+1.05),(x-.3,y+.25,g+1.05)]; z.keepout.append((x,y,2))
# ---- causeway down to the boats, rocks and trees ----
for i in range(13): F.box('wood',0,-101.5+i*1.02,1.3,3.2,.92,.14)
for sx in(-1.5,1.5):
    for y in(-101,-96.5,-92): F.box('wood',sx,y,-9,.24,.24,11.1)
for y in(-66,-76,-86):
    for sd in(-1,1): x=sd*4.3; g=h(x,y); F.box('stone',x,y,g-1.2,1.1,1.1,3.2); F.box('trim',x,y,g+2.,1.4,1.4,.3); F.tube('iron',x,y,g+2.3,.2,.4,.4,8,1); F.torch.append((x,y,g+2.85)); z.keepout.append((x,y,2))
for _ in range(3000):
    if len(z.rocks)>44: break
    a=r.random()*6.283; q=r.uniform(64,88); x,y=math.cos(a)*q,math.sin(a)*q*AY; k=r.uniform(1.2,4.6)
    if abs(x)<7+k and y<0 or min(abs((a-g+math.pi)%(2*math.pi)-math.pi) for g in GATES)<.08 and q<72 or any(math.hypot(x-m[0],y-m[1])<m[2]+k for m in z.keepout): continue
    z.rock(x,y,k,.0,(1,1,r.uniform(.8,1.8)),z=max(h(x,y),-3.5))
z.plant('pine',16,(-70,70,-62,62),7.,11,3.2,1.6,.6,ok=lambda x,y: 58<math.hypot(x,y/AY)<66 and abs(x)>8 and abs(y)>8); z.plant('palm',22,(-72,72,-64,62),6.5,11,3.,1.4,.7,ok=lambda x,y: 58.5<math.hypot(x,y/AY)<67 and abs(x)>7 and abs(y)>7)
z.place.update(falls=[],gates=[[*P(g,RI-4.5,0)[:2],HEX[i][2:8]] for i,g in enumerate(GATES)],z0=Z0,zt=ZT,box=[bx,by,bz]); print('top',ZT,'box',bx,by,bz,'sand',h(0,12))
z.finish(lm=2048,split=3.)
