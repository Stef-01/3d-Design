"""v2: write the final STLs and Bambu Studio 3MF plates (parts pre-assigned to filament slots).
No printer/process settings are embedded, so Bambu Studio keeps your own X2D presets.
Run after build.py: /opt/3d/venv/bin/python package.py"""
import os, json, shutil, zipfile, numpy as np, trimesh
from xml.sax.saxutils import escape
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.dirname(HERE); W = f'{HERE}/work'
SLOTS = {1: ('Stone grey PETG', '#C9C5BC'), 2: ('Translucent blue PETG', '#6FA8DC'), 3: ('Charcoal PETG', '#2B2D33')}

NAMES = {'planter_body': 'JetRain_v2_1_planter_stream_body', 'planter_inlay': 'JetRain_v2_1_planter_droplet_inlay',
         'jet': 'JetRain_v2_2_jet', 'canopy_cap': 'JetRain_v2_2_canopy_cap', 'tray': 'JetRain_v2_3_drip_tray'}
os.makedirs(f'{OUT}/stl', exist_ok=True)
for k, n in NAMES.items(): shutil.copy(f'{W}/{k}.stl', f'{OUT}/stl/{n}.stl')
KIT = os.path.join(OUT, 'test-kit')

def rotz(m, deg):
    m = m.copy(); m.apply_transform(trimesh.transformations.rotation_matrix(np.radians(deg), [0, 0, 1])); return m

PLATES = {
    'JetRain_v2_plate1_planter': [dict(name='Planter and stream', at=(128, 128), parts=[('planter_body', 'Planter (stone)', 1), ('planter_inlay', 'Rain droplets (inlay)', 2)])],
    'JetRain_v2_plate2_jet_and_canopy': [
        dict(name='Jet', at=(128, 136), parts=[('jet', 'Jet', 3)]),
        dict(name='Canopy cap', at=(128, 26), parts=[('canopy_cap', 'Canopy cap', 2)])],
    'JetRain_v2_plate3_drip_tray': [dict(name='Drip tray', at=(128, 128), parts=[('tray', 'Drip tray', 1)])],
    # Bambu Lab A2L Combo (330 x 320 bed, one nozzle + AMS Lite): colour by part, so almost no swaps
    'JetRain_v2_A2L_plate1_planter_and_tray': [
        dict(name='Planter and stream', at=(84, 160), parts=[('planter_body', 'Planter (stone, debossed droplets)', 1)]),
        dict(name='Drip tray', at=(246, 160), parts=[('tray', 'Drip tray', 1)])],
    'JetRain_v2_A2L_plate2_jet_and_canopy_by_object': [
        dict(name='Canopy cap (prints first)', at=(306, 160), parts=[('canopy_cap', 'Canopy cap', 2)]),
        dict(name='Jet (prints second)', at=(116, 160), parts=[('jet', 'Jet', 3)])],
    'JetRain_v2_A2L_test_kit': [
        dict(name='Kit A pins (stream side)', at=(60, 250), parts=[('@kit_A_pins_male', 'Pins', 1)]),
        dict(name='Kit B sockets 0.15 0.20 0.25', at=(200, 250), parts=[('@kit_B_sockets_0p15_0p20_0p25', 'Sockets', 1)]),
        dict(name='Kit C drip section', at=(165, 110), brim=6, parts=[('@kit_C_drip_section', 'Drip section', 1)])],
    'JetRain_v2_test_kit': [
        dict(name='Kit A pins (stream side)', at=(52, 200), parts=[('@kit_A_pins_male', 'Pins', 1)]),
        dict(name='Kit B sockets 0.15 0.20 0.25', at=(150, 200), parts=[('@kit_B_sockets_0p15_0p20_0p25', 'Sockets', 3)]),
        dict(name='Kit C drip section', at=(128, 90), brim=6, parts=[('@kit_C_drip_section', 'Drip section', 1)])],
}
NS = ('xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" '
      'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p"')

def write(plate, objs, out):
    sub = ['<?xml version="1.0" encoding="UTF-8"?>', f'<model unit="millimeter" xml:lang="en-US" {NS}>',
           ' <metadata name="BambuStudio:3mfVersion">1</metadata>', ' <resources>']
    root_objs, items, cfg, mid, rep = [], [], [], 0, []
    for oi, o in enumerate(objs):
        meshes = [(rotz(trimesh.load(f'{KIT}/{k[1:]}.stl' if k.startswith('@') else f'{W}/{k}.stl'), o.get('rot', 0)), nm, slot) for k, nm, slot in o['parts']]
        allv = np.vstack([m.vertices for m, *_ in meshes]); lo, hi = allv.min(0), allv.max(0); c = (lo + hi) / 2
        comp_ids = []
        for m, nm, slot in meshes:
            mid += 1; comp_ids.append(mid); v = m.vertices - [c[0], c[1], lo[2]]
            sub.append(f'  <object id="{mid}" type="model">\n   <mesh>\n    <vertices>')
            sub += [f'     <vertex x="{x:.4f}" y="{y:.4f}" z="{z:.4f}"/>' for x, y, z in v]
            sub.append('    </vertices>\n    <triangles>')
            sub += [f'     <triangle v1="{a}" v2="{b}" v3="{d}"/>' for a, b, d in m.faces]
            sub.append('    </triangles>\n   </mesh>\n  </object>')
        rep.append(dict(object=o['name'], bed_x=[round(o['at'][0] - (hi[0] - lo[0]) / 2, 1), round(o['at'][0] + (hi[0] - lo[0]) / 2, 1)],
                        bed_y=[round(o['at'][1] - (hi[1] - lo[1]) / 2, 1), round(o['at'][1] + (hi[1] - lo[1]) / 2, 1)], height=round(hi[2] - lo[2], 1)))
        root_objs.append((comp_ids, o, meshes))
    sub += [' </resources>', ' <build/>', '</model>', '']
    res, build = [], []
    for comp_ids, o, meshes in root_objs:
        mid += 1; o['_id'] = mid
        comps = '\n'.join(f'    <component p:path="/3D/Objects/object_1.model" objectid="{i}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>' for i in comp_ids)
        res.append(f'  <object id="{mid}" type="model">\n   <components>\n{comps}\n   </components>\n  </object>')
        build.append(f'  <item objectid="{mid}" transform="1 0 0 0 1 0 0 0 1 {o["at"][0]:.3f} {o["at"][1]:.3f} 0" printable="1"/>')
        parts = '\n'.join(f'''    <part id="{i}" subtype="normal_part">
      <metadata key="name" value="{escape(nm)}"/>
      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>
      <metadata key="extruder" value="{slot}"/>
      <mesh_stat face_count="{len(m.faces)}" edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/>
    </part>''' for i, (m, nm, slot) in zip(comp_ids, meshes))
        extra = (f'    <metadata key="brim_type" value="outer_only"/>\n    <metadata key="brim_width" value="{o["brim"]}"/>\n' if o.get('brim') else '')
        cfg.append(f'''  <object id="{mid}">
    <metadata key="name" value="{escape(o['name'])}"/>
    <metadata key="extruder" value="{meshes[0][2]}"/>
{extra}{parts}
  </object>''')
    root = f'''<?xml version="1.0" encoding="UTF-8"?>
<model unit="millimeter" xml:lang="en-US" {NS}>
 <metadata name="Application">BambuStudio-02.07.01.62</metadata>
 <metadata name="BambuStudio:3mfVersion">1</metadata>
 <metadata name="Title">{escape(plate)}</metadata>
 <metadata name="Designer">Claude for Stefan</metadata>
 <resources>
{chr(10).join(res)}
 </resources>
 <build>
{chr(10).join(build)}
 </build>
</model>
'''
    inst = '\n'.join(f'''    <model_instance>
      <metadata key="object_id" value="{o['_id']}"/>
      <metadata key="instance_id" value="0"/>
      <metadata key="identify_id" value="{n + 1}"/>
    </model_instance>''' for n, (_, o, _) in enumerate(root_objs))
    settings = f'''<?xml version="1.0" encoding="UTF-8"?>
<config>
{chr(10).join(cfg)}
  <plate>
    <metadata key="plater_id" value="1"/>
    <metadata key="plater_name" value="{escape(plate)}"/>
    <metadata key="locked" value="false"/>
{('    <metadata key="print_sequence" value="by object"/>' + chr(10)) if 'by_object' in plate else ''}{inst}
  </plate>
</config>
'''
    ct = '''<?xml version="1.0" encoding="UTF-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
 <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
 <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>
 <Default Extension="config" ContentType="text/xml"/>
</Types>
'''
    def rels(t): return f'''<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
 <Relationship Target="{t}" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>
</Relationships>
'''
    used = sorted({slot for _, o, ms in root_objs for _, _, slot in ms})
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', ct); z.writestr('_rels/.rels', rels('/3D/3dmodel.model'))
        z.writestr('3D/3dmodel.model', root); z.writestr('3D/_rels/3dmodel.model.rels', rels('/3D/Objects/object_1.model'))
        z.writestr('3D/Objects/object_1.model', '\n'.join(sub))
        z.writestr('Metadata/model_settings.config', settings)
        z.writestr('Metadata/filament_colours.json', json.dumps({str(s): {'filament': SLOTS[s][0], 'hex': SLOTS[s][1]} for s in used}, indent=1))
    return rep

summary = {}
for plate, objs in PLATES.items():
    summary[plate] = write(plate, objs, f'{OUT}/{plate}.3mf')
json.dump(summary, open(f'{HERE}/plates.json', 'w'), indent=1)
print(json.dumps(summary, indent=1))
