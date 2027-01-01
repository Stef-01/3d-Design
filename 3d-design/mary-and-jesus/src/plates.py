"""lay the parts out for the A2L and write the project files.  python plates.py [names]"""
import sys, pickle, numpy as np, trimesh, os
sys.path.insert(0,'/mnt/project-files/skills/3d-design/_check'); import a2l_project as A
OUT='/tmp/w/print'; os.makedirs(OUT,exist_ok=True)
D=pickle.load(open('/tmp/w/final.pkl','rb')); B,F,K=D['body'],D['fine'],D['cuts']['cuts']
HEX=dict(blue='#0056B8',brown='#9D432C',gold='#E4BD68',white='#FFFFFF',skin='#D3B7A7',dark='#4D3324',caramel='#AE835B')
BASIC,MATTE='Bambu PLA Basic @BBL A2L 0.4 nozzle','Bambu PLA Matte @BBL A2L 0.4 nozzle'
BED=(330,320)
def Rx(t): t=np.radians(t); c,s=np.cos(t),np.sin(t); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def Rz(t): t=np.radians(t); c,s=np.cos(t),np.sin(t); return np.array([[c,-s,0],[s,c,0],[0,0,1.]])
def align(a,b=(0,0,1.)):
    return trimesh.geometry.align_vectors(np.asarray(a,float),b)[:3,:3]
def trim(m):
    import manifold3d as mf
    a=mf.Manifold(mf.Mesh(m.vertices.astype('f4'),m.faces.astype('u4'))).trim_by_plane((0,0,1),0.); q=a.to_mesh(); return trimesh.Trimesh(q.vert_properties[:,:3],q.tri_verts,process=False)
def put(parts,R,xy,sink=0.):
    """parts=[(mesh,slot)] turned by R, centred at xy, standing on the plate"""
    ms=[(trimesh.Trimesh(m.vertices@np.asarray(R).T,m.faces,process=False),s) for m,s in parts]; b=np.array([m.bounds for m,_ in ms]); lo=b[:,0].min(0); hi=b[:,1].max(0)
    d=np.array([xy[0]-(lo[0]+hi[0])/2,xy[1]-(lo[1]+hi[1])/2,-lo[2]-sink]); 
    for m,_ in ms: m.apply_translation(d)
    if sink: ms=[(trim(m) if m.bounds[0][2]<-.001 else m,s) for m,s in ms]
    return ms
COMMON=dict(enable_support='1',support_type='tree(auto)',support_threshold_angle='30',support_on_build_plate_only='0',brim_type='auto_brim',seam_position='back')
def body(walls=2,fill=6,pat='adaptivecubic',**k): return dict(COMMON,wall_loops=str(walls),sparse_infill_density=f'{fill}%',sparse_infill_pattern=pat,top_shell_layers='5',bottom_shell_layers='4',**k)
IS_BASIC=dict(blue=1,brown=1,gold=1)
def mixed(cols,extra):
    import json
    a,b=[A.settings([HEX[c] for c in cols],f,extra or {}) for f in (BASIC,MATTE)]; pf=set(json.load(open(f'{A.TPL}/per_filament_keys.json')))|{'filament_settings_id','filament_ids'}; n=len(cols)
    for k in pf:
        if isinstance(a.get(k),list) and len(a[k])==n==len(b[k]): a[k]=[(a if IS_BASIC.get(c) else b)[k][i] for i,c in enumerate(cols)]
    for k,v in (extra or {}).items(): a[k]=v
    return a
def save(name,items,cols,fil=BASIC,process='0.20mm Standard @BBL A2L',extra=None):
    A.PROCESS=process; S=mixed(cols,extra); p=f'{OUT}/{name}.3mf'; A.write(p,items,S)
    b=np.array([m.bounds for it in items for m,_ in it]); print(name,'parts',len(items),'x',b[:,0,0].min().round(1),b[:,1,0].max().round(1),'y',b[:,0,1].min().round(1),b[:,1,1].max().round(1),'tall',b[:,1,2].max().round(1),flush=True)
LEAN=25
def face(k,slot,lean=LEAN,turn=0):
    R=F[k]['meta']['R']; return [(F[k][c],slot[c]) for c in ('skin','dark','white','lips') if c in F[k]],Rz(turn)@Rx(-lean)@R.T
def limb(k):   # stands on its joint end, fingers up
    if k=='jesus_hand':   # lies down, back of the hand up, so the layers run along its thin peg instead of across it
        x=np.array(F[k]['meta']['a']); x=x/np.linalg.norm(x); z=np.array([0,-1.,0]); z=z-x*(z@x); z/=np.linalg.norm(z); return [(F[k]['skin'],1)],np.array([x,np.cross(z,x),z])
    return [(F[k]['skin'],1)],align((.2,-1,.6) if k=='mary_right_hand' else F[k]['meta']['a'])
FINE='0.16mm High Quality @BBL A2L'
def p_faces():
    sl=dict(skin=1,dark=2,white=3,lips=4); a,ra=face('mary_face',sl); b,rb=face('jesus_head',sl)
    save('1_faces',[put(a,ra,(130,160)),put(b,rb,(205,160))],['skin','dark','white','brown'],MATTE,FINE,dict(COMMON,wall_loops='3',sparse_infill_density='15%',enable_prime_tower='1',wipe_tower_x=['40'],wipe_tower_y=['215'],flush_into_infill='1',support_threshold_angle='35'))
def p_test(): save('0_face_test',[put([(D['test'],1)],np.eye(3),(165,150)),put([(B['pin'],1)],np.eye(3),(165,200))],['skin'],MATTE,FINE,dict(COMMON,wall_loops='2',sparse_infill_density='12%',sparse_infill_pattern='lightning'))
def p_scarf2(): save('5_scarf_leaves',[put([(D['body2']['gold'],1),(D['body2']['leaves'],2)],np.eye(3),(165,160))],['gold','brown'],BASIC,'0.20mm Standard @BBL A2L',body(2,10,enable_prime_tower='1',wipe_tower_x=['40'],wipe_tower_y=['215'],flush_into_infill='1'))
def p_hands():
    ks=['mary_right_hand','mary_left_hand','jesus_hand','jesus_foot_L','jesus_foot_R']; save('2_hands_feet',[put(*limb(k),(95+i*35,160)) for i,k in enumerate(ks)],['skin'],MATTE,FINE,dict(COMMON,wall_loops='3',sparse_infill_density='25%',brim_type='outer_only',brim_width='5'))
def p_hair(): R=F['jesus_hair']['meta']['R']; save('3_jesus_hair',[put([(F['jesus_hair']['hair'],1)],Rx(-90)@R.T,(165,160))],['caramel'],MATTE,FINE,dict(COMMON,wall_loops='3',sparse_infill_density='15%'))
def p_gown(): save('4_gown',[put([(B['gown'],1)],np.eye(3),(165,160))],['white'],MATTE,'0.16mm Standard @BBL A2L',body(3,10))
def p_scarf(): save('5_scarf',[put([(B['gold'],1)],np.eye(3),(165,160))],['gold'],BASIC,'0.16mm Standard @BBL A2L',body(2,10))
def p_blue(): 
    for n,k in (('6_cloak_lower','blue_lower'),('7_cloak_upper','blue_upper')): save(n,[put([(B[k],1)],np.eye(3),(165,160),.35 if 'lower' in k else 0)],['blue'],extra=body())
def p_rust():
    for n,k in (('8_dress_lower','rust_lower'),('9_dress_upper','rust_upper')): save(n,[put([(B[k],1)],np.eye(3),(165,160),.35 if 'lower' in k else 0)],['brown'],extra=body())
def p_base(): save('10_base_pins',[put([(B['base'],1)],np.eye(3),(165,130))]+[put([(B['pin'],1)],np.eye(3),(60+i*20,260)) for i in range(8)]+[put([(F['mary_hair']['dark'],1)],Rx(0)@F['mary_hair']['meta']['R'].T,(265,265))],['dark'],MATTE,extra=body(3,12))
if __name__=='__main__':
    for n in (sys.argv[1:] or ['test','faces','hands','hair','gown','scarf','scarf2','blue','rust','base']): globals()['p_'+n]()
