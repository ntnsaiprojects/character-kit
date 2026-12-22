#!/bin/bash
# ./build.sh VOICE_BASENAME OUT.mp4     (VOICE_BASENAME.mp3 + .json come from voice.py and speed.py)
set -e; V=$(realpath "$1"); OUT=$(realpath -m "$2"); cd "$(dirname "$0")"; export NODE_PATH=$(npm root -g); T=$(mktemp -d)
python3 timeline.py "$V.json"; rm -rf _f; python3 footage.py; python3 prep.py "$V.mp3"; python3 sfx.py "$V.mp3" "$T/a.wav"; node render.js "$T/f"
ffmpeg -v error -y -framerate 30 -i "$T/f/f%05d.jpg" -i "$T/a.wav" -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -vf "scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p" -colorspace bt709 -color_primaries bt709 -color_trc bt709 -af loudnorm=I=-14:TP=-1.5:LRA=7 -ar 48000 -c:a aac -b:a 192k -movflags +faststart -shortest "$OUT"
rm -rf "$T"; ls -la "$OUT"
