from cloth import *
import trimesh, feat
from trimesh.transformations import translation_matrix
reset(); v,f,M,B=mary_body(); 
B=M; bv=v; bf=feat.tri(mh.grp('body')); zc=scene.CFG['b_head']['pivot'][2]
n=feat.vnorm(bv,bf)
w=lambda keys:B.W[:,[B.ix[b] for b in B.order if any(k in b for k in keys)]].sum(1)
hand=w(('wrist','finger','metacarpal'))>.5; foot=w(('foot','toe'))>.5; headm=bv[:,2]>zc-1.0
arm=w(('upperarm','lowerarm'))
infl=1.6+.9*arm+.5*w(('lowerarm',))
bad0=(bv[:,2]<98)|(bv[:,2]>133)
P=bv+n*infl[:,None]
bad=hand|foot|headm|bad0; fk=bf[~bad[bf].any(1)]
used=np.unique(fk); keep=trimesh.Trimesh(P,fk,process=False)
tm=trimesh.Trimesh(P,fk,process=True); trimesh.repair.fill_holes(tm)
objs=[]
o=obj('g',np.array(tm.vertices),np.c_[tm.faces,-np.ones(len(tm.faces),int)])
m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=1.0
m=o.modifiers.new('sm','SMOOTH'); m.iterations=6
e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); q=e.to_mesh(); V=np.zeros(len(q.vertices)*3); q.vertices.foreach_get('co',V); V=V.reshape(-1,3); F=np.array([list(p.vertices) if len(p.vertices)==4 else list(p.vertices)+[-1] for p in q.polygons]); e.to_mesh_clear(); bpy.data.objects.remove(o)
from scipy.spatial import cKDTree
# openings: neck, wrists, hem
fc=np.array([V[[i for i in a if i>=0]].mean(0) for a in F]); kill=np.zeros(len(F),bool)
kill|=(fc[:,2]>131.5)&(np.abs(fc[:,0]-1)<9); kill|=fc[:,2]<99.6
for S in 'LR':
    c=B.p('wrist.'+S); d=nrm(B.p('finger3-1.'+S)-c); kill|=((fc-c)@d>-.6)&(np.linalg.norm(fc-c,axis=1)<5)
F=F[~kill]; ids=np.unique(F[F>=0]); mp=np.full(len(V),-1); mp[ids]=np.arange(len(ids)); V=V[ids]; F=np.where(F<0,-1,mp[F]); print('gown verts',len(V))

fc2=bf[~((w(('upperarm','lowerarm'))>.2)|hand|foot|headm)[bf].any(1)]
collider('baby',bv-n*.5,np.c_[bf,-np.ones(len(bf),int)],.3,6)
pin=np.where((V[:,2]<101)|((V[:,2]>129.5)&(np.abs(V[:,0]-1)<11)))[0]; T=V[pin]
o=cloth('bodice',V,F,pin,T,frames=50,tf=15,bend=1.0,mass=.2,qual=6,selfcol=False,dist=.2)
print('disp',np.linalg.norm(o-V,axis=1).max(),np.percentile(np.linalg.norm(o-V,axis=1),[50,90,99]))
np.savez('/tmp/w/bodice.npz',v=o,f=F)
