from split3 import *
import split3
import sys
D=pickle.load(open('/tmp/w/final_v2.pkl','rb'))
do_mary(); do_baby()
for k in split3.P:
    for c,m in split3.P[k].items():
        if c!='meta': m.apply_translation([0,0,17.])
pickle.dump(split3.P,open('/tmp/w/heads2.pkl','wb')); print('heads saved',{k:round((v['all'] if 'all' in v else list(v.values())[0]).volume/1000,1) for k,v in split3.P.items()})
