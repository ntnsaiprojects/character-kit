#!/bin/bash
# ./build.sh OUT.mp4 [voice_basename]   (voice_basename.mp3 + .json come from voice.py)
set -e; cd "$(dirname "$0")"; OUT=$(realpath -m "$1"); V=${2:+$(realpath -m "$2")}; TMP=$(mktemp -d); export NODE_PATH=$(npm root -g)
python3 timeline.py ${V:+--align "$V.json"}
python3 sfx.py "$TMP/a.wav" ${V:+--voice "$V.mp3"}
node render.js "$TMP/f" --workers ${WORKERS:-4}
ffmpeg -v error -y -framerate 30 -i "$TMP/f/f%05d.jpg" -i "$TMP/a.wav" -c:v libx264 -preset fast -crf 17 -pix_fmt yuv420p -vf "scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p" -colorspace bt709 -color_primaries bt709 -color_trc bt709 -af loudnorm=I=-14:TP=-1.5:LRA=7 -ar 48000 -c:a aac -b:a 192k -movflags +faststart -shortest "$OUT"
rm -rf "$TMP"; ls -la "$OUT"
