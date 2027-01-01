"""thicker pegs on hands and feet, with matching holes"""
import pickle,numpy as np,manifold3d as mf,trimesh
D=pickle.load(open('/tmp/w/final_prepegs.pkl','rb')); B,F=D['body'],D['fine']; M=lambda m:mf.Manifold(mf.Mesh(np.asarray(m.vertices,'f4'),np.asarray(m.faces,'u4'))); back=lambda x:(lambda q:trimesh.Trimesh(q.vert_properties[:,:3],q.tri_verts,process=False))(x.to_mesh())
def cyl(p,q,r):
    p,q=np.array(p,float),np.array(q,float); d=q-p; h=np.linalg.norm(d); R=trimesh.geometry.align_vectors([0,0,1.],d/h)[:3,:3]; T=np.c_[R,p]; return mf.Manifold.cylinder(h,r,r,48).transform(T)
H={k:M(B[k]) for k in('gown','rust_upper')}
for k,host,r,pl,pd in (('mary_right_hand','rust_upper',2.5,8.,(.2,-1,.6)),('mary_left_hand','rust_upper',2.5,7.,None),('jesus_hand','gown',1.9,5.5,None),('jesus_foot_L','gown',2.4,5.,None),('jesus_foot_R','gown',2.4,5.,None)):
    m=F[k]['meta']; p=np.array(m['p'])+[0,0,17.]; a=np.array(m['a']); u=a if pd is None else np.array(pd)/np.linalg.norm(pd); h=M(F[k]['skin']); v0=h.volume()
    core=h.trim_by_plane(tuple(a),float(a@p)) if False else h
    h=h+cyl(p-u*pl,p+u*3.,r); H[host]=H[host]-cyl(p-u*(pl+.8),p+u*4.,r+.16)
    # anything of the wrist that sits round the peg inside the sleeve keeps its place
    F[k]['skin']=back(max(h.decompose(),key=lambda x:x.volume())); print(k,'cm3',round(v0/1000,2),'->',round(h.volume()/1000,2),'still touches host mm3',round((M(F[k]['skin'])^H[host]).volume(),2),'pieces',len(h.decompose()))
for k in H: ps=H[k].decompose(); H[k]=max(ps,key=lambda x:x.volume()); print(k,len(ps),'cm3',round(H[k].volume()/1000,1)); B[k]=back(H[k])
pickle.dump(D,open('/tmp/w/final.pkl','wb'))
