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
# text outline
fp=FontProperties(family='DejaVu Sans',weight='bold')
tp=TextPath((0,0),TEXT,size=10,prop=fp)
capH=TextPath((0,0),'B',size=10,prop=fp).get_extents().height
polys=[p for p in tp.to_polygons() if len(p)>2]
allp=np.vstack(polys); bb=(allp.min(0),allp.max(0))
k=CAP/capH
cs_polys=[]
for p in polys:
    q=(p-[ (bb[0][0]+bb[1][0])/2, (bb[0][1]+bb[1][1])/2 ])*k
    # (u,v) -> model (x=u+CX, y=-v); reverse order keeps winding consistent after the y flip
    q=np.c_[q[:,0]+CX, -q[:,1]][::-1]
    cs_polys.append(q)
from shapely.geometry import Polygon, MultiPolygon
from shapely.geometry.polygon import orient
acc=None
for q in cs_polys:
    pg=Polygon(q).buffer(0)
    acc=pg if acc is None else acc.symmetric_difference(pg)
geoms=list(acc.geoms) if isinstance(acc,MultiPolygon) else [acc]
contours=[]
for g in geoms:
    g=orient(g,1.0)
    contours.append(np.array(g.exterior.coords)[:-1])
    for i in g.interiors: contours.append(np.array(i.coords)[:-1])
cs=mf.CrossSection(contours)
w,h=np.ptp(np.vstack(cs_polys),0); print('text box %.1f x %.1f mm, cap %.1f, depth %.2f'%(w,h,CAP,DEPTH))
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
