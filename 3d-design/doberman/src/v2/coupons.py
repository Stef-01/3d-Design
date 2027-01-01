import numpy as np, trimesh, manifold3d as mf
D='/mnt/project-files/3d-design/doberman/v5_sleek_tested/'
S=0.712
m=trimesh.load(D+'Doberman_Biscoff_v5_fullsize_unsplit.stl')
M=mf.Manifold(mf.Mesh(vert_properties=np.asarray(m.vertices,np.float32), tri_verts=np.asarray(m.faces,np.uint32)))
def box(lo,hi):
    lo=np.array(lo,float); hi=np.array(hi,float); return mf.Manifold.cube(tuple(hi-lo)).translate(tuple(lo))
def out(Mx,name,flat_base):
    g=Mx.to_mesh(); t=trimesh.Trimesh(np.asarray(g.vert_properties)[:,:3],np.asarray(g.tri_verts),process=True)
    t.apply_scale(S)
    t.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[1,0,0]))  # same orientation as the real print
    b=t.bounds; t.apply_translation([128-(b[0,0]+b[1,0])/2,128-(b[0,1]+b[1,1])/2,-b[0,2]])
    print(name,'watertight',t.is_watertight,'bodies',len(t.split(only_watertight=False)),'size',np.round(t.extents,1))
    t.export(D+name+'.stl')
    sc=trimesh.Scene(); sc.add_geometry(t,node_name=name,geom_name=name); sc.export(D+name+'.3mf')
# hook: everything above the back, cut just under the ring
hook=M^box((-50,-20,79.0),(50,20,180))
out(hook,'test_hook_71pct',False)
# lettering: a chest slab with a flat base, so the text sits on an upright wall as in the full print
let=M^box((-73,-12,12),(-17,26,44))
out(let,'test_lettering_71pct',True)
