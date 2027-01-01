import numpy as np, trimesh, numba
from PIL import Image, ImageDraw

@numba.njit(cache=True)
def raster(px, py, pz, tri, shade, W, H, zbuf, img):
    for t in range(tri.shape[0]):
        a, b, c = tri[t,0], tri[t,1], tri[t,2]
        x0,y0,z0 = px[a],py[a],pz[a]; x1,y1,z1 = px[b],py[b],pz[b]; x2,y2,z2 = px[c],py[c],pz[c]
        minx = max(int(np.floor(min(x0,min(x1,x2)))),0); maxx = min(int(np.ceil(max(x0,max(x1,x2)))),W-1)
        miny = max(int(np.floor(min(y0,min(y1,y2)))),0); maxy = min(int(np.ceil(max(y0,max(y1,y2)))),H-1)
        den = (y1-y2)*(x0-x2)+(x2-x1)*(y0-y2)
        if abs(den) < 1e-12: continue
        for yy in range(miny, maxy+1):
            for xx in range(minx, maxx+1):
                fx = xx+0.5; fy = yy+0.5
                w0 = ((y1-y2)*(fx-x2)+(x2-x1)*(fy-y2))/den
                w1 = ((y2-y0)*(fx-x2)+(x0-x2)*(fy-y2))/den
                w2 = 1-w0-w1
                if w0>=-1e-6 and w1>=-1e-6 and w2>=-1e-6:
                    z = w0*z0+w1*z1+w2*z2
                    if z < zbuf[yy,xx]:
                        zbuf[yy,xx] = z
                        img[yy,xx] = shade[t]

def look(azim_deg, elev_deg):
    az, el = np.radians(azim_deg), np.radians(elev_deg)
    # camera direction (from target to camera)
    d = np.array([np.cos(el)*np.cos(az), np.cos(el)*np.sin(az), np.sin(el)])
    fwd = -d
    up = np.array([0,0,1.0])
    right = np.cross(fwd, up); right/=np.linalg.norm(right)
    up2 = np.cross(right, fwd)
    return right, up2, fwd

def render(mesh, azim, elev, W=900, H=700, color=(0.80,0.55,0.35), title=None, highlight=None):
    v = mesh.vertices - mesh.bounds.mean(0)
    right, up, fwd = look(azim, elev)
    X = v@right; Y = v@up; Z = v@fwd
    span = max(X.max()-X.min(), (Y.max()-Y.min())*W/H)*1.15
    s = W/span
    px = (X - (X.max()+X.min())/2)*s + W/2
    py = H/2 - (Y - (Y.max()+Y.min())/2)*s
    n = mesh.face_normals
    L1 = -fwd*0.6 + up*0.6 + right*0.3; L1/=np.linalg.norm(L1)
    L2 = -fwd*0.5 - right*0.7; L2/=np.linalg.norm(L2)
    diff = 0.2 + 0.65*np.clip(n@L1,0,1) + 0.25*np.clip(n@L2,0,1)
    view = np.clip(-(n@fwd),0,1)
    base = np.tile(np.array(color),(len(n),1))
    if highlight is not None:
        base[highlight] = (0.35,0.55,0.85)
    shade = np.clip(base*diff[:,None] + 0.12*view[:,None]**8, 0, 1)
    zbuf = np.full((H,W), np.inf); img = np.ones((H,W,3))*0.96
    raster(px.astype(np.float64), py.astype(np.float64), Z.astype(np.float64), mesh.faces.astype(np.int64), shade, W, H, zbuf, img)
    im = Image.fromarray((img*255).astype(np.uint8))
    if title:
        ImageDraw.Draw(im).text((12,10), title, fill=(40,40,40))
    return im

def sheet(mesh, path, views=((270,5,'front'),(180,5,'side'),(225,20,'three-quarter'),(45,20,'rear three-quarter')), **kw):
    ims = [render(mesh, a, e, title=t, **kw) for a,e,t in views]
    W,H = ims[0].size
    cols = 2; rows = (len(ims)+1)//2
    out = Image.new('RGB',(W*cols,H*rows),(245,245,245))
    for i,im in enumerate(ims): out.paste(im,((i%cols)*W,(i//cols)*H))
    out.save(path)
