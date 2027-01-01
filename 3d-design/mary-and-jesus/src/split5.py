"""stage 5: rust leaf pattern in the scarf (1 mm deep) and the small one-colour face test"""
from split import *
import manifold3d as mf, split4_simp as ss
from scipy.spatial import cKDTree
T='/tmp/w/'; D=pickle.load(open(T+'final.pkl','rb')); K=D['cuts']; o=pickle.load(open(T+'parts.pkl','rb')); s,bot=K['s'],K['bot']; UP=17.
G=D['body']['gold']; V=(o['scarf'][0]-[0,0,bot])*s+[0,0,UP]; f=np.asarray(o['scarfpat'],float)
g=Grid(G.bounds[0]-2,G.bounds[1]+2,.35); import split; split.VX=.35
c=g.cover(G.vertices,G.faces); b=c>.5; d=edt.edt(b.astype('u1'))*.35; sh=np.argwhere(b&(d<1.35)); P=sh*.35+g.lo; k=cKDTree(V); dd,ii=k.query(P,k=4,distance_upper_bound=2.2); ok=np.isfinite(dd).all(1); fv=np.full(len(P),-1.); w=1/(dd[ok]+.15); fv[ok]=(f[ii[ok]]*w).sum(1)/w.sum(1)
pat=np.zeros(b.shape,bool); q=sh[fv>0]; pat[tuple(q.T)]=True; pat=ndi.binary_opening(pat,iterations=1)
l,n=ndi.label(pat); z=ndi.sum_labels(np.ones_like(l),l,range(1,n+1)); pat&=np.isin(l,np.where(z*.35**3>4)[0]+1); log('leaves',n,'kept',int((z*.35**3>4).sum()),'cm3',round(pat.sum()*.35**3/1000,1))
tot=ndi.gaussian_filter(c,.5); pb=ndi.gaussian_filter(pat.astype('f4'),.6)
a=mesh(np.minimum(tot,pb),g,'leaves',.01,60); r=mesh(np.minimum(tot,1-pb),g,'ground',.01,60); D['body2']=dict(gold=ss.simp(r,300000),leaves=ss.simp(a,300000)); log({k:(round(v.volume/1000,1),v.is_watertight,len(v.faces)) for k,v in D['body2'].items()})
# face test: both faces and the hair cap in one colour, held in their true places on a small stand that also tests the pin fit
F=D['fine']; M=lambda m:mf.Manifold(mf.Mesh(m.vertices.astype('f4'),m.faces.astype('u4')))
ma,je,ha=F['mary_face']['all'],F['jesus_head']['all'],F['jesus_hair']['hair']; print('mary',ma.bounds.round(1),'jesus',je.bounds.round(1),'hair',ha.bounds.round(1))
Z0=359.5; col=lambda Q,x0,x1,y0,y1:mf.Manifold.hull_points(np.r_[Q,[[x,y,Z0+1] for x in(x0,x1) for y in(y0,y1)]].astype('f4'))
R=F['mary_face']['meta']['R']; q=ma.vertices@R; Q=ma.vertices[(q[:,1]>q[:,1].max()-9)&(ma.vertices[:,2]<ma.bounds[0][2]+22)]; Q=Q.mean(0)+(Q-Q.mean(0))*.82
J=je.vertices[je.vertices[:,2]<je.bounds[0][2]+3.]; J=J.mean(0)+(J-J.mean(0))*.9
slab=mf.Manifold.cube((92,46,4)).translate((2,-30,Z0)); boss=mf.Manifold.cylinder(12.2,7.5,7.5,48).translate((12,8,Z0))
st=slab+boss+col(Q,Q[:,0].min(),Q[:,0].max(),-8,12)+col(J,J[:,0].min(),J[:,0].max(),J[:,1].min(),J[:,1].max())-mf.Manifold.cylinder(11.2,3.12,3.12,40).translate((12,8,Z0+1.01)); 
tp=st+M(ma)+M(je)+M(ha)+M(F['mary_hair']['dark']); pc=tp.decompose(); log('bits',len(pc),sorted([round(x.volume(),2) for x in pc])[-4:]); tp=max(pc,key=lambda x:x.volume()); tm=ss.simp((lambda q:trimesh.Trimesh(q.vert_properties[:,:3],q.tri_verts,process=False))(tp.to_mesh()),400000); log('test piece',tm.is_watertight,(tm.bounds[1]-tm.bounds[0]).round(1),'cm3',round(tm.volume/1000,1),'pieces',tm.body_count); D['test']=tm
pickle.dump(D,open(T+'final.pkl','wb')); log('saved')
