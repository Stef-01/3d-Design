"""Bambu Studio-style 3MF, one plate per file, every part already placed on the A2L bed and assigned to a filament slot.
No printer or process preset is embedded, so Bambu Studio keeps the A2L presets you have selected."""
import json, zipfile
from xml.sax.saxutils import escape
from math import cos, sin, radians
NS = ('xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" '
      'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p"')
H = '<?xml version="1.0" encoding="UTF-8"?>\n'
def rels(t): return H+f'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n <Relationship Target="{t}" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>\n'
CT = H+'''<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
 <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
 <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>
 <Default Extension="config" ContentType="text/xml"/>
 <Default Extension="json" ContentType="application/json"/>
</Types>
'''
BRIM = ('pocket',)     # stand on narrow hook ends: 8 mm brim
SOLID = ('arm',)      # these carry the tower: print them solid
def write_plate(out, title, geo, items, colours, credit='', settings=None):
    """geo: {name: [(part name, trimesh, slot), ...]}; items: [(name, angle, x, y)]; colours: {slot: (label, hex)}"""
    sub = [H+f'<model unit="millimeter" xml:lang="en-US" {NS}>', ' <metadata name="BambuStudio:3mfVersion">1</metadata>', ' <resources>']; ids = {}; n = 0
    for name in dict.fromkeys(i[0] for i in items):
        ids[name] = []
        for pn, m, slot in geo[name]:
            n += 1; ids[name].append((n, pn, slot, len(m.faces)))
            sub.append(f'  <object id="{n}" type="model">\n   <mesh>\n    <vertices>'); sub += [f'     <vertex x="{x:.4f}" y="{y:.4f}" z="{z:.4f}"/>' for x, y, z in m.vertices]
            sub.append('    </vertices>\n    <triangles>'); sub += [f'     <triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in m.faces]; sub.append('    </triangles>\n   </mesh>\n  </object>')
    sub += [' </resources>', ' <build/>', '</model>', '']
    res = bld = objs = inst = ''; cnt = {}
    for j, (name, a, x, y) in enumerate(items):
        o = n+1+j; c, s = cos(radians(a)), sin(radians(a)); cnt[name] = cnt.get(name, 0)+1
        res += f'  <object id="{o}" type="model">\n   <components>\n'+''.join(f'    <component p:path="/3D/Objects/object_1.model" objectid="{i}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n' for i, *_ in ids[name])+'   </components>\n  </object>\n'
        bld += f'  <item objectid="{o}" transform="{c:.6f} {s:.6f} 0 {-s:.6f} {c:.6f} 0 0 0 1 {x:.3f} {y:.3f} 0" printable="1"/>\n'
        objs += f'  <object id="{o}">\n    <metadata key="name" value="{escape(name)} {cnt[name]}"/>\n    <metadata key="extruder" value="{ids[name][0][2]}"/>\n    <metadata key="wall_loops" value="4"/>\n'+('    <metadata key="brim_type" value="outer_only"/>\n    <metadata key="brim_width" value="8"/>\n' if name in BRIM else '')+('    <metadata key="sparse_infill_density" value="100%"/>\n' if name in SOLID else '')+''.join(
            f'    <part id="{i}" subtype="normal_part">\n      <metadata key="name" value="{escape(pn)}"/>\n      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n      <metadata key="extruder" value="{sl}"/>\n      <mesh_stat face_count="{fc}" edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/>\n    </part>\n' for i, pn, sl, fc in ids[name])+'  </object>\n'
        inst += f'    <model_instance>\n      <metadata key="object_id" value="{o}"/>\n      <metadata key="instance_id" value="0"/>\n      <metadata key="identify_id" value="{j+1}"/>\n    </model_instance>\n'
    root = H+f'<model unit="millimeter" xml:lang="en-US" {NS}>\n <metadata name="Application">BambuStudio-02.07.01.62</metadata>\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n <metadata name="Title">{escape(title)}</metadata>\n <metadata name="Description">{escape(credit)}</metadata>\n <resources>\n{res} </resources>\n <build>\n{bld} </build>\n</model>\n'
    st = H+f'<config>\n{objs}  <plate>\n    <metadata key="plater_id" value="1"/>\n    <metadata key="plater_name" value="{escape(title)}"/>\n    <metadata key="locked" value="false"/>\n{inst}  </plate>\n</config>\n'
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', CT); z.writestr('_rels/.rels', rels('/3D/3dmodel.model')); z.writestr('3D/3dmodel.model', root)
        z.writestr('3D/_rels/3dmodel.model.rels', rels('/3D/Objects/object_1.model')); z.writestr('3D/Objects/object_1.model', '\n'.join(sub))
        if settings: z.writestr('Metadata/project_settings.config', json.dumps(settings, indent=1)); z.writestr('Metadata/model_settings.config', st); return       # a full A2L project
        z.writestr('Metadata/model_settings.config', st); z.writestr('Metadata/filament_colours.json', json.dumps({str(k): dict(part=v[0], hex=v[1]) for k, v in colours.items()}, indent=1))
