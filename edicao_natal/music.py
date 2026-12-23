# "Noite Feliz" (1818, dominio publico) em caixinha de musica, sintetizada
import numpy as np,wave,sys
SR=48000; D=float(sys.argv[1]); N=int(SR*(D+1)); L=np.zeros(N);R=np.zeros(N); rng=np.random.default_rng(3)
def f(m): return 440*2**((m-69)/12)
def bell(m,t,g,pan):
    n=int(SR*2.6);i=int(t*SR)
    if i>=N:return
    x=np.arange(n)/SR;h=f(m)
    s=sum(a*np.sin(2*np.pi*h*r*x)*np.exp(-x*d) for r,a,d in[(1,1,2.2),(2,.35,3.5),(3.01,.14,6),(5.4,.06,12)])
    s*=np.minimum(1,x/.004)*g; e=min(N,i+n); L[i:e]+=s[:e-i]*(1-pan);R[i:e]+=s[:e-i]*pan
def pad(ms,t,d,g):
    n=int(SR*(d+1.2));i=int(t*SR);x=np.arange(n)/SR
    env=np.minimum(1,x/.7)*np.clip((d+1.2-x)/1.2,0,1)
    for k,m in enumerate(ms):
        for dt,ch in((-.4,L),(.4,R)):
            e=min(N,i+n)
            if i<N: ch[i:e]+=(g*env*(np.sin(2*np.pi*(f(m)+dt)*x)+.25*np.sin(4*np.pi*f(m)*x)))[:e-i]
G,A,B,C,Dd,E,F=67,69,71,72,74,76,77
b=.55
mel=[(G,1.5),(A,.5),(G,1),(E-12,3),(G,1.5),(A,.5),(G,1),(E-12,3),(Dd,2),(Dd,1),(B,3),(C,2),(C,1),(G,3),
 (A,2),(A,1),(C,1.5),(B,.5),(A,1),(G,1.5),(A,.5),(G,1),(E-12,3),(A,2),(A,1),(C,1.5),(B,.5),(A,1),(G,1.5),(A,.5),(G,1),(E-12,3),
 (Dd,2),(Dd,1),(F,1.5),(Dd,.5),(B,1),(C,3),(E,3),(C,1.5),(G,.5),(E-12,1),(G,1.5),(F-12,.5),(Dd-12,1),(C-12,5)]
Cc,Gc,Fc=(48,55,64),(43,55,62),(41,53,60)
ch=[Cc]*4+[Gc]*2+[Cc]*2+[Fc]*2+[Cc]*2+[Fc]*2+[Cc]*2+[Gc]*2+[Cc]*2+[Cc,Gc,Cc,Cc]
t=.15
for m,d in mel: bell(m+12,t,.30,.42+.16*rng.random()); t+=d*b
for k,c in enumerate(ch):
    t0=.15+k*3*b; pad(c,t0,3*b,.035)
    for j,m in enumerate((c[0]+12,c[1]+12,c[2]+12)): bell(m,t0+j*b,.09,.3+.2*j)
# reverb
ir=lambda s:np.random.default_rng(s).standard_normal(int(SR*1.8))*np.exp(-np.arange(int(SR*1.8))/SR*3.2)
def rv(x,s):
    n=len(x)+int(SR*1.8);y=np.fft.irfft(np.fft.rfft(x,n)*np.fft.rfft(ir(s),n),n)[:len(x)];return x+y*.35/np.abs(y).max()*np.abs(x).max()
x=np.stack([rv(L,1),rv(R,2)],1)[:int(D*SR)]
x*=np.clip((D-np.arange(len(x))/SR)/1.6,0,1)[:,None]; x*=.7/np.abs(x).max()
w=wave.open("music.wav","wb");w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype(np.int16).tobytes())
print("melodia termina",t)
