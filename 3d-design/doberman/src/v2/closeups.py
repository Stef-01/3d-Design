import sys; sys.path.insert(0,'/tmp/work')
import numpy as np, trimesh, render
from PIL import Image, ImageDraw, ImageFont
from scipy.interpolate import RegularGridInterpolator
base=trimesh.load('/tmp/w2/fl2.stl')
xs=np.arange(-70,-19,0.5); ys=np.arange(-7.5,7.51,0.5)
O=np.array([[x,y,-50.0] for x in xs for y in ys]); loc,ri,_=base.ray.intersects_location(O,np.tile([0,0,1.0],(len(O),1)),multiple_hits=False)
Z=np.full(len(O),np.nan); Z[ri]=loc[:,2]; f=RegularGridInterpolator((xs,ys),Z.reshape(len(xs),len(ys)),bounds_error=False,fill_value=None)
names={'A':'A  Playfair Display Italic','B':'B  Cormorant Garamond Italic','C':'C  Great Vibes script'}
ims=[]
for k in sys.argv[1:]:
    m=trimesh.load(f'/tmp/w2/fl2_text_{k}.stl'); c=m.triangles_center
    B=((-82,-25,5),(-8,25,40)); idx=np.where(np.all((c>=B[0])&(c<=B[1]),1))[0]; sub=m.submesh([idx],append=True)
    cc=sub.triangles_center; hl=np.where((cc[:,0]>-70)&(cc[:,0]<-20)&(np.abs(cc[:,1])<7)&(cc[:,2]>f(cc[:,:2])+0.15))[0]
    for az,el in [(270,-85),(250,-45)]:
        im=render.render(sub,az,el,W=900,H=560,color=(0.62,0.62,0.66),highlight=hl)
        ImageDraw.Draw(im).text((14,10),names[k]+(' (from below)' if el<-60 else ' (angled)'),fill=(20,20,20),font=ImageFont.load_default(size=32)); ims.append(im)
o=Image.new('RGB',(1800,560*len(sys.argv[1:])),(245,245,245)); [o.paste(im,((i%2)*900,(i//2)*560)) for i,im in enumerate(ims)]
o.save('/tmp/w3/closeups.png')
