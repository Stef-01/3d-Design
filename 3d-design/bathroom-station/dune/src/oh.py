import trimesh, numpy as np, sys; sys.path.insert(0,'.'); import dune as d
for u in ('teeth','shave'):
    t=trimesh.load(f'out/{u}_body.stl'); n=trimesh.load(f'out/{u}_names.stl'); nz=t.face_normals[:,2]; c=t.triangles_center; a=t.area_faces; q=(nz<-np.cos(np.radians(30)))&(c[:,2]>.6)
    from scipy.spatial import cKDTree; near=cKDTree(n.vertices).query(c)[0]<1.0; flat=nz<-.9999
    for lab,m in (('letter sockets',q&near),('flat roofs',q&flat&~near),('rest',q&~near&~flat)):
        print(u,lab,round(a[m].sum()/100,2),'cm2')
        if lab=='rest' and m.any():
            k=np.round(c[m]/12).astype(int); uq,inv=np.unique(k,axis=0,return_inverse=True); ar=np.bincount(inv.ravel(),a[m]); 
            for i in np.argsort(-ar)[:8]: print('    ',(uq[i]*12).tolist(),round(ar[i],1),'mm2')
