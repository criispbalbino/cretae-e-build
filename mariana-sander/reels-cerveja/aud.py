import subprocess,numpy as np,wave
from edl import SEG,N
SR=48000
A={k:np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f"cerveja/src/{k}.mov","-map","0:a:0","-ac","1","-ar",str(SR),"-f","s16le","-"],capture_output=True).stdout,np.int16)/32768 for k in("1643","1645")}
y=np.zeros(N*1600)
for s in SEG:
    x=A[s["k"]][s["f0"]*1600:s["f1"]*1600].copy(); n=int(.015*SR); x[:n]*=np.linspace(0,1,n); x[-n:]*=np.linspace(1,0,n); y[s["o"]*1600:s["o"]*1600+len(x)]=x
w=wave.open("cerveja/raw.wav","wb");w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((y*32767).astype(np.int16).tobytes());w.close();print(N/30)
