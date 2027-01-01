import sys; sys.path.insert(0,'/tmp/w')
from rnd import *; import ict, faces
def show(v,c,R,D,az,el,p,col):
    reset(); v=ict.zup(v)
    obj('f',v,ict.faces('face','back','mouth','sock'),col); obj('t',v,ict.faces('gums'),(.8,.45,.42))
    obj('e',v,ict.faces('scl_l','scl_r'),(.92,.92,.92),rough=.4)
    lights(R,c); cam(az,el,c,D,lens=100); render(p,440,520,10)
which=sys.argv[1]; ps=[]
if which=='b':
    B=dict(cheekSquint=.8,eyeSquint=.25,browInnerUp=.35,browOuterUp=.2)
    E=[dict(B,mouthSmile=1.0,jawOpen=.2,mouthUpperUp=.1),dict(B,mouthSmile=1.1,jawOpen=.3,mouthLowerDown=.2,mouthStretch=-.3),dict(B,mouthSmile=1.0,jawOpen=.1,mouthUpperUp=-.1,mouthDimple=.3)]
    for i,e in enumerate(E):
        for a in (0,-45): p=f'/tmp/w/o/b{i}{a}.png'; show(faces.baby(e),(0,-3,1.0),9,60,a,0,p,(.9,.72,.62)); ps.append(p)
else:
    L=dict(eyeBlink=.35,eyeLookDown=.5)
    E=[dict(L,browInnerUp=.7,browDown=.35,mouthSmile=.25,mouthFrown=.2),dict(L,browInnerUp=1.0,browDown=.5,mouthSmile=.3,mouthFrown=.45,mouthPress=.2,mouthShrugLower=.2,cheekSquint=.2),dict(L,browInnerUp=1.2,browDown=.3,browOuterUp=-.3,mouthSmile=.35,mouthFrown=.1,mouthStretch=.1,eyeSquint=.3)]
    for i,e in enumerate(E):
        for a in (0,-45): p=f'/tmp/w/o/a{i}{a}.png'; show(faces.mary(e),(0,-4,1.0),11,72,a,0,p,(.88,.72,.62)); ps.append(p)
sheet(ps,f'/tmp/w/o/{which}.png',6)
