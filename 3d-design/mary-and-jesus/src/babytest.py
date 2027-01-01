from solids import *
import sys
def one(bx,ch):
    faces.CH=ch; H=scene.heads(scene.CFG,scene.MARY,bx); reset(); fs=ict.faces('face','back','mouth','sock'); v=H['b']
    V,T=sub(v,fs,1); lm=lipsoft(); lv,lt=sub(np.c_[lm,ict.N[:,1:]],fs,1); x=obj('s',V,T,(.93,.77,.68)); x.data.materials.append(mat('l',(.88,.60,.54))); x.data.polygons.foreach_set('material_index',(lv[lt][:,:,0].mean(1)>.5).astype(int))
    FB=ict.faces('face','back'); nv=11248; rb,G=hair.subd(faces.baby({})[:nv],FB,2); pb,_=hair.subd(v[:nv],FB,2); obj('h',*hair.soft_curls(rb,pb,G),(.66,.43,.20),rough=.65)
    for s in 'lr':
        P,F,kd=scene.eyeball(H['eb'][s][0],H['eb'][s][1]*.985,H['bt'],iris=.66); e=obj('e',P,F,(.93,.92,.90)); e.data.materials.append(mat('i',(.20,.11,.07),.3)); e.data.polygons.foreach_set('material_index',kd.astype(int)); obj('w',*feat.brow(v,s,.20,.07,.07),(.66,.46,.26))
    return H
J=scene.JES
J=dict(J,jawOpen=.02,mouthStretch=-.35,mouthRollUpper=0,cheekSquint=.8,eyeSquint=.15,eyeWide=.25,mouthPucker=0)
VS=[(dict(J,mouthSmile=1.1),(.7,25,.30,.18,.42)),(dict(J,mouthSmile=1.4,mouthStretch=-.5),(.6,20,.28,.15,.40)),(dict(J,mouthSmile=1.25,jawOpen=.07,mouthDimple=.3),(.6,20,.34,.15,.55))]
ps=[]
for n,(bx,ch) in enumerate(VS):
    H=one(bx,ch); c=tuple(H['cb']+[1.5,2,.3])
    for i,(a,e) in enumerate(((8,0),(-40,8))):
        for ob in list(bpy.data.objects):
            if ob.type in('LIGHT','CAMERA'): bpy.data.objects.remove(ob)
        lights(10,c,yaw=a*.8); cam(a,e,c,66,lens=85); p=f'/tmp/w/o/BT_{n}_{i}.png'; render(p,330,380,8); ps.append(p)
sheet(ps,'/tmp/w/o/BT.png',6)
