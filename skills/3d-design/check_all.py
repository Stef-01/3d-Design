#!/usr/bin/env python3
"""Runs check_design.py on every plate of a design and counts the results, so a report can copy the counts instead of remembering them.
  check_all.py OUTDIR FILE.3mf|FOLDER ... [-- options for check_design.py]      projects with several plates are opened plate by plate
Writes OUTDIR/SUMMARY.md and OUTDIR/results.txt. Also lists source scripts that read files nobody saved. -j N at once (default 3)."""
import glob, json, os, re, subprocess, sys, zipfile
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__))
def plates(f): z = zipfile.ZipFile(f); n = 'Metadata/model_settings.config'; k = z.read(n).count(b'<plate>') if n in z.namelist() else 1; return range(1, k + 1) if k > 1 else [0]
def lost(folder):
    """input files named by the scripts in src/ that sit in a scratch folder, have no copy in the design's folder and are not made by any script there"""
    have = {os.path.basename(p) for p in glob.glob(f'{folder}/**/*', recursive=True)}; out = {}
    code = [l for s in glob.glob(f'{folder}/**/*.*', recursive=True) if re.search(r'\.(py|sh|mjs)$', s) for l in open(s, errors='replace')]; makes = '\n'.join(l for l in code if re.search(r"export|save|dump|write|savetxt|'wb?'|>|--out|-o ", l))
    for s in glob.glob(f'{folder}/**/src/**/*', recursive=True):
        if not re.search(r'\.(py|sh|mjs)$', s) or 'earlier' in s: continue
        t = open(s, errors='replace').read()
        for q in re.findall(r"(?:load|open|imread|read_text)\w*\(\s*f?r?['\"](/(?:tmp|home/user)/[^'\"{}]+\.\w{2,4})['\"]\s*(?:,\s*['\"]r?b?['\"])?\s*[,)]", t):
            if os.path.basename(q) not in have and os.path.basename(q) not in re.sub(r'(?:load|open|imread|read_text)\w*\([^)]*\)(?!, *.wb?.)', '', makes): out.setdefault(os.path.relpath(s, folder), set()).add(os.path.basename(q))
    return out
def main():
    if len(sys.argv) < 2 or sys.argv[1] in ('-h', '--help'): sys.exit(__doc__ or 'usage: check_all.py OUTDIR FILE.3mf ...')
    a = sys.argv[1:]; extra = a[a.index('--') + 1:] if '--' in a else []; a = a[:a.index('--')] if '--' in a else a; J = 3
    if '-j' in a: i = a.index('-j'); J = int(a[i + 1]); del a[i:i + 2]
    out, src = a[0], a[1:]; os.makedirs(out, exist_ok=True); jobs = [(f, p) for s in src for f in (sorted(glob.glob(f'{s}/*.3mf')) if os.path.isdir(s) else [s]) for p in plates(f)]
    def run(j):
        f, p = j; d = f'{out}/{os.path.basename(f)[:-4]}' + (f'_plate{p}' if p else ''); r = subprocess.run([sys.executable, f'{H}/check_design.py', f, '--out', d, '--no-render', *(['--plate', str(p)] if p else []), *extra], capture_output=True, text=True)
        try: R = json.load(open(f'{d}/report.json')) if r.returncode < 2 else None
        except Exception: R = None
        print(r.stdout.split('\n')[0] if R else f'{os.path.basename(f)} plate {p}: STOPPED {r.stdout[-200:]}{r.stderr[-200:]}', flush=True); return f, p, R, r.stdout
    with ThreadPoolExecutor(J) as ex: res = list(ex.map(run, jobs))
    ns = sorted({l['n'] for *_, R, _ in res if R for l in R['lines']}); T = ['| Plate | ' + ' | '.join(map(str, ns)) + ' | Time | Weight |', '|---' * (len(ns) + 3) + '|']; S = {'PASS': 'pass', 'FAIL': '**FAIL**', 'NOT RUN': '-'}; hrs = g = 0
    for f, p, R, _ in res:
        nm = os.path.basename(f)[:-4] + (f' plate {p}' if p else '')
        if not R: T.append(f'| {nm} | ' + ' | '.join(['STOPPED'] * len(ns)) + ' | | |'); continue
        L = {l['n']: l['status'] for l in R['lines']}; s = R['slice']; hrs += s.get('seconds', 0) / 3600; g += s.get('grams', 0); T.append(f'| {nm} | ' + ' | '.join(S[L[n]] if n in L else '' for n in ns) + (f" | {s['seconds'] / 3600:.1f} h | {s['grams']:.0f} g |" if 'seconds' in s else ' | not sliced | |'))
    fails = {}; [fails.setdefault((l['n'], l['name']), []).append(os.path.basename(f)[:-4] + (f' plate {p}' if p else '') + ': ' + l['text']) for f, p, R, _ in res if R for l in R['lines'] if l['status'] == 'FAIL']
    clean = sum(1 for *_, R, _ in res if R and all(l['status'] != 'FAIL' for l in R['lines'])); head = f'{len(res)} plates checked: {clean} with no failed line, {len(res) - clean} with at least one. {hrs:.1f} h and {g:.0f} g in all.'
    M = ['# Check results', '', head, '', *T, ''] + [x for (n, nm), v in sorted(fails.items()) for x in (f'## Line {n} fails on {len(v)}: {nm}', *(f'- {q}' for q in v), '')]
    dirs = {re.sub(r'(/3d-design/[^/]+).*', r'\1', os.path.abspath(f)) for f, *_ in res}
    for d in sorted(dirs):
        if k := lost(d): M += [f'## Sources of {os.path.basename(d)} that cannot be rebuilt as saved', *(f"- {s} reads {', '.join(sorted(v)[:6])}, which nobody saved" for s, v in sorted(k.items())), '']
    open(f'{out}/SUMMARY.md', 'w').write('\n'.join(M)); open(f'{out}/results.txt', 'w').write('\n'.join(re.sub(r', report in .*\)', ')', r[3]) for r in res)); print(head); len({f for f, *_ in res}) > 1 and print('These are separate files. One design is delivered as one file: one_file.py build, then one_file.py check'); sys.exit(clean < len(res))
if __name__ == '__main__': main()
