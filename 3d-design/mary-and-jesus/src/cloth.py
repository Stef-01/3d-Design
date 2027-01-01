import sys; sys.path.insert(0,'/tmp/w')
from rnd import *; import scene,ict,mh,numpy as np,time
from pose import nrm
def collider(name,v,f,thick=.6,fr=8):
    o=obj(name,v,f); m=o.modifiers.new('c','COLLISION'); o.collision.thickness_outer=thick; o.collision.thickness_inner=2.0; o.collision.cloth_friction=fr; o.collision.damping=.6; return o
def grid_faces(n,k,wrap=False):
    f=[]
    for i in range(n-1):
        for j in range(k if wrap else k-1): f.append([i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j])
    return f
def cloth(name,V,F,pin,target=None,frames=120,tf=40,mass=.35,bend=2.0,tension=18,selfcol=True,qual=7,shrink=0.0,dist=.5,air=1.5,pinw=None):
    s=bpy.context.scene; s.frame_start=1; s.frame_end=frames; s.unit_settings.scale_length=.01; s.gravity=(0,0,-980)
    s.gravity=(0,0,-9.81*30)   # units are cm; scaled down for stability
    o=obj(name,V,F); g=o.vertex_groups.new(name='pin')
    if pinw is None:
        g.add([int(i) for i in pin],1.0,'REPLACE')
    else:
        for i,w in zip(pin,pinw): g.add([int(i)],float(w),'REPLACE')
    if target is not None:
        o.shape_key_add(name='B'); k=o.shape_key_add(name='T')
        co=np.array(V,float).copy(); co[pin]=target; k.data.foreach_set('co',co.ravel())
        k.value=0; k.keyframe_insert('value',frame=1); k.value=1; k.keyframe_insert('value',frame=tf)
    m=o.modifiers.new('cl','CLOTH'); c=m.settings; c.quality=qual; c.mass=mass; c.tension_stiffness=tension; c.compression_stiffness=tension; c.shear_stiffness=5; c.bending_stiffness=bend; c.air_damping=air
    c.vertex_group_mass='pin'; c.shrink_min=shrink
    cs=m.collision_settings; cs.collision_quality=3; cs.distance_min=dist; cs.use_self_collision=selfcol; cs.self_distance_min=.45; cs.self_friction=3
    m.point_cache.frame_start=1; m.point_cache.frame_end=frames
    t=time.time()
    for fr in range(1,frames+1):
        s.frame_set(fr)
        if fr%20==0: print(name,fr,round(time.time()-t,1),flush=True)
    dg=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(dg); me=e.to_mesh(); out=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',out); return out.reshape(-1,3)
def mary_body(): 
    M,B=scene.bodies(); f=mh.grp('body'); v=M.pose(); return v,f[(v[f][:,:,2].max(1)<139)],M,B
