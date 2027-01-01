import pickle,trimesh,numpy as np
D=pickle.load(open('/tmp/w/final.pkl','rb')); f=lambda m:trimesh.Trimesh(np.asarray(m.vertices,'f4'),np.asarray(m.faces,'i4'),process=False)
D['body']={k:f(m) for k,m in D['body'].items()}; D['body2']={k:f(m) for k,m in D['body2'].items()}; D['test']=f(D['test'])
D['fine']={k:{c:(m if c=='meta' else f(m)) for c,m in v.items()} for k,v in D['fine'].items()}; pickle.dump(D,open('/tmp/w/final_slim.pkl','wb'))
