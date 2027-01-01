"""The whole shower station as ONE Bambu Studio project for the A2L, on the fewest plates that print well.  python one_file.py OUT.3mf
Plate 1 fit test, plate 2 everything brown, plate 3 everything white (the names are the only colour change)."""
import sys, os, json, zipfile, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, '/mnt/project-files/skills/3d-design/_check']
import plates as pl, a2l_project as a2, shower as sh
from shower import *
from shapely import affinity as A
STEP = np.array([330*1.2, 320*1.2]); TOWER = (278, 52)                      # Bambu Studio's own grid of plates; where the purge tower stands on plate 3
STRONG = dict(wall_loops=6, sparse_infill_density='25%', brim_type='no_brim')
def turn(ts, deg, x, y):
    """turn a group of meshes round the middle of its box and put that middle at x, y"""
    b = np.array([t.bounds for t in ts]); c = (b[:, 0].min(0)+b[:, 1].max(0))/2; a = np.radians(deg); R = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
    for t in ts: z = t.vertices[:, 2].copy(); t.vertices = (t.vertices-c) @ R.T+[x, y, 0]; t.vertices[:, 2] = z
    return ts
def shadow(ts):
    area = lambda q: np.sum(q[:, 0]*np.roll(q[:, 1], -1)-np.roll(q[:, 0], -1)*q[:, 1])
    return unary_union([unary_union([Polygon(q) for q in c if area(q) > 0]).difference(unary_union([Polygon(q) for q in c if area(q) < 0])) for c in map(sh_project, ts)])
def sh_project(t): return [q for q in Manifold(__import__('manifold3d').Mesh(np.asarray(t.vertices, np.float32), np.asarray(t.faces, np.uint32))).project().to_polygons() if len(q) > 2]
def layout():
    Q = sh.build(); T = pl.pieces(Q); W = lambda n, m, x, y, deg=0, up=None, **o: (n, [(pl.at([m], x, y, deg, up)[0], 1)], dict(brim_type='outer_only', brim_width=4, **o))
    fit = [W('Bottle rings', T['ring'], 100, 260), W('Shelf corner', T['corner'], 60, 170), W('Hook', T['hook'], 150, 160, 0, 'back'), W('Name bar end', T['bar_end'], 230, 190, 0, 'back'), W('Glue test piece', pl.GT(), 245, 70),
           *[W(f'Foot {i+1}', pl.FOOT, 70+18*i, 40) for i in range(6)], W('Arch groove', T['dock'], 130, 70, 0, 'back'), W('Arch arm', T['arm'], 190, 70, 0, 'front')]
    p = pl.at([Q['plate']], 0, 0, 0, 'back'); p[0].apply_translation([326.5-p[0].bounds[1][0], 3.5-p[0].bounds[0][1], 0])
    a = turn(pl.at([Q['arch']], 0, 0, 0, 'front'), 90, 0, 0); a[0].apply_translation([3.5-a[0].bounds[0][0], 316.5-a[0].bounds[1][1], 0])
    s = pl.at([Q['shelf']], 0, 0); b = turn(pl.at([Q['bar'], Q['letters']], 0, 0, 0, 'back'), 180, 0, 0); gap = 6.0; ps, pb = shadow(s), shadow(b); dx = 12.0; dy = 60.0
    while ps.distance(A.translate(pb, dx, dy-.25)) >= gap: dy -= .25
    for t in b: t.apply_translation([dx, dy, 0])
    hull_ = unary_union([ps, A.translate(pb, dx, dy)]).convex_hull; f = lambda d: min(330-np.subtract(*np.array(A.rotate(hull_, d).bounds)[[2, 0]]), 320-np.subtract(*np.array(A.rotate(hull_, d).bounds)[[3, 1]])); deg = max(np.arange(36, 50, .25), key=f)
    g = turn(s+b, deg, 165, 160); q = np.array([t.bounds for t in g]); [t.apply_translation([165-(q[:, 0, 0].min()+q[:, 1, 0].max())/2, 160-(q[:, 0, 1].min()+q[:, 1, 1].max())/2, 0]) for t in g]
    return [('1 Fit test - print first', fit), ('2 Wall plate and drying arch - brown', [('Wall plate', [(p[0], 2)], STRONG), ('Drying arch', [(a[0], 2)], STRONG)]),
            ('3 Shelf and name bar - white', [('Shelf', [(g[0], 1)], dict(sparse_infill_density='10%', brim_type='outer_only', brim_width=4)), ('Name bar', [(g[1], 1), (g[2], 2)], dict(sparse_infill_density='12%', brim_type='outer_only', brim_width=5))])]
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
    n = len(plates); S_ = a2.settings([pl.WHITE, pl.BROWN], pl.FIL, {**pl.BASE, 'brim_type': 'outer_only', 'brim_width': '5', 'wipe_tower_x': [str(TOWER[0])]*n, 'wipe_tower_y': [str(TOWER[1])]*n})
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', X+'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr('_rels/.rels', rels(['/3D/3dmodel.model'])); z.writestr('3D/_rels/3dmodel.model.rels', rels(['/'+f for f in files]))
        z.writestr('3D/3dmodel.model', X+f'<model unit="millimeter" xml:lang="en-US" {NS}><metadata name="Application">BambuStudio-{a2.VERSION}</metadata><metadata name="BambuStudio:3mfVersion">1</metadata><metadata name="Title">Shower station</metadata><resources>'+''.join(res)+'</resources><build p:UUID="2c7c17d8-22b5-4d84-8835-1976022ea369">'+''.join(bld)+'</build></model>')
        for f, x in files.items(): z.writestr(f, x)
        z.writestr('Metadata/model_settings.config', X+'<config>'+''.join(cfg)+''.join(plt)+'</config>'); z.writestr('Metadata/project_settings.config', json.dumps(S_, indent=1))
if __name__ == '__main__':
    L = layout(); write(sys.argv[1], L)
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as mp; fig, ax = mp.subplots(1, 3, figsize=(15, 5.6), facecolor='#F7F6F3'); C = {1: '#D9D4C9', 2: '#5B3526'}
    for a_, (n, items) in zip(ax, L):
        ob = [shadow([m for m, _ in ps]) for _, ps, _ in items]; u = unary_union(ob); print(n, 'edge margin', np.round([u.bounds[0], u.bounds[1], 330-u.bounds[2], 320-u.bounds[3]], 1), 'closest pair %.1f mm' % min(p.distance(q) for i, p in enumerate(ob) for q in ob[:i]))
        a_.add_patch(mp.Rectangle((0, 0), 330, 320, fc='white', ec='#999', lw=1)); a_.set_title(n, fontsize=13, pad=10); a_.set_aspect('equal'); a_.axis('off'); a_.set_xlim(-6, 336); a_.set_ylim(-6, 326)
        for p, (lab, ps, _) in zip(ob, items):
            for g in getattr(p, 'geoms', [p]): a_.fill(*g.exterior.xy, fc=C[ps[0][1]], ec='#444', lw=.6); [a_.fill(*h.xy, fc='white', ec='#444', lw=.6) for h in g.interiors if Polygon(h).area > 60]
            if n[0] != '1': w = max(getattr(p, 'geoms', [p]), key=lambda g: g.area).representative_point(); a_.annotate(lab, dict([('Drying arch', (120, 277)), ('Wall plate', (170, 60))]).get(lab, (w.x, w.y)), ha='center', va='center', fontsize=11, rotation=0 if n[0] == '2' else 41, color='white' if lab == 'Wall plate' else '#333')
    if len(sys.argv) > 2: fig.tight_layout(); fig.savefig(sys.argv[2], dpi=110)
