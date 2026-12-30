"""Titan Canyon: a red canyon with the bones of a dragon, ledges, two rope bridges in the sky and an oasis at the end"""
from zone import *; from extra import *
CX=lambda y: 9*np.sin(np.asarray(y,float)*.035+.2)*ss(np.asarray(y,float),-70,-30)
W=lambda y: 17+17*np.exp(-((np.asarray(y,float)-8)/30.)**2)+9*np.exp(-((np.asarray(y,float)-98)/16.)**2)+10*ss(np.asarray(y,float),-52,-76)
OY=98.
def H(X,Y):
    X=np.asarray(X,float); Y=np.asarray(Y,float); n=4.5*fbm(X/15,Y/15,4)+1.6*fbm(X/4,Y/4,3); s_=X-CX(Y); d=np.abs(s_)-W(Y)+n; f=fbm(X/16,Y/16,4)
    north=np.hypot(s_,Y-OY)-24+n; d=np.where(Y>OY,np.maximum(d,north),d)
    fl=3.4+1.1*f+.5*np.sin(X*.28+Y*.12+2*f); open_=ss(Y,-68,-50); a=13*ss(d,0,2.6); b=12*ss(d,9.5,12.5)*open_; c=11.5*ss(d,22,26)*ss(Y,-52,-30); z=fl*(1-ss(d,0,2.6))+(3.4+.3*f)*ss(d,0,2.6)+a*open_+b+c+.5*f*ss(d,12,20)
    # way up: east side to the first ledge, then west side to the second
    def way(z,side,off,y0,y1,z0,z1,w):
        t=np.clip((Y-y0)/(y1-y0),0,1); o=side*(X-CX(Y))-(W(Y)-off); k=ss(np.abs(o+n*side*0),w+1.3,w)*((Y>y0-2)&(Y<y1+2)); return z*(1-k)+(z0+(z1-z0)*t)*k
    z=way(z,1,1.4,-26,14,3.6,16.4,2.4); k=ss(np.abs((X-CX(Y))-(W(Y)+3.)),3.8,2.6)*ss(Y,11,14)*ss(Y,30,24); z=z*(1-k)+16.4*k
    z=way(z,-1,-9.5,24,58,16.4,28.4,2.4); k=ss(np.abs(-(X-CX(Y))-(W(Y)+13.5)),4.8,3.4)*ss(Y,56,58)*ss(Y,76,70); z=z*(1-k)+28.4*k
    k=ss(np.abs((X-CX(Y))-(W(Y)+14.5)),6,4.4)*ss(Y,56,60)*ss(Y,82,76); z=z*(1-k)+28.4*k
    for yb,sd in((46,1),(46,-1)): k=ss(np.hypot(sd*(X-CX(yb))-(W(yb)+5.),(Y-yb)*.8),6,4.2); z=z*(1-k)+16.4*k
    k=ss(np.abs(np.abs(X-CX(Y))-(W(Y)+5.6)),3.8,2.6)*ss(Y,18,22)*ss(Y,62,56)*np.where(X>CX(Y),1.,ss(Y,28,25)+ss(Y,40,43)*0+ss(np.abs(Y-46),7,5)); z=z*(1-np.clip(k,0,1))+16.4*np.clip(k,0,1)
    p=np.hypot((X-CX(OY)),(Y-OY-9)*.62)*(1+.10*np.sin(np.arctan2(Y-OY,X-CX(OY))*3)); k=ss(p,15,6.5); z=np.where(z<9,z*(1-k)+(-2.4)*k,z)
    e=np.hypot(X/98,(Y-18)/124)*(1+.05*np.sin(np.arctan2(Y-12,X)*4)+.05*fbm(X/14,Y/14,4)); z=z*ss(e,1.02,.95)+(-8.)*(1-ss(e,1.02,.95)); s2=ss(Y,-66,-84); z=np.where(Y<-62,z*(1-s2)+(-4.+0*X)*s2,z)
    return z+.08*fbm(X/2,Y/2,3)
z=Zone('canyon',H,272,0,18,661,-9,46); z.land(.20,cut=-8.2); z.rough(1.7,scale=.24,out=.35); F=z.F; h=z.h; r=random.Random(21); cx=lambda y: float(CX(np.array(y*1.))); w_=lambda y: float(W(np.array(y*1.)))
bone='bone'; old='horn'
def cr(P,n):
    P=[Vector(p) for p in P]; O=[]; Q=[P[0]*2-P[1]]+P+[P[-1]*2-P[-2]]
    for i in range(1,len(Q)-2):
        for j in range(n): u=j/n; a,b,c,d=Q[i-1:i+3]; O.append(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
    return O+[P[-1]]
lerp=lambda S,t: (lambda i,u:[S[i][k]*(1-u)+S[min(i+1,len(S)-1)][k]*u for k in range(len(S[0]))])(min(int(t*(len(S)-1)),len(S)-2),t*(len(S)-1)-min(int(t*(len(S)-1)),len(S)-2))
# ---- the skull: you walk in through the mouth ----
sx0=cx(-24); G=h(sx0,-30)-.2; X0=sx0
SK=[(-42.5,.6,.5,6.0),(-42,1.6,1.0,6.2),(-39.5,2.6,1.45,6.7),(-36,2.9,1.5,7.1),(-33,3.3,1.8,7.7),(-30.4,4.6,2.7,8.9),(-28,5.9,3.7,10.2),(-24,6.4,4.4,10.8),(-20,5.7,4.0,10.6),(-17,3.9,2.9,10.0),(-15.2,1.6,1.3,9.4)]
N=38; P=[];S=[]
for i in range(N): q=lerp(SK,i/(N-1)); P.append((X0,q[0],G+q[3])); S.append((q[1],q[2]))
loft(z,bone,P,S,26,solid=True,wob=.09)
for sd in(-1,1):
    jaw=cr([(X0+sd*5.4,-17.5,G+8.6),(X0+sd*5.7,-19.5,G+4.4),(X0+sd*5.2,-23.5,G+1.6),(X0+sd*4.0,-31,h(X0+sd*4,-31)-.10),(X0+sd*2.5,-39,h(X0+sd*2.5,-39)-.45),(X0-sd*.5,-42.6,h(X0,-42.6)-.55)],7); loft(z,bone,jaw,[(.75+.25*math.sin(i/len(jaw)*3.1),1.25-.45*i/len(jaw)) for i in range(len(jaw))],12,solid=True,wob=.12)
    ck=cr([(X0+sd*5.7,-20,G+9.4),(X0+sd*6.6,-24.5,G+7.6),(X0+sd*5.4,-29.5,G+7.4)],7); loft(z,bone,ck,[(.55,.8)]*len(ck),10,wob=.1) # cheek bone
    for i in range(9): # teeth
        t=i/8; y=-41.4+t*13.6; ww=min(lerp(SK,max(0,min(1,(y+42.5)/27.3)))[1]*.9,4.6); L=2.3 if i in(1,2) else 1.5-.05*i; tz=G+6.0+.10*i; loft(z,'white',[(X0+sd*ww,y,tz+.5),(X0+sd*ww*1.01,y-.10,tz-.45*L),(X0+sd*ww*.95,y+.28,tz-L)],[(.36,.36),(.24,.24),(.03,.03)],8,up=(0,1,0))
        if 2<=i<8: jw=2.3+1.9*t; g_=h(X0+sd*jw,y+.5)+.25; loft(z,'white',[(X0+sd*jw,y+.5,g_-.1),(X0+sd*jw,y+.4,g_+.7),(X0+sd*jw*.97,y+.7,g_+1.4+(.5 if i==2 else 0))],[(.30,.30),(.2,.2),(.03,.03)],8,up=(0,1,0))
    c=Vector((X0+sd*3.35,-30.1,G+11.2)); nrm=Vector((sd*.42,-.80,.42)).normalized(); u=nrm.cross(Vector((0,0,1))).normalized(); v=u.cross(nrm)
    pit=[c+nrm*(.55-1.9*math.cos(i/6*1.571)*.55)+Vector((0,0,0)) for i in range(7)]; V=[tuple(c+nrm*(.62-.05*j)+u*(math.cos(a)*1.55*(1-j/5))+v*(math.sin(a)*1.25*(1-j/5)*(1+.30*sd*math.cos(a)))) for j in range(6) for a in[i/16*6.283 for i in range(16)]]; F.add('dark',V,[(j*16+a,j*16+(a+1)%16,(j+1)*16+(a+1)%16,(j+1)*16+a)[::k_] for j in range(5) for a in range(16) for k_ in(1,-1)],[(0,0)]*len(V))
    rg=[c+nrm*.45+u*(math.cos(a)*1.85)+v*(math.sin(a)*1.55*(1+.30*sd*math.cos(a))) for a in[i/20*6.283 for i in range(21)]]; loft(z,bone,rg,[(.50,.50+.25*max(0,math.sin(i/20*6.283))) for i in range(21)],9,up=tuple(nrm),cap=False,solid=False,wob=.15)
    loft(z,bone,cr([(X0+sd*1.2,-32.4,G+10.4),(X0+sd*3.2,-31.2,G+13.0),(X0+sd*5.4,-28.4,G+13.2),(X0+sd*6.0,-25,G+12.0)],6),[(.35,.4),(.6,.6),(.75,.75),(.85,.8),(.9,.85),(.95,.85),(.95,.85),(.95,.8),(.9,.75),(.85,.7),(.8,.65),(.75,.6),(.7,.55),(.65,.5),(.6,.45),(.5,.4),(.4,.3),(.3,.2),(.2,.1)],10,wob=.14) # heavy brow
    loft(z,'dark',[(X0+sd*.75,-41.4,G+7.35),(X0+sd*1.15,-40.3,G+7.95),(X0+sd*1.3,-39.2,G+8.12)],[(.10,.08),(.34,.16),(.06,.05)],10)
    hn=cr([(X0+sd*4.2,-20.5,G+13.4),(X0+sd*7.2,-16.5,G+16.2),(X0+sd*11,-10,G+17.2),(X0+sd*14.6,-4.5,G+15.4),(X0+sd*16,-1,G+12.6)],9); loft(z,old,hn,[(1.35*(1-i/len(hn))**.8+.06,)*2 for i in range(len(hn))],12,solid=True,wob=.10)
    for i in range(4): loft(z,old,[(X0+sd*(2.0+i*.1),-22+i*1.8,G+14.3-i*.25),(X0+sd*(2.3+i*.1),-21+i*1.8,G+15.8-i*.3),(X0+sd*(2.5+i*.1),-19.4+i*1.8,G+16.6-i*.35)],[(.45,.45),(.28,.28),(.03,.03)],8)
# ---- spine and ribs ----
sp=cr([(X0,-15,G+8.6),(X0+.4,-9,G+7.8),(cx(0),-2,G+10.2),(cx(10)+1,10,G+13.0),(cx(22)+1,22,G+12.2),(cx(34),34,G+8.2),(cx(44)-2,44,G+4.4),(cx(52)-5,52,G+2.2),(cx(58)-9,57,G+1.0),(cx(60)-13.5,58,G+.5)],9); n=len(sp); loft(z,bone,sp,[(.62*(1-i/n)**.6+.12,)*2 for i in range(n)],10,solid=False)
for i in range(0,n-3,1 if False else 2):
    p=sp[i]; d=(sp[i+1]-sp[i]).normalized(); k=1.25*(1-i/n)**.7+.18; s_=d.cross(Vector((0,0,1))).normalized(); u=s_.cross(d); loft(z,bone,[p-d*.52*k,p-d*.40*k,p+d*.40*k,p+d*.52*k],[(.7*k,.6*k),(1.05*k,.85*k),(1.05*k,.85*k),(.7*k,.6*k)],12,solid=True,wob=.12); loft(z,bone,[p+u*.6*k,p+u*2.1*k+d*.5*k,p+u*2.9*k+d*1.0*k],[(.22*k,.5*k),(.16*k,.38*k),(.05,.08)],8)
    for sd in(-1,1): loft(z,bone,[p+s_*sd*.7*k,p+s_*sd*1.9*k+u*.15],[(.3*k,.3*k),(.12*k,.14*k)],8)
ribs=[]
for j,y in enumerate(np.linspace(-4,33,12)):
    i=min(range(n),key=lambda q:abs(sp[q].y-y)); p=sp[i]; q=math.sin((j+1.2)/13.4*math.pi)**.6; R=9.4*q+1.2
    for sd in(-1,1):
        if (j,sd) in((9,1),): continue # one is broken
        gx=p.x+sd*R*.72; g=h(gx,p.y+2.2)-.8; broken=(j,sd) in((3,-1),(6,1)); rb=cr([(p.x+sd*.6,p.y,p.z),(p.x+sd*R*.62,p.y+.5,p.z-.2),(p.x+sd*R*1.02,p.y+1.2,p.z*.62+g*.38),(p.x+sd*R*1.0,p.y+1.9,p.z*.26+g*.74),(gx,p.y+2.3,g)],7); m=len(rb); rb=rb[:int(m*.55)] if broken else rb
        loft(z,bone,rb,[(.40*(1-.45*a/m)+.05,.62*(1-.45*a/m)+.05) for a in range(len(rb))],9,solid=True,wob=.10); ribs.append((gx,p.y+2.3))
        if broken: loft(z,old,cr([(p.x+sd*(R+2),p.y-3,h(p.x+sd*(R+2),p.y-3)+.2),(p.x+sd*(R+3.4),p.y,h(p.x+sd*(R+3.4),p.y)+.9),(p.x+sd*(R+2.6),p.y+3.4,h(p.x+sd*(R+2.6),p.y+3.4)+.1)],6),[(.3,.45)]*13,8,wob=.1)
# ---- the great arch, standing stones ----
def arch(y,z0,rise,wide,R):
    A=[];S=[]; c=cx(y)
    for i in range(27): t=i/26; a=math.pi*t; A.append((c-math.cos(a)*(w_(y)+wide),y+2.2*math.sin(a*2+1),z0+rise*math.sin(a)**.75)); S.append((R*(1.35-.55*math.sin(a)),R*(1.5-.80*math.sin(a))))
    V=loft(z,'rock',A,S,18,solid=True,wob=.42)
arch(-47,8,15,2,4.2); arch(80,13,17,1.5,3.4)
def hoodoo(x,y,H_,R):
    g=h(x,y)-.6; K=16;S=22;V=[];Fc=[]
    for j in range(S+1):
        k=j/S; w=R*(1.25-.72*min(k/.72,1)+(.95*math.sin((k-.72)/.28*3.0) if k>.72 else 0)+.10*math.sin(k*31+x)); w=max(w,.03) if j<S else .02
        for a in range(K): t=a/K*6.283; q=w*(1+.22*mn.noise(Vector((math.cos(t)*1.4+x,math.sin(t)*1.4,k*5)))); V.append((x+math.cos(t)*q+.4*math.sin(k*3+y),y+math.sin(t)*q,g+H_*k))
    for j in range(S):
        for a in range(K): Fc.append((j*K+a,j*K+(a+1)%K,(j+1)*K+(a+1)%K,(j+1)*K+a))
    F.add('rock',V,Fc,[(0,0)]*len(V),True); F.solid(V,Fc); z.keepout.append((x,y,R*1.6))
for x,y,H_,R in((-24,-14,9,1.7),(-28,-7,6.5,1.4),(-20.5,-20,5,1.2),(30,4,7.5,1.5),(33,10,11,2.0),(-27,30,8,1.6),(26,36,6,1.3),(-17,-60,8,1.8),(20,-58,10.5,2.1),(25,-63,6,1.4),(-8,66,5.5,1.2),(15,62,7,1.4),(-24,-62,5,1.2)): hoodoo(x+cx(y)*(y>-40),y,H_,R)
def cactus(x,y,k):
    g=h(x,y)-.2; m='c_4f7a3a_8'; loft(z,m,[(x,y,g),(x,y,g+1.6*k),(x,y,g+2.9*k),(x,y,g+3.3*k),(x,y,g+3.45*k)],[(.36*k,.36*k),(.40*k,.40*k),(.36*k,.36*k),(.22*k,.22*k),(.04,.04)],10,solid=True)
    for sd,z0 in((1,1.2),(-1,1.7)): a=x*3+sd; dx,dy=math.cos(a)*sd,math.sin(a)*sd; loft(z,m,cr([(x,y,g+z0*k),(x+dx*.75*k,y+dy*.75*k,g+(z0+.1)*k),(x+dx*.95*k,y+dy*.95*k,g+(z0+.6)*k),(x+dx*.95*k,y+dy*.95*k,g+(z0+1.3)*k)],4),[(.22*k,.22*k)]*11+[(.20*k,.2*k),(.05,.05)],8)
    z.keepout.append((x,y,1.4))
c_=0
for _ in range(4000):
    if c_>=26: break
    y=r.uniform(-60,86); x=cx(y)+r.uniform(-1,1)*(w_(y)-2.5)
    if not 2.4<h(x,y)<6 or z.slope(x,y)>.35 or abs(x-cx(y))<9 or any(math.hypot(x-a,y-b)<3 for a,b in ribs) or abs(x-X0)<9 and y<-8 or any(math.hypot(x-m[0],y-m[1])<m[2]+1.6 for m in z.keepout): continue
    cactus(x,y,r.uniform(.7,1.25)); c_+=1
# ---- bridges in the sky ----
def end(y,sd,lv):
    x=cx(y)+sd*(w_(y)-3)
    for _ in range(80):
        if abs(h(x,y)-lv)<.55 and abs(h(x+sd*1.2,y)-lv)<.6: break
        x+=sd*.35
    return (x+sd*.5,y)
for y,lv,sag in((46,16.4,2.2),(66,28.4,3.0)):
    a,b=end(y,-1,lv),end(y,1,lv); print('bridge',y,[round(q,1) for q in(*a,h(*a),*b,h(*b))]); ropebridge(z,(*a,h(*a)+.15),(*b,h(*b)+.15),2.4,sag)
ex_=cx(72)+w_(72)+15; print('lookout',ex_,h(ex_,72)); z.model('chest__fantasy',2.4,(ex_+1.5,73,h(ex_+1.5,73)),-1.2,frame=125); pile(z,ex_+.2,75.2,.9); pile(z,ex_+3,70.6,.7)
# ---- camp by the landing ----
for i in range(21): F.box('wood',0,-90.5+i*1.02,1.35,2.8,.92,.14)
for sx in(-1.3,1.3):
    for y in(-90,-86,-82,-78,-74): F.box('wood',sx,y,-7,.22,.22,9.1)
z.keepout.append((0,-82,6))
for x,y in((-3.2,-72),(3.2,-72),(X0-7.5,-44),(X0+7.5,-44),(cx(8)-4,8),(cx(24)+4,24),(cx(72)-5,72),(cx(72)+5,72),(cx(46)+w_(46)+5.5,42),(cx(46)-w_(46)-5.5,42),(ex_-3,76)):
    g=h(x,y); F.tube('iron',x,y,g-.2,.09,.07,2.0,8,1,solid=True); F.tube('iron',x,y,g+1.7,.12,.34,.34,10,1); F.torch.append((x,y,g+2.1)); z.keepout.append((x,y,1.4))
for _ in range(4000):
    if len(z.rocks)>80: break
    y=r.uniform(-72,112); x=cx(y)+r.uniform(-1,1)*(w_(y)+1); q=r.uniform(.5,2.4); d=w_(y)-abs(x-cx(y))
    if h(x,y)<2 or h(x,y)>8 or d>7 or any(math.hypot(x-m[0],y-m[1])<m[2]+q for m in z.keepout) or abs(x-X0)<9+q and -44<y<-8 or x>cx(y) and -32<y<18 and d<6+q: continue
    z.rock(x,y,q,.0,(1,1,r.uniform(.7,1.2)))
z.plant('palm',24,(cx(98)-24,cx(98)+24,80,122),1.0,5,2.4,1.0,.6,ok=lambda x,y:h(x,y)>.9); fern=[]
for _ in range(6000):
    if len(fern)>=150: break
    a,q=r.random()*6.283,r.uniform(8,21); x,y=cx(98)+math.cos(a)*q,99+math.sin(a)*q
    if not .35<h(x,y)<5 or z.slope(x,y)>.8 or r.random()<(q-9)/14 or any(math.hypot(x-m[0],y-m[1])<1. for m in fern): continue
    fern.append([round(x,2),round(y,2),round(h(x,y)-.05,2),round(r.uniform(.7,1.6),2),1])
wy=next((y for y in np.arange(104,136,.5) if h(cx(98),y)>8),112); print('fall',wy,[round(h(cx(98),wy+q),1) for q in(0,2,4,6)])
z.place.update(ferns=fern,falls=[[round(cx(98),2),float(wy)-1.4,5.2,4.4,round(h(cx(98),wy+4.5)+.35,2),0.]],skull=[X0,-31.1,G+11.4],bones=[[round(p.x,1),round(p.y,1),round(p.z,1)] for p in sp[::9]],oasis=[cx(98),98])
z.finish(lm=2048,split=3.2)
