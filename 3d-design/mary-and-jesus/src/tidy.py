import numpy as np
def boundary_loops(F):
    from collections import defaultdict
    S=set(); 
    for a in F:
        k=[int(x) for x in a if x>=0]
        for i in range(len(k)): S.add((k[i],k[(i+1)%len(k)]))
    nx=defaultdict(list)
    for a,b in S:
        if (b,a) not in S: nx[a].append(b)
    L=[]; 
    while nx:
        s=next(iter(nx)); l=[s]; c=s
        while c in nx:
            n=nx[c].pop(); 
            if not nx[c]: del nx[c]
            if n==s: break
            l.append(n); c=n
        L.append(l)
    return L
def fair(V,F,it=60,relax=10,skip=lambda c:False,mn=20):
    """smooth ragged edges, then let the neighbouring rings follow"""
    import scipy.sparse as sp
    V=V.copy(); n=len(V); e=[]
    for a in F:
        k=[int(x) for x in a if x>=0]
        for i in range(len(k)): e.append((k[i],k[(i+1)%len(k)]))
    e=np.array(e); A=sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)).tocsr(); A=((A+A.T)>0).astype(float); D=sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1)); W=D@A
    near=np.zeros(n); fixed=np.zeros(n,bool)
    for l in boundary_loops(F):
        if len(l)<mn: continue
        l=np.array(l)
        if skip(V[l].mean(0)): continue
        P=V[l]
        for _ in range(it): P=P+.5*(.5*(np.roll(P,1,0)+np.roll(P,-1,0))-P)
        V[l]=P; near[l]=1; fixed[l]=True
    for _ in range(5): near=np.maximum(near,.8*(W@near))
    near=np.clip(near,0,1)
    for _ in range(relax): V=np.where(fixed[:,None],V,V+(near[:,None]*(W@V-V)))
    return V
