import numpy as np,subprocess,onnxruntime as ort
w,h=540,960;b=subprocess.run(["ffmpeg","-v","error","-i","coca/t.mp4","-vf",f"trim=start_frame=215:end_frame=300,scale={w}:{h}:flags=area","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
X=np.frombuffer(b,np.uint8).reshape(-1,h,w,3);o=ort.SessionOptions();o.intra_op_num_threads=4
s=ort.InferenceSession("rvm/r50.onnx",o,providers=["CPUExecutionProvider"]);r=[np.zeros((1,1,1,1),np.float32)]*4;A=[]
for k,x in enumerate(list(X[5::-1])+list(X)):
    _,a,*r=s.run(None,{"src":x.transpose(2,0,1)[None].astype(np.float32)/255,"r1i":r[0],"r2i":r[1],"r3i":r[2],"r4i":r[3],"downsample_ratio":np.array([.5],np.float32)})
    if k>=6:A.append((a[0,0]*255).round().astype(np.uint8))
np.save("coca/a.npy",np.stack(A));print(len(A))
