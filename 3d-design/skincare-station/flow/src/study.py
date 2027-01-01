"""Strength of one springy finger of the pump sleeve: a bottle 0.3 mm thicker than assumed pushes its pad outwards. Held at the sleeve's floor."""
import json, re, subprocess
o = subprocess.run(['cad', 'step', 'solve', 'step/sleeve_exact.step'], capture_output=True, text=True).stdout; F = []
for l in o.splitlines():
    if m := re.search(r'^\s+(\S+/\S+)\s+([\d.]+) mm\^2\s+at \(([-\d., ]+)\).*normal (.*?), \d', l): F.append((m[1], float(m[2]), [float(v) for v in m[3].split(',')], m[4]))

floor = [f for f, a, c, n in F if n == '-Z' and c[2] < .1]
pad = [f for f, a, c, n in F if a > 12 and 23.5 < c[2] < 26.5 and (c[0]**2+c[1]**2)**.5 < 19.6 and c[0] > 15 and c[1] > 5]
print(len(floor), 'floor faces', len(pad), 'pad faces'); assert floor and pad
json.dump(dict(material=dict(name='PLA, pulled across its layers', E_MPa=2750, nu=.38, yield_MPa=31), fixtures=[dict(faces=floor)], loads=[dict(faces=pad[:1], type='force', vector_N=[.87, .5, 0])], margin=2, mesh=dict(size_mm=1.2), checks=[dict(kind='stress'), dict(kind='displacement', limit_mm=1.2, faces=pad[:1], label='finger pad')]), open('flow/src/study.json', 'w'), indent=1)
