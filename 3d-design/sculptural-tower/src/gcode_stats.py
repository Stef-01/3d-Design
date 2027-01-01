"""Length, average line width and commanded speed by feature from a Bambu or Orca G-code. gcode_stats.py FILE.gcode [zmin zmax]"""
import sys, re, collections, math
f = sys.argv[1]; z0, z1 = (float(sys.argv[2]), float(sys.argv[3])) if len(sys.argv) > 3 else (0, 1e9)
L = collections.defaultdict(float); E = collections.defaultdict(float); T = collections.defaultdict(float); N = collections.Counter(); n_ret = 0; x = y = z = 0.; F = 3000.; feat = 'none'; h = .2; lay = 0; hs = collections.defaultdict(float); tr = 0
num = re.compile(r'([XYZEFIJ])(-?\d*\.?\d+)')
for s in open(f, errors='ignore'):
    if s[0] == ';':
        if s.startswith('; FEATURE:'): feat = s[10:].strip()
        elif s.startswith(';TYPE:'): feat = s[6:].strip()
        elif s.startswith('; LAYER_HEIGHT:') or s.startswith(';HEIGHT:'): h = float(s.split(':')[1])
        elif s.startswith('; Z_HEIGHT:') or s.startswith(';Z:'): lay = float(s.split(':')[1])
        continue
    if s[:2] not in ('G0', 'G1', 'G2', 'G3'): continue
    d = dict(num.findall(s.split(';')[0])); F = float(d.get('F', F)); X, Y = float(d.get('X', x)), float(d.get('Y', y)); e = float(d.get('E', 0)); l = math.hypot(X-x, Y-y)
    if z0 <= lay <= z1:
        if e > 0 and l > 0: L[feat] += l; E[feat] += e; T[feat] += l/F*60; N[feat] += 1; hs[feat] += l*h
        elif l > 0: L['travel'] += l; T['travel'] += l/F*60; tr += l > 1
        if e < 0: n_ret += 1
    x, y = X, Y
A = math.pi*(1.75/2)**2
for k in sorted(L, key=lambda k: -L[k]):
    v = E[k]*A; hh = hs[k]/L[k] if L[k] else 0; print(f'{k:24s} {L[k]/1000:8.0f} m  {v/1000:7.1f} cm3  line {(v/L[k]/hh+hh*(1-math.pi/4)) if v else 0:.2f} mm wide  asked {L[k]/T[k]:4.0f} mm/s  moves {N[k]}  mean step {L[k]/max(N[k], 1):.2f} mm')
print('retractions', n_ret, ' travels over 1 mm', tr)
