import numpy as np, trimesh, manifold3d as mf, json, sys
P = dict(json.load(open(sys.argv[1])))
m = trimesh.load(P['src'])

def to_mf(t):
    return mf.Manifold(mf.Mesh(vert_properties=np.asarray(t.vertices,np.float32), tri_verts=np.asarray(t.faces,np.uint32)))
def to_tm(M):
    g=M.to_mesh(); return trimesh.Trimesh(np.asarray(g.vert_properties)[:,:3], np.asarray(g.tri_verts), process=True)
def sphere(p,r,seg=20):
    return mf.Manifold.sphere(r,seg).translate(tuple(map(float,p)))
def hull_chain(rows):
    parts=[]
    for a,b in zip(rows[:-1],rows[1:]):
        parts.append(mf.Manifold.batch_hull([sphere(p,r) for p,r in a+b]))
    return mf.Manifold.batch_boolean(parts, mf.OpType.Add)
def box(lo,hi):
    lo=np.array(lo,float); hi=np.array(hi,float)
    return mf.Manifold.cube(tuple(hi-lo)).translate(tuple(lo))

body = to_mf(m)
print('input status', body.status(), 'genus', body.genus())

# ---------- remove cropped ears (cut above the skull) ----------
EAR_CUT = P.get('ear_cut',113.3)
cut = box((-120,3,EAR_CUT),(-97,16.8,150)) + box((-114,-16.8,EAR_CUT),(-92,-3,150))
# ---------- remove docked tail stub ----------
cut = cut + box((P.get('stub_x',87),-5.2,P.get('stub_z',76.2)),(115,5.2,100))
body = body - cut

# ---------- cheek lookup by ray casting (on the ear-less body) ----------
bt = to_tm(body)
def cheek(x,z,s):
    o=np.array([[x, s*40.0, z]]); d=np.array([[0,-s,0.0]])
    loc,_,_=bt.ray.intersects_location(o,d,multiple_hits=False)
    return abs(loc[0,1]) if len(loc) else None

# ---------- floppy ears: smooth leaf-shaped plate made of small hulls ----------
T = P.get('ear_thick',2.6); r=T/2
EMBED = P.get('embed',0.4)
NU, NV = P.get('nu',22), P.get('nv',7)
# midline keyframes: u, lateral d (None = hug cheek), z, forward shift dx
KEY = P.get('ear_key',[[0.00,7.4,111.8,0.0],[0.12,9.6,114.4,-0.4],[0.22,11.9,114.7,-0.9],
                        [0.32,None,113.0,-1.5],[0.55,None,108.6,-2.8],[0.80,None,103.6,-4.4],[1.00,None,99.6,-5.8]])
def width(u):
    W0=P.get('ear_w',12.6)
    grow = P.get('root_w',0.55)+(1-P.get('root_w',0.55))*np.sin(0.5*np.pi*min(u/0.32,1))**0.7   # narrower attachment, rounded top corners
    return max(W0*grow*(1-u)**0.8, 2.4)
ku=np.array([k[0] for k in KEY]); kz=np.array([k[2] for k in KEY]); kdx=np.array([k[3] for k in KEY])
ears=[]
CUP=P.get('cup',0.5)
for s,bx,DZ,SY in ((1,-110.35,P['dz1'],P['sy1']),(-1,-103.0,P['dz2'],P['sy2'])):
    grid=np.zeros((NU,NV,3))
    fixed=[(k[0],k[1]) for k in KEY if k[1] is not None]
    uf=fixed[-1][0]
    for i,u in enumerate(np.linspace(0,1,NU)):
        z=np.interp(u,ku,kz)+DZ; dx=np.interp(u,ku,kdx); w=width(u)*P.get('wscale',1.0)
        vs=np.linspace(-1,1,NV)
        xs=bx+dx+vs*w/2
        zs=z-(0.8*(vs+1)*u)
        if u<=uf:
            ds=np.full(NV, SY*np.interp(u,[f[0] for f in fixed],[f[1] for f in fixed]))
        else:
            cs=np.array([cheek(x,zz,s) or 11.0 for x,zz in zip(xs,zs)])
            dh=cs+r*(1-0.22*vs**2)+P.get('stand',0.15)+P.get('tiplift',0.8)*max(u-0.75,0)/0.25
            t=min((u-uf)/0.15,1.0)
            ds=(1-t)*SY*fixed[-1][1]+t*dh
        for j,v in enumerate(vs):
            grid[i,j]=(xs[j], s*ds[j], zs[j])
    # light smoothing of the lateral profile along u
    lat=np.abs(grid[:,:,1])
    for _ in range(3):
        lat[1:-1]=0.25*lat[:-2]+0.5*lat[1:-1]+0.25*lat[2:]
        lat[:,1:-1]=0.25*lat[:,:-2]+0.5*lat[:,1:-1]+0.25*lat[:,2:]
    grid[:,:,1]=s*lat
    us=np.linspace(0,1,NU); vs=np.linspace(-1,1,NV)
    rad=lambda i,j: r*(1-0.22*vs[j]**2)*(1-0.12*us[i])
    FILL=P.get('fill',2.4)
    parts=[]
    for i in range(NU-1):
        for j in range(NV-1):
            idx=[(i,j),(i+1,j),(i,j+1),(i+1,j+1)]
            sph=[sphere(grid[a,b],rad(a,b),12) for a,b in idx]
            # inner fill (buried in the head) so no thin slots stay between ear and cheek
            for a,b in idx:
                p=grid[a,b].copy()
                if us[a]>uf+0.05:
                    p[1]-=s*FILL
                else:   # solid crest under the fold, sinks into the skull
                    p[2]-=2.6; p[1]-=s*1.2
                sph.append(sphere(p,rad(a,b),12))
            parts.append(mf.Manifold.batch_hull(sph))
    ear=mf.Manifold.batch_boolean(parts, mf.OpType.Add)
    ears.append(ear)
    print('ear',s,'genus',ear.genus(),'lateral d along midline',np.round(lat[:,NV//2],1).tolist())

# ---------- natural tail ----------
def catmull(pts, n=80):
    pts=np.array(pts,float); out=[]
    P_=np.vstack([pts[0]*2-pts[1],pts,pts[-1]*2-pts[-2]])
    seg=len(pts)-1
    for i in range(seg):
        p0,p1,p2,p3=P_[i:i+4]
        for t in np.linspace(0,1,n//seg,endpoint=False):
            out.append(0.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3))
    out.append(pts[-1]); return np.array(out)
TP = P.get('tail_pts',[[86,0,67],[96,0,72.5],[112,0,78.2],[130,0,80.6],[148,0,80.2],[164,0,81.0],[177,0,84.0],[186,0,88.0]])
R0,R1 = P.get('tail_r',[6.0,2.2])
path = catmull(TP, 70)
L = np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
u = L/L[-1]
rad = (R1 + (R0-R1)*(1-u)**1.3)*P.get('tail_rscale',1.0)
rad = rad + P.get('tail_flare',2.2)*np.clip(1-u/0.13,0,1)**2
tail = hull_chain([[(p,rr)] for p,rr in zip(path,rad)])
print('tail length beyond root (mm): %.1f'%(L[-1]-L[np.searchsorted(path[:,0],96)]))

out = mf.Manifold.batch_boolean([body]+ears+[tail], mf.OpType.Add)
print('out status', out.status(), 'genus', out.genus(), 'vol', out.volume())
tm = to_tm(out)
tm.export(P.get('out','/tmp/work/dober_v.stl'))
print('watertight', tm.is_watertight, 'faces', len(tm.faces), 'bounds', tm.bounds.round(1).tolist())
