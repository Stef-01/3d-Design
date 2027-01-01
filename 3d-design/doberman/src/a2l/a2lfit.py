import trimesh, numpy as np, json, sys
from scipy.spatial import ConvexHull
from scipy import ndimage
from PIL import Image, ImageDraw
m=trimesh.load(sys.argv[1]); m.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[1,0,0]))
import fast_simplification
v,f=fast_simplification.simplify(m.vertices.astype(np.float32),m.faces.astype(np.int64),target_reduction=0.9)
P=v[:,:2]; Hh=P[ConvexHull(P).vertices]
BX,BY,EDGE,BRIM,TW=330,320,5,8,40
def footprint(s,a):
    R=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]); Q=(P*s)@R.T; HQ=(Hh*s)@R.T
    off=HQ.min(0); w,h=np.ptp(HQ,0); Q=Q-off+[(BX-w)/2,(BY-h)/2]
    img=Image.new('L',(BX,BY),0); d=ImageDraw.Draw(img)
    for tri in f: d.polygon([tuple(Q[i]) for i in tri],fill=255)
    return np.asarray(img)>0, w, h, Q
best=None
for s in np.arange(0.95,0.80,-0.005):
    for ad in np.arange(120,160,0.5):
        a=np.radians(ad); R=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]); w,h=np.ptp((Hh*s)@R.T,0)
        if w>BX-2*(EDGE+BRIM) or h>BY-2*(EDGE+BRIM): continue
        fp,w,h,Q=footprint(s,a)
        blocked=ndimage.binary_dilation(fp,iterations=BRIM)
        blocked[:EDGE,:]=blocked[-EDGE:,:]=True; blocked[:,:EDGE]=blocked[:,-EDGE:]=True
        free=~blocked
        # a TW x TW free square exists?
        ok=ndimage.minimum_filter(free.astype(np.uint8),size=TW)>0
        if ok.any():
            yy,xx=np.where(ok); best=dict(scale=round(float(s),3),angle=float(ad),footprint=[round(float(w),1),round(float(h),1)],tower_centre=[int(xx[0]),int(yy[0])],length_mm=round(419.4*float(s),1)); break
    if best: break
print(json.dumps(best))
