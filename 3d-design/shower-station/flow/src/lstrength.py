"""Bends each loaded spot in its print direction (small-cube sums from the checklist's hold_push.py), and works out the glue.  python lstrength.py [word]
Limits: PETG Basic 39 MPa across the layers, 48 along (Bambu data sheet). The sums use 20 and 39, so x2 here is about x4 of the data sheet across the layers."""
import sys; from flow import *; import ledge as C; sys.path.insert(0, '/mnt/project-files/skills/3d-design/_check'); import hold_push as hp
from concurrent.futures import ProcessPoolExecutor
c = lambda m, x0, x1, y0, y1, z0, z1: max((m ^ mk(box(x0, y0, x1, y1), z0, z1)).decompose(), key=lambda q: q.volume()); hx, hz = C.HOOK['hair']; bx, bz = C.HOOK['body']; px, top = C.CH['x'], C.CH['hi']
CASES = {   # part, piece, held, pushes
 'hair scrubber peg, 100 N (10 kg) down at 60 mm': ('left', (hx-34, hx+34, -95, 1, -80, 10), 'ymax', [((hx, -60, hz), (0, 0, -100))]),
 'hair scrubber peg, 60 N sideways': ('left', (hx-34, hx+34, -95, 1, -80, 10), 'ymax', [((hx+7, -60, hz-7), (60, 0, 0))]),
 'body scrubber peg, 100 N down at 50 mm': ('right', (bx-30, bx+34, -95, 1, -80, 8), 'ymax', [((bx, -50, bz), (0, 0, -100))]),
 'front of the shampoo seat, 100 N pull outwards': ('left', (-58, 58, -95, -20, -30, 60), 'ymax', [((0, -77, 25), (0, -100, 0))]),
 'front of the body wash seat, 100 N pull outwards': ('right', (188, 272, -95, -20, -20, 65), 'ymax', [((230, -77, 35), (0, -100, 0))]),
 'mitt post, 50 N tug down on the top': ('post', None, [(px, -39, z, 9) for z in (32, 44, 56)], [((px, -40, top), (0, 0, -50))]),
 'mitt post, 30 N pull forward at the top': ('post', None, [(px, -39, z, 9) for z in (32, 44, 56)], [((px, -44, top-6), (0, -30, 0))]),
 'mitt post, 30 N push sideways at the top': ('post', None, [(px, -39, z, 9) for z in (32, 44, 56)], [((px+28, -40, top-34), (30, 0, 0))]),
 'socket of the post, the same 30 N forward': ('right', (px-48, 500, -95, 1, -40, 70), 'ymax', [((px, -45, 64), (0, -160, 0)), ((px, -33, 28), (0, 130, 0))]),
}
def run(k):
    part, cut, held, push = CASES[k]; m = C.build(1.5)[part]; m = c(m, *cut) if cut else m; f = lambda p: (p[0], p[2], -p[1]); t = st.tm(m.rotate((-90, 0, 0))); t.vertices = np.asarray(t.vertices)
    # after the turn: x stays, bed height = -y, and the old z runs along the bed
    s = 1 if abs(t.bounds[1][1]-m.bounding_box()[5]) < .01 else -1; f = lambda p: (p[0], s*p[2], -p[1]); hold = ['zmin'] if held == 'ymax' else ['%.2f,%.2f,%.2f' % f(h[:3])+f',{h[3]}' for h in held]
    r = hp.solve([t], hold, ['%.2f,%.2f,%.2f' % f(p)+'>'+'%.2f,%.2f,%.2f' % f(q) for p, q in push], E=1580, wall=1.26, infill=.10 if part != 'post' else .15, limit=(20, 39)); return k, r
if __name__ == '__main__':
    ks = [k for k in CASES if len(sys.argv) < 2 or sys.argv[1] in k]
    with ProcessPoolExecutor(2) as ex:
        for k, r in ex.map(run, ks): print(k, {a: (round(v, 1) if isinstance(v, float) else v) for a, v in r.items() if a in ('sf', 'layer', 'flat', 'moves', 'error', 'pitch')}, flush=True)
    kg = dict(shampoo=.58, conditioner=.58, body_wash=.50, cleanser=.13, hair_brush=.11, body_scrubber=.20, mitt=.12, left=.32, right=.30, post=.07); tot = sum(kg.values()); g = 9.81
    def glue(name, xs, kgs, extra=0, arm=0, w=10.0):
        S = [C.bead(x) for x in C.BEADS if xs[0] < x < xs[1] and C.bead(x)[1]-C.bead(x)[0] > 15]; A = sum(w*(b-a) for a, b in S); zc = sum(w*(b-a)*(a+b)/2 for a, b in S)/A; I = sum(w*(b-a)**3/12+w*(b-a)*((a+b)/2-zc)**2 for a, b in S); F = kgs*g+extra; Mo = kgs*g*48+extra*arm; t = Mo*(max(b for a, b in S)-zc)/I
        print(f'{name}: {F:.0f} N, {len(S)} beads, {A/100:.0f} cm2: slides at {F/A*1000:.1f} kPa, peels at {t*1000:.1f} kPa; with half the beads gone {2*F/A*1000:.0f} and {2*t*1000:.0f}')
    glue_all = True
    L = kg['shampoo']+kg['conditioner']+kg['hair_brush']+kg['left']; R = tot-L; print(f'all full and wet {tot:.2f} kg: left half {L:.2f}, right half {R:.2f}. Glue beads spread to 10 mm. Limits 7 kPa for years at rest, 138 for a short pull')
    glue('whole ledge at rest, halves glued together', (-99, 500), tot); glue('whole ledge, 6 kg press on a pump', (-99, 500), tot, 60, 85); glue('whole ledge, 20 kg grab on the front', (-99, 500), tot, 200, 86)
    glue('left half at rest', (-99, 185), L); glue('right half at rest', (185, 500), R); glue('left half, 6 kg press on a pump', (-99, 185), L, 60, 85); glue('right half, 6 kg press on a pump', (185, 500), R, 60, 85); glue('left half, 20 kg grab on the front', (-99, 185), L, 200, 86); glue('right half, 20 kg grab on the front', (185, 500), R, 200, 86)
