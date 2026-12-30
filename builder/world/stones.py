"""rebuild every stone of the bridge as a light six-sided block that keeps its real corners, then drop faces nobody can see"""
import numpy as np, trimesh
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
SG=np.array([[a,b,c] for c in(-1,1) for b in(-1,1) for a in(-1,1)],float); QF=np.array([(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)])
def blocks(co,f):
    """co: vertices, f: triangles -> list of (8 corners) and list of small meshes kept as they are"""
    _,first,inv=np.unique(np.round(co,3),axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); v=co[first]; g=inv[f]; g=g[(g[:,0]!=g[:,1])&(g[:,1]!=g[:,2])&(g[:,0]!=g[:,2])]; k=len(v); c,l=connected_components(coo_matrix((np.ones(len(g)*2),(np.r_[g[:,0],g[:,1]],np.r_[g[:,1],g[:,2]])),shape=(k,k)),directed=False)
    o=np.argsort(l[g[:,0]],kind='stable'); g=g[o]; lab=l[g[:,0]]; cut=np.flatnonzero(np.diff(lab))+1; B=[];K=[]
    for t in np.split(g,cut):
        p=v[np.unique(t)]
        if len(t)<=12 or len(p)<9: u,i=np.unique(t,return_inverse=True); K.append((v[u],i.reshape(-1,3))); continue
        # frame from the biggest flat directions of the stone itself
        tr=v[t]; n=np.cross(tr[:,1]-tr[:,0],tr[:,2]-tr[:,0]); a=np.linalg.norm(n,axis=1); n=n/np.maximum(a,1e-12)[:,None]; i=a.argmax(); s=np.abs(n@n[i]); z=((n*np.sign(n@n[i])[:,None])*(a*(s>.9))[:,None]).sum(0); z/=np.linalg.norm(z); m=n-(n@z)[:,None]*z; w=a*np.linalg.norm(m,axis=1); m/=np.maximum(np.linalg.norm(m,axis=1),1e-9)[:,None]; j=(w).argmax(); s=np.abs(m@m[j]); x=((m*np.sign(m@m[j])[:,None])*(w*(s>.85))[:,None]).sum(0); x-=z*(x@z); x/=np.linalg.norm(x)+1e-12; y=np.cross(z,x); F=np.stack([x,y,z]); q=(p-p.mean(0))@F.T; e=np.maximum(np.abs(q).max(0),1e-4); q/=e
        B.append(p[np.argmax(q@SG.T,axis=0)])
    return B,K
def openness(V,F,scene_v,scene_f,n=40,seed=1):
    """share of the outside each quad can see"""
    m=trimesh.Trimesh(scene_v,scene_f,process=False); from trimesh.ray.ray_pyembree import RayMeshIntersector as R; ray=R(m); p=V[F]; nr=np.cross(p[:,2]-p[:,0],p[:,3]-p[:,1]); nr/=np.maximum(np.linalg.norm(nr,axis=1),1e-9)[:,None]; r=np.random.RandomState(seed); hit=np.zeros(len(F))
    for i in range(n):
        d=r.randn(len(F),3); d/=np.linalg.norm(d,axis=1)[:,None]; d=d+nr*1.02; d/=np.maximum(np.linalg.norm(d,axis=1),1e-6)[:,None]; w=r.dirichlet((1.2,)*4,len(F)); o=(p*w[...,None]).sum(1)+nr*.012; hit+=~ray.intersects_any(o,d)
    return hit/n
