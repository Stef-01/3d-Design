"""stage 4: body pieces cut to bed height, pins, base; everything saved as meshes in statue position (mm, z=0 is the underside of the base)"""
from split import *
import fast_simplification as fs_, os, snap
T='/tmp/w/'; Z=np.load(T+'lab3.npz'); K=pickle.load(open(T+'cuts.pkl','rb')); P=pickle.load(open(T+'pieces.pkl','rb')); o=pickle.load(open(T+'parts.pkl','rb'))
shp=tuple(Z['shp']); n_=int(np.prod(shp)); lab={k:np.unpackbits(Z[k],count=n_).reshape(shp).astype(bool) for k in ('gown','rust','gold','blue')}
s,bot,vx=K['s'],K['bot'],K['vx']; g=Grid(K['lo'],[1,1,1]); g.n=np.array(shp); ZB,ZR=226.,186.; BASE=20.; SINK=3.; z=np.arange(shp[2])*vx+g.lo[2]; X=np.arange(shp[0])*vx+g.lo[0]; Y=np.arange(shp[1])*vx+g.lo[1]
def simp(m,n,tol=.018):
    """fewer triangles, surface moves less than tol mm, stays a closed solid"""
    import manifold3d as mf
    try: a=mf.Manifold(mf.Mesh(m.vertices.astype('f4'),m.faces.astype('u4')))
    except Exception as e: log('   simp:',e); return m
    if a is None or a.status()!=mf.Error.NoError:
        me=mf.Mesh(m.vertices.astype('f4'),m.faces.astype('u4')); me.merge(); a=mf.Manifold(me)
    if a is None or a.status()!=mf.Error.NoError or a.num_tri()==0: log('   not closed:',a.status()); return m
    for t in (tol,tol*2,tol*3):
        b=a.simplify(t)
        if b.num_tri()<=n: break
    q=b.to_mesh(); return trimesh.Trimesh(q.vert_properties[:,:3],q.tri_verts,process=False)
k0=int(np.searchsorted(z,0.)); k1=int(np.searchsorted(z,3.6))
for k in ('rust','blue'): lab[k][:,:,k0:k1]=lab[k][:,:,k1][:,:,None]; lab[k][:,:,:k0]=False      # flat underside; the pocket in the base hides these 3 mm
out={}; every=np.zeros(shp,'u1')
for i,k in enumerate(('gown','rust','gold','blue'),1): every[lab[k]]=i
for k in ('mary_face','jesus_head','jesus_hair'):
    m=P[k]['all'] if 'all' in P[k] else P[k]['hair']; every[(g.cover(m.vertices,m.faces)>.5)&(every==0)]=9
log('labels')
def big(b): 
    l,n=ndi.label(b); 
    if n<2: return b
    q=ndi.sum_labels(np.ones_like(l,'u1'),l,range(1,n+1)); log('  dropped mm3',np.round(np.sort(q)[::-1][1:4]*vx**3,1)); return l==(q.argmax()+1)
def pins(b,zc,name,want=3):
    """round pin holes across a flat cut, as deep inside the piece as they can go"""
    k=int(round((zc-g.lo[2])/vx)); h=int(11.5/vx); a=b[:,:,k-h:k+h].all(2); d=edt.edt(a.astype('u1'))*vx; pts=[]
    while len(pts)<want:
        q=d.copy(); 
        for p in pts: q[np.hypot(X[:,None]-p[0],Y[None]-p[1])<38]=0
        i=np.unravel_index(q.argmax(),q.shape)
        if q[i]<5.2: break
        pts.append((X[i[0]],Y[i[1]])); log(name,'pin at',np.round(pts[-1],1),'wall left mm',round(float(q[i])-3.1,1))
    return pts
import manifold3d as mf
def M(m): return mf.Manifold(mf.Mesh(m.vertices.astype('f4'),m.faces.astype('u4')))
def back(x): q=x.to_mesh(); return trimesh.Trimesh(q.vert_properties[:,:3],q.tri_verts,process=False)
def cutz(m,z0,holes):
    a,b=M(m).split_by_plane((0,0,1),z0); r=[]
    for h,sg in ((b,-1),(a,1)):
        for x,y in holes:
            c=mf.Manifold.cylinder(11.2,3.12,3.12,40).translate((x,y,z0-11.2 if sg<0 else z0)); c+=mf.Manifold.cylinder(.6,3.12 if sg<0 else 3.7,3.7 if sg<0 else 3.12,40).translate((x,y,z0-.6 if sg<0 else z0)); h=h-c
        q=back(h); 
        if q.body_count>1: 
            c=sorted(q.split(only_watertight=False),key=lambda t:-abs(t.volume)); log('   split leaves bits mm3',[round(t.volume,1) for t in c[1:4]]); q=c[0]
        r.append(q)
    return r
for k,i in dict(gown=1,rust=2,gold=3,blue=4).items():
    b=big(lab[k]); q=ndi.gaussian_filter(b.astype('f4'),.62); nb=ndi.gaussian_filter(((every!=0)&~b).astype('f4'),.9); q=q-.42*nb
    m=mesh(np.clip(q,0,1),g,k,.01); src=dict(rust='dress',gold='scarf',blue='cloak',gown='gown')[k]; m=snap.snap(m,[snap.tree((o[src][0]-[0,0,bot])*s,o[src][1])],.3,.6,near=(nb,g.lo,vx)); nb=None; m=simp(m,700000 if k in('blue','rust') else 420000); log(k,'faces',len(m.faces),'watertight',m.is_watertight,'cm3',round(m.volume/1000,1),'min z',round(m.bounds[0][2],2))
    if k in ('blue','rust'):
        zc=ZB if k=='blue' else ZR; lo,up=cutz(m,zc,pins(b,zc,k)); out[k+'_lower']=lo; out[k+'_upper']=up
    else: out[k]=m
# base: plinth outline from the model, 20 mm high, with a pocket the statue stands in
bv,bf=o['base']; bv=bv*s; h=bv[:,2].max()-bv[:,2].min(); bv=bv-[0,0,bv[:,2].min()]; bv[:,2]*=BASE/h
import feat
base=trimesh.Trimesh(bv,feat.tri(bf) if bf.shape[1]==4 else bf,process=True); base.fix_normals(); pass
from skimage.measure import marching_cubes, find_contours
import shapely.geometry as sg, shapely.ops as so
polys=[]
for k in ('blue_lower','rust_lower'):
    for zz in (.4,1.2,2.,2.9):
        q=out[k].section(plane_origin=[0,0,zz],plane_normal=[0,0,1]); polys+=[sg.Polygon(c[:,:2]).buffer(0) for c in q.discrete if len(c)>8]
poly=so.unary_union(polys).buffer(.75).buffer(-.4).simplify(.03);  log('pocket',round(poly.area/100,1),'cm2 of',round((base.area)/100,1))
poly=sg.Polygon((max(poly.geoms,key=lambda t:t.area) if poly.geom_type!='Polygon' else poly).exterior)
if poly.geom_type!='Polygon': poly=max(poly.geoms,key=lambda t:t.area)
pocket=trimesh.creation.extrude_polygon(poly,20.); pocket.apply_translation([0,0,BASE-SINK-.3]); print('base ok',base.is_watertight,base.bounds.round(1),'statue foot',np.round(poly.bounds,1)); out['base']=back(M(base)-M(pocket))
for k,m in list(out.items()):
    if k!='base': m.apply_translation([0,0,BASE-SINK])
pin=trimesh.creation.cylinder(3.0,21.,sections=40); ch=mf.Manifold.cylinder(1,2.4,3.0,40).translate((0,0,0))+mf.Manifold.cylinder(19,3.0,3.0,40).translate((0,0,1))+mf.Manifold.cylinder(1,3.0,2.4,40).translate((0,0,20)); out['pin']=back(ch)
for k in P:
    for c,m in P[k].items():
        if c!='meta': m.apply_translation([0,0,BASE-SINK])
allz=max(m.bounds[1][2] for m in out.values()); log('total height',round(allz,1))
for k,m in out.items(): print(f'{k:12s} cm3 {m.volume/1000:7.1f}  size {(m.bounds[1]-m.bounds[0]).round(1)}  watertight {m.is_watertight} faces {len(m.faces)}')
pickle.dump(dict(body=out,fine=P,cuts=K,scarfpat=o.get('scarfpat')),open(T+'final.pkl','wb')); log('saved')
