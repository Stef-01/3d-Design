"""Cycles renders. render.py OUT.png MODE  (MODE = one letter for a single tower, 'lineup', 'cut', 'two' colour study). Plants are stand-ins, not a yield claim."""
import bpy, sys, os, json, math, random
import numpy as np
from mathutils import Vector, Matrix, Euler
R = os.environ.get('RDIR', '/tmp/w/r'); out, mode = sys.argv[1:3]; S = .01
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = int(os.environ.get('SAMPLES', 48)); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6
sc.render.resolution_x, sc.render.resolution_y = int(os.environ.get('RX', 900)), int(os.environ.get('RY', 1200)); sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
def lin(h): c = [int(h[i:i+2], 16)/255 for i in (1, 3, 5)]; return [x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4 for x in c]
def mat(n, h, rough=.5, metal=0, sss=0, layers=False):
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*lin(h), 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if sss: b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (.03, .06, .01)
    if layers:
        w = nt.nodes.new('ShaderNodeTexWave'); w.bands_direction = 'Z'; w.inputs['Scale'].default_value = 157; bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .05; bp.inputs['Distance'].default_value = .001
        g = nt.nodes.new('ShaderNodeNewGeometry'); nt.links.new(g.outputs['Position'], w.inputs['Vector']); nt.links.new(w.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m
M = dict(pod=mat('pod', '#4E7A51', .45), dark=mat('dark', '#1C1C1C', .7), body=mat('body', '#E4E1D8', .42), accent=mat('accent', '#26332D', .45), tub=mat('tub', '#4A4D4C', .6), pvc=mat('pvc', '#F1F1EE', .25), metal=mat('metal', '#C9CCCE', .28, 1.), leaf=mat('leaf', '#4E8A2C', .5, sss=.15), leaf2=mat('leaf2', '#7DAA3E', .5, sss=.15), leaf3=mat('leaf3', '#5B2A35', .5, sss=.1), root=mat('root', '#EFE6CF', .7, sss=.2), floor=mat('floor', '#EDECE8', .8))
def stl(f, m, root):
    bpy.ops.wm.stl_import(filepath=f, global_scale=S, forward_axis='Y', up_axis='Z'); o = bpy.context.object; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); me = o.data; me.materials.clear(); me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(28)); o.parent = root; return o
def leaf_mesh(L, W, curl, ruff, rng):
    n, k = 14, 7; v = []; f = []
    for i in range(n+1):
        t = i/n; w = W*(math.sin(math.pi*min(1, t*.92+.04))**.7)*(.35+.65*min(1, t*1.8)); a = 1.15-curl*t; x = L*(t*math.cos(.9-curl*t*.5)); z = L*(t*math.sin(1.2-curl*t))
        for j in range(k+1):
            s = j/k*2-1; e = abs(s)**2.5*ruff*math.sin(t*22+s*3+rng.random()*.8); v.append((x, s*w, z+abs(s)*w*.35+e))
    for i in range(n):
        for j in range(k): a = i*(k+1)+j; f.append((a, a+1, a+k+2, a+k+1))
    return v, f
def rosette(seed, L, count, m, curl=.75, W=.42):
    rng = random.Random(seed); V = []; F = []
    for c in range(count):
        q = c/count; v, f = leaf_mesh(L*(1-.55*q), L*W*(1-.4*q), curl*(1-.65*q), L*.05, rng); a = c*2.39996+rng.random()*.3; ca, sa = math.cos(a), math.sin(a); o = len(V)
        V += [(x*ca-y*sa, x*sa+y*ca, z) for x, y, z in v]; F += [tuple(i+o for i in g) for g in f]
    me = bpy.data.meshes.new('ros'); me.from_pydata(V, [], F); me.update(); me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    return me
SZ = float(os.environ.get('PLANT', 1.))
PL = [rosette(1, 1.05*SZ, 17, M['leaf2']), rosette(2, .95*SZ, 15, M['leaf']), rosette(3, .9*SZ, 16, M['leaf3']), rosette(4, 1.0*SZ, 18, M['leaf2'], .9)]
def roots(p, az, root, L=.85):
    rng = random.Random(int(az*7+p[2])); cu = bpy.data.curves.new('r', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .009
    a = math.radians(az); d = Vector((-math.cos(a)*math.sin(math.radians(40)), -math.sin(a)*math.sin(math.radians(40)), -math.cos(math.radians(40))))
    for i in range(44):
        s = cu.splines.new('POLY'); n = 14; s.points.add(n-1); q = Vector([x*S for x in p])+d*.8; st = Vector((rng.gauss(0, .06), rng.gauss(0, .06), 0)); dr = Vector((rng.gauss(0, .02), rng.gauss(0, .02), 0)); l = L*rng.uniform(.5, 1)
        for j in range(n): t = j/(n-1); x = q+st+d*(.12*min(1, t*4))+Vector((0, 0, -l*t))+dr*(t*6)+Vector((rng.gauss(0, .008), rng.gauss(0, .008), 0)); s.points[j].co = (*x, 1)
    o = bpy.data.objects.new('roots', cu); cu.materials.append(M['root']); sc.collection.objects.link(o); o.parent = root
def tower(k, x=0, y=0, rot=0, tubh=330, plants=True):
    r = bpy.data.objects.new(k, None); sc.collection.objects.link(r)
    for g in ('body', 'accent', 'tub', 'pvc', 'metal', 'pod', 'dark'):
        f = f'{R}/{k}_{g}.stl'
        if os.path.exists(f): stl(f, M[g], r)
    if plants:
        rng = random.Random(5)
        for i, s in enumerate(json.load(open(f'{R}/{k}_plants.json'))):
            o = bpy.data.objects.new('p', PL[(i*7+i//4) % 4]); sc.collection.objects.link(o); o.parent = r; a = math.radians(s['az']); t = math.radians(30)
            o.location = Vector([q*S for q in s['p']])+Vector((math.cos(a)*math.sin(t), math.sin(a)*math.sin(t), math.cos(t)))*(-.02); o.rotation_euler = (Matrix.Rotation(a, 3, 'Z') @ Matrix.Rotation(t, 3, 'Y') @ Matrix.Rotation(rng.random()*6, 3, 'Z')).to_euler(); sc_ = rng.uniform(.8, 1.05); o.scale = (sc_,)*3
            if k in ('cut', 'cutS'): roots(s['p'], s['az'], r)
    r.location = (x, y, tubh*S); r.rotation_euler = (0, 0, math.radians(rot)); return r
sh = {'S': 330, 'A': 362, 'B': 330, 'C': 330, 'D': 330}
if mode == 'lineup':
    for i, k in enumerate('ABCDS'): tower(k, x=(i-2)*6.1, rot=20 if k in 'CD' else 0, tubh=sh[k])
    tgt, dist, fov, el = (0, 0, 8.4), 60, 31, 4
elif mode == 'cutS': tower('cutS', rot=float(os.environ.get('ROT', 0)), tubh=30); tgt, dist, fov, el = (0, 0, 2.45), 18, 21, 9
elif mode == 'steps':
    for i in range(4): tower(f'st{i}', x=-3.55, tubh=90, plants=False)
    tgt, dist, fov, el = (0, 0, .95), 26, 17.5, 6
elif mode == 'cut': tower('cut', rot=float(os.environ.get('ROT', -45)), tubh=60); tgt, dist, fov, el = (0, 0, 3.0), 18, 26, 12
elif mode == 'S': tower('S', rot=float(os.environ.get('ROT', 8)), tubh=330); tgt, dist, fov, el = (0, 0, 6.55), 40, 21, 5
else: tower(mode, rot=float(os.environ.get('ROT', 22)), tubh=sh[mode], plants=not os.environ.get('BARE')); tgt, dist, fov, el = (0, 0, 8.9), 40, 32, 5
V = []; n = 40; prof = [(-90, 0)]+[(26+22*math.sin(t/n*math.pi/2), 22-22*math.cos(t/n*math.pi/2)) for t in range(n+1)]+[(48, 120)]      # one seamless curved backdrop
me = bpy.data.meshes.new('bg'); me.from_pydata([(x, y, z) for y, z in prof for x in (-150, 150)], [], [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(len(prof)-1)]); [setattr(p, 'use_smooth', True) for p in me.polygons]; me.materials.append(M['floor']); fl = bpy.data.objects.new('bg', me); sc.collection.objects.link(fl)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.86, .87, .88, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .8
def area(loc, tg, size, pw, col=(1, 1, 1)):
    l = bpy.data.lights.new('a', 'AREA'); l.energy = pw; l.size = size; l.color = col; o = bpy.data.objects.new('a', l); o.location = loc; o.rotation_euler = (Vector(tg)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
area((-16, -20, 24), tgt, 10, 7000, (1, .96, .9)); area((22, -10, 12), tgt, 14, 1800, (.9, .95, 1)); area((4, 20, 22), tgt, 10, 3000)
c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); sc.camera = co; e = math.radians(el); co.location = Vector(tgt)+Vector((0, -math.cos(e), math.sin(e)))*dist; co.rotation_euler = (Vector(tgt)-co.location).to_track_quat('-Z', 'Y').to_euler(); c.angle = math.radians(fov); c.clip_end = 1000
sc.render.filepath = out; bpy.ops.render.render(write_still=True)
