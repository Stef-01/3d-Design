import numpy as np, trimesh
from PIL import Image, ImageDraw
from scipy import ndimage
S=419.68/1675.0
def ref_mask():
    im=np.asarray(Image.open('/tmp/ref/ref.png').convert('L')).astype(float)
    m=im<110
    m=ndimage.binary_closing(m,iterations=2); m=ndimage.binary_fill_holes(m)
    lab,n=ndimage.label(m); sizes=ndimage.sum(m,lab,range(1,n+1)); m=lab==(1+np.argmax(sizes))
    return m
def px2mm(px,py): return -209.87+(px-50)*S, 0.32+(772-py)*S
def mm2px(x,z): return 50+(x+209.87)/S, 772-(z-0.32)/S
def mesh_mask(mesh, shape):
    H,W=shape; img=Image.new('L',(W,H),0); d=ImageDraw.Draw(img)
    v=mesh.vertices; px,py=mm2px(v[:,0],v[:,2])
    for f in mesh.faces:
        d.polygon([(px[i],py[i]) for i in f],fill=255)
    return np.asarray(img)>0
