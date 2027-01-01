"""v4 retargeted to the Bambu Lab A2L Combo (330 x 320 x 325 mm, one nozzle, AMS Lite).
Makes:
  - canopy inlays (dark glass) that fill the jet's canopy recess flush, for a no-paint multicolour version
  - plates: one-colour (paint) set, two-colour jets, straps on their own plate, single-strap fit test
  - each plate as a Bambu Studio 3MF (parts pre-assigned to AMS slots) and a PrusaSlicer 3MF (for the build tests here)
Run after build_v4.py: /opt/3d/venv/bin/python build_a2l.py"""
import os, sys, json, zipfile, numpy as np, trimesh, manifold3d as mf
from xml.sax.saxutils import escape
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.dirname(HERE); A2L = os.path.join(OUT, 'a2l')
sys.path.insert(0, HERE); import build_v4 as v4
v3, v1 = v4.v3, v4.v1
BED = (330.0, 320.0); os.makedirs(os.path.join(A2L, 'stl'), exist_ok=True)


def canopy_inlay_raw():
    """Exactly the material the canopy recess removed, minus the centre frame, in the jet's own frame."""
    J = v3.jet()
    L, S = v3.JL / 2, v3.JS / 2
    can = [(0.66 * L, 0), (0.44 * L, 0.11 * S), (0.22 * L, 0.10 * S), (0.22 * L, -0.10 * S), (0.44 * L, -0.11 * S)]
    mull = v3.ccw_prism([(0.64 * L, -0.55), (0.64 * L, 0.55), (0.20 * L, 0.55), (0.20 * L, -0.55)], -5, 40)
    region = v3.ccw_prism(can, -5, 40) - mull
    return (region ^ J.hull()) - J


def place_like_jet(M, flip=False):
    M = M.scale((1, 1, v4.JZ4)).rotate((0, 0, 68.0)).translate((0.0, -0.20 * v4.b, v4.STRAP_T - v4.CHANNEL_D))
    return M.mirror((1, 0, 0)) if flip else M


def tm(M): return v1.to_tm(M)


jetL = v4.jet_on_strap(); jetR = jetL.mirror((1, 0, 0))
inL = place_like_jet(canopy_inlay_raw()); inR = inL.mirror((1, 0, 0))
# body for the 2-colour version = jet minus inlay (inlay sits in the recess, so they don't overlap)
dz = -tm(jetL).bounds[0, 2]                     # lift so the belly sits on the bed
parts = {}
for k, M in [('jet_left', jetL), ('jet_right', jetR), ('canopy_left', inL), ('canopy_right', inR)]:
    t = tm(M); t.apply_translation([0, 0, dz]); parts[k] = t
strap = trimesh.load(os.path.join(OUT, 'stl', 'AirPodsMax_v4_strap_print_on_side.stl'))
for k, t in parts.items(): t.export(os.path.join(A2L, 'stl', f'AirPodsMax_v4_{k}.stl'))
inlay_band = [round(float(parts['canopy_left'].bounds[0, 2]), 2), round(float(parts['canopy_left'].bounds[1, 2]), 2)]


def arrange(groups, gap=10.0):
    """groups: list of lists of (mesh, slot, name) that must move together (a jet and its inlay). Simple row packing."""
    placed, x, y, rowh = [], 15.0, 15.0, 0.0
    for g in groups:
        lo = np.min([m.bounds[0] for m, _, _ in g], axis=0); hi = np.max([m.bounds[1] for m, _, _ in g], axis=0)
        w, h = hi[0] - lo[0], hi[1] - lo[1]
        if x + w > BED[0] - 15: x, y, rowh = 15.0, y + rowh + gap, 0.0
        off = np.array([x - lo[0], y - lo[1], -lo[2]])
        for m, slot, name in g:
            q = m.copy(); q.apply_translation(off); placed.append((q, slot, name))
        x += w + gap; rowh = max(rowh, h)
    allb = np.vstack([q.bounds for q, _, _ in placed])
    fits = bool(allb[:, :2].min() >= 0 and allb[:, 0].max() <= BED[0] and allb[:, 1].max() <= BED[1] and allb[:, 2].max() <= 325)
    return placed, fits


def write_prusa_3mf(placed, path):
    """PrusaSlicer 3MF: one object per part, extruder set per object."""
    objs, cfg, items = [], [], []
    for i, (m, slot, name) in enumerate(placed, 1):
        v = '\n'.join(f'<vertex x="{a:.4f}" y="{b:.4f}" z="{c:.4f}"/>' for a, b, c in m.vertices)
        f = '\n'.join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in m.faces)
        objs.append(f'<object id="{i}" type="model"><mesh><vertices>{v}</vertices><triangles>{f}</triangles></mesh></object>')
        items.append(f'<item objectid="{i}" transform="1 0 0 0 1 0 0 0 1 0 0 0" printable="1"/>')
        cfg.append(f'<object id="{i}" instances_count="1"><metadata type="object" key="name" value="{escape(name)}"/>'
                   f'<metadata type="object" key="extruder" value="{slot}"/>'
                   f'<volume firstid="0" lastid="{len(m.faces) - 1}"><metadata type="volume" key="name" value="{escape(name)}"/>'
                   f'<metadata type="volume" key="extruder" value="{slot}"/></volume></object>')
    model = ('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" '
             'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:slic3rpe="http://schemas.slic3r.org/3mf/2017/06">'
             '<metadata name="slic3rpe:Version3mf">1</metadata><resources>' + ''.join(objs) + '</resources><build>' + ''.join(items) + '</build></model>')
    ct = ('<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
          '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
          '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
    rels = ('<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', ct); z.writestr('_rels/.rels', rels); z.writestr('3D/3dmodel.model', model)
        z.writestr('Metadata/Slic3r_PE_model.config', '<?xml version="1.0" encoding="utf-8"?>\n<config>' + ''.join(cfg) + '</config>')


def write_bambu_3mf(placed, path, title, colours):
    """Bambu Studio 3MF: each jet is one object with its canopy as a second part on AMS slot 2. Keeps your own A2L presets."""
    import importlib.util
    NS = ('xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" '
          'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p"')
    # group placed parts into objects: a jet and its inlay share an object
    objs = {}
    for m, slot, name in placed:
        key = name.replace('canopy', 'jet') if name.startswith('canopy') else name
        objs.setdefault(key, []).append((m, slot, name))
    sub_objs, comp_objs, build, settings, pid, oid = [], [], [], [], 0, 1000
    for key, plist in objs.items():
        comps, parts_cfg = [], []
        c = np.mean(np.vstack([m.bounds for m, _, _ in plist]), axis=0); c[2] = 0
        for m, slot, name in plist:
            pid += 1
            v = '\n'.join(f'     <vertex x="{a:.4f}" y="{b:.4f}" z="{cc:.4f}"/>' for a, b, cc in (m.vertices - c))
            f = '\n'.join(f'     <triangle v1="{a}" v2="{b}" v3="{cc}"/>' for a, b, cc in m.faces)
            sub_objs.append(f'  <object id="{pid}" type="model">\n   <mesh>\n    <vertices>\n{v}\n    </vertices>\n    <triangles>\n{f}\n    </triangles>\n   </mesh>\n  </object>')
            comps.append(f'    <component p:path="/3D/Objects/object_1.model" objectid="{pid}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>')
            parts_cfg.append(f'    <part id="{pid}" subtype="normal_part">\n      <metadata key="name" value="{escape(name)}"/>\n'
                             f'      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n      <metadata key="extruder" value="{slot}"/>\n    </part>')
        oid += 1
        comp_objs.append(f'  <object id="{oid}" type="model">\n   <components>\n' + '\n'.join(comps) + '\n   </components>\n  </object>')
        build.append(f'  <item objectid="{oid}" transform="1 0 0 0 1 0 0 0 1 {c[0]:.3f} {c[1]:.3f} 0" printable="1"/>')
        settings.append(f'  <object id="{oid}">\n    <metadata key="name" value="{escape(key)}"/>\n    <metadata key="extruder" value="{plist[0][1]}"/>\n' + '\n'.join(parts_cfg) + '\n  </object>')
    sub = '<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" ' + NS + '>\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n <resources>\n' + '\n'.join(sub_objs) + '\n </resources>\n <build/>\n</model>\n'
    root = ('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" ' + NS + '>\n'
            ' <metadata name="Application">BambuStudio-02.07.01.62</metadata>\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n'
            f' <metadata name="Title">{escape(title)}</metadata>\n <resources>\n' + '\n'.join(comp_objs) + '\n </resources>\n <build>\n' + '\n'.join(build) + '\n </build>\n</model>\n')
    cfg = '<?xml version="1.0" encoding="UTF-8"?>\n<config>\n' + '\n'.join(settings) + '\n</config>\n'
    ct = ('<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n'
          ' <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n'
          ' <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n'
          ' <Default Extension="config" ContentType="text/xml"/>\n <Default Extension="json" ContentType="application/json"/>\n</Types>\n')
    def rels(t): return ('<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
                         f' <Relationship Target="{t}" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>\n')
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', ct); z.writestr('_rels/.rels', rels('/3D/3dmodel.model'))
        z.writestr('3D/3dmodel.model', root); z.writestr('3D/_rels/3dmodel.model.rels', rels('/3D/Objects/object_1.model'))
        z.writestr('3D/Objects/object_1.model', sub); z.writestr('Metadata/model_settings.config', cfg)
        z.writestr('Metadata/filament_colours.json', json.dumps(colours, indent=1))


SILVER, BLACK = '#C8CCD2', '#1A1A1E'
plates = {
    # one colour, for chrome paint: both jets (canopy left as a recess) + both straps
    'A2L_plate1_paint_version_jets_and_straps_1colour': ([[(parts['jet_left'], 1, 'jet_left')], [(parts['jet_right'], 1, 'jet_right')],
                                                          [(strap, 1, 'strap_1')], [(strap, 1, 'strap_2')]], {'1': 'grey or any PLA for priming'}),
    # no paint: silver silk jets with dark canopy inlays (2 colours on one plate)
    'A2L_plate2_nopaint_jets_silver_dark_canopy_2colour': ([[(parts['jet_left'], 1, 'jet_left'), (parts['canopy_left'], 2, 'canopy_left')],
                                                            [(parts['jet_right'], 1, 'jet_right'), (parts['canopy_right'], 2, 'canopy_right')]],
                                                           {'1': 'silver silk PLA ' + SILVER, '2': 'black PLA ' + BLACK}),
    # straps on their own plate in their own colour: no purging
    'A2L_plate3_nopaint_straps_black': ([[(strap, 1, 'strap_1')], [(strap, 1, 'strap_2')]], {'1': 'black PLA (or match your cups)'}),
    'A2L_fit_test_one_strap': ([[(strap, 1, 'strap_fit_test')]], {'1': 'any PLA'}),
}
rep = dict(inlay_z_band_mm=inlay_band, inlay_volume_cm3=round(parts['canopy_left'].volume / 1000, 3), plates={})
for name, (groups, colours) in plates.items():
    placed, fits = arrange(groups)
    write_bambu_3mf(placed, os.path.join(A2L, f'AirPodsMax_v4_{name}.3mf'), name, colours)
    write_prusa_3mf(placed, os.path.join(HERE, f'_prusa_{name}.3mf'))
    allb = np.vstack([q.bounds for q, _, _ in placed])
    rep['plates'][name] = dict(fits_A2L_bed=fits, footprint_mm=np.round(allb[:, :2].max(0) - allb[:, :2].min(0), 1).tolist(), parts=len(placed))
json.dump(rep, open(os.path.join(HERE, 'a2l_report.json'), 'w'), indent=1)
print(json.dumps(rep, indent=1))
