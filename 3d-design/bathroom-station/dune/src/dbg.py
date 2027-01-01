import numpy as np; import tube_sim as t, sys
q = t.Tube(1.0, **t.cradle(back=.085, pocket=.052, front=-.0225)); q.Vend=.7*q.Vfull; q.settle(); top=q.P[:,2].max(); a=q.P[q.M['S']<.004]; print('settled top',top,'tail x',a[:,0].min(),a[:,0].max(),'y',a[:,1].min(),a[:,1].max(), 'X',q.X)
z0=top+.001; v=float(sys.argv[1])
for k in range(8):
    q.sl=[z0,v,.013,.0015,.0052,.003,.057,0]; R=q.go(.1,6.); z0-=v*.1; a=q.P[q.M['S']<.004]; print(round(z0*1e3),'top %.1f'%(q.P[:,2].max()*1e3),'tail x %.1f..%.1f z %.1f'%(a[:,0].min()*1e3,a[:,0].max()*1e3,a[:,2].mean()*1e3),'F',np.round(R[-8:,12],1),'maxv',np.abs(q.V).max().round(2),'cap',np.round(q.X*1e3,1),flush=True)
