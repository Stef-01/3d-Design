"""Placed meshes for the drain pipe tower renders. assets_pipe.py OUTDIR"""
import sys, os, json; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); from pipe import *
OUTD = sys.argv[1]; T = trimesh.util.concatenate; q = geo(); X = lambda m, a=0, z=0: m.rotate((0, 0, a)).translate((0, 0, z)); ex = lambda n, L: T([to_tm(m) for m in L]).export(f'{OUTD}/{n}.stl')
def tub(r=171., h=330.): return rev([(0, -h), (r-34, -h), (r-24, -h+10), (r-3, -26), (r+5, -26), (r+7, -23), (r+7, -3), (r+4, 0), (55.9, 0), (55.9, -3), (r-6, -3), (r-28, -h+14), (r-36, -h+5), (0, -h+5)])
sites = [(a+60*(i % 2)+30, 420+100*i) for i in range(8) for a in (0, 120, 240)]; pd = pod(q); cu = cup_at(q, cup_light()); sh = zip_shower(q); lid = zl('lid_no_holes_custom'); gk = gasket_fitted(q); pn = pin_axis(q, pin(q)); lz = lambda t: t-SEAT+40.5
zf = -325.; zb = zf+14.4; hx, hz = q['Ro']+q['out'], q['up']
ex('S_tub', [tub()]); ex('S_pvc', [X(pipe_piece(q, 0, 1200, sites), 0, zb)]); ex('S_body', [X(foot(q), 0, zf), collar(q), X(sh, 0, zb+1200-SEAT), X(lid, 0, zb+1200+40.5-SEAT)]+[X(cu, a, zb+z) for a, z in sites]); ex('S_pod', [X(pd, a, zb+z) for a, z in sites]); ex('S_dark', [X(gk+pn, a, zb+z) for a, z in sites])
json.dump([dict(p=[hx*cos(radians(a)), hx*sin(radians(a)), zb+z+hz], az=a) for a, z in sites], open(f'{OUTD}/S_plants.json', 'w'))
# cutaway: top three rows with the shower and lid, front half of the pipe, shower and lid removed; pockets on the cut are cut too
s3 = [(a+60*(i % 2)+30-120, 100+100*i) for i in range(3) for a in (0, 120, 240)]; top = 380.; half = box(-300, 300, -300, 0, -200, 900); on = lambda a: abs(sin(radians(a))) < .01
back = [(a, z) for a, z in s3 if sin(radians(a)) > .1]; edge = [(a, z) for a, z in s3 if on(a)]; hose = tube(8.2, 6, top-SEAT+24, -20)+tube(8.2, 6, .1)
ex('cutS_pvc', [X(pipe_piece(q, 0, top, s3))-half]); ex('cutS_body', [X(sh, 0, top-SEAT)-half, X(lid, 0, top-SEAT+40.5)-half]+[X(cu, a, z) for a, z in back]+[X(cu, a, z)-half for a, z in edge]); ex('cutS_pod', [X(pd, a, z) for a, z in back]+[X(pd, a, z)-half for a, z in edge]); ex('cutS_dark', [X(gk, a, z)-(half if on(a) else M()) for a, z in back+edge]+[X(pn, a, z) for a, z in back]); ex('cutS_metal', [hose])
json.dump([dict(p=[hx*cos(radians(a)), hx*sin(radians(a)), z+hz], az=a) for a, z in back+edge], open(f'{OUTD}/cutS_plants.json', 'w'))
# four steps, cut down the middle of the pocket
P4 = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'steps.json'))); ph = pipe_piece(q, -78, 78)-half
for i, (dx, dz, a) in enumerate(P4):
    x0 = i*200.; mv = lambda m: m.translate((-q['Ro'], 0, 0)).rotate((0, -a, 0)).translate((q['Ro']+dx, 0, dz)); S = lambda m: m.translate((x0, 0, 0))
    ex(f'st{i}_pvc', [S(ph)]); ex(f'st{i}_pod', [S(mv(pd)-half)]); ex(f'st{i}_dark', [S(gk-half)]+([S(pn)] if i == 3 else [])); ex(f'st{i}_body', [S(cu-half)] if i == 3 else [S(M.cube((.01, .01, .01)))])
