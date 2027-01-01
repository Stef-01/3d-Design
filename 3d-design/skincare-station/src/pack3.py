import os,sys,numpy as np,itertools; sys.path.insert(0,'/mnt/project-files/3d-design/skincare-station/src')
import station as st, station2 as s2
from scipy.signal import fftconvolve
from shapely import contains_xy
from scipy.ndimage import binary_dilation
D,P=s2.build(); R=1.0
def mask(m,deg):
    m=m.rotate((0,0,deg)); p=st.tm(m); 
    from shapely.ops import unary_union
    q=m.project(); ps=[np.array(c) for c in q.to_polygons()]; b=m.bounding_box()
    w,h=b[3]-b[0],b[4]-b[1]; X,Y=np.meshgrid(np.arange(.5,w+R,R)+b[0],np.arange(.5,h+R,R)+b[1]); from matplotlib.path import Path
    M=np.zeros(X.shape,int)
    for c in ps: M^=Path(c).contains_points(np.c_[X.ravel(),Y.ravel()]).reshape(X.shape).astype(int)
    return M.astype(bool)
W,H,G,E=330,320,3,3
parts={'cradle':P['cradle'],'bar_front':P['bar_front'],'bar_back':P['bar_back'],'lid':P['weight_lid'].rotate((180,0,0)),'tray':P['tray'],'jar_ring':P['jar_ring'],'sleeve':P['spray_sleeve'],'key':P['weight_key']}
MS={(n,d):mask(m,d) for n,m in parts.items() for d in (0,90,180,270)}
disk=np.hypot(*np.mgrid[-G:G+1,-G:G+1])<=G
def place(occ,M,pref):
    big=binary_dilation(np.pad(M,G),disk)
    free=fftconvolve(occ.astype(float),big[::-1,::-1].astype(float),'full')
    h,w=M.shape; best=None
    Ys,Xs=np.mgrid[E:H-E-h+1,E:W-E-w+1]
    if Ys.size==0: return None
    V=free[Ys-G+big.shape[0]-1, Xs-G+big.shape[1]-1]<.5
    if not V.any(): return None
    c={'bl':Ys*1000+Xs,'tl':-Ys*1000+Xs,'lb':Xs*1000+Ys,'rb':-Xs*1000+Ys,'rt':-Xs*1000-Ys,'tr':-Ys*1000-Xs}[pref]
    c=np.where(V,c,1e9); i=np.unravel_index(c.argmin(),c.shape); return Ys[i],Xs[i]
import random; random.seed(1); best=(0,None); import time; t=time.time()
cr=MS['cradle',0]
while time.time()-t<55 and best[0]<7:
    occ=np.zeros((H,W),bool); sol={}
    cd=random.choice((0,90,180,270)); M=MS['cradle',cd]; p=place(occ,M,'bl'); 
    if p is None: continue
    occ[p[0]:p[0]+M.shape[0],p[1]:p[1]+M.shape[1]]|=M; sol['cradle']=(cd,*map(int,p))
    o=['bar_front','lid','bar_back','tray']; random.shuffle(o); o+=['jar_ring','sleeve','key']; n=0
    for k in o:
        d=random.choice((0,90,180,270)); done=False
        for dd in (d,(d+90)%360,(d+180)%360):
            M=MS[k,dd]; p=place(occ,M,random.choice(('bl','tl','lb','rb','rt','tr')))
            if p is not None: occ[p[0]:p[0]+M.shape[0],p[1]:p[1]+M.shape[1]]|=M; sol[k]=(dd,*map(int,p)); n+=1; break
    if n>best[0]: best=(n,sol); print(n,sol,flush=True)
    if n==7: break
import json; json.dump(best[1],open(''+os.path.dirname(os.path.abspath(__file__))+'/pack3.json','w'))
