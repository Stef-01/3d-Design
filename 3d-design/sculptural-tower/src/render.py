"""Cycles renders. render.py SCENEDIR OUT.png MODE   MODE = match (his photo's angle), name (from a person's eye: EYE, DIST, SIDE in mm and degrees, LEAVES = file from export_leaves.py), size (big and small side by side), cut, explode, top. Plants are stand-ins, not a yield claim."""
import bpy, sys, math, os, json, random
from mathutils import Vector, Matrix
d, out, mode = sys.argv[1:4]; S = .01; rad = math.radians
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = int(os.environ.get('SAMPLES', 40)); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5
sc.render.resolution_x, sc.render.resolution_y = int(os.environ.get('RX', 900)), int(os.environ.get('RY', 1200)); sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
def mat(n, c, r=.5, sss=0, alpha=1):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; b.inputs['Alpha'].default_value = alpha
    if sss: b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (.03, .05, .02)
    return m
W = mat('white', (.82, .82, .815), .42); TK = mat('tank', (.82, .82, .815), .6); nt = TK.node_tree; n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 38; n.inputs['Detail'].default_value = 2; b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .45; b.inputs['Distance'].default_value = .012; g = nt.nodes.new('ShaderNodeNewGeometry')
nt.links.new(g.outputs['Position'], n.inputs['Vector']); nt.links.new(n.outputs['Fac'], b.inputs['Height']); nt.links.new(b.outputs['Normal'], nt.nodes['Principled BSDF'].inputs['Normal'])
GP = mat('pvc', (.55, .57, .60), .35); CUTF = mat('cutface', (.80, .27, .05), .7); BK = mat('black', (.015, .015, .015), .45); WA = mat('water', (.05, .32, .75), .12, alpha=.62); L1 = mat('l1', (.10, .30, .045), .5, .12); L2 = mat('l2', (.24, .42, .07), .5, .12); L3 = mat('l3', (.12, .03, .045), .5, .1); RT = mat('root', (.86, .78, .62), .7, .1)
def smooth(o, a=30):
    for p in o.data.polygons: p.use_smooth = True
    o.data.set_sharp_from_angle(angle=rad(a))
def stl(f, m, root, dz=0):
    bpy.ops.wm.stl_import(filepath=f, global_scale=S, forward_axis='Y', up_axis='Z'); o = bpy.context.object; o.data.materials.clear(); o.data.materials.append(m); smooth(o); o.location.z += dz; o.parent = root; return o
def leaf(L, w0, curl, ruff, rng):
    n_, k = 12, 6; v = []; f = []
    for i in range(n_+1):
        t = i/n_; w = w0*(math.sin(math.pi*min(1, t*.92+.04))**.7)*(.35+.65*min(1, t*1.8)); x = L*t*math.cos(.9-curl*t*.5); z = L*t*math.sin(1.2-curl*t)
        for j in range(k+1): s = j/k*2-1; v.append((x, s*w, z+abs(s)*w*.35+abs(s)**2.5*ruff*math.sin(t*22+s*3+rng.random()*.8)))
    for i in range(n_):
        for j in range(k): a = i*(k+1)+j; f.append((a, a+1, a+k+2, a+k+1))
    return v, f
def rosette(seed, L, count, m, curl=.8):
    rng = random.Random(seed); V = []; F = []
    for c in range(count):
        q = c/count; v, f = leaf(L*(1-.55*q), L*.42*(1-.4*q), curl*(1-.65*q), L*.05, rng); a = c*2.39996+rng.random()*.3; ca, sa = math.cos(a), math.sin(a); o = len(V); V += [(x*ca-y*sa, x*sa+y*ca, z) for x, y, z in v]; F += [tuple(i+o for i in g_) for g_ in f]
    me = bpy.data.meshes.new('r'); me.from_pydata(V, [], F); me.update(); me.materials.append(m); [setattr(p, 'use_smooth', True) for p in me.polygons]; return me
PL = None
def plants(info, root, only=None, roots=False, size=1.15):
    global PL
    if PL is None: PL = [rosette(1, size, 17, L2), rosette(2, size*.95, 15, L1), rosette(3, size*.85, 16, L3), rosette(4, size, 18, L2, .9)]
    rng = random.Random(5)
    for i, s in enumerate(info['sites']):
        a = rad(s['az']); t = rad(32); p = Vector((s['r']*math.cos(a), s['r']*math.sin(a), s['z']))*S; sel = only is None or only(s)
        if sel:
            o = bpy.data.objects.new('p', PL[(i*7+i//3) % 4]); sc.collection.objects.link(o); o.parent = root; o.location = p-Vector((math.cos(a), math.sin(a), 1))*.03; o.rotation_euler = (Matrix.Rotation(a, 3, 'Z') @ Matrix.Rotation(t, 3, 'Y') @ Matrix.Rotation(rng.random()*6, 3, 'Z')).to_euler(); o.scale = (rng.uniform(.85, 1.05),)*3
        if roots and sel:
            cu = bpy.data.curves.new('r', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .007; q = p-Vector((math.cos(a), math.sin(a), 1))*.42
            for j in range(26):
                sp = cu.splines.new('POLY'); sp.points.add(11); l = rng.uniform(.45, 1.05); dx, dy = rng.gauss(0, .1), rng.gauss(0, .1); wx, wy = rng.gauss(0, .1), rng.gauss(0, .1); inn = -.18
                for k in range(12): u = k/11; sp.points[k].co = (q.x+math.cos(a)*inn*u+dx*u+wx+rng.gauss(0, .006), q.y+math.sin(a)*inn*u+dy*u+wy+rng.gauss(0, .006), q.z-l*u, 1)
            o = bpy.data.objects.new('roots', cu); cu.materials.append(RT); sc.collection.objects.link(o); o.parent = root
def tower(d, x=0, y=0, rot=-37, plant=False, explode=0, **k):
    info = json.load(open(d+'/scene.json')); r = bpy.data.objects.new('t', None); sc.collection.objects.link(r)
    for p in info['parts']:
        if mode in ('match', 'size', 'top') and p['group'] in ('pump', 'pipe'): continue
        e = p['level']*explode; m = dict(tank=TK, pump=BK, pipe=GP).get(p['group'], W)
        if explode and p['group'] in ('pipe',): continue
        o = stl(f"{d}/{p['name']}.stl", m, r, e)
        if mode == 'cut' and p['group'] not in ('pump', 'pipe'):      # colour the sawn faces
            o.data.materials.append(CUTF); ca = rad(float(os.environ.get('CUTA', 285))); n1 = Vector((-math.sin(ca), math.cos(ca), 0)); n2 = Vector((math.cos(ca), math.sin(ca), 0))
            for f in o.data.polygons:
                c = f.center
                if (abs(f.normal.dot(n1)) > .999 and abs(c.dot(n1))*o.scale.x < .004) or (abs(f.normal.dot(n2)) > .999 and abs(c.dot(n2))*o.scale.x < .004): f.material_index = 1; f.use_smooth = False
        if explode and p['group'] == 'basket':
            a = math.atan2(*[sum(v.co[i] for v in o.data.vertices)/len(o.data.vertices) for i in (1, 0)]); o.location += Vector((math.cos(a), math.sin(a), 1))*.75
    if plant: plants(info, r, **k)
    r.location = (x, y, 0); r.rotation_euler = (0, 0, rad(rot)); return info, r
def area(loc, tg, size, pw, col=(1, 1, 1)):
    l = bpy.data.lights.new('a', 'AREA'); l.energy = pw; l.size = size; l.color = col; o = bpy.data.objects.new('a', l); o.location = loc; o.rotation_euler = (Vector(tg)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
def cam(tz, dist, el, fov, x=0): c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); e = rad(el); o.location = (x, -dist*math.cos(e), tz+dist*math.sin(e)); o.rotation_euler = (Vector((x, 0, tz))-o.location).to_track_quat('-Z', 'Y').to_euler(); c.angle = rad(fov); c.clip_end = 2000; sc.camera = o
def floor(col, rough=.55):
    prof = [(-60, 0)]+[(14+12*math.sin(t/30*math.pi/2), 12-12*math.cos(t/30*math.pi/2)) for t in range(31)]+[(26, 90)]; me = bpy.data.meshes.new('bg'); me.from_pydata([(x, y, z) for y, z in prof for x in (-90, 90)], [], [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(len(prof)-1)]); [setattr(p, 'use_smooth', True) for p in me.polygons]; me.materials.append(mat('floor', col, rough)); sc.collection.objects.link(bpy.data.objects.new('bg', me))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.78, .86, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = float(os.environ.get('AMB', .5))
if mode == 'match': i, _ = tower(d); H = i['top']*S; floor((.10, .12, .145)); cam(H*.47, 23, 14, 23.5)
elif mode == 'name':
    import numpy as np; i, r = tower(d, rot=float(os.environ.get('SIDE', -18))); H = i['top']*S; floor((.30, .33, .35)); q = np.load(os.environ['LEAVES']); L_ = {}
    for c in np.unique(q['c'], axis=0):        # leaves as the simulation draws them on harvest day, one mesh per colour
        t = q['v'][(q['c'] == c).all(1)]*S; me = bpy.data.meshes.new('l'); me.from_pydata(t.reshape(-1, 3).tolist(), [], np.arange(t.shape[0]*3).reshape(-1, 3).tolist()); me.update(); me.materials.append(mat('l', tuple(float(x) for x in c), .5, .1)); o = bpy.data.objects.new('l', me); sc.collection.objects.link(o); o.parent = r
    e, D_ = float(os.environ['EYE'])*S, float(os.environ['DIST'])*S; a_ = float(os.environ.get('AIM', 520))*S; c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); o.location = (0, -D_, e); o.rotation_euler = (Vector((0, 0, a_))-o.location).to_track_quat('-Z', 'Y').to_euler(); c.angle = rad(float(os.environ.get('FOV', 40))); c.clip_end = 2000; sc.camera = o
elif mode == 'size':
    i, _ = tower(d, x=-2.55, plant=True); j, _ = tower(sys.argv[4], x=3.0); H = i['top']*S; floor((.30, .33, .35)); cam(H*.5, 34, 7, 21.5)
elif mode == 'explode': i, _ = tower(d, explode=.95); H = i['top']*S+.95*9; floor((.10, .12, .145)); cam(H*.48, 52, 10, 21.5)
elif mode == 'top': i, _ = tower(d, rot=float(os.environ.get('ROT', 236))); H = i['top']*S; floor((.10, .12, .145)); cam(H*.52, 19, 38, 27)
elif mode == 'cut':
    R0 = float(os.environ.get('ROT', -60)); cz = rad(330); i, r = tower(d, rot=R0, plant=True, roots=True, size=.95, only=lambda s: not (285 < s['az'] % 360 < 375 or s['az'] % 360 < 15)); H = i['top']*S; floor((.16, .19, .21)); cam(H*.5, 30, 9, 24.5)
    # water in the tank, streams from the dish
    bpy.ops.wm.stl_import(filepath=d+'/water.stl', global_scale=S, forward_axis='Y', up_axis='Z'); o = bpy.context.object; o.data.materials.clear(); o.data.materials.append(WA); o.parent = r
    cu = bpy.data.curves.new('w', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .017
    for x, y, z0, z1 in json.load(open(d+'/streams.json')): sp = cu.splines.new('POLY'); sp.points.add(1); sp.points[0].co = (x*S, y*S, z0*S, 1); sp.points[1].co = (x*S, y*S, z1*S, 1)
    o = bpy.data.objects.new('w', cu); cu.materials.append(WA); sc.collection.objects.link(o); o.parent = r
area((-11, -7, H+6), (0, 0, H*.42), 2.4, 2700*float(os.environ.get('KEY', .78)), (1, .96, .9)); area((10, -4, H+2), (0, 0, H*.4), 6, 420, (.86, .92, 1)); area((2, 12, H+5), (0, 0, H*.5), 5, 700)
sc.render.filepath = out; bpy.ops.render.render(write_still=True)
