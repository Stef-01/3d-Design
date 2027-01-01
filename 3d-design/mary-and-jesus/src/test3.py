"""in one colour the look has to come from shape: brows stand out, irises are cut in"""
import pickle,numpy as np,manifold3d as mf,trimesh
D=pickle.load(open('/tmp/w/final.pkl','rb')); F=D['fine']; M=lambda m:mf.Manifold(mf.Mesh(np.asarray(m.vertices,'f4'),np.asarray(m.faces,'u4'))); t=M(D['test']); v=t.volume(); S=mf.Manifold.sphere(.32,8)
for k in ('mary_face','jesus_head'):
    R=np.array(F[k]['meta']['R']); ps=[p for p in M(F[k]['dark']).decompose() if p.volume()>.8]; ps=sorted(ps,key=lambda p:np.array(p.bounding_box())[[2,5]].mean()); info=[]
    for p in ps:
        b=np.array(p.bounding_box()); c=(b[:3]+b[3:])/2; q=p.to_mesh().vert_properties[:,:3]@R; ext=np.ptp(q,0); info.append((round(p.volume(),1),ext.round(1).tolist()))
        if ext[0]>5.5: # brow
            m=p.simplify(.05); t=t+mf.Manifold.minkowski_sum(m,S) if hasattr(m,'minkowski_sum') else t+m
        else: t=t-p.translate(tuple(R@np.array([0,-.3,0]))) - p
    print(k,info)
p=max(t.decompose(),key=lambda x:x.volume()); s=p.to_mesh(); D['test']=trimesh.Trimesh(s.vert_properties[:,:3],s.tri_verts,process=False); print(D['test'].is_watertight,round(v),round(p.volume())); pickle.dump(D,open('/tmp/w/final.pkl','wb'))
