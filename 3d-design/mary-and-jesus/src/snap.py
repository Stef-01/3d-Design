"""pull grid surfaces back onto the true sculpted surface, so no stair steps are left"""
import bpy, numpy as np, trimesh
from mathutils.bvhtree import BVHTree
def tree(V,F):
    F=np.asarray(F); V=np.asarray(V,float); return BVHTree.FromPolygons(V.tolist(),[tuple(int(i) for i in f if i>=0) for f in F],epsilon=0.)
def snap(m,trees,d0,d1,normals=True,taubin=8,skip=(),near=None):
    if taubin: trimesh.smoothing.filter_taubin(m,lamb=.5,nu=.53,iterations=taubin)
    V=np.array(m.vertices); N=np.array(m.vertex_normals); out=V.copy(); k=0
    free=np.ones(len(V),bool)
    if near is not None:      # surfaces that face another part keep their gap
        nb,lo,vx=near; j=np.clip(np.round((V-lo)/vx).astype(int),0,np.array(nb.shape)-1); free=nb[tuple(j.T)]<.04
    for i,v in enumerate(V):
        if not free[i]: continue
        if any((v-c)@(v-c)<r*r for c,r in skip): continue
        b=None
        for t in trees:
            c,n,_,d=t.find_nearest(v,d1)
            if c is not None and (b is None or d<b[2]): b=(c,n,d)
        if b is None: continue
        if normals and N[i]@np.array(b[1])<.6: continue
        w=1. if b[2]<=d0 else (d1-b[2])/(d1-d0); out[i]=v+(np.array(b[0])-v)*w; k+=1
    print('   on the true surface:',round(100*k/len(V)),'%',flush=True); m=trimesh.Trimesh(out,m.faces,process=False); return m
