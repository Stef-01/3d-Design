import pickle
T='/tmp/w/'; D=pickle.load(open(T+'final.pkl','rb')); P=pickle.load(open(T+'pieces.pkl','rb'))
for k in P:
    for c,m in P[k].items():
        if c!='meta': m.apply_translation([0,0,17.])
D['fine']=P; pickle.dump(D,open(T+'final.pkl','wb')); print('fine parts replaced')
