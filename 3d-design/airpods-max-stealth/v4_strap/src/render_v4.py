"""Chrome-look renders of the covers on stand-in ear cups (Blender 5.3 bpy, Cycles CPU).
Run: /opt/3d/blender-venv/bin/python render_chrome.py"""
import bpy, os, json, math, bmesh
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.dirname(HERE); V1SRC = os.path.join(os.path.dirname(OUT), 'src')
P = json.load(open(os.path.join(V1SRC, 'params.json')))
W, H, R, SK = P['cup_w'], P['cup_h'], P['cup_r'], 14.0  # v3 clips are 14 mm
S = 0.01  # mm -> scene units

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = int(os.environ.get('SAMPLES', 160))
sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = int(os.environ.get('RX', 1600)), int(os.environ.get('RY', 1100))
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'

def mat(name, base, metal, rough, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*base, 1); b.inputs['Metallic'].default_value = metal
    b.inputs['Roughness'].default_value = rough
    if coat: b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = 0.02
    return m
CHROME = mat('chrome', (0.93, 0.94, 0.96), 1.0, 0.035, 0.6)
if os.environ.get('CLAY'): CHROME = mat('clay', (0.55, 0.56, 0.58), 0.0, 0.55)
SILK = bool(os.environ.get('SILK'))
STRAPMAT = CHROME
CANOPY = None
if SILK:   # no-paint version: silver silk PLA jet, black gloss canopy inlay, black PLA strap
    CHROME = mat('silk', (0.78, 0.80, 0.83), 0.75, 0.22)
    CANOPY = mat('canopy', (0.012, 0.012, 0.014), 0.0, 0.12, 0.8)
    STRAPMAT = mat('strap', (0.02, 0.02, 0.022), 0.0, 0.5)
ALU = mat('cup', (0.16, 0.17, 0.19), 0.9, 0.38)          # space-grey anodised stand-in
CUSH = mat('cushion', (0.05, 0.05, 0.055), 0.0, 0.85)
FLOOR = mat('floor', (0.42, 0.43, 0.45), 0.0, 0.35)

def load_stl(path, name):
    import trimesh
    t = trimesh.load(path)
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v * S) for v in t.vertices], [], [tuple(f) for f in t.faces])
    me.update(); ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob)
    # flat shading keeps the facets crisp (that's the look), so no auto-smooth
    return ob

def rounded_block(name, w, h, r, depth, z0, material, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1)
    ob = bpy.context.object; ob.name = name
    ob.scale = (w * S, h * S, depth * S); ob.location = (0, 0, (z0 + depth / 2) * S)
    bpy.ops.object.transform_apply(scale=True)
    md = ob.modifiers.new('b', 'BEVEL'); md.width = r * S; md.segments = 16; md.affect = 'VERTICES'
    md2 = ob.modifiers.new('b2', 'BEVEL'); md2.width = bevel * S; md2.segments = 8; md2.limit_method = 'ANGLE'
    ob.data.materials.append(material)
    for p in ob.data.polygons: p.use_smooth = True
    return ob

def cup_assembly(flip, xoff):
    """Strap + jet (as worn, cup face at z = 0) on a stand-in cup + cushion."""
    parts = []
    files = [('assembled_strap.stl', STRAPMAT), ('assembled_jet.stl', CHROME)] + ([('assembled_canopy.stl', CANOPY)] if SILK else [])
    for fn, mt in files:
        ob = load_stl(os.path.join(HERE, fn), fn); ob.data.materials.append(mt)
        if flip: ob.scale.x = -1
        parts.append(ob)
    cup = rounded_block('cup', W, H, R, 26, -26, ALU, bevel=4)
    cush = rounded_block('cushion', W - 1, H - 1, R, 22, -48, CUSH, bevel=6)
    root = bpy.data.objects.new('grp', None); sc.collection.objects.link(root)
    for o in parts + [cup, cush]: o.parent = root
    root.rotation_euler = (math.radians(90), 0, 0)
    root.location = (xoff, 0, 0)
    return root

l = cup_assembly(False, -0.52)
r = cup_assembly(True, 0.52)
for o in (l, r): o.location.z = (H / 2 + 26) * S
# rotate so the covers face outward to the sides, like headphones on a desk
bpy.ops.mesh.primitive_plane_add(size=20); fl = bpy.context.object; fl.data.materials.append(FLOOR)

# studio: dark world + long softboxes so the chrome has something to reflect
world = bpy.data.worlds.new('w'); sc.world = world; world.use_nodes = True
nt = world.node_tree; bg = nt.nodes['Background']; bg.inputs[1].default_value = 1.0
tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); ramp = nt.nodes.new('ShaderNodeValToRGB')
nt.links.new(tc.outputs['Generated'], sep.inputs[0]) if False else nt.links.new(tc.outputs['Normal'], sep.inputs[0])
nt.links.new(sep.outputs['Z'], ramp.inputs[0]); nt.links.new(ramp.outputs[0], bg.inputs[0])
cr = ramp.color_ramp; cr.interpolation = 'EASE'
cr.elements[0].position = 0.0; cr.elements[0].color = (0.25, 0.26, 0.28, 1)       # below horizon: near-black studio floor
cr.elements[1].position = 1.0; cr.elements[1].color = (0.75, 0.78, 0.85, 1)          # overhead: cool white
e = cr.elements.new(0.06); e.color = (0.85, 0.87, 0.9, 1)                            # bright horizon band
e = cr.elements.new(0.14); e.color = (0.10, 0.105, 0.12, 1)                           # dark band above horizon
e = cr.elements.new(0.45); e.color = (0.42, 0.45, 0.52, 1)
def softbox(name, loc, rot, size, power, color=(1, 1, 1)):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    ob = bpy.context.object; ob.name = name; ob.scale = (size[0], size[1], 1)
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*color, 1); e.inputs[1].default_value = power
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0])
    ob.data.materials.append(m); ob.visible_camera = False
softbox('key', (-1.6, -1.2, 2.2), (math.radians(55), 0, math.radians(-40)), (3.0, 0.5), 9)
softbox('strip_l', (-2.0, 0.6, 0.9), (0, math.radians(-80), 0), (0.35, 3.0), 14)
softbox('strip_r', (2.0, 0.6, 0.9), (0, math.radians(80), 0), (0.35, 3.0), 14, (0.85, 0.9, 1.0))
softbox('top', (0, 0.3, 3.0), (0, 0, 0), (2.5, 2.5), 3)
softbox('front', (0.4, -3.2, 1.6), (math.radians(65), 0, 0), (2.2, 0.6), 6)
softbox('front_low', (-1.2, -2.6, 0.35), (math.radians(85), 0, math.radians(-20)), (0.25, 1.6), 9, (0.9, 0.93, 1.0))
softbox('rim', (0, 2.2, 1.2), (math.radians(-70), 0, 0), (3.0, 0.4), 10, (0.8, 0.85, 1.0))

FLAG = mat('flag', (0.005, 0.005, 0.006), 0.0, 0.9)
for loc, rot, sz in [((-1.7, -1.6, 0.6), (math.radians(90), 0, math.radians(-50)), (1.4, 1.6)),
                     ((1.9, -1.0, 0.8), (math.radians(90), 0, math.radians(60)), (1.0, 1.8)),
                     ((0.3, -2.6, 2.4), (math.radians(40), 0, 0), (1.2, 0.5))]:
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    f = bpy.context.object; f.scale = (sz[0], sz[1], 1); f.data.materials.append(FLAG); f.visible_camera = False
cam_d = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cam_d); sc.collection.objects.link(cam); sc.camera = cam
def look(loc, target, lens=70):
    cam.location = loc; d = Vector(target) - Vector(loc)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); cam_d.lens = lens

shots = [
    ('render_hero_pair.png', (-1.3, -3.0, 2.0), (0, 0, 0.66), 55),
    ('render_front_pair.png', (0, -3.4, 0.75), (0, 0, 0.68), 50),
]
only = os.environ.get('SHOT')
for fn, loc, tgt, lens in shots:
    if only and only not in fn: continue
    look(loc, tgt, lens); sc.render.filepath = os.path.join(OUT, ('clay_' + fn) if os.environ.get('CLAY') else ('nopaint_' + fn) if SILK else fn)
    bpy.ops.render.render(write_still=True); print('wrote', fn)
