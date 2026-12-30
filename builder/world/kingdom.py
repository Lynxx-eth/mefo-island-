# a rival kingdom: landing shore, battlefield, and a castle to storm.  python3 src/kingdom.py redfang|dune|black
from zone import *
K=[a for a in sys.argv[1:] if not a.startswith('-')][0]; SEED=dict(redfang=2,dune=11,black=23)[K]; CY=34.; GY=CY-17 # castle middle, gate line
def H(X,Y):
    s=SEED; n=fbm(X/11+s,Y/11,3); f=2.3+1.9*ss(Y,-58,8)+.30*n; ax=np.abs(X+3*np.sin(Y*.05+s)); side=ss(ax+5*fbm(X/18+s,Y/18,4),40,62)
    if K=='dune': hill=8+7*np.abs(np.sin(X*.055+1.8*fbm(X/40+s,Y/40,3)+Y*.018))+3*fbm(X/16,Y/16+s,4)
    elif K=='black': hill=12+16*np.abs(fbm(X/26+s,Y/26,5,True))+6*fbm(X/9,Y/9+s,4)
    else: hill=8+9*fbm(X/22+s,Y/22,5)+3
    b=f+side*hill+ss(Y+5*fbm(X/16+s,Y/16+3,4),66,84)*hill*1.15
    pd=ss(np.maximum(np.abs(X)/27,np.abs(Y-CY)/26),1.16,.96); b=b*(1-pd)+4.2*pd; rd=ss(np.abs(X-3.2*np.sin(Y*.07)*ss(Y,8,-10)),5.5,2.5)*ss(Y,-64,-56)*(1-pd); b=b*(1-rd*.8)+(2.3+1.9*ss(Y,-58,8))*rd*.8
    sh=ss(Y+4*fbm(X/14,Y/14+s,3),-62,-76); b=b*(1-sh)+(-6.5)*sh; r=np.hypot(X*.92,Y-14); e=ss(r,96,112); return b*(1-e)+(-7)*e
z=Zone(K,H,228,0,14,457,-8,44); z.land(.44,cut=-7.02); z.rough(1.3,scale=.26); F=z.F; h=z.h; r=random.Random(SEED)
REN=dict(redfang={'cloth':'c_8a1622_8'},dune={'cloth':'c_1f7f86_8','hedge':'c_7d8a3a_9'},black={'cloth':'c_2b4a7a_8','hedge':'c_dfe9f2_9'})[K]
z.castle(0,CY,4.22,REN); F.G.pop('sign',None)
# the throne stands before the keep: win it and sit
ty=CY-4.0; q0=4.22
for i,(w,d) in enumerate(((5.6,3.4),(4.6,2.8),(3.6,2.2))): F.box('trim',0,ty-.4+i*.22,q0+i*.22,w,d,.22,solid=False)
F.solid([(-2.8,ty-2.3,q0),(2.8,ty-2.3,q0),(2.8,ty-1.3,q0+.66),(-2.8,ty-1.3,q0+.66),(2.8,ty+1.3,q0+.66),(-2.8,ty+1.3,q0+.66)],[(0,1,2,3),(3,2,4,5)])
cc=dict(redfang='c_a01828_7',dune='c_1f7f86_7',black='c_2b4a7a_7')[K]; tq=q0+.66
F.box(cc,0,ty+.25,tq+.42,.86,.80,.12); F.box('gold',0,ty+.25,tq,1.06,.96,.42); F.box('gold',0,ty+.72,tq+.42,1.10,.14,1.62); F.box(cc,0,ty+.63,tq+.62,.80,.06,1.20,solid=False)
for sx in(-1,1): F.box('gold',sx*.50,ty+.25,tq+.42,.12,.86,.30); F.tube('gold',sx*.50,ty+.72,tq+2.0,.09,.02,.42,8,0); F.tube('gold',sx*.50,ty-.18,tq+.72,.09,.09,.06,10,1)
F.tube('gold',0,ty+.72,tq+2.0,.16,.02,.55,8,0)
for y in np.arange(ty-9,ty-2.2,1.0): F.quad(cc,[(-1.1,y,q0+.02),(1.1,y,q0+.02),(1.1,y+1,q0+.02),(-1.1,y+1,q0+.02)],[(0,0)]*4)
# landing stage
for i in range(18): F.box('wood',0,-80+i*.95,1.62,3.6,.86,.14)
for sx in(-1.7,1.7):
    for y in(-79,-74,-69,-64): F.box('wood',sx,y,-7,.24,.24,9.3)
F.quad('wood',[(-1.7,-63.2,1.72),(1.7,-63.2,1.72),(1.7,-60.5,h(0,-60.5)+.05),(-1.7,-60.5,h(0,-60.5)+.05)],[(0,0),(3,0),(3,3),(0,3)]); F.solid([(-1.7,-63.2,1.72),(1.7,-63.2,1.72),(1.7,-60.3,h(0,-60.3)+.03),(-1.7,-60.3,h(0,-60.3)+.03)],[(0,1,2,3)])
OB=[]
# your camp: tents, stands, fire
def tent(x,y,a,w=3.6,d=4.2,ht=3.1):
    q=h(x,y); c,s_=math.cos(a),math.sin(a); p=lambda u,v,k:(x+c*u-s_*v,y+s_*u+c*v,q+k)
    for sx in(-1,1):
        V=[p(sx*w/2,-d/2,.0),p(sx*w/2,d/2,.0),p(sx*w*.42,d/2,1.0),p(sx*w*.42,-d/2,1.0)]; F.quad('cloth_',V[::sx],[(0,0),(d*.6,0),(d*.6,.3),(0,.3)][::sx]); V=[p(sx*w*.5,-d/2-.2,.95),p(sx*w*.5,d/2+.2,.95),p(0,d/2+.2,ht),p(0,-d/2-.2,ht)]; F.quad('cloth_',V[::sx],[(0,0),(d*.6,0),(d*.6,1.2),(0,1.2)][::sx])
    F.add('cloth_',[p(-w/2,d/2,0),p(w/2,d/2,0),p(w*.42,d/2,1),p(0,d/2,ht),p(-w*.42,d/2,1)],[(0,1,2,3,4)],[(0,0),(1,0),(1,.3),(.5,1),(0,.3)])
    F.tube('wood',*p(0,-d/2,0),.06,.05,ht+.4,8,1); F.tube('wood',*p(0,d/2,0),.06,.05,ht+.4,8,1); F.box('x',x,y,q,w,d,2.2,a,vis=False); OB.append([round(x,2),round(y,2),2.7])
tent(-13,-50,.5); tent(-19,-43,.9); tent(14,-50,-.5); tent(20,-43,-.9)
def pole(x,y,mat='flagm',ht=6.2):
    q=h(x,y); F.tube('wood',x,y,q-.2,.07,.05,ht+.2,8,1); F.tube('gold',x,y,q+ht,.10,.02,.3,8,0); F.add(mat,[(x+u*.26,y+.16*math.sin(u*.9),q+ht-.2-v*1.1+.1*math.sin(u*.8)) for u in range(9) for v in(0,1)],[(2*i,2*i+2,2*i+3,2*i+1) for i in range(8)],[(u/8*.5,1-v) for u in range(9) for v in(0,1)]); F.box('x',x,y,q,.24,.24,2,vis=False)
for x,y in((-6.5,-46),(6.5,-46),(-9,-56),(9,-56)): pole(x,y)
for sx in(-1,1):
    for y in(-22,-4,11): pole(sx*(7.5 if y<8 else 9.5),y,'flag',5.4)
fx,fy=-6,-52; g=h(fx,fy); F.torch+=[(fx,fy,g+.35),(fx+.2,fy+.1,g+.2)]; [F.tube('wood',fx+math.cos(a)*.3,fy+math.sin(a)*.3,g,.09,.07,.35,7,1) for a in(0,2.1,4.2)]; F.box('x',fx,fy,g,1.2,1.2,1.2,vis=False); OB.append([fx,fy,1.2])
for x,y,s_,a in((10,-53,.9,.2),(11,-52.4,.8,.7),(10.4,-52.8,.7,1.2)): F.box('wood',x,y,h(x,y)+(0 if s_!=.7 else .88),s_,s_,s_,a); 
OB.append([10.5,-52.7,1.4])
# sharpened stakes across the field, with gaps to run through
def stakes(x0,x1,y):
    n=int(abs(x1-x0)/.55)
    for i in range(n): x=x0+(x1-x0)*(i+.5)/n; yy=y+.35*math.sin(i*1.7); q=h(x,yy); a=.55+r.uniform(-.1,.1); L=r.uniform(1.5,2.0); F.add('wood',[(x-.08,yy,q-.2),(x+.08,yy,q-.2),(x+.08,yy+.16,q-.2),(x-.08,yy+.16,q-.2),(x,yy-L*math.sin(a),q+L*math.cos(a))],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],[(0,0),(.2,0),(.1,L)]*2)
    q=h((x0+x1)/2,y); F.solid([(x0,y-.9,q-1),(x1,y-.9,q-1),(x1,y-.9,q+1.5),(x0,y-.9,q+1.5),(x0,y+.4,q-1),(x1,y+.4,q-1),(x1,y+.4,q+1.5),(x0,y+.4,q+1.5)],[(0,1,2,3),(4,5,6,7),(0,3,7,4),(1,2,6,5)]); m=max(1,round(abs(x1-x0)/2.2)); OB.extend([round(x0+(x1-x0)*(i+.5)/m,2),y-.3,1.5] for i in range(m))
stakes(-24,-14,-14); stakes(14,24,-14); stakes(-30,-22,2); stakes(22,30,2)
for x,y,k in((-27,-30,2.2),(27,-28,2.0),(-11,-31,1.1),(12,-34,1.2),(-16,-1,1.3),(17,-3,1.2),(-33,-12,2.8),(34,-14,3.),(-30,-52,2.4),(30,-54,2.6)): z.rock(x,y,k); OB.append([x,y,round(k*.95,2)])
z.keepout+=[(0,CY,29),(-13,-50,5),(-19,-43,5),(14,-50,5),(20,-43,5)]+[(0,y,33) for y in range(-60,12,8)]
if K=='redfang': z.plant('tree',90,(-92,92,-60,112),3,40,4.2,1.05,.7); z.plant('pine',46,(-92,92,-40,112),8,44,3.4,1.0,.8)
elif K=='dune':
    z.plant('palm',46,(-84,84,-62,60),2.4,13,4.4,1.05,.5)
    z.model('pack_of_old_towers_in_ruins',17,(-60,6,h(-60,6)),1.,tris=9000)
else: z.plant('pine',150,(-94,94,-60,116),3,44,3.4,1.0,.85)
z.place['ob']=OB; z.place['cy']=CY; z.place['throne']=[0,ty+.25,tq+.54]; z.place['coins']=[]
z.finish(lm=1024,split=2.4)
