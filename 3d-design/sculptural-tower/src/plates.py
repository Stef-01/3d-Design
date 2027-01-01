"""Bambu Studio project files for the A2L Combo: one plate a file, everything white PETG in slot 1, wall count, layer height and brim set per object.
plates.py OUTDIR [plate ...]          one file a plate, for the checker
plates.py OUTDIR project              the file to print from: every plate in order in one project"""
import sys, os, json, zipfile; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from parts import *
SK = '/mnt/project-files/skills/3d-design'; sys.path.insert(0, SK+'/_check')
TPL = SK+'/bambu-studio-ai__heyixuan2/scripts/bambu_studio_ai/color/bambu_template/'; FIL = 'Bambu PETG HF @BBL A2L'; WHITE = '#FFFFFF'
STL = os.environ.get('STLDIR', '/home/user/w/stl'); ld = lambda n: trimesh.load(f'{STL}/{n}.stl')
# Tuned Dec 26 with Bambu Studio 2.9.2.65 slices (see checks/tuning.md). Wide lines: fewer passes, better grip on overhangs, same closed walls. Everything else stays on Bambu's own A2L preset.
WIDE = dict(wall_generator='arachne', outer_wall_line_width='0.55', inner_wall_line_width='0.45', wall_transition_filter_deviation='100%')      # two thin middle lines that never break at a rib: 46,000 stops and restarts a level down to about 17,000
OPT = dict(ribbed=dict(layer_height='0.28', wall_loops='2', **WIDE, sparse_infill_pattern='zig-zag', sparse_infill_density='10%', ensure_vertical_shell_thickness='partial', brim_type='outer_only', brim_width='5', seam_position='aligned'),     # 1.68 mm wall = 4 beads: 0.55 outside, 0.45 inside
           tank=dict(layer_height='0.28', wall_loops='2', wall_generator='arachne', outer_wall_line_width='0.6', inner_wall_line_width='0.7', sparse_infill_pattern='grid', sparse_infill_density='15%', bottom_shell_layers='5', top_shell_layers='4', brim_type='outer_only', brim_width='5', fuzzy_skin='external', fuzzy_skin_thickness='0.25', fuzzy_skin_point_distance='2.0', seam_position='back'),     # 2.52 mm wall = 4 wide beads with no gap; 5 bottom and 4 top layers close the 2.44 mm floor
           flat=dict(layer_height='0.28', wall_loops='3', wall_generator='arachne', outer_wall_line_width='0.5', inner_wall_line_width='0.6', sparse_infill_density='15%', ensure_vertical_shell_thickness='partial', internal_solid_infill_line_width='0.6', top_shell_layers='4', brim_type='outer_only', brim_width='3'),
           small=dict(layer_height='0.28', wall_loops='2', wall_generator='arachne', outer_wall_line_width='0.5', inner_wall_line_width='0.6', sparse_infill_density='15%', ensure_vertical_shell_thickness='partial', internal_solid_infill_line_width='0.6', top_shell_layers='4', brim_type='outer_only', brim_width='3'),
           basket=dict(layer_height='0.28', wall_loops='1', wall_generator='arachne', outer_wall_line_width='0.45', wall_transition_filter_deviation='100%', sparse_infill_pattern='lightning', sparse_infill_density='15%', ensure_vertical_shell_thickness='partial', internal_solid_infill_line_width='0.5', top_shell_layers='3', brim_type='outer_only', brim_width='3'))     # 0.9 mm wall = 2 beads
def tier_slice():                 # one pocket with its basket seat, cut out of a real plant level so it prints at its real 45 degree lean. Wide enough to keep the column wall on both sides, which holds up the shelf over the pocket
    z0 = 62.; t = tier() ^ M.extrude(CS([[(0., 0.), (190., -101.), (190., 101.)]]), 190.).trim_by_plane((0, 0, 1), z0); t = t.trim_by_plane((0, 0, -1), -(H-24.))
    t = max(t.decompose(), key=lambda q: q.volume()); return t
def name_sample():                # the first letters of the small line, the one with the thinnest strokes, on a strip of tank wall, full size -> wall, letters
    import lettering as lt, shapely; s = lt.nameplate(); x0 = s.bounds[0]; g = [q for q in s.geoms if q.bounds[2] < x0+66 and q.bounds[3] < 0]; s = shapely.affinity.translate(shapely.MultiPolygon(g), 0, 0); c = (s.bounds[0]+s.bounds[2])/2; s = shapely.affinity.translate(s, -c, 0); w = s.bounds[2]-s.bounds[0]+12; h = s.bounds[3]-s.bounds[1]+12; k = T['wall']
    wall = box(w, k, h, (0, 0, h/2))+box(w, 16, 1.4, (0, 0, .7))+M.hull(box(w, k+3, .1, (0, 0, 1.4))+box(w, k, .1, (0, 0, 2.9))); return wall, lt.raised(s, lt.NAME['D']).rotate((90, 0, 0)).translate((0, -k/2, 7.5-s.bounds[1]))
def test_piece():                 # both halves of one joint as full rings with the ribs shaved off, a real slice of a pocket, a basket lip, the pipe sleeve and a sample of the raised name
    lo = tier().trim_by_plane((0, 0, 1), H-30.2); lo = max(lo.decompose(), key=lambda q: q.volume()); lo = lo ^ cyl(88.1, 60, H-40); hi = tier().trim_by_plane((0, 0, -1), -3.2) ^ cyl(88.1, 60, -30)
    return dict(test_lower=lo, test_upper=max(hi.decompose(), key=lambda q: q.volume()), test_pocket=tier_slice(), test_basket_lip=basket().trim_by_plane((0, 0, 1), -14.2), test_pipe_sleeve=shower() ^ cyl(20, 16, D['bot']-1))
def plates():
    g = lambda n: ld(n); at = lambda n, x, y, a=0, k='small': (n, x, y, a, k); hexs = [(14+43+87*c+43.5*(r % 2), 5+43+75.4*r) for r in range(4) for c in range(3)]
    return {
     '0_test_piece': [at('test_lower', 98, 98, 0, 'ribbed'), at('test_upper', 232, 222, 0, 'ribbed'), at('test_pocket', 262, 62, 0, 'ribbed'), at('test_basket_lip', 205, 222, 0, 'basket'), at('test_pipe_sleeve', 274, 222), at('test_name_wall', 98, 98, 90, 'tank')],
     '1_tank': [at('tank', 164, 160, 90, 'tank')],
     '2_tank_lid_hatch_shower': [at('tank_lid', 160, 160, 0, 'flat'), at('hatch', None, None, 0, 'flat'), at('shower', 160, 160)],
     '3_segment': [at('tier', None, None, 0, 'ribbed')],
     '4_crown_and_cap': [at('crown', 96, 96, 0, 'ribbed'), at('top_lid', 236, 226, 0, 'flat'), at('cap', 290, 60)],
     '5_baskets_x12': [at('basket', x, y, 0, 'basket') for x, y in hexs],
     '6_blanks_and_light_collars': [at('blank', 48+88*i, 50) for i in range(3)]+[at('blank', 48+88*i, 140) for i in range(2)]+[at('collar', 36+64*(i % 5), 220+64*(i//5)) for i in range(10)]+[at('collar', 212+64*i, 145) for i in range(2)],
     '7_optional_cap_for_ring_light': [at('top_lid_lamp', 100, 160, 0, 'flat')]+[at(f'bush{d}', 230+35*i, 160) for i, d in enumerate((8, 10, 12))]}
EXTRA = dict(tank=[('tank_name', 'THOTTUNKAL ENGINEERING', dict(fuzzy_skin='none'))], test_name_wall=[('test_name', 'lettering sample', dict(fuzzy_skin='none'))])
def layout(name):                 # -> [(label, mesh on the bed, options)]
    out = []
    for n, x, y, a, k in plates()[name]:
        t = ld(n)
        if n == 'tier':           # turned so the three pockets fit with the brim
            best = min(((max(e[0]-330, e[1]-320), q) for q in range(0, 120, 5) for e in [trimesh.transform_points(t.vertices[::50], trimesh.transformations.rotation_matrix(radians(q), (0, 0, 1))).ptp(0) if hasattr(np.ndarray, 'ptp') else np.ptp(trimesh.transform_points(t.vertices[::50], trimesh.transformations.rotation_matrix(radians(q), (0, 0, 1))), axis=0)]))[1]
            t.apply_transform(trimesh.transformations.rotation_matrix(radians(best), (0, 0, 1))); c = t.bounds.mean(0); t.apply_translation((165-c[0], 160-c[1], 0))
        elif n == 'hatch':        # sits in the corner that the lid leaves free, 11 mm along
            t.apply_translation((160+11, 160, 0))
        else:
            if a: t.apply_transform(trimesh.transformations.rotation_matrix(radians(a), (0, 0, 1)))
            c = np.zeros(3) if n in ('tank_lid', 'shower', 'tank', 'test_name_wall') else t.bounds.mean(0); t.apply_translation((x-c[0], y-c[1], 0))
        dz = -t.bounds[0, 2]; t.apply_translation((0, 0, dz)); more = []
        for q, lab, o in EXTRA.get(n, []):        # parts that travel with this one: same turn, same move
            w = ld(q)
            if a: w.apply_transform(trimesh.transformations.rotation_matrix(radians(a), (0, 0, 1)))
            w.apply_translation((x-c[0], y-c[1], dz)); more.append((lab, w, o))
        out.append((n, t, OPT[k], more) if more else (n, t, OPT[k]))
    return out
def settings(layer, tank):
    s = json.load(open(TPL+'project_settings.config')); pf = json.load(open(TPL+'per_filament_keys.json')); D_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'profiles')
    Mc, Pp, F = (json.load(open(f'{D_}/{q}.json')) for q in ('machine', 'process', 'petghf')); meta = ('name', 'inherits', 'from', 'setting_id', 'instantiation', 'type', 'description', 'compatible_printers', 'upward_compatible_machine')
    for src in (Mc, Pp):
        for k, v in src.items():
            if k not in pf and k not in meta: s[k] = v
    for k in pf:
        if k in F: v = F[k]; s[k] = list(v[:1]) if isinstance(v, list) else [v]
        else: s[k] = list(s[k][:1])
    s.update({'printer_settings_id': 'Bambu Lab A2L 0.4 nozzle', 'print_settings_id': '0.20mm Standard @BBL A2L', 'default_print_profile': '0.20mm Standard @BBL A2L', 'filament_settings_id': [FIL], 'printer_model': 'Bambu Lab A2L', 'printable_area': ['0x0', '330x0', '330x320', '0x320'], 'printable_height': '325',
      'filament_colour': [WHITE], 'filament_self_index': ['1'], 'filament_map': ['1'], 'filament_nozzle_map': ['1'], 'filament_volume_map': ['0'], 'curr_bed_type': 'Textured PEI Plate', 'flush_volumes_matrix': ['0'], 'flush_volumes_vector': ['140', '140'], 'different_settings_to_system': ['', '', ''], 'inherits_group': ['', '', ''],
      'print_compatible_printers': ['Bambu Lab A2L 0.4 nozzle'], 'upward_compatible_machine': [], 'enable_support': '0', 'version': '02.09.02.65'}); return s
NS_ = 'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p"'
X = '<?xml version="1.0" encoding="UTF-8"?>\n'; rels = lambda ts: X+'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'+''.join(f' <Relationship Target="{t}" Id="rel-{i}" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n' for i, t in enumerate(ts, 1))+'</Relationships>\n'
CT = X+'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n <Default Extension="config" ContentType="text/xml"/>\n <Default Extension="json" ContentType="application/json"/>\n</Types>\n'
STEP_X, STEP_Y = 330*1.2, 320*1.2      # Bambu Studio lays plates out in a grid with a gap of a fifth of a plate (PartPlate.cpp)
def write(path, title, sheets):   # sheets = [(plate name, [(label, mesh, options)])]. The same mesh object on several plates is stored once and placed several times
    # an entry may carry a 4th item: extra parts [(label, mesh, part options)] that belong to the same object, for lettering with its own settings or colour
    res, bld, obj, files, plt = [], [], [], {}, []; uniq = []; [uniq.append(t) for _, L in sheets for t in L if not any(t[1] is q[1] for q in uniq)]; N = len(uniq); used = {}; cols = int(np.ceil(np.sqrt(len(sheets)))); tag = 0
    mesh_xml = lambda i, v, f: f'  <object id="{i}" p:UUID="0001{i:04d}-81cb-4c03-9d28-80fed5dfa1dc" type="model">\n   <mesh>\n    <vertices>\n'+'\n'.join('     <vertex x="%.4f" y="%.4f" z="%.4f"/>' % tuple(q) for q in v)+'\n    </vertices>\n    <triangles>\n'+'\n'.join('     <triangle v1="%d" v2="%d" v3="%d"/>' % tuple(q) for q in f)+'\n    </triangles>\n   </mesh>\n  </object>\n'
    for i, t in enumerate(uniq, 1):
        n, m, o = t[:3]; more = t[3] if len(t) > 3 else []; v = m.vertices; c = (v.min(0)+v.max(0))/2; nid = N+i; u = f'{nid:04d}'; parts = [(i, n, m, {})]+[(5000+20*i+j, a, w, q) for j, (a, w, q) in enumerate(more)]
        files[f'3D/Objects/object_{nid}.model'] = X+f'<model unit="millimeter" xml:lang="en-US" {NS_}>\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n <resources>\n'+''.join(mesh_xml(j, w.vertices-c, w.faces) for j, _, w, _ in parts)+' </resources>\n <build/>\n</model>\n'
        res.append(f'  <object id="{nid}" p:UUID="0000{u}-61cb-4c03-9d28-80fed5dfa1dc" type="model">\n   <components>\n'+''.join(f'    <component p:path="/3D/Objects/object_{nid}.model" objectid="{j}" p:UUID="0001{j:04d}-b206-40ff-9872-83e8017abed1" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n' for j, *_ in parts)+'   </components>\n  </object>')
        md = lambda q, s: ''.join(f'{s}<metadata key="{a}" value="{b}"/>\n' for a, b in q.items())
        obj.append(f'  <object id="{nid}">\n    <metadata key="name" value="{n}"/>\n    <metadata key="extruder" value="1"/>\n'+md(o, '    ')+''.join(f'    <part id="{j}" subtype="normal_part">\n      <metadata key="name" value="{a}"/>\n      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n'+md({'extruder': '1', **q}, '      ')+'    </part>\n' for j, a, _, q in parts)+'  </object>')
    for k, (name, L) in enumerate(sheets):
        ins = []; off = np.array([k % cols*STEP_X, -(k//cols)*STEP_Y, 0])
        for t in L:
            i = next(q for q, w in enumerate(uniq, 1) if w[1] is t[1]); nid = N+i; v = t[1].vertices; c = (v.min(0)+v.max(0))/2+off; inst = used.get(nid, 0); used[nid] = inst+1; tag += 1
            bld.append(f'  <item objectid="{nid}" p:UUID="{tag:04d}{nid:04d}-b1ec-4553-aec9-835e5b724bb4" transform="1 0 0 0 1 0 0 0 1 {c[0]:.4f} {c[1]:.4f} {c[2]:.4f}" printable="1"/>')
            ins.append(f'    <model_instance>\n      <metadata key="object_id" value="{nid}"/>\n      <metadata key="instance_id" value="{inst}"/>\n      <metadata key="identify_id" value="{1000+tag}"/>\n    </model_instance>')
        plt.append(f'  <plate>\n    <metadata key="plater_id" value="{k+1}"/>\n    <metadata key="plater_name" value="{name}"/>\n    <metadata key="locked" value="false"/>\n'+'\n'.join(ins)+'\n  </plate>')
    root = X+f'<model unit="millimeter" xml:lang="en-US" {NS_}>\n <metadata name="Application">BambuStudio-02.09.02.65</metadata>\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n <metadata name="Title">{title}</metadata>\n <resources>\n'+'\n'.join(res)+'\n </resources>\n <build p:UUID="2c7c17d8-22b5-4d84-8835-1976022ea369">\n'+'\n'.join(bld)+'\n </build>\n</model>\n'
    cfg = X+'<config>\n'+'\n'.join(obj)+'\n'+'\n'.join(plt)+'\n</config>\n'
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', CT); z.writestr('_rels/.rels', rels(['/3D/3dmodel.model'])); z.writestr('3D/3dmodel.model', root); z.writestr('3D/_rels/3dmodel.model.rels', rels(['/'+f for f in files]))
        for f, x in files.items(): z.writestr(f, x)
        z.writestr('Metadata/model_settings.config', cfg); z.writestr('Metadata/project_settings.config', json.dumps(settings(sheets[0][1][0][2]['layer_height'], 0), indent=4))
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    if sys.argv[2:] == ['project']:
        S = {n: layout(n) for n in plates() if n[0] in '012345'}; seg = S['3_segment']
        write(f'{out}/Sculptural_Tower_A2L.3mf', 'Sculptural grow tower', [('1 Test piece - print this first', S['0_test_piece']), ('2 Tank', S['1_tank']), ('3 Lid, hatch and shower', S['2_tank_lid_hatch_shower'])]+[(f'{4+k} Plant level {k+1} of 4', [(f'tier {k+1}', seg[0][1].copy(), seg[0][2])]) for k in range(4)]+[('8 Crown and caps', S['4_crown_and_cap']), ('9 Baskets', S['5_baskets_x12'])]); sys.exit()
    for n in sys.argv[2:] or plates():
        if n == '0_test_piece':
            for q, m in test_piece().items(): clean(on_bed(m, 'up')).export(f'{STL}/{q}.stl')
            for q, m in zip(('test_name_wall', 'test_name'), name_sample()): clean(m).export(f'{STL}/{q}.stl')
        if n.startswith('7'):
            for d in (8, 10, 12): clean(on_bed(bush(d), 'flip')).export(f'{STL}/bush{d}.stl')
        L = layout(n); b = np.array([t.bounds for _, t, *_ in L]); trimesh.util.concatenate([q for t in L for q in [t[1]]+[w for _, w, _ in (t[3] if len(t) > 3 else [])]]).export(f'{STL}/plate_{n}.stl'); write(f'{out}/{n}.3mf', n, [(n, L)])
        print(n, 'x %.1f..%.1f  y %.1f..%.1f  z %.1f' % (b[:, 0, 0].min(), b[:, 1, 0].max(), b[:, 0, 1].min(), b[:, 1, 1].max(), b[:, 1, 2].max()), len(L), 'parts')
