"""Cost of a colour change on the A2L (one nozzle, purge to waste), then per-candidate totals.
Purge volume: Bambu Studio's own measured flush table (493 mm3 dark to light, 114 light to dark), plus the 30 mm3 prime-tower dose for PETG HF.
Swap time: 23 s load/unload from the A2L profile + purge at 18 mm3/s + 30 s of cutting, wiping and travel (my allowance). Estimates, not a Bambu Studio slice."""
import json, sys, os, glob, math
RHO = 1.28; NOZ = 92; PRIME = 30
def hsv(c):
    import colorsys; h, s, v = colorsys.rgb_to_hsv(*c); return h*2*math.pi, s, v
def flush(a, b):
    f = [int(a[i:i+2], 16)/255 for i in (1, 3, 5)]; t = [int(b[i:i+2], 16)/255 for i in (1, 3, 5)]; L = lambda c: .3*c[0]+.59*c[1]+.11*c[2]
    (h1, s1, v1), (h2, s2, v2) = hsv(f), hsv(t); d = min(1.2, math.hypot(math.cos(h1)*s1*v1-math.cos(h2)*s2*v2, math.sin(h1)*s1*v1-math.sin(h2)*s2*v2))
    if L(t) >= L(f): l = (L(t)-L(f))**.7*560
    else: l = (L(f)-L(t))*80; d = min(.67*v2+.33*v1, d)
    h = 230*d; return min(900, max(60, math.sqrt(h*h+l*l+h*l))+NOZ)
STONE, DARK = '#E4E1D8', '#26332D'; up, dn = 493., 114.      # Bambu's own measured-data table (flush_data_standard.txt) for these two PETG HF colours; flush() is the fallback formula
avg = (up+dn)/2
G = (avg+PRIME)*RHO/1000; T = (23+avg/18+30)/3600
def swaps(n): return dict(swaps=n, purge_g=round(n*G), hours=round(n*T, 1))
if __name__ == '__main__':
    W = sys.argv[1]; R = {os.path.basename(f)[:-4]: json.load(open(f)) for f in glob.glob(W+'/*.res') if os.path.getsize(f)}
    print('purge dark->stone %.0f mm3, stone->dark %.0f mm3; %.2f g and %.1f min per swap'%(up, dn, G, T*60)); out = dict(per_swap=dict(g=round(G, 2), min=round(T*60, 1), up=round(up), down=round(dn)))
    for k in 'ABCD':
        lay = json.load(open(f'{W}/{k}.json')); tot = dict(plates=0, grams=0, hours=0, longest=0, stone_g=0, dark_g=0, tpu_g=0); miss = []
        for n, v in lay.items():
            c = v['copies']
            if n == 'A_dark_1': r = R.get('A_dark_2'); r = r and dict(grams=r['grams']*2.5, hours=r['hours']*2.5)
            else: r = R.get(n)
            tot['plates'] += c
            if not r: miss.append(n); continue
            tot['grams'] += c*r['grams']; tot['hours'] += c*r['hours']; tot['longest'] = max(tot['longest'], r['hours']); tot['tpu_g' if 'tpu' in n else 'dark_g' if 'dark' in n else 'stone_g'] += c*r['grams']
        if k in 'BCD': tot['grams'] += 165; tot['stone_g'] += 165; tot['hours'] += 2.4; tot['longest'] = max(tot['longest'], 13.3+2.4 if k == 'C' else 0)       # four arms printed solid (single-part slice: 71 g against 30 g, 1.46 h against 0.87 h)
        tot = {a: round(b, 1) for a, b in tot.items()}; tot['spools_one_colour'] = math.ceil(tot['grams']/1000*1.03); tot['spools_two_colour'] = math.ceil(tot['stone_g']/1000*1.03)+math.ceil(tot['dark_g']/1000*1.03)+(tot['tpu_g'] > 0); out[k] = tot; print(k, tot, 'missing', miss)
    out['options_C'] = dict(whole_parts_dark=swaps(0), plus_lid_inlay=swaps(4), plus_band_each_tier=swaps(4+12), two_tone_liner=swaps(4+6*1160*1)); print(json.dumps(out['options_C'])); json.dump(out, open(W+'/totals.json', 'w'), indent=1)
