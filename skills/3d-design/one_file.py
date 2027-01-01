#!/usr/bin/env python3
"""One Bambu Studio file per design, for the A2L Combo, on as few plates as will print well (Stefan's rule, Dec 28 2026).
  one_file.py build OUT.3mf FIRST.3mf B.3mf C.3mf*2 ... [--first FIRST.3mf] [--keep B.3mf] [--names '1 Fit test|2 Base|...'] [--base B.3mf]
        puts every part of those files into one project and packs the plates again. *2 = print that file twice. --first = the fit test, alone on
        the first plates. --keep = leave that file's plates as they are laid out (plates printed one object at a time always stay as they are).
        Walls, infill, brim, supports and layer height that differ between the files stay with their own parts. --base = whose settings the rest follows
  one_file.py check FILE.3mf|FOLDER [--why '3: reason that plate stays on its own'] [--no-test 'reason'] [--no-slice] [--json OUT]
        opens it in Bambu Studio, slices every plate, and tries to fit the same parts on fewer. Exit 0 = PASS.
Parts share a plate when they have the same layer height and sharing adds no colour changes. A plate stays under 1.9 kg and keeps 5 mm between parts."""
import argparse, copy, glob, hashlib, json, math, os, re, subprocess, sys, tempfile, zipfile
import numpy as np
from lxml import etree
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from scipy.signal import fftconvolve
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, f'{HERE}/_check'); import a2l_project as a2l, bambu_flush
BED, STEP, GAP, EDGE, MAXG, ZR = (330, 320, 325), (396, 384), 5, 2, 1900, .2
CORE = '{http://schemas.microsoft.com/3dmanufacturing/core/2015/02}'; PF = set(json.load(open(f'{a2l.TPL}/per_filament_keys.json')))
FIL = PF | {'filament_settings_id', 'filament_ids', 'filament_colour', 'filament_type'}
SKIP = re.compile(r'^(filament_|flush_|wipe_tower|different_settings|inherits|version|name$|from$|print_settings_id|printer_|print_compatible|upward_|default_filament|curr_bed)')
# one value for the whole file: Bambu Studio has no place for these on a single part
WHOLE = re.compile(r'(acceleration|jerk|^travel_speed|^initial_layer_|^skirt|^print_sequence|^spiral_|prime_|^timelapse|^reduce_crossing|^max_travel|^resolution|arc_fitting|gcode|^filename|^standby|^ooze|^independent_support|_offset$|machine_|nozzle_|^retraction|^z_hop|exclude_object)')
def T4(s): m = np.eye(4); m[:3] = np.array(s.split(), float).reshape(4, 3).T if s else m[:3]; return m
def rot(a): c, s = round(math.cos(math.radians(a)), 12), round(math.sin(math.radians(a)), 12); m = np.eye(4); m[:2, :2] = [[c, -s], [s, c]]; return m
def meta(e): return {m.get('key'): m.get('value') for m in e.findall('metadata')}
class Part:                                          # one object as it sits on its plate, with everything Bambu Studio keeps about it
    pass
def read(path):
    """-> parts, settings (or None), plates [(name, extra plate settings)]"""
    z = zipfile.ZipFile(path); names = set(z.namelist()); cache = {}; base = os.path.basename(path)
    def objs(p):
        if p not in cache: cache[p] = {o.get('id'): o for o in etree.fromstring(z.read(p), etree.XMLParser(huge_tree=True, resolve_entities=False, no_network=True)).iter(CORE + 'object')}
        return cache[p]
    root = etree.fromstring(z.read('3D/3dmodel.model'), etree.XMLParser(huge_tree=True, resolve_entities=False, no_network=True)); cache['3D/3dmodel.model'] = {o.get('id'): o for o in root.iter(CORE + 'object')}
    cfg = etree.fromstring(z.read('Metadata/model_settings.config')) if 'Metadata/model_settings.config' in names else etree.Element('config')
    conf = {o.get('id'): o for o in cfg.findall('object')}; pl = cfg.findall('plate'); cols = max(1, math.ceil(math.sqrt(len(pl)))); where = {}; plates = []
    for i, q in enumerate(pl or [etree.Element('plate')]):
        m = meta(q); plates.append((m.get('plater_name') or '', {k: v for k, v in m.items() if k not in ('plater_id', 'plater_name', 'locked', 'filament_maps', 'filament_volume_maps') and not k.endswith('_file')}))
        for e in q.findall('model_instance'): d = meta(e); where[d['object_id'], int(d.get('instance_id', 0))] = i
    def meshes(p, oid, T):                           # -> [(mesh element, transform, id in that file)]
        o = objs(p)[oid]; me = o.find(CORE + 'mesh')
        if me is not None: return [(me, T, oid)]
        return [x for c in o.iter(CORE + 'component') for x in meshes((next((c.get(k) for k in c.keys() if k.endswith('}path')), None) or p).lstrip('/'), c.get('objectid'), T @ T4(c.get('transform')))]
    out, seen = [], {}; S = json.loads(z.read('Metadata/project_settings.config')) if 'Metadata/project_settings.config' in names else None
    for it in root.iter(CORE + 'item'):
        oid = it.get('objectid'); k = seen[oid] = seen.get(oid, -1) + 1
        if it.get('printable') == '0': continue
        i = where.get((oid, k)) if pl else 0; q = Part(); q.src, q.plate, q.loose = base, i, i is None; i = i or 0
        off = np.eye(4); off[:2, 3] = -(i % cols) * STEP[0], (i // cols) * STEP[1]; q.T = off @ T4(it.get('transform')); c = conf.get(oid, etree.Element('object')); q.obj = meta(c); q.name = q.obj.pop('name', '') or base[:-4]; q.name = q.name if not re.fullmatch(r'(item|part|object|badge|merged|\W)*[\s_\d]*', q.name, re.I) else re.sub(r'^\W*\d+[a-z]?[\s_]+|_?(print_(first|this_first|\d+x)|A2L)', '', base[:-4]).replace('_', ' ').strip(); ex = q.obj.pop('extruder', '1')
        pc = {e.get('id'): e for e in c.findall('part')}; q.bits = []
        for n, (me, T, mid) in enumerate(meshes('3D/3dmodel.model', oid, np.eye(4))):
            e = pc.get(mid) if mid in pc else (c.findall('part')[n] if n < len(pc) else None); md = meta(e) if e is not None else {}; s = md.pop('extruder', ex); s = int(s if s not in ('0', '') else ex if ex not in ('0', '') else 1); md.pop('matrix', None)
            V = np.array([[float(v.get(a)) for a in 'xyz'] for v in me.find(CORE + 'vertices')]); tri = me.find(CORE + 'triangles'); F = np.array([[int(t.get(a)) for a in ('v1', 'v2', 'v3')] for t in tri])
            paint = {}
            for x in tri:                            # Bambu writes each filament's paint as 4, 8, 0C, 1C ... in this string
                if x.get('paint_color'): paint[x.get('paint_color')] = 1
            q.bits.append(dict(me=me, T=T, slot=s, sub=e.get('subtype', 'normal_part') if e is not None else 'normal_part', md=md, V=V, F=F, painted=bool(paint)))
        q.S, q.extra = S, plates[i][1]; measure(q); out.append(q)
    return out, S, plates
def measure(q):
    solid = [b for b in q.bits if b['sub'] == 'normal_part'] or q.bits; W = [(b, (np.c_[b['V'], np.ones(len(b['V']))] @ (q.T @ b['T']).T)[:, :3]) for b in solid]; q.W = W
    A = np.vstack([w for _, w in W]); q.lo, q.hi = A.min(0), A.max(0); q.vol = sum(abs(np.einsum('ij,ij->i', w[b['F'][:, 0]], np.cross(w[b['F'][:, 1]], w[b['F'][:, 2]])).sum() / 6) for b, w in W)
    q.cols = {}; S = q.S or {}
    for b, w in W:                                   # heights at which each filament is needed
        a = q.cols.setdefault(b['slot'], np.zeros(int(BED[2] / ZR) + 2, bool)); a[int(max(0, w[:, 2].min() - q.lo[2]) / ZR):max(1, int((w[:, 2].max() - q.lo[2]) / ZR + .5))] = True
    q.painted = any(b['painted'] for b in solid); q.lh = float(q.obj.get('layer_height', S.get('layer_height', .2))); g = lambda k, d: str(q.obj.get(k, S.get(k, d)))
    q.skirt = (float(g('brim_width', 5)) + .5 if g('brim_type', 'no_brim') in ('outer_only', 'outer_and_inner', 'brim_ears') else 0) + (4 if g('enable_support', '0') == '1' else 0)
    if S.get('print_sequence') == 'by object' and 'print_sequence' not in q.extra: q.extra = {**q.extra, 'print_sequence': 'by object'}
    q.alone = q.extra.get('print_sequence') == 'by object' or q.painted     # its layout means something: leave it
def shadow(q, ang):
    """what the part covers of the plate, in 1 mm squares, grown by half the gap (and its brim or supports); and where its corner lies"""
    if ang in q.__dict__.setdefault('sh', {}): return q.sh[ang]
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang)); P = [(b['F'], w[:, :2] @ np.array([[c, s], [-s, c]])) for b, w in q.W]; lo = np.min([p.min(0) for _, p in P], 0); hi = np.max([p.max(0) for _, p in P], 0)
    m = GAP / 2 + q.skirt; pad = int(math.ceil(m)) + 1; n = np.ceil(hi - lo).astype(int) + 2 * pad + 1; im = Image.new('L', tuple(int(v) for v in n)); d = ImageDraw.Draw(im)
    for F, p in P:
        t = p[F] - lo + pad - .5; u, v = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]; big = np.abs(u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]) > 1e-9
        for a in t[big].reshape(-1, 6).tolist(): d.polygon(a, fill=1)
        ij = np.floor(p - lo + pad).astype(int); im2 = np.array(im); im2[ij[:, 1], ij[:, 0]] = 1; im = Image.fromarray(im2); d = ImageDraw.Draw(im)
    g = nd.distance_transform_edt(np.array(im) == 0) <= m; q.sh[ang] = (g.astype('f4'), lo - pad, pad - q.skirt - EDGE); return q.sh[ang]
def swaps(cols): return int(np.maximum(np.sum(list(cols.values()), 0) - 1, 0).sum()) if cols else 0
def union(a, b): return {k: a.get(k, 0) | b.get(k, 0) if k in a and k in b else a.get(k, b.get(k)) for k in {*a, *b}}
class Plate:
    def __init__(s, lh): s.lh, s.put, s.cols, s.g, s.tower, s.fixed = lh, [], {}, 0, None, None; pad = 40; s.pad = pad; s.occ = np.ones((BED[1] + 2 * pad, BED[0] + 2 * pad), 'f4'); s.occ[pad:-pad, pad:-pad] = 0
    def keep_tower(s, h): d = max(35, float(np.interp(h, [5, 100, 250, 350], [5, 20, 40, 60]))) + 12; y = BED[1] - 3 - d; s.tower = (286, y + 6); s.occ[s.pad + int(y):, s.pad + 280:] = 1
    def tryput(s, q, rng=None):
        if s.fixed or abs(s.lh - q.lh) > 1e-6 or (s.put and s.g + q.grams > MAXG): return False
        u = union(s.cols, q.cols)
        if s.put and swaps(u) > max(swaps(s.cols), swaps(q.cols)) + 3: return False
        if len(u) > 1 and not s.tower:
            if s.put: return False
            s.keep_tower(q.hi[2] - q.lo[2])
        best = None
        for a in (0, 90, 180, 270):
            m, c0, slack = shadow(q, a)
            # the grown edge may hang over the plate's edge, the part itself stays EDGE inside
            k = max(0, int(slack)); occ = s.occ if k == 0 else s.edge(k)
            if m.shape[0] > occ.shape[0] or m.shape[1] > occ.shape[1]: continue
            ok = np.argwhere(fftconvolve(occ, m[::-1, ::-1], mode='valid') < .5)
            if len(ok): i = ok[np.lexsort((ok[:, 1], ok[:, 0]))][0]; best = min(best, (int(i[0]), int(i[1]), a), key=lambda v: v[:2]) if best else (int(i[0]), int(i[1]), a)
        if not best: return False
        y, x, a = best; m, c0, _ = shadow(q, a); s.occ[y:y + m.shape[0], x:x + m.shape[1]] = np.maximum(s.occ[y:y + m.shape[0], x:x + m.shape[1]], m); s.put.append((q, a, np.array([x - s.pad, y - s.pad]) - c0)); s.cols = u; s.g += q.grams; return True
    def seed(s, lot):                                # a plate somebody already laid out: parts stay where they are, the room round them is free
        for q in lot: s.cols = union(s.cols, q.cols); s.g += q.grams
        if len(s.cols) > 1: s.keep_tower(max(q.hi[2] - q.lo[2] for q in lot))
        for q in lot:
            m, c0, _ = shadow(q, 0); x, y = (np.round(c0).astype(int) + s.pad); y0, x0 = max(0, -y), max(0, -x); o = s.occ[y + y0:y + m.shape[0], x + x0:x + m.shape[1]]; o[:] = np.maximum(o, m[y0:y0 + o.shape[0], x0:x0 + o.shape[1]]); s.put.append((q, None, None))
        return s
    def twin(s): c = copy.copy(s); c.put, c.cols, c.occ = list(s.put), dict(s.cols), s.occ.copy(); return c
    def edge(s, k):
        o = s.occ.copy(); p = s.pad; f = np.zeros_like(o, bool); f[p - k:BED[1] + p + k, p - k:BED[0] + p + k] = True; f[p:-p, p:-p] = False; o[f] = 0; return o
def pack(parts, tries=24, goal=1):
    """-> plates. The fewest found over several orders; colour parts first, then big before small"""
    best = None; rng = np.random.default_rng(3); area = {id(q): float(shadow(q, 0)[0].sum()) for q in parts}
    for t in range(tries):
        o = sorted(parts, key=lambda q: (-(len(q.cols) > 1), -area[id(q)] * (1 if t == 0 else rng.uniform(.4, 1.6)))); P = []
        for q in o:
            if any(p.tryput(q) for p in P): continue
            P.append(Plate(q.lh))
            if not P[-1].tryput(q): P[-1].fixed = 'too big to move'; P[-1].put = [(q, 0, np.zeros(2))]; P[-1].cols = q.cols; len(q.cols) > 1 and P[-1].keep_tower(q.hi[2])
        if best is None or len(P) < len(best): best = P
        if len(best) <= max(goal, floor(parts, area)): break
    return best
def merge(parts):
    """the plates as they came, then every plate whose parts all find room on the others is emptied. Never worse than what it was given"""
    lots = {}
    for q in parts: lots.setdefault((q.src, q.plate, q.copy), []).append(q)
    size = lambda l: sum(float(shadow(q, 0)[0].sum()) for q in l); P = []
    for lot in sorted(lots.values(), key=lambda l: (-len(set().union(*(q.cols for q in l))), -size(l))):
        N = [p.twin() for p in P]
        if len({q.lh for q in lot}) == 1 and P and all(any(p.tryput(q) for p in N) for q in sorted(lot, key=lambda q: -float(shadow(q, 0)[0].sum()))): P = N; continue
        P.append(Plate(lot[0].lh).seed(lot)); P[-1].fixed = None if len({q.lh for q in lot}) == 1 else 'layer heights differ'
    return P
def floor(parts, area):
    """no layout can use fewer plates than this: parts that may not share, and the area each lot covers"""
    lots = {}
    for q in parts:
        for k in lots:
            if abs(k[0] - q.lh) < 1e-6 and k[1] == frozenset(q.cols): lots[k] += area[id(q)]; break
        else: lots[q.lh, frozenset(q.cols)] = area[id(q)]
    one = {k: v for k, v in lots.items() if len(k[1]) == 1}; return max(1, sum(math.ceil(v / ((BED[0] + GAP) * (BED[1] + GAP))) for v in one.values()))
def groups(parts):
    fixed, free = {}, []
    for q in parts: (fixed.setdefault((q.src, q.plate, q.copy), []).append(q) if q.alone or q.keep else free.append(q))
    return list(fixed.values()), free
def pack_all(parts, tries=24):
    fx, free = groups(parts); P = []
    for g in fx:
        p = Plate(g[0].lh); p.fixed = 'laid out by hand'; p.extra = g[0].extra; p.put = [(q, None, None) for q in g]; tw = (g[0].S or {}).get('wipe_tower_x', ['15']), (g[0].S or {}).get('wipe_tower_y', ['220'])
        for q in g: p.cols = union(p.cols, q.cols)
        j = lambda v: float(v[min(g[0].plate or 0, len(v) - 1)]); p.tower = (j(tw[0]), j(tw[1])); P.append(p)
    if not free: return P
    A, B = pack(free, tries), merge(free); return (A if len(A) < len(B) or len(A) == len(B) and sum(swaps(p.cols) for p in A) <= sum(swaps(p.cols) for p in B) else B) + P
# ---------- build ----------
def build(o):
    srcs, notes = [], []
    for f in o.files:
        m = re.fullmatch(r'(.+\.3mf)\*(\d+)', f); f, n = (m[1], int(m[2])) if m else (f, 1); parts, S, _ = read(f)
        if S is None: sys.exit(f'{os.path.basename(f)} holds shapes only. Give it settings first: _tools/save_settings.py')
        if a2l.other_printer(S): sys.exit(f'{os.path.basename(f)} is set up for another printer: ' + '; '.join(a2l.other_printer(S)))
        srcs.append((f, n, parts, S))
    base = next((S for f, _, _, S in srcs if o.base and os.path.basename(f) == os.path.basename(o.base)), srcs[0][3]); fil, allp = [], []
    base = dict(base); num = lambda v: [float(x) for x in (v if isinstance(v, list) else [v])]; slow = []
    for k in [k for k in base if re.search('acceleration|jerk', k)]:      # the gentlest file wins: finer surfaces, a few minutes more
        try: low = min((S[k] for *_, S in srcs if k in S and min(num(S[k])) > 0), key=lambda v: num(v), default=base[k])
        except (ValueError, TypeError): continue
        if low != base[k]: slow.append(f'{k} {" ".join(low) if isinstance(low, list) else low}'); base[k] = low
    for k in slow: notes.append('gentlest value used for the whole file: ' + k)
    isin = lambda f, l: os.path.basename(f) in {os.path.basename(x) for x in l}
    for f, n, parts, S in srcs:
        key = lambda s: (S['filament_settings_id'][s - 1], S['filament_colour'][s - 1].upper()[:7]); used = sorted({b['slot'] for q in parts for b in q.bits}); mp = {}
        if any(q.painted for q in parts): used = range(1, len(S['filament_colour']) + 1)
        for s in used:
            if key(s) not in [k for k, *_ in fil]: fil.append((key(s), S, s - 1))
            mp[s] = [k for k, *_ in fil].index(key(s)) + 1
        if any(q.painted for q in parts) and any(k != v for k, v in mp.items()): sys.exit(f'{os.path.basename(f)} has colours painted on, so give it first: its filaments must keep their numbers')
        diff = {k: v for k, v in S.items() if not SKIP.match(k) and k not in FIL and base.get(k) != v and not re.search('acceleration|jerk', k)}; own = {k: ','.join(map(str, v)) if isinstance(v, list) else v for k, v in diff.items() if not WHOLE.search(k)}; lost = sorted(set(diff) - set(own) - {'print_sequence'})      # a plate can keep its own print order
        if lost: notes.append(f'{os.path.basename(f)}: ' + ', '.join(f'{k} {base.get(k)} (was {S[k]})' for k in lost[:12]))
        for c in range(n):
            for q in parts:
                r = copy.copy(q); r.obj = {**own, **q.obj}; r.cols = {mp[s]: a for s, a in q.cols.items()}; r.slots = [mp[b['slot']] for b in q.bits]; r.copy, r.keep, r.first = c, isin(f, o.keep), isin(f, o.first); r.grams = q.vol / 1000 * 1.25 * .5; r.sh = q.__dict__.setdefault('sh', {}); allp.append(r)
    P = pack_all([q for q in allp if q.first]) if any(q.first for q in allp) else []; nf = len(P); P += pack_all([q for q in allp if not q.first]); N = len(P); n = len(fil)
    S = dict(base)
    for k in FIL: S[k] = [src[k][i] if isinstance(src.get(k), list) and len(src[k]) > i else (src.get(k) or [''])[0] if isinstance(src.get(k), list) else src.get(k, '') for _, src, i in fil]
    hx = [k[1] for k, *_ in fil]; ids = S['filament_ids']; S.update(filament_colour=hx, filament_self_index=[str(i + 1) for i in range(n)], filament_map=['1'] * n, filament_nozzle_map=['1'] * n, filament_volume_map=['0'] * n, flush_volumes_vector=['140'] * 2 * n,
        flush_volumes_matrix=[str(bambu_flush.purge(hx[i], hx[j], ids=(ids[i], ids[j]))) for i in range(n) for j in range(n)], different_settings_to_system=[base['different_settings_to_system'][0]] + [''] * (n + 1), inherits_group=[''] * (n + 2),
        wipe_tower_x=[f'{(p.tower or (15, 220))[0]:.0f}' for p in P], wipe_tower_y=[f'{(p.tower or (15, 220))[1]:.0f}' for p in P])
    names = o.names.split('|') if o.names else []
    for i, p in enumerate(P):
        if i >= len(names): u = list(dict.fromkeys(re.sub(r'\s*\d+$', '', q.name) for q, *_ in p.put)); names.append(('Fit test: ' if i < nf else '') + ', '.join(u)[:46])
        names[i] = names[i].strip() if re.match(rf'\s*{i + 1}\b', names[i]) else f'{i + 1} {names[i].strip()}'
    write(o.out, P, names, S); print(f'{os.path.basename(o.out)}: {len(o.files)} files into 1, {N} plates')
    for i, p in enumerate(P): print(f'  {names[i]}: {len(p.put)} parts, {len(p.cols)} colour{"s" if len(p.cols) > 1 else ""}' + (f' ({p.fixed})' if p.fixed else ''))
    if notes: print('One file can hold these only once, so they changed:', *notes, sep='\n  ')
def write(path, P, names, S):
    esc = lambda s: str(s).replace('&', '&amp;').replace('<', '&lt;').replace('"', '&quot;'); files, lib, res, bld, cfg, plt = {}, {}, [], [], [], []; cols = math.ceil(math.sqrt(len(P))); nid, mid, total = 0, 0, sum(len(p.put) for p in P)
    for k, p in enumerate(P):
        ins = []; off = np.eye(4); off[:2, 3] = k % cols * STEP[0], -(k // cols) * STEP[1]
        for q, a, d in p.put:
            nid += 1; M = q.T if a is None or p.fixed == 'too big to move' else rot(a) @ q.T
            if a is not None and p.fixed != 'too big to move': M = M.copy(); M[:2, 3] += d
            M = M.copy(); M[2, 3] -= q.lo[2]; M = off @ M; comp, pc = [], []; oid = 100000 + nid
            for b, s in zip(q.bits, q.slots):
                raw = etree.tostring(b['me'], encoding='unicode'); h = hashlib.sha1(raw.encode()).hexdigest()
                if h not in lib:
                    mid += 1; lib[h] = mid; raw = re.sub(r' xmlns(:\w+)?="[^"]*"', '', raw)
                    files[f'3D/Objects/object_{mid}.model'] = a2l.X + f'<model unit="millimeter" xml:lang="en-US" {a2l.NS}><metadata name="BambuStudio:3mfVersion">1</metadata><resources><object id="{mid}" p:UUID="{mid:08d}-81cb-4c03-9d28-80fed5dfa1dc" type="model">{raw}</object></resources><build/></model>'
                t = ' '.join(f'{v:.9g}' for v in b['T'][:3].T.ravel()); comp.append(f'<component p:path="/3D/Objects/object_{lib[h]}.model" objectid="{lib[h]}" p:UUID="{nid:04d}{len(comp):04d}-b206-40ff-9872-83e8017abed1" transform="{t}"/>')
                pc.append(f'<part id="{lib[h]}" subtype="{b["sub"]}"><metadata key="name" value="{esc(b["md"].get("name") or q.name)}"/><metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/><metadata key="extruder" value="{s}"/>' + ''.join(f'<metadata key="{x}" value="{esc(y)}"/>' for x, y in b['md'].items() if x != 'name' and not x.startswith('source_')) + '</part>')
            res.append(f'<object id="{oid}" p:UUID="{nid:08d}-61cb-4c03-9d28-80fed5dfa1dc" type="model"><components>' + ''.join(comp) + '</components></object>'); t = ' '.join(f'{v:.9g}' for v in M[:3].T.ravel())
            bld.append(f'<item objectid="{oid}" p:UUID="{nid:08d}-b1ec-4553-aec9-835e5b724bb4" transform="{t}" printable="1"/>'); cfg.append(f'<object id="{oid}"><metadata key="name" value="{esc(q.name)}"/><metadata key="extruder" value="{q.slots[0]}"/>' + ''.join(f'<metadata key="{x}" value="{esc(y)}"/>' for x, y in q.obj.items() if not x.startswith('source_')) + ''.join(pc) + '</object>')
            ins.append(f'<model_instance><metadata key="object_id" value="{oid}"/><metadata key="instance_id" value="0"/><metadata key="identify_id" value="{1000 + nid}"/></model_instance>')
        plt.append(f'<plate><metadata key="plater_id" value="{k + 1}"/><metadata key="plater_name" value="{esc(names[k])}"/><metadata key="locked" value="false"/>' + ''.join(f'<metadata key="{x}" value="{esc(y)}"/>' for x, y in getattr(p, 'extra', {}).items()) + ''.join(ins) + '</plate>')
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', a2l.X + '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr('_rels/.rels', a2l.rels(['/3D/3dmodel.model'])); z.writestr('3D/_rels/3dmodel.model.rels', a2l.rels(['/' + f for f in files]))
        z.writestr('3D/3dmodel.model', a2l.X + f'<model unit="millimeter" xml:lang="en-US" {a2l.NS}><metadata name="Application">BambuStudio-{a2l.VERSION}</metadata><metadata name="BambuStudio:3mfVersion">1</metadata><resources>' + ''.join(res) + '</resources><build p:UUID="2c7c17d8-22b5-4d84-8835-1976022ea369">' + ''.join(bld) + '</build></model>')
        for f, x in files.items(): z.writestr(f, x)
        z.writestr('Metadata/model_settings.config', a2l.X + '<config>' + ''.join(cfg) + ''.join(plt) + '</config>'); z.writestr('Metadata/project_settings.config', json.dumps(S, indent=1))
# ---------- check ----------
def slice_all(path, out, n, timeout=3000):
    os.makedirs(out, exist_ok=True)
    try: r = subprocess.run(['xvfb-run', '-a', a2l.APP, '--slice', '0', '--debug', '1', '--outputdir', out, '--export-3mf', 'sliced.gcode.3mf', os.path.abspath(path)], cwd=out, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired: return None, [f'Bambu Studio took more than {timeout // 60} minutes']
    try: j = json.load(open(f'{out}/result.json'))
    except Exception: return None, ['Bambu Studio could not open it: ' + (r.stdout + r.stderr).strip()[-200:]]
    if j.get('return_code', 0): return None, ['Bambu Studio refuses it: ' + (j.get('error_string') or '')]
    return j.get('sliced_plates', []), []
def check(o):
    L = []; line = lambda ok, n, t: L.append(('PASS' if ok else 'FAIL', n, t)); path = o.file
    if os.path.isdir(path):
        fs = sorted(glob.glob(f'{path}/*.3mf')); line(len(fs) == 1, 'One file', f'{len(fs)} print files in the folder' + ('' if len(fs) == 1 else ': ' + ', '.join(map(os.path.basename, fs))[:160]))
        if len(fs) != 1: return done(L, o, {})
        path = fs[0]
    parts, S, plates = read(path); n = len(plates); on = lambda i: [q for q in parts if q.plate == i]
    if not os.path.isdir(o.file): line(True, 'One file', os.path.basename(path))
    bad = ['holds shapes only, no settings'] if S is None else a2l.other_printer(S); line(not bad, 'Set up for the A2L', '; '.join(bad) or f"{S['print_settings_id']}, {len(S['filament_colour'])} filament{'s' if len(S['filament_colour']) > 1 else ''} saved inside")
    if S is None: return done(L, o, {})
    bad = [str(i + 1) for i, (nm, _) in enumerate(plates) if n > 1 and not re.match(rf'{i + 1}\b.*[A-Za-z]', nm)] ; line(not bad, 'Plates named and numbered', f'plate {", ".join(bad)} needs a name that starts with its number' if bad else ' | '.join(p for p, _ in plates) or 'one plate')
    test = [i for i, (nm, _) in enumerate(plates) if re.match(r'(\d+\W+)?(\w+\W+){0,3}?(test|coupon|fit set)\b', nm, re.I)] if n > 1 else [0]; line(bool(o.no_test) or 0 in test, 'Test piece on plate 1', o.no_test or ('yes' if 0 in test else 'plate 1 is not a test piece, or its name does not say so'))
    bad = [f'plate {i + 1} is empty' for i in range(n) if not on(i)] + [f'{q.name} is on no plate' for q in parts if q.loose] + [f'{q.name} goes past plate {q.plate + 1}' for q in parts if not q.loose and ((q.lo[:2] < -.01).any() or (q.hi > np.array(BED) + .01).any())]
    cols = [set().union(*(q.cols for q in on(i))) for i in range(n)]; bad += [f'plate {i + 1} needs {len(c)} colours, the AMS Lite holds 4' for i, c in enumerate(cols) if len(c) > 4]; line(not bad, 'Every part on a plate', '; '.join(bad[:4]) or f'{len(parts)} parts on {n} plates')
    sl = None
    if not o.no_slice:
        with tempfile.TemporaryDirectory() as t: sl, bad = slice_all(path, t, n)
        if sl is not None:
            if len(sl) != n: bad.append(f'only {len(sl)} of {n} plates sliced')
            bad += [f"plate {s.get('id', i + 1)}: {s['warning_message'].strip()[:140]}" for i, s in enumerate(sl) if s.get('warning_message')]; tot = sum(s['total_predication'] for s in sl); g = sum(f['total_used_g'] for s in sl for f in s['filaments'])
        line(not bad, 'Opens and slices in Bambu Studio', '; '.join(bad[:4]) or f'all {n} plates, no warnings, {int(tot // 3600)} h {int(tot % 3600 // 60):02d} and {g:,.0f} g. ' + ', '.join(f"{i + 1}: {s['total_predication'] / 3600:.1f} h {sum(f['total_used_g'] for f in s['filaments']):.0f} g" for i, s in enumerate(sl)))
    why = {int(w.split(':')[0]): w.split(':', 1)[1].strip() for w in o.why}; vol = [sum(q.vol for q in on(i)) for i in range(n)]
    for q in parts: q.copy, q.keep, q.first = 0, False, False; q.grams = q.vol / 1000 * .62 if not sl or len(sl) != n or not vol[q.plate or 0] else q.vol / vol[q.plate or 0] * sum(f['total_used_g'] for f in sl[q.plate or 0]['filaments'])
    free = [i for i in range(n) if i not in test and i + 1 not in why and on(i)]; P = pack_all([q for i in free for q in on(i)]) if free else []; tt = pack_all([q for i in test for q in on(i)]) if test and n > 1 else [0] * len(test)
    least = len(P) + len(tt) + len([w for w in why if w - 1 not in test]); reason = ''.join(f'. Plate {k} stays on its own: {v}' for k, v in why.items())
    if least < n: how = '; '.join('one plate can hold ' + ' + '.join(sorted({f'plate {q.plate + 1}' for q, *_ in p.put})) for p in P + (tt if n > 1 and test else []) if p and len({q.plate for q, *_ in p.put}) > 1); line(False, 'Fewest plates', f'{n} plates, but the same parts fit on {least}: {how}{reason}')
    else: line(True, 'Fewest plates', f'{n}, and no layout tried does it on fewer' + reason)
    c = [i + 1 for i in range(n) if swaps({k: v for q in on(i) for k, v in q.cols.items()}) or len(cols[i]) > 1]; return done(L, o, dict(plates=n, least=least, colour_plates=c, names=[p for p, _ in plates], slices=[dict(seconds=s['total_predication'], grams=sum(f['total_used_g'] for f in s['filaments'])) for s in sl or []]))
def done(L, o, info):
    for s, n, t in L: print(f'{s}  {n}: {t}')
    ok = all(s == 'PASS' for s, *_ in L); 
    if o.no_slice: print('NOT RUN  Opens and slices in Bambu Studio: --no-slice'); 
    if info.get('colour_plates'): print(f"note: colour changes only on plate {', '.join(map(str, info['colour_plates']))}")
    print('ONE FILE: ' + ('READY' if ok and not o.no_slice else 'NOT READY'))
    if o.json: json.dump(dict(ok=ok, lines=L, **info), open(o.json, 'w'), indent=1)
    return ok and not o.no_slice
if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sp = ap.add_subparsers(dest='do', required=True)
    b = sp.add_parser('build'); b.add_argument('out'); b.add_argument('files', nargs='+'); b.add_argument('--first', action='append', default=[]); b.add_argument('--keep', action='append', default=[]); b.add_argument('--names'); b.add_argument('--base')
    c = sp.add_parser('check'); c.add_argument('file'); c.add_argument('--why', action='append', default=[]); c.add_argument('--no-test'); c.add_argument('--no-slice', action='store_true'); c.add_argument('--json')
    o = ap.parse_args()
    if o.do == 'build': build(o)
    else: sys.exit(not check(o))
