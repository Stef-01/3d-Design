import sys; sys.path.insert(0,'/tmp/w')
import numpy as np, ict, faces, mh
from pose import *
def rotz(d): return Ro.from_euler('z',d,degrees=True).as_matrix()
def headR(yaw,pitch,roll):
    # face -Y. yaw>0 turns to figure's left (+x); pitch>0 = down ; roll>0 = tilt toward +x
    return (Ro.from_euler('z',yaw,degrees=True)*Ro.from_euler('x',pitch,degrees=True)*Ro.from_euler('y',roll,degrees=True)).as_matrix()
CFG=dict(m_scale=1.05,b_scale=1.08,body_yaw=22,
 m_head=dict(yaw=50,pitch=24,roll=12,pivot=(1.5,-2.0,142.0)), b_head=dict(yaw=-50,pitch=-22,roll=6,pivot=(23.0,-5.2,133.0)))
MPIV=np.array([0,-6.5,0]); BPIV=np.array([0,-5.6,1.0])   # ICT coords (y up,z fwd)
def place(v,scale,h,piv):
    R=headR(h['yaw'],h['pitch'],h['roll']); return (ict.zup(v-piv)*scale)@R.T+np.array(h['pivot'])
def eyes(v,scale,h,piv):
    # sphere centres & radius
    o={}
    for s in ('l','r'):
        a,b=(21451,22221) if s=='l' else (23021,23791)
        q=v[a:b]; A=np.c_[2*q,np.ones(len(q))]; x=np.linalg.lstsq(A,(q**2).sum(1),rcond=None)[0]; r=np.sqrt(x[3]+x[:3]@x[:3])
        o[s]=(place(x[:3][None],scale,h,piv)[0],r*scale)
    return o
def gaze(eye,h,target):
    R=headR(h['yaw'],h['pitch'],h['roll']); d=R.T@nrm(np.array(target)-eye)
    return np.degrees(np.arctan2(d[0],-d[1])),np.degrees(np.arcsin(d[2]))   # yaw to +x(figure left), pitch up
def look(yaw_l,yaw_r,pit):
    k=lambda a:max(a,0)/30
    return dict(eyeLookOut_L=k(yaw_l),eyeLookIn_L=k(-yaw_l),eyeLookIn_R=k(yaw_r),eyeLookOut_R=k(-yaw_r),eyeLookUp=k(pit),eyeLookDown=k(-pit))
MARY=dict(browInnerUp=1.45,browDown=.55,browOuterUp=-.25,mouthSmile=.2,mouthFrown=.36,mouthPress=.1,mouthShrugLower=.22,cheekSquint=.15,eyeBlink=-.15)
JES=dict(mouthSmile=1.25,cheekSquint=.8,eyeSquint=.12,eyeWide=.25,browInnerUp=.35,browOuterUp=.35,jawOpen=.025,mouthStretch=-.42)
def heads(cfg=CFG,mx=MARY,bx=JES):
    m=faces.mary({}); b=faces.baby({})
    em=eyes(m,cfg['m_scale'],cfg['m_head'],MPIV); eb=eyes(b,cfg['b_scale'],cfg['b_head'],BPIV)
    cm=(em['l'][0]+em['r'][0])/2; cb=(eb['l'][0]+eb['r'][0])/2
    gm={s:gaze(em[s][0],cfg['m_head'],cb) for s in 'lr'}; bt=em['r'][0]*.75+cm*.25; gb={s:gaze(eb[s][0],cfg['b_head'],bt) for s in 'lr'}
    me=dict(mx); 
    for k,w in look(gm['l'][0],gm['r'][0],gm['l'][1]).items(): me[k]=me.get(k,0)+w
    be=dict(bx)
    for k,w in look(gb['l'][0],gb['r'][0],gb['l'][1]).items(): be[k]=be.get(k,0)+w
    def cl(d): return d
    mv=place(faces.mary(me),cfg['m_scale'],cfg['m_head'],MPIV); bv=place(faces.baby(be),cfg['b_scale'],cfg['b_head'],BPIV)
    return dict(bt=bt,m=mv,b=bv,em=em,eb=eb,gm=gm,gb=gb,cm=cm,cb=cb)
def eyeball(c,r,target,iris=.52,n=48,carve=True):
    # sphere with a carved iris ring + pupil pit with a light catch, aimed at target
    d=nrm(np.array(target)-c); u=np.linspace(0,np.pi,n*2); t=np.linspace(0,2*np.pi,n*2,endpoint=False)
    U,T=np.meshgrid(u,t,indexing='ij'); rr=np.full(U.shape,r); 
    a=U/ (iris)   # iris half angle in rad
    if carve:
        rr=rr-r*.05*np.exp(-((a-1)/.12)**2)-r*.22*np.clip(1-(U/(iris*.55))**2,0,1)**.7
    e1=nrm(np.cross(d,[0,0,1])); e2=np.cross(e1,d)
    P=c+rr[...,None]*(np.cos(U)[...,None]*d+np.sin(U)[...,None]*(np.cos(T)[...,None]*e1+np.sin(T)[...,None]*e2))
    N,K=U.shape; f=[]; idx=np.arange(N*K).reshape(N,K)
    i,j=np.meshgrid(np.arange(N-1),np.arange(K),indexing='ij'); i=i.ravel();j=j.ravel();j2=(j+1)%K
    f=np.stack([idx[i,j],idx[i,j2],idx[i+1,j2],idx[i+1,j]],1)
    kind=(U[:-1,:].ravel()<iris)
    return P.reshape(-1,3),f,kind
def orient(M,S,fdir,pdir):
    """hand direction = fdir, palm faces pdir"""
    W=M.p('wrist.'+S); f=nrm(M.p('finger3-1.'+S)-W); i=M.p('finger2-1.'+S); l=M.p('finger5-1.'+S); a=nrm(l-i); n=nrm(np.cross(f,a))*(1 if S=='R' else -1)
    fd=nrm(fdir); pd=np.array(pdir,float); pd=nrm(pd-(pd@fd)*fd)
    A=np.stack([f,n,np.cross(f,n)],1); Bm=np.stack([fd,pd,np.cross(fd,pd)],1); M.rot('wrist.'+S,Bm@A.T)
def together(M,S,ks=((2,.6),(4,.6),(5,.7))):
    d3=nrm(M.p('finger3-2.'+S)-M.p('finger3-1.'+S))
    for f,k in ks:
        a=nrm(M.p(f'finger{f}-2.{S}')-M.p(f'finger{f}-1.{S}')); M.aim(f'finger{f}-1.{S}',f'finger{f}-2.{S}',a*(1-k)+d3*k)
def curl(M,S,t):
    i=M.p('finger2-1.'+S); l=M.p('finger5-1.'+S); ax=nrm(l-i)*(1 if S=='L' else -1)
    for f,d in t.items():
        for k,g in enumerate(d,1): M.turn(f'finger{f}-{k}.{S}',ax,g)
def ik(M,S,W,pole):
    """two bone reach: wrist to W, elbow toward pole"""
    A=M.p('upperarm01.'+S); E=M.p('lowerarm01.'+S); H=M.p('wrist.'+S); a=np.linalg.norm(E-A); b=np.linalg.norm(H-E); W=np.array(W,float); d=np.linalg.norm(W-A); u=nrm(W-A)
    if d>.985*(a+b): print('reach short',S,round(d-(a+b),1)); d=.985*(a+b)
    x=(a*a-b*b+d*d)/(2*d); h=np.sqrt(max(a*a-x*x,0)); p=np.array(pole,float); p=nrm(p-(p@u)*u); e=A+u*x+p*h
    M.aim('upperarm01.'+S,'lowerarm01.'+S,e-A); M.aim('lowerarm01.'+S,'wrist.'+S,A+u*d-M.p('lowerarm01.'+S))
HOLD=dict(L=dict(W=(31.5,-15.5,98.0),pole=(1,.7,-.3),f=(-.92,-.20,.16),p=(0,.05,1),curl={1:(0,2,2),2:(10,14,8),3:(12,16,8),4:(14,16,8),5:(16,18,8)}),
          R=dict(W=(6.0,-20.8,117.0),pole=(-.8,-.1,-1),f=(.90,.05,.32),p=(.10,1,.0),curl={1:(4,6,4),2:(8,14,8),3:(10,16,10),4:(12,18,10),5:(14,20,12)}))
def bodies(cfg=CFG,hold=None):
    hold=hold or HOLD
    M=Body(mh.WOMAN); y=cfg['body_yaw']
    M.turn('root',(0,0,1),y); w=lambda d: rotz(y)@nrm(d)
    M.turn('spine03',(0,0,1),4); M.turn('spine02',w((0,1,0)),-3); M.turn('spine01',w((1,0,0)),4)
    for S in 'LR':
        h=hold[S]; ik(M,S,h['W'],h['pole']); orient(M,S,h['f'],h['p']); together(M,S); curl(M,S,h['curl'])
    B=Body(mh.BABY,scale=1.12)
    # chest leans on her breast, front toward -x and a little to her
    yb=-74; B.turn('root',(0,0,1),yb); f=nrm((np.sin(np.radians(yb)),-np.cos(np.radians(yb)),0)); side=nrm(np.cross((0,0,1),f))
    B.turn('root',side,12)      # lean in
    B.move(np.array(cfg['b_head']['pivot'])+[1.4,.2,-1.5]-B.p('neck01'))
    for S,k in (('L',1),('R',-1)):
        B.aim('upperleg01.'+S,'lowerleg01.'+S,f*1+side*(.42 if S=='L' else .52)+np.array([0,0,-.45 if S=='L' else -.36])); B.aim('lowerleg01.'+S,'foot.'+S,(f*.06+side*.26 if S=='L' else f*.46+side*.66)+np.array([0,0,-1]))
    B.aim('upperarm01.L','lowerarm01.L',f*.80+side*.22+np.array([0,0,-.50])); B.aim('lowerarm01.L','wrist.L',f*.95+side*(-.22)+np.array([0,0,.58]))
    B.aim('upperarm01.R','lowerarm01.R',f*.8+side*(-.15)+np.array([0,0,-.6])); B.aim('lowerarm01.R','wrist.R',f*1.0+side*(.05)+np.array([0,0,.2]))
    return M,B
if __name__=='__main__':
    H=heads(); print({k:np.round(H[k],1) if k[0]=='c' else {s:np.round(x,1) for s,x in H[k].items()} for k in ('gm','gb','cm','cb')})
    M,B=bodies()
    for n in ('upperarm01.L','lowerarm01.L','wrist.L','finger3-1.L','upperarm01.R','lowerarm01.R','wrist.R','head','neck01','pelvis.L','spine05','lowerleg01.L','foot.L'): print(n,M.p(n).round(1), B.p(n).round(1))
