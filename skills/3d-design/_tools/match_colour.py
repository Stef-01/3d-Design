"""Reads a colour off a picture and names the closest Bambu filaments. Never guess a colour from memory.
  match_colour.py picture.png x0,y0,x1,y1 [name=x0,y0,x1,y1 ...] [--type 'PLA Basic,PLA Matte']      or      match_colour.py '#C8102E'
Difference (deltaE 2000): under 2 looks the same, 2 to 5 close, over 10 plainly another colour. A photo's lighting shifts it, so hold a real spool beside it too."""
import json, os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '_check')); import bambu_flush as bf
D = json.load(open(bf.RES + '/profiles/BBL/filament/filaments_color_codes.json'))['data']
def near(rgb, types=None, n=3): return sorted((round(bf.de00(tuple(rgb), bf.rgb(x['fila_color'][0])), 1), x['fila_type'].replace('Bambu ', '') + ' ' + x['fila_color_name']['en'], x['fila_color'][0][:7]) for x in D if len(x['fila_color']) == 1 and (not types or x['fila_type'].replace('Bambu ', '') in types))[:n]
if __name__ == '__main__':
    a = sys.argv[1:]; ty = a.pop(a.index('--type') + 1).split(',') if '--type' in a else None; a = [q for q in a if q != '--type']
    if a[0].startswith('#'): R = {h: bf.rgb(h) for h in a}
    else:
        import numpy as np; from PIL import Image
        I = np.array(Image.open(a[0]).convert('RGB')); R = {}
        for q in a[1:]: k, b = q.split('=') if '=' in q else (q, q); x0, y0, x1, y1 = map(int, b.split(',')); R[k] = tuple(int(v) for v in np.median(I[y0:y1, x0:x1].reshape(-1, 3), 0))
    for k, c in R.items(): print(f"{k}: #{'%02X%02X%02X' % tuple(c)} -> " + '; '.join(f'{n} {h} (difference {d})' for d, n, h in near(c, ty)))
