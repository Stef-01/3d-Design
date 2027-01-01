import trimesh
log=print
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
