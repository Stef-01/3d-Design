"""Where the time goes: minutes by feature and by commanded speed. time_by_speed.py FILE.gcode"""
import sys, re, math, collections
num = re.compile(r'([XYZEF])(-?\d*\.?\d+)'); x = y = 0; F = 3000; feat = ''; T = collections.defaultdict(lambda: collections.defaultdict(float)); N = collections.Counter(); L = collections.Counter(); acc = 0; A = collections.Counter(); shortn = collections.Counter()
for s in open(sys.argv[1], errors='ignore'):
    if s.startswith('; FEATURE:'): feat = s[11:].strip(); continue
    if s.startswith('M204'): m = re.search(r'S(\d+)', s); acc = int(m[1]) if m else acc; continue
    if s[:3] not in ('G1 ', 'G0 '): continue
    d = dict(num.findall(s.split(';')[0])); F = float(d.get('F', F)); X, Y = float(d.get('X', x)), float(d.get('Y', y)); l = math.hypot(X-x, Y-y); e = float(d.get('E', 0)); v = F/60
    if l > 0:
        k = feat if e > 0 else 'TRAVEL'; b = next(q for q in (12, 32, 52, 80, 110, 140, 170, 210, 260, 320, 9999) if v <= q); T[k][b] += l/v/60; L[k] += l/1000
        if e <= 0: shortn[(acc, '<1' if l < 1 else '<3' if l < 3 else '<10' if l < 10 else '10+')] += 1
    x, y = X, Y
for k in sorted(T, key=lambda k: -sum(T[k].values())): print(f'{k:24s} {L[k]:7.0f} m {sum(T[k].values()):6.0f} min at full speed |', ' '.join(f'<={b}:{t:.0f}' for b, t in sorted(T[k].items())))
print('travel moves by acceleration and length', dict(sorted(shortn.items(), key=lambda q: -q[1])[:14]))
