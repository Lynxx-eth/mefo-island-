"""the castle you can walk into: what you see, and a simpler solid copy for walking on"""
import math, random
P2=math.pi*2
class Fort:
    def __init__(s): s.G={}; s.S=[[],[]]; s.torch=[]; s.r=random.Random(4)
    def add(s,m,V,F,U,sm=False):
        g=s.G.setdefault(m,([],[],[],[])); k=len(g[0]); g[0].extend(V); g[2].extend(U); g[1].extend(tuple(i+k for i in f) for f in F); g[3].extend([sm]*len(F))
    def solid(s,V,F): k=len(s.S[0]); s.S[0].extend(V); s.S[1].extend(tuple(i+k for i in f) for f in F)
    def quad(s,m,p,uv,sm=False): s.add(m,p,[(0,1,2,3)],uv,sm)
    def box(s,m,x,y,z,w,d,h,a=0,solid=True,vis=True,skip=()):
        c,n=math.cos(a),math.sin(a); C=[(x+c*i*w/2-n*j*d/2,y+n*i*w/2+c*j*d/2,z+k*h) for k in(0,1) for j in(-1,1) for i in(-1,1)]
        fs=dict(s=(0,1,5,4,w,h),e=(1,3,7,5,d,h),n=(3,2,6,7,w,h),w=(2,0,4,6,d,h),t=(4,5,7,6,w,d),b=(2,3,1,0,w,d)); o=(x*.37+y*.61+z*.13)%1
        if vis:
            for k,(p,q,r,t,u,v) in fs.items():
                if k in skip: continue
                b=z if k in'senw' else 0; s.quad(m,[C[p],C[q],C[r],C[t]],[(o,b),(o+u,b),(o+u,b+v),(o,b+v)])
        if solid: s.solid(C,[(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6),(4,5,7,6),(2,3,1,0)])
    def tube(s,m,x,y,z,r0,r1,h,k=28,cap=1,solid=False,u=1.,inside=False):
        V=[];U=[];F=[]
        for i in range(k+1):
            t=i/k*P2; V+=[(x+math.cos(t)*r0,y+math.sin(t)*r0,z),(x+math.cos(t)*r1,y+math.sin(t)*r1,z+h)]; U+=[(i/k*max(r0,r1)*P2*u,z*u),(i/k*max(r0,r1)*P2*u,(z+math.hypot(h,r0-r1))*u)]
        for i in range(k): F.append((2*i,2*i+2,2*i+3,2*i+1) if not inside else (2*i+1,2*i+3,2*i+2,2*i))
        s.add(m,V,F,U,True)
        if cap: s.disc(m,x,y,z+h,r1,k)
        if solid:
            K=14; V=[(x+math.cos(i/K*P2)*max(r0,r1)*1.02,y+math.sin(i/K*P2)*max(r0,r1)*1.02,q) for q in(z,z+h) for i in range(K)]; s.solid(V,[(i,(i+1)%K,K+(i+1)%K,K+i) for i in range(K)]+[tuple(range(K,2*K))])
    def disc(s,m,x,y,z,r,k=28,solid=False,up=True):
        V=[(x+math.cos(i/k*P2)*r,y+math.sin(i/k*P2)*r,z) for i in range(k)]; f=tuple(range(k)); s.add(m,V,[f if up else f[::-1]],[(p[0],p[1]) for p in V]); 
        if solid: s.solid(V,[f])
    def ring(s,m,x,y,z,ri,ro,h,doors=(),dh=2.6,dw=.8,k=24,solid=True,vis=True):
        """hollow round wall with doorways at the given angles"""
        def op(i): t=(i+.5)/k*P2; return any(abs((t-d+math.pi)%P2-math.pi)<dw/2 for d in doors)
        p=lambda i,r,q:(x+math.cos(i/k*P2)*r,y+math.sin(i/k*P2)*r,q); O=[op(i) for i in range(k)]
        for i in range(k):
            lo=z+dh if O[i] else z; a,b=i/k*P2*ro,(i+1)/k*P2*ro; c,d=i/k*P2*ri,(i+1)/k*P2*ri
            Q=[([p(i,ro,lo),p(i+1,ro,lo),p(i+1,ro,z+h),p(i,ro,z+h)],[(a,lo),(b,lo),(b,z+h),(a,z+h)],True),([p(i+1,ri,lo),p(i,ri,lo),p(i,ri,z+h),p(i+1,ri,z+h)],[(d,lo),(c,lo),(c,z+h),(d,z+h)],True),([p(i,ro,z+h),p(i+1,ro,z+h),p(i+1,ri,z+h),p(i,ri,z+h)],[(a,0),(b,0),(b,ro-ri),(a,ro-ri)],False)]
            if O[i]: Q.append(([p(i,ri,lo),p(i+1,ri,lo),p(i+1,ro,lo),p(i,ro,lo)],[(a,0),(b,0),(b,.6),(a,.6)],False))
            for j,q in((i-1,i),(i+1,i+1)):
                if not O[i] and O[j%k]: W=[p(q,ri,z),p(q,ro,z),p(q,ro,z+dh),p(q,ri,z+dh)]; Q.append((W if q!=i else W[::-1],[(0,z),(ro-ri,z),(ro-ri,z+dh),(0,z+dh)] if q!=i else [(0,z+dh),(ro-ri,z+dh),(ro-ri,z),(0,z)],False))
            for V,U,sm in Q:
                if vis: s.quad(m,V,U,sm)
                if solid: s.solid(V,[(0,1,2,3)])
    def merlons(s,x,y,z,r,n,w=.42,h=.8):
        for i in range(n): a=(i+.5)/n*P2; s.box('stone',x+math.cos(a)*r,y+math.sin(a)*r,z,w,P2*r/n*.56,h,a,solid=False,skip=('b',))
    def window(s,x,y,z,a,w=.6,h=1.7,lit=True):
        c,n=math.cos(a),math.sin(a); pt=[(-w/2,0),(w/2,0),(w/2,h*.62)]+[(w/2*math.cos(t),h*.62+h*.38*math.sin(t)) for t in(.6,1.571,2.54)]+[(-w/2,h*.62)]; V=[(x-n*u+c*.06,y+c*u+n*.06,z+v) for u,v in pt]; s.add('glow' if lit else 'dark',V,[tuple(range(len(V)))],[(u,v) for u,v in pt])
        for u,v,ww,hh in((-w/2-.1,-.1,.2,h*.78),(w/2+.1,-.1,.2,h*.78),(0,-.3,w+.6,.22)): s.box('trim',x-n*u+c*.06,y+c*u+n*.06,z+v,.32,ww,hh,a,solid=False)
    def cone(s,x,y,z,r,h):
        k=32; V=[];U=[];F=[]
        for j in range(5):
            q=j/4; rr=r*(1-q)**1.06+.03; zz=z+h*q
            for i in range(k+1): t=i/k*P2; V.append((x+math.cos(t)*rr,y+math.sin(t)*rr,zz)); U.append((i/k*round(r*P2/2.2),q*math.hypot(r,h)/2.2))
        for j in range(4):
            for i in range(k): a=j*(k+1)+i; F.append((a,a+1,a+k+2,a+k+1))
        s.add('roof',V,F,U,True); s.disc('dark',x,y,z,r,k,up=False); s.tube('gold',x,y,z+h-.2,.1,.03,1.2,8,0)
    def flag(s,x,y,z): s.add('flag',[(x+u*.26,y+.16*math.sin(u*.9),z-v*.85+.1*math.sin(u*.8)) for u in range(9) for v in(0,1)],[(2*i,2*i+2,2*i+3,2*i+1) for i in range(8)],[(u/8*.5,1-v) for u in range(9) for v in(0,1)])
    def banner(s,x,y,z,k,a=-math.pi/2,o=.1):
        c,n=math.cos(a),math.sin(a); q=lambda u,v,oo:(x-n*u*k+c*oo,y+c*u*k+n*oo,z+v*k); s.add('banner',[q(*p,o) for p in((-.7,-2.6),(0,-3.3),(.7,-2.6),(.7,0),(-.7,0))],[(0,1,2,3,4)],[((u+.7)/1.4,1+v/3.3) for u,v in((-.7,-2.6),(0,-3.3),(.7,-2.6),(.7,0),(-.7,0))]); s.box('wood',*[(p) for p in q(0,.02,o)],.08,1.7*k,.08,a,solid=False)
    def crown(s,x,y,z,r,h=1.6,roof=2.3,flag=False,wins=5):
        s.tube('trim',x,y,z-.35,r*1.0,r*1.16,.35,cap=0); s.tube('stone',x,y,z,r*1.16,r*1.16,.5); s.merlons(x,y,z+.5,r*1.08,max(8,int(r*5.4)))
        if roof: s.tube('stone',x,y,z+.5,r*.86,r*.86,h,cap=0); s.cone(x,y,z+.5+h,r*1.1,r*roof); [s.window(x+math.cos(a)*r*.86,y+math.sin(a)*r*.86,z+.8,a,.4,.95) for a in[(i+.25)/wins*P2 for i in range(wins)]]
        if flag: s.flag(x,y,z+.5+h+r*roof+.95)
    def tower(s,x,y,z,r,h,roof=2.4,wins=3,flag=False,solid=True):
        s.tube('stone',x,y,z,r*1.1,r,h,cap=0,solid=solid); s.tube('trim',x,y,z+h*.55,r*1.07,r*1.07,.3,cap=1); s.crown(x,y,z+h,r,roof=roof,flag=flag)
        for k in range(wins):
            for i in range(4): a=i/4*P2+k*.55+x; q=h*(.24+.62*k/max(wins,1)); R=r*(1.1-.1*q/h); s.window(x+math.cos(a)*R,y+math.sin(a)*R,z+q,a,.55,1.5,s.r.random()<.75)
    def stairs(s,x,y0,z0,y1,z1,w,mat='trim'):
        """straight flight along y; the solid copy is a smooth ramp"""
        n=max(2,round(abs(z1-z0)/.2)); d=(y1-y0)/n
        for i in range(n): h=(z1-z0)*(i+1)/n; s.box(mat,x,y0+d*(i+.5),z0-.0,w,abs(d),h,solid=False,skip=('b',))
        a,b=x-w/2,x+w/2; V=[(a,y0-d*.6,z0),(b,y0-d*.6,z0),(b,y1,z1),(a,y1,z1),(a,y0,z0-1),(b,y0,z0-1),(b,y1,z0-1),(a,y1,z0-1)]; s.solid(V,[(0,1,2,3),(0,3,7,4),(1,5,6,2),(3,2,6,7)])
    def spiral(s,x,y,z0,z1,ri,ro,a0,turn,n):
        """winding stair round a post"""
        for i in range(n):
            a,b=a0+turn*i/n,a0+turn*(i+1)/n; z=z0+(z1-z0)*(i+1)/n; p=lambda t,r,q:(x+math.cos(t)*r,y+math.sin(t)*r,q); lo=z-.45
            for V,U in(([p(a,ri,z),p(a,ro,z),p(b,ro,z),p(b,ri,z)],[(0,0),(1,0),(1,.4),(0,.4)]),([p(a,ri,lo),p(a,ro,lo),p(a,ro,z),p(a,ri,z)],[(0,0),(1,0),(1,.4),(0,.4)]),([p(b,ri,lo),p(b,ro,lo),p(a,ro,lo),p(a,ri,lo)],[(0,0),(1,0),(1,.4),(0,.4)]),([p(a,ri,lo),p(a,ri,z),p(b,ri,z),p(b,ri,lo)],[(0,0),(0,.4),(.3,.4),(.3,0)])): s.quad('trim',V,U)
            q0=z0+(z1-z0)*i/n; s.solid([p(a,.8,q0),p(a,ro,q0),p(b,ro,z),p(b,.8,z)],[(0,1,2,3)])
    def torchat(s,x,y,z,a): c,n=math.cos(a),math.sin(a); s.box('iron',x+c*.12,y+n*.12,z-.3,.24,.06,.06,a,solid=False); s.tube('iron',x+c*.26,y+n*.26,z-.4,.05,.1,.42,8,1); s.torch.append((x+c*.26,y+n*.26,z+.12))
def castle():
    s=Fort(); W=17.; WZ=6.5; T=1.3; r=random.Random(9)
    # ---- outer walls with a walk on top ----
    def wall(x0,y0,x1,y1,out,gap=None):
        L=math.hypot(x1-x0,y1-y0); a=math.atan2(y1-y0,x1-x0); mx,my=(x0+x1)/2,(y0+y1)/2; s.box('stone',mx,my,-1.6,L,2*T,WZ+1.6,a,skip=('b','e','w')); s.box('trim',mx+out[0]*.12,my+out[1]*.12,WZ-.75,L,2*T+.24,.32,a,solid=False,skip=('e','w')); ox,oy=out[0]*(T-.22),out[1]*(T-.22); ux,uy=(x1-x0)/L,(y1-y0)/L; c0=2.62 if abs(x0)>9 and abs(y0)>9 else 2.2; c1=2.62 if abs(x1)>9 and abs(y1)>9 else 2.2; L2=L-c0-c1; X0,Y0=x0+ux*c0,y0+uy*c0; nx,ny=X0+ux*L2/2,Y0+uy*L2/2
        s.box('stone',nx+ox,ny+oy,WZ,L2,.44,.55,a,solid=False,skip=('b',)); s.box('stone',nx+ox,ny+oy,WZ,L2,.5,1.7,a,vis=False)
        k=int(L2/1.25)
        for i in range(k): q=(i+.5)/k*L2; s.box('stone',X0+ux*q+ox,Y0+uy*q+oy,WZ+.55,.7,.44,.75,a,solid=False,skip=('b',))
        for i in range(int(L/5.5)): q=(i+.5)/int(L/5.5); s.box('trim',x0+(x1-x0)*q+out[0]*T,y0+(y1-y0)*q+out[1]*T,-1.6,1.,.7,WZ*.72+1.6,a,skip=('b',))
    wall(-W,-W,-4.,-W,(0,-1)); wall(4.,-W,W,-W,(0,-1)); wall(W,-W,W,W,(1,0)); wall(W,W,-W,W,(0,1)); wall(-W,W,-W,-W,(-1,0))
    # ---- corner towers: solid below, hollow at wall height so the walk goes through ----
    R=2.75
    for i,(x,y,d) in enumerate(((-W,-W,(0,math.pi/2)),(W,-W,(math.pi,math.pi/2)),(W,W,(math.pi,-math.pi/2)),(-W,W,(0,-math.pi/2)))):
        s.tube('stone',x,y,-2,R*1.08,R,WZ+2,cap=1,solid=True); s.disc('trim',x,y,WZ+.012,R-.5,24); s.tube('trim',x,y,2.4,R*1.07,R*1.06,.3,cap=1); s.ring('stone',x,y,WZ,R-.5,R,4.6,d,dw=.95)
        for a in(.9,2.4,4.0,5.5):
            for z in(1.2,): s.window(x+math.cos(a)*R*1.05,y+math.sin(a)*R*1.05,z,a,.5,1.4)
        zt=WZ+4.6
        if i==0: # look-out: winding stair to an open top
            a0=d[1]+.75; tn=4.35; s.tube('stone',x,y,WZ,.28,.28,4.6,12,0); s.tube('stone',x,y,WZ-.1,.8,.8,.01,12,0) if 0 else None; s.solid([(x+math.cos(i/10*P2)*.72,y+math.sin(i/10*P2)*.72,WZ+q) for q in(0,4.5) for i in range(10)],[(i,(i+1)%10,10+(i+1)%10,10+i) for i in range(10)]); s.spiral(x,y,WZ,zt+.12,.25,R-.5,a0,tn,24)
            k=28
            for j in range(k):
                t0,t1=j/k*P2,(j+1)/k*P2; mid=(t0+t1)/2; rel=(a0+tn-mid)%P2
                q=lambda t,rr,zz:(x+math.cos(t)*rr,y+math.sin(t)*rr,zz)
                ri=.0 if not(0<rel<2.35) else R-.52
                V=[q(t0,ri,zt+.12),q(t0,R*1.16,zt+.12),q(t1,R*1.16,zt+.12),q(t1,ri,zt+.12)]; s.quad('trim',V,[(p[0],p[1]) for p in V]); s.solid(V,[(0,1,2,3)])
                V=[q(t1,ri,zt),q(t1,R*1.16,zt),q(t0,R*1.16,zt),q(t0,ri,zt)]; s.quad('stone',V,[(p[0],p[1]) for p in V])
            s.tube('trim',x,y,zt-.35,R,R*1.16,.35,cap=0); s.tube('stone',x,y,zt,R*1.16,R*1.16,.7,cap=0); s.ring('stone',x,y,zt+.12,R*1.16-.42,R*1.16,.58,(),k=28,solid=False); s.merlons(x,y,zt+.7,R*1.16-.21,14); s.ring('stone',x,y,zt+.12,R*1.16-.46,R*1.16,1.7,(),k=20,vis=False)
        else: s.tube('stone',x,y,zt,R-.5,R-.5,.01,cap=0); s.disc('dark',x,y,zt-.02,R-.45,24,up=False); s.crown(x,y,zt,R,h=1.3,roof=2.1,flag=True)
    # ---- gatehouse ----
    g=2.1
    for x in(-4.2,4.2):
        s.tube('stone',x,-W-.35,-2,g*1.08,g,WZ+2,cap=1,solid=True); s.disc('trim',x,-W-.35,WZ+.012,g-.42,20); s.ring('stone',x,-W-.35,WZ,g-.42,g,4.4,(0,math.pi),dw=1.05); s.disc('dark',x,-W-.35,WZ+4.38,g-.4,20,up=False); s.crown(x,-W-.35,WZ+4.4,g,h=1.2,roof=2.3,flag=x>0); s.banner(x,-W-.35-g*1.03,5.6,1.0)
        for a in(-2.2,-.95): s.window(x+math.cos(a)*g*1.05,-W-.35+math.sin(a)*g*1.05,1.4,a,.45,1.3)
        s.torchat(x*.52,-W-2.1 if 0 else -W-1.5,2.6,-math.pi/2)
    s.box('stone',0,-W,4.6,5.4,2*T,WZ-4.6,skip=()); s.box('stone',0,-W-T+.22,WZ,4.6,.44,.55,solid=False); s.box('stone',0,-W-T+.22,WZ,4.6,.5,1.7,vis=False); s.box('trim',0,-W-T-.06,4.35,5.0,.3,.3,solid=False)
    for i in range(4): s.box('stone',-1.9+i*1.27,-W-T+.22,WZ+.55,.7,.44,.75,solid=False)
    for sx in(-1,1): # rounded corners of the arch, and the open doors
        for i in range(6): t=i/6*math.pi/2; s.box('trim',sx*2.1*math.cos(t),-W,3.3+1.35*math.sin(t),.42,2*T-.2,.42,0,solid=False)
        s.box('wood',sx*2.0,-W+T+1.0,0,.14,2.0,4.0,0); 
        for z in(.7,2.0,3.3): s.box('iron',sx*1.92,-W+T+1.0,z,.06,2.0,.12,0,solid=False)
    for i in range(-3,4): s.box('iron',i*.55,-W-.6,3.7,.09,.09,1.2,solid=False)
    s.box('iron',0,-W-.6,4.1,4.2,.08,.09,solid=False)
    # M sign over the gate
    M=[(-.42,-.4),(-.42,.1),(-.36,.32),(-.24,.4),(-.1,.32),(0,.2),(.1,.32),(.24,.4),(.36,.32),(.42,.1),(.42,-.4),(.16,-.4),(.16,-.06),(0,-.2),(-.16,-.06),(-.16,-.4)]
    def sign(x,y,z,k,dep=.16):
        n=len(M); V=[(x+u*k,y,z+v*k) for u,v in M]+[(x+u*k,y+dep,z+v*k) for u,v in M]; s.add('sign',V,[(0,1,2,14),(2,3,4,14),(4,5,13,14),(5,6,12,13),(6,7,8,12),(8,9,12),(9,10,11,12),(0,14,15)]+[(j,i,n+i,n+j) for i,j in[(i,(i+1)%n) for i in range(n)]],[(0,0)]*(2*n))
    sign(0,-W-T-.2,5.75,1.5)
    # ---- stairs up to the wall, along the west side ----
    sx=-W+T+1.05; s.stairs(sx,-11.6,0,-.4,WZ,2.1); s.box('trim',sx,.9,-1,2.1,2.6,WZ+1,skip=('b',))
    # ---- keep ----
    KX,KY,KW,KD,KH=0,4.5,17,13,14.; fy=KY-KD/2
    s.box('stone',KX,KY,-1,KW,KD,KH+1,skip=('b','s')); 
    # front wall with a real door recess
    dw,dh=3.0,4.2
    for x0,x1,z0,z1 in((-KW/2,-dw/2,-1,KH),(dw/2,KW/2,-1,KH),(-dw/2,dw/2,dh,KH)): s.quad('stone',[(x0,fy,z0),(x1,fy,z0),(x1,fy,z1),(x0,fy,z1)],[(x0,z0),(x1,z0),(x1,z1),(x0,z1)])
    for sg in(-1,1): s.box('trim',sg*(dw/2+.22),fy-.12,0,.44,.5,dh+.2,solid=False); s.quad('trim',[(sg*dw/2,fy,0),(sg*dw/2,fy+.8,0),(sg*dw/2,fy+.8,dh),(sg*dw/2,fy,dh)][::-sg],[(0,0),(.8,0),(.8,dh),(0,dh)][::-sg]); s.box('wood',sg*dw/4,fy+.75,0,dw/2-.03,.12,dh,solid=False); s.box('gold',sg*.18,fy+.66,1.5,.07,.08,.5,solid=False); [s.box('iron',sg*dw/4,fy+.67,z,dw/2-.05,.05,.14,solid=False) for z in(.6,2.0,3.4)]; s.torchat(sg*2.6,fy,2.5,-math.pi/2)
    s.quad('trim',[(-dw/2,fy,dh),(dw/2,fy,dh),(dw/2,fy+.8,dh),(-dw/2,fy+.8,dh)][::-1],[(0,0),(3,0),(3,.8),(0,.8)][::-1]); s.box('trim',0,fy-.12,dh+.1,dw+.9,.5,.45,solid=False); sign(0,fy-.3,dh+1.5,1.5); s.solid([(-dw/2,fy+.1,0),(dw/2,fy+.1,0),(dw/2,fy+.1,dh),(-dw/2,fy+.1,dh)],[(0,1,2,3)])
    s.box('trim',KX,KY,KH,KW+.8,KD+.8,.55,solid=False)
    for i in range(12):
        for y in(fy-.2,fy+KD+.2): s.box('stone',-8+i*1.455,y,KH+.55,.8,.44,.85,solid=False)
    for i in range(8):
        for x in(-8.7,8.7): s.box('stone',x,fy+.9+i*1.6,KH+.55,.44,.8,.85,solid=False)
    V=[(-7.6,fy+.8,KH+.5),(7.6,fy+.8,KH+.5),(7.6,fy+KD-.8,KH+.5),(-7.6,fy+KD-.8,KH+.5),(-3.4,KY,KH+6),(3.4,KY,KH+6)]; s.add('roof',[V[i] for i in(0,1,5,4,1,2,5,2,3,4,5,3,0,4)],[(0,1,2,3),(4,5,6),(7,8,9,10),(11,12,13)],[(0,0),(7,0),(5,3.6),(2,3.6),(0,0),(5.3,0),(2.6,3.4),(0,0),(7,0),(5,3.6),(2,3.6),(0,0),(5.3,0),(2.6,3.4)])
    for x in(-5.4,-3.1,3.1,5.4):
        for z in(3.0,8.6): s.window(x,fy,z,-math.pi/2,1.0,2.9)
    s.window(0,fy,8.0,-math.pi/2,1.9,4.2)
    for y in(1,4.5,8):
        for z in(4,9): s.window(KX+8.5,y,z,0,.9,2.6); s.window(KX-8.5,y,z,math.pi,.9,2.6)
    for x in(-5,0,5): s.window(x,fy+KD,5,math.pi/2,.9,2.6)
    for x,y,h,R,f in((-8.5,fy,20,2.4,1),(8.5,fy,23,2.5,1),(8.5,fy+KD,20,2.4,0),(-8.5,fy+KD,27,2.7,1)): s.tower(x,y,-1,R,h,2.6,4,f)
    s.tower(0,KY+1,KH,3.9,17,2.7,3,True,solid=False); s.tower(3.7,KY-1.4,KH+8,1.35,11,3,1,True,solid=False); s.tower(-3.5,KY+2.5,KH+6,1.45,9,3,1,solid=False)
    s.banner(-8.5,fy-2.55,13,1.5); s.banner(8.5,fy-2.65,15,1.5); s.banner(0,KY+1-4.1,KH+13,1.7); s.banner(-4.25,fy-.02,8.0,.95); s.banner(4.25,fy-.02,8.0,.95)
    # ---- courtyard ----
    s.tube('trim',9.5,-10,-.3,1.25,1.2,1.1,20,0,solid=True); s.tube('dark',9.5,-10,.78,.92,.92,.01,20,1); s.ring('trim',9.5,-10,.55,.92,1.32,.28,(),k=20,solid=False)
    for x in(-1.1,1.1): s.box('wood',9.5+x,-10,.5,.16,.16,2.2,solid=False)
    s.add('roof',[(8.0,-11.1,2.6),(11,-11.1,2.6),(11,-10,3.5),(8,-10,3.5),(11,-8.9,2.6),(8,-8.9,2.6)],[(0,1,2,3),(4,5,3,2)],[(0,0),(1.4,0),(1.4,.7),(0,.7),(1.4,0),(0,0)]); s.tube('wood',9.5,-10,2.0,.03,.03,.5,6,0); s.tube('wood',9.5,-10,1.6,.2,.24,.38,12,1)
    def barrel(x,y,z=0,k=1.): s.tube('wood',x,y,z,.33*k,.42*k,.45*k,16,0); s.tube('wood',x,y,z+.45*k,.42*k,.33*k,.45*k,16,1); [s.tube('iron',x,y,z+q*k,.40*k,.405*k,.07,16,0) for q in(.2,.62)]; s.box('wood',x,y,z,.62*k,.62*k,.9*k,vis=False)
    def crate(x,y,z,k,a): s.box('wood',x,y,z,k,k,k,a); [s.box('trim' if 0 else 'iron',x,y,z+q*k,k*1.03,k*1.03,.05,a,solid=False) for q in(.04,.9)]
    for x,y,k in((13.6,-13.6,1),(12.6,-14.1,1),(14.0,-12.5,1.),(13.2,-6.8,1)): barrel(x,y,0,k)
    crate(14,-4.6,0,1.1,.2); crate(14.1,-3.2,0,1.,-.1); crate(14,-4.0,1.1,.8,.5); crate(-11.4,-14.2,0,1.,.3)
    # market stall
    for x in(-10.5,-7.5):
        for y in(-13.5,-11.7): s.box('wood',x,y,0,.12,.12,2.5 if y<-12 else 2.1)
    s.box('wood',-9,-12.0,.85,3.3,.9,.1); s.box('wood',-9,-11.7,0,3.1,.1,.9); s.quad('cloth',[(-10.8,-11.0,2.0),(-7.2,-11.0,2.0),(-7.2,-13.7,2.75),(-10.8,-13.7,2.75)],[(0,0),(3,0),(3,1),(0,1)]); s.quad('cloth',[(-10.8,-13.7,2.74),(-7.2,-13.7,2.74),(-7.2,-11.0,1.99),(-10.8,-11.0,1.99)],[(0,1),(3,1),(3,0),(0,0)])
    # practice targets and hedges by the keep
    for x in(-6.2,6.2): s.box('hedge',x,fy-1.1,0,3.4,.8,.85)
    # paving inside
    return s,sign
