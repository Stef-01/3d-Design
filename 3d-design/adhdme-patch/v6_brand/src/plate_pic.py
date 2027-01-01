"""top view of a packed plate at real proportions: pack_pic.py pack_X.json plate OUT.png"""
import sys, json
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, '.'); import family, pictures, pack
from shapely.geometry import box
from shapely import affinity
J = json.load(open(sys.argv[1])); which = sys.argv[2]; out = sys.argv[3]; px = float(sys.argv[4]) if len(sys.argv) > 4 else 4.0
F = pack.F; TESTS = dict(zip(('test_swatch', 'test_lettering', 'test_dog_flex'), pack.test_bed()[1]))
W, H = pack.BED; im = Image.new('RGB', (int(W * px) + 80, int(H * px) + 150), (30, 33, 38)); dr = ImageDraw.Draw(im); ox, oy = 40, 40
dr.rectangle([ox, oy, ox + W * px, oy + H * px], fill=(58, 60, 64)); t = pack.TOWER.bounds
dr.rectangle([ox + t[0] * px, oy + (H - t[3]) * px, ox + t[2] * px, oy + (H - t[1]) * px], outline=(150, 150, 150), width=2)
f = ImageFont.truetype(pictures.FONT, 18); dr.text((ox + t[0] * px + 8, oy + (H - t[3]) * px + 8), 'purge tower', fill=(190, 190, 190), font=f)
for kind, way, a, dx, dy in J['placed'][which]:
    d = F.get(kind) or TESTS[kind]
    g = lambda geom: affinity.translate(affinity.rotate(geom, a, origin=(0, 0)), dx, dy) if geom is not None else None
    dd = {**d, **{k: g(d.get(k)) for k in ('outline', 'border', 'letters', 'mark', 'mark_ring')}}
    b = dd['outline'].bounds; sh = {k: (affinity.translate(v, -b[0], -b[1]) if v is not None and hasattr(v, 'bounds') else v) for k, v in dd.items()}
    pictures.draw_badge(im, sh, way, ox + b[0] * px, oy + (H - b[3]) * px, px, shadow=False); dr = ImageDraw.Draw(im)
dr.text((ox, oy + H * px + 14), J.get('caption', ''), fill=(230, 230, 230), font=ImageFont.truetype(pictures.FONT, 22))
dr.text((ox, oy + H * px + 50), 'A2L bed 330 x 320 mm, seen from above', fill=(170, 170, 170), font=f)
im.save(out); print(out, im.size)
