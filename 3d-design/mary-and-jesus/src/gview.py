"""front view of what the sliced file really lays down: every outer-wall line, in its filament colour"""
import sys,re,numpy as np
from PIL import Image
f,out=sys.argv[1:3]; hexes=sys.argv[3].split(','); az=np.radians(float(sys.argv[4]) if len(sys.argv)>4 else 0); el=np.radians(float(sys.argv[5]) if len(sys.argv)>5 else 0); lw=float(sys.argv[6]) if len(sys.argv)>6 else .16
x=y=0.;z=0.;t=0;feat='';P=[];num=re.compile(r'([XYEIJ])(-?\d*\.?\d+)')
for s in open(f):
    if s[0]==';':
        if s.startswith('; FEATURE:'): feat=s[10:].strip()
        elif s.startswith('; Z_HEIGHT:'): z=float(s[11:])
        continue
    if s[0]=='T' and s[1:].strip().isdigit() and int(s[1:])<16: t=int(s[1:]); continue
    if s[:3] in('G1 ','G0 ','G2 ','G3 '):
        d=dict((a,float(b)) for a,b in num.findall(s.split(';')[0])); nx,ny=d.get('X',x),d.get('Y',y)
        if d.get('E',0)>0 and feat in('Outer wall','Overhang wall','Top surface','Gap infill','Floating vertical shell') and (nx!=x or ny!=y):
            n=max(2,int(np.hypot(nx-x,ny-y)/.08)); 
            if s[1] in '23' and 'I' in d:
                cx,cy=x+d['I'],y+d['J']; a0=np.arctan2(y-cy,x-cx); a1=np.arctan2(ny-cy,nx-cx); r=np.hypot(x-cx,y-cy); 
                if s[1]=='2' and a1>=a0: a1-=2*np.pi
                if s[1]=='3' and a1<=a0: a1+=2*np.pi
                n=max(3,int(abs(a1-a0)*r/.08)); w=np.linspace(a0,a1,n); xs,ys=cx+r*np.cos(w),cy+r*np.sin(w)
            else: w=np.linspace(0,1,n); xs,ys=x+(nx-x)*w,y+(ny-y)*w
            dx,dy=np.gradient(xs),np.gradient(ys); L=np.hypot(dx,dy)+1e-9; P.append(np.c_[xs,ys,np.full(n,z),np.full(n,t),dy/L,-dx/L])
        x,y=nx,ny
P=np.concatenate(P); c=P[:,:3]-[165,160,0]; X=c[:,0]*np.cos(az)+c[:,1]*np.sin(az); D=-c[:,0]*np.sin(az)+c[:,1]*np.cos(az); Zv=c[:,2]*np.cos(el)-(-D)*np.sin(el)*1; Dv=D*np.cos(el)-c[:,2]*np.sin(el)*1
px=.08; u=((X-X.min())/px).astype(int)+4; v=((Zv.max()-Zv)/px).astype(int)+4; W,H=u.max()+8,v.max()+8; zb=np.full((H,W),1e9); im=np.full((H,W,3),110.); col=np.array([[int(h[i:i+2],16) for i in(1,3,5)] for h in hexes],float)
nrm=np.abs(P[:,4]*np.cos(az+.6)+P[:,5]*np.sin(az+.6)); nx=(P[:,4]*np.sin(-az)+P[:,5]*np.cos(az)); sh=.55+.45*np.abs(P[:,4]*-.45+P[:,5]*.9)
k=int(round(lw/px/2)); o=np.argsort(-Dv); C=col[P[:,3].astype(int)]*sh[:,None]
for a in range(-k,k+1):
    for b in range(-1,2):
        vv=np.clip(v+a,0,H-1); uu=np.clip(u+b,0,W-1); im[vv[o],uu[o]]=im[vv[o],uu[o]]; 
        zz=Dv[o]; idx=vv[o]*W+uu[o]; fl=zb.ravel(); better=np.full(H*W,1e9); np.minimum.at(better,idx,zz); m=(zz<=better[idx]+1e-6)&(zz<fl[idx]-.02); fl[idx[m]]=zz[m]; im.reshape(-1,3)[idx[m]]=C[o][m]
Image.fromarray(im.clip(0,255).astype('u1')).save(out); print(W,H)
