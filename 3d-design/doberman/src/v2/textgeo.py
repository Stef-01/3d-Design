import numpy as np
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
from shapely.geometry import Polygon, MultiPolygon, box
from shapely.affinity import scale as sscale, translate
from skimage.morphology import skeletonize
from scipy import ndimage
from PIL import Image, ImageDraw
def text_poly(font, text='Biscoff'):
    fp=FontProperties(fname=font); tp=TextPath((0,0),text,size=10,prop=fp)
    acc=None
    for p in tp.to_polygons():
        if len(p)<3: continue
        pg=Polygon(p).buffer(0)
        acc=pg if acc is None else acc.symmetric_difference(pg)
    return acc.buffer(0)
def fit(g, maxw, maxh):
    x0,y0,x1,y1=g.bounds; k=min(maxw/(x1-x0), maxh/(y1-y0))
    g=sscale(g,k,k,origin=(0,0)); x0,y0,x1,y1=g.bounds
    return translate(g,-(x0+x1)/2,-(y0+y1)/2), k
def raster(g,res=0.02,pad=1.0):
    x0,y0,x1,y1=g.bounds; W=int((x1-x0+2*pad)/res); H=int((y1-y0+2*pad)/res)
    im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im)
    def tr(c): return [((x-x0+pad)/res,(y1+pad-y)/res) for x,y in c]
    geoms=list(g.geoms) if isinstance(g,MultiPolygon) else [g]
    for pg in geoms:
        d.polygon(tr(pg.exterior.coords),fill=255)
        for i in pg.interiors: d.polygon(tr(i.coords),fill=0)
    return np.asarray(im)>0
def widths(mask,res=0.02):
    sk=skeletonize(mask); dt=ndimage.distance_transform_edt(mask)*res
    w=2*dt[sk]; return w
def stats(g,res=0.02):
    m=raster(g,res); ws=widths(m,res)
    # gaps: background inside bbox (exclude outer pad region by restricting to convex hull)
    hull=raster(g.convex_hull,res); bg=hull&~m
    gs=widths(bg,res) if bg.any() else np.array([9.9])
    return np.percentile(ws,[1,5,50]), np.percentile(gs,[1,5,50]) if len(gs) else None, m
from skimage import measure
def min_stroke(mask, t_mm, res=0.02):
    sk=skeletonize(mask)
    r=int(round(t_mm/2/res))
    yy,xx=np.mgrid[-r:r+1,-r:r+1]; disk=(xx**2+yy**2)<=r*r
    thick=ndimage.binary_dilation(sk,structure=disk)
    return mask|thick
def gap_check(mask, gmin_mm, res=0.02):
    # background regions narrower than gmin inside the word's hull
    bg=~mask
    r=int(round(gmin_mm/2/res)); yy,xx=np.mgrid[-r:r+1,-r:r+1]; disk=(xx**2+yy**2)<=r*r
    opened=ndimage.binary_opening(bg,structure=disk)
    closed=bg&~opened
    return closed
def mask_to_polys(mask,g_bounds,res=0.02,pad=1.0):
    x0,y0,x1,y1=g_bounds
    cs=measure.find_contours(np.pad(mask,1).astype(float),0.5)
    out=[]
    for c in cs:
        r_,c_=c[:,0]-1,c[:,1]-1
        x=c_*res+x0-pad; y=y1+pad-r_*res
        out.append(np.c_[x,y])
    return out
def disk(r):
    yy,xx=np.mgrid[-r:r+1,-r:r+1]; return (xx**2+yy**2)<=r*r
def thicken(mask,t_mm,res=0.02):
    r=int(round(t_mm/2/res))
    opened=ndimage.binary_opening(mask,structure=disk(r))
    thin=mask&~opened
    # keep only thin pieces that are real strokes (drop tiny corner slivers)
    lab,n=ndimage.label(thin); sizes=ndimage.sum(thin,lab,range(1,n+1))
    keep=np.isin(lab,1+np.where(sizes>(r*r*1.5))[0])
    grown=ndimage.binary_dilation(keep,structure=disk(int(r*0.6)))&ndimage.binary_dilation(mask,structure=disk(int(r*0.6)))
    return mask|grown, keep
