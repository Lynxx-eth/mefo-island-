"""tileable textures, made here"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
O='/home/claude/mefo/game/tex/'
def fn(n,b,seed,aniso=(1,1)):
    r=np.random.RandomState(seed); f=np.fft.fft2(r.randn(n,n)); y,x=np.meshgrid(np.fft.fftfreq(n)*n*aniso[1],np.fft.fftfreq(n)*n*aniso[0],indexing='ij'); k=np.hypot(x,y); k[0,0]=1; f*=k**(-b/2)*(k>1.5); a=np.real(np.fft.ifft2(f)); a-=a.mean(); return a/a.std()
ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def mix(a,b,t): return np.asarray(a)+(np.asarray(b)-np.asarray(a))*t[...,None]
hx=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],float)
def sv(n,a,q=88): Image.fromarray(np.clip(a,0,255).astype('u1')).save(O+n,quality=q)
def nrm(h,s): dx=(np.roll(h,-1,1)-np.roll(h,1,1))*s; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*s; l=np.sqrt(dx*dx+dy*dy+1); return np.stack([-dx/l,dy/l,1/l],-1)*127.5+127.5
n=1024
# ground: grass seen from above
a=fn(n,1.1,1); b=fn(n,2.4,2); c=mix(hx('#355a1c'),hx('#7c9c38'),ss(a*.55+b*.75,-1.7,1.9)); c=mix(c,hx('#a59a55'),ss(fn(n,1.6,3),1.1,2.6)*.5); sv('grass.jpg',c*(.86+.10*a[...,None]))
# rock: layered, cracked
a=fn(n,2.2,4,(1,2.6)); b=fn(n,1.5,5); cr=np.abs(fn(n,2.6,6)); cr2=np.abs(fn(n,2.3,7,(2.2,1))); h=a*.9+b*.35-1.2*np.exp(-cr*9)-1.*np.exp(-cr2*11); c=mix(hx('#5c5349'),hx('#b9a78e'),ss(a*.7+b*.5,-1.9,1.9)); c*=(1-.55*np.exp(-cr*12)-.45*np.exp(-cr2*14))[...,None]; c=mix(c,hx('#6f7a4a'),ss(fn(n,2.5,8),.8,2.4)*.35); sv('rock.jpg',c); sv('rock_n.jpg',nrm(h,1.5))
a=fn(512,.6,9); b=fn(512,2.6,10,(1,3)); sv('sand.jpg',mix(hx('#c9ab74'),hx('#eed9a8'),ss(a*.35+b*.6,-1.7,1.7)))
# path: trodden earth with small stones
a=fn(512,1.6,11); c=mix(hx('#8a6b45'),hx('#b8966a'),ss(a,-1.8,1.8)); r=np.random.RandomState(1); im=Image.fromarray(np.clip(c,0,255).astype('u1')); d=ImageDraw.Draw(im)
for _ in range(700):
    x,y=r.randint(0,512,2); q=r.uniform(1.5,6); g=r.uniform(.7,1.15); k=tuple(int(v*g) for v in(168,150,124))
    for ox in(-512,0,512):
        for oy in(-512,0,512): d.ellipse((x+ox-q,y+oy-q*.75+1.5,x+ox+q,y+oy+q*.75+1.5),fill=(92,70,46)); d.ellipse((x+ox-q,y+oy-q*.75,x+ox+q,y+oy+q*.75),fill=k)
im.filter(ImageFilter.GaussianBlur(.6)).save(O+'path.jpg',quality=88)
# roof slates
N=512; yy,xx=np.mgrid[0:N,0:N]; rows=8; cols=8; ry=yy/N*rows; ri=np.floor(ry).astype(int); fx=xx/N*cols+(ri%2)*.5; ci=np.floor(fx).astype(int)%cols; u=fx-np.floor(fx); v=ry-ri; rr=np.random.RandomState(3).rand(rows,cols)[ri%rows,ci]; edge=np.minimum(u,1-u); ed=ss(edge,.0,.07)*ss(v,0,.02); rnd=ss(1-v-np.maximum(0,np.abs(u-.5)-.18)*1.0,.0,.06); h=(1-v)*0+v*1.0; h=h*ed*1.; g=fn(N,1.7,12)
c=mix(hx('#3c2480'),hx('#6d4bc4'),np.clip(rr*.7+.15+g*.12,0,1)); c*=(.35+.65*ed)[...,None]*(.62+.42*v)[...,None]; sv('roof.jpg',c); sv('roof_n.jpg',nrm(h*6+g*.25,1.0))
# planks
P=4; pi=(xx*P//N); u=(xx*P/N)%1; g=fn(N,1.8,13,(6,.6)); t=np.random.RandomState(8).rand(P)[pi]; e=ss(np.minimum(u,1-u),0,.035); c=mix(hx('#4a2d17'),hx('#8c5a30'),np.clip(t*.5+.25+g*.17,0,1)); sv('wood.jpg',c*(.3+.7*e)[...,None]); sv('wood_n.jpg',nrm(e*5+g*.7,.9))
