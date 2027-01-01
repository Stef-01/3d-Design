import sys; from PIL import Image, ImageDraw, ImageFont
SRC=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/'
F=lambda s: ImageFont.truetype(SRC+'plus-jakarta-sans.ttf', s)
rows=[('Custard','#FFF0B5',
       ('Siddament Matte Pastel Yellow','#FFFFBA','5.4','maker colour, not measured','out of stock, no restock date'),
       ('Bambu PLA Matte Desert Tan','#E8DBB7','7.0','maker colour, not measured','not checked')),
      ('Lilac','#D4BCFF',
       ('Siddament Matte Pastel Purple','#CAA7DD','7.8','measured','in stock, $17.99'),
       ('Bambu PLA Matte Lilac Purple','#9389C2','15.7','measured (the old pick)','')),
      ('Plum lettering','#2B193D',
       ('Bambu PLA Basic Indigo Purple','#482960','8.3','maker colour, not measured','in stock, JB Hi-Fi $29'),
       ('eSUN Dark Blue PLA+','#2F314D','8.7','measured, but navy','not checked')),
      ('Butterfly purple','#7137B4',
       ('Siddament Matte Purple','#6A50A3','6.5','measured','out of stock, no restock date'),
       ('Bambu PLA Basic Purple','#6B6FB2','17.2','measured (maker colour says 4.7)','not checked'))]
W=1800; RH=250; top=130
im=Image.new('RGB',(W,top+RH*len(rows)+70),(246,244,240)); d=ImageDraw.Draw(im)
d.text((60,40),'ADHDme colours beside the closest filaments',fill=(30,24,40),font=F(40))
d.text((60,92),'Colour difference is deltaE 2000: under 2 looks the same, 2 to 5 close, over 5 noticeable, over 10 another colour.',fill=(95,90,100),font=F(22))
col=[60,430,1110]
for i,(name,bh,win,run) in enumerate(rows):
    y=top+30+i*RH
    d.rounded_rectangle([col[0],y,col[0]+330,y+180],22,fill=bh)
    d.text((col[0],y+190),f'{name}  {bh}',fill=(30,24,40),font=F(24))
    for j,(c,(fn,fh,de,src,stock)) in enumerate(zip(col[1:],(win,run))):
        d.rounded_rectangle([c,y,c+200,y+180],22,fill=fh)
        tx=c+225; tag='Best' if j==0 else 'Runner-up'
        d.text((tx,y+4),tag.upper(),fill=(120,90,170) if j==0 else (120,115,125),font=F(18))
        d.text((tx,y+32),fn,fill=(30,24,40),font=F(24))
        d.text((tx,y+70),f'{fh}   deltaE {de}',fill=(30,24,40),font=F(26))
        d.text((tx,y+110),src,fill=(95,90,100),font=F(20))
        if stock: d.text((tx,y+140),stock,fill=(95,90,100),font=F(20))
    if i: d.line([60,y-25,W-60,y-25],fill=(220,216,210),width=2)
im.save(sys.argv[1]); print(im.size)
