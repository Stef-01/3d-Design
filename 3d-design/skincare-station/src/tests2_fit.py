"""Two-row station: slides every part in and out in the order of use, bottles as solid stand-ins. PASS = under 0.5 mm3 of plastic through plastic. tests2_fit.py [part 0|1]"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import station as st, station2 as s2
from manifold3d import Manifold
D, P = s2.build(); bad = 0; which = sys.argv[1] if len(sys.argv) > 1 else '01'
add = lambda a: Manifold.batch_boolean(list(a), st.m3.OpType.Add)
SM = [(x, D['ys'] if i == 0 else D['yb'], D['zb']) for i, x in enumerate(D['xb'])]+[(x, D['yf'], D['zf']) for x in D['xf']]; NB = len(s2.BACK); N = len(SM); names = s2.BACK+s2.FRONT+['Body cream']
bot = [add(s2.spray_bottle()).translate((SM[0][0], SM[0][1], SM[0][2]+s2.SPR['lift'])) if s2.SPRAY else add(st.small_bottle()).translate(SM[0])]+[add(st.small_bottle()).translate(p) for p in SM[1:]]+[add(st.big_bottle()).translate((D['xB'], D['yB'], D['zB']))]
cr, bf, bb, tr, gr = (P[k] for k in ('cradle', 'bar_front', 'bar_back', 'tray', 'grid'))
def slide(name, fixed, mov, d, reach, limit=.5):
    global bad; ts = np.r_[0, .3, .6, 1, 1.5, 2, 3, 4, 5, 6.5, np.arange(8, reach, 3)]; w = [(round(sum((f ^ mov.translate(tuple(np.array(d)*t))).volume() for f in fixed), 2), t) for t in ts]; m = max(w); ok = m[0] <= limit; bad += not ok
    print('PASS' if ok else 'FAIL', name, '' if ok else f'worst {m[0]} mm3 at {m[1]:.1f} out; catches at {[(float(t), float(v)) for v, t in w if v > limit][:10]}', flush=True)
def nohook(b, w):
    d0 = D['f0'] if w == 'f' else D['b0']
    for h in s2.arms(w): x = h[1]; b = b-st.mk(st.box(*((-1e3, h[3]-5, x+.5, h[3]+6) if h[2] < 0 else (x-.5, h[3]-5, 1e3, h[3]+6))), d0-1, d0+13)
    return b
up = [b.translate((0, 0, .02)) for b in bot]
if '0' in which:
    slide('front bar comes out, all bottles in, back bar in', [cr, bb]+up, nohook(bf, 'f'), (0, -1, 0), 80)
    slide('back bar comes out, all bottles in, front bar in', [cr, bf]+up, nohook(bb, 'b'), (0, -1, 0), 70)
    for b, w, n in ((bf, 'f', 'front'), (bb, 'b', 'back')):
        for h in s2.arms(w): v = ((cr ^ b.translate((0, -1, 0))) ^ st.mk(st.box(*((-1e3, h[3]-9, h[1]+2, h[3]+9) if h[2] < 0 else (h[1]-2, h[3]-9, 1e3, h[3]+9))), 0, 400)).volume(); bad += v < 2; print('PASS' if v >= 2 else 'FAIL', f'{n} bar latch {"left" if h[2] < 0 else "right"} bites: {v:.1f} mm3')
    # the tray rises 25 mm inside the lip, then comes forwards under the pumps
    path = [(0, z) for z in (0, .3, 1, 3, 6, 10, 15, 20, 25)]+[(-y, 25+y*.25) for y in range(3, 130, 7)]; tg = tr+gr; m = max((round(sum((f ^ tg.translate((0, *p))).volume() for f in (cr, bf, up[N], up[NB])), 2), p) for p in path); bad += m[0] > .5
    print('PASS' if m[0] <= .5 else 'FAIL', 'tray with grid comes out with every bottle in place (up 25, then forwards)', m)
    slide('grid lifts out of the tray', [tr], gr, (0, 0, 1), 20)
    a, b = st.tub(); tb = (a+b).translate((*D['tub'], 8.1)); path = [(0, z) for z in (0, 2, 5, 10, 15, 20, 24)]+[(-y, 24+y*.5) for y in range(3, 90, 6)]; m = max((round(sum((f ^ tb.translate((0, *p))).volume() for f in (cr, bf, up[N], up[NB])), 2), p) for p in path); bad += m[0] > .5
    print('PASS' if m[0] <= .5 else 'FAIL', 'Vaseline tub: up 24 mm, then out to the front', m)
if '0' in which:
    q = s2.JAR; j = st.mk(st.Point(*D['jar']).buffer(q['d']/2), D['jz']+3, D['jz']+3+q['h']); slide("Kiehl's jar lifts straight out, nothing over it", [cr, bf, bb, P['jar_ring']]+up, j, (0, 0, 1), 200); slide('jar ring drops in and out', [cr], P['jar_ring'], (0, 0, 1), 60)
if '1' in which:
    for i, n in enumerate(names):                              # up clear of its cup, then out to the front; only its own bar is off
        keep = [cr]+([bf] if i < NB else [bb])+[u for j, u in enumerate(up) if j != i]; h = 95 if i < NB else 42; path = [(0, z) for z in np.r_[0, .3, 1, 2, 4, np.arange(7, h, 6), h]]+[(-y, h+y*.3) for y in range(3, 130, 7)]
        m = max((round(sum((f ^ up[i].translate((0, *p))).volume() for f in keep), 2), p) for p in path); bad += m[0] > .5; print('PASS' if m[0] <= .5 else 'FAIL', f'{n} comes out alone, all others in place', '' if m[0] <= .5 else m)
    if s2.SPRAY:                                               # taken out and put back with everything else, bars included, in place
        m = max((round(sum((f ^ up[0].translate((0, 0, float(t)))).volume() for f in [cr, bf, bb, P['spray_sleeve']]+up[1:]), 2), float(t)) for t in np.r_[0, .3, 1, 2, np.arange(4, 130, 6)]); bad += m[0] > .5; print('PASS' if m[0] <= .5 else 'FAIL', 'spray bottle lifts straight out with both bars locked', m)
        print('   spray riser in its pocket: overlap', round((P['spray_sleeve'] ^ cr).volume(), 2), 'mm3; body of the spray stands', round(SM[0][2]+s2.SPR['lift']+s2.SPR['body']-D['b1'], 1), 'mm above the bar; finger room to the toner pump', round(bot[0].min_gap(bot[1], 60), 1), 'mm')
    def free(m, d):
        for t in np.arange(0, 40, .1):
            if sum((f ^ m.translate(tuple(np.array(d)*t))).volume() for f in (cr, bf, bb)) > .3: return round(float(t), 1)
        return None
    for i in range(int(s2.SPRAY), N+1): r = {k: free(up[i], v) for k, v in dict(up=(0, 0, 1), forward=(0, -1, 0), sideways=(1, 0, 0), back=(0, 1, 0)).items()}; bad += any(v is None or v > 3 for v in r.values()); print('PASS' if all(v is not None and v <= 3 for v in r.values()) else 'FAIL', names[i], 'locked in, can move only', r)
    for m, w, d0 in ((bf, 'f', D['f0']), (bb, 'b', D['b0'])):       # play of a locked bar: tip its front edge up or down until it touches
        core = nohook(m, w); y = 20 if w == 'f' else 60
        for sg, n in ((-1, 'up'), (1, 'down')):
            best = 0
            for a in np.arange(.1, 4, .1):
                if min((cr ^ core.translate((0, -yy, -d0)).rotate((sg*a, 0, 0)).translate((0, yy, d0+dz))).volume() for yy in (y-25, y, y+10) for dz in (-.1, 0, .15)) > .3: break
                best = a
            mm = np.radians(best)*55; bad += mm > 1.5; print('PASS' if mm <= 1.5 else 'FAIL', f'locked {"front" if w == "f" else "back"} bar tips {n} {best:.1f} degrees, {mm:.1f} mm at its front edge')
    for i, (m, B, y) in enumerate([(st.small_bottle(st.SMALL['travel'])[2].translate(SM[1]), st.SMALL, D['yb']), (st.small_bottle(st.SMALL['travel'])[2].translate(SM[NB]), st.SMALL, D['yf']), (st.big_bottle(st.BIG['travel'])[2].translate((D['xB'], D['yB'], D['zB'])), st.BIG, D['yB'])]):
        j = (1, NB, N)[i]; g = min(f.min_gap(m, 40) for f in (cr, bf, bb)); o = min(u.min_gap(m, 60) for k, u in enumerate(bot) if k != j); bad += min(g, o) < 5; print('PASS' if min(g, o) >= 5 else 'FAIL', names[j], f'pressed: nearest plastic {g:.1f} mm, nearest other bottle {o:.1f} mm, nozzle over y {y-B["tip"]:.1f}')
    for n, tgt in zip('abcdefg', [bb]*NB+[bf]*(N+1-NB)+[cr]*2): s_ = P['strip_'+n]; print(f'   name strip {n}: overlap {(s_ ^ tgt).volume():.2f} mm3 (click bumps), pulled 1 mm {(s_.translate((0, -1, 0)) ^ tgt).volume():.1f}')
print('part', which, 'ALL PASS' if not bad else f'{bad} FAILED')
