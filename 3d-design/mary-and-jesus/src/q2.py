import pickle,numpy as np,manifold3d as mf
D=pickle.load(open('/tmp/w/final.pkl','rb')); B,F=D['body'],D['fine']; M=lambda m:mf.Manifold(mf.Mesh(m.vertices.astype('f4'),m.faces.astype('u4'))); g=lambda k:M(F[k]['all'] if 'all' in F[k] else F[k][[c for c in F[k] if c!='meta'][0]])
a=g('mary_right_hand'); O={k:M(B[k]) for k in('gown','rust_upper','gold','blue_upper')}; O.update({k:g(k) for k in('jesus_hand','jesus_head')})
for d in ((.2,-1,.6),(0,-1,.3),(.2,-1,0),(.3,-1,.3),(-.1,-1,.6)):
    u=np.array(d)/np.linalg.norm(d); print(d,{t:{k:round((a.translate(tuple(u*t))^p).volume(),1) for k,p in O.items() if (a.translate(tuple(u*t))^p).volume()>.05} for t in(2,4,6,8,10)})
