"""Linear-elastic finite elements (10-node tets) on the actual part files. PETG E=1.9 GPa, nu=.38, solid.
Reports 95th-99.5th percentile stresses (single peak nodes at sharp corners are not trusted) and the layer-pull (Z) stress."""
import sys, os, json, time, numpy as np, trimesh, pytetwild
from math import pi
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
