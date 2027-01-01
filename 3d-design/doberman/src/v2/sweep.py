import numpy as np, trimesh, sys
sys.path.insert(0,'/tmp/w2'); import sil
from scipy.interpolate import RBFInterpolator
d=np.load('warp_data.npz'); co,disp=d['co'],d['disp']
m=trimesh.load('/tmp/work/orig_fixed.ply'); P=m.vertices[:,[0,2]]
R=np.load('ref_mask.npy')
for sm in [float(a) for a in sys.argv[1:]]:
    rbf=RBFInterpolator(co,disp,kernel='thin_plate_spline',smoothing=sm); h=0.5
    dx=(rbf(P+[h,0])-rbf(P-[h,0]))/(2*h); dz=(rbf(P+[0,h])-rbf(P-[0,h]))/(2*h)
    det=(1+dx[:,0])*(1+dz[:,1])-dz[:,0]*dx[:,1]
    mm=m.copy(); dd=rbf(P); mm.vertices[:,0]+=dd[:,0]; mm.vertices[:,2]+=dd[:,1]
    M=sil.mesh_mask(mm,R.shape)
    print('smooth',sm,'det min %.3f  n<0.3: %d  IoU %.4f'%(det.min(),(det<0.3).sum(),(R&M).sum()/(R|M).sum()))
