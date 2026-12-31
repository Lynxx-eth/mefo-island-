# castle walls and roof slates, laid stone by stone from pieces of the rock scans
import numpy as np
from mat import *
from scipy.ndimage import map_coordinates as mc
R=np.random.default_rng(11)
def noise(n,o=5,s=4,seed=0):
    r=np.random.default_rng(seed); out=np.zeros((n,n)); a=1; f=s
    for _ in range(o):
        g=r.random((f,f)); x=np.arange(n)*f/n; X,Y=np.meshgrid(x,x); out+=a*mc(g,[Y,X],order=3,mode='grid-wrap'); a*=.5; f*=2
    return (out-out.min())/(out.max()-out.min())
t=G+'t3d/project/demo/assets/textures/'
def src(c,n,k=.85):
    a=even(lin(im(c)),k=k); nx,ny,_,_=norm(im(n)); h=integ(nx,ny); h-=gf(h,60,mode='wrap'); return a/a.mean((0,1)),pct(h)-.5
rocks=[src(t+'rock023_alb_ht.png',t+'rock023_nrm_rgh.png'),src(EP+'rock_05_2k_jpg/rock_05_diff_2k.jpg',EP+'rock_05_2k_jpg/rock_05_nor_2k.jpg'),src(EP+'mossy_rock_2k_jpg/mossy_rock_diff_2k.jpg',EP+'mossy_rock_2k_jpg/mossy_rock_nor_2k.jpg',.7)]
sandA,sandH=src(G+'zyl/addons/zylann.hterrain_demo/textures/ground/src/sand/sand_albedo.png',G+'zyl/addons/zylann.hterrain_demo/textures/ground/src/sand/sand_normal.png')
def lay(rows,wide,seed,gap=5,warp=9,rough=.5,mix=(.6,.4,0),base=(.40,.345,.27),mort=(.36,.31,.25),hue=.10,val=.30,bevel=13,chip=.5,depth=30,slate=False):
    R=np.random.default_rng(seed); N=S; Y,X=np.mgrid[0:N,0:N].astype(np.float32); wx=(noise(N,6,8,seed+1)-.5)*warp*2; wy=(noise(N,6,8,seed+2)-.5)*warp*2; Xw,Yw=X+wx,Y+wy
    hs=R.uniform(.78,1.22,rows); hs=np.round(np.cumsum(hs/hs.sum()*N)).astype(int); top=0; D=np.full((N,N),-99.,np.float32); alb=np.zeros((N,N,3),np.float32); H=np.zeros((N,N),np.float32); tone=np.zeros((N,N),np.float32)
    for r in range(rows):
        b=hs[r]; n=max(2,int(round(wide*R.uniform(.85,1.15)))); w=R.uniform(.6,1.4,n); w=w/w.sum()*N; x0=R.uniform(0,N); 
        for i in range(n):
            cx=x0+w[i]/2; x0+=w[i]; cy=(top+b)/2; dx=np.abs((Xw-cx+N/2)%N-N/2); dy=np.abs((Yw-cy+N/2)%N-N/2); hw,hh=w[i]/2-gap/2,(b-top)/2-gap/2; rad=R.uniform(4,16); qx,qy=dx-hw+rad,dy-hh+rad
            d=-(np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)-rad); m=d>D; m&=(dx<w[i]/2+20)&(dy<(b-top)/2+20)
            k=R.choice(3,p=mix); A,h=rocks[k]; ox,oy=R.integers(0,N,2); f=R.integers(0,4); s=R.uniform(.7,1.25); xs=((X-cx+N/2)%N-N/2)*s; ys=((Y-cy+N/2)%N-N/2)*s
            if f&1: xs=-xs
            if f&2: ys=-ys
            ii=((ys[m]+oy)%N).astype(int),((xs[m]+ox)%N).astype(int); g=1+R.normal(0,val)*.55; c=np.array(base)*g*(1+np.array([1,.1,-1])*R.normal(0,hue)*.6)
            pa=A[ii]; gy=pa.mean(-1,keepdims=True); alb[m]=(pa*.45+gy*.55)**.9*c; H[m]=h[ii]*rough+R.normal(0,.10)+R.normal(0,.10)*xs[m]/max(w[i],1)*2+(R.normal(0,.08)*ys[m]/(b-top)*2 if not slate else np.clip((Y[m]-top)/(b-top),0,1)*1.5-.7); D=np.where(m,d,D)
        top=b
    e=np.clip(D/bevel,0,1); e=e*e*(3-2*e); n1=noise(N,5,16,seed+3); e=np.clip(e-(n1>.70)*np.clip(1-D/(bevel*2.4),0,1)*chip,0,1)
    h=e*(.75+H*.5)+(1-e)*(.12+sandH*.12); mo=np.array(mort)*sandA.mean(-1,keepdims=True)*(.8+.4*n1[...,None]); mk=np.clip(e*2.2-.25,0,1)[...,None]; a=alb*mk+mo*(1-mk)
    cav=np.clip((h-gf(h,9,mode='wrap'))*3.2+1,.45,1.18)[...,None]; dirt=noise(N,6,5,seed+5)[...,None]; a=a*cav*(.78+.40*dirt); a=a*(1-(.7 if slate else .22)*np.clip(1-D/(4 if slate else 7),0,1)[...,None]*(1-mk*.3))
    gx=(np.roll(h,1,1)-np.roll(h,-1,1))*.5*depth; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*.5*depth; return a,gx,gy,pct(h)
if __name__=='__main__':
    save('ashlar',*lay(9,5,21,gap=1.5,warp=8,bevel=10,mort=(.44,.39,.32)))
    save('rubble',*lay(12,8,33,gap=2,warp=17,rough=.8,mix=(.45,.25,.30),base=(.23,.215,.19),mort=(.16,.145,.12),bevel=15,depth=34,val=.42))
    save('smooth',*lay(6,3,45,gap=2.5,warp=3,rough=.16,mix=(.8,.2,0),base=(.55,.50,.42),mort=(.40,.36,.30),bevel=6,chip=.35,depth=16,val=.14,hue=.05))
    save('temple',*lay(7,4,57,gap=2.5,warp=16,rough=.7,mix=(.25,.15,.60),base=(.27,.26,.20),mort=(.13,.135,.08),bevel=14,depth=34,val=.34))
    # slates: rows that overlap, each one's lower edge standing proud of the row below
    a,gx,gy,h=lay(15,11,69,gap=0,warp=4,rough=.25,mix=(.85,.15,0),base=(.20,.20,.215),mort=(.03,.03,.035),bevel=3,chip=.5,depth=11,val=.34,hue=.06,slate=True); save('slate',a,gx,gy,h)
