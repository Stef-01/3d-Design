from solids import *; import pickle
o=pickle.load(open('/tmp/w/parts.pkl','rb')); reset(); draw(o); w=sys.argv[1]
if w=='full': shoot('F',[((6,-4,85),a,3,92) for a in (0,-45,40,180)],(440,840),10)
if w=='close': shoot('C',[((9,-5,143),a,2,20) for a in (0,-35,30)],(620,620),16)
if w=='zoom': shoot('Z',[((9.5,-8,147),8,-2,10.5),((9.5,-8,147),44,-8,10.5),((20.5,-7,140),-5,0,8.8),((20.5,-7,140),-40,8,8.8)],(480,480),14)

if w=='hero':
    for i,(c,a,el,R,wh) in enumerate([((6,-4,84),-5,3,94,(760,1300)),((13,-6,141.5),-5,0,18.5,(1100,820))]):
        for ob in list(bpy.data.objects):
            if ob.type in('LIGHT','CAMERA'): bpy.data.objects.remove(ob)
        lights(R,c,yaw=a*.6); cam(a,el,c,R*(5.2 if i==0 else 6.5),lens=85); render(f'/tmp/w/o/hero{i}.png',*wh,20)
if w=='face3':
    for i,(c,a,el,R,wh) in enumerate([((13.5,-6,141.5),6,-2,17.5,(1100,820))]):
        lights(R,c,yaw=a*.6); cam(a,el,c,R*6.5,lens=85); render('/tmp/w/o/face3.png',*wh,20)
