
import sys; sys.path.insert(0,'/tmp/w')
from rnd import *; import scene,ict,mh,numpy as np
H=scene.heads(); M,B=scene.bodies()
def build(body=True):
    reset()
    for k,col in (('m',(.86,.70,.60)),('b',(.92,.76,.67))):
        v=H[k]; obj(k,v,ict.faces('face','back','mouth','sock','gums'),col)
        tgt=H['cb'] if k=='m' else H['cm']
        for s,(c,r) in H['e'+k].items():
            P,F,kd=scene.eyeball(c,r*.985,tgt); o=obj('e',P,F,(.93,.92,.90),rough=.35); o.data.materials.append(mat('i',(.25,.14,.08),.3)); o.data.polygons.foreach_set('material_index',kd.astype(int))
    if body:
        f=mh.grp('body')
        for X,col,zc in ((M,(.35,.45,.65),139),(B,(.9,.9,.9),scene.CFG['b_head']['pivot'][2]-3)):
            v=X.pose(); g=f[(v[f][:,:,2].max(1)<zc)]; obj('B',v,g,col)
    return H
views=dict(hand=[((12,-10,122),0,5,300,85),((12,-10,122),-50,5,300,85),((12,-10,122),50,10,300,85),((12,-10,122),0,65,300,85)],face=[((13,-6,143),0,0,115,85),((13,-6,143),-35,0,115,85),((13,-6,143),35,5,115,85)],
 full=[((6,-5,85),0,3,520,85),((6,-5,85),-50,3,520,85),((6,-5,85),50,3,520,85),((6,-5,85),180,3,520,85)])
w=sys.argv[1]; ps=[]
for i,(c,az,el,D,le) in enumerate(views[w]):
    build(); lights(dict(face=16,hand=36).get(w,90),c); cam(az,el,c,D,lens=le); p=f'/tmp/w/o/s{w}{i}.png'; render(p,*dict(face=(640,560),hand=(460,460)).get(w,(420,860)),12); ps.append(p)
sheet(ps,f'/tmp/w/o/s{w}.png',len(ps))
