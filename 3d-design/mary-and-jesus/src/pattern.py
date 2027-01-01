"""leaf-spray cloth pattern in cloth space (cm), so it follows the folds. value 1 = rust, 0 = gold"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
PX=16; WU,WV=64,60
def leaf(d,x,y,a,L,w,fill,vein=None):
    n=14; t=np.linspace(0,1,n); half=w*np.sin(np.pi*t**.8); P=[]
    for s in (1,-1):
        q=np.stack([t*L,s*half],1); q=q if s==1 else q[::-1]; P.append(q)
    q=np.concatenate(P); c,s=np.cos(a),np.sin(a); q=np.stack([x+q[:,0]*c-q[:,1]*s,y+q[:,0]*s+q[:,1]*c],1)*PX; d.polygon([tuple(p) for p in q],fill=fill)
    if vein is not None: d.line([(x*PX,y*PX),((x+c*L*.8)*PX,(y+s*L*.8)*PX)],fill=vein,width=int(.22*PX))
def maple(d,x,y,a,L,fill,vein):
    t=np.linspace(-np.pi*.80,np.pi*.80,220); lob=np.abs(np.cos(t*2.5))**.75; r=L*(.40+.60*lob)*(1-.30*np.abs(t)/2.5)*(1+.07*np.sin(t*23)); q=np.stack([r*np.cos(t),r*np.sin(t)],1); q=np.r_[q,[[-.12*L,0]]]
    c,s=np.cos(a),np.sin(a); R=np.array([[c,s],[-s,c]]); P=(q@R+[x,y])*PX; d.polygon([tuple(p) for p in P],fill=fill)
    for k in (-2,-1,0,1,2):
        th=k*2*np.pi/5; e=np.array([np.cos(th),np.sin(th)])*L*(.70 if k==0 else .60 if abs(k)==1 else .42); e=e@R+[x,y]; d.line([(x*PX,y*PX),tuple(e*PX)],fill=vein,width=int(.24*PX))
    e=np.array([-.62*L,0])@R+[x,y]; d.line([(x*PX,y*PX),tuple(e*PX)],fill=fill,width=int(.30*PX))
def make(seed=11):
    r=np.random.default_rng(seed); im=Image.new('L',(WU*PX,WV*PX),0); d=ImageDraw.Draw(im); C=[]
    for _ in range(9000):
        p=r.uniform([0,2],[WU,WV]); 
        if all(np.hypot(*(p-c))>5.9 for c in C): C.append(p)
    for x,y in C: maple(d,x,y,r.uniform(0,6.28),r.uniform(3.1,3.9),255,0)
    A=np.array(C)
    for _ in range(4000):
        p=r.uniform([0,2],[WU,WV])
        if np.hypot(*(A-p).T).min()>3.9: leaf(d,*p,r.uniform(0,6.28),1.9,.45,255); A=np.r_[A,[p]]
    d.rectangle([0,0,WU*PX,1.5*PX],fill=255); d.rectangle([0,.55*PX,WU*PX,.9*PX],fill=0)
    return np.array(im.filter(ImageFilter.GaussianBlur(PX*.05)))/255.
def decal(V,T,seed=3,gap=6.0):
    """scatter leaves straight on the cloth surface (cm), same size everywhere. returns per triangle bool"""
    r=np.random.default_rng(seed); c=V[T].mean(1); n=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); ar=np.linalg.norm(n,axis=1); n/=np.maximum(ar,1e-12)[:,None]
    from scipy.spatial import cKDTree
    kd=cKDTree(c); out=np.zeros(len(T),bool); order=r.choice(len(T),12000,p=ar/ar.sum()); C=[]
    def put(i,L,kind):
        s=np.array(kd.query_ball_point(c[i],L*1.05)); s=s[(n[s]@n[i])>.15]; N=n[i]; e1=np.cross(N,[.3,.2,1.]); e1/=np.linalg.norm(e1); e2=np.cross(N,e1); d=c[s]-c[i]; x=d@e1; y=d@e2
        rr=np.linalg.norm(d,axis=1); f=rr/np.maximum(np.hypot(x,y),1e-6); x*=f; y*=f; a=r.uniform(0,6.28); X=x*np.cos(a)+y*np.sin(a); Y=-x*np.sin(a)+y*np.cos(a); th=np.arctan2(Y,X); rad=np.hypot(X,Y)
        if kind:
            lim=L*(.40+.60*np.abs(np.cos(th*2.5))**.75)*(1-.30*np.abs(th)/2.5)*(1+.05*np.sin(th*23)); m=(rad<lim)&(np.abs(th)<np.pi*.8)
            for k in (-2,-1,0,1,2):
                p=k*2*np.pi/5; al=X*np.cos(p)+Y*np.sin(p); ac=np.abs(-X*np.sin(p)+Y*np.cos(p)); m&=~((ac<.13)&(al>0)&(al<L*(.66 if k==0 else .55 if abs(k)==1 else .38)))
            m|=(np.abs(Y)<.17)&(X<.1)&(X>-.6*L)
        else: t=X/L+.5; m=(t>0)&(t<1)&(np.abs(Y)<.26*L*np.sin(np.pi*np.clip(t,0,1)**.8))
        out[s[m]]=True
    for i in order:
        if all(np.linalg.norm(c[i]-q)>gap for q in C): C.append(c[i]); put(i,r.uniform(3.0,3.7),1)
    A=list(C)
    for i in order[::-1]:
        if all(np.linalg.norm(c[i]-q)>gap*.66 for q in A): A.append(c[i]); put(i,1.9,0)
    return out
def mottle(V,seed=4):
    """signed field in cm at the vertices, >0 = rust. loose autumn leaves over drifting rust patches, smooth outlines"""
    r=np.random.default_rng(seed); from scipy.spatial import cKDTree
    def noise(P,wl,n,sd):
        q=np.random.default_rng(sd); o=np.zeros(len(P))
        for _ in range(n): w=q.normal(size=3); w/=np.linalg.norm(w); o+=np.sin(P@w*2*np.pi/(wl*q.uniform(.75,1.35))+q.uniform(0,6.3))
        return o/np.sqrt(n/2)
    patch=(noise(V,17,9,seed)+.38*noise(V,5.0,9,seed+1)+.16*noise(V,2.1,9,seed+2)-.28)*1.9        # >0 inside a rust patch
    kd=cKDTree(V); L=np.full(len(V),-9.); order=r.permutation(len(V)); C=[]
    e=V[r.choice(len(V),1)]
    for i in order[:9000]:
        if all(np.linalg.norm(V[i]-c)>4.6 for c in C):
            C.append(V[i]); R=r.uniform(2.3,3.6); s=np.array(kd.query_ball_point(V[i],R*1.5)); d=V[s]-V[i]; Uu,Ss,Vt=np.linalg.svd(d-d.mean(0),full_matrices=False); a0=r.uniform(0,6.28); e1=Vt[0]*np.cos(a0)+Vt[1]*np.sin(a0); e2=np.cross(Vt[2],e1); off=np.abs(d@Vt[2]); x=d@e1; y=d@e2; f=np.linalg.norm(d,axis=1)/np.maximum(np.hypot(x,y),1e-6); x=x*f+.35*R; y*=f
            th=np.arctan2(y,x); rad=np.hypot(x,y); n=r.integers(3,6); w=r.uniform(.45,.7); lim=R*(.42+.58*np.abs(np.cos(th*n/2))**.8)*(1-.24*np.abs(th)/2.5)*(1+.06*np.sin(th*17+a0)); v=(lim-rad)*w; v=np.where(np.abs(th)>2.6,np.minimum(v,.16-np.abs(y)),v)
            vein=np.abs(y)-.10-.03*np.maximum(R-x,0); v=np.where((x>0)&(x<R*.75),np.minimum(v,np.where(np.abs(y)<.6,vein,v)),v); v[off>1.8]=-9; L[s]=np.maximum(L[s],v)
    # leaf shows gold inside a rust patch, rust on gold
    inside=patch>0; f=np.where(np.abs(L)<np.abs(patch)*.8,np.where(inside,-L,L),np.where(L>0,-patch,patch))
    # drop slivers finer than the nozzle: average the colour over a 0.3 cm (0.8 mm printed) disc, three times
    k=np.clip(f/.16,-1,1); pr=kd.query(V,k=11)[1]
    for _ in range(2): k=k[pr].mean(1)
    return k
if __name__=='__main__': Image.fromarray((make()*255).astype('u1')).save('/tmp/w/o/pat.png')
