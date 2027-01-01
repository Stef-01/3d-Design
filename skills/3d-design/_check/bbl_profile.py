"""Read Bambu Studio's own preset files with their inheritance resolved."""
import json, os
BBL = os.environ.get('BBL_PROFILES', '/opt/3d/bambu-profiles/resources/profiles/BBL')
def load(kind, name):
    d = json.load(open(f'{BBL}/{kind}/{name}.json'))
    base = {}
    for inc in d.get('include', []) or []:
        p = f'{BBL}/{kind}/{inc}.json'
        if os.path.exists(p): base.update(json.load(open(p)))
    if d.get('inherits'): base = {**load(kind, d['inherits']), **base}
    return {**base, **d}
if __name__ == '__main__':
    import sys
    d = load(sys.argv[1], sys.argv[2])
    for k in sorted(d):
        if 'gcode' in k and '--all' not in sys.argv: continue
        if len(sys.argv) > 3 and sys.argv[3] != '--all' and not any(s in k for s in sys.argv[3].split(',')): continue
        print(k, '=', str(d[k])[:160])
