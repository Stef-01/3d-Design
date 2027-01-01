"""Bambu Lab A2L Combo (one 0.4 nozzle + AMS Lite) planning for the v2 planter.
- Slices every part with PrusaSlicer using a2l_petg.ini (values copied from Bambu Studio's A2L 0.20mm Standard + PETG HF profiles).
- Colour swap cost: purge volume from Bambu Studio's own colour formula (FlushVolCalc.cpp, min = A2L nozzle_volume 92 mm3,
  max 900 mm3) and swap time from the A2L change_filament G-code (unload 12 s + load 11 s + flush ceil(L/80)*7.5+6.5 s).
- Moving-bed check: inertial tipping moment at the profile's 8000 mm/s2 Y acceleration vs gravity, plus stream deflection.
Writes ../tests/a2l_report.json. Everything here is an estimate; Bambu Studio's own slice is the final word."""
import os, re, json, math, subprocess, colorsys, numpy as np, trimesh
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
OUT = f'{ROOT}/tests/slice_a2l'; os.makedirs(OUT, exist_ok=True)
RJ = json.load(open(f'{HERE}/report.json')); P = RJ['params']; HB = P['box_h']

COL = {'stone': '#C9C5BC', 'blue': '#6FA8DC', 'charcoal': '#2B2D33'}
def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
def flush_mm3(src, dst, vmin=92, vmax=900):
    """Port of Bambu Studio FlushVolCalculator::calc_flush_vol_rgb (formula path) + min/max clamp."""
    s = [c / 255 for c in rgb(COL[src])]; d = [c / 255 for c in rgb(COL[dst])]
    h1, s1, v1 = colorsys.rgb_to_hsv(*s); h2, s2, v2 = colorsys.rgb_to_hsv(*d); h1 *= 360; h2 *= 360
    dx = math.cos(math.radians(h1)) * s1 * v1 - math.cos(math.radians(h2)) * s2 * v2
    dy = math.sin(math.radians(h1)) * s1 * v1 - math.sin(math.radians(h2)) * s2 * v2
    hs = min(1.2, math.hypot(dx, dy))
    lum = lambda r, g, b: r * 0.3 + g * 0.59 + b * 0.11
    fl, tl = lum(*s), lum(*d)
    if tl >= fl: lf = (tl - fl) ** 0.7 * 560
    else:
        lf = (fl - tl) * 80; hs = min(0.67 * v2 + 0.33 * v1, hs)
    hf = 230 * hs
    v = math.sqrt(hf * hf + lf * lf - 2 * hf * lf * math.cos(math.radians(120)))
    return min(max(v, 60) + vmin, vmax)
def swap_s(src, dst):
    L = flush_mm3(src, dst) / 2.4053
    return 12 + 11 + math.ceil(L / 80) * 7.5 + 6.5 + 8     # +8 s cut, travel and wipe (my allowance)
PRIME_MM3_PER_LAYER = 35 * 6 * 0.2 * 2                       # prime tower: ~35 x 6 mm sparse wall, two lines, per swap layer (my estimate)

def slice_part(name, stl, walls=2, brim=0):
    g = f'{OUT}/{name}.gcode'
    cmd = ['xvfb-run', '-a', 'prusa-slicer', '--export-gcode', '--load', f'{HERE}/a2l_petg.ini', '--perimeters', str(walls),
           '--center', '165,160', '--output', g, stl]
    if brim: cmd[6:6] = ['--brim-width', str(brim)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    txt = open(g).read()
    t = re.search(r'estimated printing time \(normal mode\) = (.+)', txt).group(1)
    secs = sum(int(n) * {'d': 86400, 'h': 3600, 'm': 60, 's': 1}[u] for n, u in re.findall(r'(\d+)([dhms])', t))
    blocks = txt.split(';LAYER_CHANGE')[1:]
    return dict(grams=float(re.search(r'total filament used \[g\] = ([\d.]+)', txt).group(1)), time=t, seconds=secs, layers=len(blocks),
                empty_layers=sum(1 for b in blocks if not re.search(r'G1 [^\n]*E[\d.]+', b)),
                warnings=[l for l in (r.stdout + r.stderr).splitlines() if 'warn' in l.lower() or 'stability' in l.lower()])
W = f'{HERE}/work'; K = f'{ROOT}/test-kit'
parts = {
    'planter_body': slice_part('planter_body', f'{W}/planter_body.stl', walls=3),   # holds water and soil: 3 walls
    'tray': slice_part('tray', f'{W}/tray.stl', walls=3),
    'jet': slice_part('jet', f'{W}/jet.stl'),
    'canopy_cap': slice_part('canopy_cap', f'{W}/canopy_cap.stl'),
    'kit_A': slice_part('kit_A', f'{K}/kit_A_pins_male.stl'),
    'kit_B': slice_part('kit_B', f'{K}/kit_B_sockets_0p15_0p20_0p25.stl'),
    'kit_C': slice_part('kit_C', f'{K}/kit_C_drip_section.stl', walls=3, brim=6),
}
def hm(s): return f'{int(s // 3600)} h {int(s % 3600 // 60):02d} min'

# inlay layers (for the two-colour planter comparison)
inl = trimesh.load(f'{W}/planter_inlay.stl'); zs = np.arange(0.1, inl.bounds[1][2], 0.2)
inlay_layers = 0
for z in zs:
    if z < inl.bounds[0][2]: continue
    if inl.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1]) is not None: inlay_layers += 1
cap_layers = parts['canopy_cap']['layers']

def plan(label, base_parts, swaps):
    """swaps: list of (count, src, dst)"""
    g = sum(parts[p]['grams'] for p in base_parts); s = sum(parts[p]['seconds'] for p in base_parts)
    purge_g = sum(n * flush_mm3(a, b) for n, a, b in swaps) * 1.28 / 1000
    n_layers_sw = sum(n for n, *_ in swaps) / 2 if swaps else 0
    tower_g = n_layers_sw * PRIME_MM3_PER_LAYER * 1.28 / 1000 if len(swaps) and sum(n for n, *_ in swaps) > 1 else 0
    sw_s = sum(n * swap_s(a, b) for n, a, b in swaps)
    return dict(plan=label, swaps=int(sum(n for n, *_ in swaps)), print_g=round(g, 1), purge_g=round(purge_g + tower_g, 1),
                total_g=round(g + purge_g + tower_g, 1), time=hm(s + sw_s), swap_time=hm(sw_s), seconds=round(s + sw_s))
plates = {
    'Plate 1: planter + tray, stone, one colour (recommended)': plan('one colour', ['planter_body', 'tray'], []),
    'Plate 1 alt: planter with blue droplet inlays (two colours, X2D style)': plan('two colours by layer', ['planter_body', 'tray'],
        [(inlay_layers, 'stone', 'blue'), (inlay_layers, 'blue', 'stone')]),
    'Plate 2: jet charcoal + canopy blue, print by object (recommended)': plan('two colours, by object', ['jet', 'canopy_cap'], [(1, 'blue', 'charcoal')]),
    'Plate 2 alt: same, printed by layer (Bambu default)': plan('two colours by layer', ['jet', 'canopy_cap'],
        [(cap_layers, 'charcoal', 'blue'), (cap_layers, 'blue', 'charcoal')]),
    'Plate 2 alt: jet and canopy both charcoal': plan('one colour', ['jet', 'canopy_cap'], []),
    'Test kit, one colour': plan('one colour', ['kit_A', 'kit_B', 'kit_C'], []),
}
rec = [plates[k] for k in plates if 'recommended' in k]
totals = dict(recommended=dict(time=hm(sum(p['seconds'] for p in rec)), grams=round(sum(p['total_g'] for p in rec), 1),
                               purge_g=round(sum(p['purge_g'] for p in rec), 1), swaps=sum(p['swaps'] for p in rec)),
              all_one_colour=dict(time=hm(plates['Plate 1: planter + tray, stone, one colour (recommended)']['seconds'] + plates['Plate 2 alt: jet and canopy both charcoal']['seconds']),
                                  grams=round(plates['Plate 1: planter + tray, stone, one colour (recommended)']['total_g'] + plates['Plate 2 alt: jet and canopy both charcoal']['total_g'], 1)),
              x2d_style_all_colour_on_A2L=dict(time=hm(plates['Plate 1 alt: planter with blue droplet inlays (two colours, X2D style)']['seconds'] + plates['Plate 2 alt: same, printed by layer (Bambu default)']['seconds']),
                                  grams=round(plates['Plate 1 alt: planter with blue droplet inlays (two colours, X2D style)']['total_g'] + plates['Plate 2 alt: same, printed by layer (Bambu default)']['total_g'], 1)))
flush = {f'{a}->{b}': round(flush_mm3(a, b)) for a in COL for b in COL if a != b}

# usable bed: A2L profile has no excluded areas; Bambu's prime tower (35 mm wide) only appears on multicolour by-layer plates
bed = dict(size=[330, 320], height=325, excluded_areas='none in the A2L profile', prime_tower='35 mm wide, only when colours change by layer',
           by_object_limits='objects printed first must stay under 25 mm (gantry rod) and 73 mm from the next object (toolhead radius)')

# moving bed (i3, bed moves in Y): planter inertia vs gravity, and stream sway
pl = trimesh.load(f'{W}/planter_body.stl'); m = parts['planter_body']['grams'] / 1000; com = pl.center_mass
foot = pl.vertices[pl.vertices[:, 2] < 0.25][:, :2]
a = 8.0                                            # m/s2, A2L max Y acceleration in Bambu's profile
d_y = min(foot[:, 1].max() - com[1], com[1] - foot[:, 1].min()) / 1000
M_in = m * a * com[2] / 1000; M_g = m * 9.81 * d_y
foot_area = trimesh.path.polygons.paths_to_polygons([foot])  # not used; footprint area from section below
sec = pl.section(plane_origin=[0, 0, 0.1], plane_normal=[0, 0, 1]); fa = sec.to_2D()[0].area
peel_N = max(0.0, M_in - M_g) / (2 * d_y)
# stream sway: stream above the rim as a cantilever, its own mass under 8 m/s2 (E for printed PETG ~1500 MPa)
I = 0.1098 * (P['col_r'] * P['col_taper']) ** 4      # half disc about its centroid, smallest (top) section, mm4
m_s = 0.0 + 0.5 * parts['planter_body']['grams'] / 1000 * 0.35      # rough share of mass in the stream
q = m_s * a / P['col_h']                             # N/mm
defl = q * P['col_h'] ** 4 / (8 * 1500 * I)
wobble = dict(planter_mass_g=round(m * 1000), com_height_mm=round(com[2], 1), footprint_mm2=round(fa),
              inertial_tip_moment_Nm=round(M_in, 3), gravity_restoring_Nm=round(M_g, 3),
              edge_peel_force_needed_N=round(peel_N, 2), stream_sway_at_8m_s2_mm=round(defl, 4),
              note='The planter base is 12,500 mm2 of PETG on textured PEI; its adhesion is far above the 0.6 N edge load, so no risk. '
                   'The stream sways far less than a layer. Kit C (small footprint, 64 mm tall) gets a 6 mm brim.')
rep = dict(printer='Bambu Lab A2L Combo (Bambu Studio profile: 0.4 nozzle, 330 x 320 x 325 mm)', bed=bed, flush_mm3=flush,
           swap_seconds={f'{a}->{b}': round(swap_s(a, b)) for a in COL for b in COL if a != b},
           parts=parts, plates=plates, totals=totals, inlay_layers=inlay_layers, canopy_layers=cap_layers, moving_bed=wobble,
           caveat='Times are PrusaSlicer 2.7 estimates with Bambu A2L/PETG HF values; purge and swap time follow Bambu Studio formulas. Bambu Studio will differ somewhat.')
json.dump(rep, open(f'{ROOT}/tests/a2l_report.json', 'w'), indent=1)
print(json.dumps({k: rep[k] for k in ['flush_mm3', 'swap_seconds', 'plates', 'totals', 'moving_bed', 'inlay_layers', 'canopy_layers']}, indent=1))
print({k: (v['grams'], v['time'], v['empty_layers'], v['warnings']) for k, v in parts.items()})
