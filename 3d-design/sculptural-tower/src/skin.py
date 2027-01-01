"""The sculpted skin: fluted, twisting column with pockets melted into it. Drawn as a distance field, then turned into a mesh.
Our own geometry, measured by eye from Stefan's pictures; no maker's file was used. Units mm."""
import numpy as np, numba as nb
from math import pi, radians, cos, sin
from skimage.measure import marching_cubes
P = dict(H=160., N=72, Rv=87.3, swell=2.7, amp=3.2, twist=-60., k=.72, t=1.68,
         pr=45., bore=43.32, pc=127., pz=113., tilt=45., blend=11., part=1.)
def phase_deg(z, H, twist, k):        # twist of the ribs at height z: C-infinity over every joint, same slope both sides
    return twist*(z/H) - k*twist/(2*pi)*np.sin(2*pi*z/H)
@nb.njit(parallel=True, fastmath=True, cache=True)
def field(xs, ys, zs, H, N, Rv, swell, amp, twist, k, t, pr, bore, pc, pz, ct, st, blend, part, azs, a0, top):
    F = np.empty((len(xs), len(ys), len(zs)), np.float32); np_ = len(azs)
    dz = H*1.
    slope_mid = twist/H*(1+k)
    for i in nb.prange(len(xs)):
        for j in range(len(ys)):
            x, y = xs[i], ys[j]; r = np.sqrt(x*x+y*y); th = np.arctan2(y, x)
            if r < 60 or r > 172:
                for m in range(len(zs)): F[i, j, m] = 5.
                continue
            for m in range(len(zs)):
                z = zs[m]; c = .5-.5*np.cos(2*pi*z/H); rv = Rv+swell*c
                ph = twist*(z/H)-k*twist/(2*pi)*np.sin(2*pi*z/H)
                u = np.degrees(th)-a0-ph
                dt = 1e9; db = 1e9; fade = 1.; cap = -1e9; du = 0.
                for q in range(np_):
                    a = azs[q]; ca, sa = np.cos(a), np.sin(a); lx = x*ca+y*sa; ly = -x*sa+y*ca
                    px, pz_ = lx-pc, z-pz; ax = px*ct+pz_*st; wx = -px*st+pz_*ct; d = np.sqrt(wx*wx+ly*ly)
                    if lx < 20: continue
                    e = .9; q1, q2 = d-(pr-e), ax+e                         # rounded mouth edge
                    s = min(max(q1, q2), 0.)+np.sqrt(max(q1, 0.)**2+max(q2, 0.)**2)-e
                    s = max(s, 55.-lx); dt = min(dt, s)
                    db = min(db, max(d-bore, 52.-lx))
                    sd = max(d-pr, 0.); f = min(max((sd-1.5)/10., 0.), 1.); fade = min(fade, f*f*(3-2*f))
                    # ribs part around the pocket like water round a stone
                    if part > 0:
                        zc = pz-(pc-rv)*st/ct; phc = twist*(zc/H)-k*twist/(2*pi)*np.sin(2*pi*zc/H)
                        w = np.degrees(th-a); w = (w+180) % 360-180; w0 = w-(ph-phc)
                        lat = w0*rv*pi/180*.8; ver = (z-zc-6)*.72; rr2 = lat*lat+ver*ver+(w*rv*pi/180*.6)**2
                        du += part*w0*min(1., (30.**2)/max(rr2, 1.))*.55*np.exp(-rr2/60.**2)
                du *= c; w1 = min(max((H-1.-z)/16., 0.), 1.); w2 = min(max((z-1.)/12., 0.), 1.); fade = 1-(1-fade)*w1*w1*(3-2*w1)*w2*w2*(3-2*w2)      # both sides of a joint must meet with the same ribs
                cu = np.cos(pi*(u-du)*N/360.); rib = np.sqrt(cu*cu+.006)/1.003*fade
                # inner face: a true sideways offset of the ribbed outside, so the wall is a whole number of print lines everywhere
                rin = 1e9; uu = u-du
                for s_ in range(-4, 5):
                    off = s_*t/4.; cu2 = np.cos(pi*(uu+np.degrees(off/rv))*N/360.); rin = min(rin, amp*np.sqrt(cu2*cu2+.006)/1.003*fade-np.sqrt(max(t*t-off*off, 0.)))
                e1 = min(max((z-4.)/6., 0.), 1.); e2 = min(max((H-top-z)/6., 0.), 1.); fo = e1*e1*(3-2*e1)*e2*e2*(3-2*e2); R = rv+amp*rib; col = (r-R)*.8
                if np_:
                    h = max(blend-abs(col-dt), 0.)/blend; o = min(col, dt)-h*h*blend*.25
                    Ri = rv-t+fo*(rin+t); ci = (r-Ri)*.85
                    h2 = max(5.-abs(ci-db), 0.)/5.; inn = min(ci, db)-h2*h2*5*.25
                else: o = col; inn = (r-(rv-t+fo*(rin+t)))*.85
                F[i, j, m] = max(o, -inn)
    return F
def skin(H, azs, p=P, step=.75, zlo=-1.5, zhi=4.5, a0=0., twist=None, k=None):
    """a0 = starting angle of the ribs. Runs a little past both joints so the joint cone can cut through real ribs."""
    lim = 172. if len(azs) else 96.
    xs = np.arange(-lim, lim+step, step); zs = np.arange(zlo-step, H+zhi+2*step, step)
    F = field(xs, xs, zs, H, p['N'], p['Rv'], p['swell'], p['amp'], twist or p['twist'], p['k'] if k is None else k, p['t'], p['pr'], p['bore'], p['pc'], p['pz'], cos(radians(p['tilt'])), sin(radians(p['tilt'])), p['blend'], p['part'], np.radians(np.array(azs, float)) if len(azs) else np.zeros(0), a0, 34. if len(azs) else 21.)
    F[:, :, 0] = np.maximum(F[:, :, 0], .5); F[:, :, -1] = np.maximum(F[:, :, -1], .5)
    v, f, _, _ = marching_cubes(F, 0., spacing=(step,)*3); v += [xs[0], xs[0], zs[0]]
    return v, f
