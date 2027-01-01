import sys; sys.path.insert(0,'/tmp/w2')
import numpy as np, trimesh, sil
from scipy.ndimage import map_coordinates, gaussian_filter
src,dst=sys.argv[1],sys.argv[2]; A=float(sys.argv[3]); floppy=len(sys.argv)>4 and sys.argv[4]=='floppy'
h=np.load('/tmp/w2/relief_raw.npy')
hn=np.clip(h/42.0,-1,1)
# no relief on the hook
H=np.ones_like(hn); H[55:470,730:1075]=0; H[470:500,860:940]=0
H=gaussian_filter(H,4); hn=hn*H
m=trimesh.load(src)
m=m.subdivide() if len(m.faces)<300000 else m
V=m.vertices; N=m.vertex_normals
px,py=sil.mm2px(V[:,0],V[:,2])
val=map_coordinates(hn,[py,px],order=1,mode='constant')
w=np.clip((np.abs(N[:,1])-0.25)/0.55,0,1)**1.2
if floppy:
    keep=~(((V[:,0]<-95)&(V[:,0]>-130)&(V[:,2]>105)) | ((V[:,0]>85)&(V[:,2]>62)))
    w=w*keep
d=A*val*w
m.vertices=V+N*d[:,None]
print('faces',len(m.faces),'watertight',m.is_watertight,'disp range %.2f..%.2f'%(d.min(),d.max()))
m.export(dst)
