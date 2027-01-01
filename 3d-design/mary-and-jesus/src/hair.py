import numpy as np, ict, faces, scene, bpy
from scipy.spatial import cKDTree
from feat import tri, vnorm
nrm=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
def subd(v,F,lv=1):
    me=bpy.data.meshes.new('t'); me.from_pydata([tuple(x) for x in v],[],[tuple(int(i) for i in x if i>=0) for x in F]); o=bpy.data.objects.new('t',me); bpy.context.scene.collection.objects.link(o)
    m=o.modifiers.new('s','SUBSURF'); m.levels=lv; m.render_levels=lv; m.subdivision_type='CATMULL_CLARK'
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); q=e.to_mesh(); V=np.zeros(len(q.vertices)*3); q.vertices.foreach_get('co',V); G=np.array([list(p.vertices)+[-1]*(4-len(p.vertices)) for p in q.polygons]); e.to_mesh_clear(); bpy.data.objects.remove(o); return V.reshape(-1,3),G
def poly_dist(p,L):
    a=L[:-1];b=L[1:];ab=b-a; best=np.full(len(p),1e9)
    for i in range(len(a)):
        t=np.clip(((p-a[i])@ab[i])/(ab[i]@ab[i]),0,1); best=np.minimum(best,np.linalg.norm(p-a[i]-t[:,None]*ab[i],axis=1))
    return best
def shell(outer,inner,F,mask):
    """closed solid between two copies of a surface patch"""
    f=F[mask[np.where(F<0,F[:,[0]],F)].all(1)]; ids=np.unique(f[f>=0]); mp=np.full(len(outer),-1); mp[ids]=np.arange(len(ids)); n=len(ids)
    ff=np.where(f<0,-1,mp[f]); from collections import Counter
    E=Counter(); 
    for a in ff:
        k=[x for x in a if x>=0]
        for i in range(len(k)): E[(k[i],k[(i+1)%len(k)])]+=1
    side=[(b,a,a+n,b+n) for (a,b) in E if (b,a) not in E]
    inv=[[x+n if x>=0 else -1 for x in ([a[0],a[3],a[2],a[1]] if a[3]>=0 else [a[0],a[2],a[1],-1])] for a in ff]
    return np.concatenate([outer[ids],inner[ids]]),np.concatenate([ff,np.array(inv),np.array(side)])
def mary_hair(raw_neutral,placed,F):
    """raw_neutral: subdivided neutral ICT verts; placed: same topology in scene frame"""
    r=raw_neutral; L=np.array([(0,9.3,9.4),(1.6,9.35,9.2),(3.4,8.7,8.7),(5.0,7.4,7.6),(6.1,5.6,6.6),(6.7,3.6,5.6),(7.1,1.4,4.6),(7.3,-1,3.8)])
    q=r.copy(); q[:,0]=np.abs(q[:,0]); d=poly_dist(q,L)
    ang=np.interp(q[:,1],L[::-1,1],L[::-1,2]); above=(q[:,2]<ang)|(q[:,1]>9.3)
    ds=np.where(above,d,-d); m=(ds>-1.1)&(r[:,1]>-1.4)&(q[:,0]<8.0)&((r[:,2]>-20))
    e=np.maximum(ds,0); s=np.clip(e/1.0,0,1); s=s*s*(3-2*s)
    part=np.exp(-(q[:,0]/.35)**2)*np.clip((r[:,1]-9)/1,0,1)
    wave=np.sin(2*np.pi*(e/1.05+.10*np.sin(r[:,1]*1.0+r[:,2]*.5)))
    h=s*(.78+.22*wave+.08*np.sin(2*np.pi*e/.5+r[:,1]*.6))-.45*part*s+np.where(ds<.25,(ds-.25)*.45,0)
    n=vnorm(placed,tri(F)); return shell(placed+n*h[:,None],placed-n*.75,F,m)
def tube(P,rad,N,k=8,flat=.8):
    T=nrm(np.gradient(P,axis=0)); S=nrm(np.cross(N,T)); U=nrm(np.cross(T,S)); a=np.linspace(0,2*np.pi,k,endpoint=False); n=len(P)
    R=P[:,None]+rad[:,None,None]*(np.cos(a)[None,:,None]*S[:,None]+flat*np.sin(a)[None,:,None]*U[:,None]); V=np.concatenate([R.reshape(-1,3),P[:1],P[-1:]]); f=[]
    for i in range(n-1):
        for j in range(k): f.append([i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j])
    for j in range(k): f.append([n*k,(j+1)%k,j,-1]); f.append([n*k+1,(n-1)*k+j,(n-1)*k+(j+1)%k,-1])
    return V,np.array(f)
def baby_hair(raw,placed,F,seed=4,scale=1.08):
    """raw: subdivided neutral baby in ICT-like frame. returns cap shell + list of curl tubes (scene frame)"""
    r=raw; q=r.copy(); q[:,0]=np.abs(q[:,0])
    L=np.array([(0,5.6,9.6),(1.7,5.3,9.3),(3.2,4.5,8.5),(4.6,3.2,7.2),(5.5,1.6,5.8),(6.0,.4,4.3),(6.3,.2,2.4)]); d=poly_dist(q,L)
    zz=np.interp(q[:,1],L[::-1,1],L[::-1,2]); above=((q[:,2]<zz)&(q[:,1]>.4))|(q[:,1]>5.6)
    # back of head down to nape
    above|=(q[:,2]<-.2)&(q[:,1]>-3.6)&(q[:,2]<1.0)&~((np.abs(q[:,0])>5.9)&(q[:,1]<.4)&(q[:,2]>-1.5))
    m=above&(r[:,1]>-3.8)&~((q[:,0]>6.05)&(np.abs(r[:,1]+1.0)<2.7)&(r[:,2]>-2.0)&(r[:,2]<3)); s=np.clip(np.where(m,d,0)/.8,0,1); s=np.where(q[:,2]<0,1,s)
    n=vnorm(placed,tri(F)); cap=shell(placed+n*(.05+.40*s)[:,None]*scale,placed-n*.45,F,m)
    rng=np.random.default_rng(seed); idx=np.where(m&((d>.25)|(q[:,2]<0)))[0]; rng.shuffle(idx); pts=[]
    for i in idx:
        if all(((r[i]-r[j])**2).sum()>1.18**2 for j in pts): pts.append(i)
    T=cKDTree(placed[m]); mi=np.where(m)[0]; crown=placed[np.argmin(((r-np.array([.6,8.6,-2.5]))**2).sum(1))]
    out=[]
    for i in pts:
        p=placed[i].copy(); N=n[i]; f=p-crown; f=f-(f@N)*N; f=f/max(np.linalg.norm(f),1e-6); f=nrm(f+.45*np.cross(N,f)*rng.choice([-1,1])*rng.uniform(.3,1)); 
        turn=rng.choice([-1,1])*rng.uniform(2.6,4.6); ln=rng.uniform(2.7,3.9)*scale; K=26; P=[];NN=[]; p=p-f*ln*.3
        for k in range(K):
            u=k/(K-1); _,j=T.query(p,k=6); jj=mi[j]; N=nrm(n[jj].mean(0)); base=placed[jj].mean(0); p=p-((p-base)@N)*N
            P.append(p+N*(.34+.46*np.sin(np.pi*min(1,u*1.05))**.8)*scale); NN.append(N); f=nrm(f-(f@N)*N); 
            a=turn/K*(.35+1.75*u**1.5); f=f*np.cos(a)+np.cross(N,f)*np.sin(a); p=p+f*ln/K*(1.25-.7*u)
        P=np.array(P);NN=np.array(NN); u=np.linspace(0,1,K); rad=.50*scale*np.clip(np.minimum(u/.22,1)**.6*(1-u**2.2*.72),.12,1)
        S=nrm(np.cross(NN,np.gradient(P,axis=0)))
        for o_,rr in ((-.62,.56),(0,.66),(.62,.56)): out.append(tube(P+S*(o_*rad)[:,None],rad*rr,NN,k=8,flat=.95))
    return cap,out

def vnoise(p,seed=0,oct=3):
    """cheap smooth 3D noise in about -1..1"""
    r=np.random.default_rng(seed); o=np.zeros(len(p)); a=1.
    for k in range(oct):
        for _ in range(5): w=nrm(r.normal(size=3))*(1.0*2**k)*r.uniform(.7,1.4); o+=a*np.sin(p@w+r.uniform(0,6.3))/5
        a*=.55
    return o
def soft_curls(raw,placed,F,scale=1.08,seed=7):
    """short loose curls: overlapping soft swirls with fine strand lines, thin at the hairline"""
    r=raw; q=r.copy(); q[:,0]=np.abs(q[:,0])
    wob=.55*vnoise(r*1.5,3,3)
    L=np.array([(0,6.3,9.4),(1.8,6.0,9.1),(3.5,5.2,8.1),(5.0,3.9,6.8),(5.8,2.0,5.6),(6.2,.9,4.0),(6.4,-.3,2.9)]); d=poly_dist(q,L)+wob*.6
    zz=np.interp(q[:,1],L[::-1,1],L[::-1,2]); above=((q[:,2]<zz)&(q[:,1]>-.3))|(q[:,1]>6.3)
    above|=(q[:,2]<1.2)&(q[:,1]>-3.4)&(q[:,2]<1.0)
    m=above&~((q[:,0]>6.0)&(((r[:,1]+1.1)/2.35)**2+((r[:,2]-.5)/1.9)**2<1))&(r[:,1]>-3.6)
    rng=np.random.default_rng(seed); idx=np.where(m)[0]; rng.shuffle(idx); C=[];R=[]
    for i in idx:
        rr=rng.uniform(.8,1.7)
        if all(np.linalg.norm(r[i]-r[j])>.62*(rr+s) for j,s in zip(C,R)): C.append(i); R.append(rr)
    n=vnorm(placed,tri(F)); nr=vnorm(r,tri(F)); h=np.zeros(len(r)); 
    for i,rr in zip(C,R):
        dv=r-r[i]; dist=np.linalg.norm(dv,axis=1); s=np.where(dist<rr*1.35)[0]
        N=nr[i]; e1=nrm(np.cross(N,[.2,1,.1])); e2=np.cross(N,e1); x=dv[s]@e1; y=dv[s]@e2
        a0=rng.uniform(0,6.3); sg=rng.choice([-1,1]); ecc=rng.uniform(.65,1.0); ca,sa=np.cos(a0),np.sin(a0); X=x*ca+y*sa; Y=(-x*sa+y*ca)/ecc; rho=np.hypot(X,Y)/rr; th=np.arctan2(Y,X)
        dome=np.clip(1-rho**2,0,1)**.65; spir=np.cos(th*sg+rho*5.2+rng.uniform(0,6.3)); fine=np.cos(4*(th*sg+rho*5.2))
        hh=.10+.36*dome+(.10*spir+.05*fine)*np.clip(rho*2.2,0,1)*np.clip((1.25-rho)*3,0,1)
        h[s]=np.maximum(h[s],np.where(rho<1.25,hh*rng.uniform(.8,1.15),0))
    h=np.maximum(h,.12); fade=np.clip(np.where(m,d,0)/2.6,0,1); fade=np.where(q[:,2]<-1.5,1,np.maximum(fade,np.clip((-q[:,2]+1.0)/2.5,0,1))); fade=fade*fade*(3-2*fade)
    H=(h*(.95*fade)-.10*(1-fade)**2)*scale
    return shell(placed+n*H[:,None],placed-n*.45,F,m)
