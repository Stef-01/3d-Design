import math
g=9.81;z0,H=.231,.160;ID=.0173
vel=lambda q,d:q/(math.pi*d*d/4);fr=lambda v,d:.316/max(v*d/1e-6,1)**.25
def need(Q,n,w,b,extra,L,h):
    q=Q/3.6e6;top=z0+n*H+.028;v=vel(q,ID);vb=vel(q,b);vh=vel(q,h)
    return top-w+(fr(v,ID)*top/ID+1.5)*v*v/2/g+1.5*vb*vb/2/g+(fr(vh,h)*L/h+extra)*vh*vh/2/g
def flow(Qm,Hm,n,w,b=.013,extra=0,L=.1,h=.019,k=1):
    lo,hi=0,Qm
    for _ in range(60):
        Q=(lo+hi)/2
        if k*Hm*(1-Q/Qm)>need(Q,n,w,b,extra,L,h):lo=Q
        else:hi=Q
    return round(Q)
d=lambda Q:round(1000*(Q/3.6e6/(48*math.pi*.0024**2*.6))**2/2/g,1)
for nme,a in dict(moray2300=(2200,2.2),moray1300=(1100,1.4),aquis1250=(1400,2.0),ocellaris1400=(1400,1.5),nautilus=(1400,1.5),ap750=(750,1.0)).items():
  for n in(4,2):
    f=[flow(*a,n,w) for w in(.125,.193)]
    c=[flow(*a,n,w,extra=12,L=3,h=.016) for w in(.125,.193)]
    print(nme,n,'pump',f,'per plant',round(f[0]/3/n),'dish',d(f[0]),'| with canister hoses+media',c,d(c[0]))


