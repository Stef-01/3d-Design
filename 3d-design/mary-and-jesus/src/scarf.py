from cloth import *
import faces
reset(); v,f,M,B=mary_body(); collider('body',v,f,.4,10)
H=scene.heads(); hv=H['m']; cfg=scene.CFG
hf=ict.faces('face','back'); a=ict.N
# hair-padded skull collider (keeps the scarf off the brow and gives room for hair)
raw=faces.mary({}); up=np.clip((raw[:,1]-2)/6,0,1)*np.clip((9.5-raw[:,2])/3,0,1); c0=np.array([0,3.5,1.5]); d=raw-c0; d/=np.linalg.norm(d,axis=1)[:,None]
pad=raw+d*(1.1*up)[:,None]; pw=scene.place(pad,cfg['m_scale'],cfg['m_head'],scene.MPIV)
keep=hf[(raw[hf][:,:,1].min(1)>-13)]
collider('head',pw,keep,.5,14)
half=np.array([(0,11.4,9.4),(4.4,10.6,8.5),(7.6,7.2,5.6),(8.8,2.2,3.2),(8.6,-2.8,2.6),(7.2,-7.0,3.6),(4.2,-10.0,5.2),(0,-11.6,5.8)])
from scipy.interpolate import splprep,splev
pts=np.concatenate([half[::-1],(half*[-1,1,1])[1:]]); tck,_=splprep(pts.T,s=.3,k=3); K=260; t=np.linspace(0,1,K,endpoint=False); C=np.stack(splev(t,tck),1)
w=np.abs(t-.5)*2     # 0 at top .. 1 at throat
n=70; P=[]; ang=np.arctan2(C[:,0],C[:,1]+0)   
blend=np.clip((w-.30)/.55,0,1); blend=blend*blend*(3-2*blend)
back=np.stack([C[:,0]*.030,np.maximum(C[:,1],0)*.030+.12,np.full(K,-1.)],1)
out=C*[1,1,0]; out/=np.linalg.norm(out,axis=1)[:,None]
down=out*[1.0,.55,0]+np.array([0,-.62,-.10])
D=back*(1-blend[:,None])+down*blend[:,None]; D/=np.linalg.norm(D,axis=1)[:,None]
Ls=(46*(1-blend)+9*blend)*(1-.42*np.exp(-((blend-.45)/.28)**2))
R=scene.headR(cfg['m_head']['yaw'],cfg['m_head']['pitch'],cfg['m_head']['roll'])
for i in range(n):
    s=i/(n-1); q=C+out*(1.2*min(1,s*8))[...,None] if False else C+out*1.2*min(1,s*8)+D*(Ls*s)[:,None]+out*(1.0*np.sin(20*2*np.pi*t)*min(1,s*3))[:,None]
    P.append(q)
P=np.array(P).reshape(-1,3); W=scene.place(P,cfg['m_scale'],cfg['m_head'],scene.MPIV)
F=grid_faces(n,K,True)
T=W[:K].copy()
# extra cloth gathered into the front edge -> soft folds over the crown
G=P.copy(); topw=np.clip((np.tile(C[:,1],n)+4)/6,0,1); G[:,:2]*=(1+.06*topw)[:,None]; G[:,1]+=.35*topw*np.sin(9*2*np.pi*np.tile(t,n)); W2=scene.place(G,cfg['m_scale'],cfg['m_head'],scene.MPIV)
T+= (.35*np.sin(11*2*np.pi*t))[:,None]*vn if False else 0
o=cloth('scarf',W2,F,np.arange(K),T,frames=60,tf=20,bend=1.2,qual=6,mass=.3,selfcol=False)
np.savez('/tmp/w/scarf.npz',v=o,f=np.array(F))
