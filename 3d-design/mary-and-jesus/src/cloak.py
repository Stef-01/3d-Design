from cloth import *
reset()
v,f,M,B=mary_body(); obs=[obj('body',v,f)]
for nme,th_ in (('dress',2.0),('scarf',1.6),('bodice',1.5)):
    q=np.load(f'/tmp/w/{nme}.npz'); o=obj(nme,q['v'],q['f']); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=th_; m.offset=0; obs.append(o)
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); VV=[];FF=[];n0=0
for o in obs:
    e=o.evaluated_get(dg); q=e.to_mesh(); VV+= [tuple(x.co) for x in q.vertices]; FF+=[tuple(i+n0 for i in p.vertices) for p in q.polygons]; n0=len(VV); e.to_mesh_clear()
for o in obs: bpy.data.objects.remove(o)
o=obj('u',VV,FF); m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=1.3; m=o.modifiers.new('sm','SMOOTH'); m.iterations=2
e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); q=e.to_mesh(); cv=[tuple(x.co) for x in q.vertices]; cf=[tuple(p.vertices) for p in q.polygons]; e.to_mesh_clear(); bpy.data.objects.remove(o); print('collider',len(cv),flush=True)
collider('all',cv,cf,.6,10); collider('floor',[(-150,-150,0),(150,-150,0),(150,150,0),(-150,150,0)],[(0,1,2,3)],.4,25)
yaw=scene.CFG['body_yaw']; C=np.array([1.2,0.2]); 
K=300; n=74; gap=np.radians(98); fw=np.radians(-64)     # front direction
th=np.linspace(fw+gap/2,fw+2*np.pi-gap/2,K)
r0=15.5; L=124
nz=lambda t:135.5
P=[];
al=np.radians(46)
for i in range(n):
    s=i/(n-1); r=r0+3+L*s*np.sin(al)+(2.6*np.sin(19*th)+1.6*np.sin(11*th+1))*min(1,s*4); P.append(np.stack([C[0]+r*np.cos(th),C[1]+r*np.sin(th),148-L*s*np.cos(al)+0*th+0*s],1))
P=np.array(P).reshape(-1,3)
# neckline target : low at front, high at nape, resting on shoulders
a=(th-fw); h=(1-np.cos(a))/2     # 0 front ..1 back
tr=10.6+3.4*np.abs(np.sin(a)); T=np.stack([C[0]+tr*np.cos(th),C[1]+tr*np.sin(th),126+9.5*h**.7],1)
o=cloth('cloak',P,grid_faces(n,K),np.arange(K),T,frames=95,tf=36,selfcol=False,bend=.9,qual=5)
np.savez('/tmp/w/cloak.npz',v=o,f=np.array(grid_faces(n,K)))
