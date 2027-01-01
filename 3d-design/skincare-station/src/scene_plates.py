"""Picture of the two plates as they sit in the one file. scene_plates.py FILE.3mf WORKDIR"""
import sys, json, os, trimesh, zipfile, re, numpy as np
f, W = sys.argv[1:3]; os.makedirs(W, exist_ok=True); z = zipfile.ZipFile(f); main = z.read('3D/3dmodel.model').decode(); cfg = z.read('Metadata/model_settings.config').decode(); parts = {1: [], 2: []}
for oid, tr in re.findall(r'<item objectid="(\d+)".*?transform="([^"]+)"', main):
    t = np.array([float(v) for v in tr.split()[9:]]); x = z.read(f'3D/Objects/object_{oid}.model').decode(); pl = 2 if t[0] > 360 else 1; t[0] -= 396*(pl == 2)
    for pid, body in re.findall(r'<object id="(\d+)".*?<mesh>(.*?)</mesh>', x, re.S):
        v = np.array(re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"', body), float)+t; q = np.array(re.findall(r'v1="(\d+)" v2="(\d+)" v3="(\d+)"', body), int); n = f'{W}/{pid}.stl'; trimesh.Trimesh(v, q).export(n)
        ex = re.search(rf'<part id="{pid}".*?key="extruder" value="(\d)"', cfg, re.S).group(1); v2=trimesh.Trimesh(v,q); trimesh.Trimesh(*trimesh.remesh.subdivide_to_size(v2.vertices,v2.faces,4) if len(q)<20000 else (v,q)).export(n); parts[pl].append(dict(stl=n, mat=('#F4F2EE' if ex == '1' else '#4F2C1D')+'|print', sharp=28))
bed = trimesh.creation.box((330, 320, 2)); bed.apply_translation((165, 160, -1.1)); bed.export(f'{W}/bed.stl')
for p in (1, 2): json.dump(dict(parts=parts[p]+[dict(stl=f'{W}/bed.stl', mat='#8A8C8E|print', sharp=28)], cam={'from': [165, 159, 1200], 'at': [165, 160, 0], 'ortho': 352}, res=[1100, 1070]), open(f'{W}/plate{p}.json', 'w'))
