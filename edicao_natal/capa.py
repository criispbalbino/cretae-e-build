import subprocess
from PIL import Image,ImageDraw
import sys; sys.argv=["x","2","info","0","0"]
import ov
from ov import FR,FI,DM,s,V,CR
import numpy as np
subprocess.run(["ffmpeg","-v","error","-y","-i","cv.png","-vf","curves=master='0/0 0.2/0.265 0.45/0.55 0.75/0.82 1/1',eq=saturation=1.07,colorbalance=rm=.008:bm=-.012,crop=1800:3200:320:450,scale=2160:3840:flags=lanczos","cvg.png"],check=True)
im=Image.open("cvg.png").convert("RGBA")
ov.lights(im,1.2)
d=ImageDraw.Draw(im)
# bloco verde (sangra na esquerda, como no manual)
x1,y0,y1=870,1200,1610
d.rounded_rectangle((-s(60),s(y0),s(x1),s(y1)),s(44),fill=V+(255,))
x=s(96)
f=DM(28)
for c in "CLÍNICA CAMPO VERDE":
    d.text((x,s(y0+96)),c,font=f,fill=CR,anchor="ls");x+=f.getlength(c)+s(5)
def ls(x,y,t,f,tr):
    for i,c in enumerate(t):
        d.text((x,y),c,font=f,fill=CR,anchor="ls")
        x+=(f.getlength(t[i:i+2])-f.getlength(t[i+1:i+2]) if i+1<len(t) else f.getlength(c))-tr*s(1)
    return x
fr,fi=FR(112),FI(112)
ls(s(93),s(y0+222),"Nosso recado",fr,2)
x2=ls(s(93),s(y0+340),"de ",fr,2); ls(x2,s(y0+340),"Natal",fi,1)
# selo pata: versao reduzida, creme sobre verde
a=np.asarray(Image.open("pdf/im-009.png").convert("L")).copy()
Image.fromarray(a).save("paw_dbg.png")
k=s(116);X,Y=s(1080-72-116),s(240+62)
d.rounded_rectangle((X,Y,X+k,Y+k),s(28),fill=V+(255,))
P=Image.open("paw.png").convert("L");w=s(68);P=P.resize((w,round(P.height*w/P.width)),Image.LANCZOS)
im.paste(Image.new("RGBA",P.size,CR+(255,)),(X+(k-w)//2,Y+(k-P.height)//2),P)
im=im.convert("RGB");im.save("capa_natal_campo_verde_4K.png")
im.resize((1080,1920),Image.LANCZOS).save("capa_natal_campo_verde.jpg",quality=95)
g=im.resize((1080,1920),Image.LANCZOS).crop((0,240,1080,1680));o=Image.new("RGB",(1640,1000),"white");o.paste(im.resize((562,1000),Image.LANCZOS),(0,0));o.paste(g.resize((750,1000),Image.LANCZOS),(590,0));o.paste(g.resize((240,320),Image.LANCZOS),(1370,0));o.save("capa_prev.png")
