# photographed skies: the part above the horizon, evened so far-off hills and houses are gone, packed small.
# stored value v = (x/(x+1))^(1/2.2) with x = light*gain, so bright clouds keep their glow
import numpy as np, sys
from PIL import Image
from hdr import hdr,show
from scipy.ndimage import map_coordinates as mc, gaussian_filter as gf
OUT='/home/claude/mefo-island-/web/kit/t/sky/'; import os; os.makedirs(OUT,exist_ok=True)
EP='ep/package/asset/hdris/'; G='/home/claude/gh/get/'
SUNAZ=np.arctan2(.69,-.52) # three.js: x=-.52, z=.69
def make(name,path,e0,W,Hh,want=.42,sat=1,sun=None,cap=14,flip=False,q=95,fix=()):
    h=hdr(path); H,Wd=h.shape[:2]; 
    if flip: h=h[:,::-1]
    lum=h.mean(-1); up=lum[:H//2]; s=gf(up,(3,3),mode=('nearest','wrap')); k=np.unravel_index(s.argmax(),s.shape); az=k[1]/Wd if sun is None else sun
    # texture u -> direction: u = atan2(z,x)/2pi+.5 ; turn the sky so its sun stands over ours
    us=SUNAZ/(2*np.pi)+.5; u=np.arange(W)/W+.5/W; v=(np.arange(Hh)+.5)/Hh # v=0 top of picture = straight up
    el=(1-v)*90; es=e0+(90-e0)*(el/90)**1.0; U,E=np.meshgrid(((u-us+az)%1)*Wd-.5,es); Y=(90-E)/180*H-.5
    o=np.stack([mc(h[...,c],[Y,U],order=1,mode='grid-wrap') for c in range(3)],-1); g=want/np.median(o.mean(-1)); o=np.minimum(o*g,cap)
    for a,b,t in fix: # paint out a mast or a house: carry the sky across from both sides
        i,j,y=int(a*W),int(b*W),int((1-t/90)*Hh); f=np.linspace(0,1,j-i)[None,:,None]; L=gf(o[y:,i-10:i],(2,3,0),mode='nearest').mean(1,keepdims=True); Rr=gf(o[y:,j:j+10],(2,3,0),mode='nearest').mean(1,keepdims=True); o[y:,i:j]=L*(1-f)+Rr*f
    m=o.mean(-1,keepdims=True); o=np.clip(m+(o-m)*sat,0,None)
    hor=o[int(Hh*.90):].mean((0,1)); zen=o[:int(Hh*.3)].mean((0,1)); a=az2=None
    Image.fromarray(((o/(o+1))**(1/2.2)*255+.5).astype(np.uint8)).save(OUT+name+'.webp',quality=q,method=6)
    # what lies along the horizon in 16 directions, for the haze
    print(name,os.path.getsize(OUT+name+'.webp')//1024,'KB sun el',round(90-180*k[0]/H,1),'az',round(az,3),'hor',hor.round(3),'zen',zen.round(3),flush=True); return o
if __name__=='__main__':
    L=[make('day',G+'zyl/addons/zylann.hterrain_demo/textures/table_mountain_2_4k.hdr',3.5,4096,1024,.5),
    make('clear',G+'bab/ibl/harties_cliff_view/harties_cliff_view_4k.hdr',17,2048,512,.5,sat=1.15,fix=[(.09,.135,20)]),
    make('winter',EP+'winter_lake_01_2k.hdr',7.5,2048,512,.62),
    make('fire',EP+'the_sky_is_on_fire_2k.hdr',13,2048,512,.42,fix=[(.395,.435,24),(.205,.29,4),(.375,.43,4)]),
    make('morning',G+'bab/environments/umhlanga_sunrise_1k.hdr',10,2048,512,.5,sat=1.1),
    make('dusk',G+'bab/ibl/evening_road_01_puresky_1k.hdr',0.5,2048,512,.46),
    make('grey',G+'three/examples/textures/equirectangular/blouberg_sunrise_2_1k.hdr',18,2048,512,.36,sat=.8)]
    S=Image.new('RGB',(2*930,4*240))
    for i,o in enumerate(L): S.paste(Image.fromarray(((np.clip(o*1.1/(1+o*.45),0,1))**(1/2.2)*255).astype(np.uint8)).resize((926,236)),(i%2*930,i//2*240))
    S.save('sky.jpg',quality=88)
