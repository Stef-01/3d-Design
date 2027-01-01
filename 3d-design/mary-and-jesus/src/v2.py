"""after the review: stronger hand peg and ankle, feet clear the gown, Mary's hair clears her face"""
import trim, pickle, numpy as np
from trim import M,back,clear,mf,trimesh
src=open('/tmp/w/pegs.py').read(); exec(src[src.index("def cyl"):src.index("H={k")])
import trim as T0
D=pickle.load(open('/tmp/w/final_v1.pkl','rb')); trim.D=D; trim.B=D['body']; trim.F=D['fine']; B,F=D['body'],D['fine']; g=M(B['gown'])
from trimesh.ray.ray_pyembree import RayMeshIntersector as R
def wall(p,u,ts=(.8,2.5,4.5)):
    I=R(filled); a=np.cross(u,[0,0,1]); a/=np.linalg.norm(a); b=np.cross(u,a); out=[]
    for t in ts:
        o=p-u*t; d=[a*np.cos(q)+b*np.sin(q) for q in np.linspace(0,2*np.pi,32,endpoint=False)]; l,i,_=I.intersects_location([o]*32,d,multiple_hits=False); out.append(np.linalg.norm(l-o,axis=1).min())
    return min(out)
# left ankle: solid round core all the way up into the foot
m=F['jesus_foot_L']['meta']; p=np.array(m['p'])+[0,0,17.]; u=np.array(m['a']); F['jesus_foot_L']['skin']=back(M(F['jesus_foot_L']['skin'])+cyl(p,p+u*13,3.1))
for k in ('jesus_foot_R','jesus_foot_L'):
    f=M(F[k]['skin']); d=np.array(F[k]['meta']['a']); v=g.volume(); ss=[]
    for t in np.arange(0,16,.5):
        for o in ([0,0,0],[.12,0,0],[-.12,0,0],[0,.12,0],[0,-.12,0]): ss.append(f.translate(tuple(d*t+np.array(o))))
    g=g-mf.Manifold.batch_boolean(ss,mf.OpType.Add); print(k,'gown cut mm3',round(v-g.volume(),1))
ps=g.decompose(); print('gown bits',[round(x.volume(),1) for x in ps][:5]); B['gown']=back(max(ps,key=lambda x:x.volume()))
d0=np.array(F['mary_face']['meta']['R'])@np.array([0,-1.,0]); k,x=clear('mary_hair',[M(F['mary_face']['all'])],-d0,26,.08); F[k].update(x)
pickle.dump(D,open('/tmp/w/final.pkl','wb')); print('saved')
