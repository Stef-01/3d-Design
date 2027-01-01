"""Soft toothpaste tube, standing in a holder. A thin bendy wall (triangle mesh: stretch springs + hinge bending from the real wall stiffness D),
a rigid shoulder and cap, a welded flat end, and paste as a sealed heavy liquid (fixed volume, pressure grows with depth).
Paste is a yield-stress paste, so it is a little stiffer than this; bound() shows by how much, and it is small.
Units: m, kg, s, N.   tube_sim.py [quick|all] OUT.json"""
import sys, os, json, subprocess, tempfile, ctypes as ct, numpy as np
G = 9.81
def mesh(r=.019, L=.150, a=.0042, s0=0.):
    """s0 = how much of the tube from the flat end has been squeezed flat"""
    n = 2*int(round(np.pi*r/a)); a = 2*np.pi*r/n; m = int(round(L/(a*3**.5/2))); s = np.linspace(0, L, m+1); P0 = np.zeros(((m+1)*n, 3)); PC = P0.copy(); mir = np.zeros((m+1)*n, int); S = np.repeat(s, n)
    for i in range(m+1):
        f = (np.arange(n)+.5*(i % 2))*2*np.pi/n; f = (f+np.pi) % (2*np.pi)-np.pi; b = 1. if s[i] < s0 else (1-(s[i]-s0)/(L-s0))**1.15; b = min(b, 1. if s0 == 0 else .96)
        ci = np.c_[r*np.sin(f), r*np.cos(f)]; fl = np.c_[np.sign(np.sin(f)+1e-12)*.0002*(np.abs(np.sin(f)) > 1e-6), r*(np.pi/2-np.abs(f))]; k = slice(i*n, i*n+n)
        P0[k, :2] = (1-b)*ci+b*fl; P0[k, 2] = s[i]; PC[k, :2] = ci; PC[k, 2] = s[i]; mir[k] = i*n+((-np.arange(n)-(i % 2)) % n)
    T = []
    for i in range(m):
        for j in range(n):
            p, q = i*n+j, i*n+(j+1) % n; u, v = p+n, q+n
            if i % 2 == 0: T += [(p, q, u), (q, v, u)] if True else []
            else: T += [(p, v, u), (p, q, v)]
    T = np.array(T); c = len(P0); P0 = np.vstack([P0, [0, 0, L]]); PC = np.vstack([PC, [0, 0, L]]); ring = m*n+np.arange(n); T = np.vstack([T, [(ring[j], ring[(j+1) % n], c) for j in range(n)]])
    if vol(P0, T) < 0: T = T[:, ::-1].copy()
    E = {}
    for t, (i, j, k) in enumerate(T[:-n]):
        for p, q, o in ((i, j, k), (j, k, i), (k, i, j)): E.setdefault((min(p, q), max(p, q)), []).append((p, q, o))
    ed = np.array(list(E)); H = np.array([(v[0][0], v[0][1], v[0][2], v[1][2]) for v in E.values() if len(v) == 2])
    return dict(P0=P0, PC=PC, T=T, ed=ed, l0=np.linalg.norm(PC[ed[:, 0]]-PC[ed[:, 1]], axis=1), H=H, mir=np.r_[mir, c], S=np.r_[S, L], ring=np.r_[ring, c], n=n, m=m, r=r, L=L)
def lib():
    """builds the C force loop once per computer"""
    h = os.path.dirname(os.path.abspath(__file__)); so = os.path.join(tempfile.gettempdir(), 'tube_sq_%d.so' % int(os.path.getmtime(h+'/tube_sim.c')))
    if not os.path.exists(so): subprocess.run(['gcc', '-O3', '-march=native', '-ffast-math', '-fno-finite-math-only', '-shared', '-fPIC', '-o', so+str(os.getpid()), h+'/tube_sim.c', '-lm'], check=True); os.replace(so+str(os.getpid()), so)
    q = ct.CDLL(so); q.vol.restype = ct.c_double; q.run.restype = ct.c_long; return q
class Par(ct.Structure):
    _fields_ = [(k, ct.c_double) for k in 'ks Vt Kv rho mwall mcap minert dt alpha mu capH capR weld sf'.split()]+[('g', ct.c_double*3), ('geo', ct.c_double*8), ('load', ct.c_double*7)]+[(k, ct.c_long) for k in 'N ne nh nt n steps mode np every'.split()]+[('sl', ct.c_double*8)]
Q = lib(); p_ = lambda a: a.ctypes.data_as(ct.c_void_p)
def vol(P, T): return Q.vol(p_(np.ascontiguousarray(P)), p_(T), ct.c_long(len(T)))
def rest(P, H): o = np.zeros(len(H)); Q.rest(p_(np.ascontiguousarray(P)), p_(H), ct.c_long(len(H)), p_(o)); return o
class Tube:
    def __init__(s, fill, r=.019, L=.150, a_=.0052, D=1.5e-3, rho=1370., mu=.25, capR=.0165, capH=.024, lean=.5, mode=0, geo=None, prof=None, tilt=0., mem=1., stay=False):
        """fill = share of a full tube's paste; D = wall bending stiffness in N m; lean = starting lean in degrees; tilt = the cradle leans back this much, put in as tilted gravity"""
        M = mesh(r, L, a_); s.M = M; s.D = D; P = M['P0'].copy(); s.mode = mode; s.geo = np.array(geo if geo is not None else [0, 0, 0, .033, 0, 0, 0.], float); s.prof = np.array(prof if prof is not None else [[0, 1.], [1, 1]], float)
        s.th0 = rest(M['PC'], M['H'])*mem; sm = M['S'][M['H']].mean(1); s.weld = .009; s.kb = np.full(len(M['H']), 2/3**.5*D); w = sm < s.weld; s.kb[w] *= 4; s.th0[w] = 0
        s.ks = 1.5e4; s.Vfull = 110e-6*(r/.019)**2*(L/.150); s.Vend = max(fill, .02)*s.Vfull; s.Vt = s.Vend; s.rho = rho; s.mw = .008+.0; s.mc = .008; N = len(P); s.mi = max(.16/N, 1e-4); s.dt = 2.5e-5; s.mu = mu; s.capR, s.capH = capR, capH
        if fill < .95:                                                        # a used tube: squeezed flat from its flat end, and it stays creased that way
            lo, hi = 0., L*.97
            for _ in range(12): c = (lo+hi)/2; M = mesh(r, L, a_, c); lo, hi = (c, hi) if vol(M['P0'], M['T']) > s.Vend*1.03 else (lo, c)
            s.M = M; P = M['P0'].copy(); s.th0 = np.where(w, 0, rest(P, M['H'])); s.s0 = c
        a = np.radians(lean); t = np.radians(tilt)
        if mode == 2: P = P*[1, -1, -1]; s.R = np.eye(3); P[:, 2] += L+capH+.02; s.X = P[-1].copy(); s.g = np.array([0, 0, -G]); s.geo[0] = -1
        elif mode == 0: z0 = s.prof[0, 0]; P[:, 2] += z0; Rr = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]]); P = (P-[0, 0, z0])@Rr.T+[0, 0, z0]; s.R = Rr; s.X = P[-1].copy(); s.g = np.array([0, 0, -G])
        else:                                                                 # turn it over: x, y, z -> x, -y, -z keeps it right-handed
            P = P*[1, -1, -1]; P[:, 2] += L+capH; s.R = np.eye(3); s.X = P[-1].copy(); s.g = G*np.array([np.sin(a)*.2, np.sin(t), -np.cos(t)]); P[:, 1] += s.geo[7] if len(s.geo) > 7 else 0; s.X = P[-1].copy()
        s.P = np.ascontiguousarray(P); s.side = s.selfside(); s.V = np.zeros_like(P); s.vX = np.zeros(3); s.om = np.zeros(3); s.t = 0.; s.log = []; s.sf = (L-s.Vend/(np.pi*r*r*.93)) if stay else 0.
    def settle(s, soft=.5, T=1.5):
        """let the paste run to its real amount while everything moves slowly, then stand freely"""
        s.go(soft, 50.); return s.go(T)
    def go(s, T, alpha=6., load=None):
        M = s.M; n = int(T/s.dt); ev = max(1, n//60); rec = np.zeros((n//ev+2, 13)); q = Par(ks=s.ks, Vt=s.Vt, Kv=6e4, rho=s.rho, mwall=s.mw, mcap=s.mc, minert=s.mi, dt=s.dt, alpha=alpha, mu=s.mu, capH=s.capH, capR=s.capR, weld=s.weld, sf=s.sf, N=len(s.P), ne=len(M['ed']), nh=len(M['H']), nt=len(M['T']), n=M['n'], steps=n, mode=s.mode, np=len(s.prof), every=ev)
        q.sl[:] = list(getattr(s, 'sl', [0]*8)); q.g[:] = list(s.g); q.geo[:] = list(s.geo[:7])+[s.side]; q.load[:] = list(load if load is not None else [0, 0, 0, 0, -1, -1, 0]); s.R = np.ascontiguousarray(s.R, float)
        k = Q.run(ct.byref(q), *[p_(a) for a in (s.P, s.V, M['T'], M['ed'], M['l0'], M['H'], s.th0, s.kb, M['mir'], M['S'], s.prof, s.X, s.R, s.vX, s.om, rec)]); rec = rec[:k]; rec[:, 0] += s.t; s.t += T; s.log.append(rec); return rec
    def selfside(s):
        """which way the two walls' normals point in this triangle order (+1 or -1)"""
        n = s.M['n']; P = s.P; i = (s.M['m']//2)*n+n//4; r, j = i//n, i % n; nr = np.cross(P[r*n+(j+1) % n]-P[r*n+(j-1) % n], P[i+n]-P[i-n]); return float(np.sign(nr @ (P[i]-P[s.M['mir'][i]])))
    @property
    def mass(s): return s.Vend*s.rho+s.mw+s.mc
def slot_now():
    """the first design: flat end in the axle's slit, chamber, 5 mm throat, 18 mm deep funnel. Heights in m above the table"""
    k = np.linspace(0, np.pi/4, 8); return np.array([[.050, .001], [.0585, .001]]+[[.0586+.0001, .0075]]+[[.052+.0115*np.sin(q), .0115*np.cos(q)] for q in k if .052+.0115*np.sin(q) > .0588]+[[.0658, .0025], [.0682, .0025], [.0832, .018], [.0844, .0192]])
def slot_best(gap=.003, depth=.060): return np.array([[.020, gap/2], [.020+depth, gap/2]])
def slot_wedge(depth=.065, top=.017): return np.array([[.019, .0015], [.025, .0015], [.019+depth, top]])
R8 = np.radians(8)
def cradle(back=.0945, half=.022, front=-.0225, pocket=.066, a=60, apex=.0228, tilt=8): return dict(mode=1, tilt=tilt, geo=[np.radians(a), apex, back, half, front, pocket, np.radians(tilt), 0])
HOLD = dict(old=lambda: dict(prof=slot_now()), deep_slot=lambda: dict(prof=slot_wedge()), cup=lambda: cradle(back=.066, tilt=0), cradle=cradle, hung=lambda: dict(mode=2))
def lean(t):
    """how far from upright the line from the middle of the flat end to the cap is, and how far sideways the outer end sits (mm)"""
    a = t.P[t.M['S'] < .004].mean(0); d = t.X-a; w = np.array([0, 0, 1.]) if t.mode != 1 else -t.g/G; d = d if t.mode == 0 else -d; return float(np.degrees(np.arccos(np.clip(d @ w/np.linalg.norm(d), -1, 1))))
def cap(t): w = np.array([0, 0, 1.]) if t.mode != 1 else -t.g/G; return float(np.degrees(np.arccos(np.clip((t.R @ [0, 0, 1.]) @ w, -1, 1))))
def case(hold, fill, knock=(.3, .8), way='side', after=1., keep=None, **k):
    t = Tube(fill, **HOLD[hold](), **k); t.settle(); o = dict(hold=hold, fill=fill, way=way, grams=t.mass*1e3, **{('start_lean' if q == 'lean' else q): v for q, v in k.items()}, lean=lean(t), cap_lean=cap(t), cap_side=float(np.hypot(*(t.X[:2]))*1e3), top=float(max(t.P[:, 2].max(), t.X[2])*1e3), still=float(np.linalg.norm(t.vX)*1e3))
    if keep: np.savez(keep, P=t.P, X=t.X, R=t.R, T=t.M['T'], S=t.M['S'], n=t.M['n'], capH=t.capH, capR=t.capR, mode=t.mode)
    for f in knock:
        q = Tube(fill, **HOLD[hold](), **k); q.P, q.V, q.X, q.R, q.vX, q.om = t.P.copy(), t.V.copy(), t.X.copy(), t.R.copy(), t.vX.copy(), t.om.copy(); L = q.M['L']; band = (L*.55, L*.75) if t.mode == 0 else (L*.35, L*.6); J = f*t.mass/.1; r = q.go(after, 3., (*band, J if way == 'side' else 0, -J if way == 'forward' else 0, 0, .1, 0))   # a bump that gives the whole tube f m/s
        o[f'bump{f}_cap_moves'] = float(np.linalg.norm(q.X-t.X)*1e3); o[f'bump{f}_lean'] = lean(q); o[f'bump{f}_cap_lift'] = float((r[:, 6].max()-t.X[2])*1e3)
        if keep and f == knock[-1]: np.savez(keep.replace('.npz', '_bumped.npz'), P=q.P, X=q.X, R=q.R, T=q.M['T'], S=q.M['S'], n=q.M['n'], capH=q.capH, capR=q.capR, mode=q.mode)
    return o
if __name__ == '__main__':
    k = json.loads(sys.argv[1]); print(json.dumps({a: round(b, 5 if abs(b) < .1 else 2) if isinstance(b, float) else b for a, b in case(**k).items()}), flush=True)
