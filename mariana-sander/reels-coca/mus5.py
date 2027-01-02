import subprocess,numpy as np,wave
from scipy.signal import stft
SR=48000
a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i","coca/ref.mp4","-ac","2","-ar","48000","-f","f32le","-"],capture_output=True).stdout,np.float32).reshape(-1,2)
m=a[:int(8.74*SR)].mean(1);h=480;_,_,Z=stft(m,SR,nperseg=2048,noverlap=2048-h);S=np.log1p(200*abs(Z[:400]));on=np.maximum(np.diff(S,axis=1),0).sum(0);on-=on.mean()
ac={l:float((on[l:]*on[:-l]).sum()/np.sqrt((on[l:]**2).sum()*(on[:-l]**2).sum())) for l in range(40,420)}
print([(l/100,round(v,2)) for l,v in sorted(ac.items(),key=lambda t:-t[1])[:12]])
l=max((l for l in ac if 120<=l<=420),key=ac.get)
end=int(8.72*SR);w=m[end-int(.35*SR):end];L=max(range(int((l/100-.012)*SR),int((l/100+.012)*SR)),key=lambda L:float((w*m[end-len(w)-L:end-L]).sum()))
need=int(280/30*SR);f=int(.06*SR);o=a[:end].copy();ext=a[end-L-f:end-L+need-end].copy();r=np.linspace(0,1,f)[:,None]
o[-f:]=o[-f:]*np.cos(r*np.pi/2)+ext[:f]*np.sin(r*np.pi/2);o=np.vstack([o,ext[f:]]);k=int(.3*SR);o[-k:]*=np.linspace(1,0,k)[:,None]
print("volta",L/SR,"dur",len(o)/SR,"pico",abs(o).max())
with wave.open("coca/mus.wav","wb") as W:W.setnchannels(2);W.setsampwidth(2);W.setframerate(SR);W.writeframes((o.clip(-1,1)*32767).astype(np.int16).tobytes())
