import cv2,numpy as np,subprocess,sys
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920
V={"normal":["Cafeína","Corante caramelo IV","Ácido fosfórico","Sódio","Aromatizantes","Açúcar"],
   "zero":["Ácido fosfórico","Corante caramelo IV","Sódio","Conservante","Acessulfame\nde potássio","Aspartame"]}
LOOP,SUG=86,177            # quadros do take: le, faz cara de ok e vai abrir | susto
def rd(f,vf,w,h):
    b=subprocess.run(["ffmpeg","-v","error","-i",f,"-vf",vf,"-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True,check=True).stdout
    return np.frombuffer(b,np.uint8).reshape(-1,h,w,3)
# direto do original HDR, sem arquivo intermediario, sem zoom
G="zscale=t=linear:npl=168,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0:peak=4,colorchannelmixer=rr=1.0:gg=0.985:bb=1.05,zscale=t=bt709:m=bt709:r=tv,format=yuv444p10le,unsharp=5:5:0.55:5:5:0,eq=contrast=1.04:saturation=1.04"
def take(i,n):return rd("coca/take.mov",f"trim=start_frame={i}:end_frame={i+n},setpts=PTS-STARTPTS,{G}",W,H)
A=take(LOOP,37);B=take(SUG,35)
# meme da referencia: faixa horizontal inteira, cortada logo abaixo do @; os 3 quadros com texto em ingles saem
M=rd("coca/ref.mp4","trim=start_frame=223:end_frame=263,setpts=PTS-STARTPTS,crop=720:456:0:442,scale=1080:684:flags=lanczos,unsharp=5:5:0.5",W,684)
EX=list(M[4:])                                    # explosao, velocidade original
# arremesso em camera lenta leve: quadros intermediarios feitos em rif.py
def throw():
    R=np.load("coca/thr.npy");out=[]
    for n,p in enumerate(R):
        z=2.4*(1+.0025*n);M_=np.float32([[z,0,540-z*225],[0,z,624-z*260]])
        out.append((cv2.warpAffine(p,M_,(W,1248),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE),n<=9))
    return out
TH=throw()
def txt(s,z):
    f=ImageFont.truetype("font/c/golos-text.ttf",z);im=Image.new("RGBA",(W,160),(0,0,0,0));ImageDraw.Draw(im).multiline_text((W/2,80),s,font=f,fill="white",stroke_width=4,stroke_fill=(10,10,10),anchor="mm",align="center",spacing=2);return np.asarray(im,np.float32)
def put(im,t,y):
    im=im.astype(np.float32);r=im[y-80:y+80];r+=(t[...,:3]-r)*t[...,3:]/255;return im.clip(0,255).astype(np.uint8)
assert (len(A),len(B),len(M))==(37,35,40),(len(A),len(B),len(M))
for v,L in [(sys.argv[1],V[sys.argv[1]])]:
    p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-","-i","coca/mus.wav","-filter_complex","[0:v]scale=out_color_matrix=bt709:out_range=tv[v];[1:a]anull[a]","-map","[v]","-map","[a]","-c:v","libx264","-crf","11","-preset","medium","-threads","2","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-c:a","aac","-b:a","256k","-movflags","+faststart",f"coca/{v}_v5.mp4"],stdin=subprocess.PIPE)
    for i in range(5):
        t=txt("Contém: "+L[i],62)
        for x in A:p.stdin.write(put(x,t,1330).tobytes())
    t=txt("Contém: "+L[5],72)
    for x in B:p.stdin.write(put(x,t,1330).tobytes())
    t2=txt("Contém: "+L[5],104 if L[5]=="Açúcar" else 92)
    for x,lab in TH:
        o=np.zeros((H,W,3),np.uint8);o[336:336+1248]=x;p.stdin.write((put(o,t2,336+int((409-260)*2.43+624)) if lab else o).tobytes())
    for x in EX:
        o=np.zeros((H,W,3),np.uint8);o[618:618+684]=x;p.stdin.write(o.tobytes())
    p.stdin.close();print(v,p.wait())
