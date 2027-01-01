"""Flat plan of the two layouts on a 900 mm bench, drawn to one scale. plan.py OUT.png"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.font_manager import FontProperties
from shapes import *; import bath
fp = lambda s: FontProperties(fname=FONT, size=s); INK, W_, D_, T_ = '#2B2320', '#F4F2EE', '#4F2C1D', '#E4DED4'
def fill(ax, g, c, ec=INK, lw=.8, z=2):
    for p in (g.geoms if hasattr(g, 'geoms') else [g]): x, y = p.exterior.xy; ax.fill(x, y, fc=c, ec=ec, lw=lw, zorder=z)
def things(u, at):
    """shape, name, where the name goes (None = in the middle)"""
    I = bath.ITEMS; c = lambda p, d: Point(p).buffer(d/2); bx = lambda p, w, d: box(p[0]-w/2, p[1]-d/2, p[0]+w/2, p[1]+d/2)
    if u == 'teeth': b = at['brush']; return [(c(b[0], 20), 'Toothbrush', ((b[0][0]+b[1][0])/2, 34)), (c(b[1], 20), '', None), (bx(at['floss'], 48, 13), 'Floss', None), (c(at['paste'], 40), 'Tooth-\npaste', None), (c(at['mouth'], 74), 'Mouthwash', None)]
    k = at['clip']; r = [(stadium(*at['soap'], 100, 55), 'Hand soap', None), (bx((at['razor'][0], at['razor'][1]), 14, 20), 'Razor', (at['razor'][0], k[0][1]-13)), (bx(at['blade'], 26, 11), 'Straight\nrazor', (at['blade'][0], at['blade'][1]-16)), (bx(at['comb'], 4, 30), 'Comb', (at['comb'][0], k[0][1]-13)), (c(at['can'], 53), 'Shaving\ncream', None)]
    return r+[(bx(k[0], 14, 17), 'Clippers', ((k[0][0]+k[1][0])/2-2, k[0][1]-13)), (bx(k[1], 14, 17), '', None)]
f, axs = plt.subplots(2, 1, figsize=(12, 10.4), facecolor='white')
U = {k: v() for k, v in bath.UNITS.items()}
for ax, ti, sub in zip(axs, ['A.  Two units, one each side of the basin', 'B.  One piece with everything in two rows'], ['204 and 256 mm wide, 118 deep. Brushes drain on their own, away from soap, foam and blades. Side by side they take 466.', 'About 320 wide, 200 deep. Fills the printer bed. Brush water and shaving foam share a tray, and you reach over the front row for the back one.']):
    ax.set_aspect('equal'); ax.axis('off'); ax.set_xlim(-10, 910); ax.set_ylim(-300, 78); fill(ax, box(0, -270, 900, 45), '#FFFFFF', '#B9B2A8', 1.2, 0); fill(ax, rrect(250, -250, 610, -10, 60) if ax is axs[0] else rrect(380, -250, 780, -10, 60), '#E9EEF1', '#B9C4CB', 1.2, 1); fill(ax, Point(430 if ax is axs[0] else 580, 14).buffer(13), '#CDD5DA', '#B9C4CB', 1, 1)
    ax.text(0, 74, ti, fontproperties=fp(19), color=INK, va='bottom'); ax.text(0, 54, sub, fontproperties=fp(12.5), color='#6A625B', va='bottom'); ax.text(430 if ax is axs[0] else 580, -130, 'basin, 360 wide' if ax is axs[0] else 'basin, 400 wide', fontproperties=fp(12), color='#8FA0AA', ha='center')
def draw(ax, u, dx, dy, k=9.5):
    W, at, P = U[u]; q = lambda g: aff.translate(g, dx, dy); fill(ax, q(bath.outline(W)), W_); tr = max(Polygon(p) for p in [[(0, 0), (1, 0), (0, 1)]]) if 0 else None
    fr = bath.outline(W).buffer(-3.7).intersection(box(-9, -90, 999, (at.get('yfB') or at['yf']-6)-3)); fill(ax, q(fr), D_, D_, .5, 3)
    for g, n, o in things(u, at):
        fill(ax, q(g), T_, INK, .8, 4); c = q(g).centroid if o is None else Point(o[0]+dx, o[1]+dy)
        if n: ax.text(c.x, c.y, n, fontproperties=fp(k), color=INK, ha='center', va='center', zorder=6, linespacing=.9)
draw(axs[0], 'teeth', 30, 0); draw(axs[0], 'shave', 636, 0)
# B: the same footprints packed in two rows, 320 x 200
ax = axs[1]; fill(ax, rrect(28, -160, 348, 40, 40), W_); fill(ax, rrect(33, -155, 343, -112, 34) if 0 else rrect(33, -155, 343, -20, 36).intersection(box(0, -200, 400, -113)), D_, D_, .5, 3)
for g, n, o in [(stadium(90, -78, 100, 55), 'Hand soap', None), (Point(186, -72).buffer(37), 'Mouthwash', None), (Point(252, -76).buffer(20), 'Tooth-\npaste', None), (box(285, -106, 335, -93), 'Floss', None), (box(292, -84, 306, -67), 'Clippers', (311, -60)), (box(316, -84, 330, -67), '', None), (Point(66, 2).buffer(26.5), 'Shaving\ncream', None), (box(113, -4, 127, 10), 'Razor', (120, -13)), (box(150, 8, 176, 19), 'Straight\nrazor', (163, -6)), (box(204, -8, 208, 22), 'Comb', (206, -17)), (Point(248, 8).buffer(10), 'Toothbrush', (265, -13)), (Point(282, 8).buffer(10), '', None)]:
    fill(ax, g, T_, INK, .8, 4); c = g.centroid if o is None else Point(o); ax.text(c.x, c.y, n, fontproperties=fp(9), color=INK, ha='center', va='center', zorder=6, linespacing=.9)
plt.subplots_adjust(0.02, 0.01, .98, .96, hspace=.08); plt.savefig(sys.argv[1], dpi=130)
