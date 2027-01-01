import numpy as np, ict
from scipy.interpolate import splprep,splev
from scipy.spatial import cKDTree
MP=[1225,1888,1052,367,1719,1722,2199,1447,966,3661,4390,3927,3924,2608,3272,4088,3443,268,493,1914,2044,1401,3615,4240,4114,2734,2509,978,4527,4942,4857,1140,2075,1147,4269,3360,1507,1542,1537,1528,1518,1511,3742,3751,3756,3721,3725,3732,5708,5695,2081,0,4275,6200,6213,6346,6461,5518,5957,5841,5702,5711,5533,6216,6207,6470,5517,5966]
FF=ict.F[:9230]
def tri(f): 
    o=[]; 
    for a in f:
        o.append(a[:3]); 
        if a[3]>=0: o.append([a[0],a[2],a[3]])
    return np.array(o)
FT=tri(FF)
def vnorm(v,t=FT):
    n=np.zeros_like(v); c=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]])
    for i in range(3): np.add.at(n,t[:,i],c)
    return n/np.maximum(np.linalg.norm(n,axis=1),1e-9)[:,None]
from matplotlib.path import Path
def lipmask(n=ict.head({0:2.0})):
    P=n[[MP[i] for i in range(48,60)]][:,:2]; c=P.mean(0); P=c+(P-c)*1.02
    q=n[:14034]; m=Path(P).contains_points(q[:,:2])&(q[:,2]>9.2)
    o=np.zeros(len(ict.N),bool); o[:14034]=m; return o
LIP=lipmask()
def brow(v,side,w0=.34,w1=.10,h=.16,lift=0,n=60,k=20,ys=1.0,shift=0.0):
    """closed tapered ridge on the brow. v: placed or raw ICT verts (any frame)"""
    ids=[MP[i] for i in range(17,22)] if side=='r' else [MP[i] for i in range(26,21,-1)]   # outer -> inner
    nv=vnorm(v); P=v[ids]
    tck,_=splprep(P.T,s=0,k=3); t=np.linspace(.0,1.0,n); C=np.stack(splev(t,tck),1); 
    T=cKDTree(v[:9409]); 
    def surf(p):
        d,i=T.query(p,k=8); w=1/(d+1e-3)**2; w/=w.sum(1)[:,None]; N=(nv[i]*w[...,None]).sum(1); N/=np.linalg.norm(N,axis=1)[:,None]
        q=v[i]; off=(((p[:,None]-q)*N[:,None]).sum(-1)*w).sum(1); return p-off[:,None]*N,N
    C,N=surf(C); D=np.gradient(C,axis=0); D/=np.linalg.norm(D,axis=1)[:,None]; S=np.cross(N,D)
    prof=np.interp(t,[0,.12,.55,.9,1],[w1*.5,w1*1.4,w0*.85,w0,w0*.55])
    A=np.linspace(0,2*np.pi,k,endpoint=False); R=[]
    for i in range(n):
        q=C[i]+np.outer(np.cos(A)*prof[i],S[i]); q,nn=surf(q); 
        hh=h*np.interp(t[i],[0,.15,1],[.6,1,.9]); R.append(q+(np.sin(A)*hh)[:,None]*N[i])
    R=np.array(R); V=np.concatenate([R.reshape(-1,3),C[:1],C[-1:]]); f=[]
    for i in range(n-1):
        for j in range(k): f.append([i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j])
    for j in range(k): f.append([n*k,(j+1)%k,j,-1]); f.append([n*k+1,(n-1)*k+j,(n-1)*k+(j+1)%k,-1])
    return V,np.array(f)
