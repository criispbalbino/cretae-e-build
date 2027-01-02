import numpy as np,cv2,subprocess,onnxruntime as ort
b=subprocess.run(["ffmpeg","-v","error","-i","coca/ref.mp4","-vf","trim=start_frame=220:end_frame=226,setpts=PTS-STARTPTS,crop=450:520:0:379","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
P=np.frombuffer(b,np.uint8).reshape(-1,520,450,3);lut=(np.clip((np.arange(256)/255.)**(1/1.75)*1.08-.03,0,1)*255).astype(np.uint8);K=[]
for i in (0,1,3,5):
    p=P[i].copy()
    if i<2:
        m=np.zeros(p.shape[:2],np.uint8);m[380:437,136:450]=255;p=cv2.inpaint(p,m,5,cv2.INPAINT_TELEA)
    p=lut[cv2.fastNlMeansDenoisingColored(p,None,3,5,5,15)].astype(np.float32);g=p@np.float32([.3,.59,.11]);q=np.clip((g-20)/90,0,1)[...,None];K.append((g[...,None]+(p-g[...,None])*q).clip(0,255)/255)
s=ort.InferenceSession("rife/a.onnx",providers=["CPUExecutionProvider"])
def mid(a,b,t):
    f=lambda x:np.pad(x,((0,24),(0,30),(0,0)),mode="edge").transpose(2,0,1)[None].astype(np.float32)
    return s.run(None,{"img0":f(a),"img1":f(b),"timestep":np.float32([t])})[0][0].transpose(1,2,0)[:520,:450].clip(0,1)
n=[8,5,10];O=[]
for j in range(3):O+=[K[j]]+[mid(K[j],K[j+1],k/n[j]) for k in range(1,n[j])]
O.append(K[3]);O=(np.stack(O)*255).round().astype(np.uint8);np.save("coca/thr.npy",O);print(O.shape)
S=np.vstack([np.hstack([cv2.resize(x,(270,312)) for x in list(O[i:i+7])+[O[0]*0]*(7-len(O[i:i+7]))]) for i in range(0,len(O),7)]);cv2.imwrite("coca/thr.png",S[...,::-1])
