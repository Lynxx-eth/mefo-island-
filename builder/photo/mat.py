# turns photo scans into the two pictures each ground or wall material needs:
#   name.webp   colour, evened out so it does not show a repeating pattern
#   name_n.webp slope (red, green) and height (blue)
import numpy as np, sys, os
from PIL import Image
from scipy.ndimage import gaussian_filter as gf, zoom
Image.MAX_IMAGE_PIXELS=None
G='/home/claude/gh/get/'; EP='/home/claude/mefo/photo/ep/package/asset/'; EZ='/home/claude/mefo/photo/ez/package/src/'; OUT='/home/claude/mefo-island-/web/kit/t/ph/'; S=1024
def im(p,ch=3,n=S):
    m=Image.open(p); 
    if m.mode in('I;16','I'): a=np.asarray(m).astype(np.float32); a=a/a.max()*255; m=Image.fromarray(a.astype(np.uint8))
    m=m.convert('RGB' if ch==3 else 'L'); m=m.resize((n,n),Image.LANCZOS); return np.asarray(m).astype(np.float32)/255
lin=lambda a:np.where(a<.04045,a/12.92,((a+.055)/1.055)**2.4); srgb=lambda a:np.where(a<.0031308,a*12.92,1.055*np.clip(a,0,None)**(1/2.4)-.055)
def even(a,s=90,k=.8): # take away the big light and dark patches
    l=gf(a,(s,s,0),mode='wrap'); return a*(1-k+k*a.mean((0,1))/np.maximum(l,1e-3))
def integ(nx,ny): # height from slopes
    n=nx.shape[0]; f=np.fft.fftfreq(n)*2*np.pi; X,Y=np.meshgrid(f,f); P=np.fft.fft2(-nx),np.fft.fft2(ny); d=X*X+Y*Y; d[0,0]=1; h=np.real(np.fft.ifft2((-1j*X*P[0]-1j*Y*P[1])/d)); return h
def curl(nx,ny): # how far slopes are from a real surface: the wrong green direction gives a bigger number
    return np.abs((np.roll(nx,-1,0)-np.roll(nx,1,0))+(np.roll(ny,-1,1)-np.roll(ny,1,1))).mean()
def norm(a):
    v=a*2-1; z=np.maximum(v[...,2],.15); nx,ny=v[...,0]/z,v[...,1]/z; a_,b_=curl(nx,ny),curl(nx,-ny)
    # image rows go down: for green-up maps height falls as ny rises upward -> d/drow = +ny
    flip = a_>b_*1.0
    return nx,(-ny if flip else ny),flip,(a_,b_)
def pct(h): a,b=np.percentile(h,[.7,99.3]); return np.clip((h-a)/(b-a),0,1)
def save(name,alb,nx,ny,h,q=82):
    Image.fromarray((np.clip(srgb(alb),0,1)*255+.5).astype(np.uint8)).save(OUT+name+'.webp',quality=q,method=6)
    l=np.sqrt(nx*nx+ny*ny+1); n=np.stack([nx/l*.5+.5,ny/l*.5+.5,h],-1); Image.fromarray((np.clip(n,0,1)*255+.5).astype(np.uint8)).save(OUT+name+'_n.webp',quality=88,method=6)
    print(name,os.path.getsize(OUT+name+'.webp')//1024,os.path.getsize(OUT+name+'_n.webp')//1024,'mean',(alb.mean((0,1))).round(3),flush=True)
def make(name,col,nor,hgt=None,k=.8,gain=1,want=None,q=82):
    a=even(lin(im(col)),k=k); nx,ny,fl,c=norm(im(nor)); nx*=gain; ny*=gain
    hi=pct(integ(nx,ny)); h=pct(im(hgt,1)) if hgt else hi
    if hgt: print('  height agrees',np.corrcoef(hi.ravel()[::7],h.ravel()[::7])[0,1].round(2),end=' ')
    print('  green flipped' if fl else '  green up',np.round(c,3),end=' ')
    if want is not None: a=a*(np.array(want)/a.mean((0,1)))
    save(name,a,nx,ny,h,q); return a,nx,ny,h
if __name__=='__main__':
    z=G+'zyl/addons/zylann.hterrain_demo/textures/ground/src/'; t=G+'t3d/project/demo/assets/textures/'
    make('grass',t+'ground037_alb_ht.png',t+'ground037_nrm_rgh.png')
    make('meadow',z+'grass/grass_albedo.png',z+'grass/grass_normal.png',z+'grass/grass_depth.png',gain=1.5)
    make('leaves',z+'leaves/leaves_albedo.png',z+'leaves/leaves_normal.png',z+'leaves/leaves_depth.png',k=.6)
    make('sand',z+'sand/sand_albedo.png',z+'sand/sand_normal.png',z+'sand/sand_depth.png',want=[.52,.42,.29])
    make('cobble',z+'rocks07/Rocks07_col.png',z+'rocks07/Rocks07_nrm.jpg',z+'rocks07/Rocks07_disp.jpg',k=.6)
    make('cliff',t+'rock023_alb_ht.png',t+'rock023_nrm_rgh.png',k=.6)
    make('dirt',EZ+'app/public/dirt_color.jpg',EZ+'app/public/dirt_normal.jpg')
    for n,d,f in [('forest','forrest_ground_03_2k_jpg','forrest_ground_03'),('moss','mossy_rock_2k_jpg','mossy_rock'),('rock','rock_05_2k_jpg','rock_05'),('cracks','sandstone_cracks_2k_jpg','sandstone_cracks'),('tundra','aerial_grass_rock_2k_jpg','aerial_grass_rock'),('planks','brown_planks_04_2k_jpg','brown_planks_04')]:
        p=EP+d+'/'+f; make(n,p+'_diff_2k.jpg',p+'_nor_2k.jpg',k=.5 if n in('moss','planks') else .8)
    for n,d,f in [('snow','Snow003_2K-JPG','Snow003_2K'),('floor','WoodFloor041_2K-JPG','WoodFloor041_2K')]:
        p=EP+d+'/'+f; make(n,p+'_Color.jpg',p+'_Normal.jpg',k=.3)
