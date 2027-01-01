"""layer_picture.py FILE.gcode Z OUT.png [x0,x1,y0,y1]   one layer of a Bambu Studio file, coloured by feature"""
import sys,re,math; import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
f,zt,out=sys.argv[1],float(sys.argv[2]),sys.argv[3]; box=[float(q) for q in sys.argv[4].split(',')] if len(sys.argv)>4 else None
C={'Outer wall':'#e07b00','Inner wall':'#2b8a2b','Sparse infill':'#b0202a','Internal solid infill':'#7a3cc2','Gap infill':'#00a0c0','travel':'#9bb','Floating vertical shell':'#ff00aa','Bridge':'#000'}
x=y=0;feat='';lay=0;S={};num=re.compile(r'([XYE])(-?\d*\.?\d+)');on=False
for s in open(f):
    if s[0]==';':
        if s.startswith('; FEATURE:'): feat=s[10:].strip()
        elif s.startswith('; Z_HEIGHT:'): lay=float(s[11:]); on=abs(lay-zt)<.13; 
        if on is False and S and lay>zt+.2: break
        continue
    if s[:2]!='G1' and s[:2]!='G0': continue
    d=dict(num.findall(s.split(';')[0])); X,Y=float(d.get('X',x)),float(d.get('Y',y))
    if on and (X!=x or Y!=y): S.setdefault(feat if float(d.get('E',0))>0 else 'travel',[]).append([(x,y),(X,Y)])
    x,y=X,Y
fig,ax=plt.subplots(figsize=(13,13))
for k,v in S.items(): ax.add_collection(LineCollection(v,colors=C.get(k,'#888'),lw=.5 if k=='travel' else 1.6 if box else .8,label=f'{k} {sum(math.dist(*q) for q in v)/1000:.2f} m'))
ax.autoscale(); ax.set_aspect('equal'); ax.legend(loc='upper right'); 
if box: ax.set_xlim(box[0],box[1]); ax.set_ylim(box[2],box[3])
plt.tight_layout(); plt.savefig(out,dpi=70)
