"""Renders of the jet rain planter (Blender 5.3 bpy). QUICK=1 -> Workbench check renders; default Cycles.
Run: /opt/3d/blender-venv/bin/python render.py [view ...]   views: hero front side top section plates"""
import bpy, os, sys, json, math
import numpy as np, trimesh
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.dirname(HERE)
REP = json.load(open(f'{HERE}/report.json')); P = REP['params']
S = 0.01
QUICK = bool(os.environ.get('QUICK'))
views = sys.argv[1:] or ['hero', 'front', 'side', 'top']

def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    if True:
        sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 16 if QUICK else int(os.environ.get('SAMPLES', 96))
        sc.cycles.use_denoising = True; sc.cycles.max_bounces = 8; sc.cycles.transmission_bounces = 8
    sc.render.resolution_x, sc.render.resolution_y = int(os.environ.get('RX', 1400)), int(os.environ.get('RY', 1400))
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Base Contrast'
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.30, 0.31, 0.33, 1)
    w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.45
    return sc

def mat(name, base, rough=0.5, metal=0.0, trans=0.0, ior=1.5, sss=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*base, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if trans: b.inputs['Transmission Weight'].default_value = trans; b.inputs['IOR'].default_value = ior
    m.diffuse_color = (*base, 1)
    return m

def load(path, name, material, smooth_angle=None):
    t = trimesh.load(path)
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v * S) for v in t.vertices], [], [tuple(f) for f in t.faces])
    me.update(); ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(material)
    if smooth_angle:
        me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(smooth_angle))
    return ob

def add(prim, mat_, loc, scale=(1, 1, 1), rot=(0, 0, 0), **kw):
    getattr(bpy.ops.mesh, prim)(**kw)
    ob = bpy.context.object; ob.location = loc; ob.scale = scale; ob.rotation_euler = rot
    ob.data.materials.append(mat_)
    for p in ob.data.polygons: p.use_smooth = True
    return ob

def area_light(name, loc, target, size, power, color=(1, 1, 1)):
    ld = bpy.data.lights.new(name, 'AREA'); ld.size = size; ld.energy = power; ld.color = color
    ob = bpy.data.objects.new(name, ld); bpy.context.scene.collection.objects.link(ob); ob.location = loc
    d = Vector(target) - Vector(loc); ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

def camera(loc, target, lens=55, ortho=None):
    cd = bpy.data.cameras.new('cam'); cd.lens = lens
    if ortho: cd.type = 'ORTHO'; cd.ortho_scale = ortho
    ob = bpy.data.objects.new('cam', cd); bpy.context.scene.collection.objects.link(ob); ob.location = loc
    d = Vector(target) - Vector(loc); ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.camera = ob

def scene_assembly(plant=True, rain=True, cut=False):
    pre = 'cut' if cut else 'asm'
    STONE = mat('stone', (0.78, 0.77, 0.74), 0.62)
    JET = mat('jet', (0.035, 0.037, 0.048), 0.58, 0.1)
    WATER = mat('water', (0.55, 0.78, 0.95), 0.06, trans=0.92, ior=1.45)
    DROPC = mat('dropblue', (0.32, 0.62, 0.86), 0.18, trans=0.55, ior=1.45)
    GLASS = mat('canopy', (0.10, 0.22, 0.34), 0.08, trans=0.6, ior=1.5)
    FLOOR = mat('floor', (0.47, 0.45, 0.42), 0.55)
    SOIL = mat('soil', (0.10, 0.075, 0.055), 0.95)
    LEAF = mat('leaf', (0.13, 0.32, 0.12), 0.45)
    LEAF2 = mat('leaf2', (0.38, 0.55, 0.26), 0.5)
    W = f'{HERE}/work'
    objs = {}
    for k, m, sm in [('planter_body', STONE, 35), ('planter_inlay', DROPC, 60), ('jet', JET, None),
                     ('canopy_cap', GLASS, None), ('tray', STONE, 35)]:
        if k == 'planter_inlay' and os.environ.get('NOINLAY'): continue
        objs[k] = load(f'{W}/{pre}_{k}.stl', k, m, sm)
    if cut: load(f'{W}/cut_water.stl', 'water', WATER, None)
    add('primitive_plane_add', FLOOR, (0, 0, -0.0401), size=60)
    if plant:
        add('primitive_cylinder_add', SOIL, (0, 0, 0.86), radius=0.505, depth=0.02, vertices=64)
        rng = np.random.default_rng(3)
        for i in range(34):
            a = rng.uniform(0, 2 * math.pi); r = rng.uniform(0.0, 0.40)
            x, y = r * math.cos(a), r * math.sin(a)
            if x > 0.30: x = 0.30 - rng.uniform(0, 0.1)
            z = 0.92 + rng.uniform(0.05, 0.45) * (1 - r / 0.6)
            ln = rng.uniform(0.15, 0.24)
            tilt = math.radians(rng.uniform(25, 60)); yaw = a + rng.uniform(-0.4, 0.4)
            add('primitive_uv_sphere_add', LEAF if i % 3 else LEAF2, (x, y, z), scale=(ln, ln * 0.48, 0.012),
                rot=(0, -tilt, yaw), segments=24, ring_count=12)
        for i in range(7):
            a = rng.uniform(0, 2 * math.pi)
            add('primitive_cylinder_add', LEAF, (0.12 * math.cos(a), 0.12 * math.sin(a), 1.0), radius=0.012, depth=0.28,
                rot=(math.radians(20) * math.cos(a), math.radians(20) * math.sin(a), 0), vertices=8)
    if rain:
        HB, HC = P['box_h'], P['col_h']
        ex = REP['report']['_bore_exit_heights_mm_above_rim']
        for phi, zh in zip(P['bore_phis'], ex):
            x = P['ax'] + P['bore_rho'] * math.cos(math.radians(phi)); y = P['bore_rho'] * math.sin(math.radians(phi))
            z = HB + zh - 4
            k = 0
            while z > 128:
                rr = 1.7 if k == 0 else 1.45
                d = add('primitive_uv_sphere_add', WATER, (x * S, y * S, z * S), scale=(rr * S, rr * S, rr * 1.35 * S), segments=24, ring_count=12)
                z -= 14 + 6 * k; k += 1
    return objs

def lights():
    area_light('key', (2.6, -3.0, 4.2), (0, 0, 1.2), 2.6, 900)
    area_light('fill', (-3.6, -1.5, 2.0), (0, 0, 1.2), 3.5, 260, (0.9, 0.95, 1.0))
    area_light('rim', (-1.0, 3.5, 3.6), (0, 0, 1.6), 2.0, 520)
    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 6, 0)); bd = bpy.context.object; bd.rotation_euler = (math.radians(90), 0, 0)
    bd.data.materials.append(mat('backdrop', (0.36, 0.37, 0.39), 0.8))

def shot(name):
    name = name + os.environ.get('SUFFIX', '')
    bpy.context.scene.render.filepath = f'{OUT}/{name}.png'
    bpy.ops.render.render(write_still=True); print('wrote', name)

T = (0.0, 0.0, 1.30)
for v in views:
    setup(); lights()
    if v == 'hero':
        scene_assembly(); camera((3.4, -6.2, 4.4), (0.05, 0, 1.30), lens=58); shot('render_hero' + ('_quick' if QUICK else ''))
    elif v == 'hero2':
        scene_assembly(); camera((-2.4, -6.9, 4.0), (0.12, 0, 1.32), lens=58); shot('render_hero_left' + ('_quick' if QUICK else ''))
    elif v == 'parts':
        STONE = mat('stone', (0.78, 0.77, 0.74), 0.62); JET = mat('jet', (0.035, 0.037, 0.048), 0.58, 0.1)
        DROPC = mat('dropblue', (0.32, 0.62, 0.86), 0.18, trans=0.55, ior=1.45); GLASS = mat('canopy', (0.10, 0.22, 0.34), 0.08, trans=0.6, ior=1.5)
        add('primitive_plane_add', mat('floor', (0.47, 0.45, 0.42), 0.55), (0, 0, 0), size=60)
        lay = [('planter_body', STONE, (-0.9, 0.7), 'planter_body'), ('planter_inlay', DROPC, (-0.9, 0.7), 'planter_body'),
               ('tray', STONE, (1.35, 0.7), 'tray'), ('jet', JET, (-0.3, -1.35), 'jet'), ('canopy_cap', GLASS, (1.45, -1.3), 'canopy_cap')]
        for k, m, (x, y), ref in lay:
            c = trimesh.load(f'{HERE}/work/{ref}.stl').bounds.mean(0)
            ob = load(f'{HERE}/work/{k}.stl', k, m, 35 if m is STONE else None)
            ob.location = (x - c[0] * S, y - c[1] * S, 0)
        camera((0.2, -6.6, 7.0), (0.1, -0.1, 0.5), lens=45); shot('render_parts' + ('_quick' if QUICK else ''))
    elif v == 'front':
        scene_assembly(); camera((0.15, -7.5, 1.45), (0.15, 0, 1.30), lens=60); shot('render_front' + ('_quick' if QUICK else ''))
    elif v == 'side':
        scene_assembly(); camera((7.0, -1.2, 2.2), (0.1, 0, 1.35), lens=62); shot('render_side' + ('_quick' if QUICK else ''))
    elif v == 'top':
        scene_assembly(rain=False); camera((-2.6, -3.4, 6.0), (0.1, 0, 2.2), lens=55); shot('render_top' + ('_quick' if QUICK else ''))
    elif v == 'section':
        scene_assembly(plant=False, cut=True); camera((1.2, -6.8, 1.9), (0.35, 0, 1.55), lens=62); shot('render_section' + ('_quick' if QUICK else ''))
    elif v == 'detail':
        scene_assembly(); camera((2.6, -2.2, 2.25), (0.45, 0, 1.75), lens=70); shot('render_detail' + ('_quick' if QUICK else ''))
