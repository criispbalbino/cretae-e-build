# corta cada trecho direto do original: 1080x1920 30fps, na linha do tempo final
import subprocess,sys,os
from concurrent.futures import ThreadPoolExecutor as T
from proj import SEG,N,P
def go(a):
    i,s=a;n=s["f1"]-s["f0"]
    subprocess.run(["ffmpeg","-v","error","-y","-ss",f"{max(0,s['f0']/30-.0):.5f}","-i",f"cerveja/src/{s['k']}.mov","-an","-vf","fps=30,scale=1080:1920:flags=lanczos,tpad=stop_mode=clone:stop_duration=1,format=yuv420p","-frames:v",str(n),"-c:v","libx264","-crf","12","-preset","veryfast","-g","15","-threads","2",f"{P}/s{i:02d}.mp4"],check=True)
    subprocess.run(["ffmpeg","-v","error","-y","-i",f"{P}/s{i:02d}.mp4","-vf","fps=3,scale=270:-1",f"{P}/h{i:02d}_%02d.jpg"],check=True)
list(T(2).map(go,enumerate(SEG)))
