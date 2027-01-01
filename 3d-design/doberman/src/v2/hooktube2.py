import numpy as np, trimesh, manifold3d as mf, sys
src,dst,ADD=sys.argv[1],sys.argv[2],float(sys.argv[3])
m=trimesh.load(src); v=m.vertices
H=v[(v[:,0]>-45)&(v[:,0]<45)&(np.abs(v[:,1])<8)&(v[:,2]>86)]
# circle fit to the upper hook (the C)
C=H[H[:,2]>120][:,[0,2]]
A=np.c_[2*C,np.ones(len(C))]; b=(C**2).sum(1); sol=np.linalg.lstsq(A,b,rcond=None)[0]
cx,cz=sol[:2]; R=np.sqrt(sol[2]+cx*cx+cz*cz)
print('C centre (%.1f, %.1f) radius %.1f'%(cx,cz,R))
pts=[]
P=H[:,[0,2]]; ang=np.degrees(np.arctan2(P[:,1]-cz,P[:,0]-cx)); rad=np.hypot(P[:,0]-cx,P[:,1]-cz)
onC=np.abs(rad-R)<9
for a in np.arange(-180,180,4):
    sel=onC&(np.abs(((ang-a+180)%360)-180)<2)
    if sel.sum()>20:
        q=H[sel]; pts.append((a,q[:,0].mean(),q[:,2].mean(),np.ptp(q[:,1])/2))
pts=np.array(pts)
# order the arc: find the gap (opening) and start after it
a=pts[:,0]; gaps=np.diff(np.r_[a,a[0]+360]); g=np.argmax(gaps); order=np.r_[np.arange(g+1,len(a)),np.arange(0,g+1)]
arc=pts[order]
# stem: vertical points below the C
stem=[]
for z in np.arange(86,cz-R+2,2.0):
    q=H[(np.abs(H[:,2]-z)<1)&(np.abs(H[:,0]-2.5)<7)]
    if len(q)>10: stem.append((None,q[:,0].mean(),z,np.ptp(q[:,1])/2))
stem=np.array(stem,dtype=float)
# join stem to the end of the arc that is nearest the stem top
if np.hypot(arc[0,1]-stem[-1,1],arc[0,2]-stem[-1,2])>np.hypot(arc[-1,1]-stem[-1,1],arc[-1,2]-stem[-1,2]): arc=arc[::-1]
path=np.vstack([stem,arc])
from scipy.interpolate import splprep, splev
xz=path[:,1:3]
tck,u=splprep([xz[:,0],xz[:,1]],s=len(xz)*0.6)
L=np.sum(np.hypot(*np.diff(xz,axis=0).T)); n=int(L/0.6)
uu=np.linspace(0,1,n); X,Z=splev(uu,tck)
R0=float(np.median(path[:,3])); print('median tube radius %.2f'%R0)
rr=np.full(n,R0+ADD)
# taper the extra back to zero over the last 22% so the opening stays as wide as before
t=np.clip((uu-0.78)/0.22,0,1); rr=R0+ADD*(1-t)-(R0-1.0)*0  # keep base radius
tipmask=uu>0.97; rr[tipmask]=np.minimum(rr[tipmask],R0)
# keep the tube's start inside the ring so the ring stays visible
start=np.argmax(Z>86.5)
sph=[mf.Manifold.sphere(float(r),48).translate((float(x),0.0,float(z))) for x,z,r in zip(X[start:],Z[start:],rr[start:])]
parts=[mf.Manifold.batch_hull([a_,b_]) for a_,b_ in zip(sph[:-1],sph[1:])]
tube=mf.Manifold.batch_boolean(parts,mf.OpType.Add)
M=mf.Manifold(mf.Mesh(vert_properties=np.asarray(m.vertices,np.float32), tri_verts=np.asarray(m.faces,np.uint32)))
out=M+tube
g_=out.to_mesh(); t=trimesh.Trimesh(np.asarray(g_.vert_properties)[:,:3],np.asarray(g_.tri_verts),process=True)
print('status',out.status(),'genus',out.genus(),'watertight',t.is_watertight)
t.export(dst)

