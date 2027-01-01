import sys,json; sys.path.insert(0,'/mnt/project-files/skills/3d-design/_check'); import bambu_flush as bf, numpy as np
from PIL import Image
im=np.array(Image.open('/mnt/project-files/3d-design/mary-and-jesus/reference/mother-mary-and-baby-jesus-pixmagic-1.png').convert('RGB')).astype(float)
R=dict(mary_cheek=(465,370,500,420),mary_lips=(515,392,530,403),baby_cheek=(545,440,575,475),baby_lips=(545,492,562,504),baby_hair=(555,378,590,425),mary_hair=(430,270,450,300),scarf_gold=(365,290,400,390),scarf_rust=(300,350,335,420),blue_mid=(380,600,560,720),blue_lit=(330,590,370,640),gown=(620,560,680,620))
d=json.load(open('/opt/3d/slicers/bambu/squashfs-root/resources/profiles/BBL/filament/filaments_color_codes.json'))['data']
P=[(x['fila_type'][4:]+' '+x['fila_color_name']['en'],x['fila_color'][0][:7]) for x in d if x['fila_type'] in('PLA Basic','PLA Matte') and len(x['fila_color'])==1]
for k,(a,b,c,e) in R.items():
    m=np.median(im[b:e,a:c].reshape(-1,3),0); r=sorted((bf.de00(tuple(m),bf.rgb(h)),n,h) for n,h in P)[:4]; print(k,'#%02x%02x%02x'%tuple(int(v) for v in m),[(round(x[0],1),x[1],x[2]) for x in r])
