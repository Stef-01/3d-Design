"""Strength study of the lower lock bar: someone grabs the body cream pump and pulls up with 80 N (about 8 kg), while both ends sit under the station's side lips and the tabs in the back wall."""
import json, re, subprocess
o = subprocess.run(['cad', 'step', 'solve', 'step/bar_front.step'], capture_output=True, text=True).stdout; F = []
for l in o.splitlines():
    if m := re.search(r'^\s+(\S+/\S+)\s+([\d.]+) mm\^2\s+at \(([-\d., ]+)\).*normal (.*?), \d', l): F.append((m[1], float(m[2]), [float(v) for v in m[3].split(',')], m[4]))
xs = [c[0] for _, _, c, _ in F]; lo, hi = min(xs), max(xs)
ends = [f for f, a, c, n in F if n in ('-X', '+X') and a > 60 and (abs(c[0]-lo) < 3.2 or abs(c[0]-hi) < 3.2)]
tabs = [f for f, a, c, n in F if n == '+Y' and c[1] > 30.5 and a > 60]
neck = [f for f, a, c, n in F if (c[0]**2+c[1]**2)**.5 < 18.6 and c[1] < 1 and abs(c[2]-6) < 1]
print(len(ends), 'end faces', len(tabs), 'tab faces', len(neck), 'neck faces'); assert len(ends) >= 2 and len(tabs) == 4 and len(neck) > 8
json.dump(dict(material=dict(name='PETG, 3 walls and 20 % infill (cautious)', E_MPa=1300, nu=.38, yield_MPa=25), fixtures=[dict(faces=ends+tabs)], loads=[dict(faces=neck, type='force', vector_N=[0, 0, 80])], margin=2, mesh=dict(size_mm=3), checks=[dict(kind='stress'), dict(kind='displacement', limit_mm=1.5, faces=[neck[len(neck)//2]], label='front of the neck')]), open('src/study.json', 'w'), indent=1)
