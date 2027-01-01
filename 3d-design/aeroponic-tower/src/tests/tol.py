import sys; from ins2 import *
kw={k:float(v) for k,v in (a.split('=') for a in sys.argv[2:])}; q=geo(**kw); w=sys.argv[1].split(':')
print(kw,w,run(q,geo(**kw,**{w[0]:float(w[1])}),T=100),flush=True)
