"""Exports each candidate as placed meshes grouped by material, for render.py. Usage: assets.py OUTDIR A B C D E cut"""
import sys, os, json; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); from assemblies import *
OUTD = sys.argv[1]; T = trimesh.util.concatenate
def tr(m, z=0, a=0): return mv(to_tm(m), z, a)
def cups_at(S, dz):
    c = to_tm(cup().translate((0, 0, -58))); o = []
    for s in S:
        q = c.copy(); q.apply_transform(trimesh.transformations.rotation_matrix(radians(P['port_tilt']), (0, 1, 0))); r = np.hypot(*s['rim'][:2]); q.apply_translation((r, 0, s['rim'][2]+dz)); o.append(mv(q, 0, s['az']))
    return o
def tub(r=171., h=330., cx=0, cy=0):
    return tr(rev([(0, -h), (r-34, -h), (r-24, -h+10), (r-3, -26), (r+5, -26), (r+7, -23), (r+7, -3), (r+4, 0), (r-4, 0), (r-6, -3), (r-28, -h+14), (r-36, -h+5), (0, -h+5)]).translate((cx, cy, 0)))
def base():
    L = [tr(hub())]+[tr(arm(), 0, a) for a in (0, 90, 180, 270)]; D = [tr(cover(i == 0), 18, i*90) for i in range(4)]+[tr(rim_clamp().rotate((180, 0, 0)).translate((171-8, 0, -.5)), 0, a) for a in (0, 90, 180, 270)]
    return L, D
def rods(z1): return [tr(cyl(3, z1+40, -30, n=20).translate((P['rod_r'], 0, 0)), 0, a) for a in (0, 90, 180, 270)]+[tr(cyl(5.8, 6, z1+.5, n=6).translate((P['rod_r'], 0, 0)), 0, a) for a in (0, 90, 180, 270)]
def scene(k):
    G = {}; C = candidate(k); S = C['sites']; z0 = P['hub_h']
    if k == 'A':
        z0 = 20.; b = C['mesh']; b = mv(b, z0); pot = zl('standard_pot_customized'); ps = []
        for s in S:
            q = pot.copy(); q.apply_translation((0, 0, -22)); q.apply_transform(trimesh.transformations.rotation_matrix(radians(45), (0, 1, 0))); r = np.hypot(*s['rim'][:2]); q.apply_translation((r, 0, s['rim'][2]+z0)); ps.append(mv(q, 0, s['az']))
        G['body'] = [b, mv(zl('lid_no_holes_custom'), z0+C['top']+40.5, 0), zl('hydro_tower_-_bucket_adapter'), zl('hydro_tower_-_water_cap_for_bucket').apply_translation((0, 0, 16))]; G['accent'] = ps; G['tub'] = [tub(150, 370, 63.5, 63.5).apply_translation((0, 0, 8))]
    else:
        L, D = base(); G['tub'] = [tub()]; G['body'] = L; G['accent'] = D
        if k == 'B':
            z0 = P['hub_h']+10+33.; G['body'] += [mv(C['mesh'], z0), tr(zip_foot(zl('module_spacer_120mm')), P['hub_h']), mv(zl('lid_no_holes_custom'), z0+C['top']+40.5)]
            c = to_tm(cup(58, 26., 6.).translate((0, 0, -58)))
            for s in S:
                q = c.copy(); q.apply_transform(trimesh.transformations.rotation_matrix(radians(45), (0, 1, 0))); q.apply_translation((np.hypot(*s['rim'][:2]), 0, s['rim'][2]+z0)); G['accent'].append(mv(q, 0, s['az']))
            G['metal'] = [tr(cyl(3, 70, 20, n=20).translate((P['rod_r'], 0, 0)), 0, a) for a in (0, 90, 180, 270)]
        elif k in 'CE':
            G['body'] += [mv(to_tm(tier()), z0+i*H) for i in range(6)]+[tr(cap(), z0+6*H)]; G['accent'] += cups_at(S, z0)+[tr(cap(True), z0+6*H+.05)]; G['metal'] = rods(z0+6*H+CAP_T)
        elif k == 'D':
            z0 += 17+8; top = C['top']; sd = to_tm(pipe_saddle()); G['pvc'] = [C['mesh'].split(only_watertight=False)[0] if False else mv(to_tm(tube(PIPE_OD/2, PIPE_ID/2, top, 0, n=180)-add(*[port_cut(a, z) for a, z in D_SITES])), z0)]
            G['body'] += [mv(sd, z+z0, a) for a, z in D_SITES]+[tr(pipe_foot(), P['hub_h']), tr(pipe_cap().rotate((180, 0, 0)), z0+top+2.4)]; G['accent'] += cups_at(S, z0)
            G['metal'] = [tr(cyl(3, 90, -20, n=20).translate((P['rod_r'], 0, 0)), 0, a) for a in (0, 90, 180, 270)]
    pl = [dict(p=[float(x) for x in s['rim']+[0, 0, z0]], az=float(s['az'])) for s in S]
    for g, L in G.items(): T(L).export(f'{OUTD}/{k}_{g}.stl')
    json.dump(pl, open(f'{OUTD}/{k}_plants.json', 'w')); print(k, {g: len(L) for g, L in G.items()}, flush=True)
def cut():
    """Two tiers, hub, basket, tray and cap of candidate C with one quarter removed."""
    q = M.batch_boolean([box(0, 400, -400, 400, -100, 2000)], mf.OpType.Add).rotate((0, 0, -45+0)); wedge = box(0, 400, 0, 400, -100, 2000).rotate((0, 0, -90)); n = 2; z0 = P['hub_h']; keep = lambda m: m-wedge
    body = [hub()]+[tier().translate((0, 0, z0+i*H)) for i in range(n)]+[cap().translate((0, 0, z0+n*H))]+[arm().rotate((0, 0, a)) for a in (90, 180)]
    dark = [tray().translate((0, 0, z0+n*H-12)), basket().translate((0, 0, 19.5-50))]; S = [(a, z0+i*H+z) for i in range(n) for z, azs in zip(P['port_z'], P['port_az']) for a in azs]
    cu = [port_frame(cup().translate((0, 0, -58)), a, z) for a, z in S if a != 315]
    ris = tube(P['riser_od']/2, P['riser_od']/2-1.6, n*H+z0+95, -90) 
    for nme, L in (('body', [keep(m) for m in body]), ('accent', [keep(m) for m in dark]+cu), ('pvc', [ris])): T([to_tm(m) for m in L]).export(f'{OUTD}/cut_{nme}.stl')
    json.dump([dict(p=[P['port_r']*cos(radians(a)), P['port_r']*sin(radians(a)), z], az=a) for a, z in S if a != 315], open(f'{OUTD}/cut_plants.json', 'w')); print('cut')
for k in sys.argv[2:]: cut() if k == 'cut' else scene(k)
