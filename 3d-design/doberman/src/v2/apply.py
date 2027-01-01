import sys; sys.path.insert(0,'/tmp/w2')
import numpy as np, trimesh, pickle, sil
from PIL import Image
src,dst=sys.argv[1],sys.argv[2]; ys=float(sys.argv[3]) if len(sys.argv)>3 else 1.0
rbfs=[pickle.load(open(p,'rb')) for p in sys.argv[4:]] or [pickle.load(open('/tmp/w2/rbf.pkl','rb'))]
m=trimesh.load(src)
V=m.vertices.copy()
for rbf in rbfs:
    P=V[:,[0,2]]; h=0.5
    d=rbf(P)
    # jacobian by finite differences
    dx=(rbf(P+[h,0])-rbf(P-[h,0]))/(2*h); dz=(rbf(P+[0,h])-rbf(P-[0,h]))/(2*h)
    J11=1+dx[:,0]; J21=dx[:,1]; J12=dz[:,0]; J22=1+dz[:,1]
    det=J11*J22-J12*J21
    print('det min %.3f max %.3f'%(det.min(),det.max()))
    s=np.clip(np.sqrt(np.clip(det,1e-3,None)),0.85,1.5)
    V[:,0]+=d[:,0]; V[:,2]+=d[:,1]
    V[:,1]*= 1+ys*(s-1)
m.vertices=V
print('watertight',m.is_watertight,'volume',m.volume,'extents',m.extents.round(1))
m.export(dst)
R=np.load('/tmp/w2/ref_mask.npy'); M=sil.mesh_mask(m,R.shape)
print('IoU with reference: %.4f'%((R&M).sum()/(R|M).sum()))
ov=np.full(R.shape+(3,),255,np.uint8); ov[R]=[230,120,40]; ov[M]=[60,90,200]; ov[R&M]=[90,90,90]
Image.fromarray(ov).save(dst.replace('.stl','_overlay.png'))
np.save(dst.replace('.stl','_mask.npy'),M)
