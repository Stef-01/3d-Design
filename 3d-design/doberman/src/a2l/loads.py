import trimesh, numpy as np, json
from shapely.geometry import Polygon
from shapely.ops import unary_union
m=trimesh.load('/mnt/project-files/3d-design/doberman/v5_sleek_tested/Doberman_Biscoff_v5_fullsize_unsplit.stl')
def sec(x, zmax=None):
    s=m.section(plane_origin=[x,0,0],plane_normal=[1,0,0])
    polys=[Polygon(e[:,[1,2]]).buffer(0) for e in s.discrete if len(e)>3]
    if zmax is not None: polys=[p for p in polys if p.bounds[3]<zmax]
    return unary_union(polys) if polys else None
def bending_Z(g):
    # section modulus about the horizontal axis (vertical load), by fine raster
    x0,y0,x1,y1=g.bounds; res=0.05
    ys,zs=np.meshgrid(np.arange(x0,x1,res)+res/2, np.arange(y0,y1,res)+res/2)
    from shapely import contains_xy
    inside=contains_xy(g,ys,zs); A=inside.sum()*res*res
    zc=zs[inside].mean(); I=((zs[inside]-zc)**2).sum()*res*res; c=max(y1-zc,zc-y0)
    return A,I/c
out={}
# legs: front legs run from paws (x=-209) back to the chest; hind legs from x=209 forward
for name,xs,tip in [('front legs',range(-195,-115,10),-209.4),('hind legs',range(195,120,-10),209.8)]:
    rows=[]
    for x in xs:
        g=sec(x, zmax=None)
        # keep only the leg pieces (lowest parts), drop body/tail above z 45 at this x
        g=unary_union([p for p in (g.geoms if hasattr(g,'geoms') else [g]) if p.bounds[3]<48])
        if g.is_empty: continue
        A,Z=bending_Z(g); rows.append((x,abs(x-tip),A,Z))
    out[name]=rows
json.dump(out,open('/tmp/w3/legs.json','w'))
for k,r in out.items():
    print(k); [print('  x %5.0f  lever %5.1f  area %6.1f mm2  Z %6.1f mm3'%row) for row in r]
