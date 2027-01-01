import numpy as np, trimesh, manifold3d as mf, sys
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
from scipy.interpolate import RegularGridInterpolator
src,dst=sys.argv[1],sys.argv[2]
TEXT='Biscoff'; CAP=float(sys.argv[3]) if len(sys.argv)>3 else 6.8; DEPTH=float(sys.argv[4]) if len(sys.argv)>4 else 0.82
CX=float(sys.argv[5]) if len(sys.argv)>5 else -45.0
m=trimesh.load(src)
M=mf.Manifold(mf.Mesh(vert_properties=np.asarray(m.vertices,np.float32), tri_verts=np.asarray(m.faces,np.uint32)))
# hook ring
cx,r=2.5,5.55
ring=(mf.Manifold.cylinder(2.6,r,r,64).translate((0,0,0.4))+mf.Manifold.cylinder(0.4,r-0.4,r,64)+mf.Manifold.cylinder(0.4,r,r-0.4,64).translate((0,0,3.0))).translate((cx,0,80.9))
M=M+ring
# text outline from a prepared mask (contours in text mm coords, centred)
import pickle
sys.path.insert(0,'/tmp/w3'); import textgeo as TG
from shapely.geometry import Polygon, MultiPolygon
from shapely.geometry.polygon import orient
key=sys.argv[6]
M2=np.load('/tmp/w3/mask_%s.npy'%key); bnd=list(map(float,open('/tmp/w3/bounds_%s.txt'%key).read().split()))
raw=TG.mask_to_polys(M2,bnd)
acc=None
for q in raw:
    if len(q)<4: continue
    pg=Polygon(q).buffer(0)
    if pg.is_empty: continue
    acc=pg if acc is None else acc.symmetric_difference(pg)
acc=acc.simplify(0.02).buffer(0)
geoms=list(acc.geoms) if isinstance(acc,MultiPolygon) else [acc]
contours=[]
for g in geoms:
    g=orient(g,1.0)
    for ring_ in [g.exterior]+list(g.interiors):
        q=np.array(ring_.coords)[:-1]
        q=np.c_[q[:,0]+CX, -q[:,1]][::-1]   # (u,v)->(x,-y), reversed to keep winding after the flip
        contours.append(q)
w,h=np.ptp(np.vstack(contours),0); print('text box %.1f x %.1f mm, depth %.2f'%(w,h,DEPTH))
cs=mf.CrossSection(contours)
print('cross-section area %.1f mm2'%cs.area())
# underside height map z0(x,y) by rays from below
xs=np.arange(CX-w/2-2,CX+w/2+2.01,0.5); ys=np.arange(-h/2-2,h/2+2.01,0.5)
G=np.zeros((len(xs),len(ys)))
O=np.array([[x,y,-50.0] for x in xs for y in ys]); D=np.tile([0,0,1.0],(len(O),1))
loc,ri,_=m.ray.intersects_location(O,D,multiple_hits=False)
Z=np.full(len(O),np.nan); Z[ri]=loc[:,2]; G=Z.reshape(len(xs),len(ys))
print('underside z range %.2f..%.2f, nan %d'%(np.nanmin(G),np.nanmax(G),np.isnan(G).sum()))
f=RegularGridInterpolator((xs,ys),G)
T=mf.Manifold.extrude(cs,DEPTH+3.0).translate((0,0,-3.0))
T=T.refine_to_length(0.6)
def wz(V):
    V=np.array(V); V[:,2]=V[:,2]+f(V[:,:2]); return V
T=T.warp_batch(wz)
out=M-T
print('status',out.status(),'genus',out.genus())
g=out.to_mesh(); t=trimesh.Trimesh(np.asarray(g.vert_properties)[:,:3],np.asarray(g.tri_verts),process=True)
print('watertight',t.is_watertight,'faces',len(t.faces),'volume %.0f'%t.volume)
t.export(dst)
