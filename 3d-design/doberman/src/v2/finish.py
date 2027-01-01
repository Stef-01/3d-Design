import numpy as np, trimesh, manifold3d as mf, sys
src,dst=sys.argv[1],sys.argv[2]
m=trimesh.load(src)
M=mf.Manifold(mf.Mesh(vert_properties=np.asarray(m.vertices,np.float32), tri_verts=np.asarray(m.faces,np.uint32)))
print('in status',M.status(),'genus',M.genus())
cx,cy,r=2.5,0.0,5.55
ring=(mf.Manifold.cylinder(2.6,r,r,64).translate((0,0,0.4))
      + mf.Manifold.cylinder(0.4,r-0.4,r,64)
      + mf.Manifold.cylinder(0.4,r,r-0.4,64).translate((0,0,3.0))).translate((cx,cy,80.9))
out=M+ring
print('out status',out.status(),'genus',out.genus())
g=out.to_mesh(); t=trimesh.Trimesh(np.asarray(g.vert_properties)[:,:3],np.asarray(g.tri_verts),process=True)
print('watertight',t.is_watertight,'faces',len(t.faces),'volume %.0f'%t.volume)
t.export(dst)
