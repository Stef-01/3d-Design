import pickle,manifold3d as mf,numpy as np
D=pickle.load(open('/tmp/w/final.pkl','rb')); B=D['body']; M=lambda m:mf.Manifold(mf.Mesh(m.vertices.astype('f4'),m.faces.astype('u4')))
x=M(B['base'])^M(B['blue_lower'])
for p in sorted(x.decompose(),key=lambda p:-p.volume())[:6]: print(round(p.volume(),1),np.round(p.bounding_box(),1))
print(B['blue_lower'].bounds.round(2),B['rust_lower'].bounds.round(2))
