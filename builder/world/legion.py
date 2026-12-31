"""Legion: a black fortress on a dead island. Road, ravine, helm gate, hall of the empty army, crypt, prison, vault"""
from zone import *; from extra import *
P=14.0 # height of the fortress floor
def road(Y): t=np.clip((Y+72)/38,0,1); return 2.3+(P-2.3)*t*t*(3-2*t)
def H(X,Y):
    X=np.asarray(X,float); Y=np.asarray(Y,float); a=np.arctan2(Y-10,X); r=np.hypot(X,(Y-12)*.92)/(1+.07*np.sin(a*3+1)+.05*np.sin(a*7+2)+.05*fbm(X/11,Y/11,3)); n=fbm(X/8,Y/8,4)
    b=road(Y)+n*.8; g=ss(np.abs(X),12,30)*ss(Y,-70,-44)*(5+9*fbm(X/10+3,Y/10,4)); b=b+np.maximum(g,0)*ss(-Y,14,26); w=ss(np.abs(X),4.5,2.6)*ss(-Y,28,34); b=b*(1-w)+road(Y)*w
    f=ss(np.maximum(np.abs(X)/49,np.abs(Y-46)/66),1.06,.98)*ss(Y,-15,-13); b=b*(1-f)+P*f
    m=ss(np.maximum(np.abs(X)-50,Y-112),0,14)*ss(Y,-18,2)*(20+34*np.abs(fbm(X/13+9,Y/13,5))); b=b+m
    c=ss(np.abs(Y+22+2.2*np.sin(X*.09)+1.5*fbm(X/9,Y/9+5,3)),9.2,6.4); b=b*(1-c)+(1.6+.5*n)*c
    sh=ss(r,112,86); s2=ss(-Y,84,70); sh=np.minimum(sh,s2*.999+.001*sh); return -7+(b+7)*sh
z=Zone('legion',H,256,0,16,513,-8,70,full=True); z.land(.42,cut=-7.02); z.rough(1.5,scale=.24,out=.2); F=z.F; h=z.h; r=random.Random(66); S_='stone'; T_='trim'; I_='iron'; K_='c_17161a_7'; SOUL=[]; LAMP=[]; RED=[]
def crv(P,S,n=5): # more points along a line so it bends instead of kinking
    P=[Vector(p) for p in P]; O=[];R=[]
    for i in range(len(P)-1):
        a,b,c,d=P[max(0,i-1)],P[i],P[i+1],P[min(len(P)-1,i+2)]
        for k in range(n+(i==len(P)-2)): t=k/n; O.append(tuple(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))); R.append(tuple(u+(v-u)*t for u,v in zip(S[i],S[i+1])))
    return O,R
G1='n_2fe0a0'; E1='n_54ffc4'; R1='n_ff2a18'
def spike(x,y,q,w,t,m=S_,a=0): V=[(x+math.cos(a+k*1.5708+.785)*w*.707,y+math.sin(a+k*1.5708+.785)*w*.707,q) for k in range(4)]+[(x,y,q+t)]; F.add(m,V,[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],[(0,0),(w,0),(0,0),(w,0),(w/2,t)])
def soul(x,y,q,k=1.): SOUL.append([round(x,2),round(y,2),round(q,2),k])
def torch(x,y,q,a): F.torchat(x,y,q,a); LAMP.append((x+math.cos(a)*.5,y+math.sin(a)*.5,q+.3))
def bowl(x,y,q,k=1.,green=True):
    z.lathe(I_,x,y,[(.55*k,q),(.30*k,q+.10*k),(.16*k,q+.5*k),(.20*k,q+.9*k),(.62*k,q+1.15*k),(.74*k,q+1.45*k),(.64*k,q+1.45*k),(.3*k,q+1.25*k),(.01,q+1.22*k)],10,sm=False); F.box('x',x,y,q,1.*k,1.*k,1.5*k,vis=False)
    for i in range(5): spike(x+math.cos(i*1.257)*.70*k,y+math.sin(i*1.257)*.70*k,q+1.4*k,.13*k,.55*k,I_,i*1.257)
    if green: soul(x,y,q+1.35*k,1.7*k)
    else: F.torch.append((x,y,q+1.5*k)); LAMP.append((x,y,q+1.9*k))
# ---- a sentinel: hooded stone giant leaning on a sword ----
def sentinel(x,y,a,k,q=None):
    q=h(x,y) if q is None else q; F.box(S_,x,y,q-1.5,3.0*k,3.0*k,2.1,a); F.box(T_,x,y,q+.6,2.5*k,2.5*k,.35,a); q+=.95; ca,sa=math.cos(a),math.sin(a); at=lambda f,s,t:(x+(ca*f-sa*s)*k,y+(sa*f+ca*s)*k,q+t*k)
    prof=[(0,1.02,.95),(.5,.94,.86),(1.6,.80,.72),(2.8,.70,.60),(3.6,.74,.58),(4.3,.92,.62),(4.75,.86,.56),(5.05,.46,.44)]; loft(z,S_,[at(-.05,0,t) for t,_,_ in prof],[(w*k,d*k) for _,w,d in prof],K=22,up=(ca,sa,0),wob=.10,cap=True,solid=False)
    for i in range(11): t=i/10*6.283; w=.90; loft(z,S_,[at(math.cos(t)*.86*w-.05,math.sin(t)*.98*w,.0),at(math.cos(t)*.72*w-.05,math.sin(t)*.80*w,1.6),at(math.cos(t)*.52*w-.05,math.sin(t)*.66*w,3.4)],[(.13*k,.10*k),(.10*k,.08*k),(.03*k,.03*k)],K=6,up=(ca,sa,0))
    hood=[(-.42,4.7,.30,.36),(-.34,5.3,.46,.50),(-.10,5.72,.52,.52),(.20,5.86,.44,.40),(.46,5.72,.30,.26)]; loft(z,S_,[at(f,0,t) for f,t,_,_ in hood],[(w*k,d*k) for _,_,w,d in hood],K=16,up=(0,0,1)); loft(z,K_,[at(.30,0,5.42),at(.52,0,5.30)],[(.34*k,.42*k),(.27*k,.36*k)],K=14)
    for s in(-1,1): u=at(.55,s*.13,5.42); F.box(E1,u[0],u[1],u[2],.05*k,.11*k,.05*k,a,solid=False); loft(z,S_,[at(-.05,s*.80,4.45),at(.35,s*.86,3.7),at(.80,s*.42,3.25),at(.92,s*.10,3.15)],[(.34*k,.32*k),(.31*k,.30*k),(.25*k,.24*k),(.15*k,.15*k)],K=12); loft(z,S_,[at(.62,s*.60,3.40),at(.66,s*.64,2.6)],[(.24*k,.10*k),(.05*k,.04*k)],K=8)
    u=at(.98,0,0); F.box(I_,u[0],u[1],u[2],.10*k,.34*k,2.85*k,a,solid=False); F.box(I_,u[0],u[1],u[2]+2.85*k,.16*k,1.25*k,.16*k,a,solid=False); F.tube(K_,u[0],u[1],u[2]+3.0*k,.06*k,.05*k,.62*k,8,1); z.ball(I_,u[0],u[1],u[2]+3.68*k,.11*k,8); F.box('x',x,y,q,1.6*k,1.6*k,5.8*k,a,vis=False); z.keepout.append((x,y,2.4*k))
for y in(-66,-53,-40): [sentinel(s*8.4,y,0 if s<0 else math.pi,.92) for s in(-1,1)]
# ---- the bridge over the ravine ----
F.box(S_,0,-22,P-1.5,6.6,21.4,1.5); F.box('path',0,-22,P-.005,5.2,21.2,.02,solid=False)
for s in(-1,1):
    for i in range(9): y=-31.2+i*2.3; hh=1.15 if r.random()<.72 else r.uniform(.25,.7); F.box(T_,s*3.05,y,P,.5,2.26,hh); i%2==0 and spike(s*3.05,y,P+hh,.5,.9,T_)
for y in(-29,-22,-15):
    F.box(S_,0,y,.5,5.4,2.2,P-2); [F.box(S_,0,y+d,P-1.5-.55*(3-k_),6.2,1.1,.6,solid=False) for k_ in range(3) for d in(-1.1-.5*k_,1.1+.5*k_)]
for s in(-1,1): bowl(s*3.05,-11.2,P,1.05); bowl(s*3.6,-33.2,h(s*3.6,-33.2),1.0)
# ---- the helm gate ----
gy=-6
for s in(-1,1):
    x=s*10.4; F.box(S_,x,gy,P-3,8.4,9,27); F.box(T_,x,gy,P+8,9.0,9.6,.7); F.box(T_,x,gy,P+17,9.0,9.6,.7); F.box(T_,x,gy,P+24,9.6,10.2,.9)
    for i in range(4):
        for j in range(4):
            if i in(0,3) or j in(0,3): spike(x+(i-1.5)*2.7,gy+(j-1.5)*2.9,P+24.9,1.5,4.6 if (i+j)%2 else 3.0,S_)
    spike(x,gy,P+24.9,5.4,13,'roof'); 
    for q in(4,12.5,20.5): F.box(K_,x,gy-4.52,P+q,.62,.12,2.6,solid=False); F.box(R1 if q>12 else 'glow',x,gy-4.56,P+q+.3,.22,.06,2.0,solid=False)
    for e in(-1,1): loft(z,S_,[(x+e*4.3,gy-4.6,P-3),(x+e*4.2,gy-4.4,P+7),(x+e*4.1,gy-4.2,P+15)],[(.9,1.1),(.65,.8),(.3,.4)],K=4,smooth=False); loft(z,S_,[(x+e*4.3,gy+4.6,P-3),(x+e*4.2,gy+4.4,P+7),(x+e*4.1,gy+4.2,P+15)],[(.9,1.1),(.65,.8),(.3,.4)],K=4,smooth=False)
    F.banner(x,gy-4.62,P+15.5,2.1,-math.pi/2)
F.box(S_,-4.6,gy,P,3.4,7,17); F.box(S_,4.6,gy,P,3.4,7,17); F.box(S_,0,gy,P+8.4,12.6,7,8.6)
# helm: brow, cheek plates, nose guard, burning eyes, teeth over the way in, and two horns
fy=gy-3.6
F.add('c_6a665f_47',[(-6.2,fy,P+17.6),(6.2,fy,P+17.6),(5.6,fy-1.5,P+14.2),(-5.6,fy-1.5,P+14.2),(0,fy-2.5,P+13.4),(0,fy-.9,P+19.6)],[(3,4,5,0),(4,2,1,5)],[(0,0),(6,0),(6,4),(0,4),(3,4),(3,0)])
for s in(-1,1):
    F.add('c_6a665f_47',[(s*6.1,fy-.2,P+14),(s*5.4,fy-1.3,P+13.6),(s*3.1,fy-1.7,P+11.4),(s*2.9,fy-1.2,P+5.2),(s*4.7,fy-.5,P+3.2),(s*6.1,fy-.2,P+5.4)],[(0,1,2,3,4,5)[::s]],[(0,0),(1,0),(3,2),(3,8),(1,10),(0,8)]); F.add(E1,[(s*1.0,fy-1.35,P+12.4),(s*4.9,fy-.75,P+13.7),(s*4.5,fy-.78,P+12.75),(s*1.5,fy-1.2,P+11.7)],[(0,1,2,3)[::-s]],[(0,0),(1,0),(1,1),(0,1)])
    horn=[(s*5.6,fy-.2,P+15.6),(s*8.2,fy-1.5,P+17.2),(s*10.6,fy-2.3,P+20.6),(s*11.0,fy-2.5,P+24.8),(s*9.4,fy-2.4,P+28.6),(s*7.8,fy-2.2,P+30.8)]; loft(z,'c_2b2723_6',*crv(horn,[(1.25,1.25),(1.12,1.12),(.92,.92),(.66,.66),(.34,.34),(.04,.04)],6),K=18,wob=.16); 
    for i in range(1,4): p=horn[i]; F.tube(I_,p[0],p[1],p[2]-.1,1.24-.24*i,1.24-.24*i,.3,14,1)
F.add('c_6a665f_47',[(-.55,fy-1.5,P+14.4),(.55,fy-1.5,P+14.4),(.75,fy-1.3,P+8.6),(-.75,fy-1.3,P+8.6),(0,fy-2.5,P+14.2),(0,fy-2.2,P+8.2)],[(0,4,5,3),(4,1,2,5)],[(0,0),(1,0),(1,5),(0,5),(.5,0),(.5,5)])
for sx in(-1,1):
    for E_ in([(sx*6.1,fy-.3,P+14),(sx*6.1,fy-.3,P+5.4),(sx*4.7,fy-.6,P+3.2),(sx*2.9,fy-1.3,P+5.2),(sx*3.1,fy-1.8,P+11.4),(sx*5.4,fy-1.4,P+13.6)],[(sx*6.3,fy-.1,P+17.5),(sx*5.7,fy-1.6,P+14.1),(0,fy-2.65,P+13.3)],[(sx*6.2,fy-.1,P+17.7),(0,fy-1.,P+19.75)]): loft(z,I_,E_,[(.17,.17)]*len(E_),K=7); [z.ball(I_,(A[0]+(B[0]-A[0])*u),(A[1]+(B[1]-A[1])*u)-.12,(A[2]+(B[2]-A[2])*u),.16,8) for A,B in zip(E_,E_[1:]) for u in(.12,.37,.62,.87)]
for i in range(9): x=(i-4)*.66; w=.42; t=2.3-.18*abs(i-4); V=[(x-w/2,fy-.2,P+8.5),(x+w/2,fy-.2,P+8.5),(x+w/2,fy+.35,P+8.5),(x-w/2,fy+.35,P+8.5),(x,fy+.05,P+8.5-t)]; F.add('c_8f8468_6',V,[(1,0,4),(2,1,4),(3,2,4),(0,3,4)],[(0,0),(.4,0),(.4,.4),(0,.4),(.2,2)])
for i in range(9): x=(i-4)*.72; F.box(I_,x,gy+1.4,P+6.3,.14,.14,2.6,solid=False); spike(x,gy+1.4,P+6.3,.2,-.6,I_)
for q in(6.9,7.9): F.box(I_,0,gy+1.4,P+q,6,.12,.14,solid=False)
for s in(-1,1): torch(s*2.9,gy-2,P+3.4,0 if s<0 else math.pi); torch(s*2.9,gy+2.4,P+3.4,0 if s<0 else math.pi)
# ---- curtain walls with spikes and buttresses ----
def wall(x0,y0,x1,y1,hh=11,out=1):
    L=math.hypot(x1-x0,y1-y0); a=math.atan2(y1-y0,x1-x0); nx,ny=math.sin(a)*out,-math.cos(a)*out; F.box(S_,(x0+x1)/2,(y0+y1)/2,P-4,L,2.4,hh+4,a); F.box(T_,(x0+x1)/2,(y0+y1)/2,P+hh,L,3.0,.5,a); k=round(L/2.1)
    for i in range(k): t=(i+.5)/k; spike(x0+(x1-x0)*t+nx*.9,y0+(y1-y0)*t+ny*.9,P+hh+.5,1.15,2.5 if i%3 else 4.2,S_,a)
    for i in range(1,round(L/8)): t=i/round(L/8); x,y=x0+(x1-x0)*t,y0+(y1-y0)*t; loft(z,S_,[(x+nx*2.0,y+ny*2.0,P-4),(x+nx*1.7,y+ny*1.7,P+4),(x+nx*1.1,y+ny*1.1,P+9)],[(.8,1.5),(.7,1.0),(.5,.3)],K=4,smooth=False,solid=False,up=(nx,ny,0)); F.box('x',x+nx*1.8,y+ny*1.8,P-2,1.4,1.8,8,a,vis=False)
wall(-14.6,gy,-46,gy); wall(14.6,gy,46,gy); wall(-46,gy,-46,30,out=1); wall(46,30,46,gy,out=1)
for sx in(-1,1):
    x=sx*46; F.tube(S_,x,gy,P-5,4.6,3.9,20,12,1,solid=True); F.tube(T_,x,gy,P+15,4.5,4.7,.8,12,1); [spike(x+math.cos(i*.785)*3.8,gy+math.sin(i*.785)*3.8,P+15.8,1.5,3.2,S_,i*.785) for i in range(8)]; z.lathe('roof',x,gy,[(3.4,P+15.8),(1.5,P+20),(.35,P+25.5),(.01,P+27)],12,sm=False)
# ---- courtyard ----
bowl(0,11,P,2.6); z.keepout.append((0,11,4)); [F.box(T_,math.cos(i*.785)*4.6,11+math.sin(i*.785)*4.6,P,.9,.9,.5+.35*(i%2),i*.785) for i in range(8)]
def cage(x,y,q,k=1.,drop=2.4):
    F.tube(K_,x,y,q-drop,.03,.03,drop,6,0); c=q-drop-2.0*k
    for t in(0,.62,1.25,1.9): F.tube(I_,x,y,c+t*k,.56*k,.56*k,.06,14,1,solid=False)
    for i in range(10): F.box(I_,x+math.cos(i*.628)*.55*k,y+math.sin(i*.628)*.55*k,c,.045,.045,1.95*k,solid=False)
    z.lathe(I_,x,y,[(.58*k,c+1.95*k),(.2*k,c+2.25*k),(.04*k,c+2.5*k)],14)
for x,y,s in((-13,6,1),(13,6,-1),(-15,19,1),(16,19,-1)):
    F.tube('wood',x,y,P-.3,.26,.20,6.8,9,1); F.box('wood',x+s*1.5,y,P+6.1,3.4,.26,.28); F.box('wood',x+s*.7,y,P+5.0,.18,.18,1.7,solid=False); F.box('x',x,y,P,.5,.5,6,vis=False); cage(x+s*2.7,y,P+6.1,1.,1.1+r.random()*.8); z.keepout.append((x,y,1.5))
for i in range(26):
    x=r.choice([-1,1])*r.uniform(20,42); y=r.uniform(0,28)
    if x<-21 and y>16: continue
    a=r.uniform(-.12,.12)
    if any(math.hypot(x-u,y-v)<1.8 for u,v,_ in z.keepout): continue
    F.tube('wood',x,y,P-.3,.055,.04,r.uniform(2.6,4.2),6,1); q=P+r.uniform(2.4,3.8); z.keepout.append((x,y,.5))
# ribs of something that once lived here
bn=['c_9d917a_8','c_8f846e_8','c_a69a84_8']
for i in range(9):
    y=1+i*1.75; w=3.1*math.sin(.5+i*.29)+.5; top=P+4.7*math.sin(.6+i*.27)
    for s_ in(-1,1):
        if (i,s_) in((2,1),(6,-1)): pth=[(-31+s_*.2,y,top),(-31+s_*w*.55,y+.1,top+.15),(-31+s_*w*.95,y+.2,top-.9)]; sz=[(.26,.20),(.20,.15),(.10,.08)]
        else: pth=[(-31+s_*.2,y,top),(-31+s_*w*.62,y+.1,top+.05),(-31+s_*w*1.08,y+.3,P+(top-P)*.62),(-31+s_*w*1.12,y+.5,P+(top-P)*.24),(-31+s_*w*.74,y+.7,P-.3)]; sz=[(.27,.20),(.21,.15),(.18,.13),(.16,.11),(.07,.06)]
        O,Q=crv(pth,sz,6); loft(z,bn[i%3],O,Q,K=12,wob=.22)
    loft(z,bn[(i+1)%3],[(-31,y-.55,top+.10),(-31,y-.35,top+.16),(-31,y+.30,top+.16),(-31,y+.55,top+.08)],[(.22,.20),(.42,.36),(.42,.36),(.22,.20)],K=14,wob=.25); O,Q=crv([(-31,y,top+.4),(-31,y+.25,top+1.0),(-31,y+.55,top+1.45)],[(.10,.20),(.07,.14),(.02,.05)],4); loft(z,bn[i%3],O,Q,K=8,wob=.2)
# its skull, half sunk in the dirt
sk=(-31.2,-2.6,P+.1); O,Q=crv([(sk[0],sk[1]+1.7,sk[2]+1.5),(sk[0],sk[1]+.9,sk[2]+1.55),(sk[0],sk[1]-.4,sk[2]+1.15),(sk[0],sk[1]-1.9,sk[2]+.65),(sk[0],sk[1]-3.0,sk[2]+.38)],[(.55,.50),(1.05,.85),(.82,.66),(.55,.42),(.24,.20)],6); loft(z,bn[0],O,Q,K=20,wob=.22)
for s_ in(-1,1): z.ball(K_,sk[0]+s_*.66,sk[1]+.05,sk[2]+1.42,.34,12); z.ball(E1,sk[0]+s_*.80,sk[1]-.08,sk[2]+1.44,.07,8); O,Q=crv([(sk[0]+s_*.7,sk[1]+1.2,sk[2]+1.9),(sk[0]+s_*1.7,sk[1]+1.9,sk[2]+2.7),(sk[0]+s_*2.0,sk[1]+1.2,sk[2]+4.0),(sk[0]+s_*1.5,sk[1]+.1,sk[2]+4.8)],[(.34,.34),(.27,.27),(.15,.15),(.02,.02)],6); loft(z,'c_2b2723_6',O,Q,K=12,wob=.18); [F.add(bn[2],[(sk[0]+s_*(.62-.09*k)-.09,sk[1]-.9-k*.42,sk[2]+.55-.05*k),(sk[0]+s_*(.62-.09*k)+.09,sk[1]-.9-k*.42,sk[2]+.55-.05*k),(sk[0]+s_*(.62-.09*k),sk[1]-1.08-k*.42,sk[2]+.55-.05*k),(sk[0]+s_*(.62-.09*k),sk[1]-.98-k*.42,sk[2]+.02-.02*k)],[(1,0,3),(2,1,3),(0,2,3)],[(0,0)]*4) for k in range(5)]
F.box('x',-31.2,-2.8,P,2,4,2,vis=False); z.keepout+=[(-31,1+i*3,4) for i in range(6)]+[(-31,-3,3)]
# ---- the great hall ----
X0,X1,Y0,Y1=-13.5,13.5,28,78; HH=17
def side(x,s,doors):
    ys=[Y0]+[v for d in doors for v in(d-1.7,d+1.7)]+[Y1]
    for a,b in zip(ys[::2],ys[1::2]): F.box(S_,x+s*.8,(a+b)/2,P-2,1.6,b-a,HH+2)
    for d in doors: F.box(S_,x+s*.8,d,P+4.4,1.6,3.4,HH-4.4); F.box(T_,x+s*.7,d-1.85,P,1.9,.4,4.4); F.box(T_,x+s*.7,d+1.85,P,1.9,.4,4.4); F.box(T_,x+s*.7,d,P+4.2,1.9,4.1,.5)
side(X0,-1,[40]); side(X1,1,[40])
for s in(-1,1): F.box(S_,s*9.15,Y0-.8,P-2,11.9,1.6,HH+2); 
F.box(S_,0,Y0-.8,P+8.2,6.4,1.6,HH-8.2); [F.box(T_,s*3.35,Y0-1.0,P,.7,2.2,8.4) for s in(-1,1)]; F.box(T_,0,Y0-1.0,P+8.1,8,2.2,.8); spike(0,Y0-1,P+8.9,3.2,4.4,T_)
for s in(-1,1): F.box(S_,s*3.3,Y1+.8,P-2,12.6-1.0,1.6,HH+2) if 0 else None
F.box(S_,0,Y1+.8,P-2,15.4,1.6,HH+2); [F.box(S_,s*12.6,Y1+.8,P-2,3.4,1.6,HH+2) for s in(-1,1)]; [F.box(S_,s*9.3,Y1+.8,P+4.2,3.4,1.6,HH-4.2) for s in(-1,1)]
# the way in, framed by its own two great swords
for s in(-1,1): torch(s*3.9,Y0-1.9,P+3.6,-math.pi/2); F.banner(s*7.6,Y0-1.7,P+13,2.0,-math.pi/2)
RB=[Y0+1+i*8 for i in range(7)]; HOLE=(49,59)
for y in RB:
    for s in(-1,1):
        x=s*6.6
        F.box(T_,x,y,P,2.2,2.2,.6); F.tube(S_,x,y,P+.6,.80,.74,10.4,10,1,solid=True); [F.tube(T_,x+math.cos(i*1.571+.785)*.82,y+math.sin(i*1.571+.785)*.82,P+.6,.17,.17,10.4,8,1) for i in range(4)]; F.tube(T_,x,y,P+5.4,1.08,1.08,.35,10,1); z.lathe(T_,x,y,[(.95,P+10.9),(1.35,P+11.5),(1.45,P+12.1)],10,sm=False)
        arc=[(x+s*(3.45-3.45*math.cos(t)) if 0 else x+(-s)*0+0,y,0) for t in(0,)]
        N=9; loft(z,T_,[(x-s*(6.6*(1-math.cos(k/N*1.5708))),y,P+12+4.6*math.sin(k/N*1.5708)) for k in range(N+1)],[(.42,.5)]*(N+1),K=6,smooth=False); loft(z,T_,[(x+s*(6.4*(1-math.cos(k/N*1.5708))),y,P+12+4.6*math.sin(k/N*1.5708)*.95) for k in range(N+1)],[(.36,.42)]*(N+1),K=6,smooth=False)
        if RB[0]<y: torch(x-s*.95,y,P+3.5,math.pi if s>0 else 0) if (RB.index(y)%2) else None
for a,b in((Y0-1.6,HOLE[0]),(HOLE[1],Y1+1.6)): F.box(S_,0,(a+b)/2,P+HH,30.2,b-a,1.1)
for s in(-1,1): F.box(S_,s*10.4,54,P+HH,9.4,10,1.1)
for i in range(16): t=i/16*6.283; F.box(S_,math.cos(t)*5.6,54+math.sin(t)*4.9,P+HH+.05,r.uniform(1,2.4),r.uniform(1,2.4),1.0,r.random()*3,solid=False)
for i in range(22): x,y=r.gauss(0,2.7),54+r.gauss(0,2.6); (abs(x)>1.7 or r.random()<.25) and F.box(S_,x,y,P-.1,r.uniform(.2,.75),r.uniform(.2,.75),r.uniform(.12,.5),r.random()*3)
F.box('roof',-7.6,53,P+HH+3.6,1,1,.1,solid=False) if 0 else None
for s in(-1,1): V=[(s*15.6,Y0-2,P+HH+1.1),(s*15.6,Y1+2,P+HH+1.1),(s*5.8,Y1+2,P+HH+6),(s*5.8,Y0-2,P+HH+6)]; F.add('roof',V,[(0,1,2,3)[::s]],[(0,0),(50,0),(50,11),(0,11)]); F.add('roof',[(s*5.8,Y0-2,P+HH+6),(s*5.8,Y1+2,P+HH+6),(s*5.8,Y1+2,P+HH+1.1),(s*5.8,Y0-2,P+HH+1.1)],[(0,1,2,3)[::s]],[(0,0),(50,0),(50,5),(0,5)])
for i in range(13): [spike(s*5.8,Y0+i*4.1,P+HH+5.8,.9,3.0,S_) for s in(-1,1)]
for y in(Y0-1.6,Y1+1.6): F.add(S_,[(-15.6,y,P+HH+1),(15.6,y,P+HH+1),(5.8,y,P+HH+6.1),(-5.8,y,P+HH+6.1)],[(0,1,2,3),(3,2,1,0)],[(0,0),(31,0),(21,5),(10,5)])
# tall slit windows, green fire behind some of them
for y in(33,48,56,64,72):
    for s in(-1,1): F.box(K_,s*13.42,y,P+7,.12,1.5,5.6,solid=False); F.box(G1 if (y+s)%3 else R1,s*13.36,y,P+7.3,.04,.12,5.0,solid=False); F.box(G1 if (y+s)%3 else R1,s*13.36,y,P+9.6,.04,1.0,.12,solid=False)
# ---- the empty army ----
def knight(x,y,a,k=1.,arm=0,q=P):
    ca,sa=math.cos(a),math.sin(a); at=lambda f,s,t:(x+(ca*f-sa*s)*k,y+(sa*f+ca*s)*k,q+t*k); M='c_80838d_47'; N='c_3c3d44_67'; up=(ca,sa,0); F.box(T_,x,y,q-.02,.95*k,.95*k,.20,a,solid=False); b=.18
    for s in(-1,1):
        loft(z,M,[at(.10,s*.16,b),at(.0,s*.16,b+.10),at(0,s*.155,b+.48),at(.03,s*.15,b+.54),at(0,s*.13,b+.92)],[(.085,.15),(.075,.09),(.075,.08),(.092,.10),(.11,.115)],K=13,up=up); loft(z,M,[at(0,s*.25,b+1.50),at(.02,s*.33,b+1.46),at(.03,s*.37,b+1.32)],[(.14,.15),(.17,.17),(.10,.12)],K=13,up=up); loft(z,N,[at(.0,s*.34,b+1.42),at(.03,s*.38,b+1.10),at(.20,s*.33 if s>0 else s*.30,b+.98)],[(.07,.07),(.062,.062),(.055,.055)],K=11,up=up); spike(*at(0,s*.36,b+1.55),.09*k,.20*k,M,a)
    loft(z,M,[at(0,0,b+.84),at(0,0,b+.98),at(.02,0,b+1.22),at(.03,0,b+1.42),at(0,0,b+1.54)],[(.20,.15),(.165,.13),(.225,.17),(.24,.165),(.10,.09)],K=18,up=up); loft(z,M,[at(0,0,b+.66),at(0,0,b+.90)],[(.27,.22),(.18,.14)],K=18,up=up)
    loft(z,M,[at(0,0,b+1.52),at(.01,0,b+1.62),at(.02,0,b+1.78),at(.0,0,b+1.90),at(0,0,b+1.95)],[(.095,.10),(.118,.135),(.122,.14),(.075,.09),(.01,.01)],K=18,up=up); u=at(.150,0,b+1.74); F.box(K_,u[0],u[1],u[2],.02*k,.17*k,.035*k,a,solid=False)
    for s in(-1,1): u=at(.158,s*.045,b+1.745); F.box(E1,u[0],u[1],u[2],.012*k,.030*k,.018*k,a,solid=False); loft(z,'c_2b2723_6',[at(0,s*.10,b+1.82),at(-.02,s*.20,b+1.90),at(-.02,s*.23,b+2.08)],[(.035,.035),(.026,.026),(.004,.004)],K=6)
    for i in range(7): t=(i-3)*.52; u0=at(math.cos(t)*.20,math.sin(t)*.24,b+.92); u1=at(math.cos(t)*.29,math.sin(t)*.31,b+.62); loft(z,M,[u0,u1],[(.075,.018),(.095,.016)],K=6,up=up)
    loft(z,N,[at(0,0,b+.90),at(0,0,b+.96)],[(.20,.165),(.20,.165)],K=18,up=up); loft(z,M,[at(.155,0,b+1.02),at(.205,0,b+1.24),at(.175,0,b+1.44)],[(.03,.02),(.05,.028),(.02,.015)],K=8,up=(0,0,1)); loft(z,'c_3a1012_9',[at(-.17,0,b+1.46),at(-.23,0,b+1.0),at(-.30,0,b+.5),at(-.34,0,b+.04)],[(.24,.03),(.30,.045),(.37,.05),(.42,.05)],K=12,up=up,wob=.25)
    u=at(.24,.33,0); F.tube('c_2a1c12_8',u[0],u[1],u[2]+b,.018*k,.018*k,2.35*k,6,1); u=at(.24,.33,b+2.35); 
    if arm: F.add(M,[at(.24,.33,b+2.42),at(.24,.02,b+2.30),at(.24,.06,b+1.96),at(.24,.33,b+2.08),at(.24,.50,b+2.20)],[(0,1,2,3),(3,2,1,0),(0,3,4),(4,3,0)],[(0,0)]*5)
    spike(u[0],u[1],u[2],.07*k,.42*k,M,a); F.box('x',x,y,q,.6,.6,2.2,a,vis=False)
for i in range(7):
    y=33+i*3.1+(8.2 if i>4 else 0)
    if 45.5<y<62: continue
    for s in(-1,1): knight(s*3.9,y,math.pi if s>0 else 0,1.05,i%2)
for y in(47,61.5,65.5,69.5): [knight(s*3.9,y,math.pi if s>0 else 0,1.05,1) for s in(-1,1)]
for y in(34.5,46,50.5,55,59.5,64): [knight(s*11.3,y,math.pi if s>0 else 0,1.1,0) for s in(-1,1)]
# summoning ring under the hole in the roof
for q_,w in((3.4,.10),(2.7,.06),(1.2,.07)):
    n=int(q_*14)
    for i in range(n): t=i/n*6.283; (r.random()<.86) and F.box(G1,math.cos(t)*q_,54+math.sin(t)*q_,P+.02,w,q_*6.283/n*1.02,.025,t,solid=False)
for i in range(7): t0,t1=i/7*6.283,(i+3)/7*6.283; x0,y0,x1,y1=math.cos(t0)*2.7,math.sin(t0)*2.7,math.cos(t1)*2.7,math.sin(t1)*2.7; F.box(G1,(x0+x1)/2,54+(y0+y1)/2,P+.02,math.hypot(x1-x0,y1-y0),.05,.02,math.atan2(y1-y0,x1-x0),solid=False)
# throne
for i in range(5): F.box(T_ if i%2 else S_,0,72.6+i*.32,P-.2+0*i,13-i*1.5,8.4-i*.9,.2+.26*(i+1))
q=P+1.3; F.box('c_3a3b41_6',0,74.4,q,3.6,2.8,.9); F.box(K_,0,74.2,q+.9,2.2,1.9,.16); F.box('c_3a3b41_6',0,75.7,q,3.8,.8,6.2); [F.box('c_4c4d55_6',s*1.55,74.4,q+.9,.55,2.4,1.0) for s in(-1,1)]
for sy in(-1,1): loft(z,'c_4c4d55_6',[(sy*1.75,75.25,q+.2),(sy*1.75,75.25,q+3.2),(sy*1.35,75.2,q+5.2),(sy*.5,75.15,q+6.2)],[(.16,.16),(.15,.15),(.13,.13),(.10,.10)],K=8); loft(z,'c_4c4d55_6',[(sy*1.2,75.2,q+4.75),(sy*.62,75.05,q+4.62),(sy*.10,75.1,q+4.2)],[(.10,.16),(.10,.18),(.06,.10)],K=8); loft(z,'c_4c4d55_6',[(sy*.95,75.2,q+4.1),(sy*.80,75.1,q+3.3),(sy*.35,75.15,q+2.6)],[(.08,.2),(.09,.2),(.05,.1)],K=8)
for i in range(7): x=(i-3)*.60; spike(x,75.7,q+6.2,.62,4.8-1.0*abs(i-3),S_)
for s in(-1,1): loft(z,'c_2b2723_6',*crv([(s*1.7,75.3,q+5.2),(s*3.0,75.0,q+5.7),(s*4.1,74.8,q+7.2),(s*4.0,74.7,q+9.2),(s*3.2,74.7,q+10.4)],[(.42,.42),(.36,.36),(.27,.27),(.15,.15),(.02,.02)],6),K=14,wob=.16); F.box(R1,s*.55,75.27,q+4.3,.55,.05,.22,s*.0,solid=False); bowl(s*5.6,73.2,P+.55,1.15); RED.append((s*.55,74.6,q+4.3))
F.banner(-9.6,Y1-.1,P+13.5,2.4,-math.pi/2); F.banner(9.6,Y1-.1,P+13.5,2.4,-math.pi/2)
# ---- crypt, to the west ----
def room(x0,x1,y0,y1,hh,openx): # walls round a side room; openx is the side that joins the hall
    F.box(S_,(x0+x1)/2,y0-.6,P-2,x1-x0+2.4,1.2,hh+2); F.box(S_,(x0+x1)/2,y1+.6,P-2,x1-x0+2.4,1.2,hh+2); e=x0-.6 if openx=='e' else x1+.6; F.box(S_,e,(y0+y1)/2,P-2,1.2,y1-y0+2.4,hh+2); F.box(S_,(x0+x1)/2,(y0+y1)/2,P+hh,x1-x0+2.4,y1-y0+2.4,1.0); n=round((x1-x0)/4.6)
    for i in range(1,n): x=x0+(x1-x0)*i/n; [F.box(T_,x,yy,P,.7,.6,hh) for yy in(y0+.2,y1-.2)]; N=8; loft(z,T_,[(x,(y0+y1)/2-(y1-y0)/2*math.cos(k/N*3.1416),P+hh-1.7+1.7*math.sin(k/N*3.1416)) for k in range(N+1)],[(.3,.3)]*(N+1),K=6,smooth=False,up=(1,0,0))
    [spike(x0+(x1-x0)*(i+.5)/9,yy,P+hh+1,1.1,2.4,S_) for i in range(9) for yy in(y0-.4,y1+.4)]
room(-43,-15.1,34,46,5.6,'e')
def tomb(x,y,a,open_=0):
    ca,sa=math.cos(a),math.sin(a); F.box(T_,x,y,P,2.7,1.4,.22,a); F.box(S_,x,y,P+.22,2.4,1.1,.78,a); off=.42*open_; F.box(T_,x-sa*off,y+ca*off,P+1.0,2.6,1.3,.20,a+.12*open_); u=(x-sa*off,y+ca*off); loft(z,T_,[(u[0]+ca*t,u[1]+sa*t,P+1.24+.05*math.sin(k_)) for t,k_ in((-1.0,0),(-.6,1),(0,2),(.5,2.4),(.72,1),(.98,2))],[(.22,.10),(.24,.14),(.27,.19),(.30,.20),(.14,.13),(.17,.16)],K=10)
for i in range(5):
    x=-19.5-i*4.9
    for s,yy in((1,35.5),(-1,44.5)): tomb(x,yy,0 if s>0 else math.pi,(i*3+s)%4==0)
    for yy in(34.6,45.4): F.tube('c_d8ccb0_8',x+2.4,yy,P,.07,.06,.26+r.random()*.3,8,1); F.torch.append((x+2.4,yy,P+.36)) if 0 else None; LAMP.append((x+2.4,yy,P+.8)); SOUL.append([round(x+2.4,2),yy,round(P+.42,2),.22])
F.box(S_,-41,40,P,2.2,2.2,1.0); F.box(T_,-41,40,P+1.0,2.5,2.5,.16); bowl(-41.4,36.4,P,.8); bowl(-41.4,43.6,P,.8)
# ---- prison, to the east ----
room(15.1,43,34,46,5.6,'w')
for i in range(5):
    x0=18+i*4.9
    for yy,s in((37.4,1),(42.6,-1)):
        F.box(S_,x0+4.9/2-.0,(yy+(34 if s>0 else 46))/2,P,.5,3.4,5.0) if i<4 else None; op=(i==4 and s>0) or (i==1 and s<0)
        for j in range(12):
            x=x0-2.2+j*.40
            if op and 4<=j<=7: continue
            F.box(I_,x,yy,P,.07,.07,4.9,solid=False)
        for q in(.9,2.6,4.4): F.box(I_,x0,yy,P+q,4.6,.10,.10,solid=False) if not op else [F.box(I_,x0+e*1.55,yy,P+q,1.5,.10,.10,solid=False) for e in(-1,1)]
        if op: [F.box('x',x0+e*1.55,yy,P,1.5,.16,4,vis=False) for e in(-1,1)]; [F.box(I_,x0+.9+j*.02,yy+s*-(.2+j*.33),P,.06,.06,3.6,solid=False) for j in range(5)]
        else: F.box('x',x0,yy,P,4.7,.16,4.4,vis=False)
        F.box('wood',x0-1.2,(yy+(34.6 if s>0 else 45.4))/2,P+.5,1.7,.8,.1); [F.tube(I_,x0+1.2+o*.3,(34.1 if s>0 else 45.9),P+2.4-.12*k_,.05,.05,.05,6,1,solid=False) for o in(0,1) for k_ in range(9)]
for x in(20.5,30.3,40): torch(x,40-2.75,P+2.6,math.pi/2) if 0 else LAMP.append((x,40,P+4.4)); F.tube(K_,x,40,P+4.4,.03,.03,1.2,6,0); z.lathe(I_,x,40,[(.02,P+4.5),(.24,P+4.25),(.28,P+4.0),(.2,P+3.98)],8,sm=False); F.torch.append((x,40,P+4.05))
# ---- the vault behind the throne ----
vy=96; R_=14.5; vz=P
for s in(-1,1): F.box(S_,s*7.35,81.6,P-2,.9,6.4,7.4); F.box(S_,s*11.2,81.6,P-2,.9,6.4,7.4); F.box(S_,s*9.3,81.6,P+4.8,5,6.4,.8)
F.ring(S_,0,vy,P-3,R_,R_+1.5,17,doors=(math.atan2(-13.2,9.3),math.atan2(-13.2,-9.3)),dh=7.4,dw=.27,k=36); F.ring(T_,0,vy,P+13.2,R_-.3,R_+1.9,.8,k=36)
for i in range(18): t=i/18*6.283+.17; spike(math.cos(t)*(R_+.8),vy+math.sin(t)*(R_+.8),P+14,1.7,4.8 if i%2 else 3.0,S_,t)
for i in range(9):
    t=i/9*6.283+.2; N=9; broken=i in(2,3,6); K2=N if not broken else r.randint(3,5); loft(z,T_,[(math.cos(t)*R_*math.cos(k/N*1.45),vy+math.sin(t)*R_*math.cos(k/N*1.45),P+11.5+9.5*math.sin(k/N*1.45)) for k in range(K2+1)],[(.5,.6)]*(K2+1),K=6,smooth=False,up=(-math.sin(t),math.cos(t),0)); F.box(T_,math.cos(t)*(R_-.4),vy+math.sin(t)*(R_-.4),P,.9,1.0,11.6,t)
for x,y,k in((0,99,2.6),(-4.6,96.5,1.7),(4.9,97,1.8),(-1.5,93.2,1.3),(3.0,103.5,1.6),(-5.5,102,1.6),(7.6,101.5,1.1),(-8.5,97.5,1.0)): pile(z,x,y,k,P); F.box('x',x,y,P,k*1.5,k*1.5,k*.55,vis=False)
F.box(S_,0,99,P,1.6,1.6,2.35); F.box(T_,0,99,P+2.35,1.9,1.9,.2)
for t in(.6,1.35,1.8,2.55): bowl(math.cos(t)*11.8,vy+math.sin(t)*11.8,P,1.1)
for x,y,a in((-8,92,.4),(8.5,93,2.2),(-9.5,101,1.2)): 
    try: z.model('chest__fantasy',1.5,(x,y,P),a,tris=1200,tex=512)
    except Exception as e: log('chest',e)
# a black pier where the boats of the lost tie up
for i in range(31): y=-71.4-i*.55; F.box('wood',r.uniform(-.06,.06),y,1.75+r.uniform(-.02,.02),2.8+r.uniform(-.15,.2),.5,.12,r.uniform(-.03,.03),solid=False)
F.box('x',0,-79.7,1.4,2.8,17.6,.46,vis=False)
for y in(-75.5,-79,-82.5,-86,-88): [F.tube('wood',s*1.45,y,-7,.17,.13,9.9+r.random()*.5,8,1) for s in(-1,1)]
z.keepout.append((0,-80,4)); LAMP.append((1.45,-88,3.6)); F.torch.append((1.45,-88,3.25))
# ---- dead land outside: graves, jagged rocks, bare trees ----
z.model('magic_portal',7.5,(33,14,P),math.pi*.5,axis='z',tris=14000,tex=1024); z.keepout.append((33,14,5)); LAMP.append((31,14,P+3))
for _ in range(400):
    x,y=r.uniform(-34,34),r.uniform(-70,-34)
    if len(z.rocks)>34: break
    if abs(x)<11.5 or any(math.hypot(x-a,y-b)<c+2.4 for a,b,c in z.keepout): continue
    z.rock(x,y,r.uniform(.7,2.6),sq=(r.uniform(.6,.9),r.uniform(.6,.9),r.uniform(1.,2.1)))
for i in range(12): a=i/12*6.283; x,y=math.cos(a)*r.uniform(104,118),14+math.sin(a)*r.uniform(108,120); z.rock(x,y,r.uniform(5,11),sq=(.55,.55,1.9),z=-5,solid=False)
z.plant('pine',74,(-46,46,-72,-33),3.2,30,3.4,ok=lambda x,y:abs(x)>6.5,slope=.8); z.plant('pine',16,(-44,44,-2,26),P-.4,P+.6,6,ok=lambda x,y:abs(x)>19 and not(20<x<42 and 4<y<24))
z.place['soul']=SOUL; z.place['ring']=[0,54,P]; z.place['ravine']=4.0; z.place['P']=P
for n_ in list(F.G):
    pass
def lights():
    sc=bpy.context.scene; w=D.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.13,.19,.25,1); w.node_tree.nodes['Background'].inputs[1].default_value=.85; sc.cycles.sample_clamp_direct=6; sc.cycles.sample_clamp_indirect=1.2
    su=light('SUN',(0,0,0),2.3,'#a9c8ff',.6); su.rotation_euler=SUNB.to_track_quat('Z','Y').to_euler()
    for x,y,q in LAMP: light('POINT',(x,y,q),120,'#ff9a4c',.45)
    for x,y,q,k in SOUL:
        if k>.3: light('POINT',(x,y,q+.5*k),170*k*k*.55,'#4affb8',.4*k)
    for x,y,q in RED: light('POINT',(x,y,q),26,'#ff2a14',.35)
    for i in range(12): light('AREA',(-55+i*10,-22,4.6),420,'#2effa6',9)
    for y in(36,45,63,71): light('POINT',(0,y,P+7.5),130,'#6f97b4',1.2)
    light('POINT',(0,-24,P+7),330,'#86b8d8',2.); light('POINT',(0,-18,P+16),260,'#5affc0',1.5); [light('POINT',(s*28,12,P+6),190,'#7fa8bc',2.) for s in(-1,1)]
    light('SPOT' if 0 else 'AREA',(0,54,P+HH+5),1900,'#b4d8ff',6); light('POINT',(0,54,P+1.2),60,'#39ffb0',.8); light('POINT',(0,99,P+5.5),420,'#ffc46a',1.)
z.finish(False,lm=2048,split=1.6,fullspp=30,lights=lights)
