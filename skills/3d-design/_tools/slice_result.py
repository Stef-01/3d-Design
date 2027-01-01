"""slice_result.py OUTDIR   reads what Bambu Studio's command line left behind"""
import json, sys
try: r = json.load(open(sys.argv[1]+'/result.json')); s = r['sliced_plates'][0]
except Exception: print('no result:', open(sys.argv[1]+'/log.txt').read()[-500:]); sys.exit(1)
print(f"{s['total_predication']/3600:.2f} h  {sum(f['total_used_g'] for f in s['filaments']):.0f} g  colour changes {s['filament_change_times']}")
print('minutes: '+', '.join(f'{k} {v/60:.0f}' for k, v in sorted(s['feature_type_times'].items(), key=lambda q: -q[1]) if v > 60 and k != 'Undefined')); print('warning: '+(s.get('warning_message') or 'none'))
