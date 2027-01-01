import sys; from asm import *
D=pickle.load(open('/tmp/w/final.pkl','rb'))
def dr(leaves=False,off={}):
    def ob(k,m,c,o):
        x=obj(k,m.vertices,m.faces,h(COL[c])); x.location=o; x.data.set_sharp_from_angle(angle=.7)
    for k,m in D['body'].items():
        if k=='pin': continue
        o=off.get(k,(0,0,0))
        if k=='gold' and leaves: ob('g',D['body2']['gold'],'gold',o); ob('l',D['body2']['leaves'],'rust',o)
        else: ob(k,m,k.split('_')[0],o)
    for k,d in D['fine'].items():
        for c,m in d.items():
            if c not in('meta','all'): ob(k+c,m,c,off.get(k,(0,0,0)))
w=sys.argv[1]; S=[]
if w in('whole','leaves'): S=[((8,-5,226),-5,3,250,(800,1360))]
if w=='faces': S=[((36,-15,388),-5,0,47,(1200,900))]
if w=='facesl': S=[((36,-15,388),-5,0,47,(1200,900))]
if w=='nape': S=[((62,-10,375),-150,-5,32,(900,900))]
if w=='jface': S=[((55,-20,385),-45,5,32,(900,900))]
off={}
if w=='parts':
    S=[((60,-60,290),-14,6,420,(1300,1200))]
    off=dict(base=(0,0,-70),blue_lower=(-190,60,0),blue_upper=(-190,60,60),rust_lower=(0,0,0),rust_upper=(0,0,50),gold=(0,0,150),mary_face=(75,-40,150),mary_hair=(45,-20,195),gown=(170,-60,60),jesus_head=(170,-60,95),jesus_hair=(225,-30,110),mary_right_hand=(70,-60,70),mary_left_hand=(170,-90,10),jesus_hand=(130,-70,70),jesus_foot_L=(170,-60,35),jesus_foot_R=(160,-60,35))
for c,a,el,R,wh in S:
    reset(); dr(w in('leaves','facesl'),off); lights(R,c,yaw=a*.6); cam(a,el,c,R*6,lens=95 if w!='parts' else 100); render(f'/tmp/w/o/P_{w}.png',*wh,16)
