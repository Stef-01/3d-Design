import sys; sys.path.insert(0,'/tmp/w')
from rnd import *; import ict
rng=np.random.default_rng(3); ps=[]
import os
os.makedirs('/tmp/w/o',exist_ok=True)
sets=[{}]+[{int(k):s} for k in range(0,11) for s in (2.0,)]
for i,idn in enumerate(sets):
    reset(); v=ict.zup(ict.head(idn))
    obj('f',v,ict.faces('face','back','mouth','sock'),(.85,.68,.58))
    obj('e',v,ict.faces('scl_l','scl_r'),(.95,.95,.95),rough=.2); obj('i',v,ict.faces('iris_l','iris_r'),(.2,.1,.05),rough=.2)
    c=(0,-4,-1); lights(12,c); cam(-30,0,c,75); p=f'/tmp/w/o/i{i}.png'; render(p,380,460,12); ps.append(p)
sheet(ps,'/tmp/w/o/ident.png',6)
