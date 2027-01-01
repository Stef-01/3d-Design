"""Pumps up to about $130 against the original Reefe RP2400LV, at this tower's height.
curve = (L/h, metres) points from the maker's table, an independent test, or a straight line between max flow and max lift."""
import math, json, sys
g=9.81;z0,H=.231,.160;ID=.0173
vel=lambda q,d:q/(math.pi*d*d/4);fr=lambda v,d:.316/max(v*d/1e-6,1)**.25
def need(Q,n=4,w=.125,b=.013,L=.1,h=.019):
    q=Q/3.6e6;top=z0+n*H+.028;v=vel(q,ID);vb=vel(q,b);vh=vel(q,h)
    return top-w+(fr(v,ID)*top/ID+1.5)*v*v/2/g+1.5*vb*vb/2/g+fr(vh,h)*L/h*vh*vh/2/g
def head(c,Q):
    for (q0,h0),(q1,h1) in zip(c,c[1:]):
        if q0<=Q<=q1:return h0+(h1-h0)*(Q-q0)/(q1-q0)
    return 0
def flow(c,k=1,**kw):
    lo,hi=0,c[-1][0]
    for _ in range(60):
        Q=(lo+hi)/2
        if k*head(c,Q)>need(Q,**kw):lo=Q
        else:hi=Q
    return Q
depth=lambda Q:1000*(Q/3.6e6/(48*math.pi*.0024**2*.6))**2/2/g
line=lambda Q,h:[(0,h),(Q,0)]
HEADS=[0,.25,.5,.75,1.,1.25,1.5,1.75,2.,2.25,2.4]          # Reefe's own table, same one as tests_stability.py
tab=lambda P:[(q,h) for h,q in sorted(((h,q) for h,q in zip(HEADS,P) if q>0),reverse=True)]
rp24=[(0,2.4)]+tab([2300,2200,2000,1750,1600,1350,1150,850,600,300,0]);rp15=[(0,2.0)]+tab([1500,1350,1200,1000,850,700,500,250,0,0,0])
P={'Reefe RP2400LV (original), maker table':(rp24,40),
'Reefe RP2400 240V, maker table':(rp24,40),
'Reefe RP1500 240V, maker table':(rp15,20),
'Aquapro AP3000, line':(line(2800,2.8),60),
'Sicce 2.0, lab':([(0,1.98),(741,1.5),(1944,0)],32),
'Sicce 2.5, lab':([(0,2.4),(1031,1.53),(2148,0)],40),
'Sicce 3.0, lab':([(0,2.96),(1469,1.51),(2375,0)],45),
'Moray 2300, line':(line(2200,2.2),30),
'Moray 3600, line':(line(3600,3.4),79),
'PPH 3000, line':(line(3000,3.6),50),
'Jebao DCP-3500, line':(line(3500,3.5),28),
'PondMAX PVL2200, line':(line(2200,2.45),36),
'RP2400 as if only a line':(line(2300,2.4),40),
'RP1500 as if only a line':(line(1500,2.0),20)}
if __name__=='__main__':
    qmax=(34/depth(1))**.5
    out={}
    for n,(c,w) in P.items():
        kw=dict(b=.015,L=0) if 'Reefe' in n else {}      # Reefe pumps screw straight on, no hose
        Q=flow(c,**kw);out[n]=dict(at_top=round(Q),per_plant=round(Q/12),shower_mm=round(depth(Q),1),overflows=Q>qmax,if_20pc_weak=round(flow(c,.8,**kw)),watts=w,continuous_warmup_C=round(w/40*6.5,1))
        print(f'{n:42s}',out[n])
    print('shower brims at',round(qmax),'L/h; holes all start at',round((6/depth(1))**.5))
    json.dump(out,open(sys.argv[1],'w'),indent=1) if len(sys.argv)>1 else 0
