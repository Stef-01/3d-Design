"""cut the coloured solids into pieces that push together. coverage grids at VX mm; run: python split.py"""
import sys; sys.path.insert(0,'/tmp/w')
import numpy as np, pickle, time, gc, edt
from scipy import ndimage as ndi
from trimesh.ray.ray_pyembree import RayMeshIntersector
import trimesh
T0=time.time()
def log(*a): print(round(time.time()-T0,1),*a,flush=True)
VX=.45; TOP=433.; BASE=20.
class Grid:
    def __init__(s,lo,hi,vx=VX):
        s.vx=vx; s.lo=np.array(lo,float); s.n=np.ceil((np.array(hi)-s.lo)/vx).astype(int)+1
    def cover(s,V,F,ss=2):
        """fraction of each cell column filled, from crossings along z (closed meshes, overlapping shells allowed)"""
        m=trimesh.Trimesh(V,F,process=False); I=RayMeshIntersector(m); out=np.zeros(s.n,np.float32); nx,ny,nz=s.n
        b0=np.maximum(np.floor((V.min(0)-s.lo)/s.vx).astype(int)-1,0); b1=np.minimum(np.ceil((V.max(0)-s.lo)/s.vx).astype(int)+2,s.n)
        gx,gy=np.meshgrid(np.arange(b0[0],b1[0]),np.arange(b0[1],b1[1]),indexing='ij'); gx=gx.ravel();gy=gy.ravel()
        offs=[(a,b) for a in ((np.arange(ss)+.5)/ss-.5) for b in ((np.arange(ss)+.5)/ss-.5)]
        fn=m.face_normals[:,2]
        for ox,oy in offs:
            O=np.stack([s.lo[0]+(gx+ox)*s.vx+1.3e-4,s.lo[1]+(gy+oy)*s.vx+.7e-4,np.full(len(gx),V[:,2].min()-5.)],1); D=np.tile([0,0,1.],(len(O),1))
            loc,ri,ti=I.intersects_location(O,D,multiple_hits=True)
            if len(loc)==0: continue
            z=(loc[:,2]-s.lo[2])/s.vx+.5; w=np.where(fn[ti]<0,1,-1)      # entering when normal points down
            o=np.lexsort((z,ri)); ri=ri[o]; z=z[o]; w=w[o]; 
            c=np.cumsum(w); st=np.r_[0,np.where(np.diff(ri))[0]+1]; base=np.zeros(len(ri)); base[st]=np.r_[0,c[st[1:]-1]]; base=np.maximum.accumulate(np.where(np.isin(np.arange(len(ri)),st),np.arange(len(ri)),0)); cc=c-np.where(base>0,c[np.maximum(base-1,0)],0)
            same=np.r_[ri[1:]==ri[:-1],False]; ins=(cc>0)&same; a=z[ins]; b=np.r_[z[1:],0][ins]; r=ri[ins]
            # add interval coverage with cumulative trick
            col=np.zeros((len(gx),nz+2),np.float32); a=np.clip(a,0,nz); b=np.clip(b,0,nz); ia=a.astype(int); ib=b.astype(int)
            np.add.at(col,(r,ia),1-(a-ia)); np.add.at(col,(r,ia+1),(a-ia)); np.add.at(col,(r,ib),-(1-(b-ib))); np.add.at(col,(r,ib+1),-(b-ib))
            out[gx,gy]+=np.cumsum(col,1)[:,:nz]/len(offs)
        return np.clip(out,0,1)
def fill2d(a,r):
    """close gaps narrower than 2r and holes, slice by slice (plan view)"""
    b=a>.5; out=a.copy(); R=r/VX
    for k in range(a.shape[2]):
        s=b[:,:,k]
        if not s.any(): continue
        p=int(R)+2; q=np.pad(s,p); d=edt.edt((~q).astype(np.uint8)); g=d<=R; e=edt.edt(g.astype(np.uint8)); cl=(e>R+.5)|q; cl=ndi.binary_fill_holes(cl)[p:-p,p:-p]; out[:,:,k]=np.where(cl&~s,1,a[:,:,k])
    return out
def sweep(b,d,far):
    """everything that, moved along d, runs into b"""
    d=np.array(d); o=b.copy(); k=1
    n=int(far)
    while k<=n:
        sh=d*k; src=[];dst=[]
        for a,s in zip(b.shape,sh):
            if s>=0: src.append(slice(s,a)); dst.append(slice(0,a-s))
            else: src.append(slice(0,a+s)); dst.append(slice(-s,a))
        if any(x.stop<=x.start for x in src): break
        t=o.copy(); t[tuple(dst)]|=o[tuple(src)]; o=t; k*=2
    return o
def grow(b,mm): 
    return edt.edt((~b).astype(np.uint8),parallel=4)*VX<=mm
def mesh(f,g,name,sig=.6,mn=None):
    from skimage.measure import marching_cubes
    idx=np.where(f.max((1,2))>.4)[0]; idy=np.where(f.max((0,2))>.4)[0]; idz=np.where(f.max((0,1))>.4)[0]
    lo=[max(i[0]-3,0) for i in (idx,idy,idz)]; hi=[i[-1]+4 for i in (idx,idy,idz)]
    q=np.pad(f[lo[0]:hi[0],lo[1]:hi[1],lo[2]:hi[2]].astype(np.float32),3); q=ndi.gaussian_filter(q,sig)
    lab,n=ndi.label(q>.5); 
    if n>1:
        sz=ndi.sum_labels(np.ones_like(lab),lab,range(1,n+1)); keep=sz>(mn if mn else max(60/VX**3,.002*sz.max())); log(name,'loose bits dropped:',int((~keep).sum()),'kept',int(keep.sum())); q[~np.isin(lab,np.where(keep)[0]+1)&(q>.5)]=0
    q=np.where(np.abs(q-.5)<.012,np.where(q>.5,.512,.488),q).astype('f4')
    V,F,_,_=marching_cubes(q,.5); V=(V-3+np.array(lo))*g.vx+g.lo; m=trimesh.Trimesh(V,F[:,::-1],process=True); 
    if m.volume<0: m.invert()
    return m
def stage1():
    o=pickle.load(open('/tmp/w/parts.pkl','rb')); top=o['scarf'][0][:,2].max(); bot=1.0-3.0/2.65          # 3 mm sits in the base pocket
    s=TOP/(top-bot); log('scale mm per cm',round(s,4))
    P=lambda k:((o[k][0]-[0,0,bot])*s,o[k][1])
    allv=np.concatenate([P(k)[0] for k in ('cloak','dress','scarf','gown','hair_b')]); lo=allv.min(0)-3; lo[2]=0-g0; g=Grid(lo,allv.max(0)+3); log('grid',g.n,'size',(allv.max(0)-allv.min(0)).round(1))
    c={k:g.cover(*P(k)) for k in ('cloak','dress','scarf','gown')}; log('covers')
    c['skin']=np.maximum(g.cover(*P('skin_m')),g.cover(*P('hair_m'))); c['bskin']=np.maximum(g.cover(*P('skin_b')),g.cover(*P('hair_b'))); c['hands']=g.cover(*P('mhands')); c['bhand']=g.cover(*P('bhand')); c['bfeet']=g.cover(*P('bfeet')); log('skins')
    for k in c: c[k]=(c[k]*255).astype('u1')
    np.savez('/tmp/w/cov.npz',lo=g.lo,vx=g.vx,s=s,bot=bot,**c); log('saved')
g0=1.0
if __name__=='__main__' and sys.argv[1]=='1': stage1()
