import sys; sys.path.insert(0,'/tmp/work'); sys.path.insert(0,'/tmp/w2')
import numpy as np, trimesh, render
from PIL import Image, ImageDraw, ImageFont
from scipy.interpolate import RegularGridInterpolator
D='/mnt/project-files/3d-design/doberman/'; V=D+'v3_final_floppy_biscoff/'
F=lambda s: ImageFont.load_default(size=s)
m=trimesh.load(V+'Doberman_Biscoff_fullsize_unsplit.stl'); base=trimesh.load('/tmp/w2/fl2.stl')
# text faces
xs=np.arange(-66,-23,0.5); ys=np.arange(-6,6.01,0.5)
O=np.array([[x,y,-50.0] for x in xs for y in ys]); loc,ri,_=base.ray.intersects_location(O,np.tile([0,0,1.0],(len(O),1)),multiple_hits=False)
Z=np.full(len(O),np.nan); Z[ri]=loc[:,2]; f=RegularGridInterpolator((xs,ys),Z.reshape(len(xs),len(ys)),bounds_error=False,fill_value=None)
c=m.triangles_center; inbox=(c[:,0]>-65)&(c[:,0]<-25)&(np.abs(c[:,1])<5.5)&(c[:,2]<35)
hl=np.where(inbox)[0]; hl=hl[c[hl,2]>f(c[hl][:,:2])+0.15]
def lab(im,t,s=30):
    d=ImageDraw.Draw(im); d.text((14,10),t,fill=(30,30,30),font=F(s)); return im
col=(0.30,0.30,0.32)
ims=[lab(render.render(m,a,e,W=900,H=620,color=col),t) for a,e,t in [(270,3,'Side'),(235,18,'Three-quarter'),(300,22,'Rear three-quarter')]]
# underside close-up
B=((-80,-25,5),(-10,25,40)); sub_idx=np.where(np.all((c>=B[0])&(c<=B[1]),1))[0]
sub=m.submesh([sub_idx],append=True); mp={k:i for i,k in enumerate(sub_idx)}; hls=np.array([mp[k] for k in hl if k in mp])
u1=render.render(sub,270,-85,W=900,H=620,color=(0.62,0.62,0.66),highlight=hls)
u2=render.render(sub,250,-50,W=900,H=620,color=(0.62,0.62,0.66),highlight=hls)
ims+= [lab(u1,'Underside: Biscoff, 0.8 mm deep (blue)'), lab(u2,'Underside, angled')]
p=trimesh.load(V+'Doberman_Biscoff_onepiece_74pct.stl')
ims.append(lab(render.render(p,270,55,W=900,H=620,color=col),'Print plate: one piece, 74%, on its side'))
o=Image.new('RGB',(2700,1240),(245,245,245)); [o.paste(im,((i%3)*900,(i//3)*620)) for i,im in enumerate(ims)]
o.resize((2400,int(2400*1240/2700)),Image.LANCZOS).save(V+'preview_final_biscoff.png')
print('text faces',len(hl))
