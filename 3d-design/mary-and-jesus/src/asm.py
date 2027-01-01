"""picture of the finished parts put together, in filament colours"""
import sys; sys.path.insert(0,'/tmp/w')
from rnd import *; import pickle
COL=dict(blue='#0056B8',rust='#9D432C',gold='#E4BD68',gown='#FFFFFF',skin='#D3B7A7',dark='#4D3324',lips='#9D432C',white='#FFFFFF',hair='#AE835B',base='#4D3324')   # real Bambu PLA colours
h=lambda c:tuple(int(c[i:i+2],16)/255 for i in (1,3,5))
def draw(which=None):
    D=pickle.load(open('/tmp/w/final.pkl','rb'))
    for k,m in D['body'].items():
        if k=='pin' or (which and k not in which): continue
        obj(k,m.vertices,m.faces,h(COL[k.split('_')[0]]))
    for k,d in D['fine'].items():
        if which and k not in which: continue
        for c,m in d.items():
            if c in('meta','all'): continue
            obj(k+c,m.vertices,m.faces,h(COL[c]))
    for ob in bpy.data.objects: ob.data.set_sharp_from_angle(angle=.7)
    return D
if __name__=='__main__':
    w=sys.argv[1]; vs=dict(full=[((8,-5,225),a,3,250,(520,900)) for a in (-5,40,-50,180)],face=[((34,-15,384),-5,0,48,(760,620)),((34,-15,384),35,0,48,(760,620)),((50,-15,384),-60,0,48,(760,620))],hold=[((40,-40,290),-5,5,75,(700,700)),((40,-40,290),-45,5,75,(700,700)),((40,-40,290),35,5,75,(700,700))])[w]; ps=[]
    for i,(c,a,el,R,wh) in enumerate(vs):
        reset(); draw(); lights(R,c,yaw=a*.6); cam(a,el,c,R*6,lens=95); p=f'/tmp/w/o/a{w}{i}.png'; render(p,*wh,14); ps.append(p)
    sheet(ps,f'/tmp/w/o/a{w}.png',len(ps))
