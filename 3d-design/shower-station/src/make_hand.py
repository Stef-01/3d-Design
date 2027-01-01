import numpy as np,trimesh
V=[];F=[];g=''
for l in open('mh.obj'):
    if l[:2]=='v ':V.append([float(a) for a in l.split()[1:4]])
    elif l[:2]=='g ':g=l.split()[1]
    elif l[:2]=='f ' and g=='body':
        i=[int(a.split('/')[0])-1 for a in l.split()[1:]];F.append(i[:3]);
        if len(i)==4:F.append([i[0],i[2],i[3]])
V=np.array(V)*100; m=trimesh.Trimesh(V,F,process=True);print(m.bounds)
xm=m.bounds[1][0]; k=m.vertices[:,0]>xm-300; h=m.submesh([np.where(k[m.faces].all(1))[0]],append=True)
print(h.bounds, len(h.vertices)); h.export('hand_raw.stl')
k=m.vertices[:,0]>300; h=m.submesh([np.where(k[m.faces].all(1))[0]],append=True)
c=max(h.split(only_watertight=False),key=lambda q:q.vertices[:,0].max()); P=c.vertices; print('arm',c.bounds,len(P))
tip=P[P[:,0].argmax()]; ctr=P.mean(0); 
# axis of forearm/hand by PCA
u,s,vt=np.linalg.svd(P-ctr,full_matrices=False); print(s,vt)
ax=vt[0]*np.sign(np.dot(vt[0],tip-ctr)); t=P@ax; T=t.max(); keep=t>T-260
h=c.submesh([np.where(keep[c.faces].all(1))[0]],append=True); P=h.vertices
hand=P[P@ax>T-170]; q=hand-hand.mean(0); u,s,vt=np.linalg.svd(q-np.outer(q@ax,ax),full_matrices=False); side=vt[0]; nrm=np.cross(ax,side)
# frame: x=side, y=ax, z=normal
R=np.vstack([side,ax,nrm]); Q=(P-hand.mean(0))@R.T; Q[:,1]-=Q[:,1].max(); print('hand frame',Q.min(0),Q.max(0),np.linalg.det(R))
h.vertices=Q; h.export('hand_raw.stl'); 
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
f,a=plt.subplots(1,3,figsize=(15,6))
for b,(i,j) in zip(a,[(0,1),(2,1),(0,2)]): b.triplot(Q[:,i],Q[:,j],h.faces,lw=.3); b.set_aspect('equal'); b.set_xlabel('xyz'[i])
plt.savefig('hand.png',dpi=60)
