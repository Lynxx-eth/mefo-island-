from zone import *; from props import ship
RA,RB=(-12,-34),(-46,-6)
def H(X,Y):
    n=fbm(X/9,Y/9,3); r=np.hypot(X,(Y+34)*1.08); e=1+.07*np.sin(np.arctan2(Y+34,X)*3+1)+.05*np.sin(np.arctan2(Y+34,X)*7)
    b=2.1+1.5*ss(Y,-14,-46)+.35*n-ss(Y+3*n-.012*X**2*0,-10,16)*9.2; cl=ss(np.abs(X-2)-5*fbm(Y/20,X/20+2,4),36,45)*ss(Y,46,22)*(17+7*fbm(X/14+5,Y/14,5)); bk=ss(Y+5*fbm(X/18,Y/18+4,4),-70,-82)*(15+9*fbm(X/14,Y/14+7,5)); out=np.maximum(b,-7)+np.maximum(cl,bk)
    out=out*(1-ss(r/e,84,104))+(-7)*ss(r/e,84,104)
    dx,dy=RB[0]-RA[0],RB[1]-RA[1]; u=np.clip(((X-RA[0])*dx+(Y-RA[1])*dy)/(dx*dx+dy*dy),0,1); d=np.hypot(X-RA[0]-dx*u,Y-RA[1]-dy*u); g=ss(d,5.2,2.6)*(u>0.001); out=out*(1-g)+(3.0+13.4*u)*g
    tp=ss(np.hypot(X+50,Y+2),13,8.5); out=out*(1-tp)+16.4*tp; hut=ss(np.maximum(np.abs(X-20)/6,np.abs(Y+34)/5),1.5,1.1); return out*(1-hut)+3.1*hut
z=Zone('pirate',H,230,0,-14,461,-8,34); z.land(.48,cut=-7.02); z.rough(1.4,scale=.26)
F=z.F; h=z.h; r=random.Random(6)
# the ship, tied up at the pier with a gap in her side to walk aboard
SX,SY,SZ=14.2,30.,-3.0; a=set(D.objects); p=ship((SX,SY,SZ),0,1.0); p.rotation_euler=(0,0,0); obs=[o for o in D.objects if o not in a]; sm=[m for m in D.materials if m.name.startswith('sail')]; z.tone['sail']=C('#e9dcc0'); o=z.take('ship',obs,38000,False,1024)
bm=bmesh.new(); bm.from_mesh(o.data); kill=[f for f in bm.faces if (lambda c:c.x-SX<-2.7 and .1<c.y-SY<2.1 and 4.9<c.z-SZ<7.4)(f.calc_center_median())]; print('opened',len(kill)); bmesh.ops.delete(bm,geom=kill,context='FACES'); bm.to_mesh(o.data); bm.free()
W=[(-13,.8),(-11,1.9),(-9,2.8),(-6,3.3),(0,3.5),(5,3.3),(10,3.1),(15.6,2.9)]; wd=lambda y:float(np.interp(y,[q[0] for q in W],[q[1] for q in W])); S=lambda P:F.solid([(SX+x,SY+y,SZ+q) for x,y,q in P],[(0,1,2,3)])
DK=lambda y:float(np.interp(y,[-13,-9,-4.0,-3.99,4.55,4.56,7,11,15.6],[6.1,6.3,6.3,4.75,4.75,6.6,6.95,7.35,7.4]))
ys=[-13,-11,-9,-6.5,-4.0,-3.98,-1.8,.2,2.0,4.5,4.6,7,9,11,13,15.6]
for y0,y1 in zip(ys,ys[1:]):
    S([(-wd(y0),y0,DK(y0)),(wd(y0),y0,DK(y0)),(wd(y1),y1,DK(y1)),(-wd(y1),y1,DK(y1))])
    for sx in(-1,1):
        if sx<0 and y0==.2: continue
        S([(sx*wd(y0),y0,2.2),(sx*wd(y1),y1,2.2),(sx*wd(y1),y1,DK(y1)+1.15),(sx*wd(y0),y0,DK(y0)+1.15)])
S([(-2.9,15.6,3),(2.9,15.6,3),(2.9,15.6,8.6),(-2.9,15.6,8.6)]); S([(-.8,-13,3),(.8,-13,3),(.8,-13,7.4),(-.8,-13,7.4)])
for y,s_ in((-7.6,.34),(2.4,.36),(11,.3)): F.box('x',SX,SY+y,SZ+3,s_*2,s_*2,12,vis=False)
F.stairs(SX+2.1,SY+1.9,SZ+4.72,SY+4.62,SZ+6.62,1.3,'wood'); F.stairs(SX+2.1,SY-1.0,SZ+4.72,SY-4.05,SZ+6.32,1.3,'wood')
# pier, huts, barrels
def deck(x,y0,y1,w,top,post=3.6):
    n=round((y1-y0)/.62)
    for i in range(n): F.box('wood',x+r.uniform(-.05,.05),y0+(i+.5)*(y1-y0)/n,top-.12+r.uniform(-.012,.012),w+r.uniform(-.1,.12),(y1-y0)/n-.06,.12,r.uniform(-.012,.012),solid=False)
    F.solid([(x-w/2,y0,top),(x+w/2,y0,top),(x+w/2,y1,top),(x-w/2,y1,top)],[(0,1,2,3)])
    for sx in(-1,1):
        F.box('wood',x+sx*(w/2-.22),(y0+y1)/2,top-.36,.16,y1-y0,.24,solid=False)
        for i in range(int((y1-y0)/post)+1): y=y0+.3+i*post; F.tube('wood',x+sx*w/2,y,-8,.16,.15,8+top+.55*(i%2),9,1); F.box('x',x+sx*w/2,y,top-.5,.26,.26,1.1,vis=False)
deck(8.7,-13,41,2.7,1.78); F.box('wood',10.4,SY+1.1,1.70,1.3,1.5,.10); F.box('x',10.4,SY+1.1,1.60,1.6,1.5,.17,vis=False)
def barrel(x,y,q,k=1.): z.lathe('wood',x,y,[(.30*k,q),(.37*k,q+.28*k),(.385*k,q+.45*k),(.37*k,q+.62*k),(.30*k,q+.9*k)],14); F.disc('wood',x,y,q+.88*k,.30*k,14); [z.lathe('iron',x,y,[(rr*k,q+zz*k),(rr*k,q+(zz+.07)*k)],14) for rr,zz in((.352,.16),(.392,.42),(.352,.68))]; F.box('x',x,y,q,.6*k,.6*k,.9*k,vis=False)
def crate(x,y,q,s_,a): F.box('wood',x,y,q,s_,s_,s_,a); [F.box('c_4a2f1a_8',x+math.cos(a+k*1.5708)*s_*.5,y+math.sin(a+k*1.5708)*s_*.5,q+zz*s_,.05,s_*1.02,.1*s_,a+k*1.5708,solid=False) for k in range(4) for zz in(.0,.9)]
for x,y,k in((7.2,-2,1.),(7.3,7,1.),(7.25,7.9,.9),(7.2,18.6,1.),(7.3,36,1.1),(8.2,40.2,1.)): barrel(x+.35,y,1.78,k)
for x,y,s_,a in((9.7,3,.8,.2),(9.75,20,.9,-.1),(9.6,38.6,.8,.3)): crate(x,y,1.78,s_,a)
for x,y,a in((SX+1.2,SY+13,.2),(SX-1.6,SY+9,-.3)): crate(x,y,SZ+7.2,.7,a)
def hut(x,y,q,w,d,ht):
    t=.16
    for sx in(-1,1): F.box('wood',x+sx*w/2,y,q,t,d,ht)
    F.box('wood',x,y-d/2,q,w,t,ht); [F.box('wood',x+sx*(w/4+.4),y+d/2,q,w/2-.8,t,ht) for sx in(-1,1)]; F.box('wood',x,y+d/2,q+2.3,1.7,t,ht-2.3)
    F.box('wood',x,y,q-.06,w,d,.12); [F.box('c_4a2f1a_8',x+sx*w/2,y+sy*d/2,q-.4,.28,.28,ht+.5,solid=False) for sx in(-1,1) for sy in(-1,1)]
    for s_ in(-1,1): V=[(x-w/2-.6,y+s_*(d/2+.8),q+ht-.35),(x+w/2+.6,y+s_*(d/2+.8),q+ht-.35),(x+w/2+.6,y,q+ht+1.9),(x-w/2-.6,y,q+ht+1.9)]; F.add('c_a5793f_9',V+[(a,b,c-.12) for a,b,c in V],[(0,1,2,3)[::s_ and (1 if s_<0 else -1)],(4,5,6,7)[::(-1 if s_<0 else 1)],(0,1,5,4),(1,2,6,5),(3,0,4,7)],[(0,0)]*8); F.solid(V,[(0,1,2,3)])
    for sx in(-1,1): F.add('wood',[(x+sx*w/2,y-d/2,q+ht),(x+sx*w/2,y+d/2,q+ht),(x+sx*w/2,y,q+ht+1.8)],[(0,1,2)],[(0,0),(d,0),(d/2,1.8)])
hut(20,-34,3.16,8,6.4,2.9); F.box('wood',21.6,-35.2,3.22,2.2,1.2,.78); barrel(17,-36.2,3.22); barrel(17.8,-36.4,3.22,.9); crate(23,-36,3.22,.9,.1); F.torch+=[(21.4,-35.2,4.12),(18.4,-30.4,5.4)]; F.box('iron',18.4,-30.6,4.9,.08,.3,.5,solid=False); F.tube('gold',21.4,-35.2,4.0,.07,.05,.12,8,1)
F.box('wood',20,-30.2,3.0,2,1,.16)
# camp fire, cannons, chest and gold
fx,fy=-3,-30; g=h(fx,fy)
for i in range(9): a_=i/9*6.283; z.rock(fx+math.cos(a_)*.8,fy+math.sin(a_)*.8,.2,.05,solid=False)
F.torch+=[(fx,fy,g+.35),(fx+.2,fy+.1,g+.2),(fx-.2,fy-.05,g+.25)]; [F.tube('wood',fx+math.cos(a_)*.3,fy+math.sin(a_)*.3,g,.09,.07,.35,7,1) for a_ in(0,2.1,4.2)]; F.box('x',fx,fy,g,1.2,1.2,1.4,vis=False)
for a_ in(.6,2.4,4.3): x,y=fx+math.cos(a_)*2.4,fy+math.sin(a_)*2.4; F.box('wood',x,y,h(x,y)-.05,1.7,.42,.5,a_+1.57)
c=z.model('ship_cannon',2.5,(-9,-12.5,h(-9,-12.5)-.05),math.pi/2,axis='max',tris=5000); 
for x,y in((-13,-13),(-17,-13.5)): z.copy(c,(x,y,h(x,y)-.05),math.pi/2*0,1,(-9,-12.5,h(-9,-12.5)-.05))
z.model('chest__fantasy',1.7,(-22,-52,h(-22,-52)-.1),.4,frame=125); z.model('chest__fantasy',1.5,(SX-.9,SY+14,SZ+7.36),0,frame=125)
for k in range(40): a_=r.random()*6.283; q=abs(r.gauss(0,.6)); x,y=-22+math.cos(a_)*(1.0+q),-51.5+math.sin(a_)*(1.0+q); F.tube('gold',x,y,h(x,y),.11,.11,.035,10,1)
z.model('pack_of_old_towers_in_ruins',15,(-52,1,16.2),1.,tris=11000)
z.keepout+=[(20,-34,8),(8.7,-13,4),(-3,-30,4),(-22,-52,4),(0,-20,3.5),(-50,-2,9),(-9,-13,3),(-15,-13,4)]+[(RA[0]+(RB[0]-RA[0])*k/8,RA[1]+(RB[1]-RA[1])*k/8,4.4) for k in range(9)]
for x,y,k in((-26,-8,2.2),(-24,-14,1.4),(30,-6,2.6),(27,-16,1.5),(26,12,2.4),(-28,10,2.8),(-22,22,1.8),(30,-52,2.0),(6,-60,1.6),(-33,-58,2.4),(-6,-48,1.),(12,-22,.8),(38,30,3.),(-36,34,3.2)): z.rock(x,y,k)
z.plant('palm',40,(-36,36,-72,-10),1.6,8,3.4,1.0,.5); z.plant('tree',26,(-70,70,-100,20),9,34,4.2,1.,.55)
z.place['coins']=[[0,-14,None],[-6,-20,None],[8.7,4,1.78],[8.7,20,1.78],[SX,SY+0,SZ+4.75],[SX,SY+9.4,SZ+7.1],[SX,SY-6,SZ+6.3],[20,-33,3.22],[-22,-49.4,None],[-28,-20.8,None],[-47,-5,None],[14,-48,None],[-26,-30,None]]; z.place['kelp']=[[round(x,1),round(y,1),round(h(x,y),2)] for x,y in [(r.uniform(-60,60),r.uniform(14,80)) for _ in range(160)] if h(x,y)<-5]; z.place['ra']=[*RA,*RB]
fern=[];vine=[]
for _ in range(20000):
    if len(fern)>=260: break
    x,y=r.uniform(-84,84),r.uniform(-82,34); g=h(x,y)
    if g<2.9 or z.slope(x,y)>.8 or abs(x-20)<7 and abs(y+34)<7 or math.hypot(x+50,y+2)<10 or np.hypot(*(lambda u:(x-RA[0]-(RB[0]-RA[0])*u,y-RA[1]-(RB[1]-RA[1])*u))(max(0,min(1,((x-RA[0])*(RB[0]-RA[0])+(y-RA[1])*(RB[1]-RA[1]))/((RB[0]-RA[0])**2+(RB[1]-RA[1])**2)))))<3.4 or any(math.hypot(x-m[0],y-m[1])<m[2]*.8 for m in z.keepout) or any(abs(x-q[0])<1 and abs(y-q[1])<1 for q in fern): continue
    fern.append([round(x,2),round(y,2),round(g-.05,2),round(r.uniform(.8,1.9),2),1])
for _ in range(20000):
    if len(vine)>=130: break
    x,y=r.uniform(-60,60),r.uniform(-84,36); g=h(x,y)
    if g<9 or z.slope(x,y)<1.7 or math.hypot(x+50,y+2)<9: continue
    vine.append([round(x,2),round(y,2),round(g+.4,2),round(r.uniform(2.5,7),1),1])
z.place.update(ferns=fern,vines=vine); print('ferns',len(fern),'vines',len(vine))
z.finish(lm=2048)
