import sys; sys.path.insert(0,'/tmp/w')
from rnd import *; import scene,ict,mh,feat,numpy as np
def build(mx,bx,cfg=scene.CFG):
    H=scene.heads(cfg,mx,bx); reset()
    for k,col in (('m',(.87,.71,.61)),('b',(.93,.77,.68))):
        v=H[k]; fs=ict.faces('face','back','mouth','sock','gums'); fs=fs[(ict.N[fs][:,:,1].min(1)>(-11.5 if k=='m' else -10.5))]; o=obj(k,v,fs,col); o.data.materials.append(mat('lip',(.72,.36,.33) if k=='m' else (.80,.45,.42)))
        lm=np.array([feat.LIP[[a for a in f if a>=0]].all() for f in fs]); o.data.polygons.foreach_set('material_index',lm.astype(int))
        tgt=H['cb'] if k=='m' else H['cm']
        for s,(c,r) in H['e'+k].items():
            P,F,kd=scene.eyeball(c,r*.985,tgt); o=obj('e',P,F,(.93,.92,.90),rough=.35); o.data.materials.append(mat('i',(.22,.12,.07),.3)); o.data.polygons.foreach_set('material_index',kd.astype(int))
            P,F=feat.brow(v,s,*((.30,.10,.14) if k=='m' else (.22,.08,.10))); obj('w',P,F,(.25,.15,.09) if k=='m' else (.62,.42,.24))
    return H
def shots(name,sets,views,wh=(560,520),lens=85):
    ps=[]
    for i,(mx,bx) in enumerate(sets):
        H=build(mx,bx)
        for w,(who,az,el) in enumerate(views):
            for o in list(bpy.data.objects):
                if o.type in('LIGHT','CAMERA'): bpy.data.objects.remove(o)
            c={'m':H['cm']+[-1,1,-2.5],'b':H['cb']+[1.5,1,-1.5],'p':(H['cm']+H['cb'])/2+[0,0,-2]}[who]; R={'m':12,'b':9,'p':16}[who]
            lights(R,c); cam(az,el,c,R*(7.5),lens=lens); p=f'/tmp/w/o/{name}_{i}_{w}.png'; render(p,*wh,12); ps.append(p)
    sheet(ps,f'/tmp/w/o/{name}.png',len(views))
if __name__=='__main__':
    M=scene.MARY; J=scene.JES
    if sys.argv[1]=='m':
        base=dict(browInnerUp=1.35,browDown=.6,browOuterUp=-.25,mouthSmile=.18,mouthFrown=.4,mouthPress=.1,mouthShrugLower=.25,cheekSquint=.15,eyeBlink=-.12)
        shots('m',[(base,J),(dict(base,browInnerUp=1.7,browDown=.35,mouthSmile=.25,mouthFrown=.3,eyeBlink=-.25,eyeWide=.1),J)],[('m',20,0),('m',54,-5),('m',-10,0)])
    else:
        shots('b',[(M,J),(M,dict(J,mouthSmile=.85,jawOpen=.22,mouthPucker=.3,mouthStretch=-.3,cheekSquint=.4,eyeWide=.4))],[('b',-10,0),('b',-50,5),('p',0,3)])
