import pickle,numpy as np,trimesh,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
F=pickle.load(open('/tmp/w/final_v2.pkl','rb'))['fine']; H=pickle.load(open('/tmp/w/heads2.pkl','rb')); m0=F['jesus_head']['meta']; ax=np.array(m0['ax'],float); ax/=np.linalg.norm(ax); nc=np.array(m0['nc'])+[0,0,17.]
for k in ('jesus_head','jesus_hair'):
    for n,X in (('old',F),('new',H)): print(k,n,{c:(round(m.volume),m.is_watertight) for c,m in X[k].items() if c!='meta'},[m for c,m in X[k].items() if c=='meta'][0].get('d'))
a=np.cross(ax,[0,1,0]); a/=np.linalg.norm(a); b=np.cross(ax,a); fig,A=plt.subplots(2,5,figsize=(20,8))
for e,dz in zip(A.flat,(-6,-2,0,1.5,3,5,8,12,18,26)):
    for m,c in ((F['jesus_head']['all'],'r'),(F['jesus_hair']['hair'],'orange'),(H['jesus_head']['all'],'k'),(H['jesus_hair']['hair'],'c')):
        s=m.section(plane_origin=nc+ax*dz,plane_normal=ax)
        if s is None: continue
        for d in s.discrete: q=d-nc; e.plot(q@a,q@b,c,lw=1)
    e.set_title(dz); e.set_aspect('equal')
plt.tight_layout(); plt.savefig('/tmp/w/o/nv.png',dpi=60)
