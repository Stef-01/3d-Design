"""slice plate 2 with one thing changed: hours, grams, swaps, purge.  vary.py NAME [k=v ...] [orient=back]"""
import sys, os, subprocess, json, zipfile, re, trimesh; import one_file as o; a = o.a; sys.path.insert(0, '/mnt/project-files/skills/3d-design/_check'); import a2l_project as a2l
name = sys.argv[1]; kv = dict(q.split('=') for q in sys.argv[2:]); orient = kv.pop('orient', None); noname = kv.pop('names', None); one = kv.pop('unit', None); a.BASE.update(kv); L = o.layout()[1:]
if orient == 'back':
    a.BASE.update(enable_support='1', support_type='tree(auto)'); L = [(L[0][0], [(n, list(zip(a.put([m.rotate((-90, 0, 0)) for m in (o.load(u, 'body'), o.load(u, 'names'))], x, y), (1, 2))), {}) for n, u, x, y in (('Shaving unit', 'shave', 9, 8), ('Teeth unit', 'teeth', 12, 168))])]; a.TOWER = (276, 222)
if one: L = [(L[0][0], [q for q in L[0][1] if one in q[0]])]
if noname: L = [(L[0][0], [(n, ps[:1], q) for n, ps, q in L[0][1]])]
os.makedirs(f'v/{name}', exist_ok=True); f = os.path.abspath(f'v/{name}/p.3mf'); a.write(f, L); out = os.path.dirname(f)
r = subprocess.run(['xvfb-run', '-a', a2l.APP, '--slice', '0', '--debug', '1', '--outputdir', out, '--export-3mf', 's.gcode.3mf', f], cwd=out, capture_output=True, text=True); j = json.load(open(out+'/result.json')) if os.path.exists(out+'/result.json') else {}
z = zipfile.ZipFile(out+'/s.gcode.3mf'); g = z.read('Metadata/plate_1.gcode').decode(); s = j['sliced_plates'][0]; feat = {}; 
for m in re.findall(r'^; (total filament.*|model printing time.*|total estimated.*|filament_notes.*|total layer.*)$', g, re.M)[:12]: print('   ', m[:160])
w = [x.get('warning_message', '') or str(x)[:150] for x in s.get('warnings', [])] if isinstance(s, dict) else []
print(name, kv, orient or '', f"{s['total_predication']/3600:.1f} h, {sum(x['total_used_g'] for x in s['filaments']):.0f} g, model {sum(x['main_used_g'] for x in s['filaments']):.0f} g; tool changes", len(re.findall(r'^M620 S\d', g, re.M)), 'warnings', w, j.get('error_string'), flush=True)
