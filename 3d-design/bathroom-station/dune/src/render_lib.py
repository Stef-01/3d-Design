import dune as d; from flow import *; I_ = bath.ITEMS
def clip(k):
    b = I_['clip'][k]; L, w = b['L'], b['W']*.72; a = lambda z0, z1, x0, x1, ww: dome(rrect(x0, -ww/2, x1, ww/2, 3, 16), z0, z1, .5, 2); return [(a(0, 2, 0, L, w)+a(4.6, 6.6, 0, L, w)+mk(box(0, -w/2, 4, w/2), 0, 6.6)+Manifold.cylinder(9, 2.2).translate((9, 0, 0)), '#C9CED2|gloss'), (a(8.4, 10.2, 5, L-4, w*.8), '#AEB5BA|gloss')]
RZ = d.REST-104.9+.3
def things_in(u, H):
    s = things; X = d.X_; ZM = d.ZM; spin = lambda L, r: [(m.rotate((0, 0, r)), c) for m, c in L]; mv = lambda L, q: [(m.translate(tuple(float(k) for k in q)), c) for m, c in L]; TIP = lambda L, x, y, z: s.settle(L, x, z, H, y)
    if u == 'shave':
        o = dict(soap=mv(s.soap(), (X['soap'], 1, ZM)), can=TIP(s.can(), X['can'], -14, ZM), razor=mv(spin(s.gillette(), 180), (X['razor'], 19.2, RZ)), comb=TIP(spin(s.comb(4.0, 30), 90), X['comb'], 10, d.ZF+1.8), blade=TIP(s.straight(), X['blade'], 8, d.ZF+.2))
        for k, yy, xx in ((0, -14, 0), (1, -32.5, -5)): L = clip(k); b = add([m for m, _ in L]).bounding_box(); o[f'clip{k}'] = mv(L, (X['clips']+xx-(b[0]+b[3])/2, yy-(b[1]+b[4])/2, 27.6-b[2]))
        return o
    o = dict(mouth=mv(s.mouth(), (X['mouth'], 1, ZM)), paste=[(s.turn(m, 8, (X['paste'], 23.0-.3+4.2*d.TL, ZM)), c) for m, c in s.paste('full')], floss=[(s.turn(m, 8, (X['floss'], -27.0-8.7, 19.4)), c) for m, c in s.floss()])
    for k, (x, c) in enumerate(((X['br'][0], '#3E7CB1'), (X['br'][1], '#D9785F'))): o[f'brush{k}'] = TIP(s.brush(c), x, -10, ZM)
    return o
