import numpy as np, ict, babywarp
from scipy.spatial import cKDTree
import scipy.sparse as sp
_W=None
CH=(.65,22,.30,.16,.46)
def _adj():
    F=ict.F[:14034]; e=[]
    for a,b in ((0,1),(1,2),(2,3),(3,0)):
        x=F[:,[a,b]]; x=x[(x>=0).all(1)]; e.append(x)
    t=F[F[:,3]<0]; e.append(t[:,[2,0]])
    e=np.concatenate(e); n=len(ict.N); A=sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)).tocsr(); A=((A+A.T)>0).astype(float)
    return sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
ADJ=_adj()
def gauss(v,c,r): 
    d=((v-np.array(c))/np.array(r))**2; return np.exp(-d.sum(1))
def brush(v,c,r,d,mir=True,mask=None):
    c=np.array(c,float); d=np.array(d,float); g=gauss(v,c,r)
    if mask is not None: g=g*mask
    o=v+g[:,None]*d
    if mir and abs(c[0])>.05:
        g2=gauss(v,c*[-1,1,1],r); g2=g2 if mask is None else g2*mask
        o=o+g2[:,None]*(d*[-1,1,1])
    return o
def smooth(v,w,it=10):
    w=np.clip(w,0,1)[:,None].copy(); w[14034:]=0
    for _ in range(it): v=v+w*(ADJ@v-v)
    return v
SKIN=np.zeros(len(ict.N)); SKIN[:14062]=1
def baby(ex,sculpt=True):
    global _W
    if _W is None: _W=babywarp.make()
    v=_W(ict.head(babywarp.ID,ex))
    if sculpt:
        s=SKIN
        v=smooth(v,gauss(v,(0,1.3,9.7),(1.7,1.6,2))*.9*s,25)
        v=brush(v,(0,1.0,9.6),(1.6,1.0,2),(0,0,.12),mask=s)
        # rounder jaw
        v=brush(v,(-4.9,-4.9,6.5),(1.6,1.3,2.0),(.55,.35,0),mask=s)
        v=brush(v,(-5.0,-2.6,6.4),(1.6,1.4,1.7),(-.30,0,.2),mask=s)
        k=CH
        ck=sum(gauss(v,(x*4.0,-2.5,8.0),(1.5,1.7,2.2)) for x in (-1,1)); v=smooth(v,np.clip(ck*1.2,0,1)*k[0]*s,int(k[1]))
        v=brush(v,(-2.9,-1.75,9.3),(1.25,1.0,1.5),(-.05,.05,k[2]),mask=s)      # apple of the cheek
        v=brush(v,(-3.6,-3.5,8.4),(1.4,1.1,1.6),(-.10,-.05,k[3]),mask=s)       # soft jowl
        pn=(v[1140]+v[1147])/2; pm=(v[4269]+v[1147])/2      # nostrils: small and shallow
        ns=gauss(v,pn+[0,.12,-.05],(.42,.42,.55))+gauss(v,pm+[0,.12,-.05],(.42,.42,.55)); full=np.zeros(len(v)); full[:14034]=1; v=smooth(v,np.clip(ns*1.5,0,1)*full,40)
        pc=v[5708].copy(); v=brush(v,pc+[-.15,.05,0],(.75,.8,1.2),(-.05,k[4],-k[4]*.4),mask=s)
        v=smooth(v,(gauss(v,v[5708]+[-.45,.1,0],(.55,.6,.9))+gauss(v,v[6213]+[.45,.1,0],(.55,.6,.9)))*.5*s,6)
        v=brush(v,(-2.7,-1.35,9.0),(1.2,.7,1.4),(0,.10,.14),mask=s)       # lip corners lift
        v=brush(v,(-4.7,-3.2,7.2),(1.5,1.2,1.7),(-.22,0,.20),mask=s)
        v=brush(v,(0,-4.75,8.95),(1.2,.7,1.4),(0,0,.12),mask=s)
    return v
def mary_id():
    return {0:2.0,2:-.8,1:-.25}
def mary(ex,sculpt=True):
    v=ict.head(mary_id(),ex)
    return v
