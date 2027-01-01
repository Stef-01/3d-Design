"""balance with the sliced weights: every thing nearly empty, pump pressed 25 N, 10 degrees off straight"""
import json, sys, os; import dune as d, render_lib as rl; from flow import *; import trimesh
G = dict(teeth=float(sys.argv[1]), shave=float(sys.argv[2])); F = dict(soap=(.36, .06), mouth=(.36, .06), can=(.26, .06), paste=(.17, .035), razor=(.035, .035), blade=(.045, .045), comb=(.015, .015), floss=(.03, .03), clip0=(.06, .06), clip1=(.03, .03), brush0=(.015, .015), brush1=(.015, .015)); g = 9.81; bad = 0
for u in ('teeth', 'shave'):
    B = trimesh.load(f'out/{u}_body.stl'); H = Manifold(m3.Mesh(np.asarray(B.vertices, np.float32), np.asarray(B.faces, np.uint32))); T = rl.things_in(u, H); C_ = json.load(open(f'out/{u}_cells.json')); foot = d.outline(u).buffer(-10); com = lambda L: np.mean([(tm(m) if not isinstance(m, trimesh.Trimesh) else m).bounds.mean(0) for m, _ in L], 0)
    sand = [(Polygon(p).area*h/1e6*1.5*.92, np.r_[np.array(Polygon(p).centroid.coords[0]), h/2]) for p, h in C_]; ms = sum(q[0] for q in sand); sm_ = trimesh.load(f'out/{u}_sole.stl'); base = [(G[u]/1000, B.center_mass), (sm_.volume*1.27e-6, sm_.center_mass)]
    k = 'soap' if u == 'shave' else 'mouth'; px, py = d.X_[k], 1.
    for fl, S in (('sand in', sand), ('no sand', [])):
        for s_ in (1, 0):
            it = base+S+[(F[n][s_], com(L)) for n, L in T.items()]; M = sum(q[0] for q in it); c = sum(q[0]*q[1] for q in it)/M; b = foot.bounds; sec = foot.intersection(LineString([(px, -99), (px, 99)])).bounds; zp = d.ZM+162+d.SOLE; r = []
            for lab, edge, sg in (('back', sec[3], 1), ('front', sec[1], -1)):
                arm = lambda yy: (edge-yy)*sg; py_ = py-12 if sg < 0 else py; r.append((M*g*arm(c[1])+24.6*arm(py_))/(4.34*zp))
            side = min(c[0]-b[0], b[2]-c[0]); e = [M*g*(b[3]-c[1])/190, M*g*(c[1]-b[1])/190, M*g*side/190]; ok = min(r) >= 1.5 or fl == 'no sand'; bad += not ok
            print(('PASS' if ok else 'FAIL') if fl == 'sand in' else '     ', f'{u}, {fl} ({ms*1000 if S else 0:.0f} g), things {"full" if not s_ else "nearly empty"}: {M:.2f} kg; pressing the pump tips it at {r[0]:.1f}x back, {r[1]:.1f}x forward; a push 190 mm up tips it at {e[0]:.1f} N back, {e[1]:.1f} N forward, {e[2]:.1f} N sideways')
            if u == 'shave' and s_: # lifting the razor and pulling it forward against its rest
                print(f'       pulling the razor forward without lifting it, at z {d.REST+5:.0f}: tips forward at {M*g*(c[1]-b[1])/(d.REST+7):.1f} N')
print('ALL PASS' if not bad else f'{bad} FAIL')
