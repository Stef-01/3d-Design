"""copy of a project with other settings: var.py in out key=value ..."""
import sys,zipfile,json
with zipfile.ZipFile(sys.argv[1]) as a, zipfile.ZipFile(sys.argv[2],'w',zipfile.ZIP_DEFLATED) as b:
    for i in a.infolist():
        d=a.read(i)
        if i.filename=='Metadata/project_settings.config':
            s=json.loads(d)
            for kv in sys.argv[3:]: k,v=kv.split('='); s[k]=[v]*len(s[k]) if isinstance(s.get(k),list) else v
            d=json.dumps(s).encode()
        b.writestr(i.filename,d)
