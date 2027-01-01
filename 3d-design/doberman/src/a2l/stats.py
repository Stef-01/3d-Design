import sys,re
for f in sys.argv[1:]:
    t=open(f).read()
    def g(k):
        m=re.search(r'^; '+re.escape(k)+r' = (.*)$',t,re.M); return m.group(1) if m else '?'
    # support share by extrusion length
    typ=None; e_by={}; lastE=0.0
    for line in t.splitlines():
        if line.startswith(';TYPE:'): typ=line[6:]; continue
        if line.startswith('G1') and ' E' in line:
            m=re.search(r' E(-?[\d.]+)',line)
            if m:
                e=float(m.group(1))
                if e>0: e_by[typ]=e_by.get(typ,0)+e
    tot=sum(e_by.values()); sup=sum(v for k,v in e_by.items() if k and 'Support' in k)
    print(f.split('.')[0], '| time', g('estimated printing time (normal mode)'), '| filament', g('filament used [g]'),'g', g('filament used [mm]'),'mm', '| support %.0f%% of extrusion'%(100*sup/tot if tot else 0), '| layers', t.count(';LAYER_CHANGE'))
