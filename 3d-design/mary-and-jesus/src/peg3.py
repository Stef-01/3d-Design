import pickle,numpy as np,manifold3d as mf,trimesh
src=open('/tmp/w/pegs.py').read(); D=pickle.load(open('/tmp/w/final.pkl','rb')); B,F=D['body'],D['fine']
exec(src[src.index("; M=lambda")+2:src.index("H={k")])
g=M(B['gown'])
for k in ('jesus_foot_L','jesus_foot_R'):
    m=F[k]['meta']; p=np.array(m['p'])+[0,0,17.]; u=np.array(m['a']); r=3.0
    F[k]['skin']=back(M(F[k]['skin'])+cyl(p-u*5,p+u*3,r)); g=g-cyl(p-u*5.8,p+u*3.2,r+.16)
ps=g.decompose(); print([round(x.volume(),1) for x in ps]); g=max(ps,key=lambda x:x.volume()); B['gown']=back(g)
print([round((M(F[k]['skin'])^g).volume(),3) for k in('jesus_foot_L','jesus_foot_R')]); pickle.dump(D,open('/tmp/w/final.pkl','wb'))
