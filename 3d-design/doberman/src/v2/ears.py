import numpy as np, trimesh, sys
o=trimesh.load('/tmp/work/orig_fixed.ply'); w=trimesh.load(sys.argv[1])
V0=o.vertices; V=w.vertices.copy()
SLIM=float(sys.argv[3]) if len(sys.argv)>3 else 0.35
targets={1:(-115.7,132.9),-1:(-107.4,134.9)}
for s,(tx,tz) in targets.items():
    sel=(V0[:,2]>108)&(V0[:,0]>-122)&(V0[:,0]<-93)&(np.sign(V0[:,1])==s)
    idx=np.where(sel)[0]; tip=idx[np.argmax(V0[idx,2])]
    z0=V0[idx,2]; base=109.0
    t=np.clip((z0-base)/(V0[tip,2]-base),0,1)
    wgt=t**1.0*(t>0)
    # smooth start
    wgt=np.where(t<0.25, (t/0.25)**2*0.25, t)
    dx=tx-V[tip,0]; dz=tz-V[tip,2]
    V[idx,0]+=wgt*dx; V[idx,2]+=wgt*dz
    # slim the ear: pull x toward the base->tip axis
    bsel=idx[(z0>109)&(z0<111.5)]; bx,bz=V[bsel,0].mean(),V[bsel,2].mean()
    tx_,tz_=V[tip,0],V[tip,2]
    a=(V[idx,2]-bz)/(tz_-bz); ax=bx+a*(tx_-bx)
    k=1-SLIM*np.clip(t,0,1)**0.7
    V[idx,0]=ax+(V[idx,0]-ax)*np.where(t>0,k,1)
w.vertices=V; w.export(sys.argv[2]); print('watertight',w.is_watertight)
