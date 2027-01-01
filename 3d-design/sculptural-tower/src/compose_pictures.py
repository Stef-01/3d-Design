from PIL import Image, ImageDraw, ImageFont; import os
R='/mnt/project-files/3d-design/sculptural-tower/renders'; os.makedirs(R,exist_ok=True); U='/mnt/user-data/uploads/'
import glob; ff=[f for f in glob.glob('/usr/share/fonts/**/*.ttf',recursive=True) if 'DejaVuSans.ttf' in f or 'LiberationSans-Regular' in f or 'Inter' in f]; F=lambda n: ImageFont.truetype(ff[0],n) if ff else ImageFont.load_default(n)
def side(pairs,out,h=1300):
    ims=[]
    for a,b in pairs:
        A=Image.open(a).convert('RGB'); B=Image.open(b).convert('RGB'); A=A.resize((round(A.width*h/A.height),h)); B=B.resize((round(B.width*h/B.height),h)); ims.append((A,B))
    W=sum(a.width+b.width+12 for a,b in ims)+30*(len(ims)-1); c=Image.new('RGB',(W,h+64),'white'); d=ImageDraw.Draw(c); x=0
    for a,b in ims:
        c.paste(a,(x,64)); d.text((x+10,14),'Your picture',font=F(32),fill='#222'); x+=a.width+12; c.paste(b,(x,64)); d.text((x+10,14),'This design',font=F(32),fill='#222'); x+=b.width+30
    c.save(out)
side([(U+'d98050a6-IMG_8962.jpeg','rn2/match.png'),(U+'dbe3d49a-IMG_8968.jpeg','rn2/top.png')],R+'/1_side_by_side.png')
def label(src,out,items,pad=(0,0)):
    im=Image.open(src).convert('RGB'); d=ImageDraw.Draw(im); f=F(25)
    for (tx,ty),(px,py),t in items:
        w=max(d.textlength(l,font=f) for l in t.split('\n')); hh=31*len(t.split('\n')); ex=tx+w+8 if px>tx+w else (tx-8 if px<tx else tx+w/2); ey=ty+hh/2
        d.line([(ex,ey),(px,py)],fill='white',width=2); d.ellipse([px-5,py-5,px+5,py+5],fill='white')
        for i,l in enumerate(t.split('\n')): d.text((tx,ty+31*i),l,font=f,fill='white')
    im.save(out)
im=Image.open('rn2/cut.png').convert('RGB'); im.save('rn2/cut_c.png')      # a stand-in leaf poked through the back wall
label('rn2/cut_c.png',R+'/2_cutaway.png',[((40,95),(430,250),'Crown: splash space'),((40,250),(492,303),'Jet cap clicks on,\nturns the water down'),((700,190),(560,335),'Deeper shower, 48 holes,\nlifts out from the top'),((735,300),(570,385),'Joint: sloped inwards,\nsoft tube seal'),((728,520),(505,600),'One straight PVC pipe,\nno cross arms'),((30,640),(436,560),'Water runs down\nthrough the roots'),((770,820),(574,768),'Same joint at\nevery level'),((40,1000),(385,1112),'Lid screwed down\nat three corners'),((765,1150),(610,1150),'17 L to the full line'),((730,1270),(530,1290),'24 V pump, 2,300 L/h')])
label('rn2/explode.png',R+'/3_exploded.png',[((610,120),(520,138),'Cap, or the version\nthat holds a ring light'),((610,270),(462,285),'Jet cap'),((610,335),(510,350),'Shower'),((610,480),(520,500),'Crown'),((660,700),(568,690),'Plant level with\nthree pockets.\nUp to four levels'),((60,560),(332,590),'Baskets'),((655,985),(605,1003),'Refill hatch'),((60,1060),(300,1080),'Tank lid'),((60,1230),(296,1240),'Tank')])
src=Image.open('rn2/size.png').convert('RGB'); im=Image.new('RGB',(src.width,src.height+110),'white'); im.paste(src,(0,0)); d=ImageDraw.Draw(im); f=F(34); g=F(26)
for x,a,b in ((390,'4 levels, 12 plants','1,043 mm tall'),(948,'2 levels, 6 plants','723 mm tall')): d.text((x-d.textlength(a,font=f)/2,1160),a,font=f,fill='#222'); d.text((x-d.textlength(b,font=g)/2,1206),b,font=g,fill='#555')
im.save(R+'/4_two_sizes.png')
