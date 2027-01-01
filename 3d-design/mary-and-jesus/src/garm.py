"""clothes made by inflating the body, then letting cloth settle on it.  python garm.py gown|bodice"""
from cloth import *
import feat
from scipy.spatial import cKDTree, ConvexHull
which=sys.argv[1]; reset(); _,_,M,B=mary_body(); X=B if which=='gown' else M
bv=X.pose(); bf=feat.tri(mh.grp('body')); n=feat.vnorm(bv,bf)
w=lambda *keys:X.W[:,[X.ix[b] for b in X.order if any(k in b for k in keys)]].sum(1)
arm=w('upperarm','lowerarm'); fore=w('lowerarm'); 
infl=(1.3+1.0*arm+.3*fore) if which=='gown' else (1.3+1.0*arm+1.0*fore)
infl=infl*(1-.8*w('wrist','finger','metacarpal','foot','toe'))
P=bv+n*infl[:,None]; vs=[P]; fs=[np.c_[bf,-np.ones(len(bf),int)]]
if which=='gown':
    leg=(w('upperleg','lowerleg','pelvis','spine05')>.5); q=bv[leg]+n[leg]*2.0; f0=(B.p('foot.L')+B.p('foot.R'))/2; q=np.concatenate([q,f0+np.array([[-5,-6,-4],[5,-6,-4],[-5,6,-4],[6,6,-4]])]); h=ConvexHull(q); hv=q; hf=h.simplices.copy()
    c=q.mean(0); 
    for i,t in enumerate(hf):
        a,b,d=q[t]; 
        if np.cross(b-a,d-a)@(a-c)<0: hf[i]=t[::-1]
    fs.append(np.c_[hf+len(P),-np.ones(len(hf),int)]); vs.append(hv)
o=obj('g',np.concatenate(vs),np.concatenate(fs))
m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=.6 if which=='gown' else 1.0
m=o.modifiers.new('sm','SMOOTH'); m.iterations=6
e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); q=e.to_mesh(); V=np.zeros(len(q.vertices)*3); q.vertices.foreach_get('co',V); V=V.reshape(-1,3); F=np.array([list(p.vertices)+[-1]*(4-len(p.vertices)) for p in q.polygons]); e.to_mesh_clear(); bpy.data.objects.remove(o)
_,near=cKDTree(P).query(V); fc=V[F[:,0]]; fn=near[F[:,0]]
hand=w('wrist','finger','metacarpal')>.55; foot=w('foot','toe')>.6; head=w('neck','head','jaw')>.5
if which=='gown':
    f0=(B.p('foot.L')+B.p('foot.R'))/2; nk=B.p('neck01'); kill=hand[fn]|(w('foot','toe')[fn]>.3)|(fc[:,2]<max(B.p('foot.L')[2],B.p('foot.R')[2])+1.6)|(head[fn]&(fc[:,2]>nk[2]+1.2)); pinf=lambda V:(np.linalg.norm(V-nk,axis=1)<6.2)&(V[:,2]>nk[2]-1.0)
else:
    kill=hand[fn]|(fc[:,2]<99.5)|((fc[:,2]>131)&(np.hypot(fc[:,0]-1.2,fc[:,1])<9)); pinf=lambda V:((V[:,2]<101.2)&(np.hypot(V[:,0]-3,V[:,1]+2)<18))|(V[:,2]>128.5)&(np.hypot(V[:,0]-1.2,V[:,1])<12)
F=F[~kill]
import trimesh; tm=trimesh.Trimesh(V,feat.tri(F),process=False); cc=trimesh.graph.connected_components(tm.face_adjacency,min_len=50); big=max(cc,key=len); vv=np.zeros(len(V),bool); vv[tm.faces[big].ravel()]=True; F=F[vv[F[:,0]]]
ids=np.unique(F[F>=0]); mp=np.full(len(V),-1); mp[ids]=np.arange(len(ids)); V=V[ids]; F=np.where(F<0,-1,mp[F]); pin=np.where(pinf(V))[0]; print('verts',len(V),'pins',len(pin),flush=True)
collider('baby',bv-n*.2,np.c_[bf,-np.ones(len(bf),int)],.3,8)
o=cloth(which,V,F,pin,None,frames=45 if which=='gown' else 40,bend=.8,mass=.25,qual=6,selfcol=which=='gown',dist=.25)
print('disp',np.percentile(np.linalg.norm(o-V,axis=1),[50,90,99,100])); np.savez(f'/tmp/w/{which}.npz',v=o,f=F)
