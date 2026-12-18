#!/usr/bin/env bash
# Monta o Reels 1080x1920 a partir do take e das camadas.
# Uso: node render.js && bash montar.sh   (precisa de ffmpeg)
set -e
cd "$(dirname "$0")"

TAKE=assets/take.mov   # vídeo da Mariana trabalhando
AUDIO=assets/audio.m4a # trilha (o mesmo áudio da referência)
# Cortes no mesmo quadro (30 fps) das batidas da referência:
# 6,37s | 7,97s | 9,27s | 11,17s | 12,77s | fim 14,60s
QUADROS_GANCHO=191                 # take da Mariana (é esticado levemente para caber)
QUADROS_CENAS=(48 39 57 48 55)     # um número por foto, na ordem do cenas.html
ZOOM=0.06                          # quanto a foto aproxima durante o corte

mkdir -p partes video
rm -f partes/[0-9]*.mp4   # limpa cortes antigos
# 1) gancho: take em 9:16 com o texto por cima
DUR_TAKE=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$TAKE")
FATOR=$(echo "($QUADROS_GANCHO / 30) / $DUR_TAKE + 0.01" | bc -l)
ffmpeg -v error -y -i "$TAKE" -i camadas/texto-00.png -filter_complex \
 "[0:v]setpts=PTS*$FATOR,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,setsar=1[v];[v][1:v]overlay=0:0,format=yuv420p" \
 -frames:v "$QUADROS_GANCHO" -an -c:v libx264 -crf 18 -preset medium partes/00.mp4

# 2) cortes com foto: aproximação lenta e texto
i=1
for f in camadas/fundo-*.png; do
  n=$(printf "%02d" "$i")
  q=${QUADROS_CENAS[$((i-1))]}
  d=$(echo "$q / 30" | bc -l)
  ffmpeg -v error -y -loop 1 -framerate 30 -i "$f" -i "camadas/texto-$n.png" -filter_complex \
   "[0:v]scale=w='trunc(1080*(1+$ZOOM*t/$d)/2)*2':h=-2:eval=frame,crop=1080:1920,setsar=1[b];[b][1:v]overlay=0:0,format=yuv420p" \
   -frames:v "$q" -an -c:v libx264 -crf 18 -preset medium -r 30 "partes/$n.mp4"
  i=$((i+1))
done

# 3) junta tudo
: > partes/lista.txt
for p in partes/[0-9]*.mp4; do echo "file '$(basename "$p")'" >> partes/lista.txt; done
ffmpeg -v error -y -f concat -safe 0 -i partes/lista.txt -c copy partes/sem-audio.mp4

# 4) coloca a trilha (com fade no final)
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 partes/sem-audio.mp4)
ffmpeg -v error -y -i partes/sem-audio.mp4 -i "$AUDIO" -filter_complex \
 "[1:a]apad,atrim=0:$DUR,afade=t=out:st=$(echo "$DUR - 0.6" | bc):d=0.6[a]" \
 -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart video/reels-natal.mp4
echo "pronto: video/reels-natal.mp4"
