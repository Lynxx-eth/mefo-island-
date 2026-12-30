"""height of the land, x east, y north, in metres (shared by every build step)"""
import sys; sys.path.insert(0,'/home/claude/mefo/concept'); import numpy as np
from cy import fbm, ss
SIZE=276.; CX,CY=0.,34.; RES=553
def path_x(y): return np.where(y<-6, 10*np.sin((np.minimum(y,-6)+6)*.062)*ss(-y,4,22), 0.)
CASTLE=(0.,104.,15.)
FALLS=((-16.,60.2,3.4,12.),(18.5,67.4,2.8,9.))
def stream_x(f,Y): return f[0]+.9*np.sin(np.maximum(Y-f[1],0)*.45)
def ground(X,Y):
    X=np.asarray(X,float);Y=np.asarray(Y,float)
    def isl(cx,cy,rx,ry,sd): a=np.arctan2((Y-cy)/ry,(X-cx)/rx); return np.hypot((X-cx)/rx,(Y-cy)/ry)/(1+.05*np.sin(a*3+sd)+.03*np.sin(a*5+sd*2)+.018*np.sin(a*9+sd))+.05*fbm(X/13+sd,Y/13,4)
    pd=np.abs(X-path_x(Y)); near=ss(pd,2.2,9)
    # south island: beach rising to a high edge
    k=isl(0,-34,60,47,.7)-.06*ss(np.abs(X),9,3)*ss(Y,-10,4); w=.34+(.075-.34)*ss(Y,-52,-8); t=2.1+11.9*ss(Y,-64,0)+(1.7*fbm(X/17,Y/17,4)+1.6*ss(np.abs(X),16,40)*fbm(X/25+7,Y/25,3)+.8*ss(np.abs(X),12,34))*near*ss(Y,-70,-50)
    e=ss(k,1+w*.5,1-w*.5); rough=1+.0*k; south=-7+(t+7)*np.where(w>.2,e,e**.85)
    # north island: a tall rock with the castle on top
    k2=isl(0,107,54,49,2.1)-.07*ss(np.abs(X),9,3)*ss(-Y,-72,-60); w2=.075; e2=ss(k2,1+w2*.5,1-w2*.5); fl=ss(np.maximum(np.abs(X-CASTLE[0]),np.abs(Y-CASTLE[1])),32,22); t2=14+(.9*fbm(X/14,Y/14,4)+1.3*ss(k2,.95,.6))*near*(1-fl)+fl*1.+(1-near)*(1-fl)*ss(Y,66,82); north=-7+(t2+7)*e2
    h=np.maximum(south,north)
    # ledges on the steep parts
    cliff=np.minimum(1,(4*e*(1-e)*(w<.2)+4*e2*(1-e2))); h=h+cliff*(1.5*fbm(X/3.1,Y/3.1,4)+.5*np.sin(h*1.7+fbm(X/9,Y/9,2)*4))
    # flat footings under the bridge towers
    for y0,z in((6.3,14.),(61.7,14.)):
        f=ss(np.maximum(np.abs(X)/4.6,np.abs(Y-y0)/5.2),1.35,1.0); h=h*(1-f)+z*f
    for f in FALLS:
        m=ss(np.abs(X-stream_x(f,Y)),f[2]*.78,f[2]*.44)*ss(Y,f[1]-3.5,f[1]-2)*ss(f[1]+f[3]-Y,-.5,1.8); h=h*(1-m)+np.minimum(h,13.15)*m
    return h
def grid():
    s=(np.arange(RES)/(RES-1)-.5)*SIZE; X,Y=np.meshgrid(s+CX,s+CY); return X,Y,ground(X,Y)
if __name__=='__main__':
    from PIL import Image
    X,Y,Z=grid(); g=np.gradient(Z,SIZE/(RES-1)); sh=np.clip(.6-.35*g[1]-.35*g[0],0,1); c=np.where(Z[...,None]<0,np.array([40,120,150])*(1+Z[...,None]/12),np.stack([90+Z*6,130+Z*3,60+Z*4],-1))*sh[...,None]*1.3; Image.fromarray(np.clip(c[::-1],0,255).astype('u1')).save('/home/claude/mefo/game/tmp/h.png')
    for y in range(-84,160,6): print(y,round(float(path_x(np.array(float(y)))),1),np.round(ground(path_x(np.array([y*1.]))+np.array([0,3,12,30]),np.array([y]*4)*1.),1))
