# cherry blossom twigs and autumn maple leaves
import numpy as np, colorsys
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import distance_transform_edt as edt
O='/home/claude/mefo-island-/web/kit/t/ph/'; R=np.random.default_rng(4); N=1024
def out(im,name):
    a=np.asarray(im).copy(); al=a[...,3]; ii=edt(al<150,return_distances=False,return_indices=True); a[...,:3]=a[...,:3][tuple(ii)]; Image.fromarray(a).resize((512,512),Image.LANCZOS).save(O+name+'.webp',quality=88,exact=True)
S=Image.new('RGBA',(N,N),(225,170,180,0)); d=ImageDraw.Draw(S)
def br(x,y,a,l,w,dep):
    pts=[(x,y)]
    for i in range(6): a+=R.normal(0,.12); x+=np.cos(a)*l/6; y-=np.sin(a)*l/6; pts.append((x,y))
    d.line(pts,fill=(74,52,48,255),width=max(2,int(w)),joint='curve'); T.extend(pts[1:])
    if dep:
        for k in(2,3,4,5): br(*pts[k],a+R.choice([-1,1])*R.uniform(.5,1.1),l*.55,w*.55,dep-1)
T=[]; br(N/2,N-4,1.57,820,15,2)
def flower(x,y,r,rot,sq,tone):
    F=Image.new('RGBA',(int(r*2.6),)*2,(240,190,200,0)); f=ImageDraw.Draw(F); c=r*1.3
    for i in range(5):
        a=rot+i*1.2566; px,py=c+np.cos(a)*r*.52,c+np.sin(a)*r*.52; P=[(px+np.cos(a)*r*.50*np.cos(t)-np.sin(a)*r*.40*np.sin(t),py+np.sin(a)*r*.50*np.cos(t)+np.cos(a)*r*.40*np.sin(t)) for t in np.linspace(0,6.28,16)]; q=tone*R.uniform(.94,1.03); f.polygon(P,fill=(int(min(255,252*q)),int(min(255,214*q)),int(min(255,224*q)),255)); f.line([(c,c),(px+np.cos(a)*r*.25,py+np.sin(a)*r*.25)],fill=(236,150,176,255),width=max(1,int(r*.10)))
    f.ellipse([c-r*.17,c-r*.17,c+r*.17,c+r*.17],fill=(196,84,118,255)); [f.ellipse([c+np.cos(k)*r*.27-1.5,c+np.sin(k)*r*.27-1.5,c+np.cos(k)*r*.27+1.5,c+np.sin(k)*r*.27+1.5],fill=(250,214,120,255)) for k in np.arange(0,6.28,.8)]
    F=F.resize((F.size[0],max(4,int(F.size[1]*sq)))); S.alpha_composite(F,(int(np.clip(x-F.size[0]/2,0,N-F.size[0]-1)),int(np.clip(y-F.size[1]/2,0,N-F.size[1]-1))))
P=[t for t in T if t[1]<N*.86]; J=[(P[R.integers(len(P))],R.random()) for _ in range(250)]
for (p,k) in sorted(J,key=lambda q:q[1]): flower(p[0]+R.normal(0,30),p[1]+R.normal(0,30),R.uniform(24,38),R.random()*6,R.uniform(.55,1),.74+.30*k)
out(S,'leaf_blossom')
m=np.asarray(Image.open(O+'leaf_oak.webp').convert('RGBA')).astype(float)/255; L=m[...,:3].max(-1); L=L/np.percentile(L[m[...,3]>.5],96); g=np.clip(L,0,1.1)[...,None]; y=np.linspace(0,1,512)[:,None,None]; c=np.array([.74,.25,.06])*(1-y*.5)+np.array([.84,.47,.10])*y*.5; o=np.dstack([np.clip(c*g**1.15,0,1),m[...,3]]); Image.fromarray((o*255).astype('uint8')).save(O+'leaf_maple.webp',quality=88,exact=True)
