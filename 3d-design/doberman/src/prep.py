import numpy as np, trimesh, manifold3d as mf, json
from scipy.spatial import ConvexHull
OUT='/mnt/project-files/3d-design/doberman/'
F=trimesh.load('/tmp/work/dober_v.stl')
def to_mf(t): return mf.Manifold(mf.Mesh(vert_properties=np.asarray(t.vertices,np.float32), tri_verts=np.asarray(t.faces,np.uint32)))
def to_tm(M):
    g=M.to_mesh(); return trimesh.Trimesh(np.asarray(g.vert_properties)[:,:3], np.asarray(g.tri_verts), process=True)
BED=256.0
def lay_on_side(t):
    t=t.copy()
    t.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[1,0,0]))  # model y -> print z
    return t
def best_angle(t, maxside):
    P=t.vertices[:,:2]; H=P[ConvexHull(P).vertices]; best=None
    for a in np.radians(np.arange(0,180,0.25)):
        R=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]); w,h=np.ptp(H@R.T,0)
        sc=max(w,h)
        if best is None or sc<best[0]: best=(sc,a)
    return best
def place(t):
    sc,a=best_angle(t,BED)
    t=t.copy(); t.apply_transform(trimesh.transformations.rotation_matrix(a,[0,0,1]))
    b=t.bounds; t.apply_translation([BED/2-(b[0,0]+b[1,0])/2, BED/2-(b[0,1]+b[1,1])/2, -b[0,2]])
    return t, sc
report={}
# ---------- B: one-piece, scaled to fit the plate diagonally ----------
side=lay_on_side(F)
sc,_=best_angle(side,BED)
S=round(244.0/sc,3)
B=side.copy(); B.apply_scale(S)
B,used=place(B)
B.export(OUT+'Doberman_hanger_onepiece_%dpct.stl'%round(S*100))
report['onepiece']=dict(scale=S, length_mm=round(F.extents[0]*S,1), plate_footprint=np.round(B.extents,1).tolist(), watertight=B.is_watertight)
# ---------- A: full size, split behind the hook, pinned ----------
SPLIT=38.5
M=to_mf(F)
front,rear=M.split_by_plane((1,0,0),SPLIT)  # first = positive side? check
fb=to_tm(front).bounds; 
if fb[0,0]>0: front,rear=rear,front
PIN_D=4.0; HOLE_D=4.35; DEPTH=10.5; PIN_L=19.0
pins_z=[54.5,65.0]
holes=None
for z in pins_z:
    c=mf.Manifold.cylinder(2*DEPTH,HOLE_D/2,HOLE_D/2,48).rotate((0,90,0)).translate((SPLIT-DEPTH,0,z))
    holes=c if holes is None else holes+c
front=front-holes; rear=rear-holes
# pins: cylinder with 45-degree chamfers and a 0.6 mm flat to sit on the plate
def pin():
    c=mf.Manifold.cylinder(PIN_L-1.0,PIN_D/2,PIN_D/2,48).translate((0,0,0.5))
    c=c+mf.Manifold.cylinder(0.5,PIN_D/2-0.5,PIN_D/2,48)+mf.Manifold.cylinder(0.5,PIN_D/2,PIN_D/2-0.5,48).translate((0,0,PIN_L-0.5))
    c=c.rotate((0,90,0))  # axis along x
    c=c-mf.Manifold.cube((PIN_L+2,10,5)).translate((-PIN_L-1,-5,-5-PIN_D/2+0.6))
    return to_tm(c)
A1=lay_on_side(to_tm(front)); A2=lay_on_side(to_tm(rear))
A1,s1=place(A1); A2,s2=place(A2)
# put the two pins beside the rear piece
p=pin(); pins=[]
for k in range(2):
    q=p.copy(); b=q.bounds; q.apply_translation([-b[0,0]+10, -b[0,1]+8+k*8, -b[0,2]]); pins.append(q)
plate2=trimesh.util.concatenate([A2]+pins)
# make sure the rear piece doesn't overlap the pins: shift rear up if needed
if A2.bounds[0,1] < 30:
    A2.apply_translation([0, 30-A2.bounds[0,1], 0])
    plate2=trimesh.util.concatenate([A2]+pins)
A1.export(OUT+'Doberman_hanger_fullsize_part1_front.stl')
A2.export(OUT+'Doberman_hanger_fullsize_part2_rear.stl')
trimesh.util.concatenate(pins).export(OUT+'Doberman_hanger_fullsize_pins_x2.stl')
F.export(OUT+'Doberman_refined_fullsize_unsplit.stl')
for name,parts in [('Doberman_hanger_onepiece_%dpct'%round(S*100),[B]),('Doberman_hanger_fullsize_plate1_front',[A1]),('Doberman_hanger_fullsize_plate2_rear_and_pins',[A2]+pins)]:
    sc=trimesh.Scene()
    for i,pp in enumerate(parts): sc.add_geometry(pp,node_name=f'{name}_{i}',geom_name=f'{name}_{i}')
    sc.export(OUT+name+'.3mf')
report['fullsize']=dict(split_x=SPLIT, part1=np.round(A1.extents,1).tolist(), part2=np.round(A2.extents,1).tolist(),
   part1_fit=bool(np.all(A1.bounds[0,:2]>=0) and np.all(A1.bounds[1,:2]<=BED)), part2_fit=bool(np.all(A2.bounds[1,:2]<=BED)),
   wt=[A1.is_watertight,A2.is_watertight], pin=f'{PIN_D} mm x {PIN_L} mm, holes {HOLE_D} mm x {DEPTH} mm deep each side')
print(json.dumps(report,indent=1))
json.dump(report,open('/tmp/work/report.json','w'))
