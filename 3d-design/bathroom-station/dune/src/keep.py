"""slider pushed down a standing tube that was kept squeezed: after each brushing a little slack. used fill, slack ml, gap mm"""
import numpy as np; import tube_sim as t, sys
fill,slack,gap=float(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3]); mu=float(sys.argv[4]) if len(sys.argv)>4 else .25
q=t.Tube(fill, mu=mu, **t.cradle(back=.085, pocket=.052, front=-.0225)); q.settle(); q.Vend-=slack*1e-6; q.settle(.3,.5); top=q.P[:,2].max(); P=q.P; fat=P[np.abs(P[:,0])>.004][:,2].max(); z0=top+.001; X0=q.X.copy(); out=[]
for k in range(12):
    q.sl=[z0,.12,.013,gap/1e3,.0052,.003,.057,0]; R=q.go(.08,6.); z0-=.0096; a=q.P[q.M['S']<.004]; out.append((round(z0*1e3),round(a[:,2].mean()*1e3),round(float(R[-20:,12].mean()),1)))
    if z0<.057 or out[-1][2]>25: break
print('fill',fill,'slack',slack,'gap',gap,'mu',mu,'| bulge began at %.0f, tail at %.0f'%(fat*1e3,top*1e3),'| bar at, tail now, push N:',out,'| cap moved %.1f mm'%(np.linalg.norm(q.X-X0)*1e3),flush=True)
