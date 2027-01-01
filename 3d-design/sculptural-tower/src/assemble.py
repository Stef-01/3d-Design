"""Writes every placed part of an n-level tower as STL plus scene.json for the renderer. assemble.py OUT N [cut]   cut = quarter removed to show the water path"""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from parts import *
def placed(n, lamp=False):
    """[(name, group, solid, explode height)] with z = 0 at the table"""
    z0 = T['H']+T['lid']; L = [('tank', 'tank', tank(), 0), ('tank_name', 'name', tank_name(), 0)]; up = lambda m, a, z: m.rotate((0, 0, a)).translate((0, 0, z))
    L += [('tank_lid', 'body', tank_lid().translate((0, 0, z0)), 1), ('hatch', 'body', hatch().translate((0, 0, z0)), 2)]
    t = tier().simplify(.02); bk = basket(); co = collar()
    for i in range(n):
        a = LROT+60*i; z = z0+i*H; L.append((f'tier{i+1}', 'body', up(t, a, z), 3+i))
        for q in (0, 120, 240): L.append((f'basket{i+1}_{q}', 'basket', up(pocket_frame(bk, q), a, z), 3+i))
    a = LROT+60*n; z = z0+n*H; L += [('crown', 'body', up(crown().simplify(.02), a, z), 3+n), ('shower', 'body', up(shower(), a, z), 5.8+n), ('cap', 'body', up(cap(), a, z), 6.5+n), ('top_lid', 'body', up(top_lid(lamp), a+60, z+H), 7.0+n)]
    return L
def sites(n): return [dict(az=(LROT+60*i+q) % 360, z=T['H']+T['lid']+i*H+P['pz'], r=P['pc'], level=i) for i in range(n) for q in (0, 120, 240)]
if __name__ == '__main__':
    out, n = sys.argv[1], int(sys.argv[2]); cut = 'cut' in sys.argv; os.makedirs(out, exist_ok=True); sc = []
    zt = T['H']+T['lid']+n*H; pump = box(155, 100, 100, (0, 0, T['floor']+50))+cyl(12, 20, T['floor']+100); L = placed(n, 'lamp' in sys.argv)
    pipe = tube(10.7, 8.65, zt+D['bot']+D['hub_h']-(T['floor']+112), T['floor']+112, 48)+tube(13.5, 10.6, 30, T['floor']+100, 48)
    if cut:
        ca = float(os.environ.get('CUTA', LROT)); w = M.extrude(CS([[(0, 0), (900, 0), (900, 900*1.), (0, 900)]]), 3000).translate((0, 0, -500)).rotate((0, 0, ca-0.))
        L = [(a, b, m if a.startswith('basket') and False else m-w, e) for a, b, m, e in L]
    L += [('pump', 'pump', pump, 0), ('pipe', 'pipe', pipe, 0)]
    for a, g, m, e in L:
        if m.is_empty(): continue
        tm(m).export(f'{out}/{a}.stl'); sc.append(dict(name=a, group=g, level=e))
    json.dump(dict(parts=sc, sites=sites(n), n=n, H=H, z0=T['H']+T['lid'], zt=zt, top=zt+H+CAP), open(f'{out}/scene.json', 'w'))
    if cut:           # water in the tank and the falling streams, for the cutaway picture
        z0 = T['H']+T['lid']; wt = rsq(T['L']-2*T['wall']-.6, T['R']-T['wall']).extrude(FULL).translate((0, 0, T['floor']+.1))-w-box(156, 101, 121, (0, 0, T['floor']+60)); tm(wt).export(f'{out}/water.stl'); S_ = []; rot = radians(LROT+60*n)
        for x, y in hole_xy():
            X, Y = x*cos(rot)-y*sin(rot), x*sin(rot)+y*cos(rot); az = degrees(np.arctan2(Y, X)) % 360
            if (az-ca) % 360 < 90: continue
            lv = [i for i in range(n) if any(abs(((LROT+60*i+q)-az+180) % 360-180) < 26 for q in (0, 120, 240))]; top = max(lv) if lv else None; r = np.hypot(X, Y)
            S_.append((X, Y, zt+D['bot'], z0+top*H+P['pz']-(P['pc']-r)+30 if top is not None else T['floor']+FULL)); last = top
            if top is not None:
                if top >= 2: S_.append((X*1.06, Y*1.06, z0+top*H+P['pz']-62, z0+(top-2)*H+P['pz']-(P['pc']-r)+30)); last = top-2
                S_.append((X*1.06, Y*1.06, z0+last*H+P['pz']-62, T['floor']+FULL))
        json.dump(S_, open(f'{out}/streams.json', 'w'))
