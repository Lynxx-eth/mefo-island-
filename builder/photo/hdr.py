import numpy as np
def hdr(p):
    d=open(p,'rb').read(); i=d.index(b'\n\n')+2; j=d.index(b'\n',i); a=d[i:j].split(); H,W=int(a[1]),int(a[3]); k=j+1
    o=np.zeros((H,W,4),np.uint8)
    b=np.frombuffer(d,np.uint8)
    if not(b[k]==2 and b[k+1]==2): return dec(b[k:k+H*W*4].reshape(H,W,4))
    for y in range(H):
        k+=4
        for c in range(4):
            x=0
            while x<W:
                n=int(b[k]); k+=1
                if n>128: n-=128; o[y,x:x+n,c]=b[k]; k+=1
                else: o[y,x:x+n,c]=b[k:k+n]; k+=n
                x+=n
    return dec(o)
def dec(o):
    e=o[...,3:].astype(np.float32); return np.where(e>0,(o[...,:3]+.5)*np.exp2(e-136),0).astype(np.float32)
def show(h,e=None):
    e=e or .5/np.exp(np.log(h.mean(-1)+1e-5).mean()); x=h*e; x=x*(1+x/16)/(1+x); return (np.clip(x,0,1)**(1/2.2)*255).astype(np.uint8)
