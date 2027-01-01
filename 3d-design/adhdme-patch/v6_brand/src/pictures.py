"""Flat pictures of the family at real relative size, in Bambu filament colours (not screen colours).
  pictures.py options OUT.png        three colourways, one row each
  pictures.py set OUT.png [way]      the whole set on a dark jacket
  pictures.py dog OUT.png [way]      the dog badge on a Doberman-shaped vest"""
import sys, os, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from shapely.geometry import Polygon, Point, box
from shapely.ops import unary_union
from shapely import affinity
import family, brand, raster

FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
OVR = {}; RING = [True]
def col(key): return OVR.get(key, family.FILAMENT[key][1])
def shade(h, f):
    r, g, b = brand.hexrgb(h); return '#%02x%02x%02x' % tuple(max(0, min(255, int(v * f))) for v in (r, g, b))

def fabric(w, h, seed=1, base=(38, 42, 50)):
    rng = np.random.default_rng(seed); n = rng.normal(0, 1, (h, w)); tw = np.sin((np.arange(w)[None, :] + np.arange(h)[:, None]) * 0.9) * 4
    return Image.fromarray(np.clip(np.array(base, float)[None, None, :] + (n * 5 + tw)[:, :, None], 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))

def draw_badge(im, d, way, x, y, px, shadow=True, lines=False):
    roles = dict(family.COLOURWAYS[way]); roles.update({k: family.COLOURWAYS[way][v] for k, v in d['roles'].items()})
    face = col(roles['face']); H = d['outline'].bounds[3]
    if shadow:
        sm = Image.new('L', im.size, 0); ImageDraw.Draw(sm).polygon([(x + 6 + a * px, y + 8 + (H - b) * px) for a, b in d['outline'].exterior.coords], fill=150)
        im.paste((10, 10, 14), (0, 0), sm.filter(ImageFilter.GaussianBlur(max(4, px))))
    dr = ImageDraw.Draw(im)
    raster.draw(dr, d['outline'], shade(face, 0.82), x, y, H, px)
    raster.draw(dr, d['outline'].buffer(-family.EDGE_R * 0.6), face, x, y, H, px)
    if d['border'] is not None: raster.draw(dr, d['border'], col(roles['border']), x, y, H, px, hole_col=face)
    if d['letters'] is not None: raster.draw(dr, d['letters'], col(roles['letters']), x, y, H, px, hole_col=face)
    if d.get('mark_ring') is not None and roles.get('mark_ring') and RING[0]: raster.draw(dr, d['mark_ring'], col(roles['mark_ring']), x, y, H, px, hole_col=face)
    if d['mark'] is not None: raster.draw(dr, d['mark'], col(roles['mark']), x, y, H, px, hole_col=face)
    if lines:
        ob = d['outline'].bounds; cx = x + (ob[0] + ob[2]) / 2 * px; cy = y + (H - (ob[1] + ob[3]) / 2) * px
        dr.line([(cx, y - 10), (cx, y + H * px + 10)], fill=(0, 200, 255), width=2); dr.line([(x - 10, cy), (x + ob[2] * px + 10, cy)], fill=(0, 200, 255), width=2)
        u = unary_union([g for g in (d['letters'], d['mark']) if g is not None]).bounds
        dr.rectangle([x + u[0] * px, y + (H - u[3]) * px, x + u[2] * px, y + (H - u[1]) * px], outline=(255, 60, 60), width=2)

def layout(designs, px, maxw):
    """simple shelf packing, left to right, real relative size"""
    pos = []; x = y = 0; row_h = 0; gap = 8 * px
    for d in designs:
        w = d['outline'].bounds[2] * px; h = d['outline'].bounds[3] * px
        if x + w > maxw and x > 0: x = 0; y += row_h + gap; row_h = 0
        pos.append((x, y)); x += w + gap; row_h = max(row_h, h)
    return pos, y + row_h

def options(out):
    """custard and lilac, each in the closest spool on sale in Australia and in Bambu's own spool, beside the site colour"""
    global OVR
    px = 2.0; ds = family.family(); f = ImageFont.truetype(FONT, 26); fs = ImageFont.truetype(FONT, 18)
    rows = [('custard', {}, 'Custard: Polymaker Panchroma Matte Pastel Banana (my pick, reads as pale yellow)'),
            ('custard', {'custard': family.FILAMENT['custard_bambu'][1]}, 'Custard: Bambu PLA Matte Desert Tan (closer by numbers, but reads beige)'),
            ('lilac', {}, 'Lilac: Polymaker Panchroma Matte Pastel Periwinkle (my pick, paler, letters read better)'),
            ('lilac', {'lilac': family.FILAMENT['lilac_bambu'][1]}, 'Lilac: Bambu PLA Matte Lilac Purple (darker, butterfly fades)')]
    pos, h = layout(ds, px, 1900); W = 1980; rowh = int(h + 95)
    im = fabric(W, rowh * len(rows) + 150); dr = ImageDraw.Draw(im)
    for i, (way, ovr, title) in enumerate(rows):
        OVR = dict(ovr); oy = 95 + i * rowh; dr.text((30, oy - 52), title, fill=(240, 240, 240), font=f)
        for d, (x, y) in zip(ds, pos): draw_badge(im, d, way, 30 + x, oy + y + (h - d['outline'].bounds[3] * px) / 2, px)
        dr = ImageDraw.Draw(im)
    OVR = {}; sy = rowh * len(rows) + 70; x = 30
    sw = [('site custard', '#fff0b5'), ('Pastel Banana', family.FILAMENT['custard'][1]), ('Desert Tan', family.FILAMENT['custard_bambu'][1]),
          ('site lilac', '#d4bcff'), ('Pastel Periwinkle', family.FILAMENT['lilac'][1]), ('Lilac Purple', family.FILAMENT['lilac_bambu'][1]),
          ('site plum', '#2b193d'), ('Indigo Purple', family.FILAMENT['ink'][1]), ('site purple', '#7137b4'), ('Bambu Purple', family.FILAMENT['purple'][1])]
    for n, hx in sw:
        dr.rectangle([x, sy, x + 40, sy + 40], fill=hx); dr.text((x + 48, sy + 10), n, fill=(235, 235, 235), font=fs); x += 48 + int(dr.textlength(n, font=fs)) + 22
    im.save(out); print(out, im.size)

def set_pic(out, way='custard', lines=False):
    px = 6.0; ds = family.family(); f = ImageFont.truetype(FONT, 22)
    pos, h = layout(ds, px, 1900); im = fabric(2000, int(h + 260)); dr = ImageDraw.Draw(im)
    for d, (x, y) in zip(ds, pos):
        draw_badge(im, d, way, 50 + x, 110 + y, px, lines=lines); dr = ImageDraw.Draw(im)
        dr.text((50 + x, 110 + y + d['outline'].bounds[3] * px + 10), d['label'], fill=(230, 230, 230), font=f)
    dr.rectangle([50, 40, 50 + 50 * px, 47], fill=(230, 230, 230)); dr.text((50 + 50 * px + 12, 28), '50 mm', fill=(230, 230, 230), font=f)
    im.save(out); print(out, im.size)

def _chaikin(pts, n=3):
    for _ in range(n):
        q = []
        for i in range(len(pts)):
            a = np.array(pts[i]); b = np.array(pts[(i + 1) % len(pts)]); q += [tuple(0.75 * a + 0.25 * b), tuple(0.25 * a + 0.75 * b)]
        pts = q
    return pts

def doberman(scale=1.0):
    """Side view of a standing Doberman facing left, drawn from breed proportions: 68 cm at the withers, body as long as
    it is tall, chest down to the elbow at half height, head held high, natural drop ears and long tail. Units cm, ground y=0.
    Drawn by me, not traced."""
    body = [(0, 65), (2, 67.5), (8, 69.5), (14, 72), (19, 75), (25, 75.5), (31, 72.5), (39, 69.5), (47, 68.5), (60, 66.5), (72, 66), (82, 65.5),
            (87, 63), (90, 58), (89.5, 50), (87, 42), (86.5, 30), (87.5, 20), (85.5, 8), (86, 1.5), (84.5, 0), (79, 0), (79.5, 2.5), (81, 8),
            (80.5, 19), (79, 31), (76.5, 41), (71, 44.5), (60, 40.5), (48, 36), (42.5, 34.5), (41.5, 24), (41, 8), (42, 1.5), (40.5, 0),
            (35, 0), (35.5, 2.5), (35.5, 8), (35.3, 24), (34.5, 34), (32, 42), (28.5, 50), (24.5, 56.5), (18, 60.5), (10, 61), (4, 62), (1, 63)]
    far_front = [(44, 35), (45.5, 24), (45.5, 8), (46.5, 1.5), (45, 0), (40, 0), (40.5, 8), (40, 24), (39.5, 35)]
    far_hind = [(83, 44), (82.5, 30), (83.5, 20), (81.5, 8), (82, 1.5), (80.5, 0), (75.5, 0), (76, 2.5), (77, 8), (76.5, 19), (75, 31), (74, 42)]
    tail = [(85, 64.5), (88, 64), (90.5, 58), (91.5, 48), (91, 38), (89.6, 38), (89.8, 48), (88.8, 57), (86, 61.5)]
    ear = [(21.5, 74.5), (27, 74), (27.5, 69), (25, 63.5), (22.5, 68)]
    P = lambda pts, n=2: Polygon(_chaikin(pts, n)).buffer(0)
    dog = unary_union([P(body), P(tail, 2)]); far = unary_union([P(far_front, 1), P(far_hind, 1)]); earp = P(ear, 2)
    tan = unary_union([P([(1, 63.5), (8, 61.5), (16, 61), (12, 64)], 2), dog.intersection(box(0, 0, 200, 7)), far.intersection(box(0, 0, 200, 7))])
    vest = P([(33, 44), (36, 60), (44, 66.8), (60, 65.6), (73, 65.3), (78, 58), (77, 45.5), (70, 43.5), (58, 39.5), (46, 35.8), (40, 36.5)], 3).intersection(dog.buffer(0.3))
    sc = lambda g: affinity.scale(g, 10 * scale, 10 * scale, origin=(0, 0))
    return sc(dog), sc(far), sc(earp), sc(tan), sc(vest)

def dog_pic(out, options, way='custard', title='Dog badge'):
    """options = [(design, caption)]: each drawn on the same Doberman's vest, side by side"""
    dog, far, ear, tan, vest = doberman(); px = 1.0; b = dog.bounds; vb = vest.bounds
    Wd = (b[2] - b[0] + 60) * px; Hd = (b[3] - b[1] + 40) * px; cols = len(options)
    f = ImageFont.truetype(FONT, 22); im = Image.new('RGB', (int(Wd * cols + 40), int(Hd + 150)), (226, 232, 236)); dr = ImageDraw.Draw(im)
    for i, (d, cap) in enumerate(options):
        ox = 20 + i * Wd - b[0] * px + 30; oy = 70; Hm = b[3]
        def poly(g, c):
            for p in (g.geoms if hasattr(g, 'geoms') else [g]):
                if p.is_empty: continue
                dr.polygon([(ox + x * px, oy + (Hm - y) * px) for x, y in p.exterior.coords], fill=c)
        dr.rectangle([ox + (b[0] - 30) * px, oy + Hm * px, ox + (b[2] + 30) * px, oy + Hm * px + 14], fill=(196, 204, 196))
        poly(far, (20, 15, 14)); poly(dog, (36, 27, 25)); poly(ear, (26, 19, 18)); poly(tan, (150, 88, 52)); poly(vest, (58, 66, 74))
        W = d['outline'].bounds[2]; H = d['outline'].bounds[3]; c_ = vest.centroid; cx, cy = c_.x + 20, c_.y + 5
        x = ox + (cx - W / 2) * px; y = oy + (Hm - (cy + H / 2)) * px; S = 6
        sub = Image.new('RGB', (int(W * S), int(H * S)), (0, 0, 0)); draw_badge(sub, d, way, 0, 0, S, shadow=False)
        mask = Image.new('L', sub.size, 0); ImageDraw.Draw(mask).polygon([(a * S, (H - b_) * S) for a, b_ in d['outline'].exterior.coords], fill=255)
        sub = sub.resize((max(1, int(W * px)), max(1, int(H * px))), Image.LANCZOS); mask = mask.resize(sub.size, Image.LANCZOS)
        im.paste(sub, (int(x), int(y)), mask); dr = ImageDraw.Draw(im)
        dr.text((ox + b[0] * px, 20), cap, fill=(30, 30, 30), font=f)
    dr.rectangle([30, im.height - 50, 30 + 200 * px, im.height - 44], fill=(40, 40, 40))
    dr.text((30 + 200 * px + 12, im.height - 60), '200 mm. Doberman drawn to breed proportions, 68 cm at the shoulder.', fill=(50, 50, 50), font=ImageFont.truetype(FONT, 18))
    im.save(out); print(out, im.size)

def curves(out):
    """the same squircle at three curve strengths, with a capsule for reference"""
    f = ImageFont.truetype(FONT, 20); px = 2.2; ds = [(family.dog_squircle(180, 125, 'stacked', n, frac=0.80), f'squircle, curve {n}') for n in (3.0, 4.0, 5.0)]
    im = fabric(int(sum(d['outline'].bounds[2] for d, _ in ds) * px + 60 * 4), int(125 * px + 120)); dr = ImageDraw.Draw(im); x = 50
    for d, cap in ds:
        draw_badge(im, d, 'custard', x, 60, px); dr = ImageDraw.Draw(im); dr.text((x, 20), cap, fill=(235, 235, 235), font=f); x += d['outline'].bounds[2] * px + 60
    im.save(out); print(out, im.size)


def _lum(h):
    c = [v / 255 for v in brand.hexrgb(h)]; c = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
def contrast(a, b):
    la, lb = sorted((_lum(a), _lum(b)), reverse=True); return (la + 0.05) / (lb + 0.05)

def spools(out):
    """each candidate face colour on the round badge and capsule, beside the site colour, with contrast against the plum letters and purple butterfly"""
    global OVR
    px = 2.6; ds = [family.round_logo(), family.capsule_logo()]; f = ImageFont.truetype(FONT, 22); fs = ImageFont.truetype(FONT, 18)
    ink = family.FILAMENT['ink'][1]; pur = family.FILAMENT['purple'][1]
    rows = [('custard', '#fff0b5', 'Site custard (target, not a spool)', False, ''),
            ('custard', '#FFFFBA', 'Siddament Matte Pastel Yellow, $17.99, out of stock until about Jan 12', False, 'ΔE 5.4'),
            ('custard', '#E8DBB7', 'Bambu PLA Matte Desert Tan', False, 'ΔE 7.0'),
            ('custard', '#F7D475', 'Polymaker Panchroma Matte Pastel Banana, $26.95, in stock', False, 'ΔE 9.8'),
            ('lilac', '#d4bcff', 'Site lilac (target, not a spool)', False, ''),
            ('lilac', '#AE96D4', 'Bambu PLA Matte Lilac Purple', False, 'ΔE 10.5'),
            ('lilac', '#AE96D4', 'Bambu PLA Matte Lilac Purple, thin custard outline round the butterfly', True, 'ΔE 10.5'),
            ('lilac', '#B38BB8', 'Siddament Matte Pastel Purple, $17.99, out of stock until about Jan 12', False, 'ΔE 15.3'),
            ('lilac', '#ADB4E6', 'Polymaker Panchroma Matte Pastel Periwinkle, $26.95, 2 left', False, 'ΔE 8.7')]
    rowh = int(max(d['outline'].bounds[3] for d in ds) * px + 30)
    im = fabric(1500, rowh * len(rows) + 60); dr = ImageDraw.Draw(im)
    for i, (way, hx, name, ring, de) in enumerate(rows):
        OVR = {way: hx, 'custard': OVR.get('custard', '#F7D475') if way == 'lilac' else hx}; RING[0] = ring; y = 30 + i * rowh; x = 30
        if way == 'lilac': OVR['custard'] = '#FFFFBA'
        for d in ds: draw_badge(im, d, way, x, y, px); x += d['outline'].bounds[2] * px + 30
        dr = ImageDraw.Draw(im); dr.text((x + 10, y + 20), name, fill=(240, 240, 240), font=f)
        dr.text((x + 10, y + 56), f'{de}   letters {contrast(hx, ink):.1f} : 1   butterfly {contrast(hx, pur):.1f} : 1'.strip(), fill=(205, 205, 205), font=fs)
    OVR = {}; RING[0] = True; im.save(out); print(out, im.size)

if __name__ == '__main__':
    mode, out = sys.argv[1], sys.argv[2]; way = sys.argv[3] if len(sys.argv) > 3 else 'custard'
    DOGS = lambda: [(family.dog_squircle(200, 200, 'stacked_url', 4.0, frac=0.80), 'Square squircle 200 x 200 with adhdme.au: "me" 52 mm, ADHD 18 mm'),
                 (family.dog_squircle(220, 150, 'stacked', 4.0, frac=0.80), 'Squircle 220 x 150, stacked logo: "me" 58 mm, ADHD 20 mm'),
                 (family.dog_squircle(300, 110, 'line', 4.0, frac=0.86), 'Wide squircle 300 x 110, one-line logo: ADHD 29 mm')]
    {'options': lambda: options(out), 'set': lambda: set_pic(out, way), 'setlines': lambda: set_pic(out, way, True), 'dog': lambda: dog_pic(out, DOGS(), way), 'curves': lambda: curves(out), 'spools': lambda: spools(out)}[mode]()
