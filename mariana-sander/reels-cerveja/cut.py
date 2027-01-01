import numpy as np,wave,json
def L(f): return np.frombuffer(wave.open(f).readframes(10**9),np.int16)/32768
# (take, ini, fim) blocos mantidos; pausas internas >=0.18s são comprimidas
B=[("1643",1.2,20.1),("1645",5.60,12.95),("1645",13.9,27.5)]
S=[]
for k,a,b in B:
    x=L(f"cerveja/{k}.wav"); h=160
    d=np.array([20*np.log10(np.sqrt((x[i*h:i*h+h]**2).mean())+1e-6) for i in range(len(x)//h)])
    sd=np.array([d[max(0,i-2):i+3].max() for i in range(len(d))]); sp=sd>-36.5
    runs=[];i=int(a*100)
    while i<int(b*100):
        if sp[i]:
            j=i
            while j<int(b*100) and sp[j]: j+=1
            runs.append([i/100,j/100]); i=j
        else: i+=1
    print(k,[(r[0],round(r[1]-r[0],2),round(d[int(r[0]*100):int(r[1]*100)].max())) for r in runs])
    runs=[r for r in runs if r[1]-r[0]>=.05]
    m=[runs[0]]
    for r in runs[1:]:
        if r[0]-m[-1][1]<.17: m[-1][1]=r[1]
        else: m.append(r)
    S+=[(k,round((r[0]-.045)*30)/30,round((r[1]+.055)*30)/30) for r in m]
t=0
for s in S: print(s[0],f"{s[1]:.2f}-{s[2]:.2f}  @{t:.2f}"); t+=s[2]-s[1]
print(t); json.dump(S,open("cerveja/edl.json","w"))
