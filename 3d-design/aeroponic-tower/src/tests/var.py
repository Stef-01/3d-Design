import sys; sys.path.insert(0,'/mnt/project-files/3d-design/aeroponic-tower/src'); from pipe import *
from ins2 import run
i=sys.argv[1]; kw={k:float(v) for k,v in (a.split('=') for a in sys.argv[2:])}; q=geo(**kw); m=pod(q); t=to_tm(print_pose(m)); t.export(f'/tmp/w/s1/v{i}.stl')
nz=t.face_normals[:,2]; c=t.triangles_center[:,2]-t.bounds[0,2]; A=t.area_faces; S=lambda a:round(A[(nz<-np.cos(np.radians(a)))&(nz>-.9995)&(c>.35)].sum())
D=m.decompose(); print([ (round(d.volume(),1),np.round(d.bounding_box(),1).tolist()) for d in D]); print(i,sys.argv[2:],'comps',len(m.decompose()),'g',round(m.volume()*1.28e-3,1),'area flatter than 30/40/45:',S(30),S(40),S(45),'insert:',run(q,q),'| pinned:',run(q,q,2.5),'cup-pod',round((cup_at(q,cup(58,26.,4.5))^m).volume()))
