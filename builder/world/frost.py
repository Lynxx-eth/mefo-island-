from zone import *; from props import car
RD=lambda Y: 9*np.sin(Y*.036+.35)+.055*Y-3.0
def H(X,Y):
    d=np.abs(X-RD(Y)); hill=ss(d,8,36)*(12+13*fbm(X/24,Y/24,5))+ss(d,34,84)*(16+44*np.abs(fbm(X/52+3,Y/52,5,True))); base=1.6+.012*np.clip(Y+30,0,200)
    m=hill+.5*ss(d,4.4,5.8)*(1-ss(d,6.2,9))+.10*fbm(X/3,Y/3,4)*ss(d,5,8); gor=ss(np.abs(Y-46),17,11); m=m+gor*ss(d,5.6,9.5)*(1-ss(d,20,34))*11*(1+.3*fbm(X/5,Y/5,4))
    lk=np.hypot((X-RD(np.array(-6.))-19)/14,(Y+6)/11); q=ss(lk,1.18,.98); m=m*(1-q)+(-.55)*q; plaza=ss(np.maximum(np.abs(X-RD(np.array(112.))),np.abs(Y-116)),34,23); m=m*(1-plaza)+.35*plaza
    z=base+m; r=np.hypot(X*.9,(Y-46)); sh=ss(Y,-34,-52); z=z*(1-sh)+(-6.5)*sh; e=ss(r,112,128); return z*(1-e)+(-7)*e
z=Zone('frost',H,264,0,46,481,-8,80); z.land(.36,cut=-7.02)
F=z.F; h=z.h; r=random.Random(9); PX=float(RD(np.array(112.)))
# the ice road, with a glassy surface
ys=np.linspace(-36,96,150); V=[];Fc=[];U=[]
for i,y in enumerate(ys):
    y1=ys[min(i+1,149)]; y0=ys[max(i-1,0)]; t=math.atan2(float(RD(y1)-RD(y0)),y1-y0)
    for o in(-4.3,-2.1,0,2.1,4.3): x=float(RD(y))+math.cos(t)*o; yy=y-math.sin(t)*o; V.append((x,yy,max(h(float(RD(y)),y),1.6)+.10)); U.append((o/4,y/4))
for i in range(149):
    for k in range(4): a=i*5+k; Fc.append((a,a+1,a+6,a+5))
F.add('ice',V,Fc,U,True); F.solid(V,Fc)
lx,ly=float(RD(np.array(-6.)))+19,-6; z.lathe('ice',lx,ly,[(1.0,0),(.01,0)],3) if 0 else None
LV=[(lx+math.cos(a)*14.2*k,ly+math.sin(a)*11.2*k,h(lx,ly)+.5) for k in(.01,.33,.66,1.) for a in np.linspace(0,6.28318,41)[:40]]; LF=[(j*40+i,j*40+(i+1)%40,(j+1)*40+(i+1)%40,(j+1)*40+i)[::-1] for j in range(3) for i in range(40)]; F.add('ice',LV,LF,[(p[0]/4,p[1]/4) for p in LV],True); F.solid(LV,LF)
# glacier tunnel over the gorge
K=26;S=34;V=[];Fc=[]
for j in range(S+1):
    y=31+30*j/S; cx=float(RD(np.array(y))); bz=h(cx,y); en=abs(2*j/S-1)
    for i in range(K+1):
        a=math.pi*(i/K); e=mn.fractal(Vector((math.cos(a)*1.4,y*.16,math.sin(a)*1.4)),1,2,5); rr=8.2+1.5*e+1.4*en**4; V.append((cx+math.cos(a)*rr*1.06,y,bz-1.2+math.sin(a)**.8*(rr*.98+.6)))
for j in range(S):
    for i in range(K): a=j*(K+1)+i; Fc.append((a,a+K+1,a+K+2,a+1)[::-1])
F.add('iceblue',V,Fc,[(p[0]*.1,p[1]*.1) for p in V],True); F.solid(V,Fc)
O=[(p[0]+(p[0]-float(RD(np.array(p[1]))))*.34,p[1],p[2]+max(0,(p[2]-h(float(RD(np.array(p[1]))),p[1])))*.42+.3) for p in V]; F.add('snowrock',O,[f[::-1] for f in Fc],[(0,0)]*len(O),True); F.solid(O,Fc)
for j0 in(0,S): b=j0*(K+1); q=len(V); F.add('iceblue',[V[b+i] for i in range(K+1)]+[O[b+i] for i in range(K+1)],[((i,i+1,K+2+i,K+1+i) if j0 else (i,K+1+i,K+2+i,i+1)) for i in range(K)],[(0,0)]*(2*K+2),True)
for _ in range(70):
    j=r.randrange(1,S); i=r.randrange(5,K-4); x,y,q=V[j*(K+1)+i]; L=r.uniform(.6,2.6); z.lathe('iceblue',x,y,[(.01,q-L),(.09*L**.5,q-L*.5),(.20*L**.5,q+.4)],7)
z.castle(PX,116,h(PX,116)+.02,{'stone':'icestone','trim':'c_f4fbff_4','roof':'roofice','hedge':'c_e9f3fb_9','wood':'wood'})
z.model('snow_mountain',120,(-62,150,-3),.6,axis='x',solid=False,tex=1024); z.model('snow_mountain',100,(78,120,-4),2.4,axis='x',solid=False,tex=1024)
A=lambda y:math.atan2(1,float(RD(np.array(y+.5))-RD(np.array(y-.5))))
for i,(y,o,da,c) in enumerate(((2,-2.0,.25,'#6a2be0'),(9,2.2,.1,'#ff7a1a'),(78,-2.2,.15,'#16b3c9'))): 
    a=set(D.objects); x=float(RD(np.array(y*1.)))+o; car((x,y,h(float(RD(np.array(y*1.))),y)+.11),A(y)+da,c); z.take('car%d'%i,[q for q in D.objects if q not in a],6500,False,512); q=h(float(RD(np.array(y*1.))),y); F.box('x',x,y,q,4.5,1.9,1.25,A(y)+da,vis=False); z.keepout.append((x,y,3.5))
# flags along the road
for y in range(-22,92,12):
    if 27<y<66: continue
    for sx in(-1,1): x=float(RD(np.array(y*1.)))+sx*5.3; q=h(x,y); F.tube('c_e8eef5_4',x,y,q-.2,.05,.04,3.2,8,1); F.box('x',x,y,q,.2,.2,2,vis=False); F.add('flag' if (y//12+sx)%2 else 'c_ff8a2a_7',[(x+.04+u*.16,y+.05*math.sin(u*1.1),q+2.95-v*.7) for u in range(8) for v in(0,1)],[(2*u,2*u+2,2*u+3,2*u+1) for u in range(7)],[(u/7,1-v) for u in range(8) for v in(0,1)])
# landing stage
bx=float(RD(np.array(-40.))); 
for i in range(16): F.box('wood',bx,-50+i*.95,1.62,3.6,.86,.14)
for sx in(-1.7,1.7):
    for y in(-49,-44,-39): F.box('wood',bx+sx,y,-7,.24,.24,9.3)
for x,y,k in((14,-24,1.8),(-15,-20,2.4),(-14,16,2.),(16,20,2.6),(-8,72,1.8),(24,70,2.4),(30,-14,1.5)): z.rock(x,y,k)
z.keepout+=[(lx,ly,16),(PX,116,30),(PX,86,7)]+[(float(RD(np.array(y*1.))),y,7.0) for y in range(-50,96,4)]
z.plant('pine',170,(-90,95,-34,160),1.2,34,3.2,.7,.8)
z.place['coins']=[[float(RD(np.array(y*1.))),y,None] for y in(-28,-12,14,28,40,52,64,84)]+[[lx,ly,h(lx,ly)+.5],[lx+8,ly+4,h(lx,ly)+.5],[PX,99.4,None],[PX-11,105,None],[PX+11,107,None]]
z.place['pin']=[PX,round(h(PX,116),2),bx]
z.finish(lm=2048,split=2.6)
