"""shapes shared by the newer maps: rope bridges, bodies shaped along a line, hollow blocks, coins"""
import math, random
from mathutils import Vector, noise as mn
def ropebridge(z,a,b,w=2.4,sag=1.25,mat='wood',r=random.Random(5)):
    F=z.F; dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy); an=math.atan2(dy,dx); px,py=-dy/L,dx/L; zz=lambda t:a[2]+(b[2]-a[2])*t-sag*4*t*(1-t); at=lambda t,o,k=0:(a[0]+dx*t+px*o,a[1]+dy*t+py*o,zz(t)+k); n=round(L/.46)
    def rope(P,q=.035):
        for p0,p1 in zip(P,P[1:]):
            for u,v in(((0,-q),(q,0)),((q,0),(0,q)),((0,q),(-q,0)),((-q,0),(0,-q))): F.quad(mat,[(p0[0]+px*u[0],p0[1]+py*u[0],p0[2]+u[1]),(p1[0]+px*u[0],p1[1]+py*u[0],p1[2]+u[1]),(p1[0]+px*v[0],p1[1]+py*v[0],p1[2]+v[1]),(p0[0]+px*v[0],p0[1]+py*v[0],p0[2]+v[1])],[(0,0),(1,0),(1,.05),(0,.05)],True)
    for i in range(n): x,y,k=at((i+.5)/n,r.uniform(-.06,.06)); F.box(mat,x,y,k-.09+r.uniform(-.015,.015),.37,w+r.uniform(-.12,.16),.09,an+r.uniform(-.035,.035),solid=False)
    m=max(12,round(L/1.2)); T=[i/m for i in range(m+1)]
    for t0,t1 in zip(T,T[1:]):
        F.solid([at(t0,-w/2),at(t1,-w/2),at(t1,w/2),at(t0,w/2)],[(0,1,2,3)])
        for o in(-1,1): F.solid([at(t0,o*w/2,-.2),at(t1,o*w/2,-.2),at(t1,o*w/2,1.15),at(t0,o*w/2,1.15)],[(0,1,2,3)])
    G=max(4,round(L/3.6)); drp=lambda t:1.05-.20*math.sin(math.pi*((t*G)%1)); N=G*8
    for o in(-1,1):
        for hh in(0,.42): rope([at(i/N,o*(w/2-.03),drp(i/N)-hh) for i in range(N+1)],.036 if hh==0 else .024)
        for i in range(G+1): x,y,k=at(i/G,o*(w/2)); F.tube(mat,x,y,k-.45,.085,.07,1.62,8,1)
        for i in range(G*4+1): t=i/(G*4); x,y,k=at(t,o*(w/2-.03)); F.box(mat,x,y,k-.05,.03,.03,drp(t)+.05,an,solid=False)
        for t in(-.02,1.02): x,y,k=at(t,o*(w/2+.10)); F.tube(mat,x,y,k-1.6,.19,.15,3.4,10,1); F.tube('trim',x,y,k-1.7,.42,.30,1.75,9,1); F.box('x',x,y,k-1.6,.34,.34,3.4,an,vis=False)
    z.keepout+=[(a[0],a[1],3.5),(b[0],b[1],3.5)]
def loft(z,mat,path,size,K=16,solid=False,cap=True,up=(0,0,1),wob=0.,flat=None,uvk=1.,smooth=True,close=False):
    # a skin round a line. path(t)->(x,y,z), size(t)->(half width, half height) or a list of radii per direction
    P=[Vector(p) for p in path]; n=len(P); V=[];Fc=[];U=[]; L=0
    for i,p in enumerate(P):
        d=(P[min(n-1,i+1)]-P[max(0,i-1)]).normalized(); u=Vector(up); s=d.cross(u)
        if s.length<1e-3: s=Vector((1,0,0))
        s.normalize(); u=s.cross(d).normalized(); w,h=size[i][:2]; tw=size[i][2] if len(size[i])>2 else 0
        if i: L+=(p-P[i-1]).length
        for a in range(K):
            t=a/K*6.28318; c,q=math.cos(t),math.sin(t); k=1+wob*mn.noise(Vector((p.x*.6+c,p.y*.6+q,p.z*.6)))
            V.append(tuple(p+s*(c*w*k)+u*(q*h*k))); U.append((a/K*2*uvk,L*.3*uvk))
    for i in range(n-1):
        for a in range(K): Fc.append((i*K+a,i*K+(a+1)%K,(i+1)*K+(a+1)%K,(i+1)*K+a)[::-1])
    if cap: Fc.append(tuple(range(K))); Fc.append(tuple((n-1)*K+a for a in range(K))[::-1])
    z.F.add(mat,V,Fc,U,smooth)
    if solid: z.F.solid(V,Fc)
    return V
def hollow(F,m,x0,x1,y0,y1,z0,h,holes=(),**k):
    # a block with rooms cut out of it, holes are (x0,x1,y0,y1)
    X=sorted({x0,x1,*[q for o in holes for q in o[:2] if x0<q<x1]}); Y=sorted({y0,y1,*[q for o in holes for q in o[2:] if y0<q<y1]})
    for a,b in zip(X,X[1:]):
        run=None
        for c,d in zip(Y,Y[1:]):
            cx,cy=(a+b)/2,(c+d)/2; full=not any(o[0]<cx<o[1] and o[2]<cy<o[3] for o in holes)
            if full: run=(run[0],d) if run else (c,d)
            if (not full or d==Y[-1]) and run: F.box(m,(a+b)/2,(run[0]+run[1])/2,z0,b-a,run[1]-run[0],h,**k); run=None
def pile(z,x,y,k,g=None,r=random.Random(9),m='coins'):
    F=z.F; g=z.h(x,y) if g is None else g; z.lathe(m,x,y,[(1.5*k,g-.05),(1.2*k,g+.18*k),(.7*k,g+.5*k),(.25*k,g+.72*k),(.001,g+.76*k)],16,sm=False)
    for _ in range(int(40*k)): a,d=r.random()*6.28,(r.random()**.6)*2.1*k; F.tube('gold',x+math.cos(a)*d,y+math.sin(a)*d,g+.72*k*max(0,1-d/(1.45*k))**1.2,.13,.13,.05,10,1,solid=False)
