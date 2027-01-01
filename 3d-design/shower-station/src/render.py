"""Cycles pictures. blender-python render.py SCENE.json OUT.png   (scene.py writes the json)"""
import bpy, sys, json, math, os
from mathutils import Vector
sc_in = json.load(open(sys.argv[1])); out = sys.argv[2]; S = .01; rad = math.radians
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = int(os.environ.get('SAMPLES', 24)); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 8; sc.cycles.transparent_max_bounces = 12
sc.render.resolution_x, sc.render.resolution_y = sc_in.get('res', [1200, 900]); sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = sc_in.get('exp', .75)
def lin(h): c = [int(h[i:i+2], 16)/255 for i in (1, 3, 5)]; return tuple(x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4 for x in c)
M = {}
def mat(key):
    if key in M: return M[key]
    c, kind = key.split('|'); m = bpy.data.materials.new(key); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*lin(c), 1); b.inputs['Roughness'].default_value = dict(print=.5, gloss=.25, clear=.05, skin=.55, lotion=.4, floor=.45).get(kind, .5)
    if kind == 'clear': b.inputs['Transmission Weight'].default_value = 1; b.inputs['IOR'].default_value = 1.15
    if kind == 'skin': b.inputs['Subsurface Weight'].default_value = .15; b.inputs['Subsurface Radius'].default_value = (.08, .03, .02)
    M[key] = m; return m
for p in sc_in['parts']:
    bpy.ops.wm.stl_import(filepath=p['stl'], global_scale=S, forward_axis='Y', up_axis='Z'); o = bpy.context.object; o.data.materials.clear(); o.data.materials.append(mat(p['mat']))
    for q in o.data.polygons: q.use_smooth = True
    o.data.set_sharp_from_angle(angle=rad(p.get('sharp', 28)))
def area(loc, tg, size, pw):
    l = bpy.data.lights.new('a', 'AREA'); l.energy = pw; l.size = size; o = bpy.data.objects.new('a', l); o.location = loc; o.rotation_euler = (Vector(tg)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
c = sc_in['cam']; tg = Vector(c['at'])*S; pos = Vector(c['from'])*S
cd = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cd); sc.collection.objects.link(co); co.location = pos; co.rotation_euler = (tg-pos).to_track_quat('-Z', 'Y').to_euler(); cd.clip_end = 1000
sc.camera = co
if c.get('ortho'): cd.type = 'ORTHO'; cd.ortho_scale = c['ortho']*S
else: cd.angle = rad(c.get('fov', 24))
bg = sc_in.get('floor', '#D9D4CC'); prof = [(-60, 0)]+[(6+6*math.sin(t/30*math.pi/2), 6-6*math.cos(t/30*math.pi/2)) for t in range(31)]+[(12, 60)]
if bg:
    me = bpy.data.meshes.new('bg'); me.from_pydata([(x, y, z-.005) for y, z in prof for x in (-80, 80)], [], [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(len(prof)-1)]); [setattr(p, 'use_smooth', True) for p in me.polygons]; me.materials.append(mat(bg+'|floor')); sc.collection.objects.link(bpy.data.objects.new('bg', me))
if sc_in.get('tiles'):                                                     # shower wall: 300 x 600 tiles on a grout sheet
    y0 = sc_in['tiles']*S; tw, th, gp = 6.0, 3.0, .025
    for i in range(-3, 4):
        for j in range(-6, 7):
            bpy.ops.mesh.primitive_cube_add(size=1, location=(i*tw+sc_in.get('tx', 0)*S+(j % 2)*tw/2, y0+.05, j*th+sc_in.get('tz', 0)*S)); o = bpy.context.object; o.scale = (tw-gp, .1, th-gp); bpy.ops.object.transform_apply(scale=True)
            b = o.modifiers.new('b', 'BEVEL'); b.width = .012; b.segments = 2; o.data.materials.append(mat(sc_in.get('tile', '#B9C3BD')+'|gloss'))
    bpy.ops.mesh.primitive_plane_add(size=80, location=(0, y0+.02, 0), rotation=(math.pi/2, 0, 0)); bpy.context.object.data.materials.append(mat('#A3ACA6|floor'))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.9, .94, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = sc_in.get('amb', .55)
area((tg.x-5, tg.y-5, 7), tg, 3.5, 420); area((tg.x+6, tg.y-3, 4), tg, 4, 120); area((tg.x+1, tg.y+4, 6), tg, 3, 120)
sc.render.filepath = out; bpy.ops.render.render(write_still=True)
