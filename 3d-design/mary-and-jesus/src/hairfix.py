from split import *
import split, manifold3d as mf
D=pickle.load(open('/tmp/w/final.pkl','rb'))
def clean(m,vx,tol):
    split.VX=vx; g=Grid(m.bounds[0]-1,m.bounds[1]+1,vx); c=g.cover(np.asarray(m.vertices,float),m.faces); q=mesh(ndi.gaussian_filter(c,.5),g,'c',.01,3000)
    a=mf.Manifold(mf.Mesh(q.vertices.astype('f4'),q.faces.astype('u4'))).simplify(tol); s=max(a.decompose(),key=lambda x:x.volume()).to_mesh(); r=trimesh.Trimesh(s.vert_properties[:,:3],s.tri_verts,process=False); print(round(m.volume),round(r.volume),len(r.faces),r.is_watertight); return r
import sys; k,c_=('jesus_hair','hair') if 'jh' in sys.argv else ('mary_hair','dark'); D['fine'][k][c_]=clean(D['fine'][k][c_],.15,.005)
pickle.dump(D,open('/tmp/w/final.pkl','wb')); 
