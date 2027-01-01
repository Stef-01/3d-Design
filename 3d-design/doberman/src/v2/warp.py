import sys; sys.path.insert(0,'/tmp/w2')
import numpy as np, trimesh, cv2, sil, json
from scipy.interpolate import RBFInterpolator
from scipy.ndimage import uniform_filter1d, map_coordinates
R=np.load('/tmp/w2/ref_mask.npy'); O=np.load(sys.argv[3] if len(sys.argv)>3 else '/tmp/w2/orig_mask.npy')
def contour(m):
    cs,_=cv2.findContours(m.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    c=max(cs,key=len)[:,0,:].astype(float)  # px (x,y)
    x,z=sil.px2mm(c[:,0],c[:,1]); return np.c_[x,z]
def resample(c,n):
    c=np.vstack([c,c[:1]]); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]
    t=np.linspace(0,L[-1],n,endpoint=False)
    return np.c_[np.interp(t,L,c[:,0]),np.interp(t,L,c[:,1])]
co=resample(contour(O),1400)
# normals (outward): rotate tangent, check direction with mask
tng=np.roll(co,-3,0)-np.roll(co,3,0); tng/=np.linalg.norm(tng,axis=1,keepdims=True)
nrm=np.c_[tng[:,1],-tng[:,0]]
RF=R.astype(float); OF=O.astype(float)
def inside(mask,p):
    p=np.atleast_2d(p); px,py=sil.mm2px(p[:,0],p[:,1])
    M=RF if mask is R else OF
    r=map_coordinates(M,[py,px],order=0,mode='constant')>0.5
    return r
# make outward
test=inside(O,co+nrm*1.0); nrm[test]*=-1 if test.mean()>0.5 else 1
if inside(O,co+nrm*1.0).mean()>0.5: nrm*=-1
MAXT=float(sys.argv[1]) if len(sys.argv)>1 else 14.0
ts=np.arange(0,MAXT,0.1)
tgt=co.copy(); found=np.zeros(len(co),bool)
for i,(p,n) in enumerate(zip(co,nrm)):
    ins=inside(R,p)[0]
    if ins:   # move outward until outside
        pts=p+np.outer(ts,n); fl=inside(R,pts); k=np.argmax(~fl)
        if not fl.all(): tgt[i]=pts[k]; found[i]=True
    else:     # move inward until inside
        pts=p-np.outer(ts,n); fl=inside(R,pts); k=np.argmax(fl)
        if fl.any(): tgt[i]=pts[k]; found[i]=True
disp=tgt-co
disp[~found]=0
disp=uniform_filter1d(disp,7,axis=0,mode='wrap')
print('found %d/%d, mean |d| %.2f mm, max %.2f'%(found.sum(),len(co),np.linalg.norm(disp,axis=1).mean(),np.linalg.norm(disp,axis=1).max()))
rbf=RBFInterpolator(co,disp,kernel='thin_plate_spline',smoothing=float(sys.argv[2]) if len(sys.argv)>2 else 5.0)
np.savez('/tmp/w2/warp_data.npz',co=co,disp=disp)
import pickle; pickle.dump(rbf,open(sys.argv[4] if len(sys.argv)>4 else '/tmp/w2/rbf.pkl','wb'))
