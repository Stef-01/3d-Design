"""Writes the print files: one Bambu 3MF per different plate (say how often to print it in the file name) + single-part STLs. export.py WORKDIR"""
import sys, os, json, zipfile, re; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from build import *
W = sys.argv[1]; CO = {1: ('light stone PETG', '#E4E1D8'), 2: ('dark green-black PETG', '#26332D'), 3: ('TPU 95A', '#1C1C1C')}
DIRS = dict(C='1_smartfarm_pick', B='2_your_zip_strengthened', D='3_pvc_pipe_version', K='0_print_this_first'); TITLE = dict(C='SmartFarm tower', B='Zip tower, strengthened', D='PVC pipe tower', K='Test kit')
CRED = 'Contains parts of "Modular Hydroponic Tower" by blove (printables.com/model/720081), CC BY-NC 4.0, modified. Not for sale.'
slot = lambda n: 3 if 'TPU' in n else 2 if n in DARK else 1
def geo(n):
    if n == 'cap':
        m = drop(PARTS['cap']()); b = m.bounding_box(); off = (-(b[0]+b[3])/2, -(b[1]+b[4])/2, 0); raw = PARTS['cap'](); dz = -raw.bounding_box()[2]
        return [('lid', to_tm(raw.translate((off[0], off[1], dz))), 1), ('sprout inlay (first 3 layers)', to_tm(PARTS['cap_inlay']().translate((off[0], off[1], dz))), 2)]
    return [(n.replace('_', ' '), to_tm(part(n)), slot(n))]
NM = dict(tier='tier', dark='dark_parts', light='light_parts', cap='lid_two_colour', tpu='TPU_washers')
for k in 'CBD':
    d = f'{OUT}/print_files/{DIRS[k]}'; os.makedirs(d+'/single_parts_stl', exist_ok=True); lay = json.load(open(f'{W}/{k}.json')); used = {}
    for i, (nm, v) in enumerate(sorted(lay.items(), key=lambda q: ['light', 'tier', 'cap', 'dark', 'tpu'].index(q[0].split('_')[1]))):
        g = {n: geo(n) for n, *_ in v['items']}; used.update(g); _, grp, j = nm.split('_'); f = f"{d}/plate{i+1:02d}_{NM[grp]}{'_'+j if grp in ('dark','light') else ''}_print_{v['copies']}x.3mf"
        write_plate(f, f'{TITLE[k]} {NM[grp].replace("_", " ")} (print {v["copies"]}x)', g, v['items'], CO, CRED if k == 'B' else ''); print(os.path.basename(f), len(v['items']), os.path.getsize(f)//1024, 'KB')
    for n, L in used.items():
        for pn, m, s in L: m.export(f"{d}/single_parts_stl/{n if len(L) == 1 else n+'_'+pn.split(' (')[0].replace(' ', '_')}.stl")
# test kit: everything to print and check before the big parts
def ctr(m): b = m.bounding_box(); return to_tm(m.translate((-(b[0]+b[3])/2, -(b[1]+b[4])/2, -b[2])))
lo, up = joint_coupon(); d = f'{OUT}/print_files/{DIRS["K"]}'; os.makedirs(d+'/single_parts_stl', exist_ok=True)
KIT = dict(joint_lower=(ctr(lo), 60, 60), joint_upper=(ctr(up), 60, 150), pipe_and_light_gauge=(ctr(fit_gauge()), 180, 55), net_cup=(ctr(cup()), 150, 150), pocket_sample=(ctr(port_coupon()), 235, 150))
sx, sy = 165-150, 160-105
write_plate(d+'/test_kit_print_1x.3mf', 'Test kit (print first)', {n: [(n.replace('_', ' '), m, 1)] for n, (m, *_) in KIT.items()}, [(n, 0, x+sx, y+sy) for n, (_, x, y) in KIT.items()], {1: CO[1]})
for n, (m, *_) in KIT.items(): m.export(f'{d}/single_parts_stl/{n}.stl')
trimesh.util.concatenate([m.copy().apply_translation((x+sx, y+sy, 0)) for m, x, y in KIT.values()]).export(W+'/K_all_1.stl')
