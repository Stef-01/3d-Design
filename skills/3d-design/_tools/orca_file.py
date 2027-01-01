"""orcafile.py IN.3mf OUT.3mf   copy of a Bambu project with the handful of Bambu-only values swapped, so OrcaSlicer 2.5 accepts it"""
import sys,zipfile,json
i,o=sys.argv[1:3]; zi=zipfile.ZipFile(i)
with zipfile.ZipFile(o,'w',zipfile.ZIP_DEFLATED) as z:
    for n in zi.namelist():
        b=zi.read(n)
        if n.endswith('project_settings.config'):
            d=json.loads(b); d.update(raft_first_layer_expansion='2',ensure_vertical_shell_thickness='ensure_all'); 
            for a in sys.argv[3:]: k,v=a.split('=',1); d[k]=json.loads(v) if v[0]=='[' else v
            b=json.dumps(d,indent=1)
        if n.endswith('model_settings.config'): b=b.replace(b'value="partial"',b'value="ensure_moderate"').replace(b'value="zig-zag"',b'value="zig-zag"')
        z.writestr(n,b)
