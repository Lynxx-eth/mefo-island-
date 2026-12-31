# leaves with their colour carried past the edge so far-off trees do not get dark rims; bark
from mat import *
from scipy.ndimage import distance_transform_edt as edt
L=EZ+'lib/assets/'; Z=OUT
def leaf(n,src,size=512,bright=1,sat=1):
    m=Image.open(src).convert('RGBA'); a=np.asarray(m).astype(np.float32)/255; al=a[...,3]; ys,xs=np.where(al>.3); # crop to what is there, stem at the bottom middle
    x0,x1,y0=xs.min(),xs.max(),ys.min(); h=a.shape[0]-y0; cx=a.shape[1]/2; w=max(cx-x0,x1-cx); 
    ii=edt(al<.6,return_distances=False,return_indices=True); rgb=lin(a[...,:3][tuple(ii)]); g=rgb.mean(-1,keepdims=True); rgb=np.clip((g+(rgb-g)*sat)*bright,0,1)
    o=np.dstack([srgb(rgb),al]); im=Image.fromarray((np.clip(o,0,1)*255+.5).astype(np.uint8)).resize((size,size),Image.LANCZOS); im.save(Z+n+'.webp',quality=88,method=6,exact=True); print(n,rgb[al>.6].mean(0).round(3),os.path.getsize(Z+n+'.webp')//1024,'used w',w/a.shape[1]*2,'h',h/a.shape[0])
leaf('leaf_oak',L+'leaves/oak_color.png',sat=.88); leaf('leaf_ash',L+'leaves/ash_color.png',sat=.85); leaf('leaf_pine',L+'leaves/pine_color.png',sat=.8); leaf('leaf_aspen',L+'leaves/aspen_color.png',sat=.9)
H,W=512,64; y,x=np.mgrid[0:H,0:W]; v=1-y/H; u=(x+.5)/W*2-1; w=np.clip(np.minimum(v*9+.35,1)*(1-v)**.55,0,1); al=np.clip((w-abs(u))*14,0,1); rib=np.exp(-(u*9)**2)*.5; vein=.12*np.sin(u*40); g=np.array([.10,.20,.035])*(1+.9*v[...,None]*np.array([1.2,.6,.4]))*(1+rib[...,None]+vein[...,None])*(1-.25*(u[...,None]<0)); o=np.dstack([srgb(g),al]); Image.fromarray((np.clip(o,0,1)*255).astype(np.uint8)).save(Z+'leaf_palm.webp',quality=88,exact=True)
for n in ['oak','pine','birch']: make('bark_'+n,L+f'bark/{n}_color_1k.jpg',L+f'bark/{n}_normal_1k.jpg',k=.5)
make('bark_palm',L+'bark/willow_color_1k.jpg',L+'bark/willow_normal_1k.jpg',k=.6)
