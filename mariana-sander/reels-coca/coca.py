import cv2;cv2.setNumThreads(2)
import numpy as np,subprocess,sys
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920;V=sys.argv[1]                       # acucar | aspartame
# (ini,fim no take, texto, zoom ini, zoom fim, centro x, centro y)
T=[(45,71,"Contém: Ácido fosfórico",1,1.01),(71,97,"Contém: Urânio",1.01,1.02),(97,124,"Contém: Fluido de freio",1.02,1.03),(124,148,"Contém: Desentupidor de pia",1.03,1.04),(148,176,"Contém: Microplásticos",1.04,1.05),
   (176,212,"Contém: "+("Açúcar" if V=="acucar" else "Aspartame"),1.1,1.2),(224,292,None,1.36,1.12)]
N=sum(b-a for a,b,*_ in T);DROP=N-68
def txt(s):
    f=ImageFont.truetype("font/I700.ttf",64);im=Image.new("RGBA",(W,140),(0,0,0,0))
    ImageDraw.Draw(im).text((W/2,70),s,font=f,fill="white",stroke_width=5,stroke_fill=(15,15,15),anchor="mm");return np.asarray(im,np.float32)
rng=np.random.default_rng(4)
def noise(l,asp,w=270,h=480):                      # ruido periodico (sem emenda), esticado na vertical como chama
    fy=np.fft.fftfreq(h)[:,None]*h;fx=np.fft.fftfreq(w)[None]*w;f=np.sqrt((fx)**2+(fy*asp*w/h)**2);amp=np.where(f>0,1/np.maximum(f,l)**1.7,0)
    o=np.fft.ifft2(np.fft.fft2(rng.standard_normal((h,w)))*amp).real;o=(o-o.mean())/o.std();return np.clip(o*.19+.5,0,1).astype(np.float32)
n1,n2,n3=noise(5,2.6),noise(11,2.2),noise(3,1)
LUT=np.zeros((256,3),np.float32);xs=[0,.25,.45,.65,.82,1]
for c,v in enumerate([(0,70,190,255,255,255),(0,8,55,140,215,250),(0,0,5,20,90,200)]):LUT[:,c]=np.interp(np.linspace(0,1,256),xs,v)
yy=np.linspace(0,1,480)[:,None];xx=np.arange(270)[None]
def fire(q,top,seed=0):
    dx=((np.roll(n3,-int(q*6)+seed,0)-.5)*50*(1.15-yy)).astype(np.float32)
    mx=np.mod(xx+dx+seed,269).astype(np.float32);my=np.tile(np.arange(480,dtype=np.float32)[:,None],(1,270))
    a=cv2.remap(np.roll(n1,-int(q*12)+seed*3,0),mx,my,cv2.INTER_LINEAR);b=np.roll(n2,-int(q*19)-seed,0)
    hg=np.clip((yy-top)/(1-top),0,1);v=np.clip((a*.65+b*.45-.72+hg*1.05)*1.25,0,1)*np.clip(hg*6,0,1)
    v=cv2.GaussianBlur(cv2.resize(v.astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC),(0,0),2).clip(0,1);return LUT[(v*255).astype(int)],np.clip(v*2.6,0,1)[...,None]
E_=[(rng.random()*W,rng.random()*H,rng.uniform(9,24),rng.uniform(2,6),rng.random()*6) for _ in range(90)]
AL=np.load("coca/a.npy")
def crop(im,z,cx=.42,cy=.38):
    w,h=W/z,H/z;x=min(max(cx*W-w/2,0),W-w);y=min(max(cy*H-h/2,0),H-h);M=np.float32([[z,0,-x*z],[0,z,-y*z]]);return M
def grade(im):
    im=im/255;g=im.mean(2,keepdims=True);im=g+(im-g)*.9;return np.clip(im**.96,0,1)*255
def drop(im,a,q,z):
    sh=14*np.exp(-q/9)+4;M=crop(im,z*1.03,.40,.40);M[:,2]+=[sh*np.sin(q*2.3),sh*np.cos(q*3.1)]
    im=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32);a=cv2.warpAffine(cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC),M,(W,H)).astype(np.float32)[...,None]/255
    g=im@np.float32([.3,.59,.11]);g=np.clip((g/255-.5)*1.45+.5,0,1)**1.1
    def duo(g):return np.stack([np.interp(g,[0,.5,1],v) for v in((8,165,255),(5,128,243),(3,70,205))],2).astype(np.float32)
    me=duo(g)*.72+np.clip((im-128)*1.25+120,0,255)*.28;bg=duo(g*.32)*.6
    f,fa=fire(q,.02);grow=min(1,q/5);bg=bg+(f-bg)*fa*grow
    bg=np.ascontiguousarray(bg,np.float32)
    for x,y,v,r,p in E_:
        X=(x+30*np.sin(q*.25+p))%W;Y=(y-q*v)%H;cv2.circle(bg,(int(X),int(Y)),int(r),(255,190,80),-1,cv2.LINE_AA)
    rim=np.clip(cv2.GaussianBlur(1-a[...,0],(0,0),22)*a[...,0]*1.5,0,1)[...,None]*np.float32([255,120,25])*.5*grow
    o=bg*(1-a)+(me+rim)*a
    f2,fb=fire(q+40,.80,60);o=o+(f2-o)*fb*.92*grow
    s=cv2.resize(o,(W//4,H//4),interpolation=cv2.INTER_AREA);o=255-(255-np.clip(o,0,255))*(1-cv2.resize(cv2.GaussianBlur(np.clip(s-150,0,255),(0,0),14),(W,H))/255*.75)
    if q<3:o=o*.12                                 # pisca preto e estoura no branco, como na referencia
    elif q<8:o=o+(255-o)*(1-(q-3)/5)
    return np.clip(o,0,255)
def main(only=None):
    p=subprocess.run(["true"]);rd=subprocess.Popen(["ffmpeg","-v","error","-i","coca/t.mp4","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
    want={};o=0
    for s in T:
        for k in range(s[0],s[1]):want[k]=(o+k-s[0],s)
        o+=s[1]-s[0]
    out=None if only else subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-","-vf","scale=out_color_matrix=bt709:out_range=tv","-c:v","libx264","-crf","16","-preset","fast","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",f"coca/{V}_v.mp4"],stdin=subprocess.PIPE)
    TX={s[2]:txt(s[2]) for s in T if s[2]}
    for k in range(292):
        b=np.frombuffer(rd.stdout.read(W*H*3),np.uint8).reshape(H,W,3)
        if k not in want:continue
        n,s=want[k]
        if only and n not in only:continue
        u=(k-s[0])/(s[1]-s[0]);z=s[3]+(s[4]-s[3])*(1-(1-u)**2 if s[2] is None or s[0]==176 else u)
        if s[2] is None:im=drop(grade(b.astype(np.float32)).astype(np.uint8),AL[k-215],k-s[0],z)
        else:
            im=grade(cv2.warpAffine(b,crop(b,z),(W,H),flags=cv2.INTER_CUBIC).astype(np.float32))
            t=TX[s[2]];y=1420;r=im[y:y+140];r+=(t[...,:3]-r)*t[...,3:]/255
        im=im.clip(0,255).astype(np.uint8)
        if only:Image.fromarray(im).save(f"coca/q{n:03d}.png")
        else:out.stdin.write(im.tobytes())
    rd.stdout.close()
    if out:out.stdin.close();out.wait();print(V,N/30,"virada",DROP/30)
main(set(map(int,sys.argv[2:])) if len(sys.argv)>2 else None)
