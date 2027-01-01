"""Bambu Studio's own colour-change purge volume, ported line for line from
FlushVolCalc.cpp and FlushVolPredictor.cpp (bambulab/BambuStudio 9d78c04, AGPL-3.0). Result in mm3 per change.
CLI: bambu_flush.py PLA '#F1BC31' '#1A1C1C' '#FF4D2E'   -> matrix, and the cheapest order"""
import json, math, os, sys
RES = os.environ.get('BBL_RES', '/opt/3d/bambu-profiles/resources')
def rgb(h): h = h.lstrip('#')[:6]; return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
def lab(c):
    g = lambda x: ((x + .055) / 1.055) ** 2.4 if x > .04045 else x / 12.92
    R, G, B = (g(v / 255) * 100 for v in c)
    f = lambda t: t ** (1/3) if t > .008856 else 7.787 * t + .137931
    x = f((.412453*R + .357580*G + .180423*B) / 95.0489); y = f((.212671*R + .715160*G + .072169*B) / 100); z = f((.019334*R + .119193*G + .950227*B) / 108.8840)
    return 116*y - 16, 500*(x-y), 200*(y-z)
def de00(c1, c2):
    (L1, a1, b1), (L2, a2, b2) = lab(c1), lab(c2); r = math.radians; P = 25**7
    Cm = (math.hypot(a1, b1) + math.hypot(a2, b2)) / 2; G = .5 * (1 - math.sqrt(Cm**7 / (Cm**7 + P)))
    a1 *= 1 + G; a2 *= 1 + G; C1, C2 = math.hypot(a1, b1), math.hypot(a2, b2)
    h1 = math.atan2(b1, a1) % (2*math.pi) if C1 else 0; h2 = math.atan2(b2, a2) % (2*math.pi) if C2 else 0
    dh = 0
    if C1 * C2:
        dh = h2 - h1
        if dh < -math.pi: dh += 2*math.pi
        elif dh > math.pi: dh -= 2*math.pi
        dh = 2 * math.sqrt(C1*C2) * math.sin(dh/2)
    Lm, Cp, s = (L1+L2)/2, (C1+C2)/2, h1 + h2
    Hm = s if C1*C2 == 0 else s/2 if abs(h1-h2) <= math.pi else (s + 2*math.pi)/2 if s < 2*math.pi else (s - 2*math.pi)/2
    T = 1 - .17*math.cos(Hm-r(30)) + .24*math.cos(2*Hm) + .32*math.cos(3*Hm+r(6)) - .2*math.cos(4*Hm-r(63))
    dt = r(30) * math.exp(-((Hm - r(275)) / r(25))**2); Rc = 2 * math.sqrt(Cp**7 / (Cp**7 + P))
    SL = 1 + .015*(Lm-50)**2 / math.sqrt(20 + (Lm-50)**2); SC = 1 + .045*Cp; SH = 1 + .015*Cp*T
    l, c, h = (L2-L1)/SL, (C2-C1)/SC, dh/SH
    return math.sqrt(max(0, l*l + c*c + h*h - math.sin(2*dt)*Rc*c*h))
def _table():
    rows = open(f'{RES}/flush/flush_data_standard.txt').read().splitlines()
    return [rgb(c) for c in rows[1].split()], {(rgb(a), rgb(b)): float(v) for a, b, v in (x.split() for x in rows[3:] if x.strip())}
def _hsv(c):
    r, g, b = (v/255 for v in c); mx, mn = max(r, g, b), min(r, g, b); d = mx - mn
    h = 0 if d < .001 else 60*math.fmod((g-b)/d, 6) if mx == r else 60*((b-r)/d + 2) if mx == g else 60*((r-g)/d + 4)
    return h, (0 if mx < .001 else d/mx), mx
def colour_volume(a, b, table=None):
    cols, data = table or _table()
    sa = next((c for c in cols if de00(c, a) <= 5), None); sb = next((c for c in cols if de00(c, b) <= 5), None)
    if (sa, sb) in data: return data[sa, sb], 'measured by Bambu'
    lum = lambda c: (c[0]*.3 + c[1]*.59 + c[2]*.11) / 255
    (h1, s1, v1), (h2, s2, v2) = _hsv(a), _hsv(b); r = math.radians
    hs = min(1.2, math.hypot(math.cos(r(h1))*s1*v1 - math.cos(r(h2))*s2*v2, math.sin(r(h1))*s1*v1 - math.sin(r(h2))*s2*v2))
    if lum(b) >= lum(a): lf = (lum(b) - lum(a))**.7 * 560
    else: lf = (lum(a) - lum(b)) * 80; hs = min(.67*v2 + .33*v1, hs)
    hf = 230 * hs
    return max(math.sqrt(hf*hf + lf*lf + hf*lf), 60), 'formula'
def purge(a, b, nozzle_volume=92, cut_retract=18, ids=('GFA00', 'GFA00')):
    """a, b = '#hex'. A2L 0.4: nozzle_volume 92, long retraction 18 mm (both read from Bambu's A2L preset)."""
    if a.lower() == b.lower(): return 0
    v, _ = colour_volume(rgb(a), rgb(b)); v = min(int(v + int(nozzle_volume - math.pi * 1.75**2 / 4 * int(cut_retract))), 900)
    for p in json.load(open(f'{RES}/flush/flush_data_material_pair.json'))['pairs']:
        if (p['from'], p['to']) == ids: v = min(max(v, int(p['purge'])), 900)
    return v
if __name__ == '__main__':
    import itertools
    c = sys.argv[2:]; print('mm3 per change (row = from, column = to)'); print(' ' * 9 + ' '.join(f'{x:>8}' for x in c))
    for a in c: print(f'{a:>8} ' + ' '.join(f'{purge(a, b):8d}' for b in c))
    o = min(itertools.permutations(c), key=lambda p: sum(purge(a, b) for a, b in zip(p, p[1:])))
    print('cheapest order in one layer:', ' > '.join(o), sum(purge(a, b) for a, b in zip(o, o[1:])), 'mm3')
