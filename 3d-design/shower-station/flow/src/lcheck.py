"""Checks for the dune.  python dcheck.py"""
from flow import *; import ledge as C
half_=lambda k: dict(big=20,med=3,small=2)[k]; Q=C.build(); A=U([Q[k] for k in ('left','right','post')]); T=st.tm(A); print('size',np.round(A.bounding_box(),1), 'cm3', round(A.volume()/1000))
for n,k,x,y,z in C.W:
    b=U(list(bottle(k))); ov=lambda d:round((b.translate((x+d[0],y+d[1],z+d[2]))^A).volume(),1); shell=lambda g: mk(shapely.affinity.translate(oval(k,g),x,y),z+3,z+30)
    # thinnest front wall beside the bottle: grow the seat until it breaks through the front
    thin=next((round(g-1,1) for g in np.arange(2,14,.5) if (mk(shapely.affinity.translate(oval(k,g),x,y).difference(shapely.affinity.translate(oval(k,g-.4),x,y)).intersection(box(x-half_(k),-200,x+half_(k),y)),z+6,z+18)-A).volume()>2),14)
    col=mk(box(x-28,y-48,x+28,y+30),z+dict(big=168,med=185,small=147)[k],400); near=min(U(list(bottle(q[1]))).translate((q[2],q[3],q[4])).min_gap(b.translate((x,y,z)),60) for q in C.W if q[0]!=n)
    rest=(mk(shapely.affinity.translate(oval(k,-3),x,y),z-.6,z-.1)^A).volume()/.5/100
    print(f'{n}: overlap {ov((0,0,0))}, lifts straight up {max(ov((0,0,t)) for t in range(0,150,10))}, front wall {thin} mm, over the pump blocked {round((col^A).volume())}, next bottle {near:.0f} mm, rests on {rest:.0f} cm2')
for m,k,dz in ((U(list(hair_brush())),'hair',-68),(U(list(body_brush())),'body',7)):
    x,z=C.HOOK[k]; d=settle(A,m,x,C.HY[k],z+dz); print(k,'rests',d,'mm above seat, comes off after a lift of',comes_off(A,m,x,C.HY[k],z+dz+d),'mm')
t=mitt(*C.MITT[0],**C.MITT[1]); print('mitt cuff at z',round(t.bounds[0,2]),'body under it reaches',round((A^mk(box(338,-60,352,-20),-90,300)).bounding_box()[5]),round((A^mk(box(430,-60,440,-20),-90,300)).bounding_box()[5]))
for n,k,x,y,z in C.W:
    from scipy.ndimage import label as lb; xs=np.arange(x-half_(k),x+half_(k)+1,4); o=[]
    for xx in xs: s=T.section(plane_origin=(xx,0,0),plane_normal=(1,0,0)); o.append(sum(np.ptp(np.vstack([e]),0).max()>0 for e in s.discrete))
    print(n,'cross-section pieces',o,'(2 or more: the drain runs right through)')
back=(A^mk(box(-200,-.6,600,-.2),-100,300)).volume()/.4/100; print('glue face',round(back),'cm2')
