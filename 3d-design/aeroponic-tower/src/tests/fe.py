"""Linear-elastic finite elements (10-node tets) on the actual part files. PETG E=1.9 GPa, nu=.38, solid.
Reports 95th-99.5th percentile stresses (single peak nodes at sharp corners are not trusted) and the layer-pull (Z) stress."""
import sys, os, json, time, numpy as np, trimesh, pytetwild
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import cad; from cad import *
from skfem import *; from skfem.helpers import *; from skfem.models.elasticity import linear_elasticity, lame_parameters, linear_stress
E_, NU = 1900., .38
def solve_fe(t, fixed, loads, edge, layer=(0, 0, 1)):
    v, e = pytetwild.tetrahedralize(np.asarray(t.vertices, float), np.asarray(t.faces, np.int32), edge_length_fac=edge/np.linalg.norm(t.extents), optimize=True, quiet=True) if True else None
    m = MeshTet(v.T.astype(float), e.T.astype(np.int64)); 
    mm = m.p[:, m.t]; vol = np.einsum('ij,ij->j', np.cross(mm[:, 1]-mm[:, 0], mm[:, 2]-mm[:, 0], axis=0), mm[:, 3]-mm[:, 0])/6
    if (vol < 0).any(): tt = m.t.copy(); tt[:2, vol < 0] = tt[:2, vol < 0][::-1]; m = MeshTet(m.p, tt)
    B = Basis(m, ElementVector(ElementTetP2()), intorder=2); lam, mu = lame_parameters(E_, NU); K = linear_elasticity(lam, mu).assemble(B)
    f = np.zeros(B.N); bf = m.boundary_facets(); mid = m.p[:, m.facets[:, bf]].mean(1)
    for sel, F in loads:
        fs = bf[sel(mid)]; assert len(fs), 'no load facets'; fb = FacetBasis(m, ElementVector(ElementTetP2()), facets=fs)
        area = Functional(lambda w: 1+0*w.x[0]).assemble(fb)
        if callable(F): L = LinearForm(lambda q, w: dot(np.array(F(w.x)), q))
        else: L = LinearForm(lambda q, w: (F[0]*q[0]+F[1]*q[1]+F[2]*q[2])/area)
        f += L.assemble(fb)
    ff = bf[fixed(mid)]; assert len(ff), 'no fixed facets'; D = B.get_dofs(ff).flatten()
    try:
        import pypardiso; I_ = np.setdiff1d(np.arange(B.N), D); u = np.zeros(B.N); u[I_] = pypardiso.spsolve(K[I_][:, I_].tocsr(), f[I_])
    except ImportError: u = solve(*condense(K, f, D=D))
    U = B.interpolate(u); g = np.array(grad(U)); eps = .5*(g+g.transpose(1, 0, 2, 3)); tr_ = np.trace(eps); s = 2*mu*eps+lam*tr_*np.eye(3)[:, :, None, None]
    dev = s-np.trace(s)/3*np.eye(3)[:, :, None, None]; vm = np.sqrt(1.5*np.sum(dev**2, (0, 1))); n = np.array(layer); sz = np.einsum('i,ij...,j->...', n, s, n)
    # exclude the clamped rim itself (artificial stiffness)
    xq = B.global_coordinates().value; w = np.broadcast_to(B.dx, vm.shape)
    keep = ~fixed(xq.reshape(3, -1), 3.).reshape(vm.shape)
    def pct(a, p): a_, w_ = a[keep], w[keep]; o = np.argsort(a_); c = np.cumsum(w_[o])/w_.sum(); return float(a_[o][np.searchsorted(c, p)])
    un = u[B.nodal_dofs]; return dict(tets=int(m.nelements), defl_mm=round(float(np.linalg.norm(un, axis=0).max()), 2), vm_999=round(pct(vm, .999), 1), vm_99=round(pct(vm, .99), 1), layerpull_999=round(pct(sz, .999), 1), layerpull_99=round(pct(sz, .99), 1)), m, vm
def moment_load(cx, cy, r, W, M):   # traction on a ring giving weight W and overturning moment M about y
    a = 2*pi*r
    return lambda x: (0*x[0], 0*x[0], (-W/a - M*1000*(x[0]-cx)/(pi*r**3)*1.)/TW[0])
TW = [1.]
Z = os.environ.get('ZIPDIR', os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/zip_parts')
def case(name, edge):
    if name in ('lid_leafy', 'lid_heavy'):   # zip tower standing on its bucket lid
        t = trimesh.load(f'{Z}/hydro_tower_-_bucket_adapter.stl'); W, Mo = (84, 14.3) if 'leafy' in name else (213, 29.8)
        cx = cy = 0; R = 159.25; c = t.bounds.mean(0)
        ctr = (0., 0.); w = 4.2; TW[0] = w
        return solve_fe(t, lambda x, tol=0: (np.hypot(x[0]-c[0], x[1]-c[1]) > 143-tol) & (x[2] < 2+tol), [(lambda x: (x[2] > 19.9) & (np.hypot(x[0]-ctr[0], x[1]-ctr[1]) < 58), moment_load(*ctr, 55.5, W, Mo))], edge)
    if name in ('hubarm_leafy', 'hubarm_heavy'):
        # one arm as built, held where the hub clamps it, pushed up by the tub rim. Worst arm: quarter of the weight + the whole moment over two arms' reach
        t = to_tm(arm()); W, Mo = (102, 22.7) if 'leafy' in name else (231, 42.6); rr = P['rim_r'][1]-20
        F = W/4+Mo*1000/(2*rr)
        return solve_fe(t, lambda x, tol=0: (x[0] < 118+tol) & (x[2] > 17.9-tol), [(lambda x: (abs(x[0]-rr) < 8) & (x[2] < .2) & (x[2] > -.2), (0, 0, F))], edge, layer=(0, 1, 0))+(F,)
    if name in ('zip_pot', 'zip_pot_jiffy', 'our_cup'):
        # same service load for each: 20 N sideways at the bottom end (a root-bound plant being worked loose, or a top-heavy plant levering)
        if name == 'our_cup': t = to_tm(cup()); zt = 57; zb = 6
        else:
            t = trimesh.load(f'{Z}/standard_pot_customized.stl' if name == 'zip_pot' else f'{Z}/jiffy-7_41_pot_custom.stl'); zt = t.bounds[1][2]-12 if name != 'zip_pot' else 24; zb = t.bounds[0][2]+14
        return solve_fe(t, lambda x, tol=0: x[2] > zt-tol, [(lambda x: x[2] < zb, (20., 0, 0))], edge)
    if name == 'cover_hand':   # a hand pressing 20 N on the middle of the outer edge, cover lying on its two arms
        t = to_tm(cover()); k = P['arm_w']/2+9.5
        return solve_fe(t, lambda x, tol=0: ((x[0] < k+tol) | (x[1] < k+tol)) & (x[2] < .1+tol), [(lambda x: (np.hypot(x[0], x[1]) > 170) & (abs(np.arctan2(x[1], x[0])-pi/4) < .2) & (x[2] > 2.5), (0, 0, -20.))], edge)
    if name in ('pocket', 'pocket_push'):   # hook-in pocket: 0.8 kg wet plant levering 3x (as our_port), or an elbow pushing 60 N down on the rim
        import pipe as pp; q = pp.geo(); t = to_tm(pp.pod(q)); r_ = lambda x: np.hypot(x[0], x[1]); F = 24. if name == 'pocket' else 60.; xo = q['Ro']+q['out']+17.5-8
        hook = lambda x, tol: (r_(x) > q['Ri']-.3-tol) & (r_(x) < q['Ri']+tol) & (x[2] > 31.-tol) & (x[2] < 35.1+tol) & (np.hypot(x[1], x[2]) > 34.2-tol)
        toe = lambda x, tol: (np.abs(r_(x)-q['Ro']-q['gasket']+q['squash']) < .1+tol) & (x[2] < -34+tol)
        sit = lambda x, tol: (x[2] < -33.+tol) & (r_(x) > q['Ri']) & (r_(x) < q['Ro']+tol) & (np.hypot(x[1], x[2]) > 34.2-tol)
        return solve_fe(t, lambda x, tol=0: hook(x, tol) | toe(x, tol) | sit(x, tol), [(lambda x: (x[0] > xo) & (x[2] > 9), (0, 0, -F))], edge)
    if name in ('pipe_leafy', 'pipe_heavy', 'pipe64'):   # bottom three levels of the drilled drain pipe; PVC is stiffer than PETG but stress does not depend on that
        import pipe as pp; q = pp.geo(wall=3.3, **({'hole': 64.} if name == 'pipe64' else {})); H = [(a+60*(i % 2), 80+100*i) for i in range(3) for a in (0, 120, 240)]; t = to_tm(pp.pipe_piece(q, 0, 340, H)); W, Mo = (110, 25.) if 'heavy' not in name else (240, 48.); TW[0] = q['wall']
        return solve_fe(t, lambda x, tol=0: x[2] < .01+tol, [(lambda x: x[2] > 339.9, moment_load(0, 0, q['Ro']-q['wall']/2, W, Mo))], edge)
    if name == 'our_port':
        # plant of 0.8 kg whose weight acts 100 mm outside the rim: the cup levers on the rim
        t = to_tm(tier()); a = radians(45); zc = P['port_z'][0]
        def near(x): return np.abs((x[0]*cos(a)+x[1]*sin(a)-P['port_r'])*sin(radians(40))+(x[2]-zc)*cos(radians(40))) < 1.2
        return solve_fe(t, lambda x, tol=0: x[2] < 0.01+tol*0, [(lambda x: near(x) & (x[0]*cos(a)+x[1]*sin(a) > 96), (0, 0, -8*3.))], edge)
if __name__ == '__main__':
    for a in sys.argv[1:]:
        n, e = a.split(':'); t0 = time.time(); r = case(n, float(e)); print(json.dumps(dict(case=n, edge_mm=float(e), **r[0], **({'force_N': round(r[3])} if len(r) > 3 else {}), s=round(time.time()-t0))), flush=True)
