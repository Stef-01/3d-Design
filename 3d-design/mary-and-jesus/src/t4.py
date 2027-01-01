import sys; sys.path.insert(0,'/tmp/w')
from rnd import *; import ict, babywarp
W=babywarp.make()
def show(ex,az,el,p):
    reset(); v=ict.zup(W(ict.head(babywarp.ID,ex)))
    obj('f',v,ict.faces('face','back','mouth','sock'),(.9,.72,.62)); obj('t',v,ict.faces('gums'),(.8,.45,.42))
    obj('e',v,ict.faces('scl_l','scl_r'),(.92,.92,.92),rough=.4)
    c=(0,-3,1.0); lights(9,c); cam(az,el,c,60,lens=100); render(p,440,520,10)
sm=dict(mouthSmile=.75,cheekSquint=.8,eyeSquint=.3,jawOpen=.22,mouthUpperUp=.15,browInnerUp=.25,cheekPuff=.15)
ps=[]
for i,(e,a) in enumerate([({},0),({},-40),({},-90),(sm,0),(sm,-40),(sm,-75)]):
    show(e,a,0,f'/tmp/w/o/b{i}.png'); ps.append(f'/tmp/w/o/b{i}.png')
sheet(ps,'/tmp/w/o/baby.png',3)
