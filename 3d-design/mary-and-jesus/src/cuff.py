import pickle,numpy as np,manifold3d as mf,trimesh
src=open('/tmp/w/pegs.py').read(); D=pickle.load(open('/tmp/w/final.pkl','rb')); B,F=D['body'],D['fine']
exec(src[src.index("; M=lambda")+2:src.index("H={k")])
r=M(B['rust_upper']); m=F['mary_left_hand']['meta']; p=np.array(m['p'])+[0,0,17.]; u=np.array(m['a']); v=r.volume(); r=r-cyl(p-u*7.8,p+u*24.,2.66); r=max(r.decompose(),key=lambda x:x.volume()); print('cut mm3',round(v-r.volume(),1)); B['rust_upper']=back(r)
h=M(F['mary_left_hand']['skin']); print([round((h.translate(tuple(u*t))^r).volume(),2) for t in(0,2,5,8,12,16,20)]); pickle.dump(D,open('/tmp/w/final.pkl','wb'))
