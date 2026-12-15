#!/usr/bin/env bash
# Render F-0042 SAGRES cut: $1 = land|port
set -euo pipefail
cd "$(dirname "$0")"
tag=$1; src=$(ls intake/ef023cb1-*.mp4)
if [ "$tag" = land ]; then W=1920; H=1080; FW=1920; FH=810; FY=90; else W=1080; H=1920; FW=1080; FH=456; FY=760; fi
ffmpeg -v error -y \
  -loop 1 -framerate 24 -t 7 -i edit/intro_$tag.png \
  -i "$src" \
  -loop 1 -framerate 24 -t 9 -i edit/outro_$tag.png \
  -i edit/premix.wav \
  -filter_complex "\
[0:v]format=yuv420p,setsar=1,fade=in:st=0:d=0.6,fade=out:st=6.6:d=0.4[a];\
[1:v]scale=${FW}:${FH}:flags=lanczos,hqdn3d=1.5:1.5:8:8,pad=${W}:${H}:0:${FY}:color=0x0B1220,format=yuv420p,setsar=1,fade=in:st=0:d=0.3,fade=out:st=59.6:d=0.4[b];\
[2:v]format=yuv420p,setsar=1,fade=in:st=0:d=0.5,fade=out:st=8.2:d=0.8[c];\
[a][b][c]concat=n=3:v=1:a=0,ass=edit/$tag.ass[v];\
[3:a]loudnorm=I=-16:TP=-2:LRA=11,alimiter=limit=0.82:level=false[au]" \
  -map "[v]" -map "[au]" -r 24 -c:v libx264 -crf 17 -g 60 -keyint_min 60 -preset medium -pix_fmt yuv420p \
  -c:a aac -b:a 192k -ar 48000 -movflags +faststart \
  -metadata title="SAGRES 17 Years of Silence, F-0042 v0.1 draft ($tag)" out/Sagres-F0042-v0.1-$tag.mp4
