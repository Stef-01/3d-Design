"""Builds each 24-plant candidate as one placed mesh plus its plant sites, water source and masses."""
import os, sys, numpy as np, trimesh
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cad; from cad import *
ZIP = os.environ.get('ZIPDIR', os.path.dirname(os.path.abspath(__file__))+'/zip_parts')
def zl(n): return trimesh.load(f'{ZIP}/{n}.stl')
def mv(t, z=0, a=0):
    t = t.copy(); t.apply_transform(trimesh.transformations.rotation_matrix(radians(a), (0, 0, 1))); t.apply_translation((0, 0, z)); return t
ZP, ZTW = 120.5, 18.          # module pitch and twist per module, both read from the zip's joint geometry
def site(az, zc, r, tilt, L0, L1, rad):
    a, t = radians(az), radians(tilt); d = np.array([-sin(t)*cos(a), -sin(t)*sin(a), -cos(t)]); c = np.array([r*cos(a), r*sin(a), zc])
    return dict(az=az % 360, z=zc, rim=c, p0=c+d*L0, p1=c+d*L1, rad=rad)
def candidate(k):
    """returns dict(mesh, sites, top z, emit(n, rng, mode)->points)"""
    if k in 'AB':
        n = 8; mod = zl('3-way_planting_module_custom') if k == 'A' else to_tm(zip_open_floor(zl('3-way_planting_module_custom')))
        P_ = ZP if k == 'A' else ZP+.4
        ms = [mv(mod, i*P_, i*ZTW) for i in range(n)]; top = n*P_
        ms.append(mv(zl('dispenser_module_custom'), top, n*ZTW))
        S = [site(az+i*ZTW, i*P_+98, 86, 45, 12, 98 if k == 'A' else 58, 24 if k == 'A' else 22) for i in range(n) for az in (90, 210, 330)]
        H_ = np.load(os.path.dirname(os.path.abspath(__file__))+'/disp_holes.npy'); H_ = H_[H_[:, 2] < 10][:, :2]
        def emit(m, rng): h = H_[rng.integers(0, len(H_), m)]; return np.c_[h, np.full(m, top-.5)]
        return dict(mesh=trimesh.util.concatenate(ms), sites=S, top=top, emit=emit, rout=58., rin=53.5, zbot=0.)
    if k in 'CE':
        n = 6; T = to_tm(tier().simplify(.02)); ms = [mv(T, i*H) for i in range(n)]; top = n*H; rh = 81.
        S = [site(a, i*H+z, P['port_r'], P['port_tilt'], 12, 58, 22) for i in range(n) for z, azs in zip(P['port_z'], P['port_az']) for a in azs]; zt = top-12.5; hd = TRAY['off']
    if k == 'D':
        top = 1300.; saw = add(*[port_cut(a, z) for a, z in D_SITES]); pipe = tube(PIPE_OD/2, PIPE_ID/2, top, 0, n=180) - saw
        sd = pipe_saddle(); ms = [to_tm(pipe)] + [mv(to_tm(sd), z, a) for a, z in D_SITES]
        S = [site(a, z, PIPE_OD/2+25, P['port_tilt'], 12, 58, 22) for a, z in D_SITES]; rh = 66.; hd = TRAY['off']; zt = top-.5
    if k[0] == 'S':      # drain pipe with hook-in pockets: S = 3 per level, 100 mm levels (John Tran's layout)
        import pipe as pp; q = pp.geo(); top = S_TOP; pi_ = pp.pipe_piece(q, 0, top, S_SITES); pd = pp.pod(q).simplify(.03); sh = pp.zip_shower(q)
        ms = [to_tm(pi_), mv(to_tm(sh), top-pp.SEAT)]+[mv(to_tm(pd), z, a) for a, z in S_SITES]+([mv(to_tm(pp.gasket_fitted(q)), z, a) for a, z in S_SITES] if k == 'Sg' else []); H_ = pp.shower_holes()
        S = [site(a, z+q['up'], q['Ro']+q['out'], q['tilt'], 10, 50, 19) for a, z in S_SITES]
        def emit(m, rng): h = H_[rng.integers(0, len(H_), m)]; return np.c_[h, np.full(m, top-pp.SEAT-.5)]
        return dict(mesh=trimesh.util.concatenate(ms), sites=S, top=top, emit=emit, rout=q['Ro'], rin=q['Ri'], zbot=0.)
    def emit(m, rng):
        a = np.radians(rng.choice([45, 135, 225, 315], m)+rng.choice(hd, m)); return np.c_[rh*np.cos(a), rh*np.sin(a), np.full(m, zt)]
    return dict(mesh=trimesh.util.concatenate(ms), sites=S, top=top, emit=emit, rout=(RO if k != 'D' else PIPE_OD/2), rin=(RI if k != 'D' else PIPE_ID/2), zbot=0.)
S_TOP = 860.; S_SITES = [(a+60*(i % 2), 80+100*i) for i in range(8) for a in (0, 120, 240)]
D_SITES = [(a, 100+i*210+(0 if a in (45, 225) else 105)) for i in range(6) for a in (45, 225, 135, 315)]
def port_cut(a, z):
    """Slot made with a 57 mm hole saw used twice (centres 40 mm apart)."""
    c = M.hull(cyl(28.5, 60, 50, n=64).rotate((0, 90, 0)).translate((0, 0, 20)) + cyl(28.5, 60, 50, n=64).rotate((0, 90, 0)).translate((0, 0, -20)))
    return c.translate((0, 0, z-25)).rotate((0, 0, a))
