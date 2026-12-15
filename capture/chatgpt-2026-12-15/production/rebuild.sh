#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
work=$(mktemp -d "$PWD/render-XXXXXX")
echo "Rendering in $work"
cp source/* assets/* "$work/"
cd "$work"
mkdir pt inside
if [[ ${REMODEL:-0} == 1 ]]; then
  blender -b -t 5 --python-exit-code 1 -P rover.py
  python3 portugal.py
  cat mesh galo > ptmesh
  python3 screens.py
fi
for f in pt cafe; do
  g++ -O3 -march=native -ffast-math -fopenmp "$f.cpp" -o "run-$f"
done
python3 sound.py
python3 extra.py
python3 voice.py
python3 soundtrack.py
python3 subs.py
./run-pt $(seq 0 647)
python3 ptpost.py | ffmpeg -loglevel error -f rawvideo -pix_fmt rgb24 -s 2304x972 -r 24 -i - -i pt.wav -vf scale=1920:810:flags=lanczos -filter_threads 2 -c:v libx264 -crf 16 -preset fast -threads 4 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags faststart Sagres-Volto-Ja.mp4
./run-cafe $(seq 624 1439)
python3 join.py | ffmpeg -loglevel error -f rawvideo -pix_fmt rgb24 -s 1920x810 -r 24 -i - -i finalmix.wav -i eng.srt -map 0:v -map 1:a -map 2:s -c:v libx264 -crf 16 -preset veryfast -threads 7 -pix_fmt yuv420p -c:a aac -b:a 192k -c:s mov_text -metadata:s:s:0 language=eng -disposition:s:0 0 -movflags +faststart Sagres-17-Years.mp4
ffprobe -v error -show_entries stream=codec_name,duration,nb_frames -of csv Sagres-17-Years.mp4
echo "$work/Sagres-17-Years.mp4"
