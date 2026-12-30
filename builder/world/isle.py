# a won castle: a rock out of the sea, the rival's castle on top, and a bridge to your island.  python3 src/isle.py 1|2|3
from zone import *; from fort import castle
I=int([a for a in sys.argv[1:] if not a.startswith('-')][0]); CX,CY,TOP,P0,TURN=[((-82,98),(-44.5,98,14.55)),((82,98),(44.5,98,14.45)),((92,-20),(55,-20,12.75))][I-1][0]+(15.0 if I<3 else 13.0,)+([((-82,98),(-44.5,98,14.55)),((82,98),(44.5,98,14.45)),((92,-20),(55,-20,12.75))][I-1][1],)+([1.5708,-1.5708,-1.5708][I-1],)
z=Zone(f'isle{I}',lambda X,Y:X*0-7.0,60,CX,CY,31,-8,30); z.land(1,cut=-99); F=z.F; S=.60; r=random.Random(I); QX,QY=0,0
g=castle()[0]; ca,sa=math.cos(TURN),math.sin(TURN); tr=lambda p:(CX+(p[0]*ca-p[1]*sa)*S,CY+(p[0]*sa+p[1]*ca)*S,TOP+.05+p[2]*S)
for k,(V,Fc,U,Sm) in g.G.items():
    if k in('sign','iron') and k=='sign': continue
    F.add(k,[tr(p) for p in V],Fc,[(u*S,v*S) for u,v in U] if k in('stone','trim','wood','roof') else U); F.G[k][3][-len(Sm):]=Sm
F.solid([tr(p) for p in g.S[0]],g.S[1]); F.torch+=[tr(p) for p in g.torch]
# the rock
N=44; rows=[(-9,1.05),(-5,.98),(0,.86),(4,.80),(8,.84),(TOP-2.4,.95),(TOP-.5,1.02),(TOP,.985)]; V=[];Fc=[]
R=lambda a:17.6+1.5*math.sin(a*3+I)+1.0*math.sin(a*7+2*I)
for q,k in rows:
    for i in range(N): a=i/N*6.28318; n=mn.fractal(Vector((math.cos(a)*2.2,math.sin(a)*2.2,q*.16+I*5)),1,2,5); rr=R(a)*k*(1+(.13*n if q<TOP-1 else .02*n)); V.append((CX+math.cos(a)*rr,CY+math.sin(a)*rr,q+(.5*n if -8<q<TOP-1 else 0)))
for j in range(len(rows)-1):
    for i in range(N): Fc.append((j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i))
F.add('rock',V,Fc,[(0,0)]*len(V)); F.solid(V,Fc)
b=(len(rows)-1)*N; T=[(p[0],p[1],TOP) for p in V[b:]]; rings=[T]+[[(CX+(p[0]-CX)*k,CY+(p[1]-CY)*k,TOP) for p in T] for k in(.75,.5,.25)]; VV=[p for q in rings for p in q]+[(CX,CY,TOP)]; f=[(j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i) for j in range(3) for i in range(N)]+[(3*N+i,3*N+(i+1)%N,4*N) for i in range(N)]
F.add('hedge',VV,f,[(p[0]*.5,p[1]*.5) for p in VV]); F.solid(VV,f)
# the bridge
sx=1 if CX>0 else -1; a_=math.pi if CX>0 else 0; ex=CX-sx*(R(a_)-1.4); z.bridge(P0,(ex,CY,TOP+.04),3.0,1.3,'trim','iron',1.0,.05,4.5)
z.place.update(at=[CX,CY],top=TOP,tax=[CX-sx*4.6,CY,TOP+.05],coins=[])
z.finish(lm=64,split=1.6,aod=8)
