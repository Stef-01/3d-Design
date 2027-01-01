from split3 import *
import split3
do_mary(); D=pickle.load(open('/tmp/w/final.pkl','rb'))
for k in split3.P:
    for c,m in split3.P[k].items():
        if c!='meta': m.apply_translation([0,0,17.])
    D['fine'][k]=split3.P[k]
pickle.dump(D,open('/tmp/w/final.pkl','wb')); Q=pickle.load(open('/tmp/w/pieces.pkl','rb')); 
print('done',list(D['fine']))
import trim
trim.D=D; trim.B=D['body']; trim.F=D['fine']
from multiprocessing import get_context
J=[j for j in trim.J if j[0]=='mary_face']; J=[J[0],('mary_hair',)+J[0][1:]]
with get_context('fork').Pool(2) as p:
    for k,parts in p.imap_unordered(trim.run,J): D['fine'][k].update(parts)
pickle.dump(D,open('/tmp/w/final.pkl','wb')); print('saved')
