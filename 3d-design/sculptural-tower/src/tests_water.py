"""Water spread and leaks for the sculptural tower: python tests_water.py LEVELS TILT(deg) OUT.json   (same parcel model as Stefan's pipe tower, new geometry)"""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from parts import *; import water_model as wm, numpy as np, trimesh
def mv(t, z, a): t = t.copy(); t.apply_transform(trimesh.transformations.rotation_matrix(radians(a), (0, 0, 1))); t.apply_translation((0, 0, z)); return t
def cand(n):
    c = '/home/user/w/wm.npz'
    if os.path.exists(c): d = np.load(c); t = trimesh.Trimesh(d['a'], d['b'], process=False); k = trimesh.Trimesh(d['c'], d['e'], process=False)
    else: t = tm(tier().simplify(.25)); k = tm(crown().simplify(.25)); np.savez(c, a=t.vertices, b=t.faces, c=k.vertices, e=k.faces)
    ms = [mv(t, i*H, 60*i) for i in range(n)]+[mv(k, n*H, 60*n)]; S = []; s = sin(radians(45)); lv = []
    for i in range(n):
        for q in (0, 120, 240):
            a = radians(q+60*i); d = np.array([-s*cos(a), -s*sin(a), -s]); c0 = np.array([P['pc']*cos(a), P['pc']*sin(a), P['pz']+i*H]); S.append(dict(az=(q+60*i) % 360, z=c0[2], rim=c0, p0=c0+d*14, p1=c0+d*74, rad=27.)); lv.append(i)
    XY = hole_xy()
    def emit(m, rng): h = XY[rng.integers(0, len(XY), m)]; return np.c_[h, np.full(m, n*H+D['bot']-.5)]
    return dict(mesh=trimesh.util.concatenate(ms), sites=S, top=n*H, emit=emit, rout=93., rin=85., zbot=0.), lv
if __name__ == '__main__':
    n, tilt = int(sys.argv[1]), float(sys.argv[2]); C, lv = cand(n); print(len(C['mesh'].faces)); R = []
    for cl in (False, True):
        for gr in (False, True):
            r, hits, live, out = wm.run('sculpt', 'top', tilt, cl, gr, n=int(os.environ.get('N', 700)), C=C, diag=True); r['per_level'] = [round(float(np.mean([h for h, l in zip(hits, lv) if l == i])/hits.mean()), 2) for i in range(n)]; r['levels'] = n; R.append(r); print(json.dumps(r), flush=True)
    json.dump(R, open(sys.argv[3], 'w'), indent=1)
