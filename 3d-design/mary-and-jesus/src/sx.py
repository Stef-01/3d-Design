import sys,numpy as np,zipfile; sys.path.insert(0,'/mnt/project-files/skills/3d-design'); import trimesh, manifold3d as mf
import pickle; D=pickle.load(open('/tmp/w/final.pkl','rb')); import pymeshlab
def si(m):
    ms=pymeshlab.MeshSet(); ms.add_mesh(pymeshlab.Mesh(np.asarray(m.vertices,float),np.asarray(m.faces))); ms.compute_selection_by_self_intersections_per_face(); return ms.current_mesh().selected_face_number()
print('test',si(D['test']))
for k,m in D['body'].items(): print(k,si(m),flush=True)
