"""Air-tightness check of a single tier/saddle: flood fill of the inside on a 0.6 mm voxel grid; plug port mouths and both ends, then see if the flood reaches the outside."""
import sys; sys.path.insert(0,'/mnt/project-files/3d-design/aeroponic-tower/src'); from cad import *
from scipy import ndimage as nd
def flood(m,plugs,h=.6):
    t=to_tm(m+plugs); lo=t.bounds[0]-3*h; n=np.ceil((t.extents+6*h)/h).astype(int)
    solid=np.zeros(n,bool)
    xs=lo[0]+(np.arange(n[0])+.5)*h; ys=lo[1]+(np.arange(n[1])+.5)*h
    I=trimesh.ray.ray_pyembree.RayMeshIntersector(t,scale_to_box=False)
    X,Y=np.meshgrid(xs,ys,indexing='ij'); o=np.c_[X.ravel(),Y.ravel(),np.full(X.size,lo[2]-1)]
    L,ri,_=I.intersects_location(o,np.repeat([[0,0,1.]],len(o),0),multiple_hits=True)
    k=np.lexsort((L[:,2],ri)); ri=ri[k]; zz=L[k,2]
    i=0
    st=np.flatnonzero(np.r_[True,ri[1:]!=ri[:-1]]); en=np.r_[st[1:],len(ri)]
    for a,b in zip(st,en):
        z=zz[a:b]; z=z[np.r_[True,np.diff(z)>1e-4]]
        ix,iy=divmod(ri[a],n[1])
        for u,v in zip(z[0::2],z[1::2]): solid[ix,iy,int(round((u-lo[2])/h)):int(round((v-lo[2])/h))]=True
    lab,_=nd.label(~solid); c=((np.array([0,0,(t.bounds[0][2]+t.bounds[1][2])/2])-lo)/h).astype(int)
    return lab[tuple(c)]!=lab[0,0,0], (lab==lab[tuple(c)]).sum()*h**3/1e6
def port_plugs(sites): return add(*[port_frame(cyl(P['port_id']/2+1.2,3,-2.5,n=96),a,z) for a,z in sites])
if __name__=='__main__':
    s=[(a,z) for z,azs in zip(P['port_z'],P['port_az']) for a in azs]
    m=tier(); ends=cyl(RO+.2,1.5,-10)+cyl(RS+1,2,H-1)
    print('tier sealed:',flood(m,port_plugs(s)+ends))
