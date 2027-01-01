from split3 import *
h,R,c,L,sv,sf,hv,hf=head('m'); a=L.cov(sv,sf)>.5; hr=fillf(L.cov(hv,hf)>.5,.2); b=fillf(a|hr,.5)
V,f,kd=o['eye_ml']; e=L.cov(W(V),feat.tri(f) if f.shape[1]==4 else f)>.5; ctr=L.to(W(H['em']['l'][0][None]))[0]; ix=((ctr-L.g.lo)/FV).astype(int); print(ix,F if 'F' in globals() else '')
ims=[]
for dz in (-8,0,6):
    im=np.zeros(b.shape[:2]+(3,),'u1'); im[...,0]=a[:,:,ix[2]+dz]*255; im[...,1]=b[:,:,ix[2]+dz]*255; im[...,2]=e[:,:,ix[2]+dz]*255; ims.append(im.transpose(1,0,2)[:220])
from PIL import Image; x=np.concatenate(ims,1); Image.fromarray(x).resize((x.shape[1]*2,x.shape[0]*2),0).save('o/dbg.png')
