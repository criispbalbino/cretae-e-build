import subprocess,numpy as np,json
from edl import SEG
w,h=270,480;Z={}
for k in("1643","1645"):
    b=subprocess.run(["ffmpeg","-v","error","-i",f"cerveja/{k}_a.mkv","-vf",f"scale={w}:{h}:flags=area","-f","rawvideo","-pix_fmt","gray","-"],capture_output=True).stdout
    Z[k]=np.frombuffer(b[:len(b)//(w*h)*w*h],np.uint8).reshape(-1,h,w)
o=[]
for s in SEG:
    a=Z[s["k"]][s["f0"]:s["f1"]]>128
    top=[(np.argmax(f.sum(1)>=6)*4) for f in a]; 
    cx=[np.nonzero(f[t//4:t//4+25].any(0))[0].mean()*4 if f.any() else 0 for f,t in zip(a,top)]
    print(s["k"],s["o"],"topo",min(top),max(top),"cx",int(min(cx)),int(max(cx)),len(a));o.append(int(min(top)))
json.dump(dict(T=572,seg=o),open("cerveja/head.json","w"))
