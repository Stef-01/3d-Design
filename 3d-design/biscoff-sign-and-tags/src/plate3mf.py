"""Bambu Studio project file: one object per thing, one part per colour, each part and object pinned to its AMS slot, A2L + PETG HF presets inside."""
import sys, json, zipfile, numpy as np
SK = '/mnt/project-files/skills/3d-design'; sys.path.insert(0, SK+'/_check'); import bbl_profile, bambu_flush
TPL = SK+'/bambu-studio-ai__heyixuan2/scripts/bambu_studio_ai/color/bambu_template/'; FIL = 'Bambu PETG Basic @BBL A2L 0.4 nozzle'
def settings(cols, tower):
    s = json.load(open(TPL+'project_settings.config')); pf = json.load(open(TPL+'per_filament_keys.json')); n = len(cols)
    Mc = bbl_profile.load('machine', 'Bambu Lab A2L 0.4 nozzle'); P = bbl_profile.load('process', '0.20mm Standard @BBL A2L'); F = bbl_profile.load('filament', FIL)
    for src in (Mc, P):
        for k, v in src.items():
            if k in s and k not in pf and k not in ('name', 'inherits', 'from', 'setting_id', 'instantiation', 'type'): s[k] = v
    for k in pf:
        if k in F: v = F[k]; s[k] = (list(v[:1]) if isinstance(v, list) else [v])*n
        else: s[k] = list(s[k][:1])*n
    ids = (F['filament_id'],)*2
    s.update({'printer_settings_id': 'Bambu Lab A2L 0.4 nozzle', 'print_settings_id': '0.20mm Standard @BBL A2L', 'default_print_profile': '0.20mm Standard @BBL A2L', 'filament_settings_id': [FIL]*n, 'printer_model': 'Bambu Lab A2L',
      'printable_area': ['0x0', '330x0', '330x320', '0x320'], 'printable_height': '325', 'filament_colour': cols, 'filament_self_index': [str(i+1) for i in range(n)], 'filament_map': ['1']*n, 'filament_nozzle_map': ['1']*n, 'filament_volume_map': ['0']*n,
      'curr_bed_type': 'Textured PEI Plate', 'flush_volumes_matrix': [str(0 if i == j else bambu_flush.purge(cols[i], cols[j], ids=ids)) for i in range(n) for j in range(n)], 'flush_volumes_vector': ['140']*(2*n),
      'different_settings_to_system': ['']*(n+2), 'inherits_group': ['']*(n+2), 'enable_support': '0', 'brim_type': 'no_brim', 'flush_into_infill': '1', 'enable_prime_tower': '1', 'wipe_tower_x': [f'{tower[0]+3:.0f}'], 'wipe_tower_y': [f'{tower[1]+3:.0f}'], 'prime_tower_width': '35'})
    return s
NS = 'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p"'
rels = lambda t: f'<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n <Relationship Target="{t}" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>\n'
CT = '<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n <Default Extension="config" ContentType="text/xml"/>\n <Default Extension="json" ContentType="application/json"/>\n</Types>\n'
def write(path, things, col, names, solid, tower, title):
    slots = sorted(col); cn = {1: 'red', 2: 'white', 3: 'pink'}; meshes, items, objs, inst, files, mid = [], [], [], [], {}, 1
    nid = sum(len(d) for d in things.values())+1
    for n, d in things.items():
        V = np.vstack([m.vertices for m in d.values()]); c = (V.min(0)+V.max(0))/2; comp, parts = [], []; xml = []
        for s, m in sorted(d.items()):
            xml.append(f'  <object id="{mid}" p:UUID="0001{mid:04d}-81cb-4c03-9d28-80fed5dfa1dc" type="model">\n   <mesh>\n    <vertices>\n'+'\n'.join('     <vertex x="%.4f" y="%.4f" z="%.4f"/>' % tuple(v) for v in m.vertices-c)+'\n    </vertices>\n    <triangles>\n'+'\n'.join('     <triangle v1="%d" v2="%d" v3="%d"/>' % tuple(f) for f in m.faces)+'\n    </triangles>\n   </mesh>\n  </object>')
            comp.append(f'    <component p:path="/3D/Objects/object_{nid}.model" objectid="{mid}" p:UUID="0001{mid:04d}-b206-40ff-9872-83e8017abed1" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>')
            parts.append(f'    <part id="{mid}" subtype="normal_part">\n      <metadata key="name" value="{names[n]}, {cn[s]}"/>\n      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n      <metadata key="extruder" value="{s}"/>\n    </part>'); mid += 1
        files[f'3D/Objects/object_{nid}.model'] = f'<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" {NS}>\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n <resources>\n'+'\n'.join(xml)+'\n </resources>\n <build/>\n</model>\n'
        extra = ''.join(f'    <metadata key="{a}" value="{b}"/>\n' for a, b in (('wall_loops', '4'), ('sparse_infill_density', '100%'), ('sparse_infill_pattern', 'zig-zag')) if n in solid)
        meshes.append(f'  <object id="{nid}" p:UUID="0000{nid:04d}-61cb-4c03-9d28-80fed5dfa1dc" type="model">\n   <components>\n'+'\n'.join(comp)+'\n   </components>\n  </object>')
        items.append(f'  <item objectid="{nid}" p:UUID="0002{nid:04d}-b1ec-4553-aec9-835e5b724bb4" transform="1 0 0 0 1 0 0 0 1 {c[0]:.4f} {c[1]:.4f} {c[2]:.4f}" printable="1"/>')
        objs.append(f'  <object id="{nid}">\n    <metadata key="name" value="{names[n]}"/>\n    <metadata key="extruder" value="{min(d)}"/>\n{extra}'+'\n'.join(parts)+'\n  </object>')
        inst.append(f'    <model_instance>\n      <metadata key="object_id" value="{nid}"/>\n      <metadata key="instance_id" value="0"/>\n      <metadata key="identify_id" value="{nid+100}"/>\n    </model_instance>'); nid += 1
    root = f'<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" {NS}>\n <metadata name="Application">BambuStudio-02.07.01.62</metadata>\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n <metadata name="Title">{title}</metadata>\n <resources>\n'+'\n'.join(meshes)+'\n </resources>\n <build p:UUID="2c7c17d8-22b5-4d84-8835-1976022ea369">\n'+'\n'.join(items)+'\n </build>\n</model>\n'
    cfg = '<?xml version="1.0" encoding="UTF-8"?>\n<config>\n'+'\n'.join(objs)+f'\n  <plate>\n    <metadata key="plater_id" value="1"/>\n    <metadata key="plater_name" value="{title}"/>\n    <metadata key="locked" value="false"/>\n'+'\n'.join(inst)+'\n  </plate>\n</config>\n'
    r = '<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'+''.join(f' <Relationship Target="/{f}" Id="rel-{i}" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n' for i, f in enumerate(files, 1))+'</Relationships>\n'
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', CT); z.writestr('_rels/.rels', rels('/3D/3dmodel.model')); z.writestr('3D/3dmodel.model', root); z.writestr('3D/_rels/3dmodel.model.rels', r)
        for f, x in files.items(): z.writestr(f, x)
        z.writestr('Metadata/model_settings.config', cfg); z.writestr('Metadata/project_settings.config', json.dumps(settings([col[s] for s in slots], tower), indent=4))
    print('wrote', path)
