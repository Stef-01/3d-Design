from asm import *; import pickle
o=pickle.load(open('/tmp/w/parts.pkl','rb')); K=pickle.load(open('/tmp/w/cuts.pkl','rb')); W=lambda V:(np.asarray(V)-[0,0,K['bot']])*K['s']+[0,0,17]
ps=[]
for i,(e,a) in enumerate((('eye_mr',20),('eye_ml',20),('eye_bl',-30),('eye_br',-60))):
    reset(); draw(['mary_face'] if 'm' in e[4] else ['jesus_head']); c=tuple(W(o[e][0]).mean(0)); lights(9,c,yaw=a*.6); cam(a,0,c,60,lens=90); p=f'/tmp/w/o/ez{i}.png'; render(p,480,420,12); ps.append(p)
sheet(ps,'/tmp/w/o/ez.png',4)
