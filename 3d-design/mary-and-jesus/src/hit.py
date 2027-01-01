import sys; sys.path.insert(0,'/tmp/w'); import scene,ict,feat,trimesh,numpy as np
H=scene.heads(); f=feat.tri(ict.faces('face','back')); a=trimesh.Trimesh(H['m'],f,process=False); b=trimesh.Trimesh(H['b'],f,process=False)
from scipy.spatial import cKDTree
va=H['m'][:11248];vb=H['b'][:11248]; d,i=cKDTree(va).query(vb); j=d.argmin(); print('closest gap',d.min().round(2),'at',vb[j].round(1),'depth inside m:',(((vb-va[i])*feat.vnorm(H['m'],f)[i]).sum(1)[d<2]).min().round(2) if (d<2).any() else None); print({k:{s:np.round(x,0) for s,x in H[k].items()} for k in('gm','gb')},'eyes',np.linalg.norm(H['cm']-H['cb']).round(1))
