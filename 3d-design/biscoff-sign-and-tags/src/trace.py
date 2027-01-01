"""Takes the dog's face and the paw print (Stefan's own additions) off his picture as smooth outlines. The lettering and badge are not traced."""
import sys, json, numpy as np; from PIL import Image, ImageFilter; from contourpy import contour_generator; from shapely.geometry import Polygon; from shapely.ops import unary_union
im = Image.open(sys.argv[1]).convert('RGB'); K = 4
def rings(b, r):
    a = im.crop(b).resize(((b[2]-b[0])*K, (b[3]-b[1])*K), Image.LANCZOS).filter(ImageFilter.GaussianBlur(r)); z = np.asarray(a)[:, :, 1].astype(float)
    return [Polygon(np.c_[l[:, 0]/K, -l[:, 1]/K]).buffer(0) for l in contour_generator(z=z).lines(128) if len(l) > 40]
f = rings((970, 415, 1275, 735), 3); f.sort(key=lambda q: -q.area); disc = f[0]; c = disc.centroid; R = (disc.area/np.pi)**.5
ins = [q for q in f[1:] if disc.contains(q.centroid) and q.area < .9*disc.area]; head = ins[0]; rest = [q for q in ins[1:] if head.contains(q.centroid)]; muz = rest[0]; nose = [q for q in rest[1:] if muz.contains(q.centroid)][0]; eyes = [q for q in rest[1:] if not muz.contains(q.centroid)]
norm = lambda q, s: [[round((x-c.x)/s, 5), round((y-c.y)/s, 5)] for x, y in q.simplify(.05).exterior.coords]
p = [q for q in rings((440, 318, 602, 456), 3) if q.area > 150 and q.area < 9000]; u = unary_union(p).bounds; w = u[2]-u[0]; pc = ((u[0]+u[2])/2, (u[1]+u[3])/2)
json.dump(dict(face=dict(head=norm(head, R), muzzle=norm(muz, R), nose=norm(nose, R), marks=[norm(q, R) for q in eyes]), paw=[[[round((x-pc[0])/w, 5), round((y-pc[1])/w, 5)] for x, y in q.simplify(.05).exterior.coords] for q in p]), open('dog_art.json', 'w')); print(len(eyes), len(p), R)
