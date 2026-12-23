# uso: render.sh FONTE ESCALA(1=1080p,2=4K) SAIDA
set -e; SRC=$1;S=$2;OUT=$3; read D C < <(python3 ov.py $S info 0 0); W=$((1080*S));H=$((1920*S)); CRF=${CRF:-17}
ffmpeg -v error -y -i mus_in.wav -af "atrim=0:$D,afade=t=in:d=0.15,afade=t=out:st=$(python3 -c "print($D-1.8)"):d=1.8" music.wav
G="curves=master='0/0 0.2/0.265 0.45/0.55 0.75/0.82 1/1',eq=saturation=1.07,colorbalance=rm=.008:bm=-.012"; [ "$LOOK" = escuro ] && G="eq=contrast=1.04:saturation=1.03,colorbalance=rm=.012:bm=-.02"; [ $S = 1 ] && G="$G,unsharp=5:5:.45"
[ -n "$SKIPV" ] || {
P=(0 10 20 30 $D); pids=()
for k in ${PARTS:-0 1 2 3}; do a=${P[$k]};b=${P[$((k+1))]}
 F="[x]format=yuv420p[v]"; [ $k = 3 ] && F="[2:v]fps=30,scale=$W:$H:flags=lanczos,setsar=1,format=yuva420p,fade=t=in:d=0.4:alpha=1,setpts=PTS+($C-$a)/TB[vn];[x][vn]overlay=eof_action=repeat,format=yuv420p[v]"
 python3 ov.py $S pipe $a $b | ffmpeg -v error -y -i "$SRC" -f rawvideo -pix_fmt rgba -s ${W}x$H -r 30 -i - -i vin.mp4 -filter_complex "[0:v]split[p][q];[p]trim=0:27.8,setpts=PTS-STARTPTS[v0];[q]trim=28.68:37.8,setpts=PTS-STARTPTS[v1];[v0][v1]concat=n=2,setpts=PTS/1.1,fps=30,tpad=stop_mode=clone:stop_duration=6,trim=$a:$b,setpts=PTS-STARTPTS,scale=$W:$H:flags=lanczos,setsar=1,$G[a];[a][1:v]overlay=shortest=1[x];$F" -map "[v]" -an -c:v libx264 -preset ${PRE:-fast} -crf $CRF -threads 2 -r 30 -color_primaries bt709 -color_trc bt709 -colorspace bt709 part$k.mp4 & pids+=($!)
done; for p in ${pids[@]}; do wait $p; done
printf "file part%d.mp4\n" 0 1 2 3 > l.txt; ffmpeg -v error -y -f concat -i l.txt -c copy vid.mp4
}
V="[0:a]asplit[p][q];[p]atrim=0:27.8,asetpts=PTS-STARTPTS,afade=t=out:st=27.77:d=0.03[a0];[q]atrim=28.68:37.8,asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st=8.6:d=0.5[a1];[a0][a1]concat=n=2:v=0:a=1,atempo=1.1,aresample=48000,highpass=f=80,afftdn=nr=10:nf=-45,acompressor=threshold=-28dB:ratio=2.5:attack=8:release=150,volume=11dB,aformat=channel_layouts=stereo,apad,atrim=0:$D[vo];[1:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:6.6,afade=t=out:st=5.6:d=1,adelay=delays=$(python3 -c "print(int($C*1000))"):all=1,apad,atrim=0:$D[vi];[vo][vi]amix=2:normalize=0"
ffmpeg -v error -y -i "$SRC" -i vin.mp4 -filter_complex "$V[o]" -map "[o]" voz.wav
ffmpeg -v error -y -i voz.wav -i music.wav -filter_complex "[0]anull[v];[1]volume='if(lt(t,30.8),0.145,if(lt(t,$C),min(0.5,0.145+(t-30.8)*0.2),max(0.27,0.5-(t-$C)*0.5)))':eval=frame[d];[v][d]amix=2:normalize=0[o]" -map "[o]" mix.wav
norm(){ J=$(ffmpeg -hide_banner -i $1 -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1|tail -12)
 g(){ echo "$J"|grep "\"$1\""|grep -oE '\-?[0-9.]+'|tail -1; }
 ffmpeg -v error -y -i vid.mp4 -i $1 -map 0:v -map 1:a -c:v copy -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh),aresample=48000" -c:a aac -b:a 256k -t $D -movflags +faststart "$2"; }
norm mix.wav "$OUT.mp4"; norm voz.wav "${OUT}_sem-musica.mp4"
