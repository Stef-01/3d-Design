"""Bends a part the way it is really held and pushed: small cubes, straight-line (elastic) sums, solid walls round a weaker core.
hold  'zmin' 'zmax' 'xmin' ... (that face, 1.5 mm deep) or 'x,y,z,r' (everything within r mm of a point), in mm
push  'x,y,z>fx,fy,fz' newtons on the surface nearest that point
Checked against bar formulas in selftest.py. Sharp inside corners read high, and they are weak in real life too: round them. It leaves out creep, repeated bending, heat and bad layer bonding."""
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sla
from scipy import ndimage as nd
from PIL import Image, ImageDraw
N8 = np.array([[0,0,0],[1,0,0],[1,1,0],[0,1,0],[0,0,1],[1,0,1],[1,1,1],[0,1,1]]); G = N8 * 2. - 1
def voxels(meshes, p):
    lo = np.min([m.bounds[0] for m in meshes], 0); hi = np.max([m.bounds[1] for m in meshes], 0); n = np.ceil((hi - lo) / p - 1e-6).astype(int).clip(1); K = 4 if p > .5 else 2; V = np.zeros(n[::-1], bool)          # z, y, x
    for m in meshes:
        for k, s in enumerate(m.section_multiplane((0, 0, 0), (0, 0, 1), lo[2] + (np.arange(n[2]) + .5) * p)):
            if s is None: continue
            im = Image.new('L', (n[0] * K, n[1] * K)); d = ImageDraw.Draw(im)
            for q in sorted(s.polygons_full, key=lambda q: -q.area):
                f = lambda r: [tuple(v) for v in (np.array(r.coords) - lo[:2]) / p * K - .5]
                d.polygon(f(q.exterior), fill=1); [d.polygon(f(r), fill=0) for r in q.interiors]
            V[k] |= np.array(im).reshape(n[1], K, n[0], K).mean((1, 3)) >= .5
    return V, lo
def B(xi, p):                                       # strain from the 8 corners, and from 3 extra bending shapes that stop thin parts looking too stiff
    d = np.array([[G[a, i] * np.prod([1 + G[a, j] * xi[j] for j in range(3) if j != i]) / 8 for i in range(3)] for a in range(8)]) * 2 / p; e = np.diag(-2 * np.array(xi)) * 2 / p
    def b(g):
        r = np.zeros((6, 3 * len(g)))
        for a, (x, y, z) in enumerate(g): r[:, 3*a:3*a+3] = [[x,0,0],[0,y,0],[0,0,z],[y,x,0],[0,z,y],[z,0,x]]
        return r
    return b(d), b(e)
def solve(meshes, holds, pushes, E=3000., wall=.87, infill=.15, limit=(14, 39), budget=22000):
    """-> dict(sf, layer MPa, flat MPa, at (x,y,z), moves mm, pitch) or dict(error=...)"""
    vol = sum(abs(m.volume) for m in meshes); p = float(np.clip((vol / budget) ** (1/3), .35, 4)); V, lo = voxels(meshes, p); L, _ = nd.label(V)
    if abs(V.sum() * p**3 / vol - 1) > .2: return dict(error=f'walls are too thin for a part this big (cubes of {p:.1f} mm lose them): give only the piece round the joint')
    C = np.argwhere(V)[:, ::-1]; X = lo + (C + .5) * p; hold = np.zeros(len(C), bool)
    for h in holds:
        if h[1:] in ('min', 'max'): a = 'xyz'.index(h[0]); c = X[:, a]; hold |= c < c.min() + 1.5 if h.endswith('min') else c > c.max() - 1.5
        else: x, y, z, r = map(float, h.split(',')); hold |= np.linalg.norm(X - (x, y, z), axis=1) <= r
    if not hold.any(): return dict(error='nothing of the part is where --hold points')
    lab = L[tuple(C[:, ::-1].T)]; keep = np.isin(lab, np.unique(lab[hold])); nid = -np.ones(np.array(V.shape)[::-1] + 1, int); C, X, hold = C[keep], X[keep], hold[keep]
    nodes = C[:, None] + N8; nid[tuple(nodes.reshape(-1, 3).T)] = 1; ii = np.argwhere(nid > 0); nid[tuple(ii.T)] = np.arange(len(ii)); T = nid[tuple(nodes.transpose(2, 0, 1))]; XN = lo + ii * p; F = np.zeros(3 * len(ii))
    for q in pushes:
        at, f = q.split('>'); at = np.array(at.split(','), float); d = np.linalg.norm(XN - at, axis=1)
        if d.min() > max(3, 3 * p): return dict(error=f'the pushed point is {d.min():.0f} mm away from anything that is held: the part is in pieces there, or the point is wrong')
        k = np.flatnonzero(d <= max(d.min() + 1.5 * p, 1.5)); F.reshape(-1, 3)[k] += np.array(f.split(','), float) / len(k)
    skin = V & (nd.distance_transform_edt(np.pad(V, 1))[1:-1, 1:-1, 1:-1] <= max(1, round(wall / p + .49))); sk = skin[tuple(C[:, ::-1].T)]; f = min(1, wall / p) if p > wall else 1.; w = np.where(sk, f + (1 - f) * infill, infill)
    nu = .35; D = E / ((1 + nu) * (1 - 2*nu)) * (np.diag([1 - 2*nu] * 3 + [(1 - 2*nu) / 2] * 3) + np.pad(np.full((3, 3), nu), (0, 3))); g = 1 / 3**.5; Kuu, Kua, Kaa = np.zeros((24, 24)), np.zeros((24, 9)), np.zeros((9, 9))
    for s in G: b, e = B(s * g, p); J = (p / 2) ** 3; Kuu += b.T @ D @ b * J; Kua += b.T @ D @ e * J; Kaa += e.T @ D @ e * J
    R = -np.linalg.solve(Kaa, Kua.T); Ke = Kuu + Kua @ R; dof = (3 * T[:, :, None] + np.arange(3)).reshape(len(T), 24)
    K = sp.coo_matrix(((w[:, None, None] * Ke).ravel(), (np.repeat(dof, 24, 1).ravel(), np.tile(dof, (1, 24)).ravel())), shape=(len(F),) * 2).tocsr()
    fix = np.zeros(len(ii), bool); fix[T[hold].ravel()] = True; free = np.flatnonzero(~np.repeat(fix, 3)); A = K[free][:, free]; M = sp.diags(1 / A.diagonal()); u = np.zeros(len(F)); u[free], bad = sla.cg(A, F[free], rtol=1e-5, maxiter=20000, M=M)
    if bad: return dict(error='the sums did not settle')
    ue = u[dof]; S6 = np.zeros((len(ii), 6)); cnt = np.zeros(len(ii)); se = np.flatnonzero(sk)
    for a in range(8): b, e = B(G[a], p); np.add.at(S6, T[se, a], ue[se] @ (D @ (b + e @ R)).T); np.add.at(cnt, T[se, a], 1)
    ok = cnt > 0; S6[ok] /= cnt[ok, None]; near = np.isin(np.arange(len(ii)), T[hold].ravel()); d = sp.csr_matrix((np.ones(T.size), (np.repeat(np.arange(len(T)), 8), T.ravel())), shape=(len(T), len(ii))); near = (d.T @ (d @ (d.T @ (d @ near.astype(float))))) > 0
    pn = np.zeros(len(ii), bool)
    for q in pushes: at = np.array(q.split('>')[0].split(','), float); r = np.linalg.norm(XN - at, axis=1); pn |= r <= max(r.min() + 3 * p, 3)
    use = ok & ~pn & ~near                          # the cubes right at the grip and at the push read falsely high
    if not use.any(): use = ok
    s = S6[use]; m3 = np.empty((len(s), 3, 3)); m3[:, 0, 0], m3[:, 1, 1], m3[:, 2, 2] = s[:, :3].T; m3[:, 0, 1] = m3[:, 1, 0] = s[:, 3]; m3[:, 1, 2] = m3[:, 2, 1] = s[:, 4]; m3[:, 0, 2] = m3[:, 2, 0] = s[:, 5]
    up, top = s[:, 2].clip(0), np.linalg.eigvalsh(m3)[:, 2].clip(1e-9); r = np.minimum(limit[0] / up.clip(1e-9), limit[1] / top); k = int(np.argmin(r))
    return dict(sf=float(r[k]), layer=float(up[k]), flat=float(top[k]), at=tuple(float(v) for v in XN[use][k]), moves=float(np.linalg.norm(u.reshape(-1, 3), axis=1).max()), pitch=p, cubes=len(T))
