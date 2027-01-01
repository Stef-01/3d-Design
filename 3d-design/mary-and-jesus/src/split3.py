"""stage 3: heads and hands on fine grids, joints, meshes in mm"""
from split import *
import scene, feat, ict, os, snap
import fast_simplification as fs_
OUT='/tmp/w/pieces'; os.makedirs(OUT,exist_ok=True)
Z=np.load('/tmp/w/lab.npz'); K=pickle.load(open('/tmp/w/cuts.pkl','rb')); shp=tuple(Z['shp']); n_=int(np.prod(shp)); lab={k:np.unpackbits(Z[k],count=n_).reshape(shp).astype(bool) for k in ('gown','rust','gold','blue')}
s,bot,vx=K['s'],K['bot'],K['vx']; g=Grid(K['lo'],[1,1,1]); g.n=np.array(shp); o=pickle.load(open('/tmp/w/parts.pkl','rb')); H=o['H']; M,Bb=scene.bodies()
W=lambda V:(np.asarray(V)-[0,0,bot])*s
CL=.18; FV=.2
def simp(m,n,tol=.018):
    """fewer triangles, surface moves less than tol mm, stays a closed solid"""
    import manifold3d as mf
    try: a=mf.Manifold(mf.Mesh(m.vertices.astype('f4'),m.faces.astype('u4')))
    except Exception as e: log('   simp:',e); return m
    if a is None or a.status()!=mf.Error.NoError:
        me=mf.Mesh(m.vertices.astype('f4'),m.faces.astype('u4')); me.merge(); a=mf.Manifold(me)
    if a is None or a.status()!=mf.Error.NoError or a.num_tri()==0: log('   not closed:',a.status()); return m
    for t in (tol,tol*2,tol*3):
        b=a.simplify(t)
        if b.num_tri()<=n: break
    q=b.to_mesh(); return trimesh.Trimesh(q.vert_properties[:,:3],q.tri_verts,process=False)
class Loc:
    """fine grid in a rotated frame: q = R^T (p - c)"""
    def __init__(L,R,c,lo,hi): L.R=np.array(R);L.c=np.array(c,float); L.g=Grid(lo,hi,FV); n=L.g.n; L.X=[(np.arange(k)*FV+L.g.lo[i]).astype('f4') for i,k in enumerate(n)]
    def to(L,P): return (np.asarray(P)-L.c)@L.R
    def back(L,Q): return np.asarray(Q)@L.R.T+L.c
    def cov(L,V,F): return L.g.cover(L.to(V),np.asarray(F))
    def cov2(L,V,F):
        """filled only where rays up and rays from the front agree; the lids are open edges, one direction alone can leak"""
        a=L.cov(V,F); g=L.g; h=Grid(g.lo[[2,0,1]],[1,1,1],FV); h.lo=g.lo[[2,0,1]]; h.n=g.n[[2,0,1]]; b=h.cover(L.to(V)[:,[2,0,1]],np.asarray(F)).transpose(1,2,0); x=(a>.5)!=(b>.5); log('   rays disagree mm3',round(float(x.sum())*FV**3,1)); return np.minimum(a,b)
    def half(L,p,a): p=L.to(p); a=np.array(a,float)/np.linalg.norm(a); a=a@L.R; return (L.X[0][:,None,None]-p[0])*a[0]+(L.X[1][None,:,None]-p[1])*a[1]+(L.X[2][None,None,:]-p[2])*a[2]
    def cyl(L,p0,p1,r):
        a=np.array(p1,float)-p0; h=np.linalg.norm(a); a/=h; t=L.half(p0,a); q=L.to(p0); d2=(L.X[0][:,None,None]-q[0])**2+(L.X[1][None,:,None]-q[1])**2+(L.X[2][None,None,:]-q[2])**2-t**2; return (t>=0)&(t<=h)&(d2<r*r)
    def mesh(L,f,name,sig=.6,mn=None): m=mesh(f,L.g,name,sig,mn); m.vertices=L.back(m.vertices); return m
    def near(L,P,r):
        from scipy.spatial import cKDTree
        q=L.to(P); k=cKDTree(q); b=np.zeros(L.g.n,bool); lo=np.maximum(((q.min(0)-r-L.g.lo)/FV).astype(int),0); hi=np.minimum(((q.max(0)+r-L.g.lo)/FV).astype(int)+2,L.g.n); G=np.stack(np.meshgrid(*[L.X[i][lo[i]:hi[i]] for i in range(3)],indexing='ij'),-1).reshape(-1,3); d=k.query(G,distance_upper_bound=r)[0]; b[lo[0]:hi[0],lo[1]:hi[1],lo[2]:hi[2]]=(d<r).reshape(hi-lo); return b
def growf(b,mm): return edt.edt((~b).astype(np.uint8),parallel=4)*FV<=mm
def fillf(b,r):
    global VX; import split; old=split.VX; split.VX=FV; x=fill2d(b.astype('f4'),r)>.5; split.VX=old; return x
def big(b): l,n=ndi.label(b); return b if n<2 else l==(ndi.sum_labels(np.ones_like(l,'u1'),l,range(1,n+1)).argmax()+1)
def coarse(m): return g.cover(m.vertices,m.faces)>.5
_t={}
def SN(m):
    if not _t:
        for k in 'mb': _t['s'+k]=snap.tree(W(o['skin_'+k][0]),o['skin_'+k][1]); _t['h'+k]=snap.tree(W(o['hair_'+k][0]),o['hair_'+k][1])
    return snap.snap(m,list(_t.values()),.14,.28,normals=False,taubin=0)
P={}   # name -> dict(colour->mesh)
def head(k):
    h=scene.CFG['m_head' if k=='m' else 'b_head']; R=scene.headR(h['yaw'],h['pitch'],h['roll']); c=W(np.array(h['pivot'])); sv=W(o['skin_'+k][0]); sf=o['skin_'+k][1]; hv=W(o['hair_'+k][0]); hf=o['hair_'+k][1]
    q=(np.concatenate([sv,hv])-c)@R; L=Loc(R,c,q.min(0)-2,q.max(0)+2); return h,R,c,L,sv,feat.tri(sf) if sf.shape[1]==4 else sf,hv,feat.tri(hf) if hf.shape[1]==4 else hf
def balls(L,k,a):
    out={}
    for S in 'lr':
        V,f,kd=o[f'eye_{k}{S}']; V=W(V); e=L.cov(V,feat.tri(f) if f.shape[1]==4 else f)>.5; ctr=W(H['e'+k][S][0][None])[0]; RR=np.linalg.norm(V-ctr,axis=1).max(); q=L.to(ctr)
        v=[L.X[i].reshape([-1 if j==i else 1 for j in range(3)])-q[i] for i in range(3)]; r=np.sqrt(sum(x*x for x in v))+1e-6; a&=~(r<=RR); out[S]=(e,r,RR,q)
    for S,(e,r,RR,q) in out.items():
        i=np.argwhere(e); p=i*FV+L.g.lo-q; u=p/np.linalg.norm(p,axis=1)[:,None]; cov=np.zeros(len(i),bool)
        for d in (.25,.45,.65,.9): 
            j=np.round((u*(RR+d)+q-L.g.lo)/FV).astype(int); j=np.clip(j,0,np.array(a.shape)-1); cov|=a[tuple(j.T)]
        x=np.zeros_like(e); x[tuple(i[~cov].T)]=True; out[S]=(e,growf(ndi.binary_opening(x,iterations=1),.65)&e); a|=e
    return a,out
EB={}
def solid(F,name):
    """no hollows: everything the skin closes off, seen from any side, is head"""
    a=F.sum(); G=F.copy()
    for axis in (2,0,1):
        for i in range(G.shape[axis]):
            s=[slice(None)]*3; s[axis]=i; G[tuple(s)]=ndi.binary_fill_holes(G[tuple(s)])
    G=ndi.binary_fill_holes(G); log(name,'hollow filled cm3',round((G.sum()-a)*FV**3/1000,1),'of',round(G.sum()*FV**3/1000,1)); return G
def colours(L,k,F,hair,sv,sf):
    from scipy.spatial import cKDTree
    fc=sv[sf].mean(1); isl=np.zeros(len(sf),bool); isl[o['lipf_'+k]]=True; ctr=fc[isl].mean(0); rad=np.linalg.norm(fc[isl]-ctr,axis=1).max()+3; loc=np.linalg.norm(fc-ctr,axis=1)<rad; kd_=cKDTree(fc[loc]); fl=isl[loc]
    cand=np.argwhere(L.near(fc[isl],1.6)&F); Q=L.back(cand*FV+L.g.lo); d_,i_n=kd_.query(Q,k=3); hit=fl[i_n].mean(1)>.5; lp=np.zeros_like(F); lp[tuple(cand[hit&(d_[:,0]<1.25)].T)]=True
    lp=(ndi.gaussian_filter(lp.astype('f4'),1.6)>.47)&F
    dark=np.zeros_like(F); white=np.zeros_like(F)
    for S in 'lr':
        V,f,kd=o[f'eye_{k}{S}']; V=W(V); e=L.cov(V,feat.tri(f) if f.shape[1]==4 else f)>.5; ctr=W(H['e'+k][S][0][None])[0]; ir=V[np.unique(f[kd])]; ax=ir.mean(0)-ctr; ax/=np.linalg.norm(ax); q=L.to(ctr); 
        v=[L.X[i].reshape([-1 if j==i else 1 for j in range(3)])-q[i] for i in range(3)]; al=ax@L.R; r=np.sqrt(sum(x*x for x in v))+1e-6; cs=sum(x*a for x,a in zip(v,al))/r; ang=.54 if k=='m' else .66
        xe=EB[k][S][1]; i_=xe&(cs>np.cos(ang)); dark|=i_; white|=xe&~i_&(r>(r[e].max()-1.6)); 
    br=np.zeros_like(F)
    for S in 'lr': V,f=o[f'brow_{k}{S}']; br|=growf(L.cov(W(V),feat.tri(f))>.5,.14 if k=='m' else .22)
    F|=br; 
    return F,lp,dark,white,br
def do_mary():
    h,R,c,L,sv,sf,hv,hf=head('m'); log('mary grid',L.g.n)
    hair=fillf(L.cov(hv,hf)>.5,.2); a_,EB['m']=balls(L,'m',L.cov2(sv,sf)>.5); F=fillf(a_|hair,.5); F,lp,dark,white,br=colours(L,'m',F,hair,sv,sf); log('mary colours')
    scv=W(o['scarf'][0]); scf=L.cov(scv,o['scarf'][1])>.5
    F&=~growf(scf,.10); F&=~sweep(scf,(0,-1,0),L.g.n[1]); 
    # flat back, about 26 mm behind the nose tip; keep the bits joined
    F=solid(F,'mary')
    front=L.X[1][np.where(F.any((0,2)))[0][0]]; yb=front+27.; F&=(L.X[1]<yb)[None,:,None]; F=ndi.binary_opening(F,iterations=2)|(F&(L.X[1]<yb-4)[None,:,None]); F=big(F); log('mary face',[float(L.X[i][np.where(F.any(tuple(j for j in range(3) if j!=i)))[0][[0,-1]]][1]-L.X[i][np.where(F.any(tuple(j for j in range(3) if j!=i)))[0][[0,-1]]][0]) for i in range(3)])
    lab['gold'][coarse_grow(L,F)]=False
    # her hair is its own dark piece behind the face, so the faces plate swaps colour far less
    h0=big(ndi.binary_opening(hair&F,iterations=1)&~growf(lp|dark|white|br,1.2)); cap=big(ndi.binary_opening(F&sweep(h0,(0,-1,0),max(F.shape)),iterations=2)); face=big(F&~growf(cap,.1)); log('mary hair cm3',round(cap.sum()*FV**3/1000,1),'face',round(face.sum()*FV**3/1000,1))
    P['mary_hair']=dict(dark=simp(SN(L.mesh(cap.astype('f4'),'mary hair',.45)),200000),meta=dict(R=np.array(L.R),c=np.array(L.c)))
    save_head('mary_face',L,face,br|dark,white,lp,None,dict(R=R))
def coarse_grow(L,F):
    m=L.mesh(growf(F,CL).astype('f4'),'grow',.4); return coarse(m)
def save_head(name,L,F,dark,white,lp,hairb,meta):
    d=dict(); used=np.zeros_like(F); 
    for nm,b in (('lips',lp),('white',white),('dark',dark),('hair',hairb)):
        if b is None: continue
        b=b&F&~used; used|=b; d[nm]=b
    d['skin']=F&~used
    # smooth, gap free colour borders: blur each colour, keep the strongest
    G={k:ndi.gaussian_filter(b.astype('f4'),1.15) for k,b in d.items()}; tot=ndi.gaussian_filter(F.astype('f4'),.6); names=list(G); best=np.argmax(np.stack([G[k] for k in names]),0); P[name]=dict(meta=dict(meta,R=np.array(L.R),c=np.array(L.c)))
    for i,k in enumerate(names):
        b=(best==i)&(tot>.5)
        if b.sum()<30: continue
        f=np.where(best==i,tot,np.minimum(tot,.49)*0); P[name][k]=simp(SN(L.mesh(f if k=='x' else np.minimum(tot,ndi.gaussian_filter((best==i).astype('f4'),.5)),name+' '+k,.01,60)),260000)
    P[name]['all']=simp(SN(L.mesh(F.astype('f4'),name,.6)),300000); log(name,{k:len(v.faces) for k,v in P[name].items() if k!='meta'})
def do_baby():
    h,R,c,L,sv,sf,hv,hf=head('b'); hair=fillf(L.cov(hv,hf)>.5,.2); a_,EB['b']=balls(L,'b',L.cov2(sv,sf)>.5); F=fillf(a_|hair,.5); F,lp,dark,white,br=colours(L,'b',F,hair,sv,sf)
    nc,ax,rmin=o['collar']; nc=W(nc[None])[0]; t=L.half(nc,ax); q=L.to(nc); r2=sum((L.X[i].reshape([-1 if j==i else 1 for j in range(3)])-q[i])**2 for i in range(3))-t*t; rr=rmin*s-.4
    F&=(t>0)|((t>-9)&(r2<(rr-.10*np.maximum(-t,0))**2)); F|=(t<=0)&(t>-9)&(r2<(rr*.55)**2); F=solid(F|((t>-.4)&(t<1.4)&(r2<(rr+.6)**2)),'jesus'); F&=(t>0)|((t>-9)&(r2<(rr-.10*np.maximum(-t,0))**2)); F|=(t<=0)&(t>-9)&(r2<(rr*.6)**2); F=big(F); log('baby head')
    lab['gown'][coarse_grow(L,F)]=False
    h0=big(ndi.binary_opening(hair&F,iterations=2)&~growf(lp|dark|white,2.)); out=edt.edt(F.astype('u1'),parallel=4)*FV<.5; skin=F&~hair; best=None
    for d in ((0,-1,0),(0,-1,-1),(0,-2,-1)):
        if d==(0,-2,-1): cp=F&(sweep(growf(h0,.3),d,max(F.shape)//2))
        else: cp=F&sweep(h0,d,max(F.shape))
        bad=int((cp&skin&out).sum()); log('hair cut along',d,'skin taken',bad,'cap cm3',round(cp.sum()*FV**3/1000,1))
        if best is None or bad<best[0]: best=(bad,cp,d)
    cap=big(ndi.binary_opening(best[1],iterations=2)); hd=np.array(best[2],float); hd/=np.linalg.norm(hd); face=big(F&~growf(cap,.1)); log('face cm3',round(face.sum()*FV**3/1000,1),'cap',round(cap.sum()*FV**3/1000,1))
    P['jesus_hair']=dict(hair=simp(SN(L.mesh(cap.astype('f4'),'jesus hair',.45)),240000),meta=dict(R=np.array(L.R),c=np.array(L.c),d=-hd@L.R.T))
    save_head('jesus_head',L,face,dark|br,white,lp,None,dict(ax=ax,nc=nc))
def hand(name,part,key,host,others,r=1.7,pl=6.,keepr=34,inset=0.,pd=None):
    p,a,_=K['cuts'][key]; p=p-a*inset; V,F=o[part]; V=W(V); F=np.asarray(F); m=np.linalg.norm(V-p,axis=1)<keepr; q=V[m]; L=Loc(np.eye(3),p,(q-p).min(0)-9,(q-p).max(0)+3)
    b=fillf(L.cov(V,F)>.5,.4)&(L.half(p,a)>0); d=sum((x.reshape([-1 if j==i else 1 for j in range(3)]))**2 for i,x in enumerate(L.X)); b&=d<keepr**2
    if inset: ax_=L.half(p,a); b&=(ax_>inset+1.5)|(d-ax_**2<3.35**2)      # a round ankle that pushes up into the gown
    for k in others: 
        mm=coarse_mesh(k); b&=~growf(L.cov(mm.vertices,mm.faces)>.5,.12)
    l_,c_=ndi.label(b); at=np.round((L.to(p+a*2.)-L.g.lo)/FV).astype(int); ds=[np.linalg.norm(np.argwhere(l_==i)-at,axis=1).min() if (l_==i).sum()>300 else 1e9 for i in range(1,c_+1)]; b=l_==(int(np.argmin(ds))+1); pd=a if pd is None else np.array(pd,float)/np.linalg.norm(pd); peg=L.cyl(p-pd*pl,p+pd*5,r); hole=L.cyl(p-pd*(pl+.8),p+pd*1.5,r+.2); b2=b|(peg&(b|(L.half(p,a)<=0))); b2=big(b2)
    hm=L.mesh(hole.astype('f4'),'hole',.3); lab[host][coarse(hm)]=False; lab[host][coarse(L.mesh(growf(b2,CL).astype('f4'),'g',.3))]=False
    dt=edt.edt(b.astype('u1')); from skimage.morphology import skeletonize
    sk=skeletonize(b); th=2*dt[sk]*FV; P[name]=dict(skin=simp(snap.snap(L.mesh(b2.astype('f4'),name,.6),[snap.tree(V,F)],.15,.3),120000),meta=dict(p=p,a=a,thin=float(np.percentile(th,8)))); log(name,'cm3',round(b2.sum()*FV**3/1000,2),'thin places about mm',np.round(np.percentile(th,[2,8,25]),2))
_cm={}
def coarse_mesh(k): 
    if k not in _cm: _cm[k]=mesh(lab[k].astype('f4'),g,k,.7)
    return _cm[k]
if __name__=='__main__':
    do_mary(); do_baby()
    hand('mary_right_hand','mhands','mR','rust',['gown','rust'],pl=8.,pd=(.2,-1,.6)); hand('mary_left_hand','mhands','mL','rust',['gown','rust'])
    hand('jesus_hand','bhand','bL','gown',['gown'],r=1.3,pl=5,keepr=24); hand('jesus_foot_L','bfeet','fL','gown',[],r=1.3,pl=4,keepr=38,inset=15.); hand('jesus_foot_R','bfeet','fR','gown',[],r=1.3,pl=4,keepr=38,inset=15.)
    np.savez_compressed('/tmp/w/lab3.npz',shp=shp,**{k:np.packbits(v) for k,v in lab.items()}); pickle.dump(P,open('/tmp/w/pieces.pkl','wb')); log('saved')
