import sys; sys.path.insert(0,'/tmp/work'); sys.path.insert(0,'/tmp/w2')
import numpy as np, trimesh, render, sil
from PIL import Image, ImageDraw, ImageFont
D='/mnt/project-files/3d-design/doberman/'
font=ImageFont.load_default(size=40)
W,H=1774,887
def side_exact(m,color=(0.22,0.22,0.24)):
    v=m.vertices; px,py=sil.mm2px(v[:,0],v[:,2]); Z=v[:,1]  # camera at -y looking +y: smaller y is nearer
    n=m.face_normals
    fwd=np.array([0,1.0,0]); up=np.array([0,0,1.0]); right=np.array([1.0,0,0])
    L1=-fwd*0.6+up*0.6-right*0.35; L1/=np.linalg.norm(L1)
    L2=-fwd*0.5+right*0.7; L2/=np.linalg.norm(L2)
    diff=0.18+0.75*np.clip(n@L1,0,1)+0.25*np.clip(n@L2,0,1)
    view=np.clip(-(n@fwd),0,1)
    shade=np.clip(np.array(color)*diff[:,None]+0.18*view[:,None]**10,0,1)
    zb=np.full((H,W),np.inf); img=np.ones((H,W,3))*np.array([0.97,0.95,0.92])
    render.raster(px.astype(float),py.astype(float),Z.astype(float),m.faces.astype(np.int64),shade,W,H,zb,img)
    return Image.fromarray((img*255).astype(np.uint8))
def lab(im,t):
    d=ImageDraw.Draw(im); d.text((24,18),t,fill=(30,30,30),font=font); return im
ref=Image.open('/tmp/ref/ref.png').convert('RGB')
a=trimesh.load(D+'v2_reference_match/Doberman_ref_fullsize_unsplit.stl')
b=trimesh.load(D+'v2_floppy_ears_long_tail/Doberman_floppy_fullsize_unsplit.stl')
R=np.load('/tmp/w2/ref_mask.npy')
ious=[]
for m in (a,b):
    M=sil.mesh_mask(m,R.shape); ious.append((R&M).sum()/(R|M).sum())
ims=[lab(ref.copy(),'Your reference'),lab(side_exact(a),'New model, same angle (outline match %.0f%%)'%(100*ious[0])),lab(side_exact(b),'Variant: floppy ears + natural tail')]
o=Image.new('RGB',(W,H*3)); [o.paste(im,(0,i*H)) for i,im in enumerate(ims)]
o.resize((1400,int(1400*H*3/W)),Image.LANCZOS).save(D+'v2_compare_side_vs_reference.png')
# three-quarter views
views=[(235,18,'three-quarter'),(180,6,'front'),(300,22,'rear three-quarter')]
ims=[]
for m,t in [(a,'Reference match'),(b,'Floppy variant')]:
    for az,el,v in views:
        im=render.render(m,az,el,W=900,H=620,color=(0.28,0.28,0.30)); d=ImageDraw.Draw(im); d.text((14,10),f'{t}: {v}',fill=(30,30,30),font=ImageFont.load_default(size=30)); ims.append(im)
o=Image.new('RGB',(2700,1240)); [o.paste(im,((i%3)*900,(i//3)*620)) for i,im in enumerate(ims)]
o.resize((2400,int(2400*1240/2700)),Image.LANCZOS).save(D+'v2_views_3d.png')
print('ious',ious)
