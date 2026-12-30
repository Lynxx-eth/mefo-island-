from zone import *
ICE='ice' in sys.argv
z=Zone('icehall' if ICE else 'skyhall',lambda X,Y:np.zeros(np.shape(X))-.02,30,0,0,31,-2,30,full=True); z.land(1,cut=-99,keep=lambda x,y,q:np.hypot(x,y)<3)
F=z.F; R=11.6
def floor():
    k=48
    for r0,r1,m in((0,2.2,'c_f3b94a_35'),(2.2,3.0,'c_5b2cc4_5'),(3.0,3.2,'c_f3b94a_35'),(7.9,8.1,'c_f3b94a_35')): z.lathe(m,0,0,[(r1,.001),(r0+1e-3,.001)],k,sm=False)
    for j,(r0,r1) in enumerate(((3.2,4.8),(4.8,6.4),(6.4,7.9),(8.1,9.8),(9.8,R+.4))):
        for i in range(16): z.lathe('c_e9e0d2_2' if (i+j)%2 else 'c_8f7cc0_2',0,0,[(r1,.001),(r0,.001)],3,a0=i/16*6.28319,a1=(i+1)/16*6.28319,sm=False)
    F.solid([(-15,-15,0),(15,-15,0),(15,15,0),(-15,15,0)],[(0,1,2,3)])
floor()
z.lathe('c_e6dccf_7',0,0,[(R,0),(R,7.6)],64,True,solid=True); z.lathe('c_f3b94a_35',0,0,[(R-.02,0),(R-.22,.02),(R-.22,.35),(R-.02,.42)],64,True); z.lathe('c_f3b94a_35',0,0,[(R,7.2),(R-.35,7.35),(R-.55,7.7),(R-.35,7.95),(R-.2,8.0)],64,True)
z.lathe('c_4a22a8_6',0,0,[(math.cos(t)*(R-.2),8+math.sin(t)*6.2) for t in np.linspace(0,1.36,14)],64,True); q=math.cos(1.36)*(R-.2),8+math.sin(1.36)*6.2; z.lathe('c_f3b94a_35',0,0,[(q[0]+.05,q[1]-.1),(q[0]-.3,q[1]-.15),(q[0]-.3,q[1]+.5)],40,True); z.lathe('n_fff0d8',0,0,[(q[0],q[1]+.5),(.01,q[1]+.5)],30,True)
for i in range(12): # ribs
    a=(i+.5)/12*6.28319; P=[(math.cos(t)*(R-.32),8+math.sin(t)*6.1) for t in np.linspace(0,1.36,12)]
    for (r0,z0),(r1,z1) in zip(P,P[1:]):
        w=.12; f=lambda r,o,zz:(math.cos(a)*r-math.sin(a)*o,math.sin(a)*r+math.cos(a)*o,zz); F.quad('c_f3b94a_35',[f(r0,w,z0),f(r0,-w,z0),f(r1,-w,z1),f(r1,w,z1)],[(0,0)]*4)
r=random.Random(5)
for i in range(120): t=r.uniform(.12,1.25); a=r.random()*6.283; z.ball('n_ffe9b0',math.cos(a)*math.cos(t)*(R-.42),math.sin(a)*math.cos(t)*(R-.42),8+math.sin(t)*6.0,r.uniform(.025,.07),5)
for i in range(12):
    a=(i+.5)/12*6.28319; z.column(math.cos(a)*9.3,math.sin(a)*9.3,0,7.3,.40,'c_fbf4e8_4','c_f3b94a_35')
    b=i/12*6.28319+math.pi/2
    if i==6: continue
    F.box('c_e6dccf_5',math.cos(b)*(R-.06),math.sin(b)*(R-.06),1.6,.06,.07,4.4,b,solid=False); F.box('c_e6dccf_5',math.cos(b)*(R-.06),math.sin(b)*(R-.06),3.4,.06,1.9,.07,b,solid=False)
    F.window(math.cos(b)*(R-.02),math.sin(b)*(R-.02),1.6,b+math.pi,1.9,4.6); 
for (kk) in ('glow',):
    if kk in F.G: F.G['skywin']=F.G.pop(kk)
F.G['c_f3b94a_36']=F.G.pop('trim')
z.lathe('c_d9b46a_35',0,0,[(9.62,7.25),(8.98,7.25)],60,False,sm=False) if 0 else None
# doors, dais, banners
F.box('wood',0,-R+.12,0,2.6,.2,3.6,solid=False); [F.box('c_f3b94a_35',sx*1.45,-R+.2,0,.3,.4,3.9,solid=False) for sx in(-1,1)]; F.box('c_f3b94a_35',0,-R+.2,3.7,3.4,.4,.35,solid=False); F.box('c_f3b94a_35',0,-R+.26,0,.06,.1,3.6,solid=False)
for i in(1,2,4,5,7,8,10,11): a=(i+.0)/12*6.28319+math.pi/2+.26; 
z.lathe('c_e9e0d2_2',0,0,[(2.0,0),(2.0,.25),(1.6,.25),(1.6,.5),(1.2,.5),(1.2,.75),(.01,.75)],40,sm=False,solid=True)
z.model('stylized_crystal',2.3,(0,0,2.0),0,axis='z',solid=False)
F.box('x',0,0,.7,1.6,1.6,3.5,vis=False)
z.place['coins']=[[6,0,0],[-6,0,0],[0,6,0],[4.4,4.4,0],[-4.4,4.4,0]]
if ICE:
    mp={'c_f3b94a_35':'c_dfeefa_35','c_f3b94a_36':'c_dfeefa_35','c_e6dccf_7':'iceblue','c_e6dccf_5':'c_dfeefa_35','c_e9e0d2_2':'c_cfe4f2_1','c_8f7cc0_2':'c_3f86b8_1','c_5b2cc4_5':'c_1b5f94_1','c_4a22a8_6':'iceblue','c_fbf4e8_4':'c_bfe0f4_1','n_ffe9b0':'n_dff4ff','n_fff0d8':'n_dff4ff'}
    G2={}
    for k,v in F.G.items():
        q=G2.setdefault(mp.get(k,k),([],[],[],[])); b=len(q[0]); q[0].extend(v[0]); q[1].extend(tuple(i+b for i in f) for f in v[1]); q[2].extend(v[2]); q[3].extend(v[3])
    F.G=G2
    for i in range(46): a=r.random()*6.283; q=r.uniform(8.6,11.2); L=r.uniform(.4,1.7); z.lathe('iceblue',math.cos(a)*q,math.sin(a)*q,[(.01,7.6-L),(.07*L**.5,7.6-L*.5),(.16*L**.5,7.7)],7)
def lights():
    w=D.worlds.new('w'); bpy.context.scene.world=w; n=N('',w); n.surf(n.a('Background',{0:(.95,.75,.65,1),1:.22}).outputs[0])
    light('AREA',(0,0,13.6),620,'#d8f0ff' if ICE else '#fff0d8',3,target=(0,0,0)); light('POINT',(0,0,3.6),230,'#5fc8ff' if ICE else '#b98cff',.8)
    for i in range(12): a=(i+.5)/12*6.28319; light('POINT',(math.cos(a)*7.6,math.sin(a)*7.6,5.4),62,'#a8dcff' if ICE else '#ffd9a4',.4)
    for i in range(12): a=i/12*6.28319+math.pi/2; light('AREA',(math.cos(a)*(R-.4),math.sin(a)*(R-.4),4.),80,'#bfe4ff' if ICE else '#ffc48f',2.4,target=(0,0,2))
z.finish(False,lm=64,split=.8,fullspp=60,lights=lights)
