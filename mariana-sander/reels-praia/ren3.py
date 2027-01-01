import cv2;cv2.setNumThreads(1)
import sys,os,subprocess,numpy as np,json
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import re
from proj3 import SEG,N,P as PJ,new
src=open("ren.py").read()
W,H,FPS=1080,1920,30
F=lambda w,s:ImageFont.truetype(f"font/P{w}.ttf",s)
a=src.index("def word(");b=src.index("PH=[];KW=[]");exec(src[a:b])
a=src.index("EM=");b=src.index("FR=None");exec(src[a:b])
CAP=[]
for l in open(f"{PJ}3.txt").read().strip().split("\n"):
    h=l.split("|");h[-1]=re.sub(r"(^|[;/])([\d.]+) ",lambda m:f"{m[1]}{new(float(m[2])):.3f} ",h[-1])
    if l[0]=="K":h[1]=f"{new(float(h[1])):.3f}"
    CAP.append("|".join(h))
if PJ=="canga": CY,TOP=1500,0
else: CY,TOP=1552,0
Z=json.load(open("zoom.json"))[PJ]                       # por trecho: zoom, centro x
_h={i:np.argmax((np.load(f"{PJ}/s{i:02d}_a.npy",mmap_mode="r")>128).sum(2)>=8,axis=1)*2 for i in {s["src"] for s in SEG}}
HD=[_h[s["src"]][s["q0"]:s["q1"]] for s in SEG]
def tr(i):
    z,cx=Z.get(str(SEG[i]["src"]),[1,540]);z*=1.09 if SEG[i]["alt"] else 1;h0=int(_h[SEG[i]["src"]].min());T=max(575,1920-z*(1919-h0)) if (1920-z*(1919-h0))<575 else 1920-z*(1919-h0)
    return z,cx,h0,T
def head(t0,t1):
    m=1920
    for i,s in enumerate(SEG):
        z,cx,h0,T=tr(i);a_=max(0,round(t0*30)-s["o"]);b_=min(s["q1"]-s["q0"],round(t1*30)-s["o"])
        if b_>a_: m=min(m,T+z*(HD[i][a_:b_].min()-h0))
    return m
def box(l):
    S=4;BW,BH=740,234+56*(len(l)-1);im=Image.new("RGBA",(BW*S,BH*S),(0,0,0,0));d=ImageDraw.Draw(im);m=Image.new("L",im.size,0);HDR=104*S
    d.rectangle((0,0,BW*S,BH*S),fill=(255,255,255,255));d.rectangle((0,0,BW*S,HDR),fill=(0,0,0,255))
    ImageDraw.Draw(m).rounded_rectangle((0,0,BW*S-1,BH*S-1),34*S,fill=255);im.putalpha(m)
    I=lambda w,s:ImageFont.truetype(f"font/I{w}.ttf",s*S)
    d.text((BW*S/2,HDR/2),"Faça uma pergunta",font=I(700,40),fill="white",anchor="mm")
    for i,x in enumerate(l): d.text((BW*S/2,(169+i*56)*S),x,font=I(600,46),fill=(0,0,0),anchor="mm")
    return im.resize((BW,BH),Image.LANCZOS)
PH=[];KW=[];BXS=[]
for ln in CAP:
    if ln[0]=="B":                                         # B|ini|fim|linha/linha
        _,a,e,r=ln.split("|");a,e=float(a),float(e);im=box(r.split("/"));h=head(a,e)
        y=int(max(200,min(h+30-im.height,430)));BXS.append((a,e,im,y));PH.append(dict(t=a,w=[],h=10));continue
    if ln[0]=="K":                                         # K|fim|linha 1/linha 2
        _,e,r=ln.split("|");e=float(e);L=r.split("/");t0=min(float(x.split(" ",1)[0]) for x in r.replace("/",";").split(";"));h=head(t0,e)
        two=len(L)>1;num=L[0].split(" ",1)[1].isdigit();b2=int(min(h-14,560 if PJ=="canga" else 590))
        if two: Q=phrase(L[0],0,245 if num else 200,b2-168)+phrase(L[1],1,188,b2)
        else: Q=phrase(L[0],0,225,b2)
        KW.append((e,Q));PH.append(dict(t=t0,w=[],h=10));print(ln[:60],"cabeca",int(h),"base",b2) if len(sys.argv)<2 else 0;continue
    r=ln.split("|")[1];f=F(600,60);ws=[x.split(" ",1) for x in r.split(";")]
    tot=lambda f:sum(f.getlength(w) for _,w in ws)+f.getlength(" ")*(len(ws)-1)
    if tot(f)>900:f=F(600,int(60*900/tot(f)))
    x=(W-tot(f))/2;Q=[]
    for t,w in ws:
        im,l=word(w,f);b=[np.asarray(im.filter(ImageFilter.GaussianBlur(q)),np.float32)/255 for q in(9,6,3.5,1.5,0)];Q.append((float(t),int(round(x-40)),im.size,b));x+=l+f.getlength(" ")
    PH.append(dict(t=float(ws[0][0]),w=Q,h=f.size*2))
for a,b in zip(PH,PH[1:]+[None]): a["e"]=b["t"] if b else N/FPS+9
FR=(-9,[])
a=src.index("def caption(");b=src.index("# ---- caixinha");c_=src[a:b]
c_=c_.replace("k=np.clip((L-150)/55,0,1)","k=np.maximum(np.clip((L-120)/55,0,1),.75)");assert ".75)" in c_   # estampa/canga: sombra sempre firme
exec(c_)
Y0,Y1=150,760
def back_layer(t):
    A=np.zeros((Y1-Y0,W),np.float32);C=np.full((Y1-Y0,W,3),255,np.float32);on=bx=False
    for a,e,im,y in BXS:
        if not(a<=t<e+.2):continue
        q=np.clip((t-e)/.2,0,1);p=1 if a<=0 else np.clip((t-a+.03)/.2,0,1);p=1-(1-p)**3;z=(1-.25*q*q)*(.8+.2*p)
        v=im if z>.999 else im.resize((int(im.width*z),int(im.height*z)),Image.LANCZOS)
        v=np.asarray(v,np.float32);h,w=v.shape[:2];x=(W-w)//2;yy=y+im.height-h-Y0
        A[yy:yy+h,x:x+w]=v[...,3]/255*(1-q)*p;C[yy:yy+h,x:x+w]=v[...,:3];on=bx=True
    sb=np.roll(cv2.GaussianBlur(A,(0,0),14),6,0)*.14 if bx else 0
    K=np.zeros_like(A)
    for e,Q in KW:
        if Q and min(p["t"] for p in Q)-.1<=t<e+.02: on=True;paint(Q,t,e,K,C,Y0)
    if not on:return None
    k=.42                          # folhagem clara pede sombra um pouco mais firme
    s=1-(1-np.roll(cv2.GaussianBlur(K,(0,0),6),4,0)*k)*(1-cv2.GaussianBlur(K,(0,0),26)*k)
    return C,np.maximum(A,K),1-(1-s)*(1-sb)
yy_=np.arange(H,dtype=np.float32)
def maps(i):
    z,cx,h0,T=tr(i);yb=h0-24;cx=np.clip(cx,540/z,W-540/z)
    top=yy_*yb/(T-24) if T-24>z*yb+1 else yb+(yy_-(T-24))/z
    ys=np.where(yy_>=T-24,yb+(yy_-(T-24))/z,top);xs=(np.arange(W)-540)/z+cx
    return np.tile(xs[None].astype(np.float32),(H,1)),np.tile(ys[:,None].astype(np.float32),(1,W))
def frame(im,a,M,t):
    im=(im if M is None else cv2.remap(im,*M,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)).astype(np.float32)
    BL=back_layer(t)
    if BL is not None:
        C,ba,sh=BL;ba=ba[...,None];sh=sh[...,None]
        a=cv2.copyMakeBorder(cv2.resize(a,(1080,1280),interpolation=cv2.INTER_CUBIC),0,640,0,0,cv2.BORDER_CONSTANT)
        al=(a if M is None else cv2.remap(a,*M,cv2.INTER_LINEAR)).astype(np.float32)[Y0:Y1]/255;I=im[Y0:Y1].copy()
        a_=np.clip((al-.06)/.88,0,1)
        q=cv2.resize(1-al,None,fx=.25,fy=.25);wq=(q>.97).astype(np.float32)+1e-5
        bg=cv2.GaussianBlur(cv2.resize(I,None,fx=.25,fy=.25)*wq[...,None],(0,0),9)/cv2.GaussianBlur(wq,(0,0),9)[...,None]
        bg=cv2.resize(bg,(W,Y1-Y0));fg=np.clip((I-(1-a_[...,None])*bg)/np.maximum(a_,.12)[...,None],0,255)
        back=I*(1-sh);back=back*(1-ba)+C*ba
        zone=np.clip(ba+sh*6,0,1);im[Y0:Y1]=I*(1-zone)+(fg*a_[...,None]+back*(1-a_[...,None]))*zone
    caption(im,t);return np.clip(im,0,255).astype(np.uint8)
def read(i,q0,n):
    p=subprocess.Popen(["ffmpeg","-v","error","-i",f"{PJ}/s{SEG[i]['src']:02d}.mp4","-vf",f"trim=start_frame={q0+SEG[i]['q0']}:end_frame={q0+SEG[i]['q0']+n},scale=in_color_matrix=bt709","-vsync","0","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
    for _ in range(n): yield np.frombuffer(p.stdout.read(W*H*3),np.uint8).reshape(H,W,3)
    p.stdout.close();p.wait()
if __name__=="__main__" and len(sys.argv)>1:
    if sys.argv[1]=="still":
        for t in map(float,sys.argv[2:]):
            o=round(t*30);i,s=[(i,s) for i,s in enumerate(SEG) if s["o"]<=o][-1];q=o-s["o"]
            Image.fromarray(frame(next(read(i,q,1)),np.load(f"{PJ}/s{s['src']:02d}_a.npy",mmap_mode="r")[q+s["q0"]],maps(i),t)).save(f"{PJ}/v{o:04d}.png")
    else:
        j,J=int(sys.argv[2]),int(sys.argv[3]);idx=[i for i in range(len(SEG)) if (SEG[i]["o"]*J)//N==j]
        out=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-","-vf","scale=out_color_matrix=bt709:out_range=tv","-c:v","libx264","-crf","16","-preset","fast","-threads","1","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",f"{PJ}/p3_{j}.mp4"],stdin=subprocess.PIPE)
        for i in idx:
            s=SEG[i];n=s["q1"]-s["q0"];M=maps(i);A=np.load(f"{PJ}/s{s['src']:02d}_a.npy")[s["q0"]:]
            if abs(M[1]-yy_[:,None]).max()<.01 and abs(M[0]-np.arange(W)).max()<.01:M=None
            for q,im in enumerate(read(i,0,n)): out.stdin.write(frame(im,A[q],M,(s["o"]+q)/30).tobytes())
        out.stdin.close();out.wait();print(j,"ok")
