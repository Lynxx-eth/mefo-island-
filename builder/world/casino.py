from zone import *
z=Zone('casino',lambda X,Y:np.zeros(np.shape(X))-.03,40,0,0,41,-2,30,full=True); z.land(1,cut=-99,keep=lambda x,y,q:np.hypot(x,y)<2)
F=z.F; r=random.Random(15); X0,X1,Y0,Y1,HT=-14,14,-13,15,7.2; WA='c_3b1c70_6'; GO='c_f0b43a_25'; WD='c_4a2413_3'
n=14
for i in range(n):
    for j in range(n): x,y=X0+(X1-X0)*i/n,Y0+(Y1-Y0)*j/n; F.quad('carpet',[(x,y,0),(x+2,y,0),(x+2,y+2,0),(x,y+2,0)],[(0,0)]*4); F.quad('c_1c0f33_4',[(x,y,HT),(x,y+2,HT),(x+2,y+2,HT),(x+2,y,HT)],[(0,0)]*4)
F.solid([(X0,Y0,0),(X1,Y0,0),(X1,Y1,0),(X0,Y1,0)],[(0,1,2,3)])
for a,b,c,d in((X0,Y1,X1,Y1),(X1,Y1,X1,Y0),(X1,Y0,X0,Y0),(X0,Y0,X0,Y1)): F.box(WA,(a+c)/2+(0 if a!=c else (.2 if a>0 else -.2)),(b+d)/2+(0 if b!=d else (.2 if b>0 else -.2)),-.1,abs(c-a)+.8 if a!=c else .4,abs(d-b)+.8 if b!=d else .4,HT+.2)
for (q0,q1,o,m) in((0,.9,.10,WD),(.9,1.02,.14,GO),(HT-.5,HT-.35,.16,GO),(HT-.35,HT,.12,WD)):
    F.box(m,0,Y1-o/2,q0,X1-X0,o,q1-q0,solid=False); F.box(m,0,Y0+o/2,q0,X1-X0,o,q1-q0,solid=False); F.box(m,X0+o/2,1,q0,o,Y1-Y0,q1-q0,solid=False); F.box(m,X1-o/2,1,q0,o,Y1-Y0,q1-q0,solid=False)
def tubeline(kind,P,rad=.045,cyc=False):
    P=[Vector(p) for p in P]; m=len(P)
    for i in range(m if cyc else m-1):
        a,b=P[i],P[(i+1)%m]; d=(b-a).normalized(); u=d.cross(Vector((0,0,1))); u=(Vector((1,0,0)) if u.length<.1 else u.normalized())*rad; v=d.cross(u).normalized()*rad; c=[u,v,-u,-v]
        for k in range(4): F.quad(kind,[tuple(a+c[k]),tuple(b+c[k]),tuple(b+c[(k+1)%4]),tuple(a+c[(k+1)%4])],[(0,0)]*4,True)
for i,y in enumerate((-9,-3,3,9)): tubeline('n_b04bff' if i%2 else 'n_ff8a2a',[(X0+.2,y,1.1),(X0+.2,y,HT-.55),(X0+.9,y,HT-.08),(X1-.9,y,HT-.08),(X1-.2,y,HT-.55),(X1-.2,y,1.1)])
ML=[(-.42,-.4),(-.42,.1),(-.36,.32),(-.24,.4),(-.1,.32),(0,.2),(.1,.32),(.24,.4),(.36,.32),(.42,.1),(.42,-.4),(.16,-.4),(.16,-.06),(0,-.2),(-.16,-.06),(-.16,-.4)]; tubeline('n_ffb13a',[(u*4.2,Y1-.28,4.35+v*4.2) for u,v in ML],.075,True); tubeline('n_ff3ba8',[(u*4.9,Y1-.24,4.35+v*4.9) for u,v in ML],.03,True)
for x in(-9.5,9.5):
    for y in(-6,0,6,12): z.column(x,y,0,HT-.1,.34,'c_5a2f9a_3',GO)
def ell(m,x,y,a,b,q0,q1,k=44,rim=None): 
    V=[(x+math.cos(i/k*6.28318)*a,y+math.sin(i/k*6.28318)*b,q) for q in(q0,q1) for i in range(k)]; F.add(m,V[:],[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)],[(0,0)]*2*k,True); F.add(m,V[k:],[tuple(range(k))],[(0,0)]*k); F.add(m,V[:k],[tuple(range(k))[::-1]],[(0,0)]*k)
def card(x,y,q,a,red): c,s=math.cos(a),math.sin(a); f=lambda u,v,h:(x+c*u-s*v,y+s*u+c*v,q+h); F.quad('c_f7f5ee_6',[f(-.045,-.065,.003),f(.045,-.065,.003),f(.045,.065,.003),f(-.045,.065,.003)],[(0,0)]*4); F.quad('c_b3121c_6' if red else 'c_101014_6',[f(-.018,-.022,.005),f(.018,-.022,.005),f(.018,.022,.005),f(-.018,.022,.005)],[(0,0)]*4)
def chips(x,y,q,k,c): z.lathe('c_%s_5'%c,x,y,[(.036,q),(.036,q+.0095*k),(.001,q+.0095*k)],12,sm=False); [z.lathe('c_f7f5ee_6',x,y,[(.0368,q+.0095*j+.003),(.0368,q+.0095*j+.0055)],12) for j in range(0,k,2)]
def stool(x,y): z.lathe(GO,x,y,[(.22,0),(.20,.03),(.04,.05),(.04,.60)],14); z.lathe('c_a01828_5',x,y,[(.05,.58),(.20,.60),(.21,.68),(.17,.72),(.001,.73)],16); F.box('x',x,y,0,.34,.34,.72,vis=False)
CH=['b3121c','1f5fc0','101014','0c8a4a','f0b43a','6a2be0']
# roulette table
tx,ty=0,1.; ell(WD,tx,ty,2.7,1.25,.80,.93); ell('felt',tx,ty,2.52,1.08,.88,.945); ell(WD,tx,ty,.95,.5,.06,.82); ell(GO,tx,ty,1.2,.7,0,.08); F.box('x',tx,ty,0,4.6,1.9,.94,vis=False)
z.model('roulette_table',1.3,(tx-1.35,ty,.93),0,tris=16000,solid=False,tex=1024)
for i in range(12):
    for j in range(3): x,y=tx-.45+i*.19,ty-.32+j*.215; F.quad('c_b3121c_8' if (i*3+j)%2 else 'c_0d0d10_8',[(x,y,.948),(x+.178,y,.948),(x+.178,y+.203,.948),(x,y+.203,.948)],[(0,0)]*4)
for y in(-.345,.335): F.quad('c_f5e6c0_7',[(tx-.47,ty+y,.9485),(tx+1.84,ty+y,.9485),(tx+1.84,ty+y+.014,.9485),(tx-.47,ty+y+.014,.9485)],[(0,0)]*4)
for i in range(16): chips(tx-.3+r.uniform(0,2.1),ty+r.uniform(-.7,.7),.946,r.randint(2,11),r.choice(CH))
for x,y in((-1.4,-1.7),(-.2,-1.85),(1.,-1.75),(-1.4,1.7),(1.0,1.75)): stool(tx+x,ty+y)
# card tables
def table(x,y,a=0):
    ell(WD,x,y,1.55,1.0,.74,.84); ell('c_5a2f9a_7' if a else 'felt',x,y,1.36,.82,.80,.852); ell(GO,x,y,.62,.42,0,.06); ell(WD,x,y,.42,.28,.05,.76); F.box('x',x,y,0,2.7,1.6,.85,vis=False)
    for i in range(6): t=i/6*6.283+.4; card(x+math.cos(t)*.95,y+math.sin(t)*.5,.853,t+1.57,i%2); card(x+math.cos(t)*.95+.10,y+math.sin(t)*.5+.02,.8535,t+1.45,i%3==0); chips(x+math.cos(t+.25)*.86,y+math.sin(t+.25)*.44,.853,r.randint(3,9),r.choice(CH)); stool(x+math.cos(t)*1.95,y+math.sin(t)*1.42)
    for i in range(5): card(x-.24+i*.12,y,.853,0,i%2)
table(-5.9,-3.6); table(5.9,-3.6,1); table(5.9,7.2)
p=z.model('poker_set',.95,(-5.9,-3.6,.853),.3,tris=6000,solid=False,tex=512) if 0 else None
# slot machines round the real reels
cab=[pbr('cabA','#5b2cc4',.25,.2),pbr('cabB','#8a1030',.25,.2)]; gold=pbr('g','#f0b43a',.22,1); scr=pbr('scr','#120a20',.15)
def slot(col,ci):
    obs=[]
    def B(cx,cy,cz,sx,sy,sz,m,bv=.04): bpy.ops.mesh.primitive_cube_add(size=1,location=(cx,cy,cz)); o=bpy.context.object; o.scale=(sx,sy,sz); bpy.ops.object.transform_apply(location=False,scale=True,rotation=False); o.data.materials.append(m); b=o.modifiers.new('b','BEVEL'); b.width=bv; b.segments=2; obs.append(o)
    m=cab[ci]; B(0,.12,.45,.86,.62,.9,m); B(0,.28,1.28,.86,.30,.8,m); B(0,.10,1.92,.94,.62,.42,m,.1); B(-.40,.0,1.30,.07,.5,.82,gold,.02); B(.40,.0,1.30,.07,.5,.82,gold,.02); B(0,-.18,.93,.86,.34,.07,gold,.02); B(0,-.2,1.92,.74,.03,.27,pbr('mar'+col,col,.4,0,col,5),.01); B(0,-.2,.45,.6,.02,.5,scr,.01)
    e=put('slot_machine',.86,(0,0,1.0),0,axis='x'); obs+= [D.objects[k] for k in e['obs']]
    for i in range(3): B(-.22+i*.22,-.27,.98,.12,.08,.03,pbr('bt'+str(i),('#ff3b3b','#ffd23a','#3bff7a')[i],.3,0,('#ff3b3b','#ffd23a','#3bff7a')[i],4),.01)
    return z.take('slot',obs,None,False,512)
SL=[slot('#ff8a2a',0),slot('#22d3ee',1),slot('#ff3ba8',0)]; spots=[(X0+.75,-10+i*1.25,-math.pi/2+math.pi) for i in range(9)]+[(X1-.75,-10+i*1.25,-math.pi/2) for i in range(9)]
for i,(x,y,a) in enumerate(spots):
    if 5.2<abs(y)<6.8 and 0: continue
    z.copy(SL[i%3],(x,y,0),a,1,(0,0,0),solid=False); F.box('x',x,y,0,.8,.95,2.1,vis=False); stool(x+(1.15 if x<0 else -1.15),y)
for o in SL: z.models.remove(o); D.objects.remove(o)
# wheel of fortune, stage and bar
z.lathe('c_2a1450_4',0,12.4,[(4.2,0),(4.2,.35),(.01,.35)],40,sm=False); z.lathe(GO,0,12.4,[(4.25,.28),(4.25,.38),(4.0,.38)],40); F.solid([(math.cos(i/20*6.283)*4.2,12.4+math.sin(i/20*6.283)*4.2,q) for q in(0,.35) for i in range(20)],[(i,(i+1)%20,20+(i+1)%20,20+i) for i in range(20)]+[tuple(range(20,40))])
z.model('low_poly_spinning_wheel',3.3,(0,12.8,.35),0,axis='z',solid=False); F.box('x',0,12.8,.35,2.8,.8,3.2,vis=False)
bx,by=-8.6,11.6; F.box(WD,bx,by-1.2,0,7,.7,1.05); F.box(GO,bx,by-1.2,1.05,7.2,.9,.07); F.box('n_b04bff',bx,by-1.57,.18,6.8,.03,.05,solid=False)
F.box(WD,bx,Y1-.35,0,7,.6,3.6); [F.box(GO,bx,Y1-.62,q,6.8,.5,.05,solid=False) for q in(1.2,1.8,2.4,3.0)]; F.box('n_ffcf80',bx,Y1-.655,3.45,6.6,.02,.06,solid=False)
for q in(1.25,1.85,2.45):
    for i in range(24): x=bx-3.2+i*.278; c=r.choice(['1f8a5a','b3121c','f0b43a','6a2be0','c8d8e0','a0521a']); k=r.uniform(.8,1.15); z.lathe('c_%s_2'%c,x,Y1-.62,[(.055,q),(.058,q+.22*k),(.022,q+.30*k),(.020,q+.40*k),(.001,q+.40*k)],8)
for i in range(5): stool(bx-2.6+i*1.3,by-2.1)
# lounge corner
for x,y,a in((8.8,12.6,0),(11.9,10.2,-1.571)): F.box('c_a01828_7',x,y,0,3.2,1.1,.45,a); c_,s_=math.cos(a),math.sin(a); F.box('c_a01828_7',x-s_*.45,y+c_*.45,.45,3.2,.25,.6,a); [F.box('c_c02838_7',x+c_*k-s_*-.05,y+s_*k+c_*-.05,.45,1.45,.8,.14,a,solid=False) for k in(-.78,.78)]
z.lathe(GO,9.4,10.4,[(.35,0),(.05,.05),(.05,.5),(.62,.52),(.62,.56),(.001,.56)],24); F.box('x',9.4,10.4,0,1,1,.56,vis=False)
# doors out, chandeliers
F.box('c_5a3414_4',0,Y0+.12,0,3.2,.2,4.2,solid=False); F.box(GO,0,Y0+.24,0,.08,.06,4.2,solid=False); [F.box(GO,sx*1.75,Y0+.2,0,.32,.4,4.5,solid=False) for sx in(-1,1)]; F.box(GO,0,Y0+.2,4.25,3.9,.4,.35,solid=False)
def chand(x,y,q,k=1.):
    F.tube(GO,x,y,q,.03,.03,HT-q,6,0)
    for R_,dz,m in((1.0*k,0,14),(.62*k,.35,10)):
        tubeline(GO,[(x+math.cos(i/m*6.283)*R_,y+math.sin(i/m*6.283)*R_,q+dz) for i in range(m)],.025,True)
        for i in range(m): z.ball('n_fff0c8',x+math.cos(i/m*6.283)*R_,y+math.sin(i/m*6.283)*R_,q+dz+.12,.075,7)
for x,y in((0,1),(-5.9,-3.6),(5.9,-3.6),(0,-8.5),(5.9,7.2)): chand(x,y,4.7,1.25 if x==0 and y==1 else .9)
z.place['coins']=[[0,-6,0],[-8,-8,0],[8,-8,0],[-5.9,5,0],[2.5,12,.36],[8.6,4,0]]
def lights():
    w=D.worlds.new('w'); bpy.context.scene.world=w; n=N('',w); n.surf(n.a('Background',{0:(.30,.18,.55,1),1:.30}).outputs[0])
    for x,y,e in((0,1,520),(-5.9,-3.6,330),(5.9,-3.6,330),(0,-8.5,300),(5.9,7.2,330),(-8.6,9,240),(0,10,260)): light('AREA',(x,y,4.5),e,'#ffd9a6',1.6,target=(x,y,0)); light('POINT',(x,y,5.1),e*.35,'#ffcf98',.8)
    for y in(-9,-3,3,9): c='#b04bff' if y in(-3,9) else '#ff8a2a'; [light('POINT',(s*(X1-.5),y,3.4),120,c,.5) for s in(-1,1)]; light('POINT',(0,y,HT-.5),70,c,.6)
    light('AREA',(0,Y1-1.2,4.4),260,'#ffb84a',3,target=(0,Y1,4.3)); light('AREA',(-8.6,Y1-1.5,3.2),110,'#ffcf98',4,target=(-8.6,Y1,2))
    for x in(-12.6,12.6): light('AREA',(x,-5,3.),150,'#ff9ad8',8,target=(x*1.1,-5,1))
z.finish(False,lm=64,split=1.0,fullspp=64,lights=lights)
