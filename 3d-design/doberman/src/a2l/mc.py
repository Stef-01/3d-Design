import numpy as np, trimesh, manifold3d as mf, sys, json
sys.path.insert(0,'/tmp/w3'); import textgeo as TG
from shapely.geometry import Polygon, MultiPolygon
from shapely.geometry.polygon import orient
from scipy.interpolate import RegularGridInterpolator
m=trimesh.load('/tmp/w2/fl2_sleek.stl')
def MF(t): return mf.Manifold(mf.Mesh(vert_properties=np.asarray(t.vertices,np.float32), tri_verts=np.asarray(t.faces,np.uint32)))
def TM(M):
    g=M.to_mesh(); return trimesh.Trimesh(np.asarray(g.vert_properties)[:,:3],np.asarray(g.tri_verts),process=True)
def ray(o,d):
    loc,_,_=m.ray.intersects_location([o],[d],multiple_hits=False); return loc[0] if len(loc) else None
B=MF(m)
cx,r=2.5,5.55
B=B+(mf.Manifold.cylinder(2.6,r,r,64).translate((0,0,0.4))+mf.Manifold.cylinder(0.4,r-0.4,r,64)+mf.Manifold.cylinder(0.4,r,r-0.4,64).translate((0,0,3.0))).translate((cx,0,80.9))
prims=[]
# 1 muzzle and cheeks, below a line from the nose to under the eye
pts=[(x,y,z) for x in (-165,-114) for y in (-22,22) for z in (66, 88 if x<-150 else 95.5)]
prims.append(mf.Manifold.hull_points([tuple(map(float,p)) for p in pts]))
# 2 brow dots above each eye
for s in (1,-1):
    p=ray([-125.5,s*40,106.5],[0,-s,0]); prims.append(mf.Manifold.sphere(2.7,40).translate(tuple(map(float,p))))
# 3 forechest patches
for s in (1,-1):
    p=ray([-140,s*6.5,56],[1,0,0]); prims.append(mf.Manifold.sphere(6.0,48).scale((1,0.8,1.15)).translate(tuple(map(float,p))))
# 4 socks
prims.append(mf.Manifold.cube((52,70,50)).translate((-220,-35,-5)))
prims.append(mf.Manifold.cube((58,70,52)).translate((162,-35,-5)))
# 5 under the tail
p=ray([160,0,63],[-1,0,0]); prims.append(mf.Manifold.sphere(5.0,48).translate(tuple(map(float,p))))
tanR=mf.Manifold.batch_boolean(prims,mf.OpType.Add)
# 6 Biscoff letters as an inlay (Playfair mask from the v4 work), 0.9 mm deep
M2=np.load('/tmp/w3/mask_A.npy'); bnd=list(map(float,open('/tmp/w3/bounds_A.txt').read().split()))
acc=None
for q in TG.mask_to_polys(M2,bnd):
    if len(q)<4: continue
    pg=Polygon(q).buffer(0)
    if pg.is_empty: continue
    acc=pg if acc is None else acc.symmetric_difference(pg)
acc=acc.simplify(0.02).buffer(0); CX=-45.0
contours=[]
for g in (acc.geoms if isinstance(acc,MultiPolygon) else [acc]):
    g=orient(g,1.0)
    for ring_ in [g.exterior]+list(g.interiors):
        q=np.array(ring_.coords)[:-1]; contours.append(np.c_[q[:,0]+CX,-q[:,1]][::-1])
cs=mf.CrossSection(contours)
w,h=np.ptp(np.vstack(contours),0)
xs=np.arange(CX-w/2-2,CX+w/2+2.01,0.5); ys=np.arange(-h/2-2,h/2+2.01,0.5)
O=np.array([[x,y,-50.0] for x in xs for y in ys]); loc,ri,_=m.ray.intersects_location(O,np.tile([0,0,1.0],(len(O),1)),multiple_hits=False)
Z=np.full(len(O),np.nan); Z[ri]=loc[:,2]; f=RegularGridInterpolator((xs,ys),Z.reshape(len(xs),len(ys)))
DEPTH=0.9
T=mf.Manifold.extrude(cs,DEPTH+3.0).translate((0,0,-3.0)).refine_to_length(0.6)
T=T.warp_batch(lambda V: np.c_[V[:,0],V[:,1],V[:,2]+f(V[:,:2])])
accent=tanR+T
tan=B^accent; black=B-accent
for name,M in [('black',black),('tan',tan),('all',B)]:
    t=TM(M); print(name,'status',M.status(),'watertight',t.is_watertight,'volume %.0f'%t.volume,'bodies',len(t.split(only_watertight=False)))
    t.export(f'/tmp/w3/mc_{name}.stl')
