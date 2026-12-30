"""Serpent Temple: a jungle island, a river in a ravine, a sinkhole to swim in, and a pyramid with a stone cobra wound round it"""
from zone import *; from extra import *
PX,PY,PZ=0.,46.,7.
RIVER=[(-58,20),(-40,14),(-24,-2),(-8,-13),(10,-16),(30,-26),(52,-34),(96,-44)]
def seg(X,Y,a,b):
    dx,dy=b[0]-a[0],b[1]-a[1]; t=np.clip(((X-a[0])*dx+(Y-a[1])*dy)/(dx*dx+dy*dy),0,1); return np.hypot(X-a[0]-dx*t,Y-a[1]-dy*t),t
def poly(X,Y,P):
    d=np.full(np.shape(X),1e9)
    for a,b in zip(P,P[1:]): d=np.minimum(d,seg(X,Y,a,b)[0])
    return d
PATH=[(-2,-72),(-5,-52),(3,-36),(1,-26),(-2,-13.6),(-3,-2),(4,10),(0,18)]; PB=[(4,10),(24,14),(32,24)]; PC=[(-3,2),(-20,24),(-28,46),(-20,72)]; PD=[(32,42),(30,62),(14,78),(-20,72)]
CEN=(45,32)
def H(X,Y):
    X=np.asarray(X,float); Y=np.asarray(Y,float); a=np.arctan2(Y-8,X); R=(1+.07*np.sin(a*3+1)+.05*np.sin(a*5+2)+.03*np.sin(a*9)); q=np.hypot(X/84,(Y-8)/86)/R; f=fbm(X/15,Y/15,4)
    z=-7.5+14.*ss(q,1.10,.80)+1.0*f*ss(q,.95,.7); z=np.where(z>1.4,z,z)
    hill=ss(np.hypot((X+62)/30,(Y-34)/44)*(1+.12*fbm(X/12,Y/12,3)),1.0,.55)*19+ss(np.hypot((X-8)/62,(Y-104)/22),1.0,.45)*13+ss(np.hypot((X-74)/16,(Y-6)/20),1,.4)*8; z=z+hill*ss(q,1.02,.86)
    k=ss(np.maximum(np.abs(X-PX),np.abs(Y-PY)),36,28); z=z*(1-k)+(PZ+.12*f)*k
    for P,w in((PATH,2.4),(PB,2.),(PC,2.),(PD,2.)):
        d=poly(X,Y,P); g=ss(d,w+3.5,w); tz=np.clip(z,1.2,7.0) if P is not PC else np.clip(z,5.5,7.2); z=z*(1-g)+(tz*.6+.4*np.minimum(tz,6.6))*g
    d=poly(X,Y,RIVER)+1.3*fbm(X/7,Y/7,3); w=5.4+2.0*ss(X,20,80); z=z*ss(d,w*.55,w+2.6)+(-2.6)*(1-ss(d,w*.55,w+2.6))
    p=np.hypot((X+53)/9,(Y-18.5)/8); k=ss(p,1.25,.8); z=np.where(z>-3.2,z*(1-k)+(-3.2)*k,z)
    c=np.hypot(X-CEN[0],Y-CEN[1])*(1+.05*np.sin(np.arctan2(Y-CEN[1],X-CEN[0])*3)); an=(np.arctan2(Y-CEN[1],X-CEN[0])-math.pi*.95)%(2*math.pi); hole=ss(c,11.6,10.4); rz=np.where(an<4.6,6.4-6.9*an/4.6,6.5); rampz=ss(c,14.8,14.0); z=np.where(an<4.6,z*(1-rampz)+rz*rampz,z*(1-ss(c,15,13))+6.4*ss(c,15,13)); z=z*(1-hole)+(-6.2-1.2*ss(c,8,2))*hole
    return z+.10*fbm(X/2,Y/2,3)*ss(z,1.5,4)
z=Zone('jungle',H,210,0,6,551,-9,34); z.land(.20,cut=-8.4); z.rough(1.15,scale=.28); F=z.F; h=z.h; r=random.Random(12); one=lambda f,*a: float(np.asarray(f(*[np.array([q*1.]) for q in a]))[0])
dP=lambda x,y: min(float(poly(np.array([x*1.]),np.array([y*1.]),P)[0]) for P in(PATH,PB,PC,PD)); dR=lambda x,y: float(poly(np.array([x*1.]),np.array([y*1.]),RIVER)[0]); dC=lambda x,y: math.hypot(x-CEN[0],y-CEN[1])
# ---- the pyramid: five steps, a room inside, a shrine on top ----
T=[22,18,14,10,6.6]; TH=3.6; top=PZ+TH*5; room=(-6,6,PY-6,PY+6); cor=(-23,23,PY-1.7,PY+1.7)
for i,s_ in enumerate(T):
    z0=PZ+i*TH-(.8 if i==0 else 0); hh=TH+(.8 if i==0 else 0); holes=[room,cor] if i==0 else [room] if i==1 else []
    hollow(F,'stone',PX-s_,PX+s_,PY-s_,PY+s_,z0,hh,holes)
    e=s_+.35; t=PZ+(i+1)*TH
    for sx,sy,w,d in((0,-1,e*2,.9),(0,1,e*2,.9),(-1,0,.9,e*2-1.8),(1,0,.9,e*2-1.8)): # overhanging lip with carved squares under it
        F.box('trim',PX+sx*(e-.45),PY+sy*(e-.45),t-.42,w,d,.44,solid=False)
    n=int(s_*2/2.2)
    for k in range(n):
        o=-s_+(k+.5)*s_*2/n
        for sx,sy in((0,-1),(0,1),(-1,0),(1,0)):
            if i==0 and sx and abs(o)<2.6 or sy==-1 and abs(o)<4.8: continue
            x,y=(PX+o,PY+sy*s_) if sy else (PX+sx*s_,PY+o); a=0 if sy else math.pi/2; F.box('trim',x,y,PZ+i*TH+.9,1.3,.34,1.3,a,solid=False); F.box('stone',x+sx*.10,y+sy*.10,PZ+i*TH+1.25,.6,.34,.6,a,solid=False)
hollow(F,'trim',-6,6,PY-6,PY+6,PZ-.3,.32,()) # floor of the room
F.stairs(PX,PY-27.6,PZ,PY-T[4],top,7.0,'trim')
for sx in(-1,1): # stair walls that end in blocks
    for i in range(5): y1=PY-T[i]; F.box('stone',PX+sx*4.1,(y1-2.2),PZ-.5,1.2,4.6,TH*(i+1)+.9); F.box('trim',PX+sx*4.1,y1-4.2,PZ+TH*(i+1)-.2,1.5,1.5,1.0)
for sx in(-1,1):
    for sy in(-1,1): z.column(PX+sx*4.2,PY+sy*3.6+.4,top,4.6,.62,'stone','trim')
F.box('trim',PX,PY+.4,top+4.6,11.4,10.2,.8); F.box('stone',PX,PY+.4,top+5.4,9.4,8.2,1.1); F.box('trim',PX,PY+.4,top+6.5,6.6,5.6,.7); F.box('stone',PX,PY+.4,top+7.2,4.0,3.4,1.3)
F.box('stone',PX,PY+1.2,top,2.6,1.6,1.0); F.box('gold',PX,PY+1.2,top+1.,2.9,1.9,.14,solid=False)
for i in range(5): F.box('gold',PX+(i-2)*.72,PY-1.5,top+8.5,.42,.30,1.5-.32*abs(i-2),solid=False)
for x,y in((PX-5,PY-2.4),(PX+5,PY-2.4),(PX-5,PY+4.2),(PX+5,PY+4.2)): F.tube('trim',x,y,top,.42,.52,.9,8,1,solid=True); F.torch.append((x,y,top+1.0))
for sx in(-1,1):
    for y in(-1.45,1.45): x=PX+sx*13; F.box('iron',x,PY+y*.98,PZ+1.7,.1,.34,.1,solid=False); F.tube('iron',x,PY+y*.80,PZ+1.75,.08,.16,.3,8,1); F.torch.append((x,PY+y*.80,PZ+2.1))
for x,y in((-5,PY-5),(5,PY-5),(-5,PY+5),(5,PY+5)): F.tube('trim',x,y,PZ,.4,.5,1.0,8,1,solid=True); F.torch.append((x,y,PZ+1.1))
F.tube('trim',0,PY,PZ,2.2,1.9,.6,24,1,solid=True); ch=z.model('chest__fantasy',2.2,(0,PY,PZ+.6),math.pi/2,frame=125)
for x,y,k in((-3.6,PY+3.2,.9),(3.8,PY+3.4,.8),(3.6,PY-3.6,.55),(-3.8,PY-3.2,.6)): pile(z,x,y,k,PZ)
# ---- the stone cobra, one and a half turns round the pyramid, head raised beside the stairs ----
body='snake'; belly='c_c9b57a_8'
turn=.835; N=230; pth=[];sz=[]; a0=-math.pi/2+.30
for i in range(N):
    t=i/(N-1); a=a0+.25+(1-t)*turn*2*math.pi; rad=27.6+5.2*(1-t)**1.0; e=abs(math.cos(a))**8+abs(math.sin(a))**8; rad*=1.0/ (e**(1/8))*.955; x,y=PX+math.cos(a)*rad,PY+math.sin(a)*rad; w=1.75*min(1,(t+.012)*3.4)**.6; pth.append((x,y,max(h(x,y),PZ-1)+w*.62+.3*math.sin(t*30)+5.6*sum(math.exp(-((x-gx)**2+(y-gy)**2)/30) for gx,gy in((-29,46),(29,46))))); sz.append((w*1.08,w))
bx,by,bz=pth[-1]; rise=[(bx,by,bz),(bx+3.4,by-1.9,bz+.6),(bx+5.2,by-3.0,bz+3.2),(bx+4.0,by-3.4,bz+7.2),(bx+3.2,by-4.0,bz+11.),(bx+3.2,by-5.6,bz+13.6)]
def cr(P,n):
    P=[Vector(p) for p in P]; O=[]; Q=[P[0]*2-P[1]]+P+[P[-1]*2-P[-2]]
    for i in range(1,len(Q)-2):
        for j in range(n): u=j/n; a,b,c,d=Q[i-1:i+3]; O.append(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
    return O+[P[-1]]
up_=cr(rise,14); m=len(up_); loft(z,body,pth,sz,16,solid=True,wob=.05)
def hood(t): k=max(0,1-abs((t-.74)/.26)); return 1.75+(3.0*(k*k*(3-2*k)))
loft(z,body,up_[1:],[(hood(i/(m-1)),1.75-.75*max(0,1-abs((i/(m-1)-.74)/.26))) for i in range(1,m)],22,solid=True,up=(0,1,.001),wob=.03)
for i in range(6,m-3,3): # belly plates on the front of the neck
    p=up_[i]; t=i/(m-1); d=(up_[i+1]-up_[i-1]).normalized(); s_=Vector((1,0,0)); f_=s_.cross(d).normalized(); f_=f_ if f_.y<0 else -f_; q=p+f_*(1.55-.62*max(0,1-abs((t-.74)/.26))); w=1.05+.5*max(0,1-abs((t-.74)/.26)); V=[tuple(q+s_*(sx*w)+d*(sd*.42)+f_*o) for o in(-.4,.22) for sd in(-1,1) for sx in(-1,1)]; F.add(belly,V,[(4,5,7,6),(0,1,5,4),(2,6,7,3),(1,3,7,5),(0,4,6,2)],[(0,0)]*8)
hx,hy,hz=up_[-1]; fw=[(0,1.6,.35),(0,.4,.62),(0,-1.2,.62),(0,-2.8,.30),(0,-4.2,-.05),(0,-5.0,-.35)]; loft(z,body,[(hx,hy+a,hz+b+.3) for _,a,b in fw],[(1.6,1.25),(2.15,1.35),(2.2,1.15),(1.75,.85),(1.15,.55),(.45,.22)],18,solid=True,up=(0,0,1),wob=.02)
loft(z,body,[(hx,hy+1.0,hz-.9),(hx,hy-.6,hz-1.35),(hx,hy-2.2,hz-1.9),(hx,hy-3.8,hz-2.35)],[(1.3,.6),(1.6,.5),(1.35,.38),(.5,.2)],14,solid=True); loft(z,'red',[(hx,hy-.4,hz-.75),(hx,hy-2.3,hz-1.3),(hx,hy-4.4,hz-1.15),(hx,hy-6.0,hz-1.7)],[(.5,.12),(.42,.10),(.24,.08),(.05,.04)],8)
for sx in(-1,1):
    loft(z,'white',[(hx+sx*.95,hy-3.5,hz-.1),(hx+sx*.95,hy-3.75,hz-1.0),(hx+sx*.92,hy-3.5,hz-1.75)],[(.24,.24),(.17,.17),(.02,.02)],8,up=(0,1,0)); loft(z,'white',[(hx+sx*.6,hy-3.3,hz-1.9),(hx+sx*.6,hy-3.5,hz-1.2)],[(.14,.14),(.02,.02)],7,up=(0,1,0)); z.ball('gold',hx+sx*1.72,hy-1.5,hz+1.05,.40,10); F.box('dark',hx+sx*1.98,hy-1.72,hz+.78,.12,.16,.56,.35*sx,solid=False); loft(z,body,[(hx+sx*1.35,hy-.1,hz+1.5),(hx+sx*1.75,hy-1.5,hz+1.62),(hx+sx*1.5,hy-2.7,hz+1.15)],[(.2,.16),(.46,.22),(.1,.1)],8)
# ---- ruins: gates, pillars, four idols ----
def gate(x,y,a,k=1.):
    c,s_=math.cos(a),math.sin(a); g=h(x,y)
    for o in(-1,1): px,py=x+c*o*2.7*k,y+s_*o*2.7*k; F.box('stone',px,py,g-1,1.5*k,1.5*k,1+4.6*k,a); F.box('trim',px,py,g+4.6*k-.3,1.9*k,1.9*k,.5,a,solid=False); F.box('trim',px-s_*-.78*k*0,py,g+1.4*k,1.62*k,1.62*k,.4,a,solid=False)
    F.box('stone',x,y,g+4.8*k,8.0*k,1.7*k,1.1*k,a); F.box('trim',x,y,g+5.9*k,6.2*k,1.4*k,.6*k,a); F.box('gold',x+s_*.9*k,y-c*.9*k,g+5.05*k,1.1*k,.16,.7*k,a,solid=False); z.keepout.append((x,y,4.6*k))
gate(-4.2,-48,-.25); gate(0,17,0,1.15);
def pillar(x,y,H_,br=False):
    g=h(x,y); F.box('trim',x,y,g-.6,1.7,1.7,1.0); n=int(H_/1.1)
    for i in range(n): F.box('stone' if i%3 else 'trim',x,y,g+.4+i*1.1,1.15,1.15,1.08,.06*math.sin(i*2.3+x),solid=False)
    F.box('x',x,y,g,1.2,1.2,.4+n*1.1,vis=False)
    if not br: F.box('trim',x,y,g+.4+n*1.1,1.8,1.8,.5,solid=False)
    z.keepout.append((x,y,1.7))
for i,(x,y,H_,b_) in enumerate(((-7,-38,5,1),(8,-34,6.6,0),(-11,4,5.5,0),(10,4,3.4,1),(-13,16,6.6,0),(13,17,6.6,0),(-22,17.5,3.3,1),(23,20,5,1),(-9,-60,3,1),(6,-58,4.4,1),(-33,56,5.5,0),(33,50,4,1))): pillar(x,y,H_,b_)
IDOL=[(-24,8.5),(24,8.5),(24,70),(-24,68)]
for i,(x,y) in enumerate(IDOL):
    g=h(x,y); F.tube('trim',x,y,g-1,2.6,2.4,1.35,8,1,solid=True); F.box('stone',x,y,g+.35,1.6,1.6,1.3); F.box('trim',x,y,g+1.65,2.,2.,.3); z.lathe('gold',x,y,[(.02,g+1.95),(.62,g+1.95),(.62,g+2.2),(.42,g+2.3),(.56,g+2.8),(.44,g+3.1),(.24,g+3.2),(.46,g+3.45),(.42,g+3.85),(.18,g+4.1),(.02,g+4.15)],14); z.keepout.append((x,y,3.4))
    for o in range(4): a=o*1.571+.785; F.box('trim',x+math.cos(a)*2.3,y+math.sin(a)*2.3,g-.4,.7,.7,1.7+.6*((o+i)%2),a)
BA=(-1.4,-24.2); BB=(-2.9,-3.4)
for k in range(14):
    if h(*BA)>4.6: break
    BA=(BA[0]+.02,BA[1]-.4)
for k in range(14):
    if h(*BB)>4.6: break
    BB=(BB[0],BB[1]+.4)
ropebridge(z,(*BA,h(*BA)+.15),(*BB,h(*BB)+.15),2.4,1.3); print('bridge',BA,h(*BA),BB,h(*BB))
for i in range(9): F.box('wood',-1.5,-84.5+i*1.02,1.45,2.8,.92,.14)
for sx in(-1.3,1.3):
    for y in(-84,-80,-76.6): F.box('wood',-1.5+sx,y,-7,.22,.22,9.2)
for x,y,q in((-14,-66,1.6),(12,-70,1.3),(-20,-34,1.5),(18,-6,1.6),(-34,2,1.8),(-44,8,1.4),(60,24,2.),(52,48,1.5),(16,86,2.),(-10,88,2.3),(36,-40,1.5),(-42,58,1.7),(-14,-24,1.2),(22,-30,1.3)): z.rock(x,y,q)
for _ in range(3000):
    if len(z.rocks)>74: break
    x,y=r.uniform(-72,76),r.uniform(-72,92); q=r.uniform(.6,2.2); d=dR(x,y)
    if not(4<d<8 or z.slope(x,y)>1.2) or dP(x,y)<q+2.6 or h(x,y)<-2 or dC(x,y)<17+q or max(abs(x-PX),abs(y-PY))<36 or any(math.hypot(x-m[0],y-m[1])<m[2]+q for m in z.keepout): continue
    z.rock(x,y,q,.0,(1,1,r.uniform(.8,1.4)),solid=q>.9)
# ---- everything green ----
clear=lambda m: (lambda x,y: dP(x,y)>m and max(abs(x-PX),abs(y-PY))>34+m*.4 and dC(x,y)>16.5 and dR(x,y)>7.4)
z.plant('tree',92,(-78,80,-70,98),3.2,26,3.6,1.6,.62,ok=clear(3.0)); z.plant('palm',52,(-60,70,-84,60),1.4,9,3.2,1.2,.6,ok=clear(2.6))
for l in z.TR.values(): l[:]=[(a,b,c,d,round(g*(1.55 if (i*7)%5==0 else 1.15),2)) for i,(a,b,c,d,g) in enumerate(l)]
fern=[];broad=[];vine=[]
for L,num,gap,sz_ in((fern,430,1.,(.8,1.9)),(broad,210,1.6,(1.1,2.4))):
    for _ in range(26000):
        if len(L)>=num: break
        x,y=r.uniform(-76,78),r.uniform(-70,96); g=h(x,y)
        if g<1.9 or z.slope(x,y)>.8 or dP(x,y)<2.1+r.random()*r.random()*9*(.2+.8*(r.random()>.5)) or max(abs(x-PX),abs(y-PY))<33.5 or dC(x,y)<15.2 or any(math.hypot(x-m[0],y-m[1])<m[2]*.8 for m in z.keepout) or any(abs(x-q[0])<gap and abs(y-q[1])<gap for q in L): continue
        L.append([round(x,2),round(y,2),round(g-.05,2),round(r.uniform(*sz_),2),1])
for a in range(70):
    t=a/70*6.283; c,s_=math.cos(t),math.sin(t); x,y=CEN[0]+c*11.3,CEN[1]+s_*11.3
    if r.random()<.6: vine.append([round(x,2),round(y,2),round(h(CEN[0]+c*12.6,CEN[1]+s_*12.6)+.25,2),round(r.uniform(1.5,4.5),1),1])
for i,s_ in enumerate(T):
    for _ in range(22-i*3):
        o=r.uniform(-s_,s_); q=r.choice(((0,-1),(0,1),(-1,0),(1,0)))
        if q[1]==-1 and abs(o)<5.4 or i==0 and q[0] and abs(o)<2.4: continue
        x,y=(PX+o,PY+q[1]*(s_+.5)) if q[1] else (PX+q[0]*(s_+.5),PY+o); vine.append([round(x,2),round(y,2),round(PZ+(i+1)*TH+.1,2),round(r.uniform(1.2,3.6),1),1])
for _ in range(5000):
    if len(vine)>=210: break
    x,y=r.uniform(-74,20),r.uniform(-4,60); g=h(x,y)
    if g<9 or z.slope(x,y)<1.6 or max(abs(x-PX),abs(y-PY))<34: continue
    vine.append([round(x,2),round(y,2),round(g+.4,2),round(r.uniform(3,8),1),1])
wx,wy=-60,20.
z.place.update(ferns=fern,broad=broad,vines=vine,falls=[[-53,26.4,5.6,2.4,h(-53,29.5)+.35,0.]],idols=[[x,y,round(h(x,y)+4.4,2)] for x,y in IDOL],path=[PATH,PB,PC,PD],head=[hx,hy,hz],top=top,cen=[*CEN])
print('ferns',len(fern),'broad',len(broad),'vines',len(vine),'cobra head',[round(q,1) for q in(hx,hy,hz)],'cliff',[round(h(-53,q),1) for q in range(20,40,2)])
z.finish(lm=2048,split=2.2)
