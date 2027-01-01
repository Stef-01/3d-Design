from split3 import *
D=pickle.load(open('final.pkl','rb')); m=D['fine']['mary_face']['all']; sk=trimesh.Trimesh(W(o['skin_m'][0])+[0,0,17],feat.tri(o['skin_m'][1]) if o['skin_m'][1].shape[1]==4 else o['skin_m'][1],process=False)
from trimesh.ray.ray_pyembree import RayMeshIntersector as R_
c=np.array([27.,-27.3,409.35]); a=np.radians(20); d=np.array([np.sin(a),-np.cos(a),0]); right=np.array([np.cos(a),np.sin(a),0])
for up in (0.5,-1.5):
  for u in np.arange(-1,7,.8):
    O=c+right*u+[0,0,up]+d*60; r=[]
    for M_ in (m,sk):
        l,_,t=R_(M_).intersects_location([O],[-d],multiple_hits=True); dd=np.sort(np.linalg.norm(l-O,axis=1))[:4].round(2); r.append(dd.tolist())
    print(round(up,1),round(u,1),r)
