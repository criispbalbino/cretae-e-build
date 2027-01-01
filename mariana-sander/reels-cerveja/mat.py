import sys,subprocess,numpy as np,onnxruntime as ort,time
k=sys.argv[1];W,H=1080,1920
o=ort.SessionOptions();o.intra_op_num_threads=2
s=ort.InferenceSession("rvm/r50.onnx",o,providers=["CPUExecutionProvider"])
p=subprocess.Popen(["ffmpeg","-v","error","-i",f"cerveja/{k}.mp4","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
out=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","gray","-s",f"{W}x{H}","-r","30","-i","-","-c:v","ffv1",f"cerveja/{k}_a.mkv"],stdin=subprocess.PIPE)
r=[np.zeros((1,1,1,1),np.float32)]*4;t=time.time();n=0
while True:
    b=p.stdout.read(W*H*3)
    if len(b)<W*H*3:break
    x=np.frombuffer(b,np.uint8).reshape(1,H,W,3).transpose(0,3,1,2).astype(np.float32)/255
    f,a,*r=s.run(None,{"src":x,"r1i":r[0],"r2i":r[1],"r3i":r[2],"r4i":r[3],"downsample_ratio":np.array([.3],np.float32)})
    out.stdin.write((a[0,0]*255).round().astype(np.uint8).tobytes());n+=1
    if n%100==0:print(k,n,time.time()-t,flush=True)
out.stdin.close();out.wait();print(k,"ok",n,time.time()-t)
