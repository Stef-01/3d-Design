"""Stress study for strap 3, the tightest: the middle of the strap is held and both beads are pushed out by exactly its 0.45 mm grip."""
import json, re, subprocess, sys
o = subprocess.run(['cad', 'step', 'solve', 'step/strap_3.step'], capture_output=True, text=True).stdout; L = []
for l in o.splitlines():
    if m := re.search(r'^\s+(\S+/\S+)\s+([\d.]+) mm\^2\s+at \(([-\d., ]+)\)', l): L.append((m[1], float(m[2]), [float(v) for v in m[3].split(',')]))
inner = [f for f, a, c in L if abs(c[1]) < .02 and a > 700]; b = [(f, c) for f, a, c in L if abs(c[1] - 12.4) < .05 and 40 < abs(c[0]) < 42]; assert len(inner) == 1 and len(b) == 2, L
def st(F, lim): return dict(material=dict(name='PLA along layers', E_MPa=3000, nu=.35, yield_MPa=45), fixtures=[dict(faces=inner)], loads=[dict(faces=[f], type='force', vector_N=[F if c[0] > 0 else -F, 0, 0]) for f, c in b], margin=2, mesh=dict(size_mm=.7), checks=[dict(kind='displacement', limit_mm=lim, faces=[b[0][0]], label='bead')])
json.dump(st(5, 5), open('src/study.json', 'w')); d = json.loads(subprocess.run(['cad', 'step', 'solve', 'step/strap_3.step', '--study', 'src/study.json', '--out', '/tmp/fea0', '--json'], capture_output=True, text=True).stdout)
u = next(c for c in d['measurements']['checks'] if c['kind'] == 'displacement'); print(u); v = next(float(x) for k, x in u.items() if k in ('value', 'value_mm', 'measured_mm', 'max_mm', 'actual')); F = round(5 * .45 / v, 2); json.dump(st(F, .46), open('src/study.json', 'w'), indent=1); print(F, 'N opens each clip 0.45 mm')
