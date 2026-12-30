from zone import *
IS=[(0,-62,6,15.5,2.3,15),(-46,-16,10,15.5,5,16),(44,-18,9,13.5,7.6,14),(0,40,14,37.5,2.,30)]
def ed(a,seed): return 1+.09*np.sin(a*2+seed)+.06*np.sin(a*3+seed*2)+.035*np.sin(a*7+seed)
FL=[(-17,8.6,4.4,9),(18.5,9.6,4.,8)]
def H(X,Y):
    Z=np.full(np.shape(X),-60.)
    for cx,cy,zt,R,sd,dp in IS:
        a=np.arctan2(Y-cy,X-cx); q=np.hypot(X-cx,Y-cy)/(R*ed(a,sd)); t=zt+.35*fbm(X/7+sd,Y/7,3)*(ss(q,.75,.95) if R>30 else ss(q,.3,.7))-.9*ss(q,.80,1.0)
        if R>30:
            for fx,fn,w,L in FL: s_=fx+.9*np.sin(np.maximum(Y-fn,0)*.45); d=np.abs(X-s_); g=ss(d,w*.62,w*.42)*ss(Y,fn+L+1.5,fn+L-1.5)*(Y>cy-60); t=t*(1-g)+(zt-1.25)*g
        Z=np.where(q<1,np.maximum(Z,t),Z)
    return Z
z=Zone('cloud',H,170,0,-8,561,-62,30); z.land(.30,cut=-99,keep=lambda x,y,q:q>4.5)
F=z.F; h=z.h; r=random.Random(3)
def under(cx,cy,zt,R,seed,dep,A=84,S=26):
    V=[];Fc=[]
    for j in range(S+1):
        u=j/S
        for i in range(A):
            a=i/A*6.28318; e=float(ed(np.array(a),seed))*R; q=mn.fractal(Vector((math.cos(a)*2.2,math.sin(a)*2.2,u*4+seed)),1,2,5)
            if u<.12: k=u/.12; w=e-1.3+1.45*k; zz=zt-.98-.30*k*k
            else: k=(u-.12)/.88; w=(e+.15)*((1-k)**.72*(1+.30*q*min(k*5,1))+.015); zz=zt-1.28-dep*k*(1+.25*q)
            V.append((cx+math.cos(a)*w,cy+math.sin(a)*w,zz))
    for j in range(S):
        for i in range(A): Fc.append((j*A+i,(j+1)*A+i,(j+1)*A+(i+1)%A,j*A+(i+1)%A))
    F.add('rock',V,Fc,[(0,0)]*len(V),True)
for i in IS: under(*i)
for i,(x,y,q,zt) in enumerate(((-74,46,6,22),(70,58,8,18),(-70,-66,5,12),(78,-62,6.5,3),(-28,-104,4,1),(-90,0,7,30))): under(x,y,zt,q,i+11,q*1.3,40,16); F.disc('hedge',x,y,zt-.95,q*.98,30)
# the castle, and white bridges between the isles
z.castle(0,44,14.,{'roof':'roofgold','stone':'white','trim':'trimw'}); 
edge=lambda i,a:(IS[i][0]+math.cos(a)*(IS[i][3]*float(ed(np.array(a),IS[i][4]))-1.6),IS[i][1]+math.sin(a)*(IS[i][3]*float(ed(np.array(a),IS[i][4]))-1.6))
def br(i,j,ai=None,aj=None,arch=1.2):
    a=math.atan2(IS[j][1]-IS[i][1],IS[j][0]-IS[i][0]); p=edge(i,ai if ai is not None else a); q=edge(j,aj if aj is not None else a+math.pi); z.bridge((*p,h(*p)-.02),(*q,h(*q)-.02),3.2,arch); z.keepout+=[(*p,3.5),(*q,3.5)]; z.place.setdefault('br',[]).append([*p,*q]); print('bridge',i,j,[round(k,1) for k in(*p,h(*p),*q,h(*q))])
br(0,3,math.pi/2,-math.pi/2,1.5); br(0,1); br(0,2); br(1,3,None,math.pi+.42); br(2,3,None,-.42)
t=z.model('empty_temple',13,(-46,-15,h(-46,-15)-.55),.5,tex=1024)
m=z.model('magic_portal',8.6,(45,-14,h(45,-14)-.15),-.45,tris=15000); print('portal',list(m['dim']))
fc=z.model('floating_castle',46,(86,70,8),-.6,tris=11000,tex=1024,drop=('Sky','Cloud','Outline','Trail'),solid=False)
F.box('wood',0,-79.5,5.05,3.4,9,.3); z.keepout.append((0,-76,4)); [F.box('wood',sx*1.6,-83.7+i*4,5.35,.16,.16,1.) for sx in(-1,1) for i in range(3)]
z.keepout+=[(0,44,29),(-46,-15,9),(45,-14,6),(0,-62,5),(0,-69,4.5),(0,-55,4),(0,10,5),(0,16,5)]+[(fx,fn+3,5) for fx,fn,_,_ in FL]
z.plant('tree',34,(-60,60,-80,80),5,30,3.6,1.2,.35,ok=lambda x,y:all(h(x+math.cos(a)*2.2,y+math.sin(a)*2.2)>0 for a in(0,1.57,3.14,4.71)))
z.place['falls']=[[fx,fn-2.2,w,L+1,12.98,-13] for fx,fn,w,L in FL]
z.place['coins']=[[0,-66,None],[0,-26,'f'],[-23,-39,'f'],[22.5,-39.5,'f'],[-46,-15,None],[45,-19,None],[0,8,None],[0,31,14],[-11,33,14],[11,34,14],[-22,12,None],[24,14,None],[0,27,20.5]]
z.finish(lm=2048,split=2.6)
