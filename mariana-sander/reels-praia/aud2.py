import subprocess,numpy as np,wave
from proj import SEG,N,P
SR=48000;A={}
y=np.zeros(N*1600)
for s in SEG:
    k=s["k"]
    if k not in A:A[k]=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f"cerveja/src/{k}.mov","-map","0:a:0","-ac","1","-ar",str(SR),"-f","s16le","-"],capture_output=True).stdout,np.int16)/32768
    x=A[k][s["f0"]*1600:s["f1"]*1600].copy();n=int(.02*SR);x[:n]*=np.linspace(0,1,n);x[-n:]*=np.linspace(1,0,n);y[s["o"]*1600:s["o"]*1600+len(x)]=x
w=wave.open(f"{P}/raw.wav","wb");w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((y*32767).astype(np.int16).tobytes());w.close()
h=480
for s in SEG:
    x=A[s["k"]];g=lambda f:" ".join("%d"%-round(20*np.log10(np.sqrt((x[max(0,f*1600+i*h):max(0,f*1600+i*h)+h]**2).mean()+1e-12))) for i in range(-12,12)) if f*1600<len(x)-12*h else "-"
    print(s["k"],"@%.2f"%(s["o"]/30),"INI",g(s["f0"]),"| FIM",g(s["f1"]))
print(N/30)
