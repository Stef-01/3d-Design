import sys; sys.path.insert(0,'/tmp/w')
from rnd import *; import mh
ps=[]
for i,(m,az) in enumerate([(mh.BABY,0),(mh.BABY,-40),(mh.BABY,-90),(mh.WOMAN,-30)]):
    reset(); v=mh.zup(mh.body(m)); hd=v[np.unique(mh.F[(mh.G=='joint-head-2')])].mean(0); 
    obj('f',v,mh.grp('body'),(.85,.68,.58)); obj('e',v,mh.grp('helper-l-eye','helper-r-eye'),(.9,.9,.9))
    je=v[np.unique(mh.F[(mh.G=='joint-l-eye')])].mean(0); print(je,hd,v.min(0),v.max(0))
    c=(0,je[1],je[2]); R=abs(v[:,2].max()-je[2]); lights(R*1.5,c); cam(az,0,c,R*9,lens=100); p=f'/tmp/w/o/m{i}.png'; render(p,480,560,10); ps.append(p)
sheet(ps,'/tmp/w/o/mh.png',4)
