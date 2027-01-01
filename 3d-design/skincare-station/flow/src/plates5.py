"""The dune station as ONE long print for the A2L: every part on one plate, PLA.
plates5.py OUT.3mf [grid] [name=value ...]   settings that differ from Bambu's own A2L profile are in TUNE, each with its reason in PRINT_NOTES.md"""
import sys, os, re, zipfile, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, '../../../../skills/3d-design/_check')]
import dune as D, a2l_project as a2, bbl_profile
from dune import *
WHITE, BROWN = '#FFFFFF', '#4F2C1D'; FIL = 'Bambu PLA Basic @BBL A2L 0.4 nozzle'; W_, K = 1, 2; STEADY = '0.20mm Steady @BBL A2L'
TUNE = dict(enable_support='0', brim_type='no_brim', wall_loops='2', sparse_infill_pattern='gyroid', sparse_infill_density='10%', seam_position='aligned', ironing_type='no ironing', layer_height='0.24', reduce_crossing_wall='1', exclude_object='1', prime_tower_brim_width='6', enable_prime_tower='1')
def tuned(extra={}):
    a, b = bbl_profile.load('process', a2.PROCESS), bbl_profile.load('process', STEADY); one = lambda v: v[:1] if isinstance(v, list) else v
    return {**{k: one(b[k]) for k in b if k in a and one(b[k]) != one(a[k]) and k not in ('name', 'setting_id', 'description', 'print_extruder_variant', 'print_extruder_id')}, **TUNE, **extra}
def mid(m, at, deg=0): t = st.tm(m.rotate((0, 0, deg))); b = t.bounds; t.apply_translation([at[0]-(b[0][0]+b[1][0])/2, at[1]-(b[0][1]+b[1][1])/2, -b[0][2]]); return t
def pair(a, b, at):
    a, b = st.tm(a), st.tm(b); e = np.array([np.minimum(a.bounds[0], b.bounds[0]), np.maximum(a.bounds[1], b.bounds[1])]); v = [at[0]-e[:, 0].mean(), at[1]-e[:, 1].mean(), -e[0][2]]
    for q in (a, b): q.apply_translation(v)
    return a, b
EDGE = dict(wall_loops='3', brim_type='outer_only', brim_width='4', brim_object_gap='0.1')                   # small upright parts get a brim
def make(path, h=.6, extra={}, body={}):
    P, T = D.parts(h); up = lambda m: m.rotate((180, 0, 0)); al = []
    a, b = pair(P['body'], add(T.values()), (165, 237.5)); al.append(('dune', [(a, W_), (b, K)], dict(seam_position='back', **body)))
    for n, m, at, o in (("sleeve: Kiehl's", P['jar_ring'], (43, 41), EDGE), ('sleeve: sunscreen', P['sleeve_Sunscreen'], (43, 41), EDGE), ('sleeve: body cream', P['sleeve_Body cream'], (137, 38), EDGE), ('sleeve: toner', P['sleeve_Toner'], (219, 30), EDGE), ('sleeve: face cream', P['sleeve_Face cream'], (270, 30), EDGE), ('sleeve: glycolic acid', P['sleeve_Glycolic acid'], (219, 82), EDGE),
        ('lid 1 end piece', P['key'], (304, 30), {}), ('lid 2 end piece', P['key2'], (318, 30), {}), ('lid 3 end piece', P['key3'], (318, 70), {}), ('steel lid 1', up(P['lid']), (156, 95), {}), ('steel lid 2', up(P['lid2']), (62, 102), {}), ('steel lid 3', up(P['lid3']), (62, 139), {}), ('16 magnet caps', D.cap_card(), (273, 78), {})): al.append((n, [(mid(m, at), W_)], o))
    S_ = a2.settings([WHITE, BROWN], FIL, {**tuned(extra), 'textured_plate_temp': ['60']*2, 'textured_plate_temp_initial_layer': ['60']*2, 'wipe_tower_x': ['262'], 'wipe_tower_y': ['107']}); tmp = path+'.tmp'; a2.write(tmp, [i for _, i, _ in al], S_)
    with zipfile.ZipFile(tmp) as a, zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as b:
        for i in a.infolist():
            d = a.read(i)
            if i.filename == 'Metadata/model_settings.config':
                x = d.decode()
                for i_, (name, _, o) in enumerate(al, 1): x = x.replace(f'<metadata key="name" value="item {i_}"/>', f'<metadata key="name" value="{name.replace(chr(39), "&apos;")}"/>'+''.join(f'<metadata key="{k}" value="{v}"/>' for k, v in o.items()), 1)
                d = x.replace('key="plater_name" value=""', 'key="plater_name" value="1 Everything, one long print"').encode()
            b.writestr(i.filename, d)
    os.remove(tmp); print(path, len(al), 'parts')
if __name__ == '__main__': make(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else .6, dict(v.split('=') for v in sys.argv[3:]))
