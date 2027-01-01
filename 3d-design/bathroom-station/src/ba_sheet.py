from PIL import Image, ImageDraw, ImageFont
F='/mnt/project-files/3d-design/bathroom-station/src/fonts/BarlowCondensed-SemiBold.ttf'; f=ImageFont.truetype(F,40); g=ImageFont.truetype(F,30)
cap={'paste':('Full tube after a firm knock: it leans over and stays there','Cap down in a leaning rest: the same knock barely moves it'),'brush':('Brushes rattle in round holes','Each one falls back into its own groove'),'clip':('Clippers and comb tilt whichever way they like','Closer pockets, and they all lean the same way'),'razor':('Razor rocks about 12 degrees in its slot','Handle rests in a groove, blades to the back')}
N=['paste','brush','clip','razor']; w,h=700,760; crop=(0,60,700,760); H=crop[3]-crop[1]; P=30; bar=64; top=70
o=Image.new('RGB',(4*w+5*P,2*(H+bar+top)+P),'#F4F2EE'); d=ImageDraw.Draw(o)
for r,s in enumerate(('old','new')):
    y=r*(H+bar+top)+10; d.text((P,y+8),('Before','After')[r],font=f,fill='#4F2C1D')
    for c,n in enumerate(N):
        x=P+c*(w+P); o.paste(Image.open(f'/tmp/w/ba_{s}/{n}.png').convert('RGB').crop(crop),(x,y+top)); d.text((x,y+top+H+12),cap[n][r],font=g,fill='#4F2C1D')
o.save('/tmp/w/before_after.png'); print(o.size)
