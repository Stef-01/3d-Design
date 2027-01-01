import pickle,manifold3d as mf,trimesh,numpy as np,shapely.geometry as sg,shapely.ops as so
D=pickle.load(open('/tmp/w/final.pkl','rb')); B=D['body']; M=lambda m:mf.Manifold(mf.Mesh(m.vertices.astype('f4'),m.faces.astype('u4'))); r=M(B['base']); ps=[]
for k in ('blue_lower','rust_lower'):
    for z in (17.3,18.,19.,19.95): ps+=[sg.Polygon(c[:,:2]).buffer(0) for c in B[k].section(plane_origin=[0,0,z],plane_normal=[0,0,1]).discrete if len(c)>8]
u=so.unary_union(ps).buffer(1.9).buffer(-1.55).simplify(.03)
for g in getattr(u,'geoms',[u]):
    c=trimesh.creation.extrude_polygon(sg.Polygon(g.exterior),5.); c.apply_translation([0,0,16.7]); r=r-M(c)
r=max(r.decompose(),key=lambda p:p.volume()); q=r.to_mesh(); B['base']=trimesh.Trimesh(q.vert_properties[:,:3],q.tri_verts,process=False)
print(len(getattr(u,'geoms',[u])),B['base'].is_watertight,(r^M(B['blue_lower'])).volume(),(r^M(B['rust_lower'])).volume()); pickle.dump(D,open('/tmp/w/final.pkl','wb'))
