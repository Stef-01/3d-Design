"""Jesus's head: solid inside, a full neck under it and a thick neck peg into the gown"""
import pickle,numpy as np
import trim
from trim import M,back,clear,mf,trimesh
src=open('/tmp/w/pegs.py').read(); exec(src[src.index("def cyl"):src.index("H={k")])
D=pickle.load(open('/tmp/w/final_v2.pkl','rb')); N=pickle.load(open('/tmp/w/heads2.pkl','rb')); trim.D=D; trim.B=B=D['body']; trim.F=F=D['fine']
m0=dict(F['jesus_head']['meta']); 
for k in ('jesus_head','jesus_hair'): F[k]=N[k]
F['jesus_head']['meta']=m0
ax=np.array(m0['ax'],float); ax/=np.linalg.norm(ax); nc=np.array(m0['nc'])+[0,0,17.]; g=M(B['gown'])
R=5.0
neck=cyl(nc-ax*.3,nc+ax*9,9.2)+cyl(nc-ax*8.2,nc+ax*1,R)
hd=np.array(F['jesus_hair']['meta']['d'],float); hr=M(F['jesus_hair']['hair'])
grow=mf.Manifold.batch_boolean([hr.translate(tuple(np.array(o)*.12+hd*t)) for t in (0,.5,1,2,3,4,6,8) for o in ([0,0,0],[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1])],mf.OpType.Add)
neck=neck-grow
hole=cyl(nc-ax*9.2,nc+ax*.6,R+.16); g2=g-hole; ps=g2.decompose(); print('gown cut',round(g.volume()-g2.volume()),'bits',[round(x.volume(),1) for x in ps][:4]); g=max(ps,key=lambda x:x.volume()); B['gown']=back(g)
up=mf.Manifold.batch_boolean([g.translate(tuple(-ax*t+np.array(o)*.1)) for t in (0,.5,1,2,3) for o in ([0,0,0],[1,0,0],[-1,0,0],[0,1,0],[0,-1,0])],mf.OpType.Add)
inl=mf.Manifold.batch_boolean([M(F['jesus_head'][k]) for k in ('lips','white','dark')],mf.OpType.Add)
for k in ('skin','all'):
    h=M(F['jesus_head'][k]); v=h.volume(); h=h+(neck-inl); h=h-up; ps=h.decompose(); h=max(ps,key=lambda x:x.volume()); F['jesus_head'][k]=back(h); print(k,round(v),'->',round(h.volume()),'bits',len(ps),'closed',F['jesus_head'][k].is_watertight,'touch gown',round((h^g).volume(),3),'hair',round((h^hr).volume(),3))
k,x=clear('jesus_hand',[M(B['gold'])],(0,-1,1),8,.1); F[k].update(x)
pickle.dump(D,open('/tmp/w/final.pkl','wb')); print('saved')
