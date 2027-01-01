import trim,pickle
from trim import *
k,p=clear('mary_right_hand',[M(F['jesus_hand']['skin'])],(.2,-1,.6),12,.1); F[k].update(p); pickle.dump(D,open('/tmp/w/final.pkl','wb')); print(p['skin'].is_watertight, p['skin'].volume)
