"""a real neck peg for Jesus's head, and clean meshes"""
import pickle,numpy as np
import trim
from trim import M,back,clear,mf,trimesh
src=open('/tmp/w/pegs.py').read(); exec(src[src.index("def cyl"):src.index("H={k")])
D=pickle.load(open('/tmp/w/final_v2.pkl','rb')); trim.D=D; trim.B=D['body']; trim.F=F=D['fine']; B=D['body']; m0=F['jesus_head']['meta']; ax=np.array(m0['ax'],float); ax/=np.linalg.norm(ax); nc=np.array(m0['nc'])+[0,0,17.]
H=M(F['jesus_head']['all']); g=M(B['gown']); 
c=nc.copy()
r=3.4; peg=cyl(c-ax*8,c+ax*6,r); hole=cyl(c-ax*8.8,c+ax*.6,r+.16); out=(peg-H)^mf.Manifold.cube((400,400,400),True).translate(tuple(c)).trim_by_plane(tuple(ax),float(ax@c)+.6); print('peg showing above the collar mm3',round(out.volume(),2))
for k in ('skin','all'): h=M(F['jesus_head'][k])+peg; F['jesus_head'][k]=back(max(h.decompose(),key=lambda x:x.volume()))
v=g.volume(); g=g-hole; ps=g.decompose(); print('gown',round(v-g.volume()),'bits',[round(x.volume(),1) for x in ps][:4],'touch',round((g^M(F['jesus_head']['all'])).volume(),3)); g=max(ps,key=lambda x:x.volume()); B['gown']=back(g)
from trimesh.ray.ray_pyembree import RayMeshIntersector as R
I=R(B['gown']); a=np.cross(ax,[0,1,0]); a/=np.linalg.norm(a); b=np.cross(ax,a)
for t in (2,5,8):
    w=[]
    for q in np.linspace(0,2*np.pi,32,endpoint=False):
        o=c-ax*t; l,_,_=I.intersects_location([o],[a*np.cos(q)+b*np.sin(q)],multiple_hits=True); k=np.sort(np.linalg.norm(l-o,axis=1)); w.append(k[1]-k[0] if len(k)>1 else 0)
    print('gown wall round the neck peg',t,'mm down: thinnest',round(min(w),2))
k,x=clear('jesus_hand',[M(B['gold'])],(0,-1,1),8,.1); F[k].update(x)
pickle.dump(D,open('/tmp/w/final.pkl','wb')); print('saved')
