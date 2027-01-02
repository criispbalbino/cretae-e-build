import cv2,numpy as np,subprocess,sys
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920
V={"normal":["Cafeína","Corante caramelo IV","Ácido fosfórico","Sódio","Aromatizantes","Açúcar"],
   "zero":["Ácido fosfórico","Corante caramelo IV","Sódio","Conservante","Acessulfame\nde potássio","Aspartame"]}
LOOP,SUG=86,177            # quadros do take: le, faz cara de ok e vai abrir | susto
def rd(f,vf,w,h):
    b=subprocess.run(["ffmpeg","-v","error","-i",f,"-vf",vf,"-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True,check=True).stdout
    return np.frombuffer(b,np.uint8).reshape(-1,h,w,3)
A=rd("coca/t.mp4",f"trim=start_frame={LOOP}:end_frame={LOOP+37},setpts=PTS-STARTPTS",W,H);B=rd("coca/t.mp4",f"trim=start_frame={SUG}:end_frame={SUG+35},setpts=PTS-STARTPTS,scale=1166:-2:flags=lanczos,crop=1080:1920:0:60",W,H)
# meme da referencia: faixa horizontal inteira, cortada logo abaixo do @; os 3 quadros com texto em ingles saem
M=rd("coca/ref.mp4","trim=start_frame=223:end_frame=263,setpts=PTS-STARTPTS,crop=720:456:0:442,scale=1080:684:flags=lanczos,unsharp=5:5:0.5",W,684)
M=[M[i] for i in [0,0,1,1,2,2,3]+list(range(4,40))]
def txt(s,z):
    f=ImageFont.truetype("font/c/golos-text.ttf",z);im=Image.new("RGBA",(W,160),(0,0,0,0));ImageDraw.Draw(im).multiline_text((W/2,80),s,font=f,fill="white",stroke_width=4,stroke_fill=(10,10,10),anchor="mm",align="center",spacing=2);return np.asarray(im,np.float32)
def put(im,t,y):
    im=im.astype(np.float32);r=im[y-80:y+80];r+=(t[...,:3]-r)*t[...,3:]/255;return im.clip(0,255).astype(np.uint8)
assert (len(A),len(B),len(M))==(37,35,43),(len(A),len(B),len(M))
for v,L in V.items():
    p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-","-i","coca/ref.mp4","-filter_complex","[0:v]scale=out_color_matrix=bt709:out_range=tv[v];[1:a]atrim=0:8.7667,afade=t=out:st=8.6:d=0.16[a]","-map","[v]","-map","[a]","-c:v","libx264","-crf","16","-preset","fast","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-c:a","aac","-b:a","256k","-movflags","+faststart",f"coca/{v}.mp4"],stdin=subprocess.PIPE)
    for i in range(5):
        t=txt("Contém: "+L[i],62)
        for x in A:p.stdin.write(put(x,t,1330).tobytes())
    t=txt("Contém: "+L[5],72)
    for x in B:p.stdin.write(put(x,t,1330).tobytes())
    for x in M:
        o=np.zeros((H,W,3),np.uint8);o[618:618+684]=x;p.stdin.write(o.tobytes())
    p.stdin.close();print(v,p.wait())
