import cv2;cv2.setNumThreads(1)
import sys,subprocess,numpy as np,cv2,json
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from edl import SEG,N
W,H=1080,1920;FPS=30
F=lambda w,s:ImageFont.truetype(f"font/P{w}.ttf",s)
# ---- legenda: frase = [(tempo,palavra)...]; G = palavra forte
CAP="""D|-0.1 Depende!;-0.1 @lingua
n|0.86 Eu;0.98 sei;1.26 que;1.42 você
n|1.66 vai;1.82 querer;2.02 jogar
n|2.28 o;2.46 celular;2.84 na;3.02 parede
n|3.42 quando;3.66 eu;3.80 falo;4.02 isso,
n|4.42 mas;4.60 calma,
n|5.00 vem;5.16 aqui;5.32 fazer
n|5.54 uma;5.70 continha
n|6.12 rápida;6.46 comigo.
n|6.78 Uma;6.94 lata;7.18 de;7.32 cerveja
n|7.64 tem;7.98 em;8.14 média
K|10.0|8.62 150/9.14 calorias
n|10.02 Três;10.64 já;11.02 vão;11.22 dar
K|13.2|11.50 450/12.34 calorias;12.5 @macaco
n|13.24 Isso;13.56 é;13.84 praticamente;14.50 um
K|16.42|15.28 pratão/15.94 de;16.16 comida;16.2 @brocolis
n|16.46 Minha;16.80 regra;17.14 é;17.36 clara:
K|18.95|17.84 decide/18.30 antes
n|18.96 quantas;19.68 você;19.90 vai;20.06 tomar,
n|20.60 de;20.74 preferência
n|21.38 poucas;22.10 ou;22.50 nenhuma.
n|23.14 Intercala;23.94 com
K|25.08|24.12 bastante/24.62 água
K|26.28|25.10 come/25.50 proteína;25.6 @ovo
n|26.30 e;26.76 depois;27.38 é
K|28.2|27.60 só/27.80 lazer;27.85 @globo
n|28.16 e;28.30 aproveitar
n|28.94 as;29.28 suas;29.54 férias,
n|30.04 a;30.22 praia;30.46 maravilhosa.
n|31.18 Porque;31.56 depois
n|32.10 eu;32.42 não;32.56 quero;32.86 ninguém
n|33.30 vindo;33.68 chorar
n|33.98 no;34.06 consultório
n|34.36 e;34.44 correndo
K|99|34.76 atrás;34.94 do/35.10 balde!;35.10 @chorando"""
def word(t,f):
    l=f.getlength(t);p=40;h=f.size*2;im=Image.new("L",(int(l)+2*p,h),0);ImageDraw.Draw(im).text((p,h*.68),t,font=f,fill=255,anchor="ls")
    return im,l
PH=[];KW=[]
EM="/home/user/cretae-e-build/mariana-sander/carrossel-hamburguer/emojis/"
D=lambda i,s:ImageFont.truetype("font/D%s.ttf"%"NI"[i],s)
def phrase(r,i,mx,base,mw=900):
    """linha em DM Serif; @nome = emoji do carrossel, alinhado ao texto"""
    ws=[x.split(" ",1) for x in r.split(";")];c=D(i,100)
    u=lambda w:.80 if w[0]=="@" else c.getlength(w)/100
    sp=.20;tot=sum(u(w) for _,w in ws)+sp*(len(ws)-1);z=int(min(mx,mw/tot));f=D(i,z);x=(W-tot*z)/2;P=[]
    for t,w in ws:
        if w[0]=="@":
            e=Image.open(EM+w[1:]+".png").convert("RGBA");n=int(z*.80);e.thumbnail((n,n),Image.LANCZOS)
            P.append(dict(t=float(t),x=int(x+(n-e.width)/2),y=int(base+z*.06-(n+e.height)/2),em=e))
        else:
            im,l=word(w,f);b=[np.asarray(im.filter(ImageFilter.GaussianBlur(q)),np.float32)/255 for q in(20,13,7,3,0)]
            P.append(dict(t=float(t),x=int(round(x-40)),y=int(base-im.height*.68),b=b))
        x+=(u(w)+sp)*z
    return P
def paint(P,t,end,A,C,y0):
    ou=np.clip((end-t)/.13,0,1)
    for p in P:
        q=np.clip((t-(p["t"]-.1))/.17,0,1);k=min(q,ou)
        if k<=0:continue
        if "em" in p:
            e=p["em"];z=.55+.45*(1-(1-k)**2);e=e if z>.995 else e.resize((max(1,int(e.width*z)),max(1,int(e.height*z))),Image.LANCZOS)
            v=np.asarray(e,np.float32);g=v[...,3]/255*k;x=p["x"]+(p["em"].width-e.width)//2;y=p["y"]+(p["em"].height-e.height)//2-y0;rgb=v[...,:3]
        else: g=p["b"][int(round(k*4))]*min(1,k*1.15);x=p["x"];y=p["y"]-y0;rgb=None
        h,w=g.shape;ya,yb=max(0,y),min(A.shape[0],y+h);xa,xb=max(0,x),min(W,x+w)
        if yb<=ya or xb<=xa: continue
        cut=(slice(ya-y,yb-y),slice(xa-x,xb-x));g=g[cut]
        if rgb is not None: C[ya:yb,xa:xb]=np.where(g[...,None]>.004,rgb[cut],C[ya:yb,xa:xb])
        A[ya:yb,xa:xb]=np.maximum(A[ya:yb,xa:xb],g)
FR=None
for ln in CAP.split("\n"):
    if ln[0]=="D":
        FR=(.84,phrase(ln[2:],0,210,1590,930));PH.append(dict(t=-.1,w=[],h=10));continue
    if ln[0]=="K":
        _,e,r=ln.split("|");L=r.split("/");num=L[0].split(" ",1)[1].isdigit()
        P=phrase(L[0],0,245 if num else 205,385 if num else 365)+phrase(L[1],1,190,540)
        KW.append((float(e),P)); PH.append(dict(t=P[0]["t"],w=[],h=10)); continue
    k,r=ln.split("|");f=F(600,178 if k=="D" else 52);ws=[x.split(" ",1) for x in r.split(";")];sp=f.getlength(" ")
    tot=sum(f.getlength(w) for _,w in ws)+sp*(len(ws)-1)
    if tot>900: f=F(600,int(f.size*900/tot));sp=f.getlength(" ");tot=sum(f.getlength(w) for _,w in ws)+sp*(len(ws)-1)
    x=(W-tot)/2;P=[]
    for t,w in ws:
        im,l=word(w,f);b=[np.asarray(im.filter(ImageFilter.GaussianBlur(r)),np.float32)/255 for r in(9,6,3.5,1.5,0)]
        P.append((float(t),int(round(x-40)),im.size,b));x+=l+sp
    PH.append(dict(t=float(ws[0][0]),w=P,h=f.size*2))
for a,b in zip(PH,PH[1:]+[None]): a["e"]=b["t"] if b else N/FPS+9
CY=1552
def caption(out,t):
    if t<FR[0]:
        A=np.zeros((420,W),np.float32);C=np.full((420,W,3),255,np.float32);paint(FR[1],t,FR[0],A,C,1330)
        R=out[1330:1750];sh=np.roll(cv2.GaussianBlur(A,(0,0),7),4,0)*.35;R*=(1-sh)[...,None];R+=(C-R)*A[...,None]
    for p in PH:
        if not(p["t"]-.1<=t<p["e"]+.02):continue
        y0=int(CY-p["h"]/2);A=np.zeros((p["h"],W),np.float32)
        ou=np.clip((p["e"]-.03-t)/.13,0,1)          # some desfocando
        for tw,x,(w,h),b in p["w"]:
            q=np.clip((t-(tw-.1))/.17,0,1)          # entra desfocando
            if q<=0:continue
            e=min(q,ou);g=b[int(round(e*4))]*min(1,e*1.15)
            A[:,x:x+w]=np.maximum(A[:,x:x+w],g)
        R=out[y0:y0+p["h"]]
        L=cv2.GaussianBlur(R.mean(2),(0,0),14); k=np.clip((L-150)/55,0,1)
        g1=np.roll(cv2.GaussianBlur(A,(0,0),5),3,0); g2=np.clip(cv2.GaussianBlur(A,(0,0),3)*1.7,0,1); g3=np.clip(cv2.GaussianBlur(A,(0,0),16)*1.5,0,1)
        s=(1-(1-g1*.5)*(1-k*g2*.62)*(1-k*g3*.5))[...,None]
        R*=1-s; R+=(255-R)*A[...,None]
# ---- caixinha
BX,BY,BW,BH=170,272,740,346
def box():
    S=4;im=Image.new("RGBA",(BW*S,BH*S),(0,0,0,0));d=ImageDraw.Draw(im);m=Image.new("L",im.size,0);r=34*S;HD=104*S
    d.rectangle((0,0,BW*S,BH*S),fill=(255,255,255,255));d.rectangle((0,0,BW*S,HD),fill=(0,0,0,255))
    ImageDraw.Draw(m).rounded_rectangle((0,0,BW*S-1,BH*S-1),r,fill=255);im.putalpha(m)
    I=lambda w,s:ImageFont.truetype(f"font/I{w}.ttf",s*S)
    d.text((BW*S/2,HD/2),"Faça uma pergunta",font=I(700,40),fill="white",anchor="mm")
    for i,l in enumerate(["Quantas cervejas eu posso","tomar sem estragar a dieta?"]):
        d.text((BW*S/2,(150+i*56)*S),l,font=I(600,46),fill=(0,0,0),anchor="mm")
    return im.resize((BW,BH),Image.LANCZOS)
Bx=box();OUT=5.50;Y0,Y1=170,720
def back_layer(t):
    """(cor, alfa, sombra) do que fica atras da cabeca"""
    A=np.zeros((Y1-Y0,W),np.float32);C=np.full((Y1-Y0,W,3),255,np.float32)
    if t<OUT+.2:
        q=np.clip((t-OUT)/.2,0,1);z=1-.25*q*q;im=Bx if q==0 else Bx.resize((int(BW*z),int(BH*z)),Image.LANCZOS)
        v=np.asarray(im,np.float32);h,w=v.shape[:2];x=(W-w)//2;y=BY+BH-h-Y0
        A[y:y+h,x:x+w]=v[...,3]/255*(1-q);C[y:y+h,x:x+w]=v[...,:3]
        return C,A,np.roll(cv2.GaussianBlur(A,(0,0),14),6,0)*.14
    on=False
    for e,P in KW:
        if not(P[0]["t"]-.1<=t<e+.02):continue
        on=True;paint(P,t,e,A,C,Y0)
    if not on:return None
    s=1-(1-np.roll(cv2.GaussianBlur(A,(0,0),6),4,0)*.28)*(1-cv2.GaussianBlur(A,(0,0),26)*.28)
    return C,A,s
T=int(json.load(open("cerveja/head.json"))["T"]);HT=json.load(open("cerveja/head.json"))["seg"]
yy=np.arange(H,dtype=np.float32)
def maps(s,i):
    z=s["z"];T=max(560,1920-z*(1919-HT[i]));yb=HT[i]-24
    ys=np.where(yy>=T-24,yb+(yy-(T-24))/z,yy*yb/(T-24));xs=(np.arange(W)-540)/z+540
    return np.tile(xs[None].astype(np.float32),(H,1)),np.tile(ys[:,None].astype(np.float32),(1,W))
def read(k,f0,n,ext,pf,c):
    p=subprocess.Popen(["ffmpeg","-v","error","-ss",f"{max(0,f0-.5)/30:.5f}","-i",f"cerveja/{k}{ext}","-frames:v",str(n),"-f","rawvideo","-pix_fmt",pf,"-"],stdout=subprocess.PIPE)
    for _ in range(n): yield np.frombuffer(p.stdout.read(W*H*c),np.uint8).reshape((H,W,3) if c==3 else (H,W))
    p.stdout.close();p.wait()
def frame(s,i,im,a,M,t):
    im=cv2.remap(im,*M,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    BL=back_layer(t)
    if BL is not None:
        C,ba,sh=BL;ba=ba[...,None];sh=sh[...,None]
        al=cv2.remap(a,*M,cv2.INTER_LINEAR).astype(np.float32)[Y0:Y1]/255;I=im[Y0:Y1].copy()
        a_=np.clip((al-.06)/.88,0,1)
        q=cv2.resize(1-al,None,fx=.25,fy=.25);wq=(q>.97).astype(np.float32)+1e-5
        bg=cv2.GaussianBlur(cv2.resize(I,None,fx=.25,fy=.25)*wq[...,None],(0,0),9)/cv2.GaussianBlur(wq,(0,0),9)[...,None]
        bg=cv2.resize(bg,(W,Y1-Y0));fg=np.clip((I-(1-a_[...,None])*bg)/np.maximum(a_,.12)[...,None],0,255)
        back=I*(1-sh);back=back*(1-ba)+C*ba
        zone=np.clip(ba+sh*6,0,1);im[Y0:Y1]=I*(1-zone)+(fg*a_[...,None]+back*(1-a_[...,None]))*zone
    caption(im,t);return np.clip(im,0,255).astype(np.uint8)
if __name__=="__main__":
    if sys.argv[1]=="still":
        for o in map(int,sys.argv[2:]):
            i,s=[(i,s) for i,s in enumerate(SEG) if s["o"]<=o][-1];f=s["f0"]+o-s["o"]
            im=next(read(s["k"],f,1,".mp4","rgb24",3));a=next(read(s["k"],f,1,"_a.mkv","gray",1))
            Image.fromarray(frame(s,i,im,a,maps(s,i),o/30)).save(f"cerveja/st{o}.png")
    else:
        j,J=int(sys.argv[2]),int(sys.argv[3]);idx=[i for i in range(len(SEG)) if (SEG[i]["o"]*J)//N==j]
        out=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-","-vf","scale=out_color_matrix=bt709:out_range=tv","-c:v","libx264","-crf","15","-preset","fast","-threads","1","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",f"cerveja/part{j}.mp4"],stdin=subprocess.PIPE)
        for i in idx:
            s=SEG[i];n=s["f1"]-s["f0"];M=maps(s,i)
            for q,(im,a) in enumerate(zip(read(s["k"],s["f0"],n,".mp4","rgb24",3),read(s["k"],s["f0"],n,"_a.mkv","gray",1))):
                out.stdin.write(frame(s,i,im,a,M,(s["o"]+q)/30).tobytes())
        out.stdin.close();out.wait();print(j,"ok")
