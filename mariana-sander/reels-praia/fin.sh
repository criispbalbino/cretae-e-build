p=$1; n=$2; cd $p; for j in 0 1 2 3; do echo "file 'part$j.mp4'"; done > l.txt
ffmpeg -v error -y -f concat -i l.txt -i voz.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -movflags +faststart $n.mp4
ffprobe -v error -show_entries stream=codec_type,nb_frames,duration -of compact $n.mp4; ls -la $n.mp4
ffmpeg -v error -xerror -i $n.mp4 -vf "fps=1,scale=216:-1,tile=9x6" -frames:v 1 -y fs.jpg
ffmpeg -v error -xerror -i $n.mp4 -f null - && echo decodifica ok
