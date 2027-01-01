"""The dune: one smooth pebble worn into seats. A crest climbs along the back from the mist to the body cream, sweeps round the right end and runs out in a low front.
Shaped as a distance field (true soft blends), then every seat is cut to its exact size. mm, x along, y front(-) to back(+), z up.   python dune.py OUTDIR [grid]"""
from flow import *
import station2 as s2, trimesh
from skimage.measure import marching_cubes
SLEEVE = 1.8                                                                                  # hidden lift-out sleeve that grips each pump
IT = {'Glycolic acid': ((-103.5, 38), 26, 'mist'), 'Toner': ((-57.5, 36.5), 27, 'small'), 'Face cream': ((-11.5, 36.5), 29, 'small'), 'Body cream': ((67, 43.5), 34, 'big'), 'Sunscreen': ((101, -26), 23, 'small')}
JAR, TUB = ((21, -36), 6), ((-72, -38), 6); RJ, RT = s2.JAR['d']/2+1.0, 29.0
CREST = PchipInterpolator([-140, -104, -58, -12, 40, 90, 140], [73, 75, 79, 84, 91, 93.5, 92]); RIPPLE = float(os.environ.get('RIPPLE', 1.0))
def rin(k): return dict(mist=22.0, small=SMALL['d']/2+.4+SLEEVE)[k]
def outline(it, g=0.0): (x, y), z, k = it; return st.stadium(x, y, BIG['W'], BIG['D'], .5+SLEEVE+g) if k == 'big' else Point(x, y).buffer(rin(k)+g, quad_segs=64)
def smin(a, b, k): h = np.maximum(k-np.abs(a-b), 0)/k; return np.minimum(a, b)-h*h*k/4
def smax(a, b, k): return -smin(-a, -b, k)
def disc(X, Y, c, r): return np.hypot(X-c[0], Y-c[1])-r
def pill(X, Y, c, W, D, r): h = W/2-D/2; return np.hypot(np.maximum(np.abs(X-c[0])-h, 0), Y-c[1])-r
def pdist(poly, X, Y): p = shapely.points(X.ravel(), Y.ravel()); d = shapely.distance(poly.exterior, p); return np.where(shapely.contains(poly, p), -d, d).reshape(X.shape)
def pebble(q, n=4, m=720):
    """the calmest closed curve (a few slow waves) that still holds the outline q"""
    r = shapely.orient_polygons(q, exterior_cw=False).exterior; p = shapely.get_coordinates(r.interpolate(np.linspace(0, r.length, m, endpoint=False))) @ [1, 1j]; F = np.fft.fft(p); k = np.fft.fftfreq(m, 1/m); F[np.abs(k) > n] = 0; z = np.fft.ifft(F); g = Polygon(np.c_[z.real, z.imag]); lo, hi = 0, 20
    for _ in range(12): a = (lo+hi)/2; lo, hi = (lo, a) if g.buffer(a).contains(q) else (a, hi)
    return g.buffer(hi, quad_segs=48)
from functools import lru_cache
BACK = ('Glycolic acid', 'Toner', 'Face cream', 'Body cream')
@lru_cache(None)
def base(): return pebble(unary_union([outline(IT['Glycolic acid'], 5.8), outline(IT['Body cream'], 5.8), outline(IT['Sunscreen'], 5.8), Point(*TUB[0]).buffer(RT+5), Point(*JAR[0]).buffer(RJ+4.5)]).convex_hull, 6)
@lru_cache(None)
def crest_line(): return pebble(unary_union([outline(IT[n], 6.2) for n in BACK]).convex_hull, 10)
def field(X, Y, Z):
    x, y = X[:, :, 0], Y[:, :, 0]; e = lambda q: q[..., None]; pb = e(pdist(base(), x, y)); cr = e(CREST(x)); z = Z
    pr = e(pdist(crest_line(), x, y)); ridge = smax(pr-.05*np.maximum(cr-z, 0), z-cr, 6)
    s = e(disc(x, y, IT['Sunscreen'][0], rin('small')+5.4)); hs = 61+.30*e(y+28); swell = smax(s-.16*np.maximum(61-z, 0), z-hs, 7)
    low = z-(20.5+3.5*smooth(1+(pb+3)/16)+5*smooth(e((x-20)/90)))
    d = smin(smin(ridge, swell, 40), low, 34); d = smax(d, pb+1.0*smooth(z/95), 7)                        # everything lives inside one pebble outline
    if RIPPLE:
        v = z-.42*(cr-84)-1.6*np.sin(e(x)/41); fade = smooth((cr-9-z)/16)*smooth((z-5)/12)*smooth((e(y)-4)/50); d = d+RIPPLE*fade*(.5+.5*np.cos(2*np.pi*v/6.5))      # raked-sand lines on the back that die out round the ends
    h = smax(e(pdist(crest_line().buffer(-6.4), x, y)), cr-8-z, 6)                                         # one shared shell-like hollow along the crest, the seats sink from its floor
    for n, it in IT.items(): c, zf, k = it; h = smin(h, smax(e(pdist(outline(it, -.5), x, y)), zf+1-z, 2), 7)
    for (c, zf), r in ((JAR, RJ), (TUB, RT)): h = smin(h, smax(e(disc(x, y, c, r-.5)), zf+1-z, 2), .01)
    for n, (dx, dy) in DRAIN.items():                                                                      # a small worn hole lets every pump seat run out into the one valley
        (cx, cy), zf, k = IT[n]; A = np.array([cx, cy, zf+2.6]); B = np.array([cx+dx, cy+dy, 23.5]); w = B-A; t = np.clip(((X-A[0])*w[0]+(Y-A[1])*w[1]+(Z-A[2])*w[2])/(w@w), 0, 1); h = smin(h, np.sqrt((X-A[0]-t*w[0])**2+(Y-A[1]-t*w[1])**2+(Z-A[2]-t*w[2])**2)-3.4, 4)
    return smax(smax(d, -h, 5), -z, 5)
def surface(h=1.0, levels=(0.0,)):
    gx, gy, gz = np.arange(-140, 141, h), np.arange(-90, 90, h), np.arange(-3, 105, h); X, Y, Z = np.meshgrid(gx, gy, gz, indexing='ij'); D = field(X, Y, Z).astype(np.float32); out = []
    for l in levels:
        v, f, _, _ = marching_cubes(D, l+1.7e-4, spacing=(h, h, h), allow_degenerate=True); v = v+np.array([gx[0], gy[0], gz[0]]); t = trimesh.Trimesh(v, f, process=False)
        if t.volume < 0: f = f[:, ::-1]
        m = Manifold(Mesh(v.astype(np.float32), f.astype(np.uint32))); out.append(max(m.decompose(), key=lambda q: q.volume()))
    return out
DRAIN = {'Glycolic acid': (13, -46), 'Toner': (-6, -43), 'Face cream': (16, -44), 'Body cream': (-14, -52), 'Sunscreen': (-38, 14)}
NAMES = {'Glycolic acid': (-100, 60), 'Toner': (-57.5, 63.5), 'Face cream': (-12, 68), 'Body cream': (40, 74.5), 'Sunscreen': (106, 41), "Kiehl's": (21, 11.5), 'Vaseline': (-72, 11.5)}
def word(n, cap=7.0):
    """raised name that bends with the surface it sits on"""
    x, z = NAMES[n]; r = shapely.orient_polygons(crest_line() if n in BACK else Point(*IT[n][0]).buffer(rin('small')+7, quad_segs=64) if n == 'Sunscreen' else base(), exterior_cw=False).exterior; m = mk(st.text(n, 0, z, cap), 0, 40).refine_to_length(1.5); L = r.length
    s = np.arange(0, L, .25); p = shapely.get_coordinates(r.interpolate(s)); f = p[:, 1] < (24 if n in BACK else -28); i = np.where(f)[0][np.argmin(np.abs(p[f, 0]-x))]; w = 24; q = (np.roll(p, -w, 0)-np.roll(p, w, 0)); q /= np.linalg.norm(q, axis=1)[:, None]; N = np.c_[q[:, 1], -q[:, 0]]
    def f_(v): k = (i+np.round(v[:, 0]/.25).astype(int)) % len(s); o = p[k]+q[k]*(v[:, 0]-np.round(v[:, 0]/.25)*.25)[:, None]+N[k]*(v[:, 2]-14)[:, None]; return np.c_[o, v[:, 1]]
    return m.warp_batch(f_)
def build(h=1.0):
    a, b = surface(h, (0.0, .9)); cuts = [mk(outline(it), it[1], 300) for it in IT.values()]+[Manifold.cylinder(200, r, r, 180).translate((*c, zf)) for (c, zf), r in ((JAR, RJ), (TUB, RT))]
    a = a.trim_by_plane((0, 0, 1), 0)-add(cuts); keep = add([mk(outline(it, 2.5), it[1], 300) for it in IT.values()]); t = (add([word(n, 5.9 if n == 'Sunscreen' else 7.0) for n in NAMES]) ^ b)-a-keep
    sl = add([mk(outline(it, -.1).difference(outline(it, -SLEEVE)), it[1], CREST(it[0][0])-14 if n != 'Sunscreen' else 50) for n, it in IT.items() if it[2] != 'mist'])
    return a+sl, t, {}
if __name__ == '__main__':
    m, t, _ = build(float(sys.argv[2]) if len(sys.argv) > 2 else 1.0); b = m.bounding_box(); print('size', [round(b[i+3]-b[i], 1) for i in range(3)], [round(q) for q in b], 'cm3', round(m.volume()/1000), 'pieces', len(m.decompose()))
