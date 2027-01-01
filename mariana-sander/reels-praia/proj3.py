from proj import SEG as S0,P
K=dict(aut="""0.27-2.80 3.12-6.62 7.20-8.95 9.08-10.72 10.87-13.50 13.66-18.05 18.12-21.40 21.47-22.84 22.97-24.17 24.23-25.32 25.55-26.31 26.42-29.23 29.30-30.87
30.93-32.42 32.72-35.25 35.35-36.50 36.60-37.77 37.88-40.88 41.00-41.60 41.73-43.33 43.58-46.47 46.57-49.20 49.30-50.97 51.10-52.53""",
canga="""0.07-0.56 0.79-1.72 2.33-3.17 3.33-4.38 4.47-4.96 5.07-8.78 9.29-10.57 10.66-13.42 13.50-15.98 16.20-18.40 18.52-20.50 20.63-21.88 22.04-22.50 22.72-24.07
24.09-25.38 25.79-26.98 27.00-27.84 28.72-29.08 29.40-31.87 32.02-35.30 35.39-38.93 39.62-41.06""")[P]
SEG=[];n=0;last=None
for b in K.split():
    a,e=[round(float(v)*30) for v in b.split("-")];i=[i for i,s in enumerate(S0) if s["o"]<=a][-1];s=S0[i];L=s["f1"]-s["f0"]
    q0,q1=a-s["o"],min(e-s["o"],L);assert q1>q0+6 and e-s["o"]<=L+1,(b,i,e-s["o"],L)
    alt=(not alt) if i==last else False;last=i
    SEG.append(dict(src=i,q0=q0,q1=q1,o=n,a=a,alt=alt));n+=q1-q0
N=n
def new(t):                     # tempo antigo -> novo (se caiu no silencio cortado, vai pro proximo bloco)
    f=t*30
    for s in SEG:
        if f<s["a"]:return s["o"]/30
        if f<s["a"]+s["q1"]-s["q0"]:return (s["o"]+f-s["a"])/30
    return N/30+(t if t>90 else 0)
