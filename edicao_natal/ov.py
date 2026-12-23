import sys,json,math,subprocess,random
from PIL import Image,ImageDraw,ImageFont,ImageFilter
S=float(sys.argv[1]); OUT=sys.argv[2]; T0=float(sys.argv[3]);T1=float(sys.argv[4])   # S=1 1080p, S=2 4K
FPS=30;W,H=int(1080*S),int(1920*S)
CUT=(27.80,28.68); SRC_END=37.80; VID=SRC_END-(CUT[1]-CUT[0]); CARD=VID-.35; TOTAL=VID+2.75
V=(0x1F,0x4A,0x32);CR=(0xF5,0xF0,0xE3);LAT=(0xD9,0xB3,0x62);LATM=(0xA8,0x87,0x3F)
m=lambda t:t if t<CUT[0] else max(CUT[0],t-(CUT[1]-CUT[0]))
def font(p,px,w,opsz=None):
    f=ImageFont.truetype("fonts/"+p,round(px*S)); ax=f.get_variation_axes(); v=[]
    for a in ax:
        n=a["name"].decode() if isinstance(a["name"],bytes) else a["name"]; n=n.lower()
        v.append(w if "weight" in n else (min(a["maximum"],opsz or 72) if "optical" in n else 0 if ("soft" in n or "wonk" in n) else a["default"]))
    f.set_variation_by_axes(v);return f
FR=lambda px:font("Fraunces.ttf",px,600);FI=lambda px:font("Fraunces-Italic.ttf",px,600);DM=lambda px,w=500:font("DMSans.ttf",px,w,14)
ease=lambda x:1-(1-min(1,max(0,x)))**3
s=lambda v:round(v*S)
# ---------- legendas: frase | palavra-chave
PH=[("Hoje é dia de desacelerar,","desacelerar,"),("reunir quem a gente ama","ama"),("e agradecer por mais um ano juntos.","juntos."),
("Nosso maior presente em 2026","presente"),("foi cuidar de cada focinho","focinho"),("que passou pela nossa porta.","porta."),
("E sentir a confiança de vocês","confiança"),("em cada carinho, consulta e recuperação.","carinho,"),
("Que o seu Natal seja leve,","Natal"),("cheio de amor","amor"),("e momentos que aquecem o coração.","coração."),
("Pode celebrar em paz,","paz,"),("a nossa equipe segue de plantão 24 horas por dia,","24 horas"),("inclusive nos feriados de final de ano.","feriados"),
("Um feliz Natal cheio de saúde e amor","Natal"),("de toda a equipe da Clínica Veterinária Campo Verde.","Campo Verde.")]
WD=json.load(open("w.json"));i=0;CAP=[]
f0,f1=FR(60),FI(60)
for txt,key in PH:
    ws=[]
    ks=key.split()
    for w in txt.split():
        assert WD[i][0].lower()==w.lower(),(WD[i],w)
        st=WD[i][1]
        if w=="Um" and WD[i][1]==28.0: st=29.05
        ws.append([w,m(st),m(WD[i][2]),w in ks]);i+=1
    # quebra balanceada
    wid=lambda a:sum((f1 if x[3] else f0).getlength(x[0]) for x in a)+f0.getlength(" ")*(len(a)-1)
    best=[ws]
    if wid(ws)>s(780):
        k=min(range(1,len(ws)),key=lambda k:max(wid(ws[:k]),wid(ws[k:]))+(400*S if ws[k-1][0].lower() in("a","o","de","em","e","da","por","nos","cada","24","campo","um") else 0))
        best=[ws[:k],ws[k:]]
    CAP.append(dict(lines=best,w=max(map(wid,best)),st=ws[0][1],en=ws[-1][2],wid=wid))
assert i==len(WD)
for a,b in zip(CAP,CAP[1:]):
    a["st"]-=.06; a["out"]=min(a["en"]+.35,b["st"]-.06)
    if b["st"]-.06-a["en"]<.45:a["out"]=b["st"]-.06
for c in CAP:
    if c["st"]<CUT[0]<c["out"]:c["out"]=CUT[0]
CAP[-1]["st"]-=.06;CAP[-1]["out"]=CAP[-1]["en"]+.25
def cap_img(c,n):
    lh=s(74);pw,ph=s(38),s(26);iw=round(c["w"])+2*pw;ih=lh*len(c["lines"])+2*ph
    im=Image.new("RGBA",(iw,ih),V+(0,));d=ImageDraw.Draw(im);d.rounded_rectangle((0,0,iw-1,ih-1),s(28),fill=V+(240,))
    k=0
    tx=Image.new("RGBA",im.size,CR+(0,));td=ImageDraw.Draw(tx)
    for l,ln in enumerate(c["lines"]):
        x=(iw-c["wid"](ln))/2;y=ph+lh*l+s(56)
        for w,_,_,key in ln:
            f=f1 if key else f0;td.text((x,y),w,font=f,fill=(LAT if key else CR)+(255 if k<n else 135,),anchor="ls");x+=f.getlength(w)+f0.getlength(" ");k+=1
    im.alpha_composite(tx);return im
cache={}
def cap_at(t):
    for j,c in enumerate(CAP):
        if c["st"]<=t<c["out"]:
            n=sum(1 for l in c["lines"] for w in l if w[1]-.04<=t)
            if (j,n) not in cache:cache[(j,n)]=cap_img(c,n)
            return cache[(j,n)],c,t
# ---------- cordao de luzes
rnd=random.Random(7)
def glow(r,col,core):
    R=s(r);im=Image.new("RGBA",(2*R,2*R));p=im.load()
    for y in range(2*R):
        for x in range(2*R):
            q=math.hypot(x-R+.5,y-R+.5)/R
            if q<1:p[x,y]=col+(int(150*(1-q)**2.4),)
    b=s(core);d=ImageDraw.Draw(im);d.ellipse((R-b,R-b*1.25,R+b,R+b*1.25),fill=(255,236,190,255));return im
GL=[glow(62,(255,190,90),11),glow(50,(255,205,120),9)]
STR=[[(-40,60),(330,215),(740,-45)],[(520,-45),(880,200),(1130,60)],[(-40,10),(520,120),(1130,-10)]]
bulbs=[];wire=Image.new("RGBA",(W,s(330)));wd=ImageDraw.Draw(wire)
for q,(a,b,c) in enumerate(STR):
    P=[((1-u)**2*a[0]+2*u*(1-u)*b[0]+u*u*c[0],(1-u)**2*a[1]+2*u*(1-u)*b[1]+u*u*c[1]) for u in[k/60 for k in range(61)]]
    wd.line([(x*S,y*S) for x,y in P],fill=(24,52,36,235),width=s(5),joint="curve")
    for k in range(3,60,6 if q<2 else 5):
        x,y=P[k];wd.rounded_rectangle((s(x-6),s(y-2),s(x+6),s(y+13)),s(3),fill=(24,52,36,255));bulbs.append((x,y+24,rnd.random()*6.28,rnd.uniform(1.3,2.6),rnd.randrange(2)))
# neve/bokeh dourado discreto
fl=[(rnd.random()*1080,rnd.random()*2000,rnd.uniform(35,85),rnd.uniform(3,7),rnd.random()*6.28,rnd.uniform(.3,.75)) for _ in range(34)]
def dot(r):
    n=s(r*2)+2;im=Image.new("L",(n*2,n*2));ImageDraw.Draw(im).ellipse((n-r*S,n-r*S,n+r*S,n+r*S),fill=255);return im.filter(ImageFilter.GaussianBlur(r*S*.35))
fl=[f+(dot(f[3]),) for f in fl]
def fade(im,a):
    if a>=1:return im
    im=im.copy();im.putalpha(im.getchannel("A").point(lambda v:int(v*a)));return im
def put(b,im,x,y):b.alpha_composite(im,(max(0,round(x)),max(0,round(y))),(max(0,-round(x)),max(0,-round(y))))
def lights(b,t):
    b.alpha_composite(wire,(0,0))
    for x,y,p,sp,g in bulbs:
        a=.62+.38*math.sin(t*sp+p);im=fade(GL[g],a);put(b,im,x*S-im.width/2,y*S-im.height/2)
def snow(b,t):
    for x,y,v,r,p,o,im in fl:
        yy=(y+v*t)%2000-40;xx=x+18*math.sin(t*.7+p);c=Image.new("RGBA",im.size,(255,250,238,0));c.putalpha(im.point(lambda q:int(q*o)));px,py=xx*S,yy*S
        if -im.width<px<W and -im.height<py<H:put(b,c,px,py)
def block(w,h):
    im=Image.new("RGBA",(s(w),s(h)),V+(0,));d=ImageDraw.Draw(im);d.rounded_rectangle((0,0,s(w)-1,s(h)-1),s(28),fill=V+(244,));return im,d
def spaced(d,x,y,t,f,fill,sp):
    for c in t:d.text((x,y),c,font=f,fill=fill,anchor="ls");x+=f.getlength(c)+sp*S
    return x
def two(d,x,y,a,b,fa,fb,ca,cb,anchor=None):
    if anchor=="c":x-=(fa.getlength(a)+fb.getlength(b))/2
    d.text((x,y),a,font=fa,fill=ca,anchor="ls");d.text((x+fa.getlength(a),y),b,font=fb,fill=cb,anchor="ls")
hook,d=block(640,232);spaced(d,s(44),s(66),"CAMPO VERDE",DM(27),CR+(255,),5);two(d,s(42),s(178),"Feliz ","Natal.",FR(116),FI(116),CR,LAT)
pl,d=block(800,212);d.text((s(40),s(160)),"24h",font=FR(160),fill=LAT,anchor="ls")
x=s(40)+FR(160).getlength("24h")+s(36);d.text((x,s(100)),"Plantão veterinário",font=FR(46),fill=CR,anchor="ls");d.text((x,s(150)),"Inclusive nos feriados",font=DM(34),fill=CR,anchor="ls")
EVENTS=[(hook,60,300,.12,3.1),(pl,60,290,m(23.62),27.72)]
# cartela final
card=Image.new("RGBA",(W,H),V+(255,));d=ImageDraw.Draw(card)
for r,y in enumerate(range(0,1920,44)):
    for x in range(0,1100,40):
        xx=x+(20 if r%2 else 0);d.ellipse((s(xx-4),s(y-8),s(xx+4),s(y+8)),fill=(0x2B,0x57,0x3E,255))
d.rounded_rectangle((s(90),s(330),s(990),s(1500)),s(28),fill=V+(255,))
lg=Image.open("logo.png");lw=s(500);lg=lg.resize((lw,round(lg.height*lw/lg.width)),Image.LANCZOS)
card.alpha_composite(lg,((W-lw)//2,s(400)))
two(d,W/2,s(1130),"Feliz ","Natal.",FR(112),FI(112),CR,LAT,"c")
d.text((W/2,s(1225)),"Plantão 24h, inclusive nos feriados",font=DM(38),fill=CR,anchor="ms")
d.text((W/2,s(1320)),"WhatsApp",font=DM(32),fill=CR,anchor="ms");d.text((W/2,s(1392)),"(48) 98814-7679",font=FR(66),fill=LAT,anchor="ms")
CAPB=1440
def frame(t):
    b=Image.new("RGBA",(W,H),(0,0,0,0))
    if t<CARD+.45:
        snow(b,t);lights(b,t)
        for im,x,y,a,z in EVENTS:
            if a<=t<z:
                p=ease((t-a)/.45);q=min(1,(z-t)/.28);put(b,fade(im,min(p,q)),x*S,(y+(1-p)*34)*S)
        r=cap_at(t)
        if r:
            im,c,_=r;p=ease((t-c["st"])/.16);put(b,fade(im,p),(W-im.width)/2,CAPB*S-im.height+(1-p)*12*S)
    if t>=CARD:
        b.alpha_composite(fade(card,min(1,(t-CARD)/.4)))
        if t>CARD+.4:lights(b,t)
        else:b.alpha_composite(Image.new("RGBA",(W,H)))
    return b
if __name__=="__main__":
    if OUT=="info":print(TOTAL,CARD);sys.exit()
    if OUT=="still":frame(T0).save(sys.argv[5]);sys.exit()
    for k in range(round(T0*FPS),min(round(T1*FPS),round(TOTAL*FPS))):sys.stdout.buffer.write(frame(k/FPS).tobytes())
