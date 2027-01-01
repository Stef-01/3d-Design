import pickle,numpy as np,trimesh,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
D=pickle.load(open('/tmp/w/final_v2.pkl','rb')); F=D['fine']; m0=F['jesus_head']['meta']; ax=np.array(m0['ax'],float); ax/=np.linalg.norm(ax); nc=np.array(m0['nc'])+[0,0,17.]
print('ax',ax.round(2),'nc',nc.round(1)); a=np.cross(ax,[0,1,0]); a/=np.linalg.norm(a); b=np.cross(ax,a)
fig,A=plt.subplots(2,4,figsize=(16,8)); 
for e,dz in zip(A.flat,(-6,-4,-2,0,1.5,3,5,8)):
    for m,c in ((F['jesus_head']['all'],'r'),(D['body']['gown'],'b'),(F['jesus_hair']['hair'],'orange'),(D['body']['gold'],'gold')):
        s=m.section(plane_origin=nc+ax*dz,plane_normal=ax)
        if s is None: continue
        for d in s.discrete: q=d-nc; e.plot(q@a,q@b,c,lw=1)
    e.plot(0,0,'k+'); e.set_title(dz); e.set_aspect('equal'); e.set_xlim(-25,25); e.set_ylim(-25,25)
plt.tight_layout(); plt.savefig('/tmp/w/o/nv.png',dpi=60)
