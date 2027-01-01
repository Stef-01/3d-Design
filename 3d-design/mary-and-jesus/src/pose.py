import numpy as np, json, mh
from scipy.spatial.transform import Rotation as Ro
R_=json.load(open('/tmp/w/mpfb/src/mpfb/data/rigs/standard/rig.default.json')); BO=R_.get('bones',R_)
WE=json.load(open('/tmp/w/mpfb/src/mpfb/data/rigs/standard/weights.default.json'))['weights']
def nrm(a): a=np.array(a,float); return a/np.linalg.norm(a)
class Body:
    def __init__(s,macros,extra={},scale=1.0):
        v=mh.zup(mh.body(macros,extra))*10*scale; v[:,2]-=v[np.unique(mh.grp('body')),2].min(); s.v0=v; s.n=len(v)
        s.J={g[6:]:v[np.unique(mh.F[mh.G==g])].mean(0) for g in set(mh.G) if g.startswith('joint-')}
        def loc(d):
            st=d['strategy']
            if st=='CUBE': return s.J[d['cube_name'][6:]]
            if st=='VERTEX': return v[d['vertex_index']]
            return v[d['vertex_indices']].mean(0)
        s.head={b:loc(d['head']) for b,d in BO.items()}
        s.par={b:(d.get('parent') or None) for b,d in BO.items()}
        s.order=[]; 
        def go(p):
            for b in BO:
                if s.par[b]==p: s.order.append(b); go(b)
        go(None)
        s.M={b:np.eye(4) for b in BO}   # world transform per bone
        W=np.zeros((s.n,len(s.order))); ix={b:i for i,b in enumerate(s.order)}
        for b,l in WE.items():
            if b in ix:
                for i,w in l: W[int(i),ix[b]]=w
        su=W.sum(1); W[su==0,ix['root']]=1; s.W=W/W.sum(1)[:,None]; s.ix=ix
    def kids(s,b):
        o=[b]; 
        for c in s.order:
            if s.par[c] in o: o.append(c)
        return o
    def p(s,b): m=s.M[b]; return m[:3,:3]@s.head[b]+m[:3,3]
    def rot(s,b,R):   # world rotation R (3x3) about bone head, applied to subtree
        c=s.p(b); T=np.eye(4); T[:3,:3]=R; T[:3,3]=c-R@c
        for k in s.kids(b): s.M[k]=T@s.M[k]
    def aim(s,b,child,d):
        a=nrm(s.p(child)-s.p(b)); d=nrm(d); ax=np.cross(a,d); n=np.linalg.norm(ax); 
        if n<1e-8: return
        s.rot(b,Ro.from_rotvec(ax/n*np.arctan2(n,a@d)).as_matrix())
    def twist(s,b,child,deg):
        a=nrm(s.p(child)-s.p(b)); s.rot(b,Ro.from_rotvec(a*np.radians(deg)).as_matrix())
    def turn(s,b,axis,deg): s.rot(b,Ro.from_rotvec(nrm(axis)*np.radians(deg)).as_matrix())
    def move(s,t):
        T=np.eye(4);T[:3,3]=t
        for b in s.order: s.M[b]=T@s.M[b]
    def pose(s):
        A=np.stack([s.M[b] for b in s.order]); h=np.c_[s.v0,np.ones(s.n)]
        return np.einsum('vb,bij,vj->vi',s.W,A[:,:3,:],h)
    def curl(s,side,fing,degs,thumb=(0,0,0)):
        # curl fingers around axis perpendicular to finger & palm normal
        S='.'+side
        w=s.p('wrist'+S); m2=s.p('finger3-1'+S); i=s.p('finger2-1'+S); l=s.p('finger5-1'+S)
        across=nrm(l-i)   # index->little
        for f,dg in zip(fing,degs):
            for k,d in enumerate(dg,1): s.turn(f'finger{f}-{k}{S}',across,d*(1 if side=='L' else -1)*s.cs)
    cs=1
