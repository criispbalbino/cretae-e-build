import wave,numpy as np
from proj3 import SEG,N,P
x=np.frombuffer(wave.open(f"{P}/raw.wav").readframes(10**9),np.int16)/32768;y=[]
for s in SEG:
    z=x[s["a"]*1600:(s["a"]+s["q1"]-s["q0"])*1600].copy();n=600;z[:n]*=np.linspace(0,1,n);z[-n:]*=np.linspace(1,0,n);y.append(z)
y=np.concatenate(y);assert len(y)==N*1600;w=wave.open(f"{P}/raw3.wav","wb");w.setnchannels(1);w.setsampwidth(2);w.setframerate(48000);w.writeframes((y*32767).astype(np.int16).tobytes());w.close();print(P,N/30,len(SEG))
