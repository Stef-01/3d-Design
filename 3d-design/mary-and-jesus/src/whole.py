"""the same strength sum as line 4, on the statue put together and glued"""
import sys; sys.path.insert(0,'/mnt/project-files/skills/3d-design'); import check_design as C, pickle, numpy as np, trimesh, shapely
from shapely.ops import unary_union
D=pickle.load(open('/tmp/w/final.pkl','rb')); B,F=D['body'],D['fine']; A=C.MAT['PLA']['layer']
ps=[B[k] for k in B if k not in('pin',)]+[F[k]['all'] if 'all' in F[k] else F[k][[c for c in F[k] if c!='meta'][0]] for k in F]
class S:                                   # looks like one mesh to the checker, sections are the glued sum of every part
    faces=np.zeros(300000); bounds=np.array([np.min([p.bounds[0] for p in ps],0),np.max([p.bounds[1] for p in ps],0)])
old=C.polys
def polys(m,hs,n=(0,0,1)):
    if m is not S: return old(m,hs,n)
    out=[[] for _ in hs]
    for p in ps:
        k=[i for i,h in enumerate(hs) if p.bounds[0][2]<h<p.bounds[1][2]]
        if k:
            for i,q in zip(k,old(p,[hs[j] for j in k],n)): out[i].append(q)
    return [unary_union([q.buffer(.2) for q in o]).buffer(-.2) for o in out]
C.polys=polys; b=C.weakest(S,'z',10.,A); print('whole statue, glued, 10 N at the top:',{k:round(float(v),2) for k,v in b.items()})
def turned(m,ax): R=trimesh.geometry.align_vectors(np.array(ax,float),[0,0,1.])[:3,:3]; return trimesh.Trimesh(np.asarray(m.vertices)@R.T,m.faces,process=False)
h=turned(F['jesus_head']['all'],F['jesus_head']['meta']['ax']); print('Jesus head on its neck, 3 N:',{k:round(float(v),2) for k,v in C.weakest(h,'z',3.,A).items()})
g=B['gold']; cut=trimesh.intersections.slice_mesh_plane(g,(0,0,1),(0,0,g.bounds[0][2]+60),cap=False) if False else g
print('scarf held at its dome, 5 N on the hanging tip:',{k:round(float(v),2) for k,v in C.weakest(g,'z-',5.,A).items()})
