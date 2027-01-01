import sys; sys.path.insert(0,'/tmp/work')
import numpy as np, trimesh
from render import raster, look
from PIL import Image, ImageDraw
BLK=(0.20,0.19,0.19); TAN=(0.78,0.50,0.26); BED=(0.82,0.83,0.85); TOW=(0.55,0.62,0.70)
def R(parts, azim, elev, W=900, H=700, target=None, span=None, title=None):
    mesh=trimesh.util.concatenate([p for p,_ in parts]); cols=np.vstack([np.tile(c,(len(p.faces),1)) for p,c in parts])
    c0=mesh.bounds.mean(0) if target is None else np.array(target,float)
    v=mesh.vertices-c0; right,up,fwd=look(azim,elev)
    X=v@right; Y=v@up; Z=v@fwd
    if span is None: span=max(X.max()-X.min(),(Y.max()-Y.min())*W/H)*1.12; cx=(X.max()+X.min())/2; cy=(Y.max()+Y.min())/2
    else: cx=cy=0
    s=W/span; px=(X-cx)*s+W/2; py=H/2-(Y-cy)*s
    n=mesh.face_normals
    L1=-fwd*0.6+up*0.6+right*0.3; L1/=np.linalg.norm(L1); L2=-fwd*0.5-right*0.7; L2/=np.linalg.norm(L2)
    diff=0.25+0.65*np.clip(n@L1,0,1)+0.25*np.clip(n@L2,0,1); view=np.clip(-(n@fwd),0,1)
    shade=np.clip(cols*diff[:,None]+0.10*view[:,None]**8,0,1)
    zb=np.full((H,W),np.inf); img=np.ones((H,W,3))*0.96
    raster(px.astype(np.float64),py.astype(np.float64),Z.astype(np.float64),mesh.faces.astype(np.int64),shade,W,H,zb,img)
    im=Image.fromarray((img*255).astype(np.uint8))
    if title: ImageDraw.Draw(im).text((12,10),title,fill=(40,40,40))
    return im
def grid(ims,path,cols=2):
    W,H=ims[0].size; rows=(len(ims)+cols-1)//cols; out=Image.new('RGB',(W*cols,H*rows),(245,245,245))
    for i,im in enumerate(ims): out.paste(im,((i%cols)*W,(i//cols)*H))
    out.save(path)
if __name__=='__main__':
    D='/mnt/project-files/3d-design/doberman/a2l_combo/'
    b=trimesh.load('/tmp/w3/mc2_black.stl'); t=trimesh.load('/tmp/w3/mc2_tan.stl')
    lt=trimesh.load('/tmp/w3/bo_tan.stl'); lb=trimesh.load('/tmp/w3/bo_black.stl')
    mc=[(b,BLK),(t,TAN)]
    txt=lt.bounds.mean(0); print('text centre',txt.round(1))
    head=np.array([-140,0,88.0])
    grid([R(mc,270,5,title='multicolour: side'),R(mc,225,20,title='multicolour: three-quarter'),
          R(mc,215,12,target=head,span=120,title='multicolour: head close-up'),R(mc,270,-75,target=txt,span=75,title='Biscoff on the belly (tan inlay)')],D+'preview_A2L_multicolour.png')
    grid([R([(lb,BLK),(lt,TAN)],225,20,title='lettering-only option: black dog, tan Biscoff'),R([(lb,BLK),(lt,TAN)],270,-75,target=txt,span=75,title='lettering-only option: belly')],D+'preview_A2L_lettering_only.png')
    # plate view
    P='/mnt/project-files/3d-design/doberman/a2l_combo/'
    pb=trimesh.load(P+'Doberman_Biscoff_A2L_92pct_multicolour_black.stl'); pt=trimesh.load(P+'Doberman_Biscoff_A2L_92pct_multicolour_tan.stl')
    bed=trimesh.creation.box(extents=[330,320,1]); bed.apply_translation([165,160,-0.6])
    tow=trimesh.creation.box(extents=[35,50,41.6]); tow.apply_translation([15+17.5,15+25,20.8])
    pl=[(bed,BED),(tow,TOW),(pb,BLK),(pt,TAN)]
    grid([R(pl,270,89,title='A2L plate 330 x 320, top view: purge tower bottom-left'),R(pl,240,35,title='A2L plate, lying on its side, 384 mm long')],D+'preview_A2L_plate.png')
