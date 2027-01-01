import sys; sys.path.insert(0,'/tmp/w')
from rnd import *; import scene,ict,mh,feat,numpy as np
names=sys.argv[2].split(','); azs=[float(a) for a in sys.argv[3].split(',')]; close=len(sys.argv)>4 and sys.argv[4]
from t7 import build
ps=[]
H=build(scene.MARY,scene.JES)
import t9; t9.add_hair(H)
M,B=scene.bodies(); f=mh.grp('body')
for X,col,zc in ((M,(.86,.70,.60),139),(B,(.9,.9,.88),scene.CFG['b_head']['pivot'][2]-1)):
    v=X.pose(); obj('B',v,f[(v[f][:,:,2].max(1)<zc)],col)
C=dict(dress=(.62,.25,.16),bodice=(.62,.25,.16),cloak=(.16,.36,.60),scarf=(.80,.58,.24),gown=(.95,.94,.90))
for n in names:
    d=np.load(f'/tmp/w/{n}.npz'); o=obj(n,d['v'],d['f'],C.get(n,(.5,.5,.5)),rough=.7)
    if n!='gown': 
        m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.5
c=(8,-4,143) if close=='close' else (5,-4,86); R=22 if close=='close' else 88
for i,az in enumerate(azs):
    for o in list(bpy.data.objects):
        if o.type in('LIGHT','CAMERA'): bpy.data.objects.remove(o)
    lights(R,c,yaw=0 if abs(az)<100 else 180); cam(az,4,c,R*6,lens=85); p=f'/tmp/w/o/{sys.argv[1]}_{i}.png'; render(p,*((640,640) if close else (460,860)),10); ps.append(p)
sheet(ps,f'/tmp/w/o/{sys.argv[1]}.png',len(ps))
