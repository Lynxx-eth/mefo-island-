import random, math, colorsys
from PIL import Image, ImageDraw, ImageFilter
O='/home/claude/mefo/game/tex/'
def leaf(d,x,y,a,l,w,c):
    p=[]; n=9
    for i in range(n+1): t=i/n; k=w*math.sin(math.pi*t**.8); p.append((t*l,k))
    p=p+[(u,-v) for u,v in p[::-1]]; ca,sa=math.cos(a),math.sin(a); q=[(x+u*ca-v*sa,y+u*sa+v*ca) for u,v in p]; d.polygon(q,fill=c); d.line([(x,y),(x+l*.95*ca,y+l*.95*sa)],fill=tuple(int(k*1.18) if k*1.18<255 else 255 for k in c[:3])+(255,),width=2)
r=random.Random(2); S=1024
def col(h0,h1,s0,s1,v0,v1): k=colorsys.hsv_to_rgb(r.uniform(h0,h1),r.uniform(s0,s1),r.uniform(v0,v1)); return tuple(int(x*255) for x in k)+(255,)
def finish(im,n,size,bg):
    a=im.split()[3]; b=Image.new('RGBA',im.size,bg+(255,)); b.alpha_composite(im); b.putalpha(a); b.resize(size,Image.LANCZOS).save(O+n)
im=Image.new('RGBA',(S,S)); d=ImageDraw.Draw(im)
for i in range(7): a=i/7*6.28+r.random(); d.line([(S/2,S/2),(S/2+math.cos(a)*330,S/2+math.sin(a)*330)],fill=(74,56,34,255),width=9)
L=[]
for i in range(330): a=r.random()*6.28; q=390*math.sqrt(r.random()); L.append((q,a))
for k,(q,a) in enumerate(L): f=k/len(L); x=S/2+math.cos(a)*q; y=S/2+math.sin(a)*q; leaf(d,x,y,a+r.uniform(-.9,.9),r.uniform(70,110),r.uniform(17,25),col(.22,.30,.55,.78,.22+.30*f,.36+.34*f))
finish(im,'leaf.png',(512,512),(62,96,34))
im=Image.new('RGBA',(S,S)); d=ImageDraw.Draw(im)
def spray(x,y,a,l,dep):
    ex,ey=x+math.cos(a)*l,y+math.sin(a)*l; d.line([(x,y),(ex,ey)],fill=(78,56,36,255),width=max(2,7-dep*2)); n=int(l/5)
    for i in range(n):
        t=i/n; px,py=x+(ex-x)*t,y+(ey-y)*t
        for sg in(-1,1): b=a+sg*r.uniform(.55,.95); k=r.uniform(38,58)*(1.1-.5*t); d.line([(px,py),(px+math.cos(b)*k,py+math.sin(b)*k)],fill=col(.27,.36,.45,.7,.20,.50),width=4)
    if dep<1:
        for i in range(8):
            t=.12+.8*i/8
            for sg in(-1,1): spray(x+(ex-x)*t,y+(ey-y)*t,a+sg*.72,l*(.50-.36*t),dep+1)
spray(S/2,S-20,-math.pi/2,S*.93,0); finish(im,'pine.png',(512,512),(40,66,36))
im=Image.new('RGBA',(512,S)); d=ImageDraw.Draw(im); d.line([(256,S-4),(256,16)],fill=(150,150,70,255),width=11)
for i in range(74):
    t=i/74; y=S-60-t*(S-90); l=245*math.sin(math.pi*min(1,(t*.86+.14)))**.6
    for sg in(-1,1): b=-math.pi/2+sg*(1.12-.55*t); leaf(d,256,y,b,l*r.uniform(.9,1.05),r.uniform(7,10),col(.20,.27,.6,.8,.36,.66))
finish(im,'palm.png',(256,512),(88,116,40))
