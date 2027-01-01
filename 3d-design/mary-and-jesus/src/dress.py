from cloth import *
reset(); v,f,M,B=mary_body(); AI=[mh and i for i in range(0)]
arm=M.W[:,[M.ix[b] for b in M.order if any(k in b for k in ('lowerarm','wrist','finger','metacarpal'))]].sum(1)>.3
f=f[~arm[f].any(1)]; collider('body',v,f,.7,3)
fl=collider('floor',[(-150,-150,0),(150,-150,0),(150,150,0),(-150,150,0)],[(0,1,2,3)],.4,25)
# waist ring from the body at z=101
K=300; n=74; th=np.linspace(0,2*np.pi,K,endpoint=False); bw=v[(np.abs(v[:,2]-101)<2)&(np.abs(v[:,0]-3)<14)&(np.abs(v[:,1]+2)<12)]; c=bw.mean(0); print('waist',c,bw.min(0),bw.max(0))
from scipy.spatial import ConvexHull
def rad(P,c,t):   # hull radius in direction t
    h=ConvexHull(P[:,:2]); q=P[h.vertices][:,:2]-c[:2]; a=np.arctan2(q[:,1],q[:,0]); o=np.argsort(a); a=a[o]; r=np.hypot(*q[o].T); return np.interp(t,a,r,period=2*np.pi)
rw=rad(bw,c,th)+1.0
L=102.5
P=[]
R0=lambda t:rw+7+1.6*np.sin(26*t)+1.2*np.sin(17*t+1)      # wide pleated ring
for i in range(n):
    s=i/(n-1); r=R0(th)*(1+.0)+17*s*(1+.12*np.sin(9*th+2)); z=101-L*s*.94
    P.append(np.stack([c[0]+r*np.cos(th),c[1]+r*np.sin(th),np.full(K,max(z,1.0))],1))
P=np.array(P).reshape(-1,3); pin=np.arange(K); T=np.stack([c[0]+rw*np.cos(th),c[1]+rw*np.sin(th),np.full(K,101.)],1)
o=cloth('dress',P,grid_faces(n,K,True),pin,T,frames=90,tf=30,bend=3.0)
np.savez('/tmp/w/dress.npz',v=o,f=np.array(grid_faces(n,K,True)))
