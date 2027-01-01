"""Both bathroom units as ONE Bambu Studio project for the A2L, on the fewest plates that print well.  one_file.py OUT.3mf [LAYOUT.png]
Plate 1 fit test and grids (all dark brown), plate 2 bases, teeth tray and teeth draining board (white), plate 3 both holders with their names, shaving tray and draining board."""
import sys, os, json, zipfile, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, '/mnt/project-files/skills/3d-design/_check']
import bath, a2l_project as a2
from shapes import *
STEP = np.array([330*1.2, 320*1.2]); TOWER = (30, 195); C = bath.C                # Bambu Studio's own grid of plates; where the purge tower stands on plate 3
WHITE, BROWN = '#FFFFFF', '#4F2C1D'; FIL = 'Bambu PETG Basic @BBL A2L 0.4 nozzle'
BASE = dict(enable_support='0', brim_type='no_brim', wall_loops='3', sparse_infill_pattern='grid', sparse_infill_density='15%', seam_position='back')
def put(ms, x, y, deg=0):
    """turn parts that belong together, drop them to the plate, left front corner of their box at x, y"""
    ts = [tm(m.rotate((0, 0, deg))) for m in ms]; b = np.array([t.bounds for t in ts]); lo = b[:, 0].min(0)
    for t in ts: t.apply_translation([x-lo[0], y-lo[1], -lo[2]])
    return ts
def shadow(ts):
    area = lambda q: np.sum(q[:, 0]*np.roll(q[:, 1], -1)-np.roll(q[:, 0], -1)*q[:, 1])
    return unary_union([unary_union([Polygon(q) for q in c if area(q) > 0]).difference(unary_union([Polygon(q) for q in c if area(q) < 0])) for c in map(sh_project, ts)])
def sh_project(t): return [q for q in Manifold(__import__('manifold3d').Mesh(np.asarray(t.vertices, np.float32), np.asarray(t.faces, np.uint32))).project().to_polygons() if len(q) > 2]
def rings(P, x1=999):
    """7 mm slice of 2.4 mm walls round every pocket, tied together, so all ten things can be tried before anything big is printed"""
    s = unary_union([Polygon(p) for p in (P['holder'].slice(C['mid']-12).to_polygons())]).convex_hull; H = P['holder']; sec = H.slice(C['mid']-12); area = lambda q: np.sum(q[:, 0]*np.roll(q[:, 1], -1)-np.roll(q[:, 0], -1)*q[:, 1]); pol = sec.to_polygons()
    solid = unary_union([Polygon(q) for q in pol if area(q) > 0]).difference(unary_union([Polygon(q) for q in pol if area(q) < 0])); holes = solid.buffer(5, join_style=2).buffer(-5, join_style=2); holes = unary_union([Polygon(g.exterior) for g in getattr(holes, 'geoms', [holes])]).difference(solid).buffer(-.4).buffer(.4)
    b = s.bounds; tie = unary_union([box(b[0]+2, y-1.2, b[2]-2, y+1.2) for y in (-26, 20)]).intersection(s); return mk(holes.buffer(2.4).union(tie).intersection(s).difference(holes).intersection(box(-99, -99, x1, 99)), 0, 7)
def seat(P, x0, x1, z0=None, z1=None):
    """the real thing from 24 mm below the rim to 17 above it: groove, lean and all"""
    return P['holder'] ^ mk(box(x0, -99, x1, 60), z0 or C['mid']-24, z1 or C['mid']+17)
def cup(P, x, q, t=2.6, z0=C['mid']-20, z1=C['mid']+10):
    """a leaning pocket as a 2.6 mm shell with its real lean, for big seats"""
    m = mk(q.buffer(t), 0, 200).transform(np.array([[1, 0, 0, x], [0, 1, bath.TL, bath.yb(0)], [0, 0, 1, 0]], float))-mk(q, -1, 201).transform(np.array([[1, 0, 0, x], [0, 1, bath.TL, bath.yb(0)], [0, 0, 1, 0]], float)); return m ^ mk(box(x-99, -99, x+99, 99), z0, z1)
def layout():
    U = {u: f() for u, f in bath.UNITS.items()}; (_, at, T), (_, as_, S) = U['teeth'], U['shave']; W, K = 1, 2; w = lambda n, m, x, y, deg=0, c=W, **o: (n, [(put([m], x, y, deg)[0], c)], o); low = dict(layer_height='0.24'); lt = dict(sparse_infill_density='10%', sparse_infill_pattern='lightning')
    p1 = [w('Fit test: brush, floss and toothpaste seats', seat(T, at['brush'][-1]-10.2, at['paste']+24), 20, 220, 0, K, **lt), w('Fit test: comb seat with its spring', seat(S, as_['comb']-9, as_['comb']+9, C['ridge'], C['ridge']+46), 130, 220, 0, K, **lt), w('Fit test: Mach3 seat', seat(S, as_['razor']-12, as_['razor']+12), 160, 220, 0, K, **lt), w('Fit test: gel can seat', cup(S, as_['can'], bath.can_plan(bath.ITEMS['can']['big'])), 200, 225, 0, K), w('Fit test: hand soap, clippers, straight razor (mouthwash is the same as hand soap)', rings(S, as_['blade']+10.5), 20, 122, 0, K), w('Grid, shaving unit', S['grid'], 20, 65, 0, K, sparse_infill_density='25%'), w('Grid, teeth unit', T['grid'], 20, 10, 0, K, sparse_infill_density='25%')]
    p2 = [w('Base, shaving unit', S['base'], 2.5, 2.5, 0, **low), w('Base, teeth unit', T['base'], 2.5, 130, 90, **low), w('Draining board, teeth unit', T['board'], 132, 133, 90, sparse_infill_density='20%', **low), w('Tray, teeth unit', T['tray'], 228, 136, 90, **low)]
    hold = lambda n, P, x, y: (n, list(zip(put([P['holder'], P['ink']], x, y), (W, K))), lt)
    p3 = [w('Draining board, shaving unit', S['board'], 25, 3, sparse_infill_density='20%'), hold('Holder, shaving unit', S, 25, 98), hold('Holder, teeth unit', T, 118, 183), w('Tray, shaving unit', S['tray'], 25, 270)]
    return [('1 Print first: fit test and grids', p1), ('2 Bases and teeth tray', p2), ('3 Holders with names, shaving tray', p3)]
def write(path, plates):
    X, NS, rels = a2.X, a2.NS, a2.rels; res, bld, cfg, files, plt = [], [], [], {}, []; cols = int(np.ceil(np.sqrt(len(plates)))); N = sum(len(p) for _, p in plates); i = 0; num = lambda a, t: '\n'.join(t % tuple(q) for q in a)
    for k, (name, items) in enumerate(plates):
        off = np.array([k % cols*STEP[0], -(k//cols)*STEP[1], 0]); ins = []
        for label, ps, o in items:
            i += 1; nid = N+i; b = np.vstack([m.bounds for m, _ in ps]); c = (b.min(0)+b.max(0))/2; f = f'3D/Objects/object_{nid}.model'; ids = [10000*i+j for j in range(1, len(ps)+1)]; md = ''.join(f'<metadata key="{a}" value="{v}"/>' for a, v in o.items())
            files[f] = X+f'<model unit="millimeter" xml:lang="en-US" {NS}><metadata name="BambuStudio:3mfVersion">1</metadata><resources>'+''.join(f'<object id="{j}" p:UUID="{j:08d}-81cb-4c03-9d28-80fed5dfa1dc" type="model"><mesh><vertices>'+num(m.vertices-c, '<vertex x="%.5f" y="%.5f" z="%.5f"/>')+'</vertices><triangles>'+num(m.faces, '<triangle v1="%d" v2="%d" v3="%d"/>')+'</triangles></mesh></object>' for j, (m, _) in zip(ids, ps))+'</resources><build/></model>'
            res.append(f'<object id="{nid}" p:UUID="{nid:08d}-61cb-4c03-9d28-80fed5dfa1dc" type="model"><components>'+''.join(f'<component p:path="/{f}" objectid="{j}" p:UUID="{j:08d}-b206-40ff-9872-83e8017abed1" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>' for j in ids)+'</components></object>'); cc = c+off
            bld.append(f'<item objectid="{nid}" p:UUID="{nid:08d}-b1ec-4553-aec9-835e5b724bb4" transform="1 0 0 0 1 0 0 0 1 {cc[0]:.4f} {cc[1]:.4f} {cc[2]:.4f}" printable="1"/>')
            cfg.append(f'<object id="{nid}"><metadata key="name" value="{label}"/><metadata key="extruder" value="{ps[0][1]}"/>{md}'+''.join(f'<part id="{j}" subtype="normal_part"><metadata key="name" value="{label if j == ids[0] else "Names"}"/><metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/><metadata key="extruder" value="{q}"/></part>' for j, (_, q) in zip(ids, ps))+'</object>')
            ins.append(f'<model_instance><metadata key="object_id" value="{nid}"/><metadata key="instance_id" value="0"/><metadata key="identify_id" value="{1000+i}"/></model_instance>')
        plt.append(f'<plate><metadata key="plater_id" value="{k+1}"/><metadata key="plater_name" value="{name}"/><metadata key="locked" value="false"/>'+''.join(ins)+'</plate>')
    n = len(plates); S_ = a2.settings([WHITE, BROWN], FIL, {**BASE, 'wipe_tower_x': [str(TOWER[0])]*n, 'wipe_tower_y': [str(TOWER[1])]*n})
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', X+'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr('_rels/.rels', rels(['/3D/3dmodel.model'])); z.writestr('3D/_rels/3dmodel.model.rels', rels(['/'+f for f in files]))
        z.writestr('3D/3dmodel.model', X+f'<model unit="millimeter" xml:lang="en-US" {NS}><metadata name="Application">BambuStudio-{a2.VERSION}</metadata><metadata name="BambuStudio:3mfVersion">1</metadata><metadata name="Title">Bathroom station</metadata><resources>'+''.join(res)+'</resources><build p:UUID="2c7c17d8-22b5-4d84-8835-1976022ea369">'+''.join(bld)+'</build></model>')
        for f, x in files.items(): z.writestr(f, x)
        z.writestr('Metadata/model_settings.config', X+'<config>'+''.join(cfg)+''.join(plt)+'</config>'); z.writestr('Metadata/project_settings.config', json.dumps(S_, indent=1))
if __name__ == '__main__':
    L = layout(); write(sys.argv[1], L)
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as mp; fig, ax = mp.subplots(1, len(L), figsize=(5*len(L), 5.6), facecolor='#F7F6F3'); col = {1: '#D9D4C9', 2: '#5B3526'}
    for a_, (n, items) in zip(ax, L):
        ob = [shadow([m for m, _ in ps]) for _, ps, _ in items]; u = unary_union(ob); print(n, 'edge margin', np.round([u.bounds[0], u.bounds[1], 330-u.bounds[2], 320-u.bounds[3]], 1), 'closest pair %.1f mm' % min(p.distance(q) for i, p in enumerate(ob) for q in ob[:i]))
        a_.add_patch(mp.Rectangle((0, 0), 330, 320, fc='white', ec='#999', lw=1)); a_.set_title(n, fontsize=13, pad=10); a_.set_aspect('equal'); a_.axis('off'); a_.set_xlim(-6, 336); a_.set_ylim(-6, 326)
        for p, (lab, ps, _) in zip(ob, items):
            for g in getattr(p, 'geoms', [p]): a_.fill(*g.exterior.xy, fc=col[ps[0][1]], ec='#444', lw=.6); [a_.fill(*h.xy, fc='white', ec='#444', lw=.6) for h in g.interiors if Polygon(h).area > 60]
    if len(sys.argv) > 2: fig.tight_layout(); fig.savefig(sys.argv[2], dpi=90)
