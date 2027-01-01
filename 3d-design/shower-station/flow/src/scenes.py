"""Pictures of the two concepts.  python scenes.py WORKDIR wave|line"""
import sys, json; from flow import *; import trimesh
W_, which = sys.argv[1], sys.argv[2]; C = __import__(which); Q = C.build(); os.makedirs(W_, exist_ok=True)
def put(n, m, mat, d=(0, 0, 0), sharp=32): f = f'{W_}/{which}_{n}.stl'; (m if isinstance(m, trimesh.Trimesh) else st.tm(m.translate(d))).export(f); return dict(stl=f, mat=mat, sharp=sharp)
def bottles(press=None):
    r = []; col = dict(Shampoo='#6B2636', Conditioner='#E3B9B6')
    for n, k, x, y, z, *_ in C.W:
        for q, m, c in zip('bch', bottle(k, press == n), dict(big=(col.get(n),)*3, med=('#F3F3F2', '#A3161C', '#F1F1EF'), small=('#FFFFFF', '#F7F7F5', '#F7F7F5'))[k]): r.append(put(f'{n[:4]}{q}{press}', m, c+('|clear' if k == 'small' and q == 'b' else '|gloss'), (x, y, z)))
        if k == 'small': r.append(put('lot', st.lathe([(z_+1.5 if z_ == 0 else z_, rr-1.2) for z_, rr in st.SMALL['prof'] if z_ < 75]+[(70, 18.3)]), '#E9EFE6|lotion', (x, y, z)))
    return r
def tools():
    A = U(list(Q.values())); hb_, bb_ = U(list(hair_brush())), U(list(body_brush()))
    b, t = hair_brush(); x, z = C.HOOK['hair']; y = C.HY['hair']; z += settle(A, hb_, x, y, z-68); r = [put('hb', b, '#E7E1D6|gloss', (x, y, z-68)), put('ht', t, '#C9A48A|floor', (x, y, z-68))]
    x, z = C.HOOK['body']; m, d = body_brush(); y = C.HY['body']+3; z += settle(A, bb_, x, y-3, z+7); return r+[put('bb', m, '#7D8F86|floor', (x, y-3, z+7)), put('bd', d, '#7D8F86|floor', (x, y-3, z+7))]
def write(n, p, cam, res): json.dump(dict(parts=p, cam=cam, floor=None, tiles=.01, tx=150, tz=40, res=res), open(f'{W_}/{which}_{n}.json', 'w'))
S0 = [put(k, m, C.COL[k]+'|print') for k, m in Q.items()]; mt = [put('mitt', mitt(*C.MITT[0], **C.MITT[1]), '#B9A7CF|floor', sharp=60)]
F = S0+bottles()+tools()
def use():
    if which in ('wave', 'dune', 'ledge'): return F+[put('mitt_up', mitt(*C.MITT[0], **C.MITT[1]).apply_translation(C.MOVE['mitt']), '#B9A7CF|floor', sharp=60)]
    n, d = C.MOVE['tray']; i = [w[0] for w in C.W].index(n); _, k, x, y, z = C.W[i]; ms = Q['trays'].decompose(); far = lambda m: abs(np.mean(m.bounding_box()[0::3])-x)+abs(m.bounding_box()[2]-z); T_ = min(ms, key=far); L_ = [m for m in Q['names'].decompose() if (m.translate(d) ^ mk(box(x-60+d[0], -300, x+60+d[0], 0), z+d[2]-10, z+d[2]+40)).volume() > .01 and abs(np.mean(m.bounding_box()[0::3])-x) < 34 and z-5 < m.bounding_box()[2] < z+22]
    mv = U([T_]); rest = U([m for m in ms if m is not T_]); lr = U([m for m in Q['names'].decompose() if not any(np.allclose(m.bounding_box(), q.bounding_box()) for q in L_)]); disc = lambda zz: U([M.cylinder(.6, 4.0).translate((x+a, y+6, zz)) for a in (-22, 22)])
    r = [put('ribbon2', Q['ribbon'], C.COL['ribbon']+'|print'), put('rest', rest, C.COL['trays']+'|print'), put('lr', lr, C.COL['names']+'|print'), put('mv', mv, C.COL['trays']+'|print', d), put('ml', U(L_), C.COL['names']+'|print', d)]
    for a, *_ in [(0,)]:
        for w in C.W:
            e = d if w[0] == n else (0, 0, 0); col = dict(Shampoo='#6B2636', Conditioner='#E3B9B6')
            for q, m, c_ in zip('bch', bottle(w[1]), dict(big=(col.get(w[0]),)*3, med=('#F3F3F2', '#A3161C', '#F1F1EF'), small=('#E9EFE6', '#F7F7F5', '#F7F7F5'))[w[1]]): r.append(put(f'u{w[0][:4]}{q}', m, c_+'|gloss', (w[2]+e[0], w[3]+e[1], w[4]+e[2])))
    return r+tools()+mt
for n, (what, cam, res) in C.VIEWS.items(): write(n, use() if what == 'use' else dict(full=F+mt, bare=S0, nomitt=F)[what], cam, res)
