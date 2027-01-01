import pickle,numpy as np,manifold3d as mf
D=pickle.load(open('/tmp/w/final.pkl','rb')); B,F=D['body'],D['fine']; M=lambda m:mf.Manifold(mf.Mesh(np.asarray(m.vertices,'f4'),np.asarray(m.faces,'u4'))); a=M(F['mary_left_hand']['skin']); u=F['mary_left_hand']['meta']['a']
O={k:M(B[k]) for k in('gown','rust_upper','rust_lower','blue_lower','blue_upper')}; O.update({k:M(F[k]['skin']) for k in('jesus_foot_L','jesus_foot_R')})
for t in(3,5,8,12,16,22): print(t,{k:(round((a.translate(tuple(np.array(u)*t))^p).volume(),1),np.round((a.translate(tuple(np.array(u)*t))^p).bounding_box(),0).tolist()) for k,p in O.items() if (a.translate(tuple(np.array(u)*t))^p).volume()>.05})
