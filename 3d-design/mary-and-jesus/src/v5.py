import pickle,numpy as np
import trim
from trim import M,back,clear,mf,trimesh
D=pickle.load(open('/tmp/w/final.pkl','rb')); trim.D=D; trim.B=B=D['body']; trim.F=F=D['fine']
d=np.array(F['jesus_hair']['meta']['d'],float); k,x=clear('jesus_hair',[M(F['jesus_head']['all'])],d,16,.08); F[k].update(x)
pickle.dump(D,open('/tmp/w/final.pkl','wb')); print('saved')
