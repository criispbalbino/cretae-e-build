import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
src,out=sys.argv[1:3]
K=float(sys.argv[3]) if len(sys.argv)>3 else 1.0
W,H=int(1080*K),int(1920*K)
im=Image.open(src).convert("RGB").resize((W,H))
# degradê azul-marinho embaixo (cor do vestido / convite)
navy=(8,22,58)
grad=Image.new("L",(1,H))
for y in range(H):
    t=(y-H*0.45)/(H*0.42); a=max(0,min(1,t))**1.4
    grad.putpixel((0,y),int(255*min(1,a*1.02)))
grad=grad.resize((W,H))
im=Image.composite(Image.new("RGB",(W,H),navy),im,grad)
# leve vinheta no topo
top=Image.new("L",(1,H))
for y in range(H): top.putpixel((0,y),int(90*max(0,1-y/(260*K))))
im=Image.composite(Image.new("RGB",(W,H),navy),im,top.resize((W,H)))
d=ImageDraw.Draw(im)
F="/root/.fonts/"
pf=lambda s,w: (lambda f:(f.set_variation_by_axes([w]),f)[1])(ImageFont.truetype(F+"PlayfairDisplay-Italic.ttf",int(s*K)))
pop=lambda s,n="SemiBold": ImageFont.truetype(F+f"Poppins-{n}.ttf",int(s*K))
def center(y,txt,font,fill=(255,255,255),sp=0,shadow=True):
    if sp:
        widths=[d.textlength(c,font=font) for c in txt]; tw=sum(widths)+sp*K*(len(txt)-1); x=(W-tw)/2
        for c,wc in zip(txt,widths):
            d.text((x,y),c,font=font,fill=fill); x+=wc+sp*K
    else:
        tw=d.textlength(txt,font=font); d.text(((W-tw)/2,y),txt,font=font,fill=fill)
y=1135*K
center(y,"ADVOW BEAUTY SCIENCE",pop(34,"Medium"),sp=7); y+=50*K
center(y,"FLORIANÓPOLIS",pop(24,"Regular"),fill=(225,230,240),sp=9); y+=74*K
center(y,"1ª Jornada da",pf(92,700)); y+=104*K
center(y,"Beleza Integrativa",pf(92,700)); y+=142*K
# linha fina
d.line([(W/2-70*K,y),(W/2+70*K,y)],fill=(255,255,255),width=int(2*K)); y+=34*K
center(y,"23 de janeiro de 2027",pop(44,"SemiBold")); y+=66*K
center(y,"Vagas limitadas",pop(32,"Regular"),fill=(225,230,240),sp=2)
im.save(out,quality=95)
