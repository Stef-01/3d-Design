"""Pipe cutting guide as a PDF: page 1 hole map and steps, pages 2-3 wrap-around template at true size. cutting_guide.py OUT.pdf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.backends.backend_pdf import PdfPages; from matplotlib.patches import Circle, Rectangle
matplotlib.rcParams['pdf.fonttype'] = 42; matplotlib.rcParams['font.family'] = 'DejaVu Sans'
OD, HOLE, FIRST, L, N, TOP = 110.2, 70, 420, 1200, 8, 80; C = np.pi*OD; INK, GR = '#26332D', '#8A938E'; mm = 1/25.4
def page(): f = plt.figure(figsize=(210*mm, 297*mm)); a = f.add_axes([0, 0, 1, 1]); a.set_xlim(0, 210); a.set_ylim(0, 297); a.axis('off'); return f, a
with PdfPages(sys.argv[1]) as pdf:
    f, a = page(); T = lambda x, y, s, z=9, **k: a.text(x, y, s, fontsize=z, color=k.pop('color', INK), va=k.pop('va', 'top'), **k)
    T(15, 284, 'Cutting the pipe', 20, weight='bold'); T(15, 273, '100 mm PVC DWV pipe, cut 1200 mm long. 24 holes at 70 mm, plus one 22 mm hole for the hose.', 9.5)
    s = .19; x0, y0 = 22, 28; w = C*s; a.add_patch(Rectangle((x0, y0), w, L*s, fc='#F3F3EF', ec=INK, lw=1)); X = lambda deg: x0+(deg % 360)/360*w
    for i in range(N):
        z = FIRST+100*i
        for d in (0, 120, 240):
            for off in (-360, 0, 360):
                x = x0+(d+60*(i % 2)+30+off)/360*w
                if x0-HOLE*s/2 < x < x0+w+HOLE*s/2: p = Circle((x, y0+z*s), HOLE*s/2, fc='white', ec=INK, lw=.9); a.add_patch(p); p.set_clip_path(Rectangle((x0, y0), w, L*s, transform=a.transData)); 
        T(x0+w+3, y0+z*s, f'{z} mm', 7.5, va='center'); a.plot([x0+w, x0+w+2], [y0+z*s]*2, c=GR, lw=.6)
    a.add_patch(Circle((X(30), y0+65*s), 22*s/2, fc='white', ec=INK, lw=.9)); T(x0+w+3, y0+65*s, '65 mm (hose, 22 mm hole)', 7.5, va='center'); T(x0+w+3, y0+L*s, '1200 mm top', 7.5, va='center'); T(x0+w+3, y0, '0 mm bottom, sits in the foot', 7.5, va='center')
    T(x0+w/2, y0-4, 'pipe unrolled flat', 7.5, ha='center', color=GR)
    st = ['Print the fit test first and try it on an offcut.', 'Cut the pipe square at 1200 mm.', 'Check your tub. The first row at 420 mm suits a\nlid up to 345 mm high. For a taller tub, measure\nthe lid height, add 75 mm, and start there.',
          'Slide the printed drill guide on and set its\nlower bushes on the first row. Drill the six\n6.5 mm pilots. No guide printed? Tape the\npaper template from pages 2 and 3 round the pipe.', 'Move the guide up 200 mm for the next two rows.\nPush a 6 mm bolt through the guide into a\npilot below to keep the holes in line.', 'Open each pilot with a 70 mm bi-metal hole saw.\nHold it square to the pipe, run it slowly, let\nthe teeth do the work.', 'Scrape the burr off both sides of every hole.\nThe seal lies on this edge, so make it smooth.',
          'Drill the 22 mm hose hole near the bottom.', 'Wash the swarf out before anything goes in.']; y = 262
    T(120, y, 'Steps', 12, weight='bold'); y -= 9
    for i, t in enumerate(st): T(120, y, f'{i+1}', 9, weight='bold'); T(126, y, t, 8.6, linespacing=1.35); y -= 5.2*(t.count('\n')+1)+3.4
    y -= 3; T(120, y, 'Keep yourself safe', 12, weight='bold'); T(120, y-8, 'Clamp the pipe in two V-blocks or on a folded towel.\nHole saws grab: use both hands and a low speed.\nWear eye protection and a dust mask. Do it outside.\nCollect the PVC swarf and put it in the bin.', 8.6, linespacing=1.4)
    T(120, y-36, 'Using John Tran\'s own pot holders instead?', 10, weight='bold'); T(120, y-43, 'They need 64 mm holes in the same places\nand a bead of silicone.', 8.6, linespacing=1.4)
    pdf.savefig(f); plt.close(f)
    for half in (0, 1):
        f, a = page(); T = lambda x, y, s, z=9, **k: a.text(x, y, s, fontsize=z, color=k.pop('color', INK), va=k.pop('va', 'top'), **k); W = C/2; x0 = (210-W)/2; y0 = 38
        T(x0, 290, f'Wrap template, {"left" if half == 0 else "right"} half', 14, weight='bold'); T(x0, 281, 'Print at 100% (no "fit to page"). Check the bar, cut on the outer line, tape the halves edge to edge at A,\nwrap round the pipe so B meets B. Slide up 200 mm for the next two rows.', 8, linespacing=1.35)
        a.add_patch(Rectangle((x0, y0), W, 225, fill=False, ec=INK, lw=.8))
        for i, z in enumerate((55, 155)):
            a.plot([x0, x0+W], [y0+z]*2, c=GR, lw=.5, ls=(0, (6, 4))); T(x0+2, y0+z+1, f'row {i+1}', 7, va='bottom', color=GR)
            for d in (0, 120, 240):
                for off in (-360, 0, 360):
                    u = (d+60*i+30+off)/360*C-half*W
                    if -HOLE/2 < u < W+HOLE/2:
                        r = OD/2; t = np.linspace(0, 2*np.pi, 200); ex = r*np.arcsin(np.clip(HOLE/2*np.cos(t)/r, -1, 1)); xx, yy = x0+u+ex, y0+z+HOLE/2*np.sin(t); k = (xx >= x0) & (xx <= x0+W); xx = np.where(k, xx, np.nan); a.plot(xx, yy, c=INK, lw=1)
                        if -.5 <= u <= W+.5: a.plot([x0+u-6, x0+u+6], [y0+z]*2, c=INK, lw=.7); a.plot([x0+u]*2, [y0+z-6, y0+z+6], c=INK, lw=.7); a.add_patch(Circle((x0+u, y0+z), 3.25, fill=False, ec=INK, lw=.7))
        for x, t in ((x0, 'B' if half == 0 else 'A'), (x0+W, 'A' if half == 0 else 'B')): T(x+(3 if x == x0 else -3), y0+221, t, 11, weight='bold', ha='left' if x == x0 else 'right')
        a.plot([x0, x0+100], [24, 24], c=INK, lw=1.2); [a.plot([x0+q]*2, [22, 26], c=INK, lw=1) for q in (0, 50, 100)]; T(x0+103, 24, 'this bar is 100 mm long', 8, va='center')
        T(x0, 17, f'For pipe {OD:.1f} mm across ({C:.1f} mm round). Holes look slightly wide on paper because the sheet is flat.', 7, color=GR); pdf.savefig(f); plt.close(f)
