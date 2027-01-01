"""Bambu Studio project files for the A2L, and real slices of them on this computer (nothing goes to a printer).
  a2l_project.py template      rewrites our copy of the bambu-studio-ai template so that every name and value in it is the A2L's
  settings(...)                the full settings of a project, from Bambu's own A2L presets
  write(...)                   a one-plate project from meshes
  slice_file(...)              Bambu Studio's own time, grams, colour changes, purge and warnings"""
import glob, json, os, re, subprocess, sys, zipfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bambu_flush, bbl_profile
TPL = os.path.join(os.path.dirname(HERE), 'bambu-studio-ai__heyixuan2/scripts/bambu_studio_ai/color/bambu_template')
PRINTER, MODEL, PROCESS, VERSION = 'Bambu Lab A2L 0.4 nozzle', 'Bambu Lab A2L', '0.20mm Standard @BBL A2L', '02.09.02.65'
APP = os.path.join(os.environ.get('P', '/opt/3d'), 'slicers/bambu/squashfs-root/AppRun')
META = {'name', 'inherits', 'from', 'setting_id', 'instantiation', 'type', 'description', 'compatible_printers', 'compatible_printers_condition', 'upward_compatible_machine', 'include'}
def settings(hexes, filament, extra=None, base='project_settings.config'):
    s = json.load(open(f'{TPL}/{base}')); pf = json.load(open(f'{TPL}/per_filament_keys.json')); n = len(hexes); fil = bbl_profile.load('filament', filament)
    for src in (bbl_profile.load('machine', PRINTER), bbl_profile.load('process', PROCESS)): s.update({k: v for k, v in src.items() if k not in pf and k not in META})
    for k in pf: v = fil.get(k, s[k]); s[k] = (list(v[:1]) if isinstance(v, list) else [v]) * n
    ids = (fil['filament_id'],) * 2
    s.update({'printer_settings_id': PRINTER, 'printer_model': MODEL, 'print_compatible_printers': [PRINTER], 'upward_compatible_machine': [], 'print_settings_id': PROCESS, 'default_print_profile': PROCESS, 'default_filament_profile': ['Bambu PLA Basic @BBL A2L 0.4 nozzle'],
              'filament_settings_id': [filament] * n, 'filament_ids': [ids[0]] * n, 'filament_colour': [c.upper() for c in hexes], 'filament_self_index': [str(i + 1) for i in range(n)], 'filament_map': ['1'] * n, 'filament_nozzle_map': ['1'] * n, 'filament_volume_map': ['0'] * n, 'curr_bed_type': 'Textured PEI Plate',
              'flush_volumes_matrix': [str(bambu_flush.purge(a, b, ids=ids)) for a in hexes for b in hexes], 'flush_volumes_vector': ['140'] * 2 * n, 'different_settings_to_system': [''] * (n + 2), 'inherits_group': [''] * (n + 2), 'version': VERSION, **(extra or {})})
    return s
def other_printer(s):
    """What in a project's settings names a printer other than the A2L. Empty list = saved for the A2L."""
    bad = [f'{k} = {s[k] or "nothing"}' for k, want in (('printer_settings_id', PRINTER), ('printer_model', MODEL)) if s.get(k) != want]
    if PRINTER not in (s.get('print_compatible_printers') or []): bad.append('print_compatible_printers = ' + (', '.join(s.get('print_compatible_printers') or []) or 'nothing'))
    for k in ('print_settings_id', 'filament_settings_id'):          # "@BBL A1" and the like; a preset with no printer in its name is fine
        for v in dict.fromkeys(np.atleast_1d(s.get(k) or [])):
            if (m := re.search(r'@BBL (\S+)', str(v))) and m.group(1) != 'A2L': bad.append(f'{k} = {v}')
    return bad
# ---------- writing ----------
NS = 'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p"'
X = '<?xml version="1.0" encoding="UTF-8"?>\n'
def rels(ts): return X + '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' + ''.join(f'<Relationship Target="{t}" Id="rel-{i}" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>' for i, t in enumerate(ts, 1)) + '</Relationships>'
def write(path, items, S):
    """items = [[(mesh in plate mm, slot from 1)]]: each item is one object, its parts may use different filaments."""
    res, bld, cfg, ins, files = [], [], [], [], {}; num = lambda a, t: '\n'.join(t % tuple(q) for q in a)
    for i, ps in enumerate(items, 1):
        nid = len(items) + i; b = np.vstack([m.bounds for m, _ in ps]); c = (b.min(0) + b.max(0)) / 2; f = f'3D/Objects/object_{nid}.model'; ids = [10000 * i + j for j in range(1, len(ps) + 1)]
        files[f] = X + f'<model unit="millimeter" xml:lang="en-US" {NS}><metadata name="BambuStudio:3mfVersion">1</metadata><resources>' + ''.join(f'<object id="{j}" p:UUID="{j:08d}-81cb-4c03-9d28-80fed5dfa1dc" type="model"><mesh><vertices>' + num(m.vertices - c, '<vertex x="%.5f" y="%.5f" z="%.5f"/>') + '</vertices><triangles>' + num(m.faces, '<triangle v1="%d" v2="%d" v3="%d"/>') + '</triangles></mesh></object>' for j, (m, _) in zip(ids, ps)) + '</resources><build/></model>'
        res.append(f'<object id="{nid}" p:UUID="{nid:08d}-61cb-4c03-9d28-80fed5dfa1dc" type="model"><components>' + ''.join(f'<component p:path="/{f}" objectid="{j}" p:UUID="{j:08d}-b206-40ff-9872-83e8017abed1" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>' for j in ids) + '</components></object>')
        bld.append(f'<item objectid="{nid}" p:UUID="{nid:08d}-b1ec-4553-aec9-835e5b724bb4" transform="1 0 0 0 1 0 0 0 1 {c[0]:.4f} {c[1]:.4f} {c[2]:.4f}" printable="1"/>')
        cfg.append(f'<object id="{nid}"><metadata key="name" value="item {i}"/><metadata key="extruder" value="{ps[0][1]}"/>' + ''.join(f'<part id="{j}" subtype="normal_part"><metadata key="name" value="part {j}"/><metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/><metadata key="extruder" value="{s}"/></part>' for j, (_, s) in zip(ids, ps)) + '</object>')
        ins.append(f'<model_instance><metadata key="object_id" value="{nid}"/><metadata key="instance_id" value="0"/><metadata key="identify_id" value="{1000 + i}"/></model_instance>')
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', X + '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr('_rels/.rels', rels(['/3D/3dmodel.model'])); z.writestr('3D/_rels/3dmodel.model.rels', rels(['/' + f for f in files]))
        z.writestr('3D/3dmodel.model', X + f'<model unit="millimeter" xml:lang="en-US" {NS}><metadata name="Application">BambuStudio-{VERSION}</metadata><metadata name="BambuStudio:3mfVersion">1</metadata><resources>' + ''.join(res) + '</resources><build p:UUID="2c7c17d8-22b5-4d84-8835-1976022ea369">' + ''.join(bld) + '</build></model>')
        for f, x in files.items(): z.writestr(f, x)
        z.writestr('Metadata/model_settings.config', X + '<config>' + ''.join(cfg) + '<plate><metadata key="plater_id" value="1"/><metadata key="plater_name" value=""/><metadata key="locked" value="false"/>' + ''.join(ins) + '</plate></config>'); z.writestr('Metadata/project_settings.config', json.dumps(S, indent=1))
def recopy(src, dst, one_colour=False, add=None):
    """A temporary copy that Bambu Studio will slice for the A2L: only the printer names it checks are corrected; one_colour puts every part on filament 1;
    add = settings for a file that holds none, so what is set on its plate and parts (print by object, walls) still counts."""
    with zipfile.ZipFile(src) as a, zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED) as b:
        for i in a.infolist():
            d = a.read(i)
            if i.filename == 'Metadata/project_settings.config': d = json.dumps({**json.loads(d), 'print_compatible_printers': [PRINTER]}).encode()
            if one_colour and i.filename == 'Metadata/model_settings.config': d = re.sub(rb'(key="extruder" value=")\d+', rb'\g<1>1', d)
            b.writestr(i.filename, d)
        if add: b.writestr('Metadata/project_settings.config', json.dumps(add, indent=1))
# ---------- slicing ----------
def slice_file(path, out, plate=1, timeout=900):
    """-> seconds, grams, changes, layers, swap_layers, purge_g, tower_g, support_g, alerts; or error"""
    out = os.path.abspath(out); os.makedirs(out, exist_ok=True); r = None
    try: r = subprocess.run(['xvfb-run', '-a', APP, '--slice', str(plate), '--debug', '1', '--outputdir', out, '--export-3mf', 'sliced.gcode.3mf', os.path.abspath(path)], cwd=out, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired: return dict(error=f'Bambu Studio took more than {timeout // 60} minutes')
    try: j = json.load(open(f'{out}/result.json')); assert j.get('return_code', 0) == 0; s = j['sliced_plates'][0]
    except Exception: j = locals().get('j') or {}; return dict(error=(j.get('error_string') or (r.stdout + r.stderr).strip()[-300:] or f'exit {r.returncode}'))
    z = zipfile.ZipFile(f'{out}/sliced.gcode.3mf'); g = z.read(next(n for n in z.namelist() if n.endswith('.gcode'))).decode('utf8', 'replace'); L = g.split('; CHANGE_LAYER')[1:]
    f = s['filaments']; tot, main = (sum(q[k] for q in f) for k in ('total_used_g', 'main_used_g'))
    return dict(seconds=s['total_predication'], grams=tot, changes=s['filament_change_times'], layers=len(L), swap_layers=sum(1 for q in L if re.search(r'^T\d{1,2}\s*$', q, re.M)), wasted_g=tot - main, minutes={k: round(v / 60, 1) for k, v in s['feature_type_times'].items() if v > 30 and k != 'Undefined'}, alerts=alerts(s.get('warning_message') or ''), ok=True, by='Bambu Studio')
def alerts(w):
    hit = re.findall(r'object (.+?) has (floating cantilever|floating regions?|large overhangs?)', w); return [f'{b} on {a[:40]}' for a, b in dict.fromkeys(hit)] or (['an overhang that its supports cannot reach'] if 'could not get support' in w else [' '.join(w.split())[:160]] if w else [])
def have(): return os.path.exists(APP)
if __name__ == '__main__' and sys.argv[1:] == ['template']:
    import shutil
    old, new = f'{TPL}/project_settings.a1-original.config', f'{TPL}/project_settings.config'
    if not os.path.exists(old): shutil.copyfile(new, old)
    s = settings(['#FFFFFF'], 'Bambu PLA Basic @BBL A2L 0.4 nozzle', base=os.path.basename(old)); s['flush_volumes_matrix'] = ['0']
    json.dump(s, open(new, 'w'), indent=4); left = [k for k, v in s.items() if 'A1' in json.dumps(v) and 'gcode' not in k]; print('template is for', s['printer_settings_id'], '| other printers named:', other_printer(s) or left or 'none')
