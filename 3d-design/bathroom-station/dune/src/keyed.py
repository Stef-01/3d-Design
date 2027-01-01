"""the empty tail wound up on the squeezer, which stays on: a shorter, firm tube with its weight on top. share of the tube left, squeezer grams, bump"""
import numpy as np; import tube_sim as t, sys
left,g,way=float(sys.argv[1]),float(sys.argv[2])/1e3,sys.argv[3]; L=.150*left; q=t.Tube(.97, L=max(L,.04), **t.cradle(back=.085, pocket=.052, front=-.0225)); q.settle(.5,1.2)
n0=q.M['S']<.012; w=9.81*g; q.go(.6,3.,(0,.012,0,-w*np.sin(np.radians(8))*-1,0,9e9,-w*np.cos(np.radians(8)))); X0=q.X.copy(); J=.8*(q.mass+g)/.1
r=q.go(1.0,3.,(0,.012,J if way=='side' else 0,-J if way=='forward' else 0,0,.1,-w)); print(f'{left:.0%} of the tube left, squeezer {g*1e3:.0f} g on top, 0.8 m/s bump {way}: cap moves {np.linalg.norm(q.X-X0)*1e3:.1f} mm, lifts {(r[:,6].max()-X0[2])*1e3:.1f}, leans {t.lean(q):.1f} deg',flush=True)
