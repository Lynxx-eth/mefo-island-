from zone import *
def H(X,Y):
    r=np.hypot(X,(Y+72)*1.1)/(1+.10*np.sin(np.arctan2(Y+72,X)*3+1)+.05*fbm(X/7,Y/7,3)); isl=-13+15.1*ss(r,34,13)
    fl=-13.2+1.5*fbm(X/22+3,Y/22,4)+.25*np.sin(X*.9+1.6*np.sin(Y*.35)+2*fbm(X/9,Y/9,2)); rim=ss(np.hypot(X,Y),92,112)*7.5*(1+.5*fbm(X/11,Y/11,4))
    pl=ss(np.hypot(X/1.15,(Y-34)),26,18); fl=fl*(1-pl)+(-12.2)*pl; av=ss(np.abs(X),9,5)*ss(Y,-42,-30)*ss(Y,30,20); fl=fl*(1-av)+(-12.8)*av
    return np.maximum(np.maximum(isl,fl),fl+rim)
z=Zone('sunken',H,250,0,0,451,-20,8); z.land(.38,cut=-99,keep=lambda x,y,q:np.hypot(x,y)<122); z.rough(.9)
F=z.F; h=z.h
# temple on a stepped base
for i in range(3): F.box('white',0,40,-13.2,27-i*1.6,20-i*1.6,1.3+i*.42)
t=z.model('empty_temple',22,(0,40,-11.1),0,axis='x')
print('temple dims',list(t['dim']))
# avenue of columns: standing, leaning and fallen
c=z.model('classical_greco-roman_columns_-_atlantis_edition',20,(-10,-8,-13.0),math.pi/2,tris=9000); print('columns',list(c['dim']))
z.copy(c,(10,2,-13.0),-math.pi/2,1.0,(-10,-8,-13)); z.copy(c,(38,30,-13.6),.7,.8,(-10,-8,-13)); z.copy(c,(-40,24,-13.8),2.2,.85,(-10,-8,-13))
def col(x,y,L,r,tilt,a,broken=False,z0=None):
    n=len(z.models); V=[];Fc=[];U=[];K=18;S=8
    for j in range(S+1):
        q=j/S
        for i in range(K+1): t=i/K*6.2832; rr=r*(1+.05*math.sin(q*3.1))*(1-.10*q)*(1-.045*(i%2)); V.append((math.cos(t)*rr,math.sin(t)*rr,q*L)); U.append((i/K*3,q*L*.3))
    for j in range(S):
        for i in range(K): b=j*(K+1)+i; Fc.append((b,b+1,b+K+2,b+K+1))
    M=Matrix.Translation((x,y,(h(x,y) if z0 is None else z0)-.3+(r if tilt>1.2 else 0)))@Matrix.Rotation(a,4,'Z')@Matrix.Rotation(tilt,4,'Y'); V=[tuple(M@Vector(v)) for v in V]; F.add('white',V,Fc,U,True); F.add('white',[V[S*(K+1)+i] for i in range(K)],[tuple(range(K))],[(0,0)]*K); F.solid(V,Fc)
for x,y,L,r,t,a in((-19,8,9,.9,.18,2.),(20,-10,7,.9,0,0),(16,14,10,.8,1.52,.7),(-15,20,8,.8,1.5,2.6),(-24,-14,11,1.,1.53,.3),(26,8,12.6,1.,.10,4),(-27,40,13.8,1.1,.05,1),(24,48,14.4,1.1,.04,3),(6,-22,6,.8,1.5,1.9)): col(x,y,L,r,t,a)
# sunken old towers and statues
tw=z.model('pack_of_old_towers_in_ruins',44,(-52,0,-13.4),.5,tris=12000)
an=z.model('scanned_angel_statue_collection',9,(0,58,-13),math.pi/2,axis='y',tris=9000) if 0 else None
ch=z.model('chest__fantasy',2.0,(0,43.5,-11.05),0,tris=5000,frame=125)
co=z.model('soft_coral_set',9,(17,-24,h(17,-24)),.4,tris=6500,tex=512)
for x,y,a,k in((-18,-30,2,1.),(33,-4,3.6,1.2),(-34,-34,.8,1.3),(12,24,5,.9),(-13,52,1.4,1.1),(34,52,2.6,1.3),(46,14,4.4,1.1),(-30,22,3,.9),(2,-46,.3,.8)): z.copy(co,(x,y,h(x,y)-.1),a,k,(17,-24,h(17,-24)),solid=False)
z.keepout+= [(0,40,17),(0,0,7),(0,-20,7),(0,20,7)]
r=random.Random(3)
for i in range(46):
    a=r.random()*6.28; q=r.uniform(16,100); x,y=math.cos(a)*q,math.sin(a)*q
    if y<-48 and abs(x)<22 or any(math.hypot(x-m[0],y-m[1])<m[2]+2 for m in z.keepout): continue
    z.rock(x,y,r.uniform(.8,3.4)*(1.6 if q>70 else 1),.05,(1,1,r.uniform(.7,1.7)))
for x,y,k in((11,-79,1.2),(-11,-68,1.),(6,-84,.8)): z.rock(x,y,k)
# jetty with a boat
for i in range(9): F.box('wood',-.0+0,-59.5+i*1.02,1.35,2.6,.92,.12)
for sx in(-1.2,1.2):
    for y in(-59,-55.5,-52): F.box('wood',sx,y,-9,.22,.22,11.2)
z.keepout.append((0,-58,5)); z.plant('palm',7,(-15,15,-88,-62),1.2,3,3.2)
z.place['coins']=[[0,-46,-6],[0,-32,-9],[0,-16,-11.6],[0,0,-11.8],[0,16,-11.6],[0,33,-10.6],[0,47,-10.6],[-19,40,-10.8],[20,40,-10.8],[33,-4,-9],[-52,0,-12.4],[-34,-34,-10],[34,52,-9],[-27,40,-4],[44,-30,-9],[-6,-76,None]]
z.place['kelp']=[[round(x,1),round(y,1),round(h(x,y),2)] for x,y in [(r.uniform(-85,85),r.uniform(-60,90)) for _ in range(420)] if h(x,y)<-8 and not any(math.hypot(x-m[0],y-m[1])<m[2]+.6 for m in z.keepout)]
z.finish(lm=1024)
