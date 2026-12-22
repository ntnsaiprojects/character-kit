#!/bin/bash
# build.sh PROJECT            -> PROJECT/reel.mp4
# build.sh PROJECT --look     -> PROJECT/look.jpg, stills from every scene (fast; do this before a full build)
set -e; S="$(cd "$(dirname "$0")" && pwd)"; P="$(cd "$1" && pwd)"; W="$P/.work"; export NODE_PATH="${NODE_PATH:-$(npm root -g)}"
python3 "$S/timeline.py" "$P"; rm -rf "$W/out"
if [ "$2" = --look ]; then
  node "$S/render.js" "$W" "$W/out" --look; N=$(ls "$W/out" | wc -l)
  ffmpeg -v error -y -pattern_type glob -i "$W/out/*.jpg" -vf "scale=360:-1,tile=6x$(( (N + 5) / 6 )):padding=8" -frames:v 1 -update 1 "$P/look.jpg"; echo "$P/look.jpg"; exit
fi
python3 "$S/check.py" "$P"; python3 "$S/sfx.py" "$P" "$W/mix.wav"
node "$S/render.js" "$W" "$W/out" --workers "${WORKERS:-4}"
# loudness: measure, then one fixed volume change with a peak limiter (automatic levelling would pump the voice)
I=$(ffmpeg -hide_banner -i "$W/mix.wav" -af "pan=stereo|c0=c0|c1=c0,loudnorm=print_format=json" -f null - 2>&1 | grep input_i | grep -o '[-0-9.]*'); G=$(python3 -c "print(max(-20, min(20, -14 - ($I))))")
ffmpeg -v error -y -framerate 30 -i "$W/out/f%05d.jpg" -i "$W/mix.wav" -c:v libx264 -preset medium -crf 18 -vf "scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p" -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -af "pan=stereo|c0=c0|c1=c0,volume=${G}dB,alimiter=limit=0.84:level=false" -ar 48000 -c:a aac -b:a 256k -movflags +faststart -shortest "$P/reel.mp4"
rm -rf "$W/out"; ls -la "$P/reel.mp4"
