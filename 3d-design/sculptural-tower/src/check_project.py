"""Reads the project file back the way Bambu Studio's importer does (bbs_3mf.cpp, PartPlate.cpp) and checks it: every object on its own plate, inside the bed with its brim, sitting on the bed,
meshes closed, and the same as the single-plate files that check_design.py passed. check_project.py PROJECT.3mf SINGLES_DIR"""
import sys, zipfile, json, re, hashlib, numpy as np, xml.etree.ElementTree as ET, trimesh
C = '{http://schemas.microsoft.com/3dmanufacturing/core/2015/02}'; PR = '{http://schemas.microsoft.com/3dmanufacturing/production/2015/06}'
def read(f):
    z = zipfile.ZipFile(f); assert z.testzip() is None; root = ET.fromstring(z.read('3D/3dmodel.model')); cfg = ET.fromstring(z.read('Metadata/model_settings.config')); S = json.loads(z.read('Metadata/project_settings.config')); rel = z.read('3D/_rels/3dmodel.model.rels').decode()
    objs = {}; names = {}
    for o in root.find(C+'resources'):
        L = []                    # one mesh a component: the tank is two, its wall and its raised name
        for c in o.find(C+'components'):
            p = c.get(PR+'path'); assert p in rel, p; m = next(q for q in ET.fromstring(z.read(p[1:])).find(C+'resources') if q.get('id') == c.get('objectid')).find(C+'mesh')
            L.append((np.array([[float(v.get(a)) for a in 'xyz'] for v in m.find(C+'vertices')]), np.array([[int(t.get(a)) for a in ('v1', 'v2', 'v3')] for t in m.find(C+'triangles')])))
        objs[o.get('id')] = L
    for o in cfg.findall('object'): names[o.get('id')] = {q.get('key'): q.get('value') for q in o.findall('metadata')}
    items = {}; 
    for it in root.find(C+'build'): t = [float(q) for q in it.get('transform').split()]; items.setdefault(it.get('objectid'), []).append(np.array(t[9:]))
    plates = [({q.get('key'): q.get('value') for q in p.findall('metadata')}, [{q.get('key'): q.get('value') for q in i.findall('metadata')} for i in p.findall('model_instance')]) for p in cfg.findall('plate')]
    return objs, names, items, plates, S
h = lambda v, f: hashlib.md5((np.round(v-v.min(0), 3)+0.).astype(np.float32).tobytes()+f.tobytes()).hexdigest()[:10]
objs, names, items, plates, S = read(sys.argv[1]); cols = int(np.ceil(np.sqrt(len(plates)))); bad = 0; seen = set(); ids = set()
assert set(objs) == set(names) == set(items)
singles = {h(v, f) for k in ('0_test_piece', '1_tank', '2_tank_lid_hatch_shower', '3_segment', '4_crown_and_cap', '5_baskets_x12') for L in read(f'{sys.argv[2]}/{k}.3mf')[0].values() for v, f in L}
for i, (v, f) in [(i, q) for i, L in objs.items() for q in L]:
    t = trimesh.Trimesh(v, f, process=False); ok = t.is_watertight and t.volume > 0 and h(v, f) in singles; bad += not ok
    if not ok: print('mesh', names[i]['name'], t.is_watertight, h(v, f) in singles)
for k, (m, ins) in enumerate(plates):
    off = np.array([k % cols*330*1.2, -(k//cols)*320*1.2, 0]); assert int(m['plater_id']) == k+1; line = []
    for q in ins:
        o, n = q['object_id'], int(q['instance_id']); assert (o, n) not in seen and q['identify_id'] not in ids; seen.add((o, n)); ids.add(q['identify_id'])
        p = np.vstack([v for v, _ in objs[o]])+items[o][n]-off; b = float(names[o]['brim_width']); lo, hi = p.min(0), p.max(0); fo = p[p[:, 2] < .4]; ok = min(fo[:, 0].min(), fo[:, 1].min(), 330-fo[:, 0].max(), 320-fo[:, 1].max()) >= b-.01 and min(lo[0], lo[1], 330-hi[0], 320-hi[1]) >= 2 and abs(lo[2]) < .002 and hi[2] <= 325; bad += not ok
        line.append(f"{names[o]['name']}{'' if ok else ' OUT '+str(lo.round(1))+str(hi.round(1))} ({names[o]['layer_height']} mm, {names[o]['wall_loops']} walls)")
    print(m['plater_name'], '|', '; '.join(line[:5]), f'... {len(line)} parts' if len(line) > 5 else '')
assert len(seen) == sum(len(q) for q in items.values()); print('printer', S['printer_settings_id'], '| filament', S['filament_settings_id'], '| supports', S['enable_support'], '| prime tower', S['enable_prime_tower']); print('FAULTS', bad); sys.exit(bool(bad))
