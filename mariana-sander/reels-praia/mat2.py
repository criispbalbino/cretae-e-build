import sys,subprocess,numpy as np,onnxruntime as ort,time,glob
w,h=540,640;j,J=int(sys.argv[1]),int(sys.argv[2]);F=sorted(glob.glob("aut/s??.mp4")+glob.glob("canga/s??.mp4"))[j::J]
o=ort.SessionOptions();o.intra_op_num_threads=1
s=ort.InferenceSession("rvm/r50.onnx",o,providers=["CPUExecutionProvider"]);t=time.time();n=0
for f in F:
    b=subprocess.run(["ffmpeg","-v","error","-i",f,"-vf",f"crop=1080:1280:0:0,scale={w}:{h}:flags=area","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
    X=np.frombuffer(b,np.uint8).reshape(-1,h,w,3);r=[np.zeros((1,1,1,1),np.float32)]*4;A=[]
    def st(x):
        global r
        _,a,*r=s.run(None,{"src":x.transpose(2,0,1)[None].astype(np.float32)/255,"r1i":r[0],"r2i":r[1],"r3i":r[2],"r4i":r[3],"downsample_ratio":np.array([.55],np.float32)});return (a[0,0]*255).round().astype(np.uint8)
    for x in X[7::-1]: st(x)          # aquece a memoria do modelo
    for x in X: A.append(st(x));n+=1
    np.save(f.replace(".mp4","_a.npy"),np.stack(A));print(f,n,round(time.time()-t),flush=True)
print("ok")
