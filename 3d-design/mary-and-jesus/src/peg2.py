import pickle,numpy as np,manifold3d as mf,trimesh
src=open('/tmp/w/pegs.py').read(); D=pickle.load(open('/tmp/w/final.pkl','rb')); B,F=D['body'],D['fine']
exec(src[src.index("; M=lambda")+2:src.index("H={k")])
g=M(B['gown']); m=F['jesus_hand']['meta']; p=np.array(m['p'])+[0,0,17.]; u=np.array(m['a']); r=2.27
h=M(F['jesus_hand']['skin'])+cyl(p-u*5.5,p+u*3,r); v=g.volume(); g=g-cyl(p-u*6.3,p+u*4,r+.16); ps=g.decompose(); g=max(ps,key=lambda x:x.volume()); print('bits',[round(x.volume(),1) for x in ps],'touch',(h^g).volume()); B['gown']=back(g); F['jesus_hand']['skin']=back(h)
# thinnest wall round the hole
for t in (-1,-3,-5): 
    s=g.rotate((0,0,0)); 
pickle.dump(D,open('/tmp/w/final.pkl','wb'))
from trimesh.ray.ray_pyembree import RayMeshIntersector as R
G=B['gown']; I=R(G); a=np.cross(u,[0,0,1]); a/=np.linalg.norm(a); b=np.cross(u,a); 
for t in (.8,3,5):
    w=[]
    for q in np.linspace(0,2*np.pi,24,endpoint=False):
        d=a*np.cos(q)+b*np.sin(q); l,_,_=I.intersects_location([p-u*t],[d],multiple_hits=True); k=np.sort(np.linalg.norm(l-(p-u*t),axis=1)); w.append(k[1]-k[0] if len(k)>1 else 0)
    print('depth',t,'thinnest wall mm',round(min(w),2),'median',round(float(np.median(w)),2))
