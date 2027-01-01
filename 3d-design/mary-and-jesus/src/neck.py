import sys; sys.path.insert(0,'/mnt/project-files/skills/3d-design'); import check_design as C, pickle, numpy as np, trimesh, math
D=pickle.load(open('/tmp/w/final.pkl','rb')); F=D['fine']; K=D['cuts']; m0=F['jesus_head']['meta']; ax=np.array(m0['ax'],float); ax/=np.linalg.norm(ax); nc=np.array(m0['nc'])+[0,0,17.]
R=trimesh.geometry.align_vectors(ax,[0,0,1.])[:3,:3]; m=trimesh.Trimesh(np.asarray(F['jesus_head']['all'].vertices)@R.T,F['jesus_head']['all'].faces,process=False); z0=(R@nc)[2]; hi=m.bounds[1][2]; print('low',round(m.bounds[0][2]-z0,1),'high',round(hi-z0,1))
for dz in (-9,-8,-7,-6,-4,-2,0,1,2,4,7,10):
    p=C.polys(m,[z0+dz])[0]
    if p.is_empty: print(dz,'none'); continue
    core=p.buffer(-C.WALL); s=max(3*(hi-z0-dz)*c/max(I-(1-C.INFILL)*C.second_moment(core,th)[0],1e-9) for th in np.arange(0,math.pi,math.pi/8) for I,c in [C.second_moment(p,th)]); print(dz,'mm from the collar: area',round(p.area,1),'stress',round(s,2),'margin',round(14/s,1))
