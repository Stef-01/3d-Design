"""tail held in one hand, squeezer drawn along the tube with the other. used, gap mm, wall stiffness, tube radius"""
import numpy as np; import tube_sim as t, sys
used,gap,D,r=map(float,sys.argv[1:5]); q=t.Tube(1.0, r=r, D=D, **t.cradle(back=.085, pocket=.052, front=-.0225)); q.Vend=used*q.Vfull; q.settle(.4,1.0); top=q.P[:,2].max(); z0=top-.004; F=[]; X0=q.X.copy()
for k in range(20):
    q.sl=[z0,.15,.013,gap/1e3,.0052,.003,.045,2 if k==0 else 1]; R=q.go(.04,6.); z0-=.006; F.append(float(R[-15:,12].mean()))
    if z0<.045: break
a=q.P[(q.P[:,2]>z0+.02)&(q.P[:,2]<top-.012)]; print(f'tube {2*r*1e3:.0f} mm, {used:.0%} full, gap {gap} mm, stiffness {D}: draw it along with', np.round(F,1).tolist(), f'N; behind it the tube is {np.percentile(np.abs(a[:,0]),90)*2e3:.1f} mm thick, tail still at {q.P[q.M["S"]<.004][:,2].mean()*1e3:.0f} of {top*1e3:.0f}, bar at {z0*1e3:.0f}', flush=True)
