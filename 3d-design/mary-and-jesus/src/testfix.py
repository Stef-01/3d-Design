"""rebuild the test piece as one clean solid from a 0.2 mm grid"""
from split import *
import split, split4_simp as ss
D=pickle.load(open('/tmp/w/final.pkl','rb')); m=D['test']; split.VX=.2; g=Grid(m.bounds[0]-1,m.bounds[1]+1,.2); c=g.cover(np.asarray(m.vertices,float),m.faces); log('cover',g.n)
b=c>.5; b=ndi.binary_fill_holes(b); f=np.maximum(ndi.gaussian_filter(c,.55),0); f=np.where(ndi.binary_erosion(b,iterations=2),1,f); q=mesh(f,g,'test',.01,2000); print(q.is_watertight,len(q.faces),q.bounds.round(2).tolist())
import manifold3d as mf
a=mf.Manifold(mf.Mesh(q.vertices.astype('f4'),q.faces.astype('u4'))).simplify(.006).trim_by_plane((0,0,1),float(q.bounds[0][2]+.12)); p=max(a.decompose(),key=lambda x:x.volume()); s=p.to_mesh(); D['test']=trimesh.Trimesh(s.vert_properties[:,:3],s.tri_verts,process=False); print(D['test'].is_watertight,len(D['test'].faces),(D['test'].bounds[1]-D['test'].bounds[0]).round(2)); pickle.dump(D,open('/tmp/w/final.pkl','wb')); log('saved')
