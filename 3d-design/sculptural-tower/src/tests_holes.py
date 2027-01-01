import sys,os,json
sys.path.insert(0,'/mnt/project-files/3d-design/sculptural-tower/src')
import tests_water as T, water_model as wm, numpy as np
from parts import hole_xy
XY=hole_xy();H=T.H
C,lv=T.cand(4)
D=T.D
for nm,idx in {'48':list(range(48)),'36':[i for i in range(48) if i%8 not in(1,6)],'24':[i for i in range(48) if i%8 in(0,2,5,7)],'24b':[i for i in range(48) if i%8 in(1,3,4,6)],'12':[i for i in range(48) if i%8 in(2,5)]}.items():
    P=XY[idx]
    C['emit']=lambda m,rng:(lambda h:np.c_[h,np.full(m,4*H+D['bot']-.5)])(P[rng.integers(0,len(P),m)])
    for tilt in(0.,2.):
        for gr in(False,True):
            r,h,_,_=wm.run('s','top',tilt,False,gr,n=600,C=C,diag=True)
            print(nm,tilt,'grown' if gr else 'seedling','cv',r['cv'],'worst',r['worst'],'dry',r['dry'],'out',r['outside_pct'],flush=True)
