"""Weights, forces on the wall, and simple bar sums for each part that carries load. N, mm, MPa.  python tests_forces.py"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shower as sh
Q = sh.build(); g = 9.81
fill = dict(shelf=.62, bar=.45, plate=.85, arch=.75)                      # share of the solid that is really plastic; replaced by the slicer's grams later
G = {k: Q[k].volume()/1000*1.25*fill[k] for k in fill}
W = {'shampoo (full, ~480 ml + bottle)': 580, 'conditioner': 580, 'body wash (listing: 472)': 500, 'face cleanser': 130, 'hair brush wet': 110, 'body scrubber wet': 200, 'mitt wet': 120}
W.update({k+' (plastic)': round(v) for k, v in G.items()}); tot = sum(W.values())
print({k: round(v) for k, v in W.items()}); print('all full and wet: %.2f kg' % (tot/1000))
wall = sh.P['y1']; ycg = wall+2.0; push = 60.0                              # weight sits about 46 mm out from the tiles; a firm press is 6 kg
# glue: vertical beads, each pressed out to about 10 mm wide over a channel
seg = [((5.6 if w <= 10 else 11.2), a, b) for x, w, a, b in sh.GLUE]; A = sum(w*(b-a) for w, a, b in seg); zc = sum(w*(b-a)*(a+b)/2 for w, a, b in seg)/A; I = sum(w*(b-a)**3/12+w*(b-a)*((a+b)/2-zc)**2 for w, a, b in seg)
for name, F, y in (('resting, all full and wet', tot/1000*g, 46.0), ('plus a firm 6 kg press on the tip of a nozzle', tot/1000*g+push, (tot/1000*g*46+push*(wall-(sh.YB-51)))/(tot/1000*g+push)), ('plus someone grabbing the bar with 20 kg', tot/1000*g+200, (tot/1000*g*46+200*(wall-sh.S['y0']))/(tot/1000*g+200))):
    M = F*y; t = M*(sh.P['z1']-6-zc)/I; s = F/A
    print(f'{name}: {F:.0f} N down, {M/1000:.1f} Nm | {A/100:.0f} cm2 of bead: slides at {s*1000:.1f} kPa, peels at {t*1000:.1f} kPa | with half the beads failed: {2*s*1000:.0f} and {2*t*1000:.0f} kPa')
print('data sheets: Sikaflex 11 FC 1130 kPa in shear on glass, 1550 pull. Working limits used here: 7 kPa for years of rest (structural glazing rule for silicone), 138 kPa for a short pull (same trade)')
F2 = tot/1000*g+200
bend = lambda F, L, b, h: 6*F*L/(b*h*h)
print('one plate hook of 3 takes two thirds of 20 kg grab: %.1f MPa' % bend(F2*.67, 8, 12, 8.4))
print('body hook, 10 kg pull 20 mm out: %.1f MPa; hair hook, 10 kg pull 49 mm out: %.1f MPa' % (bend(100, 14, 26, 7.5), bend(100, 49, 18, 14)))
print('arch arm, 5 kg pull at the middle, 86 mm out, 10.5 high x 26 deep: %.1f MPa' % bend(50, 60, 26, 10.5))
print('finger that locks the bar, 10 kg lift on one: %.1f MPa' % bend(100, 9, 14, 7))
a = sh.B['arm']; L = 18-sh.B['root']; print('springy end: length %.0f, strain %.2f %%, stress %.1f MPa, pull to open %.1f N' % (L, 150*a*1.5/L**2, 1580*1.5*a*1.5/L**2, 1580*11*a**3*1.5/(4*L**3)))
print('PETG Basic across the layers: 39 pull, 64 bend (Bambu data sheet); use a quarter for years of wet load: about 10 pull, 16 bend')
