from zone import *
RIV=lambda Y: -7+9*np.sin(Y*.055+.5)
def cave(X,Y): a=np.arctan2((Y-34)/56,X/38); return np.hypot(X/38,(Y-34)/56)/(1+.06*np.sin(a*3+1)+.05*np.sin(a*5+2)+.03*np.sin(a*9)+.05*fbm(X/9,Y/9,4))
PA=lambda Y: 4+(RIV(Y)+10.8-4)*ss(np.asarray(Y,float),-14,2)
def H(X,Y):
    d=np.abs(X-RIV(Y)); k=cave(X,Y); mouth=ss(np.abs(X-4),9.5,6)*ss(Y,-8,-16); k=k*(1-mouth)+.6*mouth
    led=ss(d,5.6,7.6)*(2.8+1.5*fbm(X/10,Y/10,4)+3.4*ss(Y,46,58)*ss(X,-2,6)); base=-1.4+led+1.4*ss(d,4.5,5.6)*0
    path=ss(np.abs(X-PA(Y)),3.6,2.0)*ss(Y,46,40); base=base*(1-path*.75)+path*.75*np.where(d>7.6,2.7,base)
    pool=ss(np.hypot((X-20)/9.5,(Y-52)/8.5),1.0,.8); base=base*(1-pool)+1.55*pool
    ch=ss(np.hypot(X-6,Y-70),7,5); base=base*(1-ch)+6.4*ch; ramp=ss(np.abs(X-(6)),2.8,1.8)*ss(Y,50,54)*ss(Y,68,64); base=base*(1-ramp)+(3.0+3.4*ss(Y,52,65))*ramp
    m2=ss(Y,-10,-16)*mouth; base=base*(1-m2)+2.6*m2
    wall=ss(k,.93,1.10); return base*(1-wall)+(base+34*wall**.7)*wall+.10*fbm(X/1.7,Y/1.7,4)*(1-ss(np.abs(X-PA(Y)),3,1.5))
z=Zone('volcano',H,170,0,32,511,-4,40,full=True); z.land(.45,cut=-99,keep=lambda x,y,q:(cave(x,y)<1.32)|((np.abs(x-4)<16)&(y<0)&(y>-46)))
F=z.F; h=z.h; r=random.Random(3)
# roof with an opening over the waterfall
n=120; xs=np.linspace(-56,56,n); ys=np.linspace(-46,104,n+30); XX,YY=np.meshgrid(xs,ys); k=cave(XX,YY); R=30-9*k**2.4-7*np.clip(fbm(XX/8,YY/8,5)+.1,0,1)**1.3*2; mm=ss(YY,-2,-14); R=R*(1-mm)+(13.5+2*fbm(XX/6,YY/6,4)-.055*(XX-4)**2)*mm
hole=np.hypot((XX-19)/9,(YY-60)/8)<1; i=np.arange(XX.size).reshape(XX.shape); fc=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4); hv=hole.ravel(); fc=fc[~hv[fc].all(1)]; V=np.stack([XX.ravel(),YY.ravel(),R.ravel()],-1).tolist(); F.add('rock',V,[tuple(f[::-1]) for f in fc.tolist()],[(a,b) for a,b,_ in V],True); F.solid(V[:],[tuple(f) for f in fc.tolist()])
Rf=lambda x,y: float(R[np.abs(ys-y).argmin(),np.abs(xs-x).argmin()])
def stal(x,y,z0,L,q,up=False):
    K=9;S=7;V=[];Fc=[]
    for j in range(S+1):
        k=j/S
        for a in range(K): t=a/K*6.2832; w=q*(1-k)**1.25*(1+.32*mn.noise(Vector((math.cos(t)*1.3,math.sin(t)*1.3+x,k*3+y)))); V.append((x+math.cos(t)*w,y+math.sin(t)*w,z0+(L*k if up else -L*k)))
    for j in range(S):
        for a in range(K): f=(j*K+a,j*K+(a+1)%K,(j+1)*K+(a+1)%K,(j+1)*K+a); Fc.append(f if up else f[::-1])
    F.add('rock',V,Fc,[(0,0)]*len(V),True)
    if up: F.solid(V,Fc)
for _ in range(90):
    x,y=r.uniform(-32,32),r.uniform(-8,84)
    if cave(np.array([x*1.]),np.array([y*1.]))[0]>.92 or math.hypot(x-19,y-60)<11: continue
    stal(x,y,Rf(x,y)+1.5,r.uniform(3,11),r.uniform(.5,1.6))
for _ in range(26):
    x,y=r.uniform(-31,31),r.uniform(0,82); d=abs(x-float(RIV(np.array(y*1.)))); 
    if d<8.6 or cave(np.array([x*1.]),np.array([y*1.]))[0]>.90 or abs(x-float(PA(y)))<3.8 or math.hypot(x-20,y-52)<11 or math.hypot(x-6,y-66)<9: continue
    stal(x,y,h(x,y)-.4,r.uniform(1.5,4.5),r.uniform(.5,1.2),True); z.keepout.append((x,y,1.4))
# two rough stone bridges over the lava
for yb in(20,40):
    rx=float(RIV(np.array(yb*1.))); W=9.2
    V=[];Fc=[];K=14;S=30; xa,xb=rx-W-1.5,rx+W+1.5; ha,hb=h(xa,yb)-.05,h(xb,yb)-.05; TP=lambda x:(lambda q: ha+(hb-ha)*q+1.15*math.sin(math.pi*q))(max(0,min(1,(x-xa)/(xb-xa))))
    for j in range(S+1):
        t=j/S; x=rx-W-1.5+(2*W+3)*t; top=TP(x); thick=1.0+1.5*abs(2*t-1)**2
        for a in range(K):
            q=a/K*6.2832; cy,cz=math.cos(q)*2.0,math.sin(q); e=mn.noise(Vector((x*.55,cy*.8+yb,cz*1.1)))*.55+mn.noise(Vector((x*1.6,cy*2+yb,cz*2.)))*.18
            zz=top+min(cz,.12)/.12*.06 if cz>0 else top+cz*thick*(1+e); V.append((x,yb+(cy*(1+.22*e) if abs(cy)>1.2 else cy)+.25*math.sin(x*.9),zz+(e*.05 if cz>0 else 0)))
    for j in range(S):
        for a in range(K): Fc.append((j*K+a,j*K+(a+1)%K,(j+1)*K+(a+1)%K,(j+1)*K+a))
    F.add('rock',V,Fc,[(0,0)]*len(V),True)
    P=[(xa+(xb-xa)*q/16,TP(xa+(xb-xa)*q/16)+.06) for q in range(17)]
    for (xa,za),(xb,zb) in zip(P,P[1:]): F.solid([(xa,yb-1.5,za),(xb,yb-1.5,zb),(xb,yb+1.5,zb),(xa,yb+1.5,za)],[(0,1,2,3)])
    z.keepout.append((rx,yb,10))
c=z.model('stylized_crystal',4.6,(22,17,h(22,17)-.3),.3,axis='z'); CR=[(22,17,1.)]
for x,y,k,a in((-27,12,1.2,1),(-30,34,1.5,2),(28,30,1.35,4),(20,31,.55,3),(-24,56,1.4,5),(26,66,1.1,2.2),(-3,60,.6,1),(20,2,.7,2.6),(-19,70,1.,.4),(0,75,.7,3),(12,76,.75,5)):
    z.copy(c,(x,y,h(x,y)-.3),a,k,(22,17,h(22,17)-.3)); CR.append((x,y,k))
z.model('chest__fantasy',2.4,(6,72,6.35),0,frame=125)
for x,y,k in((10.5,-14,1.6),(-3,-12,1.9),(25,6,2.4),(-22,2,2.2),(30,42,2.6),(-12,48,1.6),(14,62,1.6),(-1,69,1.3),(13,70,1.2)): z.rock(x,y,k)
for x,y in((1.2,-22),(6.8,-22),(1,-4),(8.5,-4),(2.5,64.5),(9.5,64.5)):
    g=h(x,y); F.box('iron',x,y,g-.2,.12,.12,1.9,solid=False); F.tube('iron',x,y,g+1.55,.10,.20,.25,8,1); F.torch.append((x,y,g+1.85)); F.box('iron',x,y,g,.2,.2,1.8,vis=False)
[F.box('wood',4,-40.5+i*.62,2.5,3.2,.56,.24) for i in range(16)]
for _ in range(200):
    a=r.random()*6.28; k=r.uniform(.80,.90); x,y=38*k*math.cos(a),34+56*k*math.sin(a); q=r.uniform(1.4,3.6)
    if y<2 and abs(x-4)<9 or len(z.rocks)>44 or any(math.hypot(x-m[0],y-m[1])<m[2]+q*.8 for m in z.keepout) or abs(x-float(RIV(np.array(y*1.))))<8.5 or math.hypot(x-20,y-52)<11 or any(math.hypot(x-c0[0],y-c0[1])<4 for c0 in CR): continue
    z.rock(x,y,q,.0,(1,1,r.uniform(.7,1.3)))
z.place['falls']=[[20,62,5.5,2,27.5,2.0]]
z.place.update(crystals=[[x,y,round(h(x,y),2),k] for x,y,k in CR],coins=[[4,-10,None],[float(PA(8)),8,None],[float(PA(24)),24,None],[float(PA(36)),36,None],[float(RIV(np.array(20.))),20,'f',14],[float(RIV(np.array(40.))),40,'f',14],[-24,24,None],[-27,46,None],[-16,64,None],[20,52,None],[26,20,None],[6,68,None],[-24,4,None]],river=[[round(float(RIV(np.array(y*1.))),2),y] for y in range(-30,100,2)])
def lights():
    w=D.worlds.new('w'); bpy.context.scene.world=w; n=N('',w); n.surf(n.a('Background',{0:(.10,.05,.05,1),1:1.0}).outputs[0])
    for y in range(-6,88,7): x=float(RIV(np.array(y*1.))); light('POINT',(x,y,1.6),620,'#ff5a1c',2.4)
    light('SPOT',(24,76,80),360000,'#bfe2ff',3,target=(18,52,0),spot_size=math.radians(30),spot_blend=.6); light('AREA',(20,54,22),2600,'#a8d8ff',10,target=(18,50,0))
    light('AREA',(4,-44,9),5200,'#cfe6ff',12,target=(4,-10,3)); light('AREA',(6,30,26),2600,'#ffb48a',18,target=(6,34,0))
    for x,y,k in CR: light('POINT',(x,y-1.2*k,h(x,y)+2.6*k),170*k*k+60,'#b04bff' if int(x)%2 else '#ff4b9a',.8)
    light('SPOT',(6,64,15),9000,'#ffd28a',.6,target=(6,72,6.5),spot_size=math.radians(50),spot_blend=.8); light('AREA',(6,66,12),500,'#ffc890',4,target=(6,71,6))
    for x,y,q in F.torch: light('POINT',(x,y,q+.2),70,'#ff9a48',.15)
z.finish(full if 0 else False,lm=2048,split=99,fullspp=26,lights=lights)
