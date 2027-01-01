import sys; sys.path.insert(0,'/tmp/w')
from rnd import *; import scene,ict,mh,feat,hair,faces,numpy as np
from t7 import build
def add_hair(H,cfg=scene.CFG):
    FB=ict.faces('face','back'); nv=11248
    def raw(k): return (faces.mary({}) if k=='m' else faces.baby({}))[:nv]
    rm,G=hair.subd(raw('m'),FB,1); pm,_=hair.subd(H['m'][:nv],FB,1); V,F=hair.mary_hair(rm,pm,G); obj('hm',V,F,(.20,.12,.08),rough=.6)
    rb,G=hair.subd(raw('b'),FB,1); pb,_=hair.subd(H['b'][:nv],FB,1); cap,cur=hair.baby_hair(rb,pb,G); obj('hb',*cap,(.60,.38,.17),rough=.6)
    for V,F in cur: obj('c',V,F,(.60,.38,.17),rough=.6)
    print('curls',len(cur)//3)
if __name__=='__main__':
    H=build(scene.MARY,scene.JES); add_hair(H); ps=[]
    for n,col in (('scarf',(.80,.58,.24)),):
        import os
        if os.path.exists(f'/tmp/w/{n}.npz'):
            d=np.load(f'/tmp/w/{n}.npz'); o=obj(n,d['v'],d['f'],col,rough=.7); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.5; m.offset=1
    for i,(az,el,c,R) in enumerate([(0,3,(12,-6,145),17),(-45,3,(12,-6,145),17),(50,5,(12,-6,145),17),(180,15,(12,-6,145),17)]):
        for o in list(bpy.data.objects):
            if o.type in('LIGHT','CAMERA'): bpy.data.objects.remove(o)
        lights(R,c,yaw=0 if abs(az)<100 else 180); cam(az,el,c,R*6.6,lens=85); p=f'/tmp/w/o/h{i}.png'; render(p,480,480,10); ps.append(p)
    sheet(ps,'/tmp/w/o/h.png',4)
