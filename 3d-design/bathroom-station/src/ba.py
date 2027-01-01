"""before / after scenes with the same cameras. ba.py old|new OUTDIR"""
import sys, os, json, numpy as np
which=sys.argv[1]; R='/mnt/project-files/3d-design/bathroom-station/'; sys.path.insert(0, R+('earlier/v4_slots_and_winder/src' if which=='old' else 'src'))
sys.argv=['scene.py',sys.argv[2]]
import scene, bath, things, trimesh
from shapes import *
D=sys.argv[1]; T=trimesh.transformations; C=bath.C
def lay(L,p,ax,a):
    M=T.rotation_matrix(np.radians(a),ax,p); o=[]
    for m,c in L: t=(m.copy() if isinstance(m,trimesh.Trimesh) else tm(m)); t.apply_transform(M); o.append((t,c))
    return o
def ex(L,n): 
    r=[]
    for i,(m,c) in enumerate(L):
        f=f'{D}/{n}_{i}.stl'; (m if isinstance(m,trimesh.Trimesh) else tm(m)).export(f); r.append(dict(stl=f,mat=c,sharp=38))
    return r
parts={}
for u in ('teeth','shave'):
    W,at,P=scene.U[u]; pl=things.placed(u,at) if which=='old' else things.placed(u,at,P['holder']); z=C['ridge']
    if which=='old':
        for k,a in (('brush0',-7),('brush1',6)):
            if k in pl: x,y=at['brush'][int(k[-1])]; pl[k]=lay(pl[k],[x,y,z],[0,1,0],a)
        if 'comb' in pl: pl['comb']=lay(pl['comb'],[*at['comb'],z],[0,1,0],4.5); pl['razor']=lay(pl['razor'],[*at['razor'],z],[1,0,0],9); pl['clip0']=lay(pl['clip0'],[*at['clip'][0],z],[0,1,0],-6); pl['clip1']=lay(pl['clip1'],[*at['clip'][1],at['clip_z'][1]],[0,1,0],7)
        if 'paste' in pl:
            q=np.load('/tmp/w/tube/k/oldlong_1.0_bumped.npz'); V,F,S=q['P']*1e3,q['T'],q['S']*1e3
            for _ in range(2): A=trimesh.remesh.subdivide(V,F,vertex_attributes=dict(S=S[:,None])); V,F,S=A[0],A[1],A[2]['S'][:,0]
            m=trimesh.Trimesh(trimesh.smoothing.filter_taubin(trimesh.Trimesh(V,F,process=False),iterations=6).vertices,F,process=False); f=S[F].mean(1); L=[(m.submesh([np.where((f>=a)&(f<b))[0]],append=True),c) for a,b,c in ((-1,62,'#FBFBFB|gloss'),(62,96,'#C8262E|gloss'),(96,999,'#FBFBFB|gloss'))]
            cap=tm(lathe([(0,18.9),(5.5,18.6),(6,16.5),(23,16.5),(24,15.7)])); M=np.eye(4); M[:3,:3]=q['R']; M[:3,3]=q['X']*1e3; cap.apply_transform(M); L.append((cap,'#C8262E|gloss')); xP,yP,_=at['paste']; pl['paste']=[(lay([(m,c)],[0,0,0],[0,0,1],0)[0][0].apply_translation([xP,yP,0]),c) for m,c in L]
    body=[p for p in scene.unit(u,False,x=0) if '_key' not in p['stl']]; parts[u]=body+[p for k,L in pl.items() for p in ex(L,f'{u}_{k}')]
    X=(lambda k: at[k][0] if isinstance(at[k],(tuple,list,np.ndarray)) else at[k])
    if u=='teeth': xb=np.mean([b if np.isscalar(b) else b[0] for b in at['brush']]); cams=dict(paste=(X('paste'),),brush=(xb,))
    else: xc=at['clip'] if np.isscalar(at['clip']) else at['clip'][0][0]; cams=dict(clip=((xc+X('comb'))/2,),razor=(X('razor'),))
    for n,(x,) in cams.items():
        zt={'paste':125,'brush':125,'clip':115,'razor':110}[n]; json.dump(dict(parts=parts[u],cam={'from':[x-130,-560,zt+230],'at':[x,0,zt],'fov':22 if n!='paste' else 27},res=[700,760]),open(f'{D}/{n}.json','w'))
