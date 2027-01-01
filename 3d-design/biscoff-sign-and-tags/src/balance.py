"""Hang and pull checks on the finished tag meshes. args: folder with paw_*.stl and bone_*.stl
Hang: a body on one ring settles with its centre of mass straight below the point where the ring touches.
Pull: plane-stress finite elements, 3.4 mm thick (the flat body only), ring pressing on the top quarter of the hole, tag held at the far end."""
import sys, glob, json, math, numpy as np, trimesh, gmsh, skfem as fem; from parts2d import *; from skfem.helpers import *
D = sys.argv[1]; out = {}; T = 3.4; E, nu = 2000., .38
def pull(body, hole, F, h=.35):
    gmsh.initialize(); gmsh.option.setNumber('General.Terminal', 0); g = body.difference(hole).simplify(.03); loops = []
    for r in [g.exterior, *g.interiors]:
        p = [gmsh.model.geo.addPoint(x, y, 0, h) for x, y in np.array(r.coords)[:-1]]; l = [gmsh.model.geo.addLine(a, b) for a, b in zip(p, p[1:]+p[:1])]; loops.append(gmsh.model.geo.addCurveLoop(l))
    gmsh.model.geo.addPlaneSurface(loops); gmsh.model.geo.synchronize(); gmsh.option.setNumber('Mesh.MeshSizeExtendFromBoundary', 0); gmsh.option.setNumber('Mesh.MeshSizeMax', .8)
    gmsh.model.mesh.generate(2); t, X, _ = gmsh.model.mesh.getNodes(); X = X.reshape(-1, 3)[:, :2]; ix = {a: i for i, a in enumerate(t)}
    tri = np.array([ix[a] for a in gmsh.model.mesh.getElementsByType(2)[1]]).reshape(-1, 3); gmsh.finalize(); u = np.unique(tri); re = -np.ones(len(X), int); re[u] = range(len(u)); m = fem.MeshTri(X[u].T, re[tri].T)
    V = fem.Basis(m, fem.ElementVector(fem.ElementTriP2())); lam, mu = E*nu/(1-nu**2), E/2/(1+nu)
    sig = lambda w: 2*mu*sym_grad(w) + lam*eye(trace(sym_grad(w)), 2)
    K = fem.BilinearForm(lambda u, v, w: ddot(sig(u), sym_grad(v)))
    A = K.assemble(V); c = hole.centroid; r = HOLE/2
    fac = m.facets_satisfying(lambda x: (np.hypot(x[0]-c.x, x[1]-c.y) < r+.06) & (x[1] > c.y), boundaries_only=True); fb = fem.FacetBasis(m, V.elem, facets=fac)
    wt = lambda x: np.maximum(0, (x[1]-c.y)/np.hypot(x[0]-c.x, x[1]-c.y)-.7)          # contact patch about 45 deg each side of the top
    tot = fem.Functional(lambda w: wt(w.x)*(w.x[1]-c.y)/np.hypot(w.x[0]-c.x, w.x[1]-c.y)).assemble(fb); q = F/T/tot
    b = fem.LinearForm(lambda v, w: q*wt(w.x)*((w.x[0]-c.x)*v[0]+(w.x[1]-c.y)*v[1])/np.hypot(w.x[0]-c.x, w.x[1]-c.y)).assemble(fb)
    lowest = m.p[1].min(); fix = V.get_dofs(lambda x: x[1] < lowest+4).all(); s = fem.solve(*fem.condense(A, b, D=fix)); U = V.interpolate(s); S = 2*mu*sym_grad(U) + lam*eye(trace(sym_grad(U)), 2)
    vm = np.sqrt(S[0, 0]**2 + S[1, 1]**2 - S[0, 0]*S[1, 1] + 3*S[0, 1]**2); X = V.global_coordinates().value; near = X[1] > c.y-8; i = vm.argmax(); return float(vm.max()), [round(float(X[k].flat[i]), 1) for k in (0, 1)], m.nelements
for n, (b, h) in {'paw': paw_tag()[:2], 'bone': bone_tag()}.items():
    ms = [trimesh.load(f) for f in glob.glob(f'{D}/hang_{n}_?.stl')]; vol = sum(m.volume for m in ms); com = sum(m.volume*m.center_mass for m in ms)/vol; top = h.bounds[3]; g = vol*1.25e-3
    d = top-com[1]; r = dict(grams=round(g, 1), centre_of_mass=com.round(3).tolist(), below_ring_mm=round(d, 1), sideways_tilt_deg=round(math.degrees(math.atan2(com[0], d)), 2), front_back_tilt_deg=round(math.degrees(math.atan2(com[2]-T/2, d)), 2))
    s, at, ne = pull(b, h, 100); r.update(pull_100N_peak_MPa=round(s, 1), at=at, margin_vs_35MPa=round(35/s, 2), force_at_35MPa_N=round(3500/s), elements=ne, wall_beside_hole_mm=round(b.exterior.distance(h), 2)); out[n] = r
b, h = bone_tag(); a = b.area; lobe = Point(9.9, h.centroid.y+1.6); t = b.difference(lobe.buffer(HOLE/2)); out['hole in one knob, as in the Milo picture'] = dict(sideways_tilt_deg=round(math.degrees(math.atan2(lobe.x-t.centroid.x, lobe.y+HOLE/2-t.centroid.y)), 1))
print(json.dumps(out, indent=1)); json.dump(out, open(f'{D}/balance.json', 'w'), indent=1)
